# SNCF Data Pipeline — Railway Network Analysis

## Overview

This project implements an end-to-end data engineering pipeline for the French railway network using SNCF open datasets. Data in this project is focused on the regularity rate for regional, national and international network.

The pipeline follows a **Bronze / Silver / Gold Architecture** and is designed to be:

* Simple and reproducible locally
* Portable to AWS (S3 + RDS)
* Orchestrated without heavy tools (no Airflow, no Glue)

Unlike many data pipelines, this project deliberately avoids PySpark and Glue, and instead focuses on a **lightweight, Python-first approach using Polars**.

---

## Architecture

The pipeline is structured into 3 layers:

### 🥉 Bronze — Raw Data

* Source: SNCF open data (in format Parquet)
* Stored as-is
* No transformation applied
* Data validation (schema, types, null checks)
* Storage:

  * Local filesystem (`data/bronze/`)
  * OR S3 bucket
  ```python
    # local
    data/bronze/date=YYYY-MM-DD/file.parquet
    # S3
    s3://bucket/bronze/date=YYYY-MM-DD/file.parquet
    ```

---

### 🥈 Silver — Cleaned Data

* Type normalization
* Column selection and cleaning
* Optional transformations for consistency

---

### 🥇 Gold — Business Data

* Time dimensions and performance metrics added 
* Aggregated datasets ready for analysis
* Exported to **RDS PostgreSQL** or **local**

---

## Tech Stack

* **Python**
* **Polars** (data processing)
* **SQLAlchemy** (database write)
* **Makefile** (simplified CLI for orchestration)
* **Terraform** (cloud infra building)
* **S3** (data lakehouse for parquet files)
* **RDS Postgres** 

---

## Project Structure

```
sncf-data-pipeline/
│
├── src/
│   ├── bronze/
|   |   ├── bronze_validator.py # validator before transformation in Silver Layer
|   |   └── source_schema.json # original schema in JSON format from sncf.data.com
│   ├── silver/
|   |   ├── silver_transformation.py
|   |   └── silver_join.py
│   └── gold/
|   |   ├── gold_transformation.py
|   |   └── gold_to_sql.py
|   └── pipeline.py
|
├── ingestion/
│   ├──  add_metadata.py 
│   ├──read_files.py # read parquet files from local directory 'data/' or s3 bucket
|   ├── write_files.py # write parquet files into local directory or s3 bucket 
|   └── upload_files_to_s3.py # upload bronze files to S3 bucket
│
├── data/
│   ├── bronze/date=YYYY-MM-DD
│       └── metadata
│   ├── silver/date=YYYY-MM-DD
│       └── metadata
│   └── gold/date=YYYY-MM-DD
│       └── metadata
│
├── terraform/aws
|   ├── main.tf
|   ├── variables.tf
|   ├── terraform.tfvars
|   └── output.tf
|
├── Makefile
├── poetry.lock
├── pyproject.toml
└── README.md
```

---

## Pipeline Orchestration

The pipeline is executed through a **single Python entry point**:

```bash
poetry run python -m src.pipeline
```

To simplify usage and avoid long commands, a **Makefile** is used as a lightweight orchestration layer.

---

### Main Commands

#### Run the full pipeline (local storage)

```bash
make pipeline
```

* Uses local filesystem (`data/`)
* Automatically injects the PostgreSQL connection
* Runs the full Bronze → Silver → Gold pipeline

---

#### Run the pipeline with S3 storage

```bash
make upload_raw_to_s3
make pipeline STORAGE=s3
```

Step-by-step:

1. Upload raw (Bronze) data to S3
2. Run the pipeline using S3 instead of local storage

---

### Parameters

The Makefile supports configurable variables:

* `DATE` → data snapshot date
* `STORAGE` → `local` or `s3`
* `IF_EXISTS` → database write behavior (`fail`, `skip`, `replace`, etc.)

Example:

```bash
make pipeline STORAGE=s3 DATE=2026-03-31
```

---

### Database Configuration

The PostgreSQL connection is built dynamically using Terraform outputs:

* host
* port
* database name
* username
* password

These values are combined into a `DATABASE_URL` and passed to the pipeline at runtime.

---

## Data Flow

```
Raw Data → Bronze → Silver → Gold → PostgreSQL (RDS)
```

* Bronze: ingestion only
* Silver: validation + transformation
* Gold: aggregation + SQL loading

---

## Database Loading

Gold datasets are written to PostgreSQL using SQLAlchemy.

Example logic:

* Convert complex types (e.g. pl.List() → JSON)
* Create/replace tables
* Load data into RDS

---

## Example SQL queries (PostgreSQL via DBeaver)

The following examples illustrate how the Gold layer can be queried using SQL after loading the data into PostgreSQL (RDS).
All queries were executed using DBeaver connected to the database.

![TER regularity rate query](images/image.png)
![Frequentation query](images/image-1.png)
![TGV international regularity rate query](images/image-2.png)

---

## Possible Improvements

* Add incremental processing
* Add dashboard (Streamlit)
* Add CI/CD pipeline

---

## Conclusion

This project demonstrates how to build a **clean, modular, and production-inspired data pipeline** without relying on heavy distributed systems.

It emphasizes:

* Clear data layering
* Maintainable Python code
* Practical orchestration
* Cloud portability

---
