from patterns import repeated_chars, get_sequence_direction, same_category, detect_sequences, detect_repeated_substrings, is_redundant_pattern, filter_redundant_patterns, detect_non_consecutive_repetitions
import pytest
import subprocess
import sys
from pathlib import Path

def test_import_patterns_produces_no_output():
  result = subprocess.run(
    [sys.executable, "-B", "-c", "import patterns"],
    cwd=Path(__file__).resolve().parent,
    capture_output=True,
    text=True,
    timeout=10
  )
  assert result.returncode == 0, result.stderr
  assert result.stdout == ""
  assert result.stderr == ""

class TestRepeatedChars:
      
  def test_no_repetitions(self):
    result = repeated_chars("abc")
    assert result == []

  def test_invalid_password_type(self):
    with pytest.raises(TypeError):
      repeated_chars(12345)

  def test_invalid_repetitions_type(self):
    with pytest.raises(TypeError):
      repeated_chars("abc", "abc")

  def test_invalid_repetitions_value(self):
    with pytest.raises(ValueError):
      repeated_chars("abc", 0)

  def test_returns_empty_list_if_password_is_empty(self):
    password = ""
    assert repeated_chars(password) == []

  def test_works_under_normal_circumstances(self):
    password = "aaaBBc"
    assert repeated_chars(password) == [
      {'type': 'repeated_char', 'value': 'aaa', 'start': 0, 'end': 3, 'length': 3}, 
      {'type': 'repeated_char', 'value': 'BB', 'start': 3, 'end': 5, 'length': 2}
      ]
  def test_returns_nothing_if_there_is_no_repetition(self):
    password = "abcd"
    assert repeated_chars(password) == []

  def test_respects_min_repetitions_amount(self):
    password = "aaaBBcDd"
    assert repeated_chars(password, 3) == [
      {'type': 'repeated_char', 'value': 'aaa', 'start': 0, 'end': 3, 'length': 3}
    ]  

  def test_works_with_number_repetition(self):
    password = "111Aavb"
    assert repeated_chars(password) == [
      {'type': 'repeated_char', 'value': '111', 'start': 0, 'end': 3, 'length': 3}
    ]

  def test_works_when_group_at_end(self):
    password = "abcdddd"
    assert repeated_chars(password) == [
      {'type': 'repeated_char', 'value': 'dddd', 'start': 3, 'end': 7, 'length': 4}
    ]

  def test_returns_nothing_when_only_one_char(self):
    password = "a"
    assert repeated_chars(password) == []

  def test_works_when_the_password_is_the_group(self):
    password = "aaa"
    assert repeated_chars(password) == [
      {'type': 'repeated_char', 'value': 'aaa', 'start': 0, 'end': 3, 'length': 3}
    ]

  def test_raises_error_when_repetitions_is_bool(self):
    with pytest.raises(TypeError):
      repeated_chars("adawa", True)

  def test_works_with_special_chars(self):
    password = "ăă😊😊"
    assert repeated_chars(password) == [
      {'type': 'repeated_char', 'value': 'ăă', 'start': 0, 'end': 2, 'length': 2},
      {'type': 'repeated_char', 'value': '😊😊', 'start': 2, 'end': 4, 'length': 2},
    ]

class TestSeqDirection:

  def test_invalid_when_char1_is_not_a_str(self):
    with pytest.raises(TypeError):
      get_sequence_direction(1, "a")

  def test_invalid_when_char2_is_not_a_str(self):
    with pytest.raises(TypeError):
      get_sequence_direction("1", 2)

  def test_invalid_when_char1_is_empty(self):
    with pytest.raises(ValueError):
      get_sequence_direction("", "2")

  def test_invalid_when_char2_is_empty(self):
    with pytest.raises(ValueError):
      get_sequence_direction("1", "")
      
  def test_invalid_when_char1_is_invalid(self):
    with pytest.raises(ValueError):
      get_sequence_direction("ab", "a")

  def test_invalid_when_char2_is_invalid(self):
    with pytest.raises(ValueError):
      get_sequence_direction("a", "ab")

  def test_returns_1_when_seq_is_ascending(self):
    assert get_sequence_direction("a", "b") == 1

  def test_returns_1_when_seq_is_ascending_case_insensitive(self):
    assert get_sequence_direction("a", "B") == 1

  def test_returns_1_when_seq_is_ascending_numbers(self):
    assert get_sequence_direction("1", "2") == 1

  def test_returns_negative_1_when_seq_is_descending(self):
    assert get_sequence_direction("b", "a") == -1

  def test_returns_negative_1_when_seq_is_descending_case_insensitive(self):
    assert get_sequence_direction("B", "a") == -1

  def test_returns_negative_1_when_seq_is_descending_numbers(self):
    assert get_sequence_direction("2", "1") == -1

  def test_returns_0_when_there_is_no_order(self):
    assert get_sequence_direction("a", "C") == 0

  def test_returns_0_if_ordered_but_not_from_same_category(self):
    assert get_sequence_direction("9", ":") == 0

  def test_does_not_allow_restart_of_alphabet(self):
    assert get_sequence_direction("z", "a") == 0

  def test_does_not_include_outside_ASCII_chars(self):
    assert get_sequence_direction("é", "ê") == 0

  def test_does_not_include_same_chars(self):
    assert get_sequence_direction("a", "A") == 0

  def test_returns_0_when_second_char_is_dotted_capital_i(self):
    assert get_sequence_direction("h", "İ") == 0

  def test_returns_0_when_first_char_is_dotted_capital_i(self):
    assert get_sequence_direction("İ", "j") == 0

  def test_returns_0_when_second_char_is_kelvin_sign(self):
    assert get_sequence_direction("j", "K") == 0

  def test_returns_0_when_first_char_is_kelvin_sign(self):
    assert get_sequence_direction("K", "l") == 0

class TestSameCategory:
  def test_returns_true_if_both_are_letters(self):
    assert same_category("a", "B") is True

  def test_returns_true_if_both_are_numbers(self):
    assert same_category("1", "3") is True

  def test_returns_false_if_not_from_same_category(self):
    assert same_category("1", "B") is False

  def test_0_is_admitted_in_numbers(self):
    assert same_category("0", "9") is True
    assert same_category("9", "0") is True

  def test_returns_false_for_ascii_letter_and_dotted_capital_i(self):
    assert same_category("h", "İ") is False

  def test_returns_false_for_ascii_letter_and_kelvin_sign(self):
    assert same_category("j", "K") is False

  def test_returns_false_for_arabic_indic_digits(self):
    assert same_category("١", "٢") is False

  def test_returns_false_for_two_dotted_capital_i_chars(self):
    assert same_category("İ", "İ") is False

class TestDetectSequences:

  def test_invalid_if_password_isnt_str(self):
    with pytest.raises(TypeError):
      detect_sequences(1234)

  def test_invalid_if_min_len_is_not_a_number(self):
    with pytest.raises(TypeError):
      detect_sequences("Avc", "bac")

  def test_is_invalid_if_min_len_is_below_3(self):
    with pytest.raises(ValueError):
      detect_sequences("abc", 2)

  def test_returns_empty_list_if_password_is_empty(self):
    assert detect_sequences("") == []

  def test_no_sequences(self):
    result = detect_sequences("aaa")
    assert result == []

  def test_works_under_normal_circumstances(self):
    password = "abcX9876"
    assert detect_sequences(password) == [
      {'type': 'ascending_sequence', 'value': 'abc', 'start': 0, 'end': 3, 'length': 3},
      {'type': 'descending_sequence', 'value': '9876', 'start': 4, 'end': 8, 'length': 4}
    ]

  def test_returns_nothing_if_there_is_no_sequence(self):
    password = "a1b2c3"
    assert detect_sequences(password) == []

  def test_respects_min_len_amount(self):
    password = "abcX1234"
    assert detect_sequences(password, 4) == [
      {'type': 'ascending_sequence', 'value': '1234', 'start': 4, 'end': 8, 'length': 4}
    ]

  def test_works_with_number_sequence(self):
    password = "123Aavb"
    assert detect_sequences(password) == [
      {'type': 'ascending_sequence', 'value': '123', 'start': 0, 'end': 3, 'length': 3}
    ]

  def test_works_when_sequence_at_end(self):
    password = "xyzwxyz"
    assert detect_sequences(password) == [
      {'type': 'ascending_sequence', 'value': 'xyz', 'start': 0, 'end': 3, 'length': 3},
      {'type': 'ascending_sequence', 'value': 'wxyz', 'start': 3, 'end': 7, 'length': 4}
    ]

  def test_returns_nothing_when_only_one_char(self):
    password = "a"
    assert detect_sequences(password) == []

  def test_works_when_the_password_is_the_sequence(self):
    password = "abc"
    assert detect_sequences(password) == [
      {'type': 'ascending_sequence', 'value': 'abc', 'start': 0, 'end': 3, 'length': 3}
    ]

  def test_raises_error_when_min_len_is_bool(self):
    with pytest.raises(TypeError):
      detect_sequences("adawa", True)

  def test_works_well_with_descending_sequences(self):
    password = "CbA4324"
    assert detect_sequences(password) == [
      {'type': 'descending_sequence', 'value': 'CbA', 'start': 0, 'end': 3, 'length': 3},
      {'type': 'descending_sequence', 'value': '432', 'start': 3, 'end': 6, 'length': 3}
    ]

  def test_works_when_the_same_char_is_in_two_sequences(self):
    password = "abcdCBA"
    assert detect_sequences(password) == [
      {'type': 'ascending_sequence', 'value': 'abcd', 'start': 0, 'end': 4, 'length': 4},
      {'type': 'descending_sequence', 'value': 'dCBA', 'start': 3, 'end': 7, 'length': 4}
    ]

  def test_returns_empty_list_for_sequence_with_dotted_capital_i(self):
    assert detect_sequences("hİj") == []

  def test_returns_empty_list_for_sequence_with_kelvin_sign(self):
    assert detect_sequences("jKl") == []

  def test_returns_empty_list_for_arabic_indic_digit_sequence(self):
    assert detect_sequences("١٢٣") == []

  def test_detects_sequences_separated_by_dotted_capital_i(self):
    assert detect_sequences("abcİ123") == [
      {'type': 'ascending_sequence', 'value': 'abc', 'start': 0, 'end': 3, 'length': 3},
      {'type': 'ascending_sequence', 'value': '123', 'start': 4, 'end': 7, 'length': 3}
    ]

  def test_detects_sequences_separated_by_kelvin_sign(self):
    assert detect_sequences("abcKxyz") == [
      {'type': 'ascending_sequence', 'value': 'abc', 'start': 0, 'end': 3, 'length': 3},
      {'type': 'ascending_sequence', 'value': 'xyz', 'start': 4, 'end': 7, 'length': 3}
    ]

class TestRepeatedSubstring:
  def test_detects_repeated_substring(self):
    password = "aacaac"
    assert detect_repeated_substrings(password) == [
      {'type': 'repeated_substring', 'value': 'aac', 'start': 0, 'end': 6, 'length': 6, 'repetitions': 2}
    ]
  def test_detects_smallest_repeating_pattern(self):
    password = "abababab"
    assert detect_repeated_substrings(password) == [
      {'type': 'repeated_substring', 'value': 'ab', 'start': 0, 'end': 8, 'length': 8, 'repetitions': 4}
    ]
  def test_detects_overlapping_repeated_patterns(self):
    password = "abababcabcabc"
    assert detect_repeated_substrings(password) == [
      {'type': 'repeated_substring', 'value': 'ab', 'start': 0, 'end': 6, 'length': 6, 'repetitions': 3},
      {'type': 'repeated_substring', 'value': 'abc', 'start': 4, 'end': 13, 'length': 9, 'repetitions': 3}
    ]
  def test_detects_longest_repetition_with_smallest_pattern(self):
    password = "aabaab"
    assert detect_repeated_substrings(password) == [
      {"type": "repeated_substring", "value": "aab", "start": 0, "end": 6, "length": 6, "repetitions": 2}
    ]
  def test_invalid_if_min_is_not_int(self):
    with pytest.raises(TypeError):
      assert detect_repeated_substrings("dax", "da")

  def test_invalid_if_password_is_not_string(self):
    with pytest.raises(TypeError):
      assert detect_repeated_substrings(112)

  def test_invalid_if_min_is_invalid(self):
    with pytest.raises(ValueError):
      assert detect_repeated_substrings("ada", 0)

  def test_acts_right_with_empty_password(self):
    assert detect_repeated_substrings("") == []

class TesteIsRedundantPattern:
  def test_redundant_same_pattern(self):
    sequences = [{"value": "ab", "start": 0, "end": 8}]
    candidate = {"value": "ab", "start": 2, "end": 8}
    assert is_redundant_pattern(candidate, sequences) is True

  def test_redundant_shifted_pattern(self):
    sequences = [{"value": "ab", "start": 0, "end": 8}]
    candidate = {"value": "ba", "start": 1, "end": 7}
    assert is_redundant_pattern(candidate, sequences) is True

  def test_overlapping_patterns_are_not_redundant(self):
    sequences = [{"value": "ab", "start": 0, "end": 6}]
    candidate = {"value": "abc", "start": 4, "end": 13}
    assert is_redundant_pattern(candidate, sequences) is False

  def test_separate_patterns_are_not_redundant(self):
    sequences = [{"value": "ab", "start": 0, "end": 4}]
    candidate = {"value": "ab", "start": 5, "end": 9}
    assert is_redundant_pattern(candidate, sequences) is False

  def test_empty_sequences(self):
    candidate = {"value": "ab", "start": 0, "end": 4}
    assert is_redundant_pattern(candidate, []) is False

class TestFilterRedundantPatterns:

  def test_empty_input(self):
    assert filter_redundant_patterns({}) == {}

  def test_single_pattern(self):
    repetitions = {"abc": {0, 4}}
    assert filter_redundant_patterns(repetitions) == {
      "abc": {0, 4}
    }

  def test_fully_redundant_pattern(self):
    repetitions = {
      "abc": {0, 4},
      "ab": {0, 4}
    }
    assert filter_redundant_patterns(repetitions) == {
      "abc": {0, 4}
    }

  def test_partially_redundant_pattern(self):
    repetitions = {
      "abc": {0, 7},
      "ab": {0, 4, 7}
    }
    assert filter_redundant_patterns(repetitions) == {
      "abc": {0, 7},
      "ab": {0, 4, 7}
    }

  def test_multiple_redundant_patterns(self):
    repetitions = {
      "abcd": {0, 5},
      "abc": {0, 5},
      "bcd": {1, 6},
      "ab": {0, 5},
      "bc": {1, 6},
      "cd": {2, 7}
    }
    assert filter_redundant_patterns(repetitions) == {
      "abcd": {0, 5}
    }

  def test_independent_patterns_of_same_length(self):
    repetitions = {
      "abc": {0, 4},
      "xyz": {8, 12}
    }
    assert filter_redundant_patterns(repetitions) == {
      "abc": {0, 4},
      "xyz": {8, 12}
    }

  def test_independent_patterns_of_different_lengths(self):
    repetitions = {
      "abcd": {0, 5},
      "xy": {10, 13}
    }
    assert filter_redundant_patterns(repetitions) == {
      "abcd": {0, 5},
      "xy": {10, 13}
    }

  def test_overlapping_patterns_are_not_fully_redundant(self):
    repetitions = {
      "abc": {0, 5},
      "cd": {2, 7}
    }
    assert filter_redundant_patterns(repetitions) == {
      "abc": {0, 5},
      "cd": {2, 7}
    }

  def test_partial_redundancy_across_multiple_lengths(self):
    repetitions = {
      "abcd": {0, 9},
      "abc": {0, 5, 9},
      "bcd": {1, 10},
      "ab": {0, 5, 9},
      "bc": {1, 6, 10},
      "cd": {2, 11}
    }
    assert filter_redundant_patterns(repetitions) == {
      "abcd": {0, 9},
      "abc": {0, 5, 9}
    }

  def test_does_not_modify_original_input(self):
    repetitions = {
      "abc": {0, 4},
      "ab": {0, 4}
    }

    filter_redundant_patterns(repetitions)

    assert repetitions == {
      "abc": {0, 4},
      "ab": {0, 4}
    }

class TestDetectNonConsecutiveRepetitions:

  def test_invalid_password_type(self):
    with pytest.raises(TypeError):
      detect_non_consecutive_repetitions(12345)

  def test_invalid_password_type_none(self):
    with pytest.raises(TypeError):
      detect_non_consecutive_repetitions(None)

  def test_invalid_min_len_type(self):
    with pytest.raises(TypeError):
      detect_non_consecutive_repetitions("abcXabc", "2")

  def test_invalid_min_len_float(self):
    with pytest.raises(TypeError):
      detect_non_consecutive_repetitions("abcXabc", 2.5)

  def test_invalid_min_len_bool(self):
    with pytest.raises(TypeError):
      detect_non_consecutive_repetitions("abcXabc", True)

  def test_invalid_min_len_value(self):
    with pytest.raises(ValueError):
      detect_non_consecutive_repetitions("abcXabc", 1)

  def test_invalid_min_len_zero(self):
    with pytest.raises(ValueError):
      detect_non_consecutive_repetitions("abcXabc", 0)

  def test_invalid_min_len_negative(self):
    with pytest.raises(ValueError):
      detect_non_consecutive_repetitions("abcXabc", -2)

  def test_empty_password(self):
    assert detect_non_consecutive_repetitions("") == []

  def test_single_character(self):
    assert detect_non_consecutive_repetitions("a") == []

  def test_password_below_minimum_length(self):
    assert detect_non_consecutive_repetitions("abab") == []

  def test_no_repeated_patterns(self):
    assert detect_non_consecutive_repetitions("abcdef") == []

  def test_minimum_valid_password_length(self):
    assert detect_non_consecutive_repetitions("abXab") == [
      {"pattern": "ab", "positions": [0, 3]}
    ]

  def test_simple_non_consecutive_repetition(self):
    assert detect_non_consecutive_repetitions("abcXabc") == [
      {"pattern": "abc", "positions": [0, 4]}
    ]

  def test_longer_repeated_pattern(self):
    assert detect_non_consecutive_repetitions("hello123hello") == [
      {"pattern": "hello", "positions": [0, 8]}
    ]

  def test_three_occurrences(self):
    assert detect_non_consecutive_repetitions("abXabYab") == [
      {"pattern": "ab", "positions": [0, 3, 6]}
    ]

  def test_four_occurrences(self):
    assert detect_non_consecutive_repetitions("abXabYabZab") == [
      {"pattern": "ab", "positions": [0, 3, 6, 9]}
    ]

  def test_pattern_does_not_start_at_zero(self):
    assert detect_non_consecutive_repetitions("ZabcXabc") == [
      {"pattern": "abc", "positions": [1, 5]}
    ]

  def test_pattern_does_not_end_at_password_end(self):
    assert detect_non_consecutive_repetitions("abcXabcZ") == [
      {"pattern": "abc", "positions": [0, 4]}
    ]

  def test_pattern_inside_password(self):
    assert detect_non_consecutive_repetitions("ZabcXabcY") == [
      {"pattern": "abc", "positions": [1, 5]}
    ]

  def test_removes_fully_redundant_patterns(self):
    assert detect_non_consecutive_repetitions("abcdXabcd") == [
      {"pattern": "abcd", "positions": [0, 5]}
    ]

  def test_preserves_partially_redundant_patterns(self):
    assert detect_non_consecutive_repetitions("abcdXabcYabcd") == [
      {"pattern": "abcd", "positions": [0, 9]},
      {"pattern": "abc", "positions": [0, 5, 9]}
    ]

  def test_preserves_additional_shorter_occurrences(self):
    assert detect_non_consecutive_repetitions("abcXabYabc") == [
      {"pattern": "abc", "positions": [0, 7]},
      {"pattern": "ab", "positions": [0, 4, 7]}
    ]

  def test_removes_redundancy_with_multiple_occurrences(self):
    assert detect_non_consecutive_repetitions("abcXabcYabc") == [
      {"pattern": "abc", "positions": [0, 4, 8]}
    ]

  def test_independent_repeated_patterns(self):
    assert detect_non_consecutive_repetitions("abcXabcYdefZdef") == [
      {"pattern": "abc", "positions": [0, 4]},
      {"pattern": "def", "positions": [8, 12]}
    ]

  def test_overlapping_or_adjacent_occurrences_only(self):
    assert detect_non_consecutive_repetitions("ababa") == []

  def test_consecutive_pattern_with_non_consecutive_substrings(self):
    assert detect_non_consecutive_repetitions("abcabc") == [
      {"pattern": "ab", "positions": [0, 3]},
      {"pattern": "bc", "positions": [1, 4]}
    ]

  def test_consecutive_and_non_consecutive_occurrences(self):
    assert detect_non_consecutive_repetitions("abcabcXabc") == [
      {"pattern": "abc", "positions": [0, 3, 7]}
    ]

  def test_unicode_characters(self):
    assert detect_non_consecutive_repetitions("șțXșț") == [
      {"pattern": "șț", "positions": [0, 3]}
    ]

  def test_emoji_characters(self):
    assert detect_non_consecutive_repetitions("😀🔥X😀🔥") == [
      {"pattern": "😀🔥", "positions": [0, 3]}
    ]

  def test_numeric_patterns(self):
    assert detect_non_consecutive_repetitions("123X123") == [
      {"pattern": "123", "positions": [0, 4]}
    ]

  def test_special_characters(self):
    assert detect_non_consecutive_repetitions("!@X!@") == [
      {"pattern": "!@", "positions": [0, 3]}
    ]

  def test_whitespace_separator(self):
    assert detect_non_consecutive_repetitions("abc abc") == [
      {"pattern": "abc", "positions": [0, 4]}
    ]

  def test_case_sensitive_matching(self):
    assert detect_non_consecutive_repetitions("abcXABC") == []

  def test_custom_min_len(self):
    assert detect_non_consecutive_repetitions("abcXabc", 3) == [
      {"pattern": "abc", "positions": [0, 4]}
    ]

  def test_pattern_below_requested_min_len(self):
    assert detect_non_consecutive_repetitions("abcXabc", 4) == []

  def test_min_len_excludes_shorter_patterns(self):
    assert detect_non_consecutive_repetitions("abcXabYabc", 3) == [
      {"pattern": "abc", "positions": [0, 7]}
    ]

  def test_min_len_greater_than_password_length(self):
    assert detect_non_consecutive_repetitions("abc", 10) == []

  def test_positions_are_sorted_and_unique(self):
    result = detect_non_consecutive_repetitions("abcXabcYabcZabc")

    assert result == [
      {"pattern": "abc", "positions": [0, 4, 8, 12]}
    ]
