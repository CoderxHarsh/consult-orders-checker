"""Small catalog of common OPD tests and medicines, with the names doctors actually say.

Each entry has a billing code (what the hospital system bills under) and the
spoken aliases we look for in the transcript. Aliases are lower case.
In production this would come from the hospital's own item master.
"""

TESTS = {
    "LAB-CBC": ("Complete Blood Count", ["cbc", "complete blood count", "blood count"]),
    "LAB-HBA1C": ("HbA1c", ["hba1c", "hb a1c", "teen mahine wali sugar"]),
    "LAB-FBS": ("Fasting Blood Sugar", ["fasting sugar", "fasting blood sugar", "fbs"]),
    "LAB-LIPID": ("Lipid Profile", ["lipid profile", "cholesterol test", "lipid"]),
    "LAB-TSH": ("Thyroid (TSH)", ["tsh", "thyroid test", "thyroid profile"]),
    "LAB-LFT": ("Liver Function Test", ["lft", "liver function"]),
    "LAB-KFT": ("Kidney Function Test", ["kft", "kidney function", "creatinine"]),
    "LAB-URINE": ("Urine Routine", ["urine routine", "urine test", "peshab ki jaanch"]),
    "LAB-VITD": ("Vitamin D", ["vitamin d test", "vit d test", "vitamin d level"]),
    "LAB-DENGUE": ("Dengue NS1", ["dengue", "ns1"]),
    "RAD-CXR": ("Chest X-Ray", ["chest x-ray", "chest xray", "x-ray chest", "chest ka x-ray"]),
    "RAD-USG": ("Ultrasound Abdomen", ["ultrasound", "usg", "sonography"]),
    "CARD-ECG": ("ECG", ["ecg", "ekg"]),
}

MEDICINES = {
    "MED-PCM650": ("Paracetamol 650", ["dolo 650", "dolo", "paracetamol", "crocin", "calpol"]),
    "MED-AZI500": ("Azithromycin 500", ["azithromycin", "azithral", "azee"]),
    "MED-PAN40": ("Pantoprazole 40", ["pantoprazole", "pan 40", "pan-d", "pantop"]),
    "MED-MET500": ("Metformin 500", ["metformin", "glycomet"]),
    "MED-AML5": ("Amlodipine 5", ["amlodipine", "amlong"]),
    "MED-CTZ10": ("Cetirizine 10", ["cetirizine", "cetzine", "okacet"]),
    "MED-ORS": ("ORS", ["ors", "electral"]),
    "MED-D3": ("Vitamin D3 60K", ["d3 60", "vitamin d3", "uprise d3", "calcirol"]),
    "MED-MONT": ("Montelukast-Levocetirizine", ["montair", "montelukast", "montek lc"]),
}


def all_items():
    """Yield (kind, code, display_name, aliases) for every catalog entry."""
    for code, (name, aliases) in TESTS.items():
        yield "test", code, name, aliases
    for code, (name, aliases) in MEDICINES.items():
        yield "medicine", code, name, aliases
