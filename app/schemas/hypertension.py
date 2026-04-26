from enum import Enum
from pydantic import BaseModel
from typing import Optional

class DippingType(str, Enum):
    dipper = "Dipper"
    non_dipper = "Non Dipper"
    extreme_dipper = "Extrême Dipper"
    reverse_dipper = "Reverse Dipper"

class HypertensionData(BaseModel):
    type_mesure: str  
    pas: int
    pad: int
    fc: int  
    deja_traite: bool
    medicament_hors_hta: Optional[str] = None
    medicament_hta: Optional[str] = None
    dipping: Optional[DippingType] = None
    traitement_actuel: Optional[str] = "Aucun"

    def est_bradycarde(self) -> bool:
        
        t = self.type_mesure.lower()
        # Si mesure de nuit ou sur 24h, seuil à 40
        if "24h" in t or "nuit" in t:
            return self.fc < 40
        # Sinon (cabinet ou jour), seuil à 50
        return self.fc < 50

    @property
    def diagnostic(self) -> str:
        
        t = self.type_mesure.lower()
        
        #logique
        if "24h" in t or "mapa" in t:
            if self.pas >= 130 or self.pad >= 80:
                return "HTA Confirmée (MAPA)"
        elif "cabinet" in t:
            if self.pas >= 140 or self.pad >= 90:
                return "HTA Grade 1 ou +"
        
        if self.pas < 120 and self.pad < 80:
            return "Tension Normale"
            
        return "Tension Limite / À surveiller"