from pydantic import BaseModel
from typing import Optional


class BilanBiologiqueData(BaseModel):
    acide_urique: Optional[float] = None
    tsh_us: Optional[float] = None
    calcemie: Optional[float] = None
