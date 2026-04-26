import uuid
from datetime import date
from typing import Optional, List
from pydantic import BaseModel, ConfigDict


class PatientCreate(BaseModel):
    nom: str
    prenom: str
    date_naissance: date
    sexe: bool  # True = Masculin
    poids: float
    taille: int
    tour_taille: Optional[int] = None
    origine_ethnique: int = 0


class PatientOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    nom: str
    prenom: str
    date_naissance: str
    sexe: bool
    poids: float
    taille: int
    tour_taille: Optional[int]
    origine_ethnique: int
    created_at: str


class AnalyseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    patient_id: uuid.UUID
    niveau_risque: Optional[str]
    dfg_calcule: Optional[float]
    created_at: str
