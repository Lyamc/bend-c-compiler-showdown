### Optimized builds: time, size, and build assets

| Program | Compiler | Compile ms | Execute ms | EXE KiB | EXE + required runtime DLLs KiB | Generated C KiB | Object KiB | Normal build assets KiB | Output |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| hello | clang-O3 | 1104.1 | 22.5 | 190.0 | 190.0 | 115.4 | 44.1 | 349.4 | match: Hello, world! |
| hello | gcc-O3 | 1804.0 | 23.9 | 180.9 | 243.1 | 115.4 | 37.4 | 272.7 | match: Hello, world! |
| hello | msvc-O2 | 690.7 | 21.3 | 193.0 | 193.0 | 120.5 | 123.2 | 1268.2 | match: Hello, world! |
| hello | ftlc-O3 | 58.1 | 8.0 | 161.5 | 161.5 | 115.4 | 127.8 | 276.9 | match: Hello, world! |
| bitonic | clang-O3 | 1484.9 | 61.5 | 201.0 | 201.0 | 140.0 | 56.3 | 397.3 | match: 3114826323 |
| bitonic | gcc-O3 | 2214.8 | 69.5 | 191.9 | 254.1 | 140.0 | 49.8 | 356.3 | match: 3114826323 |
| bitonic | msvc-O2 | 901.3 | 79.3 | 199.0 | 199.0 | 146.1 | 134.7 | 1305.3 | match: 3114826323 |
| bitonic | ftlc-O3 | 59.5 | crash | 173.5 | 173.5 | 140.0 | 152.6 | 313.5 | SIGSEGV |
| mandelbrot | clang-O3 | 2005.3 | 34.9 | 200.0 | 200.0 | 142.9 | 55.4 | 398.3 | match: 481032205 |
| mandelbrot | gcc-O3 | 2319.3 | 36.0 | 189.9 | 252.1 | 142.9 | 47.4 | 350.9 | match: 481032205 |
| mandelbrot | msvc-O2 | 884.9 | 33.4 | 199.5 | 199.5 | 149.0 | 135.5 | 1309.0 | match: 481032205 |
| mandelbrot | ftlc-O3 | 64.8 | 34.7 | 175.0 | 175.0 | 142.9 | 155.6 | 317.9 | match: 481032205 |
| lexer | clang-O3 | 1299.5 | 37.2 | 199.0 | 199.0 | 138.1 | 53.9 | 391.1 | match: 3724777359 |
| lexer | gcc-O3 | 2210.9 | 35.9 | 189.1 | 251.3 | 138.1 | 46.7 | 341.2 | match: 3724777359 |
| lexer | msvc-O2 | 913.4 | 35.4 | 197.5 | 197.5 | 144.2 | 133.9 | 1302.6 | match: 3724777359 |
| lexer | ftlc-O3 | 71.0 | crash | 168.5 | 168.5 | 138.1 | 150.6 | 306.6 | SIGSEGV |

### Optimized builds: CPU and memory

| Program | Compiler | Compile peak WS MiB | Compile peak commit MiB | Compile CPU ms | Compile CPU % | Execute peak WS MiB | Execute peak commit MiB | Execute CPU ms | Execute CPU % |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| hello | clang-O3 | 94.5 | 156.3 | 1031.2 | 94% | 14.3 | 8.9 | 15.6 | 69% |
| hello | gcc-O3 | 267.9 | 248.3 | 1703.1 | 95% | 14.4 | 8.9 | 15.6 | 66% |
| hello | msvc-O2 | 77.5 | 73.0 | 1054.7 | 153% | 14.3 | 8.9 | 15.6 | 73% |
| hello | ftlc-O3 | 48.1 | 363.4 | 187.5 | 324% | 4.5 | 21.9 | 0.0 | 0% |
| bitonic | clang-O3 | 98.5 | 156.2 | 1359.4 | 92% | 19.6 | 14.9 | 265.6 | 432% |
| bitonic | gcc-O3 | 281.0 | 263.5 | 2000.0 | 90% | 20.6 | 15.9 | 312.5 | 434% |
| bitonic | msvc-O2 | 87.9 | 87.8 | 1203.1 | 134% | 20.2 | 15.7 | 375.0 | 487% |
| bitonic | ftlc-O3 | 51.4 | 363.7 | 218.8 | 368% | — | — | — | — |
| mandelbrot | clang-O3 | 98.5 | 156.4 | 1835.9 | 92% | 14.8 | 10.4 | 93.8 | 269% |
| mandelbrot | gcc-O3 | 281.7 | 264.0 | 2070.3 | 89% | 14.9 | 10.4 | 46.9 | 113% |
| mandelbrot | msvc-O2 | 87.4 | 89.1 | 1164.1 | 132% | 14.8 | 10.4 | 125.0 | 402% |
| mandelbrot | ftlc-O3 | 51.8 | 363.8 | 195.3 | 298% | 20.1 | 38.9 | 218.8 | 611% |
| lexer | clang-O3 | 98.0 | 161.4 | 1210.9 | 93% | 14.8 | 10.4 | 125.0 | 336% |
| lexer | gcc-O3 | 280.7 | 263.1 | 2039.1 | 92% | 14.9 | 10.3 | 31.2 | 92% |
| lexer | msvc-O2 | 84.4 | 85.5 | 1234.4 | 136% | 14.8 | 10.4 | 140.6 | 397% |
| lexer | ftlc-O3 | 50.6 | 363.6 | 156.2 | 233% | — | — | — | — |

### Unoptimized builds: time, size, and build assets

| Program | Compiler | Compile ms | Execute ms | EXE KiB | EXE + required runtime DLLs KiB | Generated C KiB | Object KiB | Normal build assets KiB | Output |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| hello | clang-O0 | 873.4 | 21.2 | 209.0 | 209.0 | 115.4 | 73.7 | 398.1 | match: Hello, world! |
| hello | gcc-O0 | 1316.9 | 24.7 | 227.8 | 290.0 | 115.4 | 76.1 | 452.9 | match: Hello, world! |
| hello | msvc-Od | 419.3 | 22.9 | 208.0 | 208.0 | 120.5 | 82.3 | 1227.4 | match: Hello, world! |
| hello | ftlc-O0 | 65.5 | 5.2 | 184.5 | 184.5 | 115.4 | 127.8 | 299.9 | match: Hello, world! |
| bitonic | clang-O0 | 980.0 | 124.1 | 227.5 | 227.5 | 140.0 | 94.5 | 462.0 | match: 3114826323 |
| bitonic | gcc-O0 | 1400.3 | 163.5 | 246.2 | 308.4 | 140.0 | 94.8 | 572.8 | match: 3114826323 |
| bitonic | msvc-Od | 437.6 | 153.5 | 229.5 | 229.5 | 146.1 | 107.5 | 1278.1 | match: 3114826323 |
| bitonic | ftlc-O0 | 43.7 | crash | 213.0 | 213.0 | 140.0 | 152.6 | 353.0 | SIGSEGV |
| mandelbrot | clang-O0 | 899.4 | 177.8 | 231.0 | 231.0 | 142.9 | 97.3 | 471.2 | match: 481032205 |
| mandelbrot | gcc-O0 | 1313.0 | 199.5 | 247.8 | 309.9 | 142.9 | 96.5 | 587.7 | match: 481032205 |
| mandelbrot | msvc-Od | 436.6 | 421.8 | 232.5 | 232.5 | 149.0 | 110.0 | 1283.5 | match: 481032205 |
| mandelbrot | ftlc-O0 | 39.4 | 196.5 | 223.0 | 223.0 | 142.9 | 155.6 | 365.9 | match: 481032205 |
| lexer | clang-O0 | 901.8 | 101.5 | 224.0 | 224.0 | 138.1 | 90.1 | 452.3 | match: 3724777359 |
| lexer | gcc-O0 | 1266.9 | 127.2 | 242.0 | 304.2 | 138.1 | 90.5 | 550.0 | match: 3724777359 |
| lexer | msvc-Od | 375.1 | 162.6 | 224.5 | 224.5 | 144.2 | 102.2 | 1270.9 | match: 3724777359 |
| lexer | ftlc-O0 | 38.6 | crash | 200.0 | 200.0 | 138.1 | 150.6 | 338.1 | SIGSEGV |

### Unoptimized builds: CPU and memory

| Program | Compiler | Compile peak WS MiB | Compile peak commit MiB | Compile CPU ms | Compile CPU % | Execute peak WS MiB | Execute peak commit MiB | Execute CPU ms | Execute CPU % |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| hello | clang-O0 | 84.6 | 156.2 | 796.9 | 91% | 14.3 | 8.9 | 15.6 | 74% |
| hello | gcc-O0 | 251.5 | 237.2 | 1187.5 | 90% | 14.5 | 9.0 | 15.6 | 67% |
| hello | msvc-Od | 53.9 | 54.1 | 398.4 | 96% | 14.3 | 8.9 | 15.6 | 68% |
| hello | ftlc-O0 | 33.9 | 363.4 | 54.7 | 87% | 4.5 | 21.9 | 0.0 | 0% |
| bitonic | clang-O0 | 86.2 | 158.9 | 820.3 | 84% | 20.1 | 15.6 | 609.4 | 478% |
| bitonic | gcc-O0 | 255.9 | 241.1 | 1265.6 | 90% | 20.5 | 15.6 | 828.1 | 507% |
| bitonic | msvc-Od | 58.6 | 58.6 | 492.2 | 112% | 19.9 | 15.3 | 921.9 | 546% |
| bitonic | ftlc-O0 | 36.8 | 363.7 | 31.2 | 72% | — | — | — | — |
| mandelbrot | clang-O0 | 85.7 | 158.9 | 781.2 | 87% | 14.8 | 10.4 | 1140.6 | 642% |
| mandelbrot | gcc-O0 | 256.4 | 241.5 | 1226.6 | 93% | 15.1 | 10.4 | 1375.0 | 688% |
| mandelbrot | msvc-Od | 58.3 | 58.3 | 367.2 | 84% | 14.9 | 10.5 | 3218.8 | 770% |
| mandelbrot | ftlc-O0 | 37.3 | 363.8 | 62.5 | 159% | 41.3 | 60.1 | 1406.2 | 717% |
| lexer | clang-O0 | 86.2 | 161.3 | 789.1 | 88% | 14.8 | 10.4 | 625.0 | 630% |
| lexer | gcc-O0 | 254.8 | 240.1 | 1171.9 | 93% | 15.0 | 10.4 | 890.6 | 700% |
| lexer | msvc-Od | 56.5 | 60.5 | 390.6 | 104% | 14.8 | 10.4 | 1125.0 | 679% |
| lexer | ftlc-O0 | 36.6 | 363.7 | 85.9 | 221% | — | — | — | — |
