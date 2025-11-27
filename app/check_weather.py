"""
Script to be executed by cron every 6 hours.
It fetches preferences for each user, queries OpenWeather, compares thresholds,
creates alerts in DB, and sends email notifications.
"""
import os
import requests
from .database import SessionLocal, engine
from . import models, crud
from .config import OPENWEATHER_API_KEY
from .email_utils import send_email


def ensure_db():
    models.Base.metadata.create_all(bind=engine)


def fetch_weather_for_city(city: str):
    if not OPENWEATHER_API_KEY or not city:
        return None
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "appid": OPENWEATHER_API_KEY, "units": "metric"}
    r = requests.get(url, params=params, timeout=10)
    if r.status_code != 200:
        return None
    return r.json()


def check_and_alert():
    ensure_db()
    db = SessionLocal()
    try:
        users = db.query(models.User).all()
        for u in users:
            pref = u.preferences
            if not pref or not pref.city:
                continue
            data = fetch_weather_for_city(pref.city)
            if not data:
                continue
            msg_parts = []
            temp = data.get("main", {}).get("temp")
            humidity = data.get("main", {}).get("humidity")
            weather = data.get("weather", [])
            desc = weather[0]["description"] if weather else ""
            # temp checks
            if pref.temp_max is not None and temp is not None and temp > pref.temp_max:
                msg_parts.append(f"Temperature {temp}°C > threshold {pref.temp_max}°C")
            if pref.temp_min is not None and temp is not None and temp < pref.temp_min:
                msg_parts.append(f"Temperature {temp}°C < threshold {pref.temp_min}°C")
            if pref.humidity is not None and humidity is not None and humidity > pref.humidity:
                msg_parts.append(f"Humidity {humidity}% > threshold {pref.humidity}%")
            # rain/storm
            main_weather = weather[0]["main"].lower() if weather else ""
            if pref.rain_alert and "rain" in main_weather:
                msg_parts.append("Rain expected")
            if pref.storm_alert and ("storm" in main_weather or "thunder" in main_weather):
                msg_parts.append("Storm/thunder expected")

            if msg_parts:
                message = f"Weather alert for {pref.city}: {desc}. Details: " + "; ".join(msg_parts)
                alert = crud.create_alert(db, u.id, message)
                # send email
                try:
                    send_email(u.email, "Weather Alert", message)
                    crud.mark_alert_sent(db, alert)
                except Exception as e:
                    print("Failed to send email for user", u.email, "error:", e)
    finally:
        db.close()


if __name__ == "__main__":
    check_and_alert()
