
import logging
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from src.database.connection import engine
from src.ingestion.load_bronze import load_bronze

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DBT_PROJECT_DIR = PROJECT_ROOT / "ecommerce_dbt"
LOG_DIR = PROJECT_ROOT / "logs"


def setup_logging():
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = LOG_DIR / f"pipeline_{timestamp}.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
        force=True,
    )

    return logging.getLogger("ecommerce_pipeline")


def check_database(logger):
    logger.info("Checking PostgreSQL connection...")

    with engine.connect() as connection:
        connection.exec_driver_sql("SELECT 1")

    logger.info("PostgreSQL connection successful.")


def run_bronze_ingestion(logger):
    logger.info("Starting Bronze CSV ingestion...")
    load_bronze()
    logger.info("Bronze ingestion completed.")


def run_dbt(logger):
    logger.info("Checking dbt project...")

    if not (DBT_PROJECT_DIR / "dbt_project.yml").exists():
        raise FileNotFoundError("dbt_project.yml not found.")

    dbt_executable = shutil.which("dbt")

    if not dbt_executable:
        venv_dbt = Path(sys.executable).parent / "dbt.exe"

        if venv_dbt.exists():
            dbt_executable = str(venv_dbt)
        else:
            raise FileNotFoundError("dbt executable not found.")

    command = [
        dbt_executable,
        "build",
        "--select",
        "path:models/staging+",
        "--indirect-selection",
        "cautious",
    ]

    logger.info("Running Silver and Gold transformations...")
    logger.info("Command: %s", " ".join(command))

    result = subprocess.run(
        command,
        cwd=DBT_PROJECT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    if result.stdout:
        logger.info("dbt output:\n%s", result.stdout)

    if result.stderr:
        logger.warning("dbt messages:\n%s", result.stderr)

    if result.returncode != 0:
        raise RuntimeError(
            f"dbt build failed with exit code {result.returncode}"
        )

    logger.info("Silver and Gold transformations completed.")
    logger.info("dbt tests completed successfully.")


def run_pipeline():
    logger = setup_logging()

    logger.info("=" * 60)
    logger.info("E-COMMERCE DATA ENGINEERING PIPELINE STARTED")
    logger.info("=" * 60)

    try:
        check_database(logger)
        run_bronze_ingestion(logger)
        run_dbt(logger)

        logger.info("=" * 60)
        logger.info("PIPELINE COMPLETED SUCCESSFULLY")
        logger.info("=" * 60)

    except Exception:
        logger.exception("PIPELINE FAILED")
        raise

    finally:
        engine.dispose()


if __name__ == "__main__":
    run_pipeline()
