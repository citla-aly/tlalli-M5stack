from flask import Flask, request #libraries for create API endpoints and handle requests
from flask_cors import CORS #library to handle cross-origin requests, allowing frontend and backend to communicate. 
import os
from google.cloud import bigquery
import requests
from dotenv import load_dotenv
from datetime import datetime, timezone
from llm import ask_gemini, ask_context, create_announcement
from plants import plant_profiles, profile_humidity_alert
import base64
from google.cloud import texttospeech

load_dotenv() # Reads the key value from .env and adds them to environment variable.

project_id = os.getenv("project_id")
hashpass = os.getenv("hashpass")
dataset = os.getenv("bq_dataset", "records")
table = os.getenv("table", "app")
bq_location = os.getenv("bq_location", "EU")

openweather_api_key = os.getenv("openweather_api_key") #load variables for openweather API
weather_city = os.getenv("weather_city", "Lausanne")
weather_country = os.getenv("weather_country", "CH")

#Validation of environment variables for BigQuery connection.
if not project_id:
    raise ValueError("Missing environment variable 'project_id'")

credentials = os.getenv("GOOGLE_APPLICATION_CREDENTIALS") #Local credentials check

if credentials and not os.path.isfile(credentials):
    raise FileNotFoundError(f"File not found: {credentials}")

client = bigquery.Client(project=project_id, location=bq_location) #object from google.cloud needed for API request
tts_client = texttospeech.TextToSpeechClient() #TTS client initialization

app = Flask(__name__)
CORS(app)

def water_recommendation(indoor_h, outdoor_t, wind_speed, weather_main, forecast_main):

    weather_main = str(weather_main)  # Convert weather values to strings to avoid comparison errors
    forecast_main = str(forecast_main)

    hot_weather = outdoor_t >= 28 #Define environmental condition flags
    cool_weather = outdoor_t <= 18
    windy_weather = wind_speed >= 6

    rainy_weather = (weather_main in ["Rain", "Drizzle", "Thunderstorm"] #Detect rainy conditions from current weather or forecast
        or forecast_main in ["Rain", "Drizzle", "Thunderstorm"])

    low_humidity = indoor_h < 40 #Define thresholds
    high_humidity = indoor_h > 70

    # Rainy weather means soil usually stays wet longer, so watering should be avoided.
    if rainy_weather:
        return (
            "NO WATER",
            "Rainy weather detected. Soil will remain wet longer."
        )
    # Cool weather reduces evaporation and plant water uptake.
    if cool_weather and not low_humidity:
        return (
            "LESS WATER",
            "Cool temperatures reduce water uptake."
        )

    if hot_weather and low_humidity:

        if windy_weather: # Wind increases evaporation even more.
            return (
                "WATER MORE",
                "Hot and windy conditions increase evaporation and transpiration."
            )

        return (
            "WATER NOW",
            "Hot and dry weather increases water loss."
        )

    if windy_weather and low_humidity: #Windy and dry conditions can dry soil faster, so the user should check the soil before watering
        return (
            "CHECK SOIL",
            "Wind can dry plants faster than usual."
        )
    
    # High humidity means the environment is already moist, so extra watering may increase risk of overwatering.
    if high_humidity:
        return (
            "NO WATER",
            "Humidity is already high."
        )

    return (
        "REGULAR WATER",
        "Conditions look stable." #Default case for stable environmental conditions.
    )


@app.route("/")
def hello_world():
    return "<p>Hello, World!</p>"


@app.route("/ask", methods=["GET"])
def ask():

    try:
        question = request.args.get("question", "")

        if question == "":
            return {"status": "error", "message": "Missing question"}, 400

        answer = ask_gemini(question)

        return {"status": "success","question": question, "answer": answer}, 200

    except Exception as e:
        return { "status": "error", "message": str(e)}, 500

@app.route("/ask-data", methods=["GET"])
def ask_data(): #This endpoint provides sensor data context to Gemini to answer plant care questions. 

    try:
        question = request.args.get("question", "")

        if question == "":
            return {"status": "error","message": "Missing question"}, 400 #No question case

        question_lower = question.lower()

        needs_weather = any(word in question_lower for word in [
            "weather",
            "rain",
            "forecast",
            "temperature",
            "wind",
            "outside",
            "tomorrow",
            "today"]) #Detect question about weather 

        needs_plant = any(word in question_lower for word in [
            "plant",
            "water",
            "watering",
            "humidity",
            "soil",
            "dry"]) #Detect question about plant care

        needs_history = any(word in question_lower for word in [
            "history",
            "before",
            "past",
            "trend",
            "last",
            "yesterday",
            "ago"]) #Detect question about past sensor data
        #Context
        query = """ 
        SELECT
          timestamp,
          indoor_t,
          indoor_h,
          outdoor_t,
          weather_forecast,
          speed,
          air_quality_status,
          recommendation,
          detection
        FROM `assisment1.records.app`
        ORDER BY timestamp DESC
        LIMIT 10
        """

        rows = list(client.query(query).result()) 

        if len(rows) == 0: # Handle empty database case
            return {
                "status": "empty","message": "No sensor data available."}, 200

        latest_row = rows[0]

        sensor_lines = []
     # This historical context is only added if the question requires it.
        for row in rows:
            sensor_lines.append(
                "timestamp: "
                + str(row.timestamp)
                + ", indoor_t: "
                + str(row.indoor_t)
                + ", indoor_h: "
                + str(row.indoor_h)
                + ", outdoor_t: "
                + str(row.outdoor_t)
                + ", weather: "
                + str(row.weather_forecast)
                + ", wind_speed: "
                + str(row.speed)
                + ", air_quality_status: "
                + str(row.air_quality_status)
                + ", recommendation: "
                + str(row.recommendation)
                + ", detection: "
                + str(row.detection)
            )

        recent_sensor_data = "\n".join(sensor_lines)

        context_parts = []

        context_parts.append(
            """
LATEST CONDITIONS:
Indoor temperature: {indoor_t}
Indoor humidity: {indoor_h}
Outdoor temperature: {outdoor_t}
Weather: {weather}
Wind speed: {wind_speed}
Air quality status: {air_quality_status}
Current recommendation: {recommendation}
Motion detected: {detection}
""".format(
                indoor_t=str(latest_row.indoor_t),
                indoor_h=str(latest_row.indoor_h),
                outdoor_t=str(latest_row.outdoor_t),
                weather=str(latest_row.weather_forecast),
                wind_speed=str(latest_row.speed),
                air_quality_status=str(latest_row.air_quality_status),
                recommendation=str(latest_row.recommendation),
                detection=str(latest_row.detection)
            )
        ) 
        # Add weather and forecast data only if the question requires it
        if needs_weather:
            weather_data = {}

            try:
                weather_response = get_weather()
                weather_payload = weather_response[0]

                if weather_payload.get("status") == "success":
                    weather_data = weather_payload.get("data", {})

            except:
                weather_data = {}

            forecast_data = []

            try:
                forecast_response = forecast()
                forecast_payload = forecast_response[0]

                if forecast_payload.get("status") == "success":
                    forecast_data = forecast_payload.get("data", [])

            except:
                forecast_data = []

            forecast_lines = []

            for item in forecast_data[:12]:
                forecast_lines.append(
                    "datetime: "
                    + str(item.get("datetime", "--"))
                    + ", temperature: "
                    + str(item.get("temperature", "--"))
                    + ", weather_main: "
                    + str(item.get("weather_main", "--"))
                    + ", description: "
                    + str(item.get("weather_description", "--"))
                    + ", rain_probability: "
                    + str(item.get("rain_probability", "--"))
                )

            forecast_text = "\n".join(forecast_lines)

            context_parts.append(
                """
CURRENT WEATHER:
{weather_data}

FORECAST:
{forecast_text}
""".format(weather_data=str(weather_data),forecast_text=forecast_text))

        if needs_history:
            context_parts.append(
                """
RECENT SENSOR HISTORY:
{recent_sensor_data}
""".format(recent_sensor_data=recent_sensor_data))

        if needs_plant: #Add plant-care instructions only for plant-related questions
            context_parts.append(
                """
PLANT CARE CONTEXT:
Use indoor humidity, current recommendation, weather, wind, and forecast when available.
If the question is about watering, answer with one clear recommendation..
"""
            )

        sensor_data = "\n".join(context_parts)

        answer = ask_context(question, sensor_data)

        return {
            "status": "success",
            "question": question,
            "answer": answer
        }, 200

    except Exception as e:

        return {
            "status": "error",
            "message": str(e)
        }, 500
    
@app.route("/plant-advice", methods=["GET"]) # Endpoint that returns plant-profile advice based on the latest indoor humidity data
def get_plant_advice():

    try:
        plant_profile = request.args.get("plant_profile", "general")

        if plant_profile not in plant_profiles:
            plant_profile = "general"

        query = """
        SELECT
          timestamp,
          indoor_h,
          air_quality_status,
          recommendation
        FROM `assisment1.records.app`
        ORDER BY timestamp DESC
        LIMIT 1
        """

        rows = list(client.query(query).result())

        if len(rows) == 0:
            return {
                "status": "empty",
                "message": "No sensor data available."
            }, 200

        latest = rows[0]
        indoor_h = float(latest.indoor_h)   # Convert humidity to float for comparisons
        # Analyze humidity according to plant profile
        humidity_result = profile_humidity_alert(indoor_h, plant_profile)

        return {  # Return plant recommendation response
            "status": "success",
            "plant_profile": plant_profile,
            "plant_name": plant_profiles[plant_profile]["name"],
            "watering_frequency": plant_profiles[plant_profile]["watering_frequency"],
            "humidity": indoor_h,
            "humidity_status": humidity_result["status"],
            "level": humidity_result["level"],
            "advice": humidity_result["advice"],
            "recommendation": str(latest.recommendation),
            "air_quality_status": str(latest.air_quality_status)
        }, 200

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }, 500


@app.route("/recommendation", methods=["GET"])
def get_recommendation(): # Endpoint used to calculate the watering recommendation.

    try: # Default values are used to avoid errors if a parameter is missing
        indoor_h = float(request.args.get("indoor_h", 0))
        outdoor_t = float(request.args.get("outdoor_t", 0))
        wind_speed = float(request.args.get("wind_speed", 0))

        # Read current and forecast weather conditions.
        weather_main = request.args.get("weather_main", "--")
        forecast_main = request.args.get("forecast_main", "--")

        recommendation, reason = water_recommendation(# Apply rule-based watering recommendation logic.
            indoor_h,
            outdoor_t,
            wind_speed,
            weather_main,
            forecast_main)

        return {"status": "success", # Return recommendation result to Streamlit or M5Stack.
            "recommendation": recommendation,
            "reason": reason}, 200

    except Exception as e:
        return {"status": "error","message": str(e)}, 500 # Return error message if something fails.

#Endpoint used by M5stack to send data to big query. 
@app.route("/send-to-bigquery", methods=["POST"]) 
def send_to_bigquery():

    try:
        body = request.get_json(force=True) # Read JSON body from the request.

        if body["passwd"] != hashpass: # This prevents unauthorized devices from writing to BigQuery
            return {"status": "failed", "error": "Incorrect Password"}, 401

        data = body["values"] # Extract sensor values sent by the M5Stack.

        now = datetime.now(timezone.utc) # This ensures all records use a consistent UTC time.

        data["timestamp"] = now.strftime("%Y-%m-%d %H:%M:%S")
        data["date"] = now.strftime("%Y-%m-%d")

        q = f"""INSERT INTO `{project_id}.{dataset}.{table}` """

        names = ""
        values = ""

        for k, v in data.items(): # Convert Python values into valid SQL values.
            names += f"{k},"

            if isinstance(v, bool):
                values += f"{str(v).upper()},"
            elif isinstance(v, (int, float)):
                values += f"{v},"
            elif k == "timestamp":
                values += f"TIMESTAMP('{v}'),"
            elif k == "date":
                values += f"DATE('{v}'),"
            else:
                values += f"'{v}',"

        names = names[:-1] # Remove the last comma from column names and values.
        values = values[:-1]

        q += f"({names}) VALUES({values})" #Finish constructing the SQL query. 

        query_job = client.query(q) # Execute query in BigQuery.
        query_job.result()

        return {"status": "success", "data": data, "query": q}, 200

    except Exception as e: # Print error in Cloud Run logs for debugging.
        print("BIGQUERY INSERT ERROR:", str(e))
        print("BODY:", body)

        return {
            "status": "error",
            "message": str(e),
            "body": body
        }, 500

# The Streamlit dashboard uses this endpoint to display data
@app.route("/get-history", methods=["GET"])
def get_history():

    try:
        limit = request.args.get("limit", default=100, type=int)

        # Retrieve recent records ordered by timestamp.
        q = f"""
        SELECT *
        FROM `{project_id}.{dataset}.{table}`
        WHERE timestamp IS NOT NULL
        ORDER BY timestamp DESC
        LIMIT {limit}
        """

        query_job = client.query(q)
        rows = query_job.result()

        data = []

        # Convert BigQuery rows into JSON-serializable objects
        for row in rows:
            item = dict(row)

            if "timestamp" in item and item["timestamp"] is not None: # Convert timestamp objects into ISO format strings.
                item["timestamp"] = item["timestamp"].isoformat()

            if "date" in item and item["date"] is not None: # Convert date objects into strings.
                item["date"] = str(item["date"])

            data.append(item)

        return {  # Return historical sensor data
            "status": "success",
            "data": data
        }, 200

    except Exception as e: #Return error response if query fails.
        return {
            "status": "error",
            "message": str(e),
            "query": q
        }, 500

# Endpoint used to retrieve the latest sensor record.
@app.route("/fetch", methods=["GET"])
def fetch():

    try: # Retrieve the most recent BigQuery row.
        q = f"""
        SELECT *
        FROM `{project_id}.{dataset}.{table}`
        WHERE timestamp IS NOT NULL
        ORDER BY timestamp DESC
        LIMIT 1
        """

        query_job = client.query(q)
        rows = list(query_job.result())

         # Handle empty database case.
        if not rows:
            return {
                "status": "empty",
                "message": "No data found"
            }, 200

        item = dict(rows[0])

        if item.get("timestamp") is not None:
            item["timestamp"] = item["timestamp"].isoformat()

        if item.get("date") is not None:
            item["date"] = str(item["date"])

        return { # Return latest environmental data.
            "status": "success",
            "data": item
        }, 200

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }, 500

# Endpoint used to retrieve current outdoor weather conditions from OpenWeather API.
@app.route("/weather", methods=["GET"])
def get_weather():

    try:
        if not openweather_api_key: # Validate OpenWeather API key.
            return {
                "status": "error",
                "message": "Missing OPENWEATHER_API_KEY"
            }, 500

        city = request.args.get("city", weather_city)  # Read city and country parameters.
        country = request.args.get("country", weather_country)

        url = "https://api.openweathermap.org/data/2.5/weather"  # OpenWeather current weather endpoint.

        params = {
            "q": f"{city},{country}",
            "appid": openweather_api_key,
            "units": "metric"
        }

        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()

        weather = response.json()

        data = { # Format weather response data.
            "city": city,
            "country": country,
            "outdoor_t": weather["main"]["temp"],
            "humidity_outdoor": weather["main"]["humidity"],
            "weather_description": weather["weather"][0]["description"],
            "weather_main": weather["weather"][0]["main"],
            "weather_icon": weather["weather"][0]["icon"],
            "wind_speed": weather["wind"]["speed"],
            "timestamp": datetime.now(timezone.utc).isoformat()}

        return { "status": "success", "data": data}, 200

    except Exception as e:
        return { "status": "error", "message": str(e)}, 500

# Endpoint used to retrieve a 5-day weather forecast
@app.route("/forecast", methods=["GET"])
def forecast():

    try:
        if not openweather_api_key:
            return {
                "status": "error",
                "message": "Missing OPENWEATHER_API_KEY"
            }, 500

        city = request.args.get("city", weather_city)
        country = request.args.get("country", weather_country)

        url = "https://api.openweathermap.org/data/2.5/forecast"

        params = {
            "q": f"{city},{country}",
            "appid": openweather_api_key,
            "units": "metric"
        }

        response = requests.get(url, params=params, timeout=10) # Request forecast data.
        response.raise_for_status()

        raw = response.json()

        forecast_data = []

        for item in raw["list"][:40]:
            forecast_data.append({
                "datetime": item["dt_txt"],
                "temperature": item["main"]["temp"],
                "humidity": item["main"]["humidity"],
                "weather_description": item["weather"][0]["description"],
                "weather_main": item["weather"][0]["main"],
                "weather_icon": item["weather"][0]["icon"],
                "rain_probability": item.get("pop", 0)
            })

        return {
            "status": "success",
            "city": city,
            "country": country,
            "data": forecast_data
        }, 200

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }, 500

# Endpoint used to generate spoken plant-care announcements.
@app.route("/announcement", methods=["GET"])
def announcement():

    try: # Retrieve recent environmental records.
        query = """
        SELECT
          timestamp,
          indoor_t,
          indoor_h,
          outdoor_t,
          weather_forecast,
          speed,
          air_quality_status,
          recommendation
        FROM `assisment1.records.app`
        ORDER BY timestamp DESC
        LIMIT 5
        """

        rows = client.query(query).result()

        sensor_lines = []
        # Convert sensor records into readable context text.
        for row in rows:
            sensor_lines.append(
                "timestamp: " + str(row.timestamp)
                + ", indoor_t: " + str(row.indoor_t)
                + ", indoor_h: " + str(row.indoor_h)
                + ", outdoor_t: " + str(row.outdoor_t)
                + ", weather: " + str(row.weather_forecast)
                + ", wind_speed: " + str(row.speed)
                + ", air_quality_status: " + str(row.air_quality_status)
                + ", recommendation: " + str(row.recommendation)
            )

        sensor_data = "\n".join(sensor_lines)

        message = create_announcement(sensor_data) # Generate short plant-care announcement with Gemini.

        message = (  # Remove unexpected HTML or markdown formatting.
            message
            .replace("```html", "")
            .replace("```", "")
            .replace("<div>", "")
            .replace("</div>", "")
            .replace('<div class="small-text">', "")
            .replace("</p>", "")
            .replace("<p>", "")
            .strip()
        )

        synthesis_input = texttospeech.SynthesisInput(text=message) # Prepare text for speech synthesis.

        # Configure Google TTS voice.
        voice = texttospeech.VoiceSelectionParams(language_code="en-US", name="en-US-Neural2-F")

        audio_format = request.args.get("format", "mp3") # Read requested audio format.

        if audio_format == "wav":  #Configure WAV audio output.
            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.LINEAR16,
                sample_rate_hertz=16000
            )
        else: # Default audio output is MP3.
            audio_format = "mp3"
            audio_config = texttospeech.AudioConfig(
                audio_encoding=texttospeech.AudioEncoding.MP3
            )

        response = tts_client.synthesize_speech( # Generate speech audio from text.
            input=synthesis_input,
            voice=voice,
            audio_config=audio_config)

        # Convert audio bytes into base64 string so the M5Stack device can easily decode it.
        audio_base64 = base64.b64encode(response.audio_content).decode("utf-8")

        return {
            "status": "success",
            "message": message,
            "audio_base64": audio_base64,
            "audio_format": audio_format
        }, 200

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }, 500

# Run Flask locally.
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)