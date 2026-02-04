# High-Level APIs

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

The High-Level APIs provide user-friendly, type-safe interfaces for fully homomorphic encryption operations in tfhe-rs. These APIs abstract the underlying cryptographic complexity while supporting multiple data types (unsigned integers, signed integers, booleans), arithmetic and logical operations, and multi-device execution (CPU, GPU, HPU). For information about the underlying cryptographic primitives, see [Core Cryptography](/zama-ai/tfhe-rs/3-core-cryptography). For GPU-specific acceleration details, see [GPU Acceleration](/zama-ai/tfhe-rs/4-gpu-acceleration).

## Type System Architecture

The high-level API is built around three core encrypted data types, each with comprehensive operation support and multi-device capabilities.

```mermaid
flowchart TD

subgraph Internal_Representation ["Internal Representation"]
end

subgraph Concrete_Types ["Concrete Types"]
end

subgraph Type_System ["Type System"]
end

subgraph Core_Types ["Core Types"]
end

FheUint["FheUint<Id>Unsigned Integers"]
FheInt["FheInt<Id>Signed Integers"]
FheBool["FheBoolBooleans"]
FheUintId["FheUintId traitSize specification"]
FheIntId["FheIntId traitSize specification"]
IntegerId["IntegerId traitBase identifier"]
FheUint8["FheUint8, FheUint16FheUint32, FheUint64"]
FheInt8["FheInt8, FheInt16FheInt32, FheInt64"]
RadixCiphertext["RadixCiphertextCPU/GPU/HPU variants"]
SignedRadixCiphertext["SignedRadixCiphertextCPU/GPU/HPU variants"]
InnerBoolean["InnerBooleanCPU/GPU/HPU variants"]

    FheUint --> FheUintId
    FheInt --> FheIntId
    FheUintId --> IntegerId
    FheIntId --> IntegerId
    FheUint --> FheUint8
    FheInt --> FheInt8
    FheUint --> RadixCiphertext
    FheInt --> SignedRadixCiphertext
    FheBool --> InnerBoolean
```

Sources: [tfhe/src/high_level_api/integers/unsigned/base.rs L68-L91](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/base.rs#L68-L91)

 [tfhe/src/high_level_api/integers/signed/base.rs L20-L41](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/signed/base.rs#L20-L41)

 [tfhe/src/high_level_api/booleans/base.rs L59-L64](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/booleans/base.rs#L59-L64)

## Multi-Device Architecture

The high-level APIs support transparent multi-device execution with automatic memory management and device-specific optimizations.

```mermaid
flowchart TD

subgraph Global_State ["Global State"]
end

subgraph HPU_Backend ["HPU Backend"]
end

subgraph GPU_Backend ["GPU Backend"]
end

subgraph CPU_Backend ["CPU Backend"]
end

subgraph Device_Abstraction ["Device Abstraction"]
end

Device["Device enumCpu | Cuda | Hpu"]
DeviceManager["move_to_device()current_device()"]
CpuKey["InternalServerKey::Cpu"]
CpuOps["cpu_key.pbs_key()parallelized operations"]
CudaKey["InternalServerKey::Cuda"]
CudaStreams["cuda_key.streams"]
CudaOps["cuda_key.key.keyGPU kernels"]
HpuKey["InternalServerKey::Hpu"]
HpuOps["HpuRadixCiphertext::execIOP operations"]
GlobalState["global_state::with_internal_keys"]
ServerKeySwitch["with_thread_local_hpu_device"]

    GlobalState --> CpuKey
    GlobalState --> CudaKey
    GlobalState --> HpuKey
    CpuKey --> CpuOps
    CudaKey --> CudaStreams
    CudaKey --> CudaOps
    HpuKey --> HpuOps
    Device --> DeviceManager
```

Sources: [tfhe/src/high_level_api/integers/unsigned/base.rs L249-L267](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/base.rs#L249-L267)

 [tfhe/src/high_level_api/integers/unsigned/ops.rs L67-L114](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/ops.rs#L67-L114)

 [tfhe/src/high_level_api/global_state.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/global_state.rs)

## Operation Traits and Implementation

The API provides a comprehensive set of traits for homomorphic operations, with implementations that dispatch to the appropriate backend based on the current server key configuration.

| Trait Category | Key Traits | Purpose |
| --- | --- | --- |
| **Arithmetic** | `Add`, `Sub`, `Mul`, `Div`, `DivRem` | Basic arithmetic operations |
| **Comparison** | `FheEq`, `FheOrd`, `FheMax`, `FheMin` | Encrypted comparisons |
| **Bitwise** | `BitAnd`, `BitOr`, `BitXor`, `Not` | Bit manipulation |
| **Rotation** | `RotateLeft`, `RotateRight` | Bit rotation operations |
| **Conditional** | `IfThenElse`, `ScalarIfThenElse` | Conditional selection |
| **Utility** | `BitSlice`, `OverflowingAdd` | Specialized operations |

```mermaid
flowchart TD

subgraph Operation_Dispatch ["Operation Dispatch"]
end

Operation["Generic Operation&FheUint, &FheInt, FheBool"]
GlobalState["global_state::with_internal_keys"]
CpuPath["CPU: pbs_key().op_parallelized()"]
GpuPath["GPU: cuda_key.key.key.op(streams)"]
HpuPath["HPU: HpuRadixCiphertext::exec()"]

    Operation --> GlobalState
    GlobalState --> CpuPath
    GlobalState --> GpuPath
    GlobalState --> HpuPath
```

Sources: [tfhe/src/high_level_api/traits.rs L74-L220](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/traits.rs#L74-L220)

 [tfhe/src/high_level_api/integers/unsigned/ops.rs L900-L947](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/ops.rs#L900-L947)

 [tfhe/src/high_level_api/integers/signed/ops.rs L145-L168](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/signed/ops.rs#L145-L168)

## Encryption and Key Management

The high-level APIs support multiple encryption paradigms and key types, with automatic device placement and trivial encryption capabilities.

```mermaid
flowchart TD

subgraph Implementation_Pattern ["Implementation Pattern"]
end

subgraph Encryption_Traits ["Encryption Traits"]
end

subgraph Key_Types ["Key Types"]
end

ClientKey["ClientKeyPrivate encryption/decryption"]
PublicKey["PublicKeyPublic encryption only"]
CompressedPublicKey["CompressedPublicKeySpace-efficient public key"]
FheTryEncrypt["FheTryEncrypt<T, Key>Fallible encryption"]
FheEncrypt["FheEncrypt<T, Key>Infallible wrapper"]
FheTrivialEncrypt["FheTrivialEncrypt<T>Unencrypted values"]
FheDecrypt["FheDecrypt<T>Decryption to clear type"]
DeviceMove["move_to_device_of_server_key_if_set()"]
NewWrapper["Self::new(ciphertext, tag)"]

    ClientKey --> FheTryEncrypt
    PublicKey --> FheTryEncrypt
    CompressedPublicKey --> FheTryEncrypt
    FheTryEncrypt --> TryEncrypt
    TryEncrypt --> DeviceMove
    DeviceMove --> NewWrapper
```

Sources: [tfhe/src/high_level_api/integers/unsigned/encrypt.rs L43-L61](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/encrypt.rs#L43-L61)

 [tfhe/src/high_level_api/integers/signed/encrypt.rs L43-L57](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/signed/encrypt.rs#L43-L57)

 [tfhe/src/high_level_api/booleans/encrypt.rs L12-L21](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/booleans/encrypt.rs#L12-L21)

## Specialized Operations

The high-level APIs include domain-specific operations optimized for each data type, providing both functional and performance benefits.

### Integer-Specific Operations

```mermaid
flowchart TD

subgraph Device_Support ["Device Support"]
end

subgraph FheInt_Operations ["FheInt Operations"]
end

subgraph FheUint_Operations ["FheUint Operations"]
end

IsEven["is_even() -> FheBool"]
IsOdd["is_odd() -> FheBool"]
LeadingZeros["leading_zeros() -> FheUint32"]
TrailingZeros["trailing_zeros() -> FheUint32"]
Sum["sum(collection) -> Self"]
Abs["abs() -> Self"]
SignedLeading["leading_zeros() -> FheUint32"]
SignedSum["sum(Iterator) -> Self"]
CpuImpl["CPU: pbs_key().op_parallelized()"]
GpuImpl["GPU: cuda_key.key.key.op(streams)"]
HpuImpl["HPU: Various IOP opcodes"]

    IsEven --> CpuImpl
    IsOdd --> GpuImpl
    Abs --> HpuImpl
```

Sources: [tfhe/src/high_level_api/integers/unsigned/base.rs L281-L361](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/base.rs#L281-L361)

 [tfhe/src/high_level_api/integers/signed/base.rs L164-L293](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/signed/base.rs#L164-L293)

 [tfhe/src/high_level_api/integers/unsigned/ops.rs L35-L116](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/ops.rs#L35-L116)

### Boolean Operations

```mermaid
flowchart TD

subgraph Integration_with_Integers ["Integration with Integers"]
end

subgraph FheBool_Core ["FheBool Core"]
end

BoolOps["BitAnd, BitOr, BitXorBoolean logic operations"]
Conditional["IfThenElse<T>Conditional selection"]
ScalarConditional["ScalarIfThenElse<T, U>Mixed conditional selection"]
UintConditional["IfThenElse<FheUint<Id>>"]
IntConditional["IfThenElse<FheInt<Id>>"]
MixedConditional["ScalarIfThenElse<FheUint, Scalar>"]

    BoolOps --> UintConditional
    Conditional --> IntConditional
    ScalarConditional --> MixedConditional
```

Sources: [tfhe/src/high_level_api/booleans/base.rs L443-L501](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/booleans/base.rs#L443-L501)

 [tfhe/src/high_level_api/booleans/base.rs L204-L305](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/booleans/base.rs#L204-L305)

## GPU Memory Management

For GPU-accelerated operations, the high-level APIs provide memory size estimation and validation utilities to ensure efficient resource usage.

```mermaid
flowchart TD

subgraph Usage_Pattern ["Usage Pattern"]
end

subgraph Memory_Validation ["Memory Validation"]
end

subgraph GPU_Size_Traits ["GPU Size Traits"]
end

SizeOnGpu["SizeOnGpu<Rhs>Basic size estimation"]
OperationSizes["AddSizeOnGpu, MulSizeOnGpuSubSizeOnGpu, DivSizeOnGpu"]
ComparisonSizes["FheEqSizeOnGpu, FheOrdSizeOnGpuFheMaxSizeOnGpu, FheMinSizeOnGpu"]
CheckMalloc["check_valid_cuda_malloc(size, GpuIndex)"]
GpuIndex["GpuIndex::new(device_id)"]
GetSize["operation.get_op_size_on_gpu(operand)"]
Validate["check_valid_cuda_malloc(size, gpu)"]
Execute["Perform GPU operation"]

    SizeOnGpu --> GetSize
    OperationSizes --> GetSize
    GetSize --> Validate
    Validate --> Execute
    CheckMalloc --> Validate
```

Sources: [tfhe/src/high_level_api/traits.rs L246-L351](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/traits.rs#L246-L351)

 [tfhe/src/high_level_api/integers/unsigned/tests/gpu.rs L172-L213](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/tests/gpu.rs#L172-L213)

 [tfhe/src/high_level_api/integers/unsigned/scalar_ops.rs L314-L372](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/integers/unsigned/scalar_ops.rs#L314-L372)

The High-Level APIs serve as the primary interface for developers using tfhe-rs, providing type safety, device abstraction, and comprehensive operation support while maintaining compatibility with the underlying cryptographic implementations documented in [Core Cryptography](/zama-ai/tfhe-rs/3-core-cryptography) and [GPU Acceleration](/zama-ai/tfhe-rs/4-gpu-acceleration).