# RingTensor

> **Relevant source files**
> * [NssMPC/common/ring/ring_tensor.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py)
> * [tutorials/Tutorial_0_Before_Starting.ipynb](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_0_Before_Starting.ipynb)
> * [tutorials/Tutorial_1_Ring_Tensor.ipynb](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_1_Ring_Tensor.ipynb)

RingTensor is the fundamental data structure in NssMPClib that provides ring arithmetic operations for secure multi-party computation. It wraps PyTorch tensors to enable modular arithmetic operations essential for cryptographic protocols while maintaining compatibility with standard tensor operations.

This document covers the RingTensor class implementation, its core operations, and integration with MPC protocols. For information about secret sharing schemes that use RingTensor, see [Secret Sharing Schemes](/XidianNSS/NssMPClib/3-secret-sharing-schemes). For party management and communication protocols, see [Party Management System](/XidianNSS/NssMPClib/5-party-management-system).

## Architecture and Design

RingTensor serves as a bridge between standard PyTorch tensor operations and ring-based arithmetic required for MPC protocols. It maintains the familiar tensor interface while adding cryptographic functionality.

```mermaid
flowchart TD

PT["torch.Tensor"]
CUDA["CUDA Operations"]
CPU["CPU Operations"]
RT["RingTensor"]
DTYPE["dtype: 'int'/'float'"]
SCALE["scale: scaling factor"]
BITLEN["bit_len: bit length"]
ASS["ArithmeticSecretSharing"]
RSS["ReplicatedSecretSharing"]
FSS["FunctionSecretSharing"]
CONFIG["config.py"]
DEVICE["DEVICE"]
BITLEN_CONF["BIT_LEN"]
DTYPE_MAP["DTYPE_MAPPING"]

PT --> RT
CUDA --> RT
CPU --> RT
RT --> ASS
RT --> RSS
RT --> FSS
CONFIG --> RT
DEVICE --> RT
BITLEN_CONF --> BITLEN
DTYPE_MAP --> SCALE

subgraph Configuration ["Configuration"]
    CONFIG
    DEVICE
    BITLEN_CONF
    DTYPE_MAP
end

subgraph subGraph2 ["MPC Protocol Layer"]
    ASS
    RSS
    FSS
end

subgraph subGraph1 ["RingTensor Layer"]
    RT
    DTYPE
    SCALE
    BITLEN
    RT --> DTYPE
    RT --> SCALE
    RT --> BITLEN
end

subgraph subGraph0 ["PyTorch Layer"]
    PT
    CUDA
    CPU
end
```

Sources: [NssMPC/common/ring/ring_tensor.py L13-L25](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L13-L25)

 [NssMPC/config.py L10](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/config.py#L10-L10)

## Core Attributes and Properties

RingTensor maintains three essential attributes that define its behavior in ring arithmetic:

| Attribute | Type | Purpose |
| --- | --- | --- |
| `tensor` | `torch.Tensor` | Underlying PyTorch tensor storing the data |
| `dtype` | `str` | Data type indicator ('int' or 'float') |
| `bit_len` | `int` | Expected bit length for ring operations |

The `scale` property provides the scaling factor used for fixed-point arithmetic, derived from the `dtype` through the `DTYPE_SCALE_MAPPING` configuration.

```mermaid
flowchart TD

TENSOR["tensor: torch.Tensor"]
DTYPE["dtype: str"]
BITLEN["bit_len: int"]
SCALE["scale: int"]
DEVICE["device: str"]
SHAPE["shape: torch.Size"]
DTYPE_SCALE["DTYPE_SCALE_MAPPING"]
DTYPE_MAP["DTYPE_MAPPING"]

DTYPE --> SCALE
DTYPE_SCALE --> SCALE
TENSOR --> DEVICE
TENSOR --> SHAPE
DTYPE_MAP --> DTYPE

subgraph subGraph2 ["Configuration Mapping"]
    DTYPE_SCALE
    DTYPE_MAP
end

subgraph subGraph1 ["Derived Properties"]
    SCALE
    DEVICE
    SHAPE
end

subgraph subGraph0 ["RingTensor Attributes"]
    TENSOR
    DTYPE
    BITLEN
end
```

Sources: [NssMPC/common/ring/ring_tensor.py L19-L25](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L19-L25)

 [NssMPC/common/ring/ring_tensor.py L50-L65](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L50-L65)

## Initialization and Conversion

RingTensor supports multiple initialization patterns using `@singledispatchmethod` to handle different input types:

### Direct Initialization

* `RingTensor(torch.Tensor, dtype, device, bit_len)` - From PyTorch tensor
* `RingTensor(int/list, dtype, device, bit_len)` - From scalar or list values

### Class Methods for Conversion

* `convert_to_ring(item)` - Converts PyTorch tensors, scalars, or lists to RingTensor
* `convert_to_real_field()` - Converts RingTensor back to PyTorch tensor

```mermaid
flowchart TD

INPUT["Input Data"]
CHECK["Input Type?"]
TORCH["torch.Tensor"]
INT["int/list/float"]
CONVERT["convert_to_ring()"]
DIRECT["RingTensor(...)"]
SCALE_CHECK["Scale != 1?"]
MULTIPLY["tensor * scale"]
ROUND["torch.round()"]
RINGTENSOR["RingTensor"]

INPUT --> CHECK
CHECK --> TORCH
CHECK --> INT
TORCH --> CONVERT
INT --> CONVERT
INT --> DIRECT
TORCH --> DIRECT
CONVERT --> SCALE_CHECK
SCALE_CHECK --> MULTIPLY
SCALE_CHECK --> RINGTENSOR
MULTIPLY --> ROUND
ROUND --> RINGTENSOR
DIRECT --> RINGTENSOR
```

Sources: [NssMPC/common/ring/ring_tensor.py L26-L48](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L26-L48)

 [NssMPC/common/ring/ring_tensor.py L661-L683](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L661-L683)

## Arithmetic Operations

RingTensor implements comprehensive arithmetic operations with proper ring arithmetic semantics:

### Basic Arithmetic

* Addition (`+`), subtraction (`-`), multiplication (`*`)
* Division (`/`, `//`) with scaling considerations
* Modular operations (`%`)
* Matrix multiplication (`@`) with CUDA acceleration support

### Operation Behavior

```mermaid
flowchart TD

ADD["add()"]
SUB["sub()"]
MUL["mul()"]
MATMUL["matmul()"]
DIV["truediv()"]
RT_RT["RingTensor + RingTensor"]
RT_INT["RingTensor + int"]
RT_TORCH["RingTensor + torch.Tensor"]
SCALE_MIN["min(scale1, scale2)"]
SCALE_DIV["result // scale"]
SCALE_MUL["result * scale"]
CUDA_CHECK["CUDA device?"]
CUDA_MATMUL["cuda_matmul()"]
CPU_MATMUL["torch.matmul()"]

ADD --> RT_RT
ADD --> RT_INT
ADD --> RT_TORCH
MUL --> SCALE_MIN
DIV --> SCALE_MUL
MATMUL --> CUDA_CHECK

subgraph subGraph3 ["Device Optimization"]
    CUDA_CHECK
    CUDA_MATMUL
    CPU_MATMUL
    CUDA_CHECK --> CUDA_MATMUL
    CUDA_CHECK --> CPU_MATMUL
end

subgraph subGraph2 ["Scale Management"]
    SCALE_MIN
    SCALE_DIV
    SCALE_MUL
    SCALE_MIN --> SCALE_DIV
end

subgraph subGraph1 ["Type Handling"]
    RT_RT
    RT_INT
    RT_TORCH
end

subgraph subGraph0 ["Arithmetic Operations"]
    ADD
    SUB
    MUL
    MATMUL
    DIV
end
```

Sources: [NssMPC/common/ring/ring_tensor.py L137-L160](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L137-L160)

 [NssMPC/common/ring/ring_tensor.py L226-L251](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L226-L251)

 [NssMPC/common/ring/ring_tensor.py L294-L318](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L294-L318)

## Comparison and Bitwise Operations

RingTensor supports comprehensive comparison and bitwise operations essential for MPC protocols:

### Comparison Operations

* Equality (`==`, `!=`)
* Ordering (`<`, `<=`, `>`, `>=`)
* Returns RingTensor with boolean values

### Bitwise Operations

* XOR (`^`), OR (`|`), AND (`&`)
* Bit shifting (`<<`, `>>`)
* Bit manipulation (`get_bit()`, `bit_slice()`)

```mermaid
flowchart TD

GET_BIT["get_bit(index)"]
BIT_SLICE["bit_slice(start, end)"]
SIGNBIT["signbit()"]
XOR["xor()"]
AND["and()"]
SHIFT["lshift()/rshift()"]
EQ["eq()"]
LT["lt()"]
GE["ge()"]
RT_CMP["RingTensor vs RingTensor"]
INT_CMP["RingTensor vs int"]
SCALE_ADJ["int * scale for comparison"]

EQ --> RT_CMP
EQ --> INT_CMP

subgraph subGraph3 ["Type Support"]
    RT_CMP
    INT_CMP
    SCALE_ADJ
    INT_CMP --> SCALE_ADJ
end

subgraph subGraph0 ["Comparison Ops"]
    EQ
    LT
    GE
end

subgraph subGraph2 ["Bit Manipulation"]
    GET_BIT
    BIT_SLICE
    SIGNBIT
    GET_BIT --> BIT_SLICE
    SIGNBIT --> GET_BIT
end

subgraph subGraph1 ["Bitwise Ops"]
    XOR
    AND
    SHIFT
end
```

Sources: [NssMPC/common/ring/ring_tensor.py L420-L462](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L420-L462)

 [NssMPC/common/ring/ring_tensor.py L551-L638](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L551-L638)

 [NssMPC/common/ring/ring_tensor.py L1053-L1356](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L1053-L1356)

## Tensor Operations and Utilities

RingTensor provides extensive tensor manipulation capabilities mirroring PyTorch's interface:

### Shape Operations

* `reshape()`, `view()`, `transpose()`, `permute()`
* `squeeze()`, `unsqueeze()`, `flatten()`
* `expand()`, `repeat()`, `repeat_interleave()`

### Aggregation and Selection

* `cat()`, `stack()`, `gather()`
* `sum()`, `where()` (static method)
* `roll()`, `rotate()` (custom rotation for 2D tensors)

### Specialized Operations

* `img2col()` for convolution acceleration
* `onehot()` for one-hot encoding
* Mathematical functions: `exp()`, `exp2()`, `tanh()`

Sources: [NssMPC/common/ring/ring_tensor.py L741-L857](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L741-L857)

 [NssMPC/common/ring/ring_tensor.py L877-L921](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L877-L921)

 [NssMPC/common/ring/ring_tensor.py L1095-L1140](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L1095-L1140)

## Factory Methods and Utilities

RingTensor provides comprehensive factory methods for tensor creation:

### Creation Methods

```mermaid
flowchart TD

ZEROS["zeros(size, dtype, device)"]
ONES["ones(size, dtype, device)"]
EMPTY["empty(size, dtype, device)"]
RANDOM["random(shape, bounds)"]
FULL["full(size, fill_value)"]
ARANGE["arange(start, end, step)"]
ZEROS_LIKE["zeros_like(tensor)"]
ONES_LIKE["ones_like(tensor)"]
EMPTY_LIKE["empty_like(tensor)"]
FULL_LIKE["full_like(tensor, value)"]
INT_SCALE["int dtype: scale = 1"]
FLOAT_SCALE["float dtype: scale from mapping"]
ONES_SCALED["ones() * scale"]

ZEROS --> INT_SCALE
ONES --> FLOAT_SCALE
ONES --> ONES_SCALED
ZEROS_LIKE --> ZEROS
ONES_LIKE --> ONES

subgraph subGraph2 ["Scaling Behavior"]
    INT_SCALE
    FLOAT_SCALE
    ONES_SCALED
end

subgraph subGraph1 ["Like Methods"]
    ZEROS_LIKE
    ONES_LIKE
    EMPTY_LIKE
    FULL_LIKE
end

subgraph subGraph0 ["Factory Methods"]
    ZEROS
    ONES
    EMPTY
    RANDOM
    FULL
    ARANGE
end
```

Sources: [NssMPC/common/ring/ring_tensor.py L1466-L1555](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L1466-L1555)

 [NssMPC/common/ring/ring_tensor.py L1399-L1421](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L1399-L1421)

 [NssMPC/common/ring/ring_tensor.py L1557-L1629](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L1557-L1629)

## Device Management and Optimization

RingTensor handles device placement and optimization transparently:

### Device Operations

* `to(device)` - Move tensor to specified device
* `cpu()`, `cuda()` - Explicit device placement
* Automatic CUDA acceleration for matrix operations

### Type Conversion

* `to('int')`, `to('float')` - Convert between ring types
* Automatic scaling adjustment during conversion

```mermaid
flowchart TD

TO_INT["to('int')"]
SCALE_ADJ["Scale adjustment"]
TO_FLOAT["to('float')"]
CPU_OP["cpu()"]
CUDA_OP["cuda(device)"]
TO_DEV["to(device)"]
CUDA_CHECK["CUDA available?"]
CUDA_MATMUL["cuda_matmul()"]
TORCH_MATMUL["torch.matmul()"]

CUDA_OP --> CUDA_CHECK

subgraph Optimization ["Optimization"]
    CUDA_CHECK
    CUDA_MATMUL
    TORCH_MATMUL
    CUDA_CHECK --> CUDA_MATMUL
    CUDA_CHECK --> TORCH_MATMUL
end

subgraph subGraph0 ["Device Management"]
    CPU_OP
    CUDA_OP
    TO_DEV
end

subgraph subGraph1 ["Type Conversion"]
    TO_INT
    SCALE_ADJ
    TO_FLOAT
    TO_INT --> SCALE_ADJ
    TO_FLOAT --> SCALE_ADJ
end
```

Sources: [NssMPC/common/ring/ring_tensor.py L985-L1027](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L985-L1027)

 [NssMPC/common/ring/ring_tensor.py L312-L318](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L312-L318)

## Integration with MPC Protocols

RingTensor serves as the foundation for all secret sharing schemes in NssMPClib:

### Protocol Integration

* **ArithmeticSecretSharing**: Uses RingTensor for 2-party computation
* **ReplicatedSecretSharing**: Operates on RingTensor pairs through `RingPair`
* **FunctionSecretSharing**: Leverages RingTensor for DPF/DCF operations

### Ring Arithmetic Properties

* Maintains modular arithmetic semantics
* Supports fixed-point representation through scaling
* Handles bit-length constraints for cryptographic security

The `convert_to_range()` method ensures values stay within specified bit lengths, crucial for maintaining security properties in MPC protocols.

Sources: [NssMPC/common/ring/ring_tensor.py L936-L951](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/ring/ring_tensor.py#L936-L951)

 [tutorials/Tutorial_1_Ring_Tensor.ipynb L42-L44](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_1_Ring_Tensor.ipynb#L42-L44)