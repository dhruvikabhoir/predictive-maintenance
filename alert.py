import os
from datetime import datetime

import requests

THRESHOLD = 0.7
LOG_FILE = "alerts.log"
# optional - set this env variable to get alerts on Discord/Slack/webhook.site
WEBHOOK_URL = os.getenv("WEBHOOK_URL", "")


def check_alert(failure_prob, temperature, vibration, machine_id="M1"):
    """Returns True if an alert was triggered."""
    if failure_prob <= THRESHOLD:
        return False

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    message = (f"{now} | ALERT | {machine_id} | failure_prob={failure_prob:.2f} "
               f"| temp={temperature} | vib={vibration}")

    print(message)
    with open(LOG_FILE, "a") as f:
        f.write(message + "\n")

    if WEBHOOK_URL:
        try:
            requests.post(WEBHOOK_URL, json={"content": message}, timeout=3)
        except requests.RequestException as e:
            # don't crash the dashboard just because the webhook is down
            print("Webhook failed:", e)

    # TODO: improve later - add a cooldown so the same machine doesn't alert every 5 sec
    return True


def read_alerts(last_n=10):
    if not os.path.exists(LOG_FILE):
        return []
    with open(LOG_FILE) as f:
        lines = f.read().strip().splitlines()
    return lines[-last_n:][::-1]   # newest first


# run "python alert.py" to test the alert without the dashboard
if __name__ == "__main__":
    print("Testing with prob 0.5 ->", check_alert(0.5, 72.0, 0.30))
    print("Testing with prob 0.9 ->", check_alert(0.9, 95.2, 0.91))
    print("Last alerts:", read_alerts(3))
