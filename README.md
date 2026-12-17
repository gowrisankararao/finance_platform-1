# Finance Intelligence Platform

A learning project for exploring finance data, budgets, forecasting, and an AI assistant. We will build it in small phases so the first version works before we add enterprise technologies.

## What the current version does

- Loads fictional sample expense transactions from CSV into PostgreSQL.
- Lists and filters expenses through a Python API.
- Calculates total spending and spending by department/category in PostgreSQL.

## Architecture

```mermaid
flowchart LR
  UI[Angular dashboard] --> GW[Node.js and Express API gateway]
  GW --> API[Python analytics API]
  API --> DB[(PostgreSQL application data)]
  GW --> DOC[(MongoDB receipt metadata)]
  API --> AI[AI assistant with approved finance data]
  DB --> ETL[Airflow scheduled workflows]
  ETL --> TRANS[dbt data transformations]
  TRANS --> WH[(Snowflake analytics warehouse)]
  API --> K[Kafka expense and approval events]
  LEG[Java legacy adapter] --> GW
  HYP[Hyperion planning connector] --> ETL
```

The current milestone uses Python, PostgreSQL, and fictional CSV seed data. Snowflake, dbt, Airflow, Kafka, Hyperion, and the Java adapter are added later when the working core is clear. Hyperion and legacy-system work may need company access; sample connectors can be used for a demo.

## Build phases

1. **Working foundation:** Python API, sample data, basic finance summary. Complete.
2. **Application database:** PostgreSQL schema, sample data loading, and API persistence. In progress.
3. **Web application:** Angular dashboard, with Node.js/Express as the web API gateway.
4. **Analytics pipeline:** dbt models and Snowflake warehouse.
5. **Scheduled and live data:** Airflow batch workflows and Kafka events.
6. **Forecasting and AI:** forecasts and a grounded assistant with clear human review.
7. **Enterprise connections:** Java legacy adapter and Hyperion data exchange, using approved access or demo files.
8. **Polish and presentation:** security, documentation, deployment plan, and team demo.

## Technology map

| Technology | Planned responsibility |
|---|---|
| Python | Analytics API, calculations, forecasting, AI orchestration |
| PostgreSQL | Application records: expenses, departments, budgets, approvals |
| Snowflake | Historical and analytical warehouse |
| dbt | Repeatable transformations and finance reporting models |
| Apache Kafka | Expense and approval event stream |
| Apache Airflow | Scheduled imports and data refresh workflows |
| Oracle Hyperion Suite | Budget/planning data exchange, if available |
| MEAN stack | Angular UI, Node/Express gateway, MongoDB only if document storage is useful |
| Legacy Java frameworks | Adapter to an existing Java finance system |
| AI-native frameworks | Assistant and document understanding, introduced after reliable data exists |
| AI strategy | Use-case selection, quality measures, privacy, and human review |

## Run the first milestone

From this folder, copy `.env.example` to `.env` and set your local PostgreSQL password in `.env`. Then install requirements, initialize the database, and start the API:

```bash
python -m pip install -r backend/requirements.txt
python -m backend.app.init_db
python -m uvicorn backend.app.main:app
```

On Windows PowerShell, use `\.venv\Scripts\python.exe` instead of `python` if you are not activating the virtual environment. Do not put `.env` in Git or share its password.

Open `http://127.0.0.1:8000/docs` to try the API, or `http://127.0.0.1:8000/api/v1/summary` to see the finance summary.
