from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models.user import User
from app.core.security import verify_password


def authenticate_user(db: Session, email: str, password: str) -> User | None:
    clean_email = email.lower().strip()
    user = db.query(User).filter(User.email == clean_email).first()

    if user is None or not verify_password(password, user.hashed_password):
        return None

    user.last_login = datetime.now(timezone.utc)
    try:
        db.commit()
        db.refresh(user)
    except Exception as e:
        db.rollback()
        print(f"Erreur mise à jour last_login : {e}")

    return user
