import argparse
from pathlib import Path

import numpy as np
import pandas as pd

try:
    from src.features import extract_features_from_dir
except ImportError:
    from features import extract_features_from_dir


def generate_mock_gem5(
    blocks_dir: str | Path = "data/blocks",
    mca_csv: str | Path = "data/mca_results.csv",
    out_csv: str | Path = "data/gem5_results.csv",
    seed: int = 42,
) -> pd.DataFrame:
    mca_df = pd.read_csv(mca_csv)
    feat_df = pd.DataFrame(extract_features_from_dir(blocks_dir))
    merged = feat_df.merge(mca_df, on="block_id", how="inner")

    if merged.empty:
        raise ValueError("No matching block_id entries between blocks and mca_results.csv")

    rng = np.random.default_rng(seed)
    real_cycles = np.zeros(len(merged), dtype=float)

    for idx, row in merged.iterrows():
        mca = float(row["mca_cycles"])
        cls = row["block_class"]
        n_load = float(row["n_load"])
        n_store = float(row["n_store"])
        n_mul_div = float(row["n_mul_div"])
        raw_depth = float(row["raw_dep_depth"])

        if cls == "alu":
            noise = rng.uniform(-0.03, 0.03)
            val = mca * (1.0 + noise)
        elif cls == "memory":
            noise = rng.normal(0.0, 0.4)
            val = mca + 1.8 * n_load + 1.5 * n_store + noise
        elif cls == "mul_div":
            noise = rng.normal(0.0, 0.5)
            val = mca + 2.5 * n_mul_div + noise
        elif cls == "dep_chain":
            noise = rng.normal(0.0, 0.35)
            val = mca + 0.9 * raw_depth + noise
        elif cls == "mixed":
            noise = rng.normal(0.0, 0.5)
            val = mca + 1.8 * n_load + 1.5 * n_store + 2.5 * n_mul_div + noise
        else:
            noise = rng.normal(0.0, 0.3)
            val = mca + noise

        real_cycles[idx] = round(max(val, 0.5), 4)

    out_df = pd.DataFrame({
        "block_id": merged["block_id"],
        "real_cycles": real_cycles,
    })

    out_path = Path(out_csv)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_df.to_csv(out_path, index=False)
    return out_df


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate mock gem5_results.csv.")
    parser.add_argument("--blocks", default="data/blocks", help="Directory with .s files")
    parser.add_argument("--mca", default="data/mca_results.csv", help="Path to mca_results.csv")
    parser.add_argument("--out", default="data/gem5_results.csv", help="Output CSV path")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    args = parser.parse_args()

    df = generate_mock_gem5(
        blocks_dir=args.blocks,
        mca_csv=args.mca,
        out_csv=args.out,
        seed=args.seed,
    )
    print(f"Saved {len(df)} mock gem5 results to {args.out}")


if __name__ == "__main__":
    main()
