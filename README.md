# Smart Agriculture Monitoring System Using IoT

Developed in Python (Streamlit + SQLite) based on the project documentation:
**"A Smart Agriculture Monitoring System Using IoT"** — Gateway (ICT) Polytechnic Saapade, Ogun State.

## Features (Matching Section 3.4.3 Database & Section 4.5 Screenshots)
1. **Login & Registration Page (Fig 4.5.1):** Split-screen farm hero banner (`Smarter Farming for a Greener Future`) and clean green authentication card.
2. **Dashboard Page (Fig 4.5.2):** Deep forest-green sidebar (`#063723`), real-time KPI cards (`Soil Moisture 68% Optimal`, `Temperature 28°C Normal`, `Humidity 72% Normal`, `Crop Health Good`), Soil Moisture Trend chart, Weather Today card, and live ESP32 IoT sensor simulation & automated irrigation relay toggle.
3. **Sensor Data Page (Fig 4.5.3):** Filterable sensor cards (`All Sensors`, `Soil Moisture`, `Temperature`, `Humidity`) with sparkline trend graphs, water reservoir tank level, and live ESP32 telemetry simulator.
4. **Reports Page (Table 3.1 & 3.2):** Historical `Sensor_Readings` and `Irrigation_Control` audit logs with CSV export.
5. **Alerts & Notifications Page (Fig 4.5.4):** Severity-badged notifications (`High`, `Medium`, `Info`, `Low`) triggered automatically when thresholds are breached.
6. **Settings Page (Table 3.4):** Configurable `System_Settings` (`moisture_min`, `moisture_max`, `water_level_min`, `sampling_interval`).

## How to Run Locally or on Streamlit Cloud
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Pre-Loaded Demo Login
- **Username / Email:** `john.farmer@smartagri.io` (or `admin`)
- **Password:** `farmer123`
