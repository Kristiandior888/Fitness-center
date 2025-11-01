# ui/widgets/__init__.py
from .profile_widget import ClientProfileWidget
from .schedule_widget import ScheduleWidget
from .membership_widget import MembershipWidget
from .admin_dashboard import AdminDashboard
from .trainers_widget import TrainersWidget

__all__ = [
    'ClientProfileWidget', 'ScheduleWidget', 'MembershipWidget',
    'AdminDashboard', 'TrainersWidget'
]