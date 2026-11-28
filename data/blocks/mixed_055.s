    mul t1, t6, t6
    slli t2, a4, 6
    slli a2, t5, 3
    mul t1, t2, a4
    lw t4, 16(a1)
    mul t6, a5, t2
    rem t2, a2, t5
    and t2, t1, t0
