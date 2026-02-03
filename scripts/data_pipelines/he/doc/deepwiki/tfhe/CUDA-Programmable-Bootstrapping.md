# CUDA Programmable Bootstrapping

> **Relevant source files**
> * [backends/tfhe-cuda-backend/cuda/src/crypto/torus.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/crypto/torus.cuh)
> * [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap.cuh)
> * [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_amortized.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_amortized.cuh)
> * [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_cg_classic.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_cg_classic.cuh)
> * [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_cg_multibit.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_cg_multibit.cuh)
> * [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_classic.cu](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_classic.cu)
> * [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_classic.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_classic.cuh)
> * [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cu](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cu)
> * [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cuh)
> * [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_tbc_classic.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_tbc_classic.cuh)
> * [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_tbc_multibit.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_tbc_multibit.cuh)
> * [backends/tfhe-cuda-backend/cuda/src/polynomial/functions.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/polynomial/functions.cuh)
> * [backends/tfhe-cuda-backend/cuda/tests_and_benchmarks/benchmarks/benchmark_pbs.cpp](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/tests_and_benchmarks/benchmarks/benchmark_pbs.cpp)
> * [backends/tfhe-cuda-backend/cuda/tests_and_benchmarks/tests/test_classical_pbs.cpp](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/tests_and_benchmarks/tests/test_classical_pbs.cpp)
> * [backends/tfhe-cuda-backend/cuda/tests_and_benchmarks/tests/test_multibit_pbs.cpp](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/tests_and_benchmarks/tests/test_multibit_pbs.cpp)

This document describes the CUDA-accelerated implementation of Programmable Bootstrapping (PBS) in TFHE-rs, a critical operation in Fully Homomorphic Encryption (FHE) that refreshes ciphertexts by reducing noise and enabling further computations. For information about the general theory of programmable bootstrapping, see [Core Cryptography: Programmable Bootstrapping](/zama-ai/tfhe-rs/2.2-compact-ciphertext-lists).

## Overview

Programmable Bootstrapping is one of the most computationally intensive operations in FHE. TFHE-rs implements GPU-accelerated PBS using CUDA to achieve significant performance improvements over CPU implementations. The CUDA PBS module provides several implementation variants optimized for different hardware capabilities and use cases.

```mermaid
flowchart TD

subgraph CUDA_Programmable_Bootstrapping ["CUDA Programmable Bootstrapping"]
end

subgraph Implementation_Variants ["Implementation Variants"]
end

Classic["Classical PBS"]
MultiBit["Multi-Bit PBS"]
Default["Default Implementation"]
CG["Cooperative Groups (CG)"]
TBC["Thread Block Clusters (TBC)"]
Amortized["Amortized PBS"]
Input["Encrypted Input (LWE)"]
Output["Refreshed Output (LWE)"]
BSK["Bootstrapping Key (GGSW)"]
LUT["Lookup Tables"]

    Classic --> Default
    Classic --> CG
    Classic --> TBC
    Classic --> Amortized
    MultiBit --> Default
    MultiBit --> CG
    MultiBit --> TBC
    Input --> Classic
    Input --> MultiBit
    Classic --> Output
    MultiBit --> Output
    BSK --> Classic
    BSK --> MultiBit
    LUT --> Classic
    LUT --> MultiBit
```

Sources:

* [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cu](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cu)
* [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_classic.cu](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_classic.cu)
* [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_amortized.cuh](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_amortized.cuh)

## PBS Variants and Selection Mechanism

The CUDA PBS module provides multiple implementation variants, each targeting different GPU capabilities or use-cases:

1. **Classical PBS**: Single-bit bootstrapping implementation
2. **Multi-Bit PBS**: Enhanced version that processes multiple bits at once, reducing total computation time
3. **Implementation Strategies**:
* **Default**: Basic implementation that works on all CUDA-capable GPUs
* **Cooperative Groups (CG)**: Uses CUDA Cooperative Groups for better parallelism
* **Thread Block Clusters (TBC)**: Uses CUDA Thread Block Clusters for H100 GPUs
* **Amortized**: Optimized for batched operations on multiple ciphertexts

The system automatically selects the most efficient implementation based on hardware capabilities, following this logic:

```mermaid
flowchart TD

start["PBS Operation Request"]
checkH100["CUDA Arch ≥ 900?"]
checkTBC["TBC Support?"]
checkCG["CG Support?"]
Default["Use Default Implementation"]
execute["Execute PBS Operation"]

    start --> checkH100
    checkH100 --> checkTBC
    checkH100 --> checkCG
    checkTBC --> TBC
    checkTBC --> checkCG
    checkCG --> CG
    checkCG --> Default
    TBC --> execute
    CG --> execute
    Default --> execute
```

Sources:

* [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cu L396-L424](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cu#L396-L424)
* [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_classic.cu L9-L70](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_classic.cu#L9-L70)
* [backends/tfhe-cuda-backend/cuda/tests_and_benchmarks/benchmarks/benchmark_pbs.cpp L166-L229](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/tests_and_benchmarks/benchmarks/benchmark_pbs.cpp#L166-L229)

## PBS Buffer and Memory Management

The PBS operation requires significant memory for intermediate calculations. The implementation uses a specialized buffer structure to manage this memory efficiently:

### Buffer Structure

```mermaid
classDiagram
    class pbs_buffer_CLASSICAL {
        +pbs_variant variant
        +d_mem device_memory
        +global_accumulator
        +global_join_buffer
        +allocate()
        +release()
    }
    class pbs_buffer_MULTI_BIT {
        +pbs_variant variant
        +lwe_chunk_size
        +d_mem_keybundle
        +d_mem_acc_step_one
        +d_mem_acc_step_two
        +d_mem_acc_cg
        +d_mem_acc_tbc
        +keybundle_fft
        +global_accumulator
        +global_join_buffer
        +allocate()
        +release()
    }
    class PBS_VARIANT {
        «enumeration»
        DEFAULT
        CG
        TBC
    }
    pbs -- buffer : uses
    pbs -- buffer : uses
```

### Memory Optimization Strategy

The implementation uses different shared memory strategies based on the available GPU hardware:

1. **FULLSM**: All operations use shared memory (fastest)
2. **PARTIALSM**: Critical operations use shared memory, others use global memory
3. **NOSM**: All operations use global memory (fallback for limited shared memory)

The buffer structure is initialized with appropriate memory allocations based on the available GPU resources, ensuring optimal performance across different hardware.

Sources:

* [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cuh L361-L394](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cuh#L361-L394)
* [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cuh L523-L529](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cuh#L523-L529)
* [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_classic.cuh L370-L386](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_classic.cuh#L370-L386)

## Multi-Bit PBS Execution Flow

The Multi-Bit PBS implementation offers significant performance improvements by processing multiple bits simultaneously. It follows a multi-stage execution process:

```mermaid
sequenceDiagram
  participant Host
  participant GPU_Memory
  participant KeyBundle
  participant Step1
  participant Step2

  Host->GPU_Memory: Allocate PBS Buffer
  Host->GPU_Memory: Upload Input LWE & Lookup Tables
  Host->KeyBundle: Execute compute_keybundle
  KeyBundle->GPU_Memory: Generate keybundle_fft
  Host->Step1: Execute step_one
  Step1->GPU_Memory: Update global_accumulator and global_join_buffer
  Host->Step2: Execute step_two
  Step2->GPU_Memory: Update global_accumulator
  Note over Step2: If last iteration, extract result
  Host->GPU_Memory: Download Result LWE
  Host->GPU_Memory: Free PBS Buffer
```

### Key Components:

1. **Keybundle Generation**: Prepares the necessary bootstrapping key components for efficient processing
2. **Step One**: Performs initial accumulator operations, decomposition, and FFT transformation
3. **Step Two**: Performs multiplication with the bootstrapping key and accumulation

The multi-bit PBS particularly benefits from chunking the LWE dimension based on the available GPU resources, processing one chunk at a time.

Sources:

* [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cuh L674-L728](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cuh#L674-L728)
* [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cuh L532-L577](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cuh#L532-L577)
* [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cuh L579-L631](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cuh#L579-L631)
* [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cuh L632-L673](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cuh#L632-L673)

## Cooperative Groups Implementation

The Cooperative Groups (CG) implementation enhances performance through improved thread coordination across thread blocks, enabling more efficient parallel processing of PBS operations.

```mermaid
flowchart TD

subgraph Thread_Block_Execution ["Thread Block Execution"]
end

subgraph Grid_Group_Multiple_Thread_Blocks ["Grid Group (Multiple Thread Blocks)"]
end

TB1["Thread Block 1"]
TB2["Thread Block 2"]
TB3["Thread Block 3"]
TB4["..."]
Input["Input LWE & LUT"]
InitAcc["Initialize Accumulator"]
Rotate["Rotate by Monomial"]
Decompose["Decompose Accumulator"]
FFT["Forward FFT"]
MulGGSW["Multiply with GGSW (Key)"]
IFFT["Inverse FFT"]
Add["Add to Accumulator"]
Extract["Sample Extract (final step)"]
Output["Output LWE"]
Sync["Grid Synchronization"]

    Input --> TB1
    Input --> TB2
    Input --> TB3
    Input --> TB4
    TB1 --> InitAcc
    InitAcc --> Rotate
    Rotate --> Decompose
    Decompose --> FFT
    FFT --> MulGGSW
    MulGGSW --> IFFT
    IFFT --> Add
    Add --> Rotate
    Add --> Extract
    Extract --> Output
    Sync --> MulGGSW
```

Key advantages of the CG implementation:

1. **Grid-level Synchronization**: Allows thread blocks to synchronize globally, enabling more efficient collective operations
2. **Shared Global Memory**: Optimizes memory access patterns across thread blocks
3. **Dynamic Workload Balancing**: Better distribution of work across GPU resources

The implementation automatically checks if the GPU supports Cooperative Groups and if the grid size is compatible with the CG constraints.

Sources:

* [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_cg_multibit.cuh L21-L178](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_cg_multibit.cuh#L21-L178)
* [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_cg_multibit.cuh L409-L416](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_cg_multibit.cuh#L409-L416)
* [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_cg_classic.cuh L38-L188](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_cg_classic.cuh#L38-L188)

## Thread Block Clusters Implementation

The Thread Block Clusters (TBC) implementation is an advanced optimization available on H100 GPUs (CUDA architecture 9.0+) that uses CUDA's Thread Block Clusters feature to enhance programmable bootstrapping performance.

```mermaid
flowchart TD

subgraph Thread_Block_Cluster ["Thread Block Cluster"]
end

TB1["Thread Block (Level 0, GLWE 0)"]
TB2["Thread Block (Level 0, GLWE 1)"]
TB3["Thread Block (Level 1, GLWE 0)"]
TB4["Thread Block (Level 1, GLWE 1)"]
DSM["Distributed Shared Memory (Fast Communication)"]
Input["Input LWE & LUT"]
Process["Process PBS Operations"]
Output["Output LWE"]

    TB1 --> DSM
    TB2 --> DSM
    TB3 --> DSM
    TB4 --> DSM
    Input --> TB1
    Input --> TB2
    Input --> TB3
    Input --> TB4
    TB1 --> Process
    TB2 --> Process
    TB3 --> Process
    TB4 --> Process
    Process --> Output
```

Key advantages of the TBC implementation:

1. **Distributed Shared Memory**: Enables fast communication between thread blocks in the same cluster
2. **Unified Memory Model**: Thread blocks in a cluster can share data without going through global memory
3. **Hardware-accelerated Synchronization**: Faster synchronization compared to CG

The system automatically detects if the GPU supports Thread Block Clusters and if the operation parameters are suitable for TBC execution.

Sources:

* [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_tbc_multibit.cuh L21-L182](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_tbc_multibit.cuh#L21-L182)
* [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_tbc_multibit.cuh L427-L441](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_tbc_multibit.cuh#L427-L441)
* [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_tbc_classic.cuh L38-L188](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_tbc_classic.cuh#L38-L188)

## API and Usage

The CUDA PBS module provides several function interfaces for executing programmable bootstrapping operations:

### Classical PBS Functions

```
cuda_programmable_bootstrap_lwe_ciphertext_vector_64
cuda_programmable_bootstrap_cg_lwe_ciphertext_vector
cuda_programmable_bootstrap_tbc_lwe_ciphertext_vector (CUDA arch >= 900)
cuda_programmable_bootstrap_amortized_lwe_ciphertext_vector_64
```

### Multi-Bit PBS Functions

```
cuda_multi_bit_programmable_bootstrap_lwe_ciphertext_vector_64
cuda_cg_multi_bit_programmable_bootstrap_lwe_ciphertext_vector
cuda_tbc_multi_bit_programmable_bootstrap_lwe_ciphertext_vector (CUDA arch >= 900)
```

### Buffer Management Functions

```
scratch_cuda_programmable_bootstrap_64
scratch_cuda_programmable_bootstrap_cg
scratch_cuda_programmable_bootstrap_tbc (CUDA arch >= 900)
scratch_cuda_programmable_bootstrap_amortized_64
scratch_cuda_multi_bit_programmable_bootstrap_64
cleanup_cuda_programmable_bootstrap
cleanup_cuda_multi_bit_programmable_bootstrap
```

### Common Parameters

| Parameter | Description |
| --- | --- |
| `stream` | CUDA stream for asynchronous execution |
| `gpu_index` | Index of the GPU device to use |
| `lwe_array_out` | Output LWE ciphertexts |
| `lwe_output_indexes` | Output indexing array |
| `lut_vector` | Lookup tables for programmable function |
| `lut_vector_indexes` | LUT indexing array |
| `lwe_array_in` | Input LWE ciphertexts |
| `lwe_input_indexes` | Input indexing array |
| `bootstrapping_key` | GGSW encryption of the secret key |
| `buffer` | PBS buffer for intermediate computations |
| `lwe_dimension` | Dimension of input LWE ciphertexts |
| `glwe_dimension` | Dimension of GLWE used in bootstrapping |
| `polynomial_size` | Size of polynomials (typically power of 2) |
| `grouping_factor` | Number of bits processed together (multi-bit only) |
| `base_log` | Logarithm of the gadget base |
| `level_count` | Number of decomposition levels |
| `num_samples` | Number of ciphertexts to process |

Sources:

* [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cu L222-L282](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cu#L222-L282)
* [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_classic.cu L72-L204](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_classic.cu#L72-L204)
* [backends/tfhe-cuda-backend/cuda/tests_and_benchmarks/tests/test_multibit_pbs.cpp L114-L172](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/tests_and_benchmarks/tests/test_multibit_pbs.cpp#L114-L172)
* [backends/tfhe-cuda-backend/cuda/tests_and_benchmarks/tests/test_classical_pbs.cpp L106-L164](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/tests_and_benchmarks/tests/test_classical_pbs.cpp#L106-L164)

## Performance and Hardware Considerations

The CUDA PBS implementation provides significant performance improvements over CPU-based PBS. The system automatically selects the most efficient implementation based on hardware capabilities:

### Implementation Selection Logic

1. **H100 GPU (CUDA Architecture ≥ 900)**:

* If parameters support TBC: Use Thread Block Clusters implementation
* Otherwise: Fall back to CG or Default implementation
2. **Older CUDA GPUs**:

* If parameters support CG: Use Cooperative Groups implementation
* Otherwise: Use Default implementation

### Polynomial Size Support

The implementation supports polynomial sizes from 256 to 16384 (powers of 2):

* 256, 512, 1024, 2048, 4096, 8192, 16384

### Memory Requirements

Memory usage depends on several factors:

* Polynomial size
* LWE and GLWE dimensions
* Level count
* Number of samples
* Implementation variant (Default, CG, TBC)

The APIs include functions to check if particular implementations are supported with the current hardware and parameters.

```mermaid
flowchart TD

start["PBS Operation"]
checkParams["Check Parameters"]
A["Is H100 GPU?"]
B["Do params support TBC?"]
C["Use TBC Impl."]
D["Do params support CG?"]
E["Use CG Impl."]
F["Use Default Impl."]
G["Benchmark Results:TBC: FastestCG: MediumDefault: Slowest"]

    start --> checkParams
    checkParams --> A
    A --> B
    B --> C
    B --> D
    A --> D
    D --> E
    D --> F
    C --> G
    E --> G
    F --> G
```

Sources:

* [backends/tfhe-cuda-backend/cuda/tests_and_benchmarks/benchmarks/benchmark_pbs.cpp L166-L252](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/tests_and_benchmarks/benchmarks/benchmark_pbs.cpp#L166-L252)
* [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cu L19-L67](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_multibit.cu#L19-L67)
* [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_classic.cu L9-L70](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap_classic.cu#L9-L70)

## Integration with TFHE-rs Integer Operations

The CUDA PBS module is a critical component that powers homomorphic operations on encrypted integers in TFHE-rs:

```mermaid
flowchart TD

subgraph GPU_Acceleration_Layer ["GPU Acceleration Layer"]
end

subgraph TFHErs_Integer_Operations ["TFHE-rs Integer Operations"]
end

Add["Homomorphic Addition"]
Sub["Homomorphic Subtraction"]
Mul["Homomorphic Multiplication"]
Comp["Homomorphic Comparison"]
Div["Homomorphic Division"]
Bit["Bitwise Operations"]
CUDA_PBS["CUDA Programmable Bootstrapping"]
CUDA_KS["CUDA Key Switching"]
Hardware["CUDA-enabled GPU"]
```

The integer operations in TFHE-rs use PBS as a core operation to refresh ciphertexts and apply non-linear functions. The GPU-accelerated PBS provides substantial performance improvements for these operations.

Sources:

* [backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap.cuh L85-L193](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/src/pbs/programmable_bootstrap.cuh#L85-L193)
* [backends/tfhe-cuda-backend/cuda/tests_and_benchmarks/benchmarks/benchmark_pbs.cpp L365-L411](https://github.com/zama-ai/tfhe-rs/blob/215ded90/backends/tfhe-cuda-backend/cuda/tests_and_benchmarks/benchmarks/benchmark_pbs.cpp#L365-L411)

## Conclusion

The CUDA Programmable Bootstrapping module in TFHE-rs provides GPU-accelerated implementations of this critical FHE operation. It offers multiple implementation variants (Classical, Multi-Bit) and execution strategies (Default, CG, TBC, Amortized) to optimize performance across different hardware capabilities and use cases.

The implementation automatically selects the most efficient execution strategy based on the available hardware and operation parameters, ensuring optimal performance on a wide range of CUDA-enabled GPUs.