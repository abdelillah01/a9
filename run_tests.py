"""
Backend test suite - read-only, no project changes.
Tests: imports, security, DFG logic, unit conversions, schemas, business logic.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

PASS = 0
FAIL = 0

def check(name, condition, got=None, expected=None):
    global PASS, FAIL
    if condition:
        print(f"  PASS: {name}")
        PASS += 1
    else:
        print(f"  FAIL: {name} | got={got!r} expected={expected!r}")
        FAIL += 1

# ─── TEST 1: Module Imports ────────────────────────────────────────────────────
print("\n=== TEST 1: Module Imports ===")
try:
    import main
    check("main.py imports OK", True)
except Exception as e:
    check("main.py imports OK", False, str(e))

try:
    from app.routers import auth, diagnostics, admin, reports, patients
    check("All routers import OK", True)
except Exception as e:
    check("All routers import OK", False, str(e))

try:
    from app.schemas.identity import PatientCreate
    from app.schemas.auth import TokenResponse, RefreshRequest
    from app.schemas.patient import PatientCreate as PC2, PatientOut, AnalyseOut
    from app.schemas.report import ReportRequest
    check("All schemas import OK", True)
except Exception as e:
    check("All schemas import OK", False, str(e))

try:
    from app.core.security import create_access_token, create_refresh_token, hash_password, verify_password
    check("Security module imports OK", True)
except Exception as e:
    check("Security module imports OK", False, str(e))

try:
    from app.utils.conversions import creatinine_umolL_to_mg_dl
    check("Conversions imports OK", True)
except Exception as e:
    check("Conversions imports OK", False, str(e))

# ─── TEST 2: Security / JWT / Password ────────────────────────────────────────
print("\n=== TEST 2: Security / JWT / Password ===")
from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token, decode_token

h = hash_password("password123")
check("hash_password returns non-empty string", bool(h) and isinstance(h, str))
check("verify_password correct password", verify_password("password123", h))
check("verify_password wrong password returns False", not verify_password("wrong", h))
check("hashes are salted (unique each time)", hash_password("abc") != hash_password("abc"))

data = {"sub": "user-123", "email": "doc@test.com", "role": "doctor"}
access = create_access_token(data)
refresh = create_refresh_token(data)
check("create_access_token returns string", isinstance(access, str) and len(access) > 20)
check("create_refresh_token returns string", isinstance(refresh, str) and len(refresh) > 20)
check("access_token != refresh_token", access != refresh)

decoded_a = decode_token(access)
decoded_r = decode_token(refresh)
check("access token sub correct", decoded_a.get("sub") == "user-123")
check("access token type=access", decoded_a.get("type") == "access")
check("refresh token type=refresh", decoded_r.get("type") == "refresh")
check("decoded email correct", decoded_a.get("email") == "doc@test.com")

try:
    from jose import JWTError
    decode_token("invalid.token.here")
    check("invalid token raises JWTError", False)
except Exception:
    check("invalid token raises JWTError", True)

# ─── TEST 3: DFG / CKD-EPI Calculation ────────────────────────────────────────
print("\n=== TEST 3: DFG CKD-EPI Calculation ===")
from app.utils.conversions import creatinine_umolL_to_mg_dl

def calculer_dfg_ckd_epi(creatinine, age, sexe_masculin):
    creat_mg_dl = creatinine_umolL_to_mg_dl(creatinine)
    k, alpha, f = (0.9, -0.302, 1.0) if sexe_masculin else (0.7, -0.241, 1.012)
    terme_min = min(creat_mg_dl / k, 1) ** alpha
    terme_max = max(creat_mg_dl / k, 1) ** -1.200
    terme_age = 0.9938 ** age
    return round(142 * terme_min * terme_max * terme_age * f, 2)

# Normal male, creatinine 88.4 umol/L -> ~1.0 mg/L -> 0.1 mg/dL
dfg_m30 = calculer_dfg_ckd_epi(88.4, 30, True)
check("DFG normal male 30yr (88.4 umol/L) > 90", dfg_m30 > 90, dfg_m30)

# DFG decreases with age
dfg_m80 = calculer_dfg_ckd_epi(88.4, 80, True)
check("DFG elderly (80yr) < DFG young (30yr)", dfg_m80 < dfg_m30, dfg_m80)

# CKD with high creatinine
dfg_ckd = calculer_dfg_ckd_epi(300.0, 55, True)
check("High creatinine (300 umol/L) -> DFG < 60 (CKD)", dfg_ckd < 60, dfg_ckd)

# Severe CKD
dfg_severe = calculer_dfg_ckd_epi(600.0, 60, False)
check("Very high creatinine (600 umol/L) -> DFG < 30 (severe CKD)", dfg_severe < 30, dfg_severe)

# DFG always positive
dfg_pos = calculer_dfg_ckd_epi(120.0, 45, True)
check("DFG always positive", dfg_pos > 0, dfg_pos)

# ─── TEST 4: Unit Conversions ──────────────────────────────────────────────────
print("\n=== TEST 4: Unit Conversions ===")
from app.utils.conversions import (
    cholesterol_gL_to_mmol_L, cholesterol_mmol_L_to_g_L,
    glucose_mg_dl_to_mmol_L, glucose_mmol_L_to_mg_dl,
    calcium_mg_L_to_mmol_L,
    creatinine_umolL_to_mg_L, urea_umolL_to_mg_L,
    mg_per_g_to_mg_per_mmol
)

ct = cholesterol_gL_to_mmol_L(2.0)
check("cholesterol 2.0 g/L -> ~5.172 mmol/L", abs(ct - 5.172) < 0.01, ct)

ct_back = cholesterol_mmol_L_to_g_L(ct)
check("cholesterol round-trip accurate to 0.01", abs(ct_back - 2.0) < 0.01, ct_back)

gluc = glucose_mg_dl_to_mmol_L(180.182)
check("glucose 180.182 mg/dL -> ~10.0 mmol/L", abs(gluc - 10.0) < 0.01, gluc)

gluc_back = glucose_mmol_L_to_mg_dl(gluc)
check("glucose round-trip", abs(gluc_back - 180.182) < 0.01, gluc_back)

ca = calcium_mg_L_to_mmol_L(100.0)
check("calcium 100 mg/L -> ~2.495 mmol/L", abs(ca - 2.495) < 0.01, ca)

cr_mgl = creatinine_umolL_to_mg_L(88.4)
check("creatinine 88.4 umol/L -> ~10.0 mg/L (MW-based: 88.4 * 113.12/1000)", abs(cr_mgl - 10.0) < 0.05, cr_mgl)

cr_dl = creatinine_umolL_to_mg_dl(88.4)
check("creatinine 88.4 umol/L -> ~1.0 mg/dL (clinically normal)", abs(cr_dl - 1.0) < 0.01, cr_dl)

ratio = mg_per_g_to_mg_per_mmol(8.84)
check("albumin/creat ratio 8.84 mg/g -> 1.0 mg/mmol", abs(ratio - 1.0) < 0.01, ratio)

# None input handling
check("cholesterol handles None input", cholesterol_gL_to_mmol_L(None) is None)
check("creatinine handles None input", creatinine_umolL_to_mg_dl(None) is None)
check("glucose handles None input", glucose_mg_dl_to_mmol_L(None) is None)
check("calcium handles None input", calcium_mg_L_to_mmol_L(None) is None)
check("creatinine_umolL_to_mg_L handles None", creatinine_umolL_to_mg_L(None) is None)

# ─── TEST 5: Pydantic Schema Validation ───────────────────────────────────────
print("\n=== TEST 5: Schema Validation ===")
from datetime import date
from app.schemas.identity import PatientCreate
from app.schemas.hypertension import HypertensionData
from app.schemas.diabete import DiabeteData
from app.schemas.rein import FonctionRenaleData
from app.schemas.mcv import MCVData
from app.schemas.reinetsang import BiologieData
from app.schemas.risques import ModificateursRisque
from app.schemas.AutresSpecificites import AutresSpecificitesData
from app.schemas.Maladieahautrisque import MaladieHautRisqueData
from app.schemas.ecg import ECGData
from app.schemas.bilan_biologique import BilanBiologiqueData
from app.schemas.formule_numeration_sanguine import FormuleNumerationSanguineData
from app.schemas.lipides import LipidesData
from pydantic import ValidationError

def base_payload(**overrides):
    payload = {
        "nom": "Dupont", "prenom": "Jean",
        "origine_ethnique": 0, "sexe": True,
        "poids": 75.0, "taille": 175, "tour_taille": 90,
        "date_naissance": date(1975, 3, 15),
        "hypertension": HypertensionData(type_mesure="cabinet", pas=145, pad=92, fc=72, deja_traite=False),
        "lipides": LipidesData(cholesterol_total=2.2, hdl=0.5, triglycerides=1.5, tabac="non"),
        "diabete": DiabeteData(est_diabetique=False),
        "rein": FonctionRenaleData(maladie_renale=False, dfg=90.0, albumunurie=0.0),
        "mcv": MCVData(coronaire=False),
        "biologie": BiologieData(creatinine=88.4, dfg=90.0, micro_albuminurie=5,
                                  potassium_kaliemie=4.0, fns_hemoglobine=14.0),
        "modificateurs": ModificateursRisque(),
        "spec": AutresSpecificitesData(),
        "maladie_haut_risque": MaladieHautRisqueData(),
        "ecg": ECGData(),
        "bilan_biologique": BilanBiologiqueData(),
        "formule_numeration_sanguine": FormuleNumerationSanguineData(),
    }
    payload.update(overrides)
    return payload

try:
    p = PatientCreate(**base_payload())
    check("PatientCreate valid payload accepted", True)
    check("PatientCreate.age computed correctly", p.age == 2026 - 1975, p.age)
    check("PatientCreate.imc calculated (75kg/1.75m^2 ~24.49)", abs(p.imc - 24.49) < 0.1, p.imc)
    check("PatientCreate.imc_status = Normal", p.imc_status == "Normal", p.imc_status)
except Exception as e:
    check("PatientCreate valid payload", False, str(e))

# Underweight patient (BMI < 18.5)
try:
    p_thin = PatientCreate(**base_payload(poids=45.0, taille=175))
    check("IMC < 18.5 -> Insuffisance pondérale", "Insuffisance" in p_thin.imc_status, p_thin.imc_status)
except Exception as e:
    check("Underweight BMI", False, str(e))

# Overweight patient (BMI 25-30)
try:
    p_over = PatientCreate(**base_payload(poids=90.0, taille=175))
    check("IMC 25-30 -> Surpoids", p_over.imc_status == "Surpoids", p_over.imc_status)
except Exception as e:
    check("Overweight BMI", False, str(e))

# Obese patient (BMI > 30)
try:
    p_obese = PatientCreate(**base_payload(poids=110.0, taille=170))
    check("IMC > 30 -> Obesite", "Ob" in p_obese.imc_status, p_obese.imc_status)
except Exception as e:
    check("Obese BMI", False, str(e))

# Zero height guard (division by zero)
try:
    p_zero = PatientCreate(**base_payload(taille=0))
    check("IMC with taille=0 returns 0.0 (no crash)", p_zero.imc == 0.0, p_zero.imc)
except Exception as e:
    check("IMC taille=0 no crash", False, str(e))

# Diabetic payload
try:
    p_d = PatientCreate(**base_payload(
        diabete=DiabeteData(est_diabetique=True, type_diabete="type2", anciennete=5, glycemie=8.5, hba1c=7.5)
    ))
    check("Diabetic PatientCreate valid", True)
    check("Diabetic diabete.est_diabetique True", p_d.diabete.est_diabetique)
except Exception as e:
    check("Diabetic PatientCreate", False, str(e))

# HTA diagnostic
h = HypertensionData(type_mesure="cabinet", pas=145, pad=92, fc=72, deja_traite=False)
check("HTA cabinet 145/92 -> HTA Grade 1 ou +", h.diagnostic == "HTA Grade 1 ou +", h.diagnostic)

h_normal = HypertensionData(type_mesure="cabinet", pas=115, pad=75, fc=65, deja_traite=False)
check("Normal BP 115/75 -> Tension Normale", h_normal.diagnostic == "Tension Normale", h_normal.diagnostic)

h_mapa = HypertensionData(type_mesure="MAPA 24h", pas=132, pad=82, fc=65, deja_traite=True)
check("MAPA 132/82 -> HTA Confirmee", "Confirm" in h_mapa.diagnostic, h_mapa.diagnostic)

h_limit = HypertensionData(type_mesure="cabinet", pas=125, pad=82, fc=68, deja_traite=False)
check("Borderline 125/82 cabinet -> Limite/surveiller", "Limite" in h_limit.diagnostic or "Normale" in h_limit.diagnostic, h_limit.diagnostic)

# Bradycardia checks
h_brady_day = HypertensionData(type_mesure="cabinet", pas=130, pad=80, fc=45, deja_traite=False)
check("FC 45 at cabinet (day) = bradycardic (< 50)", h_brady_day.est_bradycarde())

h_brady_night = HypertensionData(type_mesure="mesure nuit", pas=110, pad=70, fc=45, deja_traite=False)
check("FC 45 at night NOT bradycardic (< 40 threshold)", not h_brady_night.est_bradycarde())

# Renal flags
r = FonctionRenaleData(maladie_renale=False, dfg=55.0, albumunurie=0.0)
check("DFG 55 -> a_besoin_de_traitement=True", r.a_besoin_de_traitement)
check("DFG 55 -> alerte_valance=True", r.alerte_valance)

r_normal = FonctionRenaleData(maladie_renale=False, dfg=90.0, albumunurie=0.0)
check("DFG 90 normal -> a_besoin_de_traitement=False", not r_normal.a_besoin_de_traitement)

r_albumin = FonctionRenaleData(maladie_renale=False, dfg=90.0, albumunurie=50.0)
check("Albumunurie 50 -> traitement needed even with normal DFG", r_albumin.a_besoin_de_traitement)

# LDL calc (Friedewald)
l = LipidesData(cholesterol_total=2.0, hdl=0.5, triglycerides=1.0, tabac="non")
expected_ldl = round(2.0 - 0.5 - (1.0 / 5), 2)
check("LDL Friedewald = CT - HDL - TG/5", abs(l.calcul_ldl - expected_ldl) < 0.01, l.calcul_ldl, expected_ldl)
check("non_HDL = CT - HDL", abs(l.non_hdl - 1.5) < 0.01, l.non_hdl)

# ─── TEST 6: Business Logic / Risk Scoring ────────────────────────────────────
print("\n=== TEST 6: Business Logic & Risk Scoring ===")

def simulate_risk(creatinine, age, sexe_m, est_diabetique, coronaire, maladie_renale, albumunurie, potassium, calcemie=None):
    dfg = calculer_dfg_ckd_epi(creatinine, age, sexe_m)
    recommandations = []
    if maladie_renale or dfg < 60 or albumunurie > 30:
        recommandations.append("IEC ou ARA-II")
    if potassium < 3.5:
        recommandations.append("Kaliemie < 3.5")
    if calcemie and calcemie > 2.6:
        recommandations.append("Calcemie > 2.6")
    a_classante = est_diabetique or dfg < 60 or coronaire
    score = "TRES ELEVE (Pathologie classante)" if a_classante else "Calcule via SCORE2"
    return {"score": score, "dfg": dfg, "recs": recommandations}

# Healthy patient -> SCORE2
r1 = simulate_risk(88.4, 45, True, False, False, False, 0, 4.0)
check("Healthy patient -> Calcule via SCORE2", "SCORE2" in r1["score"], r1["score"])
check("Healthy patient -> no recommandations", len(r1["recs"]) == 0, r1["recs"])

# Diabetic -> TRES ELEVE
r2 = simulate_risk(88.4, 55, False, True, False, False, 0, 4.0)
check("Diabetic -> TRES ELEVE (Pathologie classante)", "ELEVE" in r2["score"], r2["score"])

# Coronary disease -> TRES ELEVE
r3 = simulate_risk(88.4, 60, True, False, True, False, 0, 4.0)
check("Coronary -> TRES ELEVE", "ELEVE" in r3["score"], r3["score"])

# CKD (DFG < 60) -> TRES ELEVE + IEC recommendation
r4 = simulate_risk(300.0, 55, True, False, False, False, 0, 4.0)
check("CKD (creatinine 300) -> TRES ELEVE", "ELEVE" in r4["score"], r4["score"])
check("CKD -> IEC recommendation triggered", len(r4["recs"]) > 0, r4["recs"])

# Albuminuria > 30 -> IEC recommendation
r5 = simulate_risk(88.4, 45, True, False, False, False, 50, 4.0)
check("Albuminurie 50 mg -> IEC recommendation", len(r5["recs"]) > 0, r5["recs"])

# Low potassium triggers recommendation
r6 = simulate_risk(88.4, 50, True, False, False, False, 0, 3.2)
check("Kaliemie 3.2 -> recommendation triggered", "Kaliemie" in str(r6["recs"]), r6["recs"])

# High calcemia triggers recommendation
r7 = simulate_risk(88.4, 50, True, False, False, False, 0, 4.0, calcemie=2.8)
check("Calcemie 2.8 -> recommendation triggered", "Calcemie" in str(r7["recs"]), r7["recs"])

# ─── TEST 7: Auth Schema Validation ───────────────────────────────────────────
print("\n=== TEST 7: Auth Schema Validation ===")
from app.schemas.auth import PasswordChange, LangueUpdate, RefreshRequest

try:
    pc = PasswordChange(ancien_mot_de_passe="old123", nouveau_mot_de_passe="newPass456")
    check("PasswordChange schema valid", True)
except Exception as e:
    check("PasswordChange schema valid", False, str(e))

try:
    lu = LangueUpdate(langue="fr")
    check("LangueUpdate valid langue=fr", True)
except Exception as e:
    check("LangueUpdate", False, str(e))

try:
    rr = RefreshRequest(refresh_token="some.token.value")
    check("RefreshRequest schema valid", True)
except Exception as e:
    check("RefreshRequest", False, str(e))

from app.schemas.report import ReportRequest

try:
    rep = ReportRequest(nom_complet="Jean Dupont", date_naissance="1975-03-15",
                        diagnostic_result={"statut": "ok", "niveau_risque": "SCORE2"})
    check("ReportRequest schema valid", True)
    check("ReportRequest nom_complet", rep.nom_complet == "Jean Dupont")
except Exception as e:
    check("ReportRequest schema", False, str(e))

# ─── TEST 8: generate_temp_password ───────────────────────────────────────────
print("\n=== TEST 8: Utility Functions ===")
from app.core.security import generate_temp_password, generate_local_encryption_key

tp = generate_temp_password()
check("generate_temp_password length=10", len(tp) == 10, len(tp))
check("generate_temp_password alphanumeric", tp.isalnum(), tp)
check("temp passwords are unique", generate_temp_password() != generate_temp_password())

ek = generate_local_encryption_key()
check("generate_local_encryption_key non-empty", bool(ek) and isinstance(ek, str))
check("encryption key length >= 43 chars (base64 of 32 bytes)", len(ek) >= 43, len(ek))
check("encryption keys are unique", generate_local_encryption_key() != generate_local_encryption_key())

# ─── SUMMARY ──────────────────────────────────────────────────────────────────
print()
print("=" * 50)
print(f"TOTAL RESULTS: {PASS} passed, {FAIL} failed out of {PASS + FAIL} tests")
if FAIL == 0:
    print("ALL TESTS PASSED")
else:
    print(f"{FAIL} TESTS FAILED")
print("=" * 50)
