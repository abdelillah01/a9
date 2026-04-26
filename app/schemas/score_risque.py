from pydantic import BaseModel

class ScoreRisque(BaseModel):
    age: int
    pas: int
    non_hdl: float  # En mmol/L
    fumeur: bool

    @property
    def constantes_score(self) -> dict:
       
        smoker_val = 1 if self.fumeur else 0
        
        if self.age >= 70:
            # Algorithme SCORE2-OP (Sujet âgé)
            return {
                "type": "SCORE2-OP",
                "age_c": (self.age - 75) / 5,
                "sbp_c": (self.pas - 120) / 20,
                "chol_c": (self.non_hdl - 3.5) / 10,
                "smoker": smoker_val
            }
        else:
            # Algorithme SCORE2 (Sujet < 70 ans)
            return {
                "type": "SCORE2",
                "age_c": (self.age - 60) / 5,
                "sbp_c": (self.pas - 120) / 20,
                "chol_c": (self.non_hdl - 3.5) / 10,
                "smoker": smoker_val
            }