from datetime import date
from pydantic import BaseModel
from typing import Optional

from .hypertension import HypertensionData
from .lipides import LipidesData
from .diabete import DiabeteData
from .rein import FonctionRenaleData
from .mcv import MCVData
from .reinetsang import BiologieData
from .AutresSpecificites import AutresSpecificitesData
from .risques import ModificateursRisque
from .Maladieahautrisque import MaladieHautRisqueData
from .ecg import ECGData
from .bilan_biologique import BilanBiologiqueData
from .formule_numeration_sanguine import FormuleNumerationSanguineData


class ConsultationFullData(BaseModel):
    # --- Les champs de base ---
    date_consultation: date
    type_traitement_hta: Optional[str] = None
    traitement_hors_hta: Optional[str] = None
    traitement_hta: Optional[str] = None

    # --- Les données détaillées ---
    hypertension: HypertensionData
    lipides: LipidesData
    diabete: DiabeteData
    rein: FonctionRenaleData
    mcv: MCVData
    biologie: BiologieData
    modificateurs: ModificateursRisque
    spec: AutresSpecificitesData
    maladie_haut_risque: MaladieHautRisqueData
    ecg: ECGData
    bilan_biologique: BilanBiologiqueData
    formule_numeration_sanguine: FormuleNumerationSanguineData

    #le from_attributes = True est indispensable il permet à FastAPI de transformer tes objets de base de données en ce format JSON unique sans erreur.
    class Config:
        from_attributes = True
