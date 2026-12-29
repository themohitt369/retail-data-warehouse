
from src.main import run_pipeline
from src.analytics import run_analytics


def display_menu():
    """Display the project execution menu."""

    print("\n" + "=" * 45)
    print("       RETAIL DATA WAREHOUSE")
    print("=" * 45)

    print("\nWhat would you like to do?\n")

    print("1. Run ETL Pipeline")
    print("2. Generate Analytical Report")
    print("3. Run Complete Project (ETL + Analytics)")
    print("0. Exit")

    print("\n" + "=" * 45)


def execute_choice(choice):
    """Execute the operation selected by the user."""

    if choice == "1":

        print("\nStarting ETL Pipeline...\n")
        success = run_pipeline()

        if not success:
            print("\nETL pipeline stopped due to validation failure.")
            return

    elif choice == "2":

        print("\nStarting Analytical Reporting...\n")
        run_analytics()

    elif choice == "3":

        print("\nSTEP 1: ETL PIPELINE\n")

        success = run_pipeline()

        if not success:
            print("\nAnalytics skipped because ETL failed.")
            return

        print("\nSTEP 2: ANALYTICAL REPORTING\n")
        run_analytics()

    print("\nOperation finished.")


def main():
    """Run the interactive project menu."""

    while True:

        display_menu()

        choice = input("Enter your choice (0-3): ").strip()

        if choice == "0":
            print("\nExiting Retail Data Warehouse.")
            break

        elif choice in ("1", "2", "3"):

            try:
                execute_choice(choice)

            except Exception as error:
                print("\nPROJECT EXECUTION FAILED")
                print(f"Error: {error}")

            input("\nPress Enter to return to the main menu...")

        else:
            print("\nInvalid choice. Please enter 0, 1, 2, or 3.")
            input("Press Enter to continue...")


if __name__ == "__main__":
    main()
