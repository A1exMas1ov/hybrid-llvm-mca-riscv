    slli t1, a2, 6
    sd t3, 16(a1)
    xor t0, a4, a4
    div a4, t1, t2
    rem a4, a2, t0
    add t2, a2, t5
    slli a4, a2, 6
    or a2, t5, a3
    addi t2, t0, 18
    div t0, a3, t3
