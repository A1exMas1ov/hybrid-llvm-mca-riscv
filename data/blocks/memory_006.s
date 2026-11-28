    lw a4, 48(a1)
    sd t6, 56(a1)
    lw a2, 56(a1)
    ld a4, 40(a1)
    or t6, a2, a5
    lw t0, 16(a1)
    ld t3, 24(a1)
    xor a5, a2, t6
    slli a5, a5, 7
    add t2, a4, a5
    sw t3, 16(a0)
    lw t4, 24(a1)
    sub t5, t4, t2
    lw t1, 40(a0)
    sd a2, 32(a0)
