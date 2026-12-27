"""Puzzle series: one family of similar puzzles that unlock one after another.

Each family is generated from a fixed seed, so the same puzzles appear for everyone
and the answers are stored hashed, like every other puzzle."""
import json
import random

FAMILIES = [
    {"key": "cipher", "name": "Cipher Chain", "puzzle_type": "caesar_cipher", "count": 11,
     "blurb": "Shifted messages from an informant. Crack the shift, then the next one is harder."},
    {"key": "sequence", "name": "Pattern Run", "puzzle_type": "number_sequence", "count": 16,
     "blurb": "Numbers that follow a hidden rule. Find the rule, then predict the next number."},
    {"key": "scramble", "name": "Scramble Vault", "puzzle_type": "word_scramble", "count": 11,
     "blurb": "Letters tossed into the wrong order. Put the evidence back together."},
    {"key": "riddle", "name": "Riddle Run", "puzzle_type": "riddle", "count": 16,
     "blurb": "Sly riddles with one-word answers. Read every word, the trick is usually in the wording."},
    {"key": "binary", "name": "Binary Wire", "puzzle_type": "binary_morse", "count": 12,
     "blurb": "Words sent as 8-bit machine code. Turn each byte into a letter."},
    {"key": "morse", "name": "Telegraph Run", "puzzle_type": "binary_morse", "count": 12,
     "blurb": "Telegraph operators sent words as dots and dashes. Decode each letter."},
]

RIDDLES = [
    ("I have cities, but no houses. I have mountains, but no trees. I have water, but no fish. What am I?", "MAP"),
    ("The more you take, the more you leave behind. What am I?", "FOOTSTEPS"),
    ("I am always hungry and must always be fed. The finger I touch will soon turn red. What am I?", "FIRE"),
    ("What has keys but can't open locks?", "PIANO"),
    ("I can be cracked, made, told, and played. What am I?", "CODE"),
    ("What gets wetter the more it dries?", "TOWEL"),
    ("I have a face and two hands, but no arms or legs. What am I?", "CLOCK"),
    ("What can you catch, but not throw?", "COLD"),
    ("The more of me you have, the less you see. What am I?", "DARKNESS"),
    ("What comes once in a minute, twice in a moment, but never in a thousand years?", "M"),
    ("What has an eye, but cannot see?", "NEEDLE"),
    ("I speak without a mouth and hear without ears. What am I?", "ECHO"),
    ("What is full of holes but still holds water?", "SPONGE"),
    ("What has a neck but no head?", "BOTTLE"),
    ("What can travel around the world while staying in one corner?", "STAMP"),
    ("What has many teeth but cannot bite?", "COMB"),
]

MORSE = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.", "G": "--.", "H": "....",
    "I": "..", "J": ".---", "K": "-.-", "L": ".-..", "M": "--", "N": "-.", "O": "---", "P": ".--.",
    "Q": "--.-", "R": ".-.", "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-",
    "Y": "-.--", "Z": "--..",
}

CODE_WORDS = ["SIGNAL", "TRAIN", "PORT", "BRIDGE", "CAMERA", "KEYS", "MAPLE", "STORM", "LEDGER", "ANCHOR",
              "BEACON", "COMPASS", "FALCON", "GHOST", "HARBOR", "JUNGLE"]

PHRASES = [
    "MEET AT THE PIER", "CHECK THE LAMP ROOM", "THE KEY IS HIDDEN", "WATCH THE NORTH GATE",
    "TRUST NO ONE TONIGHT", "THE CODE IS ON THE BOAT", "BURN THE OLD MAP", "SEND THE PACKAGE LATER",
    "THE CLOCK IS STOPPED", "FIND THE BLUE BOX", "LEAVE BY THE BACK DOOR", "THE TRAIN LEAVES AT NINE",
    "THE ROOF HAS A SECRET", "NOTHING IS WHAT IT SEEMS", "COUNT THE STEPS TWICE", "THE LIBRARY HOLDS THE KEY",
]

WORDS = [
    "CIPHER", "PUZZLE", "SECRET", "MYSTERY", "DETECTIVE", "EVIDENCE", "LOCKBOX", "FINGERPRINT",
    "INVESTIGATE", "CLUE", "DECODE", "SHADOW", "TRACE", "VAULT", "ALIBI", "SUSPECT",
]


def _shift(text: str, amount: int) -> str:
    out = []
    for ch in text:
        if "A" <= ch <= "Z":
            out.append(chr((ord(ch) - 65 + amount) % 26 + 65))
        else:
            out.append(ch)
    return "".join(out)


def _difficulty(order: int, total: int) -> tuple[str, int]:
    third = total / 3
    if order <= third:
        return "Easy", 50
    if order <= 2 * third:
        return "Medium", 100
    return "Hard", 150


def _sequence_item(rng: random.Random) -> tuple[list, int]:
    kind = rng.choice(["add", "multiply", "square", "triangle", "step"])
    if kind == "add":
        a, d = rng.randint(1, 20), rng.randint(2, 9)
        seq = [a + i * d for i in range(6)]
    elif kind == "multiply":
        a, r = rng.randint(1, 4), rng.randint(2, 3)
        seq = [a * r ** i for i in range(6)]
    elif kind == "square":
        start = rng.randint(1, 5)
        seq = [(start + i) ** 2 for i in range(6)]
    elif kind == "triangle":
        start = rng.randint(1, 4)
        seq = [sum(range(1, start + i + 1)) for i in range(6)]
    else:
        a, d = rng.randint(2, 9), rng.randint(3, 6)
        seq = [a]
        for i in range(1, 6):
            seq.append(seq[-1] + d + (i % 2))
    return seq[:5], seq[5]


def build_series(family: dict) -> list[dict]:
    rng = random.Random(f"enigmaverse-{family['key']}")
    total = family["count"]
    items = []
    for order in range(1, total + 1):
        diff, xp = _difficulty(order, total)
        title = f"{family['name']} {order:02d} of {total}"
        if family["key"] == "riddle":
            text, answer = RIDDLES[(order - 1) % len(RIDDLES)]
            payload = {"riddle": text, "prompt": "Enter your single-word answer:"}
            hints = [
                "Read the riddle twice. Which word is doing double duty?",
                f"The answer has {len(answer)} letters and starts with {answer[0]}.",
                "Test the answer against every clue, not just the first.",
            ]
        elif family["key"] == "binary":
            word = CODE_WORDS[(order - 1) % len(CODE_WORDS)]
            payload = {"mode": "binary", "encoded": " ".join(format(ord(c), "08b") for c in word),
                       "prompt": f"Enter the {len(word)}-letter word:"}
            answer = word
            hints = [
                "Each group of eight digits is one letter.",
                "Convert each group to a number, then to a letter (65 = A).",
                f"The word has {len(word)} letters.",
            ]
        elif family["key"] == "morse":
            word = CODE_WORDS[(order + 3) % len(CODE_WORDS)]
            payload = {"mode": "morse", "encoded": " ".join(MORSE[c] for c in word),
                       "prompt": f"Enter the {len(word)}-letter word:"}
            answer = word
            hints = [
                "Each group of dots and dashes is one letter.",
                "E is a single dot. T is a single dash.",
                f"The word has {len(word)} letters.",
            ]
        elif family["key"] == "cipher":
            phrase = PHRASES[(order - 1) % len(PHRASES)]
            amount = rng.randint(1, 25) if order > 1 else 3
            payload = {"ciphertext": _shift(phrase, amount), "prompt": "Enter the decoded message:",
                       "hint_shift": f"The shift is {amount} places."}
            answer = phrase
            hints = [
                "Every letter moved forward by the same number of places.",
                "Try shifts one at a time until a real word appears.",
                f"The message has {len(phrase.split())} words.",
            ]
        elif family["key"] == "sequence":
            seq, nxt = _sequence_item(rng)
            payload = {"sequence": seq + ["?"], "prompt": "Enter the missing number:"}
            answer = str(nxt)
            hints = [
                "Look at how each number changes from the one before.",
                "Check the differences first, then the ratios.",
                "The rule is the same for every step.",
            ]
        else:
            word = WORDS[(order - 1) % len(WORDS)]
            letters = list(word)
            for _ in range(20):
                rng.shuffle(letters)
                if "".join(letters) != word:
                    break
            payload = {"scrambled": " ".join(letters), "prompt": "Arrange the letters into the word:"}
            answer = word
            hints = [
                "Look for common letter pairs such as TH, ER or ING.",
                "Start with the first letter you are sure of.",
                f"The word has {len(word)} letters.",
            ]
        payload.update({"series": family["key"], "order": order, "total": total})
        items.append({
            "title": title,
            "description": f"{family['blurb']} Trial {order} of {total}.",
            "difficulty": diff,
            "puzzle_type": family["puzzle_type"],
            "base_xp": xp,
            "payload": payload,
            "answer": answer,
            "hints": hints,
        })
    return items


def series_unlocked(conn, user_id: int, challenge_row) -> bool:
    """Only the first trial of a series is open. Each next trial opens when the one before it is solved."""
    payload = json.loads(challenge_row["payload_json"])
    if "series" not in payload or int(payload.get("order", 1)) <= 1:
        return True
    rows = conn.execute(
        """
        SELECT ch.challenge_id, ch.payload_json, COALESCE(p.status, 'not_started') AS status
        FROM challenges ch
        LEFT JOIN progress p ON p.challenge_id = ch.challenge_id AND p.user_id = ?
        WHERE ch.payload_json LIKE ? AND ch.is_active = 1
        """,
        (user_id, f'%"series": "{payload["series"]}"%'),
    ).fetchall()
    for r in rows:
        other = json.loads(r["payload_json"])
        if other.get("series") == payload["series"] and other.get("order") == int(payload["order"]) - 1:
            return r["status"] == "completed"
    return False


def series_overview(conn, user_id: int) -> list[dict]:
    result = []
    for fam in FAMILIES:
        rows = conn.execute(
            """
            SELECT ch.challenge_id, ch.title, ch.difficulty, ch.base_xp, ch.payload_json,
                   COALESCE(p.status, 'not_started') AS status
            FROM challenges ch
            LEFT JOIN progress p ON p.challenge_id = ch.challenge_id AND p.user_id = ?
            WHERE ch.payload_json LIKE ? AND ch.is_active = 1
            """,
            (user_id, f'%"series": "{fam["key"]}"%'),
        ).fetchall()
        trials = []
        for r in rows:
            payload = json.loads(r["payload_json"])
            if payload.get("series") != fam["key"]:
                continue
            trials.append({"challenge_id": r["challenge_id"], "title": r["title"],
                           "difficulty": r["difficulty"], "base_xp": r["base_xp"],
                           "order": int(payload["order"]), "status": r["status"]})
        trials.sort(key=lambda t: t["order"])
        done = sum(1 for t in trials if t["status"] == "completed")
        next_trial = next((t for t in trials if t["status"] != "completed"), None)
        result.append({**fam, "trials": trials, "done": done, "total": len(trials),
                       "next": next_trial})
    return result
