
from analyzer import analyze_password
import pytest

def test_analyze_password():
  # Password containing all character types
  assert analyze_password("Hello123!") == {
    "length": 9,
    "has_uppercase": True,
    "has_lowercase": True,
    "has_digit": True,
    "has_special": True
  }

  # Lowercase letters only (Unicode)
  assert analyze_password("parolă") == {
    "length": 6,
    "has_uppercase": False,
    "has_lowercase": True,
    "has_digit": False,
    "has_special": False
  }

  # Unicode uppercase, lowercase, digit and special character
  assert analyze_password("Ăbc٣!") == {
    "length": 5,
    "has_uppercase": True,
    "has_lowercase": True,
    "has_digit": True,
    "has_special": True
  }

  # Empty password
  assert analyze_password("") == {
    "length": 0,
    "has_uppercase": False,
    "has_lowercase": False,
    "has_digit": False,
    "has_special": False
  }

  # Digits only
  assert analyze_password("123456") == {
    "length": 6,
    "has_uppercase": False,
    "has_lowercase": False,
    "has_digit": True,
    "has_special": False
  }

  # Whitespace counts as a special character
  assert analyze_password("hello world") == {
    "length": 11,
    "has_uppercase": False,
    "has_lowercase": True,
    "has_digit": False,
    "has_special": True
  }


def test_analyze_password_raises_type_error_for_none():
  with pytest.raises(TypeError):
    analyze_password(None)

def test_analyze_password_raises_type_error_for_integer():
  with pytest.raises(TypeError):
    analyze_password(123)

def test_analyze_password_raises_type_error_for_float():
  with pytest.raises(TypeError):
    analyze_password(3.14)

def test_analyze_password_raises_type_error_for_bool():
  with pytest.raises(TypeError):
    analyze_password(True)

def test_analyze_password_raises_type_error_for_list():
  with pytest.raises(TypeError):
    analyze_password(["abc"])

def test_analyze_password_raises_type_error_for_tuple():
  with pytest.raises(TypeError):
    analyze_password(("abc",))

def test_analyze_password_raises_type_error_for_dictionary():
  with pytest.raises(TypeError):
    analyze_password({"password": "abc"})

def test_analyze_password_raises_type_error_for_bytes():
  with pytest.raises(TypeError):
    analyze_password(b"abc")


if __name__ == "__main__":
  test_analyze_password()
  print("All analyzer tests passed!")
