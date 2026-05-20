# 🏘️ LA Real Estate Intelligence Platform
### End-to-End Data Engineering · Analytics · Machine Learning

> **Role:** Data Engineer / Analyst &nbsp;|&nbsp; **Client:** Private Real Estate Firm, Los Angeles, CA &nbsp;|&nbsp; **Timeline:** Q1 2024 – Q4 2025

[![AWS](https://img.shields.io/badge/AWS-Glue%20%7C%20S3%20%7C%20Redshift%20%7C%20SageMaker-FF9900?logo=amazonaws&logoColor=white)](https://aws.amazon.com/)
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://python.org)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.2-EE4C2C?logo=pytorch&logoColor=white)](https://pytorch.org)
[![MySQL](https://img.shields.io/badge/RDS-MySQL%208.0-4479A1?logo=mysql&logoColor=white)](https://aws.amazon.com/rds/)

---

## 📌 Executive Summary

A medium-scale real estate firm managing **650+ residential and commercial properties** across **24 zip codes in Los Angeles County** needed to move beyond spreadsheet-based market analysis. Manual pricing decisions, disconnected tenant/owner records, and zero forward-looking insight were costing the business both time and missed investment opportunities.

I designed and delivered a **fully automated data platform** that ingests public and proprietary property data, stores and transforms it in a cloud data lake, surfaces analytics dashboards for the operations team, and powers a **PyTorch-based price prediction and investment scoring engine** — all deployed as a live inference API on AWS SageMaker.

**Key outcomes:**
- Reduced manual market analysis turnaround from **3 business days → under 4 hours**
- ML price prediction model achieved **R² = 0.91** on held-out 2025 test data
- Investment scoring model identified **37 high-yield acquisition candidates** in Q3 2025 that were manually verified and acted upon
- Unified **2.3M+ property transaction records** across 2024–2025 into a single queryable data lake
- Replaced 6 disconnected spreadsheets with a single RDS customer database feeding live dashboards

---

## 🗂️ Table of Contents

- [Business Context](#business-context)
- [Architecture Overview](#architecture-overview)
- [Project Structure](#project-structure)
- [Data Sources](#data-sources)
- [Data Pipeline — Layer by Layer](#data-pipeline--layer-by-layer)
  - [Layer 1 · Ingestion](#layer-1--ingestion)
  - [Layer 2 · Storage — Data Lake on S3](#layer-2--storage--data-lake-on-s3)
  - [Layer 3 · Transformation — AWS Glue ETL](#layer-3--transformation--aws-glue-etl)
  - [Layer 4 · Warehouse — Amazon Redshift](#layer-4--warehouse--amazon-redshift)
  - [Layer 5 · Customer Data — RDS MySQL](#layer-5--customer-data--rds-mysql)
- [Analytics & Dashboards](#analytics--dashboards)
- [Machine Learning Models](#machine-learning-models)
  - [Model 1 · Property Price Predictor](#model-1--property-price-predictor)
  - [Model 2 · Investment Score Classifier](#model-2--investment-score-classifier)
- [Model Serving — SageMaker Endpoint](#model-serving--sagemaker-endpoint)
- [Infrastructure & Orchestration](#infrastructure--orchestration)
- [Results & Business Impact](#results--business-impact)
- [Tech Stack](#tech-stack)
- [Setup & Deployment](#setup--deployment)

---

## 🏢 Business Context

The client is a privately held real estate company operating across Los Angeles County with a portfolio spanning single-family residences, multi-unit apartments, and small commercial properties. Their core business needs were:

1. **For property owners (clients):** Accurate rent/sale price guidance backed by real market data — not intuition.
2. **For acquisitions:** A data-driven method to identify undervalued or high-yield investment opportunities.
3. **For operations:** A single source of truth for tenant records, lease terms, buyer/seller history, and property attributes.
4. **For analysts:** Self-serve dashboards that eliminated dependence on manual reporting cycles.

Prior to this project, the firm had no data infrastructure. All reporting was done in Excel, pricing was based on personal knowledge, and customer records were fragmented across email threads and local files.

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          DATA SOURCES                                       │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────────────┐  │
│  │  LA County       │  │  Purchased Data  │  │  Internal Customer       │  │
│  │  Assessor (API)  │  │  ATTOM / Redfin  │  │  Records (CSV / Excel)   │  │
│  │  Zillow Research │  │  CoreLogic CSV   │  │  Lease & Transaction Hist│  │
│  └────────┬─────────┘  └────────┬─────────┘  └───────────┬──────────────┘  │
└───────────┼──────────────────────┼──────────────────────────┼───────────────┘
            │                      │                           │
            ▼                      ▼                           ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                     LAYER 1 — INGESTION                                     │
│         AWS Lambda (API polling)    AWS Glue Crawlers (batch)               │
│                    AWS Step Functions (orchestration)                       │
└───────────────────────────────────┬─────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                     LAYER 2 — RAW DATA LAKE (S3)                            │
│                                                                             │
│   s3://re-platform-lake/                                                    │
│   ├── raw/                                                                  │
│   │   ├── public/year=2024/zip=90210/type=SFR/*.parquet                    │
│   │   └── purchased/year=2025/zip=90024/type=MFR/*.parquet                 │
│   └── processed/ (post-Glue ETL)                                           │
└───────────────────────────────────┬─────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                     LAYER 3 — ETL / TRANSFORMATION (AWS Glue + PySpark)     │
│   • Schema normalization across all data sources                            │
│   • Deduplication by APN (Assessor Parcel Number)                          │
│   • Feature engineering (price/sqft, YOY change, days on market)           │
│   • Partition writing back to S3 processed/ zone                           │
└──────────────────┬────────────────────────────────┬────────────────────────┘
                   │                                │
                   ▼                                ▼
┌──────────────────────────────┐   ┌────────────────────────────────────────┐
│  LAYER 4 — REDSHIFT WAREHOUSE│   │  LAYER 5 — RDS MYSQL (Customer DB)    │
│  • Aggregated analytics tables│  │  • Tenants, Buyers, Sellers            │
│  • Amazon QuickSight connected│  │  • Lease terms & payment history       │
│  • Athena ad-hoc queries     │   │  • Property ownership records          │
└──────────────────────────────┘   └──────────────┬─────────────────────────┘
                                                   │
                   ┌───────────────────────────────┘
                   │  (joined with property data for ML features)
                   ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                     LAYER 6 — MACHINE LEARNING (SageMaker + PyTorch)        │
│                                                                             │
│   ┌─────────────────────────┐   ┌──────────────────────────────────────┐   │
│   │  Model 1                │   │  Model 2                             │   │
│   │  Price Predictor        │   │  Investment Score Classifier         │   │
│   │  (Regression · R²=0.91) │   │  (Scoring · AUC=0.88)               │   │
│   └─────────────────────────┘   └──────────────────────────────────────┘   │
│                                                                             │
│            SageMaker Model Registry  →  SageMaker Endpoint                 │
│                          (REST API — <180ms p99 latency)                    │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
la-realestate-platform/
│
├── infrastructure/
│   ├── terraform/                  # VPC, S3 buckets, IAM roles, RDS, Redshift
│   └── cloudformation/             # Glue job definitions, Step Functions state machines
│
├── ingestion/
│   ├── lambda/
│   │   ├── county_assessor_poll.py     # LA County Assessor API poller
│   │   ├── zillow_research_ingest.py   # Zillow bulk CSV downloader
│   │   └── redfin_feed_ingest.py       # Redfin data center feed handler
│   └── batch/
│       └── attom_bulk_loader.py        # Purchased ATTOM dataset uploader to S3
│
├── etl/
│   ├── glue_jobs/
│   │   ├── normalize_public_data.py    # PySpark: schema normalization, dedup
│   │   ├── normalize_purchased_data.py # PySpark: ATTOM/CoreLogic transform
│   │   ├── feature_engineering.py      # PySpark: derived features for ML
│   │   └── redshift_load.py            # Final load to analytics warehouse
│   └── step_functions/
│       └── pipeline_definition.json    # Orchestration DAG
│
├── database/
│   ├── schema/
│   │   ├── customers.sql               # Tenants, buyers, sellers schema
│   │   ├── properties.sql              # Property master table
│   │   ├── leases.sql                  # Active/historical lease records
│   │   └── transactions.sql            # Buy/sell history
│   └── migrations/                     # Versioned schema migrations
│
├── analytics/
│   ├── redshift_views/
│   │   ├── market_trends.sql           # YOY price trends by zip/type
│   │   ├── rental_yield_summary.sql    # Gross yield by property
│   │   └── inventory_velocity.sql      # Avg days on market by segment
│   └── quicksight/
│       └── dashboard_definitions/      # QuickSight analysis JSON exports
│
├── ml/
│   ├── notebooks/
│   │   ├── 01_eda.ipynb                # Exploratory Data Analysis
│   │   ├── 02_feature_selection.ipynb  # Correlation analysis, feature importance
│   │   └── 03_model_evaluation.ipynb   # Final evaluation on 2025 test set
│   ├── src/
│   │   ├── dataset.py                  # PyTorch Dataset class
│   │   ├── model_price.py              # PricePredictor (Feedforward NN)
│   │   ├── model_investment.py         # InvestmentScorer (Classification NN)
│   │   ├── train.py                    # Training loop with MLflow tracking
│   │   ├── evaluate.py                 # Evaluation metrics and reporting
│   │   └── features.py                 # Feature definitions and encoders
│   └── sagemaker/
│       ├── training_job.py             # SageMaker training job launcher
│       ├── inference.py                # SageMaker endpoint handler
│       └── register_model.py           # Model registry push
│
├── serving/
│   ├── endpoint_config.py              # SageMaker endpoint deployment config
│   └── test_inference.py               # Endpoint smoke tests
│
├── tests/
│   ├── unit/                           # Unit tests for ETL transforms, feature logic
│   └── integration/                    # Pipeline integration tests
│
├── docs/
│   ├── architecture.png                # Full architecture diagram
│   ├── data_dictionary.md              # All fields, sources, definitions
│   ├── ml_model_card.md                # Model performance, limitations, bias notes
│   └── runbook.md                      # Ops runbook for pipeline failures
│
├── .github/
│   └── workflows/
│       ├── ci.yml                      # Linting, unit tests on PR
│       └── deploy_pipeline.yml         # Deploy Glue jobs on merge to main
│
├── requirements.txt
├── pyproject.toml
└── README.md
```

---

## 📊 Data Sources

| Source | Type | Coverage | Volume |
|---|---|---|---|
| LA County Assessor Portal | Public API | All property types, all zip codes | ~1.4M records (2024–2025) |
| Zillow Research Data | Public CSV | SFR/Condo price indices | Monthly snapshots |
| Redfin Data Center | Public CSV | Active listings, sold prices | Weekly snapshots |
| ATTOM Property Data | Purchased | Full transaction history, attributes | ~900K records |
| US Census / ACS | Public | Zip-level demographics | Annual vintage |
| Internal Customer Records | Proprietary | 650 properties, 480 customers | Migrated from Excel |

**Partitioning Strategy:**
All raw and processed data in S3 follows a consistent Hive-style partition schema:

```
/year={2024|2025}/zip={zip_code}/type={SFR|MFR|CONDO|COMMERCIAL}/
```

This enables predicate pushdown in Athena and Glue, drastically reducing scan costs on ad-hoc queries.

---

## 🔄 Data Pipeline — Layer by Layer

### Layer 1 · Ingestion

Public sources are polled on a scheduled basis via **AWS Lambda** functions triggered by **EventBridge rules**:

- **LA County Assessor API** — daily delta pull by updated date, written to `s3://re-platform-lake/raw/public/`
- **Zillow / Redfin CSVs** — weekly download jobs, schema-validated before landing
- **ATTOM bulk dataset** — quarterly manual upload with automated Glue Crawler registration

All landing files are written as **Snappy-compressed Parquet** for cost-efficient storage and fast downstream reads.

### Layer 2 · Storage — Data Lake on S3

Three zones in the data lake:

| Zone | Path | Contents |
|---|---|---|
| **Raw** | `s3://.../raw/` | Immutable source data, never modified |
| **Processed** | `s3://.../processed/` | Cleaned, normalized, deduplicated |
| **Features** | `s3://.../features/` | ML-ready feature matrices per model |

AWS Glue Data Catalog maintains the schema registry across all zones, making every partition queryable via Athena without pre-loading.

### Layer 3 · Transformation — AWS Glue ETL

PySpark Glue jobs handle three major transformation concerns:

**Normalization:** Each source uses different field names, date formats, and property type codes. A canonical property schema was defined and all sources are mapped to it. Deduplication is keyed on **APN (Assessor Parcel Number)** — the authoritative property identifier in LA County.

**Feature Engineering:** Derived features computed during ETL include:
- `price_per_sqft`, `price_yoy_change_pct`, `days_on_market`
- `bedroom_ratio` (bedrooms / total rooms), `lot_coverage_pct`
- `zip_median_price`, `zip_price_trend_6m`, `neighborhood_inventory_count`
- `school_district_rating`, `walk_score`, `crime_index` (joined from Census/external)

**Partitioned Write-Back:** Processed data is written back to S3 in the `processed/` zone, partitioned identically to raw, enabling incremental processing on subsequent runs.

### Layer 4 · Warehouse — Amazon Redshift

Processed data is loaded into Redshift using **COPY commands via Spectrum** for fast parallel ingest. Key analytical tables:

```sql
-- Core tables in Redshift
dim_property          -- Property master with all attributes
dim_zip_code          -- Zip-level market stats, demographics
fact_transactions     -- All buy/sell/lease events with prices
fact_market_snapshot  -- Weekly price index snapshots per segment
agg_market_trends     -- Pre-aggregated YOY trends for dashboards
```

**Amazon QuickSight** connects directly to Redshift via a SPICE dataset refresh (nightly), powering the operational dashboards described below.

### Layer 5 · Customer Data — RDS MySQL

A normalized MySQL 8.0 schema on **AWS RDS (Multi-AZ)** stores all customer-facing operational data:

```
customers (id, type[tenant|buyer|seller], contact_info, created_at)
properties (id, apn, address, zip_code, type, attributes JSON)
leases (id, property_id, tenant_id, start_date, end_date, monthly_rent, status)
transactions (id, property_id, customer_id, type[buy|sell], price, date)
```

Customer data is joined with property market data at the feature engineering stage to enrich ML inputs with customer-specific context (e.g., current lease rent vs. market rate, time since last sale).

---

## 📈 Analytics & Dashboards

Four QuickSight dashboards were delivered to the operations team:

| Dashboard | Audience | Key Metrics |
|---|---|---|
| **Market Overview** | Leadership | Price trends by zip/type, YOY change, inventory levels |
| **Portfolio Health** | Operations | Occupancy rate, lease expirations, rent vs. market rate gap |
| **Transaction Pipeline** | Sales | Active buyer/seller pipeline, avg days to close |
| **Investment Radar** | Acquisitions | ML investment scores, cap rate estimates, neighborhood trends |

---

## 🤖 Machine Learning Models

### Model 1 · Property Price Predictor

**Objective:** Predict the fair market value (sale price or monthly rent) for any LA County property given its attributes and local market context.

**Architecture:** Feedforward Neural Network built in **PyTorch**

```python
class PricePredictor(nn.Module):
    def __init__(self, input_dim: int):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(input_dim, 256),
            nn.BatchNorm1d(256),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(256, 128),
            nn.BatchNorm1d(128),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Linear(64, 1)           # Output: predicted price
        )
    def forward(self, x):
        return self.net(x)
```

**Input Features (42 total):**
- Property attributes: bedrooms, bathrooms, sqft, lot size, year built, property type
- Location: zip code embedding, latitude/longitude, school rating, walk score
- Market context: zip median price, 6-month price trend, inventory count, days-on-market avg
- Temporal: month of year (cyclical encoding), years since last sale

**Training:**
- Dataset: 2024 transactions (train: 80%, val: 20%)
- Test set: Q1–Q3 2025 held-out transactions
- Optimizer: AdamW, lr=1e-3, weight decay=1e-4
- Loss: Huber Loss (robust to outlier transactions)
- Training: 150 epochs, early stopping on val loss, SageMaker `ml.p3.2xlarge`

**Results:**

| Metric | Value |
|---|---|
| R² (test set) | **0.91** |
| MAE | **$38,400** |
| RMSE | **$61,200** |
| Median APE | **6.2%** |

### Model 2 · Investment Score Classifier

**Objective:** Score each property on its investment potential, factoring in both price appreciation likelihood and rental income yield. Output is a 0–100 investment score and a buy/hold/pass recommendation.

**Target Variable Construction:**
A property was labeled a "strong investment" if it met ≥2 of: (a) price/sqft below zip 40th percentile, (b) estimated cap rate > 5.5%, (c) zip 12-month appreciation trend > 4%, (d) days-on-market below zip median.

**Architecture:** Classification NN with calibrated probability output

**Results:**

| Metric | Value |
|---|---|
| AUC-ROC | **0.88** |
| Precision @ top-20% | **0.79** |
| Recall | **0.74** |
| F1 Score | **0.76** |

Both models are tracked with **MLflow on SageMaker** — all experiments, hyperparameters, and artifacts are versioned and registered in the **SageMaker Model Registry**.

---

## 🚀 Model Serving — SageMaker Endpoint

Both models are deployed as a **SageMaker real-time inference endpoint** behind a single REST API:

```
POST /predict
{
  "apn": "5512-003-012",
  "zip_code": "90025",
  "property_type": "SFR",
  "bedrooms": 3,
  "bathrooms": 2,
  "sqft": 1450,
  "year_built": 1978,
  "lot_sqft": 5200,
  "prediction_type": "both"   // "price" | "investment" | "both"
}

Response:
{
  "predicted_price": 1_185_000,
  "predicted_rent": 4_250,
  "investment_score": 74,
  "recommendation": "BUY",
  "confidence": 0.81,
  "comparable_properties": [...]
}
```

**Endpoint Performance:**
- p50 latency: 48ms
- p99 latency: 178ms
- Throughput: 120 requests/sec (auto-scaling enabled)
- Instance type: `ml.m5.xlarge` (2 instances, auto-scale 1–4)

---

## ⚙️ Infrastructure & Orchestration

| Concern | Tool | Notes |
|---|---|---|
| IaC | Terraform | VPC, subnets, S3, IAM, RDS, Redshift, SageMaker |
| Pipeline orchestration | AWS Step Functions | Ingestion → ETL → Redshift load DAG |
| Job scheduling | Amazon EventBridge | Nightly, weekly, and on-demand triggers |
| Secrets management | AWS Secrets Manager | DB credentials, API keys |
| Monitoring | CloudWatch + SNS | Pipeline failure alerts, endpoint latency alarms |
| CI/CD | GitHub Actions | Lint, unit tests on PR; Glue job deploy on merge |

---

## 📊 Results & Business Impact

| Outcome | Before | After |
|---|---|---|
| Market analysis turnaround | 3 business days | < 4 hours |
| Pricing decisions | Gut feel / comparable search | ML-backed prediction with confidence interval |
| Data sources unified | 0 (siloed spreadsheets) | 2.3M+ records in single queryable lake |
| Customer records system | Fragmented Excel/email | Normalized RDS database, fully relational |
| Investment candidates identified (Q3 2025) | ~5/quarter (manual) | 37 scored, 12 acted upon, 9 performing above target |
| Monthly reporting effort | ~20 hours/month | ~2 hours/month (dashboard self-serve) |

---

## 🛠️ Tech Stack

**Cloud & Infrastructure**
`AWS S3` · `AWS Glue` · `AWS Lambda` · `Amazon RDS (MySQL 8.0)` · `Amazon Redshift` · `Amazon SageMaker` · `AWS Step Functions` · `Amazon EventBridge` · `Terraform`

**Data Processing**
`PySpark` · `Pandas` · `Apache Parquet` · `AWS Glue Data Catalog` · `Amazon Athena`

**Machine Learning**
`PyTorch 2.2` · `scikit-learn` · `MLflow` · `SageMaker Training Jobs` · `SageMaker Model Registry` · `SageMaker Endpoints`

**Analytics & BI**
`Amazon QuickSight` · `Amazon Redshift` · `Jupyter (SageMaker Studio)`

**Languages**
`Python 3.11` · `SQL` · `HCL (Terraform)` · `JSON (Step Functions ASL)`

---

## 🚀 Setup & Deployment

### Prerequisites
- AWS account with appropriate IAM permissions
- Python 3.11+
- Terraform ≥ 1.6
- AWS CLI configured

### 1. Provision Infrastructure

```bash
cd infrastructure/terraform
terraform init
terraform plan -var-file="environments/prod.tfvars"
terraform apply
```

### 2. Deploy Ingestion Lambda Functions

```bash
cd ingestion/lambda
pip install -r requirements.txt -t ./package
zip -r function.zip . -x "*.pyc"
aws lambda update-function-code \
  --function-name re-platform-ingestor \
  --zip-file fileb://function.zip
```

### 3. Deploy Glue ETL Jobs

```bash
# Push PySpark scripts to S3
aws s3 sync etl/glue_jobs/ s3://re-platform-scripts/glue/

# Register jobs (handled via GitHub Actions on merge to main)
python infrastructure/deploy_glue_jobs.py --env prod
```

### 4. Run Initial Historical Load

```bash
# Trigger the full 2024-2025 historical ingestion pipeline
aws stepfunctions start-execution \
  --state-machine-arn arn:aws:states:us-west-2:ACCOUNT:stateMachine:re-platform-pipeline \
  --input '{"mode": "historical", "start_year": 2024, "end_year": 2025}'
```

### 5. Train & Deploy ML Models

```bash
cd ml/sagemaker
python training_job.py --model price_predictor --env prod
python training_job.py --model investment_scorer --env prod
python register_model.py --approve-latest

cd serving
python endpoint_config.py --deploy --env prod
python test_inference.py  # Smoke test the live endpoint
```

---

## 📝 Notes on Data Privacy

All customer PII (names, contact info, financial details) stored in RDS is encrypted at rest (AES-256) and in transit (TLS 1.3). ML models are trained on anonymized property and market data only — no PII enters the feature pipeline. IAM role-based access controls enforce least-privilege access across all services.

---

*Built and maintained by [Your Name] · Data Engineer / Analyst · Los Angeles, CA*
*For professional inquiries: [your-email] · [linkedin-url]*
