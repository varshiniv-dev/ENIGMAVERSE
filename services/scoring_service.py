import math


def calculate_score(
    base_xp: int,
    hints_used: int,
    wrong_attempts: int,
    elapsed_sec: float | None = None,
    time_limit_sec: int = 0,
) -> int:
    """
    Score = Base XP - (15% of Base XP * hints used) - (5% of Base XP * wrong attempts)
    +10% speed bonus if completed within half of allowed time (when timed).
    Minimum award: 20% of base XP.
    """
    penalty_hints = 0.15 * base_xp * max(0, hints_used)
    penalty_attempts = 0.05 * base_xp * max(0, wrong_attempts)
    raw_score = base_xp - penalty_hints - penalty_attempts

    if (
        time_limit_sec > 0
        and elapsed_sec is not None
        and 0 <= elapsed_sec <= (time_limit_sec / 2.0)
    ):
        raw_score += 0.10 * base_xp

    min_award = math.ceil(0.20 * base_xp)
    return max(min_award, int(round(raw_score)))


def calculate_level(total_xp: int) -> int:
    return 1 + (max(0, total_xp) // 250)


def get_rank_title(level: int) -> str:
    if level >= 12:
        return "Grand Cipher Architect"
    if level >= 9:
        return "Director of Intelligence"
    if level >= 6:
        return "Senior Cryptanalyst"
    if level >= 4:
        return "Lead Field Detective"
    if level >= 2:
        return "Junior Investigator"
    return "Probationary Agent"


def get_level_progress(total_xp: int) -> dict:
    level = calculate_level(total_xp)
    current_floor = (level - 1) * 250
    next_threshold = level * 250
    xp_in_level = total_xp - current_floor
    pct = min(100, int((xp_in_level / 250) * 100))
    return {
        "level": level,
        "rank": get_rank_title(level),
        "total_xp": total_xp,
        "xp_in_level": xp_in_level,
        "xp_needed": 250,
        "next_threshold": next_threshold,
        "percent": pct,
    }


RANK_TITLES = {
    1: "Recruit",
    2: "Trainee Detective",
    3: "Field Investigator",
    4: "Cipher Specialist",
    5: "Senior Detective",
    6: "Master Investigator",
    7: "Grand Archivist",
}


def get_rank_title(level: int) -> str:
    if level <= 1:
        return RANK_TITLES[1]
    if level >= 7:
        return RANK_TITLES[7]
    return RANK_TITLES.get(level, "Field Investigator")
