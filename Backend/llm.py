import os #For environment variable access
from google import genai # Google Gemini API client library

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY")) #Initialize Gemini API key. 

def ask_gemini(question): # Simple function to ask a question to Gemini without context.
    response = client.models.generate_content(model="gemini-2.5-flash-lite",contents=question)
    return response.text

def ask_context(question, sensor_data):
    # Use sensor data to provide context for the question.

    # Prompt to guide Gemini's response.
    prompt = f"""You are tlalli, an AI plant assistant connected to an IoT plant monitoring system.

Use the provided context to answer the user's question.

Rules:
- Keep answers under 3 short sentences.
- Focus on advice instead of repeating sensor values.
- If the user asks about watering plants, give one clear recommendation. If tou use sensor data, interpret it into actionable advice and rephase it in natural language.
- If the user asks about tomorrow or future weather, use forecast data if available.
- If data is not available, say it is unavailable and provide a general recommendation.
- Do not give multiple options.
- Do not mention raw database fields.
- Use natural language.
- Do not explain your reasoning.

Context:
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

def create_announcement(sensor_data): #Use more restrictive prompt to create a spoken announcement for the plant monitoring device. 

    prompt = f"""You are tlalli, an AI plant care assistant.

    Create a short spoken announcement for a plant monitoring device.

    Use the sensor, weather, forecast, and recommendation data below.
    Focus on plant care, watering, humidity, air quality, rain, wind, and temperature.

    Rules: 
    - Maximum 4 short sentences.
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
    {sensor_data} """

    response = client.models.generate_content(model="gemini-2.5-flash-lite",contents=prompt)

    return response.text