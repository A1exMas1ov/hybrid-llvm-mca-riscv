from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.model_selection import train_test_split

try:
    from src.model import (
        FEATURE_COLS,
        build_estimator,
        compare_all_models,
        compute_metrics,
        extract_feature_importance,
        fit_and_eval_pair,
        normalize_model_name,
        split_dataset,
    )
except ImportError:
    from model import (
        FEATURE_COLS,
        build_estimator,
        compare_all_models,
        compute_metrics,
        extract_feature_importance,
        fit_and_eval_pair,
        normalize_model_name,
        split_dataset,
    )

SAMPLE_SIZES = [20, 50, 100, 150, 200, 240]
CLASS_ORDER = ["alu", "mul_div", "memory", "dep_chain", "mixed"]


def run_learning_curve(
    train_df: pd.DataFrame,
    test_df: pd.DataFrame,
    model_name: str,
    n_repeats: int = 10,
    plots_dir: str | Path = "results/plots",
) -> pd.DataFrame:
    X_test = test_df[FEATURE_COLS]
    y_test = test_df["real_cycles"].to_numpy()
    mca_test = test_df["mca_cycles"].to_numpy()
    raw_metrics = compute_metrics(y_test, mca_test)

    records: list[dict] = []
    for n in SAMPLE_SIZES:
        actual_n = min(n, len(train_df))
        for rep in range(n_repeats):
            seed = 100 + rep
            if actual_n == len(train_df):
                sub_df = train_df
            else:
                sub_df, _ = train_test_split(
                    train_df,
                    train_size=actual_n,
                    stratify=train_df["block_class"],
                    random_state=seed,
                )

            X_sub = sub_df[FEATURE_COLS]
            y_sub_real = sub_df["real_cycles"].to_numpy()
            y_sub_delta = sub_df["delta"].to_numpy()

            pure = build_estimator(model_name, random_state=seed)
            pure.fit(X_sub, y_sub_real)
            m_pure = compute_metrics(y_test, pure.predict(X_test))

            hybrid = build_estimator(model_name, random_state=seed)
            hybrid.fit(X_sub, y_sub_delta)
            m_hybrid = compute_metrics(y_test, mca_test + hybrid.predict(X_test))

            records.append({
                "n_samples": actual_n,
                "seed": seed,
                "raw_mae": raw_metrics["mae"],
                "raw_mape": raw_metrics["mape"],
                "pure_mae": m_pure["mae"],
                "pure_mape": m_pure["mape"],
                "hybrid_mae": m_hybrid["mae"],
                "hybrid_mape": m_hybrid["mape"],
            })

    lc_df = pd.DataFrame(records)
    agg = lc_df.groupby("n_samples", as_index=False).agg(
        raw_mae_mean=("raw_mae", "mean"),
        raw_mape_mean=("raw_mape", "mean"),
        pure_mae_mean=("pure_mae", "mean"),
        pure_mae_std=("pure_mae", "std"),
        pure_mape_mean=("pure_mape", "mean"),
        pure_mape_std=("pure_mape", "std"),
        hybrid_mae_mean=("hybrid_mae", "mean"),
        hybrid_mae_std=("hybrid_mae", "std"),
        hybrid_mape_mean=("hybrid_mape", "mean"),
        hybrid_mape_std=("hybrid_mape", "std"),
    ).fillna(0.0)

    sns.set_theme(style="whitegrid", context="paper", font_scale=1.15)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), dpi=300)

    n_vals = agg["n_samples"].to_numpy()

    # MAE subplot
    ax = axes[0]
    ax.axhline(agg["raw_mae_mean"].iloc[0], color="#d62728", linestyle="--", linewidth=2, label="Raw llvm-mca")
    ax.plot(n_vals, agg["pure_mae_mean"], marker="s", color="#ff7f0e", linewidth=2, label=f"Pure ML ({model_name})")
    ax.fill_between(
        n_vals,
        agg["pure_mae_mean"] - agg["pure_mae_std"],
        agg["pure_mae_mean"] + agg["pure_mae_std"],
        color="#ff7f0e",
        alpha=0.18,
    )
    ax.plot(n_vals, agg["hybrid_mae_mean"], marker="o", color="#1f77b4", linewidth=2, label=f"Hybrid ({model_name})")
    ax.fill_between(
        n_vals,
        agg["hybrid_mae_mean"] - agg["hybrid_mae_std"],
        agg["hybrid_mae_mean"] + agg["hybrid_mae_std"],
        color="#1f77b4",
        alpha=0.18,
    )
    ax.set_title("Sample Complexity: MAE")
    ax.set_xlabel("Training samples (N)")
    ax.set_ylabel("Test MAE (cycles)")
    ax.set_xticks(n_vals)
    ax.legend(frameon=True)

    # MAPE subplot
    ax = axes[1]
    ax.axhline(agg["raw_mape_mean"].iloc[0], color="#d62728", linestyle="--", linewidth=2, label="Raw llvm-mca")
    ax.plot(n_vals, agg["pure_mape_mean"], marker="s", color="#ff7f0e", linewidth=2, label=f"Pure ML ({model_name})")
    ax.fill_between(
        n_vals,
        agg["pure_mape_mean"] - agg["pure_mape_std"],
        agg["pure_mape_mean"] + agg["pure_mape_std"],
        color="#ff7f0e",
        alpha=0.18,
    )
    ax.plot(n_vals, agg["hybrid_mape_mean"], marker="o", color="#1f77b4", linewidth=2, label=f"Hybrid ({model_name})")
    ax.fill_between(
        n_vals,
        agg["hybrid_mape_mean"] - agg["hybrid_mape_std"],
        agg["hybrid_mape_mean"] + agg["hybrid_mape_std"],
        color="#1f77b4",
        alpha=0.18,
    )
    ax.set_title("Sample Complexity: MAPE")
    ax.set_xlabel("Training samples (N)")
    ax.set_ylabel("Test MAPE (%)")
    ax.set_xticks(n_vals)
    ax.legend(frameon=True)

    fig.tight_layout()
    out_path = Path(plots_dir) / "learning_curve.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)

    return agg


def run_error_by_class(
    test_df: pd.DataFrame,
    pred_pure: np.ndarray,
    pred_hybrid: np.ndarray,
    model_name: str,
    plots_dir: str | Path = "results/plots",
) -> pd.DataFrame:
    eval_df = test_df[["block_id", "block_class", "mca_cycles", "real_cycles"]].copy()
    eval_df["pred_pure"] = pred_pure
    eval_df["pred_hybrid"] = pred_hybrid

    rows: list[dict] = []
    for cls in CLASS_ORDER:
        sub = eval_df[eval_df["block_class"] == cls]
        if sub.empty:
            continue
        y_true = sub["real_cycles"].to_numpy()
        m_raw = compute_metrics(y_true, sub["mca_cycles"].to_numpy())
        m_pure = compute_metrics(y_true, sub["pred_pure"].to_numpy())
        m_hyb = compute_metrics(y_true, sub["pred_hybrid"].to_numpy())
        rows.append({
            "block_class": cls,
            "raw_mae": m_raw["mae"],
            "raw_mape": m_raw["mape"],
            "pure_mae": m_pure["mae"],
            "pure_mape": m_pure["mape"],
            "hybrid_mae": m_hyb["mae"],
            "hybrid_mape": m_hyb["mape"],
        })

    cls_df = pd.DataFrame(rows)

    plot_df = cls_df.melt(
        id_vars="block_class",
        value_vars=["raw_mape", "pure_mape", "hybrid_mape"],
        var_name="Approach",
        value_name="MAPE (%)",
    )
    label_map = {
        "raw_mape": "Raw llvm-mca",
        "pure_mape": f"Pure ML ({model_name})",
        "hybrid_mape": f"Hybrid ({model_name})",
    }
    plot_df["Approach"] = plot_df["Approach"].map(label_map)

    sns.set_theme(style="whitegrid", context="paper", font_scale=1.15)
    fig, ax = plt.subplots(figsize=(9.5, 5.0), dpi=300)
    sns.barplot(
        data=plot_df,
        x="block_class",
        y="MAPE (%)",
        hue="Approach",
        order=CLASS_ORDER,
        palette=["#d62728", "#ff7f0e", "#1f77b4"],
        ax=ax,
    )
    for container in ax.containers:
        ax.bar_label(container, fmt="%.1f%%", fontsize=8.5, padding=2)

    ax.set_title(f"Error Taxonomy by Block Class (Test Split, {model_name})")
    ax.set_xlabel("Basic Block Class")
    ax.set_ylabel("MAPE (%)")
    ax.legend(title="", frameon=True)

    fig.tight_layout()
    out_path = Path(plots_dir) / "error_by_class.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)

    return cls_df


def run_feature_importance(
    hybrid_model,
    model_name: str,
    plots_dir: str | Path = "results/plots",
) -> pd.Series:
    imp = extract_feature_importance(hybrid_model, FEATURE_COLS)

    sns.set_theme(style="whitegrid", context="paper", font_scale=1.15)
    fig, ax = plt.subplots(figsize=(8.0, 4.8), dpi=300)
    imp.plot(kind="barh", color="#1f77b4", ax=ax)

    xlabel = "|Standardized Coefficient|" if model_name == "ridge" else "Feature Importance"
    ax.set_title(f"Feature Importance for Residual Correction ({model_name})")
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Static Feature")

    fig.tight_layout()
    out_path = Path(plots_dir) / "feature_importance.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)

    return imp


def run_experiments(
    data_csv: str | Path = "data/dataset.csv",
    model_name: str = "ridge",
    plots_dir: str | Path = "results/plots",
    models_dir: str | Path = "results/models",
) -> dict:
    canonical_model = normalize_model_name(model_name)
    df = pd.read_csv(data_csv)
    train_df, test_df = split_dataset(df, test_size=0.2, random_state=42)

    comparison_df, fitted_all, best_model_name = compare_all_models(
        train_df, test_df, models_dir=models_dir, random_state=42
    )

    selected = fitted_all.get(canonical_model) or fit_and_eval_pair(
        train_df, test_df, canonical_model, random_state=42
    )

    lc_df = run_learning_curve(
        train_df, test_df, model_name=canonical_model, n_repeats=10, plots_dir=plots_dir
    )
    cls_df = run_error_by_class(
        test_df,
        pred_pure=selected["pred_pure"],
        pred_hybrid=selected["pred_hybrid"],
        model_name=canonical_model,
        plots_dir=plots_dir,
    )
    imp_series = run_feature_importance(
        selected["hybrid_model"],
        model_name=canonical_model,
        plots_dir=plots_dir,
    )

    print("=== Model Comparison on Stratified 20% Test Split (N_train=240, N_test=60) ===")
    print(comparison_df.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
    print(f"\nBest hybrid model saved to {Path(models_dir) / 'best_model.joblib'}: {best_model_name}")

    print(f"\n=== Learning Curve ({canonical_model}, 10 seeds) ===")
    print(lc_df[[
        "n_samples", "raw_mae_mean", "pure_mae_mean", "hybrid_mae_mean",
        "raw_mape_mean", "pure_mape_mean", "hybrid_mape_mean"
    ]].to_string(index=False, float_format=lambda x: f"{x:.3f}"))

    print(f"\n=== Error by Class ({canonical_model}, Test Split) ===")
    print(cls_df.to_string(index=False, float_format=lambda x: f"{x:.3f}"))

    print(f"\nPlots saved to {plots_dir}/ (learning_curve.png, error_by_class.png, feature_importance.png)")

    return {
        "comparison": comparison_df,
        "learning_curve": lc_df,
        "error_by_class": cls_df,
        "feature_importance": imp_series,
        "best_model_name": best_model_name,
    }
