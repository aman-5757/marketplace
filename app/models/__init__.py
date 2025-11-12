"""
Database models
"""
from enum import Enum


class UserType(str, Enum):
    """User type enumeration"""
    CONSUMER = "consumer"
    VENDOR = "vendor"
    BROKER = "broker"
    ADMIN = "admin"
    SUPER_ADMIN = "super_admin"


class AuthProvider(str, Enum):
    """Authentication provider enumeration"""
    PHONE = "phone"
    GOOGLE = "google"
    APPLE = "apple"


class ProductCategory(str, Enum):
    """Product category enumeration"""
    SEAT_COVERS = "seat_covers"
    FLOOR_MATS = "floor_mats"
    STEERING_COVERS = "steering_covers"
    AUDIO_SYSTEMS = "audio_systems"
    LIGHTING = "lighting"
    EXTERIOR_ACCESSORIES = "exterior_accessories"
    INTERIOR_ACCESSORIES = "interior_accessories"
    PERFORMANCE_PARTS = "performance_parts"
    OTHER = "other"


class ServiceCategory(str, Enum):
    """Service category enumeration"""
    MAINTENANCE = "maintenance"
    REPAIR = "repair"
    CLEANING = "cleaning"
    PAINTING = "painting"
    CUSTOMIZATION = "customization"
    INSPECTION = "inspection"
    INSTALLATION = "installation"
    OTHER = "other"


class MessageType(str, Enum):
    """Chat message type enumeration"""
    TEXT = "text"
    IMAGE = "image"
    FILE = "file"
    SYSTEM = "system"

