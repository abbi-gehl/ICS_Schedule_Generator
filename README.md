# ICS Schedule Generator
### by Abigail Gehlbach

This project originated when I saw a need for the Champlain College Registrar's office to be able to view multiple student schedules at once.

The program works by taking a CSV report of student schedules and generating an ICS file able to be imported into any Calendar app. 

While the program is currently written to work with reports from our Student Information System, it could be easily adapted to run for other SIS reports by changing some field names. 

## How to use

This program can be run easily with the exe file in the releases tab of this github page!

Once downloaded, find the exe in file explorer and double click on the file ICS.Schedule.Generator.exe to run the program.

First, it will open a file picker for you to choose a CSV file. Choose the .CSV file you would like to read from. If you open the wrong file, the program will crash. Either double click on the desired file, or click on it once and then press the Open button on the bottom right.

Next, it will ask you to choose where you want the file to be saved and what it should be called. You can navigate to the desired folder using the sidebar, then on the bottom, give the file a name. Either hit enter when in the text bar, or click the “Open” button on the bottom right.

If successful, the terminal window will tell you how many courses were read and where the ICS file was saved to.

*Note: The exe file has only been tested on Windows, YMMV on Linux/Unix based systems.*
