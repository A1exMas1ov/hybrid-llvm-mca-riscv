    mul t2, a3, t1
    div t5, t2, t1
    and t6, t5, a3
    and t0, t6, t2
    slli a3, t0, 2
    addi t1, a3, 31
    add t0, t1, a5
