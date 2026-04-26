from pydantic import BaseModel
from typing import Optional


class ReportRequest(BaseModel):
    """
    Corps de la requête POST /reports/generate.
    Le frontend récupère ces données depuis la réponse de POST /diagnostics/analyze
    et les renvoie ici pour générer le PDF.
    """
    nom_complet: str
    date_naissance: Optional[str] = None
    diagnostic_result: Optional[dict] = None  # Réponse complète de /diagnostics/analyze
