# models/client.py
import datetime
from typing import List, Dict, Optional
from .membership import Membership

class Client:
    def __init__(self, name: str, email: str, phone: str = "", role: str = "user"):
        self._name = name
        self._email = email
        self._phone = phone
        self._role = role  # 'user' или 'admin'
        self._membership: Optional[Membership] = None
        self._bookings: List = []
        self._progress_logs: List = []
        self._registration_date = datetime.date.today()

    def set_membership(self, membership: Membership) -> None:
        if self._membership:
            self._membership.deactivate()
        self._membership = membership
        self._membership.start(datetime.date.today())

    def add_booking(self, booking) -> None:
        try:
            if booking not in self._bookings:
                self._bookings.append(booking)
        except Exception as e:
            print(f"❌ Error adding booking to client: {e}")

    def add_progress_log(self, log) -> None:
        self._progress_logs.append(log)

    def get_recent_bookings(self, limit: int = 5) -> List:
        try:
            return sorted(self._bookings, key=lambda x: x.get_date(), reverse=True)[:limit]
        except Exception as e:
            print(f"❌ Error getting recent bookings: {e}")
            return []

    def get_name(self) -> str:
        return self._name

    def get_email(self) -> str:
        return self._email

    def get_role(self) -> str:
        return self._role

    def is_admin(self) -> bool:
        return self._role == "admin"

    def get_info(self) -> Dict:
        return {
            "name": self._name,
            "email": self._email,
            "phone": self._phone,
            "role": self._role,
            "registration_date": self._registration_date,
            "has_active_membership": self.has_active_membership(),
            "total_bookings": len(self._bookings)
        }

    def has_active_membership(self) -> bool:
        return self._membership and self._membership.is_active(datetime.date.today())

    # models/client.py - ДОБАВИТЬ в класс Client:

    def set_password(self, password: str) -> None:
        """Устанавливает пароль (в реальном приложении нужно хэшировать)"""
        self._password = password

    def check_password(self, password: str) -> bool:
        """Проверяет пароль"""
        return hasattr(self, '_password') and self._password == password