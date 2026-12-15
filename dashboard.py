import json
import os

import altair as alt
import pandas as pd
import streamlit as st

from predict_utils import CAT, ENROLL, SCHEMA, SEM, default_row, predict, validate

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "dashboard_data.json"), encoding="utf-8") as f:
    D = json.load(f)

EV = None
try:
    with open(os.path.join(HERE, "dashboard_eval.json"), encoding="utf-8") as f:
        EV = json.load(f)
except (OSError, json.JSONDecodeError):
    EV = None

EX = None
try:
    with open(os.path.join(HERE, "dashboard_extra.json"), encoding="utf-8") as f:
        EX = json.load(f)
except (OSError, json.JSONDecodeError):
    EX = None

DS = {"rows": [], "note": ""}
try:
    with open(os.path.join(HERE, "descriptive_stats.json"), encoding="utf-8") as f:
        DS = json.load(f)
except (OSError, json.JSONDecodeError):
    pass

CLASSES = ["Dropout", "Enrolled", "Graduate"]
PALETTE = ["#2F6F78", "#E0A526", "#8E5EA2"]


def curve_chart(key, xlabel, ylabel):
    data = pd.concat(
        [pd.DataFrame({"x": EV["roc_grid"], "y": EV[key][c], "kelas": c}) for c in EV["classes"]]
    )
    base = alt.Chart(data).mark_line(strokeWidth=2.5).encode(
        x=alt.X("x:Q", title=xlabel, scale=alt.Scale(domain=[0, 1])),
        y=alt.Y("y:Q", title=ylabel, scale=alt.Scale(domain=[0, 1])),
        color=alt.Color("kelas:N", title="Kelas", scale=alt.Scale(domain=EV["classes"], range=PALETTE)),
    )
    if key == "roc":
        diag = alt.Chart(pd.DataFrame({"x": [0, 1], "y": [0, 1]})).mark_line(
            strokeDash=[4, 4], color="#9AA5AE").encode(x="x:Q", y="y:Q")
        base = base + diag
    return base.properties(height=300)

SECTIONS = [
    "1. Formulasi masalah",
    "2. Eksplorasi data",
    "3. Teori dan implementasi",
    "4. Perbandingan algoritma",
    "5. PCA dan K-Means",
    "6. Evaluasi dan tuning",
    "7. Prediksi interaktif",
    "8. Pertanggungjawaban ilmiah",
]

LOGO = os.path.join(HERE, "assets", "Logo_UKSW.png")

HAS_LOGO = os.path.exists(LOGO)

st.set_page_config(page_title="Prediksi Dropout Mahasiswa · MR446",
                   page_icon=LOGO if HAS_LOGO else "🎓", layout="wide")

if EV is None or EX is None:
    st.error(
        "File dashboard_eval.json atau dashboard_extra.json tidak ditemukan atau kosong. Letakkan kedua file "
        "ini di folder yang sama dengan dashboard.py, lalu jalankan ulang aplikasi."
    )
    st.stop()

st.markdown(
    """
<style>
.block-container {padding-top: 1.4rem; padding-bottom: 2.5rem; max-width: 1180px;}
/* paksa tampilan terang, walau browser menyimpan pilihan tema gelap */
.stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"], [data-testid="stBottom"],
[data-testid="stMain"] {background-color: #F4F7F9 !important;}
.stApp [data-testid="stMarkdownContainer"] p, .stApp [data-testid="stMarkdownContainer"] li,
.stApp [data-testid="stMarkdownContainer"] h1, .stApp [data-testid="stMarkdownContainer"] h2,
.stApp [data-testid="stMarkdownContainer"] h3, .stApp label, .stApp [data-testid="stWidgetLabel"] p {color: #1F3A4D;}
.stApp [data-testid="stHeading"] * , .stApp h1, .stApp h2, .stApp h3 {color: #1F3A4D !important;}
.header-card h1 {color: #1F3A4D !important;}
.kicker {color: #2F6F78 !important;}
.kpi .v {color: #1F3A4D !important;}
div[data-testid="stRadio"] > div[role="radiogroup"] > label:has(input:checked) p {color: #FFFFFF !important;}
div[data-testid="stVerticalBlockBorderWrapper"] {background-color: #FFFFFF !important;}
[data-testid="stAlertContainer"], [data-testid="stAlert"], [data-testid^="stAlertContent"] {background-color: #EAF3F6 !important;}
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]), [data-testid="stAlertContentWarning"] {background-color: #FFF6DD !important;}
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]), [data-testid="stAlertContentError"] {background-color: #FDECEC !important;}
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]), [data-testid="stAlertContentSuccess"] {background-color: #E8F6EE !important;}
[data-testid="stAlertContainer"] *, [data-testid="stAlert"] *, [data-testid^="stAlertContent"] * {color: #1F3A4D !important;}
[data-testid="stAlertContainer"] svg, [data-testid="stAlert"] svg {fill: #2F6F78 !important;}
.katex, .katex * {color: #1F3A4D !important;}
.dl-note {color: #5B6B78; font-size: 13px; margin: 4px 0 10px 0;}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {color: #5B6B78 !important;}
[data-testid="stDownloadButton"] button {background-color: #FFFFFF !important; border: 1px solid #C9D6DF !important;}
[data-testid="stDownloadButton"] button * {color: #1F3A4D !important;}
[data-testid="stDownloadButton"] button:hover {border-color: #2F6F78 !important;}
[data-testid="stDownloadButton"] button:hover * {color: #2F6F78 !important;}
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="base-input"] {background-color: #FFFFFF !important;}
[data-baseweb="input"] *, [data-baseweb="select"] *, [data-baseweb="popover"] *, input {color: #1F3A4D !important;}
[data-testid="stMetricValue"], [data-testid="stMetricLabel"] {color: #1F3A4D !important;}
[data-testid="stExpander"] summary, [data-testid="stExpander"] p {color: #1F3A4D !important;}
.header-card {background: #FFFFFF; border: 1px solid #E1E8EE; border-top: 5px solid #2F6F78;
  border-radius: 16px; padding: 22px 26px; box-shadow: 0 2px 10px rgba(31,58,77,.06);}
.kicker {color: #2F6F78; letter-spacing: .08em; text-transform: uppercase; font-size: 12px; font-weight: 700; margin: 0;}
.header-card h1 {color: #1F3A4D; font-size: 30px; line-height: 1.2; margin: 6px 0 6px 0; font-weight: 700;}
.header-card .sub {color: #5B6B78; font-size: 14px; margin: 0;}
.identity {margin-top: 14px; padding-top: 12px; border-top: 1px dashed #D5E0E7; color: #1F3A4D; font-size: 15px;}
.identity .nm {font-weight: 700;}
.identity .tgs {color: #5B6B78; font-size: 14px; margin-top: 3px;}
.kpi {background: #FFFFFF; border: 1px solid #E1E8EE; border-left: 4px solid #2F6F78; border-radius: 12px;
  padding: 14px 18px; box-shadow: 0 1px 6px rgba(31,58,77,.05); height: 100%;}
.kpi .v {font-size: 24px; font-weight: 700; color: #1F3A4D; line-height: 1.1;}
.kpi .l {font-size: 13px; color: #5B6B78; margin-top: 4px;}
.disclaimer {background: #FFF6DD; border-left: 4px solid #E0A526; padding: 10px 14px;
  border-radius: 8px; color: #5a4300; font-size: 14px; margin: 14px 0 6px 0;}
div[data-testid="stRadio"] > div[role="radiogroup"] {gap: 8px; flex-wrap: wrap;}
div[data-testid="stRadio"] > div[role="radiogroup"] > label {background: #FFFFFF; border: 1px solid #C9D6DF;
  border-radius: 999px; padding: 6px 14px;}
div[data-testid="stRadio"] > div[role="radiogroup"] > label:has(input:checked) {background: #2F6F78; border-color: #2F6F78;}
div[data-testid="stRadio"] > div[role="radiogroup"] > label:has(input:checked) p {color: #FFFFFF;}
div[data-testid="stVerticalBlockBorderWrapper"] {background: #FFFFFF; border-radius: 16px;
  box-shadow: 0 2px 10px rgba(31,58,77,.05);}
</style>
""",
    unsafe_allow_html=True,
)

best_test = D["test_results"]["B_late"]["test_macroF1"]
base_test = D["test_results"]["A_early"]["test_macroF1"]
logo_col, hero_col = st.columns([1, 4.6], vertical_alignment="center")
with logo_col:
    if HAS_LOGO:
        st.image(LOGO, width=160)
with hero_col:
    st.markdown(
        """
<div class="header-card">
  <p class="kicker">FSM UKSW · S2 Sains Data · MR446 Machine Learning</p>
  <h1>Prediksi Dropout Mahasiswa: Dashboard Penelitian</h1>
  <p class="sub">Dari data, teori, eksperimen hingga aplikasi · Dataset UCI Predict Students' Dropout and Academic Success (CC BY 4.0)</p>
  <div class="identity">
    <div class="nm">Hana Meisaria Retno Permataliyanti - 632025057</div>
    <div class="tgs">Tugas Akhir Semester Ganjil 2026/2027 - Machine Learning</div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

k1, k2, k3, k4 = st.columns(4)
for col, value, label in (
    (k1, f"{D['n_rows']:,}", "Mahasiswa"),
    (k2, f"{D['n_features']}", "Fitur awal"),
    (k3, "8 + baseline", "Algoritma dibandingkan"),
    (k4, f"{base_test:.3f} → {best_test:.3f}", "Macro-F1 test: skenario A → B"),
):
    col.markdown(f'<div class="kpi"><div class="v">{value}</div><div class="l">{label}</div></div>',
                 unsafe_allow_html=True)

st.markdown(
    '<div class="disclaimer">Media pembelajaran, bukan alat keputusan akademik. '
    'Hasil model tidak boleh dipakai untuk menentukan nasib mahasiswa.</div>',
    unsafe_allow_html=True,
)
section = st.radio("Bagian", SECTIONS, horizontal=True, label_visibility="collapsed")


# 1. Formulasi masalah
def s1():
    st.header("1. Formulasi masalah")
    st.markdown(
        "Putus studi di perguruan tinggi menghambat lulusan dan merugikan institusi. "
        "Penelitian ini menguji seberapa dini dropout bisa diprediksi dari data yang tersedia."
    )
    st.subheader("Pertanyaan penelitian")
    st.table(pd.DataFrame(
        {
            "No": ["RQ1", "RQ2", "RQ3", "RQ4"],
            "Pertanyaan": [
                "Seberapa baik model yang hanya memakai data saat pendaftaran mengenali mahasiswa Dropout?",
                "Algoritma mana yang terbaik dari 8 kandidat, dengan validasi silang 5-fold?",
                "Seberapa besar peningkatan performa ketika nilai semester 1 dan 2 ditambahkan?",
                "Fitur apa yang paling berpengaruh, dan apakah ada bias pada subgrup?",
            ],
        }
    ))
    st.subheader("Pipeline penelitian")
    st.code(
        "Dataset (4.424 × 36)\n"
        " ├─ Skenario A: data saat pendaftaran (utama)\n"
        " └─ Skenario B: + nilai semester 1 dan 2 (lanjutan)\n"
        " ├─ Split stratified 60% train | 20% validasi | 20% test\n"
        " ├─ Preprocessing di dalam pipeline (fit hanya pada train)\n"
        " ├─ Pemilihan model: CV 5-fold pada train\n"
        " ├─ Validasi: dibaca beberapa kali selama pengembangan\n"
        " └─ Test: dibaca sekali di akhir",
        language="text",
    )


# 2. Eksplorasi data
def s2():
    st.header("2. Eksplorasi data")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Mahasiswa", f"{D['n_rows']:,}")
    c2.metric("Fitur", D["n_features"])
    c3.metric("Kelas target", 3)
    c4.metric("Missing value", 0)

    st.subheader("Distribusi target")
    counts = pd.DataFrame({"jumlah": [D["counts"][c] for c in CLASSES]}, index=CLASSES)
    st.bar_chart(counts)
    st.caption(
        "Dropout "
        + f"{D['pct']['Dropout']:.1f}%, Enrolled {D['pct']['Enrolled']:.1f}%, Graduate {D['pct']['Graduate']:.1f}%. "
        "Target tidak seimbang, sehingga metrik utama adalah macro-F1 dan recall Dropout."
    )

    st.subheader("Mahasiswa tanpa unit lulus di semester 2")
    zero = pd.DataFrame({"persen": [D["zero_units_2nd_sem_pct"][c] for c in CLASSES]}, index=CLASSES)
    st.bar_chart(zero)

    st.subheader("Contoh 5 baris data (anonim, sebagian kolom)")
    st.dataframe(pd.DataFrame(D["sample_rows"]), hide_index=True)

    st.subheader("Statistik deskriptif semua fitur")
    if DS["rows"]:
        desc = pd.DataFrame(DS["rows"])
        st.dataframe(desc, hide_index=True)
        st.download_button("Unduh statistik deskriptif (CSV)", desc.to_csv(index=False).encode("utf-8"),
                           "descriptive_stats.csv", "text/csv", key="dl_s2")
        st.caption(
            f"Dihitung pada seluruh data (n = {DS['n_total']:,}). {DS['note']} "
            "Kolom rata-rata per kelas hanya deskriptif, bukan uji hipotesis."
        )
    else:
        st.info("File descriptive_stats.json belum ada di folder dashboard.")

    st.subheader("Eksplorasi per fitur")
    fname = st.selectbox("Pilih fitur", list(EX["features"].keys()), key="feat_explore")
    fe = EX["features"][fname]
    st.dataframe(pd.DataFrame(fe["stats"]).T.reset_index().rename(columns={"index": "kelas"}), hide_index=True)
    hist_rows = []
    for k in CLASSES:
        n = max(fe["stats"][k]["n"], 1)
        for i, cnt in enumerate(fe["counts"][k]):
            mid = (fe["edges"][i] + fe["edges"][i + 1]) / 2
            hist_rows.append({"nilai": mid, "persen": 100 * cnt / n, "kelas": k})
    hist = alt.Chart(pd.DataFrame(hist_rows)).mark_bar(opacity=0.55).encode(
        x=alt.X("nilai:Q", title=fname),
        y=alt.Y("persen:Q", title="% dalam kelas"),
        color=alt.Color("kelas:N", title="Kelas", scale=alt.Scale(domain=CLASSES, range=PALETTE)),
    ).properties(height=300)
    st.altair_chart(hist)
    st.caption("Histogram dinormalisasi per kelas, sehingga kelas dengan jumlah mahasiswa berbeda tetap bisa dibandingkan.")


# 3. Teori dan implementasi
def s3():
    st.header("3. Teori dan implementasi")
    st.markdown("Model utama adalah **regresi logistik multinomial** dengan penalti L2.")
    st.latex(r"P(y=k \mid x) = \frac{\exp(x^\top w_k + b_k)}{\sum_j \exp(x^\top w_j + b_j)}")
    st.latex(
        r"\mathcal{L}(W,b) = -\frac{1}{n}\sum_{i}\sum_{k} y_{ik}\log P_{ik} + \frac{\lambda}{2}\lVert W\rVert_2^2"
    )
    st.latex(r"\nabla W = \frac{1}{n}X^\top(P - Y) + \lambda W, \qquad \nabla b = \operatorname{mean}(P - Y)")
    st.subheader("Implementasi NumPy")
    st.code(
        "def softmax(Z):\n"
        "    Z = Z - Z.max(axis=1, keepdims=True)\n"
        "    E = np.exp(Z)\n"
        "    return E / E.sum(axis=1, keepdims=True)\n\n"
        "def loss_grad(W, b, X, Y1h, lam):\n"
        "    P = softmax(X @ W + b)\n"
        "    n = X.shape[0]\n"
        "    L = -np.sum(Y1h * np.log(P + 1e-15)) / n + 0.5 * lam * np.sum(W * W)\n"
        "    G = X.T @ (P - Y1h) / n + lam * W\n"
        "    gb = (P - Y1h).mean(axis=0)\n"
        "    return L, G, gb",
        language="python",
    )
    st.info(
        "Verifikasi gradien: selisih maksimum antara gradien analitik dan numerik "
        "adalah 3,2 × 10⁻¹⁰, sehingga implementasi gradien sudah benar. "
        "Gradient descent belum sepenuhnya konvergen, sehingga untuk model final dipakai sklearn "
        "dengan solver yang sama."
    )


# 4. Perbandingan algoritma
def s4():
    st.header("4. Perbandingan algoritma")
    st.caption("Macro-F1 pada 5-fold CV di data train. Validasi dibaca sekali per model.")
    df = pd.DataFrame(D["model_comparison"])
    st.dataframe(df, hide_index=True)
    st.download_button("Unduh tabel perbandingan (CSV)", df.to_csv(index=False).encode("utf-8"),
                       "model_comparison_train_cv.csv", "text/csv", key="dl_s4")
    st.subheader("Grafik perbandingan")
    METRICS = {
        "Macro-F1 CV": ("cv", "cv_macroF1"),
        "Akurasi CV": ("cv", "cv_accuracy"),
        "Recall Dropout CV": ("cv", "cv_recall_dropout"),
        "F1 Dropout CV": ("cv", "cv_f1_dropout"),
        "Macro-F1 validasi": ("val", "val_macroF1"),
        "Recall Dropout validasi": ("val", "val_recall_dropout"),
        "AUC Dropout validasi": ("val", "val_auc_dropout"),
    }
    mname = st.selectbox("Metrik grafik", list(METRICS), key="metric_s4")
    src, col = METRICS[mname]
    ch = (pd.DataFrame(EX[src])[["model", col]]
          .rename(columns={col: "nilai"})
          .sort_values("nilai", ascending=False))
    bars = alt.Chart(ch).mark_bar(color="#2F6F78", cornerRadiusEnd=3).encode(
        y=alt.Y("model:N", sort=None, title=None),
        x=alt.X("nilai:Q", title=mname, scale=alt.Scale(domain=[0, 1])),
        tooltip=["model", "nilai"],
    ).properties(height=34 * len(ch))
    st.altair_chart(bars)
    st.caption("Metrik CV dihitung pada data train (5-fold). Metrik validasi dihitung dengan model yang dilatih pada data train.")
    st.markdown(
        "Tiga model teratas (regresi logistik, XGBoost, Gradient Boosting) berbeda kurang dari satu SD. "
        "Regresi logistik dipilih sebagai model utama karena paling sederhana dan mudah dijelaskan. "
        "Naive Bayes gagal karena asumsi Gaussian tidak cocok untuk fitur one-hot."
    )


# 5. PCA dan K-Means
def s5():
    st.header("5. PCA dan K-Means")
    st.subheader("Varians yang dijelaskan per komponen PCA (%)")
    pca = pd.DataFrame({"varians (%)": D["pca_variance_pct"]},
                       index=[f"PC{i + 1}" for i in range(len(D["pca_variance_pct"]))])
    st.bar_chart(pca)
    st.caption("Dibutuhkan 11 komponen untuk mencapai 80% varians. Tidak ada dimensi tunggal yang dominan.")

    st.subheader("Silhouette untuk K = 2 sampai 8")
    sil = pd.DataFrame(D["silhouette"]).set_index("K")
    st.line_chart(sil)
    st.caption(
        f"Silhouette tertinggi pada K = {D['best_k']} ({max(r['silhouette'] for r in D['silhouette']):.2f}). "
        "Nilai di bawah 0,25 menunjukkan struktur klaster yang lemah."
    )

    st.subheader("Komposisi klaster (diagnostik, data train)")
    st.dataframe(pd.DataFrame(D["clusters"]), hide_index=True)
    st.caption("Klaster tidak dipakai untuk memilih K. Label klaster tidak meningkatkan performa (lihat bagian 6).")


# 6. Evaluasi dan tuning
def s6():
    st.header("6. Evaluasi dan tuning")
    st.subheader("Kurva belajar model A (CV pada data train)")
    lc = pd.DataFrame(D["learning_curve"]).set_index("train_rows")
    st.line_chart(lc[["cv_train_macroF1", "cv_val_macroF1"]])
    st.caption("Validasi mendatar sekitar 0,535 sejak 1.700 baris. Batas performa ada pada informasi fitur.")

    st.subheader("Eksperimen pengembangan")
    st.dataframe(pd.DataFrame(D["experiments"]), hide_index=True)
    st.markdown(
        "- **B (class weight)** menaikkan CV, tetapi tidak bertahan di validasi.\n"
        "- **C (threshold Dropout)** menurunkan recall Dropout, sehingga tidak dipakai.\n"
        "- **D (label klaster)** tidak memberi manfaat."
    )

    st.subheader("Matriks konfusi model A (validasi)")
    cm = pd.DataFrame(D["confusion_A_val"], index=[f"Aktual {c}" for c in CLASSES],
                      columns=[f"Prediksi {c}" for c in CLASSES])
    st.dataframe(cm)
    st.download_button("Unduh matriks konfusi (CSV)", cm.to_csv().encode("utf-8"),
                       "confusion_A_val.csv", "text/csv", key="dl_s6")
    rec = D["experiments"][0]["val_recall_dropout"]
    st.caption(f"Recall Dropout pada validasi: {rec:.3f}. Sekitar 44% mahasiswa Dropout tidak terdeteksi.")

    st.subheader("Kurva ROC dan Precision-Recall (validasi)")
    st.caption("One-vs-rest per kelas. Model dilatih ulang pada data train saja. Test tidak dipakai.")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**ROC**")
        st.altair_chart(curve_chart("roc", "False positive rate", "True positive rate"))
    with c2:
        st.markdown("**Precision-Recall**")
        st.altair_chart(curve_chart("pr", "Recall", "Precision"))
    stats = pd.DataFrame(EV["stats"]).T.reset_index().rename(columns={"index": "kelas"})
    st.dataframe(stats, hide_index=True)
    st.caption(
        f"Prevalensi kelas menjadi garis dasar PR. Macro-F1 validasi: {EV['val_macroF1_sanity']:.4f}, "
        "sesuai tabel eksperimen."
    )


    st.subheader("Evaluasi per model (validasi)")
    st.caption("Setiap model dilatih pada data train dengan hiperparameter dari tabel perbandingan, lalu dibaca pada validasi. Test tidak dipakai.")
    mdl = st.selectbox("Pilih model", list(EX["per_model"].keys()), key="model_s6")
    pm = EX["per_model"][mdl]
    st.markdown(
        f"Akurasi {pm['val_accuracy'] * 100:.2f}% · Recall Dropout {pm['val_recall_dropout'] * 100:.2f}% · "
        f"F1 Dropout {pm['val_f1_dropout'] * 100:.2f}% · Macro-F1 {pm['val_macroF1']:.4f} · "
        f"AUC Dropout {pm['val_auc_dropout']:.4f}"
    )
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Matriks konfusi**")
        st.dataframe(pd.DataFrame(pm["cm"], index=[f"Aktual {c}" for c in CLASSES],
                                  columns=[f"Prediksi {c}" for c in CLASSES]))
    with c2:
        st.markdown("**ROC: Dropout vs sisanya**")
        roc_df = pd.DataFrame({"fpr": EX["roc_grid"], "tpr": pm["roc"]})
        roc_line = alt.Chart(roc_df).mark_line(strokeWidth=2.5, color="#2F6F78").encode(
            x=alt.X("fpr:Q", title="False positive rate", scale=alt.Scale(domain=[0, 1])),
            y=alt.Y("tpr:Q", title="True positive rate", scale=alt.Scale(domain=[0, 1])),
        )
        roc_diag = alt.Chart(pd.DataFrame({"x": [0, 1], "y": [0, 1]})).mark_line(
            strokeDash=[4, 4], color="#9AA5AE").encode(x="x:Q", y="y:Q")
        st.altair_chart((roc_line + roc_diag).properties(height=300))
    st.caption("Model Gradient Boosting, Random Forest, dan lainnya memakai random_state=42. Nilai n_estimators Random Forest mengikuti default sklearn, karena tidak tercatat di tabel perbandingan.")


# 7. Prediksi interaktif
def s7():
    st.header("7. Prediksi interaktif")
    mode = st.radio(
        "Skenario",
        ["A: awal (data saat pendaftaran)", "B: lanjutan (+ nilai semester 1 dan 2)"],
        horizontal=True,
    )
    key = "A" if mode.startswith("A") else "B"
    if key == "A":
        st.info("Skenario A dipakai sejak awal masuk. Akurasinya lebih rendah karena informasi terbatas.")
    else:
        st.warning("Skenario B hanya boleh dipakai setelah semester 2 selesai.")

    defaults = default_row()
    with st.form("form_prediksi"):
        row = {}
        st.subheader("Data saat pendaftaran")
        cols = st.columns(3)
        for i, c in enumerate(CAT):
            row[c] = cols[i % 3].selectbox(c, SCHEMA["categorical"][c], index=0, key=f"cat_{c}")
        cols2 = st.columns(3)
        for i, c in enumerate(ENROLL):
            s = SCHEMA["numeric_enroll"][c]
            row[c] = cols2[i % 3].number_input(
                c, value=float(defaults[c]), help=f"Rentang data latih: {s['min']:g}–{s['max']:g}",
                key=f"num_{c}")
        if key == "B":
            st.subheader("Nilai semester 1 dan 2")
            cols3 = st.columns(3)
            for i, c in enumerate(SEM):
                s = SCHEMA["semester"][c]
                row[c] = cols3[i % 3].number_input(
                    c, value=float(defaults[c]), help=f"Rentang data latih: {s['min']:g}–{s['max']:g}",
                    key=f"sem_{c}")
        submitted = st.form_submit_button("Hitung prediksi", type="primary")

    if submitted:
        errors, warns = validate(row, key)
        for w in warns:
            st.warning(w)
        if errors:
            for e in errors:
                st.error(e)
            st.stop()
        res = predict(key, row)
        m1, m2 = st.columns([1, 2])
        m1.metric("Prediksi", res["label"])
        m2.bar_chart(pd.DataFrame({"probabilitas": list(res["proba"].values())}, index=list(res["proba"].keys())))
        st.markdown("**Faktor yang paling berpengaruh** (kontribusi linear ke skor kelas yang diprediksi)")
        st.dataframe(res["explanation"], hide_index=True)
        st.caption("Ini kontribusi dalam model, bukan sebab-akibat. Jangan dibaca sebagai penyebab dropout.")

        st.markdown("**Bagaimana jika?** Ubah satu fitur, nilai lainnya tetap, lalu lihat probabilitas Dropout.")
        numeric_opts = ENROLL + (SEM if key == "B" else [])
        sim_feat = st.selectbox("Fitur yang diubah", numeric_opts, key="sim_feat")
        rng = SCHEMA["numeric_enroll"][sim_feat] if sim_feat in ENROLL else SCHEMA["semester"][sim_feat]
        steps = 20
        grid = [rng["min"] + (rng["max"] - rng["min"]) * i / steps for i in range(steps + 1)]
        probs = []
        for g in grid:
            trial = dict(row)
            trial[sim_feat] = float(g)
            probs.append(predict(key, trial)["proba"]["Dropout"])
        st.line_chart(pd.DataFrame({"P(Dropout)": probs}, index=[f"{g:.1f}" for g in grid]))
        st.caption(f"Rentang {sim_feat} dari data latih: {rng['min']:g} sampai {rng['max']:g}. "
                   "Garis hanya menunjukkan perilaku model, bukan efek nyata.")


# 8. Pertanggungjawaban ilmiah
def s8():
    st.header("8. Pertanggungjawaban ilmiah")
    st.subheader("Hasil test (885 mahasiswa, dibaca sekali)")
    rows = []
    for k, label in (("A_early", "A: awal"), ("B_late", "B: lanjutan")):
        r = D["test_results"][k]
        rows.append({"model": label, "macro-F1": r["test_macroF1"],
                     "recall Dropout": r["test_recall"]["Dropout"],
                     "recall Enrolled": r["test_recall"]["Enrolled"],
                     "recall Graduate": r["test_recall"]["Graduate"]})
    st.dataframe(pd.DataFrame(rows), hide_index=True)
    st.download_button("Unduh hasil test (CSV)", pd.DataFrame(rows).to_csv(index=False).encode("utf-8"),
                       "test_results.csv", "text/csv", key="dl_s8")
    st.caption("Model final dilatih ulang pada train + validasi (3.539 baris). Test tidak dipakai untuk memilih model.")

    st.subheader("Analisis subgrup dan bias (RQ4)")
    sg = pd.DataFrame(EV["subgroups"])
    st.dataframe(sg, hide_index=True)
    st.download_button("Unduh analisis subgrup (CSV)", sg.to_csv(index=False).encode("utf-8"),
                       "subgroup_validation.csv", "text/csv", key="dl_sg")
    st.caption(
        "Dihitung pada data validasi (n = 885) dengan model yang dilatih ulang pada data train. "
        "Recall dan precision bergantung pada proporsi Dropout tiap kelompok, sehingga selisih recall "
        "belum tentu berarti bias. Subgrup dengan n < 30 tidak stabil. Kode Gender belum diverifikasi maknanya."
    )

    st.subheader("Batasan penelitian")
    st.markdown(
        "- Data berasal dari satu institusi, sehingga generalisasi terbatas.\n"
        "- Recall Enrolled rendah pada kedua skenario.\n"
        "- Skenario B memakai informasi yang baru tersedia setelah semester berjalan.\n"
        "- Kode kategori belum dipetakan ke nama program studi; pemetaan harus diverifikasi dari dokumentasi UCI.\n"
        "- Kode gender (0/1) belum diverifikasi maknanya."
    )
    st.subheader("Versi library")
    st.json({"scikit-learn": "1.9.1", "pandas": "3.0.5", "joblib": "1.6.0", "streamlit": "1.68.0"})


DISPATCH = {
    SECTIONS[0]: s1, SECTIONS[1]: s2, SECTIONS[2]: s3, SECTIONS[3]: s4,
    SECTIONS[4]: s5, SECTIONS[5]: s6, SECTIONS[6]: s7, SECTIONS[7]: s8,
}
with st.container(border=True):
    DISPATCH[section]()
