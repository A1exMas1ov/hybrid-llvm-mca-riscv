    sd t4, 48(a0)
    slli t6, t1, 1
    ld t6, 0(a1)
    addi t1, t2, 47
    add t4, t5, t2
    lw t3, 0(a0)
    rem a4, a3, t4
    rem t4, t1, t6
    mul t4, t6, t1
    lw t0, 16(a1)
