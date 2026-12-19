from enum import Enum


class NotificationType(str, Enum):
    IN_APP = "in_app"
    EMAIL = "email"
    PUSH = "push"
