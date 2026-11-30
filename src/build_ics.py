from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo
from icalendar import Calendar, Event
import uuid

TZ = ZoneInfo("America/New_York")


def build_ics(file_path, student_schedules):
    """
    reads CSV output (student_schedules) and builds master ICS file for all students saved to file_path
    uses icalendar library to build ICS file
    """

    dtstamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    cal = Calendar().new()

    cal.add("prodid", "-//Student Schedule Generator-{} //EN".format(dtstamp))
    cal.add("version", "2.0")
    cal.add("x-wr-timezone", "America/New_York")


    for row in student_schedules:
        """
        creates an event for each row in the student_schedules list and adds it to the calendar
        """

        if not (row.get("Start Time") or "").strip() or not (row.get("End Time") or "").strip():
            print(f"Skipping row with no meeting time: "
                f"{row.get('Section Name')} / {row.get('Student ID')}")
            continue

        rows = [row]
        
        # check if there are multiple meeting days
        Instr_Method = [m.strip() for m in row.get("Instr Methods").split(",") or "".split(",") if m.strip()]
        if len(Instr_Method) > 1:
            # if this is true, we know that this class meets at least twice with different start and or end times
            day_time_array = handle_double_meeting_days(row.get("Meeting Days"), row.get("Start Time"), row.get("End Time"))
            # reset rows list and add new rows with the new broken out days, start, and end times
            rows = []
            for i, meeting_day in enumerate(day_time_array):
                new_row = row.copy()
                new_row["Meeting Days"] = meeting_day[0]
                new_row["Start Time"] = meeting_day[1]
                new_row["End Time"] = meeting_day[2]
                new_row["Instr Methods"] = Instr_Method[min(i, len(Instr_Method) - 1)]

                rows.append(new_row)


        # parse through rows array 
        for inner_row in rows:
            until = parse_dt(inner_row.get("Section End Date"), inner_row.get("End Time"))
            if(inner_row.get("Meeting Days")):
                rule  = build_recurrence_rule(inner_row.get("Meeting Days"), until)
            else:
                print(f"'Meeting Day' error in {inner_row.get("Section Name")}")

            section_start = datetime.strptime(inner_row["Section Start Date"].strip(), "%Y-%m-%d").date()
            first_day = first_meeting_date(section_start, rule["BYDAY"]).isoformat()

            start = parse_dt(first_day, inner_row.get("Start Time"))
            end = parse_dt(first_day, inner_row.get("End Time"))
            

            event = Event.new(
                uid=f"{uuid.uuid4()}@student_schedule_generator",
                start=start,
                end=end,
                summary="{}-{}".format(inner_row.get("Section Name"), inner_row.get("Student ID"))
            )

            event.add("rrule", rule)
            cal.add_component(event)

    cal.add_missing_timezones()

    with open(file_path, "wb") as f:
        f.write(cal.to_ical())
        

DAY_MAP = {
    "M": "MO",
    "T": "TU",
    "W": "WE",
    "R": "TH",
    "TH": "TH",
    "F": "FR",
    "S": "SA",
    "U": "SU",
}


def parse_dt(date_str, time_str):
    """date_str like '2026-01-20', time_str like '08:30 AM' (Eastern)"""

    date_str = (date_str or "").strip()
    time_str = (time_str or "").strip().upper()
    return datetime.strptime(f"{date_str} {time_str}", "%Y-%m-%d %I:%M %p").replace(tzinfo=TZ)


def build_recurrence_rule(meeting_days, until_local):
    """
    builds recurrence rule for ICS file from student csv file
    converts meeting days sting from CSV file to icalendar format
    """
    try:
        days = [d.strip().upper() for d in meeting_days.split(",") if d.strip()]
    except ValueError as e:
        raise ValueError(f"Error in meeting days: {e}" ) from None

    try:
        byday = [DAY_MAP[d] for d in days]
    except KeyError as e:
        raise ValueError(f"Unrecognized meeting day code: {e}") from None

    # adding recurrence rule to rrule dictionary
    return {
        "FREQ": "WEEKLY",
        "BYDAY": byday,
        "UNTIL": until_local.astimezone(ZoneInfo("UTC")),
    }

WEEKDAY_NUM = {"MO": 0, "TU": 1, "WE": 2, "TH": 3, "FR": 4, "SA": 5, "SU": 6}

def first_meeting_date(start_date, byday):
    """First date on or after start_date that falls on one of the BYDAY days."""
    wanted = {WEEKDAY_NUM[d] for d in byday}
    d = start_date
    while d.weekday() not in wanted:
        d += timedelta(days=1)
    return d

def handle_double_meeting_days(meeting_days, start_times, end_times):
    """
    Handles cases such as a class with multiple meeting days where the times are not the same.
    I.e. a class with a lecture on M, TH at 10:00 AM and a lab on W at 2:00 PM.
    This function return a list of tuples of the new days with the meeitng days, start, and end time
    """

    meeting_days = [d.strip() for d in meeting_days.split(",") if d.strip()]
    start_times = [s.strip() for s in start_times.split(",") if s.strip()]
    end_times = [e.strip() for e in end_times.split(",") if e.strip()]

    for i, day in enumerate(meeting_days):
        if "ü" in day:
            meeting_days[i] = day.replace("ü", ", ")

    day_time_tuple_array = []

    for index, day in enumerate(meeting_days):
        day_time_tuple_array.append((day, start_times[index], end_times[index]))

    return day_time_tuple_array

