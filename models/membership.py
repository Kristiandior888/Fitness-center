# models/membership.py
import datetime
from abc import ABC, abstractmethod
from typing import Optional


class Membership(ABC):
    def __init__(self, membership_type: str, price: float):
        self._type = membership_type
        self._price = price
        self._start_date: Optional[datetime.date] = None
        self._end_date: Optional[datetime.date] = None
        self._is_active = False

    @abstractmethod
    def calculate_cost(self) -> float:
        pass

    def start(self, start_date: datetime.date) -> None:
        self._start_date = start_date
        self._is_active = True

    def deactivate(self) -> None:
        self._is_active = False

    def is_active(self, current_date: datetime.date) -> bool:
        if not self._is_active or not self._end_date:
            return False
        return current_date <= self._end_date

    def get_info(self) -> dict:
        return {
            "type": self._type,
            "price": self._price,
            "start_date": self._start_date,
            "end_date": self._end_date,
            "is_active": self._is_active
        }


# Конкретные реализации абонементов
class MonthlyMembership(Membership):
    def __init__(self, price: float = 3000.0):
        super().__init__("Месячный", price)

    def calculate_cost(self) -> float:
        return self._price

    def start(self, start_date: datetime.date) -> None:
        super().start(start_date)
        self._end_date = start_date + datetime.timedelta(days=30)


class QuarterlyMembership(Membership):
    def __init__(self, price: float = 8000.0):
        super().__init__("Квартальный", price)

    def calculate_cost(self) -> float:
        return self._price

    def start(self, start_date: datetime.date) -> None:
        super().start(start_date)
        self._end_date = start_date + datetime.timedelta(days=90)


class YearlyMembership(Membership):
    def __init__(self, price: float = 25000.0):
        super().__init__("Годовой", price)

    def calculate_cost(self) -> float:
        return self._price

    def start(self, start_date: datetime.date) -> None:
        super().start(start_date)
        self._end_date = start_date + datetime.timedelta(days=365)


# Фабрика для создания абонементов
class MembershipFactory:
    @staticmethod
    def create_membership(membership_type: str, price: float = None) -> Membership:
        if membership_type == "Месячный":
            return MonthlyMembership(price or 3000.0)
        elif membership_type == "Квартальный":
            return QuarterlyMembership(price or 8000.0)
        elif membership_type == "Годовой":
            return YearlyMembership(price or 25000.0)
        else:
            raise ValueError(f"Unknown membership type: {membership_type}")