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
  "short_advice": "MAX 5 WORDS",
  "advice": "1-2 short sentences"
}}
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents=prompt
    )

    return response.text

#Speach to text for announcements

def create_announcement(sensor_data):

    prompt = f"""
You are tlalli, an AI plant care assistant.

Create a short spoken announcement for a plant monitoring device.

Use the sensor, weather, forecast, and recommendation data below.
Focus on plant care, watering, humidity, air quality, rain, wind, and temperature.

Rules:
- Maximum 3 short sentences.
- Sound natural.
- Do not mention raw database fields.
- If rain is expected, remind the user plants may need less watering.
- If humidity is below 40%, mention low humidity and how that impacts the plants.
- If air quality is bad, mention ventilation and how that impacts on plants.
- If conditions are stable, give a calm plant-care update.
- If conditions are good, give a positive update or tips.
- Return only the announcement sentence.
- Do not give multiple options for announcement.
- Do not explain your reasoning.
Data:
{sensor_data}
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash-lite",
        contents=prompt
    )

    return response.text