    slli a5, t0, 4
    and a3, t3, t3
    slli t6, t0, 5
    rem t6, t0, a3
    rem a5, t4, a4
    ld a4, 24(a1)
    mul t6, a3, t5
    and a5, t3, t1
    sub t3, a2, t4
    sub t4, a5, t6
    xor t2, t5, t4
    rem a3, a5, t1
    addi t2, t1, 31
