    lw t0, 32(a0)
    div t0, a3, a4
    lw t1, 8(a1)
    rem t5, a4, a4
    rem t5, t5, t3
    rem a4, t5, t2
    and t6, t1, a2
    ld a5, 0(a0)
    rem t0, t1, a3
