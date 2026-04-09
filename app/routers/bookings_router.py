from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Booking, Message, Service
from app.schemas import CreateBookingRequest, UpdateBookingStatusRequest
from app.auth import get_current_user
from datetime import datetime

router = APIRouter(prefix="/api/bookings", tags=["Bookings"])


@router.post("")
async def create_booking(
    req: CreateBookingRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    worker = db.query(User).filter(User.id == req.worker_id, User.role == "worker").first()
    if not worker:
        raise HTTPException(status_code=404, detail="Worker not found")

    service = db.query(Service).filter(Service.id == req.service_id).first()
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")

    booking = Booking(
        customer_id=current_user.id,
        worker_id=req.worker_id,
        service_id=req.service_id,
        booking_date=req.booking_date,
        time_slot=req.time_slot,
        amount=req.amount if req.amount > 0 else service.base_price,
        description=req.description,
        location=req.location or current_user.city,
        status="pending",
        payment_status="pending",
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)

    # Create notification message for worker
    message = Message(
        booking_id=booking.id,
        sender_id=current_user.id,
        receiver_id=req.worker_id,
        content=f"New booking request for {service.name} on {req.booking_date}",
        msg_type="booking_request",
    )
    db.add(message)
    db.commit()

    return {
        "success": True,
        "message": "Booking created successfully!",
        "data": {
            "id": booking.id,
            "status": booking.status,
            "amount": booking.amount,
            "booking_date": booking.booking_date,
        }
    }


@router.get("/my")
async def get_my_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role == "worker":
        bookings = db.query(Booking).filter(Booking.worker_id == current_user.id).order_by(Booking.created_at.desc()).all()
    else:
        bookings = db.query(Booking).filter(Booking.customer_id == current_user.id).order_by(Booking.created_at.desc()).all()

    result = []
    for b in bookings:
        customer = db.query(User).filter(User.id == b.customer_id).first()
        worker = db.query(User).filter(User.id == b.worker_id).first()
        service = db.query(Service).filter(Service.id == b.service_id).first()
        result.append({
            "id": b.id,
            "customer_id": b.customer_id,
            "worker_id": b.worker_id,
            "service_id": b.service_id,
            "booking_date": b.booking_date,
            "time_slot": b.time_slot,
            "status": b.status,
            "amount": b.amount,
            "description": b.description,
            "location": b.location,
            "payment_status": b.payment_status,
            "created_at": b.created_at.isoformat() if b.created_at else "",
            "customer_name": customer.name if customer else "",
            "customer_phone": customer.phone if customer else "",
            "customer_email": customer.email if customer else "",
            "worker_name": worker.name if worker else "",
            "service_name": service.name if service else "",
        })

    return {"success": True, "data": result}


@router.put("/{booking_id}/status")
async def update_booking_status(
    booking_id: int,
    req: UpdateBookingStatusRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")

    if current_user.role == "worker" and booking.worker_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    booking.status = req.status
    if req.status == "completed":
        booking.payment_status = "paid"
        worker = db.query(User).filter(User.id == booking.worker_id).first()
        if worker:
            worker.completed_jobs = (worker.completed_jobs or 0) + 1
            db.add(worker)

    db.add(booking)
    db.commit()

    # Send notification
    receiver_id = booking.customer_id if current_user.role == "worker" else booking.worker_id
    status_messages = {
        "confirmed": "Your booking has been confirmed!",
        "rejected": "Your booking has been declined.",
        "completed": "Your booking has been marked as completed!",
        "cancelled": "Your booking has been cancelled.",
        "in-progress": "Your service is now in progress.",
    }
    msg_content = status_messages.get(req.status, f"Booking status updated to {req.status}")
    message = Message(
        booking_id=booking.id,
        sender_id=current_user.id,
        receiver_id=receiver_id,
        content=msg_content,
        msg_type="booking_confirmation" if req.status == "confirmed" else "general",
    )
    db.add(message)
    db.commit()

    return {"success": True, "message": f"Booking {req.status} successfully!"}


@router.get("/messages")
async def get_messages(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    messages = db.query(Message).filter(
        Message.receiver_id == current_user.id
    ).order_by(Message.created_at.desc()).all()

    result = []
    for m in messages:
        booking = db.query(Booking).filter(Booking.id == m.booking_id).first()
        sender = db.query(User).filter(User.id == m.sender_id).first()
        service = None
        customer = None
        if booking:
            service = db.query(Service).filter(Service.id == booking.service_id).first()
            customer = db.query(User).filter(User.id == booking.customer_id).first()

        result.append({
            "id": m.id,
            "content": m.content,
            "msg_type": m.msg_type,
            "is_read": m.is_read,
            "created_at": m.created_at.isoformat() if m.created_at else "",
            "sender_name": sender.name if sender else "",
            "booking": {
                "id": booking.id if booking else 0,
                "booking_date": booking.booking_date if booking else "",
                "time_slot": booking.time_slot if booking else "",
                "amount": booking.amount if booking else 0,
                "description": booking.description if booking else "",
                "location": booking.location if booking else "",
                "status": booking.status if booking else "",
                "payment_status": booking.payment_status if booking else "",
                "customer_name": customer.name if customer else "",
                "customer_phone": customer.phone if customer else "",
                "customer_email": customer.email if customer else "",
                "service_name": service.name if service else "",
            } if booking else None,
        })

    return {"success": True, "data": result}


@router.put("/messages/{message_id}/read")
async def mark_message_read(
    message_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    message = db.query(Message).filter(
        Message.id == message_id,
        Message.receiver_id == current_user.id
    ).first()
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")
    message.is_read = True
    db.add(message)
    db.commit()
    return {"success": True, "message": "Message marked as read"}
