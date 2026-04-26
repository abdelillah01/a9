from pydantic import BaseModel, Field
from typing import Optional

class BiologieData(BaseModel):
    
    
    creatinine: float = Field(..., description="Créatinine en µmol/L ou mg/L")
    
    dfg: float = Field(..., description="Débit de Filtration Glomérulaire (CKD-EPI 2021)")
    
    uree: Optional[float] = Field(None, description="Urée en µmol/L ou mg/L")
    
    micro_albuminurie: int = Field(..., description="Micro-Albuminurie en mg/24h")
    rapport_albu_creat: Optional[float] = Field(None, description="Rapport Albuminurie/Créatininurie")
    
    # IonogramME
    potassium_kaliemie: float = Field(..., description="Kaliémie en mmol/L")
    
    acide_urique: Optional[int] = Field(None, description="Acide Urique en µmol/L ou mg/L")
    
    fns_hemoglobine: float = Field(..., description="Hémoglobine (FNS) en g/dL")
    
    # µUI/mL ou mUI/L
    tsh_us: Optional[float] = Field(None, description="TSH ultra-sensible")
    
    # Calcium
    calcemie: Optional[float] = Field(None, description="Calcémie en mg/L ou mmol/L")
    stenose_renale_bilaterale: bool = Field(False, description="Présence d'une sténose rénale bilatérale")