from zoneinfo import ZoneInfo
import unittest
from src.file_ops import digest_csv
from pathlib import Path
from datetime import datetime, timezone
from src.build_ics import parse_dt, build_recurrence_rule, build_ics, handle_double_meeting_days
from zoneinfo import ZoneInfo

def debug():
    """space for general debugging"""

    script_dir = Path(__file__).resolve().parent
    file_path = script_dir / "student_schedule_report_sci.csv"
    schedules = digest_csv(file_path)
    build_ics("test.ics", schedules)
    # for schedule in schedules:
    #     print(schedule)

    print(schedules[1].get("Student ID"))

    save_path = script_dir / "test.ics"
    build_ics(save_path, schedules)



class TestParseDt(unittest.TestCase):
    # unit tests for parse_dt function in build_ics.py

    TZ = ZoneInfo("America/New_York")
    def test_parse_dt_am(self):
        input_date = "2024-01-15"
        am_input_time = "10:00 AM"
        expected_output = datetime(2024, 1, 15, 10, 0, tzinfo=self.TZ)
        output = parse_dt(input_date, am_input_time)
        self.assertEqual(output, expected_output, f"Expected {expected_output}, but got {output}")

    def test_parse_dt_pm(self):
        input_date = "2024-01-15"
        pm_input_time = "2:30 PM"
        expected_output = datetime(2024, 1, 15, 14, 30, tzinfo=self.TZ)
        output = parse_dt(input_date, pm_input_time)
        self.assertEqual(output, expected_output, f"Expected {expected_output}, but got {output}")


class TestBuildRecurrenceRule(unittest.TestCase):
    # unit tests for build_recurrence_rule function in build_ics.py

    def test_build_recurrence_rule(self):
        input_days = "M, T" 
        input_until = datetime(2024, 5, 15, 10, 0, tzinfo=ZoneInfo("America/New_York"))
        expected_output = {
            'FREQ': 'WEEKLY',
            'BYDAY': ['MO', 'TU'],
            'UNTIL': input_until
        }
        output = build_recurrence_rule(input_days, input_until)
        self.assertEqual(output, expected_output, f"Expected {expected_output}, but got {output}")

class TestHandleDoubleMeetingDays(unittest.TestCase):
    # unit tests for HandleDoubleMeetingDays function in build_ics.py

    def test_double_recurrance_different_day(self):
        meeting_days_str = "MüTH, W"
        start_time_str = " 8:30 AM,  9:00 AM"
        end_time_str = " 9:45 AM,  11:45 AM"
        expected_output = [("M,TH", "8:30 AM", "9:45 AM"), ("W", "9:00 AM", "11:45 AM")]
        output = handle_double_meeting_days(meeting_days_str, start_time_str, end_time_str)
        self.assertEqual(output, expected_output, f"Expected {expected_output}, but got {output}")

    def test_double_recurrance_same_day(self):
            meeting_days_str = "TüF, F"
            start_time_str = " 4:00 PM,  1:00 PM"
            end_time_str = " 5:15 PM,  3:45 PM"
            expected_output = [("T,F", "4:00 PM", "5:15 PM"), ("F", "1:00 PM", "3:45 PM")]
            output = handle_double_meeting_days(meeting_days_str, start_time_str, end_time_str)
            self.assertEqual(output, expected_output, f"Expected {expected_output}, but got {output}")

    def test_same_day_double_meeting(self):
        meeting_days_str = "TH, TH"
        start_time_str = " 2:30 PM,  7:00 PM"
        end_time_str = " 5:15 PM,  8:15 PM"
        expected_output = [("TH", "2:30 PM", "5:15 PM"), ("TH", "7:00 PM", "8:15 PM")]
        output = handle_double_meeting_days(meeting_days_str, start_time_str, end_time_str)
        self.assertEqual(output, expected_output, f"Expected {expected_output}, but got {output}")

    def test_no_recurrance_two_days(self):
        meeting_days_str = "T, F"
        start_time_str = " 11:30 AM,  11:30 AM"
        end_time_str = " 2:15 PM,  1:30 PM"
        expected_output = [("T", "11:30 AM", "2:15 PM"), ("F", "11:30 AM", "1:30 PM")]
        output = handle_double_meeting_days(meeting_days_str, start_time_str, end_time_str)
        self.assertEqual(output, expected_output, f"Expected {expected_output}, but got {output}")






if __name__ == "__main__":
    # debug()
    unittest.main()