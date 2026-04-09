from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from app.database import get_db
from app.models import User, Service

router = APIRouter(prefix="/api", tags=["Services & Workers"])


@router.get("/services")
async def get_services(category: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Service).filter(Service.available == True)
    if category:
        query = query.filter(Service.category == category)
    services = query.all()
    return {
        "success": True,
        "data": [
            {
                "id": s.id,
                "name": s.name,
                "description": s.description,
                "category": s.category,
                "base_price": s.base_price,
                "icon": s.icon,
            }
            for s in services
        ]
    }


@router.get("/workers")
async def get_workers(
    category: Optional[str] = None,
    city: Optional[str] = None,
    sort: str = "rating",
    db: Session = Depends(get_db)
):
    query = db.query(User).filter(User.role == "worker", User.is_available == True)

    if category:
        query = query.filter(User.category == category)
    if city:
        query = query.filter(User.city == city)

    if sort == "rating":
        query = query.order_by(User.rating.desc())
    elif sort == "price":
        query = query.order_by(User.hourly_rate.asc())
    elif sort == "price-desc":
        query = query.order_by(User.hourly_rate.desc())
    elif sort == "name":
        query = query.order_by(User.name.asc())
    else:
        query = query.order_by(User.rating.desc())

    workers = query.all()
    return {
        "success": True,
        "data": [
            {
                "id": w.id,
                "name": w.name,
                "phone": w.phone,
                "city": w.city,
                "category": w.category,
                "skills": w.skills or [],
                "rating": w.rating,
                "completed_jobs": w.completed_jobs,
                "hourly_rate": w.hourly_rate,
                "experience": w.experience,
                "bio": w.bio,
                "is_available": w.is_available,
            }
            for w in workers
        ]
    }


@router.get("/workers/{worker_id}")
async def get_worker(worker_id: int, db: Session = Depends(get_db)):
    worker = db.query(User).filter(User.id == worker_id, User.role == "worker").first()
    if not worker:
        return {"success": False, "message": "Worker not found"}
    return {
        "success": True,
        "data": {
            "id": worker.id,
            "name": worker.name,
            "email": worker.email,
            "phone": worker.phone,
            "city": worker.city,
            "category": worker.category,
            "skills": worker.skills or [],
            "rating": worker.rating,
            "completed_jobs": worker.completed_jobs,
            "hourly_rate": worker.hourly_rate,
            "experience": worker.experience,
            "bio": worker.bio,
            "is_available": worker.is_available,
        }
    }


@router.get("/categories")
async def get_categories(db: Session = Depends(get_db)):
    """Get all categories with worker counts."""
    categories = [
        {"id": "plumbing", "name": "Plumbers", "icon": "fas fa-wrench", "description": "Expert plumbers for all your plumbing needs"},
        {"id": "electrical", "name": "Electricians", "icon": "fas fa-bolt", "description": "Licensed electricians for safe wiring"},
        {"id": "painting", "name": "Painters", "icon": "fas fa-paint-brush", "description": "Professional painting services"},
        {"id": "cleaning", "name": "Housemaids", "icon": "fas fa-broom", "description": "Experienced housemaids for cleaning"},
        {"id": "carpentry", "name": "Carpenters", "icon": "fas fa-hammer", "description": "Skilled carpenters for furniture"},
        {"id": "ac", "name": "AC Technicians", "icon": "fas fa-wind", "description": "Expert AC repair and maintenance"},
    ]

    for cat in categories:
        count = db.query(User).filter(
            User.role == "worker",
            User.category == cat["id"],
            User.is_available == True
        ).count()
        cat["count"] = count

    return {"success": True, "data": categories}


@router.get("/cities")
async def get_cities(db: Session = Depends(get_db)):
    cities = db.query(User.city).filter(User.role == "worker").distinct().all()
    return {"success": True, "data": [c[0] for c in cities if c[0]]}
