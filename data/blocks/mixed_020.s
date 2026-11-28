    sw a2, 48(a0)
    div a5, t6, a5
    xor t5, t3, t0
    div a2, a4, t4
    slli t0, a2, 7
    rem t2, a4, t2
    slli a3, t1, 6
    sw t6, 0(a1)
    div t0, t6, a3
    ld t1, 24(a1)
    sub t2, t5, t3
    add t6, t1, a2
    or t2, a5, t2
    addi t1, t3, 41
    xor a2, a3, t6
    or t3, a2, t4
    addi a4, t0, 42
    add t6, t4, t6
    xor t0, t3, t1
