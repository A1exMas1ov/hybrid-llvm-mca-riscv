    slli t2, a5, 1
    and t2, t3, t1
    slli t2, t4, 4
    sub a4, a3, a2
    xor a4, a2, a4
    and t0, t3, a3
    sw a4, 8(a0)
    mul a3, t1, a3
    lw t0, 16(a0)
    mul t0, a3, a4
    lw t3, 8(a0)
