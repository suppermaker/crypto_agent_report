# Core Cryptography

> **Relevant source files**
> * [tfhe/src/core_crypto/commons/ciphertext_modulus.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/ciphertext_modulus.rs)
> * [tfhe/src/core_crypto/commons/math/decomposition/decomposer.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/math/decomposition/decomposer.rs)
> * [tfhe/src/core_crypto/commons/math/decomposition/iter.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/math/decomposition/iter.rs)
> * [tfhe/src/core_crypto/commons/math/decomposition/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/math/decomposition/mod.rs)
> * [tfhe/src/core_crypto/commons/math/decomposition/term.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/math/decomposition/term.rs)
> * [tfhe/src/core_crypto/commons/math/decomposition/tests.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/math/decomposition/tests.rs)
> * [tfhe/src/core_crypto/experimental/algorithms/glwe_fast_keyswitch.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/experimental/algorithms/glwe_fast_keyswitch.rs)
> * [tfhe/src/core_crypto/fft_impl/fft128/crypto/ggsw.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft128/crypto/ggsw.rs)
> * [tfhe/src/core_crypto/fft_impl/fft128_u128/crypto/ggsw.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft128_u128/crypto/ggsw.rs)
> * [tfhe/src/core_crypto/fft_impl/fft64/crypto/ggsw.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/crypto/ggsw.rs)
> * [tfhe/src/core_crypto/fft_impl/fft64/crypto/wop_pbs/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/crypto/wop_pbs/mod.rs)
> * [tfhe/src/core_crypto/fft_impl/fft64/crypto/wop_pbs/tests.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/crypto/wop_pbs/tests.rs)
> * [tfhe/src/core_crypto/fft_impl/fft64/math/decomposition.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/math/decomposition.rs)
> * [tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs)
> * [tfhe/src/core_crypto/fft_impl/fft64/math/fft/x86.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/math/fft/x86.rs)
> * [tfhe/src/lib.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/lib.rs)

The Core Cryptography module provides the foundational cryptographic primitives, algorithms, and server-side operations for TFHE-rs. It implements the underlying mathematical operations required for Fully Homomorphic Encryption (FHE), including FFT-based operations, programmable bootstrapping, signed decomposition algorithms, and ciphertext modulus handling. This module forms the computational backbone that enables the higher-level APIs to perform encrypted computations.

The core cryptography layer consists of three main components: core cryptographic primitives (`core_crypto`), FFT implementations for Fourier domain operations, and specialized algorithms for programmable bootstrapping and decomposition.

## Core Cryptographic Primitives

The TFHE scheme implementation centers around fundamental cryptographic entities and their server-side operations:

### Ciphertext Modulus System

The `CiphertextModulus<Scalar>` manages modular arithmetic operations and supports both native (power-of-2) and custom moduli:

```mermaid
flowchart TD

subgraph CiphertextModulus_System ["CiphertextModulus System"]
end

CM["CiphertextModulus<Scalar>"]
NATIVE["Native (2^n)"]
CUSTOM["Custom (NonZeroU128)"]
NATIVE_OPS["Native modular operations"]
CUSTOM_OPS["Custom modular operations"]
VALIDATION["modulus validation"]
CONVERSION["try_to<ScalarTo>()"]
PROPERTIES["is_power_of_two()"]

    CM --> NATIVE
    CM --> CUSTOM
    NATIVE --> NATIVE
    CUSTOM --> CUSTOM
    CM --> VALIDATION
    CM --> CONVERSION
    CM --> PROPERTIES
```

Sources: [tfhe/src/core_crypto/commons/ciphertext_modulus.rs L15-L370](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/ciphertext_modulus.rs#L15-L370)

### Core Ciphertext Entities

```mermaid
flowchart TD

subgraph Operations ["Operations"]
end

subgraph Key_Entities ["Key Entities"]
end

subgraph Ciphertext_Entities ["Ciphertext Entities"]
end

LWE["LweCiphertext"]
GLWE["GlweCiphertext"]
GGSW["GgswCiphertext"]
FOURIER_GGSW["FourierGgswCiphertext"]
LWE_SK["LweSecretKey"]
GLWE_SK["GlweSecretKey"]
LWE_BSK["LweBootstrapKey"]
FOURIER_BSK["FourierLweBootstrapKey"]
BOOTSTRAP["bootstrap()"]
KEYSWITCH["keyswitch_lwe_ciphertext()"]
EXTERNAL_PRODUCT["add_external_product_assign()"]
CMUX["cmux()"]
```

Sources: [tfhe/src/core_crypto/fft_impl/fft64/crypto/ggsw.rs L23-L83](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/crypto/ggsw.rs#L23-L83)

 [tfhe/src/core_crypto/fft_impl/fft64/crypto/wop_pbs/mod.rs L21-L55](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/crypto/wop_pbs/mod.rs#L21-L55)

### Secret Keys

The library provides two main types of secret keys:

1. **LWE Secret Key (`LweSecretKey`)**: A vector of coefficients used for LWE encryption and decryption.
2. **GLWE Secret Key (`GlweSecretKey`)**: A vector of polynomials used for GLWE encryption and decryption.

Both key types are typically generated with binary coefficients (values of 0 or 1) for efficiency and security.

Sources: [tfhe/src/core_crypto/algorithms/lwe_secret_key_generation.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/lwe_secret_key_generation.rs)

 [tfhe/src/core_crypto/algorithms/glwe_secret_key_generation.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/glwe_secret_key_generation.rs)

### Ciphertexts

The library implements several types of ciphertexts:

1. **LWE Ciphertext (`LweCiphertext`)**: Consists of a mask (a vector) and a body (a scalar).
2. **GLWE Ciphertext (`GlweCiphertext`)**: Generalizes LWE to polynomials, with a mask (vector of polynomials) and a body (polynomial).
3. **GGSW Ciphertext (`GgswCiphertext`)**: A matrix of GLWE ciphertexts, used primarily in bootstrapping operations.

Sources: [tfhe/src/core_crypto/algorithms/lwe_encryption.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/lwe_encryption.rs)

 [tfhe/src/core_crypto/algorithms/glwe_encryption.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/glwe_encryption.rs)

 [tfhe/src/core_crypto/algorithms/ggsw_encryption.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/ggsw_encryption.rs)

## FFT-Based Operations

### Fourier Domain Transformations

The core cryptography implements extensive FFT-based operations for efficient polynomial arithmetic in the Fourier domain:

```mermaid
flowchart TD

subgraph Fourier_Entities ["Fourier Entities"]
end

subgraph Fourier_Domain_Operations ["Fourier Domain Operations"]
end

subgraph FFT_Implementation ["FFT Implementation"]
end

FFT["Fft"]
FFT_VIEW["FftView"]
TWISTIES["Twisties (roots of unity)"]
PLAN["Plan (FFT algorithm)"]
FORWARD["forward_as_torus()"]
BACKWARD["backward_as_torus()"]
FORWARD_INT["forward_as_integer()"]
ADD_BACKWARD["add_backward_as_torus()"]
FOURIER_POLY["FourierPolynomialMutView"]
FOURIER_GGSW["FourierGgswCiphertext"]
FOURIER_LIST["FourierPolynomialList"]

    FFT --> FFT
    FFT --> TWISTIES
    FFT --> PLAN
```

Sources: [tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs L76-L562](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs#L76-L562)

### GGSW Operations in Fourier Domain

The `FourierGgswCiphertext` enables efficient external product operations:

```mermaid
flowchart TD

subgraph Decomposition_Process ["Decomposition Process"]
end

subgraph GGSW_Fourier_Operations ["GGSW Fourier Operations"]
end

subgraph Memory_Management ["Memory Management"]
end

STACK_REQ["StackReq calculation"]
POD_STACK["PodStack allocation"]
SCRATCH_MEMORY["scratch memory"]
FILL_FORWARD["fill_with_forward_fourier()"]
ADD_EXT_PROD["add_external_product_assign()"]
CMUX_OP["cmux()"]
SIGNED_DECOMP["SignedDecomposer"]
TENSOR_ITER["TensorSignedDecompositionLendingIter"]
COLLECT_TERM["collect_next_term()"]
UPDATE_FMADD["update_with_fmadd()"]
```

Sources: [tfhe/src/core_crypto/fft_impl/fft64/crypto/ggsw.rs L248-L601](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/crypto/ggsw.rs#L248-L601)

 [tfhe/src/core_crypto/fft_impl/fft64/math/decomposition.rs L26-L80](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/math/decomposition.rs#L26-L80)

## Programmable Bootstrapping (PBS)

### Without Padding Programmable Bootstrapping

The WoP-PBS system implements optimized bootstrapping operations without padding bits:

```mermaid
flowchart TD

subgraph Memory_Optimization ["Memory Optimization"]
end

subgraph Circuit_Bootstrapping_Flow ["Circuit Bootstrapping Flow"]
end

subgraph WoPPBS_Operations ["WoP-PBS Operations"]
end

EXTRACT_BITS["extract_bits()"]
CIRCUIT_BS["circuit_bootstrap_boolean()"]
HOMOMORPHIC_SHIFT["homomorphic_shift_boolean()"]
CMUX_TREE["cmux_tree_memory_optimized()"]
LWE_IN["LweCiphertext input"]
GGSW_OUT["GgswCiphertext output"]
PFPKSK_LIST["LwePrivateFunctionalPackingKeyswitchKeyList"]
FOURIER_BSK["FourierLweBootstrapKeyView"]
CMUX_SCRATCH["cmux_tree_memory_optimized_scratch()"]
EXTRACT_SCRATCH["extract_bits_scratch()"]
STACK_MANAGEMENT["PodStack memory management"]
```

Sources: [tfhe/src/core_crypto/fft_impl/fft64/crypto/wop_pbs/mod.rs L57-L587](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/crypto/wop_pbs/mod.rs#L57-L587)

### Key Operations Implementation

The core bootstrapping operations use specific algorithms:

| Operation | Function | Purpose |
| --- | --- | --- |
| Bit Extraction | `extract_bits()` | Extract individual bits from LWE ciphertext |
| Circuit Bootstrap | `circuit_bootstrap_boolean()` | Convert LWE to GGSW for boolean circuits |
| Homomorphic Shift | `homomorphic_shift_boolean()` | Shift message bits without padding |
| CMUX Tree | `cmux_tree_memory_optimized()` | Memory-efficient conditional multiplexer tree |

Sources: [tfhe/src/core_crypto/fft_impl/fft64/crypto/wop_pbs/mod.rs L63-L587](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/crypto/wop_pbs/mod.rs#L63-L587)

## Signed Decomposition Algorithms

### SignedDecomposer

The `SignedDecomposer<Scalar>` handles gadget decomposition for both native and non-native moduli:

```mermaid
flowchart TD

subgraph Iterator_Implementation ["Iterator Implementation"]
end

subgraph Decomposition_Process ["Decomposition Process"]
end

subgraph Decomposition_System ["Decomposition System"]
end

DECOMPOSER["SignedDecomposer<Scalar>"]
NON_NATIVE["SignedDecomposerNonNative<Scalar>"]
DECOMPOSE["decompose()"]
RECOMPOSE["recompose()"]
CLOSEST_REP["closest_representable()"]
INIT_STATE["init_decomposer_state()"]
MOD_VALUE["modular_value()"]
INPUT["Input value"]
LEVELS["Multiple levels"]
TERMS["DecompositionTerm<T>"]
SUMMANDS["Recomposition summands"]
SIGNED_ITER["SignedDecompositionIter"]
SLICE_ITER["SliceSignedDecompositionIter"]
LENDING_ITER["TensorSignedDecompositionLendingIter"]

    DECOMPOSER --> DECOMPOSE
    DECOMPOSER --> RECOMPOSE
    INPUT --> DECOMPOSE
    DECOMPOSE --> LEVELS
    LEVELS --> TERMS
    TERMS --> SUMMANDS
    SUMMANDS --> RECOMPOSE
```

Sources: [tfhe/src/core_crypto/commons/math/decomposition/decomposer.rs L70-L599](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/math/decomposition/decomposer.rs#L70-L599)

 [tfhe/src/core_crypto/commons/math/decomposition/iter.rs L16-L247](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/math/decomposition/iter.rs#L16-L247)

## Server-Side Operations Architecture

### Memory Management and Performance

The core cryptography implements sophisticated memory management for server-side operations:

```mermaid
flowchart TD

subgraph Scratch_Memory_Requirements ["Scratch Memory Requirements"]
end

subgraph Memory_Management ["Memory Management"]
end

subgraph Performance_Optimizations ["Performance Optimizations"]
end

PAR_CONVERT["par_convert_polynomials_list_to_fourier()"]
SIMD_OPS["SIMD optimizations"]
X86_INTRINSICS["x86 intrinsics"]
PULP_ARCH["pulp::Arch dispatch"]
STACK_REQ["StackReq"]
POD_STACK["PodStack"]
ALIGNED_VEC["aligned_vec::ABox"]
CACHELINE_ALIGN["CACHELINE_ALIGN"]
ADD_EXT_SCRATCH["add_external_product_assign_scratch()"]
FILL_FORWARD_SCRATCH["fill_with_forward_fourier_scratch()"]
BOOTSTRAP_SCRATCH["bootstrap_scratch()"]
CMUX_SCRATCH["cmux_scratch()"]
```

Sources: [tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs L749-L789](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs#L749-L789)

 [tfhe/src/core_crypto/fft_impl/fft64/math/fft/x86.rs L25-L134](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/math/fft/x86.rs#L25-L134)

### Platform-Specific Optimizations

The implementation includes specialized optimizations for different platforms:

| Platform | Functions | Features |
| --- | --- | --- |
| x86/x86_64 | `convert_forward_integer_u32()`, `convert_forward_integer_u64()` | AVX2, AVX512, FMA instructions |
| Generic | `convert_forward_integer_scalar()` | Fallback implementation |
| SIMD | `update_with_fmadd()` | Vectorized complex arithmetic |

Sources: [tfhe/src/core_crypto/fft_impl/fft64/math/fft/x86.rs L136-L228](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/math/fft/x86.rs#L136-L228)

 [tfhe/src/core_crypto/fft_impl/fft64/crypto/ggsw.rs L614-L696](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/crypto/ggsw.rs#L614-L696)

## Algorithm Implementation Details

### Decomposition Term Processing

The core cryptography handles decomposition terms with specific mathematical properties:

```mermaid
flowchart TD

subgraph Mathematical_Properties ["Mathematical Properties"]
end

subgraph Term_Operations ["Term Operations"]
end

subgraph Decomposition_Terms ["Decomposition Terms"]
end

TERM["DecompositionTerm<T>"]
NON_NATIVE_TERM["DecompositionTermNonNative<T>"]
TERM_SLICE["DecompositionTermSlice<T>"]
VALUE["value()"]
LEVEL["level()"]
RECOMP_SUMMAND["to_recomposition_summand()"]
MODULAR_VALUE["modular_value()"]
SIGNED_RANGE["[-B/2, B/2] range"]
BASE_LOG["base_log decomposition"]
LEVEL_COUNT["level_count levels"]
MOD_ARITHMETIC["modular arithmetic"]

    TERM --> VALUE
    TERM --> LEVEL
    LEVEL --> LEVEL
```

Sources: [tfhe/src/core_crypto/commons/math/decomposition/term.rs L21-L90](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/math/decomposition/term.rs#L21-L90)

 [tfhe/src/core_crypto/commons/math/decomposition/term.rs L108-L199](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/math/decomposition/term.rs#L108-L199)

### FFT Algorithm Selection

The FFT implementation supports multiple algorithm choices:

| Feature | Implementation | Purpose |
| --- | --- | --- |
| `experimental-force_fft_algo_dif4` | Force DIF4 algorithm | Testing and benchmarking |
| Default | `Method::Measure(Duration::from_millis(10))` | Auto-select optimal algorithm |
| Plan caching | `PLANS: OnceLock<PlanMap>` | Reuse FFT plans across operations |

Sources: [tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs L148-L198](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/math/fft/mod.rs#L148-L198)

## Integration with Higher-Level Modules

The Core Cryptography module provides the foundation upon which the higher-level modules are built:

```mermaid
flowchart TD

subgraph Core_Primitives ["Core Primitives"]
end

CC["Core Cryptography"]
BOOLEAN["Boolean Module"]
SHORTINT["Shortint Module"]
INTEGER["Integer Module"]
STRINGS["Strings Module"]
ZK["Zero-Knowledge Module"]
LWE["LWE Ciphertexts"]
GLWE["GLWE Ciphertexts"]
GGSW["GGSW Ciphertexts"]
BS["Bootstrapping"]
KS["Key Switching"]

    CC --> BOOLEAN
    CC --> SHORTINT
    CC --> INTEGER
    CC --> STRINGS
    CC --> ZK
    SHORTINT --> BOOLEAN
    INTEGER --> SHORTINT
    STRINGS --> INTEGER
    CC --> LWE
    CC --> GLWE
    CC --> GGSW
    CC --> BS
    CC --> KS
```

The higher-level modules build upon the core cryptographic primitives to provide:

* Boolean gates (AND, OR, NOT, etc.)
* Integer arithmetic operations (addition, multiplication, etc.)
* String operations and more complex functions

Sources: [tfhe/src/shortint/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/mod.rs)

 [tfhe/src/shortint/server_key/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs)

## Performance Considerations

The Core Cryptography module employs several techniques to optimize performance:

1. **Parallelization**: Many operations offer parallel variants (prefixed with `par_`) that utilize multiple threads
2. **Specialized implementations**: Operations have optimized implementations for different ciphertext modulus types
3. **Memory management**: The library uses custom container types and views to minimize memory allocations
4. **CUDA acceleration**: GPU-accelerated implementations are available for compute-intensive operations

Sources: [tfhe/src/core_crypto/algorithms/lwe_bootstrap_key_generation.rs L250-L314](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/lwe_bootstrap_key_generation.rs#L250-L314)

 [tfhe/src/core_crypto/algorithms/lwe_keyswitch.rs L362-L418](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/lwe_keyswitch.rs#L362-L418)

## Conclusion

The Core Cryptography module of TFHE-rs implements the fundamental primitives of the TFHE scheme. It provides a solid foundation for the higher-level modules that offer more user-friendly interfaces for homomorphic encryption. Understanding these core concepts is essential for anyone looking to extend the library or optimize its performance for specific use cases.

Sources: [tfhe/src/core_crypto/algorithms/lwe_encryption.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/lwe_encryption.rs)

 [tfhe/src/core_crypto/algorithms/glwe_encryption.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/glwe_encryption.rs)

 [tfhe/src/core_crypto/algorithms/ggsw_encryption.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/ggsw_encryption.rs)

 [tfhe/src/core_crypto/algorithms/lwe_bootstrap_key_generation.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/lwe_bootstrap_key_generation.rs)

 [tfhe/src/core_crypto/algorithms/lwe_keyswitch.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/lwe_keyswitch.rs)

 [tfhe/src/core_crypto/algorithms/lwe_linear_algebra.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/lwe_linear_algebra.rs)

 [tfhe/src/shortint/server_key/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs)