import os
import pandas as pd
import matplotlib.pyplot as plt
from typing import Dict, Any, Optional
from datetime import datetime

ARTIFACTS_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "artifacts"))
os.makedirs(ARTIFACTS_DIR, exist_ok=True)

def _load_df(path: str) -> pd.DataFrame:
    header = pd.read_csv(path, nrows=0)
    parse_dates = [c for c in header.columns if c.lower() == "date"]
    df = pd.read_csv(path, parse_dates=parse_dates if parse_dates else None)
    return df

def describe_schema(path: str) -> Dict[str, Any]:
    df = _load_df(path)
    head = df.head(5).to_dict(orient="records")
    info = {
        "columns": df.columns.tolist(),
        "dtypes": {c: str(t) for c, t in df.dtypes.items()},
        "head": head
    }
    return info

def aggregate_query(path: str, group_by: str = "category", metric: str = "revenue", top_k: int = 5, filters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    df = _load_df(path)
    if filters:
        for k, v in filters.items():
            if k in df.columns:
                df = df[df[k] == v]
    if group_by not in df.columns or metric not in df.columns:
        return {"error": f"Invalid group_by={group_by} or metric={metric}"}
    agg = df.groupby(group_by)[metric].sum().sort_values(ascending=False).head(int(top_k))
    table = agg.reset_index().to_dict(orient="records")
    fig = plt.figure()
    agg.plot(kind="bar")
    img_name = f"bar_{group_by}_{metric}_{int(datetime.utcnow().timestamp())}.png"
    img_path = os.path.join(ARTIFACTS_DIR, img_name)
    plt.title(f"Top {top_k} {group_by} by {metric}")
    plt.tight_layout()
    plt.savefig(img_path)
    plt.close(fig)
    return {"table": table, "artifact": img_name}

def plot_query(path: str, x: str = "date", y: str = "revenue", filters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    df = _load_df(path)
    if filters:
        for k, v in filters.items():
            if k in df.columns:
                df = df[df[k] == v]
    if x not in df.columns or y not in df.columns:
        return {"error": f"Invalid x={x} or y={y}"}
    df_sorted = df.sort_values(by=x)
    series = df_sorted.groupby(x)[y].sum()
    fig = plt.figure()
    series.plot(kind="line")
    img_name = f"line_{x}_{y}_{int(datetime.utcnow().timestamp())}.png"
    img_path = os.path.join(ARTIFACTS_DIR, img_name)
    plt.title(f"{y} over {x}")
    plt.tight_layout()
    plt.savefig(img_path)
    plt.close(fig)
    return {"artifact": img_name}
