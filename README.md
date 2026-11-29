<div align="center">

# ☀️ SolarWise
### AI-Powered Rooftop Solar Sizing & Installer Marketplace

**An intelligent clean-energy platform tailored for the Indian rooftop solar ecosystem, aligning with the Government of India's *PM Surya Ghar: Muft Bijli Yojana*.**

---

[![Python Version](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![PM Surya Ghar Compliant](https://img.shields.io/badge/PM%20Surya%20Ghar-Compliant%20%E2%9C%93-059669?style=for-the-badge)](https://pmsuryaghar.gov.in/)
[![Currency](https://img.shields.io/badge/Currency-INR%20(%E2%82%B9)-blue?style=for-the-badge)](#)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)

</div>

---

## 📖 Overview

**SolarWise** bridges the gap between property owners, solar EPC contractors, and government incentives. By eliminating guesswork in solar rooftop adoption, SolarWise provides scientifically grounded PV capacity sizing via **Machine Learning**, automated electricity bill parsing via **OCR**, transparent **PM Surya Ghar Central Financial Assistance (CFA)** computations, and direct discovery of **330+ government-empaneled solar installers**.

---

## 🌟 Key Features & Highlights

### 🧠 1. Machine Learning Sizing Engine ($R^2 = 0.9981$)
* **Model Architecture:** Trained Scikit-Learn `RandomForestRegressor` evaluated on 2,500 building consumption profiles.
* **Inputs Evaluated:** Monthly electricity consumption (kWh), bill amount (₹), usable shadow-free rooftop area (sq ft), sunlight peak sun hours, connection type (Residential / Commercial), occupants count, and heavy appliance loads.
* **Safety & Boundary Guardrails:** Enforces National Renewable Energy Laboratory (NREL) physical area requirements ($1\text{ kW} \approx 85\text{ sq ft}$) and triggers a **Rooftop Area Deficit Diagnostic** if property area is physically insufficient.

### 🇮🇳 2. Official PM Surya Ghar Subsidy & Tax Math
* **Residential CFA Slabs:**
  * $\le 1\text{ kW}$: **₹30,000** Direct Benefit Transfer (DBT)
  * $1\text{ to } 2\text{ kW}$: **₹60,000** Direct Benefit Transfer (DBT)
  * $2\text{ to } 3\text{ kW}$: **₹78,000** Direct Benefit Transfer (DBT)
  * $> 3\text{ kW}$: Capped at **₹78,000** maximum central subsidy
* **Commercial & Industrial (C&I):** Models **40% Accelerated Depreciation (AD)** under Section 32 of the Income Tax Act along with GST Input Tax Credit (ITC).

### 📍 3. All-India Cascading Geographical Engine
* Complete geographic mapping of all **36 Indian States & Union Territories** with dedicated district coverage (including all **55 districts of Madhya Pradesh**).
* Real-time client-side cascading dropdowns for lightning-fast, zero-latency location filtering.

### 🏢 4. Turnkey Installer Marketplace (336 Verified Vendors)
* **330 Official PM Surya Ghar Installers** across MP DISCOMs (*MPPKVVCL West, MPMKVVCL Central, MPPoKVVCL East*) + **6 Certified Partner Vendors**.
* Detailed installer cards featuring tiering (*Platinum, Gold, Silver*), verified badges, panel warranties (25 years), cumulative installed capacity (kW), and customer ratings.
* Multi-criteria sorting (*Rating, Lowest Cost, Fast Turnaround*) and tier filtering.

### 📋 5. 5-Stage Live Installation Progress Tracker
* Property owners can submit turnkey quotation inquiries and follow their project live via unique tracking codes (e.g., `#SW-Q5`):
  1. **Inquiry Received & Vendor Notified**
  2. **Site Feasibility & Shadow Analysis Survey**
  3. **DISCOM Approval & Net-Metering Sanction**
  4. **Equipment Delivery & Rooftop Installation**
  5. **Bi-directional Meter Testing & Commissioning**

### ⭐ 6. Customer Feedback & Review System
* Authenticated feedback pipeline with **1 to 5 integer star ratings** (no confusing fractional decimals).
* Category breakdowns for **Workmanship**, **Timeliness**, and **DISCOM Net-Metering Support**.
* Universal verified review feeds with real-world customer testimonials for all vendors.

### 📄 7. Automated Electricity Bill OCR Parser
* Uses `PyMuPDF` (`fitz`) and regex heuristic matching to parse uploaded Indian electricity bills (PDF/JPG/PNG), automatically extracting consumer numbers, sanctioned loads, billed units, and total bill amounts.

---

## 🏛️ System Architecture

```text
                                  +-----------------------------+
                                  |     User Browser / Client   |
                                  +--------------+--------------+
                                                 |
                                     HTTP / CSRF Protected
                                                 v
                      +----------------------------------------------------+
                      |               Django Application Core              |
                      |  +----------------+ +---------------+ +----------+ |
                      |  |   Accounts     | |  Calculator   | | Vendors  | |
                      |  | (Auth/Profile) | | (Sizing / ML) | | (Quotes) | |
                      |  +----------------+ +-------+-------+ +----+-----+ |
                      +-----------------------------|--------------|-------+
                                                    |              |
                       +----------------------------+              |
                       |                                           |
                       v                                           v
       +-------------------------------+           +-------------------------------+
       |       ML Sizing Engine        |           |    Installer Database         |
       |  - RandomForestRegressor      |           |  - 336 Empaneled Contractors  |
       |  - 2,500 Synthetic Profiles   |           |  - PM Surya Ghar Directory    |
       |  - Rooftop Boundary Checks    |           |  - 5-Stage Status Tracking    |
       +-------------------------------+           +-------------------------------+
                       |                                           |
                       +---------------------+---------------------+
                                             |
                                             v
                              +------------------------------+
                              |      SQLite3 Database        |
                              |  (Zero External Dependency)  |
                              +------------------------------+
```

---

## 📁 Project Directory Structure

```
SolarWise/
├── accounts/                  # User authentication, registration & dashboard views
│   ├── models.py              # User profiles & calculation relations
│   ├── views.py               # Login, signup, dashboard controllers
│   └── urls.py                # Accounts routing
├── calculator/                # Solar sizing, ML inference & OCR billing logic
│   ├── india_locations.py     # All-India 36 States/UTs & 55 MP districts mapping
│   ├── ml_service.py          # Machine learning pipeline loader & predictor
│   ├── subsidy_service.py     # PM Surya Ghar & Sec 32 commercial subsidy math
│   ├── bill_parser.py         # PyMuPDF OCR electricity bill regex extractor
│   ├── forms.py               # Calculation input forms & validators
│   └── models.py              # Sizing calculation persistence & diagnostics
├── vendors/                   # Installer directory, quotes & customer review system
│   ├── models.py              # Vendor, QuoteRequest, and VendorReview models
│   ├── views.py               # Directory, quote dispatch, tracker, and reviews
│   ├── seed_vendors.py        # Database seeder for certified solar vendors
│   └── management/commands/   # PM Surya Ghar CSV/JSON import commands
├── ml_model/                  # Serialized ML artifacts
│   ├── solar_model.pkl        # Serialized Random Forest Regressor (R² = 0.9981)
│   └── solar_capacity_model.ipynb # Jupyter exploration & model training notebook
├── data/                      # Training dataset (2,500 building consumption records)
├── templates/                 # Production-grade HTML5 templates
│   ├── accounts/              # User dashboard & login templates
│   ├── calculator/            # Calculator, estimate, and result templates
│   ├── vendors/               # Directory, profile, quote tracking & review templates
│   └── base.html              # Core layout with navigation and footer
├── static/                    # Responsive CSS stylesheets & client JavaScript
├── solarwise/                 # Django project configuration & root URL routing
│   ├── settings.py            # Regional en-in & Asia/Kolkata localization
│   └── urls.py                # Global routing
├── manage.py                  # Django CLI management script
└── requirements.txt           # Project dependencies
```

---

## 🛠️ Technology Stack

| Domain | Technologies |
| :--- | :--- |
| **Backend Framework** | Python 3.10+, Django 5.x |
| **Machine Learning** | Scikit-Learn, NumPy, Pandas, Joblib |
| **Document Processing** | PyMuPDF (`fitz`), Regular Expressions |
| **Database** | SQLite3 (configured with 336 real-world installer records) |
| **Frontend** | Semantic HTML5, Vanilla JavaScript, CSS3 Design System |
| **Localization** | `en-in` (Indian English), `Asia/Kolkata` (IST), Currency Symbol: `₹` |

---

## 🚀 Quickstart Guide

This project is fully self-contained with **zero hardcoded absolute paths**. It runs on any operating system (Windows, macOS, Linux).

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/SolarWise.git
cd SolarWise
```

### 2. Set Up Virtual Environment
```bash
# On Windows
python -m venv venv
.\venv\Scripts\activate

# On macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run Migrations & Verify Database
```bash
python manage.py migrate
```
*(The bundled `db.sqlite3` is pre-populated with 336 solar installers, pre-configured models, and verified catalog data).*

### 5. Start the Development Server
```bash
python manage.py runserver
```
Open **`http://127.0.0.1:8000/`** in your browser.

---

## 🧪 Testing & Verification

SolarWise includes both native Django tests and a deep system audit script:

```bash
# Run Django system checks
python manage.py check

# Run Django test suite
python manage.py test
```

---

## 👥 Contributors & Academic Context

* **Project Title:** SolarWise - AI-Driven Solar Rooftop Sizing & Installer Platform
* **Academic Level:** Minor Project / Engineering Curriculum
* **Domain:** Clean Energy (Renewable Technology) & Machine Learning Software Engineering
* **Government Alignment:** PM Surya Ghar: Muft Bijli Yojana (Ministry of New and Renewable Energy - MNRE)

---

<div align="center">
  <sub>Built with ❤️ for a sustainable, solar-powered India 🇮🇳</sub>
</div>
