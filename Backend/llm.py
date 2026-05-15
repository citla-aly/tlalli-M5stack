import os
from google import genai

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def ask_gemini(question):

    response = client.models.generate_content(
        model="gemini-1.5-flash",
        contents=question
    )

    return response.text


def ask_context(question, sensor_data):

    prompt = f"""
You are a smart plant and indoor environment assistant.

Use ONLY the provided sensor data to answer the user's question.

If the answer is not available in the data,
say that the data is not available.

Sensor data:
{sensor_data}

User question:
{question}

Answer clearly and briefly.
"""

    response = client.models.generate_content(
        model="gemini-1.5-flash",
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
        model="gemini-1.5-flash",
        contents=prompt
    )

    return response.text