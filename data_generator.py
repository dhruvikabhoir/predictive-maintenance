import csv
import os
import random
import time
from datetime import datetime, timedelta

HISTORY_FILE = "historical_data.csv"
LIVE_FILE = "live_data.csv"
COLUMNS = ["timestamp", "machine_id", "temperature", "vibration",
           "pressure", "rpm", "humidity", "failure_24h"]

# 0 = machine is healthy, >0 = machine is slowly going bad
degrade_steps = 0


def make_reading(ts):
    global degrade_steps

    # small chance a healthy machine starts degrading
    if degrade_steps == 0 and random.random() < 0.02:
        degrade_steps = 1
    elif degrade_steps > 0:
        degrade_steps += 1
        if degrade_steps > 60:   # assume it got repaired, back to normal
            degrade_steps = 0

    # drift goes from 0 (healthy) to 1 (about to fail)
    drift = degrade_steps / 60

    temperature = 70 + 25 * drift + random.gauss(0, 2)
    vibration = 0.3 + 0.6 * drift + random.gauss(0, 0.05)
    pressure = 101 - 6 * drift + random.gauss(0, 0.8)
    rpm = 1500 + 200 * drift + random.gauss(0, 20)
    humidity = 45 + random.gauss(0, 3)   # humidity doesn't depend on failure

    row = {
        "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
        "machine_id": "M1",
        "temperature": round(temperature, 1),
        "vibration": round(vibration, 2),
        "pressure": round(pressure, 1),
        "rpm": round(rpm),
        "humidity": round(humidity, 1),
        "failure_24h": 1 if degrade_steps > 0 else 0,
    }

    # real sensors sometimes spike or drop a reading
    for sensor in ["temperature", "vibration", "pressure", "rpm", "humidity"]:
        if random.random() < 0.01:
            row[sensor] = round(row[sensor] * 1.3, 2)   # random spike
        if random.random() < 0.05:
            row[sensor] = ""   # missing value

    return row


def make_history(n_rows=2000):
    start = datetime.now() - timedelta(minutes=n_rows)
    with open(HISTORY_FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        for i in range(n_rows):
            writer.writerow(make_reading(start + timedelta(minutes=i)))
    print(f"Created {HISTORY_FILE} with {n_rows} rows")


def stream_live():
    # write header only if file is new
    if not os.path.exists(LIVE_FILE):
        with open(LIVE_FILE, "w", newline="") as f:
            csv.DictWriter(f, fieldnames=COLUMNS).writeheader()

    print("Streaming live data... press Ctrl+C to stop")
    while True:
        row = make_reading(datetime.now())
        with open(LIVE_FILE, "a", newline="") as f:
            csv.DictWriter(f, fieldnames=COLUMNS).writerow(row)
        print(row["timestamp"], "| temp:", row["temperature"], "| vib:", row["vibration"],
              "| pres:", row["pressure"], "| rpm:", row["rpm"], "| hum:", row["humidity"])
        time.sleep(2)
        # TODO: improve later - live_data.csv keeps growing forever, should trim old rows


if __name__ == "__main__":
    if not os.path.exists(HISTORY_FILE):
        make_history()
    stream_live()
