# Shortint Operations

> **Relevant source files**
> * [tfhe/src/integer/wopbs/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/wopbs/mod.rs)
> * [tfhe/src/integer/wopbs/test.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/wopbs/test.rs)
> * [tfhe/src/shortint/engine/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/engine/mod.rs)
> * [tfhe/src/shortint/engine/wopbs/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/engine/wopbs/mod.rs)
> * [tfhe/src/shortint/server_key/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs)
> * [tfhe/src/shortint/wopbs/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/wopbs/mod.rs)
> * [tfhe/src/shortint/wopbs/test.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/wopbs/test.rs)

This document covers the homomorphic operations available for shortint ciphertexts in the TFHE-rs library. Shortint operations form the foundational layer for performing computations on encrypted short integers (typically 1-8 bits) while preserving their encrypted state.

For information about parameter management and key generation, see [Parameters and Key Management](/zama-ai/tfhe-rs/3.1-parameters-and-key-management). For higher-level integer operations built on top of shortint operations, see [Integer Operations](/zama-ai/tfhe-rs/3.5-integer-operations). For the underlying cryptographic primitives, see [Core Primitives and FFT](/zama-ai/tfhe-rs/3.3-core-primitives-and-fft) and [Programmable Bootstrapping](/zama-ai/tfhe-rs/3.4-programmable-bootstrapping).

## Core Components Architecture

The shortint operations system is built around several key components that work together to enable homomorphic computation:

```mermaid
flowchart TD

subgraph Operations ["Operations"]
end

subgraph Bootstrapping_Keys ["Bootstrapping Keys"]
end

subgraph Atomic_Patterns ["Atomic Patterns"]
end

subgraph Key_Components ["Key Components"]
end

ServerKey["ServerKeyGenericServerKey<AP>"]
WopbsKey["WopbsKeyAlternative PBS Key"]
Engine["ShortintEngineComputation Manager"]
StandardPattern["StandardAtomicPatternServerKey"]
AtomicPattern["AtomicPatternServerKey"]
ClassicBSK["Classic BSKFourierLweBootstrapKeyOwned"]
MultiBitBSK["MultiBit BSKFourierLweMultiBitBootstrapKeyOwned"]
LookupTables["Lookup Table Operationsapply_lookup_table"]
Arithmetic["Arithmetic Operationsadd, mul, sub"]
WopbsOps["WoPBS Operationsprogrammable_bootstrapping"]

    ServerKey --> StandardPattern
    ServerKey --> AtomicPattern
    StandardPattern --> ClassicBSK
    StandardPattern --> MultiBitBSK
    ServerKey --> LookupTables
    ServerKey --> Arithmetic
    WopbsKey --> WopbsOps
    Engine --> ServerKey
    Engine --> WopbsKey
```

Sources: [tfhe/src/shortint/server_key/mod.rs L446-L463](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L446-L463)

 [tfhe/src/shortint/server_key/mod.rs L147-L162](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L147-L162)

 [tfhe/src/shortint/engine/mod.rs L281-L298](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/engine/mod.rs#L281-L298)

## ServerKey Operations Framework

The `ServerKey` provides the primary interface for shortint homomorphic operations through a generic structure that supports different atomic patterns:

```mermaid
flowchart TD

subgraph Core_Operations ["Core Operations"]
end

subgraph Type_Aliases ["Type Aliases"]
end

subgraph ServerKey_Structure ["ServerKey Structure"]
end

GenericServerKey["GenericServerKey<AP>message_moduluscarry_modulusmax_degreemax_noise_level"]
ServerKeyAlias["ServerKeyAtomicPatternServerKey"]
StandardServerKey["StandardServerKeyStandardAtomicPatternServerKey"]
ViewTypes["ServerKeyViewStandardServerKeyView"]
LUTGen["generate_lookup_tablegenerate_msg_lookup_table"]
LUTApply["apply_lookup_tableapply_lookup_table_assign"]
ManyLUT["generate_many_lookup_tableapply_many_lookup_table"]
MessageOps["message_extractcarry_extract"]

    GenericServerKey --> ServerKeyAlias
    GenericServerKey --> StandardServerKey
    GenericServerKey --> ViewTypes
    ServerKeyAlias --> LUTGen
    ServerKeyAlias --> LUTApply
    ServerKeyAlias --> ManyLUT
    ServerKeyAlias --> MessageOps
```

Sources: [tfhe/src/shortint/server_key/mod.rs L478-L481](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L478-L481)

 [tfhe/src/shortint/server_key/mod.rs L632-L667](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L632-L667)

 [tfhe/src/shortint/server_key/mod.rs L753-L765](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L753-L765)

## Lookup Table Operations

Lookup tables are the primary mechanism for applying arbitrary functions to encrypted shortint values. The system provides several types of lookup table operations:

### Single Function Lookup Tables

The basic lookup table generation allows applying a single function to a ciphertext:

| Method | Purpose | Return Type |
| --- | --- | --- |
| `generate_lookup_table` | Creates LUT for arbitrary function | `LookupTableOwned` |
| `generate_msg_lookup_table` | Creates LUT operating only on message bits | `LookupTableOwned` |
| `apply_lookup_table` | Applies LUT to ciphertext | `Ciphertext` |
| `apply_lookup_table_assign` | In-place LUT application | `void` |

Sources: [tfhe/src/shortint/server_key/mod.rs L753-L765](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L753-L765)

 [tfhe/src/shortint/server_key/mod.rs L793-L798](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L793-L798)

 [tfhe/src/shortint/server_key/mod.rs L883-L901](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L883-L901)

### Multi-Function Lookup Tables

The system supports applying multiple functions simultaneously through the `ManyLookupTable` mechanism:

```mermaid
flowchart TD

subgraph Many_LUT_Application ["Many LUT Application"]
end

subgraph Many_LUT_Generation ["Many LUT Generation"]
end

Functions["&[&dyn Fn(u64) -> u64]Array of Functions"]
ManyLUTGen["generate_many_lookup_table"]
ManyLUTStruct["ManyLookupTableOwnedacc: GlweCiphertextinput_max_degreesample_extraction_strideper_function_output_degree"]
InputCT["Input Ciphertext"]
ManyLUTApply["apply_many_lookup_table"]
OutputCTs["Vec<Ciphertext>One per function"]

    Functions --> ManyLUTGen
    ManyLUTGen --> ManyLUTStruct
    InputCT --> ManyLUTApply
    ManyLUTStruct --> ManyLUTApply
    ManyLUTApply --> OutputCTs
```

Sources: [tfhe/src/shortint/server_key/mod.rs L831-L858](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L831-L858)

 [tfhe/src/shortint/server_key/mod.rs L938-L954](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L938-L954)

 [tfhe/src/shortint/engine/mod.rs L167-L248](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/engine/mod.rs#L167-L248)

## WoPBS System Architecture

The WithOut Padding Programmable Bootstrapping (WoPBS) system provides an alternative PBS approach that doesn't require padding bits:

```mermaid
flowchart TD

subgraph Specialized_Features ["Specialized Features"]
end

subgraph WoPBS_Operations ["WoPBS Operations"]
end

subgraph WoPBS_Key_Components ["WoPBS Key Components"]
end

WopbsKey["WopbsKey"]
WopbsServerKey["wopbs_server_keyStandardServerKey"]
PbsServerKey["pbs_server_keyStandardServerKey"]
CBSPFPKSK["cbs_pfpkskCircuit Bootstrap Keys"]
KskPbsToWopbs["ksk_pbs_to_wopbsKeyswitch Key"]
LUTGeneration["generate_lutgenerate_lut_without_paddinggenerate_lut_native_crt"]
PBSOperations["programmable_bootstrappingwopbsprogrammable_bootstrapping_native_crt"]
KeyswitchOps["keyswitch_to_wopbs_paramskeyswitch_to_pbs_params"]
ExtractBits["extract_bitsextract_bits_assign"]
CircuitBootstrap["circuit_bootstrapping_vertical_packing"]

    WopbsKey --> WopbsServerKey
    WopbsKey --> PbsServerKey
    WopbsKey --> CBSPFPKSK
    WopbsKey --> KskPbsToWopbs
    WopbsKey --> LUTGeneration
    WopbsKey --> PBSOperations
    WopbsKey --> KeyswitchOps
    WopbsKey --> ExtractBits
    WopbsKey --> CircuitBootstrap
```

Sources: [tfhe/src/shortint/wopbs/mod.rs L18-L28](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/wopbs/mod.rs#L18-L28)

 [tfhe/src/shortint/wopbs/mod.rs L237-L346](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/wopbs/mod.rs#L237-L346)

 [tfhe/src/shortint/engine/wopbs/mod.rs L14-L201](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/engine/wopbs/mod.rs#L14-L201)

## Operation Categories

The shortint operations system organizes operations into several categories, each handled by specific modules:

### Arithmetic Operations

| Module | Operations | Key Functions |
| --- | --- | --- |
| `add` | Addition operations | `unchecked_add`, `smart_add` |
| `sub` | Subtraction operations | `unchecked_sub`, `smart_sub` |
| `mul` | Multiplication operations | `unchecked_mul`, `smart_mul` |
| `scalar_add` | Scalar addition | `unchecked_scalar_add` |
| `scalar_mul` | Scalar multiplication | `unchecked_scalar_mul` |

### Bitwise Operations

| Module | Operations | Key Functions |
| --- | --- | --- |
| `bitwise_op` | Bitwise operations | `unchecked_bitand`, `unchecked_bitor` |
| `scalar_bitwise_op` | Scalar bitwise ops | `unchecked_scalar_bitand` |
| `shift` | Bit shifting | `unchecked_left_shift`, `unchecked_right_shift` |

### Comparison Operations

| Module | Operations | Key Functions |
| --- | --- | --- |
| `comp_op` | Comparison operations | `unchecked_greater`, `unchecked_equal` |

Sources: [tfhe/src/shortint/server_key/mod.rs L5-L21](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L5-L21)

## Error Handling and Validation

The system provides comprehensive error checking through the `CheckError` enum and validation methods:

```mermaid
flowchart TD

subgraph Error_Handling ["Error Handling"]
end

subgraph Error_Types ["Error Types"]
end

subgraph Validation_Methods ["Validation Methods"]
end

CheckOp["ServerKey operation checks"]
DegreeCheck["Degree validation"]
NoiseCheck["Noise level validation"]
CarryFull["CarryFulldegree exceeds max_degree"]
NoiseTooBig["NoiseTooBignoise_level exceeds max"]
UnscaledOverlap["UnscaledScaledOverlapscaling conflicts"]
CheckError["CheckError enum"]
ErrorDisplay["Display implementation"]
ErrorTrait["std::error::Error trait"]

    CarryFull --> CheckError
    NoiseTooBig --> CheckError
    UnscaledOverlap --> CheckError
    CheckError --> ErrorDisplay
    CheckError --> ErrorTrait
    CheckOp --> DegreeCheck
    CheckOp --> NoiseCheck
```

Sources: [tfhe/src/shortint/server_key/mod.rs L92-L146](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L92-L146)

## Engine Integration

The `ShortintEngine` provides the computational backend for all shortint operations, managing memory buffers and cryptographic generators:

```mermaid
flowchart TD

subgraph Engine_Methods ["Engine Methods"]
end

subgraph Engine_Components ["Engine Components"]
end

SecretGen["secret_generatorSecretRandomGenerator"]
EncryptGen["encryption_generatorEncryptionRandomGenerator"]
Seeder["seederDeterministicSeeder"]
CompBuffers["computation_buffersComputationBuffers"]
CTBuffers["ciphertext_buffersCiphertextBuffer"]
ThreadLocal["with_thread_local_mutThread-safe access"]
GetBuffers["get_buffersBuffer management"]
ServerKeyGen["new_server_keyKey generation"]
WopbsKeyGen["new_wopbs_keyWoPBS key creation"]

    SecretGen --> ThreadLocal
    EncryptGen --> ThreadLocal
    CompBuffers --> GetBuffers
    CTBuffers --> GetBuffers
    ThreadLocal --> ServerKeyGen
    ThreadLocal --> WopbsKeyGen
```

Sources: [tfhe/src/shortint/engine/mod.rs L275-L369](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/engine/mod.rs#L275-L369)

 [tfhe/src/shortint/engine/mod.rs L31-L33](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/engine/mod.rs#L31-L33)

 [tfhe/src/shortint/engine/mod.rs L304-L309](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/engine/mod.rs#L304-L309)

# Shortint Operations

This document covers the homomorphic operations available for shortint ciphertexts in the TFHE-rs library. Shortint operations form the foundational layer for performing computations on encrypted short integers (typically 1-8 bits) while preserving their encrypted state.

For information about parameter management and key generation, see [Parameters and Key Management](/zama-ai/tfhe-rs/3.1-parameters-and-key-management). For higher-level integer operations built on top of shortint operations, see [Integer Operations](/zama-ai/tfhe-rs/3.5-integer-operations). For the underlying cryptographic primitives, see [Core Primitives and FFT](/zama-ai/tfhe-rs/3.3-core-primitives-and-fft) and [Programmable Bootstrapping](/zama-ai/tfhe-rs/3.4-programmable-bootstrapping).

## Core Components Architecture

The shortint operations system is built around several key components that work together to enable homomorphic computation:

```mermaid
flowchart TD

subgraph Operations ["Operations"]
end

subgraph Bootstrapping_Keys ["Bootstrapping Keys"]
end

subgraph Atomic_Patterns ["Atomic Patterns"]
end

subgraph Key_Components ["Key Components"]
end

ServerKey["ServerKeyGenericServerKey<AP>"]
WopbsKey["WopbsKeyAlternative PBS Key"]
Engine["ShortintEngineComputation Manager"]
StandardPattern["StandardAtomicPatternServerKey"]
AtomicPattern["AtomicPatternServerKey"]
ClassicBSK["Classic BSKFourierLweBootstrapKeyOwned"]
MultiBitBSK["MultiBit BSKFourierLweMultiBitBootstrapKeyOwned"]
LookupTables["Lookup Table Operationsapply_lookup_table"]
Arithmetic["Arithmetic Operationsadd, mul, sub"]
WopbsOps["WoPBS Operationsprogrammable_bootstrapping"]

    ServerKey --> StandardPattern
    ServerKey --> AtomicPattern
    StandardPattern --> ClassicBSK
    StandardPattern --> MultiBitBSK
    ServerKey --> LookupTables
    ServerKey --> Arithmetic
    WopbsKey --> WopbsOps
    Engine --> ServerKey
    Engine --> WopbsKey
```

Sources: [tfhe/src/shortint/server_key/mod.rs L446-L463](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L446-L463)

 [tfhe/src/shortint/server_key/mod.rs L147-L162](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L147-L162)

 [tfhe/src/shortint/engine/mod.rs L281-L298](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/engine/mod.rs#L281-L298)

## ServerKey Operations Framework

The `ServerKey` provides the primary interface for shortint homomorphic operations through a generic structure that supports different atomic patterns:

```mermaid
flowchart TD

subgraph Core_Operations ["Core Operations"]
end

subgraph Type_Aliases ["Type Aliases"]
end

subgraph ServerKey_Structure ["ServerKey Structure"]
end

GenericServerKey["GenericServerKey<AP>message_moduluscarry_modulusmax_degreemax_noise_level"]
ServerKeyAlias["ServerKeyAtomicPatternServerKey"]
StandardServerKey["StandardServerKeyStandardAtomicPatternServerKey"]
ViewTypes["ServerKeyViewStandardServerKeyView"]
LUTGen["generate_lookup_tablegenerate_msg_lookup_table"]
LUTApply["apply_lookup_tableapply_lookup_table_assign"]
ManyLUT["generate_many_lookup_tableapply_many_lookup_table"]
MessageOps["message_extractcarry_extract"]

    GenericServerKey --> ServerKeyAlias
    GenericServerKey --> StandardServerKey
    GenericServerKey --> ViewTypes
    ServerKeyAlias --> LUTGen
    ServerKeyAlias --> LUTApply
    ServerKeyAlias --> ManyLUT
    ServerKeyAlias --> MessageOps
```

Sources: [tfhe/src/shortint/server_key/mod.rs L478-L481](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L478-L481)

 [tfhe/src/shortint/server_key/mod.rs L632-L667](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L632-L667)

 [tfhe/src/shortint/server_key/mod.rs L753-L765](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L753-L765)

## Lookup Table Operations

Lookup tables are the primary mechanism for applying arbitrary functions to encrypted shortint values. The system provides several types of lookup table operations:

### Single Function Lookup Tables

The basic lookup table generation allows applying a single function to a ciphertext:

| Method | Purpose | Return Type |
| --- | --- | --- |
| `generate_lookup_table` | Creates LUT for arbitrary function | `LookupTableOwned` |
| `generate_msg_lookup_table` | Creates LUT operating only on message bits | `LookupTableOwned` |
| `apply_lookup_table` | Applies LUT to ciphertext | `Ciphertext` |
| `apply_lookup_table_assign` | In-place LUT application | `void` |

Sources: [tfhe/src/shortint/server_key/mod.rs L753-L765](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L753-L765)

 [tfhe/src/shortint/server_key/mod.rs L793-L798](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L793-L798)

 [tfhe/src/shortint/server_key/mod.rs L883-L901](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L883-L901)

### Multi-Function Lookup Tables

The system supports applying multiple functions simultaneously through the `ManyLookupTable` mechanism:

```mermaid
flowchart TD

subgraph Many_LUT_Application ["Many LUT Application"]
end

subgraph Many_LUT_Generation ["Many LUT Generation"]
end

Functions["&[&dyn Fn(u64) -> u64]Array of Functions"]
ManyLUTGen["generate_many_lookup_table"]
ManyLUTStruct["ManyLookupTableOwnedacc: GlweCiphertextinput_max_degreesample_extraction_strideper_function_output_degree"]
InputCT["Input Ciphertext"]
ManyLUTApply["apply_many_lookup_table"]
OutputCTs["Vec<Ciphertext>One per function"]

    Functions --> ManyLUTGen
    ManyLUTGen --> ManyLUTStruct
    InputCT --> ManyLUTApply
    ManyLUTStruct --> ManyLUTApply
    ManyLUTApply --> OutputCTs
```

Sources: [tfhe/src/shortint/server_key/mod.rs L831-L858](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L831-L858)

 [tfhe/src/shortint/server_key/mod.rs L938-L954](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L938-L954)

 [tfhe/src/shortint/engine/mod.rs L167-L248](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/engine/mod.rs#L167-L248)

## WoPBS System Architecture

The WithOut Padding Programmable Bootstrapping (WoPBS) system provides an alternative PBS approach that doesn't require padding bits:

```mermaid
flowchart TD

subgraph Specialized_Features ["Specialized Features"]
end

subgraph WoPBS_Operations ["WoPBS Operations"]
end

subgraph WoPBS_Key_Components ["WoPBS Key Components"]
end

WopbsKey["WopbsKey"]
WopbsServerKey["wopbs_server_keyStandardServerKey"]
PbsServerKey["pbs_server_keyStandardServerKey"]
CBSPFPKSK["cbs_pfpkskCircuit Bootstrap Keys"]
KskPbsToWopbs["ksk_pbs_to_wopbsKeyswitch Key"]
LUTGeneration["generate_lutgenerate_lut_without_paddinggenerate_lut_native_crt"]
PBSOperations["programmable_bootstrappingwopbsprogrammable_bootstrapping_native_crt"]
KeyswitchOps["keyswitch_to_wopbs_paramskeyswitch_to_pbs_params"]
ExtractBits["extract_bitsextract_bits_assign"]
CircuitBootstrap["circuit_bootstrapping_vertical_packing"]

    WopbsKey --> WopbsServerKey
    WopbsKey --> PbsServerKey
    WopbsKey --> CBSPFPKSK
    WopbsKey --> KskPbsToWopbs
    WopbsKey --> LUTGeneration
    WopbsKey --> PBSOperations
    WopbsKey --> KeyswitchOps
    WopbsKey --> ExtractBits
    WopbsKey --> CircuitBootstrap
```

Sources: [tfhe/src/shortint/wopbs/mod.rs L18-L28](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/wopbs/mod.rs#L18-L28)

 [tfhe/src/shortint/wopbs/mod.rs L237-L346](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/wopbs/mod.rs#L237-L346)

 [tfhe/src/shortint/engine/wopbs/mod.rs L14-L201](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/engine/wopbs/mod.rs#L14-L201)

## Operation Categories

The shortint operations system organizes operations into several categories, each handled by specific modules:

### Arithmetic Operations

| Module | Operations | Key Functions |
| --- | --- | --- |
| `add` | Addition operations | `unchecked_add`, `smart_add` |
| `sub` | Subtraction operations | `unchecked_sub`, `smart_sub` |
| `mul` | Multiplication operations | `unchecked_mul`, `smart_mul` |
| `scalar_add` | Scalar addition | `unchecked_scalar_add` |
| `scalar_mul` | Scalar multiplication | `unchecked_scalar_mul` |

### Bitwise Operations

| Module | Operations | Key Functions |
| --- | --- | --- |
| `bitwise_op` | Bitwise operations | `unchecked_bitand`, `unchecked_bitor` |
| `scalar_bitwise_op` | Scalar bitwise ops | `unchecked_scalar_bitand` |
| `shift` | Bit shifting | `unchecked_left_shift`, `unchecked_right_shift` |

### Comparison Operations

| Module | Operations | Key Functions |
| --- | --- | --- |
| `comp_op` | Comparison operations | `unchecked_greater`, `unchecked_equal` |

Sources: [tfhe/src/shortint/server_key/mod.rs L5-L21](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L5-L21)

## Error Handling and Validation

The system provides comprehensive error checking through the `CheckError` enum and validation methods:

```mermaid
flowchart TD

subgraph Error_Handling ["Error Handling"]
end

subgraph Error_Types ["Error Types"]
end

subgraph Validation_Methods ["Validation Methods"]
end

CheckOp["ServerKey operation checks"]
DegreeCheck["Degree validation"]
NoiseCheck["Noise level validation"]
CarryFull["CarryFulldegree exceeds max_degree"]
NoiseTooBig["NoiseTooBignoise_level exceeds max"]
UnscaledOverlap["UnscaledScaledOverlapscaling conflicts"]
CheckError["CheckError enum"]
ErrorDisplay["Display implementation"]
ErrorTrait["std::error::Error trait"]

    CarryFull --> CheckError
    NoiseTooBig --> CheckError
    UnscaledOverlap --> CheckError
    CheckError --> ErrorDisplay
    CheckError --> ErrorTrait
    CheckOp --> DegreeCheck
    CheckOp --> NoiseCheck
```

Sources: [tfhe/src/shortint/server_key/mod.rs L92-L146](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L92-L146)

## Engine Integration

The `ShortintEngine` provides the computational backend for all shortint operations, managing memory buffers and cryptographic generators:

```mermaid
flowchart TD

subgraph Engine_Methods ["Engine Methods"]
end

subgraph Engine_Components ["Engine Components"]
end

SecretGen["secret_generatorSecretRandomGenerator"]
EncryptGen["encryption_generatorEncryptionRandomGenerator"]
Seeder["seederDeterministicSeeder"]
CompBuffers["computation_buffersComputationBuffers"]
CTBuffers["ciphertext_buffersCiphertextBuffer"]
ThreadLocal["with_thread_local_mutThread-safe access"]
GetBuffers["get_buffersBuffer management"]
ServerKeyGen["new_server_keyKey generation"]
WopbsKeyGen["new_wopbs_keyWoPBS key creation"]

    SecretGen --> ThreadLocal
    EncryptGen --> ThreadLocal
    CompBuffers --> GetBuffers
    CTBuffers --> GetBuffers
    ThreadLocal --> ServerKeyGen
    ThreadLocal --> WopbsKeyGen
```

Sources: [tfhe/src/shortint/engine/mod.rs L275-L369](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/engine/mod.rs#L275-L369)

 [tfhe/src/shortint/engine/mod.rs L31-L33](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/engine/mod.rs#L31-L33)

 [tfhe/src/shortint/engine/mod.rs L304-L309](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/engine/mod.rs#L304-L309)