"""Self registration: every reader subclass registers itself for its file format."""

from abc import ABC, abstractmethod
from pathlib import Path
import pandas as pd


class DataReader(ABC):
    """Base class of all readers."""

    _registry: dict[str, type["DataReader"]] = {}

    def __init_subclass__(cls) -> None:
        """Called by Python when a subclass is DEFINED: the subclass registers itself."""
        super().__init_subclass__()
        file_format = cls.__dict__.get("file_format")
        if file_format is None:
            raise TypeError(f"{cls.__name__} must define the class attribute file_format, e.g. '.csv'")
        DataReader._registry[file_format] = cls

    @classmethod
    def for_file(cls, file: Path) -> "DataReader":
        return DataReader._registry[file.suffix.lower()]()

    @abstractmethod
    def read(self, file: Path) -> pd.DataFrame:
        """Reads all rows of the file."""


class CsvDataReader(DataReader):
    """Reads a CSV file with a header line."""

    file_format = ".csv"

    def read(self, file: Path) -> pd.DataFrame:
        return pd.read_csv(file, encoding="utf-8")

FILE = Path(__file__).parents[1] / "data" / "002.csv"  # works from every working directory

reader = DataReader.for_file(FILE)  # the suffix chooses the reader
data = reader.read(FILE)
print(data.head())
