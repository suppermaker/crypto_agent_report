# Integer and Boolean Operations

> **Relevant source files**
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

This document covers the high-level API operations for FHE (Fully Homomorphic Encryption) integers and booleans in tfhe-rs. It describes the `FheUint`, `FheInt`, and `FheBool` types, their supported operations, and the multi-device execution architecture.

For information about compact ciphertext storage and zero-knowledge proofs, see [Compact Ciphertext Lists](/zama-ai/tfhe-rs/2.2-compact-ciphertext-lists). For details about the underlying cryptographic primitives, see [Core Cryptography](/zama-ai/tfhe-rs/3-core-cryptography).

## Core Types and Architecture

The high-level API provides three primary encrypted data types that support homomorphic operations:

```mermaid
flowchart TD

subgraph Internal_Representations ["Internal Representations"]
end

subgraph Type_Specializations ["Type Specializations"]
end

subgraph HighLevel_Types ["High-Level Types"]
end

FheUint["FheUint<Id>Generic Unsigned Integer"]
FheInt["FheInt<Id>Generic Signed Integer"]
FheBool["FheBoolBoolean Type"]
FheUint8["FheUint8"]
FheUint16["FheUint16"]
FheUint32["FheUint32"]
FheUint64["FheUint64"]
FheInt8["FheInt8"]
FheInt16["FheInt16"]
FheInt32["FheInt32"]
FheInt64["FheInt64"]
RadixCiphertext["RadixCiphertext"]
SignedRadixCiphertext["SignedRadixCiphertext"]
InnerBoolean["InnerBoolean"]

    FheUint --> FheUint8
    FheUint --> FheUint16
    FheUint --> FheUint32
    FheUint --> FheUint64
    FheInt --> FheInt8
    FheInt --> FheInt16
    FheInt --> FheInt32
    FheInt --> FheInt64
    FheUint --> RadixCiphertext
    FheInt --> SignedRadixCiphertext
    FheBool --> InnerBoolean
```

**Core Type System**

The `FheUint<Id>` and `FheInt<Id>` types are generic over an `Id` parameter that determines their bit width and number of blocks. The `FheBool` type represents a single encrypted bit.

Sources: [tfhe/src/high_level_api/integers/unsigned/base.rs L70-L91](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/base.rs#L70-L91)

 [tfhe/src/high_level_api/integers/signed/base.rs L22-L41](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/signed/base.rs#L22-L41)

 [tfhe/src/high_level_api/booleans/base.rs L59-L64](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/booleans/base.rs#L59-L64)

## Multi-Device Operation Architecture

Operations are dispatched across multiple compute devices using a unified pattern:

```mermaid
flowchart TD

subgraph Backend_Operations ["Backend Operations"]
end

subgraph Device_Backends ["Device Backends"]
end

subgraph Global_State ["Global State"]
end

subgraph Operation_Request ["Operation Request"]
end

UserOp["User calls operation(e.g., a + b)"]
InternalServerKey["global_state::with_internal_keys"]
CpuKey["InternalServerKey::CpuCPU backend"]
CudaKey["InternalServerKey::CudaGPU backend"]
HpuKey["InternalServerKey::HpuHPU backend"]
CpuOp["cpu_key.pbs_key().add_parallelized()"]
CudaOp["cuda_key.key.key.add()"]
HpuOp["HpuRadixCiphertext::exec()"]

    UserOp --> InternalServerKey
    InternalServerKey --> CpuKey
    InternalServerKey --> CudaKey
    InternalServerKey --> HpuKey
    CpuKey --> CpuOp
    CudaKey --> CudaOp
    HpuKey --> HpuOp
```

**Device-Specific Implementations**

Each operation follows this dispatch pattern, with device-specific implementations handling the actual computation. The CPU backend uses parallelized operations, the GPU backend uses CUDA kernels, and the HPU backend uses custom instruction opcodes.

Sources: [tfhe/src/high_level_api/integers/unsigned/ops.rs L922-L946](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/ops.rs#L922-L946)

 [tfhe/src/high_level_api/integers/signed/ops.rs L57-L117](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/signed/ops.rs#L57-L117)

 [tfhe/src/high_level_api/booleans/base.rs L412-L440](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/booleans/base.rs#L412-L440)

## Operation Categories and Traits

The operation system is built around a comprehensive trait hierarchy:

```mermaid
flowchart TD

subgraph Aggregation_Operations ["Aggregation Operations"]
end

subgraph Specialized_Operations ["Specialized Operations"]
end

subgraph Comparison_Operations ["Comparison Operations"]
end

subgraph Bitwise_Operations ["Bitwise Operations"]
end

subgraph Arithmetic_Operations ["Arithmetic Operations"]
end

Sum["std::iter::SumEfficient summation"]
OverflowingOps["OverflowingAdd/Sub/Mul"]
RotateLeft["RotateLeft/RotateLeftAssign"]
RotateRight["RotateRight/RotateRightAssign"]
IfThenElse["IfThenElseConditional selection"]
BitSlice["BitSliceExtract bit ranges"]
FheEq["FheEqeq(), ne()"]
FheOrd["FheOrdlt(), le(), gt(), ge()"]
FheMin["FheMinmin()"]
FheMax["FheMaxmax()"]
BitAnd["BitAnd/BitAndAssign"]
BitOr["BitOr/BitOrAssign"]
BitXor["BitXor/BitXorAssign"]
Not["Not (bitwise)"]
Shl["Shl/ShlAssign"]
Shr["Shr/ShrAssign"]
Add["Add/AddAssign"]
Sub["Sub/SubAssign"]
Mul["Mul/MulAssign"]
Div["Div/DivAssign"]
Rem["Rem/RemAssign"]
DivRem["DivRemCombined div/rem"]
```

**Trait System Design**

The traits are designed to work with both ciphertext-ciphertext and ciphertext-scalar operations. Many traits have corresponding `SizeOnGpu` variants for GPU memory estimation.

Sources: [tfhe/src/high_level_api/traits.rs L82-L163](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/traits.rs#L82-L163)

 [tfhe/src/high_level_api/integers/unsigned/ops.rs L18-L31](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/ops.rs#L18-L31)

 [tfhe/src/high_level_api/prelude.rs L9-L14](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/prelude.rs#L9-L14)

## Boolean Operations and Conditional Logic

The `FheBool` type supports logical operations and conditional selection:

| Operation | Description | Return Type |
| --- | --- | --- |
| `&` (BitAnd) | Logical AND | `FheBool` |
| `\|` (BitOr) | Logical OR | `FheBool` |
| `^` (BitXor) | Logical XOR | `FheBool` |
| `!` (Not) | Logical NOT | `FheBool` |
| `if_then_else()` | Conditional selection | Input type |
| `scalar_if_then_else()` | Mixed scalar/ciphertext selection | Output type |

**Conditional Selection Pattern**

The `IfThenElse` trait enables secure conditional logic without revealing the condition:

```
// condition.if_then_else(value_if_true, value_if_false)
let result = condition.if_then_else(&encrypted_a, &encrypted_b);
```

Sources: [tfhe/src/high_level_api/booleans/base.rs L443-L502](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/booleans/base.rs#L443-L502)

 [tfhe/src/high_level_api/traits.rs L141-L163](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/traits.rs#L141-L163)

## Scalar and Ciphertext Operations

Operations support both ciphertext-ciphertext and ciphertext-scalar variants:

```mermaid
flowchart TD

subgraph Implementation_Macros ["Implementation Macros"]
end

subgraph ScalarCiphertext ["Scalar-Ciphertext"]
end

subgraph CiphertextScalar ["Ciphertext-Scalar"]
end

subgraph CiphertextCiphertext ["Ciphertext-Ciphertext"]
end

CC1["FheUint + FheUint"]
CC2["FheInt.eq(&FheInt)"]
CC3["FheBool & FheBool"]
CS1["FheUint + u32"]
CS2["FheInt.lt(i32)"]
CS3["FheUint.max(u64)"]
SC1["u32 + FheUint"]
SC2["i32 * FheInt"]
SC3["u64.rotate_left(FheUint)"]
GenericMacro["generic_integer_impl_operation!"]
ScalarMacro["generic_integer_impl_scalar_operation!"]
LeftMacro["generic_integer_impl_scalar_left_operation!"]

    CC1 --> GenericMacro
    CS1 --> ScalarMacro
    SC1 --> LeftMacro
```

**Macro-Generated Implementations**

The operation implementations use macros to generate consistent patterns across all type combinations, reducing code duplication while maintaining type safety.

Sources: [tfhe/src/high_level_api/integers/unsigned/ops.rs L863-L899](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/ops.rs#L863-L899)

 [tfhe/src/high_level_api/integers/unsigned/scalar_ops.rs L729-L767](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/scalar_ops.rs#L729-L767)

 [tfhe/src/high_level_api/integers/unsigned/scalar_ops.rs L803-L875](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/scalar_ops.rs#L803-L875)

## Specialized Integer Operations

Beyond standard arithmetic, the integer types provide specialized operations:

| Operation | Description | Available On |
| --- | --- | --- |
| `is_even()` / `is_odd()` | Parity testing | `FheUint`, `FheInt` |
| `leading_zeros()` | Count leading zero bits | `FheUint`, `FheInt` |
| `trailing_zeros()` | Count trailing zero bits | `FheUint`, `FheInt` |
| `leading_ones()` | Count leading one bits | `FheUint`, `FheInt` |
| `trailing_ones()` | Count trailing one bits | `FheUint`, `FheInt` |
| `ilog2()` | Integer logarithm base 2 | `FheUint`, `FheInt` |
| `abs()` | Absolute value | `FheInt` |
| `bitslice()` | Extract bit range | `FheUint` |

**Efficient Summation**

The `Sum` trait provides optimized multi-operand addition:

```
// More efficient than iterative addition
let result: FheUint32 = encrypted_values.iter().sum();
```

Sources: [tfhe/src/high_level_api/integers/unsigned/base.rs L282-L320](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/base.rs#L282-L320)

 [tfhe/src/high_level_api/integers/unsigned/ops.rs L35-L116](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/ops.rs#L35-L116)

 [tfhe/src/high_level_api/integers/unsigned/scalar_ops.rs L553-L644](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/scalar_ops.rs#L553-L644)

## GPU Memory Management

For GPU operations, size estimation traits predict memory requirements:

```mermaid
flowchart TD

subgraph Usage_Pattern ["Usage Pattern"]
end

subgraph Memory_Validation ["Memory Validation"]
end

subgraph Size_Estimation_Traits ["Size Estimation Traits"]
end

SizeOnGpu["SizeOnGpuBase memory size"]
AddSizeOnGpu["AddSizeOnGpuAddition buffer size"]
MulSizeOnGpu["MulSizeOnGpuMultiplication buffer size"]
FheOrdSizeOnGpu["FheOrdSizeOnGpuComparison buffer size"]
CheckValid["check_valid_cuda_malloc()"]
GpuIndex["GpuIndex::new(0)"]
GetSize["a.get_add_size_on_gpu(b)"]
Validate["check_valid_cuda_malloc(size, gpu_idx)"]
Allocate["Perform operation with pre-validated size"]

    AddSizeOnGpu --> GetSize
    GetSize --> Validate
    Validate --> CheckValid
    CheckValid --> Allocate
```

**GPU Memory Estimation**

These traits allow applications to validate GPU memory availability before performing operations, preventing runtime allocation failures.

Sources: [tfhe/src/high_level_api/traits.rs L246-L350](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/traits.rs#L246-L350)

 [tfhe/src/high_level_api/integers/unsigned/tests/gpu.rs L172-L213](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/tests/gpu.rs#L172-L213)

 [tfhe/src/high_level_api/integers/unsigned/scalar_ops.rs L314-L447](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/scalar_ops.rs#L314-L447)