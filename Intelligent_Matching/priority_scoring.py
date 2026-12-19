
def calculate_priority(urgency, temperature, required_quantity):
    """
    Calculate NGO priority score.
    Higher score means higher priority.
    """

    score = 0

    # Urgency score
    urgency_scores = {
        "high": 50,
        "medium": 30,
        "low": 10
    }

    score += urgency_scores.get(urgency.lower(), 0)

    # Weather score
    if temperature <= 10:
        score += 30
    elif temperature <= 18:
        score += 20
    elif temperature <= 25:
        score += 10

    # Requirement score
    if required_quantity >= 30:
        score += 20
    elif required_quantity >= 15:
        score += 10
    else:
        score += 5

    return score


def get_priority_level(score):
    if score >= 80:
        return "Critical"
    elif score >= 60:
        return "High"
    elif score >= 40:
        return "Medium"
    else:
        return "Low"


if __name__ == "__main__":

    score = calculate_priority(
        urgency="high",
        temperature=8,
        required_quantity=35
    )

    print("Priority Score:", score)
    print("Priority Level:", get_priority_level(score))
