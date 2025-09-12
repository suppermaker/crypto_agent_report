# Performance Benchmarks

> **Relevant source files**
> * [dotnet/examples/1_BFV_Basics.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/1_BFV_Basics.cs)
> * [dotnet/examples/2_Encoders.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/2_Encoders.cs)
> * [dotnet/examples/3_Levels.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/3_Levels.cs)
> * [native/examples/1_bfv_basics.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp)
> * [native/examples/2_encoders.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp)
> * [native/examples/3_levels.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/3_levels.cpp)
> * [native/examples/examples.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/examples.h)
> * [native/src/seal/util/clang.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/clang.h)
> * [native/src/seal/util/defines.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/defines.h)
> * [native/src/seal/util/gcc.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/gcc.h)
> * [native/src/seal/util/msvc.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/msvc.h)
> * [native/src/seal/util/uintarith.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.cpp)
> * [native/src/seal/util/uintarith.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h)
> * [native/tests/seal/util/uintarith.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/util/uintarith.cpp)

This page documents the performance characteristics, benchmarking methodologies, and optimization strategies for the Microsoft SEAL library. Understanding these aspects is crucial for developing efficient homomorphic encryption applications, as the performance of homomorphic operations can vary significantly based on parameter choices and implementation techniques.

## Performance Factors in Homomorphic Encryption

Homomorphic encryption operations are computationally intensive by nature. Several factors affect the performance of Microsoft SEAL:

### Parameter Selection Impact

```mermaid
flowchart TD

A["Parameter Selection"]
B["PolyModulusDegree"]
C["CoeffModulus"]
D["PlainModulus(BFV/BGV only)"]
B1["Larger = More operationsbut slower performance"]
B2["Controls ciphertext size"]
B3["Values: 1024 to 32768"]
C1["Controls noise budget"]
C2["Bit-length constrainedby PolyModulusDegree"]
C3["Affects operation speed"]
D1["Affects noise consumptionin multiplication"]
D2["Smaller = better performance"]
D3["Batching requiresspecial primes"]
E["Security Level"]
F["ComputationalComplexity"]
G["MemoryUsage"]

    A --> B
    A --> C
    A --> D
    B --> B1
    B --> B2
    B --> B3
    C --> C1
    C --> C2
    C --> C3
    D --> D1
    D --> D2
    D --> D3
    E --> A
    F --> A
    G --> A
```

Sources: [native/examples/1_bfv_basics.cpp L43-L121](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp#L43-L121)

 [native/examples/3_levels.cpp L84-L92](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/3_levels.cpp#L84-L92)

Parameter selection is the most critical factor affecting performance:

| Parameter | Impact on Performance | Considerations |
| --- | --- | --- |
| Polynomial Modulus Degree | Larger values enable more complex computations but slow down all operations | Recommended values: 1024, 2048, 4096, 8192, 16384, 32768 |
| Coefficient Modulus | Larger values provide more noise budget but consume more memory and slow operations | Maximum bit-length depends on polynomial modulus degree |
| Plain Modulus | Affects noise budget consumption in multiplication | Keep as small as possible for best performance |

### Computational Complexity of Operations

Different homomorphic operations have varying computational costs:

* **Addition**: Relatively inexpensive in terms of noise budget consumption and computational cost
* **Multiplication**: Much more expensive, consumes significant noise budget
* **Rotation**: Expensive operation, requires special Galois keys
* **Relinearization**: Important optimization for multiplication chains, but has its own computational cost

### Memory Usage Considerations

Memory usage is a significant concern with homomorphic encryption:

* Ciphertext sizes depend directly on polynomial modulus degree
* Operations like multiplication increase ciphertext size (before relinearization)
* Memory pools and management strategies are crucial for efficient application design

Sources: [native/examples/1_bfv_basics.cpp L228-L265](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp#L228-L265)

 [native/examples/1_bfv_basics.cpp L347-L402](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp#L347-L402)

## Benchmark Methodology

```mermaid
flowchart TD

A["Microsoft SEALBenchmarking"]
B["Core Componentsto Benchmark"]
C["BenchmarkMetrics"]
D["Example PerformanceTest"]
B1["Encryption/Decryption"]
B2["Homomorphic Operations"]
B3["Key Generation"]
B4["Encoding/Decoding"]
C1["Operation Time"]
C2["Memory Usage"]
C3["Noise BudgetConsumption"]
D1["example_performance_test()"]
E["PerformanceVariability Factors"]
E1["CompilerOptimizations"]
E2["HardwareCapabilities"]
E3["ParameterSettings"]

    A --> B
    A --> C
    A --> D
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    C --> C1
    C --> C2
    C --> C3
    D --> D1
    E --> E1
    E --> E2
    E --> E3
```

Sources: [native/examples/examples.h

37](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/examples.h#L37-L37)

 [native/examples/3_levels.cpp L249-L285](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/3_levels.cpp#L249-L285)

Microsoft SEAL includes performance testing functionality through the `example_performance_test()` function, which benchmarks basic operations like:

* Key generation time
* Encryption and decryption speed
* Homomorphic operation performance (addition, multiplication, rotation)
* Memory usage patterns
* Noise budget consumption

When running benchmarks, it's important to:

1. Use consistent test environments for comparable results
2. Test with realistic parameter sets for your application
3. Measure both time and memory consumption
4. Consider noise budget consumption alongside raw speed

## Performance Optimization Strategies

### Relinearization

Relinearization is a crucial optimization technique that reduces ciphertext size after multiplication, improving both performance and noise growth characteristics.

```mermaid
flowchart TD

A["Multiplication WithoutRelinearization"]
B["Ciphertext SizeGrows: size1 + size2 - 1"]
C["Increased NoiseBudget Consumption"]
D["Higher Memory Usage"]
E["Slower SubsequentOperations"]
F["Multiplication WithRelinearization"]
G["Ciphertext SizeRemains at 2"]
H["Controlled NoiseBudget Consumption"]
I["Optimized Memory Usage"]
J["Faster SubsequentOperations"]
K["RelinearizationTrade-offs"]
L["Requires AdditionalRelinKeys"]
M["Has Its OwnComputational Cost"]
N["Best Applied AfterEach Multiplication"]

    A --> B
    A --> C
    A --> D
    A --> E
    F --> G
    F --> H
    F --> I
    F --> J
    K --> L
    K --> M
    K --> N
```

Sources: [native/examples/1_bfv_basics.cpp L329-L402](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp#L329-L402)

As shown in the BFV basics example, relinearization significantly improves noise budget usage:

* Without relinearization, a simple computation reaches zero noise budget
* With relinearization, the same computation preserves significant noise budget
* The trade-off is the additional computation time of the relinearization operation itself

### Modulus Switching

Modulus switching reduces the coefficient modulus size during computation, which:

1. Decreases ciphertext size
2. Speeds up subsequent operations
3. Can preserve noise budget effectively when used at strategic points

```mermaid
flowchart TD

A["Modulus SwitchingChain"]
B["Key Level(Highest)"]
C["Data Level 1"]
D["Data Level 2"]
E["..."]
F["Lowest Level"]
B1["Key Generation"]
B2["Encrypted Data"]
C1["Fresh Ciphertexts"]
C2["Large Parameters"]
D1["Switch toImprove Performance"]
F1["Smallest Ciphertexts"]
F2["Transfer Efficiency"]

    A -->|Special Prime| B
    B -->|Special Prime| C
    C -->|After SomeComputation| D
    D -->|After SomeComputation| E
    E -->|Before Decryption| F
    B -->|Special Prime| B1
    B -->|Not Used For| B2
    C -->|Highest Data Level| C1
    C -->|Most Noise Budget| C2
    D -->|After SomeComputation| D1
    F -->|After SignificantComputation| F1
    F -->|Before Decryption| F2
```

Sources: [native/examples/3_levels.cpp L197-L222](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/3_levels.cpp#L197-L222)

 [native/examples/3_levels.cpp L246-L268](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/3_levels.cpp#L246-L268)

The SEAL example demonstrates that modulus switching:

* Can reduce ciphertext size significantly without affecting correctness
* Sometimes has no effect on noise budget (when done at the right time)
* Can dramatically improve performance for deep computation chains
* Is particularly important for the BGV and CKKS schemes

### Batching

Batching (using `BatchEncoder` for BFV/BGV or `CKKSEncoder` for CKKS) allows processing multiple values in parallel, dramatically improving throughput:

| Without Batching | With Batching |
| --- | --- |
| Process one value per ciphertext | Process N values per ciphertext (N = poly_modulus_degree or N = poly_modulus_degree/2) |
| Inefficient use of ciphertext space | Full utilization of ciphertext space |
| No parallelization | Vector operations performed in parallel |
| Slower for vector operations | Much faster for vector operations |

Sources: [native/examples/2_encoders.cpp L30-L204](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L30-L204)

 [dotnet/examples/2_Encoders.cs L33-L206](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/2_Encoders.cs#L33-L206)

## Low-Level Performance Optimizations

Microsoft SEAL incorporates numerous low-level optimizations for different platforms and hardware capabilities:

```mermaid
flowchart TD

A["Low-LevelOptimizations"]
B["Platform Detection"]
C["Compiler-SpecificOptimizations"]
D["HardwareAcceleration"]
E["MemoryManagement"]
B1["Windows"]
B2["Unix-like"]
C1["MSVC"]
C2["GCC"]
C3["Clang"]
D1["SEAL_USE_INTRIN"]
D2["SIMD Instructions"]
D3["Optimized Arithmetic"]
E1["Memory Pools"]
E2["Aligned Allocation"]
E3["Custom Iterators"]

    A --> B
    A --> C
    A --> D
    A --> E
    B --> B1
    B --> B2
    C --> C1
    C --> C2
    C --> C3
    D --> D1
    D --> D2
    D --> D3
    E --> E1
    E --> E2
    E --> E3
```

Sources: [native/src/seal/util/defines.h L73-L144](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/defines.h#L73-L144)

 [native/src/seal/util/msvc.h L1-L96](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/msvc.h#L1-L96)

 [native/src/seal/util/gcc.h L1-L96](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/gcc.h#L1-L96)

 [native/src/seal/util/clang.h L1-L82](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/clang.h#L1-L82)

### Platform-Specific Optimizations

SEAL detects the platform and compiler to use optimized implementations:

1. **System detection**: * Windows (`SEAL_SYSTEM_WINDOWS`) * Unix-like systems (`SEAL_SYSTEM_UNIX_LIKE`) * Others (`SEAL_SYSTEM_OTHER`)
2. **Compiler detection**: * Microsoft Visual C++ (`SEAL_COMPILER_MSVC`) * Clang (`SEAL_COMPILER_CLANG`) * GCC (`SEAL_COMPILER_GCC`)
3. **Compiler-specific optimizations**: * Intrinsic functions for core operations * Specialized assembly instructions * Optimized memory alignment

Sources: [native/src/seal/util/defines.h L73-L100](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/defines.h#L73-L100)

### Arithmetic Optimizations

Critical arithmetic operations are heavily optimized through:

1. **Intrinsic functions**: * `_umul128` for 64-bit multiplication (MSVC) * `_BitScanReverse64` for bit scanning (MSVC) * `__builtin_clzll` for leading zero count (GCC/Clang) * `__int128` for 128-bit arithmetic (GCC/Clang)
2. **Conditional compilation**: * Different implementations based on available hardware features * Fallback to generic implementations when specialized ones aren't available
3. **Specialized algorithms**: * Optimized algorithms for different arithmetic operations * Memory-efficient implementations

Sources: [native/src/seal/util/msvc.h L60-L87](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/msvc.h#L60-L87)

 [native/src/seal/util/gcc.h L30-L95](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/gcc.h#L30-L95)

 [native/src/seal/util/clang.h L24-L78](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/clang.h#L24-L78)

 [native/src/seal/util/uintarith.h L20-L547](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h#L20-L547)

## Performance Trade-offs

### Security vs. Performance

Higher security requires larger parameters, which impacts performance:

| Security Level | Parameter Impact | Performance Impact |
| --- | --- | --- |
| 128-bit | Baseline parameters | Baseline performance |
| 192-bit | Larger coefficient modulus | Slower operations, more memory |
| 256-bit | Even larger parameters | Significantly slower operations |

### Scheme-Specific Considerations

Each encryption scheme has unique performance characteristics:

| Scheme | Strengths | Performance Considerations |
| --- | --- | --- |
| BFV | Exact integer arithmetic | Efficient with batching, multiplication is costly |
| BGV | Exact integer arithmetic | Similar to BFV, modulus switching is more important |
| CKKS | Real/complex number support | Approximate results, scale management affects performance |

Sources: [native/examples/2_encoders.cpp L206-L346](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L206-L346)

 [dotnet/examples/2_Encoders.cs L208-L347](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/2_Encoders.cs#L208-L347)

### Multiplication Depth vs. Performance

The multiplicative depth of your computation circuit has the biggest impact on parameter selection and performance:

1. **Shallow circuits** (few multiplications): * Can use smaller parameters * Better performance * Lower memory usage
2. **Deep circuits** (many multiplications): * Require larger parameters * Need techniques like relinearization and modulus switching * More memory usage * Slower operations

The examples demonstrate how performance degrades with multiplication depth but can be significantly improved with proper use of relinearization and modulus switching.

Sources: [native/examples/1_bfv_basics.cpp L253-L269](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp#L253-L269)

 [native/examples/3_levels.cpp L223-L296](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/3_levels.cpp#L223-L296)

## Conclusion

Achieving optimal performance with Microsoft SEAL requires:

1. Careful parameter selection based on your security requirements and computational needs
2. Strategic use of optimization techniques like relinearization and modulus switching
3. Proper utilization of batching when possible
4. Awareness of platform-specific optimizations
5. Consideration of the trade-offs between performance, security, and precision

For specific benchmarking code examples, refer to the `example_performance_test()` function in the examples directory.