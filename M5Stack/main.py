from m5stack import *
from m5stack_ui import *
from uiflow import * #Core M5stack libraries 
import unit
import time #timestamps
import urequests #make request to the backend: Conexion to HTTP, open memory and close the request to do not fill it
import hashlib # Library used to create SHA256 password hashes
import binascii # Binary and base64 to audo processing: Audio (binary file) to text (with base64) then json the again to audio
import ntptime # Time synchronization library
import wifiCfg #Wifi conection manager from M5stack

#Initialize screen 
screen = M5Screen() 
screen.clean_screen()
screen.set_screen_bg_color(0x000000) #Set black background

wifiCfg.autoConnect(lcdShow=False) #Automatically connect to saved WiFi network

ntptime.client(host='pool.ntp.org', timezone=2) # Synchronize device clock with internet time

screen.clean_screen() #Clear screen again after WiFi setup
screen.set_screen_bg_color(0x000000) #Restore black background
# Backend API endpoints
SEND_URL = "https://backend-667397382920.europe-west6.run.app/send-to-bigquery"
FETCH_URL = "https://backend-667397382920.europe-west6.run.app/fetch"
WEATHER_URL = "https://backend-667397382920.europe-west6.run.app/weather"
FORECAST_URL = "https://backend-667397382920.europe-west6.run.app/forecast"
RECOMMENDATION_URL = "https://backend-667397382920.europe-west6.run.app/recommendation"
ANNOUNCEMENT_URL = "https://backend-667397382920.europe-west6.run.app/announcement?format=wav"

ANNOUNCE_EVERY_SECONDS = 3600 # Spoken announcement interval. 1 hour
last_announcement_time = -3600 # Timestamp of last spoken announcement. Using seconds since 1970

# Real-time timers (seconds)
SEND_EVERY_SECONDS = 300
WEATHER_EVERY_SECONDS = 600

#timestamps
last_send_time = 0
last_weather_time = 0

passwd = "YOUR_PASSWORD" #Password converted into hash code to send data safetly.
h = hashlib.sha256(passwd.encode())
passwd_hash = binascii.hexlify(h.digest()).decode()

# Color palette
BLACK = 0x000000
WHITE = 0xffffff
PINK = 0x600337
PINK_LIGHT = 0xff66c4
GREEN = 0x00ff88
RED = 0xff0000
ORANGE = 0xffaa00

#Define ports for sensors
env3_0 = unit.get(unit.ENV3, unit.PORTC)
pir_0 = unit.get(unit.PIR, unit.PORTB)
tvoc_0 = unit.get(unit.TVOC, unit.PORTA)

# Variables used to store the latest weather data
current_outdoor_t = 0
current_weather_main = "--"
current_weather_icon = "--"
current_wind_speed = 0
current_forecast_main = "--" # Variable used to store latest forecast condition
current_recommendation = "--"

#Functions 
def safe_float(value, default=0): #Convert values into float numbers
    try:
        return float(value)
    except:
        return default


def weather_image(icon_code): # Convert weather icon code into image path
    if icon_code == None:
        return "res/01d_t.png"
    return "res/" + str(icon_code) + "_t.png"


def air_condition(tvoc): # Convert TVOC values into air-quality labels
    if tvoc < 65:
        return "Good"
    elif tvoc < 220:
        return "Ok"
    elif tvoc < 660:
        return "Bad!"
    else:
        return "Very bad!"

def draw_week_forecast(forecast_data):  # Draw simplified 5-day forecast graph
    lcd.rect(10, 175, 300, 62, BLACK, BLACK)  # Clear graph area
    lcd.print("5-Day Temp", 10, 176, WHITE)

    if len(forecast_data) == 0:  # Handle empty forecast data
        lcd.print("No forecast", 10, 205, ORANGE)
        return

    temps = []

    for i in range(5):  # Extract representative temperatures
        if len(forecast_data) >= 40:
            index = i * 8
        else:
            index = i

        if index < len(forecast_data):
            item = forecast_data[index]
            temp = item.get("temperature", None)

            try:
                temps.append(float(temp))
            except:
                pass

    if len(temps) < 2:  # Require at least 2 points for graph
        return

    graph_min = min(temps) - 1
    graph_max = max(temps) + 1

    if graph_max == graph_min:  # Avoid division by zero
        graph_max = graph_min + 1

    start_x = 55
    width = 200
    height = 30
    base_y = 216
    top_y = base_y - height

    lcd.print(str(round(graph_max, 1)), 260, top_y, WHITE)
    lcd.print(str(round(graph_min, 1)), 260, base_y - 5, WHITE)

    step = int(width / (len(temps) - 1))

    for i in range(len(temps) - 1):  # Draw graph lines
        v1 = temps[i]
        v2 = temps[i + 1]

        y1 = base_y - int((v1 - graph_min) * height / (graph_max - graph_min))
        y2 = base_y - int((v2 - graph_min) * height / (graph_max - graph_min))

        x1 = start_x + i * step
        x2 = start_x + (i + 1) * step

        lcd.line(x1, y1, x2, y2, PINK_LIGHT)

    lcd.font(lcd.FONT_DefaultSmall)

    for i in range(len(temps)):  # Draw day labels
        x = start_x + i * step
        lcd.print("D" + str(i + 1), x - 4, 224, PINK_LIGHT)

    lcd.font(lcd.FONT_Default) 

#Labels used for clock, date, alerts, and air-quality status
time_label = M5Label('--:--', x=20, y=8, color=WHITE, font=FONT_MONT_14, parent=None)
date_label = M5Label('--.--.----', x=80, y=8, color=WHITE, font=FONT_MONT_14, parent=None)
motion_air_label = M5Label('', x=180, y=8, color=PINK_LIGHT, font=FONT_MONT_14, parent=None)
humidity_alert_label = M5Label('', x=180, y=24, color=ORANGE, font=FONT_MONT_14, parent=None)
air_label = M5Label('Air Condition: --', x=10, y=155, color=PINK_LIGHT, font=FONT_MONT_14, parent=None)

# Temperature, humidity and weather cards background
lcd.rect(5, 45, 105, 105, PINK)
lcd.rect(6, 46, 103, 103, PINK)

lcd.rect(118, 45, 90, 105, PINK)
lcd.rect(119, 46, 88, 103, PINK)

lcd.rect(218, 45, 98, 105, PINK)
lcd.rect(219, 46, 96, 103, PINK)

#Initialize icons
lcd.image(42, 66, "res/thermometer.png")
lcd.image(150, 66, "res/humidity.png")
lcd.image(242, 58, "res/01d_t.png")

# Dynamic sensors values. This was made from the uiflow website
temp_value = M5Label('--', x=32, y=108, color=PINK_LIGHT, font=FONT_MONT_14, parent=None)
hum_value = M5Label('--', x=140, y=108, color=PINK_LIGHT, font=FONT_MONT_14, parent=None)
outside_value = M5Label('--', x=246, y=108, color=PINK_LIGHT, font=FONT_MONT_14, parent=None)
#Units for the values
temp_unit = M5Label('°c', x=63, y=108, color=PINK_LIGHT, font=FONT_MONT_14, parent=None)
hum_unit = M5Label('%', x=172, y=108, color=PINK_LIGHT, font=FONT_MONT_14, parent=None)

# Retrieve latest stored data from backend
try: 
    response = urequests.get(FETCH_URL) #Use fetch function that works as a cache
    fetch_result = response.json()
    response.close()

    if fetch_result.get("status") == "success":  # Validate backend response

        last_data = fetch_result.get("data", {})

        temp_value.set_text(str(last_data.get("indoor_t", "--"))) #Restore latest indoor house data
        hum_value.set_text(str(last_data.get("indoor_h", "--")))

        current_outdoor_t = last_data.get("outdoor_t", 0) #Restore latest weather data
        current_weather_main = last_data.get("weather_forecast", "--")
        current_weather_icon = last_data.get("weather_icon", "01d")
        current_wind_speed = last_data.get("speed", 0)
        current_recommendation = last_data.get("recommendation", "--")

        outside_value.set_text(str(current_outdoor_t) + "°c") #Update outside temperature card

        air_status_text = str(last_data.get("air_quality_status", "Ok")) #Restore latest air-quality label

        air_label.set_text("Air Condition: " + air_status_text)

        lcd.rect(238, 58, 40, 40, BLACK, BLACK) # Clear old weather icon area
        lcd.image(242, 58, weather_image(current_weather_icon)) # Draw latest weather icon

except Exception as e: # Ignore fetch errors
    pass

#Function for speaker 
def play_presence_announcement(): # Functon for spoken announcement when motion is detected
    try:
        response = urequests.get(ANNOUNCEMENT_URL) # Request generated audio from backend
        result = response.json()
        response.close() 

        if result.get("status") != "success": # Validate backend response
            return

        audio_base64 = result.get("audio_base64", "") # Retrieve base64-encoded audio

        if audio_base64 == "":
            return

        audio_bytes = binascii.a2b_base64(audio_base64) # Decode audio into binary WAV bytes
        audio_path = "/flash/tlalli_announcement.wav" # Local temporary audio path: wav file saved it on flash memory

        with open(audio_path, "wb") as f:  # Save audio file locally
            f.write(audio_bytes)

        speaker.playWAV(audio_path, volume=6) # Play generated WAV audio

    except Exception as e:
        return

#Main loop
while True: 

    temperature = round(env3_0.temperature, 1) #Read indoor environmental sensor values
    humidity = round(env3_0.humidity, 1)
    tvoc = tvoc_0.TVOC
    detection = pir_0.state

    current_time = time.time() #Current real timestamp used for timers

    air_text = air_condition(tvoc) #Convert raw TVOC value into readable status

    if air_text == "Good": # Establishes air-quality label color
        air_label.set_text_color(GREEN)
    elif air_text == "Ok":
        air_label.set_text_color(PINK_LIGHT)
    else:
        air_label.set_text_color(RED)

    air_label.set_text("Air Condition: " + air_text)

    now = time.localtime()  # Get current local time from synchronized clock
    year = now[0]
    month = now[1]
    day = now[2]
    hour = now[3]
    minute = now[4]

#Format time with leading zero
    if hour < 10: 
        hour_text = "0" + str(hour)
    else:
        hour_text = str(hour)

    if minute < 10:
        minute_text = "0" + str(minute)
    else:
        minute_text = str(minute)

    if day < 10:
        day_text = "0" + str(day)
    else:
        day_text = str(day)

    if month < 10:
        month_text = "0" + str(month)
    else:
        month_text = str(month)

    time_label.set_text(hour_text + ":" + minute_text) # Update clock label
    date_label.set_text(day_text + "." + month_text + "." + str(year)) #Update time label

    temp_value.set_text(str(temperature)) #Update indoor temperature and humidity values
    hum_value.set_text(str(humidity))

    if detection:

        detected_bool = True #If detects 
        motion_air_label.set_text(current_recommendation) # Display latest recommendation

        if current_recommendation == "NO WATER":
            motion_air_label.set_text_color(RED)

        elif (
            current_recommendation == "WATER NOW"
            or current_recommendation == "WATER MORE"
        ):
            motion_air_label.set_text_color(GREEN)

        else:
            motion_air_label.set_text_color(ORANGE)

        if humidity < 40: # Show humidity warning if too dry
            humidity_alert_label.set_text("LOW HUMIDITY!")
            humidity_alert_label.set_text_color(ORANGE)
        else:
            humidity_alert_label.set_text("")

        if current_time - last_announcement_time >= ANNOUNCE_EVERY_SECONDS: # Play spoken announcement only once per hour
            play_presence_announcement()
            last_announcement_time = current_time

    else: # No motion detected

        detected_bool = False
        motion_air_label.set_text("") #It does not show anything 
        humidity_alert_label.set_text("")

    if current_time - last_weather_time >= WEATHER_EVERY_SECONDS:  # Weather update timer

        weather_success = False

        try:
            response = urequests.get(WEATHER_URL) # Request current weather data
            weather_result = response.json()
            response.close()

            if weather_result.get("status") == "success": # Validate backend response

                weather_success = True

                weather_data = weather_result.get("data", {}) # Extract data

                outdoor_t = weather_data.get( "outdoor_t",weather_data.get("temperature", 0))

                weather_main = weather_data.get("weather_main", "--")
                weather_icon_code = weather_data.get("weather_icon", "01d")

                current_outdoor_t = outdoor_t # Save latest weather values
                current_weather_main = weather_main
                current_weather_icon = weather_icon_code
                current_wind_speed = weather_data.get("wind_speed", 0)

                try:
                    outdoor_t_display = str(round(float(outdoor_t), 1)) 
                except:
                    outdoor_t_display = str(outdoor_t)

                outside_value.set_text(outdoor_t_display + "°c") # Update weather temperature label
                outside_value.set_text_color(PINK_LIGHT)

                lcd.rect(238, 54, 52, 52, BLACK, BLACK) # Clear old weather icon and draw new one
                lcd.image(242,58,weather_image(weather_icon_code))

        except:
            outside_value.set_text("--") #Fail request
            outside_value.set_text_color(ORANGE)

        try:
            response = urequests.get(FORECAST_URL) # Request weather forecast
            forecast_result = response.json()
            response.close()

            if forecast_result.get("status") == "success":

                forecast_data = forecast_result.get("data", [])

                if len(forecast_data) > 0: # Ensure forecast exists

                    first_forecast = forecast_data[0]

                    current_forecast_main = (first_forecast.get("weather_main", "--")) # Store latest forecast condition
                    draw_week_forecast(forecast_data) #Draw forecast graph
        except Exception as e:
            pass

        try: # Request watering recommendation

            rec_url = (
                RECOMMENDATION_URL
                + "?indoor_h=" + str(humidity)
                + "&outdoor_t=" + str(safe_float(current_outdoor_t))
                + "&wind_speed=" + str(safe_float(current_wind_speed))
                + "&weather_main=" + str(current_weather_main)
                + "&forecast_main=" + str(current_forecast_main)
            )

            response = urequests.get(rec_url)

            recommendation_result = response.json()

            response.close()

            if recommendation_result.get("status") == "success":

                current_recommendation = (recommendation_result.get("recommendation","--"))

            else:
                current_recommendation = "--"

        except:
            current_recommendation = "--"

        # If weather request worked correctly, wait normal update interval.
        if weather_success:

            last_weather_time = current_time

        # If internet failed, retry in 30 seconds.
        else:

            last_weather_time = (current_time - WEATHER_EVERY_SECONDS + 30)

    if current_time - last_send_time >= SEND_EVERY_SECONDS:  # BigQuery upload timer

        data = {
            "passwd": passwd_hash,
            "values": {
                "indoor_t": temperature,
                "indoor_h": humidity,
                "outdoor_t": safe_float(current_outdoor_t),
                "weather_forecast": current_weather_main,
                "weather_icon": current_weather_icon,
                "speed": safe_float(current_wind_speed),
                "air_quality": float(tvoc),
                "air_quality_status": air_text,
                "recommendation": current_recommendation,
                "detection": detected_bool
            }
        }

        try:
            response = urequests.post(SEND_URL, json=data)  # Upload sensor data to backend
            #print("POST status:", response.status_code)
            #print(response.text)
            response.close()

        except Exception as e:
            pass
            #print("Send error:", e)

        last_send_time = current_time # Save last successful upload timestamp

    wait(1) #Dalay between loops 
    wait_ms(2)
