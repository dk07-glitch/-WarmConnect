
from donation_handler import load_donations
from ngo_handler import load_ngo_needs
from data_validator import validate_donation, validate_ngo
from weather_api import get_temperature
from resource_allocation import allocate_resources, save_allocations

def run_warmconnect():

    print("\n================================")
    print("       WAR MCONNECT SYSTEM")
    print("================================")

    # Step 1: Load data
    donations = load_donations()
    ngos = load_ngo_needs()

    # Step 2: Validate data
    valid_donations = all(
        validate_donation(item) for item in donations
    )

    valid_ngos = all(
        validate_ngo(ngo) for ngo in ngos
    )

    if not valid_donations or not valid_ngos:
        print("Data validation failed!")
        return

    print("\nData validation successful!")

    # Step 3: Get live weather
    temperature = get_temperature("Vaniyambadi")

    if temperature is None:
        print("Weather unavailable. Using 15°C.")
        temperature = 15

    print("Current Temperature:", temperature, "°C")

    # Step 4: Allocate resources
    allocations = allocate_resources(temperature)
    save_allocations(allocations)

    # Step 5: Display final report
    print("\n===== FINAL ALLOCATION REPORT =====")

    if not allocations:
        print("No matching donations available.")
        return

    for item in allocations:
        print("\nNGO:", item["ngo_name"])
        print("Item:", item["item"])
        print("Quantity:", item["quantity"])
        print("Priority:", item["priority"])
        print("Status:", item["status"])

    print("\nTotal allocations:", len(allocations))
    print("\nWarmConnect execution completed!")


if __name__ == "__main__":
    run_warmconnect()
    
