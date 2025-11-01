# models/schedule.py
import datetime
from typing import List, Dict
from .trainer import Trainer

class ClassSchedule:
    def __init__(self, time: datetime.datetime, type_: str, trainer: Trainer,
                 duration_minutes: int = 60, max_participants: int = 10):
        self._time = time
        self._type = type_
        self._trainer = trainer
        self._duration_minutes = duration_minutes
        self._max_participants = max_participants
        self._bookings: List = []

    def add_booking(self, booking) -> bool:
        try:
            if len(self._bookings) < self._max_participants:
                self._bookings.append(booking)
                return True
            return False
        except Exception as e:
            print(f"❌ Error in add_booking: {e}")
            return False

    def remove_booking(self, booking) -> None:
        try:
            if booking in self._bookings:
                self._bookings.remove(booking)
        except Exception as e:
            print(f"❌ Error in remove_booking: {e}")

    def search(self, query: str) -> bool:
        return (query.lower() in self._type.lower() or
                query.lower() in self._trainer.get_name().lower() or
                query.lower() in self._trainer.get_specialization().lower())

    def get_available_slots(self) -> int:
        return self._max_participants - len(self._bookings)

    def is_full(self) -> bool:
        return len(self._bookings) >= self._max_participants

    def get_time(self):
        return self._time

    def get_type(self) -> str:
        return self._type

    def get_info(self) -> Dict:
        return {
            "time": self._time,
            "type": self._type,
            "trainer": self._trainer.get_name(),
            "duration": self._duration_minutes,
            "available_slots": self.get_available_slots(),
            "is_full": self.is_full(),
            "participants_count": len(self._bookings)
        }