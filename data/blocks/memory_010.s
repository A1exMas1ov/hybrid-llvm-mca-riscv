    lw t4, 8(a1)
    lw t2, 16(a1)
    ld a5, 16(a1)
    lw t4, 48(a0)
    sw t4, 48(a1)
    ld a4, 24(a0)
    or t4, t0, t6
    sw t6, 24(a0)
    ld t3, 16(a0)
    lw t2, 40(a0)
    ld a3, 56(a1)
    sub a4, t4, t0
    sd t4, 32(a1)
    or a5, t3, t4
    lw t4, 8(a0)
    sd t6, 24(a1)
    and t5, a5, t4
    ld t5, 24(a1)
    sw a5, 0(a0)
