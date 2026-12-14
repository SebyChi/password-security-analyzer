"""Detect character runs, ASCII sequences, and repeated substrings.

Lengths and positions count Python Unicode code points. All pattern intervals
use an inclusive start and exclusive end. Matching is exact and case-sensitive
except for ASCII letter sequences, which ignore case. No Unicode normalization
is performed. Returned values contain input substrings and should be treated as
potentially sensitive.

Public detectors validate arguments and propagate exceptions to callers;
internal helpers rely on documented preconditions. User-facing exception
handling is deferred to main.py. Cross-detector redundancy filtering and
password strength scoring are not implemented.

Complexities below exclude returned data from auxiliary space and include
Python string slicing costs. Bounds are upper bounds unless stated otherwise.
"""

def repeated_chars(password, min_repetitions = 2):
  """Find maximal runs of identical code points meeting a minimum length.

  Args:
    password (str): Text to inspect; must be an exact str instance.
    min_repetitions (int): Minimum run length, at least 2; bool is rejected.

  Returns:
    list[dict]: Runs in input order, each with type 'repeated_char', value
      (the full run), start, end, and length. Empty input returns [].

  Raises:
    TypeError: If password is not exactly str or min_repetitions is not
      exactly int.
    ValueError: If min_repetitions is below 2.

  Complexity:
    O(n) time and O(1) auxiliary space for n code points; output uses O(n)
    space including copied run values.
  """
  if type(password) != str:
    raise TypeError("Password is invalid")
  if type(min_repetitions) != int:
    raise TypeError("Please input a number")
  if min_repetitions < 2:
    raise ValueError("No numbers below 2")
  repetitions = []
  if not password:
    return repetitions
  start = 0
  end = 1
  while start < len(password):
    while end <= len(password)-1 and password[start] == password[end]:
      end+=1
    if end-start >= min_repetitions:
      repetitions.append({"type" : "repeated_char", "value" : password[start:end], "start": start, "end" : end, "length" : end-start})
    start = end
    end+=1
  return repetitions

def same_category(char1, char2):
  """Check whether two characters are both ASCII letters or both ASCII digits.

  This internal helper assumes both arguments are single-character strings;
  it does not validate these preconditions. Letter case is ignored.

  Args:
    char1 (str): First single-character string.
    char2 (str): Second single-character string.

  Returns:
    bool: True for a shared supported category; False for all other pairs,
      including identical non-ASCII characters.

  Complexity:
    O(1) time and auxiliary space under the stated preconditions.
  """
  # Guard before lower(): some Unicode case mappings expand or become ASCII.
  if not char1.isascii() or not char2.isascii():
    return False
  if 'a' <= char1.lower() <= 'z' and 'a' <= char2.lower() <= 'z':
    return True
  if '0' <= char1 <= '9' and '0' <= char2 <= '9':
    return True
  return False

def get_sequence_direction(char1, char2):
  """Determine adjacency within ASCII letters or digits, ignoring letter case.

  Args:
    char1 (str): First character; must be an exact str instance of length 1.
    char2 (str): Second character; must be an exact str instance of length 1.

  Returns:
    int: 1 for ascending adjacency, -1 for descending adjacency, or 0
      otherwise. Non-ASCII characters, category changes, equal characters,
      and alphabet or digit wraparound do not form sequences.

  Raises:
    TypeError: If either argument is not exactly str.
    ValueError: If either string does not contain exactly one code point.

  Complexity:
    O(1) time and auxiliary space for valid single-character inputs.
  """
  if type(char1) != str:
    raise TypeError("Not a character")
  if type(char2) != str:
    raise TypeError("Not a character")
  if len(char1) != 1:
    raise ValueError("Invalid character1")
  if len(char2) != 1:
    raise ValueError("Invalid character2")
  if not same_category(char1, char2):
    return 0
  direction = ord(char1.lower()) - ord(char2.lower())
  if abs(direction) == 1:
    return -direction
  return 0

def detect_sequences(password, min_len = 3):
  """Find maximal ascending or descending ASCII sequences.

  Args:
    password (str): Text to inspect; must be an exact str instance.
    min_len (int): Minimum sequence length, at least 3; bool is rejected.

  Returns:
    list[dict]: Sequences in input order with type 'ascending_sequence' or
      'descending_sequence', original-case value, start, end, and length.
      Non-ASCII characters break sequences. Empty input returns [].
      A turning character may belong to both adjacent sequences.

  Raises:
    TypeError: If password is not exactly str or min_len is not exactly int.
    ValueError: If min_len is below 3.

  Complexity:
    O(n) time and O(1) auxiliary space for n code points; output uses O(n)
    space including copied sequence values.
  """
  if type(password) != str:
    raise TypeError("Password is invalid")
  if type(min_len) != int:
    raise TypeError("Please input a number")
  if min_len < 3:
    raise ValueError("No numbers below 3")
  sequences = []
  if not password:
    return sequences  
  start = 0
  end = 1
  while start < len(password) and end < len(password):
    c = get_sequence_direction(password[start], password[end])
    while c!=0 and end<len(password)-1 and c == get_sequence_direction(password[end], password[end+1]) :
      end+=1
    if end-start+1 >= min_len:
      if c==1:
        sequences.append({"type" : "ascending_sequence", "value" : password[start:end+1], "start" : start, "end" : end+1, "length" : end-start+1})
      else:
        sequences.append({"type" : "descending_sequence", "value" : password[start:end+1], "start" : start, "end" : end+1, "length" : end-start+1})
    # Reuse the turning point so a direction change can start a new sequence.
    start = end
    end = end+1
  return sequences

def detect_repeated_substrings(password, min_length=2):
  """Find consecutive repetitions using the first qualifying period per start.

  Period lengths are tried in ascending order. Once a period repeats at least
  twice, longer periods at that start are skipped, even if the candidate is
  discarded because its interval is contained in an accepted interval.

  Args:
    password (str): Text to inspect; must be an exact str instance.
    min_length (int): Minimum period length, at least 2; bool is rejected.

  Returns:
    list[dict]: Accepted patterns in start order, each with type
      'repeated_substring', value (one period), start, end, length (the full
      repeated span), and repetitions (the number of consecutive copies).
      Empty input returns []. Overlaps without full containment may remain.

  Raises:
    TypeError: If password is not exactly str or min_length is not exactly int.
    ValueError: If min_length is below 2.

  Complexity:
    For n code points, O(n^3) time: O(n^2) start/period pairs each compare
    or copy at most O(n)
    characters; containment checks add at most O(n^2). Temporary slices use
    O(n) auxiliary space. At most n results use O(n^2) output space.
  """
  if type(password) != str:
    raise TypeError("Password is invalid")
  if type(min_length) != int:
    raise TypeError("Minimum length must be an integer")
  if min_length < 2:
    raise ValueError("Minimum length must be at least 2")

  sequences = []
  start = 0

  while start < len(password):
    max_size = (len(password) - start) // 2
    for size in range(min_length, max_size + 1):
      pattern = password[start:start + size]
      repetitions = 1
      while start + (repetitions + 1) * size <= len(password):
        next_block = password[
          start + repetitions * size:
          start + (repetitions + 1) * size
        ]
        if pattern != next_block:
          break
        repetitions += 1
      if repetitions >= 2:
        end = start + repetitions * size
        candidate = {
          "type": "repeated_substring",
          "value": pattern,
          "start": start,
          "end": end,
          "length": repetitions * size,
          "repetitions": repetitions
        }

        if not is_redundant_pattern(candidate, sequences):
          sequences.append(candidate)
        # Preserve first-period selection even when containment rejects it.
        break
    start+=1
  return sequences
 
def is_redundant_pattern(candidate, sequences):
  """Check whether an existing interval fully contains a candidate interval.

  This internal helper assumes valid comparable start/end coordinates.
  Pattern values and types are deliberately not compared.

  Args:
    candidate (dict): Candidate with inclusive start and exclusive end.
    sequences (list[dict]): Existing intervals with start and end keys.

  Returns:
    bool: True if any existing interval contains the candidate, including
      equal intervals; False for an empty list or partial overlaps only.

  Complexity:
    O(m) time for m existing intervals and O(1) auxiliary space.
  """
  for sequence in sequences:
    if (
      sequence["start"] <= candidate["start"]
      and sequence["end"] >= candidate["end"]
    ):
      return True

  return False

def detect_non_consecutive_repetitions(password, min_len = 2):
  """Find exact repeated substrings with a gap between qualifying occurrences.

  Each matched pair must have at least one separating code point. Positions
  are aggregated across qualifying pairs, so the final position list can also
  contain adjacent or overlapping occurrences from different pairs.

  Args:
    password (str): Text to inspect; must be an exact str instance.
    min_len (int): Minimum pattern length, at least 2; bool is rejected.

  Returns:
    list[dict]: Entries with pattern (the repeated substring) and positions
      (sorted unique qualifying start offsets). Patterns are considered by
      descending length and filtered by interval containment. A retained
      pattern keeps all its positions, including individually contained ones.
      Empty or too-short input returns [].

  Raises:
    TypeError: If password is not exactly str or min_len is not exactly int.
    ValueError: If min_len is below 2.

  Complexity:
    For n code points and R stored pattern-position pairs, search takes
    O(n^4) time including substring copies and comparisons. Filtering adds
    O(R^2), and sorting positions adds O(R log n). These bounds assume
    expected constant-time dictionary/set access apart from string hashing.
    Stored pattern strings use at most O(n^3) space, and positions and
    filtering records use O(R) auxiliary space, excluding returned data.
  """
  if type(password)!=str:
    raise TypeError("Password must be a string")
  if type(min_len)!=int:
    raise TypeError("Min length must be an integer")
  if min_len < 2:
    raise ValueError("Min length can't be lower than 2")
  non_consecutive_repetitions = []
  if len(password)<2*min_len+1:
    return non_consecutive_repetitions
  max_len = (len(password)-1)//2
  repetitions = {}
  for length in range(max_len, min_len-1,-1):
    for i in range(0, len(password)-2*length):
      pattern = password[i:i+length]
      # The extra code point excludes touching and overlapping pairs.
      for j in range(i+length+1,len(password)-length+1):
        if pattern == password[j:j+length]:
          if pattern not in repetitions:
            repetitions[pattern] = set()
          repetitions[pattern].update([i, j])
  for pat, positions in filter_redundant_patterns(repetitions).items():
    dct = {}
    dct["pattern"] = pat
    dct["positions"] = sorted(positions)
    non_consecutive_repetitions.append(dct)
  return non_consecutive_repetitions

def filter_redundant_patterns(repetitions):
  """Discard patterns whose every occurrence is covered by accepted intervals.

  This internal helper assumes a mapping iterated by non-increasing pattern
  length, with string keys and sets of valid start offsets. The ordering lets
  longer patterns establish coverage before shorter patterns are considered.
  Inputs are not validated or mutated.

  Args:
    repetitions (dict[str, set[int]]): Patterns and their occurrence offsets,
      inserted in descending length order.

  Returns:
    dict[str, set[int]]: Retained patterns in input order. A pattern is kept
      if at least one occurrence is not fully contained in a previously
      accepted interval. All its positions are retained, and position sets
      are shared with the input mapping. Empty input returns {}.

  Complexity:
    O(P + R^2) time and O(R) auxiliary space for P patterns and R total
    occurrence offsets, assuming expected constant-time dictionary access.
    Every occurrence may
    scan all previously accepted intervals.
  """
  accepted_patterns = {}
  accepted_sequences = []
  for pattern, positions in repetitions.items():
    all_redundant = True
    current_sequences = []    
    for position in positions:
      candidate = {
        "pattern": pattern,
        "start": position,
        "end": position + len(pattern)
      }
      current_sequences.append(candidate)
      if all_redundant and not is_redundant_pattern(candidate, accepted_sequences):
        all_redundant = False
    if not all_redundant:
      accepted_sequences.extend(current_sequences)
      accepted_patterns[pattern] = positions
  return accepted_patterns