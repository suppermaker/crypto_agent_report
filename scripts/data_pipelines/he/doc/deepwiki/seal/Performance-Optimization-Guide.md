# Performance Optimization Guide

> **Relevant source files**
> * [CHANGES.md](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CHANGES.md)
> * [CMakeLists.txt](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt)
> * [NOTICE](https://github.com/pfsongzw/SEAL/blob/c9c807c3/NOTICE)
> * [README.md](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md)
> * [native/bench/CMakeLists.txt](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/CMakeLists.txt)
> * [native/examples/1_bfv_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp)
> * [native/examples/2_encoders.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp)
> * [native/examples/3_levels.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp)
> * [native/examples/4_bgv_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/4_bgv_basics.cpp)
> * [native/examples/8_performance.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/8_performance.cpp)
> * [native/examples/CMakeLists.txt](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/CMakeLists.txt)
> * [native/examples/examples.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp)
> * [native/examples/examples.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.h)
> * [native/src/seal/c/modulus.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.cpp)
> * [native/src/seal/c/modulus.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/c/modulus.h)
> * [native/src/seal/evaluator.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp)
> * [native/src/seal/evaluator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h)
> * [native/src/seal/memorymanager.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h)
> * [native/src/seal/util/common.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h)
> * [native/src/seal/util/iterator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h)
> * [native/src/seal/util/pointer.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/pointer.h)

## Purpose and Scope

This document provides best practices for optimizing Microsoft SEAL performance. It covers parameter selection strategies, operation-level optimizations (relinearization, modulus switching, rescaling), memory management techniques, hardware acceleration options, and batching strategies. For low-level implementation details of the arithmetic operations, see [Low-Level Implementation](/pfsongzw/SEAL/5-low-level-implementation). For information on running the benchmarking suite, see [Benchmarking Suite](/pfsongzw/SEAL/7.1-benchmarking-suite).

## Parameter Selection

### Polynomial Modulus Degree

The `poly_modulus_degree` (denoted N) is the most fundamental parameter affecting performance. It must be a power of 2 and directly impacts:

* **Ciphertext size**: Each ciphertext polynomial has N coefficients per RNS component
* **Computation time**: NTT operations scale as O(N log N)
* **Security level**: Higher N provides higher security
* **Multiplicative depth**: Larger N supports larger coefficient modulus

**Recommended values**: 1024, 2048, 4096, 8192, 16384, 32768

```mermaid
flowchart TD

N1024["poly_modulus_degree: 1024Security: ~128-bitMax coeff_modulus: 27 bits"]
N2048["poly_modulus_degree: 2048Security: ~128-bitMax coeff_modulus: 54 bits"]
N4096["poly_modulus_degree: 4096Security: ~128-bitMax coeff_modulus: 109 bits"]
N8192["poly_modulus_degree: 8192Security: ~128-bitMax coeff_modulus: 218 bits"]
N16384["poly_modulus_degree: 16384Security: ~128-bitMax coeff_modulus: 438 bits"]
SPEED["Faster computationSmaller ciphertextsLess depth"]
CAPACITY["Slower computationLarger ciphertextsMore depth"]
MID["Moderate performanceReasonable depth"]

    N1024 --> SPEED
    N2048 --> SPEED
    N4096 --> MID
    N8192 --> CAPACITY
    N16384 --> CAPACITY
```

**Sources**: [native/examples/1_bfv_basics.cpp L45-L83](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L45-L83)

 [README.md L73-L82](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L73-L82)

### Coefficient Modulus Selection

The `coeff_modulus` is a product of distinct primes, each up to 60 bits. It determines the noise budget and computational depth.

#### BFV/BGV Schemes

For BFV and BGV, use `CoeffModulus::BFVDefault()` for typical applications. For custom control:

```
// Example: poly_modulus_degree = 8192
// Total: 50 + 30 + 30 + 30 + 30 + 50 = 220 bits (within 218-bit limit)
parms.set_coeff_modulus(CoeffModulus::Create(8192, { 50, 30, 30, 30, 30, 50 }));
```

The last prime is the **special prime** used only at the key level. Other primes form the data level modulus chain.

**Performance tip**: Primes of size 30-50 bits offer good balance. Smaller primes (e.g., 30 bits) reduce computational cost but provide less noise budget per level.

#### CKKS Scheme

For CKKS, select primes to match the scale and depth requirements:

```
// Example: scale ≈ 2^40, depth = 3 multiplications
// First/last primes: 60 bits (special prime + highest data level)
// Middle primes: 40 bits (match scale)
parms.set_coeff_modulus(CoeffModulus::Create(8192, { 60, 40, 40, 40, 60 }));
```

**Performance tip**: Using primes that match the CKKS scale (typically 2^30 to 2^60) minimizes coefficient growth and improves precision.

**Sources**: [native/examples/1_bfv_basics.cpp L61-L101](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L61-L101)

 [native/examples/3_levels.cpp L50-L84](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp#L50-L84)

 [native/examples/5_ckks_basics.cpp L58-L121](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/5_ckks_basics.cpp#L58-L121)

### Plaintext Modulus (BFV/BGV Only)

The `plain_modulus` affects both noise consumption and batching capability.

**For batching**: Use `PlainModulus::Batching(poly_modulus_degree, bit_count)` to get a prime ≡ 1 (mod 2N)

```
// 20-bit prime supporting batching
parms.set_plain_modulus(PlainModulus::Batching(8192, 20));
```

**Performance impact**:

* Smaller `plain_modulus` → less noise consumption in multiplication → more depth
* Noise budget in fresh ciphertext ≈ log₂(coeff_modulus / plain_modulus)
* Multiplication noise consumption ≈ log₂(plain_modulus)

**Recommendation**: Use the smallest `plain_modulus` that accommodates your data range to maximize multiplicative depth.

**Sources**: [native/examples/1_bfv_basics.cpp L103-L120](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L103-L120)

 [native/examples/2_encoders.cpp L56-L62](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L56-L62)

## Operation-Level Optimizations

### Relinearization Strategy

After ciphertext-ciphertext multiplication, ciphertext size grows from 2 to 3 polynomials. Relinearization reduces it back to size 2 using `RelinKeys`.

```mermaid
flowchart TD

CT2_A["Ciphertextsize: 2cost: O(N)"]
CT3["Ciphertextsize: 3cost: O(N) per op"]
CT2_B["Ciphertextsize: 2cost: O(N)"]
SLOW["size 3 × size 2 = size 4"]
FAST["size 2 × size 2 = size 3"]

    CT3 --> SLOW
```

**Best practice**: Call `Evaluator::relinearize_inplace()` immediately after each multiplication.

```
evaluator.multiply_inplace(encrypted1, encrypted2);
evaluator.relinearize_inplace(encrypted1, relin_keys);  // Always do this
```

**Cost analysis**:

* Relinearization: ~1-2× the cost of one multiplication
* Cost of NOT relinearizing: Each subsequent operation on size-3 ciphertext is 1.5× slower
* **Recommendation**: Always relinearize after multiplication unless the ciphertext is immediately decrypted

**Sources**: [native/src/seal/evaluator.h L285-L305](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L285-L305)

 [native/examples/1_bfv_basics.cpp L316-L341](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L316-L341)

### Modulus Switching and Rescaling

Both techniques move ciphertexts down the modulus chain to manage noise, but they work differently.

#### Modulus Switching (BFV/BGV)

Modulus switching removes a prime from `coeff_modulus` without changing the plaintext scale. Use it to:

* Reduce noise for subsequent operations
* Speed up computations on lower levels

```
// BFV example
evaluator.mod_switch_to_next_inplace(encrypted);  // Drop one prime
// Noise budget preserved, computation faster
```

**When to use**:

* After additions (cheap operations that accumulate little noise)
* Before expensive operations to reduce their cost
* When noise budget is sufficient but you want faster operations

#### Rescaling (CKKS)

Rescaling removes a prime AND divides the scale by that prime's value. It's essential for managing precision in CKKS.

```
// CKKS example: scale ≈ 2^40 before multiplication
evaluator.multiply_inplace(encrypted1, encrypted2);  // scale ≈ 2^80
evaluator.relinearize_inplace(encrypted1, relin_keys);
evaluator.rescale_to_next_inplace(encrypted1);  // scale back to ≈ 2^40
```

**When to use**: After every multiplication in CKKS to keep scales aligned and manageable.

```mermaid
flowchart TD

subgraph CKKS_rescale_to_next ["CKKS: rescale_to_next"]
end

subgraph BFVBGV_mod_switch_to_next ["BFV/BGV: mod_switch_to_next"]
end

CKKS_L3["Level 3: q = {q0, q1, q2}scale: 2^80After multiply"]
CKKS_L2["Level 2: q = {q0, q1}scale: 2^40Ready for next op"]
BFV_L3["Level 3: q = {q0, q1, q2}Noise: 30 bitsCost: High"]
BFV_L2["Level 2: q = {q0, q1}Noise: 30 bits (preserved)Cost: Lower"]
```

**Performance tip**: In BFV, switch to lower levels aggressively to reduce computation cost. In CKKS, rescale must be done to maintain numerical stability, but the level reduction also improves performance.

**Sources**: [native/src/seal/evaluator.cpp L569-L730](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L569-L730)

 [native/examples/3_levels.cpp L144-L243](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp#L144-L243)

 [native/examples/5_ckks_basics.cpp L195-L287](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/5_ckks_basics.cpp#L195-L287)

### Addition vs Multiplication Cost

**Addition operations** (`add`, `sub`, `add_plain`, `sub_plain`):

* Cost: O(N × coeff_modulus_size)
* Noise consumption: ~1-2 bits
* Nearly free compared to multiplication

**Multiplication operations** (`multiply`, `square`, `multiply_plain`):

* Cost: Significantly higher due to NTT transforms and RNS operations
* Noise consumption: ~log₂(plain_modulus) bits (BFV/BGV) or scale-dependent (CKKS)
* Requires relinearization for ciphertext-ciphertext multiply

**Optimization strategy**: Structure computations to minimize multiplications. For example:

* Use Horner's method for polynomial evaluation
* Precompute and batch operations when possible
* Use `square()` instead of `multiply(x, x)` for squaring (slightly faster)

**Sources**: [native/src/seal/evaluator.cpp L155-L393](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L155-L393)

 [native/examples/8_performance.cpp L9-L566](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/8_performance.cpp#L9-L566)

## Memory Management

### Memory Pool Configuration

Microsoft SEAL uses memory pools to avoid expensive allocations. The `MemoryPoolHandle` class manages access to pools.

```mermaid
flowchart TD

GLOBAL["MemoryManager::GetPool()(Global static pool)Thread-safe, shared"]
THREADLOCAL["MemoryManager::GetPool(mm_prof_opt::mm_force_thread_local)Thread-local poolNo contention"]
NEW["MemoryManager::GetPool(mm_prof_opt::mm_force_new)Separate poolIsolated allocation"]
USER["User code needs memory"]
SLOW["Slower inmulti-threadedscenarios"]
FAST["No lock contention"]

    USER --> GLOBAL
    USER --> THREADLOCAL
    USER --> NEW
    GLOBAL --> SLOW
    THREADLOCAL --> FAST
```

**Performance recommendations**:

1. **Single-threaded applications**: Use the global pool (default)

```
// Uses global pool automatically
evaluator.multiply_inplace(encrypted1, encrypted2);
```
2. **Multi-threaded applications**: Use thread-local pools to avoid contention

```
// Each thread gets its own pool
auto pool = MemoryManager::GetPool(mm_prof_opt::mm_force_thread_local);
evaluator.multiply_inplace(encrypted1, encrypted2, pool);
```
3. **Memory-constrained environments**: Monitor pool usage

```
size_t allocated_mb = MemoryManager::GetPool().alloc_byte_count() >> 20;
cout << "Memory pool allocated: " << allocated_mb << " MB" << endl;
```

**Sources**: [native/src/seal/memorymanager.h L27-L70](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/memorymanager.h#L27-L70)

 [native/examples/examples.cpp L36-L38](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp#L36-L38)

 [README.md L148-L150](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L148-L150)

### Allocating Temporary Buffers

SEAL provides macros for efficient temporary allocations with automatic cleanup:

```
// Allocate RNS polynomial (multiple RNS components)
SEAL_ALLOCATE_GET_RNS_ITER(temp, coeff_count, coeff_modulus_size, pool);

// Allocate array of polynomials
SEAL_ALLOCATE_GET_POLY_ITER(temp_poly, poly_count, coeff_count, coeff_modulus_size, pool);

// Allocate coefficient buffer
SEAL_ALLOCATE_GET_COEFF_ITER(temp_coeff, coeff_count, pool);
```

These macros ensure proper memory pool usage and automatic cleanup, avoiding manual pointer management.

**Sources**: [native/src/seal/util/iterator.h L269-L283](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h#L269-L283)

 [native/src/seal/evaluator.cpp L463-L494](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L463-L494)

## Hardware Acceleration

### Intel HEXL Integration

Intel HEXL provides optimized implementations of low-level cryptographic primitives, offering significant speedups on Intel processors with AVX512-IFMA52 instructions.

**Build-time configuration**:

```
cmake -S . -B build -DSEAL_USE_INTEL_HEXL=ON
cmake --build build
```

**Performance impact**:

* NTT operations: 2-4× faster on supported hardware
* Modular arithmetic: 2-3× faster
* Overall scheme operations: 1.5-2.5× faster (BFV), up to 3× faster (CKKS)

**Trade-offs**:

* Binary size increases (~2-3 MB)
* Only beneficial on Intel CPUs with AVX512-IFMA52
* Adds external dependency

```mermaid
flowchart TD

HEXL_OFF["SEAL_USE_INTEL_HEXL=OFFStandard implementationPortable, smaller binary"]
HEXL_ON["SEAL_USE_INTEL_HEXL=ONIntel HEXL acceleration2-3× faster on supported CPUs"]
NTT["NTT operationsFast polynomial multiplication"]
MOD["Modular arithmeticBarrett reduction, etc."]
CPU_MATCH["Intel CPU withAVX512-IFMA52"]
CPU_OTHER["Other CPUs(no speedup)"]
```

**Recommendation**: Enable Intel HEXL if your deployment targets Intel server/desktop CPUs. For cross-platform or ARM deployments, use the standard implementation.

**Sources**: [CMakeLists.txt L216-L231](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L216-L231)

 [README.md L141-L143](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L141-L143)

 [CHANGES.md L147-L150](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CHANGES.md#L147-L150)

### Compiler Intrinsics

SEAL automatically detects and uses compiler intrinsics for improved performance:

* **MSVC**: `_umul128`, `_BitScanReverse64`
* **GCC/Clang**: `__int128`, `__builtin_clzll`, `_addcarry_u64`, `_subborrow_u64`

**Build configuration** (usually automatic):

```
cmake -S . -B build -DSEAL_USE_INTRIN=ON  # Default is ON
```

**Performance note**: Clang++ produces significantly faster code than GCC for SEAL. When possible, use Clang++ for compilation.

**Sources**: [CMakeLists.txt L275-L332](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L275-L332)

 [README.md

256](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L256-L256)

 [native/src/seal/util/common.h L1-L360](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/common.h#L1-L360)

## Batching and Encoding Strategies

### BatchEncoder Optimization

`BatchEncoder` enables SIMD-style operations on N slots (BFV/BGV) or N/2 slots (CKKS), where N = `poly_modulus_degree`.

**Batching performance benefits**:

* Single ciphertext holds N values instead of 1
* Operations are parallelized across all slots
* Speedup: Up to N× for fully vectorizable computations

```mermaid
flowchart TD

NOBATCH["Without batching:1 value per ciphertext1000 operations for 1000 values"]
DATA["1000 integersto process"]
SLOW["1000 encryptions1000 multiplications1000 decryptions"]
FAST["1 encryption1 multiplication1 decryption"]

    DATA --> NOBATCH
    DATA --> BATCH
    NOBATCH --> SLOW
    BATCH --> FAST
```

**Best practices**:

1. **Always use batching** for BFV/BGV when working with multiple values

```
BatchEncoder encoder(context);
vector<uint64_t> values(encoder.slot_count());
// Fill values...
Plaintext plain;
encoder.encode(values, plain);
```
2. **Align data to slot count**: Pad data to fill all slots for maximum efficiency

```
size_t slot_count = encoder.slot_count();  // e.g., 8192
vector<uint64_t> values(slot_count, 0);   // Initialize all slots
// Copy actual data into first elements
```
3. **Use rotations for inter-slot operations**:

```
GaloisKeys galois_keys;
keygen.create_galois_keys(galois_keys);
evaluator.rotate_rows_inplace(encrypted, 1, galois_keys);  // Shift by 1
```

**Sources**: [native/examples/2_encoders.cpp L30-L196](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L30-L196)

 [native/src/seal/evaluator.h L49-L51](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L49-L51)

### CKKS Encoding Optimization

For CKKS, encoding complex numbers benefits from specialized optimizations.

**Scale management**: Choose scale to balance precision and noise

```
// Scale ≈ 2^40 is typical
double scale = pow(2.0, 40);
CKKSEncoder encoder(context);
encoder.encode(complex_values, scale, plain);
```

**Performance tips**:

1. **Use consistent scales** across operations to avoid rescaling overhead
2. **Preallocate buffers** when encoding many plaintexts
3. **Slot count** for CKKS is N/2 (half of BFV/BGV)

**Sources**: [native/examples/5_ckks_basics.cpp L134-L193](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/5_ckks_basics.cpp#L134-L193)

 [README.md L148-L150](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L148-L150)

## NTT Form Considerations

The Number Theoretic Transform (NTT) is the polynomial multiplication workhorse.

### Scheme-Specific NTT Defaults

* **BFV/BGV**: Ciphertexts and plaintexts in coefficient form (not NTT) by default
* **CKKS**: Ciphertexts and plaintexts in NTT form by default
* **BGV v4.1+**: Ciphertexts kept in NTT form for better performance

```mermaid
flowchart TD

subgraph CKKS_Operations ["CKKS Operations"]
end

subgraph BFV_Operations ["BFV Operations"]
end

CKKS_NTT["Ciphertext alreadyin NTT form"]
CKKS_MUL["Multiply directly(fast dyadic product)"]
CKKS_RESULT["Result staysin NTT form"]
BFV_COEF["Ciphertext incoefficient form"]
BFV_NTT["Transform to NTT(internal)"]
BFV_MUL["Multiply in NTT form(fast dyadic product)"]
BFV_INTT["Transform back(internal)"]
BFV_RESULT["Result incoefficient form"]
```

**Performance implication**: CKKS avoids NTT/inverse-NTT overhead, making it faster for operations that don't require coefficient-form access.

### Manual NTT Management

For advanced use cases (e.g., pre-encoded plaintexts), use explicit transforms:

```
// Transform plaintext to NTT form for faster plain multiplication
evaluator.transform_to_ntt_inplace(plain, context.first_parms_id());
evaluator.multiply_plain_inplace(encrypted, plain);  // Faster
```

**Caution**: Manually transforming can break assumptions. Only do this when profiling shows it's beneficial.

**Sources**: [native/src/seal/evaluator.h L54-L67](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L54-L67)

 [native/examples/4_bgv_basics.cpp L147-L212](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/4_bgv_basics.cpp#L147-L212)

 [CHANGES.md L30-L31](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CHANGES.md#L30-L31)

## Benchmarking Best Practices

### Using the Performance Test Example

The `8_performance.cpp` example provides basic timing measurements:

```
// Run from build directory
./bin/sealexamples
// Select option 8
```

This measures:

* Key generation time
* Encryption/decryption throughput
* Operation latency (add, multiply, relinearize, rotate)
* Serialization throughput

**Interpretation**:

* Multiplication is 10-100× slower than addition
* Relinearization costs ~1-2× a multiplication
* Rotation costs similar to relinearization
* Serialization with Zstandard is 20-30× faster than ZLIB

**Sources**: [native/examples/8_performance.cpp L1-L566](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/8_performance.cpp#L1-L566)

### Using the Benchmarking Suite

For detailed micro-benchmarks, use the Google Benchmark-based suite:

```
# Build with benchmarks enabled
cmake -S . -B build -DSEAL_BUILD_BENCH=ON
cmake --build build

# Run benchmarks
./build/bin/sealbench --benchmark_filter=BM_BFVEncrypt
```

**Available benchmarks**:

* Key generation: `BM_KeyGen_*`
* NTT operations: `BM_NTT_*`
* BFV operations: `BM_BFV_*`
* BGV operations: `BM_BGV_*`
* CKKS operations: `BM_CKKS_*`

**Sources**: [native/bench/CMakeLists.txt L1-L74](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/CMakeLists.txt#L1-L74)

 [native/bench/bench.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.cpp)

### Performance Testing Methodology

1. **Warm up**: Run operations multiple times before timing
2. **Isolate variables**: Test one parameter change at a time
3. **Use consistent parameters**: Same `poly_modulus_degree`, `coeff_modulus` across tests
4. **Monitor memory**: Check `MemoryManager::GetPool().alloc_byte_count()`
5. **Compare configurations**: Test with/without Intel HEXL, different compilers

```mermaid
flowchart TD

BASELINE["Baseline configpoly_mod=8192coeff_mod=default"]
TEST1["Test 1:Change poly_modto 4096"]
TEST2["Test 2:Change coeff_modprimes"]
TEST3["Test 3:Enable HEXL"]
MEASURE["Measure:- Operation time- Memory usage- Noise budget"]

    BASELINE --> TEST1
    BASELINE --> TEST2
    BASELINE --> TEST3
    TEST1 --> MEASURE
    TEST2 --> MEASURE
    TEST3 --> MEASURE
```

**Sources**: [native/examples/8_performance.cpp L9-L566](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/8_performance.cpp#L9-L566)

 [native/examples/examples.cpp L36-L38](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp#L36-L38)

## Summary of Optimization Recommendations

| Optimization Area | Key Recommendations |
| --- | --- |
| **Parameters** | • Use `poly_modulus_degree` = 8192 for balance• For BFV/BGV: Use `CoeffModulus::BFVDefault()`• For CKKS: Match prime sizes to scale• Keep `plain_modulus` small (BFV/BGV) |
| **Operations** | • Always relinearize after multiplication• Rescale after CKKS multiplication• Use modulus switching in BFV to reduce cost• Minimize multiplicative depth |
| **Memory** | • Use thread-local pools for multi-threading• Monitor pool allocation size• Use SEAL allocation macros for temporaries |
| **Hardware** | • Enable Intel HEXL on Intel CPUs• Use Clang++ compiler over GCC• Enable intrinsics (default ON) |
| **Batching** | • Always use `BatchEncoder` for multiple values• Fill all slots for maximum efficiency• Precompute Galois keys for rotations |
| **NTT** | • Trust default NTT forms per scheme• CKKS is faster due to persistent NTT form• Only manually transform for proven benefit |

**Sources**: [README.md L256-L432](https://github.com/pfsongzw/SEAL/blob/c9c807c3/README.md#L256-L432)

 [native/examples/1_bfv_basics.cpp L1-L443](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L1-L443)

 [native/examples/5_ckks_basics.cpp L1-L287](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/5_ckks_basics.cpp#L1-L287)

 [CMakeLists.txt L14-L283](https://github.com/pfsongzw/SEAL/blob/c9c807c3/CMakeLists.txt#L14-L283)