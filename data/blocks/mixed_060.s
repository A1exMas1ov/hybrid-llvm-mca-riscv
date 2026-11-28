    rem a3, a4, t3
    slli t2, t6, 7
    addi t4, t3, 58
    lw a5, 56(a0)
    slli a5, a5, 5
    mul t2, t1, t1
    or a3, a2, t4
    slli t3, t5, 6
    div a3, a2, t4
    slli a5, a5, 1
    addi t3, a5, 53
    rem t2, t3, a2
    ld a4, 48(a0)
    xor t3, a2, t0
    sd a5, 40(a0)
    mul t0, t5, t5
