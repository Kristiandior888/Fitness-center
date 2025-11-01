# models/payment.py
import datetime
from typing import Dict

class Payment:
    _id_counter = 1

    def __init__(self, amount: float, method: str, description: str = ""):
        self._id = Payment._id_counter
        Payment._id_counter += 1
        self._amount = amount
        self._method = method
        self._description = description
        self._date = datetime.date.today()
        self._status = "completed"

    def get_info(self) -> Dict:
        return {
            "id": self._id,
            "amount": self._amount,
            "method": self._method,
            "date": self._date,
            "status": self._status,
            "description": self._description
        }