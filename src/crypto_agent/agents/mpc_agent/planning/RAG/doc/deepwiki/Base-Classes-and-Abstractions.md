# CUDA Utilities

> **Relevant source files**
> * [NssMPC/common/utils/cuda_utils.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/utils/cuda_utils.py)
> * [NssMPC/crypto/primitives/arithmetic_secret_sharing/_arithmetic_base.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/_arithmetic_base.py)

This page documents the CUDA optimization utilities used for tensor operations in NssMPClib. These utilities address specific challenges in performing integer matrix multiplications on CUDA-enabled devices, providing efficient implementations for both 32-bit and 64-bit integer operations.

For information about other core data structures, see [Core Data Structures](/XidianNSS/NssMPClib/2-core-infrastructure) or [RingTensor](/XidianNSS/NssMPClib/2.1-ringtensor).

## 1. Overview

The CUDA utilities module provides specialized functions for efficiently performing integer matrix multiplications on CUDA-enabled GPU devices. Since CUDA does not natively support efficient integer matrix multiplication, these utilities implement optimized algorithms that decompose integer matrices into smaller bit components that can be computed efficiently using floating-point operations.

```mermaid
flowchart TD

Common["Common Module"]
RingTensor["RingTensor"]
CUDAUtils["CUDA Utilities"]
Other["Other Common Utilities"]
Operations["Tensor Operations"]
MatMulOps["Matrix Multiplication"]
cudaMatMul["cuda_matmul()"]
cuda32["cuda_matmul_32()"]
cuda64["cuda_matmul_64()"]
splitMatrix["split_matrix()"]

MatMulOps --> cudaMatMul

subgraph subGraph1 ["CUDA Utilities Components"]
    cudaMatMul
    cuda32
    cuda64
    splitMatrix
    cudaMatMul --> cuda32
    cudaMatMul --> cuda64
    cuda64 --> splitMatrix
end

subgraph subGraph0 ["NssMPClib Architecture"]
    Common
    RingTensor
    CUDAUtils
    Other
    Operations
    MatMulOps
    Common --> RingTensor
    Common --> CUDAUtils
    Common --> Other
    RingTensor --> Operations
    CUDAUtils --> MatMulOps
end
```

Sources: [NssMPC/common/utils/cuda_utils.py L1-L117](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/utils/cuda_utils.py#L1-L117)

## 2. Core Functions

The CUDA utilities module provides several key functions for integer matrix multiplication:

### 2.1 Matrix Multiplication Dispatcher

The main entry point for CUDA-optimized matrix multiplication is the `cuda_matmul` function. This function dispatches to the appropriate implementation based on the data type of the input tensors:

```mermaid
flowchart TD

Input["Input Tensors<br>(x, y)"]
cudaMatMul["cuda_matmul()"]
CheckDataType["Check data_type"]
cuda32["cuda_matmul_32()"]
cuda64["cuda_matmul_64()"]
Result["Matrix Multiplication Result"]

Input --> cudaMatMul
cudaMatMul --> CheckDataType
CheckDataType --> cuda32
CheckDataType --> cuda64
cuda32 --> Result
cuda64 --> Result
```

Sources: [NssMPC/common/utils/cuda_utils.py L12-L27](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/utils/cuda_utils.py#L12-L27)

### 2.2 32-bit Integer Matrix Multiplication

The `cuda_matmul_32` function implements an optimized algorithm for multiplying 32-bit integer matrices on CUDA:

1. Split each matrix element into high (8-bit) and low (24-bit) parts
2. Convert these parts to floating-point representation (`torch.float64`)
3. Perform four floating-point matrix multiplications
4. Combine the results with appropriate bit shifting to obtain the final integer result

```mermaid
flowchart TD

Input["Input Matrices<br>(x, y)"]
Split["Split into High/Low Parts"]
Convert["Convert to float64"]
Multiply["Perform Four Matrix Multiplications:<br>1. x_high @ y_high<br>2. x_high @ y_low<br>3. x_low @ y_high<br>4. x_low @ y_low"]
Combine["Combine Results:<br>1. (x_high @ y_high) * 2^32<br>2. (x_high @ y_low) * 2^16<br>3. (x_low @ y_high) * 2^16<br>4. (x_low @ y_low)"]
ModRing["Apply Modulo RING_MAX"]
Convert2["Convert to int32"]
Result["Final Result"]

Input --> Split
Split --> Convert
Split --> Convert
Split --> Convert
Split --> Convert
Convert --> Multiply
Multiply --> Combine
Combine --> ModRing
ModRing --> Convert2
Convert2 --> Result
```

Sources: [NssMPC/common/utils/cuda_utils.py L30-L59](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/utils/cuda_utils.py#L30-L59)

### 2.3 64-bit Integer Matrix Multiplication

The `cuda_matmul_64` function implements a more complex algorithm for 64-bit integer matrix multiplication, based on the approach described in the CrypTen paper:

1. Split each matrix into 4 blocks of 16 bits each
2. Perform matrix multiplications between all pairs of blocks
3. Combine the results with appropriate bit shifting to obtain the final integer result

```mermaid
flowchart TD

Input["Input Matrices<br>(x, y)"]
Split["Split into 4 Blocks (16-bit each)"]
BlockMul["Block-wise Matrix Multiplication"]
Filter["Filter Results<br>(Skip if shift ≥ 64)"]
ShiftAdd["Shift and Add Results:<br>result += (x_block[i] @ y_block[j]) << shift"]
Result["Final Result"]

Input --> Split
Split --> BlockMul
Split --> BlockMul
BlockMul --> Filter
Filter --> ShiftAdd
ShiftAdd --> Result
```

Sources: [NssMPC/common/utils/cuda_utils.py L62-L89](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/utils/cuda_utils.py#L62-L89)

### 2.4 Matrix Splitting Utility

The `split_matrix` function supports the 64-bit implementation by splitting matrices into blocks:

```mermaid
flowchart TD

Input["Input Matrix (x)"]
Calculate["Calculate Block Size<br>block_size = ⌈bit_len / block_num⌉"]
Tag["Calculate Tag<br>tag = 2^block_size"]
Split["For each block:<br>1. Extract block (x % tag)<br>2. Convert to float64<br>3. Shift x (x >> block_size)"]
Result["Return Blocks List"]

Input --> Calculate
Calculate --> Tag
Tag --> Split
Split --> Result
```

Sources: [NssMPC/common/utils/cuda_utils.py L92-L117](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/utils/cuda_utils.py#L92-L117)

## 3. Technical Details

### 3.1 Implementation Approach

The CUDA optimization approach addresses a fundamental limitation: CUDA's lack of direct support for integer matrix multiplication. The implementation uses two different strategies based on the integer bit-width:

| Integer Type | Strategy | Algorithm |
| --- | --- | --- |
| 32-bit (int32) | High/Low Split | Split each value into 8-bit and 24-bit parts, perform floating-point matrix multiplications, then recombine |
| 64-bit (int64) | Block Split | Split each value into four 16-bit blocks, perform floating-point matrix multiplications between all block pairs, then recombine |

Sources: [NssMPC/common/utils/cuda_utils.py L12-L117](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/utils/cuda_utils.py#L12-L117)

### 3.2 Ring Arithmetic Considerations

The implementations take care to respect the ring arithmetic properties required by the secure computation protocols in NssMPClib by applying modulo operations:

```
result = (operations) % RING_MAX
```

This ensures that all results remain within the defined ring, which is essential for the correctness of the secure computation protocols.

Sources: [NssMPC/common/utils/cuda_utils.py L53-L56](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/utils/cuda_utils.py#L53-L56)

### 3.3 CrypTen Inspiration

The 64-bit implementation is inspired by the approach described in the CrypTen paper, "Secure Multi-Party Computation Meets Machine Learning" ([https://arxiv.org/abs/2109.00984](https://arxiv.org/abs/2109.00984)), which provides an efficient method for performing large integer matrix multiplications on GPU hardware.

Sources: [NssMPC/common/utils/cuda_utils.py L62-L75](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/utils/cuda_utils.py#L62-L75)

## 4. Usage in NssMPClib

These CUDA utilities are used throughout the library whenever matrix multiplication operations are performed on integer tensors in a CUDA context. They provide the performance benefits of GPU acceleration while maintaining the integer precision required for secure computation protocols.

The primary consumer of these utilities is the `RingTensor` class, which forms the foundation of the secure computation framework. The CUDA utilities enable efficient implementation of core operations like matrix multiplication, which are essential for machine learning applications.

Additionally, the `ArithmeticBase` class, which is the foundation for both Arithmetic Secret Sharing (ASS) and Replicated Secret Sharing (RSS) implementations, delegates operations to these utilities through the `RingTensor` class.

Sources: [NssMPC/crypto/primitives/arithmetic_secret_sharing/_arithmetic_base.py L1-L583](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/_arithmetic_base.py#L1-L583)

## 5. Limitations and Considerations

### 5.1 Precision Limitations

The CUDA implementations have precision limitations to consider:

* For `cuda_matmul_32`, the precision is limited by the conversion to 64-bit floating-point numbers
* For larger matrices or values close to the ring size, numerical errors may occur

### 5.2 Performance Considerations

While these utilities provide GPU acceleration, there are trade-offs:

* The block-splitting approach adds computational overhead
* For small matrices, the CPU implementation might outperform the CUDA implementation due to data transfer overhead
* The 64-bit implementation is more complex and may have higher overhead than the 32-bit implementation

Sources: [NssMPC/common/utils/cuda_utils.py L12-L27](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/utils/cuda_utils.py#L12-L27)