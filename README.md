# 🛠️ Predictive Maintenance Dashboard

Predicts if a machine will **fail in the next 24 hours** using live sensor data, and raises an alert before it happens.

![Dashboard in alert state](screenshots/dashboard_alert.png)

---

## ✨ Features

- 📡 **Live sensor stream** of temperature, vibration, pressure, rpm and humidity (simulated, with noise and missing values)
- 🌲 **Random Forest model** trained on historical data (~95% accuracy)
- 📊 **Streamlit dashboard** with live values, a failure-probability gauge and a trend chart, refreshing every 5 sec
- 🚨 **Alerts** when failure probability > 0.7: red banner + `alerts.log` + optional webhook
- 🐳 **Docker** runs everything with one command

---

## ⚙️ How it works

```
data_generator.py  ──►  live_data.csv  ──►  app.py (dashboard)  ──►  alert.py
        │                                     ▲                       │
        └──► historical_data.csv ──► train_model.py ──► model.pkl     └──► alerts.log / webhook
```

1. The **generator** creates 2000 rows of history, then adds a new reading every 2 seconds.
2. The **trainer** learns the pattern: rising temperature + vibration + rpm and falling pressure = failure coming.
3. The **dashboard** reads the latest reading, predicts the failure probability, and calls the **alert** module.

---

## 🚀 Quick Start

### Option 1: Run locally (Python 3.10+)

```bash
pip install -r requirements.txt

python data_generator.py      # Terminal 1 - keep it running
python train_model.py         # Terminal 2 - creates model.pkl
streamlit run app.py          # Terminal 2 - open http://localhost:8501
```

### Option 2: Run with Docker

```bash
docker compose up --build
```

Then open **http://localhost:8501**. Stop with `docker compose down`.

---

## 🚨 Testing the Alert

```bash
python alert.py
```

This sends a fake reading with probability 0.9, which should be printed and saved to `alerts.log`.

**Webhook demo (optional):** get a free URL from [webhook.site](https://webhook.site), then:

```bash
export WEBHOOK_URL=https://webhook.site/your-id     # Windows: set WEBHOOK_URL=...
python alert.py
```

The alert will show up on the webhook.site page.

---

## 📁 Project Structure

| File | Purpose |
|------|---------|
| `data_generator.py` | Simulates sensor data (history + live stream) |
| `train_model.py` | Trains the Random Forest and saves `model.pkl` |
| `app.py` | Streamlit dashboard |
| `alert.py` | Alert logic (threshold, log file, webhook) |
| `Dockerfile` / `docker-compose.yml` | Container setup |
| `RUNBOOK.md` | Deployment steps |

---

## 🧰 Tech Stack

Python · Pandas · scikit-learn · Streamlit · Plotly · Docker

## 🔮 Future Improvements

- Use real Kafka instead of the CSV stream
- Support multiple machines
- Add an alert cooldown to avoid repeated alerts
- Compare with XGBoost
