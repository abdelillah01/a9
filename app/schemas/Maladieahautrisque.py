from pydantic import BaseModel


class MaladieHautRisqueData(BaseModel):
    maladie_cardiovasculaire: bool = False
    maladie_renale: bool = False
    hypercholesterolemie_familiale: bool = False
    diabete: bool = False
    
