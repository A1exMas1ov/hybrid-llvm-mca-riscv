    addi a3, a5, 36
    slli a4, t6, 3
    slli t2, a4, 5
    sd t0, 32(a1)
    slli t2, t1, 6
    or a2, t0, t2
    xor a4, t2, a2
    rem a4, t0, t0
    slli t6, t3, 4
    sub t0, a2, t4
    div t2, a3, t2
    rem t5, t4, t0
    or a2, a3, t2
    sub t4, a2, t6
    add a3, t5, t0
    rem a5, t0, t1
    and t5, t0, t1
    rem t1, t5, t2
