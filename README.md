# 🔎 Resume Fit Screener — Python + Azure  
A transparent, rubric-driven résumé screening tool built with **Streamlit**, designed to evaluate Python developer candidates holistically — including Azure experience, cloud skills, backend/API development, SQL/database familiarity, DevOps, testing/quality, and more.

This project helps hiring teams quickly filter candidates for **Python + Cloud roles**, especially those involving Azure, Databricks, or data engineering components.

---

## 🚀 Features

### ✅ **Holistic Candidate Scoring**
The screener evaluates résumés across multiple weighted dimensions:

- **Python Core Knowledge**
- **Python Ecosystem (Pandas, NumPy, FastAPI, Django, etc.)**
- **Azure Cloud Skills** (ADF, Databricks, Synapse, Functions, AKS…)
- **General Cloud Experience** (AWS/GCP also counted)
- **Data Engineering Skills** (ETL, Spark, Delta, Kafka…)
- **Backend/API Development**
- **Databases & SQL Knowledge**
- **DevOps & CI/CD**
- **Testing / Code Quality**
- **Certifications & Education**
- **Years-of-experience heuristic bonus**

All categories use *diminishing returns* scoring to prevent keyword stuffing.

---

## 🧮 Scoring Model (Transparent & Explainable)

Each section has:

- A list of keywords
- Coverage measurement
- Diminishing returns formula
- Weight (adjustable in sidebar)
- A detailed breakdown showing exactly *why* a candidate scored a certain way

### ✔ Verdict Thresholds
| Score | Verdict |
|-------|---------|
| >= 75 | **Strong Fit** |
| 60–74 | **Potential Fit** |
| 50–59 | **Borderline** |
| < 50 | **Not a Fit** |

---

## 🖥️ User Interface

Built with **Streamlit**, the UI provides:

- Multi-file PDF/DOCX upload
- Ranked leaderboard of candidates
- Drilldown view with:
  - Section scores
  - Keyword hits per section
- CSV export of results
- Fully adjustable scoring weights

---

## 📦 Installation

### 1️⃣ Clone the repo
```bash
git clone https://github.com/anirudh-data-science/resume-screener.git
cd resume-screener
2️⃣ Install dependencies
bash
Copy code
pip install -r requirements.txt
3️⃣ Run the app
bash
Copy code
streamlit run app.py
🌐 Deployment (Optional)
This app can be deployed for free on Streamlit Cloud.

Go to: https://share.streamlit.io

Select:

Repo → anirudh-data-science/resume-screener

Branch → main

File → app.py

Click Deploy

You will get a public URL like:

arduino
Copy code
https://resume-screener-anirudh.streamlit.app
📁 Project Structure
bash
Copy code
resume-screener/
│
├── app.py               # Main Streamlit application
├── requirements.txt     # Python dependencies
├── README.md            # Documentation
└── .vscode/             # (Optional) VSCode settings
🛠️ Future Improvements
Add SQLite persistent database for storing candidate evaluations

LLM-powered second opinion scoring (GPT-4o/Azure OpenAI)

Role templates (Data Engineer / Backend Python Developer / ML Engineer)

PDF text extraction enhancement (OCR fallback)

Web-based API endpoint for posting résumés

🙌 Contributions
Feel free to fork, improve scoring logic, or add custom role profiles.

📜 License
MIT License (Free to use, modify, distribute)

👤 Author
Anirudh Sharma
Data Scientist & AI Solutions Engineer
GitHub: https://github.com/anirudh-data-science