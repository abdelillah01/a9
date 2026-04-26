import uuid
from pydantic import BaseModel
from datetime import date
from typing import Optional
from .hypertension import HypertensionData
from .lipides import LipidesData
from .diabete import DiabeteData
from .rein import FonctionRenaleData
from .mcv import MCVData
from .risques import ModificateursRisque
from .reinetsang import BiologieData
from .AutresSpecificites import AutresSpecificitesData
from .Maladieahautrisque import MaladieHautRisqueData
from .ecg import ECGData
from .bilan_biologique import BilanBiologiqueData
from .formule_numeration_sanguine import FormuleNumerationSanguineData

class PatientCreate(BaseModel):
    patient_id: Optional[uuid.UUID] = None  # UUID du patient déjà créé via POST /patients
    nom: str
    prenom: str
    origine_ethnique: int
    sexe: bool  # True = Masculin, False = Féminin
    poids: float
    taille: int
    tour_taille: int
    date_naissance: date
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

    @property
    def age(self) -> int:
        return date.today().year - self.date_naissance.year

    @property
    def imc(self) -> float:
        # Calcul de l'IMC avec sécurité division par zéro
        if self.taille == 0: 
            return 0.0
        return round(self.poids / ((self.taille / 100) ** 2), 2)

    @property
    def imc_status(self) -> str:
        i = self.imc
        if i < 18.5: return "Insuffisance pondérale"
        if i < 25: return "Normal"
        if i < 30: return "Surpoids"
        return "Obésité"
    
PatientCreate.model_rebuild()