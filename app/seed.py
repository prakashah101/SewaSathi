"""Seed the database with sample data."""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, SessionLocal, Base
from app.models import User, Service, Booking, Message
from app.auth import hash_password


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Check if already seeded
    if db.query(User).count() > 0:
        print("Database already seeded. Skipping.")
        db.close()
        return

    print("Seeding database...")

    # Create demo customers
    customers = [
        User(name="Aarav Sharma", email="aarav@demo.com", password_hash=hash_password("demo123"),
             phone="9841000001", city="Kathmandu", role="customer"),
        User(name="Priya Adhikari", email="priya@demo.com", password_hash=hash_password("demo123"),
             phone="9841000002", city="Lalitpur", role="customer"),
        User(name="Demo Customer", email="demo@sewasathi.com", password_hash=hash_password("demo123"),
             phone="9841000003", city="Kathmandu", role="customer"),
    ]
    for c in customers:
        db.add(c)
    db.commit()

    # Create workers
    workers_data = [
        {"name": "Ram Prasad Thapa", "email": "ram@worker.com", "phone": "9841100001", "city": "Kathmandu",
         "category": "plumbing", "skills": ["Pipe Fitting", "Leak Repair", "Bathroom Installation"],
         "rating": 4.8, "completed_jobs": 156, "hourly_rate": 500, "experience": 8,
         "bio": "Expert plumber with 8+ years of experience in residential and commercial plumbing."},
        {"name": "Sita Devi Maharjan", "email": "sita@worker.com", "phone": "9841100002", "city": "Lalitpur",
         "category": "cleaning", "skills": ["Deep Cleaning", "Kitchen Cleaning", "Carpet Wash"],
         "rating": 4.9, "completed_jobs": 210, "hourly_rate": 350, "experience": 5,
         "bio": "Professional housemaid specializing in deep cleaning and sanitization."},
        {"name": "Hari Bahadur KC", "email": "hari@worker.com", "phone": "9841100003", "city": "Bhaktapur",
         "category": "electrical", "skills": ["Wiring", "Fan/Light Repair", "Switchboard"],
         "rating": 4.7, "completed_jobs": 128, "hourly_rate": 600, "experience": 10,
         "bio": "Licensed electrician for safe wiring, fixture installation, and electrical repairs."},
        {"name": "Gita Maya Tamang", "email": "gita@worker.com", "phone": "9841100004", "city": "Kathmandu",
         "category": "painting", "skills": ["Wall Painting", "Texture Work", "Waterproofing"],
         "rating": 4.6, "completed_jobs": 85, "hourly_rate": 800, "experience": 6,
         "bio": "Professional painter specializing in interior and exterior wall painting."},
        {"name": "Krishna Thapa Magar", "email": "krishna@worker.com", "phone": "9841100005", "city": "Patan",
         "category": "plumbing", "skills": ["Bathroom Fitting", "Water Heater", "Pipe Repair"],
         "rating": 4.5, "completed_jobs": 98, "hourly_rate": 450, "experience": 4,
         "bio": "Skilled plumber with expertise in modern bathroom installations."},
        {"name": "Bishnu Karki", "email": "bishnu@worker.com", "phone": "9841100006", "city": "Kathmandu",
         "category": "electrical", "skills": ["AC Wiring", "Generator Repair", "Earthing"],
         "rating": 4.8, "completed_jobs": 175, "hourly_rate": 700, "experience": 12,
         "bio": "Senior electrician with commercial and industrial experience."},
        {"name": "Mina Gurung", "email": "mina@worker.com", "phone": "9841100007", "city": "Pokhara",
         "category": "cleaning", "skills": ["Window Cleaning", "Office Cleaning", "Floor Polish"],
         "rating": 4.7, "completed_jobs": 145, "hourly_rate": 400, "experience": 3,
         "bio": "Professional cleaner for both residential and commercial premises."},
        {"name": "Deepak Shrestha", "email": "deepak@worker.com", "phone": "9841100008", "city": "Bhaktapur",
         "category": "carpentry", "skills": ["Furniture Repair", "Custom Woodwork", "Door/Window"],
         "rating": 4.9, "completed_jobs": 190, "hourly_rate": 650, "experience": 15,
         "bio": "Master carpenter crafting beautiful custom furniture and woodwork."},
        {"name": "Anita Rai", "email": "anita@worker.com", "phone": "9841100009", "city": "Lalitpur",
         "category": "painting", "skills": ["Decorative Paint", "Stencil Art", "Ceiling Work"],
         "rating": 4.4, "completed_jobs": 62, "hourly_rate": 750, "experience": 4,
         "bio": "Creative painter offering unique decorative and artistic painting services."},
        {"name": "Suresh Lama", "email": "suresh@worker.com", "phone": "9841100010", "city": "Kathmandu",
         "category": "ac", "skills": ["AC Installation", "AC Repair", "Gas Refill"],
         "rating": 4.6, "completed_jobs": 110, "hourly_rate": 800, "experience": 7,
         "bio": "Certified AC technician for all brands - installation, repair, and servicing."},
        {"name": "Parvati Bhandari", "email": "parvati@worker.com", "phone": "9841100011", "city": "Pokhara",
         "category": "cleaning", "skills": ["Bathroom Cleaning", "Garden Maintenance", "Laundry"],
         "rating": 4.8, "completed_jobs": 180, "hourly_rate": 300, "experience": 6,
         "bio": "Dedicated and reliable housemaid providing top-quality home care."},
        {"name": "Rajesh Dahal", "email": "rajesh@worker.com", "phone": "9841100012", "city": "Kathmandu",
         "category": "carpentry", "skills": ["Kitchen Cabinet", "Wardrobe", "Flooring"],
         "rating": 4.5, "completed_jobs": 75, "hourly_rate": 550, "experience": 5,
         "bio": "Modern carpenter specializing in modular kitchen and wardrobe designs."},
    ]

    for w in workers_data:
        worker = User(
            name=w["name"], email=w["email"],
            password_hash=hash_password("worker123"),
            phone=w["phone"], city=w["city"], role="worker",
            category=w["category"], skills=w["skills"],
            rating=w["rating"], completed_jobs=w["completed_jobs"],
            hourly_rate=w["hourly_rate"], experience=w["experience"],
            bio=w["bio"],
        )
        db.add(worker)
    db.commit()

    # Create services
    services_data = [
        {"name": "Pipe Repair", "description": "Fix leaking pipes, replace damaged sections", "category": "plumbing", "base_price": 499, "icon": "fas fa-wrench"},
        {"name": "Bathroom Installation", "description": "Complete bathroom fitting and installation", "category": "plumbing", "base_price": 2999, "icon": "fas fa-wrench"},
        {"name": "Water Heater Setup", "description": "Install or repair water heaters", "category": "plumbing", "base_price": 1499, "icon": "fas fa-wrench"},
        {"name": "Wiring & Rewiring", "description": "Complete electrical wiring for homes", "category": "electrical", "base_price": 999, "icon": "fas fa-bolt"},
        {"name": "Fan/Light Installation", "description": "Install ceiling fans, lights, fixtures", "category": "electrical", "base_price": 399, "icon": "fas fa-bolt"},
        {"name": "Switchboard Repair", "description": "Fix or replace electrical switchboards", "category": "electrical", "base_price": 299, "icon": "fas fa-bolt"},
        {"name": "Interior Painting", "description": "Full room interior wall painting", "category": "painting", "base_price": 1999, "icon": "fas fa-paint-brush"},
        {"name": "Exterior Painting", "description": "Exterior house painting and waterproofing", "category": "painting", "base_price": 4999, "icon": "fas fa-paint-brush"},
        {"name": "Texture & Design", "description": "Decorative texture painting and designs", "category": "painting", "base_price": 2499, "icon": "fas fa-paint-brush"},
        {"name": "Deep Home Cleaning", "description": "Complete deep cleaning of your home", "category": "cleaning", "base_price": 999, "icon": "fas fa-broom"},
        {"name": "Kitchen Cleaning", "description": "Professional kitchen deep clean", "category": "cleaning", "base_price": 499, "icon": "fas fa-broom"},
        {"name": "Bathroom Cleaning", "description": "Thorough bathroom sanitization", "category": "cleaning", "base_price": 399, "icon": "fas fa-broom"},
        {"name": "Furniture Repair", "description": "Repair damaged furniture pieces", "category": "carpentry", "base_price": 799, "icon": "fas fa-hammer"},
        {"name": "Custom Furniture", "description": "Build custom furniture to your specs", "category": "carpentry", "base_price": 5999, "icon": "fas fa-hammer"},
        {"name": "Door & Window Repair", "description": "Fix doors, windows, and frames", "category": "carpentry", "base_price": 599, "icon": "fas fa-hammer"},
        {"name": "AC Installation", "description": "Install split or window AC units", "category": "ac", "base_price": 1999, "icon": "fas fa-wind"},
        {"name": "AC Repair & Service", "description": "Service, repair, and gas refill", "category": "ac", "base_price": 999, "icon": "fas fa-wind"},
        {"name": "AC Deep Clean", "description": "Professional AC cleaning service", "category": "ac", "base_price": 699, "icon": "fas fa-wind"},
    ]

    for s in services_data:
        service = Service(**s)
        db.add(service)
    db.commit()

    print(f"Seeded {len(customers)} customers, {len(workers_data)} workers, {len(services_data)} services.")
    print("\nDemo accounts:")
    print("  Customer: demo@sewasathi.com / demo123")
    print("  Worker:   ram@worker.com / worker123")
    db.close()


if __name__ == "__main__":
    seed()
