# Compact Ciphertext Lists

> **Relevant source files**
> * [tfhe/c_api_tests/test_high_level_zk.c](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/c_api_tests/test_high_level_zk.c)
> * [tfhe/js_on_wasm_tests/test-hlapi-signed.js](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/js_on_wasm_tests/test-hlapi-signed.js)
> * [tfhe/js_on_wasm_tests/test-hlapi-unsigned.js](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/js_on_wasm_tests/test-hlapi-unsigned.js)
> * [tfhe/src/c_api/high_level_api/compact_list.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/c_api/high_level_api/compact_list.rs)
> * [tfhe/src/high_level_api/compact_list.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/compact_list.rs)
> * [tfhe/src/high_level_api/tests/tags_on_entities.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/tests/tags_on_entities.rs)
> * [tfhe/src/high_level_api/utils.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/utils.rs)
> * [tfhe/src/integer/ciphertext/compact_list.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/ciphertext/compact_list.rs)
> * [tfhe/src/integer/ciphertext/utils.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/ciphertext/utils.rs)
> * [tfhe/src/integer/key_switching_key/test.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/key_switching_key/test.rs)
> * [tfhe/src/js_on_wasm_api/js_high_level_api/integers.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/js_on_wasm_api/js_high_level_api/integers.rs)
> * [tfhe/src/shortint/ciphertext/zk.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/ciphertext/zk.rs)
> * [tfhe/web_wasm_parallel_tests/worker.js](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/web_wasm_parallel_tests/worker.js)

This document covers the Compact Ciphertext Lists system in tfhe-rs, which provides efficient storage and transmission of multiple encrypted values. For information about individual FHE types and operations, see [Integer and Boolean Operations](/zama-ai/tfhe-rs/2.1-integer-and-boolean-operations). For zero-knowledge proof verification, see [Zero-Knowledge Proofs](/zama-ai/tfhe-rs/5-zero-knowledge-proofs).

## Purpose and Overview

Compact Ciphertext Lists enable efficient encryption, storage, and transmission of multiple heterogeneous encrypted values. The system supports encrypting different data types (integers, booleans) into a single compact structure that can be expanded later for computation while maintaining type safety and metadata.

```mermaid
flowchart TD

subgraph Server_Side ["Server Side"]
end

subgraph Data_Types ["Data Types"]
end

subgraph Client_Side ["Client Side"]
end

CPK["CompactPublicKey"]
BUILDER["CompactCiphertextListBuilder"]
CCL["CompactCiphertextList"]
UINT["u32, u64, u128, U256"]
BOOL["bool"]
EXPANDER["CompactCiphertextListExpander"]
FHETYPES["FheUint32, FheInt64, FheBool"]

    CPK --> BUILDER
    UINT --> BUILDER
    INT --> BUILDER
    BOOL --> BUILDER
    BUILDER --> CCL
    CCL --> EXPANDER
    EXPANDER --> FHETYPES
```

Sources: [tfhe/src/high_level_api/compact_list.rs L287-L433](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/compact_list.rs#L287-L433)

 [tfhe/src/integer/ciphertext/compact_list.rs L150-L305](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/ciphertext/compact_list.rs#L150-L305)

## Core Components

### CompactCiphertextListBuilder

The builder pattern constructs compact lists by accumulating plaintext values and their metadata. Each value is decomposed into radix blocks according to the message modulus.

```mermaid
flowchart TD

subgraph Internal_State ["Internal State"]
end

subgraph Build_Operations ["Build Operations"]
end

subgraph Builder_Methods ["Builder Methods"]
end

PUSH["push()"]
PUSHNB["push_with_num_blocks()"]
EXTEND["extend()"]
BUILD["build()"]
BUILDPACKED["build_packed()"]
BUILDPROOF["build_with_proof_packed()"]
MESSAGES["messages: Vec"]
INFO["info: Vec"]
PK["pk: CompactPublicKey"]
CCL["CompactCiphertextList"]
PCCL["ProvenCompactCiphertextList"]

    PUSH --> MESSAGES
    PUSH --> INFO
    PUSHNB --> MESSAGES
    PUSHNB --> INFO
    BUILD --> CCL
    BUILDPACKED --> CCL
    BUILDPROOF --> PCCL
```

The `CompactCiphertextListBuilder` maintains a vector of decomposed message blocks and corresponding `DataKind` metadata that tracks the type and block count for each encrypted value.

Sources: [tfhe/src/integer/ciphertext/compact_list.rs L150-L305](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/ciphertext/compact_list.rs#L150-L305)

 [tfhe/src/high_level_api/compact_list.rs L287-L290](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/compact_list.rs#L287-L290)

### CompactCiphertextList

The core compact list structure contains the encrypted blocks and metadata needed for later expansion. It supports both CPU and GPU backends through the `InnerCompactCiphertextList` enum.

```mermaid
flowchart TD

subgraph Operations ["Operations"]
end

subgraph InnerCompactCiphertextList ["InnerCompactCiphertextList"]
end

subgraph CompactCiphertextList ["CompactCiphertextList"]
end

INNER["inner: InnerCompactCiphertextList"]
TAG["tag: Tag"]
CPU["Cpu(CompactCiphertextList)"]
GPU["Cuda(CudaFlattenedVecCompactCiphertextList)"]
LEN["len()"]
GETKIND["get_kind_of(index)"]
EXPAND["expand()"]
EXPANDKEY["expand_with_key()"]
EXPANDER["CompactCiphertextListExpander"]

    INNER --> CPU
    INNER --> GPU
    EXPAND --> EXPANDER
```

The `is_packed()` method determines if the list uses packing optimization by checking if the ciphertext degree exceeds the standard message modulus maximum degree.

Sources: [tfhe/src/high_level_api/compact_list.rs L148-L234](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/compact_list.rs#L148-L234)

 [tfhe/src/high_level_api/compact_list.rs L276-L281](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/compact_list.rs#L276-L281)

### CompactCiphertextListExpander

The expander provides type-safe access to individual encrypted values from the compact list. It maintains the expanded blocks and original metadata to enable proper reconstruction.

```mermaid
flowchart TD

subgraph Type_Safety ["Type Safety"]
end

subgraph Internal_Structure ["Internal Structure"]
end

subgraph Expander_Interface ["Expander Interface"]
end

GET["get(index)"]
GETKIND["get_kind_of(index)"]
BLOCKSOF["blocks_of(index)"]
EXPANDED["expanded_blocks: Vec"]
INFO["info: Vec"]
EXPANDABLE["Expandable trait"]
DATAKIND["DataKind matching"]
NUMBLOCKS["Block count validation"]

    GET --> EXPANDABLE
    EXPANDABLE --> DATAKIND
    DATAKIND --> NUMBLOCKS
    BLOCKSOF --> EXPANDED
    BLOCKSOF --> INFO
```

The `get<T>()` method uses the `Expandable` trait to ensure type safety, validating that the requested type matches the stored `DataKind` and has the correct number of blocks.

Sources: [tfhe/src/integer/ciphertext/compact_list.rs L307-L361](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/ciphertext/compact_list.rs#L307-L361)

 [tfhe/src/high_level_api/compact_list.rs L894-L975](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/compact_list.rs#L894-L975)

## Data Kind System

The `DataKind` enum tracks the type and structure of each encrypted value to enable correct expansion and type checking.

| DataKind Variant | Purpose | Block Calculation |
| --- | --- | --- |
| `Unsigned(usize)` | Unsigned integers | `n` blocks |
| `Signed(usize)` | Signed integers | `n` blocks |
| `Boolean` | Boolean values | 1 block |
| `String{n_chars, padded}` | ASCII strings | `n_chars * blocks_per_char` |

The `num_blocks()` method calculates the required block count based on the message modulus and data type. For strings, it uses `7.div_ceil(message_modulus.ilog2())` blocks per character.

Sources: [tfhe/src/integer/ciphertext/utils.rs L7-L32](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/ciphertext/utils.rs#L7-L32)

 [tfhe/src/integer/ciphertext/compact_list.rs L104-L148](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/ciphertext/compact_list.rs#L104-L148)

## Zero-Knowledge Proof Integration

### ProvenCompactCiphertextList

The proven variant adds zero-knowledge proofs to demonstrate correct encryption without revealing plaintext values. It requires specific parameter sets that support bounded noise distributions.

```mermaid
flowchart TD

subgraph Verification_Operations ["Verification Operations"]
end

subgraph ZK_Proof_Construction ["ZK Proof Construction"]
end

subgraph ProvenCompactCiphertextList ["ProvenCompactCiphertextList"]
end

INNER["inner: InnerProvenCompactCiphertextList"]
TAG["tag: Tag"]
CRS["CompactPkeCrs"]
METADATA["metadata: &[u8]"]
COMPUTELOAD["ZkComputeLoad"]
VERIFY["verify()"]
VERIFYEXPAND["verify_and_expand()"]
EXPANDNOVERIFY["expand_without_verification()"]
EXPANDER["CompactCiphertextListExpander"]

    CRS --> VERIFY
    METADATA --> VERIFY
    VERIFY --> VERIFYEXPAND
    VERIFYEXPAND --> EXPANDER
    EXPANDNOVERIFY --> EXPANDER
```

The `verify_and_expand()` method validates all proofs in parallel before expansion, while `expand_without_verification()` bypasses proof checking for performance when trust is established through other means.

Sources: [tfhe/src/high_level_api/compact_list.rs L454-L886](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/compact_list.rs#L454-L886)

 [tfhe/src/shortint/ciphertext/zk.rs L75-L217](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/ciphertext/zk.rs#L75-L217)

### CRS Generation and Proof Parameters

The Common Reference String (CRS) must be generated with compatible parameters for the encryption scheme and supports different ZK scheme versions (V1, V2).

```mermaid
flowchart TD

subgraph Proof_Generation ["Proof Generation"]
end

subgraph CRS_Parameters ["CRS Parameters"]
end

LWEDIM["LweDimension"]
MAXMSG["max_num_message"]
NOISE["noise_distribution"]
CTMOD["ciphertext_modulus"]
ZKSCHEME["zk_scheme: V1|V2"]
BUILDPROOF["build_with_proof_packed()"]
ZKLOAD["ZkComputeLoad::Proof"]
METADATA["metadata"]
CRS["CompactPkeCrs"]

    LWEDIM --> CRS
    MAXMSG --> CRS
    ZKSCHEME --> CRS
    CRS --> BUILDPROOF
    ZKLOAD --> BUILDPROOF
    METADATA --> BUILDPROOF
```

Sources: [tfhe/src/shortint/ciphertext/zk.rs L22-L73](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/ciphertext/zk.rs#L22-L73)

 [tfhe/src/integer/ciphertext/compact_list.rs L252-L304](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/ciphertext/compact_list.rs#L252-L304)

## Packing Optimization

Packing reduces storage by encoding multiple message values into the carry space of ciphertext blocks, requiring `CarryModulus >= MessageModulus`.

```mermaid
flowchart TD

subgraph Requirements ["Requirements"]
end

subgraph Unpacking_Process ["Unpacking Process"]
end

subgraph Packing_Process ["Packing Process"]
end

MSG1["message_1"]
MSG2["message_2"]
PACK["msg_2 * msg_mod + msg_1"]
PACKED["Packed Ciphertext"]
UNPACK["unpack_and_sanitize()"]
MSGEXTRACT["msg_extract(x) = x % msg_mod"]
CARRYEXTRACT["carry_extract(x) = (x / carry_mod) % msg_mod"]
CARRYGE["carry_modulus ≥ message_modulus"]
FUNCTIONS["Casting functions"]

    MSG1 --> PACK
    MSG2 --> PACK
    PACK --> PACKED
    PACKED --> UNPACK
    UNPACK --> MSGEXTRACT
    UNPACK --> CARRYEXTRACT
    CARRYGE --> PACK
```

The `IntegerUnpackingToShortintCastingModeHelper` generates lookup tables for extracting message and carry portions during expansion, with special handling for boolean values and string padding.

Sources: [tfhe/src/integer/ciphertext/compact_list.rs L230-L250](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/ciphertext/compact_list.rs#L230-L250)

 [tfhe/src/integer/ciphertext/compact_list.rs L393-L662](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/ciphertext/compact_list.rs#L393-L662)

## Expansion Modes and Key Switching

The expansion system supports different parameter sets through key switching, enabling encryption with compact public keys and computation with different server key parameters.

```mermaid
flowchart TD

subgraph Processing_Pipeline ["Processing Pipeline"]
end

subgraph Key_Switching ["Key Switching"]
end

subgraph Expansion_Modes ["Expansion Modes"]
end

NOCAST["NoCastingAndNoUnpacking"]
UNPACK["UnpackAndSanitizeIfNecessary"]
CASTUNPACK["CastAndUnpackIfNecessary"]
KSK["KeySwitchingKey"]
CPKPARAMS["Compact PK Parameters"]
SKSPARAMS["Server Key Parameters"]
EXPAND["expand()"]
SANITIZE["sanitize_blocks()"]

    CASTUNPACK --> KSK
    KSK --> CAST
    UNPACK --> SANITIZE
    EXPAND --> SANITIZE
    CAST --> SANITIZE
```

The `expansion_helper` function coordinates the expansion process, determining whether unpacking and/or key switching is required based on the list properties and available keys.

Sources: [tfhe/src/integer/ciphertext/compact_list.rs L664-L737](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/ciphertext/compact_list.rs#L664-L737)

 [tfhe/src/integer/ciphertext/compact_list.rs L77-L102](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/ciphertext/compact_list.rs#L77-L102)

## GPU Support

The system provides transparent GPU acceleration through CUDA backends that maintain API compatibility with CPU operations.

```mermaid
flowchart TD

subgraph GPU_Components ["GPU Components"]
end

subgraph Operations ["Operations"]
end

subgraph Device_Abstraction ["Device Abstraction"]
end

INNER["InnerCompactCiphertextList"]
CPU["Cpu(CompactCiphertextList)"]
CUDA["Cuda(CudaFlattenedVecCompactCiphertextList)"]
MOVEDEVICE["move_to_device()"]
EXPAND["expand()"]
CLONE["clone()"]
CUDAKSK["CudaKeySwitchingKey"]
STREAMS["CUDA streams"]
GPUMEM["GPU memory management"]

    INNER --> CPU
    INNER --> CUDA
    CUDA --> CUDAKSK
    CUDA --> STREAMS
    MOVEDEVICE --> GPUMEM
```

GPU operations use CUDA streams for async execution and handle device-to-device transfers when keys and data are on different GPUs.

Sources: [tfhe/src/high_level_api/compact_list.rs L148-L234](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/compact_list.rs#L148-L234)

 [tfhe/src/high_level_api/compact_list.rs L320-L409](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/compact_list.rs#L320-L409)

## Usage Patterns

### Basic Construction and Expansion

```mermaid
sequenceDiagram
  participant Client
  participant Builder
  participant List
  participant Expander

  Client->Builder: new(compact_public_key)
  Client->Builder: push(42u32)
  Client->Builder: push(true)
  Client->Builder: push(-1i64)
  Client->List: build()
  Client->Expander: list.expand()
```

### Zero-Knowledge Proof Workflow

```mermaid
sequenceDiagram
  participant Client
  participant CRS
  participant Builder
  participant ProvenList
  participant Server

  Client->CRS: from_config(config, max_bits)
  Client->Builder: new(compact_public_key)
  Client->Builder: push values
  Client->ProvenList: build_with_proof_packed(crs, metadata)
  Client->Server: send(proven_list, crs, metadata)
  Server->ProvenList: verify_and_expand(crs, pk, metadata)
```

Sources: [tfhe/web_wasm_parallel_tests/worker.js L363-L476](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/web_wasm_parallel_tests/worker.js#L363-L476)

 [tfhe/c_api_tests/test_high_level_zk.c L54-L106](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/c_api_tests/test_high_level_zk.c#L54-L106)