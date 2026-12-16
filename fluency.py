import re


def analyze_vocal_fluency(transcript):
    """
    Counts filler words and calculates fluency score.
    Returns: (int: Filler Count, float: Penalty, dict: Breakdown)
    """
    filler_map = {
        "umm": r"\bumm+\b",
        "aaa": r"\baaa+\b",
        "uhh": r"\buhh+\b",
        "like": r"\blike\b",
        "basically": r"\bbasically\b",
        "actually": r"\bactually\b"
    }

    total_fillers = 0
    breakdown = {}

    text = transcript.lower()
    for word, pattern in filler_map.items():
        count = len(re.findall(pattern, text))
        breakdown[word] = count
        total_fillers += count

    # Mathematical Penalty Logic
    # Every filler word reduces fluency by 1.5%
    penalty = round(total_fillers * 1.5, 2)

    return total_fillers, penalty, breakdown