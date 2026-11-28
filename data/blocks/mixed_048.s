    slli t6, a4, 7
    lw a3, 0(a0)
    sub a3, t3, t6
    sw t2, 48(a1)
    ld a3, 8(a1)
    mul t5, t0, t5
    div t2, t5, a2
    rem a2, t6, t0
    sw t2, 0(a0)
    addi t5, a2, 49
    slli t1, a3, 2
    div t5, t5, a3
    xor t1, a2, t1
    lw a2, 32(a0)
