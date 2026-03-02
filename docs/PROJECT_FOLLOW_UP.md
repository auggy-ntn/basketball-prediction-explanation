# Personal Project Follow Up Document

## 1. Objectives

**Primary objective:** Predict basketball game outcomes (win/loss) using team and opponent features — ratings, rolling averages, and matchup statistics — sourced from the official NBA API.

**Secondary objective:** Apply explainability techniques (SHAP, LIME) to move beyond prediction and understand *what drives wins*. The goal is not just accuracy, but interpretable insights into game dynamics.

**Engineering objective:** Build a fully reproducible ML pipeline with data versioning (DVC), experiment tracking (MLflow), and an interactive Streamlit dashboard — following production-grade practices even as a solo project.

## 2. Planning

| Phase | Description | Status |
|-------|-------------|--------|
| **Phase 1 — Infrastructure** | Project scaffolding: DVC pipelines, CI/CD (GitHub Actions), MLflow/Databricks setup, OVH S3 storage, linting (Ruff), pre-commit hooks, onboarding documentation | Done |
| **Phase 2 — Data ingestion** | Collect raw basketball data from the NBA API (`stats.nba.com`) into `data/bronze/` — game schedules, box scores, team standings | TODO |
| **Phase 3 — Data cleaning** | Implement `bronze_to_silver.py`: standardize team names, parse dates, handle missing values, convert to Parquet | TODO |
| **Phase 4 — Feature engineering** | Implement `silver_to_gold.py`: Elo ratings, rolling win %, points scored/allowed averages, home/away splits, opponent strength metrics | TODO |
| **Phase 5 — Model training** | Implement `train_models.py`: XGBoost and logistic regression with Optuna hyperparameter optimization, MLflow experiment logging | TODO |
| **Phase 6 — Explainability** | SHAP and LIME analysis on the trained model — global feature importance, local prediction explanations | TODO |
| **Phase 7 — Dashboard** | Streamlit app for interactive predictions, feature importance visualization, and game analysis | TODO |

## 3. Methodology

### Data Architecture — Bronze / Silver / Gold

The project uses a **medallion data architecture** (inspired by Databricks lakehouse patterns):

- **Bronze:** Raw, immutable data from the NBA API. Never modified after ingestion.
- **Silver:** Cleaned and validated data — standardized team abbreviations, parsed dates, Parquet format, missing values handled.
- **Gold:** Feature-engineered, model-ready datasets — team ratings, rolling averages, matchup features.

This separation ensures auditability (raw data preserved), reprocessing capability (re-run silver/gold from bronze), and clear separation of concerns.

### Pipeline Orchestration

DVC (Data Version Control) manages the full pipeline:
- Stages defined in `dvc.yaml` (bronze_to_silver → silver_to_gold → train_models)
- Parameters tracked in `params.yaml` — tunable without code changes
- `dvc repro` rebuilds only what changed, ensuring reproducibility
- Data stored on OVH Object Storage (S3-compatible), code on GitHub

### Experiment Tracking

MLflow with a Databricks backend provides centralized experiment tracking:
- All model runs logged with parameters, metrics, and artifacts
- Enables comparison across experiments (different models, hyperparameters)
- Model registry for versioning trained models

### Modeling Approach

- **Task:** Binary classification (win/loss prediction)
- **Models:** XGBoost (gradient boosting) and logistic regression as baseline
- **Hyperparameter optimization:** Optuna (Bayesian search) over defined grids
- **Evaluation:** Train/test split with standard classification metrics

### Explainability

Post-hoc model interpretation using:
- **SHAP:** Global feature importance (which features matter most across all games) and local explanations (why a specific game was predicted as a win/loss)
- **LIME:** Individual prediction explanations for validation and complementary perspective

## 4. Sources of Information

### Data Source

- **NBA API (`stats.nba.com`):** Official NBA statistics — game schedules, box scores, team standings, and historical records

### Technical References

- DVC documentation — pipeline orchestration and data versioning
- MLflow documentation — experiment tracking and model registry
- SHAP (Lundberg & Lee, 2017) — SHapley Additive exPlanations
- LIME (Ribeiro et al., 2016) — Local Interpretable Model-agnostic Explanations
- XGBoost (Chen & Guestrin, 2016) — gradient boosting framework
- Optuna (Akiba et al., 2019) — hyperparameter optimization framework

### Domain Knowledge

- Basketball analytics: Elo rating systems, rolling performance metrics, home court advantage
- Sports prediction literature and feature engineering best practices

## 5. Skills Developed

| Category | Skills |
|----------|--------|
| **MLOps / Data Engineering** | DVC pipeline design, data versioning, bronze/silver/gold data architecture, S3-compatible cloud storage (OVH) |
| **Experiment Tracking** | MLflow with Databricks backend, parameter logging, model registry, experiment comparison |
| **Machine Learning** | XGBoost classification, logistic regression baseline, Optuna hyperparameter tuning, train/test evaluation |
| **Explainability (XAI)** | SHAP values (global + local), LIME explanations, feature importance interpretation |
| **Software Engineering** | Python project structure, centralized configuration, pre-commit hooks, CI/CD (GitHub Actions), code linting (Ruff) |
| **Data Visualization** | Streamlit dashboard development, Matplotlib/Seaborn plotting |
| **DevOps** | Environment management (uv), reproducible builds, credential management, documentation-driven development |

## 6. Tools Used

| Tool | Purpose |
|------|---------|
| **Python 3.13** | Core programming language |
| **uv** | Fast package and environment management |
| **DVC** | Data versioning and pipeline orchestration |
| **MLflow** (Databricks backend) | Experiment tracking and model registry |
| **XGBoost** | Gradient boosting classifier |
| **scikit-learn** | ML utilities and logistic regression |
| **Optuna** | Bayesian hyperparameter optimization |
| **SHAP** | Model explainability (Shapley values) |
| **Streamlit** | Interactive prediction dashboard |
| **pandas** | Data manipulation and analysis |
| **Matplotlib / Seaborn** | Data visualization |
| **Ruff** | Python linting and formatting |
| **pre-commit** | Automated code quality hooks |
| **GitHub Actions** | Continuous integration |
| **OVH Object Storage** | S3-compatible data storage for DVC |
| **Loguru** | Structured logging |
| **Git / GitHub** | Version control and collaboration |

## 7. Issues and Solutions

| Issue | Solution |
|-------|----------|
| **Data reproducibility** | DVC with OVH S3 remote — pipeline outputs are versioned and can be reproduced from raw data with `dvc repro` |
| **Experiment sprawl** | MLflow on shared Databricks workspace — centralized logging with parameter/metric comparison |
| **Code quality consistency** | Pre-commit hooks (Ruff linting + formatting, nbstripout, file checks) enforced locally and in CI |
| **Path hardcoding fragility** | Centralized `constants/paths.py` — all paths defined in one place, imported everywhere |
| **Parameter management** | `params.yaml` tracked by DVC — modify parameters without touching code, override via `--set-param` for experiments |
| **Onboarding and documentation** | Comprehensive docs (`SETUP.md`, `DVC_WORKFLOW.md`, `PROJECT_OWNER_CHECKLIST.md`) — even as a solo project, for reproducibility and best practice |

## 8. Additional Dimensions

### Architecture Decisions

- **Why bronze/silver/gold over a flat structure?** Auditability (raw data is preserved), reprocessing (re-run any stage), and clear separation of concerns. This is a standard pattern in data engineering that scales well.
- **Why DVC over just Git?** Git is inefficient for large binary files (datasets, models). DVC tracks metadata in Git and stores actual data in cloud storage — best of both worlds.
- **Why MLflow on Databricks?** Centralized tracking with a managed backend — no need to self-host an MLflow server. Free tier is sufficient for this project.

### Current State and Next Steps

The project infrastructure is fully built. The immediate next steps are:
1. Data ingestion from the NBA API into bronze
2. Implementing the data cleaning and feature engineering pipelines
3. Training and evaluating models
4. Generating SHAP/LIME explanations
5. Building the Streamlit dashboard

### Potential Extensions

- Real-time game predictions during the season
- Player-level features (injuries, minutes played, performance trends)
- Betting odds integration for expected value analysis
- Season-over-season trend analysis
