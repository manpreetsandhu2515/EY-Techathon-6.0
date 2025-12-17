# EY-Techathon-6.0
# 🏥 AI-Powered Healthcare Provider Directory Cleaner

> Hackathon Project | Automated Data Validation & Enrichment

---

## 🚨 Problem Statement

Healthcare provider directories are a critical part of the healthcare ecosystem, enabling patients, insurers, hospitals, and regulators to access accurate provider information.  
However, in real-world scenarios these directories often contain:

- Incorrect or outdated addresses  
- Invalid phone numbers  
- Missing or inconsistent provider credentials  
- Non-standard specialty naming  
- Data coming from fragmented and unreliable sources  

These issues lead to **patient frustration, delayed care, regulatory risks, and high operational costs**, even after repeated manual verification efforts.

---

## 💡 Solution Overview

This project introduces an **AI-powered provider directory cleaning system** that automatically validates, normalizes, and enriches healthcare provider data.

The system leverages **Google Gemini (gemini-2.5-flash)** as a reasoning engine to intelligently interpret flexible and non-standard CSV structures — a common challenge in real healthcare datasets.

---

## ✨ Key Features

- 📂 Upload raw provider data in CSV format  
- 🧠 AI-based validation using generative reasoning  
- 📍 Address and location enrichment  
- 📞 Phone number and field consistency checks  
- 🧩 Supports non-standard and flexible column names  
- 📊 Accuracy score for each provider record  
- ⚠️ Clear issue detection and explanations  
- 🌐 Simple web interface built with Flask  

---

## 🏗️ High-Level Architecture



CSV Upload
↓
Data Parsing (Pandas)
↓
AI Validation & Enrichment Agents (Gemini)
↓
Issue Detection & Accuracy Scoring
↓
Cleaned Provider Directory Output


---

## 🔄 Data Flow

1. User uploads a raw provider CSV file  
2. Data is parsed and standardized  
3. AI agents validate and enrich provider details  
4. Errors and inconsistencies are flagged  
5. Accuracy scores are calculated  
6. Cleaned data is returned via the web interface  

---

## 🧪 Technology Stack

- **Backend:** Python, Flask  
- **AI Engine:** Google Gemini (gemini-2.5-flash)  
- **Data Processing:** Pandas  
- **Frontend:** HTML, CSS (Flask templates)  
- **Environment:** Virtual Environment (venv)

---

## 🚀 Getting Started

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/your-username/provider-directory-cleaner.git
cd provider-directory-cleaner

2️⃣ Create & Activate Virtual Environment
python -m venv venv
venv\Scripts\activate   # Windows
source venv/bin/activate # macOS/Linux

3️⃣ Install Dependencies
python -m pip install -r requirements.txt

4️⃣ Set Environment Variables

Create a .env file:

GEMINI_API_KEY=your_api_key_here

5️⃣ Run the Application
python app.py


Access the app at:
http://127.0.0.1:5000

📂 Project Structure
provider-directory-prototype/
│
├── app.py
├── agents/
│   ├── validation_agent.py
│   ├── enrichment_agent.py
│   └── main.py
├── templates/
│   ├── index.html
│   └── results.html
├── uploads/
├── requirements.txt
├── .env
└── README.md

🏆 Hackathon Value Proposition

Reduces manual provider data verification time

Improves directory accuracy and compliance

Scales easily across large healthcare datasets

Demonstrates real-world AI reasoning beyond rule-based systems

👤 Team

Solo Participant

Strong background in Python, data processing, and AI-driven systems

📌 Future Enhancements

Integration with live geocoding APIs

Support for Excel and JSON uploads

Dashboard with analytics & visualizations

Role-based access for enterprise users
