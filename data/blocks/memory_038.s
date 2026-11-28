    lw a4, 48(a0)
    slli a5, a4, 7
    sd t4, 8(a1)
    ld t5, 48(a1)
    lw a2, 48(a0)
    sw t4, 48(a1)
    or t1, t1, t6
    lw a5, 56(a0)
    sd t3, 24(a1)
    sd t1, 40(a1)
    sd t0, 40(a1)
    sw t4, 48(a1)
