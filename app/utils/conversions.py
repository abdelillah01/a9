
from typing import Optional

def creatinine_umolL_to_mg_dl(creat_umol_per_L: Optional[float]) -> Optional[float]:
    """Convertit la créatinine de µmol/L en mg/dL.

    Utilisé précédemment comme: `creat_mg_dl = creatinine / 88.4`.
    """
    if creat_umol_per_L is None:
        return None
    return round(creat_umol_per_L / 88.4, 4)


def cholesterol_gL_to_mmol_L(cholesterol_g_per_L: Optional[float]) -> Optional[float]:
    """Convertit le cholestérol de g/L en mmol/L.

    Facteur utilisé dans le projet: 1 g/L = 2.586 mmol/L
    """
    if cholesterol_g_per_L is None:
        return None
    return round(cholesterol_g_per_L * 2.586, 4)


def cholesterol_mmol_L_to_g_L(cholesterol_mmol_L: Optional[float]) -> Optional[float]:
    """Convertit le cholestérol de mmol/L en g/L (inverse de 2.586)."""
    if cholesterol_mmol_L is None:
        return None
    return round(cholesterol_mmol_L / 2.586, 4)


def non_hdl_gL_to_mmol_L(total_g_L: Optional[float], hdl_g_L: Optional[float]) -> Optional[float]:
    """Convertit (CT - HDL) en mmol/L en supposant que les valeurs sont en g/L."""
    if total_g_L is None or hdl_g_L is None:
        return None
    return cholesterol_gL_to_mmol_L(total_g_L - hdl_g_L)


def glucose_mg_dl_to_mmol_L(mg_dl: Optional[float]) -> Optional[float]:
    """Convertit glucose mg/dL en mmol/L (facteur ≈ 18.0182)."""
    if mg_dl is None:
        return None
    return round(mg_dl / 18.0182, 4)


def glucose_mmol_L_to_mg_dl(mmol_L: Optional[float]) -> Optional[float]:
    """Convertit glucose mmol/L en mg/dL."""
    if mmol_L is None:
        return None
    return round(mmol_L * 18.0182, 4)


def calcium_mg_L_to_mmol_L(mg_per_L: Optional[float]) -> Optional[float]:
    """Convertit calcium mg/L en mmol/L (masse molaire Ca ≈ 40.078 g/mol)."""
    if mg_per_L is None:
        return None
    return round(mg_per_L / 40.078, 4)


def calcium_mmol_L_to_mg_L(mmol_per_L: Optional[float]) -> Optional[float]:
    """Convertit calcium mmol/L en mg/L."""
    if mmol_per_L is None:
        return None
    return round(mmol_per_L * 40.078, 4)


# --- Créatinine ---
CREATININE_MW_G_PER_MOL = 113.12

def creatinine_umolL_to_mg_L(creat_umol_per_L: Optional[float]) -> Optional[float]:
    """µmol/L -> mg/L"""
    if creat_umol_per_L is None:
        return None
    # mg/L = µmol/L * (g/mol) / 1000
    return round(creat_umol_per_L * (CREATININE_MW_G_PER_MOL / 1000), 4)


def creatinine_mg_L_to_umol_L(creat_mg_per_L: Optional[float]) -> Optional[float]:
    """mg/L -> µmol/L"""
    if creat_mg_per_L is None:
        return None
    return round(creat_mg_per_L * 1000 / CREATININE_MW_G_PER_MOL, 4)


def creatinine_umolL_to_mg_dl(creat_umol_per_L: Optional[float]) -> Optional[float]:
    """µmol/L -> mg/dL (compatibilité historique)."""
    mg_per_L = creatinine_umolL_to_mg_L(creat_umol_per_L)
    if mg_per_L is None:
        return None
    # mg/dL = mg/L / 10
    return round(mg_per_L / 10, 4)


def creatinine_mg_dl_to_umol_L(creat_mg_per_dl: Optional[float]) -> Optional[float]:
    """mg/dL -> µmol/L"""
    if creat_mg_per_dl is None:
        return None
    mg_per_L = creat_mg_per_dl * 10
    return creatinine_mg_L_to_umol_L(mg_per_L)


# --- Urée (urée molaire ≈ 60.06 g/mol) ---
UREA_MW_G_PER_MOL = 60.06

def urea_umolL_to_mg_L(urea_umol_per_L: Optional[float]) -> Optional[float]:
    if urea_umol_per_L is None:
        return None
    return round(urea_umol_per_L * (UREA_MW_G_PER_MOL / 1000), 4)


def urea_mg_L_to_umol_L(urea_mg_per_L: Optional[float]) -> Optional[float]:
    if urea_mg_per_L is None:
        return None
    return round(urea_mg_per_L * 1000 / UREA_MW_G_PER_MOL, 4)


# --- Acide urique (≈168.11 g/mol) ---
URIC_ACID_MW_G_PER_MOL = 168.11

def uric_umolL_to_mg_L(uric_umol_per_L: Optional[float]) -> Optional[float]:
    if uric_umol_per_L is None:
        return None
    return round(uric_umol_per_L * (URIC_ACID_MW_G_PER_MOL / 1000), 4)


def uric_mg_L_to_umol_L(uric_mg_per_L: Optional[float]) -> Optional[float]:
    if uric_mg_per_L is None:
        return None
    return round(uric_mg_per_L * 1000 / URIC_ACID_MW_G_PER_MOL, 4)


# --- Albuminurie / rapports ---
def mg_per_g_to_mg_per_mmol(mg_per_g: Optional[float]) -> Optional[float]:
    """Convertit mg/g (albumine/créatinine) en mg/mmol.

    Utilise le facteur basé sur la créatinine (1 g créatinine ≈ 8.84 mmol).
    """
    if mg_per_g is None:
        return None
    return round(mg_per_g / 8.84, 4)


def mg_per_mmol_to_mg_per_g(mg_per_mmol: Optional[float]) -> Optional[float]:
    if mg_per_mmol is None:
        return None
    return round(mg_per_mmol * 8.84, 4)


def albumin_mg24h_to_mg_per_g(albumin_mg_24h: Optional[float], creatinine_g_24h: Optional[float]) -> Optional[float]:
    """Convertit albuminurie mg/24h en rapport mg/g en fournissant créatinine 24h (g)."""
    if albumin_mg_24h is None or creatinine_g_24h in (None, 0):
        return None
    return round(albumin_mg_24h / creatinine_g_24h, 4)


def albumin_mg24h_to_mg_per_mmol(albumin_mg_24h: Optional[float], creatinine_g_24h: Optional[float]) -> Optional[float]:
    """Convertit mg/24h en mg/mmol en utilisant la créatinine 24h (g) et la masse molaire."""
    if albumin_mg_24h is None or creatinine_g_24h in (None, 0):
        return None
    # convertir créatinine g -> mmol
    creat_mmol = creatinine_g_24h * 1000 / CREATININE_MW_G_PER_MOL
    return round(albumin_mg_24h / creat_mmol, 4)


# --- TSH: µUI/mL <-> mUI/L (équivalence numérique) ---
def tsh_uUI_per_mL_to_mUI_per_L(value: Optional[float]) -> Optional[float]:
    if value is None:
        return None
    return value


def tsh_mUI_per_L_to_uUI_per_mL(value: Optional[float]) -> Optional[float]:
    if value is None:
        return None
    return value

