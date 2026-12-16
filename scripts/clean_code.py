from dataclasses import dataclass
import math  # <- isort: "import x" comes before "from x import y", both sorted alphabetically
from typing import Final

# ---------------------------------------------------------------------------
# 1. Names and magic numbers
# ---------------------------------------------------------------------------


# BAD: what is f, l, x? Why 3.6?
# No tool complains: pylint accepts short names, pyright does not require type hints. Good names are your job.
def f(l, x):
    return [i * 3.6 for i in l if i * 3.6 > x]


# GOOD: the names explain the code, the number has a name, the type hints say what goes in and out
MPS_TO_KMH: Final = 3.6  # Final: pyright reports any new assignment to this constant


def speeds_above(speeds_mps: list[float], limit_kmh: float) -> list[float]:
    """Speeds in km/h that are above the limit."""
    speeds_kmh = [speed * MPS_TO_KMH for speed in speeds_mps]
    return [speed for speed in speeds_kmh if speed > limit_kmh]


# ---------------------------------------------------------------------------
# 2. Type hints: pyright finds the error before the program runs
# ---------------------------------------------------------------------------


def mean_speed(distance_km: float, duration_h: float) -> float:
    return distance_km / duration_h


# A type hint that lies: the function returns a float, not an int
def to_kmh(speed_mps: float) -> int:
    return speed_mps * MPS_TO_KMH  # <- pyright: "float" is not assignable to return type "int"


# ---------------------------------------------------------------------------
# 3. Too many arguments -> group the data that belongs together
# ---------------------------------------------------------------------------


# BAD: six arguments, at the call site nobody knows which number is which
def describe_drive(name, duration, distance, max_speed, max_accel, has_gps):  # <- pylint R0913, R0917
    return f"{name}: {distance} km in {duration} h, max {max_speed} km/h, {max_accel} g, GPS {has_gps}"


# GOOD: one dataclass. The fields have names, types and units, derived values become properties
@dataclass
class Drive:
    """Key figures of one measurement drive."""

    name: str
    duration_h: float
    distance_km: float
    max_speed_kmh: float
    max_accel_g: float
    has_gps: bool

    @property
    def mean_speed_kmh(self) -> float:
        return mean_speed(self.distance_km, self.duration_h)

    def describe(self) -> str:
        return f"{self.name}: {self.distance_km} km, mean {self.mean_speed_kmh:.0f} km/h, max {self.max_speed_kmh} km/h"


# ---------------------------------------------------------------------------
# 4. Optional values: X | None forces you to handle the None case
# ---------------------------------------------------------------------------


def find_drive(drives: list[Drive], name: str) -> Drive | None:
    """The drive with the given name, None if there is none."""
    for drive in drives:
        if drive.name == name:
            return drive
    return None


# ---------------------------------------------------------------------------
# 5. A real bug that pylint finds: a mutable default argument
# ---------------------------------------------------------------------------


# BAD: the list [] is created ONCE when the function is defined, every call shares it
def add_sample_bad(value: float, samples: list[float] = []) -> list[float]:  # <- pylint W0102 dangerous-default-value
    samples.append(value)
    return samples


# GOOD: None as default, a new list for every call
def add_sample(value: float, samples: list[float] | None = None) -> list[float]:
    if samples is None:
        samples = []
    samples.append(value)
    return samples


# ---------------------------------------------------------------------------
# 6. Formatting: black decides, nobody has to discuss it
# ---------------------------------------------------------------------------


def wheel_speed( radius_m:float,rpm :float )->float :  # <- black: spaces around ":", "->" and ","
    return 2*math.pi*radius_m*rpm/60


# Sometimes the hand formatting is easier to read, e.g. a table. black leaves this block alone:
# fmt: off
SIGNALS = [
    # raw name   unit      description
    ("v_x",      "km/h",   "longitudinal velocity"),
    ("a_x",      "m/s^2",  "longitudinal acceleration"),
    ("swa",      "deg",    "steering wheel angle"),
]
# fmt: on


# ---------------------------------------------------------------------------
# 7. Switching a check off: only on purpose, as narrow as possible, with the reason
# ---------------------------------------------------------------------------


def read_signal(name: str, unit: str, factor: float, offset: float, minimum: float, maximum: float) -> str:
    # pylint: disable=too-many-arguments,too-many-positional-arguments  # mirrors the signal table of the logger
    return f"{name} [{unit}] = raw * {factor} + {offset}, valid {minimum} .. {maximum}"


def main() -> None:
    print("1. names:        ", f([10.0, 30.0], 50), "==", speeds_above([10.0, 30.0], limit_kmh=50))

    print("2. types:        ", to_kmh(10.0), "<- a float, although the hint says int")
    try:
        mean_speed("120", 2)  # <- pyright: "Literal['120']" is not assignable to "float"
    except TypeError as error:
        print("   TypeError:    ", error, "<- pyright reports this without running the program")

    print("3. arguments:    ", describe_drive("A9", 2, 180, 160, 0.3, True))  # 2 h or 2 km? 0.3 what?
    drives = [
        Drive("A9", duration_h=2, distance_km=180, max_speed_kmh=160, max_accel_g=0.3, has_gps=True),
        Drive("B13", duration_h=0.5, distance_km=30, max_speed_kmh=100, max_accel_g=0.4, has_gps=False),
    ]
    print("   dataclass:    ", drives[0].describe())

    drive = find_drive(drives, "A8")
    try:
        print(drive.max_speed_kmh)  # <- pyright: "max_speed_kmh" is not a known attribute of "None"
    except AttributeError as error:
        print("4. optional:     ", "AttributeError:", error)
    if drive is None:  # after this check pyright knows: below, drive is a Drive
        print("   handled:       no drive A8")
    else:
        print("   handled:      ", drive.max_speed_kmh)

    print("5. bug:          ", add_sample_bad(1.0), add_sample_bad(2.0), "<- the second call still has the 1.0")
    print("   fixed:        ", add_sample(1.0), add_sample(2.0))

    print("6. black:        ", f"{wheel_speed(0.3, 600):.1f} m/s, signals: {[name for name, _, _ in SIGNALS]}")
    print("7. disabled:     ", read_signal("v_x", "km/h", 0.01, 0.0, 0.0, 300.0))


if __name__ == "__main__":
    main()
