# Weather Alert System

Smart Weather Monitoring with Email Alerts.

Quick start

1. Install dependencies (using poetry):

```powershell
cd C:/Users/kurak/r_project/weather_alert_system
poetry install
poetry shell
uvicorn app.main:app --reload
```

2. Environment variables (recommended):

- `DATABASE_URL` - e.g., `sqlite:///./weather.db`
- `JWT_SECRET` - strong secret for JWT
- `OPENWEATHER_API_KEY` - your OpenWeather API key
- `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `EMAIL_FROM`

3. Run the weather checker from cron every 6 hours (example):

```
0 */6 * * * /usr/bin/python3 /home/user/weather_alert_system/app/check_weather.py
```

The repo contains a minimal frontend under `static/` and a FastAPI backend under `app/`.
