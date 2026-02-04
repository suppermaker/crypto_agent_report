# CUDA Integer Operations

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

This document covers the GPU acceleration system for homomorphic integer operations in tfhe-rs. The CUDA Integer Operations module provides high-performance GPU implementations of arithmetic, bitwise, comparison, and other operations on encrypted integers represented in radix form.

For information about the underlying core cryptographic primitives, see [Core Primitives and FFT](/zama-ai/tfhe-rs/3.3-core-primitives-and-fft). For details about CPU-based integer operations, see [Integer Operations](/zama-ai/tfhe-rs/3.5-integer-operations). For CUDA programmable bootstrapping operations, see [CUDA Programmable Bootstrapping](/zama-ai/tfhe-rs/4.2-cuda-programmable-bootstrapping).

## System Architecture

The CUDA Integer Operations system bridges Rust-based high-level APIs with CUDA C++ implementations through a carefully designed FFI layer. The architecture supports both single and multi-GPU execution with automatic memory management and stream synchronization.

```mermaid
flowchart TD

subgraph GPU_Hardware ["GPU Hardware"]
end

subgraph CUDA_C_Backend ["CUDA C++ Backend"]
end

subgraph FFI_Boundary ["FFI Boundary"]
end

subgraph Rust_Frontend ["Rust Frontend"]
end

CudaServerKey["CudaServerKey"]
CudaRadixCiphertext["CudaRadixCiphertext"]
CudaStreams["CudaStreams"]
HL_OPS["High-Level Operations(add, mul, cmp, etc.)"]
BINDINGS["Rust Bindings"]
CUDA_BIND["CUDA Bind Functions"]
FFI_STRUCTS["CudaRadixCiphertextFFICudaModulusSwitchNoiseReductionKeyFFI"]
INT_OPS["Integer Operations"]
KERNELS["CUDA Kernels"]
MEM_MGT["Memory Management"]
MULTI_GPU["Multi-GPU Support"]
GPU1["GPU 0"]
GPU2["GPU 1"]
GPU3["GPU N"]
```

**Sources:** [tfhe/src/integer/gpu/mod.rs L1-L34](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/mod.rs#L1-L34)

 [backends/tfhe-cuda-backend/src/bindings.rs L1-L107](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/src/bindings.rs#L1-L107)

 [backends/tfhe-cuda-backend/src/cuda_bind.rs L1-L107](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/src/cuda_bind.rs#L1-L107)

## Key Components and Data Flow

The system centers around the `CudaServerKey` which orchestrates GPU operations on `CudaRadixCiphertext` objects. Each operation follows a consistent pattern of memory allocation, kernel execution, and result collection.

```mermaid
flowchart TD

subgraph GPU_Execution ["GPU Execution"]
end

subgraph Operation_Types ["Operation Types"]
end

subgraph Core_Types ["Core Types"]
end

CUDA_SERVER_KEY["CudaServerKey• bootstrapping_key• key_switching_key• message_modulus• carry_modulus"]
CUDA_RADIX_CT["CudaRadixCiphertext• d_blocks: CudaLweCiphertextList• info: CudaRadixCiphertextInfo"]
CUDA_BLOCK_INFO["CudaBlockInfo• degree: Degree• noise_level: NoiseLevel• message_modulus• carry_modulus"]
ARITHMETIC["Arithmetic Operations• add_assign_async• mul_assign_async• scalar_add_assign_async• scalar_mul_assign_async"]
BITWISE["Bitwise Operations• bitand_assign_async• bitor_assign_async• bitxor_assign_async• scalar_bitop_assign_async"]
COMPARISON["Comparison Operations• eq_async• ne_async• gt_async• scalar_gt_async"]
SHIFTS["Shift/Rotate Operations• left_shift_assign_async• right_shift_assign_async• rotate_left_assign_async• rotate_right_assign_async"]
PBS_EXEC["Programmable Bootstrapping• execute_pbs_async• Classical/MultiBit variants"]
KS_EXEC["Key Switching• execute_keyswitch_async"]
LUT_APPLY["LUT Application• apply_univariate_lut_kb_async• apply_bivariate_lut_kb_async"]
```

**Sources:** [tfhe/src/integer/gpu/server_key/radix/mod.rs L67-L294](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/mod.rs#L67-L294)

 [tfhe/src/integer/gpu/ciphertext/info.rs L1-L92](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/ciphertext/info.rs#L1-L92)

 [backends/tfhe-cuda-backend/cuda/include/integer/integer_utilities.h L85-L129](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/include/integer/integer_utilities.h#L85-L129)

## GPU Memory Management and Device Abstraction

The system implements sophisticated memory management to handle ciphertext data across multiple GPUs efficiently. The `CudaVec` and `CudaLweCiphertextList` types provide automatic memory tracking and GPU-aware operations.

```mermaid
flowchart TD

subgraph CUDA_Operations ["CUDA Operations"]
end

subgraph FFI_Interface ["FFI Interface"]
end

subgraph Memory_Abstraction ["Memory Abstraction"]
end

CUDA_VEC["CudaVec<T>• d_vec: device pointer• gpu_index: GpuIndex• len: usize"]
CUDA_LWE_LIST["CudaLweCiphertextList• d_vec: CudaVec<u64>• lwe_ciphertext_count• ciphertext_modulus"]
CUDA_STREAMS["CudaStreams• ptr: Vec<cudaStream_t>• gpu_indexes: Vec<GpuIndex>"]
CUDA_RADIX_FFI["CudaRadixCiphertextFFI• ptr: *mut c_void• degrees: *mut u64• noise_levels: *mut u64• num_radix_blocks: u32• lwe_dimension: u32"]
PREPARE_FFI["prepare_cuda_radix_ffi()• Extract raw pointers• Prepare degree/noise arrays"]
UPDATE_NOISE["update_noise_degree()• Update block metadata• Sync from GPU arrays"]
MALLOC_ASYNC["cuda_malloc_asynccuda_malloc_with_size_tracking_async"]
MEMCPY_ASYNC["cuda_memcpy_async_to_gpucuda_memcpy_async_to_cpucuda_memcpy_async_gpu_to_gpu"]
SYNCHRONIZE["cuda_synchronize_streamcuda_synchronize_device"]
```

**Sources:** [tfhe/src/integer/gpu/mod.rs L77-L139](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/mod.rs#L77-L139)

 [backends/tfhe-cuda-backend/src/bindings.rs L213-L240](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/src/bindings.rs#L213-L240)

 [backends/tfhe-cuda-backend/src/cuda_bind.rs L14-L106](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/src/cuda_bind.rs#L14-L106)

## Operation Implementation Patterns

All GPU integer operations follow a consistent three-phase pattern: scratch memory allocation, kernel execution, and cleanup. This pattern ensures proper resource management and enables size estimation for memory planning.

| Phase | Function Pattern | Purpose |
| --- | --- | --- |
| **Scratch** | `scratch_cuda_*_64()` | Allocate temporary GPU memory and return size |
| **Execute** | `cuda_*_64()` | Perform the actual computation on GPU |
| **Cleanup** | `cleanup_cuda_*()` | Free temporary memory and resources |

### Example: Scalar Addition Implementation

The scalar addition operation demonstrates the typical flow from Rust frontend to CUDA kernel execution:

```mermaid
sequenceDiagram
  participant Rust
  participant FFI
  participant CUDA
  participant GPU

  Rust->FFI: scalar_add_assign_async(ct, scalar)
  FFI->CUDA: prepare_cuda_radix_ffi()
  CUDA->GPU: cuda_scalar_addition_integer_radix_ciphertext_64_inplace()
  GPU->CUDA: Execute addition kernels
  CUDA->FFI: update_noise_degree()
  FFI->Rust: Return modified ciphertext
```

**Sources:** [tfhe/src/integer/gpu/mod.rs L244-L291](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/mod.rs#L244-L291)

 [backends/tfhe-cuda-backend/cuda/include/integer/integer.h L158-L163](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/include/integer/integer.h#L158-L163)

 [backends/tfhe-cuda-backend/cuda/src/integer/scalar_addition.cuh L1-L50](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/scalar_addition.cuh#L1-L50)

## Multi-GPU Execution and Load Balancing

The system supports automatic distribution of workload across multiple GPUs using the `multi_gpu_*` family of functions. Work is distributed at the ciphertext block level for optimal parallelization.

### GPU Distribution Strategy

```mermaid
flowchart TD

subgraph Result_Collection ["Result Collection"]
end

subgraph Parallel_Execution ["Parallel Execution"]
end

subgraph Input_Distribution ["Input Distribution"]
end

INPUT_CT["Input Ciphertext(N blocks)"]
SCATTER["multi_gpu_scatter_lwe_async()"]
GPU0_IN["GPU 0(blocks 0..k)"]
GPU1_IN["GPU 1(blocks k..2k)"]
GPUN_IN["GPU N(blocks Nk..N)"]
EXEC0["execute_pbs_async()GPU 0"]
EXEC1["execute_pbs_async()GPU 1"]
EXECN["execute_pbs_async()GPU N"]
GATHER["multi_gpu_gather_lwe_async()"]
OUTPUT_CT["Output Ciphertext(N blocks)"]

    EXEC0 --> GATHER
    EXEC1 --> GATHER
    EXECN --> GATHER
```

**Sources:** [backends/tfhe-cuda-backend/cuda/src/integer/integer.cuh L538-L595](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/integer.cuh#L538-L595)

 [backends/tfhe-cuda-backend/cuda/include/integer/integer_utilities.h L197-L287](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/include/integer/integer_utilities.h#L197-L287)

## Key CUDA Kernels and Algorithms

The CUDA backend implements specialized kernels for different types of operations, each optimized for the specific computational patterns of homomorphic encryption.

### Core Operation Types

| Operation Category | Key Functions | CUDA Implementation |
| --- | --- | --- |
| **Arithmetic** | `add_assign_async`, `mul_assign_async` | `cuda_add_lwe_ciphertext_vector_64`, `cuda_integer_mult_radix_ciphertext_kb_64` |
| **Bitwise** | `bitand_assign_async`, `bitor_assign_async` | `unchecked_bitop_integer_radix_kb_assign_async` |
| **Comparison** | `eq_async`, `gt_async` | `cuda_comparison_integer_radix_ciphertext_kb_64` |
| **Shifts/Rotates** | `left_shift_assign_async` | `cuda_integer_radix_logical_scalar_shift_kb_64_inplace` |
| **Scalar Operations** | `scalar_add_assign_async` | `cuda_scalar_addition_integer_radix_ciphertext_64_inplace` |

### Lookup Table (LUT) Application

The system uses programmable bootstrapping with lookup tables to implement arbitrary functions homomorphically:

```mermaid
flowchart TD

subgraph LUT_Application ["LUT Application"]
end

subgraph LUT_Generation ["LUT Generation"]
end

subgraph LUT_Types ["LUT Types"]
end

UNI_LUT["Univariate LUTf(x) → y"]
BI_LUT["Bivariate LUTf(x,y) → z"]
MANY_LUT["Many LUTMultiple f_i(x) → y_i"]
GEN_ACC["generate_device_accumulator()"]
FILL_ACC["fill_accumulator_no_encoding()"]
LUT_BUFFER["LUT Buffer Management"]
APPLY_UNI["apply_univariate_lut_kb_async()"]
APPLY_BI["apply_bivariate_lut_kb_async()"]
APPLY_MANY["apply_many_univariate_lut_kb_async()"]
```

**Sources:** [backends/tfhe-cuda-backend/cuda/src/integer/integer.cuh L497-L602](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/integer/integer.cuh#L497-L602)

 [backends/tfhe-cuda-backend/cuda/include/integer/integer_utilities.h L40-L83](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/include/integer/integer_utilities.h#L40-L83)

 [tfhe/src/integer/gpu/server_key/radix/mod.rs L25-L33](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/mod.rs#L25-L33)