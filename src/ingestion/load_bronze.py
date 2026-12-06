
from pathlib import Path

import pandas as pd
from sqlalchemy import text

from src.database.connection import engine

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"

TABLES = [
    "categories",
    "customers",
    "orders",
    "payments",
    "products",
]


def load_bronze():
    print("\nStarting Bronze ingestion...")

    # Read and validate all CSV files first.
    dataframes = {}

    for table_name in TABLES:
        file_path = RAW_DATA_DIR / f"{table_name}.csv"

        if not file_path.exists():
            raise FileNotFoundError(f"CSV file not found: {file_path}")

        df = pd.read_csv(file_path)
        dataframes[table_name] = df

        print(f"Prepared {table_name}: {len(df)} rows")

    # Perform all database changes in one transaction.
    with engine.begin() as connection:

        connection.execute(
            text("CREATE SCHEMA IF NOT EXISTS bronze")
        )

        print("\nLoading temporary tables...")

        for table_name, df in dataframes.items():
            temporary_name = f"{table_name}_load"

            df.to_sql(
                name=temporary_name,
                con=connection,
                schema="bronze",
                if_exists="replace",
                index=False,
                chunksize=500,
            )

            print(f"Loaded bronze.{temporary_name}")

        print("\nRefreshing final Bronze tables...")

        for table_name in TABLES:
            temporary_name = f"{table_name}_load"

            exists = connection.execute(
                text("""
                    SELECT EXISTS (
                        SELECT 1
                        FROM information_schema.tables
                        WHERE table_schema = 'bronze'
                          AND table_name = :table_name
                    )
                """),
                {"table_name": table_name},
            ).scalar()

            if exists:
                # Preserve the original table and dependent views.
                connection.execute(
                    text(f'TRUNCATE TABLE bronze."{table_name}"')
                )

                connection.execute(
                    text(
                        f'INSERT INTO bronze."{table_name}" '
                        f'SELECT * FROM bronze."{temporary_name}"'
                    )
                )
            else:
                connection.execute(
                    text(
                        f'ALTER TABLE bronze."{temporary_name}" '
                        f'RENAME TO "{table_name}"'
                    )
                )

            connection.execute(
                text(f'DROP TABLE bronze."{temporary_name}"')
            )

            print(f"Successfully refreshed bronze.{table_name}")

    print("\n========== BRONZE VALIDATION ==========")

    with engine.connect() as connection:
        for table_name in TABLES:
            count = connection.execute(
                text(f'SELECT COUNT(*) FROM bronze."{table_name}"')
            ).scalar()

            print(f"{table_name}: {count} rows")

    print("\nBRONZE INGESTION COMPLETED SUCCESSFULLY!")


if __name__ == "__main__":
    load_bronze()
