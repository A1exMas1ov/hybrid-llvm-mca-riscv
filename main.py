import argparse

from src.block_generator import generate_blocks
from src.dataset_builder import build_dataset
from src.evaluate import run_experiments
from src.mca_runner import run_mca_on_dir
from src.mock_gem5 import generate_mock_gem5


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Hybrid-MCA-RISCV pipeline CLI."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # 1. generate
    p_gen = subparsers.add_parser("generate", help="Generate RISC-V basic blocks (.s)")
    p_gen.add_argument("--count", type=int, default=300, help="Total number of blocks")
    p_gen.add_argument("--out", default="data/blocks", help="Output directory for .s files")
    p_gen.add_argument("--seed", type=int, default=42, help="Random seed")

    # 2. mca
    p_mca = subparsers.add_parser("mca", help="Run llvm-mca on generated blocks")
    p_mca.add_argument("--blocks", default="data/blocks", help="Directory with .s files")
    p_mca.add_argument("--mcpu", default="sifive-u74", help="Target RISC-V CPU")
    p_mca.add_argument("--iterations", type=int, default=100, help="llvm-mca iterations")
    p_mca.add_argument("--out", default="data/mca_results.csv", help="Output CSV path")

    # 3. mock-gem5
    p_mock = subparsers.add_parser("mock-gem5", help="Generate synthetic gem5_results.csv")
    p_mock.add_argument("--blocks", default="data/blocks", help="Directory with .s files")
    p_mock.add_argument("--mca", default="data/mca_results.csv", help="Path to mca_results.csv")
    p_mock.add_argument("--out", default="data/gem5_results.csv", help="Output CSV path")
    p_mock.add_argument("--seed", type=int, default=42, help="Random seed")

    # 4. build-dataset
    p_build = subparsers.add_parser("build-dataset", help="Merge features, mca, and gem5 CSVs")
    p_build.add_argument("--blocks", default="data/blocks", help="Directory with .s files")
    p_build.add_argument("--mca", default="data/mca_results.csv", help="Path to mca_results.csv")
    p_build.add_argument("--gem5", default="data/gem5_results.csv", help="Path to gem5_results.csv")
    p_build.add_argument("--out", default="data/dataset.csv", help="Output dataset CSV path")

    # 5. experiment
    p_exp = subparsers.add_parser("experiment", help="Train models and generate plots")
    p_exp.add_argument("--data", default="data/dataset.csv", help="Path to dataset.csv")
    p_exp.add_argument(
        "--model",
        default="ridge",
        choices=["ridge", "random_forest", "rf", "gbr", "gradient_boosting"],
        help="Model to plot in learning curve, class taxonomy, and feature importance",
    )
    p_exp.add_argument("--plots", default="results/plots", help="Directory for output plots")
    p_exp.add_argument("--models", default="results/models", help="Directory for saved models")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "generate":
        files = generate_blocks(out_dir=args.out, count=args.count, seed=args.seed)
        print(f"Generated {len(files)} blocks in {args.out}")
    elif args.command == "mca":
        df = run_mca_on_dir(
            blocks_dir=args.blocks,
            out_csv=args.out,
            mcpu=args.mcpu,
            iterations=args.iterations,
        )
        print(f"Saved {len(df)} llvm-mca results to {args.out}")
    elif args.command == "mock-gem5":
        df = generate_mock_gem5(
            blocks_dir=args.blocks,
            mca_csv=args.mca,
            out_csv=args.out,
            seed=args.seed,
        )
        print(f"Saved {len(df)} mock gem5 results to {args.out}")
    elif args.command == "build-dataset":
        df = build_dataset(
            blocks_dir=args.blocks,
            mca_csv=args.mca,
            gem5_csv=args.gem5,
            out_csv=args.out,
        )
        print(f"Saved dataset with {len(df)} rows to {args.out}")
    elif args.command == "experiment":
        run_experiments(
            data_csv=args.data,
            model_name=args.model,
            plots_dir=args.plots,
            models_dir=args.models,
        )


if __name__ == "__main__":
    main()
