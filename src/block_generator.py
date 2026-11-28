import os
import random
from pathlib import Path

CLASSES = ("alu", "mul_div", "memory", "dep_chain", "mixed")

TEMP_REGS = ["t0", "t1", "t2", "t3", "t4", "t5", "t6", "a2", "a3", "a4", "a5"]
BASE_REGS = ["a0", "a1"]

ALU_R_OPS = ["add", "sub", "xor", "and", "or"]
ALU_I_OPS = ["addi", "slli"]
MUL_DIV_OPS = ["mul", "div", "rem"]
LOAD_OPS = ["lw", "ld"]
STORE_OPS = ["sw", "sd"]


def _rand_alu_inst(rng: random.Random, rd: str | None = None, rs1: str | None = None) -> str:
    dst = rd or rng.choice(TEMP_REGS)
    src1 = rs1 or rng.choice(TEMP_REGS)
    if rng.random() < 0.7:
        op = rng.choice(ALU_R_OPS)
        src2 = rng.choice(TEMP_REGS)
        return f"{op} {dst}, {src1}, {src2}"
    op = rng.choice(ALU_I_OPS)
    imm = rng.randint(1, 7) if op == "slli" else rng.randint(1, 64)
    return f"{op} {dst}, {src1}, {imm}"


def _rand_mul_div_inst(rng: random.Random, rd: str | None = None, rs1: str | None = None) -> str:
    op = rng.choice(MUL_DIV_OPS)
    dst = rd or rng.choice(TEMP_REGS)
    src1 = rs1 or rng.choice(TEMP_REGS)
    src2 = rng.choice(TEMP_REGS)
    return f"{op} {dst}, {src1}, {src2}"


def _rand_mem_inst(rng: random.Random) -> str:
    base = rng.choice(BASE_REGS)
    reg = rng.choice(TEMP_REGS)
    offset = rng.choice([0, 8, 16, 24, 32, 40, 48, 56])
    if rng.random() < 0.6:
        op = rng.choice(LOAD_OPS)
    else:
        op = rng.choice(STORE_OPS)
    return f"{op} {reg}, {offset}({base})"


def generate_block_instructions(block_class: str, length: int, rng: random.Random) -> list[str]:
    insts: list[str] = []

    if block_class == "alu":
        for _ in range(length):
            insts.append(_rand_alu_inst(rng))

    elif block_class == "mul_div":
        for _ in range(length):
            if rng.random() < 0.75:
                insts.append(_rand_mul_div_inst(rng))
            else:
                insts.append(_rand_alu_inst(rng))

    elif block_class == "memory":
        for _ in range(length):
            if rng.random() < 0.85:
                insts.append(_rand_mem_inst(rng))
            else:
                insts.append(_rand_alu_inst(rng))

    elif block_class == "dep_chain":
        prev_reg = rng.choice(TEMP_REGS)
        for _ in range(length):
            next_reg = rng.choice(TEMP_REGS)
            if rng.random() < 0.85:
                insts.append(_rand_alu_inst(rng, rd=next_reg, rs1=prev_reg))
            else:
                insts.append(_rand_mul_div_inst(rng, rd=next_reg, rs1=prev_reg))
            prev_reg = next_reg

    elif block_class == "mixed":
        for _ in range(length):
            r = rng.random()
            if r < 0.45:
                insts.append(_rand_alu_inst(rng))
            elif r < 0.75:
                insts.append(_rand_mem_inst(rng))
            else:
                insts.append(_rand_mul_div_inst(rng))

    else:
        raise ValueError(f"Unknown block class: {block_class}")

    return insts


def generate_blocks(out_dir: str | Path = "data/blocks", count: int = 300, seed: int = 42) -> list[Path]:
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    # Clear old .s files in target directory to avoid stale blocks
    for old_file in out_path.glob("*.s"):
        old_file.unlink()

    rng = random.Random(seed)
    n_classes = len(CLASSES)
    base_per_class = count // n_classes
    remainder = count % n_classes

    created_files: list[Path] = []
    for idx_cls, block_class in enumerate(CLASSES):
        n_cls = base_per_class + (1 if idx_cls < remainder else 0)
        for i in range(1, n_cls + 1):
            block_id = f"{block_class}_{i:03d}"
            length = rng.randint(6, 20)
            insts = generate_block_instructions(block_class, length, rng)
            file_path = out_path / f"{block_id}.s"
            content = "\n".join(f"    {inst}" for inst in insts) + "\n"
            file_path.write_text(content, encoding="utf-8")
            created_files.append(file_path)

    return created_files


if __name__ == "__main__":
    files = generate_blocks()
    print(f"Generated {len(files)} blocks in data/blocks/")
