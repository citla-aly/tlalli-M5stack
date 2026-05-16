import os
from google import genai

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def ask_gemini(question):

    response = client.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents=question
    )

    return response.text


def ask_context(question, sensor_data):

    prompt = f"""
You are tlalli, an AI plant assistant connected to an IoT plant monitoring system.

Use ONLY the sensor and weather data below to answer.
If the user asks about tomorrow or future weather, use forecast data if available.
If the data is not available, say that it is not available.

Sensor and weather data:
{sensor_data}

User question:
{question}

Answer naturally and briefly.
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents=prompt
    )

    return response.text

def plant_advice(sensor_data, plant_profile, profile_description):

    prompt = f"""
You are a smart indoor plant care assistant.

Use the plant profile and sensor data to give practical plant care advice.

Plant profile:
{plant_profile}

Profile description:
{profile_description}

Sensor and weather data:
{sensor_data}

Return JSON only:
{{
  "short_advice": "MAX 3 WORDS",
  "advice": "1-2 short sentences"
}}
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents=prompt
    )

    return response.text