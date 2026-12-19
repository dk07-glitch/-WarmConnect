import json
import os
from matching_algorithm import match_donations

def save_allocations(allocations):

    output_file = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "data",
        "allocation_output.json"
    )

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(allocations, file, indent=4)

    print("\nAllocation results saved successfully!")
    print("File:", output_file)

def allocate_resources(temperature=15):

    matches = match_donations(temperature)

    allocations = []

    for match in matches:

        allocation = {
            "ngo_name": match["ngo_name"],
            "donation_id": match["donation_id"],
            "item": match["item"],
            "quantity": match["allocated_quantity"],
            "priority": match["priority_level"],
            "priority_score": match["priority_score"],
            "status": "Allocated"
        }

        allocations.append(allocation)

    return allocations


def display_allocations():

    allocations = allocate_resources(temperature=8)

    print("\n===== RESOURCE ALLOCATION REPORT =====")

    if not allocations:
        print("No resources available for allocation.")
        return

    for item in allocations:

        print("\nNGO:", item["ngo_name"])
        print("Donation ID:", item["donation_id"])
        print("Item:", item["item"])
        print("Quantity:", item["quantity"])
        print("Priority:", item["priority"])
        print("Status:", item["status"])

    print("\nTotal allocations:", len(allocations))


if __name__ == "__main__":
    display_allocations()
