    mul a2, a2, t6
    mul a5, t4, a5
    ld a2, 16(a0)
    sw a2, 40(a0)
    mul a4, t6, t3
    div t5, a5, t3
    or a4, t3, a3
    div a4, t3, t5
    div t0, t0, a5
    ld t6, 56(a0)
    sd t6, 40(a0)
    and a5, t5, t0
    mul a3, t5, t1
    ld a2, 8(a0)
    and a4, t1, a3
    sd a3, 48(a1)
    rem a3, t2, a4
