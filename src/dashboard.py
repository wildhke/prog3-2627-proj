"""Animated dashboard (steering wheel, velocity, acceleration) that runs completely in the browser.

Python prepares the data once and hands it over to a small HTML/JavaScript page
(dashboard.html).
"""

import json
import math
from pathlib import Path

import streamlit as st

from .vehicle import Vehicle

TEMPLATE = Path(__file__).with_name("dashboard.html")
DATA_RATE = 5  # Hz, samples sent to the browser.


def replay_data(vehicle: Vehicle, rate: int = DATA_RATE) -> dict[str, list[float | None] | float]:
    """Collects the signals for the dashboard with the sample generator of the vehicle."""
    step = max(1, round(vehicle.sample_rate / rate))
    columns: dict[str, list[float | None]] = {
        "time": [],
        "speed": [],
        "accel": [],
        "steering": [],
        "latitude": [],
        "longitude": [],
    }

    for sample in vehicle.samples(step=step):
        columns["time"].append(round(float(sample.time), 2))
        columns["speed"].append(round(float(sample.speed), 1))
        columns["accel"].append(round(math.hypot(sample.accel_x, sample.accel_y), 3))
        columns["steering"].append(round(float(sample.steering_wheel_angle), 1))
        has_fix = sample.latitude != 0 and sample.longitude != 0
        columns["latitude"].append(round(float(sample.latitude), 7) if has_fix else None)  # None -> null in JSON
        columns["longitude"].append(round(float(sample.longitude), 7) if has_fix else None)

    # scale limits of the bars.
    return {
        **columns,
        "max_speed": math.ceil(vehicle.max_speed / 20) * 20,
        "max_accel": math.ceil(vehicle.max_accel_g * 10) / 10,
    }


def dashboard(vehicle: Vehicle, channel: str, height: int = 400) -> None:
    """Shows the animated dashboard for the given vehicle.

    During the replay the current GPS position is broadcast on `channel`, so other parts of
    the page (e.g. the trajectory map) can follow the replay without a round trip to Python.
    """
    html = TEMPLATE.read_text(encoding="utf-8")
    html = html.replace("__REPLAY_DATA__", json.dumps(replay_data(vehicle)))
    html = html.replace("__CHANNEL__", json.dumps(channel))

    # the HTML is our own template filled with numbers, no user input -> safe to embed with JavaScript
    st.iframe(html, height=height)
