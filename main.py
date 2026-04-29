import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth, diagnostics, admin, patients
from app.routers.pc import reports
from app.database.session import engine, Base, SessionLocal
from app.core.security import hash_password
from app.models.user import User, Role
from app.models.patient import Patient, Analyse  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        try:
            roles_data = {1: "admin", 2: "doctor", 3: "secretary"}
            for r_id, r_name in roles_data.items():
                if not db.query(Role).filter(Role.id == r_id).first():
                    db.add(Role(id=r_id, name=r_name))
            db.commit()

            test_email = "test@example.com"
            user_exists = db.query(User).filter(User.email == test_email).first()

            if not user_exists:
                db.add(User(
                    email=test_email,
                    hashed_password=hash_password("password123"),
                    full_name="Utilisateur de Test",
                    role_id=1,
                    is_active=True
                ))
                db.commit()
            else:
                user_exists.role_id = 1
                db.commit()

        except Exception as e:
            db.rollback()
            print(f"Erreur initialisation : {e}")

    yield


app = FastAPI(title="Système Expert PFE", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/auth", tags=["Authentification"])
app.include_router(diagnostics.router, prefix="/diagnostics", tags=["Diagnostics"])
app.include_router(admin.router)
app.include_router(reports.router)
app.include_router(patients.router)


@app.get("/")
def read_root():
    return {"status": "online", "message": "API PFE opérationnelle"}
