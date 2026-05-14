from flask import Flask, jsonify, request
from flask_cors import CORS
import pandas as pd
import os
from google.cloud import bigquery
import requests
from datetime import datetime
import os 
from dotenv import load_dotenv
from datetime import datetime, timezone

load_dotenv() # Reads the key value from .env and adds them to environment variable. 

# Load variables from .env to configure BigQuery client and be modular in the queries.
project_id = os.getenv("project_id")
hashpass = os.getenv("hashpass")
dataset = os.getenv("bq_dataset","records")
table = os.getenv("table","app")
bq_location = os.getenv("bq_location", "EU")
#model = os.getenv("model", "movie_recommender_model")

#Validation of environment variables for BigQuery connection.

if not project_id:
    raise ValueError("Missing environment variable 'project_id'")

#Local credentials check
credentials = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

if credentials and not os.path.isfile(credentials):
    raise FileNotFoundError(f"File not found: {credentials}")

#object from google.cloud needed for API request
client = bigquery.Client(project=project_id, location=bq_location)

app = Flask(__name__) # Create a Flask instance

q = f"""
SELECT * FROM `{project_id}.{dataset}.{table}` LIMIT 10
"""
query_job = client.query(q)
df = query_job.to_dataframe()
#%%

@app.route('/send-to-bigquery', methods=['POST'])
def send_to_bigquery():
    try:
        body = request.get_json(force=True)

        if body["passwd"] != hashpass:
            return {
                "status": "failed",
                "error": "Incorrect Password"
            }, 401

        data = body["values"]

        now = datetime.now(timezone.utc)

        data["timestamp"] = now.strftime("%Y-%m-%d %H:%M:%S")
        data["date"] = now.strftime("%Y-%m-%d")

        q = f"""INSERT INTO `{project_id}.{dataset}.{table}` """

        names = ""
        values = ""

        for k, v in data.items():
            names += f"{k},"

            if isinstance(v, bool):
                values += f"{str(v).upper()},"
            elif isinstance(v, (int, float)):
                values += f"{v},"
            elif k == "timestamp":
                values += f"TIMESTAMP('{v}'),"
            elif k == "date":
                values += f"DATE('{v}'),"
            else:
                values += f"'{v}',"

        names = names[:-1]
        values = values[:-1]

        q += f"({names}) VALUES({values})"

        query_job = client.query(q)
        query_job.result()

        return {
            "status": "success",
            "data": data,
            "query": q
        }, 200

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }, 500

@app.route('/get-data', methods=['GET'])
def get_data():
    return "<p>Data retrieved from BigQuery!</p>"

@app.route("/") 
def hello_world():
    return "<p>Hello, World!</p>"

#Endoint fr the app 

@app.route('/get-history', methods=['GET'])
def get_history():
    try:
        limit = request.args.get("limit", default=100, type=int)

        q = f"""
        SELECT *
        FROM `{project_id}.{dataset}.{table}`
        WHERE timestamp IS NOT NULL
        ORDER BY timestamp DESC
        LIMIT {limit}
        """

        query_job = client.query(q)
        rows = query_job.result()

        data = []
        for row in rows:
            item = dict(row)

            if "timestamp" in item and item["timestamp"] is not None:
                item["timestamp"] = item["timestamp"].isoformat()

            if "date" in item and item["date"] is not None:
                item["date"] = str(item["date"])

            data.append(item)

        return {
            "status": "success",
            "data": data
        }, 200

    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "query": q
        }, 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)