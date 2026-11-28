    ld a5, 16(a1)
    lw a3, 24(a0)
    lw t6, 32(a0)
    sub t6, a4, a3
    lw t6, 32(a1)
    rem t2, t5, a3
    slli t1, t4, 1
    sd t6, 32(a0)
    addi t5, t4, 24
    or t3, a5, a5
