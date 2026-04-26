from fastapi import APIRouter, Depends, HTTPException, status
from jose import JWTError
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    generate_local_encryption_key,
    hash_password,
    verify_password,
)
from app.core.dependencies import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.auth import (
    TokenResponse,
    RefreshRequest,
    AccessTokenResponse,
    LangueUpdate,
    PasswordChange,
)
from app.services.auth_service import authenticate_user
from app.config import settings

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
async def login(
    db: Session = Depends(get_db),
    form_data: OAuth2PasswordRequestForm = Depends()
):
    user = authenticate_user(db, email=form_data.username, password=form_data.password)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Ce compte est suspendu. Contactez l'administrateur."
        )

    token_data = {
        "sub": str(user.id),
        "email": user.email,
        "role": user.role.name if user.role else "utilisateur",
    }

    return TokenResponse(
        access_token=create_access_token(token_data),
        refresh_token=create_refresh_token(token_data),
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        local_encryption_key=generate_local_encryption_key(),
    )


@router.post("/refresh", response_model=AccessTokenResponse)
async def refresh_token(request: RefreshRequest, db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Refresh token invalide ou expiré. Reconnectez-vous.",
    )

    try:
        payload = decode_token(request.refresh_token)
        if payload.get("type") != "refresh":
            raise credentials_exception
        user_id = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    user = db.query(User).filter(User.id == user_id).first()
    if user is None or not user.is_active:
        raise credentials_exception

    return AccessTokenResponse(
        access_token=create_access_token({
            "sub": str(user.id),
            "email": user.email,
            "role": user.role.name if user.role else "utilisateur",
        }),
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user)):
    return {
        "message": f"Au revoir {current_user.full_name}. Déconnexion réussie.",
        "detail": "Supprimez vos tokens localement."
    }


@router.get("/me")
async def get_my_profile(current_user: User = Depends(get_current_user)):
    return {
        "id": str(current_user.id),
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role.name if current_user.role else "utilisateur",
        "preferred_language": current_user.preferred_language,
        "must_change_password": current_user.must_change_password,
    }


@router.patch("/me/language")
async def update_language(
    body: LangueUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    langues_valides = {"fr", "ar", "en"}
    if body.langue not in langues_valides:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Langue non supportée : '{body.langue}'. Valides : {sorted(langues_valides)}",
        )
    current_user.preferred_language = body.langue
    db.commit()
    return {"message": f"Langue mise à jour : '{body.langue}'"}


@router.post("/me/change-password")
async def change_password(
    body: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(body.ancien_mot_de_passe, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Ancien mot de passe incorrect.",
        )
    if len(body.nouveau_mot_de_passe) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Le nouveau mot de passe doit contenir au moins 8 caractères.",
        )
    current_user.hashed_password = hash_password(body.nouveau_mot_de_passe)
    current_user.must_change_password = False
    db.commit()
    return {"message": "Mot de passe mis à jour avec succès."}
