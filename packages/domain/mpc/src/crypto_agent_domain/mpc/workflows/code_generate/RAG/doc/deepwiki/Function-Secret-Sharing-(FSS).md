# Function Secret Sharing (FSS)

> **Relevant source files**
> * [NssMPC/crypto/aux_parameter/function_secret_sharing_keys/dicf_key.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/aux_parameter/function_secret_sharing_keys/dicf_key.py)
> * [NssMPC/crypto/primitives/function_secret_sharing/dicf.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/function_secret_sharing/dicf.py)
> * [debug/crypto/primitives/function_secret_sharing/test_fss.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/function_secret_sharing/test_fss.py)
> * [debug/crypto/protocol/function_secret_sharing/test_fss.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/protocol/function_secret_sharing/test_fss.py)
> * [debug/crypto/tensor/ring_tensor/test_ringtensor.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/tensor/ring_tensor/test_ringtensor.py)
> * [tutorials/Tutorial_6_Function_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb)

Function Secret Sharing (FSS) is a cryptographic primitive in NssMPClib that enables efficient secure comparison operations in multi-party computation (MPC) protocols. FSS allows a function to be split into multiple shares that reveal nothing individually but can be combined to reproduce the function's output. This document covers the FSS implementations, their applications, and usage within the NssMPClib framework.

For information about other secret sharing schemes like Arithmetic Secret Sharing or Replicated Secret Sharing, see [Arithmetic Secret Sharing (ASS)](/XidianNSS/NssMPClib/3.1-arithmetic-secret-sharing-(ass)) and [Replicated Secret Sharing (RSS)](/XidianNSS/NssMPClib/3.2-replicated-secret-sharing-(rss)).

## FSS Types and Definitions

NssMPClib implements three primary types of Function Secret Sharing:

```mermaid
flowchart TD

FSS["Function Secret Sharing"]
DPF["Distributed Point Function<br>(DPF)"]
DCF["Distributed Comparison Function<br>(DCF)"]
DICF["Distributed Interval Containment Function<br>(DICF)"]
StandardDICF["Standard DICF"]
GrottoDICF["GrottoDICF<br>(paper: Grotto)"]
SigmaDICF["SigmaDICF<br>(paper: SIGMA)"]

FSS --> DPF
FSS --> DCF
FSS --> DICF
DICF --> StandardDICF
DICF --> GrottoDICF
DICF --> SigmaDICF
```

Sources: [tutorials/Tutorial_6_Function_Secret_Sharing.ipynb L7-L10](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L7-L10)

### Distributed Point Function (DPF)

A Distributed Point Function evaluates to a specific value at a particular point and zero elsewhere:

```
f_{α,β}(x) = {
  β, if x = α
  0, otherwise
}
```

Where:

* α is the special input point (hidden)
* β is the output value at that point (hidden)

Sources: [tutorials/Tutorial_6_Function_Secret_Sharing.ipynb L18-L24](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L18-L24)

 [debug/crypto/primitives/function_secret_sharing/test_fss.py L39-L52](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/function_secret_sharing/test_fss.py#L39-L52)

### Distributed Comparison Function (DCF)

A Distributed Comparison Function evaluates to a specific value when the input is less than a threshold:

```
f_{α,β}(x) = {
  β, if x < α
  0, otherwise
}
```

Where:

* α is the comparison threshold (hidden)
* β is the output value when the comparison is true (hidden)

Sources: [tutorials/Tutorial_6_Function_Secret_Sharing.ipynb L88-L96](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L88-L96)

 [debug/crypto/primitives/function_secret_sharing/test_fss.py L24-L37](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/primitives/function_secret_sharing/test_fss.py#L24-L37)

### Distributed Interval Containment Function (DICF)

A Distributed Interval Containment Function evaluates to 1 when the input falls within a specified interval:

```
f_{p,q}(x) = {
  1, if p ≤ x ≤ q
  0, otherwise
}
```

Where:

* p is the lower bound of the interval
* q is the upper bound of the interval

NssMPClib implements three variants of DICF:

1. **Standard DICF**: The original implementation based on the 2021 FSS paper
2. **GrottoDICF**: Based on the paper "Grotto: Screaming fast (2+ 1)-PC for ℤ2n via (2, 2)-DPFs"
3. **SigmaDICF**: Based on the paper "SIGMA: Secure GPT Inference with Function Secret Sharing"

Sources: [tutorials/Tutorial_6_Function_Secret_Sharing.ipynb L153-L163](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L153-L163)

 [debug/crypto/protocol/function_secret_sharing/test_fss.py L23-L72](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/debug/crypto/protocol/function_secret_sharing/test_fss.py#L23-L72)

## FSS Architecture and Implementation

### Class Structure and Code Organization

```mermaid
classDiagram
    class DPF {
        +gen(num_of_keys, alpha, beta) : DPFKey[]
        +eval(x, keys, party_id) : RingTensor
    }
    class DCF {
        +gen(num_of_keys, alpha, beta) : DCFKey[]
        +eval(x, keys, party_id, prg_type) : RingTensor
    }
    class DICF {
        +gen(num_of_keys, down_bound, upper_bound) : DICFKey[]
        +eval(x_shift, keys, party_id, down_bound, upper_bound) : RingTensor
    }
    class GrottoDICF {
        +gen(num_of_keys, beta) : GrottoDICFKey[]
        +eval(x_shift, key, party_id, down_bound, upper_bound) : RingTensor
    }
    class SigmaDICF {
        +gen(num_of_keys, bit_len) : SigmaDICFKey[]
        +eval(x_shift, key, party_id) : RingTensor
        +one_key_eval(input_list, key, party_id) : RingTensor
    }
    class DPFKey {
        +RingTensor s
        +RingTensor t
        +RingTensor v
        +gen(num_of_keys, alpha, beta)
    }
    class DCFKey {
        +DPFKey dpf_key
        +gen(num_of_keys, alpha, beta)
    }
    class DICFKey {
        +DCFKey dcf_key
        +RingTensor r_in
        +RingTensor z
        +gen(num_of_keys, down_bound, upper_bound)
    }
    class GrottoDICFKey {
        +DPFKey dpf_key
        +RingTensor r_in
        +gen(num_of_keys, beta)
    }
    class SigmaDICFKey {
        +DPFKey dpf_key
        +RingTensor c
        +RingTensor r_in
        +gen(num_of_keys, bit_len)
    }
    DPF --> DPFKey : uses
    DCF --> DCFKey : uses
    DICF --> DICFKey : uses
    GrottoDICF --> GrottoDICFKey : uses
    SigmaDICF --> SigmaDICFKey : uses
    DCFKey --> DPFKey : contains
    DICFKey --> DCFKey : contains
    GrottoDICFKey --> DPFKey : contains
    SigmaDICFKey --> DPFKey : contains
```

### File Structure Mapping

| FSS Type | Primitive Class File | Key Class File |
| --- | --- | --- |
| DPF | `NssMPC/crypto/primitives/function_secret_sharing/dpf.py` | `NssMPC/crypto/aux_parameter/function_secret_sharing_keys/dpf_key.py` |
| DCF | `NssMPC/crypto/primitives/function_secret_sharing/dcf.py` | `NssMPC/crypto/aux_parameter/function_secret_sharing_keys/dcf_key.py` |
| DICF | `NssMPC/crypto/primitives/function_secret_sharing/dicf.py` | `NssMPC/crypto/aux_parameter/function_secret_sharing_keys/dicf_key.py` |

Each FSS implementation follows a consistent pattern:

1. **Static Methods**: All FSS classes use static methods `gen()` and `eval()`
2. **Two-Phase Protocol**: Key generation (offline) and function evaluation (online)
3. **Parameter Integration**: Keys inherit from `Parameter` base class for auxiliary parameter management

Sources: [NssMPC/crypto/primitives/function_secret_sharing/dicf.py L22-L204](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/function_secret_sharing/dicf.py#L22-L204)

 [NssMPC/crypto/aux_parameter/function_secret_sharing_keys/dicf_key.py L23-L210](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/aux_parameter/function_secret_sharing_keys/dicf_key.py#L23-L210)

## FSS Key Generation and Evaluation Process

FSS follows a two-phase process for secure function evaluation:

```mermaid
sequenceDiagram
  participant Key Generator
  participant Party 0
  participant Party 1

  note over Key Generator,Party 1: Offline Phase
  Key Generator->>Key Generator: Generate parameters (alpha, beta, bounds)
  Key Generator->>Key Generator: key0, key1 = FSS.gen()
  Key Generator->>Party 0: key0
  Key Generator->>Party 1: key1
  note over Key Generator,Party 1: Online Phase
  Party 0->>Party 0: Prepare input x
  Party 1->>Party 1: Prepare input x
  Party 0->>Party 0: res_0 = FSS.eval(x, key0, party_id=0)
  Party 1->>Party 1: res_1 = FSS.eval(x, key1, party_id=1)
  note over Party 0,Party 1: The result is either the sum (for arithmetic sharing)
```

Sources: [tutorials/Tutorial_6_Function_Secret_Sharing.ipynb L29-L81](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L29-L81)

 [tutorials/Tutorial_6_Function_Secret_Sharing.ipynb L182-L282](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L182-L282)

## FSS Integration with Auxiliary Parameters

FSS keys are managed through NssMPClib's auxiliary parameter system, which inherits from the base `Parameter` class:

```mermaid
flowchart TD

Parameter["Parameter<br>(Base Class)"]
FSSKeys["FSS Key Classes"]
DPFKeyClass["DPFKey"]
DCFKeyClass["DCFKey"]
DICFKeyClass["DICFKey"]
GrottoDICFKeyClass["GrottoDICFKey"]
SigmaDICFKeyClass["SigmaDICFKey"]
ParamProvider["ParamProvider<br>- append_provider()<br>- get_param()"]
SemiHonestCS["SemiHonestCS<br>(2-party)"]
HonestMajorityParty["HonestMajorityParty<br>(3-party)"]

Parameter --> FSSKeys
FSSKeys --> DPFKeyClass
FSSKeys --> DCFKeyClass
FSSKeys --> DICFKeyClass
FSSKeys --> GrottoDICFKeyClass
FSSKeys --> SigmaDICFKeyClass
ParamProvider --> FSSKeys
ParamProvider --> SemiHonestCS
ParamProvider --> HonestMajorityParty

subgraph subGraph0 ["Party Classes"]
    SemiHonestCS
    HonestMajorityParty
end
```

Sources: [tutorials/Tutorial_5_Parameter.ipynb L7-L13](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_5_Parameter.ipynb#L7-L13)

 [tutorials/Tutorial_5_Parameter.ipynb L92-L106](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_5_Parameter.ipynb#L92-L106)

## Usage Examples

### Basic DPF Usage

The following example demonstrates how to use `DPF` class from `NssMPC.crypto.primitives`:

```javascript
# Import libraries  
from NssMPC.crypto.primitives import DPF
from NssMPC.crypto.aux_parameter import DPFKey
from NssMPC import RingTensor

num_of_keys = 10  # Number of function evaluations needed

# Generate keys in offline phase
# Set alpha and beta parameters
alpha = RingTensor.convert_to_ring(5)  # Point where function equals beta
beta = RingTensor.convert_to_ring(1)   # Output value at alpha

Key0, Key1 = DPFKey.gen(num_of_keys=num_of_keys, alpha=alpha, beta=beta)

# Online phase: evaluate function at multiple points
x = RingTensor.convert_to_ring([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
shape = x.shape
x = x.reshape(-1, 1)  # Convert to column vector for evaluation

# Party 0:
res_0 = DPF.eval(x=x, keys=Key0, party_id=0)

# Party 1:
res_1 = DPF.eval(x=x, keys=Key1, party_id=1)

# Restore result (arithmetic sharing)
res = res_0 + res_1
res = res.reshape(shape)
print(res)  # Output: [0, 0, 0, 0, 1, 0, 0, 0, 0, 0]
```

The `DPF.eval` method returns `RingTensor` shares that must be combined using addition to recover the function output. The result is 1 at position where `x == alpha` (position 5) and 0 elsewhere.

Sources: [tutorials/Tutorial_6_Function_Secret_Sharing.ipynb L40-L89](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L40-L89)

### Standard DICF Example

The `DICF` class evaluates interval containment using DCF-based implementation:

```javascript
# Import libraries
from NssMPC.crypto.primitives.function_secret_sharing.dicf import DICF
from NssMPC.crypto.aux_parameter import DICFKey
from NssMPC import RingTensor

# Generate keys in offline phase
num_of_keys = 10
down_bound = RingTensor(3)     # Lower bound of interval
upper_bound = RingTensor(7)    # Upper bound of interval

Key0, Key1 = DICFKey.gen(num_of_keys=num_of_keys, down_bound=down_bound, upper_bound=upper_bound)

# Online phase evaluation
x = RingTensor([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
x_shift = x + Key0.r_in.reshape(x.shape) + Key1.r_in.reshape(x.shape)

# Online phase
# Party 0:
res_0 = DICF.eval(x_shift=x_shift, keys=Key0, party_id=0, down_bound=down_bound, upper_bound=upper_bound)

# Party 1:
res_1 = DICF.eval(x_shift=x_shift, keys=Key1, party_id=1, down_bound=down_bound, upper_bound=upper_bound)

# Restore result (arithmetic sharing)
res = res_0 + res_1
print(res)  # Output: [0, 0, 1, 1, 1, 1, 1, 0, 0, 0]
```

The `DICF.eval` method takes `x_shift` (blinded input), `DICFKey` objects, and party ID. The `r_in` field in `DICFKey` provides input blinding for privacy.

Sources: [tutorials/Tutorial_6_Function_Secret_Sharing.ipynb L207-L233](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L207-L233)

### GrottoDICF Example

The `GrottoDICF` class uses prefix sum and DPF-based evaluation for improved performance:

```javascript
# Import libraries
from NssMPC.crypto.primitives.function_secret_sharing.dicf import GrottoDICF
from NssMPC.crypto.aux_parameter import GrottoDICFKey
from NssMPC import RingTensor

# Generate keys in offline phase
num_of_keys = 10
down_bound = RingTensor(3)
upper_bound = RingTensor(7)
beta = RingTensor(1)

Key0, Key1 = GrottoDICFKey.gen(num_of_keys=num_of_keys, beta=beta)

# Online phase evaluation
x = RingTensor([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
x_shift = Key0.r_in.reshape(x.shape) + Key1.r_in.reshape(x.shape) - x

# Online phase
# Party 0:
res_0 = GrottoDICF.eval(x_shift=x_shift, key=Key0, party_id=0, down_bound=down_bound, upper_bound=upper_bound)

# Party 1:  
res_1 = GrottoDICF.eval(x_shift=x_shift, key=Key1, party_id=1, down_bound=down_bound, upper_bound=upper_bound)

# Restore result (boolean sharing)
res = res_0 ^ res_1
print(res)  # Output: [0, 0, 1, 1, 1, 1, 0, 0, 0, 0]
```

**Key Differences from Standard DICF:**

* Uses `GrottoDICFKey.dpf_key` internally with `prefix_parity_query` function
* Returns Boolean secret shares combined with XOR (`^`) instead of arithmetic shares
* Input preparation uses subtraction: `r_in - x` instead of `r_in + x`

Sources: [tutorials/Tutorial_6_Function_Secret_Sharing.ipynb L265-L293](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L265-L293)

## Applications in Secure Computation

### FSS Integration in Comparison Protocols

```mermaid
flowchart TD

FSS_Types["FSS Types"]
DPF_App["DPF Applications"]
DCF_App["DCF Applications"]
DICF_App["DICF Applications"]
PPQ["prefix_parity_query()<br>Greater-than comparisons"]
LessThan["Less-than operations<br>MSB extraction"]
Interval["Interval containment<br>Range checks"]
SecureGE["secure_ge()<br>ArithmeticSecretSharing"]
V_SecureGE["v_secure_ge()<br>ReplicatedSecretSharing"]
HigherLevel["Higher-Level Operations"]
ReLU["ReLU activation<br>max(0, x)"]
MaxPool["MaxPool operations<br>argmax selection"]
Sigmoid["Sigmoid approximation<br>Polynomial evaluation"]

subgraph FSS_Integration ["FSS Integration in Secure Protocols"]
    FSS_Types
    DPF_App
    DCF_App
    DICF_App
    PPQ
    LessThan
    Interval
    SecureGE
    V_SecureGE
    HigherLevel
    ReLU
    MaxPool
    Sigmoid
    FSS_Types --> DPF_App
    FSS_Types --> DCF_App
    FSS_Types --> DICF_App
    DPF_App --> PPQ
    DCF_App --> LessThan
    DICF_App --> Interval
    PPQ --> SecureGE
    PPQ --> V_SecureGE
    SecureGE --> HigherLevel
    V_SecureGE --> HigherLevel
    HigherLevel --> ReLU
    HigherLevel --> MaxPool
    HigherLevel --> Sigmoid
end
```

### Configuration Options

FSS implementations are configurable through `GE_TYPE` in `NssMPC.config.configs`:

| Config Value | FSS Method | Usage Context |
| --- | --- | --- |
| `"DICF"` | `DICF.eval()` | Standard 2PC interval containment |
| `"PPQ"` | `prefix_parity_query()` | DPF-based greater-than comparison |
| `"SIGMA"` | `SigmaDICF.eval()` | Optimized for transformer inference |

### Comparison Protocol Integration

FSS functions are called by secure comparison methods in secret sharing classes:

```markdown
# Example: ArithmeticSecretSharing.secure_ge() uses FSS internally
# Configuration determines which FSS method is used
if GE_TYPE == "DICF":
    # Uses DICF.eval() for interval containment
elif GE_TYPE == "PPQ": 
    # Uses prefix_parity_query() with DPF keys
elif GE_TYPE == "SIGMA":
    # Uses SigmaDICF.eval() for optimized comparison
```

Sources: [tutorials/Tutorial_6_Function_Secret_Sharing.ipynb L400-L402](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L400-L402)

 [NssMPC/crypto/primitives/function_secret_sharing/dicf.py L155-L204](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/function_secret_sharing/dicf.py#L155-L204)

## Performance Characteristics

Different FSS implementations offer different performance characteristics:

| FSS Type | Secret Sharing Type | Performance | Main Advantages |
| --- | --- | --- | --- |
| Standard DICF | Arithmetic | Baseline | Original implementation from the 2021 paper |
| GrottoDICF | Boolean | Faster | Uses prefix sum and DPF for improved efficiency |
| SigmaDICF | Boolean | Optimized | Designed specifically for transformer model inference |

The choice of FSS implementation depends on the specific requirements of your application, particularly in terms of performance and integration with other secure computation protocols.

Sources: [tutorials/Tutorial_6_Function_Secret_Sharing.ipynb L227-L230](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L227-L230)

 [tutorials/Tutorial_6_Function_Secret_Sharing.ipynb L289-L291](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L289-L291)

### SigmaDICF for Neural Network Inference

The `SigmaDICF` implementation is specifically optimized for transformer model inference:

```javascript
# Import libraries
from NssMPC.crypto.primitives.function_secret_sharing.dicf import SigmaDICF
from NssMPC.crypto.aux_parameter import SigmaDICFKey
from NssMPC import RingTensor

# Generate keys in offline phase for DReLU function
num_of_keys = 10
Key0, Key1 = SigmaDICFKey.gen(num_of_keys=num_of_keys)

# DReLU: returns 1 if x >= 0, else 0
x = RingTensor([-5, -4, -3, -2, -1, 0, 1, 2, 3, 4])
x_shift = Key0.r_in.reshape(x.shape) + Key1.r_in.reshape(x.shape) + x

# Party 0:
res_0 = SigmaDICF.eval(x_shift=x_shift, key=Key0, party_id=0)

# Party 1:
res_1 = SigmaDICF.eval(x_shift=x_shift, key=Key1, party_id=1)

# Restore result (boolean sharing)
res = res_0 ^ res_1
print(res)  # Output: [0, 0, 0, 0, 0, 1, 1, 1, 1, 1]
```

**Key Features of SigmaDICF:**

* Implements DReLU (Distributed ReLU) function: `f(x) = 1 if x >= 0, else 0`
* Supports multiple bit lengths via `bit_len` parameter in key generation
* Includes `one_key_eval()` method for evaluating multiple inputs with single key
* Optimized for transformer model activation functions

Sources: [tutorials/Tutorial_6_Function_Secret_Sharing.ipynb L325-L376](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L325-L376)

 [NssMPC/crypto/primitives/function_secret_sharing/dicf.py L155-L231](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/function_secret_sharing/dicf.py#L155-L231)

## Integration with Auxiliary Parameter System

FSS keys are generated in advance and managed as auxiliary parameters. Like other auxiliary parameters in NssMPClib, they inherit from the `Parameter` base class and can be generated, saved, and loaded using the parameter provider:

```javascript
from NssMPC.secure_model.utils.param_provider import ParamProvider
from NssMPC.crypto.aux_parameter import DPFKey

# Generate FSS keys
DPFKey.gen_and_save(100, 'dpf_keys', alpha, beta)

# Configure a party to use these keys
party = SemiHonestCS('client')
party.append_provider(ParamProvider(DPFKey, 'dpf_keys'))
party.online()

# Get FSS keys when needed
dpf_keys = party.get_param(DPFKey, num_keys_needed)
```

Sources: [tutorials/Tutorial_5_Parameter.ipynb L37-L106](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_5_Parameter.ipynb#L37-L106)