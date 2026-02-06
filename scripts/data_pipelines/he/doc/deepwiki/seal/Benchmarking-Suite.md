# Benchmarking Suite

> **Relevant source files**
> * [native/bench/bench.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.cpp)
> * [native/bench/bench.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.h)
> * [native/bench/bfv.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bfv.cpp)
> * [native/bench/bgv.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bgv.cpp)
> * [native/bench/ckks.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/ckks.cpp)
> * [native/bench/keygen.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/keygen.cpp)
> * [native/bench/ntt.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/ntt.cpp)
> * [native/src/seal/evaluator.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp)
> * [native/src/seal/evaluator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h)
> * [native/src/seal/util/dwthandler.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/dwthandler.h)
> * [native/src/seal/util/iterator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h)
> * [native/src/seal/util/ntt.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.cpp)
> * [native/src/seal/util/ntt.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.h)
> * [native/src/seal/util/polyarithsmallmod.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.cpp)
> * [native/src/seal/util/polyarithsmallmod.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.h)
> * [native/src/seal/util/rns.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp)
> * [native/src/seal/util/rns.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.h)
> * [native/src/seal/util/uintarithsmallmod.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarithsmallmod.h)

## Purpose and Scope

The Benchmarking Suite provides infrastructure for measuring the performance of Microsoft SEAL operations across different encryption schemes (BFV, BGV, CKKS), parameter sets, and operations. The suite uses Google Benchmark as its underlying framework and includes pre-configured benchmark cases for key generation, encryption, decryption, homomorphic operations, and low-level primitives like NTT transforms.

For information about performance optimization techniques when using SEAL in applications, see [Performance Optimization Guide](/pfsongzw/SEAL/7.2-performance-optimization-guide).

---

## Benchmarking Architecture

The benchmarking infrastructure follows a two-layer design: a setup layer that pre-computes expensive objects (keys, contexts, encoders) and a benchmark layer that measures individual operations.

**Diagram: Benchmarking System Architecture**

```mermaid
flowchart TD

subgraph Benchmark_Categories ["Benchmark Categories"]
end

subgraph Benchmark_Registration ["Benchmark Registration"]
end

subgraph Environment_Setup_Layer ["Environment Setup Layer"]
end

subgraph Parameter_Definition ["Parameter Definition"]
end

PARMS_DEF["Parameter Pairs(n, coeff_modulus)"]
PARMS_BFV["EncryptionParametersscheme_type::bfv"]
PARMS_BGV["EncryptionParametersscheme_type::bgv"]
PARMS_CKKS["EncryptionParametersscheme_type::ckks"]
BMENV["BMEnvPre-computed Setup"]
CONTEXT["SEALContext"]
KEYGEN["KeyGenerator"]
SK["SecretKey"]
PK["PublicKey"]
RLK["RelinKeys"]
GLK["GaloisKeys"]
ENCRYPTOR["Encryptor"]
DECRYPTOR["Decryptor"]
EVALUATOR["Evaluator"]
ENCODER["BatchEncoder / CKKSEncoder"]
REG_MACRO["SEAL_BENCHMARK_REGISTERMacro"]
REGISTER_FAMILY["register_bm_family()"]
BM_KEYGEN["KeyGen Benchmarksbm_keygen_*"]
BM_BFV["BFV Benchmarksbm_bfv_*"]
BM_BGV["BGV Benchmarksbm_bgv_*"]
BM_CKKS["CKKS Benchmarksbm_ckks_*"]
BM_UTIL["Util Benchmarksbm_util_*"]

    BMENV --> CONTEXT
    BMENV --> KEYGEN
    BMENV --> SK
    BMENV --> PK
    BMENV --> RLK
    BMENV --> GLK
    BMENV --> ENCRYPTOR
    BMENV --> DECRYPTOR
    BMENV --> EVALUATOR
    BMENV --> ENCODER
```

**Sources:** [native/bench/bench.h L24-L73](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.h#L24-L73)

 [native/bench/bench.cpp L28-L50](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.cpp#L28-L50)

---

## BMEnv Class

The `BMEnv` class encapsulates all pre-computed objects required to run benchmarks efficiently. A single `BMEnv` instance is created per parameter set to avoid redundant setup overhead.

**Key Responsibilities:**

| Component | Purpose | Member Variables |
| --- | --- | --- |
| **Core Objects** | SEAL primitives | `context_`, `keygen_`, `encryptor_`, `decryptor_`, `evaluator_` |
| **Keys** | Pre-generated keys | `sk_`, `pk_`, `rlk_`, `glk_`, `galois_elts_all_` |
| **Encoders** | Scheme-specific encoders | `batch_encoder_`, `ckks_encoder_` |
| **Test Data** | Pre-allocated buffers | `pt_` (plaintexts), `ct_` (ciphertexts), `msg_uint64_`, `msg_double_` |
| **Utilities** | Randomization helpers | `randomize_ct_bfv()`, `randomize_pt_ckks()`, etc. |

**Diagram: BMEnv Internal Structure**

```mermaid
flowchart TD

subgraph BMEnv_Class ["BMEnv Class"]
end

subgraph Test_Buffers ["Test Buffers"]
end

subgraph Encoding ["Encoding"]
end

subgraph Homomorphic_Operations ["Homomorphic Operations"]
end

subgraph EncryptionDecryption ["Encryption/Decryption"]
end

subgraph Key_Generation ["Key Generation"]
end

subgraph Randomization ["Randomization"]
end

RAND_CT["randomize_ct_*()"]
RAND_PT["randomize_pt_*()"]
RAND_MSG["randomize_message_*()"]
INIT["ConstructorBMEnv(parms)"]
KG["keygen_"]
SK["sk_"]
PK["pk_"]
RLK["rlk_"]
GLK["glk_"]
ENC["encryptor_"]
DEC["decryptor_"]
EVAL["evaluator_"]
BATCH["batch_encoder_"]
CKKS["ckks_encoder_"]

    INIT --> KG
    KG --> SK
    KG --> PK
    KG --> RLK
    KG --> GLK
    SK --> ENC
    SK --> DEC
    PK --> ENC
    INIT --> EVAL
    INIT --> BATCH
    INIT --> CKKS
    INIT --> PT
    INIT --> CT
    INIT --> MSG
```

**Sources:** [native/bench/bench.h L28-L73](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.h#L28-L73)

 [native/bench/bench.h L192-L252](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.h#L192-L252)

### BMEnv Constructor

The constructor performs heavyweight initialization once per parameter set:

1. Creates `SEALContext` with **insecure parameters allowed** (`sec_level_type::none`) for experimental purposes
2. Generates secret key, public key, relinearization keys, and Galois keys
3. Initializes `Encryptor`, `Decryptor`, `Evaluator`, and scheme-specific encoders
4. Allocates test data buffers (2 plaintexts, 3 ciphertexts)

**Important:** The constructor sets `sec_level_type::none` at [native/bench/bench.h

36](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.h#L36-L36)

 to allow flexible parameter selection for benchmarking. **Do not use this pattern in production code.**

**Sources:** [native/bench/bench.h L35-L73](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.h#L35-L73)

### Randomization Methods

`BMEnv` provides several randomization methods to generate fresh test data for each benchmark iteration:

| Method | Purpose | Implementation |
| --- | --- | --- |
| `randomize_array_mod()` | Fill buffer with random values mod `modulus` | Uses `std::mt19937_64` instead of SEAL's PRNG to avoid AVX-512 transitions |
| `randomize_poly_rns()` | Generate random RNS polynomial | Calls `randomize_array_mod()` for each RNS component |
| `randomize_ct_bfv()` | Create random BFV ciphertext | Non-NTT form, highest-level parameters |
| `randomize_ct_bgv()` | Create random BGV ciphertext | NTT form, highest-level parameters |
| `randomize_ct_ckks()` | Create random CKKS ciphertext | NTT form with scale |
| `randomize_pt_*()` | Create random plaintext | Scheme-specific format |
| `randomize_message_*()` | Create random message vector | For encoder input |

**Note:** At [native/bench/bench.h L197-L204](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.h#L197-L204)

 the randomization uses `std::mt19937_64` instead of `seal::UniformRandomGenerator` to avoid AVX-512 voltage transitions that can degrade benchmark performance on some systems.

**Sources:** [native/bench/bench.h L192-L252](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.h#L192-L252)

---

## Benchmark Categories

The benchmarking suite organizes benchmarks into five categories, each testing different aspects of SEAL functionality.

**Diagram: Benchmark Category Taxonomy**

```mermaid
flowchart TD

ROOT["Benchmark Suite"]
KEYGEN_CAT["KeyGen Category"]
BFV_CAT["BFV Category"]
BGV_CAT["BGV Category"]
CKKS_CAT["CKKS Category"]
UTIL_CAT["Util Category"]
KG_SECRET["bm_keygen_secretSecret key generation"]
KG_PUBLIC["bm_keygen_publicPublic key generation"]
KG_RELIN["bm_keygen_relinRelinearization keys"]
KG_GALOIS["bm_keygen_galoisGalois keys"]
BFV_ENC["bm_bfv_encrypt_*Encryption (secret/public)"]
BFV_DEC["bm_bfv_decryptDecryption"]
BFV_ENCODE["bm_bfv_encode_batchbm_bfv_decode_batch"]
BFV_OPS["bm_bfv_add_ct, bm_bfv_mul_ctbm_bfv_square, etc."]
BFV_MOD["bm_bfv_modswitch_inplacebm_bfv_relin_inplace"]
BFV_ROT["bm_bfv_rotate_rowsbm_bfv_rotate_cols"]
BGV_ENC["bm_bgv_encrypt_*Encryption (secret/public)"]
BGV_DEC["bm_bgv_decryptDecryption"]
BGV_ENCODE["bm_bgv_encode_batchbm_bgv_decode_batch"]
BGV_OPS["bm_bgv_add_ct, bm_bgv_mul_ctbm_bgv_square, etc."]
BGV_MOD["bm_bgv_modswitch_inplacebm_bgv_relin_inplace"]
BGV_ROT["bm_bgv_rotate_rowsbm_bgv_rotate_cols"]
CKKS_ENC["bm_ckks_encrypt_*Encryption (secret/public)"]
CKKS_DEC["bm_ckks_decryptDecryption"]
CKKS_ENCODE["bm_ckks_encode_doublebm_ckks_decode_double"]
CKKS_OPS["bm_ckks_add_ct, bm_ckks_mul_ctbm_ckks_square, etc."]
CKKS_RESCALE["bm_ckks_rescaleScale management"]
CKKS_ROT["bm_ckks_rotate_vectorbm_ckks_complex_conjugate"]
UTIL_NTT["bm_util_ntt_forwardbm_util_ntt_inverse"]
UTIL_NTT_LOW["bm_util_ntt_*low_levelbm_util_ntt*_low_level_lazy"]
```

**Sources:** [native/bench/bench.cpp L60-L120](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.cpp#L60-L120)

 [native/bench/bfv.cpp L18-L224](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bfv.cpp#L18-L224)

 [native/bench/bgv.cpp L18-L290](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bgv.cpp#L18-L290)

 [native/bench/ckks.cpp L18-L257](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/ckks.cpp#L18-L257)

 [native/bench/keygen.cpp L30-L76](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/keygen.cpp#L30-L76)

 [native/bench/ntt.cpp L18-L109](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/ntt.cpp#L18-L109)

### KeyGen Benchmarks

Key generation benchmarks measure the cost of creating cryptographic keys. These are typically one-time costs during system setup.

**Implementation Details:**

| Benchmark | Function | Location | Notes |
| --- | --- | --- | --- |
| Secret Key | `bm_keygen_secret()` | [native/bench/keygen.cpp L30-L37](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/keygen.cpp#L30-L37) | Uses private helper to access `generate_sk()` |
| Public Key | `bm_keygen_public()` | [native/bench/keygen.cpp L39-L47](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/keygen.cpp#L39-L47) | Calls `create_public_key()` |
| Relin Keys | `bm_keygen_relin()` | [native/bench/keygen.cpp L49-L57](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/keygen.cpp#L49-L57) | Calls `create_relin_keys()` |
| Galois Keys | `bm_keygen_galois()` | [native/bench/keygen.cpp L59-L75](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/keygen.cpp#L59-L75) | Creates keys for random rotation steps |

**Special Note:** Secret key generation uses a private helper struct `KeyGenerator::KeyGeneratorPrivateHelper` defined at [native/bench/keygen.cpp L19-L26](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/keygen.cpp#L19-L26)

 to access the internal `generate_sk()` method.

**Sources:** [native/bench/keygen.cpp L17-L77](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/keygen.cpp#L17-L77)

### BFV/BGV Benchmarks

BFV and BGV benchmarks follow similar patterns since both schemes operate on integer plaintexts:

**Common Operations:**

* **Encryption:** Secret vs. Public key encryption
* **Decryption:** Standard decryption with noise budget tracking
* **Encoding:** `BatchEncoder` for SIMD packing
* **Arithmetic:** Add (ciphertext/plaintext), Subtract, Multiply, Square, Negate
* **Maintenance:** Modulus switching, Relinearization
* **Rotations:** Row/column rotations using Galois keys

**Key Differences:**

* BFV ciphertexts are in **non-NTT form** by default
* BGV ciphertexts are in **NTT form** by default
* BGV includes additional "inplace" variants (e.g., `bm_bgv_add_ct_inplace`) not present in BFV benchmarks

**Sources:** [native/bench/bfv.cpp L18-L224](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bfv.cpp#L18-L224)

 [native/bench/bgv.cpp L18-L290](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bgv.cpp#L18-L290)

### CKKS Benchmarks

CKKS benchmarks focus on approximate arithmetic with real/complex numbers:

**Unique Characteristics:**

* Uses `CKKSEncoder` with double-precision vectors
* Requires explicit scale management (e.g., `ct[0].scale() = scale`)
* Includes **rescaling** operation instead of modulus switching
* Supports complex conjugation operation

**CKKS-Specific Operations:**

* `bm_ckks_rescale()`: Reduces scale after multiplication
* `bm_ckks_complex_conjugate()`: Conjugates complex-encoded values

**Sources:** [native/bench/ckks.cpp L18-L257](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/ckks.cpp#L18-L257)

### Util Benchmarks

Utility benchmarks measure low-level primitives, particularly NTT transforms:

| Benchmark | Level | Description |
| --- | --- | --- |
| `bm_util_ntt_forward()` | High-level | Uses `Evaluator::transform_to_ntt()` |
| `bm_util_ntt_inverse()` | High-level | Uses `Evaluator::transform_from_ntt()` |
| `bm_util_ntt_forward_low_level()` | Low-level | Direct call to `ntt_negacyclic_harvey()` |
| `bm_util_ntt_inverse_low_level()` | Low-level | Direct call to `inverse_ntt_negacyclic_harvey()` |
| `bm_util_ntt_forward_low_level_lazy()` | Low-level | Uses lazy reduction variant |
| `bm_util_ntt_inverse_low_level_lazy()` | Low-level | Uses lazy reduction variant |

The low-level benchmarks at [native/bench/ntt.cpp L46-L108](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/ntt.cpp#L46-L108)

 bypass the `Evaluator` interface and directly invoke NTT functions with `NTTTables` objects, providing insight into the raw computational cost.

**Sources:** [native/bench/ntt.cpp L18-L109](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/ntt.cpp#L18-L109)

---

## Benchmark Registration System

The registration system uses macros and helper functions to organize benchmarks by parameter sets.

**Diagram: Registration Flow**

```mermaid
flowchart TD

MAIN["main() function"]
PARMS_MAP["bm_env_mapunordered_map<EncryptionParameters, BMEnv>"]
PARMS_LIST["parms_listvector of (n, coeff_modulus) pairs"]
CREATE_ENV["Create BMEnvfor each parameter set"]
REGISTER["register_bm_family()for each parameter set"]
MACRO["SEAL_BENCHMARK_REGISTERMacro expansion"]
GOOGLE_BM["benchmark::RegisterBenchmark()Google Benchmark API"]
RUN["benchmark::RunSpecifiedBenchmarks()"]

    REGISTER --> MACRO
```

**Sources:** [native/bench/bench.cpp L20-L26](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.cpp#L20-L26)

 [native/bench/bench.cpp L28-L120](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.cpp#L28-L120)

### SEAL_BENCHMARK_REGISTER Macro

The macro at [native/bench/bench.cpp L20-L26](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.cpp#L20-L26)

 wraps Google Benchmark's registration with SEAL-specific conventions:

```

```

**Key Features:**

* **Naming Convention:** Benchmarks named as `n=<poly_degree> / log(q)=<bitcount> / <category> / <operation>`
* **Time Unit:** Results reported in microseconds
* **Fixed Iterations:** Each benchmark runs exactly 10 times (can be overridden via command-line)
* **Lambda Capture:** Passes `BMEnv` and other arguments to benchmark function

**Sources:** [native/bench/bench.cpp L20-L26](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.cpp#L20-L26)

### register_bm_family Function

The `register_bm_family()` function at [native/bench/bench.cpp L28-L120](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.cpp#L28-L120)

 registers all benchmark variants for a single parameter set:

**Process:**

1. Create three `EncryptionParameters` objects (BFV, BGV, CKKS) from the same base parameters
2. Look up corresponding `BMEnv` instances from `bm_env_map`
3. Calculate `n` (polynomial degree) and `log_q` (total coefficient modulus bit count)
4. Register benchmarks in order: KeyGen → BFV → BGV → CKKS → Util

**Conditional Registration:**

* Relinearization and Galois key benchmarks only if `context.using_keyswitching()` is true
* Modulus switching benchmarks only if `coeff_modulus().size() > 1`
* Rotation benchmarks only if key-switching is enabled

**Sources:** [native/bench/bench.cpp L28-L120](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.cpp#L28-L120)

---

## Running Benchmarks

### Compilation

Benchmarks are built as part of the SEAL native build system:

```

```

The benchmark executable is located at `build/bin/sealbench` (or `sealbench.exe` on Windows).

### Execution

**Basic Usage:**

```

```

**Filtering Benchmarks:**

```

```

**Controlling Iterations:**

```

```

**Output Formats:**

```

```

**Sources:** Google Benchmark documentation, inferred from [native/bench/bench.cpp L20-L26](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.cpp#L20-L26)

---

## Parameter Configuration

Parameter sets are defined in the benchmark main function and stored in `parms_list`:

**Example Parameter Set Definition:**

```

```

**Parameter Components:**

| Component | Description | Example |
| --- | --- | --- |
| `poly_modulus_degree` | First element of pair | 4096, 8192, 16384, 32768 |
| `coeff_modulus` | Second element of pair | `CoeffModulus::BFVDefault(n)` |
| `plain_modulus` | Set in `register_bm_family()` | 20-bit batching prime |

**Customization:**

To add custom parameter sets, modify the benchmark main function:

```

```

Each parameter set creates three `BMEnv` instances (one per scheme) and registers all applicable benchmarks.

**Sources:** [native/bench/bench.cpp L28-L50](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.cpp#L28-L50)

---

## Interpreting Results

### Output Format

Benchmark results are displayed in a table format:

```
----------------------------------------------------------------------------------
Benchmark                                        Time             CPU   Iterations
----------------------------------------------------------------------------------
n=8192 / log(q)=218 / KeyGen / Secret         1234 us         1230 us           10
n=8192 / log(q)=218 / KeyGen / Public         5678 us         5670 us           10
n=8192 / log(q)=218 / BFV / EncryptSecret      234 us          233 us           10
n=8192 / log(q)=218 / BFV / EvaluateMulCt     4567 us         4560 us           10
```

**Column Descriptions:**

| Column | Meaning |
| --- | --- |
| **Benchmark** | Full name with parameter set and operation |
| **Time** | Wall-clock time per iteration (microseconds) |
| **CPU** | CPU time per iteration (microseconds) |
| **Iterations** | Number of times operation was executed |

### Performance Metrics

**Typical Operation Costs (n=8192, log(q)≈200):**

| Operation Category | Order of Magnitude | Notes |
| --- | --- | --- |
| Secret Key Gen | ~1 ms | One-time cost |
| Public Key Gen | ~5 ms | One-time cost |
| Relin Keys Gen | ~50-100 ms | One-time cost |
| Galois Keys Gen | ~50-100 ms per rotation | One-time cost |
| Symmetric Encryption | ~0.2-0.5 ms | Per ciphertext |
| Public Encryption | ~1-2 ms | Per ciphertext |
| Decryption | ~0.1-0.3 ms | Per ciphertext |
| Add (ct-ct) | ~0.05-0.1 ms | Cheap operation |
| Multiply (ct-ct) | ~2-5 ms | Expensive operation |
| Relinearization | ~2-4 ms | After multiplication |
| Rotation | ~2-4 ms | Per rotation |
| NTT Forward | ~0.1-0.2 ms | Per polynomial |
| NTT Inverse | ~0.1-0.2 ms | Per polynomial |

**Factors Affecting Performance:**

* **Parameter Size:** Larger `n` or `log(q)` increases all operation costs
* **Scheme:** BGV/CKKS (NTT form) may have different multiplication costs than BFV
* **Hardware:** Intel HEXL acceleration (if enabled) significantly improves NTT and modular arithmetic
* **Memory Pools:** Thread-local vs. global pools affect allocation overhead

**Sources:** Empirical observation, performance characteristics described in [native/bench/bench.h L24-L73](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.h#L24-L73)

---

## Advanced Usage

### Adding New Benchmarks

To add a new benchmark function:

1. **Define benchmark function** in appropriate file (e.g., `bfv.cpp`):

```

```

1. **Register benchmark** in `register_bm_family()`:

```

```

**Important Patterns:**

* Use `state.PauseTiming()` / `state.ResumeTiming()` to exclude setup from measurement
* Randomize inputs inside the loop to avoid caching effects
* Pre-allocate output buffers in `BMEnv` when possible

**Sources:** [native/bench/bfv.cpp L18-L30](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bfv.cpp#L18-L30)

 [native/bench/bench.cpp L68-L90](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.cpp#L68-L90)

### Profiling with External Tools

The benchmark suite can be integrated with profilers:

**With Valgrind/Callgrind:**

```

```

**With perf:**

```

```

**With VTune:**

```

```

These tools provide deeper insight into where time is spent within individual operations.

---

## Implementation Notes

### Security Level Configuration

**Critical Warning:** The benchmarking suite uses `sec_level_type::none` at [native/bench/bench.h

36](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.h#L36-L36)

 to allow flexible parameter selection:

```

```

This **disables security validation** and should **never be used in production code**. The benchmark suite uses this setting to:

* Test experimental parameter sets
* Benchmark with non-standard security levels
* Compare performance across parameter ranges

**Sources:** [native/bench/bench.h L33-L38](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.h#L33-L38)

### Randomization Strategy

The `randomize_array_mod()` method at [native/bench/bench.h L195-L205](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.h#L195-L205)

 uses `std::mt19937_64` instead of SEAL's `UniformRandomGenerator`:

**Rationale (from code comments):**

> "For the purpose of benchmark, avoid using seal::UniformRandomGenerator, as it degrades performance with HEXL on some systems, due to AVX512 transitions. See [https://travisdowns.github.io/blog/2020/01/17/avxfreq1.html#voltage-only-transitions](https://travisdowns.github.io/blog/2020/01/17/avxfreq1.html#voltage-only-transitions)."

This design ensures that random number generation overhead doesn't interfere with operation measurements, particularly when Intel HEXL is enabled.

**Sources:** [native/bench/bench.h L192-L205](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.h#L192-L205)

### Memory Pool Considerations

All `BMEnv` operations use the default memory pool from `MemoryManager::GetPool()`. For benchmarks measuring allocation-heavy operations, consider that:

* First allocations may trigger pool expansion
* Subsequent iterations may reuse pooled memory
* This accurately reflects real-world SEAL usage patterns

**Sources:** [native/bench/bench.h L35-L73](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.h#L35-L73)

---

## Summary

The Benchmarking Suite provides comprehensive performance measurement for Microsoft SEAL operations through:

1. **BMEnv Class:** Pre-computes expensive setup (keys, contexts, encoders) once per parameter set
2. **Organized Categories:** KeyGen, BFV, BGV, CKKS, and Util benchmarks covering all major operations
3. **Registration System:** Macro-based system for consistent benchmark naming and configuration
4. **Flexible Execution:** Google Benchmark integration supports filtering, custom iterations, and multiple output formats
5. **Accurate Measurement:** Careful use of timing controls and randomization to measure only the target operation

For production performance optimization guidance, see [Performance Optimization Guide](/pfsongzw/SEAL/7.2-performance-optimization-guide).

**Primary Sources:** [native/bench/bench.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.h)

 [native/bench/bench.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bench.cpp)

 [native/bench/bfv.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bfv.cpp)

 [native/bench/bgv.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/bgv.cpp)

 [native/bench/ckks.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/ckks.cpp)

 [native/bench/keygen.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/keygen.cpp)

 [native/bench/ntt.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/bench/ntt.cpp)