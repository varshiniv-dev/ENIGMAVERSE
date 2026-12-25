import json
import sqlite3

PROGRAMMING_ACHIEVEMENTS = [
    ("PROG_FIRST_LINE", "First Line of Code",
     "Solved your first Python trial in the Code Lab.", "prog_solved", 1),
    ("PROG_BUG_HUNTER", "Bug Hunter",
     "Solved 3 Python trials in the Code Lab.", "prog_solved", 3),
    ("PROG_EXPLORER", "Python Explorer",
     "Solved 5 Python trials across core data structures.", "prog_solved", 5),
    ("PROG_LOOP_MASTER", "Loop Master",
     "Solved 7 Python trials in the Code Lab.", "prog_solved", 7),
    ("PROG_LOGIC_ARCH", "Logic Architect",
     "Solved 9 Python trials in the Code Lab.", "prog_solved", 9),
    ("PROG_ALGO_SPEC", "Algorithm Specialist",
     "Solved 11 Python trials including advanced search/sort.", "prog_solved", 11),
    ("PROG_CHAMPION", "Code Lab Champion",
     "Mastered all 12 Python topics in the Code Lab.", "prog_solved", 12),
]

PROGRAMMING_TRIALS = [
    {
        "slug": "variables-badge-id",
        "title": "1. Investigator Badge Formatter",
        "topic": "Variables and Data Types",
        "difficulty": "Easy",
        "base_xp": 100,
        "function_name": "format_badge",
        "description": (
            "Given an agent's `codename` (str) and `sector_num` (int), return a formatted badge string "
            "in the exact format `'AGENT-<CODENAME>-<3-DIGIT-SECTOR>'` (e.g., `format_badge('nyx', 7)` -> `'AGENT-NYX-007'`)."
        ),
        "starter_code": (
            "def format_badge(codename: str, sector_num: int) -> str:\n"
            "    # Return 'AGENT-<UPPER_CODENAME>-<ZERO_PADDED_3_DIGITS>'\n"
            "    return ''\n"
        ),
        "hint_text": "Use `codename.upper()` and f-string zero-padding `{sector_num:03d}`.",
        "test_cases": [
            {"args": ["nyx", 7], "expected": "AGENT-NYX-007", "hidden": False},
            {"args": ["raven", 42],
                "expected": "AGENT-RAVEN-042", "hidden": False},
            {"args": ["byte", 105],
                "expected": "AGENT-BYTE-105", "hidden": True},
        ],
    },
    {
        "slug": "conditionals-clearance-gate",
        "title": "2. Vault Clearance Gatekeeper",
        "topic": "Conditional Statements",
        "difficulty": "Easy",
        "base_xp": 110,
        "function_name": "evaluate_clearance",
        "description": (
            "Determine access status from `level` (int) and `has_keycard` (bool): "
            "return `'GRANTED'` if `level >= 5` or (`level >= 3` and `has_keycard`), "
            "`'ESCORT_REQUIRED'` if `level >= 1` and `has_keycard`, otherwise `'DENIED'`."
        ),
        "starter_code": (
            "def evaluate_clearance(level: int, has_keycard: bool) -> str:\n"
            "    # Implement multi-branch clearance rules\n"
            "    return 'DENIED'\n"
        ),
        "hint_text": "Check the highest privilege rule (`level >= 5 or (level >= 3 and has_keycard)`) first.",
        "test_cases": [
            {"args": [5, False], "expected": "GRANTED", "hidden": False},
            {"args": [3, True], "expected": "GRANTED", "hidden": False},
            {"args": [2, True], "expected": "ESCORT_REQUIRED", "hidden": False},
            {"args": [2, False], "expected": "DENIED", "hidden": True},
        ],
    },
    {
        "slug": "loops-factorial-lock",
        "title": "3. Combinatorial Lock Cycles",
        "topic": "Loops",
        "difficulty": "Easy",
        "base_xp": 115,
        "function_name": "compute_factorial",
        "description": (
            "Calculate the factorial `n!` (`1 * 2 * ... * n`) using a loop for a non-negative integer `n`. "
            "Remember that `0!` equals `1`."
        ),
        "starter_code": (
            "def compute_factorial(n: int) -> int:\n"
            "    # Compute n! iteratively\n"
            "    total = 1\n"
            "    return total\n"
        ),
        "hint_text": "Loop `for i in range(2, n + 1): total *= i` and return `total`.",
        "test_cases": [
            {"args": [0], "expected": 1, "hidden": False},
            {"args": [5], "expected": 120, "hidden": False},
            {"args": [7], "expected": 5040, "hidden": True},
        ],
    },
    {
        "slug": "functions-palindrome-check",
        "title": "4. Mirror Signal Verifier",
        "topic": "Functions",
        "difficulty": "Easy",
        "base_xp": 120,
        "function_name": "is_mirror_signal",
        "description": (
            "Implement a helper-structured function `is_mirror_signal(phrase)` that strips spaces, "
            "ignores letter case, and returns `True` if the cleaned string reads the same forward and backward."
        ),
        "starter_code": (
            "def is_mirror_signal(phrase: str) -> bool:\n"
            "    # Normalize spaces/case and check palindrome property\n"
            "    return False\n"
        ),
        "hint_text": "Clean with `cleaned = ''.join(phrase.lower().split())` and compare `cleaned == cleaned[::-1]`.",
        "test_cases": [
            {"args": ["nurses run"], "expected": True, "hidden": False},
            {"args": ["Enigmaverse"], "expected": False, "hidden": False},
            {"args": ["Madam In Eden Im Adam"],
                "expected": True, "hidden": True},
        ],
    },
    {
        "slug": "caesar-frequency-decrypt",
        "title": "5. Cipher Stream Decoder",
        "topic": "Strings",
        "difficulty": "Easy",
        "base_xp": 125,
        "function_name": "decode_shift",
        "description": (
            "Field agents intercepted an uppercase transmission shifted forward by `shift` letters. "
            "Implement `decode_shift(text, shift)` to shift uppercase A-Z characters backward by `shift` "
            "positions while leaving spaces and punctuation unchanged."
        ),
        "starter_code": (
            "def decode_shift(text: str, shift: int) -> str:\n"
            "    # Shift uppercase A-Z letters backward by `shift` positions\n"
            "    result = []\n"
            "    for ch in text:\n"
            "        result.append(ch)\n"
            "    return ''.join(result)\n"
        ),
        "hint_text": "Use `(ord(ch) - ord('A') - shift) % 26 + ord('A')` for characters between `'A'` and `'Z'`.",
        "test_cases": [
            {"args": ["KHOOR", 3], "expected": "HELLO", "hidden": False},
            {"args": ["FDVH FORVHG!", 3],
                "expected": "CASE CLOSED!", "hidden": False},
            {"args": ["ABC", 3], "expected": "XYZ", "hidden": False},
            {"args": ["YDXOW 4729", 3],
                "expected": "VAULT 4729", "hidden": True},
        ],
    },
    {
        "slug": "alibi-window-audit",
        "title": "6. Suspect Alibi Cross-Check",
        "topic": "Lists and Tuples",
        "difficulty": "Medium",
        "base_xp": 150,
        "function_name": "find_unaccounted_suspects",
        "description": (
            "Given a list of tuples `(name, alibi_start, alibi_end)` and the `crime_minute` (int), "
            "return a list of suspect names whose alibi interval `[alibi_start, alibi_end]` does NOT cover `crime_minute`."
        ),
        "starter_code": (
            "def find_unaccounted_suspects(alibis: list, crime_minute: int) -> list:\n"
            "    # Return names where crime_minute is outside [start, end]\n"
            "    suspects = []\n"
            "    for name, start, end in alibis:\n"
            "        pass\n"
            "    return suspects\n"
        ),
        "hint_text": "Append `name` whenever `not (start <= crime_minute <= end)`.",
        "test_cases": [
            {"args": [[("Vance", 10, 25), ("Moreau", 30, 50), ("Keller", 20, 40)], 28], "expected": [
                "Vance", "Moreau"], "hidden": False},
            {"args": [[("Aria", 0, 60)], 30], "expected": [], "hidden": False},
            {"args": [[("Soren", 15, 29), ("Elena", 30, 45)], 30],
             "expected": ["Soren"], "hidden": True},
        ],
    },
    {
        "slug": "badge-access-anomaly",
        "title": "7. Keycard Anomaly Detector",
        "topic": "Dictionaries and Sets",
        "difficulty": "Medium",
        "base_xp": 175,
        "function_name": "detect_duplicate_badges",
        "description": (
            "A secure corridor logs badge scans as strings like `'B104:NORTH'`. "
            "Implement `detect_duplicate_badges(logs)` to return a sorted list of badge IDs "
            "that appeared at TWO OR MORE distinct sectors."
        ),
        "starter_code": (
            "def detect_duplicate_badges(logs: list) -> list:\n"
            "    # Return sorted badge IDs seen in 2+ distinct sectors\n"
            "    sectors_by_badge = {}\n"
            "    return []\n"
        ),
        "hint_text": "Map each badge ID to a `set()` of sectors using `badge, sector = entry.split(':')`, then filter `len(sectors) >= 2`.",
        "test_cases": [
            {"args": [["B101:LAB", "B102:VAULT", "B101:LAB", "B102:ROOF"]],
                "expected": ["B102"], "hidden": False},
            {"args": [["B9:A", "B2:B", "B9:C", "B2:D"]],
                "expected": ["B2", "B9"], "hidden": False},
            {"args": [["B7:EAST", "B7:EAST"]], "expected": [], "hidden": True},
        ],
    },
    {
        "slug": "numbers-prime-filter",
        "title": "8. Prime Frequency Extractor",
        "topic": "Number Problems",
        "difficulty": "Medium",
        "base_xp": 180,
        "function_name": "extract_primes",
        "description": (
            "Given a list of integers `channels`, return a new list containing only the prime numbers "
            "in their original order."
        ),
        "starter_code": (
            "def extract_primes(channels: list) -> list:\n"
            "    # Return only prime integers from channels\n"
            "    return []\n"
        ),
        "hint_text": "A number `n >= 2` is prime if no integer `d` from `2` to `int(n ** 0.5)` divides `n` evenly.",
        "test_cases": [
            {"args": [[1, 2, 4, 7, 9, 11, 15, 17]],
                "expected": [2, 7, 11, 17], "hidden": False},
            {"args": [[0, -3, 4, 6, 8]], "expected": [], "hidden": False},
            {"args": [[29, 31, 33, 37]], "expected": [
                29, 31, 37], "hidden": True},
        ],
    },
    {
        "slug": "search-binary-dossier",
        "title": "9. Binary Dossier Locator",
        "topic": "Searching and Sorting",
        "difficulty": "Medium",
        "base_xp": 200,
        "function_name": "binary_search_case",
        "description": (
            "Given a sorted ascending list of unique integer `case_ids` and a `target_id`, "
            "implement binary search to return the 0-based index of `target_id`, or `-1` if absent."
        ),
        "starter_code": (
            "def binary_search_case(case_ids: list, target_id: int) -> int:\n"
            "    # Implement O(log n) binary search\n"
            "    low, high = 0, len(case_ids) - 1\n"
            "    return -1\n"
        ),
        "hint_text": "While `low <= high`, compute `mid = (low + high) // 2` and narrow `low` or `high`.",
        "test_cases": [
            {"args": [[102, 205, 310, 418, 590], 418],
                "expected": 3, "hidden": False},
            {"args": [[102, 205, 310, 418, 590], 999],
                "expected": -1, "hidden": False},
            {"args": [[11], 11], "expected": 0, "hidden": True},
        ],
    },
    {
        "slug": "pattern-cipher-pyramid",
        "title": "10. Acoustic Pyramid Matrix",
        "topic": "Pattern Programming",
        "difficulty": "Medium",
        "base_xp": 190,
        "function_name": "build_number_pyramid",
        "description": (
            "Return a list of `rows` strings forming a centered numeric pyramid of height `rows` "
            "(for `rows = 3`: `['  1  ', ' 121 ', '12321']`)."
        ),
        "starter_code": (
            "def build_number_pyramid(rows: int) -> list:\n"
            "    # Return centered palindromic number strings for 1..rows\n"
            "    lines = []\n"
            "    return lines\n"
        ),
        "hint_text": "For row `r` (1..rows), build ascending `'1..r'` + descending `'r-1..1'` and pad both sides with `' ' * (rows - r)`.",
        "test_cases": [
            {"args": [3], "expected": [
                "  1  ", " 121 ", "12321"], "hidden": False},
            {"args": [1], "expected": ["1"], "hidden": False},
            {"args": [4], "expected": ["   1   ", "  121  ",
                                       " 12321 ", "1234321"], "hidden": True},
        ],
    },
    {
        "slug": "vault-pin-checksum",
        "title": "11. Vault Checksum Sequence",
        "topic": "Logical Problem Solving",
        "difficulty": "Hard",
        "base_xp": 240,
        "function_name": "find_matching_pin",
        "description": (
            "Find the smallest 4-digit integer `n` (`1000 <= n <= 9999`) whose digits sum to `target_sum` "
            "AND where `n % divisor == 0`. Return `-1` if no such 4-digit PIN exists."
        ),
        "starter_code": (
            "def find_matching_pin(target_sum: int, divisor: int) -> int:\n"
            "    # Return the smallest 4-digit PIN matching both rules, or -1\n"
            "    return -1\n"
        ),
        "hint_text": "Loop `for n in range(1000, 10000):` and check `n % divisor == 0 and sum(int(d) for d in str(n)) == target_sum`.",
        "test_cases": [
            {"args": [22, 7], "expected": 1489, "hidden": False},
            {"args": [36, 9], "expected": 9999, "hidden": False},
            {"args": [40, 2], "expected": -1, "hidden": False},
            {"args": [10, 11], "expected": 1045, "hidden": True},
        ],
    },
    {
        "slug": "algorithms-longest-unique-stream",
        "title": "12. Non-Repeating Signal Window",
        "topic": "Basic Algorithms",
        "difficulty": "Hard",
        "base_xp": 260,
        "function_name": "longest_unique_segment",
        "description": (
            "Using a sliding window algorithm, return the length of the longest contiguous substring "
            "in `stream` that contains no duplicate characters."
        ),
        "starter_code": (
            "def longest_unique_segment(stream: str) -> int:\n"
            "    # Return max length of substring without repeating characters\n"
            "    return 0\n"
        ),
        "hint_text": "Maintain `last_seen = {}` and a `left` pointer; whenever `ch` repeats at index `>= left`, advance `left = last_seen[ch] + 1`.",
        "test_cases": [
            {"args": ["abcabcbb"], "expected": 3, "hidden": False},
            {"args": ["bbbbb"], "expected": 1, "hidden": False},
            {"args": ["pwwkew"], "expected": 3, "hidden": False},
            {"args": ["enigmaverse"], "expected": 9, "hidden": True},
        ],
    },
]


def seed_programming_challenges(conn: sqlite3.Connection) -> None:
    for code, name, desc, ctype, cval in PROGRAMMING_ACHIEVEMENTS:
        conn.execute(
            """
            INSERT OR IGNORE INTO achievements (code, name, description, criteria_type, criteria_value)
            VALUES (?, ?, ?, ?, ?)
            """,
            (code, name, desc, ctype, cval),
        )

    for item in PROGRAMMING_TRIALS:
        conn.execute(
            """
            INSERT INTO programming_challenges (
                slug, title, topic, difficulty, description, function_name,
                starter_code, hint_text, test_cases_json, base_xp
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(slug) DO UPDATE SET
                title = excluded.title,
                topic = excluded.topic,
                difficulty = excluded.difficulty,
                description = excluded.description,
                function_name = excluded.function_name,
                starter_code = excluded.starter_code,
                hint_text = excluded.hint_text,
                test_cases_json = excluded.test_cases_json,
                base_xp = excluded.base_xp
            """,
            (
                item["slug"],
                item["title"],
                item["topic"],
                item["difficulty"],
                item["description"],
                item["function_name"],
                item["starter_code"],
                item["hint_text"],
                json.dumps(item["test_cases"]),
                item["base_xp"],
            ),
        )
    conn.commit()
