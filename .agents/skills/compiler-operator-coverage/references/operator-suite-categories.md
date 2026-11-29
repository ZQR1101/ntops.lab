# Operator Suite Categories

Use this when assembling a representative compiler validation set.

## Suggested 20-Case Suite

1. unary elementwise
2. binary elementwise
3. fused elementwise chain
4. broadcast elementwise
5. masked where/select
6. fill
7. copy
8. cast
9. transpose
10. strided/view indexing
11. scalar sum reduction
12. scalar max reduction
13. axis sum
14. axis max/min
15. row-wise softmax
16. log-softmax
17. layernorm
18. matmul/dot
19. multi-output rotary-style fused op
20. attention-like fused loop

## Coverage Tags

Tag each case with:

- `arith`
- `math`
- `tensor.extract`
- `index`
- `mem.store`
- `reduce`
- `scf.for`
- `scf.if`
- `linalg`
- `backend_intrinsic`
