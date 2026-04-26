from m5stack import *
from m5stack_ui import *
from uiflow import *
import unit
import time
import urequests
import hashlib
import binascii


screen = M5Screen()
screen.clean_screen()
screen.set_screen_bg_color(0x000000)

API_URL = "https://backend-667397382920.europe-west6.run.app/send-to-bigquery"

SEND_EVERY_SECONDS = 300
temp_flag = 295   # para probar: manda en 5 segundos. Luego cámbialo a 0.

passwd = "passwordtest"
h = hashlib.sha256(passwd.encode())
passwd_hash = binascii.hexlify(h.digest()).decode()

# DEFINE PORTS 
env3_0 = unit.get(unit.ENV3, unit.PORTC)
pir_0  = unit.get(unit.PIR, unit.PORTB)
tvoc_0 = unit.get(unit.TVOC, unit.PORTA)

#
lcd.rect(5, 45, 105, 105, 0x600337)
lcd.rect(6, 46, 103, 103, 0x600337)

lcd.rect(118, 45, 90, 105, 0x600337)
lcd.rect(119, 46, 88, 103, 0x600337)

lcd.rect(218, 45, 98, 105, 0x600337)
lcd.rect(219, 46, 96, 103, 0x600337)

# TITLES TODO: Change it to emojis
hum = M5Label('HUMIDITY', x=130, y=80, color=0xf7eded, font=FONT_MONT_14, parent=None)
air = M5Label('CONDITION', x=229, y=80, color=0xf3f2f2, font=FONT_MONT_14, parent=None)
air1 = M5Label('AIR', x=258, y=58, color=0xf6f3f3, font=FONT_MONT_14, parent=None)
label1 = M5Label('TEMPERATURE', x=0, y=80, color=0xede0e0, font=FONT_MONT_14, parent=None)

# "WINDOWS"
#line0 = M5Line(x1=116, y1=145, x2=116, y2=45, color=0x600337, width=1, parent=None)
#line1 = M5Line(x1=215, y1=147, x2=215, y2=47, color=0x600337, width=1, parent=None)
#line5 = M5Line(x1=82, y1=147, x2=152, y2=147, color=0x600337, width=1, parent=None)
#line7 = M5Line(x1=183, y1=152, x2=253, y2=152, color=0x600337, width=1, parent=None)

# VALUES
temp_value = M5Label('--', x=32, y=113, color=0xffffff, font=FONT_MONT_18, parent=None)
hum_value  = M5Label('--', x=142, y=113, color=0xffffff, font=FONT_MONT_18, parent=None)

# UNIDADES
temp_unit = M5Label('C', x=70, y=116, color=0xffffff, font=FONT_MONT_14, parent=None)
hum_unit  = M5Label('%', x=180, y=116, color=0xffffff, font=FONT_MONT_14, parent=None)

tvoc_label = M5Label('TVOC', x=232, y=104, color=0xf8f0f0, font=FONT_MONT_14, parent=None)
tvoc_value = M5Label('--',   x=282, y=104, color=0xffffff, font=FONT_MONT_14, parent=None)

eco2_label = M5Label('eCO2', x=232, y=123, color=0xfcf3f3, font=FONT_MONT_14, parent=None)
eco2_value = M5Label('--',   x=282, y=123, color=0xffffff, font=FONT_MONT_14, parent=None)

# PIR
pir_value = M5Label('PIR: --', x=138, y=190, color=0xffffff, font=FONT_MONT_14, parent=None)

# STATUS CLOUD
cloud_status = M5Label('Cloud: --', x=10, y=215, color=0xffffff, font=FONT_MONT_14, parent=None)

x= True 
while True:

    temperature = round(env3_0.temperature, 1)
    humidity = round(env3_0.humidity, 1)
    tvoc = tvoc_0.TVOC
    eco2 = tvoc_0.eCO2
    detection = pir_0.state

    temp_value.set_text(str(temperature))
    hum_value.set_text(str(humidity))

    tvoc_value.set_text(str(tvoc))
    eco2_value.set_text(str(eco2))

    if detection:
        pir_value.set_text('PIR: MOVIMIENTO')
        pir_value.set_text_color(0xff0000)
        x = True
    else:
        pir_value.set_text('PIR: OK')
        pir_value.set_text_color(0x00ff00)
        x = False

    if temp_flag >= SEND_EVERY_SECONDS:
        data = {
            "passwd": passwd_hash,
            "values": {
                "indoor_t": temperature,
                "indoor_h": humidity,
                "air_quality": float(tvoc),
                "detection": x
            }
        }

        try:
            cloud_status.set_text('Cloud: sending')
            response = urequests.post(API_URL, json=data)
            result = response.json()
            response.close()

            if result.get("status") == "success":
                cloud_status.set_text('Cloud: sent')
                cloud_status.set_text_color(0x00ff00)
            else:
                cloud_status.set_text('Cloud: failed')
                cloud_status.set_text_color(0xff0000)

        except:
            cloud_status.set_text('Cloud: error')
            cloud_status.set_text_color(0xff0000)

        temp_flag = 0

    temp_flag += 1
    wait(1)
    wait_ms(2)