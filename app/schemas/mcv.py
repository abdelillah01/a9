from pydantic import BaseModel

class MCVData(BaseModel):
    coronaire: bool = False
    AOMI: bool = False
    avc: bool = False
    fa: bool = False  # Fibrillation Atriale
    insuffisance_cardiaque: bool = False
    
    
    