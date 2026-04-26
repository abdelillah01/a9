import os
from fpdf import FPDF
from datetime import datetime

REPORTS_DIR = "reports"

if not os.path.exists(REPORTS_DIR):
    os.makedirs(REPORTS_DIR)


class RapportMedical(FPDF):
    def header(self):
        self.set_font("Arial", "B", 15)
        self.cell(0, 10, "SYSTÈME EXPERT PFE - RAPPORT MÉDICAL", border=True, ln=True, align="C")
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font("Arial", "I", 8)
        self.cell(0, 10, f"Page {self.page_no()} - {datetime.now().strftime('%d/%m/%Y %H:%M')}", align="C")


def format_ai_result(ai_results: str | dict | None) -> str | None:
    if ai_results is None:
        return None
    if isinstance(ai_results, str):
        return ai_results
    if isinstance(ai_results, dict):
        prediction = ai_results.get("prediction") or ai_results.get("result") or ai_results.get("conclusion")
        confidence = ai_results.get("confiance") or ai_results.get("confidence")
        if prediction is not None:
            return f"{prediction}" if confidence is None else f"{prediction} (confiance {confidence}%)"
        return str(ai_results)
    return str(ai_results)


def generer_pdf_patient(
    patient_data: dict,
    ai_results: str | dict | None = None,
    diagnostic_result: dict | None = None,
) -> str:
    pdf = RapportMedical()
    pdf.add_page()

    # En-tête médecin
    pdf.set_font("Arial", "B", 12)
    pdf.cell(100, 8, "Dr. [NOM DU MÉDECIN]", ln=0)
    pdf.set_font("Arial", "", 10)
    pdf.cell(0, 8, f"Date: {datetime.now().strftime('%d/%m/%Y')}", ln=1, align="R")
    pdf.cell(100, 5, "Specialite : Systeme Expert", ln=1)
    pdf.cell(100, 5, "Contact : +213 XX XX XX XX", ln=1)

    pdf.ln(10)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(5)

    # Identité patient
    pdf.set_fill_color(240, 240, 240)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 10, f"PATIENT : {patient_data.get('nom_complet', '').upper()}", ln=1, fill=True)
    pdf.set_font("Arial", "", 10)
    pdf.cell(0, 8, f"Date de naissance : {patient_data.get('date_naissance', 'Non renseignee')}", ln=1)

    if diagnostic_result:
        p = diagnostic_result.get("patient", {})
        if p.get("age"):
            pdf.cell(0, 8, f"Age : {p['age']} ans", ln=1)
        if p.get("sexe"):
            pdf.cell(0, 8, f"Sexe : {p['sexe']}", ln=1)
        if p.get("imc"):
            pdf.cell(0, 8, f"IMC : {p['imc']} ({p.get('interpretation_imc', '')})", ln=1)

    pdf.ln(8)

    # Bilan biologique
    if diagnostic_result:
        bio = diagnostic_result.get("biologie", {})
        dfg = bio.get("dfg_calcule")
        creat = bio.get("creatinine")
        kali = bio.get("kaliemie")

        if any(v is not None for v in [dfg, creat, kali]):
            pdf.set_font("Arial", "B", 11)
            pdf.cell(0, 10, "BILAN BIOLOGIQUE", ln=1)
            pdf.line(10, pdf.get_y(), 80, pdf.get_y())
            pdf.ln(3)
            pdf.set_font("Arial", "", 10)
            if dfg is not None:
                pdf.cell(0, 8, f"DFG (CKD-EPI) : {dfg} mL/min/1.73m2", ln=1)
            if creat is not None:
                pdf.cell(0, 8, f"Creatinine : {creat} umol/L", ln=1)
            if kali is not None:
                pdf.cell(0, 8, f"Kaliemie : {kali} mmol/L", ln=1)
            pdf.ln(6)

    # Niveau de risque
    if diagnostic_result:
        conduite = diagnostic_result.get("conduite_a_tenir", {})
        niveau = conduite.get("niveau_de_risque_final")
        recommandations = conduite.get("recommandations", [])

        if niveau:
            pdf.set_font("Arial", "B", 12)
            pdf.cell(0, 10, "NIVEAU DE RISQUE CARDIOVASCULAIRE", ln=1)
            pdf.line(10, pdf.get_y(), 110, pdf.get_y())
            pdf.ln(3)
            pdf.set_font("Arial", "B", 11)
            pdf.set_text_color(200, 0, 0)
            pdf.cell(0, 10, niveau, ln=1)
            pdf.set_text_color(0, 0, 0)
            pdf.ln(4)

        if recommandations:
            pdf.set_font("Arial", "B", 11)
            pdf.cell(0, 10, "RECOMMANDATIONS", ln=1)
            pdf.line(10, pdf.get_y(), 80, pdf.get_y())
            pdf.ln(3)
            pdf.set_font("Arial", "", 10)
            for rec in recommandations:
                pdf.multi_cell(0, 8, f"- {rec}")
            pdf.ln(4)

    # Résultat IA (Task 5)
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 10, "RÉSULTATS DE L'ANALYSE INTELLIGENTE", ln=1)
    pdf.line(10, pdf.get_y(), 80, pdf.get_y())
    pdf.ln(5)

    ai_text = format_ai_result(ai_results)
    if ai_text:
        pdf.set_font("Arial", "B", 11)
        pdf.set_text_color(200, 0, 0)
        pdf.multi_cell(0, 8, f"Conclusion :\n{ai_text}")
        pdf.set_text_color(0, 0, 0)
    else:
        pdf.set_font("Arial", "I", 10)
        pdf.cell(0, 8, "Analyse automatique en cours de traitement...", ln=1)

    pdf.ln(20)
    pdf.set_x(130)
    pdf.set_font("Arial", "U", 10)
    pdf.cell(0, 10, "Cachet et Signature du Medecin :", ln=1, align="C")

    safe_name = patient_data.get("nom_complet", "patient").replace(" ", "_")
    filename = f"rapport_{safe_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    filepath = os.path.join(REPORTS_DIR, filename)
    pdf.output(filepath)

    return filepath
