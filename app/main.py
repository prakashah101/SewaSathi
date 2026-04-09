from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.database import init_db
from app.routers import auth_router, services_router, bookings_router
import os

app = FastAPI(title="SewaSathi API", version="2.0")

# Init database
init_db()

# Include routers
app.include_router(auth_router.router)
app.include_router(services_router.router)
app.include_router(bookings_router.router)

# Static files
STATIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


# Serve HTML pages
@app.get("/")
async def serve_index():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


@app.get("/login")
async def serve_login():
    return FileResponse(os.path.join(STATIC_DIR, "login.html"))


@app.get("/register")
async def serve_register():
    return FileResponse(os.path.join(STATIC_DIR, "register.html"))


@app.get("/services")
async def serve_services():
    return FileResponse(os.path.join(STATIC_DIR, "services.html"))


@app.get("/dashboard")
async def serve_dashboard():
    return FileResponse(os.path.join(STATIC_DIR, "dashboard.html"))


@app.get("/worker-dashboard")
async def serve_worker_dashboard():
    return FileResponse(os.path.join(STATIC_DIR, "worker-dashboard.html"))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
