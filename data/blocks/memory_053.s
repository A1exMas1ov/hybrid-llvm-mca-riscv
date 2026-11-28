    sd a5, 16(a1)
    lw t1, 48(a0)
    lw t2, 56(a0)
    sd t1, 16(a1)
    ld t1, 16(a0)
    or t5, t2, t3
    lw t5, 40(a0)
    slli t0, t1, 4
    slli a5, a2, 3
    lw t2, 8(a0)
    ld a5, 56(a1)
    ld t1, 24(a1)
    lw t4, 40(a1)
    xor t0, t3, a4
    sub t5, t1, t1
    sd a2, 24(a1)
    addi t4, a4, 36
    lw a3, 16(a0)
    addi a3, a3, 63
    ld t5, 24(a0)
