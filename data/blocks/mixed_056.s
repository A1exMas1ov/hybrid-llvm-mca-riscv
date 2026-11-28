    ld a2, 8(a0)
    mul a3, t0, t2
    or t2, t1, a5
    slli t5, a3, 6
    add t5, a4, t1
    lw a3, 40(a0)
    sd a4, 56(a1)
    add t1, t6, t0
    div t3, a2, a3
    rem a4, t3, t1
    ld a4, 16(a1)
    rem t4, t5, t4
    rem t1, a3, t2
    sub a2, t2, a3
    sub t4, a3, t2
    ld t0, 32(a0)
    sw a5, 24(a1)
