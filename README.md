# Diabetes Risk Prediction Platform with Django and TensorFlow

## Project Overview

A full-stack web application that helps users assess type 2 diabetes risk from 21 self-reported health indicators and explore follow-up guidance through an AI chat assistant. The platform serves both individual users who need quick risk screening and healthcare staff who need aggregated patient analytics.

Users submit CDC BRFSS-style features; the backend runs a trained Keras classifier to return a probability score and low/medium/high risk tier. The system stores prediction history, visualizes population-level patterns, and connects to the iFlytek Spark LLM API for diabetes-focused Q&A.

## Key Features

- User registration, login, and role-based access (patient, healthcare staff, admin)
- Individual risk prediction from 21 health indicators with persisted prediction records
- Keras model inference with StandardScaler preprocessing and rule-based fallback demo mode
- Personalized lifestyle suggestions mapped to predicted risk level
- Prediction history with probability trend charts and individual-vs-group comparison
- Core risk factor analytics with ECharts bar charts, correlation heatmaps, and PDF export
- Staff-only dashboards for risk distribution, lifestyle breakdown, and data completeness reports
- AI health consultation chat with session history, retry logic, and latest-prediction context injection
- User satisfaction feedback collection and Django admin for user/profile management

## Tech Stack

| Layer | Technologies |
|-------|-------------|
| Backend | Python 3.10+, Django 4.2, TensorFlow/Keras, scikit-learn, pandas, joblib, ReportLab |
| Frontend | Django server-side templates, Vanilla JavaScript, ECharts 5 (CDN) |
| Database | SQLite (default; MySQL supported via settings change) |
| AI / ML | Keras feedforward NN (128 → 64 → sigmoid), StandardScaler, iFlytek Spark LLM |
| Tooling | python-dotenv, Jupyter (training notebook) |

## System Architecture

```mermaid
flowchart LR
    User[User Browser] --> Web[Django Web App]
    Web --> Auth[Accounts Module]
    Web --> Predict[Prediction Module]
    Predict --> DB[(SQLite)]
    Predict --> Model[Keras Model + Scaler]
    Predict --> Spark[iFlytek Spark API]
    Web --> Charts[ECharts Visualizations]
```

The application is a Django monolith split into `backend/` (API, inference, auth) and `frontend/` (server-rendered templates). Trained artifacts live in `models/`. The `prediction` app handles forms, inference, analytics, chat endpoints, and PDF export. The `accounts` app manages authentication, profiles, and role permissions.

## Project Structure

```text
Github_Portfolio/
├── README.md
├── LICENSE
├── requirements.txt
├── .env.example
├── backend/                  # Django application
│   ├── apps/
│   │   ├── accounts/         # Auth, profiles, roles
│   │   └── prediction/       # Inference, analytics, chat, feedback
│   ├── config/               # Settings and URL routing
│   └── manage.py
├── frontend/
│   └── templates/            # Server-rendered HTML pages
├── models/                   # Trained Keras model + scaler + feature columns
├── docs/                     # Training notebook and architecture notes
├── screenshots/              # UI demo captures
└── PROJECT_INFO.md
```

## My Contributions

- Designed Django data models for predictions, chat sessions, core factors, and user feedback
- Built the end-to-end prediction pipeline: form validation → scaler transform → Keras inference → risk tiering
- Developed and trained a binary classification model on the CDC Diabetes Health Indicators dataset
- Implemented role-based views so patients see only their records while staff access aggregate analytics
- Integrated iFlytek Spark LLM chat with session management, context injection, and graceful demo fallback
- Added ECharts dashboards, correlation heatmaps, PDF export, and data quality reporting
- Wrote management commands for seeding demo data and core risk factors

## Results

### Dataset

- **Source:** [CDC BRFSS Diabetes Health Indicators](https://www.kaggle.com/datasets/alexteboul/diabetes-health-indicators-dataset) (binary diabetes label)
- **Features:** 21 numeric health/lifestyle indicators per record
- **Split:** 70% train / 30% test, stratified (`random_state=42`)

### Model

- **Architecture:** Dense(128, ReLU) → Dropout(0.3) → Dense(64, ReLU) → Dropout(0.2) → Dense(1, Sigmoid)
- **Optimizer:** Adam (1e-3), loss: binary crossentropy
- **Training:** Early stopping on `val_loss` (patience=3), checkpoint on best `val_accuracy`

### Evaluation Metrics (held-out test set)

| Metric | Value |
|--------|-------|
| Validation Accuracy | 85.16% |
| Validation Precision | 60.40% |
| Validation Recall | 16.90% |
| Validation Loss | 0.339 |

## Screenshots

### Login

![Login page](screenshots/01-登录.png)

### Individual Risk Prediction

![Risk prediction form](screenshots/03-个体风险预测-表单.png)

![Risk prediction result](screenshots/05-个体风险预测-结果.png)

### Prediction History

![Prediction history (patient view)](screenshots/06-预测记录.png)

![Prediction history (staff view)](screenshots/16-预测记录-趋势与表格.png)

### Individual vs. Group Comparison

![Individual vs. group comparison](screenshots/07-个体与群体对比.png)

### Core Risk Factors

![Core factors Top 10 and correlation heatmap](screenshots/09-患病核心因素Top10与热力图.png)

![Lifestyle habits and prevalence](screenshots/10-患病核心因素-生活习惯与患病率.png)

### AI Consultation

![AI diabetes consultation chat](screenshots/11-AI咨询-对话.png)

### Staff Dashboard

![Patient statistics dashboard](screenshots/17-患者统计.png)

## How to Run

### Prerequisites

- Python 3.10+
- Model files in `models/` (included)

### Setup

```bash
# Clone and enter the project
cd Github_Portfolio

# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your SECRET_KEY and optional Spark API credentials

# Initialize database
cd backend
python manage.py migrate
python manage.py createsuperuser   # optional

# Seed demo data (optional)
python manage.py seed_examples

# Start server
python manage.py runserver
```

Open http://127.0.0.1:8000/

**Demo accounts** (after `seed_examples`): `patient1` / `staff1` — password `demo1234`

Without `XFYUN_SPARK_API_PASSWORD`, the chat module runs in demo mode. Without model files, prediction falls back to a heuristic demo scorer.

### Model Training (optional)

```bash
jupyter notebook docs/diabetes_tpu_train.ipynb
```

Run all cells to retrain and export artifacts to `models/`.

## Future Improvements

- Add Docker Compose for one-command deployment
- Report AUC, F1, and confusion matrix in training outputs
- Add unit/integration tests for prediction and chat endpoints
- Introduce REST API endpoints for mobile or SPA clients
- Set up CI/CD and production settings (`DEBUG=False`, proper `SECRET_KEY`, HTTPS)
- Improve recall on the positive class via threshold tuning or class-weighted training

## License

MIT License — see [LICENSE](LICENSE).
