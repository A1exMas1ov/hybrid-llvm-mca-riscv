    mul a5, a2, t1
    slli t2, t3, 4
    addi t3, a3, 4
    div t4, t6, t1
    mul a5, a5, a2
    sd t6, 16(a1)
    lw t2, 40(a0)
    sw a5, 40(a0)
    sub t2, a5, t5
    xor t4, t0, t6
    or a4, t5, t0
    or t1, t2, t2
    div t5, t4, t4
    and a3, t6, t3
    sub a4, t4, a5
    rem a3, a4, t4
    mul t3, a3, a4
    div t6, t2, t4
