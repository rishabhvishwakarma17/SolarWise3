# ☀️ SolarWise: AI-Driven Rooftop Solar Sizing & Installer Marketplace

> An end-to-end clean-energy recommendation platform tailored for the Indian rooftop solar market. Sizing residential and commercial solar PV plants using Machine Learning and connecting consumers with verified turnkey solar contractors.

[![Python Version](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Django Version](https://img.shields.io/badge/Django-6.1-green.svg)](https://www.djangoproject.com/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-Random%20Forest%20(R%C2%B2%3D0.9981)-orange.svg)](https://scikit-learn.org/)
[![Database](https://img.shields.io/badge/Database-SQLite-lightgrey.svg)](https://www.sqlite.org/)
[![License](https://img.shields.io/badge/License-MIT-purple.svg)](LICENSE)

---

## ⚡ Key Capabilities
1. **Automatic Bill Parsing (OCR)**: Drag-and-drop Indian electricity bills (PDF or image). The PyMuPDF regex engine automatically extracts billed units (kWh), bill amount (₹), and connection category.
2. **AI Capacity Sizing**: A trained Random Forest Regressor ($R^2 = 0.9981$) predicts the optimal system size (in kW), enforcing physical rooftop limits ($1\text{ kW} \approx 85\text{ sq ft}$) and standard 78% photovoltaic derating factor.
3. **Turnkey Installer Marketplace**: Real-time quotes in Indian Rupees (₹) from certified installers, calculating 10-year / 25-year generation output, warranty terms, and simple payback period (4.0–5.5 years).
4. **Site Survey Booking**: Interactive modal booking site surveys directly into the SQLite database.
5. **Authenticated User Dashboard**: User portal with cumulative clean-energy stats and tracking for past sizing reports and active contractor quotes.

---

## 🚀 Quickstart Guide (Run Anywhere)

This repository is designed with **zero hardcoded paths**. It can be cloned, moved, or deployed to any directory, drive, or operating system (Windows, macOS, Linux).

### 1. Clone or Download Repository
```bash
git clone https://github.com/your-username/SolarWise.git
cd SolarWise
```

### 2. Create and Activate Virtual Environment
```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Initialize Database & Seed Verified Vendors
```bash
# Apply migrations
python manage.py makemigrations
python manage.py migrate

# Seed verified Indian solar installers & demo account
python vendors/seed_vendors.py
```

### 5. Run Automated Tests
```bash
python manage.py test
```

### 6. Launch the Local Development Server
```bash
python manage.py runserver
```
Visit **`http://127.0.0.1:8000/`** in your web browser.

---

## 🔑 Demo Account Credentials
For quick evaluation without manual registration:
- **Username**: `demouser`
- **Password**: `SolarPassword123!`

---

## 📊 Complete Technical Documentation
For full architectural details, component breakdowns of every single HTML page, teacher customization guides, dataset origin analysis, and 4-member viva defense strategies, please refer to:
👉 **[PROJECT_DOCUMENTATION.md](PROJECT_DOCUMENTATION.md)**

---
*SolarWise &copy; 2026. Built with Django, Scikit-Learn & PyMuPDF for the Indian Clean Energy Rooftop Market.*
