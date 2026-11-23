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
    cal.add_missing_timezones()


    for row in student_schedules:
        """
        creates an event for each row in the student_schedules list and adds it to the calendar
        """

        if not (row.get("Start Time") or "").strip() or not (row.get("End Time") or "").strip():
            print(f"Skipping row with no meeting time: "
                f"{row.get('Section Name')} / {row.get('Student ID')}")
            continue

        meeting_days = row.get("Meeting Days", "")
        until = parse_dt(row.get("Section End Date"), row.get("End Time"))
        rule  = build_recurrence_rule(row.get("Meeting Days"), until)

        section_start = datetime.strptime(row["Section Start Date"].strip(), "%Y-%m-%d").date()
        first_day = first_meeting_date(section_start, rule["BYDAY"]).isoformat()

        start = parse_dt(first_day, row.get("Start Time"))
        end = parse_dt(first_day, row.get("End Time"))
        

        event = Event.new(
            uid=f"{uuid.uuid4()}@student_schedule_generator",
            start=start,
            end=end,
            summary="{}-{}".format(row.get("Section Name"), row.get("Student ID"))
        )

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

    days = [d.strip().upper() for d in meeting_days.split(",") if d.strip()]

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

