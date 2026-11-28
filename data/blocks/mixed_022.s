    ld t6, 40(a0)
    lw t1, 32(a1)
    ld t1, 16(a0)
    rem t0, a3, a4
    sd t3, 48(a1)
    mul t2, t2, t0
    mul a4, t3, a5
    div a4, t4, a3
    rem t2, t4, a4
    add a4, a3, a5
    or t5, a2, a2
