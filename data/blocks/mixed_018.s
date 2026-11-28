    slli t3, a3, 6
    mul t3, t4, a3
    slli a3, a2, 3
    addi a5, a3, 53
    add t3, a5, t0
    add t5, a2, a4
    rem t5, a4, a4
    sd t4, 16(a1)
    rem t2, t6, a4
    sd a4, 48(a1)
    rem a4, a4, a5
    ld t1, 32(a1)
    ld t2, 40(a0)
    sub a3, t4, t2
    mul t2, t3, t4
    div t6, a4, a3
    mul t6, a4, t0
    div t2, t6, a5
    sub t6, t0, t3
    xor t3, a3, a5
