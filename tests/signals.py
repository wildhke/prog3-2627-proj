"""This test was AI generated. Claude Opus 5.6"""

from pathlib import Path

import h5py
import numpy as np
import pandas as pd

from src.readers import DataReader

# 5 samples at 2 Hz: duration 2 s. The first sample has no GPS fix (latitude = longitude = 0).
RAW_SIGNALS: dict[str, list[float]] = {
    "time": [10.0, 10.5, 11.0, 11.5, 12.0],  # s
    "v_x": [0.0, 36.0, 72.0, 108.0, 72.0],  # km/h
    "a_x": [0.0, 9.81, 0.0, -9.81, 0.0],  # m/s^2
    "a_y": [0.0, 0.0, 9.81, 0.0, 0.0],  # m/s^2
    "swa": [0.0, 30.0, 45.0, 30.0, 15.0],  # deg, absolute value
    "swa_sign": [0.0, 0.0, 1.0, 1.0, 0.0],  # 1 = negative angle
    "curv": [0.0, 0.01, 0.02, 0.01, 0.0],  # 1/m
    "lat": [0.0, 47.50, 47.51, 47.52, 47.53],  # deg
    "lon": [0.0, 10.20, 10.21, 10.22, 10.23],  # deg
}


def raw_signals(**changes: list[float]) -> dict[str, list[float]]:
    """A copy of RAW_SIGNALS, single signals can be replaced, e.g. raw_signals(lat=[0.0] * 5)."""
    return {**RAW_SIGNALS, **changes}


def write_csv(file: Path, signals: dict[str, list[float]] | None = None) -> Path:
    pd.DataFrame(signals or RAW_SIGNALS).to_csv(file, index=False)
    return file


def write_mat(file: Path, signals: dict[str, list[float]] | None = None) -> Path:
    """A MATLAB v7.3 file is an HDF5 file: one dataset per signal, stored as a 1 x n matrix."""
    with h5py.File(file, "w") as mat_file:
        for name, values in (signals or RAW_SIGNALS).items():
            mat_file.create_dataset(name, data=np.array([values]))
    return file


def measurement(**changes: list[float]):
    """A Measurement built from RAW_SIGNALS, without any file."""
    return DataReader.to_measurement(raw_signals(**changes))
