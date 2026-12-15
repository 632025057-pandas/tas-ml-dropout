"""Logika prediksi untuk aplikasi Streamlit. Tidak bergantung pada Streamlit,
sehingga bisa diuji langsung."""
import json
import os
from functools import lru_cache

import joblib
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(HERE, "app_schema.json"), encoding="utf-8") as f:
    SCHEMA = json.load(f)

CLASSES = SCHEMA["classes"]
CAT = list(SCHEMA["categorical"].keys())
ENROLL = list(SCHEMA["numeric_enroll"].keys())
SEM = list(SCHEMA["semester"].keys())
MODEL_FILES = {"A": "model_A_early.joblib", "B": "model_B_late.joblib"}


@lru_cache(maxsize=2)
def load_model(key):
    return joblib.load(os.path.join(HERE, MODEL_FILES[key]))


def load_meta():
    path = os.path.join(HERE, "final_models_meta.json")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def default_row():
    """Nilai awal: kode kategori pertama dan median numerik dari data latih+validasi."""
    row = {c: vals[0] for c, vals in SCHEMA["categorical"].items()}
    for c, s in SCHEMA["numeric_enroll"].items():
        row[c] = s["median"]
    for c, s in SCHEMA["semester"].items():
        row[c] = s["median"]
    return row


def validate(row, key):
    """Mengembalikan (errors, warnings). Error memblokir prediksi."""
    errors, warns = [], []
    for c, vals in SCHEMA["categorical"].items():
        v = row.get(c)
        if v is None or pd.isna(v):
            errors.append(f"{c}: wajib diisi.")
        elif int(v) not in vals:
            errors.append(f"{c}: kode {int(v)} tidak ada di data latih.")
    for c, s in SCHEMA["numeric_enroll"].items():
        v = row.get(c)
        if v is None or pd.isna(v):
            errors.append(f"{c}: wajib diisi.")
        elif not (s["min"] <= v <= s["max"]):
            warns.append(f"{c}: {v:g} di luar rentang data latih ({s['min']:g}–{s['max']:g}).")
    if key == "B":
        for c, s in SCHEMA["semester"].items():
            v = row.get(c)
            if v is None or pd.isna(v):
                errors.append(f"{c}: wajib diisi untuk skenario B.")
            elif not (s["min"] <= v <= s["max"]):
                warns.append(f"{c}: {v:g} di luar rentang data latih ({s['min']:g}–{s['max']:g}).")
        for sem in ("1st", "2nd"):
            appr = row.get(f"Curricular units {sem} sem (approved)")
            enr = row.get(f"Curricular units {sem} sem (enrolled)")
            if appr is not None and enr is not None and not pd.isna(appr) and not pd.isna(enr) and appr > enr:
                errors.append(f"Semester {sem[0]}: unit lulus ({appr:g}) melebihi unit terdaftar ({enr:g}).")
    return errors, warns


def _clean(name):
    for p in ("cat__", "num__"):
        if name.startswith(p):
            name = name[len(p):]
    return name.replace("_", " = ", 1) if name.split("_")[0] in CAT else name


def predict(key, row):
    """Prediksi satu mahasiswa. Mengembalikan label, probabilitas, dan kontribusi fitur."""
    model = load_model(key)
    cols = CAT + ENROLL + (SEM if key == "B" else [])
    X = pd.DataFrame([{c: row[c] for c in cols}])
    proba = model.predict_proba(X)[0]
    pred = int(proba.argmax())

    pre = model.named_steps["pre"]
    clf = model.named_steps["clf"]
    Z = pre.transform(X)[0]
    names = pre.get_feature_names_out()
    contrib = Z * clf.coef_[pred]
    expl = pd.DataFrame({"fitur": [_clean(n) for n in names], "kontribusi": contrib})
    expl = expl.reindex(expl.kontribusi.abs().sort_values(ascending=False).index).head(8)

    return {
        "label": CLASSES[pred],
        "proba": {c: float(p) for c, p in zip(CLASSES, proba)},
        "explanation": expl.reset_index(drop=True),
    }
