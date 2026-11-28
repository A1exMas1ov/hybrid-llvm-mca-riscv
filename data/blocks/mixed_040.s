    slli a2, t6, 2
    mul t4, t5, a3
    sd t5, 0(a1)
    div t4, a2, t2
    add a4, t1, t3
    lw t0, 48(a1)
    sw t1, 16(a1)
