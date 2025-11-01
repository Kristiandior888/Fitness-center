# models/booking.py - ОБНОВИТЬ весь файл

import datetime
from typing import Dict

class Booking:
    _id_counter = 1

    def __init__(self, client, schedule):
        self._id = Booking._id_counter
        Booking._id_counter += 1
        self._client = client
        self._schedule = schedule
        self._booking_date = datetime.datetime.now()
        self._status = "confirmed"

    def get_date(self) -> datetime.datetime:
        return self._booking_date

    def get_info(self) -> Dict:
        return {
            "id": self._id,
            "client": self._client.get_name(),
            "class_type": self._schedule.get_type(),
            "trainer": self._schedule._trainer.get_name(),  # ДОБАВЛЕНО: ключ 'trainer'
            "time": self._schedule.get_time(),
            "status": self._status,
            "booking_date": self._booking_date
        }

    def cancel(self):
        """Отменяет запись"""
        self._status = "cancelled"