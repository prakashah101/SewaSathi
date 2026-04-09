from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime


# --- Auth Schemas ---
class SendOTPRequest(BaseModel):
    email: EmailStr

class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str
    phone: str
    city: str
    otp: str
    role: str = "customer"
    skills: List[str] = []
    category: str = ""
    hourly_rate: float = 500
    experience: int = 1
    bio: str = ""


class LoginRequest(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    phone: str
    city: str
    role: str
    skills: list = []
    category: str = ""
    rating: float = 0
    completed_jobs: int = 0
    hourly_rate: float = 500
    experience: int = 1
    bio: str = ""
    is_available: bool = True

    class Config:
        from_attributes = True


class AuthResponse(BaseModel):
    success: bool
    message: str
    data: dict = {}


# --- Booking Schemas ---
class CreateBookingRequest(BaseModel):
    worker_id: int
    service_id: int
    booking_date: str
    time_slot: str = ""
    amount: float = 0
    description: str = ""
    location: str = ""


class UpdateBookingStatusRequest(BaseModel):
    status: str


class BookingResponse(BaseModel):
    id: int
    customer_id: int
    worker_id: int
    service_id: int
    booking_date: str
    time_slot: str
    status: str
    amount: float
    description: str
    location: str
    payment_status: str
    created_at: datetime
    customer_name: str = ""
    worker_name: str = ""
    service_name: str = ""

    class Config:
        from_attributes = True


# --- Service Schemas ---
class ServiceResponse(BaseModel):
    id: int
    name: str
    description: str
    category: str
    base_price: float
    icon: str
    available: bool

    class Config:
        from_attributes = True


# --- Worker Schemas ---
class WorkerResponse(BaseModel):
    id: int
    name: str
    email: str
    phone: str
    city: str
    skills: list = []
    category: str = ""
    rating: float = 0
    completed_jobs: int = 0
    hourly_rate: float = 500
    experience: int = 1
    bio: str = ""
    is_available: bool = True

    class Config:
        from_attributes = True
