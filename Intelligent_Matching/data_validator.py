
def validate_donation(donation):

    required_fields = [
        "donation_id",
        "item",
        "quantity",
        "location",
        "status"
    ]

    for field in required_fields:
        if field not in donation or not donation[field]:
            return False

    if not isinstance(donation["quantity"], int):
        return False

    if donation["quantity"] <= 0:
        return False

    return True


def validate_ngo(ngo):

    required_fields = [
        "ngo_id",
        "ngo_name",
        "item",
        "required_quantity",
        "location",
        "urgency"
    ]

    for field in required_fields:
        if field not in ngo or not ngo[field]:
            return False

    if not isinstance(ngo["required_quantity"], int):
        return False

    if ngo["required_quantity"] <= 0:
        return False

    if ngo["urgency"].lower() not in [
        "high", "medium", "low"
    ]:
        return False

    return True


if __name__ == "__main__":

    sample_donation = {
        "donation_id": "D001",
        "item": "Blankets",
        "quantity": 50,
        "location": "Vaniyambadi",
        "status": "available"
    }

    sample_ngo = {
        "ngo_id": "N001",
        "ngo_name": "Hope Shelter",
        "item": "Blankets",
        "required_quantity": 35,
        "location": "Vaniyambadi",
        "urgency": "high"
    }

    print("Donation Valid:", validate_donation(sample_donation))
    print("NGO Valid:", validate_ngo(sample_ngo))
