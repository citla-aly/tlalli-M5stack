from flask import Flask, jsonify, request
from flask_cors import CORS
import pandas as pd
import os
from google.cloud import bigquery
import requests
from datetime import datetime
import os 
from dotenv import load_dotenv
from datetime import datetime, timezone

load_dotenv() # Reads the key value from .env and adds them to environment variable. 

# Load variables from .env to configure BigQuery client and be modular in the queries.
project_id = os.getenv("project_id")
hashpass = os.getenv("hashpass")
dataset = os.getenv("bq_dataset","records")
table = os.getenv("table","app")
bq_location = os.getenv("bq_location", "EU")
#load variables for openweather API
openweather_api_key = os.getenv("openweather_api_key")
weather_city = os.getenv("weather_city", "Lausanne")
weather_country = os.getenv("weather_country", "CH")
#model = os.getenv("model", "movie_recommender_model")

#Validation of environment variables for BigQuery connection.

if not project_id:
    raise ValueError("Missing environment variable 'project_id'")

#Local credentials check
credentials = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

if credentials and not os.path.isfile(credentials):
    raise FileNotFoundError(f"File not found: {credentials}")

#object from google.cloud needed for API request
client = bigquery.Client(project=project_id, location=bq_location)

app = Flask(__name__) # Create a Flask instance

q = f"""
SELECT * FROM `{project_id}.{dataset}.{table}` LIMIT 10
"""
query_job = client.query(q)
df = query_job.to_dataframe()
#%%
def water_recommendation(
    indoor_h,
    outdoor_t,
    wind_speed,
    weather_main,
    forecast_main
):

    weather_main = str(weather_main)
    forecast_main = str(forecast_main)

    hot_weather = outdoor_t >= 28
    cool_weather = outdoor_t <= 18
    windy_weather = wind_speed >= 6

    rainy_weather = (
        weather_main in ["Rain", "Drizzle", "Thunderstorm"]
        or
        forecast_main in ["Rain", "Drizzle", "Thunderstorm"]
    )

    low_humidity = indoor_h < 40
    high_humidity = indoor_h > 70

    # =========================
    # RAINY / COOL WEATHER
    # =========================

    if rainy_weather:
        return (
            "NO WATER",
            "Rainy weather detected. Soil will remain wet longer."
        )

    if cool_weather and not low_humidity:
        return (
            "LESS WATER",
            "Cool temperatures reduce water uptake."
        )

    # =========================
    # HOT / DRY WEATHER
    # =========================

    if hot_weather and low_humidity:

        if windy_weather:
            return (
                "WATER MORE",
                "Hot and windy conditions increase evaporation and transpiration."
            )

        return (
            "WATER NOW",
            "Hot and dry weather increases water loss."
        )

    # =========================
    # WINDY WEATHER
    # =========================

    if windy_weather and low_humidity:
        return (
            "CHECK SOIL",
            "Wind can dry plants faster than usual."
        )

    # =========================
    # HIGH HUMIDITY
    # =========================

    if high_humidity:
        return (
            "NO WATER",
            "Humidity is already high."
        )

    # =========================
    # DEFAULT
    # =========================

    return (
        "REGULAR WATER",
        "Conditions look stable."
    )

@app.route('/recommendation', methods=['GET'])
def get_recommendation():

    try:

        indoor_h = float(request.args.get("indoor_h", 0))
        outdoor_t = float(request.args.get("outdoor_t", 0))
        wind_speed = float(request.args.get("wind_speed", 0))
        weather_main = request.args.get("weather_main", "--")
        forecast_main = request.args.get("forecast_main", "--")

        recommendation, reason = water_recommendation(
            indoor_h,
            outdoor_t,
            wind_speed,
            weather_main,
            forecast_main
        )

        return {
            "status": "success",
            "recommendation": recommendation,
            "reason": reason
        }, 200

    except Exception as e:

        return {
            "status": "error",
            "message": str(e)
        }, 500
    
@app.route('/send-to-bigquery', methods=['POST'])
def send_to_bigquery():
    try:
        body = request.get_json(force=True)

        if body["passwd"] != hashpass:
            return {
                "status": "failed",
                "error": "Incorrect Password"
            }, 401

        data = body["values"]

        now = datetime.now(timezone.utc)

        data["timestamp"] = now.strftime("%Y-%m-%d %H:%M:%S")
        data["date"] = now.strftime("%Y-%m-%d")

        q = f"""INSERT INTO `{project_id}.{dataset}.{table}` """

        names = ""
        values = ""

        for k, v in data.items():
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

        names = names[:-1]
        values = values[:-1]

        q += f"({names}) VALUES({values})"

        query_job = client.query(q)
        query_job.result()

        return {
            "status": "success",
            "data": data,
            "query": q
        }, 200

    except Exception as e:
        print("BIGQUERY INSERT ERROR:", str(e))
        print("BODY:", body)

        return {
            "status": "error",
            "message": str(e),
            "body": body
        }, 500
@app.route('/get-data', methods=['GET'])
def get_data():
    return "<p>Data retrieved from BigQuery!</p>"

@app.route("/") 
def hello_world():
    return "<p>Hello, World!</p>"

#Endoint fr the app 

@app.route('/get-history', methods=['GET'])
def get_history():
    try:
        limit = request.args.get("limit", default=100, type=int)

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
        for row in rows:
            item = dict(row)

            if "timestamp" in item and item["timestamp"] is not None:
                item["timestamp"] = item["timestamp"].isoformat()

            if "date" in item and item["date"] is not None:
                item["date"] = str(item["date"])

            data.append(item)

        return {
            "status": "success",
            "data": data
        }, 200

    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "query": q
        }, 500

# OpenWeather endpoint

@app.route('/fetch', methods=['GET'])
def fetch():
    try:
        q = f"""
        SELECT *
        FROM `{project_id}.{dataset}.{table}`
        WHERE timestamp IS NOT NULL
        ORDER BY timestamp DESC
        LIMIT 1
        """

        query_job = client.query(q)
        rows = list(query_job.result())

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

        return {
            "status": "success",
            "data": item
        }, 200

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }, 500

@app.route('/weather', methods=['GET'])
def get_weather():
    try:
        if not openweather_api_key:
            return {
                "status": "error",
                "message": "Missing OPENWEATHER_API_KEY"
            }, 500

        city = request.args.get("city", weather_city)
        country = request.args.get("country", weather_country)

        url = "https://api.openweathermap.org/data/2.5/weather"

        params = {
            "q": f"{city},{country}",
            "appid": openweather_api_key,
            "units": "metric"
        }

        response = requests.get(url, params=params)
        response.raise_for_status()

        weather = response.json()

        data = {
            "city": city,
            "country": country,
            "outdoor_t": weather["main"]["temp"],
            "humidity_outdoor": weather["main"]["humidity"],
            "weather_description": weather["weather"][0]["description"],
            "weather_main": weather["weather"][0]["main"],
            "weather_icon": weather["weather"][0]["icon"],
            "wind_speed": weather["wind"]["speed"],
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

        return {
            "status": "success",
            "data": data
        }, 200

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }, 500
    
@app.route('/forecast', methods=['GET'])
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

        response = requests.get(url, params=params)
        response.raise_for_status()

        raw = response.json()

        forecast = []

        for item in raw["list"][:40]:
            forecast.append({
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
            "data": forecast
        }, 200

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }, 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)