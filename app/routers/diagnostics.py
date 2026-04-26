import json

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.schemas.identity import PatientCreate
from app.core.dependencies import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.models.patient import Analyse
from app.utils.conversions import creatinine_umolL_to_mg_dl

router = APIRouter(prefix="/diagnostics", tags=["Diagnostics"])


def calculer_dfg_ckd_epi(creatinine: float, age: int, sexe_masculin: bool) -> float:
    creat_mg_dl = creatinine_umolL_to_mg_dl(creatinine)
    k, alpha, f = (0.9, -0.302, 1.0) if sexe_masculin else (0.7, -0.241, 1.012)
    terme_min = min(creat_mg_dl / k, 1) ** alpha
    terme_max = max(creat_mg_dl / k, 1) ** -1.200
    terme_age = 0.9938 ** age
    return round(142 * terme_min * terme_max * terme_age * f, 2)


@router.post("/analyze")
async def analyze_patient(
    patient: PatientCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if current_user.role_id == 3 and not current_user.medecin_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Action impossible : vous n'êtes rattachée à aucun médecin."
        )
    medecin_referent_id = current_user.medecin_id if current_user.role_id == 3 else current_user.id

    h, l, d, r, m, b, s = (
        patient.hypertension, patient.lipides, patient.diabete,
        patient.rein, patient.mcv, patient.biologie, patient.spec
    )

    recommandations = []
    dfg_biologique = calculer_dfg_ckd_epi(b.creatinine, patient.age, patient.sexe)

    if r.maladie_renale or dfg_biologique < 60 or r.albumunurie > 30:
        recommandations.append("Atteinte Rénale détectée : Prescription IEC ou ARA-II")
    if b.potassium_kaliemie < 3.5:
        recommandations.append("Kaliémie < 3.5 : Faire échographie abdominale (surrénales)")
    if b.calcemie and b.calcemie > 2.6:
        recommandations.append("Calcémie > 2.6 mmol/L : Vérifier les parathyroïdes")
    if s.grossesse:
        recommandations.append("GROSSESSE : Contre-indication absolue IEC, ARA-II et Spironolactone.")
    if s.asthme:
        recommandations.append("ASTHME : Éviter les BB non-sélectifs et mixtes.")

    a_maladie_classante = d.est_diabetique or dfg_biologique < 60 or m.coronaire
    score_interpretation = "TRÈS ÉLEVÉ (Pathologie classante)" if a_maladie_classante else "Calculé via SCORE2"

    result = {
        "statut": "Analyse médicale terminée",
        "liaison_fonctionnelle": {
            "execute_par": current_user.full_name,
            "medecin_responsable_id": str(medecin_referent_id)
        },
        "patient": {
            "nom_complet": f"{patient.nom} {patient.prenom}",
            "age": patient.age,
            "sexe": "Masculin" if patient.sexe else "Féminin",
            "imc": patient.imc,
            "interpretation_imc": patient.imc_status
        },
        "biologie": {
            "dfg_calcule": dfg_biologique,
            "creatinine": b.creatinine,
            "kaliemie": b.potassium_kaliemie,
        },
        "conduite_a_tenir": {
            "recommandations": recommandations,
            "niveau_de_risque_final": score_interpretation
        }
    }

    if patient.patient_id:
        analyse = Analyse(
            patient_id=patient.patient_id,
            medecin_id=medecin_referent_id,
            niveau_risque=score_interpretation,
            dfg_calcule=dfg_biologique,
            recommandations_json=json.dumps(recommandations, ensure_ascii=False),
            resultat_json=json.dumps(result, ensure_ascii=False),
        )
        db.add(analyse)
        db.commit()
        db.refresh(analyse)
        result["analyse_id"] = str(analyse.id)

    return result


@router.get("/my-results")
async def get_doctor_results(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    target_id = current_user.medecin_id if current_user.role_id == 3 else current_user.id
    analyses = (
        db.query(Analyse)
        .filter(Analyse.medecin_id == target_id)
        .order_by(Analyse.created_at.desc())
        .all()
    )
    return [
        {
            "id": str(a.id),
            "patient_id": str(a.patient_id),
            "niveau_risque": a.niveau_risque,
            "dfg_calcule": a.dfg_calcule,
            "created_at": a.created_at,
        }
        for a in analyses
    ]
