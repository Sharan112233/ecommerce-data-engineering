# E-Commerce Data Engineering Pipeline

An end-to-end data engineering project that builds an automated ETL pipeline using Python, PostgreSQL and dbt. The project follows the Medallion Architecture (Bronze, Silver and Gold) to ingest, clean, transform and model e-commerce data for analytical purposes.

## Project Overview

This project demonstrates how raw e-commerce CSV data can be transformed into structured, analytics-ready datasets using a modular data engineering workflow.

The pipeline uses Python for data ingestion and orchestration, PostgreSQL for data storage, and dbt for data transformation and quality testing.

### Key Highlights

- End-to-end ETL pipeline using Python and PostgreSQL.
- Medallion Architecture: Bronze, Silver and Gold.
- Automated data ingestion from CSV files.
- Data cleaning and transformation using dbt.
- Dimensional data modelling.
- Incremental loading for the fact orders model.
- Data quality testing using dbt.
- Python-based pipeline orchestration.
- Automated weekly execution using Windows Task Scheduler.
- Logging and error handling.

## Architecture
![E-Commerce Data Engineering Architecture](docs/architecture/ecommerce-data-engineering-architecture.png)

```text
              SOURCE DATA
             (5 CSV Files)
                   |
                   v
          PYTHON DATA INGESTION
                   |
                   v
          +------------------+
          |   BRONZE LAYER   |
          |  Raw PostgreSQL  |
          +------------------+
                   |
                   v
          +------------------+
          |   SILVER LAYER   |
          |   dbt Models     |
          | Cleaning &       |
          | Standardization  |
          +------------------+
                   |
                   v
          +------------------+
          |    GOLD LAYER    |
          | Dimensional      |
          | Data Modelling   |
          +------------------+
                   |
                   v
          DATA QUALITY TESTS
                   |
                   v
          ANALYTICS-READY DATA
```

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data ingestion and orchestration |
| Pandas | CSV processing |
| PostgreSQL | Relational database |
| SQL | Data transformation and querying |
| dbt Core | Data modelling and testing |
| SQLAlchemy | Database connectivity |
| psycopg2 | PostgreSQL adapter |
| python-dotenv | Environment variable management |
| Windows Task Scheduler | Automated execution |
| Git & GitHub | Version control |

## Dataset Information

The project uses five CSV datasets containing 1,860 records.

| Dataset | Records |
|---|---:|
| Categories | 10 |
| Customers | 250 |
| Orders | 600 |
| Payments | 600 |
| Products | 400 |
| **Total** | **1,860** |

## Medallion Architecture

### 1. Bronze Layer

The Bronze layer stores raw source data in PostgreSQL.

**Schema:** `bronze`

Tables:
- categories
- customers
- orders
- payments
- products

Python and Pandas are used to read CSV files and load them into PostgreSQL.

The ingestion process refreshes existing tables while preserving their identities and dependencies.

### 2. Silver Layer

The Silver layer contains cleaned and standardized data using dbt staging models.

**dbt schema:** `dbt_dev_silver`

Transformations include:

- Standardizing column names.
- Removing unwanted whitespace.
- Converting email addresses to lowercase.
- Handling missing category names and city values.
- Converting date columns to appropriate data types.
- Identifying missing order amounts.
- Identifying product data quality issues.

Staging models:

- `stg_categories`
- `stg_customers`
- `stg_orders`
- `stg_payments`
- `stg_products`

### 3. Gold Layer

The Gold layer contains analytics-ready dimensional models.

**dbt schema:** `dbt_dev_gold`

| Model | Description |
|---|---|
| dim_customers | Customer dimension |
| dim_products | Product dimension with category information |
| dim_date | Calendar dimension |
| fact_orders | Order transaction fact table |
| fact_payments | Payment transaction fact table |

The `fact_orders` model uses incremental materialization with a unique key and delete-and-insert strategy.

## Data Quality Testing

Data quality tests are implemented using dbt.

Tests include:

- Unique key validation.
- Not-null validation.
- Referential integrity checks.
- Relationship validation between fact and dimension models.

**Latest successful execution:**

| Metric | Result |
|---|---:|
| dbt operations passed | 39 |
| Errors | 0 |
| Warnings | 0 |
| Data tests passed | 29 |

## Project Structure

```text
DataEngineering/
│
├── config/
│
├── data/
│   ├── raw/
│   │   ├── categories.csv
│   │   ├── customers.csv
│   │   ├── orders.csv
│   │   ├── payments.csv
│   │   └── products.csv
│   │
│   └── processed/
│
├── docs/
│
├── logs/
│
├── scripts/
│
├── sql/
│
├── src/
│   ├── database/
│   │   └── connection.py
│   │
│   ├── ingestion/
│   │   └── load_bronze.py
│   │
│   └── orchestration/
│       └── pipeline.py
│
├── tests/
│
├── ecommerce_dbt/
│   ├── models/
│   │   ├── staging/
│   │   │   ├── _sources.yml
│   │   │   ├── schema.yml
│   │   │   ├── stg_categories.sql
│   │   │   ├── stg_customers.sql
│   │   │   ├── stg_orders.sql
│   │   │   ├── stg_payments.sql
│   │   │   └── stg_products.sql
│   │   │
│   │   └── marts/
│   │       ├── schema.yml
│   │       ├── dim_customers.sql
│   │       ├── dim_products.sql
│   │       ├── dim_date.sql
│   │       ├── fact_orders.sql
│   │       └── fact_payments.sql
│   │
│   └── dbt_project.yml
│
├── .env
├── .gitignore
├── main.py
├── requirements.txt
├── run_pipeline.bat
└── README.md
```

## Installation and Setup

### Prerequisites

Install the following:

- Python 3.10+
- PostgreSQL
- Git
- Visual Studio Code (recommended)

### 1. Clone the repository

```bash
git clone https://github.com/Sharan112233/ecommerce-data-engineering.git

cd ecommerce-data-engineering
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure PostgreSQL

Create a PostgreSQL database named:

```sql
CREATE DATABASE ecommerce_dw;
```

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
DB_USER=your_postgres_username
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=ecommerce_dw
```

Use your own database credentials. Never commit `.env` to GitHub.

### 6. Configure dbt

Install the PostgreSQL adapter:

```bash
pip install dbt-postgres
```

Configure your dbt profile in:

```text
~/.dbt/profiles.yml
```

Use the profile name `ecommerce_dbt` and configure the PostgreSQL connection to your `ecommerce_dw` database.

### 7. Test the database connection

```bash
python -m src.database.connection
```

### 8. Run the complete pipeline

```bash
python main.py
```

Alternatively, run:

```powershell
.\run_pipeline.bat
```

## Automation

The project includes a Windows batch file (`run_pipeline.bat`) to execute the pipeline.

Windows Task Scheduler is configured to run the pipeline:

- Frequency: Weekly
- Day: Saturday
- Time: 8:00 PM IST

The computer must be powered on and available for the scheduled execution.

## Logging and Error Handling

Pipeline execution logs are stored in the `logs/` directory.

Each execution generates a timestamped log file.

The orchestration script includes:

- PostgreSQL connection validation.
- Bronze ingestion execution.
- dbt transformation execution.
- dbt test result capture.
- Exception handling.
- Pipeline success and failure logging.

## Future Enhancements

- Implement automated monitoring and alerting.
- Add configurable pipeline parameters.
- Improve incremental ingestion for changing source data.
- Add automated integration tests.
- Integrate a cloud data warehouse.
- Build a Power BI dashboard on top of Gold tables.
- Implement CI/CD for dbt and Python.

## Learning Outcomes

Through this project, I gained practical experience in:

- Building ETL pipelines.
- Working with PostgreSQL databases.
- Implementing Medallion Architecture.
- Transforming data using dbt.
- Designing fact and dimension tables.
- Implementing incremental models.
- Writing data quality tests.
- Orchestrating Python workflows.
- Automating scheduled pipeline execution.

## Author

**Sharanabasappa**

MCA Graduate | Data Analyst | Aspiring Data Engineer

Skills: Python | SQL | PostgreSQL | dbt | Data Engineering | Power BI

---

If you found this project useful, feel free to ⭐ the repository!
