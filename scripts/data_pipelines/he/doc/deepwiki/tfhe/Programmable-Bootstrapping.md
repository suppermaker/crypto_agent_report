# Programmable Bootstrapping

> **Relevant source files**
> * [tfhe/src/core_crypto/algorithms/lwe_bootstrap_key_conversion.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/lwe_bootstrap_key_conversion.rs)
> * [tfhe/src/core_crypto/algorithms/lwe_multi_bit_programmable_bootstrapping.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/lwe_multi_bit_programmable_bootstrapping.rs)
> * [tfhe/src/core_crypto/algorithms/test/lwe_multi_bit_programmable_bootstrapping.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/test/lwe_multi_bit_programmable_bootstrapping.rs)
> * [tfhe/src/core_crypto/fft_impl/common.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/common.rs)
> * [tfhe/src/core_crypto/fft_impl/fft128/math/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft128/math/mod.rs)
> * [tfhe/src/core_crypto/fft_impl/fft128/math/polynomial.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft128/math/polynomial.rs)

This document details the programmable bootstrapping (PBS) algorithms implemented in tfhe-rs, focusing on multi-bit PBS variants, bootstrap key conversions, and Fourier domain operations. Programmable bootstrapping is a fundamental cryptographic primitive that enables homomorphic evaluation of arbitrary functions while refreshing ciphertext noise.

For parameter management and key generation, see [Parameters and Key Management](/zama-ai/tfhe-rs/3.1-parameters-and-key-management). For higher-level integer operations that utilize PBS, see [Integer Operations](/zama-ai/tfhe-rs/3.5-integer-operations). For GPU-accelerated PBS implementations, see [CUDA Programmable Bootstrapping](/zama-ai/tfhe-rs/4.2-cuda-programmable-bootstrapping).

## Overview

Programmable bootstrapping allows evaluation of arbitrary lookup tables (LUTs) on encrypted data while simultaneously reducing noise in ciphertexts. The multi-bit variant processes multiple bits of the LWE secret key simultaneously, providing performance improvements over classical single-bit approaches.

### PBS Algorithm Flow

```mermaid
flowchart TD

Input["LweCiphertext Input"]
ModSwitch["modulus_switch_multi_bit"]
BlindRotate["multi_bit_blind_rotate_assign"]
Extract["extract_lwe_sample_from_glwe_ciphertext"]
Output["LweCiphertext Output"]
BSK["FourierLweMultiBitBootstrapKey"]
LUT["GLWE LUT Accumulator"]
Deterministic["multi_bit_deterministic_blind_rotate_assign"]
NonDeterministic["multi_bit_non_deterministic_blind_rotate_assign"]

    Input --> ModSwitch
    ModSwitch --> BlindRotate
    BlindRotate --> Extract
    Extract --> Output
    BSK --> BlindRotate
    LUT --> BlindRotate
    BlindRotate --> Deterministic
    BlindRotate --> NonDeterministic
```

Sources: [tfhe/src/core_crypto/algorithms/lwe_multi_bit_programmable_bootstrapping.rs L319-L365](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/lwe_multi_bit_programmable_bootstrapping.rs#L319-L365)

## Multi-Bit PBS Core Components

The multi-bit PBS implementation centers around several key data structures and algorithms that work together to perform the bootstrapping operation.

### Input Representations

```mermaid
flowchart TD

subgraph Key_Components ["Key Components"]
end

subgraph Input_Processing ["Input Processing"]
end

subgraph Modulus_Switching ["Modulus Switching"]
end

ModulusSwitch["modulus_switch_multi_bit"]
SelectionBit["selection_bit"]
PowerSetIndex["power_set_index calculations"]
LweCt["LweCiphertext<InputCont>"]
StandardMBMS["StandardMultiBitModulusSwitchedCt"]
MBMSLCT["MultiBitModulusSwitchedLweCiphertext trait"]
lwe_dimension["lwe_dimension()"]
grouping_factor["grouping_factor()"]
switched_body["switched_modulus_input_lwe_body()"]
switched_mask["switched_modulus_input_mask_per_group()"]

    LweCt --> StandardMBMS
    StandardMBMS --> MBMSLCT
    ModulusSwitch --> SelectionBit
    SelectionBit --> PowerSetIndex
```

The `StandardMultiBitModulusSwitchedCt` struct wraps the input ciphertext with grouping factor and modulus information, implementing the `MultiBitModulusSwitchedLweCiphertext` trait that provides standardized access to modulus-switched values.

Sources: [tfhe/src/core_crypto/algorithms/lwe_multi_bit_programmable_bootstrapping.rs L78-L114](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/lwe_multi_bit_programmable_bootstrapping.rs#L78-L114)

### Bootstrap Key Structure

```mermaid
flowchart TD

subgraph Key_Properties ["Key Properties"]
end

subgraph Bootstrap_Key_Hierarchy ["Bootstrap Key Hierarchy"]
end

LweMBBSK["LweMultiBitBootstrapKey"]
FourierMBBSK["FourierLweMultiBitBootstrapKey"]
GgswIter["ggsw_iter()"]
GgswGroups["GGSW Groups"]
InputDim["input_lwe_dimension()"]
GlweSize["glwe_size()"]
PolySize["polynomial_size()"]
GroupingFactor["grouping_factor()"]
DecompParams["decomposition parameters"]

    LweMBBSK --> FourierMBBSK
    FourierMBBSK --> GgswIter
    GgswIter --> GgswGroups
    FourierMBBSK --> InputDim
    FourierMBBSK --> GlweSize
    FourierMBBSK --> PolySize
    FourierMBBSK --> GroupingFactor
    FourierMBBSK --> DecompParams
```

The bootstrap key contains GGSW ciphertexts organized by grouping factor, where each group corresponds to multiple bits of the LWE secret key processed together.

Sources: [tfhe/src/core_crypto/algorithms/lwe_multi_bit_programmable_bootstrapping.rs L463-L466](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/lwe_multi_bit_programmable_bootstrapping.rs#L463-L466)

## Blind Rotation Algorithms

The core blind rotation operation has two main variants: deterministic and non-deterministic execution modes.

### Non-Deterministic Blind Rotation

```mermaid
sequenceDiagram
  participant Producer
  participant Buffer
  participant Consumer
  participant Accumulator

  Producer->Buffer: prepare_multi_bit_ggsw_mem_optimized
  Producer->Consumer: Signal via mpsc channel
  Consumer->Buffer: Lock and retrieve fourier GGSW
  Consumer->Accumulator: add_external_product_assign
  Consumer->Producer: Release buffer via condvar
  Note over Producer,Consumer: Process continues for all LWE mask groups
```

The non-deterministic variant uses a producer-consumer pattern with multiple threads preparing GGSW ciphertexts concurrently while a single thread consumes them for accumulator updates.

Sources: [tfhe/src/core_crypto/algorithms/lwe_multi_bit_programmable_bootstrapping.rs L413-L641](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/lwe_multi_bit_programmable_bootstrapping.rs#L413-L641)

### Deterministic Blind Rotation

```mermaid
sequenceDiagram
  participant Producers
  participant Buffers
  participant Consumer
  participant Accumulator

  Producers->Buffers: prepare_multi_bit_ggsw_mem_optimized
  Consumer->Buffers: Wait for completion (condvar)
  Consumer->Accumulator: add_external_product_assign
  Consumer->Producers: Signal buffer available
```

The deterministic variant ensures reproducible results by processing groups in a fixed order, using round-robin assignment of work to producer threads.

Sources: [tfhe/src/core_crypto/algorithms/lwe_multi_bit_programmable_bootstrapping.rs L644-L868](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/lwe_multi_bit_programmable_bootstrapping.rs#L644-L868)

## Bootstrap Key Conversion

Bootstrap keys must be converted from standard coefficient representation to specialized domains for efficient computation.

### Conversion Functions

| Function | Source Domain | Target Domain | Purpose |
| --- | --- | --- | --- |
| `convert_standard_lwe_bootstrap_key_to_fourier` | Standard coefficients | 64-bit Fourier (c64) | Standard PBS operations |
| `convert_standard_lwe_bootstrap_key_to_fourier_128` | Standard coefficients | 128-bit Fourier (f64) | High-precision PBS |
| `convert_standard_lwe_bootstrap_key_to_ntt64` | Standard coefficients | 64-bit NTT | NTT-based PBS |
| `par_convert_standard_lwe_multi_bit_bootstrap_key_to_fourier` | Standard multi-bit | 64-bit Fourier | Parallel multi-bit conversion |

### Conversion Architecture

```mermaid
flowchart TD

subgraph NTT_Domain ["NTT Domain"]
end

subgraph Fourier_Domain_128bit ["Fourier Domain (128-bit)"]
end

subgraph Fourier_Domain_64bit ["Fourier Domain (64-bit)"]
end

subgraph Standard_Domain ["Standard Domain"]
end

StdBSK["LweBootstrapKey<Scalar>"]
StdMBBSK["LweMultiBitBootstrapKey<Scalar>"]
FourierBSK["FourierLweBootstrapKey<c64>"]
FourierMBBSK["FourierLweMultiBitBootstrapKey<c64>"]
Fourier128BSK["Fourier128LweBootstrapKey<f64>"]
Fourier128MBBSK["Fourier128LweMultiBitBootstrapKey<f64>"]
NttBSK["NttLweBootstrapKey<u64>"]

    StdBSK --> FourierBSK
    StdBSK --> Fourier128BSK
    StdBSK --> NttBSK
    StdMBBSK --> FourierMBBSK
    StdMBBSK --> Fourier128MBBSK
```

Sources: [tfhe/src/core_crypto/algorithms/lwe_bootstrap_key_conversion.rs L16-L449](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/lwe_bootstrap_key_conversion.rs#L16-L449)

## Fourier Domain Operations

Fourier domain operations are central to efficient PBS implementation, enabling fast polynomial multiplication through FFT.

### GGSW Preparation

```mermaid
flowchart TD

subgraph GGSW_Preparation_Process ["GGSW Preparation Process"]
end

GgswGroup["GGSW Group"]
FirstGgsw["First GGSW (constant term)"]
RemainingGgsw["Remaining GGSW ciphertexts"]
DirectCopy["Direct copy to buffer"]
MonomialMult["Monomial multiplication"]
SwitchedDegrees["switched_degrees iterator"]
FmaOperation["update_with_fmadd_factor"]
CombinedGgsw["Combined Fourier GGSW"]

    GgswGroup --> FirstGgsw
    GgswGroup --> RemainingGgsw
    FirstGgsw --> DirectCopy
    RemainingGgsw --> MonomialMult
    SwitchedDegrees --> MonomialMult
    MonomialMult --> FmaOperation
    DirectCopy --> CombinedGgsw
    FmaOperation --> CombinedGgsw
```

The `prepare_multi_bit_ggsw_mem_optimized` function combines multiple GGSW ciphertexts from a group into a single Fourier GGSW by applying monomial multiplications for the appropriate switched degrees.

Sources: [tfhe/src/core_crypto/algorithms/lwe_multi_bit_programmable_bootstrapping.rs L116-L155](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/lwe_multi_bit_programmable_bootstrapping.rs#L116-L155)

### Fourier Polynomial Types

The system supports different Fourier polynomial representations:

```

```

The 128-bit variant stores complex numbers in separate real/imaginary components with double precision, providing higher accuracy for sensitive computations.

Sources: [tfhe/src/core_crypto/fft_impl/fft128/math/polynomial.rs L9-L94](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft128/math/polynomial.rs#L9-L94)

## Implementation Interface

The main PBS functions provide a unified interface for different execution modes and numerical domains.

### Primary Functions

| Function | Domain | Deterministic | Threading |
| --- | --- | --- | --- |
| `multi_bit_programmable_bootstrap_lwe_ciphertext` | 64-bit Fourier | Configurable | Multi-threaded |
| `multi_bit_programmable_bootstrap_f128_lwe_ciphertext` | 128-bit Fourier | Configurable | Multi-threaded |
| `std_multi_bit_programmable_bootstrap_lwe_ciphertext` | Standard | Configurable | Multi-threaded |

### Entry Point Flow

```mermaid
flowchart TD

UserCall["PBS Function Call"]
ModulusSwitch["modulus_switch_multi_bit_blind_rotate_assign"]
CreateWrapper["StandardMultiBitModulusSwitchedCt"]
RouterCheck["deterministic_execution?"]
Deterministic["multi_bit_deterministic_blind_rotate_assign"]
NonDeterministic["multi_bit_non_deterministic_blind_rotate_assign"]
PostProcess["Modulus correction"]
Complete["PBS Complete"]

    UserCall --> ModulusSwitch
    ModulusSwitch --> CreateWrapper
    CreateWrapper --> RouterCheck
    RouterCheck --> Deterministic
    RouterCheck --> NonDeterministic
    Deterministic --> PostProcess
    NonDeterministic --> PostProcess
    PostProcess --> Complete
```

Both deterministic and non-deterministic variants perform the same cryptographic operations but differ in thread synchronization patterns, with deterministic execution ensuring reproducible results across runs.

Sources: [tfhe/src/core_crypto/algorithms/lwe_multi_bit_programmable_bootstrapping.rs L367-L411](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/algorithms/lwe_multi_bit_programmable_bootstrapping.rs#L367-L411)