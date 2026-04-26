import uuid
from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.database.session import get_db
from app.models.patient import Patient, Analyse
from app.models.user import User
from app.schemas.patient import PatientCreate, PatientOut, AnalyseOut

router = APIRouter(prefix="/patients", tags=["Patients"])


@router.post("", response_model=PatientOut, status_code=status.HTTP_201_CREATED)
async def create_patient(
    body: PatientCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    medecin_id = current_user.medecin_id if current_user.role_id == 3 else current_user.id
    patient = Patient(
        medecin_id=medecin_id,
        nom=body.nom.strip().upper(),
        prenom=body.prenom.strip().capitalize(),
        date_naissance=str(body.date_naissance),
        sexe=body.sexe,
        poids=body.poids,
        taille=body.taille,
        tour_taille=body.tour_taille,
        origine_ethnique=body.origine_ethnique,
    )
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient


@router.get("", response_model=List[PatientOut])
async def list_patients(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    medecin_id = current_user.medecin_id if current_user.role_id == 3 else current_user.id
    return (
        db.query(Patient)
        .filter(Patient.medecin_id == medecin_id)
        .order_by(Patient.created_at.desc())
        .all()
    )


@router.get("/{patient_id}", response_model=PatientOut)
async def get_patient(
    patient_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    medecin_id = current_user.medecin_id if current_user.role_id == 3 else current_user.id
    patient = (
        db.query(Patient)
        .filter(Patient.id == patient_id, Patient.medecin_id == medecin_id)
        .first()
    )
    if not patient:
        raise HTTPException(status_code=404, detail="Patient introuvable.")
    return patient


@router.get("/{patient_id}/analyses", response_model=List[AnalyseOut])
async def get_patient_analyses(
    patient_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    medecin_id = current_user.medecin_id if current_user.role_id == 3 else current_user.id
    patient = (
        db.query(Patient)
        .filter(Patient.id == patient_id, Patient.medecin_id == medecin_id)
        .first()
    )
    if not patient:
        raise HTTPException(status_code=404, detail="Patient introuvable.")
    return (
        db.query(Analyse)
        .filter(Analyse.patient_id == patient_id)
        .order_by(Analyse.created_at.desc())
        .all()
    )


@router.delete("/{patient_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_patient(
    patient_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    medecin_id = current_user.medecin_id if current_user.role_id == 3 else current_user.id
    patient = (
        db.query(Patient)
        .filter(Patient.id == patient_id, Patient.medecin_id == medecin_id)
        .first()
    )
    if not patient:
        raise HTTPException(status_code=404, detail="Patient introuvable.")
    db.delete(patient)
    db.commit()
