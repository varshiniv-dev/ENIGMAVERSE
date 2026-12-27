"""Plain-language descriptions of every puzzle type, shown in the Puzzle Tab."""

TYPE_INFO = {
    "caesar_cipher": ("Caesar Cipher", "Every letter was shifted along the alphabet. Find the shift and read the message."),
    "binary_morse": ("Binary and Morse", "Machines and telegraph operators sent messages as 1s and 0s, or as dots and dashes."),
    "number_sequence": ("Number Patterns", "Each sequence follows a hidden rule. Work out the rule to predict the next number."),
    "word_scramble": ("Word Scramble", "Letters were tossed out of order. Rebuild the word from the tiles."),
    "riddle": ("Riddles", "Short, sly questions with a single-word answer. Read carefully, the answer hides in plain sight."),
    "acrostic": ("Acrostic", "A hidden word is spelled by the first letter of every line."),
    "image_mystery": ("Image Mystery", "A dark photograph hides a code. Adjust brightness and contrast to reveal it."),
    "truth_lies": ("Truth and Lies", "Some of the statements are false. Work out who is telling the truth."),
    "mirror_writing": ("Mirror Writing", "The message is written backwards. Flip it to read it."),
    "pattern_recognition": ("Pattern Grid", "Each row follows the same rule. Find the missing cell."),
    "map_mystery": ("Map Triangulation", "Clues point to a place on a map. Narrow down the location."),
    "timeline_puzzle": ("Timeline", "Put the events in the order they really happened."),
    "audio_mystery": ("Signal Beacon", "A signal was sent in pulses. Count the pattern and decode it."),
    "symbol_decoding": ("Symbol Key", "Each symbol stands for a letter in a key. Translate the word."),
    "logic_grid": ("Logic Grid", "Use the clues to match each person with their item."),
}


def describe(puzzle_type: str) -> tuple[str, str]:
    return TYPE_INFO.get(puzzle_type, (puzzle_type.replace("_", " ").title(), "Solve the puzzle."))
