    sd a5, 8(a1)
    sw t1, 48(a1)
    slli a2, t4, 4
    sd t3, 16(a0)
    xor a3, a5, a4
    sw a4, 56(a0)
    sw t2, 48(a1)
    or a2, t0, t2
    addi t6, t0, 34
