from pydantic import BaseModel
from typing import Optional

class AutresSpecificitesData(BaseModel):
    grossesse: bool = False
    asthme: bool = False
    goutte: bool = False
    toux_sous_iec: bool = False
    allergie_medicament: Optional[str] = None