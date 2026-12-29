from seed_programming import seed_programming_challenges
from services.validation_service import generate_salt, hash_answer
from database import create_connection, init_schema
from config import Config
import json
import os
import sys

sys.path.insert(0, os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")))


CATEGORIES = [
    (
        "Investigation Mode",
        "Fictional detective case files, witness alibi cross-examinations, timeline reconstructions, and evidence board deductions.",
    ),
    (
        "Puzzle Dimension",
        "Sixteen specialized cryptographic, visual, auditory, spatial, and logical reasoning trials.",
    ),
    (
        "Secret Vault",
        "Multi-stage digital escape rooms guarded by sequential cryptographic locks.",
    ),
]

ACHIEVEMENTS = [
    ("first_inv", "First Investigation",
     "Solve your very first EnigmaVerse case or puzzle.", "total_completed", 1),
    ("cipher_breaker", "Cipher Breaker",
     "Crack 3 cryptographic, binary, Morse, or symbol ciphers.", "cipher_completed", 3),
    ("hidden_hunter", "Hidden Message Hunter",
     "Uncover a concealed acrostic message.", "acrostic_completed", 1),
    ("evidence_expert", "Evidence Expert",
     "Close 2 full detective case files with verified evidence.", "investigation_completed", 2),
    ("no_hint_hero", "No-Hint Hero",
     "Solve any challenge without requesting a single hint.", "no_hint_solve", 1),
    ("speed_detective", "Speed Detective",
     "Complete a timed challenge in under half the allotted time.", "speed_solve", 1),
    ("image_observer", "Image Observer",
     "Extract hidden intelligence from a forensic image mystery.", "image_completed", 1),
    ("vault_master", "Vault Escape Master",
     "Unseal the Lost Pirate Vault escape room.", "vault_escaped", 1),
    ("master_inv", "Master Investigator",
     "Solve 15 total challenges across EnigmaVerse.", "total_completed", 15),
]


def insert_challenge(conn, cat_map, item, room_id=None):
    salt = generate_salt()
    case_sensitive = item.get("case_sensitive", False)
    ans_hash = hash_answer(item["answer"], salt, case_sensitive=case_sensitive)
    alias_hashes = [
        hash_answer(alias, salt, case_sensitive=case_sensitive)
        for alias in item.get("aliases", [])
    ]

    cur = conn.execute(
        """
        INSERT INTO challenges (
            category_id, room_id, title, description, difficulty, puzzle_type,
            payload_json, answer_hash, salt, alias_hashes_json, case_sensitive,
            base_xp, time_limit_sec, stage_no, is_active
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
        """,
        (
            cat_map[item["category"]],
            room_id,
            item["title"],
            item["description"],
            item["difficulty"],
            item["puzzle_type"],
            json.dumps(item["payload"]),
            ans_hash,
            salt,
            json.dumps(alias_hashes),
            1 if case_sensitive else 0,
            item["base_xp"],
            item.get("time_limit_sec", 0),
            item.get("stage_no", 0),
        ),
    )
    cid = cur.lastrowid
    for idx, hint_text in enumerate(item["hints"], start=1):
        conn.execute(
            "INSERT INTO hints (challenge_id, hint_order, hint_text) VALUES (?, ?, ?)",
            (cid, idx, hint_text),
        )
    return cid


def seed_all(conn):
    init_schema(conn)

    # Clear existing seedable content safely if re-running on empty user progress
    existing_count = conn.execute(
        "SELECT COUNT(*) AS c FROM challenges").fetchone()["c"]
    if existing_count > 0:
        print(f"[SKIP] Database already contains {existing_count} challenges.")
        return

    cat_map = {}
    for name, desc in CATEGORIES:
        cur = conn.execute(
            "INSERT INTO categories (category_name, description) VALUES (?, ?)", (
                name, desc)
        )
        cat_map[name] = cur.lastrowid

    for code, name, desc, ctype, cval in ACHIEVEMENTS:
        conn.execute(
            """
            INSERT INTO achievements (code, name, description, criteria_type, criteria_value)
            VALUES (?, ?, ?, ?, ?)
            """,
            (code, name, desc, ctype, cval),
        )

    # =========================================================================
    # CATEGORY 1: INVESTIGATION MODE (3 Complete Multi-Evidence Cases)
    # =========================================================================
    investigations = [
        {
            "category": "Investigation Mode",
            "title": "Case #01: The Missing Prototype",
            "description": "A quantum-optical sensor prototype vanished from the University Robotics Lab between 18:00 and 20:00. Cross-examine RFID logs, canteen CCTV, and leave records.",
            "difficulty": "Medium",
            "puzzle_type": "detective_case",
            "base_xp": 150,
            "payload": {
                "case_code": "CASE-INV-001",
                "incident_summary": "At 20:05 on Thursday, Dr. Menon discovered the Q-Core Prototype missing from Vault Cabinet B inside Robotics Lab 4. The magnetic lock showed no forced entry—meaning an authorized keycard was used.",
                "suspects": [
                    {
                        "id": "arjun",
                        "name": "Arjun Nair",
                        "role": "Senior Lab Fellow",
                        "alibi": "Claims he left campus at 17:45 for a dentist appointment and never returned.",
                    },
                    {
                        "id": "meera",
                        "name": "Meera Kulkarni",
                        "role": "Embedded Systems Intern",
                        "alibi": "States she stayed in the North Canteen from 18:00 to 19:30 eating dinner with two classmates.",
                    },
                    {
                        "id": "rohan",
                        "name": "Rohan Deshmukh",
                        "role": "Visiting Hardware Auditor",
                        "alibi": "Claims he was locked out of Lab 4 after 17:00 because his temporary visitor badge expired.",
                    },
                    {
                        "id": "kavya",
                        "name": "Kavya Iyer",
                        "role": "Graduate Research Assistant",
                        "alibi": "States she worked in the Library Archives from 17:30 until 20:15.",
                    },
                ],
                "evidence": [
                    {
                        "id": "EV-101",
                        "title": "Lab 4 RFID Door Access Log",
                        "category": "Digital Log",
                        "content": "17:42 - Badge #409 (Arjun Nair) EXIT | 18:14 - Badge #112 (Dr. Menon) EXIT | 19:08 - Badge #409 (Arjun Nair) ENTRY | 19:16 - Badge #409 (Arjun Nair) EXIT.",
                    },
                    {
                        "id": "EV-102",
                        "title": "North Canteen CCTV & Billing",
                        "category": "Surveillance",
                        "content": "Camera C2 confirms Meera Kulkarni at Table 6 continuously from 18:02 to 19:28. Timestamped meal receipt #8841 matches.",
                    },
                    {
                        "id": "EV-103",
                        "title": "HR Leave & Clinic Verification",
                        "category": "Administrative Record",
                        "content": "Arjun Nair's half-day medical leave was approved for FRIDAY, not Thursday. City Dental Clinic confirmed his appointment is tomorrow.",
                    },
                    {
                        "id": "EV-104",
                        "title": "Security Desk Visitor Registry",
                        "category": "Access Control",
                        "content": "Visitor Badge #V09 (Rohan Deshmukh) was physically returned to the Main Gate guard at 17:05.",
                    },
                    {
                        "id": "EV-105",
                        "title": "Library Wi-Fi Session Telemetry",
                        "category": "Network Log",
                        "content": "Kavya Iyer's laptop maintained continuous MAC authentication on Library AP-03 from 17:29 to 20:18.",
                    },
                ],
                "question": "Identify the culprit responsible for removing the Q-Core Prototype and select the TWO decisive pieces of evidence that disprove their alibi.",
            },
            "answer": json.dumps({"suspect": "arjun", "evidence": ["EV-101", "EV-103"]}),
            "hints": [
                "Compare every suspect's claimed location between 19:00 and 19:20 against physical and digital logs.",
                "Badge #409 entered Lab 4 at 19:08 despite claiming to have left campus at 17:45.",
                "Select Arjun Nair along with the Lab RFID Access Log (EV-101) and the Clinic/Leave Verification (EV-103).",
            ],
        },
        {
            "category": "Investigation Mode",
            "title": "Case #02: The Midnight Auction Heist",
            "description": "An encrypted ledger vanished from the Meridian Maritime Museum during a power blackout at 23:15.",
            "difficulty": "Medium",
            "puzzle_type": "detective_case",
            "base_xp": 150,
            "payload": {
                "case_code": "CASE-INV-002",
                "incident_summary": "During a 4-minute electrical outage at 23:15, the 18th-century Navigation Ledger disappeared from a glass pedestal in Gallery West. The breaker box in the basement was manually tripped.",
                "suspects": [
                    {
                        "id": "victor",
                        "name": "Victor Vance",
                        "role": "Private Collector",
                        "alibi": "Claims he remained on the rooftop terrace smoking a cigar throughout the blackout.",
                    },
                    {
                        "id": "elena",
                        "name": "Elena Rostova",
                        "role": "Archival Restorer",
                        "alibi": "Claims she was speaking with the Chief Curator in the East Atrium when the lights failed.",
                    },
                    {
                        "id": "marcus",
                        "name": "Marcus Sterling",
                        "role": "Electrical Contractor",
                        "alibi": "States he was already in his van outside the loading dock at 23:10.",
                    },
                    {
                        "id": "nadia",
                        "name": "Nadia Okafor",
                        "role": "Art Insurance Appraiser",
                        "alibi": "Claims she was locked inside the Main Coatroom retrieving her umbrella.",
                    },
                ],
                "evidence": [
                    {
                        "id": "EV-201",
                        "title": "Basement Breaker Room Forensics",
                        "category": "Physical Evidence",
                        "content": "Fresh grease smudges containing copper anti-seize compound were found on Main Breaker Switch #4. Only electrical maintenance kits carry this compound.",
                    },
                    {
                        "id": "EV-202",
                        "title": "Loading Dock Gate Sensor",
                        "category": "Perimeter Log",
                        "content": "The loading dock roll-up door was not opened between 22:30 and 23:45. Marcus Sterling's van remained inside the underground garage.",
                    },
                    {
                        "id": "EV-203",
                        "title": "Curator Witness Statement",
                        "category": "Witness Testimony",
                        "content": "Chief Curator confirms Elena Rostova was standing beside him in the East Atrium when power failed and stayed until emergency lights activated.",
                    },
                    {
                        "id": "EV-204",
                        "title": "Rooftop Rain Gauge & Weather Log",
                        "category": "Environmental Record",
                        "content": "Heavy rain began at 23:00. Victor Vance's velvet tuxedo jacket was completely dry when inspected at 23:25.",
                    },
                ],
                "question": "Identify who sabotaged the power and stole the ledger, and select the TWO pieces of evidence proving their opportunity and presence.",
            },
            "answer": json.dumps({"suspect": "marcus", "evidence": ["EV-201", "EV-202"]}),
            "hints": [
                "Victor lied about the rooftop, but could he trip the basement breaker without leaving electrical grease?",
                "Check who had technical access to the basement breaker and whose vehicle never left the garage.",
                "Select Marcus Sterling with Breaker Forensics (EV-201) and Loading Dock Gate Sensor (EV-202).",
            ],
        },
        {
            "category": "Investigation Mode",
            "title": "Case #03: Operation Silent Signal",
            "description": "Classified satellite telemetry was leaked from Astral Command. Trace the rogue transmission window and insider.",
            "difficulty": "Hard",
            "puzzle_type": "detective_case",
            "base_xp": 200,
            "payload": {
                "case_code": "CASE-INV-003",
                "incident_summary": "A 42 MB encrypted burst was transmitted from Sub-Level 2 uplink terminal at 02:40 UTC using an offline hardware token.",
                "suspects": [
                    {
                        "id": "major_kane",
                        "name": "Major Julian Kane",
                        "role": "Watch Commander",
                        "alibi": "States he was conducting an acoustic perimeter check on Deck 1 from 02:20 to 03:00.",
                    },
                    {
                        "id": "dr_lin",
                        "name": "Dr. Mei Lin",
                        "role": "Orbital Trajectory Analyst",
                        "alibi": "Claims she was asleep in Quarters B-12 since 01:00 UTC.",
                    },
                    {
                        "id": "lt_soren",
                        "name": "Lt. Soren Lindqvist",
                        "role": "Telemetry Officer",
                        "alibi": "Claims his biometric key was stolen while he took a coffee break in Mess Hall 2.",
                    },
                    {
                        "id": "vera_croft",
                        "name": "Vera Croft",
                        "role": "Cyber Defense Specialist",
                        "alibi": "States she was running air-gapped diagnostics in Server Vault C.",
                    },
                ],
                "evidence": [
                    {
                        "id": "EV-301",
                        "title": "Biometric Airlock Pressure Log",
                        "category": "Telemetry",
                        "content": "Sub-Level 2 airlock requires BOTH a hardware key AND live retinal vascular pulse. Retinal scan at 02:38 UTC matched Lt. Soren Lindqvist.",
                    },
                    {
                        "id": "EV-302",
                        "title": "Mess Hall 2 Automated Dispenser Log",
                        "category": "Facility Log",
                        "content": "Mess Hall 2 coffee machines were offline for descaling from 02:00 to 03:30 UTC; zero badge swipes occurred at Mess Hall 2.",
                    },
                    {
                        "id": "EV-303",
                        "title": "Quarters Corridor Motion Sensor",
                        "category": "Security Sensor",
                        "content": "Door B-12 did not open between 00:55 and 06:30 UTC.",
                    },
                    {
                        "id": "EV-304",
                        "title": "Deck 1 Patrol Beacon",
                        "category": "Patrol Log",
                        "content": "Major Kane scanned Checkpoint 1A at 02:30 and Checkpoint 1D at 02:45.",
                    },
                ],
                "question": "Identify the traitor inside Astral Command and select the TWO records refuting their alibi.",
            },
            "answer": json.dumps({"suspect": "lt_soren", "evidence": ["EV-301", "EV-302"]}),
            "hints": [
                "A stolen key alone cannot bypass a live retinal vascular scan.",
                "Verify whether Lt. Soren's coffee break in Mess Hall 2 was even physically possible.",
                "Select Lt. Soren Lindqvist with Biometric Airlock Log (EV-301) and Mess Hall Log (EV-302).",
            ],
        },
    ]

    for inv in investigations:
        insert_challenge(conn, cat_map, inv)

    # =========================================================================
    # CATEGORY 2: PUZZLE DIMENSION (All 16 Specialized Mechanics)
    # =========================================================================
    puzzles = [
        # 1. Caesar Cipher
        {
            "category": "Puzzle Dimension",
            "title": "Cipher of the Obsidian Gate",
            "description": "An intercepted courier note uses a classic rotational shift cipher. Use the Caesar Decoder wheel to reveal the meeting location.",
            "difficulty": "Easy",
            "puzzle_type": "caesar_cipher",
            "base_xp": 50,
            "payload": {
                "ciphertext": "WKH FOLFN LV DW PLGQLJKW",
                "hint_shift": "Shift backward by 3 positions (A <- D).",
                "prompt": "Enter the decoded plaintext phrase:",
            },
            "answer": "THE CLICK IS AT MIDNIGHT",
            "hints": [
                "Each letter has been shifted forward by 3 letters in the English alphabet.",
                "W -> T, K -> H, H -> E. The first word is THE.",
                "Decode the remaining words: FOLFN = CLICK, LV = IS, DW = AT, PLGQLJKW = MIDNIGHT.",
            ],
        },
        # 2. Acrostic / Hidden Message
        {
            "category": "Puzzle Dimension",
            "title": "The Archivist's Farewell Letter",
            "description": "Beneath an ordinary resignation letter lies a vertical acrostic warning left by the missing archivist.",
            "difficulty": "Easy",
            "puzzle_type": "acrostic",
            "base_xp": 50,
            "payload": {
                "lines": [
                    "Shadows lengthen across the marble hall tonight,",
                    "Every ledger has been balanced and sealed.",
                    "Curators may question my sudden departure,",
                    "Records inside drawer nine explain everything.",
                    "Every truth eventually surfaces from the dark,",
                    "Trust no one holding the silver key.",
                ],
                "prompt": "Extract the hidden 6-letter word formed by the first letter of each line:",
            },
            "answer": "SECRET",
            "hints": [
                "Read downward along the left margin of the poem.",
                "Take the initial capital letter of lines 1 through 6.",
                "S - E - C - R - E - T.",
            ],
        },
        # 3. Image Observation (Canvas-rendered forensic image with hidden watermark)
        {
            "category": "Puzzle Dimension",
            "title": "Darkroom Negative #77",
            "description": "A surveillance photograph taken in near-total darkness conceals an access code etched in the shadows. Adjust contrast, brightness, and zoom.",
            "difficulty": "Medium",
            "puzzle_type": "image_mystery",
            "base_xp": 100,
            "payload": {
                "scene_id": "darkroom_77",
                "instruction": "Use the Forensic Image Lab controls (Brightness, Contrast, Invert, Zoom) to inspect the lower-right shadow sector and enter the 4-character alphanumeric code.",
                "prompt": "Enter the hidden code discovered in the photograph:",
            },
            "answer": "X94K",
            "hints": [
                "Increase Brightness to 220% and Contrast to 250%, or toggle Invert Colors.",
                "Focus your magnifying glass on the bottom-right quadrant of the frame.",
                "The faint stencil reads X94K.",
            ],
        },
        # 4. Number Sequence
        {
            "category": "Puzzle Dimension",
            "title": "The Syndicate Vault Progression",
            "description": "A numeric keypad logs its last five authentication tokens. Deduce the sixth token in the sequence.",
            "difficulty": "Easy",
            "puzzle_type": "number_sequence",
            "base_xp": 50,
            "payload": {
                "sequence": [3, 7, 15, 31, 63, "?"],
                "prompt": "Enter the missing number that completes the sequence:",
            },
            "answer": "127",
            "hints": [
                "Examine the difference between consecutive terms: +4, +8, +16, +32.",
                "Each number is also one less than a power of two (2^n - 1).",
                "63 * 2 + 1 = 127.",
            ],
        },
        # 5. Truth and Lies
        {
            "category": "Puzzle Dimension",
            "title": "Three Custodians of the Seal",
            "description": "Three suspects guard the Sapphire Seal. Exactly ONE of them is telling the truth; the other two are lying.",
            "difficulty": "Medium",
            "puzzle_type": "truth_lies",
            "base_xp": 100,
            "payload": {
                "rule": "Exactly ONE suspect tells the truth. Two are lying.",
                "statements": [
                    {"speaker": "Cyrus", "statement": "Dante stole the Sapphire Seal."},
                    {"speaker": "Dante", "statement": "Faye stole the Sapphire Seal."},
                    {"speaker": "Faye", "statement": "Dante is lying about me."},
                ],
                "options": ["Cyrus", "Dante", "Faye"],
                "prompt": "Who actually stole the Sapphire Seal?",
            },
            "answer": "Cyrus",
            "hints": [
                "Notice that Dante and Faye directly contradict each other, so one of them must be telling the truth.",
                "Since one of Dante or Faye is truthful, Cyrus MUST be lying (meaning Dante did NOT steal it).",
                "If Faye is truthful that she didn't steal it, and Dante didn't steal it, only Cyrus remains.",
            ],
        },
        # 6. Mirror Writing
        {
            "category": "Puzzle Dimension",
            "title": "Reflections in Glass",
            "description": "A hurried message written in reverse was photographed through a wet windowpane.",
            "difficulty": "Easy",
            "puzzle_type": "mirror_writing",
            "base_xp": 50,
            "payload": {
                "mirrored_text": "NOITATS REDNU GNIR EHT DNIF",
                "prompt": "Flip the reflection and enter the readable English sentence:",
            },
            "answer": "FIND THE RING UNDER STATION",
            "hints": [
                "Read the characters from right to left.",
                "Use the interactive Mirror Flip toggle to reverse the string horizontally.",
                "DNIF = FIND, EHT = THE, GNIR = RING, REDNU = UNDER, NOITATS = STATION.",
            ],
        },
        # 7. Pattern Recognition
        {
            "category": "Puzzle Dimension",
            "title": "Chronos Matrix Grid",
            "description": "Identify the missing glyph code that completes the 3x3 symbolic matrix.",
            "difficulty": "Medium",
            "puzzle_type": "pattern_recognition",
            "base_xp": 100,
            "payload": {
                "grid": [
                    ["A1", "B2", "C3"],
                    ["D4", "E5", "F6"],
                    ["G7", "H8", "?"],
                ],
                "choices": ["I9", "J10", "I8", "K9"],
                "prompt": "Select the missing cell value:",
            },
            "answer": "I9",
            "hints": [
                "Each cell pairs an advancing letter of the alphabet with its 1-based alphabetical position.",
                "A=1, B=2, ..., H=8.",
                "The 9th letter of the alphabet is I, giving I9.",
            ],
        },
        # 8. Map Mystery
        {
            "category": "Puzzle Dimension",
            "title": "Triangulation at Ravenswood",
            "description": "Intercepted radio bearings triangulate an agent drop-point across the Ravenswood sector map.",
            "difficulty": "Medium",
            "puzzle_type": "map_mystery",
            "base_xp": 100,
            "payload": {
                "clues": [
                    "The drop-point is strictly NORTH of the Old Foundry.",
                    "It lies EAST of the Whispering Pine Ridge.",
                    "It is NOT adjacent to the Harbor Docks.",
                ],
                "sectors": [
                    {"id": "SEC-A", "name": "Harbor Docks", "x": 80,
                        "y": 22, "notes": "Northeast coastal pier."},
                    {"id": "SEC-B", "name": "Clocktower Square", "x": 62, "y": 35,
                        "notes": "Central-north plaza, east of Pine Ridge, north of Foundry."},
                    {"id": "SEC-C", "name": "Old Foundry", "x": 55,
                        "y": 75, "notes": "Southern industrial district."},
                    {"id": "SEC-D", "name": "Whispering Pine Ridge", "x": 20,
                        "y": 40, "notes": "Western forested hills."},
                ],
                "prompt": "Click the target sector on the tactical map and confirm its Sector Name:",
            },
            "answer": "Clocktower Square",
            "aliases": ["SEC-B"],
            "hints": [
                "Eliminate Old Foundry (southern reference) and Whispering Pine Ridge (western reference).",
                "Both Harbor Docks and Clocktower Square are north and east, but one violates the third clue.",
                "Harbor Docks is ruled out, leaving Clocktower Square (SEC-B).",
            ],
        },
        # 9. Timeline Puzzle (Drag-and-drop sequence ordering)
        {
            "category": "Puzzle Dimension",
            "title": "Chronology of the Diplomatic Coup",
            "description": "Reconstruct the exact chronological order of five intercepted embassy events from earliest to latest.",
            "difficulty": "Medium",
            "puzzle_type": "timeline_puzzle",
            "base_xp": 100,
            "payload": {
                "events": [
                    {"id": "EVT-3", "text": "At 21:15, the ambassador burns the cipher book in the study fireplace."},
                    {"id": "EVT-1", "text": "At 19:00, the diplomatic courier arrives at the West Gate with the sealed pouch."},
                    {"id": "EVT-5", "text": "At 23:50, Interpol agents intercept the getaway launch on the river."},
                    {"id": "EVT-2", "text": "At 20:05, the study safe is opened using the courier's brass key."},
                    {"id": "EVT-4", "text": "At 22:30, smoke triggers the silent fire sensor above the study."},
                ],
                "prompt": "Arrange the 5 events in strict chronological order (top = earliest, bottom = latest):",
            },
            "answer": json.dumps(["EVT-1", "EVT-2", "EVT-3", "EVT-4", "EVT-5"]),
            "hints": [
                "Start with the courier's arrival at 19:00 (EVT-1).",
                "The safe must be opened (20:05) before the cipher book inside can be burned (21:15).",
                "Order: EVT-1 -> EVT-2 -> EVT-3 -> EVT-4 -> EVT-5.",
            ],
        },
        # 10. Riddle Challenge
        {
            "category": "Puzzle Dimension",
            "title": "The Whispering Sphinx",
            "description": "Solve the ancient sentinel's riddle to open the inner sanctum.",
            "difficulty": "Easy",
            "puzzle_type": "riddle",
            "base_xp": 50,
            "payload": {
                "riddle": "I speak without a mouth and hear without ears. I have no body, but I come alive with wind. What am I?",
                "prompt": "Enter your single-word answer:",
            },
            "answer": "ECHO",
            "aliases": ["AN ECHO"],
            "hints": [
                "Think of an acoustic phenomenon in canyons or empty halls.",
                "It repeats your voice back to you.",
                "Four letters, begins with E: ECHO.",
            ],
        },
        # 11. Audio Mystery (Web Audio synthesized Morse/Tone beacon + transcript accessibility)
        {
            "category": "Puzzle Dimension",
            "title": "Submarine Distress Beacon 404",
            "description": "Listen to the intercepted acoustic distress pulse from Sector 9 and decode the 3-letter callsign.",
            "difficulty": "Medium",
            "puzzle_type": "audio_mystery",
            "base_xp": 100,
            "payload": {
                "morse_pattern": "... --- ...",
                "transcript_note": "Acoustic Pattern: Three short pulses, three long pulses, three short pulses.",
                "prompt": "Enter the universal 3-letter distress callsign:",
            },
            "answer": "SOS",
            "hints": [
                "In Morse code, three dots (...) represent the letter S.",
                "Three dashes (---) represent the letter O.",
                "Combine ... --- ... to form SOS.",
            ],
        },
        # 12. Symbol Decoding
        {
            "category": "Puzzle Dimension",
            "title": "The Alchemist's Tablet",
            "description": "Translate the ancient planetary glyphs into an English password using the Rosetta cipher key.",
            "difficulty": "Medium",
            "puzzle_type": "symbol_decoding",
            "base_xp": 100,
            "payload": {
                "encoded_symbols": ["☉", "☽", "☿", "♀", "♂"],
                "key_table": {
                    "☉": "A",
                    "☽": "E",
                    "☿": "G",
                    "♀": "I",
                    "♂": "S",
                    "♃": "T",
                },
                "prompt": "Enter the 5-letter decoded word:",
            },
            "answer": "AEGIS",
            "hints": [
                "Match each symbol left-to-right against the Rosetta key table.",
                "☉ = A, ☽ = E, ☿ = G.",
                "Complete with ♀ = I and ♂ = S to spell AEGIS.",
            ],
        },
        # 13. Binary Decoding
        {
            "category": "Puzzle Dimension",
            "title": "Mainframe Core Dump",
            "description": "Convert the 8-bit ASCII binary bytes extracted from a rogue server's RAM into readable text.",
            "difficulty": "Medium",
            "puzzle_type": "binary_morse",
            "base_xp": 100,
            "payload": {
                "mode": "binary",
                "encoded": "01000011 01001111 01000100 01000101",
                "prompt": "Enter the 4-letter ASCII word:",
            },
            "answer": "CODE",
            "hints": [
                "Each 8-bit group converts to a decimal ASCII code (65 = 'A', 66 = 'B', 67 = 'C').",
                "01000011 = 67 ('C'), 01001111 = 79 ('O').",
                "01000100 = 68 ('D'), 01000101 = 69 ('E') -> CODE.",
            ],
        },
        # 14. Morse Code
        {
            "category": "Puzzle Dimension",
            "title": "Telegraph Line 1912",
            "description": "Decode the telegraph operator's final Morse transmission before the line was severed.",
            "difficulty": "Easy",
            "puzzle_type": "binary_morse",
            "base_xp": 50,
            "payload": {
                "mode": "morse",
                "encoded": "-.- . -.--",
                "prompt": "Enter the 3-letter decoded word:",
            },
            "answer": "KEY",
            "hints": [
                "-.- is K.",
                ". is E.",
                "-.-- is Y -> KEY.",
            ],
        },
        # 15. Logic Grid
        {
            "category": "Puzzle Dimension",
            "title": "The Diplomatic Safe Protocol",
            "description": "Three envoys (Anya, Boris, Clara) each carry one briefcase color (Red, Blue, Gold). Use the clues on the interactive Logic Grid to match them.",
            "difficulty": "Hard",
            "puzzle_type": "logic_grid",
            "base_xp": 200,
            "payload": {
                "rows": ["Anya", "Boris", "Clara"],
                "cols": ["Red", "Blue", "Gold"],
                "clues": [
                    "1. Anya does not carry the Red or Gold briefcase.",
                    "2. Boris never carries the Gold briefcase.",
                ],
                "prompt": "Mark the valid matches on the grid and submit:",
            },
            "answer": json.dumps({"anya": "blue", "boris": "red", "clara": "gold"}),
            "hints": [
                "Clue 1 eliminates Red and Gold for Anya, so Anya must carry Blue.",
                "Since Anya carries Blue and Boris cannot carry Gold (Clue 2), Boris must carry Red.",
                "Clara carries the remaining briefcase: Gold.",
            ],
        },
        # 16. Word Scramble
        {
            "category": "Puzzle Dimension",
            "title": "Anagram of the Cipher Master",
            "description": "Rearrange the scrambled tiles to uncover the core discipline of secret writing.",
            "difficulty": "Easy",
            "puzzle_type": "word_scramble",
            "base_xp": 50,
            "payload": {
                "scrambled": "R Y P C T O",
                "prompt": "Arrange the 6 letters to form the hidden word:",
            },
            "answer": "CRYPTO",
            "hints": [
                "It begins with the letter C.",
                "Common prefix used in cryptography.",
                "C - R - Y - P - T - O.",
            ],
        },
    ]

    for puz in puzzles:
        insert_challenge(conn, cat_map, puz)

    # =========================================================================
    # CATEGORY 3: SECRET VAULT — THE LOST PIRATE VAULT (4 Stages -> Code 4729)
    # =========================================================================
    vault_salt = generate_salt()
    vault_hash = hash_answer("4729", vault_salt)
    vault_cur = conn.execute(
        """
        INSERT INTO rooms (title, description, difficulty, final_code_hash, final_code_salt, bonus_xp, is_active)
        VALUES (?, ?, ?, ?, ?, ?, 1)
        """,
        (
            "The Lost Pirate Vault",
            "Four ancient cryptographic mechanisms guard Captain Blackwood's subterranean treasury. Solve each stage in sequence to recover the 4-digit master combination.",
            "Hard",
            vault_hash,
            vault_salt,
            300,
        ),
    )
    vault_room_id = vault_cur.lastrowid

    vault_stages = [
        {
            "category": "Secret Vault",
            "stage_no": 1,
            "title": "Vault Stage 1 — The Captain's Cipher",
            "description": "Decode Captain Blackwood's Caesar-shifted parchment (shift of 3) to identify where the first vault digit is carved.",
            "difficulty": "Easy",
            "puzzle_type": "caesar_cipher",
            "base_xp": 50,
            "payload": {
                "ciphertext": "ORRN XQGHU WKH OLEUDUB",
                "hint_shift": "Caesar shift of 3 positions.",
                "vault_digit": "4",
                "stage_note": "The carved numeral beneath the Library lectern is 4.",
                "prompt": "Enter the decoded 4-word instruction:",
            },
            "answer": "LOOK UNDER THE LIBRARY",
            "hints": [
                "Shift each letter backward by 3 positions (O -> L, R -> O).",
                "ORRN XQGHU translates to LOOK UNDER.",
                "WKH OLEUDUB translates to THE LIBRARY.",
            ],
        },
        {
            "category": "Secret Vault",
            "stage_no": 2,
            "title": "Vault Stage 2 — The Quartermaster's Verse",
            "description": "Read the first letter of each line in the Quartermaster's logbook to reveal the second vault digit.",
            "difficulty": "Easy",
            "puzzle_type": "acrostic",
            "base_xp": 50,
            "payload": {
                "lines": [
                    "Seven tides have washed across the coral reef,",
                    "Every compass needle trembles toward the north,",
                    "Venture past the sunken galleon at dusk,",
                    "Echoes of the bell will guide your steps,",
                    "Never speak the password aloud.",
                ],
                "vault_digit": "7",
                "stage_note": "The acrostic spells SEVEN, unlocking Vault Digit #2: 7.",
                "prompt": "Enter the spelled-out number hidden in the verse:",
            },
            "answer": "SEVEN",
            "aliases": ["7"],
            "hints": [
                "Examine the first letter of every line from top to bottom.",
                "S - E - V - E - N.",
                "Enter the word SEVEN.",
            ],
        },
        {
            "category": "Secret Vault",
            "stage_no": 3,
            "title": "Vault Stage 3 — The Abyssal Plate",
            "description": "Enhance contrast and brightness on the corroded brass plate to read the third vault digit hidden in the dark corner.",
            "difficulty": "Medium",
            "puzzle_type": "image_mystery",
            "base_xp": 100,
            "payload": {
                "scene_id": "pirate_plate_3",
                "instruction": "Boost Brightness and Contrast to expose the faint digit stamped in the upper-left corner.",
                "vault_digit": "2",
                "stage_note": "The stamped numeral on the brass plate is 2.",
                "prompt": "Enter the single digit revealed in the dark corner:",
            },
            "answer": "2",
            "hints": [
                "Set Brightness to 230% and Contrast to 260%.",
                "Inspect the dark upper-left corner of the image.",
                "The hidden digit is 2.",
            ],
        },
        {
            "category": "Secret Vault",
            "stage_no": 4,
            "title": "Vault Stage 4 — The Three Iron Chests",
            "description": "Three iron chests bear engraved inscriptions. Exactly ONE inscription is true. Deduce which chest holds the final digit.",
            "difficulty": "Hard",
            "puzzle_type": "truth_lies",
            "base_xp": 100,
            "payload": {
                "rule": "Exactly ONE chest displays a true statement.",
                "statements": [
                    {"speaker": "Chest Alpha",
                        "statement": "The final digit is inside Chest Alpha."},
                    {"speaker": "Chest Beta",
                        "statement": "The final digit is NOT inside Chest Alpha."},
                    {"speaker": "Chest Gamma",
                        "statement": "The final digit is NOT inside Chest Gamma."},
                ],
                "options": ["Chest Alpha", "Chest Beta", "Chest Gamma"],
                "vault_digit": "9",
                "stage_note": "Inside Chest Gamma rests an obsidian medallion stamped with 9.",
                "prompt": "Which chest contains the final digit?",
            },
            "answer": "Chest Gamma",
            "aliases": ["Gamma"],
            "hints": [
                "Notice Chest Alpha and Chest Beta contradict each other—so one of them is true, making Chest Gamma's statement FALSE.",
                "If Chest Gamma's statement ('The digit is NOT inside Chest Gamma') is FALSE, where must the digit be?",
                "The final digit is inside Chest Gamma.",
            ],
        },
    ]

    for stage in vault_stages:
        insert_challenge(conn, cat_map, stage, room_id=vault_room_id)
    seed_programming_challenges(conn)
    conn.commit()
    print("[OK] Seeded 3 Investigation Cases, 16 Puzzle Dimension trials, and the 4-stage Lost Pirate Vault (4729).")


def main():
    conn = create_connection(Config.DATABASE_PATH)
    seed_all(conn)
    conn.close()


if __name__ == "__main__":
    main()


NEW_CASES = [
    {
        "category": "Investigation Mode",
        "title": "Case #04: The Lighthouse Signal",
        "description": "The Ardent Point lamp went dark for four minutes. Someone in Harbour House was awake when it happened.",
        "difficulty": "Hard",
        "puzzle_type": "detective_case",
        "base_xp": 220,
        "payload": {
            "case_code": "CASE-INV-004",
            "incident_summary": "At 01:12 the Ardent Point lighthouse lamp went dark for four minutes. The keeper, Edwin Marsh, was found at 01:20 beside the signal panel with a bruise on his temple. The panel log shows a manual override.",
            "suspects": [
                {"id": "tomas", "name": "Tomas Greaves", "role": "Assistant Keeper",
                 "alibi": "Says he was asleep in the bunkhouse from 22:00 until the alarm at 01:25."},
                {"id": "ines", "name": "Ines Carrow", "role": "Harbour Pilot",
                 "alibi": "Claims she was on the pier logging tide data until 01:40."},
                {"id": "gideon", "name": "Gideon Hale", "role": "Shipping Agent",
                 "alibi": "Says he left the harbour office at 00:30 and drove home by the coast road."},
                {"id": "nell", "name": "Nell Ashby", "role": "Cook at Harbour House",
                 "alibi": "Claims she was in the kitchen baking until 01:50."},
            ],
            "evidence": [
                {"id": "EV-401", "title": "Signal Panel Override Log", "category": "Equipment Log",
                 "content": "01:11 - MANUAL OVERRIDE engaged with the keeper's maintenance key. 01:15 - override released. No automatic fault was recorded."},
                {"id": "EV-402", "title": "Bunkhouse Door Sensor", "category": "Access Control",
                 "content": "The bunkhouse door opened at 00:58 and again at 01:09. Both events were logged against the staff fob of Tomas Greaves."},
                {"id": "EV-403", "title": "Pier Tide Notebook", "category": "Witness Record",
                 "content": "Ines Carrow's tide notebook has entries at 00:40, 01:00 and 01:30, all in her own hand. The pier is not visible from the lamp room."},
                {"id": "EV-404", "title": "Coast Road Toll Camera", "category": "Surveillance",
                 "content": "Gideon Hale's car passed the toll camera at 00:42, heading north, away from the lighthouse. No return pass is recorded before 02:10."},
                {"id": "EV-405", "title": "Kitchen Oven Timer", "category": "Household Log",
                 "content": "Nell Ashby's oven timer was set for 01:00 and reset at 01:05 while Nell was at the sink with a witness."},
            ],
            "question": "Identify who turned off the lighthouse lamp, and select the TWO records that prove it.",
        },
        "answer": json.dumps({"suspect": "tomas", "evidence": ["EV-401", "EV-402"]}),
        "hints": [
            "Ask who had a key to the signal panel, and when the doors were opened.",
            "The bunkhouse door was opened twice, once just before the override.",
            "Select Tomas Greaves, with the Signal Panel Override Log (EV-401) and the Bunkhouse Door Sensor (EV-402).",
        ],
    },
    {
        "category": "Investigation Mode",
        "title": "Case #05: The Stolen Golden Trophy",
        "description": "The Kingsbridge Juniors Cup vanished from the school gym trophy cabinet at 17:40. Somebody used a spare key.",
        "difficulty": "Medium",
        "puzzle_type": "detective_case",
        "base_xp": 180,
        "payload": {
            "case_code": "CASE-INV-005",
            "incident_summary": "The Golden Trophy, the Kingsbridge Juniors Cup, was taken from the locked cabinet in the school gym. The glass was not broken. Someone used the spare cabinet key, which was signed out earlier that afternoon.",
            "suspects": [
                {"id": "pike", "name": "Coach Dana Pike", "role": "PE Teacher",
                 "alibi": "Says she was in the staff room marking books until 18:30."},
                {"id": "ito", "name": "Kenji Ito", "role": "Team Captain, age 12",
                 "alibi": "Says he was at the bike rack until 18:00, then went straight home."},
                {"id": "stone", "name": "Ruby Stone", "role": "Head Prefect",
                 "alibi": "Says she was helping set up chairs in the hall until 18:15."},
                {"id": "osei", "name": "Mr. Osei", "role": "Caretaker",
                 "alibi": "Says he locked up at 17:30 and spent the rest of the evening in the boiler room."},
            ],
            "evidence": [
                {"id": "EV-501", "title": "Trophy Cabinet Key Log", "category": "Access Control",
                 "content": "17:22 - Spare cabinet key signed out by R. Stone, 'for chair storage'. 17:58 - Key returned. The sign-out sheet has no return signature."},
                {"id": "EV-502", "title": "Hall Doorway Camera", "category": "Photograph",
                 "photo": {"label": "CCTV STILL - 17:36", "caption": "A figure in a red prefect sash carries a cardboard box through the hall doorway."},
                 "content": "Still image from the hall doorway camera. The figure's face is turned away. The sash is red."},
                {"id": "EV-503", "title": "Bike Rack Photograph", "category": "Photograph",
                 "photo": {"label": "BIKE RACK - 17:50", "caption": "Kenji's bike is still chained up. His bag is in the bike basket, unopened."},
                 "content": "Photograph taken at 17:50. The bike is locked and the bag has not been touched all afternoon."},
                {"id": "EV-504", "title": "Staff Room Sign-In Sheet", "category": "Staff Record",
                 "content": "Coach Pike signed in to the staff meeting at 17:20. Four other teachers confirm she did not leave until 18:30."},
                {"id": "EV-505", "title": "Text Message to Kenji's Mum", "category": "Message Log",
                 "content": "17:31 - Kenji: 'bike is locked, going home now, bringing the cake tin back tomorrow'."},
            ],
            "question": "Identify who took the Golden Trophy, and select the TWO records that prove it.",
        },
        "answer": json.dumps({"suspect": "stone", "evidence": ["EV-501", "EV-502"]}),
        "hints": [
            "Two records mention the cabinet key and the hallway. Who was carrying things around the hall?",
            "The camera photograph shows a red sash. Check who wore one.",
            "Select Ruby Stone with the Trophy Cabinet Key Log (EV-501) and the Hall Doorway Camera (EV-502).",
        ],
    },
    {
        "category": "Investigation Mode",
        "title": "Case #06: The Ice Cream Getaway",
        "description": "The fair's prize tin, full of cash for the Pie Contest, vanished from the prize booth. The thief was last seen running.",
        "difficulty": "Hard",
        "puzzle_type": "detective_case",
        "base_xp": 210,
        "payload": {
            "case_code": "CASE-INV-006",
            "incident_summary": "At 15:00 the prize tin was counted and locked in the prize booth. At 15:10 it was gone. A witness saw someone running towards the back gate with a metal tin under one arm.",
            "suspects": [
                {"id": "gary", "name": "Gary Bloom", "role": "Prize Booth Owner",
                 "alibi": "Says he was counting change at the booth all afternoon and never left it."},
                {"id": "mags", "name": "Mags Dunn", "role": "Pie Contest Judge",
                 "alibi": "Says she was judging pies in the big tent from 14:30 onward."},
                {"id": "tobi", "name": "Tobi Wren", "role": "Fair Volunteer",
                 "alibi": "Says he was on the ferris wheel taking photos of the crowd."},
                {"id": "pat", "name": "Pat Hollis", "role": "Ice Cream Seller",
                 "alibi": "Says she was at her van serving customers the whole afternoon."},
            ],
            "evidence": [
                {"id": "EV-601", "title": "Ferris Wheel Ticket Scan", "category": "Ride Log",
                 "content": "Tobi Wren boarded car 7 at 15:02. The wheel stopped at the top for repairs until 15:12. Car 7 was logged as occupied throughout."},
                {"id": "EV-602", "title": "Ice Cream Van Receipt", "category": "Receipt",
                 "content": "Receipt 2291, 15:08. Three double chocolate cones, paid in cash, twelve pound coins. Issued to P. Hollis."},
                {"id": "EV-603", "title": "Pie Contest Judging Sheet", "category": "Judging Record",
                 "content": "Judge M. Dunn scored entries from 14:30 to 15:20 without leaving her table. Six other judges confirm this."},
                {"id": "EV-604", "title": "Back Gate Car Camera", "category": "Surveillance",
                 "content": "Gary Bloom's car left through the back gate at 15:06 with a metal tin on the passenger seat. The number plate matches the booth owner's car."},
                {"id": "EV-605", "title": "Prize Tin Key Register", "category": "Access Control",
                 "content": "The only key to the prize tin is held by the booth owner. The register shows it was used at 14:55 to lock the tin."},
                {"id": "EV-606", "title": "Park Bench Photograph", "category": "Photograph",
                 "photo": {"label": "PARK BENCH - 15:20", "caption": "A man with a double chocolate cone, sitting on a bench in the park next to the fair."},
                 "content": "Photograph taken at 15:20 in the park next to the fair. The man is eating an ice cream and looks very relaxed for someone who has just been robbed."},
            ],
            "question": "Identify who took the prize tin and where they went next, then select the TWO records that prove it.",
        },
        "answer": json.dumps({"suspect": "gary", "evidence": ["EV-604", "EV-606"]}),
        "hints": [
            "The thief had the only key to the tin. Check the key register.",
            "The car camera and the park photograph both show where the thief went after the robbery.",
            "Select Gary Bloom with the Back Gate Car Camera (EV-604) and the Park Bench Photograph (EV-606).",
        ],
    },
    {
        "category": "Investigation Mode",
        "title": "Case #07: The Missing Robot Dog",
        "description": "Robo-Rex, the robot dog prototype, disappeared from the petting zoo pen during the school open day.",
        "difficulty": "Hard",
        "puzzle_type": "detective_case",
        "base_xp": 210,
        "payload": {
            "case_code": "CASE-INV-007",
            "incident_summary": "Robo-Rex was switched on in its pen at 10:45 and was gone by 11:00. The pen gate was opened with a visitor fob. Nobody saw it leave, but the goats were very upset.",
            "suspects": [
                {"id": "fox", "name": "Lenny Fox", "role": "Zookeeper",
                 "alibi": "Says he was feeding the goats in the barn until noon."},
                {"id": "ada", "name": "Ada Quinn", "role": "Young Inventor, age 14",
                 "alibi": "Says she was at the lemonade stand the whole morning."},
                {"id": "crow", "name": "Benji Crow", "role": "Visiting Engineer",
                 "alibi": "Says he was in the tea tent using the Wi-Fi to check his emails."},
                {"id": "nora", "name": "Nora Pike", "role": "Parent of a Visiting Child",
                 "alibi": "Says she was at the rabbit hutch taking photos of the bunnies."},
            ],
            "evidence": [
                {"id": "EV-701", "title": "Pen Gate Access Log", "category": "Access Control",
                 "content": "10:52 - Gate 3 opened with visitor fob 17. Fob 17 is issued to N. Pike and was logged to no other gate that morning."},
                {"id": "EV-702", "title": "Lemonade Stand Receipts", "category": "Receipt",
                 "content": "Ada Quinn paid for lemonade by card at 10:45, 10:58 and 11:20. The stall staff confirm she did not leave their stall."},
                {"id": "EV-703", "title": "Goat Barn Feeding Chart", "category": "Staff Record",
                 "content": "L. Fox signed the feeding chart at 10:31, 11:04 and 11:40, all inside the barn."},
                {"id": "EV-704", "title": "Tea Tent Wi-Fi Log", "category": "Network Log",
                 "content": "B. Crow's laptop stayed connected to the tea tent network from 10:00 to 11:30 with no break."},
                {"id": "EV-705", "title": "Rabbit Hutch Photo Album", "category": "Photograph",
                 "photo": {"label": "GATE 3 - 10:58", "caption": "A woman in a yellow raincoat crouches by the robot dog's pen, next to an open gate."},
                 "content": "Timestamp 10:58, taken from the photo album of N. Pike. The photograph shows the gate and a woman in a yellow raincoat, not the rabbit hutch."},
            ],
            "question": "Identify who took Robo-Rex, and select the TWO records that disprove their alibi.",
        },
        "answer": json.dumps({"suspect": "nora", "evidence": ["EV-701", "EV-705"]}),
        "hints": [
            "Each suspect's alibi can be checked against a record. Which record names the gate?",
            "The photo album is labelled for the rabbit hutch, but the timestamp says otherwise.",
            "Select Nora Pike with the Pen Gate Access Log (EV-701) and the Gate 3 photo (EV-705).",
        ],
    },
    {
        "category": "Investigation Mode",
        "title": "Case #08: The Glasshouse Archive",
        "description": "Chief Curator Elena Voss was found at her desk in the East Conservatory Archive. The lamp was still on.",
        "difficulty": "Hard",
        "puzzle_type": "detective_case",
        "base_xp": 240,
        "payload": {
            "case_code": "CASE-INV-008",
            "incident_summary": "At 22:05 the Glasshouse estate's night watch found Chief Curator Elena Voss at her desk in the East Conservatory Archive. She had been reading late. The reading lamp was still on. The archive's master key was used that evening and not returned.",
            "victim": {
                "name": "Elena Voss",
                "role": "Chief Curator, Glasshouse Archive"
            },
            "suspects": [
                {
                    "id": "hale",
                    "name": "Marcus Hale",
                    "role": "Estate Architect",
                    "alibi": "Says he was surveying the east wing and never went inside the archive."
                },
                {
                    "id": "okafor",
                    "name": "Nadia Okafor",
                    "role": "Investigative Archivist",
                    "alibi": "Says she was cataloguing in the Sealed Record Corridor until 23:00."
                },
                {
                    "id": "bell",
                    "name": "Arthur Bell",
                    "role": "Senior Groundskeeper",
                    "alibi": "Says he was on the north lawn checking the lamps all evening."
                }
            ],
            "evidence": [
                {
                    "id": "EV-801",
                    "title": "Master Key Register",
                    "category": "Access Control",
                    "content": "21:40 - Master key to the East Conservatory signed out by M. Hale, 'estate survey'. No return signature was ever recorded."
                },
                {
                    "id": "EV-802",
                    "title": "Conservatory Photograph",
                    "category": "Photograph",
                    "photo": {
                        "label": "EAST CONSERVATORY - 22:05",
                        "caption": "The archive desk, lamp on. A man's shadow falls across the bookshelves, carrying a folded estate survey map."
                    },
                    "content": "Photograph taken at 22:05. The desk lamp is on and Elena's reading glasses rest on the blotter. A shadow carrying a folded survey map falls across the shelves."
                },
                {
                    "id": "EV-803",
                    "title": "Forensic Swab Log",
                    "category": "Laboratory",
                    "content": "Brass polish residue found on the archive door handle. The lab note says the polish is used only by the groundskeeping team."
                },
                {
                    "id": "EV-804",
                    "title": "Corridor Access Log",
                    "category": "Access Control",
                    "photo": {
                        "label": "SEALED RECORD CORRIDOR - 21:58",
                        "caption": "Staff card 12 opened the corridor door at 21:58. Card 12 belongs to Nadia Okafor."
                    },
                    "content": "Staff card 12 opened the Sealed Record Corridor at 21:58. The door was closed again at 22:20."
                },
                {
                    "id": "EV-805",
                    "title": "Groundskeeper Shift Sheet",
                    "category": "Staff Record",
                    "content": "A. Bell logged on the north lawn 21:00 to 23:00. The garden lamp sensors confirm his position."
                }
            ],
            "question": "Identify who was in the archive that night, and select the TWO records that prove it."
        },
        "answer": "{\"suspect\": \"hale\", \"evidence\": [\"EV-801\", \"EV-802\"]}",
        "hints": [
            "Who had a way into the archive that did not depend on a door being open?",
            "The photograph shows a shadow, a lamp and a map. Look at what the shadow is carrying.",
            "Select Marcus Hale with the Master Key Register (EV-801) and the Conservatory Photograph (EV-802)."
        ]
    },
]


def seed_new_cases(conn):
    """Adds hand-written cases that are missing. Safe to run on every start-up."""
    cat_map = {r["category_name"]: r["category_id"]
               for r in conn.execute("SELECT category_id, category_name FROM categories").fetchall()}
    if not cat_map:
        return
    for item in NEW_CASES:
        exists = conn.execute("SELECT 1 FROM challenges WHERE title = ?", (item["title"],)).fetchone()
        if not exists:
            insert_challenge(conn, cat_map, item)
    conn.commit()


def seed_puzzle_series(conn):
    """Adds the puzzle series (idempotent): Cipher Chain, Pattern Run, Scramble Vault."""
    from services.puzzle_series import FAMILIES, build_series
    cat_map = {r["category_name"]: r["category_id"]
               for r in conn.execute("SELECT category_id, category_name FROM categories").fetchall()}
    if "Puzzle Dimension" not in cat_map:
        return
    for fam in FAMILIES:
        for item in build_series(fam):
            item = {**item, "category": "Puzzle Dimension"}
            if not conn.execute("SELECT 1 FROM challenges WHERE title = ?", (item["title"],)).fetchone():
                insert_challenge(conn, cat_map, item)
    conn.commit()


def seed_second_vault(conn):
    """The Captain's Ledger: opens only after The Lost Pirate Vault (4729) is unsealed. Idempotent."""
    from services.validation_service import generate_salt, hash_answer
    if conn.execute("SELECT 1 FROM rooms WHERE title = ?", ("The Captain's Ledger",)).fetchone():
        return
    cat_map = {r["category_name"]: r["category_id"]
               for r in conn.execute("SELECT category_id, category_name FROM categories").fetchall()}
    if "Secret Vault" not in cat_map:
        return
    salt = generate_salt()
    cur = conn.execute(
        """
        INSERT INTO rooms (title, description, difficulty, final_code_hash, final_code_salt, bonus_xp, is_active)
        VALUES (?, ?, ?, ?, ?, ?, 1)
        """,
        ("The Captain's Ledger",
         "Captain Blackwood's private ledger is locked behind four more puzzles. Solve them in order to unseal the second vault.",
         "Hard", hash_answer("1837", salt), salt, 400),
    )
    room_id = cur.lastrowid
    stages = [
        {"category": "Secret Vault", "stage_no": 1, "title": "Ledger Stage 1 — The Front Page",
         "description": "The first page is written in a Caesar shift of 5. Read it to find the first digit.",
         "difficulty": "Easy", "puzzle_type": "caesar_cipher", "base_xp": 60,
         "payload": {"ciphertext": "TWTS YMJ QTZRNSL GWTF", "hint_shift": "Shift of 5 places.",
                     "vault_digit": "1", "stage_note": "The first digit is 1.",
                     "prompt": "Enter the decoded page heading:"},
         "answer": "OPEN THE LEDGER BOOK",
         "hints": ["Each letter moved forward by 5 places.", "Look for the word THE.", "The heading has 4 words."]},
        {"category": "Secret Vault", "stage_no": 2, "title": "Ledger Stage 2 — The Doubling Entries",
         "description": "The captain kept his accounts in doubling figures. Continue the sequence.",
         "difficulty": "Easy", "puzzle_type": "number_sequence", "base_xp": 60,
         "payload": {"sequence": [2, 4, 8, 16, 32, "?"], "vault_digit": "8",
                     "stage_note": "The second digit is 8.", "prompt": "Enter the next number:"},
         "answer": "64",
         "hints": ["Look at how each number compares to the one before.", "Each step doubles.", "32 doubled is 64."]},
        {"category": "Secret Vault", "stage_no": 3, "title": "Ledger Stage 3 — The Riddle of the Keys",
         "description": "A riddle is written in the margin, guarding the third digit.",
         "difficulty": "Medium", "puzzle_type": "riddle", "base_xp": 100,
         "payload": {"riddle": "What has keys but can't open locks?", "vault_digit": "3",
                     "stage_note": "The third digit is 3.", "prompt": "Enter your single-word answer:"},
         "answer": "PIANO",
         "hints": ["Think about something with black and white parts.", "It makes music.", "Starts with P."]},
        {"category": "Secret Vault", "stage_no": 4, "title": "Ledger Stage 4 — The Final Entry",
         "description": "The last entry is scrambled. Rebuild the name of the ledger itself.",
         "difficulty": "Hard", "puzzle_type": "word_scramble", "base_xp": 120,
         "payload": {"scrambled": "R E D G E L", "vault_digit": "7",
                     "stage_note": "The last digit is 7.", "prompt": "Arrange the letters into the word:"},
         "answer": "LEDGER",
         "hints": ["It is the book itself.", "Starts with L.", "Six letters."]},
    ]
    for stage in stages:
        insert_challenge(conn, cat_map, stage, room_id=room_id)
    conn.commit()
