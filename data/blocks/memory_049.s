    sub t1, t3, t0
    ld a4, 8(a1)
    ld a4, 56(a0)
    ld t1, 56(a0)
    or a4, t1, t4
    sd t3, 0(a1)
    sw t4, 48(a1)
    or t2, t4, t3
    or a4, a3, t0
    sd a4, 56(a0)
    ld t5, 48(a0)
    xor t0, t2, a5
    or t0, t3, a4
    sw t5, 8(a0)
    add a2, t2, t1
    ld a5, 40(a0)
