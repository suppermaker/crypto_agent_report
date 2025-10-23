# Replicated Secret Sharing (RSS)

> **Relevant source files**
> * [NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py)
> * [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb)
> * [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb)

Replicated Secret Sharing (RSS) is a 3-party secure multi-party computation protocol that enables three parties to jointly compute on secret data without revealing individual inputs. RSS assumes an honest majority model where at least two out of three parties are honest. This protocol is implemented through the `ReplicatedSecretSharing` class and supports arithmetic operations, comparisons, and matrix operations on secret-shared data.

For information about 2-party arithmetic secret sharing, see [Arithmetic Secret Sharing (ASS)](/XidianNSS/NssMPClib/3.1-arithmetic-secret-sharing-(ass)). For function secret sharing protocols, see [Function Secret Sharing (FSS)](/XidianNSS/NssMPClib/3.3-function-secret-sharing-(fss)).

## RSS Protocol Overview

RSS distributes each secret value among three parties such that each party holds exactly two shares, and any two parties can reconstruct the original secret. This redundancy provides both security and fault tolerance in the honest majority setting.

### Share Distribution Model

```mermaid
flowchart TD

SECRET["Original Value X"]
X0["Share x0 (random)"]
X1["Share x1 (random)"]
X2["Share x2 = X - x0 - x1"]
P0["Party 0<br>Holds: [x0, x1]"]
P1["Party 1<br>Holds: [x1, x2]"]
P2["Party 2<br>Holds: [x2, x0]"]
RESTORE["Any 2 parties can<br>reconstruct X"]

SECRET --> X0
SECRET --> X1
SECRET --> X2
X0 --> P0
X1 --> P0
X1 --> P1
X2 --> P1
X2 --> P2
X0 --> P2
P0 --> RESTORE
P1 --> RESTORE
P2 --> RESTORE

subgraph subGraph2 ["Party Distribution"]
    P0
    P1
    P2
end

subgraph subGraph1 ["RSS Shares"]
    X0
    X1
    X2
end

subgraph subGraph0 ["Secret Value X"]
    SECRET
end
```

**Sources**: [NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py L444-L460](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L444-L460)

 [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb L130-L132](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb#L130-L132)

## Core Architecture

The RSS implementation centers around the `ReplicatedSecretSharing` class, which uses `RingPair` to store the two shares held by each party.

### Class Hierarchy

```mermaid
classDiagram
    class SecretSharingBase {
        +RingPair item
        +scale: int
        +dtype: str
        +shape: tuple
        +device: str
    }
    class ReplicatedSecretSharing {
        +RingPair item
        +init(ring_pair)
        +share(tensor) : ReplicatedSecretSharing[]
        +restore() : RingTensor
        +reshare(value, party) : ReplicatedSecretSharing
        +gen_and_share(tensor, party) : ReplicatedSecretSharing
        +random(shape, party) : ReplicatedSecretSharing
    }
    class RingPair {
        +RingTensor ring_tensor_0
        +RingTensor ring_tensor_1
        +getitem(index)
        +setitem(index, value)
    }
    class HonestMajorityParty {
        +party_id: int
        +prg_0: PRG
        +prg_1: PRG
        +send(target_id, data)
        +receive(source_id)
        +online()
    }
    SecretSharingBase <|-- ReplicatedSecretSharing : contains
    ReplicatedSecretSharing --> RingPair : managed by
    ReplicatedSecretSharing ..> HonestMajorityParty
```

**Sources**: [NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py L21-L46](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L21-L46)

 [NssMPC/crypto/primitives/arithmetic_secret_sharing/_arithmetic_base.py L12](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/_arithmetic_base.py#L12-L12)

## Key Operations

RSS supports a comprehensive set of operations that preserve the security properties of the secret sharing scheme.

### Arithmetic Operations

| Operation | Method | Protocol | Truncation |
| --- | --- | --- | --- |
| Addition | `__add__` | Local computation | No |
| Subtraction | `__sub__` | Local computation | No |
| Multiplication | `__mul__` | `v_mul` or `mul_with_out_trunc` | Yes (float) |
| Matrix Multiplication | `__matmul__` | `v_matmul` or `matmul_with_out_trunc` | Yes (float) |

### Comparison Operations

| Operation | Method | Protocol |
| --- | --- | --- |
| Greater Equal | `__ge__` | `v_secure_ge` or `secure_ge` |
| Less Equal | `__le__` | Derived from `__ge__` |
| Greater Than | `__gt__` | Derived from `__le__` |
| Less Than | `__lt__` | Derived from `__ge__` |

**Sources**: [NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py L89-L301](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L89-L301)

### Operation Flow for Secure Multiplication

```mermaid
flowchart TD

START["RSS Multiplication<br>x * y"]
PARTY_CHECK["Party Type?"]
HONEST["HonestMajorityParty"]
SEMI["Semi-Honest Party"]
V_MUL["v_mul(x, y)<br>Honest majority protocol"]
BASIC_MUL["mul_with_out_trunc(x, y)<br>Basic multiplication"]
FLOAT_CHECK["dtype == 'float'?"]
TRUNCATE["truncate(result)<br>Fixed-point adjustment"]
RESULT["Return RSS result"]

START --> PARTY_CHECK
PARTY_CHECK --> HONEST
PARTY_CHECK --> SEMI
HONEST --> V_MUL
SEMI --> BASIC_MUL
V_MUL --> RESULT
BASIC_MUL --> FLOAT_CHECK
FLOAT_CHECK --> TRUNCATE
FLOAT_CHECK --> RESULT
TRUNCATE --> RESULT
```

**Sources**: [NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py L158-L192](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L158-L192)

## Protocol Implementations

RSS supports two different protocol variants depending on the party configuration.

### Honest Majority Protocols

When using `HonestMajorityParty`, RSS employs optimized protocols:

* **Multiplication**: `v_mul` from [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional)
* **Matrix Multiplication**: `v_matmul`
* **Comparison**: `v_secure_ge` from [compare.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/compare.py)
* **Truncation**: `truncate` for fixed-point arithmetic

### Semi-Honest Protocols

For semi-honest 3PC parties, RSS uses basic protocols:

* **Multiplication**: `mul_with_out_trunc`
* **Matrix Multiplication**: `matmul_with_out_trunc`
* **Comparison**: `secure_ge`

**Sources**: [NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py L13-L18](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L13-L18)

## Share Management Methods

### Share Generation and Distribution

```mermaid
flowchart TD

INPUT["RingTensor X"]
GEN_X0["x0 = random()"]
GEN_X1["x1 = random()"]
GEN_X2["x2 = X - x0 - x1"]
RSS0["RSS([x0, x1])"]
RSS1["RSS([x1, x2])"]
RSS2["RSS([x2, x0])"]
OUTPUT["List[RSS] shares"]

INPUT --> GEN_X0
INPUT --> GEN_X1
INPUT --> GEN_X2
GEN_X0 --> RSS0
GEN_X1 --> RSS0
GEN_X1 --> RSS1
GEN_X2 --> RSS1
GEN_X2 --> RSS2
GEN_X0 --> RSS2
RSS0 --> OUTPUT
RSS1 --> OUTPUT
RSS2 --> OUTPUT

subgraph subGraph1 ["Create RSS Objects"]
    RSS0
    RSS1
    RSS2
end

subgraph share(X) ["share(X)"]
    GEN_X0
    GEN_X1
    GEN_X2
end
```

### Key Methods

| Method | Purpose | Communication |
| --- | --- | --- |
| `share(tensor)` | Split tensor into 3 RSS shares | None (local) |
| `restore()` | Reconstruct original value | Send to next party, receive from previous |
| `gen_and_share(tensor, party)` | Generate and distribute shares | Send to other 2 parties |
| `reshare(value, party)` | Convert single share to RSS format | Send/receive with adjacent parties |
| `random(shape, party)` | Generate random RSS with PRGs | None (uses synchronized PRGs) |

**Sources**: [NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py L421-L544](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L421-L544)

## Integration with Party System

RSS integrates closely with the 3-party communication and parameter management system.

### Party Communication Pattern

```mermaid
flowchart TD

subGraph1["Communication Channels"]
P0["Party 0<br>ID: 0"]
P1["Party 1<br>ID: 1"]
P2["Party 2<br>ID: 2"]
PRG0["prg_0: AES/MT19937"]
PRG1["prg_1: AES/MT19937"]

P0 --> PRG0
P0 --> PRG1
P1 --> PRG0
P1 --> PRG1
P2 --> PRG0
P2 --> PRG1

subgraph subGraph2 ["Synchronized PRGs"]
    PRG0
    PRG1
end

subgraph subGraph0 ["3-Party RSS Network"]
    P0
    P1
    P2
    P0 --> P1
    P0 --> P2
    P1 --> P2
    P1 --> P0
    P2 --> P0
    P2 --> P1
    P0 --> P2
    P1 --> P0
    P2 --> P1
end
```

**Sources**: [NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py L472-L476](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L472-L476)

 [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb L81-L115](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb#L81-L115)

## Usage Examples

### Basic RSS Operations

The typical RSS workflow involves party setup, secret sharing, computation, and result reconstruction:

```python
# Party initialization (from tutorial)
Party0 = HonestMajorityParty(id=0)
Party1 = HonestMajorityParty(id=1)
Party2 = HonestMajorityParty(id=2)

# Secret sharing
x = RingTensor.convert_to_ring(torch.tensor([1.1, 1.1, 1.3]))
shares_X = ReplicatedSecretSharing.share(x)

# Distribute shares to parties
Party0.send(1, shares_X[1])
Party0.send(2, shares_X[2])

# Operations on shared data
shared_x = shares_X[0]  # Party 0's share
result = shared_x + shared_y  # Addition
result = shared_x * shared_y  # Secure multiplication

# Reconstruct result
restored_value = result.restore().convert_to_real_field()
```

### Tensor Operations Support

RSS provides extensive tensor manipulation methods:

| Category | Methods |
| --- | --- |
| Concatenation | `cat(tensor_list, dim)` |
| Stacking | `stack(tensor_list, dim)` |
| Rolling | `roll(input, shifts, dims)` |
| Rotation | `rotate(input, shifts)` |
| Indexing | `__getitem__`, `__setitem__` |

**Sources**: [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb L165-L187](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb#L165-L187)

 [NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py L344-L420](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L344-L420)