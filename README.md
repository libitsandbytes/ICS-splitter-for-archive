# Split an ICS file...
A lot of systems allow to share calendar availability using an ICS file.

The problem is with the years passing, the ICS keeps sharing the entire event list, even the ones from previous years. This means, more bandwidth, more ressources and slow systems everytime the ICS is loaded.

To mitigate the problem, I decided to archive old events once a year. For that, I needed I script to split the ICS file into two files, one before a specific year, and one on or after a specific year. This script simply does that.

# How to use

1. Save it as a Python file (e.g., split_my_cal.py) or get it using GIT.
2. Make sure you have python installed with the icalendar library: pip install icalendar
3. Run from your terminal: python split_my_cal.py your_calendar.ics --year 2025

# Arguments

As arguments you have to provide the ics file.

The year is optional, the script will use 2025 if not specified. If you put 2025 as year argument, it means the split date is January 1st of 2025. Therefore your will have a file "before" containing all the events until December 31st 2024 and a file "after" containing any event from or on January 1st 2025. 
