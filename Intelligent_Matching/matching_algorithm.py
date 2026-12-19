
from donation_handler import get_available_donations
from ngo_handler import get_pending_needs
from priority_scoring import calculate_priority, get_priority_level
from weather_api import get_temperature

def match_donations(temperature=15):

    donations = get_available_donations()
    ngos = get_pending_needs()

    matches = []

    for ngo in ngos:

        remaining_need = ngo["required_quantity"]

        for donation in donations:

            if remaining_need <= 0:
                break

            if donation["quantity"] <= 0:
                continue

            # Match item and location
            if (
                donation["item"].lower() == ngo["item"].lower()
                and donation["location"].lower() == ngo["location"].lower()
            ):

                allocated = min(
                    donation["quantity"],
                    remaining_need
                )

                score = calculate_priority(
                    ngo["urgency"],
                    temperature,
                    ngo["required_quantity"]
                )

                matches.append({
                    "ngo_name": ngo["ngo_name"],
                    "donation_id": donation["donation_id"],
                    "item": donation["item"],
                    "allocated_quantity": allocated,
                    "priority_score": score,
                    "priority_level": get_priority_level(score)
                })

                donation["quantity"] -= allocated
                remaining_need -= allocated

    return sorted(
        matches,
        key=lambda x: x["priority_score"],
        reverse=True
    )

if __name__ == "__main__":

    temperature = get_temperature("Vaniyambadi")

    if temperature is None:
        print("Weather unavailable. Using default temperature.")
        temperature = 15

    print("Current Temperature:", temperature, "°C")

    results = match_donations(temperature=temperature)

    for match in results:
        print(match)