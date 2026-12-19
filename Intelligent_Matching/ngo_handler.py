
import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

NGO_FILE = os.path.join(
    BASE_DIR, "data", "ngo_needs.json"
)


def load_ngo_needs():
    """Load NGO requirements from JSON file."""
    try:
        with open(NGO_FILE, "r", encoding="utf-8") as file:
            needs = json.load(file)

        if not isinstance(needs, list):
            raise ValueError("NGO data must be a list.")

        print("NGO needs loaded successfully!")
        return needs

    except FileNotFoundError:
        print("NGO needs file not found.")
        return []

    except json.JSONDecodeError:
        print("Invalid NGO JSON format.")
        return []


def get_pending_needs():
    needs = load_ngo_needs()

    return [
        ngo for ngo in needs
        if isinstance(ngo.get("required_quantity"), int)
        and ngo["required_quantity"] > 0
    ]


def display_ngo_needs():
    needs = get_pending_needs()

    print("\n--- NGO REQUIREMENTS ---")

    for ngo in needs:
        print(
            f"NGO: {ngo['ngo_name']} | "
            f"Item: {ngo['item']} | "
            f"Quantity: {ngo['required_quantity']} | "
            f"Urgency: {ngo['urgency']} | "
            f"Location: {ngo['location']}"
        )


if __name__ == "__main__":
    display_ngo_needs()
