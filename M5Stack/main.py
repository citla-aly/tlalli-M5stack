from m5stack import *
from m5stack_ui import *
from uiflow import *
import unit
import time
import urequests
import hashlib
import binascii
import ntptime
import wifiCfg


screen = M5Screen()
screen.clean_screen()
screen.set_screen_bg_color(0x000000)

wifiCfg.autoConnect(lcdShow=False) #TODO: set credentials in wifiCfg.py, prove this works without blocking the UI

try:
    ntptime.client(host='pool.ntp.org', timezone=2)
except:
    pass

screen.clean_screen()
screen.set_screen_bg_color(0x000000)

SEND_URL = "https://backend-667397382920.europe-west6.run.app/send-to-bigquery"
FETCH_URL = "https://backend-667397382920.europe-west6.run.app/fetch"
WEATHER_URL = "https://backend-667397382920.europe-west6.run.app/weather"
FORECAST_URL = "https://backend-667397382920.europe-west6.run.app/forecast"
RECOMMENDATION_URL = "https://backend-667397382920.europe-west6.run.app/recommendation"
ANNOUNCEMENT_URL = "https://backend-667397382920.europe-west6.run.app/announcement?format=wav"

ANNOUNCE_EVERY_SECONDS = 3600
last_announcement_time = -3600
SEND_EVERY_SECONDS = 300
WEATHER_EVERY_SECONDS = 600

temp_flag = 0
weather_counter = 600

passwd = "YOUR_PASSWORD"
h = hashlib.sha256(passwd.encode())
passwd_hash = binascii.hexlify(h.digest()).decode()

BLACK = 0x000000
WHITE = 0xffffff
PINK = 0x600337
PINK_LIGHT = 0xff66c4
GREEN = 0x00ff88
RED = 0xff0000
ORANGE = 0xffaa00

env3_0 = unit.get(unit.ENV3, unit.PORTC)
pir_0 = unit.get(unit.PIR, unit.PORTB)
tvoc_0 = unit.get(unit.TVOC, unit.PORTA)

current_outdoor_t = 0
current_weather_main = "--"
current_weather_icon = "--"
current_wind_speed = 0
current_forecast_main = "--"
current_recommendation = "--"


def safe_float(value, default=0):
    try:
        return float(value)
    except:
        return default


def weather_image(icon_code):
    if icon_code == None:
        return "res/01d_t.png"
    return "res/" + str(icon_code) + "_t.png"


def air_condition(tvoc):
    if tvoc < 65:
        return "Good"
    elif tvoc < 220:
        return "Ok"
    elif tvoc < 660:
        return "Bad!"
    else:
        return "VERY BAD!"


def draw_week_forecast(forecast_data):
    lcd.rect(10, 175, 300, 62, BLACK, BLACK)

    lcd.print("5-Day Temp", 10, 176, WHITE)

    if len(forecast_data) == 0:
        lcd.print("No forecast", 10, 205, ORANGE)
        return

    temps = []

    for i in range(5):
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

    if len(temps) < 2:
        return

    graph_min = min(temps) - 1
    graph_max = max(temps) + 1

    if graph_max == graph_min:
        graph_max = graph_min + 1

    start_x = 55
    width = 200
    height = 32
    base_y = 225
    top_y = base_y - height

    lcd.print(str(round(graph_max, 1)), 260, top_y, WHITE)
    lcd.print(str(round(graph_min, 1)), 260, base_y - 5, WHITE)

    step = int(width / (len(temps) - 1))

    for i in range(len(temps) - 1):
        v1 = temps[i]
        v2 = temps[i + 1]

        y1 = base_y - int((v1 - graph_min) * height / (graph_max - graph_min))
        y2 = base_y - int((v2 - graph_min) * height / (graph_max - graph_min))

        x1 = start_x + i * step
        x2 = start_x + (i + 1) * step

        lcd.line(x1, y1, x2, y2, PINK_LIGHT)

    for i in range(len(temps)):
        x = start_x + i * step
        lcd.print("D" + str(i + 1), x - 5, 230, PINK_LIGHT)


time_label = M5Label('--:--', x=20, y=8, color=WHITE, font=FONT_MONT_14, parent=None)
date_label = M5Label('--.--.----', x=80, y=8, color=WHITE, font=FONT_MONT_14, parent=None)
motion_air_label = M5Label('', x=180, y=8, color=PINK_LIGHT, font=FONT_MONT_14, parent=None)
humidity_alert_label = M5Label('', x=180, y=24, color=ORANGE, font=FONT_MONT_14, parent=None)
air_label = M5Label('Air Condition: --', x=10, y=155, color=PINK_LIGHT, font=FONT_MONT_14, parent=None)

lcd.rect(5, 45, 105, 105, PINK)
lcd.rect(6, 46, 103, 103, PINK)

lcd.rect(118, 45, 90, 105, PINK)
lcd.rect(119, 46, 88, 103, PINK)

lcd.rect(218, 45, 98, 105, PINK)
lcd.rect(219, 46, 96, 103, PINK)

lcd.image(42, 66, "res/thermometer.png")
lcd.image(150, 66, "res/humidity.png")
lcd.image(242, 58, "res/01d_t.png")

temp_value = M5Label('--', x=32, y=108, color=PINK_LIGHT, font=FONT_MONT_14, parent=None)
hum_value = M5Label('--', x=140, y=108, color=PINK_LIGHT, font=FONT_MONT_14, parent=None)
outside_value = M5Label('--', x=246, y=108, color=PINK_LIGHT, font=FONT_MONT_14, parent=None)

temp_unit = M5Label('°c', x=63, y=108, color=PINK_LIGHT, font=FONT_MONT_14, parent=None)
hum_unit = M5Label('%', x=172, y=108, color=PINK_LIGHT, font=FONT_MONT_14, parent=None)

try:
    response = urequests.get(FETCH_URL)
    fetch_result = response.json()
    response.close()

    if fetch_result.get("status") == "success":

        last_data = fetch_result.get("data", {})

        temp_value.set_text(str(last_data.get("indoor_t", "--")))
        hum_value.set_text(str(last_data.get("indoor_h", "--")))

        current_outdoor_t = last_data.get("outdoor_t", 0)
        current_weather_main = last_data.get("weather_forecast", "--")
        current_weather_icon = last_data.get("weather_icon", "01d")
        current_wind_speed = last_data.get("speed", 0)
        current_recommendation = last_data.get("recommendation", "--")

        outside_value.set_text(str(current_outdoor_t) + "°c")

        air_status_text = str(
            last_data.get("air_quality_status", "Ok")
        )

        air_label.set_text(
            "Air Condition: " + air_status_text
        )

        lcd.rect(238, 58, 40, 40, BLACK, BLACK)
        lcd.image(242, 58, weather_image(current_weather_icon))

except:
    pass

def play_presence_announcement():
    try:
        response = urequests.get(ANNOUNCEMENT_URL)
        result = response.json()
        response.close()

        if result.get("status") != "success":
            return

        audio_base64 = result.get("audio_base64", "")

        if audio_base64 == "":
            return

        audio_bytes = binascii.a2b_base64(audio_base64)
        audio_path = "/flash/tlalli_announcement.wav"

        with open(audio_path, "wb") as f:
            f.write(audio_bytes)

        speaker.playWAV(audio_path, volume=6)

    except:
        pass        
while True:

    temperature = round(env3_0.temperature, 1)
    humidity = round(env3_0.humidity, 1)
    tvoc = tvoc_0.TVOC
    detection = pir_0.state

    air_text = air_condition(tvoc)

    if air_text == "Good":
        air_label.set_text_color(GREEN)
    elif air_text == "Ok":
        air_label.set_text_color(PINK_LIGHT)
    else:
        air_label.set_text_color(RED)

    air_label.set_text("Air Condition: " + air_text)

    now = time.localtime()
    year = now[0]
    month = now[1]
    day = now[2]
    hour = now[3]
    minute = now[4]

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

    time_label.set_text(hour_text + ":" + minute_text)
    date_label.set_text(day_text + "." + month_text + "." + str(year))

    temp_value.set_text(str(temperature))
    hum_value.set_text(str(humidity))

    if detection:

        detected_bool = True

        motion_air_label.set_text(current_recommendation)

        if current_recommendation == "NO WATER":
            motion_air_label.set_text_color(RED)

        elif (
            current_recommendation == "WATER NOW"
            or current_recommendation == "WATER MORE"
        ):
            motion_air_label.set_text_color(GREEN)

        else:
            motion_air_label.set_text_color(ORANGE)

        if humidity < 40:
            humidity_alert_label.set_text("LOW HUMIDITY!")
            humidity_alert_label.set_text_color(ORANGE)
        else:
            humidity_alert_label.set_text("")

        current_time = time.time()

        if current_time - last_announcement_time >= ANNOUNCE_EVERY_SECONDS:
            play_presence_announcement()
            last_announcement_time = current_time

    else:

        detected_bool = False
        motion_air_label.set_text("")
        humidity_alert_label.set_text("")
            
    if weather_counter >= WEATHER_EVERY_SECONDS:

        try:
            response = urequests.get(WEATHER_URL)
            weather_result = response.json()
            response.close()

            if weather_result.get("status") == "success":
                weather_data = weather_result.get("data", {})

                outdoor_t = weather_data.get(
                    "outdoor_t",
                    weather_data.get("temperature", 0)
                )

                weather_main = weather_data.get("weather_main", "--")
                weather_icon_code = weather_data.get("weather_icon", "01d")

                current_outdoor_t = outdoor_t
                current_weather_main = weather_main
                current_weather_icon = weather_icon_code
                current_wind_speed = weather_data.get("wind_speed", 0)

                try:
                    outdoor_t_display = str(round(float(outdoor_t), 1))
                except:
                    outdoor_t_display = str(outdoor_t)

                outside_value.set_text(outdoor_t_display + "°c")
                outside_value.set_text_color(PINK_LIGHT)

                lcd.rect(242, 58, 40, 40, BLACK, BLACK)
                lcd.image(242, 58, weather_image(weather_icon_code))

        except:
            outside_value.set_text("--")
            outside_value.set_text_color(ORANGE)

        try:
            response = urequests.get(FORECAST_URL)
            forecast_result = response.json()
            response.close()

            if forecast_result.get("status") == "success":
                forecast_data = forecast_result.get("data", [])

                if len(forecast_data) > 0:
                    first_forecast = forecast_data[0]
                    current_forecast_main = first_forecast.get("weather_main", "--")
                    draw_week_forecast(forecast_data)

        except:
            pass

        try:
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
                current_recommendation = recommendation_result.get("recommendation", "--")
            else:
                current_recommendation = "--"

        except:
            current_recommendation = "--"

        weather_counter = 0

    if temp_flag >= SEND_EVERY_SECONDS:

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
            response = urequests.post(SEND_URL, json=data)
            response.close()
        except:
            pass

        temp_flag = 0

    temp_flag += 1
    weather_counter += 1

    wait(1)
    wait_ms(2)