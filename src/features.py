import re
from pathlib import Path

ALU_OPS = {
    "add", "sub", "xor", "and", "or", "slli", "addi", "addw", "subw",
    "addiw", "slliw", "srli", "srai", "slt", "sltu", "slti", "sltiu",
    "xori", "ori", "andi", "sll", "srl", "sra", "lui", "auipc",
}
LOAD_OPS = {"lb", "lh", "lw", "ld", "lbu", "lhu", "lwu"}
STORE_OPS = {"sb", "sh", "sw", "sd"}
MUL_DIV_OPS = {"mul", "mulh", "mulhsu", "mulhu", "mulw", "div", "divu", "rem", "remu", "divw", "divuw", "remw", "remuw"}

MEM_OPERAND_RE = re.compile(r"^-?\d+\(([a-zA-Z0-9_]+)\)$")

KNOWN_REGS = {
    "zero", "ra", "sp", "gp", "tp",
    "t0", "t1", "t2", "t3", "t4", "t5", "t6",
    "s0", "fp", "s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9", "s10", "s11",
    "a0", "a1", "a2", "a3", "a4", "a5", "a6", "a7",
} | {f"x{i}" for i in range(32)}


def _infer_block_class(block_id: str) -> str:
    for prefix in ("alu", "mul_div", "memory", "dep_chain", "mixed"):
        if block_id.startswith(prefix + "_"):
            return prefix
    return block_id.rsplit("_", 1)[0] if "_" in block_id else "unknown"


def _parse_instruction(line: str) -> tuple[str, list[str], list[str]]:
    """Return (opcode, dst_regs, src_regs) for a single RISC-V assembly line."""
    clean = line.split("#", 1)[0].split("//", 1)[0].strip()
    if not clean or clean.startswith(".") or clean.endswith(":"):
        return "", [], []

    parts = clean.split(None, 1)
    op = parts[0].lower()
    raw_ops = parts[1] if len(parts) > 1 else ""
    operands = [o.strip() for o in raw_ops.split(",") if o.strip()]

    base_op = op[2:] if op.startswith("c.") else op

    dst_regs: list[str] = []
    src_regs: list[str] = []

    if base_op in STORE_OPS and len(operands) >= 2:
        # sw rs2, offset(rs1) -> reads both rs2 and rs1
        if operands[0] in KNOWN_REGS:
            src_regs.append(operands[0])
        m = MEM_OPERAND_RE.match(operands[1])
        if m and m.group(1) in KNOWN_REGS:
            src_regs.append(m.group(1))
    elif base_op in LOAD_OPS and len(operands) >= 2:
        # lw rd, offset(rs1) -> writes rd, reads rs1
        if operands[0] in KNOWN_REGS:
            dst_regs.append(operands[0])
        m = MEM_OPERAND_RE.match(operands[1])
        if m and m.group(1) in KNOWN_REGS:
            src_regs.append(m.group(1))
    elif operands:
        # Standard R/I-type: rd, rs1, [rs2/imm]
        if operands[0] in KNOWN_REGS:
            dst_regs.append(operands[0])
        for oper in operands[1:]:
            m = MEM_OPERAND_RE.match(oper)
            if m:
                reg = m.group(1)
                if reg in KNOWN_REGS:
                    src_regs.append(reg)
            elif oper in KNOWN_REGS:
                src_regs.append(oper)

    dst_regs = [r for r in dst_regs if r not in ("zero", "x0")]
    src_regs = [r for r in src_regs if r not in ("zero", "x0")]
    return op, dst_regs, src_regs


def extract_features_from_file(file_path: str | Path) -> dict:
    path = Path(file_path)
    block_id = path.stem
    block_class = _infer_block_class(block_id)

    n_insts = 0
    n_alu = 0
    n_load = 0
    n_store = 0
    n_mul_div = 0
    n_rvc = 0

    # Tracks longest RAW chain length (number of dependent instructions) ending at each register
    reg_chain_len: dict[str, int] = {}
    max_raw_depth = 0

    lines = path.read_text(encoding="utf-8").splitlines()
    for line in lines:
        op, dst_regs, src_regs = _parse_instruction(line)
        if not op:
            continue

        n_insts += 1
        if op.startswith("c."):
            n_rvc += 1
            base_op = op[2:]
        else:
            base_op = op

        if base_op in ALU_OPS:
            n_alu += 1
        elif base_op in LOAD_OPS:
            n_load += 1
        elif base_op in STORE_OPS:
            n_store += 1
        elif base_op in MUL_DIV_OPS:
            n_mul_div += 1

        src_depths = [reg_chain_len.get(r, 0) for r in src_regs]
        cur_depth = (max(src_depths) + 1) if src_depths else 1

        if cur_depth > max_raw_depth:
            max_raw_depth = cur_depth

        for r in dst_regs:
            reg_chain_len[r] = cur_depth

    ratio_mem = (n_load + n_store) / n_insts if n_insts > 0 else 0.0

    return {
        "block_id": block_id,
        "block_class": block_class,
        "n_insts": n_insts,
        "n_alu": n_alu,
        "n_load": n_load,
        "n_store": n_store,
        "n_mul_div": n_mul_div,
        "n_rvc": n_rvc,
        "ratio_mem": ratio_mem,
        "raw_dep_depth": max_raw_depth,
    }


def extract_features_from_dir(blocks_dir: str | Path = "data/blocks") -> list[dict]:
    paths = sorted(Path(blocks_dir).glob("*.s"))
    return [extract_features_from_file(p) for p in paths]


if __name__ == "__main__":
    rows = extract_features_from_dir()
    print(f"Parsed {len(rows)} blocks")
    if rows:
        print("Sample:", rows[0])
