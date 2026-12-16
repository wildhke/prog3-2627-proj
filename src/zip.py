"""
German zip code module. Used to validate input signal and get city name by its zip code.
"""

import json
import urllib.request

API_URL = "https://openplzapi.org/de/Localities?postalCode="
DIGITS = "0123456789"
ZIP_LENGTH = 5


def validate_zip(zip_code: object) -> bool:
    """Returns true if zip_code is a valid German zip code, False otherwise.

    None means "no input" -> False. Any other type than str is a programming error -> TypeError.
    """

    if zip_code is None:
        return False

    if not isinstance(zip_code, str):
        raise TypeError(f"zip_code must be a str, got {type(zip_code).__name__}")

    if len(zip_code) != ZIP_LENGTH:
        return False

    if not all(character in DIGITS for character in zip_code):
        return False

    return True


def fetch_city(zip_code: str) -> str:
    """Fetches the city."""
    request = urllib.request.Request(API_URL + zip_code, headers={"accept": "text/json"})

    with urllib.request.urlopen(request, timeout=5) as response:
        localities = json.load(response)  # a list, e.g. [{"postalCode": "87435", "name": "Kempten (Allgäu)", ...}]
    if not localities:
        raise LookupError(f"No city found for {zip_code}")
    return localities[0]["name"]


def describe_zip(zip_code: str) -> str:
    """Fetches and formats the zip-city-combination."""
    return f"{zip_code} {fetch_city(zip_code)}"
