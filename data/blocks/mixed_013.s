    xor a3, t1, a3
    ld t5, 48(a0)
    ld a4, 0(a0)
    div t5, a5, t5
    and a3, t4, t6
    sw t6, 16(a0)
    div a5, t0, t5
    add t2, a4, a3
    ld t0, 48(a1)
    sw a4, 40(a1)
    rem a3, t2, t2
    slli t4, t0, 3
    mul a3, a3, t0
