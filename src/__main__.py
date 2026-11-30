from pathlib import Path
from src.build_ics import build_ics
from src.file_ops import select_file, save_file, digest_csv
import traceback

def main():
    """
    main function to run the ICS Schedule Generator program
    """

    # Select the input CSV file
    csv_path = select_file(
        title="Select Student Schedule CSV File",
        filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
    )
    if not csv_path:
        print("No CSV file selected. Exiting.")
        return

    save_path = save_file(
        title="Save ICS File as",
        filetypes=[("ICS Files", "*.ics"), ("All Files", "*.*")],
        default_extension=".ics"
    )
    if not save_path:
        print("No save location selected. Exiting.")
        return

    schedules = digest_csv(csv_path)
    print(f"Read {len(schedules)} courses from {csv_path}")

    build_ics(save_path, schedules)
    print(f"ICS file saved to {save_path}")
    print(f"If you run into any errors, please email agehlbach@champlain.edu with screenshots and a description of the problem")
    input("Press Enter to close program")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        traceback.print_exc()
        input("Program Crashed! Please email agehlbach@champlain.edu with screenshots and a description of the problem")


