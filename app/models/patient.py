import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database.session import Base


class Patient(Base):
    __tablename__ = "patients"

    id               = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    medecin_id       = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    nom              = Column(String(255), nullable=False)
    prenom           = Column(String(255), nullable=False)
    date_naissance   = Column(String(20), nullable=False)  # YYYY-MM-DD
    sexe             = Column(Boolean, nullable=False)      # True = Masculin
    poids            = Column(Float, nullable=False)
    taille           = Column(Integer, nullable=False)
    tour_taille      = Column(Integer, nullable=True)
    origine_ethnique = Column(Integer, default=0)
    created_at       = Column(String(50), default=lambda: datetime.utcnow().isoformat())

    medecin  = relationship("User", foreign_keys=[medecin_id])
    analyses = relationship("Analyse", back_populates="patient", cascade="all, delete-orphan")

    @property
    def nom_complet(self) -> str:
        return f"{self.prenom} {self.nom}"


class Analyse(Base):
    __tablename__ = "analyses"

    id            = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id    = Column(UUID(as_uuid=True), ForeignKey("patients.id", ondelete="CASCADE"), nullable=False)
    medecin_id    = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    niveau_risque = Column(String(100), nullable=True)
    dfg_calcule   = Column(Float, nullable=True)
    recommandations_json = Column(Text, nullable=True)
    resultat_json        = Column(Text, nullable=True)
    created_at    = Column(String(50), default=lambda: datetime.utcnow().isoformat())

    patient = relationship("Patient", back_populates="analyses")
    medecin = relationship("User", foreign_keys=[medecin_id])
