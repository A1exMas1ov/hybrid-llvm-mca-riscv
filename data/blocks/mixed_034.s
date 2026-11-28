    lw t0, 24(a1)
    ld a2, 56(a1)
    ld a2, 40(a1)
    mul t4, a2, t1
    add t4, a2, t0
    lw a3, 8(a0)
    rem t6, a3, t3
    addi t6, t4, 63
    or a3, t0, t1
    rem t5, a2, t1
    addi t0, t1, 60
    add a3, t0, t3
    add t3, t5, t4
    sub a3, t4, t6
    and t3, t0, t2
    and a3, a5, t6
    lw t0, 24(a1)
