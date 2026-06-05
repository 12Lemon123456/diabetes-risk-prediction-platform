# GitHub Upload Checklist

Pre-upload verification for the portfolio version of the Diabetes Risk Prediction Platform.

## Checklist

| Item | Status | Notes |
|------|--------|-------|
| README.md complete | ✅ | English, 11 sections, overseas job-seeking format |
| Screenshots present | ✅ | 17 PNG files in `screenshots/` |
| Architecture diagram exists | ✅ | `docs/architecture_diagram.jpg` + Mermaid in README |
| Sensitive info cleaned | ✅ | No `.env`, no `db.sqlite3`, no live API keys |
| requirements.txt exists | ✅ | Root-level `requirements.txt` |
| LICENSE exists | ✅ | MIT License |
| .gitignore exists | ✅ | Covers env, DB, logs, model weights, caches |
| .env.example exists | ✅ | Placeholder values only |
| PROJECT_INFO.md exists | ✅ | Job roles and project summary |
| DEMO.md exists | ✅ | Walkthrough with screenshot index |
| Django system check passes | ✅ | `python manage.py check` — 0 issues |
| Ready to upload to GitHub | ✅ | See recommendations below |

## Sensitive Files Scan

The following were **found in the original project** but **NOT copied** to `Github_Portfolio/`:

| File | Risk | Action Taken |
|------|------|--------------|
| `diabetes_system/.env` | Live iFlytek API credentials | Excluded — rotate key if previously exposed |
| `diabetes_system/db.sqlite3` | Local user/prediction data | Excluded |
| `docx/美国Dataset.csv` (11 MB) | Large raw dataset | Excluded — link to Kaggle instead |
| `系统运行包/` (62 files) | Windows deploy duplicate | Excluded |
| Thesis documents (`.docx`, `.pdf`) | Academic-only content | Excluded |
| `__pycache__/`, `*.pyc` | Build artifacts | Excluded |

**Portfolio scan result:** No `.env`, `.db`, `.sqlite`, or `.log` files detected inside `Github_Portfolio/`.

## Recommended Screenshots to Add to README

All 17 screenshots are included. The following are available but not yet embedded in `README.md` (listed in `DEMO.md`):

- `02-首页.png` — Home dashboard
- `04-个体风险预测-预测中.png` — Prediction loading state
- `08-患病核心因素展示-柱状图与表格.png` — Factor weight table
- `12-AI咨询-饮食建议.png` — AI diet advice detail
- `13-AI咨询-糖尿病如何预防.png` — AI prevention Q&A
- `14-满意度反馈表单.png` — Feedback form
- `15-满意度反馈-提交成功.png` — Feedback success

## Recommended Architecture Diagrams

| File | Status | Suggestion |
|------|--------|------------|
| Mermaid diagram in README | ✅ Present | Renders on GitHub |
| `docs/architecture_diagram.jpg` | ✅ Present | Consider adding to README |
| `docs/agent_design.md` | ✅ Present | Detailed module design (Chinese) |
| System deployment diagram | ❌ Missing | Optional: add Docker/deployment diagram |
| Database ER diagram | ❌ Missing | Optional: add Django model relationship diagram |

## Upload Steps

```bash
cd Github_Portfolio
git init
git add .
git commit -m "Initial portfolio release: diabetes risk prediction platform"
git remote add origin https://github.com/<your-username>/<repo-name>.git
git push -u origin main
```

## Post-Upload

- [ ] Add GitHub repo description and topics: `django`, `tensorflow`, `machine-learning`, `healthcare`, `keras`
- [ ] Pin the repository on your GitHub profile
- [ ] Add live demo link if deployed (e.g., Render, Railway)
- [ ] Rotate iFlytek API key if the original `.env` was ever committed elsewhere
