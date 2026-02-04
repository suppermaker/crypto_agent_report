# GPU Acceleration

> **Relevant source files**
> * [backends/tfhe-cuda-backend/cuda/include/integer/integer.h](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/include/integer/integer.h)
> * [backends/tfhe-cuda-backend/cuda/include/integer/integer_utilities.h](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/include/integer/integer_utilities.h)
> * [backends/tfhe-cuda-backend/cuda/src/integer/comparison.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/comparison.cuh)
> * [backends/tfhe-cuda-backend/cuda/src/integer/div_rem.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/div_rem.cuh)
> * [backends/tfhe-cuda-backend/cuda/src/integer/integer.cu](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/integer.cu)
> * [backends/tfhe-cuda-backend/cuda/src/integer/integer.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/integer.cuh)
> * [backends/tfhe-cuda-backend/cuda/src/integer/multiplication.cu](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/multiplication.cu)
> * [backends/tfhe-cuda-backend/cuda/src/integer/multiplication.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/multiplication.cuh)
> * [backends/tfhe-cuda-backend/cuda/src/integer/radix_ciphertext.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/radix_ciphertext.cuh)
> * [backends/tfhe-cuda-backend/cuda/src/integer/scalar_comparison.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/scalar_comparison.cuh)
> * [backends/tfhe-cuda-backend/cuda/src/integer/scalar_mul.cu](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/scalar_mul.cu)
> * [backends/tfhe-cuda-backend/cuda/src/integer/scalar_mul.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/scalar_mul.cuh)
> * [backends/tfhe-cuda-backend/cuda/src/integer/scalar_rotate.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/scalar_rotate.cuh)
> * [backends/tfhe-cuda-backend/cuda/src/integer/scalar_shifts.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/scalar_shifts.cuh)
> * [backends/tfhe-cuda-backend/cuda/src/integer/shift_and_rotate.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/shift_and_rotate.cuh)
> * [backends/tfhe-cuda-backend/cuda/src/linearalgebra/addition.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/linearalgebra/addition.cuh)
> * [backends/tfhe-cuda-backend/src/bindings.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/src/bindings.rs)
> * [backends/tfhe-cuda-backend/src/cuda_bind.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/src/cuda_bind.rs)
> * [tfhe/src/integer/gpu/ciphertext/info.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/ciphertext/info.rs)
> * [tfhe/src/integer/gpu/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/mod.rs)
> * [tfhe/src/integer/gpu/server_key/radix/add.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/add.rs)
> * [tfhe/src/integer/gpu/server_key/radix/ilog2.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/ilog2.rs)
> * [tfhe/src/integer/gpu/server_key/radix/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/mod.rs)
> * [tfhe/src/integer/gpu/server_key/radix/scalar_mul.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/scalar_mul.rs)

This document covers the GPU acceleration infrastructure in tfhe-rs, which provides CUDA-based implementations for homomorphic encryption operations. The GPU acceleration system enables high-performance execution of FHE operations on NVIDIA GPUs through a comprehensive CUDA backend.

For information about the high-level FHE APIs that utilize this GPU infrastructure, see [High-Level APIs](/zama-ai/tfhe-rs/2-high-level-apis). For details about the underlying cryptographic primitives, see [Core Cryptography](/zama-ai/tfhe-rs/3-core-cryptography).

## GPU Infrastructure Overview

The GPU acceleration system is built around several core components that manage GPU resources, memory, and computation execution.

### GPU Streams and Device Management

```mermaid
flowchart TD

CudaStreams["CudaStreams"]
StreamManagement["Stream Management"]
MultiGPU["Multi-GPU Support"]
Synchronization["Synchronization Control"]
CudaStream["cuda_create_stream()"]
StreamDestroy["cuda_destroy_stream()"]
StreamSync["cuda_synchronize_stream()"]
GPUIndexing["GPU Index Management"]
GPUSetup["cuda_setup_multi_gpu()"]
AsyncOps["Async Operations"]
MemoryBarriers["Memory Barriers"]

    CudaStreams --> StreamManagement
    CudaStreams --> MultiGPU
    CudaStreams --> Synchronization
    StreamManagement --> CudaStream
    StreamManagement --> StreamDestroy
    StreamManagement --> StreamSync
    MultiGPU --> GPUIndexing
    MultiGPU --> GPUSetup
    Synchronization --> AsyncOps
    Synchronization --> MemoryBarriers
```

The `CudaStreams` type manages GPU execution streams and provides the foundation for asynchronous GPU operations. It handles multiple GPU devices and ensures proper synchronization across GPU operations.

Sources: [tfhe/src/core_crypto/gpu/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/gpu/mod.rs)

 [backends/tfhe-cuda-backend/src/cuda_bind.rs L6-L106](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/src/cuda_bind.rs#L6-L106)

### GPU Memory Management

```mermaid
flowchart TD

CudaVec["CudaVec<T>"]
MemAlloc["Memory Allocation"]
MemCopy["Memory Transfer"]
SizeTracking["Size Tracking"]
MallocAsync["cuda_malloc_async()"]
MallocTracked["cuda_malloc_with_size_tracking_async()"]
ValidMalloc["cuda_check_valid_malloc()"]
CPUToGPU["cuda_memcpy_async_to_gpu()"]
GPUToCPU["cuda_memcpy_async_to_cpu()"]
GPUToGPU["cuda_memcpy_async_gpu_to_gpu()"]
TrackedAlloc["Size-tracked Allocation"]
TrackedCopy["Size-tracked Transfer"]
TrackedFree["Size-tracked Deallocation"]

    CudaVec --> MemAlloc
    CudaVec --> MemCopy
    CudaVec --> SizeTracking
    MemAlloc --> MallocAsync
    MemAlloc --> MallocTracked
    MemAlloc --> ValidMalloc
    MemCopy --> CPUToGPU
    MemCopy --> GPUToCPU
    MemCopy --> GPUToGPU
    SizeTracking --> TrackedAlloc
    SizeTracking --> TrackedCopy
    SizeTracking --> TrackedFree
```

The GPU memory management system provides efficient allocation, transfer, and tracking of GPU memory through the `CudaVec` abstraction and underlying CUDA functions.

Sources: [backends/tfhe-cuda-backend/src/cuda_bind.rs L14-L106](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/src/cuda_bind.rs#L14-L106)

 [tfhe/src/core_crypto/gpu/vec.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/gpu/vec.rs)

## GPU Server Key Architecture

The `CudaServerKey` serves as the primary interface for GPU-accelerated homomorphic operations.

### Server Key Components

```mermaid
flowchart TD

CudaServerKey["CudaServerKey"]
BootstrapKey["CudaBootstrappingKey"]
KeyswitchKey["CudaKeyswitchKey"]
Parameters["Server Parameters"]
ClassicBSK["Classic BSK"]
MultiBitBSK["Multi-bit BSK"]
ClassicPBS["Classical PBS"]
MultiBitPBS["Multi-bit PBS"]
KSOperations["Keyswitch Operations"]
MessageModulus["message_modulus"]
CarryModulus["carry_modulus"]
CiphertextModulus["ciphertext_modulus"]
PBSOrder["pbs_order"]

    CudaServerKey --> BootstrapKey
    CudaServerKey --> KeyswitchKey
    CudaServerKey --> Parameters
    BootstrapKey --> ClassicBSK
    BootstrapKey --> MultiBitBSK
    ClassicBSK --> ClassicPBS
    MultiBitBSK --> MultiBitPBS
    KeyswitchKey --> KSOperations
    Parameters --> MessageModulus
    Parameters --> CarryModulus
    Parameters --> CiphertextModulus
    Parameters --> PBSOrder
```

The server key contains the cryptographic keys and parameters needed for homomorphic operations on the GPU, supporting both classical and multi-bit programmable bootstrapping variants.

Sources: [tfhe/src/integer/gpu/server_key/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/mod.rs)

 [tfhe/src/integer/gpu/server_key/radix/mod.rs L67-L349](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/mod.rs#L67-L349)

### Key Generation

```mermaid
flowchart TD

ClientKey["ClientKey"]
GenKeysGPU["gen_keys_gpu()"]
Parameters["ShortintParameterSet"]
CudaStreams["CudaStreams"]
CudaServerKey["CudaServerKey"]
ClientKeyOut["ClientKey"]
GenKeysRadixGPU["gen_keys_radix_gpu()"]
RadixClientKey["RadixClientKey"]
CudaServerKeyOut["CudaServerKey"]

    ClientKey --> GenKeysGPU
    Parameters --> GenKeysGPU
    CudaStreams --> GenKeysGPU
    GenKeysGPU --> CudaServerKey
    GenKeysGPU --> ClientKeyOut
    GenKeysRadixGPU --> RadixClientKey
    GenKeysRadixGPU --> CudaServerKeyOut
```

Key generation functions create GPU-compatible server keys from parameter sets and client keys, with specialized variants for radix representations.

Sources: [tfhe/src/integer/gpu/mod.rs L140-L237](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/mod.rs#L140-L237)

## GPU Ciphertext Types

The GPU acceleration system provides specialized ciphertext types that reside in GPU memory.

### Radix Ciphertext Hierarchy

```mermaid
flowchart TD

CudaRadixCiphertext["CudaRadixCiphertext"]
CudaIntegerRadixCiphertext["CudaIntegerRadixCiphertext"]
CudaUnsignedRadixCiphertext["CudaUnsignedRadixCiphertext"]
CudaSignedRadixCiphertext["CudaSignedRadixCiphertext"]
DBlocks["d_blocks: CudaLweCiphertextList"]
Info["info: CudaRadixCiphertextInfo"]
LWECiphertexts["LWE Ciphertexts in GPU Memory"]
BlockInfo["blocks: Vec<CudaBlockInfo>"]
Degree["degree: Degree"]
MessageModulus["message_modulus: MessageModulus"]
CarryModulus["carry_modulus: CarryModulus"]
NoiseLevel["noise_level: NoiseLevel"]

    CudaRadixCiphertext --> CudaIntegerRadixCiphertext
    CudaIntegerRadixCiphertext --> CudaUnsignedRadixCiphertext
    CudaIntegerRadixCiphertext --> CudaSignedRadixCiphertext
    CudaRadixCiphertext --> DBlocks
    CudaRadixCiphertext --> Info
    DBlocks --> LWECiphertexts
    Info --> BlockInfo
    BlockInfo --> Degree
    BlockInfo --> MessageModulus
    BlockInfo --> CarryModulus
    BlockInfo --> NoiseLevel
```

GPU ciphertext types encapsulate encrypted data residing in GPU memory along with metadata about noise levels, degrees, and moduli.

Sources: [tfhe/src/integer/gpu/ciphertext/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/ciphertext/mod.rs)

 [tfhe/src/integer/gpu/ciphertext/info.rs L6-L91](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/ciphertext/info.rs#L6-L91)

### Ciphertext Operations Interface

```mermaid
flowchart TD

CudaFFI["CudaRadixCiphertextFFI"]
Ptr["ptr: *mut c_void"]
Degrees["degrees: *mut u64"]
NoiseLevels["noise_levels: *mut u64"]
NumBlocks["num_radix_blocks: u32"]
LWEDim["lwe_dimension: u32"]
FFIOperations["FFI Operations"]
PrepareFFI["prepare_cuda_radix_ffi()"]
UpdateNoise["update_noise_degree()"]
CudaKernels["CUDA Kernel Calls"]
NoiseTracking["Noise Level Tracking"]

    CudaFFI --> Ptr
    CudaFFI --> Degrees
    CudaFFI --> NoiseLevels
    CudaFFI --> NumBlocks
    CudaFFI --> LWEDim
    FFIOperations --> PrepareFFI
    FFIOperations --> UpdateNoise
    PrepareFFI --> CudaKernels
    UpdateNoise --> NoiseTracking
```

The FFI interface provides a bridge between Rust GPU ciphertext types and CUDA kernels, managing memory pointers and metadata.

Sources: [tfhe/src/integer/gpu/mod.rs L77-L139](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/mod.rs#L77-L139)

 [backends/tfhe-cuda-backend/src/bindings.rs L213-L240](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/src/bindings.rs#L213-L240)

## GPU Arithmetic Operations

### Integer Addition Architecture

```mermaid
flowchart TD

AddInterface["add/add_assign methods"]
CheckCarries["Carry Checking"]
UncheckedAdd["unchecked_add_assign_async()"]
CudaAdd["cuda_add_lwe_ciphertext_vector_64()"]
SmartAdd["smart_add methods"]
CarryPropagation["Carry Propagation"]
FullPropagate["full_propagate_assign_async()"]
CudaFullProp["cuda_full_propagation_64_inplace()"]
PBSOperations["PBS Operations"]
KeyswitchOps["Keyswitch Operations"]

    AddInterface --> CheckCarries
    CheckCarries --> UncheckedAdd
    UncheckedAdd --> CudaAdd
    SmartAdd --> CarryPropagation
    CarryPropagation --> FullPropagate
    FullPropagate --> CudaFullProp
    CudaFullProp --> PBSOperations
    CudaFullProp --> KeyswitchOps
```

Addition operations use different strategies based on whether carry propagation is needed, with smart operations automatically managing carries through PBS.

Sources: [tfhe/src/integer/gpu/server_key/radix/add.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/add.rs)

 [tfhe/src/integer/gpu/mod.rs L749-L816](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/mod.rs#L749-L816)

### Multiplication Implementation

```mermaid
flowchart TD

MultiplicationInput["Multiplication Operands"]
SchoolbookMul["Schoolbook Multiplication"]
PartialProducts["Partial Product Generation"]
ProductAccumulation["Product Accumulation"]
ChunkProcessing["Chunk Processing"]
ColumnReduction["Column Reduction"]
PBSApplication["PBS Application"]
CarryPropagation["Carry Propagation"]
FinalResult["Final Result"]
MemoryBuffer["int_mult_memory"]
TempStorage["Temporary Storage"]
LSBBlocks["LSB Blocks"]
MSBBlocks["MSB Blocks"]

    MultiplicationInput --> SchoolbookMul
    SchoolbookMul --> PartialProducts
    PartialProducts --> ProductAccumulation
    ProductAccumulation --> ChunkProcessing
    ChunkProcessing --> ColumnReduction
    ColumnReduction --> PBSApplication
    PBSApplication --> CarryPropagation
    CarryPropagation --> FinalResult
    MemoryBuffer --> TempStorage
    TempStorage --> LSBBlocks
    TempStorage --> MSBBlocks
```

Multiplication uses a schoolbook algorithm with chunk-based accumulation to manage the complexity of partial product reduction through programmable bootstrapping.

Sources: [backends/tfhe-cuda-backend/cuda/src/integer/multiplication.cuh L28-L380](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/multiplication.cuh#L28-L380)

 [backends/tfhe-cuda-backend/cuda/src/integer/multiplication.cu](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/multiplication.cu)

## Programmable Bootstrapping on GPU

### PBS Type System

```mermaid
flowchart TD

PBSType["PBS_TYPE"]
Classical["PBS_TYPE_CLASSICAL = 1"]
MultiBit["PBS_TYPE_MULTI_BIT = 0"]
ClassicalImplementation["Classical PBS Implementation"]
MultiBitImplementation["Multi-bit PBS Implementation"]
SingleBitBSK["Single-bit BSK"]
GroupedBSK["Grouped BSK"]
GroupingFactor["LweBskGroupingFactor"]
UnivariateOperations["Univariate LUT Operations"]
ApplyUnivariateLUT["cuda_apply_univariate_lut_kb_64()"]
BivariateOperations["Bivariate LUT Operations"]
ApplyBivariateLUT["cuda_apply_bivariate_lut_kb_64()"]
ManyLUTOperations["Many LUT Operations"]
ApplyManyLUT["cuda_apply_many_univariate_lut_kb_64()"]

    PBSType --> Classical
    PBSType --> MultiBit
    Classical --> ClassicalImplementation
    MultiBit --> MultiBitImplementation
    ClassicalImplementation --> SingleBitBSK
    MultiBitImplementation --> GroupedBSK
    MultiBitImplementation --> GroupingFactor
    UnivariateOperations --> ApplyUnivariateLUT
    BivariateOperations --> ApplyBivariateLUT
    ManyLUTOperations --> ApplyManyLUT
```

The PBS system supports different bootstrapping types optimized for different parameter sets and performance requirements.

Sources: [backends/tfhe-cuda-backend/src/bindings.rs L77-L79](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/src/bindings.rs#L77-L79)

 [backends/tfhe-cuda-backend/cuda/include/integer/integer_utilities.h L85-L129](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/include/integer/integer_utilities.h#L85-L129)

### LUT Buffer Management

```mermaid
flowchart TD

IntRadixLUT["int_radix_lut<T>"]
LUTParams["int_radix_params"]
NumBlocks["num_blocks"]
LUTVectors["lut_vec"]
BufferVectors["buffer"]
PBSType["pbs_type"]
GLWEDim["glwe_dimension"]
PolySize["polynomial_size"]
LWEDims["lwe_dimensions"]
MultiGPUBuffers["Multi-GPU PBS Buffers"]
AccumulatorStorage["Accumulator Storage"]
MemoryReuse["Memory Reuse"]
BaseMemory["base_lut_object"]
OptimizedAllocation["Optimized Allocation"]

    IntRadixLUT --> LUTParams
    IntRadixLUT --> NumBlocks
    IntRadixLUT --> LUTVectors
    IntRadixLUT --> BufferVectors
    LUTParams --> PBSType
    LUTParams --> GLWEDim
    LUTParams --> PolySize
    LUTParams --> LWEDims
    BufferVectors --> MultiGPUBuffers
    LUTVectors --> AccumulatorStorage
    MemoryReuse --> BaseMemory
    MemoryReuse --> OptimizedAllocation
```

LUT buffers manage the memory and parameters needed for lookup table operations in programmable bootstrapping across multiple GPUs.

Sources: [backends/tfhe-cuda-backend/cuda/include/integer/integer_utilities.h L132-L517](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/include/integer/integer_utilities.h#L132-L517)

## GPU Memory Layout and Compression

### Compression Architecture

```mermaid
flowchart TD

CompressionInput["Radix Ciphertext"]
FPKeyswitch["Fast Packing Keyswitch"]
GLWECompression["GLWE Compression"]
CompactStorage["Compact Storage"]
StorageParams["storage_log_modulus"]
LWEPerGLWE["lwe_per_glwe"]
DecompressionInput["Compressed GLWE"]
ExtractLWE["LWE Extraction"]
PBSDecompression["PBS Decompression"]
OriginalFormat["Original Radix Format"]
ScratchMemory["Scratch Memory"]
CompressionScratch["scratch_cuda_integer_compress_radix_ciphertext_64()"]
DecompressionScratch["scratch_cuda_integer_decompress_radix_ciphertext_64()"]

    CompressionInput --> FPKeyswitch
    FPKeyswitch --> GLWECompression
    GLWECompression --> CompactStorage
    CompactStorage --> StorageParams
    CompactStorage --> LWEPerGLWE
    DecompressionInput --> ExtractLWE
    ExtractLWE --> PBSDecompression
    PBSDecompression --> OriginalFormat
    ScratchMemory --> CompressionScratch
    ScratchMemory --> DecompressionScratch
```

The compression system uses fast packing to compress multiple LWE ciphertexts into GLWE ciphertexts for efficient storage and transmission.

Sources: [tfhe/src/integer/gpu/mod.rs L481-L602](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/mod.rs#L481-L602)

 [backends/tfhe-cuda-backend/src/bindings.rs L109-L191](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/src/bindings.rs#L109-L191)

### Multi-GPU Memory Distribution

```mermaid
flowchart TD

MultiGPUSetup["Multi-GPU Setup"]
ActiveGPUCount["get_active_gpu_count()"]
GPUDistribution["Data Distribution"]
ScatterLWE["multi_gpu_scatter_lwe_async()"]
GatherLWE["multi_gpu_gather_lwe_async()"]
LWEProcessing["LWE Processing"]
PerGPUWork["Per-GPU Processing"]
LocalComputation["Local GPU Computation"]
ResultGathering["Result Gathering"]
StreamManagement["Stream Management"]
PerGPUStreams["streams[gpu_index]"]
Synchronization["GPU Synchronization"]

    MultiGPUSetup --> ActiveGPUCount
    MultiGPUSetup --> GPUDistribution
    GPUDistribution --> ScatterLWE
    GPUDistribution --> GatherLWE
    LWEProcessing --> PerGPUWork
    PerGPUWork --> LocalComputation
    LocalComputation --> ResultGathering
    StreamManagement --> PerGPUStreams
    StreamManagement --> Synchronization
```

Multi-GPU support distributes work across available GPUs with automatic load balancing and result aggregation.

Sources: [backends/tfhe-cuda-backend/cuda/include/integer/integer.cuh L538-L700](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/include/integer/integer.cuh#L538-L700)

## CUDA Kernel Integration

### Low-Level CUDA Operations

```mermaid
flowchart TD

RustInterface["Rust GPU Interface"]
FFIBindings["FFI Bindings"]
CUDAKernels["CUDA Kernels"]
IntegerOps["Integer Operations"]
LinearAlgebra["Linear Algebra"]
PBS["Programmable Bootstrapping"]
RadixArithmetic["Radix Arithmetic Kernels"]
ComparisonOps["Comparison Kernels"]
BitwiseOps["Bitwise Operation Kernels"]
VectorAdd["cuda_add_lwe_ciphertext_vector_64()"]
ScalarOps["Scalar Operation Kernels"]
ClassicalPBS["Classical PBS Kernels"]
MultiBitPBS["Multi-bit PBS Kernels"]
KeyswitchKernels["Keyswitch Kernels"]

    RustInterface --> FFIBindings
    FFIBindings --> CUDAKernels
    CUDAKernels --> IntegerOps
    CUDAKernels --> LinearAlgebra
    CUDAKernels --> PBS
    IntegerOps --> RadixArithmetic
    IntegerOps --> ComparisonOps
    IntegerOps --> BitwiseOps
    LinearAlgebra --> VectorAdd
    LinearAlgebra --> ScalarOps
    PBS --> ClassicalPBS
    PBS --> MultiBitPBS
    PBS --> KeyswitchKernels
```

The CUDA backend provides optimized kernels for all fundamental homomorphic operations, accessible through FFI bindings from Rust.

Sources: [backends/tfhe-cuda-backend/cuda/src/integer/integer.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/integer.cuh)

 [backends/tfhe-cuda-backend/src/bindings.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/src/bindings.rs)

### Kernel Memory Management

```mermaid
flowchart TD

KernelExecution["Kernel Execution"]
ScratchAllocation["Scratch Memory Allocation"]
WorkingMemory["Working Memory"]
KernelComputation["Kernel Computation"]
MemoryCleanup["Memory Cleanup"]
ScratchFunctions["Scratch Functions"]
ScratchPBS["scratch_cuda_*_pbs()"]
ScratchArithmetic["scratch_cuda_*_arithmetic()"]
ScratchComparison["scratch_cuda_*_comparison()"]
CleanupFunctions["Cleanup Functions"]
CleanupPBS["cleanup_cuda_*_pbs()"]
CleanupArithmetic["cleanup_cuda_*_arithmetic()"]
CleanupComparison["cleanup_cuda_*_comparison()"]

    KernelExecution --> ScratchAllocation
    ScratchAllocation --> WorkingMemory
    WorkingMemory --> KernelComputation
    KernelComputation --> MemoryCleanup
    ScratchFunctions --> ScratchPBS
    ScratchFunctions --> ScratchArithmetic
    ScratchFunctions --> ScratchComparison
    CleanupFunctions --> CleanupPBS
    CleanupFunctions --> CleanupArithmetic
    CleanupFunctions --> CleanupComparison
```

Each kernel operation follows a pattern of scratch memory allocation, computation, and cleanup to manage GPU resources efficiently.

Sources: [backends/tfhe-cuda-backend/src/bindings.rs L242-L400](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/src/bindings.rs#L242-L400)

 [backends/tfhe-cuda-backend/cuda/include/integer/integer.h L51-L700](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/include/integer/integer.h#L51-L700)