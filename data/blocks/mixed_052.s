    xor t5, a2, t1
    sub t6, t2, t0
    ld t5, 8(a1)
    sw t3, 8(a0)
    ld t1, 0(a1)
    lw a5, 48(a1)
    slli t0, t6, 2
    add t4, t1, t1
    sd a2, 40(a0)
    mul t0, t2, t6
    rem t0, t1, t5
    slli t3, t2, 7
    ld a2, 40(a1)
    addi a2, t1, 17
    sw t5, 40(a0)
    sd t0, 0(a0)
    rem t3, t4, t0
