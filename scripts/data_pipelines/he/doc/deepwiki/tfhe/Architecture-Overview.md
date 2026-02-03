# Architecture Overview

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
> * [tfhe/src/high_level_api/booleans/base.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/booleans/base.rs)
> * [tfhe/src/high_level_api/booleans/encrypt.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/booleans/encrypt.rs)
> * [tfhe/src/high_level_api/integers/signed/base.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/signed/base.rs)
> * [tfhe/src/high_level_api/integers/signed/encrypt.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/signed/encrypt.rs)
> * [tfhe/src/high_level_api/integers/signed/ops.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/signed/ops.rs)
> * [tfhe/src/high_level_api/integers/signed/scalar_ops.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/signed/scalar_ops.rs)
> * [tfhe/src/high_level_api/integers/signed/tests/gpu.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/signed/tests/gpu.rs)
> * [tfhe/src/high_level_api/integers/unsigned/base.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/base.rs)
> * [tfhe/src/high_level_api/integers/unsigned/encrypt.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/encrypt.rs)
> * [tfhe/src/high_level_api/integers/unsigned/ops.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/ops.rs)
> * [tfhe/src/high_level_api/integers/unsigned/scalar_ops.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/scalar_ops.rs)
> * [tfhe/src/high_level_api/integers/unsigned/tests/gpu.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/tests/gpu.rs)
> * [tfhe/src/high_level_api/prelude.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/prelude.rs)
> * [tfhe/src/high_level_api/traits.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/traits.rs)
> * [tfhe/src/lib.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/lib.rs)

This document describes the overall system architecture of tfhe-rs, a fully homomorphic encryption (FHE) library. It covers the core components, layered structure, execution backends, and how the different modules interact to provide homomorphic operations on encrypted data.

For information about specific cryptographic algorithms, see the Core Cryptography section. For details about language bindings and APIs, see [Language Bindings](/zama-ai/tfhe-rs/2.3-language-bindings). For GPU-specific implementation details, see [GPU Acceleration](/zama-ai/tfhe-rs/4-gpu-acceleration).

## System Layers and Components

The tfhe-rs architecture follows a layered design where higher-level abstractions build upon lower-level cryptographic primitives. The system supports multiple execution backends and provides various API interfaces.

```mermaid
flowchart TD

subgraph Specialized_Components ["Specialized Components"]
end

subgraph Execution_Backends ["Execution Backends"]
end

subgraph Computational_Layers ["Computational Layers"]
end

subgraph UserFacing_APIs ["User-Facing APIs"]
end

HL_API["High-Level APIFheUint, FheInt, FheBool"]
C_API["C API Bindingsc_api module"]
WASM_API["WASM/JS APIjs_on_wasm_api module"]
INTEGER["Integer Operationsinteger module"]
SHORTINT["Shortint Operationsshortint module"]
BOOLEAN["Boolean Operationsboolean module"]
CORE_CRYPTO["Core Crypto Primitivescore_crypto module"]
CPU["CPU BackendInternalServerKey::Cpu"]
GPU["GPU BackendInternalServerKey::Cuda"]
HPU["HPU BackendInternalServerKey::Hpu"]
ZK["Zero-Knowledge Proofszk module"]
FFT["FFT Implementationsfft_impl"]
PBS["Programmable Bootstrappingwop_pbs"]

    INTEGER --> SHORTINT
    BOOLEAN --> SHORTINT
```

**System Architecture Layers and Backend Dispatch**

Sources: [tfhe/src/lib.rs L84-L158](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/lib.rs#L84-L158)

 [tfhe/src/high_level_api/keys.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/keys.rs)

 [tfhe/src/high_level_api/global_state.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/global_state.rs)

## High-Level API Structure

The high-level API provides strongly-typed homomorphic data types that abstract the underlying cryptographic complexity. The API supports multiple bit widths and both signed and unsigned integer types.

```mermaid
flowchart TD

subgraph Traits_and_Operations ["Traits and Operations"]
end

subgraph Internal_Representations ["Internal Representations"]
end

subgraph Type_Specializations ["Type Specializations"]
end

subgraph FHE_Data_Types ["FHE Data Types"]
end

FHEUINT["FheUint<Id>Generic unsigned integer"]
FHEINT["FheInt<Id>Generic signed integer"]
FHEBOOL["FheBoolBoolean type"]
UINT8["FheUint8"]
UINT16["FheUint16"]
UINT32["FheUint32"]
UINT64["FheUint64"]
RADIX["RadixCiphertextUnsigned integers"]
SIGNED_RADIX["SignedRadixCiphertextSigned integers"]
INNER_BOOL["InnerBooleanBoolean block"]
FHE_EQ["FheEq traitHomomorphic equality"]
FHE_ORD["FheOrd traitHomomorphic ordering"]
IF_THEN_ELSE["IfThenElse traitConditional selection"]
ROTATE["RotateLeft/Right traitsBit rotation"]

    FHEUINT --> UINT8
    FHEUINT --> UINT16
    FHEUINT --> UINT32
    FHEUINT --> UINT64
    FHEINT --> INT8
    FHEINT --> INT16
    FHEINT --> INT32
    FHEINT --> INT64
    FHEUINT --> RADIX
    FHEUINT --> ROTATE
    FHEINT --> ROTATE
```

**High-Level API Type System and Trait Implementation**

Sources: [tfhe/src/high_level_api/integers/unsigned/base.rs L85-L91](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/base.rs#L85-L91)

 [tfhe/src/high_level_api/integers/signed/base.rs L37-L41](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/signed/base.rs#L37-L41)

 [tfhe/src/high_level_api/booleans/base.rs L59-L64](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/booleans/base.rs#L59-L64)

 [tfhe/src/high_level_api/traits.rs L74-L351](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/traits.rs#L74-L351)

## Backend Dispatch Architecture

The system uses a global state pattern to dispatch operations to the appropriate execution backend based on the current server key configuration. Each operation checks the backend type and calls the corresponding implementation.

```mermaid
flowchart TD

subgraph Server_Key_Types ["Server Key Types"]
end

subgraph Backend_Implementations ["Backend Implementations"]
end

subgraph Global_State_Dispatch ["Global State Dispatch"]
end

subgraph Operation_Entry_Points ["Operation Entry Points"]
end

FHE_OP["FheUint::addHigh-level operation"]
TRAIT_IMPL["Add trait implOperator overload"]
GLOBAL_STATE["global_state::with_internal_keys"]
INTERNAL_KEY["InternalServerKey enum"]
CPU_IMPL["CPU Implementationpbs_key().add_parallelized"]
CUDA_IMPL["CUDA Implementationcuda_key.key.key.add"]
HPU_IMPL["HPU ImplementationHpuRadixCiphertext operations"]
CPU_KEY["CpuServerKeyServerKey wrapper"]
CUDA_KEY["CudaServerKeyGPU streams + key"]
HPU_KEY["HpuServerKeyHPU device"]
```

**Backend Dispatch Pattern and Server Key Architecture**

Sources: [tfhe/src/high_level_api/integers/unsigned/ops.rs L922-L946](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/ops.rs#L922-L946)

 [tfhe/src/high_level_api/global_state.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/global_state.rs)

 [tfhe/src/high_level_api/keys.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/keys.rs)

## Core Module Organization

The tfhe-rs codebase is organized into distinct modules that separate concerns and provide clear abstraction boundaries. The module structure follows the architectural layers.

```mermaid
flowchart TD

subgraph Specialized_Feature_Modules ["Specialized Feature Modules"]
end

subgraph Language_Binding_Modules ["Language Binding Modules"]
end

subgraph FFT_and_Mathematical_Modules ["FFT and Mathematical Modules"]
end

subgraph Core_Computational_Modules ["Core Computational Modules"]
end

subgraph HighLevel_Interface_Modules ["High-Level Interface Modules"]
end

subgraph Root_Module__librs ["Root Module - lib.rs"]
end

LIB_RS["lib.rsModule declarations and exports"]
HL_API_MOD["high_level_api/User-facing API implementation"]
PRELUDE["prelude.rsCommonly used traits"]
INTEGER_MOD["integer/Radix arithmetic operations"]
SHORTINT_MOD["shortint/Single block operations"]
BOOLEAN_MOD["boolean/Boolean circuit operations"]
CORE_CRYPTO_MOD["core_crypto/Cryptographic primitives"]
FFT_IMPL["core_crypto/fft_impl/FFT implementations"]
FFT64["fft_impl/fft64/64-bit FFT"]
FFT128["fft_impl/fft128/128-bit FFT"]
DECOMP["commons/math/decomposition/Number decomposition"]
C_API_MOD["c_api/C language bindings"]
WASM_MOD["js_on_wasm_api/WebAssembly bindings"]
ZK_MOD["zk/Zero-knowledge proofs"]
STRINGS_MOD["strings/String operations"]
KEYCACHE["keycache/Key caching system"]
```

**Module Structure and Dependencies**

Sources: [tfhe/src/lib.rs L84-L158](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/lib.rs#L84-L158)

 [tfhe/src/high_level_api/prelude.rs L9-L34](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/prelude.rs#L9-L34)

 [tfhe/src/core_crypto/fft_impl/fft64/](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/fft_impl/fft64/)

 [tfhe/src/core_crypto/commons/math/decomposition/](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/math/decomposition/)

## Device and Memory Management

The system supports heterogeneous computing environments with automatic device management and memory movement between CPU, GPU, and specialized accelerators.

| Component | Description | Key Types |
| --- | --- | --- |
| **Device Management** | Abstract device representation | `Device` enum (Cpu, Cuda, Hpu) |
| **Memory Movement** | Automatic data transfer between devices | `move_to_device()`, `current_device()` |
| **Backend Dispatch** | Runtime selection of computation backend | `InternalServerKey` enum variants |
| **GPU Integration** | CUDA streams and memory management | `CudaStreams`, `GpuIndex` |
| **HPU Support** | Hardware accelerator integration | `HpuDevice`, `HpuRadixCiphertext` |

The architecture ensures that users can write device-agnostic code while the system automatically handles the complexity of multi-device execution and memory management.

Sources: [tfhe/src/high_level_api/integers/unsigned/base.rs L244-L267](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/base.rs#L244-L267)

 [tfhe/src/high_level_api/integers/unsigned/ops.rs L67-L104](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/ops.rs#L67-L104)

 [tfhe/src/high_level_api/keys.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/keys.rs)

## Error Handling and Type Safety

The system employs Rust's type system and error handling mechanisms to provide compile-time guarantees and runtime safety for cryptographic operations.

```mermaid
flowchart TD

subgraph Result_Handling ["Result Handling"]
end

subgraph Error_Types ["Error Types"]
end

subgraph Type_Safety_Mechanisms ["Type Safety Mechanisms"]
end

FHE_ID["FheUintId/FheIntId traitsType-level bit width"]
CONFORMANCE["ParameterSetConformant traitParameter validation"]
TAGGED["Tagged traitCiphertext tagging"]
TFHE_ERROR["Error enumTop-level error type"]
ERROR_KIND["ErrorKind enumError classification"]
INVALID_RANGE["InvalidRangeErrorBitslice range errors"]
NOT_TRIVIAL["NotTrivialCiphertextErrorTrivial decryption errors"]
RESULT_TYPE["Result<T> = std::result::Result<T, Error>"]
UNWRAP_EXT["UnwrapResultExt traitEnhanced error context"]

    CONFORMANCE --> TAGGED
```

**Error Handling and Type Safety Architecture**

Sources: [tfhe/src/error.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/error.rs)

 [tfhe/src/lib.rs L148-L151](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/lib.rs#L148-L151)

 [tfhe/src/high_level_api/traits.rs L197-L201](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/traits.rs#L197-L201)

 [tfhe/src/conformance.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/conformance.rs)