"""Component classification logic powered by pandas + numpy.

Reads the raw readings JSON, classifies each reading by ``Result`` and ``Type``,
sorts chronologically, and derives the dashboard metrics.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

# Component taxonomy.
NUTS = {"HexNut", "CapNut", "WingNut", "AcornNut"}
FASTENERS = {"HexBolt", "MachineScrew", "FlatScrew", "WoodScrew"}

# Timestamps look like "24062025-100515" -> ddMMyyyy-HHmmss.
TIMESTAMP_FORMAT = "%d%m%Y-%H%M%S"


def classify_readings(raw_readings: list[dict]) -> pd.DataFrame:
    """Return a classified, chronologically-sorted DataFrame.

    Columns: TimeStamp, Component, Fault, Type, Result, ParsedTime.
    """
    df = pd.DataFrame(raw_readings, columns=["TimeStamp", "Component", "Fault"])

    if df.empty:
        df["Type"] = pd.Series(dtype="object")
        df["Result"] = pd.Series(dtype="object")
        df["ParsedTime"] = pd.Series(dtype="datetime64[ns]")
        return df

    df["Fault"] = pd.to_numeric(df["Fault"], errors="coerce").fillna(0)

    # Result classification: <7 PASS, 7..30 INSPECT, >30 FAIL.
    df["Result"] = np.select(
        [df["Fault"] < 7, df["Fault"] <= 30],
        ["PASS", "INSPECT"],
        default="FAIL",
    )

    # Type classification via component taxonomy.
    df["Type"] = np.select(
        [df["Component"].isin(NUTS), df["Component"].isin(FASTENERS)],
        ["Nuts", "Fasteners"],
        default="Unknown",
    )

    df["ParsedTime"] = pd.to_datetime(
        df["TimeStamp"], format=TIMESTAMP_FORMAT, errors="coerce"
    )

    return df.sort_values("ParsedTime", na_position="last").reset_index(drop=True)


def compute_metrics(df: pd.DataFrame) -> dict:
    """Derive the dashboard summary metrics from a classified DataFrame."""
    total = int(len(df))

    if total == 0:
        return {
            "totalComponentsFed": 0,
            "totalFaultsDetected": 0,
            "needInspection": 0,
            "faulty": 0,
            "passPercentage": "0.00%",
            "inspectPercentage": "0.00%",
            "failPercentage": "0.00%",
            "nutsFed": 0,
            "fastenersFed": 0,
            "faultsInNuts": 0,
            "faultsInFasteners": 0,
        }

    pass_count = int((df["Result"] == "PASS").sum())
    need_inspection = int((df["Result"] == "INSPECT").sum())
    faulty = int((df["Result"] == "FAIL").sum())

    def pct(n: int) -> str:
        return f"{n / total * 100:.2f}%"

    return {
        "totalComponentsFed": total,
        "totalFaultsDetected": need_inspection + faulty,
        "needInspection": need_inspection,
        "faulty": faulty,
        "passPercentage": pct(pass_count),
        "inspectPercentage": pct(need_inspection),
        "failPercentage": pct(faulty),
        "nutsFed": int((df["Type"] == "Nuts").sum()),
        "fastenersFed": int((df["Type"] == "Fasteners").sum()),
        "faultsInNuts": int(((df["Type"] == "Nuts") & (df["Result"] != "PASS")).sum()),
        "faultsInFasteners": int(
            ((df["Type"] == "Fasteners") & (df["Result"] != "PASS")).sum()
        ),
    }


def readings_to_records(df: pd.DataFrame) -> list[dict]:
    """Serialize the classified DataFrame to JSON-friendly row records."""
    records = []
    for _, row in df.iterrows():
        records.append(
            {
                "timeStamp": row["TimeStamp"],
                "component": row["Component"],
                "type": row["Type"],
                "fault": float(row["Fault"]),
                "result": row["Result"],
            }
        )
    return records
