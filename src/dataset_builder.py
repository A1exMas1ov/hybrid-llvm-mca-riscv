import argparse
from pathlib import Path

import pandas as pd

try:
    from src.features import extract_features_from_dir
except ImportError:
    from features import extract_features_from_dir


def build_dataset(
    blocks_dir: str | Path = "data/blocks",
    mca_csv: str | Path = "data/mca_results.csv",
    gem5_csv: str | Path = "data/gem5_results.csv",
    out_csv: str | Path = "data/dataset.csv",
) -> pd.DataFrame:
    feat_df = pd.DataFrame(extract_features_from_dir(blocks_dir))
    mca_df = pd.read_csv(mca_csv)
    gem5_df = pd.read_csv(gem5_csv)

    df = feat_df.merge(mca_df, on="block_id", how="inner")
    df = df.merge(gem5_df, on="block_id", how="inner")
    df["delta"] = (df["real_cycles"] - df["mca_cycles"]).round(4)

    out_path = Path(out_csv)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)
    return df


def main() -> None:
    parser = argparse.ArgumentParser(description="Build merged dataset.csv.")
    parser.add_argument("--blocks", default="data/blocks", help="Directory with .s files")
    parser.add_argument("--mca", default="data/mca_results.csv", help="Path to mca_results.csv")
    parser.add_argument("--gem5", default="data/gem5_results.csv", help="Path to gem5_results.csv")
    parser.add_argument("--out", default="data/dataset.csv", help="Output dataset CSV path")
    args = parser.parse_args()

    df = build_dataset(
        blocks_dir=args.blocks,
        mca_csv=args.mca,
        gem5_csv=args.gem5,
        out_csv=args.out,
    )
    print(f"Saved dataset with {len(df)} rows to {args.out}")


if __name__ == "__main__":
    main()
