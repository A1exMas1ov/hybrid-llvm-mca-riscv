    div a2, t2, t5
    ld a3, 24(a1)
    mul t3, t1, t1
    ld a5, 56(a1)
    div t5, a2, t6
    rem a5, t4, a2
    xor a2, t6, a5
    slli t3, t5, 3
    sd t6, 48(a1)
    mul t6, t3, t4
    add t2, t5, a3
    sd a4, 40(a0)
    ld t2, 48(a1)
    div a4, t6, t6
    sub a2, t2, t0
    lw t2, 24(a1)
    slli t6, t1, 1
