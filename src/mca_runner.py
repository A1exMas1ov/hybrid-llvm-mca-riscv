import argparse
import re
import shutil
import subprocess
from pathlib import Path

import pandas as pd

FALLBACK_LLVM_MCA = Path("/opt/homebrew/opt/llvm/bin/llvm-mca")

TOTAL_CYCLES_RE = re.compile(r"Total Cycles:\s+(\d+)")
RTHROUGHPUT_RE = re.compile(r"Block RThroughput:\s+([0-9]+(?:\.[0-9]+)?)")


def find_llvm_mca() -> str:
    exe = shutil.which("llvm-mca")
    if exe:
        return exe
    if FALLBACK_LLVM_MCA.is_file():
        return str(FALLBACK_LLVM_MCA)
    raise FileNotFoundError(
        "llvm-mca not found in PATH or at /opt/homebrew/opt/llvm/bin/llvm-mca. "
        "Install LLVM (e.g., `brew install llvm` on macOS or `apt install llvm` on Ubuntu) "
        "and ensure llvm-mca is in PATH."
    )


def run_mca_on_file(
    file_path: str | Path,
    mcpu: str = "sifive-u74",
    iterations: int = 100,
    llvm_mca_bin: str | None = None,
) -> dict:
    mca_bin = llvm_mca_bin or find_llvm_mca()
    path = Path(file_path)

    cmd = [
        mca_bin,
        "-mtriple=riscv64",
        f"-mcpu={mcpu}",
        f"-iterations={iterations}",
        str(path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(
            f"llvm-mca failed on {path} (exit {proc.returncode}):\n{proc.stderr.strip()}"
        )

    cycles_match = TOTAL_CYCLES_RE.search(proc.stdout)
    rt_match = RTHROUGHPUT_RE.search(proc.stdout)
    if not cycles_match or not rt_match:
        raise RuntimeError(
            f"Failed to parse llvm-mca output for {path}:\n{proc.stdout}"
        )

    total_cycles = int(cycles_match.group(1))
    mca_cycles = total_cycles / iterations
    mca_rthroughput = float(rt_match.group(1))

    return {
        "block_id": path.stem,
        "mca_cycles": round(mca_cycles, 4),
        "mca_rthroughput": mca_rthroughput,
    }


def run_mca_on_dir(
    blocks_dir: str | Path = "data/blocks",
    out_csv: str | Path = "data/mca_results.csv",
    mcpu: str = "sifive-u74",
    iterations: int = 100,
) -> pd.DataFrame:
    mca_bin = find_llvm_mca()
    block_paths = sorted(Path(blocks_dir).glob("*.s"))
    if not block_paths:
        raise FileNotFoundError(f"No .s files found in {blocks_dir}")

    rows = [
        run_mca_on_file(p, mcpu=mcpu, iterations=iterations, llvm_mca_bin=mca_bin)
        for p in block_paths
    ]
    df = pd.DataFrame(rows, columns=["block_id", "mca_cycles", "mca_rthroughput"])

    out_path = Path(out_csv)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)
    return df


def main() -> None:
    parser = argparse.ArgumentParser(description="Run llvm-mca on RISC-V basic blocks.")
    parser.add_argument("--blocks", default="data/blocks", help="Directory with .s files")
    parser.add_argument("--mcpu", default="sifive-u74", help="Target RISC-V CPU for llvm-mca")
    parser.add_argument("--iterations", type=int, default=100, help="llvm-mca iterations")
    parser.add_argument("--out", default="data/mca_results.csv", help="Output CSV path")
    args = parser.parse_args()

    df = run_mca_on_dir(
        blocks_dir=args.blocks,
        out_csv=args.out,
        mcpu=args.mcpu,
        iterations=args.iterations,
    )
    print(f"Saved {len(df)} llvm-mca results to {args.out}")


if __name__ == "__main__":
    main()
