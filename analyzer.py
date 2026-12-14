"""Analyze Unicode password composition without estimating password strength.

Lengths count Python Unicode code points, not bytes or grapheme clusters.
Character categories follow Python's Unicode predicates; no normalization is
performed. Public input errors propagate to the caller. User-facing exception
handling is deferred to main.py; strength scoring is not implemented.
"""

def analyze_password(password):
  """Summarize length and the presence of Unicode character categories.

  Args:
    password (str): Text to analyze; must be an exact str instance.

  Returns:
    dict: Code-point length and boolean has_uppercase, has_lowercase,
      has_digit, and has_special flags. Special means not alphanumeric,
      including whitespace and combining marks. Empty input has length zero
      and all flags False.

  Raises:
    TypeError: If password is not a str, including str subclasses.

  Complexity:
    O(n) time and O(1) auxiliary space for n code points.
  """
  if type(password) != str:
    raise TypeError("Password must be a string")
  return {
    "length": len(password),
    "has_uppercase": any(c.isupper() for c in password),
    "has_lowercase": any(c.islower() for c in password),
    "has_digit": any(c.isdigit() for c in password),
    "has_special": any(not c.isalnum() for c in password)
  }



