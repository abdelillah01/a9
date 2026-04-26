import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database.session import Base


class Role(Base):
    __tablename__ = "roles"

    id          = Column(Integer, primary_key=True, index=True)
    name        = Column(String(50), unique=True, nullable=False)  # admin, doctor, secretary
    description = Column(String(255), nullable=True)

    users = relationship("User", back_populates="role")


class User(Base):
    __tablename__ = "users"

    id                   = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email                = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password      = Column(String(255), nullable=False)
    full_name            = Column(String(255), nullable=False)
    role_id              = Column(Integer, ForeignKey("roles.id"), nullable=True)
    is_active            = Column(Boolean, default=True)
    created_at           = Column(DateTime, default=datetime.utcnow)
    last_login           = Column(DateTime, nullable=True)
    preferred_language   = Column(String(10), default="fr")
    must_change_password = Column(Boolean, default=False)  # True pour les mdp provisoires
    telephone            = Column(String(20), nullable=True)
    etablissement        = Column(String(255), nullable=True)
    numero_rpps          = Column(String(50), nullable=True)
    is_synced            = Column(Boolean, default=False)
    medecin_id           = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)

    medecin_rattache = relationship("User", remote_side=[id], backref="mes_secretaires")
    role = relationship("Role", back_populates="users")
