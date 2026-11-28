    slli a3, t5, 6
    lw t1, 56(a1)
    lw t2, 32(a1)
    sw t6, 56(a0)
    ld a3, 48(a1)
    lw t2, 24(a0)
    or a3, a2, t4
    lw t4, 32(a0)
    sd t4, 0(a0)
    sub t4, t0, t3
    sd a5, 40(a0)
    sd t2, 48(a1)
    sw a5, 0(a0)
    sw t2, 32(a1)
    sw a5, 32(a1)
    ld t5, 32(a0)
    ld t6, 40(a0)
    sw a2, 16(a0)
    lw t2, 32(a1)
    add t6, a5, t2
