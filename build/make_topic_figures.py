"""Original teaching diagrams for the PCCM Encyclopedia (drawn by Claude, 2026-12-14).
Light background, blue palette. Content from standard guideline definitions noted in each caption."""
import json, os, math, textwrap
WR=lambda s,n: textwrap.wrap(s, n)

OUT = os.path.join(os.path.dirname(__file__), "out")
os.makedirs(OUT, exist_ok=True)
NAVY, ROYAL, BLUE, SKY, ICE, PALE, INK, GREY = "#0B2545", "#1D4E89", "#2F6FBF", "#60A5FA", "#BFDBFE", "#EFF6FF", "#1F2937", "#6B7280"
FONT = "font-family='Helvetica, Arial, sans-serif'"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class SVG:
    def __init__(self, w, h, title):
        self.w, self.h, self.p = w, h, []
        self.p.append(f"<rect width='{w}' height='{h}' fill='white'/>")
        self.text(w / 2, 30, title, 19, NAVY, "middle", 700)

    def rect(self, x, y, w, h, fill=PALE, stroke=BLUE, r=10, sw=1.5):
        self.p.append(f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='{r}' fill='{fill}' stroke='{stroke}' stroke-width='{sw}'/>")

    def text(self, x, y, s, size=13, color=INK, anchor="start", weight=400, italic=False):
        st = " font-style='italic'" if italic else ""
        self.p.append(f"<text x='{x}' y='{y}' {FONT} font-size='{size}' fill='{color}' text-anchor='{anchor}' font-weight='{weight}'{st}>{esc(s)}</text>")

    def lines(self, x, y, items, size=12.5, color=INK, anchor="start", gap=17, weight=400):
        for i, s in enumerate(items):
            self.text(x, y + i * gap, s, size, color, anchor, weight)

    def box(self, x, y, w, h, head, body=(), fill=PALE, stroke=BLUE, hc=NAVY, size=12.5):
        self.rect(x, y, w, h, fill, stroke)
        self.text(x + w / 2, y + 22, head, 14, hc, "middle", 700)
        self.lines(x + w / 2, y + 42, body, size, INK, "middle")

    def arrow(self, x1, y1, x2, y2, color=ROYAL, label=None):
        self.p.append(f"<line x1='{x1}' y1='{y1}' x2='{x2}' y2='{y2}' stroke='{color}' stroke-width='2' marker-end='url(#a)'/>")
        if label:
            self.text((x1 + x2) / 2 + 6, (y1 + y2) / 2 - 4, label, 11.5, GREY, "start", 400, True)

    def path(self, d, color=ROYAL, w=2.5, fill="none", dash=None):
        da = f" stroke-dasharray='{dash}'" if dash else ""
        self.p.append(f"<path d='{d}' stroke='{color}' stroke-width='{w}' fill='{fill}'{da}/>")

    def save(self, name, foot):
        self.text(12, self.h - 10, foot, 10.5, GREY)
        s = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {self.w} {self.h}' width='{self.w}' height='{self.h}'>"
             f"<defs><marker id='a' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' markerHeight='7' orient='auto-start-reverse'>"
             f"<path d='M0,0 L10,5 L0,10 z' fill='{ROYAL}'/></marker></defs>" + "".join(self.p) + "</svg>")
        open(os.path.join(OUT, name), "w").write(s)


FIG = {}
FOOT = "Original diagram by Claude for the PCCM Encyclopedia · educational use"

# 1 Flow-volume loops -----------------------------------------------------------
s = SVG(900, 560, "Flow–volume loop patterns")
panels = [("Normal", "normal"), ("Obstruction (asthma/COPD)", "obst"), ("Restriction", "restr"),
          ("Fixed upper-airway obstruction", "fixed"), ("Variable extrathoracic", "vext"), ("Variable intrathoracic", "vint")]
for i, (name, kind) in enumerate(panels):
    cx, cy = 40 + (i % 3) * 290, 60 + (i // 3) * 240
    s.rect(cx, cy, 260, 215, "white", ICE, 8, 1.2)
    s.text(cx + 130, cy + 22, name, 13, NAVY, "middle", 700)
    x0, y0, W, H = cx + 30, cy + 120, 200, 70   # baseline y0; expiration above, inspiration below
    s.path(f"M{x0} {y0} H{x0 + W}", GREY, 1)
    s.text(cx + 14, cy + 60, "exp", 10.5, GREY); s.text(cx + 14, cy + 185, "insp", 10.5, GREY)
    s.text(x0 + W, y0 + 14, "volume →", 10, GREY, "end")
    L = W if kind != "restr" else W * 0.55
    xs = x0 + (W - L) * 0.0
    if kind == "normal" or kind == "restr":
        peak = H if kind == "normal" else H * 0.8
        d = f"M{xs} {y0} L{xs + L * 0.12} {y0 - peak} L{xs + L} {y0}"
    elif kind == "obst":
        d = f"M{xs} {y0} L{xs + L * 0.08} {y0 - H * 0.75} Q{xs + L * 0.25} {y0 - H * 0.18} {xs + L} {y0}"
    elif kind == "fixed":
        d = f"M{xs} {y0} L{xs + L * 0.05} {y0 - H * 0.4} L{xs + L * 0.8} {y0 - H * 0.4} L{xs + L} {y0}"
    elif kind == "vext":
        d = f"M{xs} {y0} L{xs + L * 0.12} {y0 - H} L{xs + L} {y0}"
    else:  # vint
        d = f"M{xs} {y0} L{xs + L * 0.05} {y0 - H * 0.4} L{xs + L * 0.75} {y0 - H * 0.4} L{xs + L} {y0}"
    s.path(d, ROYAL)
    # inspiratory limb
    if kind in ("fixed", "vext"):
        di = f"M{xs + L} {y0} L{xs + L * 0.95} {y0 + H * 0.38} L{xs + L * 0.05} {y0 + H * 0.38} L{xs} {y0}"
    else:
        di = f"M{xs + L} {y0} C{xs + L * 0.85} {y0 + H * 1.05} {xs + L * 0.15} {y0 + H * 1.05} {xs} {y0}"
    s.path(di, SKY)
    note = {"normal": "Triangular expiration, rounded inspiration", "obst": "Scooped (concave) expiratory limb",
            "restr": "Normal shape, small volume", "fixed": "Both limbs flattened",
            "vext": "Inspiratory limb flattened", "vint": "Expiratory limb flattened"}[kind]
    s.text(cx + 130, cy + 205, note, 11.5, GREY, "middle", 400, True)
s.save("flow-volume-loops.svg", FOOT + " · shapes are schematic")
FIG["flow-volume-loops.svg"] = ("Flow-volume loop patterns", "Original schematic of six flow-volume loop shapes: expiratory limb above the line (dark blue), inspiratory below (light blue).")

# 2 Type 2 asthma cascade ---------------------------------------------------------
s = SVG(900, 520, "Type 2 asthma: from epithelium to biologic targets")
s.box(30, 60, 200, 70, "Triggers", ["allergens · viruses · pollutants"])
s.box(30, 170, 200, 80, "Airway epithelium", ["releases alarmins", "TSLP · IL-33 · IL-25"], fill=ICE)
s.box(330, 170, 200, 80, "Th2 cells + ILC2", ["make IL-4, IL-5, IL-13"], fill=ICE)
s.arrow(130, 130, 130, 168); s.arrow(232, 210, 328, 210)
for i, (head, body) in enumerate([("IL-4", ["B cells → IgE", "mast cells armed"]), ("IL-5", ["eosinophil growth", "and survival"]), ("IL-13", ["mucus, hyperresponsiveness", "FeNO (iNOS)"])]):
    x = 600
    y = 70 + i * 115
    s.box(x, y, 260, 80, head, body)
    s.arrow(532, 210, x - 2, y + 40)
    s.text(x + 130, y + 98, ['omalizumab · dupilumab', 'mepolizumab · reslizumab · benralizumab', 'dupilumab'][i], 11.5, ROYAL, 'middle', 600)
drugs = [(130, 290, "Tezepelumab: anti-TSLP", "works without a biomarker"),
         (730, 395, "Omalizumab (anti-IgE) · Dupilumab (anti-IL-4Rα)", "Mepolizumab, reslizumab (anti-IL-5) · benralizumab (anti-IL-5Rα)")]
s.rect(30, 280, 300, 60, "white", SKY); s.text(180, 305, "Tezepelumab: anti-TSLP", 13, ROYAL, "middle", 700); s.text(180, 324, "the one biologic with no biomarker threshold", 11.5, GREY, "middle")
s.rect(380, 420, 490, 70, "white", SKY)
s.lines(625, 445, ["IL-4 / IgE: omalizumab (anti-IgE) · dupilumab (blocks IL-4 and IL-13)", "IL-5: mepolizumab, reslizumab · IL-5Rα: benralizumab (ADCC)"], 12, ROYAL, "middle", 20, 600)
s.save("asthma-type2-cascade.svg", FOOT)
FIG["asthma-type2-cascade.svg"] = ("Type 2 asthma cascade and biologic targets", "Original diagram: epithelial alarmins drive Th2 cells and ILC2s; each cytokine step is a biologic target.")

# 3 PH hemodynamic definitions -----------------------------------------------------
s = SVG(900, 400, "Pulmonary hypertension: hemodynamic definitions (2022 ESC/ERS)")
s.box(330, 55, 240, 70, "PH", ["mean PAP > 20 mm Hg at rest"], fill=ICE)
cols = [("Pre-capillary PH", ["PAWP ≤ 15 mm Hg", "PVR > 2 Wood units", "Groups 1, 3, 4, 5"]),
        ("Isolated post-capillary", ["PAWP > 15 mm Hg", "PVR ≤ 2 Wood units", "Group 2 (left heart), 5"]),
        ("Combined pre- and post-capillary", ["PAWP > 15 mm Hg", "PVR > 2 Wood units", "Group 2, 5"])]
for i, (h, b) in enumerate(cols):
    x = 40 + i * 280
    s.box(x, 190, 260, 110, h, b)
    s.arrow(450, 127, x + 130, 188)
s.rect(40, 320, 820, 44, "white", SKY)
s.text(450, 347, "PVR = (mPAP − PAWP) ÷ cardiac output   ·   exercise PH: mPAP/CO slope > 3 mm Hg/L/min", 13, ROYAL, "middle", 600)
s.save("ph-hemodynamic-definitions.svg", FOOT + " · thresholds from the 2022 ESC/ERS PH guideline")
FIG["ph-hemodynamic-definitions.svg"] = ("PH hemodynamic definitions", "Original diagram of the 2022 ESC/ERS right-heart-catheter definitions of pulmonary hypertension.")

# 4 Pleural effusion approach -----------------------------------------------------
s = SVG(900, 520, "Pleural effusion: first steps after thoracentesis")
s.box(320, 50, 260, 60, "Pleural fluid + serum", ["protein, LDH (and glucose, pH, cells)"], fill=ICE)
s.box(250, 150, 400, 105, "Light's criteria: exudate if ANY", ["fluid/serum protein > 0.5", "fluid/serum LDH > 0.6", "fluid LDH > 2/3 of serum upper limit"])
s.arrow(450, 112, 450, 148)
s.box(40, 300, 330, 110, "Transudate", ["heart failure (most common)", "cirrhosis (hepatic hydrothorax)", "nephrotic syndrome · PD fluid"])
s.box(530, 300, 330, 110, "Exudate", ["parapneumonic / empyema", "malignancy · TB · PE", "rheumatoid · pancreatitis · chylothorax"])
s.arrow(350, 257, 205, 298); s.arrow(550, 257, 695, 298)
s.text(250, 272, "none met", 12, GREY, "end", 400, True); s.text(650, 272, "≥ 1 met", 12, GREY, "start", 400, True)
s.rect(40, 425, 820, 60, "white", SKY)
s.lines(450, 448, ["Diuresed heart failure can look like an exudate: serum − fluid albumin > 1.2 g/dL (or NT-proBNP > 1500) favors a transudate.",
                   "Parapneumonic: pH < 7.20, glucose < 60 mg/dL or frank pus → drain the pleural space."], 12, ROYAL, "middle", 20, 600)
s.save("pleural-effusion-approach.svg", FOOT)
FIG["pleural-effusion-approach.svg"] = ("Pleural effusion approach", "Original flowchart: Light's criteria, common transudates and exudates, and when to drain.")

# 5 PE risk stratification ----------------------------------------------------------
s = SVG(900, 470, "Acute PE: risk stratification and treatment (ESC 2019)")
rows = [("High risk", "Shock or persistent hypotension", "Systemic thrombolysis (or surgical / catheter therapy if contraindicated)", NAVY, "white"),
        ("Intermediate-high", "Normotensive, PESI III–V or sPESI ≥ 1, AND RV dysfunction AND raised troponin", "Anticoagulate, monitor closely; rescue reperfusion if they deteriorate", ROYAL, "white"),
        ("Intermediate-low", "PESI III–V or sPESI ≥ 1 with one or neither of RV dysfunction / troponin", "Anticoagulate in hospital", SKY, INK),
        ("Low risk", "PESI I–II or sPESI 0", "Consider early discharge / home treatment", ICE, INK)]
for i, (a, b, c, f, tc) in enumerate(rows):
    y = 60 + i * 95
    s.rect(30, y, 190, 80, f, f); s.text(125, y + 46, a, 15, tc, "middle", 700)
    s.rect(230, y, 300, 80, PALE, ICE); wb = WR(b, 46); s.lines(380, y + 44 - 8 * (len(wb) - 1), wb, 12, INK, "middle", 16)
    s.rect(540, y, 330, 80, "white", ICE); wc = WR(c, 48); s.lines(705, y + 44 - 8 * (len(wc) - 1), wc, 12, ROYAL, "middle", 16, 600)
s.save("pe-risk-stratification.svg", FOOT + " · categories from the 2019 ESC acute PE guideline")
FIG["pe-risk-stratification.svg"] = ("PE risk stratification", "Original chart of the ESC 2019 acute PE risk classes and the matching treatment.")

# 6 Shock hemodynamic profiles ----------------------------------------------------
s = SVG(900, 400, "Shock: hemodynamic profiles")
hdr = ["Type", "Cardiac output", "SVR", "Wedge (PCWP)", "RA pressure"]
data = [("Distributive (septic)", "↑ or normal", "↓", "↓ or normal", "↓ or normal"),
        ("Cardiogenic (LV)", "↓", "↑", "↑", "↑"),
        ("Hypovolemic", "↓", "↑", "↓", "↓"),
        ("Obstructive: massive PE", "↓", "↑", "↓ or normal", "↑"),
        ("Obstructive: tamponade", "↓", "↑", "↑ (equalized)", "↑ (equalized)")]
xs = [40, 290, 440, 560, 720]
s.rect(30, 50, 840, 40, NAVY, NAVY, 8)
for x, h in zip(xs, hdr):
    s.text(x, 76, h, 13.5, "white", "start", 700)
for i, row in enumerate(data):
    y = 95 + i * 55
    s.rect(30, y, 840, 50, PALE if i % 2 == 0 else "white", ICE, 6, 1)
    for j, (x, v) in enumerate(zip(xs, row)):
        col = ROYAL if v.startswith("↑") else (NAVY if v.startswith("↓") else INK)
        s.text(x, y + 31, v, 13.5 if j else 13, col if j else INK, "start", 700 if j else 600)
s.save("shock-hemodynamic-profiles.svg", FOOT)
FIG["shock-hemodynamic-profiles.svg"] = ("Shock hemodynamic profiles", "Original table of cardiac output, SVR, wedge and RA pressure in each type of shock.")

# 7 ARDS ------------------------------------------------------------------------------
s = SVG(900, 440, "ARDS: severity and lung-protective ventilation")
s.text(40, 72, "Berlin severity (PEEP ≥ 5 cm H₂O)", 14, NAVY, "start", 700)
for i, (lab, rng, f) in enumerate([("Mild", "P/F 201–300", ICE), ("Moderate", "P/F 101–200", SKY), ("Severe", "P/F ≤ 100", ROYAL)]):
    x = 40 + i * 140
    s.rect(x, 85, 130, 70, f, f); s.text(x + 65, 113, lab, 14, "white" if i == 2 else NAVY, "middle", 700); s.text(x + 65, 136, rng, 12, "white" if i == 2 else INK, "middle")
s.lines(40, 185, ["Onset within 1 week of the insult · bilateral opacities", "not explained by effusion, collapse or nodules ·", "not fully explained by heart failure or fluid overload.",
                  "2023 global definition also accepts SpO₂/FiO₂ ≤ 315 and", "patients on high-flow oxygen ≥ 30 L/min."], 12.5, INK, "start", 19)
s.text(500, 72, "Ventilator targets", 14, NAVY, "start", 700)
tg = [("Tidal volume", "6 mL/kg predicted body weight (4–8)"), ("Plateau pressure", "≤ 30 cm H₂O"), ("Driving pressure", "aim < 15 cm H₂O"),
      ("PEEP", "titrate to oxygenation and mechanics"), ("Prone position", "P/F < 150: ≥ 16 h per day"), ("Rescue", "neuromuscular blockade · ECMO in selected cases")]
for i, (a, b) in enumerate(tg):
    y = 85 + i * 52
    s.rect(500, y, 360, 44, PALE, ICE, 8, 1.2); s.text(515, y + 19, a, 12.5, ROYAL, "start", 700); s.text(515, y + 36, b, 12, INK)
s.save("ards-severity-and-ventilation.svg", FOOT + " · Berlin definition and standard lung-protective targets")
FIG["ards-severity-and-ventilation.svg"] = ("ARDS severity and ventilation targets", "Original chart: Berlin severity bands and lung-protective ventilation targets.")

# 8 Sleep apnea severity -----------------------------------------------------------
s = SVG(900, 330, "Sleep apnea: severity and pattern")
bands = [("Normal", "AHI < 5", PALE), ("Mild", "5–14", ICE), ("Moderate", "15–29", SKY), ("Severe", "≥ 30", ROYAL)]
for i, (a, b, f) in enumerate(bands):
    x = 40 + i * 205
    s.rect(x, 60, 195, 70, f, f); s.text(x + 97, 90, a, 15, "white" if i == 3 else NAVY, "middle", 700); s.text(x + 97, 113, b + " events/h", 12.5, "white" if i == 3 else INK, "middle")
s.box(40, 160, 400, 130, "Obstructive apnea", ["airflow stops, effort continues", "paradoxical chest/abdomen movement", "treat: CPAP, oral appliance, weight loss,", "hypoglossal nerve stimulation"])
s.box(460, 160, 400, 130, "Central apnea", ["airflow AND effort stop", "heart failure (Cheyne–Stokes), opioids, altitude", "treat the cause; CPAP or BPAP-ST;", "avoid ASV if LVEF ≤ 45% (SERVE-HF)"])
s.save("sleep-apnea-severity.svg", FOOT + " · AHI bands per AASM scoring conventions")
FIG["sleep-apnea-severity.svg"] = ("Sleep apnea severity and pattern", "Original chart: AHI severity bands and obstructive versus central apnea.")

# 9 COPD GOLD ABE -------------------------------------------------------------------
s = SVG(900, 400, "COPD: GOLD ABE assessment and first treatment")
s.rect(40, 60, 820, 70, ICE, ICE); s.text(450, 88, "Spirometry: post-bronchodilator FEV₁/FVC < 0.70 confirms COPD", 14, NAVY, "middle", 700)
s.text(450, 112, "GOLD 1–4 grade airflow limitation by FEV₁ % predicted (≥ 80, 50–79, 30–49, < 30)", 12.5, INK, "middle")
s.box(40, 160, 260, 120, "Group A", ["0–1 moderate exacerbations,", "no admissions; mMRC 0–1, CAT < 10", "→ a bronchodilator"])
s.box(320, 160, 260, 120, "Group B", ["0–1 moderate exacerbations,", "no admissions; mMRC ≥ 2, CAT ≥ 10", "→ LABA + LAMA"])
s.box(600, 160, 260, 120, "Group E", ["≥ 2 moderate exacerbations", "or ≥ 1 hospitalization", "→ LABA + LAMA (+ ICS if eos ≥ 300)"], fill=ICE)
s.rect(40, 300, 820, 56, "white", SKY)
s.lines(450, 322, ["Everyone: smoking cessation, vaccines, pulmonary rehab for symptomatic patients, inhaler technique.", "Oxygen improves survival when resting PaO₂ ≤ 55 mm Hg (or ≤ 59 with cor pulmonale or polycythemia)."], 12, ROYAL, "middle", 20, 600)
s.save("copd-gold-abe.svg", FOOT + " · GOLD report categories")
FIG["copd-gold-abe.svg"] = ("COPD GOLD ABE", "Original chart of the GOLD ABE groups and their starting therapy.")

# 10 Severe CAP -------------------------------------------------------------------------
s = SVG(900, 380, "Severe community-acquired pneumonia (ATS/IDSA)")
s.box(40, 60, 380, 120, "Major criteria (either one)", ["septic shock needing vasopressors", "respiratory failure needing", "mechanical ventilation"], fill=ICE)
s.box(480, 60, 380, 250, "Minor criteria (≥ 3)", ["respiratory rate ≥ 30/min", "PaO₂/FiO₂ ≤ 250", "multilobar infiltrates", "confusion / disorientation", "BUN ≥ 20 mg/dL", "WBC < 4,000/µL", "platelets < 100,000/µL", "temperature < 36 °C", "hypotension needing aggressive fluids"])
s.rect(40, 200, 380, 110, "white", SKY)
s.lines(230, 228, ["Severe CAP → ICU-level care", "β-lactam + macrolide (or + fluoroquinolone)", "add MRSA / Pseudomonas cover only for", "prior isolation or local risk factors"], 12.5, ROYAL, "middle", 20, 600)
s.save("severe-cap-criteria.svg", FOOT + " · 2007/2019 ATS/IDSA criteria")
FIG["severe-cap-criteria.svg"] = ("Severe CAP criteria", "Original chart of the ATS/IDSA major and minor criteria for severe community-acquired pneumonia.")

# 11 UIP vs NSIP -----------------------------------------------------------------------
s = SVG(900, 300, "Fibrotic ILD on CT: UIP versus NSIP")
for i, (h, b) in enumerate([("UIP pattern (typical of IPF)", ["subpleural, basal-predominant reticulation", "honeycombing ± traction bronchiectasis", "patchy: fibrosis next to normal lung", "little ground glass", "older smokers · antifibrotics"]),
                            ("NSIP pattern", ["symmetric lower-zone ground glass", "fine reticulation, traction bronchiectasis", "subpleural sparing is a clue", "homogeneous (same age)", "think CTD, drugs, HP · often steroid-responsive"])]):
    x = 40 + i * 430
    s.box(x, 60, 400, 140, h, b, fill=ICE if i == 0 else PALE, size=13)
s.rect(40, 220, 820, 46, "white", SKY)
s.text(450, 248, "Upper- or mid-zone fibrosis with mosaic attenuation / air trapping → think fibrotic hypersensitivity pneumonitis", 12.5, ROYAL, "middle", 600)
s.save("uip-vs-nsip.svg", FOOT + " · ATS/ERS/JRS/ALAT pattern descriptions")
FIG["uip-vs-nsip.svg"] = ("UIP versus NSIP", "Original comparison of the CT features of UIP and NSIP.")

# 12 Sarcoid Scadding --------------------------------------------------------------------
s = SVG(900, 300, "Sarcoidosis: Scadding chest X-ray stages")
st = [("0", "Normal film"), ("I", "Bilateral hilar adenopathy"), ("II", "Adenopathy + lung infiltrates"), ("III", "Infiltrates, no adenopathy"), ("IV", "Fibrosis (upper zones)")]
for i, (a, b) in enumerate(st):
    x = 30 + i * 172
    f = [PALE, ICE, SKY, ROYAL, NAVY][i]
    s.rect(x, 70, 160, 120, f, f); s.text(x + 80, 115, "Stage " + a, 18, "white" if i >= 3 else NAVY, "middle", 700)
    s.lines(x + 80, 145, WR(b, 20), 12, "white" if i >= 3 else INK, "middle", 16)
s.text(450, 230, "Spontaneous remission falls with each stage (most likely in stage I, rare in stage IV).", 13, ROYAL, "middle", 600)
s.text(450, 252, "Löfgren syndrome (adenopathy, erythema nodosum, arthritis, fever) usually resolves without treatment.", 12.5, INK, "middle")
s.save("sarcoid-scadding-stages.svg", FOOT)
FIG["sarcoid-scadding-stages.svg"] = ("Sarcoidosis Scadding stages", "Original chart of the Scadding radiographic stages of sarcoidosis.")

json.dump(FIG, open(os.path.join(OUT, "_captions.json"), "w"), indent=1)
print(sorted(os.listdir(OUT)))
