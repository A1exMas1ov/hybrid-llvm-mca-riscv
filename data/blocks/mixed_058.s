    sw t2, 8(a0)
    mul t6, a5, a5
    mul a2, t4, t6
    mul t2, a4, a3
    or t0, t4, t4
    or t6, t6, t1
    mul t1, t6, a2
    xor t0, t5, t6
    div a2, t0, t6
    or t6, t2, t6
    xor t0, t4, t4
    sd t6, 48(a1)
    ld t3, 48(a0)
    lw t2, 56(a1)
    sub t6, t1, t4
    xor t6, a5, a5
    lw t4, 16(a1)
    sd a4, 8(a1)
    addi t3, t4, 49
    sub t3, a3, t2
