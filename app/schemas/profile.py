from pydantic import BaseModel, EmailStr
from typing import Optional

class UserProfileBase(BaseModel):
    nom: str
    prenom: str
    telephone: Optional[str] = None
    email_professionnel: EmailStr
    etablissement: Optional[str] = None

    class Config:
        from_attributes = True


class DoctorProfile(UserProfileBase):
    mot_de_passe: str  # Pour la modification/création
    numero_rpps: str