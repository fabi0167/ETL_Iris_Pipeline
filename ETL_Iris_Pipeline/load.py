# load.py
from __future__ import annotations

from pathlib import Path
from pyspark.sql import DataFrame
import mysql.connector


# ---------- helpers ----------

def ensure_dir(dir_path: Path) -> None:
    dir_path.mkdir(parents=True, exist_ok=True)


def transformed_filename(original_name: str) -> str:
    return f"transformed_{original_name}"


# ---------- CSV load ----------

def load_to_csv(df: DataFrame, output_dir: Path, original_filename: str) -> Path:
    """
    Save transformed data as a SINGLE CSV file in Output_dir, overwriting each run.
    Uses pandas for Windows compatibility.
    """
    ensure_dir(output_dir)

    out_name = transformed_filename(original_filename)
    final_path = output_dir / out_name

    pdf = df.toPandas()
    pdf.to_csv(final_path, index=False)

    return final_path


# ---------- MySQL load ----------

def load_to_mysql(
    df: DataFrame,
    host: str,
    user: str,
    password: str,
    database: str,
    table: str,
    port: int = 3306,
) -> None:
    """
    Loads transformed data into MySQL.
    - Creates database if missing
    - Drops & recreates table each run
    - Inserts all rows
    """

    pdf = df.toPandas()

    conn = mysql.connector.connect(
        host=host,
        user=user,
        password=password,
        port=port,
    )
    conn.autocommit = True
    cur = conn.cursor()

    cur.execute(f"CREATE DATABASE IF NOT EXISTS `{database}`")
    cur.execute(f"USE `{database}`")

    cur.execute(f"DROP TABLE IF EXISTS `{table}`")
    cur.execute(
        f"""
        CREATE TABLE `{table}` (
            sepal_length DOUBLE,
            sepal_width DOUBLE,
            petal_length DOUBLE,
            petal_width DOUBLE,
            species VARCHAR(64)
        )
        """
    )

    insert_sql = f"""
        INSERT INTO `{table}`
        (sepal_length, sepal_width, petal_length, petal_width, species)
        VALUES (%s, %s, %s, %s, %s)
    """
    cur.executemany(insert_sql, pdf.itertuples(index=False, name=None))

    cur.close()
    conn.close()
