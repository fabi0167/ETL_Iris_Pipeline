# main.py
from __future__ import annotations
from visualize import fetch_table_as_df, make_plots


from pathlib import Path
from urllib.parse import urlparse

from extract import extract_with_requests
from transform import transform_iris_setosa
from load import load_to_csv, load_to_mysql


IRIS_URL = "https://raw.githubusercontent.com/jbrownlee/Datasets/master/iris.csv"


def main() -> None:
    base_dir = Path(__file__).parent
    input_dir = base_dir / "Input_dir"

    downloaded = extract_with_requests(IRIS_URL, input_dir=input_dir)
    print(f"Downloaded file saved to: {downloaded}")

    setosa_df = transform_iris_setosa(downloaded)

    print("Transformed rows (Iris-setosa):", setosa_df.count())
    setosa_df.show(5, truncate=False)

    output_dir = base_dir / "Output_dir"
    original_filename = Path(urlparse(IRIS_URL).path).name

    out_csv = load_to_csv(
        setosa_df,
        output_dir=output_dir,
        original_filename=original_filename,
    )
    print(f"Transformed CSV saved to: {out_csv}")

    # ---- Load to MySQL ----
    load_to_mysql(
        setosa_df,
        host="localhost",
        user="root",
        password="Ucw36fhn.",
        database="flora_db",
        table="iris_setosa",
        port=3306,
    )
    print("Loaded data into MySQL: flora_db.iris_setosa")

        # ---- Visualizations (from MySQL) ----
    plots_dir = base_dir / "Plots"

    df_db = fetch_table_as_df(
        host="localhost",
        user="root",
        password="Ucw36fhn.",
        database="flora_db",
        table="iris_setosa",
        port=3306,
    )

    make_plots(df_db, output_dir=plots_dir)
    print(f"Plots saved to: {plots_dir}")



if __name__ == "__main__":
    main()
