# models/notification.py
import datetime
from typing import Dict
from .client import Client

class Notification:
    def __init__(self, message: str, client: Client, notification_type: str = "info"):
        self._message = message
        self._client = client
        self._type = notification_type
        self._sent = False
        self._created_date = datetime.datetime.now()

    def send(self) -> bool:
        self._sent = True
        # Здесь можно добавить реальную отправку email/SMS
        print(f"Уведомление отправлено для {self._client.get_name()}: {self._message}")
        return True

    def get_info(self) -> Dict:
        return {
            "message": self._message,
            "client": self._client.get_name(),
            "type": self._type,
            "sent": self._sent,
            "created_date": self._created_date
        }