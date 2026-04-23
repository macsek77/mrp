from __future__ import annotations

from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
import streamlit as st

from src.main import PipelineConfig, run_pipeline


REQUIRED_FILES = {
    "sales_orders.csv": [
        "order_id",
        "item_id",
        "quantity",
        "due_date",
        "priority",
    ],
    "purchase_orders.csv": [
        "po_id",
        "item_id",
        "quantity",
        "due_date",
    ],
    "inventory.csv": [
        "item_id",
        "on_hand",
        "safety_stock",
    ],
    "items.csv": [
        "item_id",
        "min_purchase_qty",
        "procurement_lead_time_days",
        "lot_size",
        "unit_cost",
    ],
    "bom.csv": [
        "parent_item_id",
        "component_item_id",
        "quantity_per",
    ],
    "routing.csv": [
        "item_id",
        "operation_id",
        "work_center_id",
        "machine_id",
        "sequence",
        "setup_hours",
        "run_hours_per_unit",
        "labor_hours_per_unit",
    ],
    "work_centers.csv": [
        "work_center_id",
        "machine_hours_per_day",
        "labor_hours_per_day",
        "machine_hour_cost",
        "labor_hour_cost",
    ],
}


def load_dataset_from_folder(folder: Path) -> dict[str, pd.DataFrame]:
    dataframes: dict[str, pd.DataFrame] = {}
    for file_name in REQUIRED_FILES:
        path = folder / file_name
        if not path.exists():
            raise FileNotFoundError(f"Missing required file: {path}")
        dataframes[file_name] = pd.read_csv(path)
    return dataframes


def ensure_columns(df: pd.DataFrame, required_columns: list[str], file_name: str) -> pd.DataFrame:
    missing = [column for column in required_columns if column not in df.columns]
    if missing:
        raise ValueError(f"{file_name} is missing required columns: {missing}")
    return df[required_columns].copy()


def persist_and_run(dataframes: dict[str, pd.DataFrame], scheduler_engine: str) -> tuple[dict[str, str], dict[str, pd.DataFrame]]:
    with TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        input_dir = tmp_path / "input"
        output_dir = tmp_path / "output"
        input_dir.mkdir(parents=True, exist_ok=True)
        output_dir.mkdir(parents=True, exist_ok=True)

        for file_name, required_columns in REQUIRED_FILES.items():
            clean_df = ensure_columns(dataframes[file_name], required_columns, file_name)
            clean_df.to_csv(input_dir / file_name, index=False)

        outputs = run_pipeline(
            PipelineConfig(
                sales_orders_file=str(input_dir / "sales_orders.csv"),
                purchase_orders_file=str(input_dir / "purchase_orders.csv"),
                inventory_file=str(input_dir / "inventory.csv"),
                items_file=str(input_dir / "items.csv"),
                bom_file=str(input_dir / "bom.csv"),
                routing_file=str(input_dir / "routing.csv"),
                work_centers_file=str(input_dir / "work_centers.csv"),
                output_dir=str(output_dir),
                scheduler_engine=scheduler_engine,
            )
        )

        output_dataframes = {name: pd.read_csv(path) for name, path in outputs.items()}
    return outputs, output_dataframes


st.set_page_config(page_title="Gyartastervezo", layout="wide")
st.title("Gyartas- es beszerzestervezo vezerlopult")
st.write("Toltsd be az adatokat, modositsd tablaban, majd futtasd ujra a tervezest.")

if "dataframes" not in st.session_state:
    st.session_state["dataframes"] = {}
if "result_tables" not in st.session_state:
    st.session_state["result_tables"] = {}

left, right = st.columns([2, 1])
with left:
    dataset_choice = st.selectbox(
        "Kiindulo adathalmaz",
        options=["sample_data", "sample_data_stress"],
        index=0,
    )
with right:
    scheduler_engine = st.selectbox(
        "Utemezo motor",
        options=["heuristic", "cp_sat"],
        index=0,
    )

if st.button("Adatok betoltese"):
    try:
        st.session_state["dataframes"] = load_dataset_from_folder(Path(dataset_choice))
        st.success(f"Sikeres betoltes: {dataset_choice}")
    except Exception as exc:
        st.error(str(exc))

if st.session_state["dataframes"]:
    st.subheader("Bemeneti adatok szerkesztese")
    edited: dict[str, pd.DataFrame] = {}
    for file_name in REQUIRED_FILES:
        st.markdown(f"**{file_name}**")
        edited[file_name] = st.data_editor(
            st.session_state["dataframes"][file_name],
            use_container_width=True,
            num_rows="dynamic",
            key=f"editor_{file_name}",
        )
    st.session_state["dataframes"] = edited

    if st.button("Tervezes futtatasa"):
        try:
            _, results = persist_and_run(st.session_state["dataframes"], scheduler_engine)
            st.session_state["result_tables"] = results
            st.success("A tervezes lefutott.")
        except Exception as exc:
            st.error(f"Hiba futtatas kozben: {exc}")

if st.session_state["result_tables"]:
    st.subheader("Eredmenyek")
    for result_name, result_df in st.session_state["result_tables"].items():
        st.markdown(f"**{result_name}.csv**")
        st.dataframe(result_df, use_container_width=True)
        st.download_button(
            label=f"{result_name}.csv letoltese",
            data=result_df.to_csv(index=False).encode("utf-8"),
            file_name=f"{result_name}.csv",
            mime="text/csv",
            key=f"download_{result_name}",
        )
