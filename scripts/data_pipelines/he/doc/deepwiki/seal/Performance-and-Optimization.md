# Performance and Optimization

> **Relevant source files**
> * [native/bench/bench.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.cpp)
> * [native/bench/bench.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.h)
> * [native/bench/bfv.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bfv.cpp)
> * [native/bench/bgv.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bgv.cpp)
> * [native/bench/ckks.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/ckks.cpp)
> * [native/bench/keygen.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/keygen.cpp)
> * [native/bench/ntt.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/ntt.cpp)
> * [native/examples/1_bfv_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp)
> * [native/examples/2_encoders.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp)
> * [native/examples/3_levels.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp)
> * [native/examples/examples.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp)
> * [native/examples/examples.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.h)

This section covers performance measurement and optimization strategies for Microsoft SEAL. It provides an overview of the benchmarking infrastructure and key performance considerations when designing homomorphic encryption applications.

For detailed information about the benchmarking suite structure and how to run benchmarks, see [Benchmarking Suite](/pfsongzw/SEAL/7.1-benchmarking-suite). For specific optimization techniques and best practices, see [Performance Optimization Guide](/pfsongzw/SEAL/7.2-performance-optimization-guide).

For understanding the computational costs of specific operations, see [Evaluator - Homomorphic Operations](/pfsongzw/SEAL/4.3-evaluator-homomorphic-operations). For noise budget management strategies, see [Noise Budget and Modulus Switching](/pfsongzw/SEAL/3.3-noise-budget-and-modulus-switching).

## Performance Factors Overview

SEAL's performance depends on several interrelated factors that affect both computational speed and memory usage. Understanding these factors is essential for building efficient homomorphic encryption applications.

### Critical Performance Parameters

| Parameter | Impact on Performance | Impact on Security | Typical Range |
| --- | --- | --- | --- |
| `poly_modulus_degree` | Polynomial operations scale as O(n log n) via NTT | Higher degree = higher security | 1024, 2048, 4096, 8192, 16384, 32768 |
| `coeff_modulus` size | Larger modulus = more RNS components = slower | Larger modulus = higher security | 27-881 bits (varies with degree) |
| `plain_modulus` (BFV/BGV) | Larger modulus = more noise consumption | No direct security impact | 20-60 bits typical |
| Modulus chain depth | More levels = more multiplications possible | No direct security impact | 3-10 levels typical |

**Sources:** [native/examples/1_bfv_basics.cpp L46-L120](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L46-L120)

### Operation Cost Hierarchy

Different homomorphic operations have vastly different computational costs:

```mermaid
flowchart TD

subgraph Operation_Costs_Relative ["Operation Costs (Relative)"]
end

ADD["Add/SubtractCost: ~1xNoise: minimal"]
MULPLAIN["Multiply by PlaintextCost: ~5xNoise: low"]
SQUARE["SquareCost: ~10xNoise: highSize: 2→3"]
MULCT["Multiply CiphertextsCost: ~15xNoise: highSize: 2→3"]
RELIN["RelinearizationCost: ~20xNoise: moderateSize: 3→2"]
ROTATE["RotationCost: ~25xNoise: moderateRequires Galois keys"]
MODSWITCH["Modulus SwitchingCost: ~3xNoise: preserves budget"]
RESCALE["Rescale (CKKS)Cost: ~3xReduces scale & level"]

    ADD --> MULPLAIN
    MULPLAIN --> SQUARE
    SQUARE --> MULCT
    MULCT --> RELIN
    RELIN --> ROTATE
    MODSWITCH --> MULCT
    RESCALE --> MULCT
```

**Sources:** [native/examples/1_bfv_basics.cpp L270-L324](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L270-L324)

 [native/examples/3_levels.cpp L245-L291](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp#L245-L291)

## Benchmarking Infrastructure

SEAL provides a comprehensive benchmarking suite built on Google Benchmark to measure performance across all supported schemes and operations.

### BMEnv Benchmark Environment

The `BMEnv` class provides a pre-initialized environment for benchmarking, avoiding expensive setup costs during measurements:

```mermaid
flowchart TD

subgraph Helper_Methods ["Helper Methods"]
end

subgraph BMEnv_Setup_Process ["BMEnv Setup Process"]
end

RANDOM["Randomization Methods• randomize_ct_bfv/bgv/ckks• randomize_pt_bfv/bgv/ckks• randomize_message_uint64/double• randomize_poly_rns"]
GETTER["Getter Methods• context(), parms()• encryptor(), evaluator()• pt(), ct()• safe_scale()"]
PARMS["EncryptionParametersInput: parms"]
CONTEXT["SEALContextsec_level_type::none(for experimental params)"]
KEYGEN["KeyGenerator"]
KEYS["Pre-generated Keys• SecretKey• PublicKey• RelinKeys• GaloisKeys"]
OBJECTS["Pre-initialized Objects• Encryptor• Decryptor• BatchEncoder/CKKSEncoder• Evaluator"]
BUFFERS["Pre-allocated Buffers• Plaintext vector (2)• Ciphertext vector (3)• Message vectors"]

    PARMS --> CONTEXT
    CONTEXT --> KEYGEN
    KEYGEN --> KEYS
    CONTEXT --> OBJECTS
    OBJECTS --> BUFFERS
```

**Sources:** [native/bench/bench.h L23-L349](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.h#L23-L349)

### Benchmark Organization

Benchmarks are organized by category and automatically registered for multiple parameter sets:

```mermaid
flowchart TD

subgraph Registration ["Registration"]
end

subgraph Benchmark_Categories ["Benchmark Categories"]
end

KEYGEN_BM["KeyGen Benchmarks• bm_keygen_secret• bm_keygen_public• bm_keygen_relin• bm_keygen_galois"]
BFV_BM["BFV Benchmarks• bm_bfv_encrypt_*• bm_bfv_decrypt• bm_bfv_encode/decode_batch• bm_bfv_add/mul/square• bm_bfv_modswitch_inplace• bm_bfv_relin_inplace• bm_bfv_rotate_*"]
BGV_BM["BGV Benchmarks• bm_bgv_encrypt_*• bm_bgv_decrypt• bm_bgv_encode/decode_batch• bm_bgv_add/mul/square• bm_bgv_modswitch_inplace• bm_bgv_relin_inplace• bm_bgv_rotate_*• bm_bgv_to/from_ntt_inplace"]
CKKS_BM["CKKS Benchmarks• bm_ckks_encrypt_*• bm_ckks_decrypt• bm_ckks_encode/decode_double• bm_ckks_add/mul/square• bm_ckks_rescale_inplace• bm_ckks_relin_inplace• bm_ckks_rotate"]
NTT_BM["NTT Benchmarks• bm_util_ntt_forward• bm_util_ntt_inverse• bm_util_ntt_*low_level• bm_util_ntt*_lazy"]
MACRO["SEAL_BENCHMARK_REGISTERMacro"]
FAMILY["register_bm_family()Function"]
PARAMS["Parameter SetsFrom GetDefaultCoeffModulus128()"]

    PARAMS --> FAMILY
    FAMILY --> MACRO
```

**Sources:** [native/bench/bench.cpp L20-L152](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.cpp#L20-L152)

 [native/bench/bench.h L359-L428](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.h#L359-L428)

### Benchmark Execution Flow

The benchmark suite follows a specific initialization and execution pattern:

```mermaid
sequenceDiagram
  participant Main
  participant Init
  participant Precomp
  participant Register
  participant Run
  participant Report

  Main->Init: Initialize(&argc, argv)
  Main->Precomp: Create bm_parms_vec
  Main->Register: from GetDefaultCoeffModulus128()
  Main->Run: Create BMEnv for each
  Run->Report: parameter set (BFV, BGV, CKKS)
  Note over Precomp: Heavy precomputation
  Note over Register: Registers all benchmark
```

**Sources:** [native/bench/bench.cpp L156-L222](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.cpp#L156-L222)

### Example Benchmark Implementation

Each benchmark follows a consistent pattern using the `BMEnv` infrastructure:

```
// Example from bm_bfv_mul_ct
void bm_bfv_mul_ct(State &state, shared_ptr<BMEnv> bm_env)
{
    vector<Ciphertext> &ct = bm_env->ct();
    for (auto _ : state)
    {
        state.PauseTiming();
        bm_env->randomize_ct_bfv(ct[0]);
        bm_env->randomize_ct_bfv(ct[1]);
        
        state.ResumeTiming();
        bm_env->evaluator()->multiply(ct[0], ct[1], ct[2]);
    }
}
```

Key pattern:

1. **Pause timing** during setup to exclude initialization overhead
2. **Randomize input data** using scheme-specific methods
3. **Resume timing** to measure only the operation of interest
4. **Execute operation** using pre-initialized objects

**Sources:** [native/bench/bfv.cpp L160-L172](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bfv.cpp#L160-L172)

 [native/bench/bgv.cpp L171-L183](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bgv.cpp#L171-L183)

 [native/bench/ckks.cpp L176-L191](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/ckks.cpp#L176-L191)

## Memory Management Impact

SEAL uses a custom memory pool system that significantly impacts performance:

```mermaid
flowchart TD

subgraph Performance_Impact ["Performance Impact"]
end

subgraph Memory_Pool_System ["Memory Pool System"]
end

MANAGER["MemoryManagerGlobal pool manager"]
GLOBAL["Global Memory PoolDefault allocation"]
THREAD["Thread-Local PoolsOptional per-thread"]
FIXED["Fixed PoolPre-allocated size"]
ALLOC["Allocation SpeedPool: O(1)System: O(log n)"]
FRAG["FragmentationPool: MinimalSystem: Variable"]
PARALLEL["ParallelizationThread-local poolsavoid contention"]

    MANAGER --> GLOBAL
    MANAGER --> THREAD
    MANAGER --> FIXED
    GLOBAL --> ALLOC
    THREAD --> PARALLEL
    FIXED --> FRAG
```

The benchmarking infrastructure tracks memory pool usage:

```
// Memory tracking in examples.cpp
size_t megabytes = MemoryManager::GetPool().alloc_byte_count() >> 20;
cout << "[" << setw(7) << right << megabytes << " MB] "
     << "Total allocation from the memory pool" << endl;
```

**Sources:** [native/examples/examples.cpp L36-L38](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp#L36-L38)

 [native/bench/bench.cpp L207-L208](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.cpp#L207-L208)

 [native/bench/bench.cpp L220-L221](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.cpp#L220-L221)

## Performance Testing Example

SEAL includes a performance test example that users can run interactively:

```mermaid
flowchart TD

subgraph Example_Suite ["Example Suite"]
end

EX1["1: BFV Basics"]
EX2["2: Encoders"]
EX3["3: Levels"]
EX4["4: BGV Basics"]
EX5["5: CKKS Basics"]
EX6["6: Rotation"]
EX7["7: Serialization"]
EX8["8: Performance Testexample_performance_test()"]
MAIN["main() LoopInteractive Menu"]
MEMTRACK["Memory Pool TrackingMemoryManager::GetPool()"]

    MAIN --> EX8
    MAIN --> MEMTRACK
    EX8 --> MEMTRACK
```

**Sources:** [native/examples/examples.cpp L9-L105](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp#L9-L105)

 [native/examples/examples.h

37](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.h#L37-L37)

## Key Performance Metrics

When benchmarking or optimizing SEAL applications, focus on these metrics:

| Metric | Description | How to Measure | Typical Impact |
| --- | --- | --- | --- |
| **Throughput** | Operations per second | Benchmark iterations / time | 100x variance across operations |
| **Latency** | Time per operation | Individual benchmark timing | µs to ms range |
| **Memory Usage** | Pool allocation size | `MemoryManager::GetPool().alloc_byte_count()` | 10-1000 MB typical |
| **Noise Budget** | Remaining computation capacity | `Decryptor::invariant_noise_budget()` | Decreases with each multiplication |
| **Ciphertext Size** | Storage/transmission cost | `Ciphertext::size()` | 2-3 polynomials (grows with multiplication) |
| **Batch Utilization** | Slots used vs available | Message size / slot count | 1-100% efficiency |

**Sources:** [native/examples/1_bfv_basics.cpp L240-L241](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L240-L241)

 [native/examples/3_levels.cpp

208](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp#L208-L208)

## Optimization Strategy Decision Tree

```mermaid
flowchart TD

START["Application Requirements"]
COMPUTE["Computation Type?"]
EXACT["Exact IntegerArithmetic"]
APPROX["ApproximateReal/Complex"]
DEPTH["MultiplicativeDepth?"]
SHALLOW["< 5 levels"]
MEDIUM["5-10 levels"]
DEEP[""]
PARALLEL["Parallelizable?"]
YES_PAR["Yes: Use BatchingBatchEncoder/CKKSEncoder"]
NO_PAR["No: Single valueper ciphertext"]
SCHEME_BFV["Use BFVExact arithmeticModulus switching"]
SCHEME_BGV["Use BGVExact arithmeticBetter for depth"]
SCHEME_CKKS["Use CKKSApproximate arithmeticRescaling"]
PARAM_SMALL["Small Parametersn=4096, log(q)≈110"]
PARAM_MEDIUM["Medium Parametersn=8192, log(q)≈220"]
PARAM_LARGE["Large Parametersn=16384, log(q)≈440"]

    START --> COMPUTE
    COMPUTE --> EXACT
    COMPUTE --> APPROX
    EXACT --> DEPTH
    DEPTH --> SHALLOW
    DEPTH --> MEDIUM
    DEPTH --> DEEP
    SHALLOW --> PARALLEL
    MEDIUM --> PARALLEL
    DEEP --> PARALLEL
```

**Sources:** [native/examples/1_bfv_basics.cpp L13-L42](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L13-L42)

 [native/examples/2_encoders.cpp L30-L50](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L30-L50)

 [native/examples/2_encoders.cpp L206-L223](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L206-L223)

## NTT Performance Considerations

Number Theoretic Transform (NTT) is a critical performance component. SEAL provides both high-level and low-level NTT benchmarks:

```mermaid
flowchart TD

subgraph Performance_Characteristics ["Performance Characteristics"]
end

subgraph NTT_API_Levels ["NTT API Levels"]
end

HIGH["High-Level APIEvaluator::transform_to_ntt()Evaluator::transform_from_ntt()"]
LOW["Low-Level APIntt_negacyclic_harvey()inverse_ntt_negacyclic_harvey()"]
LAZY["Lazy Reductionntt_negacyclic_harvey_lazy()inverse_ntt_negacyclic_harvey_lazy()"]
OVERHEAD["High-Level: Safety checks+validation overhead"]
SPEED["Low-Level: Direct executionMinimal overhead"]
OPTIM["Lazy: Deferred reductionFaster but needs care"]

    HIGH --> OVERHEAD
    LOW --> SPEED
    LAZY --> OPTIM
```

Benchmark functions test all three levels:

* `bm_util_ntt_forward` / `bm_util_ntt_inverse` - High-level API
* `bm_util_ntt_forward_low_level` / `bm_util_ntt_inverse_low_level` - Direct calls
* `bm_util_ntt_forward_low_level_lazy` / `bm_util_ntt_inverse_low_level_lazy` - Lazy reduction

**Sources:** [native/bench/ntt.cpp L19-L109](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/ntt.cpp#L19-L109)

 [native/bench/bench.cpp L146-L151](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.cpp#L146-L151)

## Benchmark Naming Convention

Benchmarks follow a consistent naming pattern for easy identification:

```
n=<poly_modulus_degree> / log(q)=<total_coeff_modulus_bits> / <Category> / <Operation>
```

Examples:

* `n=4096 / log(q)=109 / BFV / EvaluateMulCt`
* `n=8192 / log(q)=218 / CKKS / EvaluateRescaleInplace`
* `n=16384 / log(q)=438 / KeyGen / Galois`

**Sources:** [native/bench/bench.cpp L20-L26](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.cpp#L20-L26)

 [native/bench/bench.cpp L57-L59](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.cpp#L57-L59)

## Intel HEXL Integration

SEAL can leverage Intel HEXL library for hardware-accelerated NTT operations. Note the randomization comment regarding AVX-512 transitions:

```
// From BMEnv::randomize_array_mod
// For the purpose of benchmark, avoid using seal::UniformRandomGenerator, 
// as it degrades performance with HEXL on some systems, due to AVX512 transitions.
// See https://travisdowns.github.io/blog/2020/01/17/avxfreq1.html#voltage-only-transitions.
```

**Sources:** [native/bench/bench.h L195-L200](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.h#L195-L200)

---

This document provides an overview of performance considerations and the benchmarking infrastructure. For detailed instructions on running benchmarks and interpreting results, see [Benchmarking Suite](/pfsongzw/SEAL/7.1-benchmarking-suite). For specific optimization techniques, parameter selection strategies, and best practices, see [Performance Optimization Guide](/pfsongzw/SEAL/7.2-performance-optimization-guide).