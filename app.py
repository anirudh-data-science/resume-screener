# Resume Fit Screener (Python + Azure) — Holistic Rubric
# Run:
#   pip install -r requirements.txt
#   streamlit run app.py

import io, re, math
import pandas as pd
import streamlit as st

try:
    from PyPDF2 import PdfReader
except Exception:
    PdfReader = None

try:
    import docx  # python-docx
except Exception:
    docx = None

# ----------------------------
# CONFIG: Role rubric & weights
# ----------------------------
# Weights sum to 1.0. Tweak in sidebar.
ROLE_CONFIG = {
    "role_title": "Python Developer (Azure a +)",
    "weights": {
        "python_core":        0.22,
        "python_ecosystem":   0.12,
        "azure_cloud":        0.18,
        "cloud_general":      0.10,
        "data_eng":           0.10,
        "backend_api":        0.08,
        "databases_sql":      0.08,
        "devops_ci":          0.06,
        "testing_quality":    0.04,
        "certs_edu":          0.02,
    },
    "hard_rules": {
        "min_python_mentions": 2,
    },
    "experience_bonus_max": 8.0,   # points, small cap
}

# ----------------------------
# Keyword dictionaries
# ----------------------------
PYTHON_CORE = ["python", "pythonic", "cpython"]

PYTHON_ECOSYSTEM = [
    "pandas", "numpy", "scikit-learn", "sklearn", "matplotlib", "plotly", "pydantic",
    "fastapi", "flask", "django", "sqlalchemy", "airflow", "pyspark", "pytest",
    "notebook", "jupyter",
]

AZURE_STACK = [
    "azure", "microsoft azure", "azure devops", "ado", "azure repos", "pipelines",
    "azure databricks", "databricks", "synapse", "azure synapse", "fabric",
    "data factory", "adf", "azure data factory",
    "azure functions", "function app", "app service",
    "cosmos db", "event hubs", "service bus", "data lake", "adls", "adls gen2",
    "aks", "azure kubernetes service", "container apps", "acr", "container registry",
    "key vault", "monitor", "log analytics",
]

# New broader categories
CLOUD_GENERAL = [
    "cloud", "aws", "amazon web services", "ec2", "s3", "lambda", "redshift",
    "gcp", "google cloud", "google cloud platform", "bigquery", "gke",
]

DATA_ENG = [
    "etl", "elt", "data pipeline", "batch", "streaming",
    "spark", "pyspark", "delta lake", "delta tables",
    "airflow", "dbt", "kafka", "kinesis", "flink",
]

BACKEND_API = [
    "fastapi", "flask", "django", "rest", "restful", "grpc",
    "microservice", "microservices", "celery", "gunicorn", "uvicorn",
]

DATABASES_SQL = [
    "sql", "postgres", "postgresql", "mysql", "mariadb",
    "sql server", "mssql", "oracle", "snowflake", "bigquery",
    "redshift", "sqlite", "nosql", "mongodb", "cosmos db",
]

DEVOPS_CI = [
    "git", "github", "gitlab", "bitbucket", "ci/cd", "jenkins", "azure devops",
    "pipelines", "docker", "kubernetes", "k8s", "helm", "terraform", "iac",
]

TESTING_QUALITY = [
    "pytest", "unittest", "integration test", "unit test",
    "lint", "mypy", "pylint", "flake8", "code review", "coverage",
]

CERTS_EDU = [
    "az-900", "dp-203", "dp 203", "az 900", "azure fundamentals",
    "aws certified", "gcp professional", "b.tech", "btech", "bachelor",
    "m.tech", "mtech", "ms", "mca", "master of science",
]

ALL_KEYSETS = {
    "python_core"       : [k.lower() for k in PYTHON_CORE],
    "python_ecosystem"  : [k.lower() for k in PYTHON_ECOSYSTEM],
    "azure_cloud"       : [k.lower() for k in AZURE_STACK],
    "cloud_general"     : [k.lower() for k in CLOUD_GENERAL],
    "data_eng"          : [k.lower() for k in DATA_ENG],
    "backend_api"       : [k.lower() for k in BACKEND_API],
    "databases_sql"     : [k.lower() for k in DATABASES_SQL],
    "devops_ci"         : [k.lower() for k in DEVOPS_CI],
    "testing_quality"   : [k.lower() for k in TESTING_QUALITY],
    "certs_edu"         : [k.lower() for k in CERTS_EDU],
}

# ----------------------------
# Utilities
# ----------------------------
def read_pdf(file_bytes: bytes) -> str:
    if PdfReader is None:
        return ""
    try:
        reader = PdfReader(io.BytesIO(file_bytes))
        text = []
        for page in reader.pages:
            try:
                text.append(page.extract_text() or "")
            except Exception:
                pass
        return "\n".join(text)
    except Exception:
        return ""

def read_docx(file_bytes: bytes) -> str:
    if docx is None:
        return ""
    try:
        bio = io.BytesIO(file_bytes)
        document = docx.Document(bio)
        return "\n".join(p.text for p in document.paragraphs)
    except Exception:
        return ""

def extract_text(upload) -> str:
    name = upload.name.lower()
    data = upload.read()
    if name.endswith(".pdf"):
        return read_pdf(data)
    if name.endswith(".docx"):
        return read_docx(data)
    return ""

def normalize_text(t: str) -> str:
    return re.sub(r"\s+", " ", (t or "").lower()).strip()

def keyword_hits(text: str, keywords: list[str]):
    hits = []
    for kw in keywords:
        if re.search(rf"(?<![a-z0-9_]){re.escape(kw)}(?![a-z0-9_])", text):
            hits.append(kw)
    return len(hits), hits

def compute_section_score(text: str, key: str, max_points: float):
    keywords = ALL_KEYSETS[key]
    num, hits = keyword_hits(text, keywords)
    coverage = num / max(1, len(keywords))
    section_score = max_points * (1 - math.exp(-3 * coverage))  # diminishing returns
    detail = {"hits": hits, "count": num, "coverage": round(coverage, 3)}
    return section_score, detail

def python_signal_count(text: str) -> int:
    signals = set(ALL_KEYSETS["python_core"] + ALL_KEYSETS["python_ecosystem"]) | {"fast api", "machine learning", "ml"}
    return sum(1 for s in signals if s in text)

def infer_years_bonus(text: str, max_points: float) -> float:
    """
    Small, capped bonus based on phrases like 'X years' near Python/data/ML/cloud.
    0 → max_points range.
    """
    pat = re.compile(r"(\d+(?:\.\d+)?)\s+years", re.I)
    nums = [float(x) for x in pat.findall(text)]
    if not nums:
        return 0.0
    years = max(nums)
    # map: 0y -> 0pts, 10y+ -> max_points
    years = max(0.0, min(10.0, years))
    return max_points * (years / 10.0)

# ----------------------------
# UI
# ----------------------------
st.set_page_config(page_title="Resume Fit Screener — Python + Azure", layout="wide")
st.title("🔎 Resume Fit Screener — Python + Azure")

with st.sidebar:
    st.header("⚙️ Scoring weights")
    # Make the sidebar dynamic to avoid manual edits whenever we add sections
    weight_inputs = {}
    for k, v in ROLE_CONFIG["weights"].items():
        weight_inputs[k] = st.number_input(k.replace("_", " ").title(), 0.0, 1.0, float(v), 0.01)
    hard_min_py = st.number_input("Min Python signals (gate)", 0, 10, ROLE_CONFIG["hard_rules"]["min_python_mentions"], 1)

    # Normalize weights to sum to 1.0
    total_w = sum(weight_inputs.values()) or 1e-6
    wmap = {k: weight_inputs[k] / total_w for k in weight_inputs}

st.markdown("Upload **PDF** or **DOCX** résumés. The app ranks candidates via a holistic, transparent rubric.")
uploads = st.file_uploader("Upload résumés", type=["pdf", "docx"], accept_multiple_files=True)

if uploads:
    rows = []
    progress = st.progress(0)

    section_order = list(wmap.keys())  # consistent order

    for i, up in enumerate(uploads, start=1):
        raw_text = extract_text(up)
        text = normalize_text(raw_text)

        sec_details = {}
        total_points = 0.0
        breakdown = {}

        # section scores
        for key in section_order:
            points, detail = compute_section_score(text, key, max_points=100 * wmap[key])
            sec_details[key] = detail
            breakdown[key] = round(points, 2)
            total_points += points

        # Hard gate on Python signal
        if python_signal_count(text) < hard_min_py:
            total_points *= 0.35

        # Tiny experience bonus (max ~8 pts by default)
        total_points += infer_years_bonus(text, ROLE_CONFIG["experience_bonus_max"])

        verdict = (
            "Strong Fit" if total_points >= 75 else
            "Potential Fit" if total_points >= 60 else
            "Borderline" if total_points >= 50 else
            "Not a Fit"
        )

        rows.append({
            "file": up.name,
            "score": round(total_points, 1),
            "verdict": verdict,
            **{k: breakdown[k] for k in section_order},
            "details": sec_details,
        })
        progress.progress(i/len(uploads))

    # Sort by total score, then Azure then Python
    primary_sort = ["score"]
    if "azure_cloud" in section_order: primary_sort.append("azure_cloud")
    if "python_core" in section_order: primary_sort.append("python_core")

    df = pd.DataFrame(rows).sort_values(by=primary_sort, ascending=False)

    st.subheader("📊 Ranked candidates")
    cols_to_show = ["file", "score", "verdict"]
    # show a couple of most-interesting sections
    for extra in ["azure_cloud", "cloud_general", "python_core", "data_eng", "backend_api"]:
        if extra in df.columns:
            cols_to_show.append(extra)
    st.dataframe(df[cols_to_show], use_container_width=True)

    st.download_button("Download results CSV", data=df.to_csv(index=False).encode("utf-8"),
                       file_name="resume_fit_scores.csv", mime="text/csv")

    st.subheader("🔍 Drilldown")
    selected = st.selectbox("Pick a candidate", df["file"].tolist())
    row = df[df["file"] == selected].iloc[0]

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Score", f"{row['score']}")
        st.write("**Verdict:**", row["verdict"])
        st.markdown("**Section scores**")
        st.json({k: row[k] for k in section_order})

    with col2:
        st.markdown("**Keyword hits by section**")
        st.json(df[df["file"] == selected]["details"].iloc[0])
else:
    st.info("Upload some PDF/DOCX résumés to begin.")
