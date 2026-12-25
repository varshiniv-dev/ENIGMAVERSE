from services.scoring_service import calculate_level, calculate_score


def test_scoring_formula_and_floor():
    # Base 100, 0 hints, 0 wrong -> 100
    assert calculate_score(100, 0, 0) == 100
    # Base 100, 2 hints (-30), 2 wrong (-10) -> 60
    assert calculate_score(100, 2, 2) == 60
    # Minimum 20% floor -> 20
    assert calculate_score(100, 3, 20) == 20
    # Speed bonus (+10%) when completed in <= half time
    assert calculate_score(100, 0, 0, elapsed_sec=20, time_limit_sec=60) == 110


def test_level_progression():
    assert calculate_level(0) == 1
    assert calculate_level(249) == 1
    assert calculate_level(250) == 2
    assert calculate_level(750) == 4
