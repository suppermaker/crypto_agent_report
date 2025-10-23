# Core Cryptographic Protocols

> **Relevant source files**
> * [NssMPC/crypto/aux_parameter/truncation_keys/rss_trunc_aux_param.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/aux_parameter/truncation_keys/rss_trunc_aux_param.py)
> * [NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py)
> * [NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/multiplication.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/multiplication.py)
> * [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py)
> * [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py)

This document covers the fundamental cryptographic operations that enable secure multi-party computation in NssMPClib. These protocols implement the core arithmetic operations (multiplication, division, truncation) for both Arithmetic Secret Sharing (ASS) and Replicated Secret Sharing (RSS) schemes.

For details on the underlying secret sharing schemes themselves, see [Secret Sharing Schemes](/XidianNSS/NssMPClib/3-secret-sharing-schemes). For specific implementation details of arithmetic and comparison operations, see [Arithmetic Operations](/XidianNSS/NssMPClib/4.1-arithmetic-operations) and [Comparison Operations](/XidianNSS/NssMPClib/4.2-comparison-operations) respectively.

## Protocol Categories

The core cryptographic protocols in NssMPClib are organized around two primary secret sharing models, each supporting different security guarantees and participant counts:

```mermaid
flowchart TD

ASS_MUL["beaver_mul()"]
ASS_MATMUL["secure_matmul()"]
ASS_DIV["secure_div()"]
ASS_INV["secure_inv()"]
RSS_MUL["v_mul()"]
RSS_MATMUL["v_matmul()"]
RSS_TRUNC["truncate()"]
BEAVER["AssMulTriples<br>MatmulTriples"]
RSS_PARAMS["RssMulTriples<br>RssMatmulTriples"]
TRUNC_PARAMS["RssTruncAuxParams"]
DIV_PARAMS["DivKey"]

ASS_MUL --> BEAVER
ASS_MATMUL --> BEAVER
ASS_DIV --> DIV_PARAMS
ASS_INV --> DIV_PARAMS
RSS_MUL --> RSS_PARAMS
RSS_MATMUL --> RSS_PARAMS
RSS_TRUNC --> TRUNC_PARAMS

subgraph subGraph2 ["Auxiliary Parameters"]
    BEAVER
    RSS_PARAMS
    TRUNC_PARAMS
    DIV_PARAMS
end

subgraph subGraph1 ["3-Party Honest Majority (RSS)"]
    RSS_MUL
    RSS_MATMUL
    RSS_TRUNC
end

subgraph subGraph0 ["2-Party Semi-Honest (ASS)"]
    ASS_MUL
    ASS_MATMUL
    ASS_DIV
    ASS_INV
end
```

**Sources:** [NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/multiplication.py L10-L43](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/multiplication.py#L10-L43)

 [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py L12-L46](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py#L12-L46)

## Multiplication Protocols

Secure multiplication is the fundamental building block for most MPC protocols. NssMPClib implements different multiplication strategies based on the secret sharing scheme:

### Beaver Multiplication (ASS)

The `beaver_mul` function implements Beaver's multiplication protocol for 2-party arithmetic secret sharing:

```mermaid
sequenceDiagram
  participant Party 0
  participant Party 1
  participant Parameter Provider
  participant (AssMulTriples)

  note over Party 0,Party 1: Input: ⟨x⟩, ⟨y⟩
  Party 0->>Parameter Provider: get_param(AssMulTriples)
  Party 1->>Parameter Provider: get_param(AssMulTriples)
  note over Party 0,Party 1: Receive: (a, b, c) where c = a * b
  Party 0->>Party 0: e = x - a, f = y - b
  Party 1->>Party 1: e = x - a, f = y - b
  Party 0->>Party 1: Send e, f
  Party 1->>Party 0: Send e, f
  note over Party 0,Party 1: Both parties learn e, f
  Party 0->>Party 0: result = party_id * e * f + a * f + e * b + c
  Party 1->>Party 1: result = party_id * e * f + a * f + e * b + c
  note over Party 0,Party 1: Output: ⟨x * y⟩
```

**Sources:** [NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/multiplication.py L10-L43](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/multiplication.py#L10-L43)

### Verified Multiplication (RSS)

The `v_mul` function implements verified multiplication for 3-party replicated secret sharing with integrity checking:

```mermaid
sequenceDiagram
  participant Party 0
  participant Party 1
  participant Party 2
  participant Parameter Provider
  participant (RssMulTriples)

  note over Party 0,Party 2: Input: RSS shares ⟨x⟩, ⟨y⟩
  Party 0->>Parameter Provider: get_param(RssMulTriples)
  Party 1->>Parameter Provider: get_param(RssMulTriples)
  Party 2->>Parameter Provider: get_param(RssMulTriples)
  note over Party 0,Party 2: Receive: (a, b, c) where c = a * b
  Party 0->>Party 0: e = x + a, f = y + b
  Party 1->>Party 1: e = x + a, f = y + b
  Party 2->>Party 2: e = x + a, f = y + b
  note over Party 0,Party 2: open(e_and_f) - all parties learn e, f
  Party 0->>Party 0: check = -c + b * e + a * f - e * f
  Party 1->>Party 1: check = -c + b * e + a * f - e * f
  Party 2->>Party 2: check = -c + b * e + a * f - e * f
  note over Party 0,Party 2: check_zero(result + check) - verify correctness
  note over Party 0,Party 2: Output: RSS ⟨x * y⟩
```

**Sources:** [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py L12-L46](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py#L12-L46)

## Division Protocols

Division in MPC is significantly more complex than multiplication and is currently implemented only for the ASS scheme using approximation methods.

### Goldschmidt Division

The `secure_div` and `secure_inv` functions implement division using the Goldschmidt approximation algorithm:

| Function | Purpose | Constraints |
| --- | --- | --- |
| `secure_div(x, y)` | Compute x/y | y > 0 and y < 2^(2f) |
| `secure_inv(x)` | Compute 1/x | x > 0 and x < 2^(2f) |
| `get_neg_exp2_k(divisor)` | Extract negative power of 2 | Uses DICF for interval containment |

The division protocol uses iterative refinement with the formula:

* `w = b * (-2) + 2.9142`
* `e0 = -(b * w) + 1`
* `e1 = e0 * e0`
* `result = a * w * (e0 + 1) * (e1 + 1)`

**Sources:** [NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py L12-L67](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py#L12-L67)

## Truncation Protocols

Truncation is essential for maintaining precision in fixed-point arithmetic. It is currently implemented for RSS using the ABY3 truncation method.

### RSS Truncation

The `truncate` function implements probabilistic truncation for replicated secret sharing:

```mermaid
flowchart TD

INPUT["RSS Share ⟨x⟩"]
GET_PARAM["get_param(RssTruncAuxParams)"]
PARAMS["r, r_t<br>(r_t = r // scale)"]
COMPUTE["δ = ⟨x⟩ - r"]
OPEN["δ = open(δ)"]
TRUNC["δ_trunc = δ // scale"]
RESULT["⟨x_trunc⟩ = r_t + δ_trunc"]

INPUT --> GET_PARAM
GET_PARAM --> PARAMS
PARAMS --> COMPUTE
COMPUTE --> OPEN
OPEN --> TRUNC
TRUNC --> RESULT
```

The truncation operation maintains the property that `x_trunc ≈ x / scale` while preserving the secret sharing.

**Sources:** [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py L12-L35](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py#L12-L35)

## Protocol Security Models

The protocols implement different security models based on the underlying secret sharing scheme:

| Scheme | Parties | Security Model | Corruption Threshold | Key Operations |
| --- | --- | --- | --- | --- |
| ASS | 2 | Semi-Honest | < 1 party | `beaver_mul`, `secure_div` |
| RSS | 3 | Honest Majority | < 2 parties | `v_mul`, `truncate` |

**Semi-Honest Model (ASS):** Parties follow the protocol correctly but may try to learn additional information from transcripts.

**Honest Majority Model (RSS):** At least one party is guaranteed to be honest, enabling verification and stronger security guarantees.

**Sources:** [NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/multiplication.py L1-L81](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/multiplication.py#L1-L81)

 [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py L1-L88](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py#L1-L88)

## Auxiliary Parameter System

All core protocols depend on pre-computed auxiliary parameters that are generated offline and consumed during online computation:

```mermaid
flowchart TD

BEAVER_ASS["AssMulTriples<br>MatmulTriples"]
BEAVER_RSS["RssMulTriples<br>RssMatmulTriples"]
TRUNC["RssTruncAuxParams"]
DIV["DivKey"]
HE["Homomorphic Encryption"]
PRG["Pseudo-Random Generation"]
FSS["Function Secret Sharing"]
PARTY["PartyRuntime.party"]
GET["get_param(type, size)"]

BEAVER_ASS --> HE
BEAVER_RSS --> PRG
TRUNC --> PRG
DIV --> FSS
BEAVER_ASS --> GET
BEAVER_RSS --> GET
TRUNC --> GET
DIV --> GET

subgraph subGraph2 ["Runtime Access"]
    PARTY
    GET
    GET --> PARTY
end

subgraph subGraph1 ["Generation Methods"]
    HE
    PRG
    FSS
end

subgraph subGraph0 ["Parameter Types"]
    BEAVER_ASS
    BEAVER_RSS
    TRUNC
    DIV
end
```

Parameters are accessed through the runtime system using `PartyRuntime.party.get_param(param_type, size)`, which manages parameter buffering and provider coordination.

**Sources:** [NssMPC/crypto/aux_parameter/truncation_keys/rss_trunc_aux_param.py L11-L85](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/aux_parameter/truncation_keys/rss_trunc_aux_param.py#L11-L85)

 [NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py L55-L67](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py#L55-L67)