# Plant Monitoring System: tlalli-M5Stack 

## Introduction

tlalli is a smart assistant designed to help users monitor environmental conditions relevant to plant care.

The project uses an M5Stack device running UIFlow 1.0 and equipped with multiple sensors to collect indoor environmental data such as temperature, humidity, air quality, and motion detection, while also retrieving outdoor weather information through external APIs. These metrics are used to generate intelligent recommendations related to watering schedules, humidity conditions, and other useful plant-care alerts.
This project is especially relevant for people living in places with constantly changing weather conditions, where simply following a fixed watering frequency may not be sufficient to properly maintain healthy plants. Additionally, tlalli can serve as an example project for people interested in IoT systems and cloud-connected devices, particularly M5Stack-based applications integrating sensors, cloud services, APIs, and interactive dashboards.

---

# Repository structure

## 1. App

Contains all files related to the Streamlit dashboard application.

- `images/`
  - Icons and dashboard components.

- `Dockerfile`
  - Docker configuration for the Streamlit application

- `app.py`
  - Main Streamlit dashboard application
    
 - `requirements.txt`
   - Pip dependencies

---

## 2. Backend

Contains all files related to the Flask backend and cloud services.

- `main.py`
  - Main Flask API endpoints

- `llm.py`
  - Gemini API and AI-related functions

- `plants.py`
  - Plant profiles and recommendation logic

- `Dockerfile`
  - Docker configuration for the backend service
    
 - `requirements.txt`
   - Pip dependencies

---

## 3. M5Stack

Contains all files related to the M5Stack Core2 device.

- `main.py`
  - Device interface and sensor logic

- `images/`
  - Icons used on the device interface

---

# Architecture 
## Hardware components

* **M5Stack Core2**
  * Main IoT device and user interface

* **TVOC and eCO2 Sensor**
  * Indoor air-quality monitoring: For the purposes of this project, the system focuses on the detection of total volatile organic compounds (TVOCs).

* **ENV III Sensor**
  * Indoor temperature monitoring
  * Indoor humidity monitoring

* **PIR Motion Sensor**
  * Presence detection
  * Triggering voice announcements and recommendations

## Software components

### Backend

* **Flask**
  * Backend development
  * Communication between the IoT device, dashboard, and cloud services

* **Docker**
  * Containerization of backend and dashboard services

* **BigQuery**
  * Environmental data storage
  * Historical data display

* **Google Cloud Run**
  * Deployment of the Flask backend
  * Deployment of the Streamlit dashboard

### Frontend

* **Streamlit**
  * Web dashboard
  * Historical charts and recommendations
  * AI interaction through “Ask tlalli”

### External APIs and AI services

* **OpenWeather API**
  * Current outdoor weather conditions
  * Weather forecasts

* **Gemini API**
  * Smart plant-care recommendations
  * AI-powered interactions

* **Google Text-to-Speech Services**
  * Voice announcements
  * Audio environmental recommendations

---

# Deployment guide

## 1. Clone repository

```bash
git clone https://github.com/citla-aly/tlalli-M5stack.git
cd tlalli-M5Stack
```

## 2. Docker build and deployment

Both the Flask backend and the Streamlit dashboard are containerized using Docker and deployed with Google Cloud Run.

## 3. Backend deployment (Cloud Run)

### Navigate to backend folder

```bash
cd Backend
```

**Note:** If you want to run `main.py` locally, you first need to install the required dependencies.

```bash
pip install -r requirements.txt
```

### Required environment variables

Create a `.env` file:

```env
project_id=YOUR_PROJECT_ID
hashpass=YOUR_HASH_PASSWORD
bq_dataset=records
table=app
openweather_api_key=YOUR_API_KEY
weather_city=
weather_country=
GOOGLE_APPLICATION_CREDENTIALS=YOUR_CREDENTIALS_PATH
```

**Note:** You can use hashlib library to create the hashed password. 

### Deploy backend

```bash
gcloud run deploy backend-tlalli \
  --source . \
  --region europe-west6 \
  --allow-unauthenticated
```
## 4. Streamlit deployment (Cloud Run)

### Navigate to streamlit folder

```bash
cd App
```

### Deploy streamlit

```bash
gcloud run deploy app-tlalli \
  --source . \
  --region europe-west6 \
  --allow-unauthenticated
```
**Note:** If you want to run `app.py` locally, you first need to install the required dependencies.

```bash
pip install -r requirements.txt
```
Then the command 

```bash
streamlit run app.py
```
## 5. M5Stack deployment

## Requirements

* UIFlow

## Steps

1. Upload UIFlow firmware to M5Stack Core2 or directly in https://flow.m5stack.com/ select UIFlow1.0
2. Configure the devices: Select Core2 and add the corresponding sensors. 
3. Upload `main.py`.
4. Upload weather icon assets.
5. Configure WiFi.
6. Run the device.

**Note:** Please make sure the sensors are connected to the correct ports.  You can verify the port configuration in the `main.py` file inside the `M5Stack` folder.

```bash
env3_0 = unit.get(unit.ENV3, unit.PORTC)
pir_0 = unit.get(unit.PIR, unit.PORTB)
tvoc_0 = unit.get(unit.TVOC, unit.PORTA)
``` 
# How to build and push a Docker image

When deploying with `gcloud run deploy --source .`, Google Cloud automatically builds and deploys the container image. Manual `docker build` and `docker push` commands are not required. If you want to control the Docker image yourself, use the following commands:

```bash
docker build -t gcr.io/PROJECT_ID/tlalli-app:latest .
``` 

Push the image to Google Container Registry (GCR):

```bash
docker push gcr.io/PROJECT_ID/tlalli-app:latest
```

Then deploy the image:

``` bash
gcloud run deploy tlalli-service \
  --image gcr.io/my-project/tlalli-app:latest \
  --platform managed \
  --region us-central1
```

Where:

* gcr.io is the Google Container Registry (GCR).
* PROJECT_ID is your Google Cloud project ID.
* tlalli-app is the name of the Docker image.
* latest is the image tag.

**Note:** 

The image name and command structure depend on the container registry you are using to build and store the image.
Google currently recommends using Artifact Registry instead of Google Container Registry (GCR) for newer projects. Artifact Registry uses a newer format such as:

```bash
us-central1-docker.pkg.dev/PROJECT_ID/REPOSITORY_NAME/tlalli-app:latest

``` 
If you use Docker Hub instead of GCR, the image name format is usually:
 
```bash 
docker build -t DOCKER_USERNAME/tlalli-app:latest .
docker push DOCKER_USERNAME/tlalli-app:latest
```
---

# API endpoints

## Backend endpoints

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

# Voice announcement logic

When motion is detected:

* Tlalli generates a contextual recommendation
* Text is converted to speech
* Audio is played on the M5Stack speaker
* Announcements are rate-limited to once per hour

Example:

> “Humidity is low today. Your plants may need extra water.”

---

# Dashboard features

The Streamlit dashboard includes:

* Live environmental monitoring
* Historical charts
* Air quality indicators
* Plant humidity advice
* AI assistant
* Voice recommendations
* Weather forecast visualization

---

# Example questions for AI assistant

* “What was the temperature yesterday?”
* “Did humidity exceed 50%?”
* “Should I water my plants today?”
* “How is the air quality today?”

---

# How others can improve this project 

* Watering history tracking
* Better mobile responsiveness
* More plant profiles
* Offline local caching
* Multi-device support
* Sensor calibration tools
* Include Earth Moisture Sensor 

---

# Author

Alejandra Citlalli Pacheco Tovar

---

# License

MIT License

This project was created for educational purposes.


# URL to app-tlalli

https://app-tlalli-667397382920.europe-west6.run.app/

# YouTube presentation 

https://www.youtube.com/watch?v=wQ95jiKTjNw

# Streamlit dashboard


<p align="center">
  <img src="images/imageupdate.png" width="700">
</p>

<p align="center">
  <img src="images/image(1).png" width="700">
</p>

<p align="center">
  <img src="images/screen.png" width="700">
</p>
