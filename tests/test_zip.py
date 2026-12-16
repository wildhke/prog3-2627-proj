# pylint: disable=missing-class-docstring
"""Tests for src/zip.py: the validation of zip codes and the city lookup.

The tests replaces API calls with a Mock:
- Mock: An object that pretends to be something else. It returns what we tell it should return.

- patch puts the Mock in place of the real function, only while the test runs. Afterwards the real function is back in
place. Patch the name where it is used. This is important. For instance: "src.zip.fetch_city".
"""

import io
import json
import unittest
from unittest.mock import Mock, patch

from src.zip import describe_zip, fetch_city, validate_zip

VALID_ZIP: str = "87435"


class TestValidInputDataType(unittest.TestCase):
    """Accepts only string as input format."""

    def test_raises_typeerror_int(self):
        with self.assertRaises(TypeError):
            validate_zip(87435)


class TestValidZips(unittest.TestCase):
    """Values that must be accepted."""

    def test_typical_zip(self) -> None:
        self.assertTrue(validate_zip(VALID_ZIP))

    def test_leading_zero_is_kept(self) -> None:
        self.assertTrue(validate_zip("01067"))

    def test_smallest_zip(self) -> None:
        self.assertTrue(validate_zip("00000"))

    def test_largest_zip(self) -> None:
        self.assertTrue(validate_zip("99999"))


class TestLength(unittest.TestCase):
    """Exactly 5 characters."""

    def test_empty(self) -> None:
        self.assertFalse(validate_zip(""))

    def test_too_short(self) -> None:
        self.assertFalse(validate_zip("8743"))

    def test_too_long(self) -> None:
        self.assertFalse(validate_zip("874355"))


class TestDigitsOnly(unittest.TestCase):
    """Every character is one of 0-9."""

    def test_letter(self) -> None:
        self.assertFalse(validate_zip("8743a"))

    def test_dot(self) -> None:
        self.assertFalse(validate_zip("87.43"))

    def test_hyphen(self) -> None:
        self.assertFalse(validate_zip("87-43"))

    def test_leading_space(self) -> None:
        self.assertFalse(validate_zip(" 8743"))

    def test_trailing_space(self) -> None:
        self.assertFalse(validate_zip("8743 "))

    def test_space_inside(self) -> None:
        self.assertFalse(validate_zip("87 43"))

    def test_newline(self) -> None:
        self.assertFalse(validate_zip("8743\n"))

    def test_plus_sign(self) -> None:
        self.assertFalse(validate_zip("+8743"))  # int("+8743") -> 8743

    def test_minus_sign(self) -> None:
        self.assertFalse(validate_zip("-8743"))  # int("-8743") -> -8743

    def test_underscore(self) -> None:
        self.assertFalse(validate_zip("8_743"))  # int("8_743") -> 8743

    # str.isdigit() accepts the next three: they are digits in Unicode, but not 0-9

    def test_arabic_indic_digits(self) -> None:
        self.assertFalse(validate_zip("١٢٣٤٥"))  # int("١٢٣٤٥") -> 12345

    def test_full_width_digits(self) -> None:
        self.assertFalse(validate_zip("８７４３５"))  # int("８７４３５") -> 87435

    def test_superscript_digit(self) -> None:
        self.assertFalse(validate_zip("8743²"))


class TestType(unittest.TestCase):
    """Only str is accepted, every other type is not a zip code."""

    def test_int(self) -> None:
        with self.assertRaises(TypeError):
            validate_zip(87435)

    def test_float(self) -> None:
        with self.assertRaises(TypeError):
            validate_zip(87435.0)

    def test_none(self) -> None:
        self.assertFalse(validate_zip(None))

    def test_bool(self) -> None:
        with self.assertRaises(TypeError):
            validate_zip(True)

    def test_bytes(self) -> None:
        with self.assertRaises(TypeError):
            validate_zip(b"87435")

    def test_list_of_digits(self) -> None:
        with self.assertRaises(TypeError):
            validate_zip([VALID_ZIP])


class TestMock(unittest.TestCase):
    def test_mock_returns_what_we_tell_it(self) -> None:
        fake_fetch_city = Mock(return_value="Kempten")
        self.assertEqual(fake_fetch_city(VALID_ZIP), "Kempten")

    def test_mock_remembers_its_calls(self) -> None:
        fake_fetch_city = Mock(return_value="Kempten")
        fake_fetch_city(VALID_ZIP)
        fake_fetch_city.assert_called_once_with(VALID_ZIP)


class TestDescribeZip(unittest.TestCase):
    """patch replaces fetch_city with a Mock: no internet, always the same answer.
    Before each test run, @patch does three things:

    1. Creates a Mock: internally it builds a MagicMock, a subclass of Mock, with return_value="Kempten". Every keyword
    after the target name is passed on to the Mock.
    2. Swaps it in: it replaces src.zip.fetch_city with this Mock.
    3. Passes it in: it calls your test method with the Mock as an extra argument, after self.

    After the test, the real fetch_city is restored, even if the test fails.

    fake_fetch_city is just the parameter name. You could call it mock or x; it's always the Mock that patch created.
    """

    @patch("src.zip.fetch_city", return_value="Kempten")
    def test_zip_and_city(self, fake_fetch_city: Mock) -> None:
        self.assertEqual(describe_zip(VALID_ZIP), "87435 Kempten")
        fake_fetch_city.assert_called_once_with(VALID_ZIP)

    @patch("src.zip.fetch_city", side_effect=TimeoutError)
    def test_server_does_not_answer(self, _fake_fetch_city: Mock) -> None:
        with self.assertRaises(TimeoutError):  # side_effect: the Mock raises instead of returning
            describe_zip(VALID_ZIP)


class TestFetchCity(unittest.TestCase):
    """One level deeper: patch urlopen, the answer of the server is a fake file."""

    @patch("src.zip.urllib.request.urlopen")
    def test_city_is_read_from_the_answer(self, fake_urlopen: Mock) -> None:
        answer = [{"postalCode": VALID_ZIP, "name": "Kempten (Allgäu)"}]
        fake_urlopen.return_value = io.BytesIO(json.dumps(answer).encode())  # json.dumps writes valid JSON
        self.assertEqual(fetch_city(VALID_ZIP), "Kempten (Allgäu)")

    @patch("src.zip.urllib.request.urlopen")
    def test_unknown_zip_raises(self, fake_urlopen: Mock) -> None:
        fake_urlopen.return_value = io.BytesIO(b"[]")  # the API answers an unknown zip code with an empty list
        with self.assertRaises(LookupError):
            fetch_city("00999")


if __name__ == "__main__":
    unittest.main()
