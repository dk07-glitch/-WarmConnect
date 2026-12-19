
import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DONATION_FILE = os.path.join(
    BASE_DIR, "data", "donations.json"
)


def load_donations():
    """Read donation details from JSON file."""
    try:
        with open(DONATION_FILE, "r", encoding="utf-8") as file:
            donations = json.load(file)

        if not isinstance(donations, list):
            raise ValueError("Donation data must be a list.")

        print("Donation data loaded successfully!")
        return donations

    except FileNotFoundError:
        print("Donation file not found.")
        return []

    except json.JSONDecodeError:
        print("Invalid JSON format.")
        return []


def get_available_donations():
    donations = load_donations()

    available = [
        donation for donation in donations
        if donation.get("status", "").lower() == "available"
        and isinstance(donation.get("quantity"), int)
        and donation["quantity"] > 0
    ]

    return available


def display_donations():
    donations = get_available_donations()

    print("\n--- AVAILABLE DONATIONS ---")

    for donation in donations:
        print(
            f"ID: {donation['donation_id']} | "
            f"Item: {donation['item']} | "
            f"Quantity: {donation['quantity']} | "
            f"Location: {donation['location']}"
        )


if __name__ == "__main__":
    display_donations()
