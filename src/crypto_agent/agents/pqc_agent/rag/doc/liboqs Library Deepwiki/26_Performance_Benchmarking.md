# Performance Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.CMake/toolchain_rasppi.cmake](.CMake/toolchain_rasppi.cmake)
- [.CMake/toolchain_windows-amd64.cmake](.CMake/toolchain_windows-amd64.cmake)
- [tests/ds_benchmark.h](tests/ds_benchmark.h)
- [tests/speed_common.c](tests/speed_common.c)
- [tests/speed_kem.c](tests/speed_kem.c)
- [tests/speed_sig.c](tests/speed_sig.c)
- [tests/speed_sig_stfl.c](tests/speed_sig_stfl.c)
- [tests/test_aes.c](tests/test_aes.c)
- [tests/test_kem.c](tests/test_kem.c)
- [tests/test_kem_mem.c](tests/test_kem_mem.c)
- [tests/test_sig.c](tests/test_sig.c)
- [tests/test_sig_mem.c](tests/test_sig_mem.c)
- [tests/test_sig_stfl.c](tests/test_sig_stfl.c)
- [tests/test_spdx.sh](tests/test_spdx.sh)
- [tests/tmp_store.c](tests/tmp_store.c)

</details>



This document describes the performance benchmarking framework in liboqs, which is used to measure and evaluate the computational efficiency of post-quantum cryptographic algorithms. The benchmarking tools provide standardized methods for timing key operations across different algorithms, allowing for consistent performance comparisons.

For information about correctness testing, see [Known Answer Tests (KAT)](#4.2). For information about security testing, see [Fuzzing and Security Testing](#4.4).

## Overview of Benchmarking Framework

The liboqs library includes a comprehensive benchmarking framework that measures the performance of cryptographic operations across all supported algorithms. The framework is designed to provide consistent and reliable timing measurements for key operations in both Key Encapsulation Mechanisms (KEMs) and Digital Signature schemes.

The benchmarking system is built on top of the Douglas Stebila (ds) benchmarking header, which provides platform-independent timing functionality with high precision.

```mermaid
flowchart TD
    subgraph "Benchmarking Framework"
        DS["ds_benchmark.h"] --> SPEED_KEM["speed_kem.c"]
        DS --> SPEED_SIG["speed_sig.c"]
        DS --> SPEED_SIG_STFL["speed_sig_stfl.c"]
        DS --> SPEED_COMMON["speed_common.c"]
        
        SPEED_KEM --> KEM_BENCH["KEM Benchmarks"]
        SPEED_SIG --> SIG_BENCH["Signature Benchmarks"]
        SPEED_SIG_STFL --> STFL_BENCH["Stateful Signature Benchmarks"]
        SPEED_COMMON --> COMMON_BENCH["Common Primitives Benchmarks"]
    end
    
    subgraph "Timing Operations"
        TIME_OP["TIME_OPERATION_SECONDS()"]
        TIME_OP_IT["TIME_OPERATION_ITERATIONS()"]
        TIME_OP_MAX["TIME_OPERATION_SECONDS_MAXIT()"]
    end
    
    subgraph "Benchmark Output"
        PRINT_HEADER["PRINT_TIMER_HEADER"]
        PRINT_AVG["PRINT_TIMER_AVG()"]
        PRINT_FOOTER["PRINT_TIMER_FOOTER"]
    end
    
    DS --> TIME_OP
    DS --> TIME_OP_IT
    DS --> TIME_OP_MAX
    DS --> PRINT_HEADER
    DS --> PRINT_AVG
    DS --> PRINT_FOOTER
```

Sources: [tests/ds_benchmark.h:1-308](), [tests/speed_kem.c:1-208](), [tests/speed_sig.c:1-357](), [tests/speed_sig_stfl.c:1-277](), [tests/speed_common.c:1-444]()

## Core Benchmarking Utilities

The core of the benchmarking framework is implemented in `ds_benchmark.h`, which provides macros for timing operations and calculating statistics. This header file is designed to work across different platforms and provides consistent timing measurements.

### Key Timing Macros

The benchmarking framework provides several macros for timing operations:

1. `TIME_OPERATION_SECONDS(op, op_name, secs)` - Runs an operation repeatedly for a specified number of seconds and reports statistics
2. `TIME_OPERATION_ITERATIONS(op, op_name, it)` - Runs an operation a fixed number of times and reports statistics
3. `TIME_OPERATION_SECONDS_MAXIT(op, op_name, secs, maxit, refresh)` - Runs an operation for a specified number of seconds with a maximum number of iterations

These macros collect timing data and calculate statistics such as mean execution time and standard deviation.

```mermaid
flowchart LR
    subgraph "Timing Macros"
        direction TB
        TIME_OP["TIME_OPERATION_SECONDS()"]
        TIME_OP_IT["TIME_OPERATION_ITERATIONS()"]
        TIME_OP_MAX["TIME_OPERATION_SECONDS_MAXIT()"]
    end
    
    subgraph "Timing Process"
        direction TB
        INIT["Initialize Timer"]
        START["Start Timer"]
        OP["Execute Operation"]
        STOP["Stop Timer"]
        CALC["Calculate Statistics"]
        PRINT["Print Results"]
    end
    
    TIME_OP --> INIT
    TIME_OP_IT --> INIT
    TIME_OP_MAX --> INIT
    
    INIT --> START --> OP --> STOP --> CALC --> PRINT
```

Sources: [tests/ds_benchmark.h:266-306]()

### Platform-Specific Timing

The benchmarking framework includes platform-specific implementations for high-precision timing:

- For x86/x64 platforms, it uses the RDTSC instruction
- For ARM platforms, it can use the Performance Monitoring Unit (PMU)
- For platforms without cycle counters, it falls back to using clock_gettime()

```mermaid
flowchart TD
    subgraph "Platform Detection"
        CHECK_PLATFORM{"Platform?"}
        CHECK_PLATFORM -->|"x86/x64"| RDTSC["Use RDTSC instruction"]
        CHECK_PLATFORM -->|"ARM with PMU"| PMU["Use Performance Monitoring Unit"]
        CHECK_PLATFORM -->|"Other"| CLOCK["Use clock_gettime()"]
    end
    
    subgraph "Timing Implementation"
        BENCH_RDTSC["_bench_rdtsc()"]
        BENCH_RDTSC --> PLATFORM_IMPL["Platform-specific implementation"]
        PLATFORM_IMPL --> CYCLES["Return cycle count or time"]
    end
```

Sources: [tests/ds_benchmark.h:123-152](), [tests/ds_benchmark.h:154-168]()

## Algorithm Benchmarking Tools

The liboqs library provides separate benchmarking tools for different types of cryptographic algorithms:

1. `speed_kem.c` - Benchmarks Key Encapsulation Mechanisms
2. `speed_sig.c` - Benchmarks Digital Signature schemes
3. `speed_sig_stfl.c` - Benchmarks Stateful Signature schemes
4. `speed_common.c` - Benchmarks common cryptographic primitives (AES, SHA, etc.)

### KEM Benchmarking

The KEM benchmarking tool (`speed_kem.c`) measures the performance of three key operations:

1. Key generation (`keypair`)
2. Encapsulation (`encaps`)
3. Decapsulation (`decaps`)

It can also measure the performance of a full KEM cycle (key generation, encapsulation, and decapsulation).

```mermaid
flowchart TD
    subgraph "KEM Benchmarking"
        KEM_MAIN["main()"]
        KEM_WRAPPER["kem_speed_wrapper()"]
        KEM_FULLCYCLE["fullcycletest()"]
        
        KEM_MAIN --> KEM_WRAPPER
        KEM_WRAPPER -->|"doFullCycle=true"| KEM_FULLCYCLE
        KEM_WRAPPER -->|"doFullCycle=false"| KEM_INDIVIDUAL["Benchmark Individual Operations"]
        
        KEM_INDIVIDUAL --> KEM_KEYGEN["OQS_KEM_keypair()"]
        KEM_INDIVIDUAL --> KEM_ENCAPS["OQS_KEM_encaps()"]
        KEM_INDIVIDUAL --> KEM_DECAPS["OQS_KEM_decaps()"]
        
        KEM_FULLCYCLE --> KEM_KEYGEN
        KEM_FULLCYCLE --> KEM_ENCAPS
        KEM_FULLCYCLE --> KEM_DECAPS
    end
```

Sources: [tests/speed_kem.c:20-34](), [tests/speed_kem.c:36-92](), [tests/speed_kem.c:107-207]()

### Signature Benchmarking

The signature benchmarking tool (`speed_sig.c`) measures the performance of three key operations:

1. Key generation (`keypair`)
2. Signature generation (`sign`)
3. Signature verification (`verify`)

It can also measure the performance of a full signature cycle (key generation, signing, and verification).

```mermaid
flowchart TD
    subgraph "Signature Benchmarking"
        SIG_MAIN["main()"]
        SIG_WRAPPER["sig_speed_wrapper()"]
        SIG_FULLCYCLE["fullcycle()"]
        
        SIG_MAIN --> SIG_WRAPPER
        SIG_WRAPPER -->|"doFullCycle=true"| SIG_FULLCYCLE
        SIG_WRAPPER -->|"doFullCycle=false"| SIG_INDIVIDUAL["Benchmark Individual Operations"]
        
        SIG_INDIVIDUAL --> SIG_KEYGEN["OQS_SIG_keypair()"]
        SIG_INDIVIDUAL --> SIG_SIGN["OQS_SIG_sign()"]
        SIG_INDIVIDUAL --> SIG_VERIFY["OQS_SIG_verify()"]
        
        SIG_FULLCYCLE --> SIG_KEYGEN
        SIG_FULLCYCLE --> SIG_SIGN
        SIG_FULLCYCLE --> SIG_VERIFY
    end
```

Sources: [tests/speed_sig.c:20-33](), [tests/speed_sig.c:35-96](), [tests/speed_sig.c:98-213]()

### Stateful Signature Benchmarking

The stateful signature benchmarking tool (`speed_sig_stfl.c`) is similar to the regular signature benchmarking tool but is designed to handle the unique requirements of stateful signature schemes like XMSS and LMS.

```mermaid
flowchart TD
    subgraph "Stateful Signature Benchmarking"
        STFL_MAIN["main()"]
        STFL_WRAPPER["sig_speed_wrapper()"]
        STFL_FULLCYCLE["fullcycle()"]
        
        STFL_MAIN --> STFL_WRAPPER
        STFL_WRAPPER -->|"doFullCycle=true"| STFL_FULLCYCLE
        STFL_WRAPPER -->|"doFullCycle=false"| STFL_INDIVIDUAL["Benchmark Individual Operations"]
        
        STFL_INDIVIDUAL --> STFL_KEYGEN["OQS_SIG_STFL_keypair()"]
        STFL_INDIVIDUAL --> STFL_SIGN["OQS_SIG_STFL_sign()"]
        STFL_INDIVIDUAL --> STFL_VERIFY["OQS_SIG_STFL_verify()"]
        
        STFL_FULLCYCLE --> STFL_KEYGEN
        STFL_FULLCYCLE --> STFL_SIGN
        STFL_FULLCYCLE --> STFL_VERIFY
        
        STFL_RESET["reset_secret_key()"] -.-> STFL_KEYGEN
        STFL_SIGS_TOTAL["OQS_SIG_STFL_sigs_total()"] -.-> STFL_SIGN
    end
```

Sources: [tests/speed_sig_stfl.c:29-34](), [tests/speed_sig_stfl.c:36-49](), [tests/speed_sig_stfl.c:51-150](), [tests/speed_sig_stfl.c:152-276]()

### Common Primitives Benchmarking

The common primitives benchmarking tool (`speed_common.c`) measures the performance of fundamental cryptographic operations used by the post-quantum algorithms:

1. AES-128 and AES-256 encryption
2. SHA-2 (SHA-256, SHA-384, SHA-512) hashing
3. SHA-3 (SHA3-256, SHA3-384, SHA3-512) hashing
4. SHAKE-128 and SHAKE-256 extendable output functions

```mermaid
flowchart TD
    subgraph "Common Primitives Benchmarking"
        COMMON_MAIN["main()"]
        
        COMMON_MAIN --> AES128["speed_aes128()"]
        COMMON_MAIN --> AES256["speed_aes256()"]
        COMMON_MAIN --> SHA256["speed_sha256()"]
        COMMON_MAIN --> SHA384["speed_sha384()"]
        COMMON_MAIN --> SHA512["speed_sha512()"]
        COMMON_MAIN --> SHA3["speed_sha3()"]
        COMMON_MAIN --> SHAKE128["speed_shake128()"]
        COMMON_MAIN --> SHAKE256["speed_shake256()"]
        
        AES128 --> AES128_LOAD["OQS_AES128_ECB_load_schedule()"]
        AES128 --> AES128_ENC_SCH["OQS_AES128_ECB_enc_sch()"]
        AES128 --> AES128_ENC["OQS_AES128_ECB_enc()"]
        
        AES256 --> AES256_LOAD["OQS_AES256_ECB_load_schedule()"]
        AES256 --> AES256_ENC_SCH["OQS_AES256_ECB_enc_sch()"]
        AES256 --> AES256_ENC["OQS_AES256_ECB_enc()"]
        AES256 --> AES256_CTR["OQS_AES256_CTR operations"]
        
        SHA256 --> SHA2_256["OQS_SHA2_sha256()"]
        SHA384 --> SHA2_384["OQS_SHA2_sha384()"]
        SHA512 --> SHA2_512["OQS_SHA2_sha512()"]
        
        SHA3 --> SHA3_256["OQS_SHA3_sha3_256()"]
        SHA3 --> SHA3_384["OQS_SHA3_sha3_384()"]
        SHA3 --> SHA3_512["OQS_SHA3_sha3_512()"]
        
        SHAKE128 --> SHAKE128_FN["OQS_SHA3_shake128()"]
        SHAKE256 --> SHAKE256_FN["OQS_SHA3_shake256()"]
    end
```

Sources: [tests/speed_common.c:26-56](), [tests/speed_common.c:58-101](), [tests/speed_common.c:103-121](), [tests/speed_common.c:123-141](), [tests/speed_common.c:143-161](), [tests/speed_common.c:163-190](), [tests/speed_common.c:192-217](), [tests/speed_common.c:219-244](), [tests/speed_common.c:258-443]()

## Benchmark Output Format

The benchmarking tools produce standardized output that includes:

1. Operation name
2. Number of iterations performed
3. Total execution time
4. Mean execution time (in microseconds)
5. Population standard deviation of execution time
6. Mean CPU cycles (or high-precision time on platforms without cycle counters)
7. Population standard deviation of CPU cycles

Example output format:

```
Operation                           |  Iterations | Total time (s) | Time (us): mean | pop. stdev | High-prec time (ns): mean | pop. stdev
------------------------------------ | ----------:| --------------:| ---------------:| ----------:| -------------------------:| ----------:
OQS_AES128_ECB_load+free_sch        |       1234 |          3.001 |           2.432 |       0.123 |                     2432 |        123
OQS_AES128_ECB_enc_sch              |      56789 |          3.002 |           0.053 |       0.005 |                       53 |          5
```

Sources: [tests/ds_benchmark.h:251-256](), [tests/ds_benchmark.h:264-265]()

## Command-Line Interface

Each benchmarking tool provides a command-line interface with options to customize the benchmarking process:

### Common Options

- `--algs`: List all supported algorithms
- `--duration n` or `-d n`: Run each benchmark for approximately n seconds (default varies by tool)
- `--help` or `-h`: Display usage information
- `--info` or `-i`: Display additional information about each algorithm (key sizes, security level, etc.)
- `--fullcycle` or `-f`: Benchmark the full cycle of operations instead of individual operations

### Tool-Specific Options

- `speed_common`:
  - `--msglen n` or `-m n`: Specify the message length in bytes
  - `--outlen n` or `-o n`: Specify the output length for variable-length functions (SHAKE)

- `speed_sig_stfl`:
  - `--limit10` or `-l`: Only test algorithms with a maximum of 2^10 signatures

```mermaid
flowchart TD
    subgraph "Command-Line Interface"
        CLI["Parse Command-Line Arguments"]
        CLI --> LIST_ALGS{"--algs?"}
        CLI --> DURATION{"--duration?"}
        CLI --> HELP{"--help?"}
        CLI --> INFO{"--info?"}
        CLI --> FULLCYCLE{"--fullcycle?"}
        CLI --> SINGLE_ALG{"Single algorithm?"}
        
        LIST_ALGS -->|"Yes"| PRINT_ALGS["Print Algorithms and Exit"]
        DURATION -->|"Yes"| SET_DURATION["Set Duration"]
        HELP -->|"Yes"| PRINT_HELP["Print Help and Exit"]
        INFO -->|"Yes"| SET_INFO["Enable Info Output"]
        FULLCYCLE -->|"Yes"| SET_FULLCYCLE["Enable Full Cycle Testing"]
        SINGLE_ALG -->|"Yes"| RUN_SINGLE["Run Single Algorithm"]
        SINGLE_ALG -->|"No"| RUN_ALL["Run All Algorithms"]
    end
```

Sources: [tests/speed_kem.c:129-167](), [tests/speed_sig.c:133-169](), [tests/speed_sig_stfl.c:188-226](), [tests/speed_common.c:270-312]()

## Running Benchmarks

To run the benchmarking tools, you need to build liboqs with the testing framework enabled. The benchmarking tools are built as part of the test suite.

### Example Usage

```
# Benchmark all KEM algorithms
./build/tests/speed_kem

# Benchmark a specific KEM algorithm for 10 seconds
./build/tests/speed_kem --duration 10 ML-KEM-768

# Benchmark all signature algorithms with additional info
./build/tests/speed_sig --info

# Benchmark full cycle operations for a specific signature algorithm
./build/tests/speed_sig --fullcycle ML-DSA-65

# Benchmark common primitives with custom message length
./build/tests/speed_common --msglen 1024
```

## Integration with Testing Framework

The benchmarking tools are part of the larger testing framework in liboqs. While the correctness tests ensure that the algorithms produce the expected outputs, the benchmarking tools measure their performance characteristics.

```mermaid
flowchart TD
    subgraph "Testing Framework"
        CORRECTNESS["Correctness Tests"]
        PERFORMANCE["Performance Benchmarks"]
        MEMORY["Memory Tests"]
        KAT["Known Answer Tests"]
        
        CORRECTNESS --> TEST_KEM["test_kem.c"]
        CORRECTNESS --> TEST_SIG["test_sig.c"]
        CORRECTNESS --> TEST_SIG_STFL["test_sig_stfl.c"]
        
        PERFORMANCE --> SPEED_KEM["speed_kem.c"]
        PERFORMANCE --> SPEED_SIG["speed_sig.c"]
        PERFORMANCE --> SPEED_SIG_STFL["speed_sig_stfl.c"]
        PERFORMANCE --> SPEED_COMMON["speed_common.c"]
        
        MEMORY --> TEST_KEM_MEM["test_kem_mem.c"]
        MEMORY --> TEST_SIG_MEM["test_sig_mem.c"]
        
        KAT --> KAT_KEM["kat_kem.c"]
        KAT --> KAT_SIG["kat_sig.c"]
    end
```

Sources: [tests/test_kem.c:1-422](), [tests/test_sig.c:1-357](), [tests/test_sig_stfl.c:1-1500](), [tests/test_kem_mem.c:1-230](), [tests/test_sig_mem.c:1-218]()

## Performance Considerations

When interpreting benchmark results, several factors should be considered:

1. **Platform Differences**: Performance can vary significantly across different hardware platforms and operating systems.

2. **Compiler Optimizations**: Different compiler options can affect performance. liboqs uses platform-specific optimizations when available.

3. **Algorithm Parameters**: Many algorithms have different parameter sets that trade off security for performance.

4. **Measurement Precision**: The benchmarking framework attempts to provide high-precision measurements, but there can still be variability.

For the most accurate results, it's recommended to:

- Disable hyperthreading/hardware multithreading
- Disable TurboBoost or similar dynamic frequency scaling features
- Run benchmarks when the system is otherwise idle
- Run multiple benchmarks and average the results

## Conclusion

The performance benchmarking framework in liboqs provides a standardized way to measure and compare the computational efficiency of post-quantum cryptographic algorithms. By using consistent methodology and reporting, it allows for meaningful comparisons between different algorithms and parameter sets.

The benchmarking tools are designed to be flexible and can be customized to focus on specific algorithms or operations of interest. The results can help guide algorithm selection based on performance requirements for specific applications.