# Arithmetic Operations

> **Relevant source files**
> * [NssMPC/crypto/aux_parameter/truncation_keys/rss_trunc_aux_param.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/aux_parameter/truncation_keys/rss_trunc_aux_param.py)
> * [NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py)
> * [NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/multiplication.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/multiplication.py)
> * [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py)
> * [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py)

## Purpose and Scope

This document details the core arithmetic operations available in NssMPClib for secure multi-party computation. These operations include multiplication, division, matrix multiplication, and truncation protocols implemented for both Arithmetic Secret Sharing (ASS) and Replicated Secret Sharing (RSS) schemes.

For information about the underlying secret sharing schemes, see [Secret Sharing Schemes](/XidianNSS/NssMPClib/3-secret-sharing-schemes). For secure comparison operations, see [Comparison Operations](/XidianNSS/NssMPClib/4.2-comparison-operations). For auxiliary parameter generation and management, see [Auxiliary Parameter System](/XidianNSS/NssMPClib/6-auxiliary-parameter-system).

## Arithmetic Operations Overview

NssMPClib provides two main categories of arithmetic operations based on the secret sharing scheme:

| Operation Type | ASS Implementation | RSS Implementation | Purpose |
| --- | --- | --- | --- |
| Multiplication | `beaver_mul` | `v_mul` | Secure multiplication of two shared values |
| Matrix Multiplication | `secure_matmul` | `v_matmul` | Secure matrix multiplication |
| Division | `secure_div` | Not Available | Secure division using iterative methods |
| Inverse | `secure_inv` | Not Available | Secure multiplicative inverse |
| Truncation | Not Available | `truncate` | Fixed-point precision management |

### Arithmetic Operations Architecture

```mermaid
flowchart TD

ASS_MUL["beaver_mul()"]
ASS_MATMUL["secure_matmul()"]
ASS_DIV["secure_div()"]
ASS_INV["secure_inv()"]
RSS_MUL["v_mul()"]
RSS_MATMUL["v_matmul()"]
RSS_TRUNC["truncate()"]
ASS_TRIPLES["AssMulTriples"]
ASS_MAT_TRIPLES["MatmulTriples"]
RSS_TRIPLES["RssMulTriples"]
RSS_MAT_TRIPLES["RssMatmulTriples"]
DIV_KEY["DivKey"]
TRUNC_PARAM["RssTruncAuxParams"]
ASS_MUL_FILE["arithmetic_secret_sharing/multiplication.py"]
ASS_DIV_FILE["arithmetic_secret_sharing/division.py"]
RSS_MUL_FILE["replicated_secret_sharing/multiplication.py"]
RSS_TRUNC_FILE["replicated_secret_sharing/truncate.py"]

ASS_MUL --> ASS_TRIPLES
ASS_MATMUL --> ASS_MAT_TRIPLES
ASS_DIV --> DIV_KEY
ASS_INV --> DIV_KEY
RSS_MUL --> RSS_TRIPLES
RSS_MATMUL --> RSS_MAT_TRIPLES
RSS_TRUNC --> TRUNC_PARAM
ASS_MUL_FILE --> ASS_MUL
ASS_MUL_FILE --> ASS_MATMUL
ASS_DIV_FILE --> ASS_DIV
ASS_DIV_FILE --> ASS_INV
RSS_MUL_FILE --> RSS_MUL
RSS_MUL_FILE --> RSS_MATMUL
RSS_TRUNC_FILE --> RSS_TRUNC

subgraph subGraph3 ["Implementation Files"]
    ASS_MUL_FILE
    ASS_DIV_FILE
    RSS_MUL_FILE
    RSS_TRUNC_FILE
end

subgraph subGraph2 ["Auxiliary Parameters"]
    ASS_TRIPLES
    ASS_MAT_TRIPLES
    RSS_TRIPLES
    RSS_MAT_TRIPLES
    DIV_KEY
    TRUNC_PARAM
end

subgraph subGraph1 ["RSS Operations (3-Party)"]
    RSS_MUL
    RSS_MATMUL
    RSS_TRUNC
end

subgraph subGraph0 ["ASS Operations (2-Party)"]
    ASS_MUL
    ASS_MATMUL
    ASS_DIV
    ASS_INV
end
```

Sources: [NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/multiplication.py L10-L81](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/multiplication.py#L10-L81)

 [NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py L12-L68](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py#L12-L68)

 [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py L12-L87](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py#L12-L87)

 [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py L12-L35](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py#L12-L35)

## ASS Arithmetic Operations

### Beaver Multiplication

The `beaver_mul` function implements secure multiplication using Beaver triples for 2-party arithmetic secret sharing.

```mermaid
sequenceDiagram
  participant Party 0
  participant Party 1
  participant AssMulTriples

  note over Party 0,Party 1: Input: ASS shares x, y
  Party 0->>AssMulTriples: get_param(AssMulTriples, x.numel())
  Party 1->>AssMulTriples: get_param(AssMulTriples, x.numel())
  note over Party 0,Party 1: Receive: a, b, c (Beaver triple)
  Party 0->>Party 0: e = x - a
  Party 0->>Party 0: f = y - b
  Party 1->>Party 1: e = x - a
  Party 1->>Party 1: f = y - b
  Party 0->>Party 1: exchange e, f
  Party 1->>Party 0: exchange e, f
  note over Party 0,Party 1: common_e, common_f = restore(e, f)
  Party 0->>Party 0: res = party_id * common_e * common_f + a * common_f + common_e * b + c
  Party 1->>Party 1: res = party_id * common_e * common_f + a * common_f + common_e * b + c
  note over Party 0,Party 1: Output: ASS share of x * y
```

The implementation uses the standard Beaver multiplication protocol:

* **Input**: Two ASS shares `x` and `y`
* **Parameters**: Beaver triple `(a, b, c)` where `c = a * b`
* **Protocol**: Compute `e = x - a`, `f = y - b`, reveal `e` and `f`, then compute `xy = ef * party_id + af + eb + c`
* **Output**: ASS share of `x * y`

Sources: [NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/multiplication.py L10-L43](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/multiplication.py#L10-L43)

### Secure Matrix Multiplication

The `secure_matmul` function performs secure matrix multiplication using matrix Beaver triples.

| Parameter | Type | Description |
| --- | --- | --- |
| `x` | `ArithmeticSecretSharing` | First matrix operand |
| `y` | `ArithmeticSecretSharing` | Second matrix operand |
| **Returns** | `ArithmeticSecretSharing` | Result of `x @ y` |

Sources: [NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/multiplication.py L45-L81](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/multiplication.py#L45-L81)

### Secure Division

The `secure_div` function implements division using the Goldschmidt approximate division method.

**Protocol Requirements:**

* Only correct if `y > 0` and `y < 2^(2f)` where `f` is the scale bit
* Uses iterative approximation with auxiliary parameters from `DivKey`

The division protocol works as follows:

1. **Normalization**: Compute `neg_exp2_k` to normalize the divisor
2. **Approximation**: Use iterative method with initial approximation `w = b * (-2) + 2.9142`
3. **Refinement**: Apply error correction with `e0 = -(b * w) + 1` and `e1 = e0 * e0`

Sources: [NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py L12-L42](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py#L12-L42)

## RSS Arithmetic Operations

### Verified Multiplication

The `v_mul` function implements multiplication for 3-party replicated secret sharing with integrity verification.

```mermaid
flowchart TD

INPUT["Input: RSS shares x, y"]
MUL_PREP["mul_with_out_trunc(x, y)"]
GET_TRIPLES["get_param(RssMulTriples)"]
COMPUTE_EF["e = x + a, f = y + b"]
OPEN_EF["open(e, f)"]
VERIFY["check = -c + be + af - e*f"]
CHECK_ZERO["check_zero(res + check)"]
TRUNCATE["truncate(res) if dtype == 'float'"]
OUTPUT["Output: RSS share of x*y"]

INPUT --> MUL_PREP
INPUT --> GET_TRIPLES
MUL_PREP --> COMPUTE_EF
GET_TRIPLES --> COMPUTE_EF
COMPUTE_EF --> OPEN_EF
OPEN_EF --> VERIFY
VERIFY --> CHECK_ZERO
CHECK_ZERO --> TRUNCATE
TRUNCATE --> OUTPUT
```

The verified multiplication protocol includes:

* **Multiplication**: Standard RSS multiplication without truncation
* **Verification**: Uses MAC-based integrity check with `check_zero`
* **Truncation**: Automatic truncation for floating-point operations

Sources: [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py L12-L46](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py#L12-L46)

### Verified Matrix Multiplication

The `v_matmul` function performs secure matrix multiplication with verification for RSS.

**Key Features:**

* Uses `RssMatmulTriples` for matrix-specific Beaver triples
* Implements shape-aware parameter retrieval
* Includes MAC verification for integrity

Sources: [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py L49-L87](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py#L49-L87)

### Truncation

The `truncate` function implements the ABY3 truncation protocol for fixed-point arithmetic precision management.

### Truncation Protocol Flow

```mermaid
flowchart TD

SHARE["Input RSS share"]
CHECK_SCALE["scale == 1?"]
GET_PARAM["get_param(RssTruncAuxParams)"]
COMPUTE_DELTA["δ_share = share - r"]
OPEN_DELTA["δ = open(δ_share)"]
TRUNC_DELTA["δ_trunc = δ // scale"]
RESULT["result = r_hat + δ_trunc"]
RETURN_DIRECT["return share"]

SHARE --> CHECK_SCALE
CHECK_SCALE --> RETURN_DIRECT
CHECK_SCALE --> GET_PARAM
GET_PARAM --> COMPUTE_DELTA
COMPUTE_DELTA --> OPEN_DELTA
OPEN_DELTA --> TRUNC_DELTA
TRUNC_DELTA --> RESULT
```

**Protocol Parameters:**

* `r`: Random value shared among parties
* `r_hat`: `r` divided by scale factor
* **Security**: Masks the true value during truncation

Sources: [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py L12-L35](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py#L12-L35)

## Parameter Requirements

### Beaver Triples

Both ASS and RSS multiplication operations require precomputed Beaver triples:

| Scheme | Scalar Multiplication | Matrix Multiplication |
| --- | --- | --- |
| ASS | `AssMulTriples` | `MatmulTriples` |
| RSS | `RssMulTriples` | `RssMatmulTriples` |

### Division Parameters

ASS division operations require `DivKey` parameters containing:

* `sigma_key`: For range evaluation
* `neg_exp2_key`: For normalization lookup tables

### Truncation Parameters

RSS truncation requires `RssTruncAuxParams` containing:

* `r`: Random masking value
* `r_hat`: Pre-truncated random value

Sources: [NssMPC/crypto/aux_parameter/truncation_keys/rss_trunc_aux_param.py L11-L85](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/aux_parameter/truncation_keys/rss_trunc_aux_param.py#L11-L85)

## Implementation Details

### Type Handling

All arithmetic operations handle both integer and floating-point data types:

* **Integer Operations**: Direct computation without truncation
* **Floating-Point Operations**: Automatic truncation applied for precision management

### Shape Compatibility

Operations support broadcasting and shape compatibility:

* **Scalar-Tensor**: Automatic expansion of smaller operand
* **Matrix Operations**: Shape validation and parameter sizing based on input dimensions

### Error Handling

RSS operations include integrity verification:

* **MAC Verification**: `check_zero` function validates computation correctness
* **Range Validation**: Division operations validate input ranges

Sources: [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py L12-L87](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py#L12-L87)

 [NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/multiplication.py L10-L81](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/multiplication.py#L10-L81)

 [NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py L12-L68](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py#L12-L68)