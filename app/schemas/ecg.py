from pydantic import BaseModel
from typing import Optional


class ECGData(BaseModel):
    rythme: Optional[str] = None
    frequence_cardiaque: Optional[int] = None
    hag: bool = False
    hvg: bool = False
