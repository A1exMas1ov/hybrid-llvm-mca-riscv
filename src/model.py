from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

FEATURE_COLS = [
    "n_insts",
    "n_alu",
    "n_load",
    "n_store",
    "n_mul_div",
    "n_rvc",
    "ratio_mem",
    "raw_dep_depth",
]

MODEL_ALIASES = {
    "ridge": "ridge",
    "rf": "random_forest",
    "random_forest": "random_forest",
    "gbr": "gbr",
    "gradient_boosting": "gbr",
}

ALL_MODELS = ("ridge", "random_forest", "gbr")


def normalize_model_name(name: str) -> str:
    key = name.strip().lower()
    if key not in MODEL_ALIASES:
        raise ValueError(
            f"Unknown model '{name}'. Choose from: ridge, random_forest (rf), gbr (gradient_boosting)."
        )
    return MODEL_ALIASES[key]


def build_estimator(model_name: str, random_state: int = 42) -> Any:
    canonical = normalize_model_name(model_name)
    if canonical == "ridge":
        return Pipeline([
            ("scaler", StandardScaler()),
            ("reg", Ridge(alpha=1.0)),
        ])
    if canonical == "random_forest":
        return RandomForestRegressor(
            n_estimators=200,
            max_depth=None,
            random_state=random_state,
            n_jobs=-1,
        )
    if canonical == "gbr":
        return GradientBoostingRegressor(
            n_estimators=200,
            learning_rate=0.05,
            max_depth=3,
            random_state=random_state,
        )
    raise ValueError(f"Unsupported model: {model_name}")


def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    mae = float(mean_absolute_error(y_true, y_pred))
    mape = float(mean_absolute_percentage_error(y_true, y_pred) * 100.0)
    return {"mae": mae, "mape": mape}


def split_dataset(
    df: pd.DataFrame,
    test_size: float = 0.2,
    random_state: int = 42,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    train_df, test_df = train_test_split(
        df,
        test_size=test_size,
        random_state=random_state,
        stratify=df["block_class"],
    )
    return train_df.reset_index(drop=True), test_df.reset_index(drop=True)


def fit_and_eval_pair(
    train_df: pd.DataFrame,
    test_df: pd.DataFrame,
    model_name: str,
    random_state: int = 42,
) -> dict[str, Any]:
    X_train = train_df[FEATURE_COLS]
    X_test = test_df[FEATURE_COLS]

    y_train_real = train_df["real_cycles"].to_numpy()
    y_train_delta = train_df["delta"].to_numpy()

    y_test_real = test_df["real_cycles"].to_numpy()
    mca_test = test_df["mca_cycles"].to_numpy()

    pure_model = build_estimator(model_name, random_state=random_state)
    pure_model.fit(X_train, y_train_real)
    pred_pure = pure_model.predict(X_test)

    hybrid_model = build_estimator(model_name, random_state=random_state)
    hybrid_model.fit(X_train, y_train_delta)
    pred_delta = hybrid_model.predict(X_test)
    pred_hybrid = mca_test + pred_delta

    return {
        "model_name": normalize_model_name(model_name),
        "pure_model": pure_model,
        "hybrid_model": hybrid_model,
        "pred_pure": pred_pure,
        "pred_hybrid": pred_hybrid,
        "raw_mca_metrics": compute_metrics(y_test_real, mca_test),
        "pure_ml_metrics": compute_metrics(y_test_real, pred_pure),
        "hybrid_metrics": compute_metrics(y_test_real, pred_hybrid),
    }


def compare_all_models(
    train_df: pd.DataFrame,
    test_df: pd.DataFrame,
    models_dir: str | Path = "results/models",
    random_state: int = 42,
) -> tuple[pd.DataFrame, dict[str, dict[str, Any]], str]:
    rows: list[dict[str, Any]] = []
    fitted: dict[str, dict[str, Any]] = {}

    y_test_real = test_df["real_cycles"].to_numpy()
    mca_test = test_df["mca_cycles"].to_numpy()
    raw_metrics = compute_metrics(y_test_real, mca_test)
    rows.append({
        "approach": "raw_llvm_mca",
        "model": "llvm-mca",
        "mae": raw_metrics["mae"],
        "mape": raw_metrics["mape"],
    })

    best_model_name = ""
    best_hybrid_mae = float("inf")

    for name in ALL_MODELS:
        res = fit_and_eval_pair(train_df, test_df, name, random_state=random_state)
        fitted[name] = res

        rows.append({
            "approach": "pure_ml",
            "model": name,
            "mae": res["pure_ml_metrics"]["mae"],
            "mape": res["pure_ml_metrics"]["mape"],
        })
        rows.append({
            "approach": "hybrid",
            "model": name,
            "mae": res["hybrid_metrics"]["mae"],
            "mape": res["hybrid_metrics"]["mape"],
        })

        if res["hybrid_metrics"]["mae"] < best_hybrid_mae:
            best_hybrid_mae = res["hybrid_metrics"]["mae"]
            best_model_name = name

    out_dir = Path(models_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    best_artifact = {
        "model_name": best_model_name,
        "feature_cols": FEATURE_COLS,
        "hybrid_model": fitted[best_model_name]["hybrid_model"],
        "pure_model": fitted[best_model_name]["pure_model"],
        "test_metrics_hybrid": fitted[best_model_name]["hybrid_metrics"],
    }
    joblib.dump(best_artifact, out_dir / "best_model.joblib")

    summary_df = pd.DataFrame(rows)
    return summary_df, fitted, best_model_name


def extract_feature_importance(hybrid_model: Any, feature_cols: list[str]) -> pd.Series:
    if isinstance(hybrid_model, Pipeline) and "reg" in hybrid_model.named_steps:
        reg = hybrid_model.named_steps["reg"]
        if hasattr(reg, "coef_"):
            vals = np.abs(np.asarray(reg.coef_, dtype=float))
            return pd.Series(vals, index=feature_cols).sort_values(ascending=True)
    if hasattr(hybrid_model, "feature_importances_"):
        vals = np.asarray(hybrid_model.feature_importances_, dtype=float)
        return pd.Series(vals, index=feature_cols).sort_values(ascending=True)
    if hasattr(hybrid_model, "coef_"):
        vals = np.abs(np.asarray(hybrid_model.coef_, dtype=float))
        return pd.Series(vals, index=feature_cols).sort_values(ascending=True)
    raise ValueError("Cannot extract feature importance from model.")
