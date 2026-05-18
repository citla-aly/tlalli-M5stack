# tlalli-M5Stack Plants Monitoring System 

Motivation :  I love plants. 

Introduction 

tlalli is a cloud-based system designed to help users monitor environmental conditions relevant to plant care. 

The project uses an M5Stack device and sensors to collect indoor data such as temperature, humidity, air quality, and motion, while also retrieving outdoor weather information. 

Data is stored in Google BigQuery and visualized both on the device and in a Streamlit cloud dashboard. Based on these conditions, the system provides watering recommendations and useful alerts.

Objectives: 

* Monitor indoor enviromental conditions. 
* Monitor weather data from OpenWeather 


#EDIT E¿NEXT: 

# tlalli — Smart Plant Recommender IoT System

## Overview

Tlalli is an IoT-based smart plant recommender system designed with M5Stack Core2, environmental sensors, Google Cloud, and AI-powered recommendations.

The project monitors:

* Indoor temperature
* Indoor humidity
* Air quality
* Outdoor weather conditions
* Forecast information
* Presence detection

Tlalli provides:

* Plant watering recommendations
* Humidity condition alerts
* AI contextual assistant
* Voice announcements
* Historical cloud dashboard
* Real-time environmental monitoring

The project combines edge computing on the M5Stack device with cloud-based analytics and AI services.

---

# Features

## Plant Recommender

* Context-aware watering recommendations
* Humidity condition monitoring
* Plant profiles:

  * General plant
  * Succulent
  * Tropical plant
  * Herbs

## Cloud Integration

* Google Cloud Run backend
* BigQuery historical storage
* Streamlit cloud dashboard

## Weather Monitoring

* OpenWeather API integration
* Current weather conditions
* 5-day forecast
* Weather icons
* Wind speed monitoring

## AI Features

* AI assistant using Gemini
* Context-aware environmental questions
* Voice recommendations
* Presence-based announcements

## Voice System

* Google Cloud Text-to-Speech
* Automatic recommendations on motion detection
* Announcement cooldown system (max once every hour)

## Dashboard

* Historical graphs
* Real-time sensor monitoring
* Air quality status
* Plant-specific recommendations
* Weather visualization

## Device Features

* WiFi auto reconnect
* Sync latest cloud values on boot
* Local humidity alerts
* Presence detection
* Offline-safe cached values

---

# Architecture

## Components

### M5Stack Core2

Handles:

* Sensor readings
* UI rendering
* Motion detection
* Voice playback
* Sending data to cloud

### Flask Backend

Handles:

* API endpoints
* BigQuery operations
* Weather API requests
* AI interactions
* Text-to-speech generation

### Streamlit Dashboard

Handles:

* Historical data visualization
* User interaction
* AI assistant UI
* Plant recommendation display

### Google BigQuery

Stores:

* Sensor history
* Weather history
* Air quality history
* Recommendation history
* Detection events

---

# Tech Stack

## Hardware

* M5Stack Core2
* ENV III sensor
* TVOC sensor
* PIR sensor

## Cloud

* Google Cloud Run
* Google BigQuery
* Google Cloud Text-to-Speech

## APIs

* OpenWeather API
* Gemini API

## Frontend

* Streamlit

## Backend

* Flask

## Languages

* Python
* MicroPython

---

# Project Structure

```text
project/
│
├── backend/
│   ├── main.py
│   ├── llm.py
│   ├── plants.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── streamlit/
│   ├── app.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── images/
│
├── m5stack/
│   └── main.py
│
└── README.md
```

---

# Deployment Guide

## 1. Clone Repository

```bash
git clone <your-repository-url>
cd <repository>
```

---

# Backend Deployment (Cloud Run)

## Navigate to backend folder

```bash
cd backend
```

## Deploy backend

```bash
gcloud run deploy backend-tlalli \
  --source . \
  --region europe-west6 \
  --allow-unauthenticated
```

## Required Environment Variables

Create a `.env` file:

```env
project_id=YOUR_PROJECT_ID
hashpass=YOUR_HASH
bq_dataset=records
table=app
openweather_api_key=YOUR_API_KEY
weather_city=Lausanne
weather_country=CH
GOOGLE_APPLICATION_CREDENTIALS=YOUR_CREDENTIALS_PATH
```

---

# Streamlit Deployment (Cloud Run)

## Navigate to streamlit folder

```bash
cd streamlit
```

## Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD streamlit run app.py --server.port=$PORT --server.address=0.0.0.0
```

## Deploy Streamlit

```bash
gcloud run deploy app-tlalli \
  --source . \
  --region europe-west6 \
  --allow-unauthenticated
```

---

# M5Stack Deployment

## Requirements

* UIFlow
* M5Burner

## Steps

1. Flash UIFlow firmware to M5Stack Core2.
2. Upload `main.py`.
3. Upload weather icon assets.
4. Configure WiFi.
5. Run the device.

---

# API Endpoints

## Backend Endpoints

| Endpoint            | Description                       |
| ------------------- | --------------------------------- |
| `/fetch`            | Fetch latest sensor values        |
| `/weather`          | Current weather                   |
| `/forecast`         | 5-day forecast                    |
| `/recommendation`   | Watering recommendation           |
| `/announcement`     | Voice recommendation              |
| `/ask`              | General AI assistant              |
| `/ask-data`         | AI assistant with historical data |
| `/plant-advice`     | Plant humidity advice             |
| `/send-to-bigquery` | Store sensor data                 |
| `/get-history`      | Historical records                |

---

# Plant Recommendation Logic

The recommendation system combines:

* Indoor humidity
* Outdoor temperature
* Wind speed
* Current weather
* Forecast conditions

Humidity conditions are adjusted depending on the selected plant profile.

---

# Voice Announcement Logic

When motion is detected:

* Tlalli generates a contextual recommendation
* Text is converted to speech
* Audio is played on the M5Stack speaker
* Announcements are rate-limited to once per hour

Example:

> “Humidity is low today. Your plants may need extra water.”

---

# Dashboard Features

The Streamlit dashboard includes:

* Live environmental monitoring
* Historical charts
* Air quality indicators
* Plant humidity advice
* AI assistant
* Voice recommendations
* Weather forecast visualization

---

# Example Questions for AI Assistant

* “What was the temperature yesterday?”
* “Did humidity exceed 50%?”
* “Should I water my plants today?”
* “How is the air quality today?”

---

# Screenshots

Add screenshots here:

* Dashboard
* M5Stack interface
* Forecast graphs
* Voice recommendation UI

---

# Demo Video

Include your demo video link here.

---

# Future Improvements

* Watering history tracking
* Better mobile responsiveness
* More plant profiles
* Offline local caching
* Multi-device support
* Sensor calibration tools

---

# Author

Alejandra Citlalli Pacheco

---

# License

This project was created for educational purposes.


url 

https://app-tlalli-667397382920.europe-west6.run.app/
