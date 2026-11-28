    div t4, t3, a4
    mul t6, t4, a5
    ld t1, 48(a0)
    sw a5, 8(a0)
    addi t0, t3, 10
    sw t3, 32(a0)
    lw t0, 48(a0)
    slli t2, a5, 3
    div a5, a3, a5
    addi a5, t3, 27
    addi t3, a5, 63
    ld t6, 0(a1)
