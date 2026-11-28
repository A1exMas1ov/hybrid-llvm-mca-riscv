    slli a4, t2, 6
    or t4, t3, t3
    and t3, t0, t1
    add a4, a2, t2
    addi a5, t2, 27
    sub a5, a2, t0
    and a5, t1, t6
    add t2, t0, a2
    slli t5, a5, 2
    or a4, t3, t3
    sub t5, t3, a2
    ld a3, 8(a1)
    or t1, t4, a5
    addi a3, t2, 42
    mul a4, t4, t6
    slli a4, t3, 3
    sw a5, 0(a0)
    sw t2, 56(a1)
