from pydantic import BaseModel
from app.utils.conversions import cholesterol_gL_to_mmol_L

class LipidesData(BaseModel):
    cholesterol_total: float
    hdl: float
    triglycerides: float
    tabac: str

    @property
    def non_hdl_mmol(self) -> float:
        # Calcul : convertir (CT - HDL) (g/L) en mmol/L via utilitaire
        return round(cholesterol_gL_to_mmol_L(self.non_hdl) or 0.0, 2)

    @property
    def calcul_ldl(self) -> float:
        # Formule de Friedewald (en g/L)
        return round(self.cholesterol_total - self.hdl - (self.triglycerides / 5), 2)
    @property
    def non_hdl(self) -> float:
        return round(self.cholesterol_total - self.hdl, 2)