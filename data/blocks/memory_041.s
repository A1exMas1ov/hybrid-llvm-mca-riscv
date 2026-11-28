    add t1, a2, a3
    lw t4, 40(a1)
    lw t6, 16(a1)
    sw t5, 16(a1)
    ld t5, 24(a0)
    or a3, t1, t3
    sw a3, 32(a0)
    ld a5, 48(a1)
    ld a2, 56(a0)
    sd a2, 16(a0)
    sw t4, 0(a0)
