from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from .auth import hash_password
from .database import Base, SessionLocal, engine
from .models import Admin, Service, TimeSlot
from .routers import auth, bookings, inquiries, services

SERVICES = [
    ("Lithium Extraction Process Review", "Review of your brine or ore flowsheet, with recommendations on reagents, recovery and purity.", "$250/hr"),
    ("Pilot Plant Design Support", "Bench-to-pilot scale-up: equipment selection, mass balance checks, sampling plans.", "$300/hr"),
    ("Analytical Method Troubleshooting", "Diagnosing assay discrepancies across ICP, titration and ion chromatography.", "$200/hr"),
    ("Project Due Diligence", "Independent technical assessment of project data for investors and offtake partners.", "$2,500"),
]


def seed(db):
    if db.query(Admin).first() is None:
        db.add(Admin(username="admin", password_hash=hash_password("admin123")))

    if db.query(Service).first() is None:
        for name, description, price in SERVICES:
            db.add(Service(name=name, description=description, price=price))

    if db.query(TimeSlot).first() is None:
        tomorrow = datetime.now().replace(
            hour=0, minute=0, second=0, microsecond=0
        ) + timedelta(days=1)
        for day in range(3):
            date = tomorrow + timedelta(days=day)
            for hour in (10, 14):
                db.add(
                    TimeSlot(
                        start_time=date.replace(hour=hour),
                        end_time=date.replace(hour=hour + 1),
                    )
                )
    db.commit()


@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()
    yield


app = FastAPI(title="Consulting Portal", lifespan=lifespan)

app.include_router(services.router)
app.include_router(inquiries.router)
app.include_router(bookings.router)
app.include_router(auth.router)

app.mount(
    "/",
    StaticFiles(directory=Path(__file__).parent.parent / "static", html=True),
    name="static",
)