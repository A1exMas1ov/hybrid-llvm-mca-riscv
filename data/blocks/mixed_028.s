    div t2, a2, t3
    slli a5, a2, 6
    or t0, t2, t2
    div t3, t1, a3
    addi t2, a3, 18
    sub t1, t2, a5
    and t4, a4, t0
    rem t3, t6, t4
    lw a3, 56(a0)
    div a3, t1, a5
    ld t5, 56(a0)
    ld a3, 32(a1)
    or a4, t0, t1
    sd t6, 24(a1)
    slli t2, a2, 2
