    sw t6, 56(a0)
    or t1, a2, t1
    div a4, t2, t6
    sw a3, 48(a1)
    ld a4, 56(a1)
    ld t5, 40(a0)
    mul t1, t1, a4
    and a4, a5, t5
    add t6, t0, a2
    or a5, t0, a3
    rem t6, t3, t6
    or t6, a5, a4
    and t5, a4, t0
    xor a4, a5, t2
