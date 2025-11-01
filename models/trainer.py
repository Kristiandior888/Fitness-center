# models/trainer.py
from typing import Dict

class Trainer:
    def __init__(self, name: str, specialization: str, bio: str = ""):
        self._name = name
        self._specialization = specialization
        self._bio = bio
        self._is_available = True

    def get_name(self) -> str:
        return self._name

    def get_specialization(self) -> str:
        return self._specialization

    def get_info(self) -> Dict:
        return {
            "name": self._name,
            "specialization": self._specialization,
            "bio": self._bio,
            "is_available": self._is_available
        }