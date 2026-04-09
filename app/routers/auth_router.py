from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random
from app.database import get_db
from app.models import User, OTPVerification
from app.schemas import RegisterRequest, LoginRequest, AuthResponse, SendOTPRequest
from app.auth import hash_password, verify_password, create_access_token, get_current_user
from app.utils.email import send_otp_email

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

@router.post("/send-otp")
async def send_otp(req: SendOTPRequest, db: Session = Depends(get_db)):
    # Check if email is already registered
    existing = db.query(User).filter(User.email == req.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Generate 6-digit OTP
    otp_code = f"{random.randint(100000, 999999)}"
    
    # Expiry 10 minutes from now
    expires_at = datetime.utcnow() + timedelta(minutes=10)

    # Save to db
    otp_record = OTPVerification(
        email=req.email,
        otp_code=otp_code,
        expires_at=expires_at
    )
    db.add(otp_record)
    db.commit()

    # Send the email
    try:
        await send_otp_email(req.email, otp_code)
    except Exception as e:
        raise HTTPException(status_code=500, detail="Failed to send OTP email")

    return {"success": True, "message": "OTP sent successfully to your email"}

@router.post("/register", response_model=AuthResponse)
async def register(req: RegisterRequest, db: Session = Depends(get_db)):
    # Check if email exists
    existing = db.query(User).filter(User.email == req.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Verify OTP
    otp_record = db.query(OTPVerification).filter(
        OTPVerification.email == req.email,
        OTPVerification.is_used == False
    ).order_by(OTPVerification.created_at.desc()).first()

    if not otp_record or otp_record.otp_code != req.otp:
        raise HTTPException(status_code=400, detail="Invalid OTP code")
    
    if datetime.utcnow() > otp_record.expires_at:
        raise HTTPException(status_code=400, detail="OTP has expired")

    # Mark OTP as used
    otp_record.is_used = True
    db.add(otp_record)

    user = User(
        name=req.name,
        email=req.email,
        password_hash=hash_password(req.password),
        phone=req.phone,
        city=req.city,
        role=req.role,
        skills=req.skills if req.skills else [],
        category=req.category,
        hourly_rate=req.hourly_rate,
        experience=req.experience,
        bio=req.bio,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token({"user_id": user.id, "role": user.role})

    return AuthResponse(
        success=True,
        message=f"{'Worker' if user.role == 'worker' else 'Customer'} registered successfully!",
        data={
            "token": token,
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "phone": user.phone,
                "city": user.city,
                "role": user.role,
                "skills": user.skills or [],
                "category": user.category,
                "rating": user.rating,
                "completed_jobs": user.completed_jobs,
            }
        }
    )

@router.post("/login", response_model=AuthResponse)
async def login(req: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == req.email).first()
    if not user or not verify_password(req.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({"user_id": user.id, "role": user.role})

    return AuthResponse(
        success=True,
        message="Login successful!",
        data={
            "token": token,
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "phone": user.phone,
                "city": user.city,
                "role": user.role,
                "skills": user.skills or [],
                "category": user.category,
                "rating": user.rating,
                "completed_jobs": user.completed_jobs,
            }
        }
    )

@router.get("/profile")
async def get_profile(current_user: User = Depends(get_current_user)):
    return {
        "success": True,
        "data": {
            "id": current_user.id,
            "name": current_user.name,
            "email": current_user.email,
            "phone": current_user.phone,
            "city": current_user.city,
            "role": current_user.role,
            "skills": current_user.skills or [],
            "category": current_user.category,
            "rating": current_user.rating,
            "completed_jobs": current_user.completed_jobs,
            "hourly_rate": current_user.hourly_rate,
            "experience": current_user.experience,
            "bio": current_user.bio,
            "is_available": current_user.is_available,
        }
    }
