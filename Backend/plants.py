#Diccionary for plant profiles.Using typical home-plants. 
plant_profiles = { 
    "general": { #Default profile for general advices. 
        "name": "General plant",
        "humidity_min": 40,
        "humidity_max": 70,
        "watering_frequency": "medium"
    },
    "succulent": { #Profile for desert plant. 
        "name": "Succulent",
        "humidity_min": 30,
        "humidity_max": 50,
        "watering_frequency": "low"
    },
    "tropical": { #Profile for tropical plant. 
        "name": "Tropical plant",
        "humidity_min": 55,
        "humidity_max": 80,
        "watering_frequency": "high"
    },
    "herbs": { #Profile for herbs: albahaca, perejil, etc. 
        "name": "Herbs",
        "humidity_min": 40,
        "humidity_max": 60,
        "watering_frequency": "medium"
    }
}
#Use humidity profile to give advice on plant care. 
def profile_humidity_alert(indoor_h, plant_profile):
    profile = plant_profiles.get( 
        plant_profile,
        plant_profiles["general"]
    ) #Look up the plant profile, defaulting to "general" if not found.

    humidity_min = profile["humidity_min"]
    humidity_max = profile["humidity_max"]
    plant_name = profile["name"]

    if indoor_h < humidity_min:
        return {
            "status": "LOW HUMIDITY",
            "level": "warning",
            "advice": plant_name + " needs more humidity. Consider misting or moving it away from dry air."
        }

    if indoor_h > humidity_max:
        return {
            "status": "HIGH HUMIDITY",
            "level": "warning",
            "advice": plant_name + " has too much humidity. Improve airflow and avoid overwatering."
        }

    return { #Return a dictionary with the status, level, and advice for the plant's humidity condition.
        "status": "GOOD HUMIDITY",
        "level": "good",
        "advice": plant_name + " humidity is within a healthy range."
    }