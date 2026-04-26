from pydantic import BaseModel
from typing import Optional

class ModificateursRisque(BaseModel):
    # Modificateurs pour reclassification 
    has_plaques_atherome: bool = False  # Échographie
    score_calcique: int = 0             # CAC > 100
    facteurs_psychosociaux: bool = False # Précarité/Stress
    atcd_familiaux_precoces: bool = False # père/frère < 55 ou mère/soeur < 65

    # Facteurs de Risques Additionnels 
    sedentarite: bool = False
    stress: bool = False
    heredite_coronaire: bool = False
    apnee_sommeil: bool = False