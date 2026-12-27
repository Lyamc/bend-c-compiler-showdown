TCC has only one default, non-optimizing build. The same TCC measurements appear in both the optimized and unoptimized tables for comparison.

### Optimized builds: time, size, and build assets

| Program | Compiler | Compile ms | Execute ms | EXE KiB | EXE + required runtime DLLs KiB | Generated C KiB | Object KiB | Normal build assets KiB | Output |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| hello | clang-O3 | 482.8 | 13.5 | 190.0 | 190.0 | 115.4 | 44.1 | 349.4 | match: Hello, world! |
| hello | gcc-O3 | 890.5 | 14.4 | 180.9 | 243.1 | 115.4 | 37.4 | 272.7 | match: Hello, world! |
| hello | msvc-O2 | 382.9 | 13.4 | 193.0 | 193.0 | 120.5 | 123.2 | 1268.3 | match: Hello, world! |
| hello | ftlc-O3 | 35.1 | 3.6 | 159.5 | 159.5 | 115.4 | 127.7 | 274.9 | match: Hello, world! |
| hello | tcc-default | 29.1 | crash | 72.0 | 72.0 | 115.1 | 122.8 | 115.1 | runtime failed (0xC0000005) |
| bitonic | clang-O3 | 599.4 | 37.2 | 201.0 | 201.0 | 140.0 | 56.3 | 397.3 | match: 3114826323 |
| bitonic | gcc-O3 | 1070.9 | 40.9 | 191.9 | 254.1 | 140.0 | 49.8 | 356.3 | match: 3114826323 |
| bitonic | msvc-O2 | 489.8 | 47.7 | 199.0 | 199.0 | 146.1 | 134.7 | 1305.3 | match: 3114826323 |
| bitonic | ftlc-O3 | 37.8 | 40.0 | 170.0 | 170.0 | 140.0 | 152.4 | 310.0 | match: 3114826323 |
| bitonic | tcc-default | 30.0 | 87.6 | 92.5 | 92.5 | 139.8 | 148.1 | 139.8 | match: 3114826323 |
| mandelbrot | clang-O3 | 908.9 | 24.7 | 200.0 | 200.0 | 142.9 | 55.4 | 398.3 | match: 481032205 |
| mandelbrot | gcc-O3 | 1061.9 | 20.4 | 189.9 | 252.1 | 142.9 | 47.4 | 350.9 | match: 481032205 |
| mandelbrot | msvc-O2 | 472.1 | 21.0 | 199.5 | 199.5 | 149.0 | 135.5 | 1309.1 | match: 481032205 |
| mandelbrot | ftlc-O3 | 38.9 | 16.1 | 171.0 | 171.0 | 142.9 | 155.3 | 313.9 | match: 481032205 |
| mandelbrot | tcc-default | 29.8 | 203.8 | 93.5 | 93.5 | 142.7 | 148.7 | 142.7 | match: 481032205 |
| lexer | clang-O3 | 526.6 | 20.6 | 199.0 | 199.0 | 138.1 | 53.9 | 391.1 | match: 3724777359 |
| lexer | gcc-O3 | 1029.1 | 21.8 | 189.1 | 251.3 | 138.1 | 46.7 | 341.2 | match: 3724777359 |
| lexer | msvc-O2 | 487.1 | 21.3 | 197.5 | 197.5 | 144.2 | 133.9 | 1302.6 | match: 3724777359 |
| lexer | ftlc-O3 | 37.2 | 13.2 | 167.0 | 167.0 | 138.1 | 150.5 | 305.1 | match: 3724777359 |
| lexer | tcc-default | 30.9 | 96.7 | 87.0 | 87.0 | 137.9 | 142.8 | 137.9 | match: 3724777359 |

### Optimized builds: CPU and memory

| Program | Compiler | Compile peak WS MiB | Compile peak commit MiB | Compile CPU ms | Compile CPU % | Execute peak WS MiB | Execute peak commit MiB | Execute CPU ms | Execute CPU % |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| hello | clang-O3 | 94.9 | 156.3 | 476.6 | 99% | 14.3 | 8.9 | 15.6 | 116% |
| hello | gcc-O3 | 268.0 | 248.3 | 898.4 | 101% | 14.4 | 8.9 | 15.6 | 109% |
| hello | msvc-O2 | 77.1 | 74.1 | 562.5 | 147% | 14.3 | 8.9 | 0.0 | 0% |
| hello | ftlc-O3 | 48.3 | 363.3 | 164.1 | 466% | 4.5 | 21.9 | 0.0 | 0% |
| hello | tcc-default | 13.0 | 10.1 | 15.6 | 54% | — | — | — | — |
| bitonic | clang-O3 | 97.8 | 156.4 | 585.9 | 98% | 18.8 | 14.2 | 140.6 | 386% |
| bitonic | gcc-O3 | 280.5 | 263.2 | 1062.5 | 99% | 18.9 | 14.2 | 250.0 | 585% |
| bitonic | msvc-O2 | 86.8 | 84.5 | 726.6 | 148% | 19.4 | 14.7 | 218.8 | 439% |
| bitonic | ftlc-O3 | 54.2 | 363.6 | 148.4 | 394% | 8.9 | 27.9 | 250.0 | 652% |
| bitonic | tcc-default | 13.7 | 10.5 | 31.2 | 104% | 18.8 | 14.1 | 453.1 | 517% |
| mandelbrot | clang-O3 | 98.8 | 156.5 | 921.9 | 101% | 14.8 | 10.4 | 15.6 | 63% |
| mandelbrot | gcc-O3 | 281.2 | 263.7 | 1046.9 | 99% | 14.9 | 10.4 | 31.2 | 153% |
| mandelbrot | msvc-O2 | 86.5 | 90.3 | 734.4 | 156% | 14.9 | 10.5 | 15.6 | 75% |
| mandelbrot | ftlc-O3 | 53.8 | 363.6 | 109.4 | 284% | 5.1 | 24.2 | 125.0 | 775% |
| mandelbrot | tcc-default | 13.4 | 10.3 | 31.2 | 105% | 14.8 | 10.4 | 1531.2 | 712% |
| lexer | clang-O3 | 98.0 | 156.2 | 531.2 | 101% | 14.8 | 10.4 | 31.2 | 152% |
| lexer | gcc-O3 | 280.7 | 263.2 | 1000.0 | 97% | 14.9 | 10.3 | 15.6 | 81% |
| lexer | msvc-O2 | 83.3 | 87.0 | 687.5 | 141% | 14.8 | 10.4 | 125.0 | 587% |
| lexer | ftlc-O3 | 52.2 | 362.6 | 140.6 | 377% | 5.0 | 24.1 | 15.6 | 119% |
| lexer | tcc-default | 13.2 | 10.1 | 31.2 | 101% | 14.7 | 10.3 | 703.1 | 671% |

### Unoptimized builds: time, size, and build assets

| Program | Compiler | Compile ms | Execute ms | EXE KiB | EXE + required runtime DLLs KiB | Generated C KiB | Object KiB | Normal build assets KiB | Output |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| hello | clang-O0 | 351.2 | 12.2 | 209.0 | 209.0 | 115.4 | 73.7 | 398.1 | match: Hello, world! |
| hello | gcc-O0 | 577.6 | 14.6 | 227.8 | 290.0 | 115.4 | 76.1 | 452.9 | match: Hello, world! |
| hello | msvc-Od | 209.5 | 13.2 | 208.0 | 208.0 | 120.5 | 82.3 | 1227.4 | match: Hello, world! |
| hello | ftlc-O0 | 21.6 | 3.9 | 183.5 | 183.5 | 115.4 | 127.7 | 298.9 | match: Hello, world! |
| hello | tcc-default | 29.1 | crash | 72.0 | 72.0 | 115.1 | 122.8 | 115.1 | runtime failed (0xC0000005) |
| bitonic | clang-O0 | 353.7 | 77.0 | 227.5 | 227.5 | 140.0 | 94.5 | 462.0 | match: 3114826323 |
| bitonic | gcc-O0 | 601.1 | 96.0 | 246.2 | 308.4 | 140.0 | 94.8 | 572.8 | match: 3114826323 |
| bitonic | msvc-Od | 218.5 | 98.8 | 229.5 | 229.5 | 146.1 | 107.5 | 1278.2 | match: 3114826323 |
| bitonic | ftlc-O0 | 23.3 | 72.1 | 200.5 | 200.5 | 140.0 | 152.4 | 340.5 | match: 3114826323 |
| bitonic | tcc-default | 30.0 | 87.6 | 92.5 | 92.5 | 139.8 | 148.1 | 139.8 | match: 3114826323 |
| mandelbrot | clang-O0 | 347.2 | 118.3 | 231.0 | 231.0 | 142.9 | 97.3 | 471.2 | match: 481032205 |
| mandelbrot | gcc-O0 | 613.7 | 135.7 | 247.8 | 309.9 | 142.9 | 96.5 | 587.7 | match: 481032205 |
| mandelbrot | msvc-Od | 217.9 | 279.0 | 232.5 | 232.5 | 149.0 | 110.0 | 1283.6 | match: 481032205 |
| mandelbrot | ftlc-O0 | 26.0 | 107.3 | 203.0 | 203.0 | 142.9 | 155.3 | 345.9 | match: 481032205 |
| mandelbrot | tcc-default | 29.8 | 203.8 | 93.5 | 93.5 | 142.7 | 148.7 | 142.7 | match: 481032205 |
| lexer | clang-O0 | 353.6 | 60.4 | 224.0 | 224.0 | 138.1 | 90.1 | 452.3 | match: 3724777359 |
| lexer | gcc-O0 | 598.3 | 72.2 | 242.0 | 304.2 | 138.1 | 90.5 | 550.0 | match: 3724777359 |
| lexer | msvc-Od | 217.2 | 101.8 | 224.5 | 224.5 | 144.2 | 102.2 | 1270.9 | match: 3724777359 |
| lexer | ftlc-O0 | 23.4 | 57.2 | 196.5 | 196.5 | 138.1 | 150.5 | 334.6 | match: 3724777359 |
| lexer | tcc-default | 30.9 | 96.7 | 87.0 | 87.0 | 137.9 | 142.8 | 137.9 | match: 3724777359 |

### Unoptimized builds: CPU and memory

| Program | Compiler | Compile peak WS MiB | Compile peak commit MiB | Compile CPU ms | Compile CPU % | Execute peak WS MiB | Execute peak commit MiB | Execute CPU ms | Execute CPU % |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| hello | clang-O0 | 83.9 | 156.5 | 335.9 | 96% | 14.3 | 8.9 | 15.6 | 118% |
| hello | gcc-O0 | 251.5 | 237.2 | 546.9 | 95% | 14.6 | 9.0 | 15.6 | 107% |
| hello | msvc-Od | 53.9 | 52.0 | 226.6 | 108% | 14.3 | 9.0 | 15.6 | 117% |
| hello | ftlc-O0 | 33.9 | 360.2 | 15.6 | 72% | 4.5 | 21.9 | 0.0 | 0% |
| hello | tcc-default | 13.0 | 10.1 | 15.6 | 54% | — | — | — | — |
| bitonic | clang-O0 | 86.8 | 156.2 | 359.4 | 102% | 19.0 | 14.4 | 406.2 | 514% |
| bitonic | gcc-O0 | 255.6 | 241.0 | 585.9 | 97% | 19.5 | 14.6 | 578.1 | 602% |
| bitonic | msvc-Od | 58.9 | 60.0 | 335.9 | 154% | 19.2 | 14.7 | 640.6 | 672% |
| bitonic | ftlc-O0 | 37.5 | 363.6 | 15.6 | 67% | 9.3 | 28.2 | 453.1 | 628% |
| bitonic | tcc-default | 13.7 | 10.5 | 31.2 | 104% | 18.8 | 14.1 | 453.1 | 517% |
| mandelbrot | clang-O0 | 86.3 | 156.5 | 328.1 | 94% | 14.9 | 10.5 | 765.6 | 672% |
| mandelbrot | gcc-O0 | 256.4 | 241.6 | 609.4 | 99% | 15.1 | 10.5 | 984.4 | 702% |
| mandelbrot | msvc-Od | 57.9 | 58.4 | 218.8 | 100% | 14.9 | 10.5 | 2093.8 | 756% |
| mandelbrot | ftlc-O0 | 37.1 | 363.7 | 70.3 | 267% | 5.1 | 24.3 | 859.4 | 763% |
| mandelbrot | tcc-default | 13.4 | 10.3 | 31.2 | 105% | 14.8 | 10.4 | 1531.2 | 712% |
| lexer | clang-O0 | 86.6 | 156.3 | 367.2 | 104% | 14.8 | 10.4 | 375.0 | 620% |
| lexer | gcc-O0 | 254.5 | 240.1 | 585.9 | 98% | 15.0 | 10.4 | 500.0 | 690% |
| lexer | msvc-Od | 56.6 | 57.9 | 273.4 | 127% | 14.8 | 10.4 | 703.1 | 695% |
| lexer | ftlc-O0 | 36.2 | 363.7 | 85.9 | 368% | 5.0 | 24.1 | 390.6 | 683% |
| lexer | tcc-default | 13.2 | 10.1 | 31.2 | 101% | 14.7 | 10.3 | 703.1 | 671% |
