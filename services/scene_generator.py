"""Procedural crime scenes. The same seed always builds the same case, so the
server can rebuild any scene from its seed and the answer never has to be
stored or sent to the browser."""
import random

MAX_SEED = 10 ** 9

LOCATIONS = [
    {"name": "Harbourside Lighthouse", "places": ["the lighthouse stairs", "the harbour pier", "the keeper's cottage"],
     "rooms": ["lamp room", "keeper's office", "signal store"],
     "objects": ["Keeper's logbook", "Lamp room switch", "Rope locker", "Radio set", "Tide chart", "Lantern hook"],
     "sky": ["#06121c", "#16324a", "#b9d3de"]},
    {"name": "Midnight Mountain Express", "places": ["the dining car", "the sleeper carriage", "the buffet car"],
     "rooms": ["guard's compartment", "baggage car", "observation deck"],
     "objects": ["Conductor's manifest", "Brake lever", "Ticket punch", "Window latch", "Telegraph key", "Luggage tag"],
     "sky": ["#0d0a1a", "#2a2347", "#d8c9e8"]},
    {"name": "Observatory on Black Hill", "places": ["the dome", "the telescope gallery", "the library"],
     "rooms": ["telescope room", "star chart archive", "projection booth"],
     "objects": ["Star chart", "Telescope lock", "Observation notebook", "Dome shutter cord", "Eyepiece case", "Brass clock"],
     "sky": ["#050814", "#1b2452", "#a7b4e0"]},
    {"name": "Candlelit Masquerade Villa", "places": ["the ballroom", "the garden terrace", "the wine cellar"],
     "rooms": ["card room", "cellar", "music room"],
     "objects": ["Guest list", "Silver candlestick", "Torn mask", "Wine bottle", "Music box", "Velvet glove"],
     "sky": ["#1a0b12", "#3b1a2a", "#f0c9b4"]},
    {"name": "Flooded Archive", "places": ["the reading room", "the map vault", "the loading dock"],
     "rooms": ["map vault", "reading room", "catalogue office"],
     "objects": ["Index card box", "Water gauge", "Catalogue ledger", "Vault key hook", "Ink bottle", "Map tube"],
     "sky": ["#0a1a18", "#1f4a44", "#bfe6dc"]},
    {"name": "Night Market Warehouse", "places": ["the spice stalls", "the loading bay", "the back office"],
     "rooms": ["cold store", "back office", "shipping room"],
     "objects": ["Shipping manifest", "Padlock", "Lantern", "Crate stencil", "Cash tin", "Weighing scale"],
     "sky": ["#14100a", "#3d2c14", "#f2d28f"]},
]

VICTIMS = ["Imogen Vale", "Rafi Okonjo", "Lina Marchetti", "Tobias Reyne", "Ada Mirza", "Felix Orrell",
           "Noor Haddad", "Ezra Quill", "Sofia Brandt", "Idris Vance"]

SUSPECT_NAMES = [
    ("Marta Kell", "Caretaker"), ("Dev Anand", "Engineer"), ("Helena Strand", "Journalist"),
    ("Jonah Park", "Night porter"), ("Yara Haddon", "Accountant"), ("Silas Moreau", "Antiques dealer"),
    ("Priya Nair", "Doctor"), ("Leon Castell", "Photographer"),
]

ITEMS = ["silver pen", "torn glove", "brass key", "wool scarf", "pocket watch", "red ribbon", "steel cufflink"]
TIMES = ["21:40", "22:15", "23:05", "23:50", "00:20", "01:10"]

SILLY_ITEMS = ["Golden Trophy", "Championship Cake", "Bike Helmet", "Class Hamster", "Robot Dog",
                "Grandma's Ukulele", "Birthday Ice Cream Tub", "Lucky Rubber Duck"]

SILLY_LOCATIONS = [
    {"name": "the school gym", "places": ["the trophy cabinet", "the scoreboard", "the equipment shed"],
     "rooms": ["trophy cabinet", "equipment shed", "changing room"],
     "objects": ["Whistle", "Muddy sneaker", "Lost-and-found box", "Clipboard", "Bag of marbles", "Sports drink"],
     "sky": ["#101a10", "#244024", "#cdeccd"]},
    {"name": "the petting zoo", "places": ["the goat pen", "the feed barrel", "the ticket hut"],
     "rooms": ["goat pen", "feed store", "ticket hut"],
     "objects": ["Half-eaten carrot", "Goat bell", "Ticket stub", "Muddy wellington", "Bucket", "Hay bale"],
     "sky": ["#1a1408", "#4a3a1a", "#f0dca0"]},
    {"name": "the county fair", "places": ["the ferris wheel", "the prize booth", "the lemonade stand"],
     "rooms": ["prize booth", "tent", "ferris wheel cabin"],
     "objects": ["Candyfloss stick", "Sticky receipt", "Raffle ticket", "Balloon", "Popcorn box", "Fair map"],
     "sky": ["#1b0b1f", "#43204a", "#ffd1a6"]},
    {"name": "the public library", "places": ["the reading room", "the returns desk", "the stairwell"],
     "rooms": ["reading room", "returns desk", "stairwell"],
     "objects": ["Overdue book", "Library card", "Pencil stub", "Sticky note", "Cold tea", "Bookmark"],
     "sky": ["#0f0d08", "#2e2a1c", "#e8e0c4"]},
    {"name": "the water park", "places": ["the slide tower", "the changing room", "the snack bar"],
     "rooms": ["slide tower", "changing room", "snack bar"],
     "objects": ["Wet towel", "Flip-flop", "Sunscreen bottle", "Ice cream receipt", "Locker key", "Swim cap"],
     "sky": ["#07202a", "#124a5c", "#bff0ff"]},
]

SILLY_SUSPECTS = [
    ("Marta Kell", "Head of the Bake Sale"), ("Dev Anand", "Unicycle Instructor"),
    ("Helena Strand", "Class Gossip Reporter"), ("Jonah Park", "Ice Cream Van Driver"),
    ("Yara Haddon", "Tuck Shop Accountant"), ("Silas Moreau", "Pigeon Whisperer"),
    ("Priya Nair", "School Nurse"), ("Leon Castell", "Official Balloon Inflator"),
]

SLOTS_HOTSPOT = [(90, 120, 110, 90), (360, 70, 120, 70), (640, 330, 130, 90), (300, 300, 80, 60), (740, 90, 90, 90)]
SLOTS_CHARACTER = [(150, 220), (520, 230), (740, 230)]


def _slug(name: str) -> str:
    return name.lower().replace(" ", "_")


def build_scene(seed: int) -> dict:
    rng = random.Random(seed)
    silly = random.Random(f"silly-{seed}").random() < 0.5
    if silly:
        loc = rng.choice(SILLY_LOCATIONS)
        victim = rng.choice(SILLY_ITEMS)
        picked = rng.sample(SILLY_SUSPECTS, 3)
    else:
        loc = rng.choice(LOCATIONS)
        victim = rng.choice(VICTIMS)
        picked = rng.sample(SUSPECT_NAMES, 3)
    suspects = [{"id": _slug(n), "name": n, "role": r} for n, r in picked]
    culprit = rng.choice(suspects)
    innocents = [s for s in suspects if s is not culprit]
    room = rng.choice(loc["rooms"])
    item = rng.choice(ITEMS)
    time = rng.choice(TIMES)
    place = rng.choice(loc["places"])
    objects = rng.sample(loc["objects"], 5)
    slots = SLOTS_HOTSPOT[:]
    rng.shuffle(slots)
    char_slots = SLOTS_CHARACTER[:]
    rng.shuffle(char_slots)

    cn = culprit["name"]
    culprit_clues = [
        f"{cn} was seen leaving the {room} shortly before {time}.",
        f"A {item} belonging to {cn} was found at the scene.",
        f"The {room} was locked from the inside, and only {cn} carried a key to it.",
    ]
    innocent_clues = [
        f"{innocents[0]['name']} was on camera in {place} at {time}, far from the {room}.",
        f"{innocents[1]['name']} signed the late shift book in {place} at {time}.",
    ]
    clue_texts = {}
    hotspots = []
    evidence = [(f"c_h{i}", t) for i, t in enumerate(culprit_clues + innocent_clues)]
    rng.shuffle(evidence)
    for i, label in enumerate(objects):
        clue_id, text = evidence[i]
        clue_texts[clue_id] = text
        x, y, w, h = slots[i]
        hotspots.append({"id": f"h{i}", "label": label, "x": x, "y": y, "w": w, "h": h,
                         "clue": clue_id, "text": f"Closer inspection. {text}"})

    characters = {}
    culprit_clue_ids = [c for c, t in evidence if t in culprit_clues]
    for idx, person in enumerate(suspects):
        is_culprit = person is culprit
        cx, cy = char_slots[idx]
        if is_culprit:
            alibi = f"I was in my room the whole evening. Ask anyone. I never went near the {room}."
            second_label = f"Someone saw you near the {room}. Explain."
            second_reply = f"Fine. I was in the {room} at {time}, but I did not touch {victim}."
            requires = culprit_clue_ids[0]
            reveal_text = f"Under pressure, {cn} admits being in the {room} at {time}."
        else:
            alibi = f"I was in {place} all night. I hardly moved from there."
            second_label = "Can anyone confirm where you were?"
            second_reply = f"Yes. I was signing the book in {place} at {time}, and the staff will tell you so."
            requires = culprit_clue_ids[1]
            reveal_text = f"{person['name']} confirms the timing and is cleared of the {room} visit."
        reveal_id = f"c_i{idx}"
        clue_texts[reveal_id] = reveal_text
        characters[person["id"]] = {
            "name": person["name"], "role": person["role"], "x": cx, "y": cy,
            "options": [
                {"id": "alibi", "label": "Where were you that night?", "reply": alibi,
                 "requires": None, "reveals": None},
                {"id": "pressed", "label": second_label, "reply": second_reply,
                 "requires": requires, "reveals": reveal_id},
            ],
        }

    if silly:
        title = f"The Case of the {victim}"
        briefing = (
            f"The {victim.lower()} vanished from {loc['name']} at {time}. Three suspects were nearby, "
            f"and one of them is suspiciously sticky with ice cream. Walk the scene, question everyone, "
            f"and find out who took it. Gather at least 3 pieces of evidence before you accuse anyone."
        )
    else:
        title = f"The {victim} Case"
        briefing = (
            f"{victim} was found at the {loc['name']} with the lights off and the door bolted from inside. "
            f"Three people were on the premises that night. Walk the scene, inspect what looks wrong, "
            f"and question each suspect. Gather at least 3 pieces of evidence before you accuse anyone."
        )

    return {
        "title": title,
        "briefing": briefing,
        "location": loc["name"],
        "canvas": {"width": 880, "height": 480},
        "start": {"x": 430, "y": 380},
        "palette": {"sky": loc["sky"]},
        "hotspots": hotspots,
        "clues": clue_texts,
        "characters": characters,
        "suspects": {s["id"]: s["name"] for s in suspects},
        "answer": culprit["id"],
        "hints": [
            "Not every alibi survives the clues. Start with the people whose stories don't match the evidence.",
            f"Someone had a reason to be in the {room}. Ask who could get inside it.",
            f"Count the evidence. The name {cn} appears in more of it than anyone else's.",
        ],
    }
