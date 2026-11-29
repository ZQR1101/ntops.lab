"""Measure six Sum shapes and three dtypes with the paired CUDA benchmark."""

from phase1_sum_bench import main
import phase1_sum_bench


SHAPES = ((3, 7), (257, 33), (2048, 128), (65536, 32), (4097, 31), (8193, 65))
DTYPES = ("float32", "float16", "bfloat16")


if __name__ == "__main__":
    phase1_sum_bench.CASES = [
        (rows, width, dtype) for rows, width in SHAPES for dtype in DTYPES
    ]
    main()
