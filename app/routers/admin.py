from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from uuid import UUID

from app.database.session import get_db
from app.models.user import User
from app.core.security import hash_password, generate_temp_password
from app.core.dependencies import require_role

router = APIRouter(
    prefix="/admin",
    tags=["Administration"],
    dependencies=[Depends(require_role("admin"))]
)


@router.post("/users/create")
async def create_managed_user(
    email: str,
    full_name: str,
    role_id: int,
    medecin_id: UUID = None,
    db: Session = Depends(get_db)
):
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=400, detail="Email déjà utilisé")

    temp_pwd = generate_temp_password()
    new_user = User(
        email=email,
        full_name=full_name,
        hashed_password=hash_password(temp_pwd),
        role_id=role_id,
        medecin_id=medecin_id,
        is_active=True,
        must_change_password=True
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "Compte créé avec succès",
        "user_id": new_user.id,
        "email": email,
        "mot_de_passe_provisoire": temp_pwd,
        "rattache_au_medecin_id": medecin_id
    }


@router.get("/users")
async def list_users(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return [
        {
            "id": u.id,
            "email": u.email,
            "nom": u.full_name,
            "role": u.role.name if u.role else f"ID:{u.role_id}",
            "est_actif": u.is_active,
            "id_medecin_lie": u.medecin_id
        } for u in users
    ]


@router.patch("/users/{user_id}/status")
async def update_user_status(user_id: UUID, is_active: bool, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")
    user.is_active = is_active
    db.commit()
    label = "activé" if is_active else "suspendu"
    return {"message": f"Le compte de {user.full_name} a été {label}."}


@router.put("/users/{user_id}")
async def update_user_info(
    user_id: UUID,
    full_name: str = None,
    role_id: int = None,
    medecin_id: UUID = None,
    db: Session = Depends(get_db)
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Utilisateur non trouvé")

    if full_name:
        user.full_name = full_name
    if role_id:
        user.role_id = role_id
    if medecin_id is not None:
        user.medecin_id = medecin_id

    db.commit()
    return {"message": "Informations mises à jour avec succès"}
