import time
import csv
from collections import deque

import board
import busio
import adafruit_htu21d

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# ---------- Sensor ----------
i2c = busio.I2C(board.SCL, board.SDA)
sensor = adafruit_htu21d.HTU21D(i2c)

# ---------- Logging ----------
CSV_FILE = "gy21_log.csv"
SAMPLE_SECONDS = 1
WINDOW_SECONDS = 120

max_points = WINDOW_SECONDS // SAMPLE_SECONDS
times = deque(maxlen=max_points)
temps = deque(maxlen=max_points)
hums  = deque(maxlen=max_points)

start_time = time.time()

# Create CSV header if needed
try:
    open(CSV_FILE, "r").close()
except FileNotFoundError:
    with open(CSV_FILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "seconds", "temp_c", "humidity_pct"])

# ---------- Plot ----------
fig, ax1 = plt.subplots()
ax2 = ax1.twinx()

line_t, = ax1.plot([], [], label="Temp (°C)")
line_h, = ax2.plot([], [], label="Humidity (%)")

ax1.set_xlabel("Time (s)")
ax1.set_ylabel("Temperature (°C)")
ax2.set_ylabel("Humidity (%)")
ax1.set_title("GY-21 Live Sensor Log")

def update(_):
    now = time.time()
    elapsed = now - start_time

    temp = sensor.temperature
    hum  = sensor.relative_humidity

    times.append(elapsed)
    temps.append(temp)
    hums.append(hum)

    with open(CSV_FILE, "a", newline="") as f:
        writer = csv.writer(f)
        writer.writerow([int(now), round(elapsed, 1), round(temp, 2), round(hum, 2)])

    line_t.set_data(times, temps)
    line_h.set_data(times, hums)

    ax1.relim()
    ax1.autoscale_view()
    ax2.relim()
    ax2.autoscale_view()

    return line_t, line_h

ax1.legend(loc="upper left")
FuncAnimation(fig, update, interval=SAMPLE_SECONDS * 1000)

plt.show()
