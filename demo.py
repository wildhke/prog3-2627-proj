"""Short demo script to show how a measurement file is loaded."""

from collections.abc import Iterable, Iterator
from itertools import islice
from pathlib import Path
from typing import TypeVar

from src import report
from src.exceptions import MeasurementError, MissingSignalError, UnsupportedFormatError
from src.measurement import Measurement
from src.readers import CsvDataReader, DataReader
from src.vehicle import Sample, Vehicle

T = TypeVar("T")

CSV_FILE = "data/002.csv"

# No if/elif per file format: the vehicle chooses the matching reader by the file suffix (polymorphism)
vehicle = Vehicle.from_file(CSV_FILE)

print(report.status(vehicle))
print(report.summary(vehicle))
print(vehicle.data.to_dataframe().head())


def print_sample(current: Sample) -> None:
    """Prints a data snipped in a defined manner."""
    print(
        f"t = {current.time:6.2f} s | v = {current.speed:6.1f} km/h | "
        f"a_x = {current.accel_x:+.3f} g | a_y = {current.accel_y:+.3f} g | "
        f"swa = {current.steering_wheel_angle:+6.1f} deg"
    )


samples = vehicle.samples(start=4000)  # Defines the start
print(type(samples))

print("\n")
print("One sample with next():")
print_sample(next(samples))  # with next, we can walk over an iterator -> next() returns the next value.


print("\n")
print("Chunk of 10 samples with islice():")
for sample in islice(samples, 10):  # islice takes a small chunk of 10 samples, only these 10 are computed
    print_sample(sample)


print("\n")
print("The next 3 samples continue:")
# generators remember their position: the next chunk continues where the last one stopped
for sample in islice(samples, 3):
    print_sample(sample)


# Own generator function: splits any iterable into chunks of a given size and provide those batches.
def chunks(iterable: Iterable[T], size: int) -> Iterator[list[T]]:
    """Yields lists of size elements until the iterable is exhausted."""
    iterator = iter(iterable)
    while batch := list(islice(iterator, size)):
        yield batch


print("\n")
print("Chunks of 10 samples (every 100th sample = 1 s), mean velocity per chunk:")
for number, chunk in enumerate(chunks(vehicle.samples(step=100), 10)):
    mean_speed = sum(sample.speed for sample in chunk) / len(chunk)
    print(f"chunk {number}: {chunk[0].time:5.1f} s - {chunk[-1].time:5.1f} s | mean v = {mean_speed:5.1f} km/h")


# ---------------------------------------------------------------------------
# Demo: open/closed principle - a new file format is one new class
# ---------------------------------------------------------------------------
print("\n--- Open/closed principle ---")
print("Supported formats:", DataReader.supported_formats())


class TxtDataReader(CsvDataReader):
    """A .txt file with the same content as a .csv file. Nothing else in the code has to change."""

    file_format = ".txt"


print("Supported formats:", DataReader.supported_formats())  # .txt registered itself

try:

    class BrokenReader(DataReader):  # forgot file_format -> programming error, fails immediately
        """Reader without file_format."""

        def read(self, file: str | Path) -> Measurement:
            raise NotImplementedError

except TypeError as error:
    print("TypeError:", error)


# ---------------------------------------------------------------------------
# Demo: own exceptions
# ---------------------------------------------------------------------------
print("\n--- Own exceptions ---")

# 1. catch one specific error and use its attributes
try:
    Vehicle.from_file("data/drive.xlsx")
except UnsupportedFormatError as error:
    print("UnsupportedFormatError:", error)
    print("  the error carries data:", error.file_format, error.supported_formats)

# 2. a missing signal: the technical KeyError is translated into an error that explains the problem
try:
    DataReader.to_measurement({"time": [0, 1]})
except MissingSignalError as error:
    print("MissingSignalError:", error)

# 3. catch the base class: one except for every problem with the measurement
for path in ["data/drive.xlsx", "data/002.csv"]:
    try:
        Vehicle.from_file(path)
        print(f"{path}: loaded")
    except MeasurementError as error:
        print(f"{path}: {type(error).__name__} - {error}")
