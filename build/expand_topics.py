"""Add a 'Board review' section to each wiki/Medicine topic page.
Content: Murray & Nadel reading-guide summaries (Claude's own words) + facts from Jag's Anki decks (CHEST 2025 board review)
+ routed SEEK/high-yield cards. Re-runnable: replaces the block between the markers."""
import os, re, json, glob, html, sys
# Vault path: --vault <path>, else $PCCM_VAULT, else ~/mnt/Claude (the device shell mount)
V = (sys.argv[sys.argv.index("--vault") + 1] if "--vault" in sys.argv else os.environ.get("PCCM_VAULT") or os.path.expanduser("~/mnt/Claude"))
M = V + "/wiki/Medicine"
ANKI = V + "/sources/boards/pulm-anki"
RG = json.load(open(V + "/sources/boards/reading-guide-text.json"))
START, END = "<!-- board-review:start -->", "<!-- board-review:end -->"

def deck(n):
    f = glob.glob(f"{ANKI}/{n:02d} *.txt")
    return f[0] if f else None

def clean(s):
    s = s.replace("&nbsp;", " ")
    s = re.sub(r"<sub>(.*?)</sub>", r"\1", s); s = re.sub(r"<sup>(.*?)</sup>", r"^\1", s)
    s = re.sub(r"<br\s*/?>", " ", s)
    s = re.sub(r"<i>\s*Background:\s*</i>", "", s)
    s = re.sub(r"</?(b|i|u|span|div|em|strong)[^>]*>", "", s)
    s = html.unescape(s)
    s = re.sub(r"\[[A-Z][^\]]*\d{4}[^\]]*\]", "", s)      # slide citation like [Khurana Asthma 2025, p. 8]
    return re.sub(r"\s+", " ", s).strip()

def cards(n):
    f = deck(n); out = []
    if not f: return out
    for line in open(f, encoding="utf-8"):
        if line.startswith("#") or "|" not in line: continue
        front, extra = line.rstrip("\n").split("|", 1)
        front = re.sub(r"\{\{c\d+::(.*?)(::[^}]*)?\}\}", lambda m: "**" + m.group(1) + "**", front)
        front = clean(front)
        extra = clean(extra.split("|")[0])
        extra = re.split(r"Wrong options explained:|Distractors?:", extra)[0].strip()
        sents = re.split(r"(?<=[.!?])\s+", extra)
        ex = " ".join(sents[:2]).strip()
        if len(ex) > 260: ex = ex[:257].rsplit(" ", 1)[0] + "…"
        out.append((front, ex))
    return out

def fig_strip(s):
    s = re.sub(r"\s*\((?:see )?(?:M&N )?Fig(?:ure|s|ures)?\.?\s*[\d\-–, and]+[a-z]?\)", "", s)
    s = re.sub(r"\s*\(Figures?\s[^)]*\)", "", s)
    return s

ROUTES = {  # mixed SEEK / high-yield decks routed to pages by keyword
 "01-Obstructive/asthma.md": r"\basthma|methacholine|ABPA|EGPA",
 "01-Obstructive/copd.md": r"\bCOPD|emphysema|GOLD|alpha-1",
 "02-Critical-Care/ards-and-respiratory-failure.md": r"\bARDS|prone|ECMO|hypoxemic",
 "02-Critical-Care/mechanical-ventilation.md": r"ventilat|PEEP|plateau|NIV|BiPAP|weaning|extubat",
 "02-Critical-Care/shock-and-sepsis.md": r"sepsis|septic|shock|vasopress",
 "03-DPLD/interstitial-pneumonias.md": r"\bIPF\b|\bUIP\b|NSIP|interstitial|ILD|nintedanib|pirfenidone",
 "03-DPLD/diffuse-cystic-lung-disease.md": r"sarcoid|LAM\b|Langerhans|Birt|alveolar proteinosis|\bPAP\b",
 "04-Sleep-Neuromuscular/sleep-disorders.md": r"sleep|apnea|OSA|narcolep|hypoventilation|polysomno",
 "05-Infections/pneumonia.md": r"pneumonia|Legionella|aspiration|lung abscess",
 "05-Infections/tb-and-ntm.md": r"tubercul|\bTB\b|LTBI|NTM|mycobact|bronchiectasis",
 "05-Infections/viral-and-fungal-infections.md": r"Aspergill|Histoplasm|Blastomy|Coccidio|Cryptococ|Pneumocystis|PJP|influenza|COVID|Nocardia",
 "06-Neoplasia/lung-cancer.md": r"lung cancer|nodule|NSCLC|small cell|staging|EBUS|screening",
 "06-Neoplasia/mediastinal-and-rare-lung-tumors.md": r"mediastin|thymoma|carcinoid|hamartoma",
 "07-Vascular/venous-thromboembolism.md": r"embol|\bPE\b|DVT|thromb|anticoag",
 "07-Vascular/pulmonary-hypertension.md": r"pulmonary hypertension|\bPAH\b|\bPH\b|mPAP|PVR|CTEPH",
 "07-Vascular/diffuse-alveolar-hemorrhage.md": r"hemorrhage|vasculitis|ANCA|GPA\b|Goodpasture",
 "08-Pleural/pleural-effusion-and-thoracentesis.md": r"pleur|effusion|pneumothorax|empyema|chylo|mesothel",
 "10-Physiology-Symptoms/pulmonary-function-tests.md": r"DLCO|FEV|spirometr|CPET|flow-volume|lung volumes|A-a gradient",
 "12-Transplantation/lung-transplantation.md": r"transplant|CLAD|BOS\b",
 "13-Occupational/occupational-lung-disease.md": r"asbestos|silic|occupational|coal|beryll|pneumoconio",
}

PAGES = {  # page: (reading-guide topic numbers, primary decks, deck credit)
 "01-Obstructive/asthma.md": ([], [], ""),
 "01-Obstructive/copd.md": ([6], [27], "Khurana"),
 "01-Obstructive/cystic-fibrosis-exacerbations.md": ([4], [], ""),
 "01-Obstructive/eosinophilic-lung-disease.md": ([7], [5], "Levine"),
 "02-Critical-Care/ards-and-respiratory-failure.md": ([19], [9], "Narasimhan"),
 "02-Critical-Care/mechanical-ventilation.md": ([20], [10], "Narasimhan"),
 "02-Critical-Care/shock-and-sepsis.md": ([21], [22, 23], "Quill"),
 "03-DPLD/interstitial-pneumonias.md": ([9], [7], "Ryu"),
 "03-DPLD/diffuse-cystic-lung-disease.md": ([10], [], ""),
 "03-DPLD/thoracic-radiology.md": ([25], [30, 32, 35], "Shah"),
 "04-Sleep-Neuromuscular/sleep-disorders.md": ([18], [16, 17], "Collop"),
 "05-Infections/pneumonia.md": ([1], [1], "Restrepo"),
 "05-Infections/viral-and-fungal-infections.md": ([2], [3], "Restrepo"),
 "05-Infections/tb-and-ntm.md": ([3], [34, 33], "Addrizzo-Harris"),
 "06-Neoplasia/bronchoscopy-and-large-airways.md": ([23], [24], "Wahidi"),
 "06-Neoplasia/lung-cancer.md": ([17], [29, 31], "Silvestri"),
 "06-Neoplasia/mediastinal-and-rare-lung-tumors.md": ([16], [2], "Ryu"),
 "07-Vascular/diffuse-alveolar-hemorrhage.md": ([8], [6], "Cartin-Ceba"),
 "07-Vascular/pulmonary-hypertension.md": ([14], [18], "Levine"),
 "07-Vascular/venous-thromboembolism.md": ([13], [14], "Roto"),
 "08-Pleural/pleural-effusion-and-thoracentesis.md": ([15], [15, 19], "Faiz"),
 "08-Pleural/thoracic-ultrasound.md": ([], [11], "Srikanth"),
 "10-Physiology-Symptoms/pregnancy-and-womens-health.md": ([12], [8], "Levine"),
 "10-Physiology-Symptoms/pulmonary-function-tests.md": ([24], [28], "Marciniuk"),
 "12-Transplantation/lung-transplantation.md": ([22], [20], "Levine"),
 "13-Occupational/occupational-lung-disease.md": ([11], [21], "Cowl"),
 "02-Critical-Care/cirrhosis-in-the-icu.md": ([], [], ""),
 "02-Critical-Care/cardiac-icu.md": ([], [], ""),
}
FIGS = json.load(open(V + "/wiki/figures/_topic-figures.json")) if os.path.exists(V + "/wiki/figures/_topic-figures.json") else {}

def mixed():
    out = []
    for n in (12, 13, 25, 26, 36):
        out += cards(n)
    return out

def block(page, rgs, decks, who):
    if not rgs and not decks and not ROUTES.get(page):
        L = [START, "## Figures", ""]
        for svg, alt, cap in FIGS.get(page, []):
            L += [f"![{alt}](../../figures/{svg})", f"*{cap}*", ""]
        return "\n".join(L + [END])
    L = [START, "## Board review", "",
         "> Expanded study notes from the CHEST 2025 pulmonary board-review lectures (through your Anki decks), the SEEK and high-yield review sessions, and the Murray & Nadel reading guide. Written in our own words. Guidelines change: check the current version before clinical use.", ""]
    fig = FIGS.get(page, [])
    for t in rgs:
        r = RG.get(str(t), {})
        for key, head in (("bg", "Background"), ("path", "Pathology"), ("phys", "Physiology")):
            if r.get(key):
                L += [f"### {head}"] + [fig_strip(p) + " [RG]" for p in r[key]] + [""]
                if key == "path" or (key == "bg" and not r.get("path")):
                    pass
    for svg, alt, cap in fig:
        L += [f"![{alt}](../../figures/{svg})", f"*{cap}*", ""]
    facts, cases = [], []
    for d in decks:
        for fr, ex in cards(d):
            (cases if re.match(r"^(An?|The) (\d+|[a-z]+-year-old|middle-aged|young|elderly|patient|woman|man)", fr) or re.match(r"^A \d+", fr) else facts).append((fr, ex))
    if facts:
        L += [f"### High-yield facts ({len(facts)})", f"*From the CHEST 2025 board review ({who}). [AN]*", ""]
        L += [f"- {fr}" + (f" <br><small>{ex}</small>" if ex else "") for fr, ex in facts] + [""]
    if cases:
        L += [f"### Classic board cases ({len(cases)})", ""]
        L += [f"- {fr}" + (f" <br><small>{ex}</small>" if ex else "") for fr, ex in cases] + [""]
    for t in rgs:
        r = RG.get(str(t), {})
        if r.get("pearls"):
            L += ["### Board pearls and updates since the textbook"] + [f"- {fig_strip(p)} [RG]" for p in r["pearls"]] + [""]
    rx = ROUTES.get(page)
    if rx:
        mx = [(fr, ex) for fr, ex in mixed() if re.search(rx, fr + " " + ex, re.I)]
        own = {fr for d in decks for fr, _ in cards(d)}
        mx = [m for m in mx if m[0] not in own][:15]
        if mx:
            L += ["### From the SEEK and high-yield review sessions", "*SEEK question sets and the high-yield days of the CHEST 2025 course. [AN]*", ""]
            L += [f"- {fr}" + (f" <br><small>{ex}</small>" if ex else "") for fr, ex in mx] + [""]
    L.append(END)
    return "\n".join(L)

def apply(page, rgs, decks, who):
    p = f"{M}/{page}"
    t = open(p, encoding="utf-8").read()
    t = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n*", "", t, flags=re.S)
    # remove previously appended source lines from an earlier run BEFORE numbering (otherwise numbers grow by 2 each run)
    t = re.sub(r"\n\d+\. Murray & Nadel reading guide \(Claude's summaries.*?\n\d+\. Anki deck text exports:[^\n]*", "", t, flags=re.S)
    # source numbers for the new block
    srcs = re.findall(r"^(\d+)\. ", t.split("## Sources")[-1], re.M) if "## Sources" in t else []
    n = max(map(int, srcs)) if srcs else 0
    rg_n, an_n = n + 1, n + 2
    b = block(page, rgs, decks, who).replace("[RG]", f"[{rg_n}]").replace("[AN]", f"[{an_n}]")
    deckfiles = [os.path.basename(deck(d)) for d in decks if deck(d)] + (["mixed SEEK / high-yield decks 12, 13, 25, 26, 36"] if ROUTES.get(page) else [])
    newsrc = f"{rg_n}. Murray & Nadel reading guide (Claude's summaries of the textbook chapters), see library\n{an_n}. Anki deck text exports: " + "; ".join(f"[{d}](<../../../sources/boards/pulm-anki/{d}>)" if d.endswith('.txt') else d for d in deckfiles)
    if "## Related" in t:
        t = t.replace("## Related", b + "\n\n## Related", 1)
    else:
        t = t.rstrip() + "\n\n" + b + "\n"
    if "## Sources" in t:
        t = t.rstrip() + "\n" + newsrc + "\n"
    else:
        t = t.rstrip() + "\n\n## Sources\n" + newsrc + "\n"
    open(p, "w", encoding="utf-8").write(t)
    return len(t.split())

if __name__ == "__main__":
    for page, (rgs, decks, who) in PAGES.items():
        if not os.path.exists(f"{M}/{page}"): print("MISSING", page); continue
        print(apply(page, rgs, decks, who), page)
