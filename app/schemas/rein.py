from pydantic import BaseModel

class FonctionRenaleData(BaseModel):
    maladie_renale: bool = False
    dfg: float = 90.0  
    albumunurie: float = 0.0  # En mg/24h ou mg/g

    @property
    def a_besoin_de_traitement(self) -> bool:
        """
        Détermine si une atteinte rénale nécessite une prescription d'IEC ou ARA-II
        
        """
        return self.maladie_renale or self.dfg < 60 or self.albumunurie > 30

    @property
    def alerte_valance(self) -> bool:
        """
        Déclenche l'alerte spécifique pour la Valance 10mg.
        """
        return self.dfg < 60