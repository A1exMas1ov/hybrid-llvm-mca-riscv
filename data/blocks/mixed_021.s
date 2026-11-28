    sd t2, 56(a0)
    lw t2, 8(a0)
    lw a4, 16(a1)
    xor t6, t2, a2
    rem a4, a2, t3
    mul a3, t3, t1
    mul a3, a5, t5
    and t5, t3, t0
    lw t6, 8(a1)
    addi a2, t3, 2
    add t0, t6, a5
    mul t3, a5, t5
