# Runbook
1. Install Docker Desktop and open a terminal in the project folder.
2. (Optional) Set webhook: `export WEBHOOK_URL=https://webhook.site/your-id` (Windows: `set WEBHOOK_URL=...`).
3. Start everything: `docker compose up --build -d`
4. Open http://localhost:8501 - the dashboard refreshes every 5 seconds.
5. Check logs: `docker compose logs -f generator` (live readings) or `docker compose logs -f dashboard`.
6. Alerts are saved in `alerts.log` in the project folder.
7. Stop: `docker compose down`
8. Fresh start / retrain: delete `historical_data.csv`, `live_data.csv`, `model.pkl`, `alerts.log`, then run step 3 again.
9. If port 8501 is busy, change `"8501:8501"` to `"8502:8501"` in docker-compose.yml.
