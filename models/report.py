# models/report.py
from typing import List, Dict
from .schedule import ClassSchedule


class Report:
    def __init__(self):
        self._data = {}

    def generate_attendance(self, schedules: List[ClassSchedule]) -> Dict:
        total_bookings = 0
        class_attendance = {}

        for schedule in schedules:
            class_type = schedule.get_type()
            bookings_count = len(schedule._bookings)
            total_bookings += bookings_count

            if class_type in class_attendance:
                class_attendance[class_type] += bookings_count
            else:
                class_attendance[class_type] = bookings_count

        self._data['total_attendance'] = total_bookings
        self._data['class_attendance'] = class_attendance
        self._data['most_popular_class'] = max(class_attendance,
                                               key=class_attendance.get) if class_attendance else "Нет данных"

        return self._data