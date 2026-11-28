    sw a5, 24(a1)
    sd t4, 0(a0)
    mul t2, a4, a4
    addi t0, a3, 52
    ld a3, 16(a1)
    xor a3, t6, t6
    sw t0, 56(a0)
    lw t3, 40(a0)
    sub t3, t4, t3
    sw a3, 32(a1)
    mul a2, t3, t0
    and a3, t6, t1
    mul t6, a3, t3
    slli a5, t3, 7
    mul t0, t1, t6
    sw t1, 32(a1)
