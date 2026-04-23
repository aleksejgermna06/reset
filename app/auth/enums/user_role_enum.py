from enum import Enum


class UserRole(str, Enum):
    CLIENT = "client"
    EXPERT = "expert"
    ADMIN = "admin"

