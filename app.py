from flask import Flask, render_template, request
import requests
import os
import random

app = Flask(__name__)

# Hybrid method (local + production safe)
API_KEY = os.environ.get("API_KEY")


@app.route("/", methods=["GET", "POST"])
def index():
    data = None
    error = None

    if request.method == "POST":
        city = request.form.get("city")

        try:
            # Get Latitude & Longitude
            geo_url = f"http://api.openweathermap.org/geo/1.0/direct?q={city}&limit=1&appid={API_KEY}"
            geo_response = requests.get(geo_url)
            geo_data = geo_response.json()

            if not geo_data:
                error = "City not found!"
                return render_template("index.html", error=error)

            lat = geo_data[0]["lat"]
            lon = geo_data[0]["lon"]

            # Get Air Pollution Data
            aqi_url = f"http://api.openweathermap.org/data/2.5/air_pollution?lat={lat}&lon={lon}&appid={API_KEY}"
            aqi_response = requests.get(aqi_url)
            aqi_data = aqi_response.json()

            if "list" in aqi_data:
                main_data = aqi_data["list"][0]
                aqi_index = main_data["main"]["aqi"]
                components = main_data["components"]

                # Convert AQI index to estimated value
                if aqi_index == 1:
                    aqi_value = random.randint(0, 50)
                    category = "Good 😊"
                    advice = "Air quality is excellent. Safe to go outside."
                elif aqi_index == 2:
                    aqi_value = random.randint(51, 100)
                    category = "Fair 🙂"
                    advice = "Air quality is acceptable for most people."
                elif aqi_index == 3:
                    aqi_value = random.randint(101, 200)
                    category = "Moderate 😐"
                    advice = "Sensitive groups should limit outdoor activity."
                elif aqi_index == 4:
                    aqi_value = random.randint(201, 400)
                    category = "Poor 😷"
                    advice = "Avoid outdoor activities."
                else:
                    aqi_value = random.randint(401, 600)
                    category = "Very Poor ☠️"
                    advice = "Stay indoors. Very unhealthy air quality."

                data = {
                    "city": city,
                    "aqi_index": aqi_index,
                    "aqi_value": aqi_value,
                    "category": category,
                    "advice": advice,
                    "pm2_5": components.get("pm2_5"),
                    "pm10": components.get("pm10"),
                    "co": components.get("co"),
                    "no2": components.get("no2"),
                }
            else:
                error = "AQI data not available."

        except Exception:
            error = "Something went wrong."

    return render_template("index.html", data=data, error=error)


if __name__ == "__main__":
    app.run(debug=True)