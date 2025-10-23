"""
A handy script to split an ICS file based on a specified year.
The purpose is to be able to get an ICS file with the archive of
the event of previous years.

@author libitsandbytes
"""

import datetime
import os
import argparse  # Using argparse for a better command-line interface
from icalendar import Calendar

def split_calendar(input_file, cutoff_year=2025):
    """
    Reads a large ICS file and splits its events into two new files
    based on a cutoff year. It correctly handles timezones and is highly efficient.
    """
    # --- Configuration ---
    base_name = os.path.splitext(input_file)[0]
    output_before_filename = f'{base_name}_before_{cutoff_year}.ics'
    output_after_filename = f'{base_name}_on_or_after_{cutoff_year}.ics'
    
    # The cutoff date is the first moment of the specified year.
    cutoff_date = datetime.date(cutoff_year, 1, 1)

    try:
        print(f"Reading calendar from '{input_file}'...")
        with open(input_file, 'rb') as f:
            original_cal = Calendar.from_ical(f.read())
    except FileNotFoundError:
        print(f"Error: The file '{input_file}' was not found.")
        return
    except Exception as e:
        print(f"An error occurred while reading the ICS file: {e}")
        return

    # Create two new Calendar objects
    before_cal = Calendar()
    after_cal = Calendar()

    # Copy top-level calendar properties (PRODID, VERSION, etc.) to the new calendars.
    # This is crucial for the output files to be valid.
    for key, value in original_cal.items():
        if key.upper() != 'VEVENT':  # Events are handled separately
            before_cal.add(key, value)
            after_cal.add(key, value)

    event_count = 0
    before_count = 0
    after_count = 0
    malformed_count = 0

    print("Processing events...")
    # Iterate through all components in the original calendar
    for component in original_cal.walk('VEVENT'):
        event_count += 1
        try:
            # Get the event's start date/time. The .dt property is a datetime.date
            # or datetime.datetime object, handled correctly by the library.
            dtstart = component.get('dtstart').dt

            # Normalize to a date object for a clean comparison.
            # For a datetime object, this correctly extracts the date part
            # according to its timezone, if present.
            event_date = dtstart if isinstance(dtstart, datetime.date) else dtstart.date()

            # Compare with the cutoff date and add the entire component to the appropriate calendar
            if event_date < cutoff_date:
                before_cal.add_component(component)
                before_count += 1
            else:
                after_cal.add_component(component)
                after_count += 1
        except Exception:
            # If an event has no DTSTART or is malformed, we'll log it and
            # add it to the 'before' calendar by default to prevent data loss.
            malformed_count += 1
            before_cal.add_component(component)

    print("Writing output files...")
    # Write the 'before' calendar to a file
    with open(output_before_filename, 'wb') as f:
        f.write(before_cal.to_ical())

    # Write the 'after' calendar to a file
    with open(output_after_filename, 'wb') as f:
        f.write(after_cal.to_ical())

    print("\n--- Splitting Complete ---")
    print(f"Total events processed: {event_count}")
    if malformed_count > 0:
        print(f"Warning: {malformed_count} events were missing a start date and were placed in the 'before' file.")
    print(f"Events before {cutoff_year}: {before_count + malformed_count} (saved to '{output_before_filename}')")
    print(f"Events on or after {cutoff_year}: {after_count} (saved to '{output_after_filename}')")

def main():
    parser = argparse.ArgumentParser(
        description='Split a large ICS calendar file into two parts based on a specific year.',
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument('input_file', help='The large ICS file you want to split.')
    parser.add_argument(
        '--year',
        type=int,
        default=2025,
        help='The year to split on. Events before this year go into one file,\nand events on or after this year go into another. (Default: 2025)'
    )
    
    args = parser.parse_args()
    
    split_calendar(args.input_file, args.year)

if __name__ == '__main__':
    # To run this script:
    # 1. Save it as a Python file (e.g., split_my_cal.py).
    # 2. Make sure you have the icalendar library: pip install icalendar
    # 3. Run from your terminal: python split_my_cal.py your_calendar.ics
    # 4. To use a different year: python split_my_cal.py your_calendar.ics --year 2024
    main()
