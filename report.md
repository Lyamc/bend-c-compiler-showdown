TCC has only one default, non-optimizing build. The same TCC measurements appear in both the optimized and unoptimized tables for comparison.

### Optimized builds: time, size, and build assets

| Program | Compiler | Compile ms | Execute ms | EXE KiB | EXE + required runtime DLLs KiB | Generated C KiB | Object KiB | Normal build assets KiB | Output |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| hello | clang-O3 | 444.8 | 3.7 | 184.0 | 184.0 | 124.3 | 38.3 | 346.6 | match: Hello, world! |
| hello | gcc-O3 | 854.7 | 5.1 | 173.5 | 235.7 | 124.3 | 35.2 | 273.0 | match: Hello, world! |
| hello | msvc-O2 | 369.7 | 4.0 | 188.0 | 188.0 | 129.8 | 115.9 | 1270.3 | match: Hello, world! |
| hello | ftlc-O3 | 36.6 | 5.1 | 161.0 | 161.0 | 124.3 | 137.0 | 285.3 | match: Hello, world! |
| hello | tcc-default | 28.0 | crash | 72.0 | 72.0 | 124.2 | 122.9 | 124.2 | runtime failed (0xC0000005) |
| bitonic | clang-O3 | 502.7 | 41.6 | 197.0 | 197.0 | 149.2 | 54.0 | 400.2 | match: 3114826323 |
| bitonic | gcc-O3 | 1011.1 | 45.5 | 189.3 | 251.5 | 149.2 | 53.7 | 385.2 | match: 3114826323 |
| bitonic | msvc-O2 | 362.5 | 48.3 | 197.0 | 197.0 | 155.6 | 142.8 | 1323.0 | match: 3114826323 |
| bitonic | ftlc-O3 | 46.4 | 45.0 | 171.5 | 171.5 | 149.2 | 162.4 | 320.7 | match: 3114826323 |
| bitonic | tcc-default | 31.4 | 94.1 | 95.5 | 95.5 | 149.1 | 155.2 | 149.1 | match: 3114826323 |
| mandelbrot | clang-O3 | 510.1 | 15.1 | 195.0 | 195.0 | 152.3 | 51.0 | 398.4 | match: 481032205 |
| mandelbrot | gcc-O3 | 1011.9 | 11.4 | 185.3 | 247.5 | 152.3 | 48.3 | 366.6 | match: 481032205 |
| mandelbrot | msvc-O2 | 357.4 | 10.8 | 196.5 | 196.5 | 158.8 | 136.5 | 1319.9 | match: 481032205 |
| mandelbrot | ftlc-O3 | 35.5 | 17.5 | 170.5 | 170.5 | 152.3 | 165.3 | 322.8 | match: 481032205 |
| mandelbrot | tcc-default | 28.7 | 186.4 | 95.5 | 95.5 | 152.2 | 153.0 | 152.2 | match: 481032205 |
| lexer | clang-O3 | 498.2 | 12.3 | 194.0 | 194.0 | 147.1 | 50.4 | 391.5 | match: 3724777359 |
| lexer | gcc-O3 | 964.8 | 11.7 | 185.1 | 247.3 | 147.1 | 48.6 | 360.3 | match: 3724777359 |
| lexer | msvc-O2 | 357.9 | 14.3 | 194.5 | 194.5 | 153.5 | 137.2 | 1315.3 | match: 3724777359 |
| lexer | ftlc-O3 | 36.3 | 13.0 | 168.5 | 168.5 | 147.1 | 160.1 | 315.6 | match: 3724777359 |
| lexer | tcc-default | 28.9 | 97.7 | 89.5 | 89.5 | 147.0 | 147.3 | 147.0 | match: 3724777359 |

### Optimized builds: CPU and memory

| Program | Compiler | Compile peak WS MiB | Compile peak commit MiB | Compile CPU ms | Compile CPU % | Execute peak WS MiB | Execute peak commit MiB | Execute CPU ms | Execute CPU % |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| hello | clang-O3 | 94.7 | 152.4 | 437.5 | 98% | 4.1 | 1.9 | 0.0 | 0% |
| hello | gcc-O3 | 266.8 | 247.3 | 835.9 | 98% | 5.0 | 2.0 | 0.0 | 0% |
| hello | msvc-O2 | 78.3 | 77.3 | 609.4 | 165% | 4.1 | 1.9 | 0.0 | 0% |
| hello | ftlc-O3 | 47.4 | 363.5 | 109.4 | 299% | 4.5 | 21.9 | 0.0 | 0% |
| hello | tcc-default | 12.6 | 9.7 | 15.6 | 56% | — | — | — | — |
| bitonic | clang-O3 | 97.5 | 152.3 | 500.0 | 99% | 8.5 | 7.0 | 187.5 | 427% |
| bitonic | gcc-O3 | 280.6 | 263.6 | 1046.9 | 104% | 9.6 | 7.4 | 281.2 | 618% |
| bitonic | msvc-O2 | 79.3 | 83.5 | 734.4 | 203% | 9.3 | 7.9 | 265.6 | 549% |
| bitonic | ftlc-O3 | 50.1 | 363.8 | 164.1 | 353% | 9.1 | 28.1 | 343.8 | 739% |
| bitonic | tcc-default | 13.4 | 10.3 | 23.4 | 74% | 9.1 | 7.2 | 531.2 | 590% |
| mandelbrot | clang-O3 | 98.0 | 152.3 | 531.2 | 104% | 4.6 | 3.4 | 15.6 | 104% |
| mandelbrot | gcc-O3 | 280.8 | 263.1 | 1007.8 | 100% | 5.6 | 3.6 | 125.0 | 1068% |
| mandelbrot | msvc-O2 | 80.5 | 80.5 | 695.3 | 195% | 4.7 | 3.5 | 0.0 | 0% |
| mandelbrot | ftlc-O3 | 50.0 | 363.9 | 85.9 | 248% | 5.1 | 24.3 | 15.6 | 89% |
| mandelbrot | tcc-default | 13.4 | 10.3 | 31.2 | 109% | 5.0 | 3.4 | 1359.4 | 749% |
| lexer | clang-O3 | 97.3 | 152.3 | 507.8 | 102% | 4.6 | 3.3 | 0.0 | 0% |
| lexer | gcc-O3 | 279.1 | 262.0 | 945.3 | 98% | 5.5 | 3.5 | 15.6 | 136% |
| lexer | msvc-O2 | 82.4 | 83.7 | 718.8 | 201% | 4.6 | 3.3 | 15.6 | 121% |
| lexer | ftlc-O3 | 49.5 | 363.8 | 125.0 | 345% | 5.0 | 24.1 | 125.0 | 864% |
| lexer | tcc-default | 13.2 | 10.3 | 31.2 | 108% | 4.9 | 3.3 | 750.0 | 768% |

### Unoptimized builds: time, size, and build assets

| Program | Compiler | Compile ms | Execute ms | EXE KiB | EXE + required runtime DLLs KiB | Generated C KiB | Object KiB | Normal build assets KiB | Output |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| hello | clang-O0 | 313.7 | 3.7 | 208.0 | 208.0 | 124.3 | 70.2 | 402.5 | match: Hello, world! |
| hello | gcc-O0 | 550.7 | 5.4 | 226.8 | 289.0 | 124.3 | 76.1 | 464.6 | match: Hello, world! |
| hello | msvc-Od | 201.5 | 5.2 | 207.0 | 207.0 | 129.8 | 79.0 | 1233.4 | match: Hello, world! |
| hello | ftlc-O0 | 26.7 | 4.0 | 186.5 | 186.5 | 124.3 | 137.0 | 310.8 | match: Hello, world! |
| hello | tcc-default | 28.0 | crash | 72.0 | 72.0 | 124.2 | 122.9 | 124.2 | runtime failed (0xC0000005) |
| bitonic | clang-O0 | 332.1 | 76.0 | 230.5 | 230.5 | 149.2 | 96.1 | 475.8 | match: 3114826323 |
| bitonic | gcc-O0 | 601.7 | 75.7 | 246.9 | 309.1 | 149.2 | 97.7 | 611.9 | match: 3114826323 |
| bitonic | msvc-Od | 211.2 | 125.4 | 232.5 | 232.5 | 155.6 | 110.5 | 1290.6 | match: 3114826323 |
| bitonic | ftlc-O0 | 25.5 | 77.6 | 206.5 | 206.5 | 149.2 | 162.4 | 355.7 | match: 3114826323 |
| bitonic | tcc-default | 31.4 | 94.1 | 95.5 | 95.5 | 149.1 | 155.2 | 149.1 | match: 3114826323 |
| mandelbrot | clang-O0 | 331.6 | 102.4 | 233.0 | 233.0 | 152.3 | 97.4 | 482.7 | match: 481032205 |
| mandelbrot | gcc-O0 | 601.2 | 123.6 | 247.5 | 309.7 | 152.3 | 98.2 | 618.5 | match: 481032205 |
| mandelbrot | msvc-Od | 214.5 | 275.3 | 233.5 | 233.5 | 158.8 | 110.0 | 1293.4 | match: 481032205 |
| mandelbrot | ftlc-O0 | 23.2 | 105.7 | 207.0 | 207.0 | 152.3 | 165.3 | 359.3 | match: 481032205 |
| mandelbrot | tcc-default | 28.7 | 186.4 | 95.5 | 95.5 | 152.2 | 153.0 | 152.2 | match: 481032205 |
| lexer | clang-O0 | 324.5 | 69.0 | 225.5 | 225.5 | 147.1 | 90.0 | 462.6 | match: 3724777359 |
| lexer | gcc-O0 | 600.0 | 66.9 | 242.2 | 304.4 | 147.1 | 92.6 | 578.7 | match: 3724777359 |
| lexer | msvc-Od | 220.0 | 142.9 | 226.5 | 226.5 | 153.5 | 102.9 | 1281.0 | match: 3724777359 |
| lexer | ftlc-O0 | 23.1 | 57.6 | 201.5 | 201.5 | 147.1 | 160.1 | 348.6 | match: 3724777359 |
| lexer | tcc-default | 28.9 | 97.7 | 89.5 | 89.5 | 147.0 | 147.3 | 147.0 | match: 3724777359 |

### Unoptimized builds: CPU and memory

| Program | Compiler | Compile peak WS MiB | Compile peak commit MiB | Compile CPU ms | Compile CPU % | Execute peak WS MiB | Execute peak commit MiB | Execute CPU ms | Execute CPU % |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| hello | clang-O0 | 83.7 | 152.3 | 304.7 | 97% | 4.1 | 1.9 | 0.0 | 0% |
| hello | gcc-O0 | 251.6 | 237.4 | 562.5 | 102% | 5.2 | 2.1 | 0.0 | 0% |
| hello | msvc-Od | 53.2 | 51.9 | 218.8 | 108% | 4.1 | 1.9 | 0.0 | 0% |
| hello | ftlc-O0 | 32.4 | 363.5 | 23.4 | 85% | 4.5 | 21.9 | 0.0 | 0% |
| hello | tcc-default | 12.6 | 9.7 | 15.6 | 56% | — | — | — | — |
| bitonic | clang-O0 | 86.3 | 152.4 | 328.1 | 99% | 8.9 | 7.5 | 468.8 | 583% |
| bitonic | gcc-O0 | 255.7 | 241.2 | 609.4 | 101% | 10.2 | 7.9 | 500.0 | 695% |
| bitonic | msvc-Od | 54.3 | 54.3 | 203.1 | 96% | 8.8 | 7.3 | 796.9 | 648% |
| bitonic | ftlc-O0 | 37.0 | 363.8 | 15.6 | 62% | 9.2 | 28.2 | 390.6 | 477% |
| bitonic | tcc-default | 13.4 | 10.3 | 23.4 | 74% | 9.1 | 7.2 | 531.2 | 590% |
| mandelbrot | clang-O0 | 86.5 | 152.2 | 312.5 | 94% | 4.7 | 3.5 | 750.0 | 736% |
| mandelbrot | gcc-O0 | 256.0 | 241.4 | 601.6 | 100% | 5.8 | 3.7 | 890.6 | 745% |
| mandelbrot | msvc-Od | 54.6 | 54.4 | 265.6 | 124% | 4.7 | 3.5 | 2078.1 | 755% |
| mandelbrot | ftlc-O0 | 35.9 | 363.8 | 23.4 | 101% | 5.1 | 24.2 | 859.4 | 782% |
| mandelbrot | tcc-default | 13.4 | 10.3 | 31.2 | 109% | 5.0 | 3.4 | 1359.4 | 749% |
| lexer | clang-O0 | 86.0 | 152.3 | 312.5 | 96% | 4.6 | 3.3 | 500.0 | 699% |
| lexer | gcc-O0 | 255.0 | 240.6 | 578.1 | 96% | 5.7 | 3.6 | 500.0 | 630% |
| lexer | msvc-Od | 54.2 | 54.3 | 203.1 | 93% | 4.6 | 3.3 | 1015.6 | 763% |
| lexer | ftlc-O0 | 35.6 | 363.8 | 23.4 | 100% | 5.0 | 24.0 | 390.6 | 655% |
| lexer | tcc-default | 13.2 | 10.3 | 31.2 | 108% | 4.9 | 3.3 | 750.0 | 768% |
