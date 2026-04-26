from pydantic import BaseModel


class MaladieCoronaireData(BaseModel):
    infarctus_myocarde: bool = False
    syndrome_coronarien_aigu: bool = False
    angine_poitrine: bool = False
    revascularisation_coronaire: bool = False
