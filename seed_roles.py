
from app.database.session import SessionLocal
from app.models.user import Role 

def seed_roles():
    db = SessionLocal()
    roles = [
        {"id": 1, "name": "admin"},
        {"id": 2, "name": "doctor"},
        {"id": 3, "name": "secretary"}
    ]
    for r in roles:
        existing = db.query(Role).filter(Role.id == r["id"]).first()
        if not existing:
            db.add(Role(id=r["id"], name=r["name"]))
    
    db.commit()
    db.close()
    print("Rôles insérés avec succès !")

if __name__ == "__main__":
    seed_roles()