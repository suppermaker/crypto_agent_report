# GPU Memory and Compression

> **Relevant source files**
> * [backends/tfhe-cuda-backend/cuda/src/crypto/gadget.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/crypto/gadget.cuh)
> * [backends/tfhe-cuda-backend/cuda/src/crypto/ggsw.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/crypto/ggsw.cuh)
> * [backends/tfhe-cuda-backend/cuda/src/crypto/keyswitch.cu](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/crypto/keyswitch.cu)
> * [backends/tfhe-cuda-backend/cuda/src/crypto/keyswitch.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/crypto/keyswitch.cuh)
> * [backends/tfhe-cuda-backend/cuda/src/integer/compression/compression.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/compression/compression.cuh)
> * [tfhe/src/core_crypto/gpu/entities/glwe_ciphertext_list.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/gpu/entities/glwe_ciphertext_list.rs)
> * [tfhe/src/high_level_api/compressed_ciphertext_list.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/high_level_api/compressed_ciphertext_list.rs)
> * [tfhe/src/integer/ciphertext/compressed_ciphertext_list.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/ciphertext/compressed_ciphertext_list.rs)
> * [tfhe/src/integer/gpu/ciphertext/compressed_ciphertext_list.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/ciphertext/compressed_ciphertext_list.rs)
> * [tfhe/src/integer/gpu/list_compression/server_keys.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/list_compression/server_keys.rs)
> * [tfhe/src/shortint/ciphertext/compressed_ciphertext_list.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/ciphertext/compressed_ciphertext_list.rs)
> * [tfhe/src/shortint/list_compression/compression.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/list_compression/compression.rs)

This page documents the GPU-accelerated ciphertext compression system in tfhe-rs, covering `CudaCompressedCiphertextList`, compression/decompression keys, and memory optimization strategies for efficient storage and transfer of encrypted data on GPU devices.

For GPU integer operations, see [CUDA Integer Operations](/zama-ai/tfhe-rs/4.1-cuda-integer-operations). For GPU programmable bootstrapping, see [CUDA Programmable Bootstrapping](/zama-ai/tfhe-rs/4.2-cuda-programmable-bootstrapping).

## Overview

The GPU compression system enables efficient storage and batch processing of homomorphic ciphertexts by packing multiple LWE ciphertexts into compressed GLWE ciphertexts. This reduces memory usage and improves data transfer efficiency between CPU and GPU.

```mermaid
flowchart TD

subgraph Source_Data ["Source Data"]
end

subgraph GPU_Kernels ["GPU Kernels"]
end

subgraph Internal_Representation ["Internal Representation"]
end

subgraph Compression_Keys ["Compression Keys"]
end

subgraph HighLevel_Interface ["High-Level Interface"]
end

CCL["CudaCompressedCiphertextList"]
CCLB["CudaCompressedCiphertextListBuilder"]
CK["CudaCompressionKey"]
DK["CudaDecompressionKey"]
PGLWE["CudaPackedGlweCiphertextList"]
META["CudaPackedGlweCiphertextListMeta"]
PACK["pack() kernel"]
EXTRACT["extract() kernel"]
PKS["packing_keyswitch_lwe_ciphertext_into_glwe_ciphertext()"]
CRC["CudaRadixCiphertext[]"]
CBB["CudaBooleanBlock"]

    CCLB --> CK
    CK --> PACK
    CK --> PKS
    PACK --> PGLWE
    PKS --> PGLWE
    PGLWE --> META
    PGLWE --> CCL
    DK --> EXTRACT
    DK --> PKS
    CCL --> DK
    CRC --> CCLB
    CBB --> CCLB
```

Sources: [tfhe/src/integer/gpu/ciphertext/compressed_ciphertext_list.rs L1-L100](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/ciphertext/compressed_ciphertext_list.rs#L1-L100)

 [tfhe/src/integer/gpu/list_compression/server_keys.rs L25-L41](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/list_compression/server_keys.rs#L25-L41)

## Core Data Structures

### CudaCompressedCiphertextList

The main container for compressed ciphertexts on GPU, providing storage and access methods for heterogeneous encrypted data types.

```mermaid
flowchart TD

subgraph DataKind_Types ["DataKind Types"]
end

subgraph CudaPackedGlweCiphertextList ["CudaPackedGlweCiphertextList"]
end

subgraph CudaCompressedCiphertextList ["CudaCompressedCiphertextList"]
end

PL["packed_list: CudaPackedGlweCiphertextList"]
INFO["info: Vec<DataKind>"]
DATA["data: CudaVec<u64>"]
META["meta: Option<CudaPackedGlweCiphertextListMeta>"]
UNSIGNED["DataKind::Unsigned(blocks)"]
BOOLEAN["DataKind::Boolean"]

    PL --> DATA
    PL --> META
    INFO --> UNSIGNED
    INFO --> SIGNED
    INFO --> BOOLEAN
```

Sources: [tfhe/src/integer/gpu/ciphertext/compressed_ciphertext_list.rs L73-L76](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/ciphertext/compressed_ciphertext_list.rs#L73-L76)

 [tfhe/src/integer/gpu/list_compression/server_keys.rs L58-L62](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/list_compression/server_keys.rs#L58-L62)

### Compression and Decompression Keys

| Key Type | Purpose | Key Components |
| --- | --- | --- |
| `CudaCompressionKey` | Packs LWE ciphertexts into GLWE | `packing_key_switching_key`, `lwe_per_glwe`, `storage_log_modulus` |
| `CudaDecompressionKey` | Extracts LWE ciphertexts from GLWE | `blind_rotate_key`, `glwe_dimension`, `polynomial_size` |

Sources: [tfhe/src/integer/gpu/list_compression/server_keys.rs L25-L40](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/list_compression/server_keys.rs#L25-L40)

## Compression Workflow

The compression process transforms individual ciphertexts into a packed, memory-efficient representation through multiple stages.

### Compression Process Diagram

```mermaid
flowchart TD

subgraph Bit_Packing_Stage ["Bit Packing Stage"]
end

subgraph Modulus_Switch_Stage ["Modulus Switch Stage"]
end

subgraph Keyswitch_Stage ["Keyswitch Stage"]
end

subgraph Flattening_Stage ["Flattening Stage"]
end

subgraph Input_Ciphertexts ["Input Ciphertexts"]
end

RC1["CudaRadixCiphertext"]
RC2["CudaRadixCiphertext"]
RC3["CudaRadixCiphertext"]
RCN["..."]
FLAT["flatten_async()"]
LWE_LIST["CudaLweCiphertextList"]
PKS["Packing Keyswitch"]
GLWE_RAW["Raw GLWE Array"]
MS["host_modulus_switch_inplace()"]
GLWE_MS["Modulus Switched GLWE"]
PACK_KERNEL["pack() kernel"]
COMPRESSED["CudaPackedGlweCiphertextList"]

    RC1 --> FLAT
    RC2 --> FLAT
    RC3 --> FLAT
    RCN --> FLAT
```

Sources: [tfhe/src/integer/gpu/list_compression/server_keys.rs L158-L239](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/list_compression/server_keys.rs#L158-L239)

 [backends/tfhe-cuda-backend/cuda/src/integer/compression/compression.cuh L82-L140](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/compression/compression.cuh#L82-L140)

### Compression Implementation

The compression process in `CudaCompressionKey::compress_ciphertexts_into_list()` follows these steps:

1. **Flattening**: Concatenate all input LWE ciphertexts into a single GPU buffer
2. **Packing Keyswitch**: Transform LWE ciphertexts to GLWE using `compress_integer_radix_async()`
3. **Modulus Switch**: Reduce precision for better compression ratio
4. **Bit Packing**: Pack multiple elements per u64 using custom bit layout

The key GPU kernel performs the final bit packing:

```
__global__ void pack(Torus *array_out, Torus *array_in, uint32_t log_modulus,
                     uint32_t num_coeffs, uint32_t in_len, uint32_t out_len)
```

Sources: [tfhe/src/integer/gpu/list_compression/server_keys.rs L200-L221](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/list_compression/server_keys.rs#L200-L221)

 [backends/tfhe-cuda-backend/cuda/src/integer/compression/compression.cuh L15-L44](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/compression/compression.cuh#L15-L44)

## Decompression Workflow

Decompression extracts individual ciphertexts from the compressed representation by reversing the compression steps.

### Decompression Process Diagram

```mermaid
flowchart TD

subgraph Final_Output ["Final Output"]
end

subgraph PBS_Stage ["PBS Stage"]
end

subgraph Sample_Extraction_Stage ["Sample Extraction Stage"]
end

subgraph Extraction_Stage ["Extraction Stage"]
end

subgraph Compressed_Input ["Compressed Input"]
end

PACKED["CudaPackedGlweCiphertextList"]
INDICES["Block Indices"]
EXTRACT_KERNEL["extract() kernel"]
GLWE_EXTRACTED["Extracted GLWE"]
SAMPLE_EXTRACT["cuda_glwe_sample_extract_64()"]
PBS["Programmable Bootstrapping"]
RESCALE_LUT["Decompression Rescale LUT"]
OUTPUT_LWE["Output LWE"]
RADIX_CT["CudaRadixCiphertext"]
```

Sources: [tfhe/src/integer/gpu/list_compression/server_keys.rs L268-L377](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/list_compression/server_keys.rs#L268-L377)

 [backends/tfhe-cuda-backend/cuda/src/integer/compression/compression.cuh L234-L360](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/compression/compression.cuh#L234-L360)

### Decompression Implementation

The `CudaDecompressionKey::unpack()` method implements the decompression pipeline:

1. **Index Calculation**: Determine which GLWE contains the target ciphertext blocks
2. **Bit Unpacking**: Extract compressed GLWE using `extract()` kernel
3. **Sample Extraction**: Extract LWE samples from GLWE at specific monomial degrees
4. **PBS Application**: Apply rescaling lookup table to restore original encoding

The extraction kernel reverses the bit packing:

```
__global__ void extract(Torus *glwe_array_out, Torus const *array_in,
                        uint32_t log_modulus, uint32_t initial_out_len)
```

Sources: [tfhe/src/integer/gpu/list_compression/server_keys.rs L298-L347](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/list_compression/server_keys.rs#L298-L347)

 [backends/tfhe-cuda-backend/cuda/src/integer/compression/compression.cuh L142-L173](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/compression/compression.cuh#L142-L173)

## Memory Optimization Strategies

### Bit Packing Optimization

The system employs efficient bit packing to minimize memory usage by storing multiple values per u64:

| Parameter | Description | Impact |
| --- | --- | --- |
| `storage_log_modulus` | Bits per packed element | Compression ratio |
| `lwe_per_glwe` | LWE ciphertexts per GLWE | Batch size efficiency |
| `polynomial_size` | GLWE polynomial degree | Memory layout efficiency |

The compression ratio is calculated as:

```
compressed_len = (initial_len * storage_log_modulus).div_ceil(64)
```

Sources: [tfhe/src/integer/gpu/list_compression/server_keys.rs L175-L183](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/list_compression/server_keys.rs#L175-L183)

 [backends/tfhe-cuda-backend/cuda/src/integer/compression/compression.cuh L65-L69](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/compression/compression.cuh#L65-L69)

### GPU Memory Layout

```mermaid
flowchart TD

subgraph Memory_Layout_Structure ["Memory Layout Structure"]
end

subgraph Metadata ["Metadata"]
end

subgraph Compressed_Representation ["Compressed Representation"]
end

subgraph Uncompressed_GLWE ["Uncompressed GLWE"]
end

META_INFO["CudaPackedGlweCiphertextListMeta- bodies_count- initial_len- storage_log_modulus"]
MASK["GLWE Mask(glwe_dimension × polynomial_size)"]
PACKED_BITS["Bit-Packed Array(compressed_len × u64)"]
BODIES["LWE Bodies(num_lwes)"]
```

Sources: [tfhe/src/integer/gpu/list_compression/server_keys.rs L43-L56](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/list_compression/server_keys.rs#L43-L56)

 [tfhe/src/integer/gpu/list_compression/server_keys.rs L175-L182](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/list_compression/server_keys.rs#L175-L182)

### Memory Size Estimation

The system provides memory size estimation for GPU operations:

* **Compression Size**: `CudaCompressionKey::get_compression_size_on_gpu()`
* **Decompression Size**: `CudaDecompressionKey::get_unpack_size_on_gpu()`

These functions calculate memory requirements before allocation to prevent out-of-memory errors during large batch operations.

Sources: [tfhe/src/integer/gpu/list_compression/server_keys.rs L240-L265](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/list_compression/server_keys.rs#L240-L265)

 [tfhe/src/integer/gpu/list_compression/server_keys.rs L379-L436](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/list_compression/server_keys.rs#L379-L436)

## GPU Kernel Implementation

### Packing Keyswitch Kernel

The core packing operation uses specialized CUDA kernels for efficient LWE-to-GLWE transformation:

```mermaid
flowchart TD

subgraph Packing_Keyswitch_Process ["Packing Keyswitch Process"]
end

INPUT["LWE Input Array"]
KERNEL["packing_keyswitch_lwe_ciphertext_into_glwe_ciphertext()"]
KSK["Packing Keyswitch Key"]
OUTPUT["GLWE Output"]

    INPUT --> KERNEL
    KSK --> KERNEL
    KERNEL --> OUTPUT
```

The kernel performs gadget decomposition and keyswitch operations in parallel across GPU threads, with each thread handling specific polynomial coefficients.

Sources: [backends/tfhe-cuda-backend/cuda/src/crypto/keyswitch.cuh L186-L231](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/crypto/keyswitch.cuh#L186-L231)

 [backends/tfhe-cuda-backend/cuda/src/crypto/keyswitch.cuh L67-L81](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/crypto/keyswitch.cuh#L67-L81)

### Thread Organization

| Kernel | Thread Organization | Memory Pattern |
| --- | --- | --- |
| `pack()` | 1D grid, each thread handles one output element | Coalesced reads from input array |
| `extract()` | 1D grid, each thread handles one extracted element | Bit-wise extraction from packed data |
| `packing_keyswitch` | 2D grid, threads split across polynomial coefficients | Shared memory for intermediate results |

Sources: [backends/tfhe-cuda-backend/cuda/src/crypto/keyswitch.cuh L38-L98](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/crypto/keyswitch.cuh#L38-L98)

 [backends/tfhe-cuda-backend/cuda/src/integer/compression/compression.cuh L15-L79](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/compression/compression.cuh#L15-L79)