from pydantic import BaseModel
from typing import Optional

class DiabeteData(BaseModel):
    est_diabetique: bool = False
    type_diabete: Optional[str] = None
    anciennete: int = 0
    glycemie: float = 0.0
    hba1c: float = 0.0 #