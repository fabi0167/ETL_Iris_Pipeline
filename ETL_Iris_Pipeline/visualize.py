# visualize.py
from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
import mysql.connector
from pathlib import Path


def fetch_table_as_df(
    host: str,
    user: str,
    password: str,
    database: str,
    table: str,
    port: int = 3306,
) -> pd.DataFrame:
    conn = mysql.connector.connect(
        host=host,
        user=user,
        password=password,
        database=database,
        port=port,
    )
    query = f"SELECT sepal_length, sepal_width, petal_length, petal_width, species FROM `{table}`"
    df = pd.read_sql(query, conn)
    conn.close()
    return df


def make_plots(df: pd.DataFrame, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)

    # 1) Scatter: sepal_length vs petal_length
    plt.figure()
    plt.scatter(df["sepal_length"], df["petal_length"])
    plt.xlabel("sepal_length")
    plt.ylabel("petal_length")
    plt.title("sepal_length vs petal_length (Iris-setosa)")
    plt.savefig(output_dir / "scatter_sepal_length_vs_petal_length.png", dpi=200, bbox_inches="tight")
    plt.close()

    # 2) Histogram: petal_width (~10 bins)
    plt.figure()
    plt.hist(df["petal_width"], bins=10)
    plt.xlabel("petal_width")
    plt.ylabel("count")
    plt.title("petal_width histogram (Iris-setosa)")
    plt.savefig(output_dir / "hist_petal_width.png", dpi=200, bbox_inches="tight")
    plt.close()

    # 3) Boxplots: 2x2 for four numeric columns
    cols = ["sepal_length", "sepal_width", "petal_length", "petal_width"]
    fig, axes = plt.subplots(2, 2, figsize=(8, 6))
    axes = axes.flatten()

    for ax, col in zip(axes, cols):
        ax.boxplot(df[col].dropna())
        ax.set_title(col)

    fig.suptitle("Boxplots (Iris-setosa)")
    fig.tight_layout()
    fig.savefig(output_dir / "boxplots_2x2.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
