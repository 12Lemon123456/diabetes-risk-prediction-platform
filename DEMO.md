# Demo Guide

A walkthrough of the Diabetes Risk Prediction & Health Consultation Platform for portfolio reviewers and interviewers.

## 1. Login

Navigate to http://127.0.0.1:8000/accounts/login/

- Register a new account, or use demo accounts after running `python manage.py seed_examples`:
  - **Patient:** `patient1` / `demo1234`
  - **Healthcare staff:** `staff1` / `demo1234`
- The login page supports one-click test account buttons for quick access.

![Login](screenshots/01-登录.png)

## 2. Main Workflow

```
Login → Home Dashboard → Risk Prediction → View Results → Check History → AI Consultation
```

1. **Home** — overview with links to all modules
2. **Risk Prediction** — fill in 21 health indicators and submit
3. **Result** — view probability, risk tier, and personalized suggestions
4. **History** — track probability trends over time
5. **AI Consultation** — ask diabetes-related health questions

## 3. Core Functions

### Individual Risk Prediction

Submit 21 CDC BRFSS-style features (blood pressure, BMI, smoking, physical activity, etc.). The Keras model returns a probability and risk tier.

![Prediction form](screenshots/03-个体风险预测-表单.png)
![Prediction result](screenshots/05-个体风险预测-结果.png)

### Prediction History

Line chart showing probability trends plus a tabular record list. Patients see their own records; staff see all users.

![Patient history](screenshots/06-预测记录.png)
![Staff history](screenshots/16-预测记录-趋势与表格.png)

### Individual vs. Group Comparison

Bar chart comparing the user's latest prediction metrics against population averages.

![Comparison](screenshots/07-个体与群体对比.png)

### Core Risk Factors

- Top-10 factor weight bar chart
- Physiological indicator correlation heatmap
- Lifestyle habits vs. prevalence chart
- PDF report export

![Core factors](screenshots/09-患病核心因素Top10与热力图.png)
![Lifestyle prevalence](screenshots/10-患病核心因素-生活习惯与患病率.png)

### AI Consultation

Diabetes-focused Q&A powered by iFlytek Spark LLM. Injects the user's latest prediction context into the conversation. Falls back to demo responses without an API key.

![AI chat](screenshots/11-AI咨询-对话.png)

### Staff Dashboard

Risk distribution, lifestyle breakdown, and physiological indicator statistics (staff/admin only).

![Statistics](screenshots/17-患者统计.png)

## 4. Example Results

### Model Inference

| Input Scenario | Probability | Risk Tier |
|----------------|-------------|-----------|
| Healthy profile (no BP, normal BMI, active) | ~0.06% | Low |
| Moderate risk (elevated BMI, high BP) | ~0.33% | Medium |
| High risk profile (multiple comorbidities) | >60% | High |

### Model Metrics (test set)

| Metric | Value |
|--------|-------|
| Accuracy | 85.16% |
| Precision | 60.40% |
| Recall | 16.90% |
| Loss | 0.339 |

## 5. Screenshot List

| # | File | Description |
|---|------|-------------|
| 01 | `01-登录.png` | Login page with test account shortcuts |
| 02 | `02-首页.png` | Home dashboard with feature entry points |
| 03 | `03-个体风险预测-表单.png` | 21-field risk prediction form |
| 04 | `04-个体风险预测-预测中.png` | Prediction in progress |
| 05 | `05-个体风险预测-结果.png` | Prediction result with suggestions |
| 06 | `06-预测记录.png` | Patient prediction history |
| 07 | `07-个体与群体对比.png` | Individual vs. group comparison |
| 08 | `08-患病核心因素展示-柱状图与表格.png` | Core factors bar chart and weight table |
| 09 | `09-患病核心因素Top10与热力图.png` | Top-10 factors + correlation heatmap |
| 10 | `10-患病核心因素-生活习惯与患病率.png` | Lifestyle vs. prevalence chart |
| 11 | `11-AI咨询-对话.png` | AI consultation chat |
| 12 | `12-AI咨询-饮食建议.png` | AI diet advice response |
| 13 | `13-AI咨询-糖尿病如何预防.png` | AI prevention Q&A |
| 14 | `14-满意度反馈表单.png` | Satisfaction feedback form |
| 15 | `15-满意度反馈-提交成功.png` | Feedback submission success |
| 16 | `16-预测记录-趋势与表格.png` | Staff prediction history view |
| 17 | `17-患者统计.png` | Staff statistics dashboard |
