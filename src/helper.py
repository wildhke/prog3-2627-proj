"""This module holds all required helper functions to run the app."""

from pathlib import Path

from .config import DATA_DIRECTORY


def get_files_in_directory(file_format: str) -> list[Path]:
    return sorted(DATA_DIRECTORY.glob("*" + file_format))
