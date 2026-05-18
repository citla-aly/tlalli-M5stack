#Base image with Python 3.13
FROM python:3.11-slim
#Set the working directory in the container to /app
WORKDIR /app
#Execute next commands in the virtual environment
COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY . /app

# Expose the port that Streamlit runs on
EXPOSE 8080

# Set the environment variable PORT
ENV PORT 8080

# Start the Streamlit app
CMD ["streamlit", "run", "app.py", "--server.port=8080"]

