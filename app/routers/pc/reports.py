import os

from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import FileResponse

from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.report import ReportRequest
from app.services.pc.pdf_service import generer_pdf_patient

router = APIRouter(prefix="/reports", tags=["Rapports PDF"])


@router.post("/generate")
async def generate_report(
    body: ReportRequest,
    current_user: User = Depends(get_current_user),
):
    patient_data = {
        "nom_complet": body.nom_complet,
        "date_naissance": body.date_naissance or "Non renseignée",
    }

    try:
        file_path = generer_pdf_patient(
            patient_data=patient_data,
            diagnostic_result=body.diagnostic_result,
        )

        if not os.path.exists(file_path):
            raise Exception("Le fichier PDF n'a pas pu être généré sur le disque.")

        safe_name = body.nom_complet.replace(" ", "_")
        return FileResponse(
            path=file_path,
            filename=f"Rapport_{safe_name}.pdf",
            media_type="application/pdf",
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la génération du document : {str(e)}",
        )
