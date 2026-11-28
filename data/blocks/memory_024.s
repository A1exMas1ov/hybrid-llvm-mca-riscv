    add t6, t2, a3
    sd t5, 56(a0)
    ld t0, 40(a0)
    or t5, a5, a2
    sd t5, 48(a0)
    sub t1, t6, t2
    and a4, a3, t1
    sd t2, 56(a1)
    lw t3, 24(a0)
    sd t2, 40(a0)
    sw a5, 56(a1)
    sw t1, 40(a1)
    sw t6, 48(a1)
