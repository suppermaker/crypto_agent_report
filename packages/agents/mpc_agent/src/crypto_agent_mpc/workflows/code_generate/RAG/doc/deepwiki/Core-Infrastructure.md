# Core Infrastructure

> **Relevant source files**
> * [NssMPC/common/ring/ring_tensor.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py)

This document covers the foundational data structures, utilities, and runtime components that underpin the entire NssMPClib system. The core infrastructure provides the essential building blocks for secure multi-party computation, including ring arithmetic operations, configuration management, and system-wide utilities.

For information about specific secret sharing implementations that build on this infrastructure, see [Secret Sharing Schemes](/XidianNSS/NssMPClib/3-secret-sharing-schemes). For details about party management and communication protocols, see [Party Management System](/XidianNSS/NssMPClib/5-party-management-system).

## Overview

The core infrastructure forms the foundation layer of NssMPClib, providing essential services that all higher-level components depend on. The infrastructure consists of four main subsystems:

```mermaid
flowchart TD

RT["RingTensor<br>Ring arithmetic operations"]
BASE["Base Classes<br>SecretSharingBase abstractions"]
CONFIG["Runtime & Configuration<br>Global parameters & settings"]
PRG["Pseudo-Random Generators<br>AES/MT19937 implementations"]
TORCH["torch.Tensor<br>PyTorch tensors"]
CUDA["CUDA Utilities<br>GPU acceleration"]
ASS["ArithmeticSecretSharing"]
RSS["ReplicatedSecretSharing"]
FSS["Function Secret Sharing"]

TORCH --> RT
CUDA --> RT
BASE --> ASS
BASE --> RSS
BASE --> FSS
RT --> ASS
RT --> RSS
RT --> FSS

subgraph subGraph2 ["Higher-Level Systems"]
    ASS
    RSS
    FSS
end

subgraph subGraph1 ["External Dependencies"]
    TORCH
    CUDA
end

subgraph subGraph0 ["Core Infrastructure Layer"]
    RT
    BASE
    CONFIG
    PRG
    RT --> BASE
    CONFIG --> RT
    CONFIG --> BASE
    PRG --> BASE
end
```

**Infrastructure Layer Components**

The infrastructure provides these core services to the entire system:

| Component | Purpose | Key Classes/Modules |
| --- | --- | --- |
| **RingTensor** | Ring arithmetic operations and PyTorch integration | `RingTensor` |
| **Base Classes** | Common interfaces and abstract implementations | `SecretSharingBase` |
| **Runtime & Configuration** | Global settings, device management, parameter configuration | Configuration modules |
| **Pseudo-Random Generators** | Cryptographic randomness for protocols | AES, MT19937 implementations |

Sources: [NssMPC/common/ring/ring_tensor.py L1-L1622](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L1-L1622)

## RingTensor: The Fundamental Data Structure

The `RingTensor` class serves as the primary data abstraction for all arithmetic operations in NssMPClib. It wraps PyTorch tensors with ring arithmetic semantics and provides the foundation for secure computation.

```mermaid
classDiagram
    class torch_Tensor {
        +Standard PyTorch operations
        +CPU/GPU memory management
        +Automatic differentiation
    }
    class RingTensor {
        +tensor: torch.Tensor
        +dtype: str
        +bit_len: int
        +scale: int
        +device: str
        +arithmetic operators: +, -, *, @, /
        +comparison operators: ==, !=, <, >, <=, >=
        +bitwise operators: &, |, ^, <<, >>
        +init(tensor, dtype, device, bit_len)
        +convert_to_ring(item)
        +convert_to_real_field()
    }
    class SecretSharingBase {
        +Abstract operations
        +Common protocols
    }
    class ArithmeticSecretSharing {
        +2PC operations
        +beaver_mul()
        +secure_div()
    }
    class ReplicatedSecretSharing {
        +3PC operations
        +v_mul()
        +truncate()
    }
    torch_Tensor --> RingTensor : "wraps"
    RingTensor --> SecretSharingBase : "used by"
    SecretSharingBase --> ArithmeticSecretSharing
    SecretSharingBase --> ReplicatedSecretSharing
```

**Key RingTensor Features**

The `RingTensor` class provides comprehensive arithmetic operations while maintaining ring semantics:

* **Ring Arithmetic**: All operations are performed modulo 2^n, preserving ring properties
* **Fixed-Point Support**: Built-in scaling factors for floating-point emulation
* **PyTorch Integration**: Seamless interoperability with existing PyTorch operations
* **CUDA Acceleration**: Optimized GPU operations for large-scale computations
* **Type Safety**: Automatic dtype management and conversion utilities

**Core Operations**

The class implements extensive operator overloading for natural mathematical syntax:

| Operation Category | Methods | Purpose |
| --- | --- | --- |
| **Arithmetic** | `__add__`, `__mul__`, `__matmul__`, `__truediv__` | Basic mathematical operations |
| **Comparison** | `__eq__`, `__gt__`, `__ge__`, `__lt__`, `__le__` | Element-wise comparisons |
| **Bitwise** | `__and__`, `__or__`, `__xor__`, `__lshift__`, `__rshift__` | Bit manipulation operations |
| **Shape Manipulation** | `reshape`, `transpose`, `permute`, `flatten` | Tensor restructuring |
| **Utilities** | `clone`, `to`, `cpu`, `cuda` | Memory and device management |

Sources: [NssMPC/common/ring/ring_tensor.py L13-L1622](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L13-L1622)

## Data Type System and Scaling

The infrastructure implements a sophisticated type system that bridges integer ring arithmetic with floating-point computation:

```mermaid
flowchart TD

INPUT["Input Data<br>int, float, list, torch.Tensor"]
CONVERT["convert_to_ring()"]
TYPE_CHECK["Determine Type"]
INT_PATH["dtype = 'int'<br>scale = 1<br>No scaling applied"]
FLOAT_PATH["dtype = 'float'<br>scale = DTYPE_SCALE_MAPPING[dtype]<br>Apply scaling: round(value * scale)"]
RING_TENSOR["RingTensor<br>tensor, dtype, device, bit_len"]
OPERATIONS["Ring Operations<br>+, -, *, @, /, etc."]
CONVERT_BACK["convert_to_real_field()"]
OUTPUT["torch.Tensor<br>Real number domain"]

INPUT --> CONVERT
CONVERT --> TYPE_CHECK
TYPE_CHECK --> INT_PATH
TYPE_CHECK --> FLOAT_PATH
INT_PATH --> RING_TENSOR
FLOAT_PATH --> RING_TENSOR
RING_TENSOR --> OPERATIONS
OPERATIONS --> CONVERT_BACK
CONVERT_BACK --> OUTPUT
```

**Type System Components**

The type system manages precision and scaling automatically:

* **Integer Types**: Direct mapping with `scale = 1`, no precision loss
* **Float Types**: Fixed-point representation with configurable scaling factors
* **Automatic Conversion**: Seamless conversion between ring and real domains
* **Precision Management**: Configurable bit lengths for different security levels

**Configuration Integration**

The infrastructure relies on global configuration parameters defined in the config system:

| Parameter | Purpose | Default Behavior |
| --- | --- | --- |
| `BIT_LEN` | Ring modulus size | Determines 2^BIT_LEN modulus |
| `DEVICE` | Default computation device | CPU/CUDA device selection |
| `DTYPE_MAPPING` | Type scaling factors | Maps torch dtypes to scaling |
| `HALF_RING` | Ring arithmetic bounds | Defines signed/unsigned ranges |

Sources: [NssMPC/common/ring/ring_tensor.py L660-L684](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L660-L684)

 [NssMPC/common/ring/ring_tensor.py L923-L935](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L923-L935)

## CUDA Integration and Performance Optimization

The infrastructure provides optimized GPU acceleration through CUDA integration:

```mermaid
flowchart TD

CPU_MATMUL["torch.matmul()"]
CPU_TENSOR["Standard tensor ops"]
CUDA_MATMUL["cuda_matmul()"]
CUDA_TENSOR["CUDA tensor ops"]
DEVICE_CHECK["Device Check"]
MATMUL_OP["Matrix Multiplication"]
GENERAL_OP["General Operations"]

DEVICE_CHECK --> CPU_MATMUL
DEVICE_CHECK --> CUDA_MATMUL
CPU_MATMUL --> MATMUL_OP
CUDA_MATMUL --> MATMUL_OP
CPU_TENSOR --> GENERAL_OP
CUDA_TENSOR --> GENERAL_OP

subgraph subGraph2 ["RingTensor Operations"]
    DEVICE_CHECK
    MATMUL_OP
    GENERAL_OP
end

subgraph subGraph1 ["GPU Operations"]
    CUDA_MATMUL
    CUDA_TENSOR
end

subgraph subGraph0 ["CPU Operations"]
    CPU_MATMUL
    CPU_TENSOR
end
```

**Performance Features**

The infrastructure implements several performance optimizations:

* **Device-Aware Operations**: Automatic selection of CPU vs GPU code paths
* **Optimized Matrix Multiplication**: Custom CUDA kernels for large matrix operations
* **Memory Management**: Efficient tensor allocation and device transfers
* **Batch Processing**: Support for vectorized operations across multiple inputs

**Memory and Device Management**

The `RingTensor` class provides comprehensive device management:

```markdown
# Automatic device detection and operations
tensor.to('cuda')  # Move to GPU
tensor.cpu()       # Move to CPU
tensor.cuda(device_id)  # Move to specific GPU
```

Sources: [NssMPC/common/ring/ring_tensor.py L294-L318](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L294-L318)

 [NssMPC/common/ring/ring_tensor.py L714-L739](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L714-L739)

 [NssMPC/common/ring/ring_tensor.py L1007-L1027](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L1007-L1027)

## Integration with Higher-Level Systems

The core infrastructure serves as the foundation for all secure computation protocols:

```mermaid
flowchart TD

NN["Neural Network Inference"]
TUTORIAL["Tutorial Applications"]
ASS["ArithmeticSecretSharing"]
RSS["ReplicatedSecretSharing"]
FSS["Function Secret Sharing"]
RT["RingTensor"]
BASE["SecretSharingBase"]
CONFIG["Configuration"]
PRG["Pseudo-Random Generators"]
TORCH["torch.Tensor"]
CUDA_UTILS["CUDA Utilities"]

NN --> ASS
NN --> RSS
TUTORIAL --> ASS
TUTORIAL --> RSS
TUTORIAL --> FSS
ASS --> RT
ASS --> BASE
RSS --> RT
RSS --> BASE
FSS --> RT
FSS --> BASE
RT --> TORCH
RT --> CUDA_UTILS

subgraph subGraph3 ["PyTorch Integration"]
    TORCH
    CUDA_UTILS
end

subgraph subGraph2 ["Core Infrastructure"]
    RT
    BASE
    CONFIG
    PRG
    BASE --> CONFIG
    BASE --> PRG
end

subgraph subGraph1 ["Secret Sharing Layer"]
    ASS
    RSS
    FSS
end

subgraph Applications ["Applications"]
    NN
    TUTORIAL
end
```

**Service Provision**

The infrastructure provides these essential services to higher-level systems:

1. **Arithmetic Foundation**: Ring operations that preserve cryptographic properties
2. **Type Management**: Automatic handling of integer/float conversions and scaling
3. **Device Abstraction**: Transparent CPU/GPU operation dispatch
4. **Memory Management**: Efficient tensor allocation and lifecycle management
5. **Configuration Services**: Global parameter management and system settings

**Extension Points**

The infrastructure is designed for extensibility:

* **Custom Operators**: New ring operations can be added through operator overloading
* **Device Support**: Additional hardware backends can be integrated
* **Type System**: New data types and scaling schemes can be implemented
* **Performance Optimizations**: Custom kernels and algorithms can be plugged in

Sources: [NssMPC/common/ring/ring_tensor.py L1-L50](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L1-L50)

 [NssMPC/common/ring/ring_tensor.py L660-L684](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L660-L684)