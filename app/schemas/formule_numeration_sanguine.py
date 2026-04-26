from pydantic import BaseModel
from typing import Optional


class FormuleNumerationSanguineData(BaseModel):
    plaquettes: Optional[float] = None
    globules_rouges: Optional[float] = None
    globules_blancs: Optional[float] = None
