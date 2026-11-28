    ld t3, 48(a0)
    addi a4, t4, 14
    addi t1, t0, 59
    or a3, t1, a2
    lw a2, 0(a0)
    xor a3, a3, t6
    and t2, t5, t6
    and t5, a4, a3
    xor t4, t2, a3
    xor a5, t4, a4
    slli t5, t5, 2
    sd a4, 8(a1)
    mul t2, t0, t0
