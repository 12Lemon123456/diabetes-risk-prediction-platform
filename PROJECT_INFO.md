# Project Information

## Project Name

**Diabetes Risk Prediction & Health Consultation Platform**

## Project Type

Full-stack AI web application — machine learning inference + LLM-powered health consultation + role-based analytics dashboard.

## Tech Stack

| Category | Stack |
|----------|-------|
| Language | Python 3.10+ |
| Web Framework | Django 4.2 |
| ML Framework | TensorFlow / Keras |
| Data Processing | pandas, scikit-learn, joblib |
| Visualization | ECharts 5, ReportLab (PDF) |
| LLM Integration | iFlytek Spark HTTP API |
| Database | SQLite (Django ORM) |
| Frontend | Django templates, Vanilla JavaScript |

## Dataset

- **Name:** CDC BRFSS Diabetes Health Indicators Dataset
- **Source:** [Kaggle — alexteboul/diabetes-health-indicators-dataset](https://www.kaggle.com/datasets/alexteboul/diabetes-health-indicators-dataset)
- **Target:** Binary diabetes label (0/1)
- **Features:** 21 health and lifestyle indicators (BMI, blood pressure, cholesterol, smoking, physical activity, etc.)
- **Split:** 70% train / 30% test, stratified

## Architecture

```
Browser → Django (backend/) → SQLite
                ↓
         Keras Model (models/)
                ↓
         iFlytek Spark API (optional)
                ↓
         ECharts Visualizations (frontend/templates/)
```

- **Monolithic Django app** with separated `backend/` and `frontend/templates/` directories
- **Prediction pipeline:** form validation → StandardScaler transform → Keras sigmoid output → risk tier mapping
- **Role-based access:** patients see personal data; staff see aggregate statistics and data quality reports
- **Graceful degradation:** demo mode when model files or API keys are missing

See `docs/agent_design.md` and `docs/architecture_diagram.jpg` for detailed module design.

## My Contributions

- End-to-end system design: data models, prediction pipeline, analytics, and AI chat integration
- Trained and deployed a Keras binary classifier (85.16% validation accuracy)
- Built role-based authorization with patient/staff/admin views
- Integrated third-party LLM API with session persistence and context injection
- Implemented ECharts dashboards, correlation heatmaps, PDF export, and data quality reporting
- Created demo data seeding commands for reproducible local demos

## Key Features

1. **Risk Prediction** — 21-field form → probability score + low/medium/high tier + lifestyle suggestions
2. **Prediction History** — trend line chart and tabular records
3. **Individual vs. Group Comparison** — bar chart comparing user metrics to population averages
4. **Core Risk Factors** — Top-10 factor weights, correlation heatmap, lifestyle prevalence chart, PDF export
5. **AI Consultation** — diabetes-focused Q&A powered by iFlytek Spark with session history
6. **Staff Analytics** — risk distribution, lifestyle breakdown, data completeness dashboard
7. **Feedback System** — user satisfaction ratings and comments

## Results

| Metric | Value |
|--------|-------|
| Validation Accuracy | 85.16% |
| Validation Precision | 60.40% |
| Validation Recall | 16.90% |
| Validation Loss | 0.339 |

Model architecture: Dense(128) → Dropout(0.3) → Dense(64) → Dropout(0.2) → Dense(1, Sigmoid).

## Suitable Job Roles

- Python Developer
- Backend Developer
- Full-Stack Developer
- AI Application Developer
- Machine Learning Engineer
- Data Engineer
- Health Tech Software Engineer
