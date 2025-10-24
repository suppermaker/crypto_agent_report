# CKKS Usage and Examples

> **Relevant source files**
> * [algorithms/ckks/precision_example.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py)

## Purpose and Scope

This document provides practical guidance on using the CKKS (Cheon-Kim-Kim-Song) homomorphic encryption scheme implementation. It covers parameter configuration, key generation, encoding/encryption workflows, homomorphic operations, rescaling mechanics, and level management through the demonstration in [algorithms/ckks/precision_example.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py)

For details on the CKKS core implementation and underlying algorithms, see [CKKS Core Implementation](/pfsongzw/HE/3.1-ckks-core-implementation). For information on the arithmetic backends and distribution sampling used by CKKS, see [CKKS Arithmetic Layer](/pfsongzw/HE/3.3-ckks-arithmetic-layer) and [CKKS Distribution Sampling](/pfsongzw/HE/3.4-ckks-distribution-sampling).

**Sources:** [algorithms/ckks/precision_example.py L1-L124](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L1-L124)

## Parameter Configuration

CKKS requires several cryptographic parameters that determine security, precision, and computational capacity. The parameters are configured before initializing the `CKKSScheme`:

| Parameter | Variable | Description | Example Value |
| --- | --- | --- | --- |
| Ring Dimension | `M` | Total ring dimension (N = M/2 slots) | `2^3 = 8` |
| Scale | `scale` | Precision scaling factor (typically power of 2) | `2^9 = 512` |
| Modulus Levels | `level` | Number of modulus levels available for computation | `3` |
| Base Modulus | `q0` | Smallest modulus in the chain | `2^4 = 16` |
| Total Modulus | `P` | Product of all moduli: `scale^level * q0` | `512^3 * 16` |
| Hamming Weight | `h` | Sparsity of secret key | `2` |

The relationship between these parameters is critical:

```
P = scale^level * q0
```

Each homomorphic multiplication consumes one level. The `scale` parameter determines the precision of encoded values, while `level` determines how many multiplications can be performed before the ciphertext modulus becomes too small.

**Sources:** [algorithms/ckks/precision_example.py L16-L31](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L16-L31)

### Parameter Selection Flow

```mermaid
flowchart TD

Start["Start Parameter Selection"]
SetLogM["Set logM (ring dimension exponent)"]
SetLogP["Set logp (scale exponent)"]
SetLogQ["Set logq (base modulus exponent)"]
SetLevel["Set level (computation depth)"]
CalcM["Calculate M = 2^logM"]
CalcScale["Calculate scale = 2^logp"]
CalcQ0["Calculate q0 = 2^logq"]
CalcP["Calculate P = scale^level * q0"]
InitScheme["Initialize CKKSScheme(M, h, scale, P, level, q0)"]
Note1["N = M/2 slots available"]
Note2["Higher scale = more precision"]
Note3["Higher level = more multiplications"]

    Start --> SetLogM
    SetLogM --> SetLogP
    SetLogP --> SetLogQ
    SetLogQ --> SetLevel
    SetLevel --> CalcM
    CalcM --> CalcScale
    CalcScale --> CalcQ0
    CalcQ0 --> CalcP
    CalcP --> InitScheme
    CalcM --> Note1
    CalcScale --> Note2
    SetLevel --> Note3
```

**Sources:** [algorithms/ckks/precision_example.py L16-L31](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L16-L31)

## Initialization and Key Generation

The CKKS workflow begins with creating a `CKKSScheme` encoder object and generating cryptographic keys:

```
# From precision_example.py
encoder = CKKSScheme(M=M, h=h, scale=scale, P=P, level=level, q0=q0, arithmetic64=arithmetic64)
secret = encoder.keyGen(sparce_ternary)
```

The `arithmetic64` flag determines whether to use the 64-bit optimized backend (`True`) or arbitrary precision backend (`False`). The `sparce_ternary` parameter controls whether the secret key is generated as a sparse ternary (limited Hamming weight) or uniform ternary distribution.

**Sources:** [algorithms/ckks/precision_example.py

6](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L6-L6)

 [algorithms/ckks/precision_example.py

24](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L24-L24)

 [algorithms/ckks/precision_example.py L47-L48](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L47-L48)

### Key Generation Code Entities

```mermaid
flowchart TD

App["precision_example.py"]
CKKSClass["CKKSScheme class"]
KeyGenMethod["keyGen(sparce_ternary) method"]
DistModule["distributions.py / distributions64.py"]
SecretKey["secret key (polynomial)"]
Note1["Returns sparse/uniform ternarypolynomial based on flag"]

    App -->|Initialize| CKKSClass
    App -->|Call| KeyGenMethod
    KeyGenMethod -->|Sample from| DistModule
    KeyGenMethod -->|Returns| SecretKey
    KeyGenMethod -->|Returns| Note1
```

**Sources:** [algorithms/ckks/precision_example.py L47-L48](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L47-L48)

## Encoding and Encryption Workflow

CKKS operates on vectors of complex numbers. The workflow involves two stages: encoding (converting complex vectors to polynomials) and encryption (adding cryptographic security).

### Encode-Encrypt Pipeline

[ERROR_PROCESSING_ELEMENT: PRE]

**Sources:** [algorithms/ckks/precision_example.py L37-L58](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L37-L58)

The `encode()` method returns two values:

* **m**: The encoded polynomial (plaintext)
* **nu**: A parameter related to the encoding scale

The `encrypt()` method takes these values and produces a ciphertext object with additional structure for level management.

**Sources:** [algorithms/ckks/precision_example.py L55-L58](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L55-L58)

## Homomorphic Operations

CKKS supports three primary homomorphic operations on encrypted data:

### 1. Ciphertext Addition (Cadd)

Addition operates directly on ciphertexts without consuming levels:

```
cadd = encoder.Cadd(c0, c1)
madd = encoder.decrypt(cadd, secret)
zadd = encoder.decode(madd, scale)
# Result: z0 + z1 = [3.0, 3.5]
```

**Sources:** [algorithms/ckks/precision_example.py L62-L68](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L62-L68)

### 2. Plaintext Multiplication (Cmul_cte)

Multiplying a ciphertext by a plaintext polynomial is more efficient than ciphertext-ciphertext multiplication:

```
cmul_cte = encoder.Cmul_cte(c0, m1)
cmul_cte = encoder.reScale(cmul_cte)  # Rescaling required
mmul_cte = encoder.decrypt(cmul_cte, secret)
zmul_cte = encoder.decode(mmul_cte, scale)
# Result: z0 * z1 = [2.0, 3.0]
```

Note the required `reScale()` operation after multiplication.

**Sources:** [algorithms/ckks/precision_example.py L71-L78](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L71-L78)

### 3. Ciphertext Multiplication (Cmul)

Full ciphertext-ciphertext multiplication:

```
cmul = encoder.Cmul(c0, c1)
cmulRescale = encoder.reScale(cmul)  # Rescaling required
mmulRescale = encoder.decrypt(cmulRescale, secret)
zmulRescale = encoder.decode(mmulRescale, scale)
# Result: z0 * z1 = [2.0, 3.0]
```

**Sources:** [algorithms/ckks/precision_example.py L81-L87](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L81-L87)

### Homomorphic Operation Code Mapping

```mermaid
flowchart TD

CmulFunc["Cmul(c0, c1)"]
ReScale2["reScale(result)"]
CmulDesc["Consumes one levelFull homomorphic multiplication"]
CmulCteFunc["Cmul_cte(c, m)"]
ReScale1["reScale(result)"]
CmulCteDesc["Consumes one levelMore efficient than Cmul"]
CaddFunc["Cadd(c0, c1)"]
CaddDesc["No rescaling neededSame level preserved"]

    ReScale2 --> CmulDesc
    ReScale1 --> CmulCteDesc
subgraph Ciphertext_Multiplication ["Ciphertext Multiplication"]
end

subgraph Plaintext_Multiplication ["Plaintext Multiplication"]
    CmulDesc
    CmulCteDesc
end

subgraph Addition_Operations ["Addition Operations"]
    CmulFunc
    ReScale2
    CmulCteFunc
    ReScale1
    CaddFunc
    CaddDesc
    CmulFunc --> ReScale2
    CmulCteFunc --> ReScale1
    CaddFunc --> CaddDesc
end
```

**Sources:** [algorithms/ckks/precision_example.py L62-L87](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L62-L87)

## Rescaling and Level Management

CKKS multiplication increases the ciphertext modulus by approximately `scale`. To maintain precision and prevent overflow, the `reScale()` operation divides the ciphertext by `scale` and reduces the level by 1.

### Level Consumption Model

Each ciphertext tracks its current level. Operations affect levels as follows:

| Operation | Level Change | Requires Rescaling |
| --- | --- | --- |
| `Cadd(c0, c1)` | No change (must be same level) | No |
| `Cmul_cte(c, m)` | No change initially | Yes (after multiplication) |
| `Cmul(c0, c1)` | No change initially | Yes (after multiplication) |
| `reScale(c)` | Decreases by 1 | N/A (this IS rescaling) |

### Multi-Level Operation Example

The demonstration shows operations across multiple levels:

```
# Level L: Original ciphertexts c0, c1
cmul = encoder.Cmul(c0, c1)           # Still at level L
cmulRescale = encoder.reScale(cmul)   # Now at level L-1

# Can add ciphertexts at same level
cadd2 = encoder.Cadd(c0, cmulRescale) # ERROR if c0 not also at L-1

# Can multiply across levels
cmul2 = encoder.Cmul(c0, cmulRescale)     # At level L-1
cmulRescale2 = encoder.reScale(cmul2)     # Now at level L-2
```

**Sources:** [algorithms/ckks/precision_example.py L90-L108](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L90-L108)

### Level Management Flow

```mermaid
flowchart TD

L3["Level 3: c0, c1Modulus = scale³ * q0"]
Mul1["Cmul(c0, c1)"]
RS1["reScale()"]
L2["Level 2: cmulRescaleModulus = scale² * q0"]
Add1["Cadd(c0, cmulRescale)ERROR: Different levels"]
Mul2["Cmul(c0, cmulRescale)"]
RS2["reScale()"]
L1["Level 1: cmulRescale2Modulus = scale * q0"]
Mul3["Cmul(cmulRescale, cmulRescale)"]
RS3["reScale()"]
L0["Level 0: cmulRescale3Modulus = q0"]
NoMore["No more multiplications possible"]

    L3 --> Mul1
    Mul1 --> RS1
    RS1 --> L2
    L2 --> Add1
    L2 --> Mul2
    Mul2 --> RS2
    RS2 --> L1
    L1 --> Mul3
    Mul3 --> RS3
    RS3 --> L0
    L0 --> NoMore
```

**Sources:** [algorithms/ckks/precision_example.py L90-L118](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L90-L118)

## Decryption and Decoding Workflow

Recovering plaintext values from ciphertexts is a two-stage process, mirroring the encryption workflow:

### Decrypt-Decode Pipeline

[ERROR_PROCESSING_ELEMENT: PRE]

**Sources:** [algorithms/ckks/precision_example.py L64-L68](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L64-L68)

The `decode()` method returns complex numbers (due to the DFT-based encoding), but the demonstration uses only real values and rounds them for comparison:

```
def realRounding(c):
    res = [0]*(len(c))
    for i in range(len(c)):
        res[i] = np.round(float(mp.re(c[i])), roundCS)
    return res
```

**Sources:** [algorithms/ckks/precision_example.py L40-L44](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L40-L44)

## Complete Example Walkthrough

The [precision_example.py](https://github.com/pfsongzw/HE/blob/114f87de/precision_example.py)

 demonstrates a complete CKKS computation workflow with verification:

### 1. Setup and Input Vectors

```
# Input vectors
z0 = [1., 1.5]
z1 = [2., 2.]
```

**Sources:** [algorithms/ckks/precision_example.py L37-L38](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L37-L38)

### 2. Addition Verification

```
# Expected: [3.0, 3.5]
cadd = encoder.Cadd(c0, c1)
madd = encoder.decrypt(cadd, secret)
zadd = encoder.decode(madd, scale)
zaddreal = realRounding(zadd)
# Output: 3.0 =? 3.0   ,   3.5 =? 3.5
```

**Sources:** [algorithms/ckks/precision_example.py L62-L68](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L62-L68)

### 3. Plaintext Multiplication Verification

```
# Expected: [2.0, 3.0]
cmul_cte = encoder.Cmul_cte(c0, m1)
cmul_cte = encoder.reScale(cmul_cte)
mmul_cte = encoder.decrypt(cmul_cte, secret)
zmul_cte = encoder.decode(mmul_cte, scale)
zmulReal_cte = realRounding(zmul_cte)
# Output: 2.0 =? 2.0   ,   3.0 =? 3.0
```

**Sources:** [algorithms/ckks/precision_example.py L71-L78](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L71-L78)

### 4. Ciphertext Multiplication Verification

```
# Expected: [2.0, 3.0]
cmul = encoder.Cmul(c0, c1)
cmulRescale = encoder.reScale(cmul)
mmulRescale = encoder.decrypt(cmulRescale, secret)
zmulRescale = encoder.decode(mmulRescale, scale)
zmulReScaleReal = realRounding(zmulRescale)
# Output: 2.0 =? 2.0   ,   3.0 =? 3.0
```

**Sources:** [algorithms/ckks/precision_example.py L81-L87](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L81-L87)

### 5. Mixed-Level Addition

```
# Expected: [3.0, 4.5] = z0 + (z0 * z1)
cadd2 = encoder.Cadd(c0, cmulRescale)  # Requires c0 at same level
maddRescale2 = encoder.decrypt(cadd2, secret)
zaddRescale2 = encoder.decode(maddRescale2, scale)
zaddReScaleReal2 = realRounding(zaddRescale2)
# Output: 3.0 =? 3.0   ,   4.5 =? 4.5
```

**Sources:** [algorithms/ckks/precision_example.py L90-L95](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L90-L95)

### 6. Nested Multiplication (Second Level)

```
# Expected: [2.0, 4.5] = z0 * (z0 * z1)
cmul2 = encoder.Cmul(c0, cmulRescale)
cmulRescale2 = encoder.reScale(cmul2)
mmulRescale2 = encoder.decrypt(cmulRescale2, secret)
zmulRescale2 = encoder.decode(mmulRescale2, scale)
zmulReScaleReal2 = realRounding(zmulRescale2)
# Output: 2.0 =? 2.0   ,   4.5 =? 4.5
```

**Sources:** [algorithms/ckks/precision_example.py L99-L108](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L99-L108)

### 7. Nested Multiplication (Third Level)

```
# Expected: [4.0, 9.0] = (z0 * z1) * (z0 * z1)
cmul3 = encoder.Cmul(cmulRescale, cmulRescale)
cmulRescale3 = encoder.reScale(cmul3)
mmulRescale3 = encoder.decrypt(cmulRescale3, secret)
zmulRescale3 = encoder.decode(mmulRescale3, scale)
zmulReScaleReal3 = realRounding(zmulRescale3)
# Output: 4.0 =? 4.0   ,   9.0 =? 9.0
```

**Sources:** [algorithms/ckks/precision_example.py L111-L118](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L111-L118)

### Complete Operation Dependency Graph

```mermaid
flowchart TD

Input1["z0 = [1.0, 1.5]Encode → m0Encrypt → c0"]
Input2["z1 = [2.0, 2.0]Encode → m1Encrypt → c1"]
Add["Cadd(c0, c1)Result: [3.0, 3.5]Level 3"]
MulPlain["Cmul_cte(c0, m1)+ reScaleResult: [2.0, 3.0]Level 2"]
Mul1["Cmul(c0, c1)+ reScaleResult: [2.0, 3.0]Level 2"]
AddMixed["Cadd(c0, cmulRescale)Result: [3.0, 4.5]Level 2"]
Mul2["Cmul(c0, cmulRescale)+ reScaleResult: [2.0, 4.5]Level 1"]
Mul3["Cmul(cmulRescale, cmulRescale)+ reScaleResult: [4.0, 9.0]Level 0"]

    Input1 --> Add
    Input2 --> Add
    Input1 --> MulPlain
    Input2 --> MulPlain
    Input1 --> Mul1
    Input2 --> Mul1
    Input1 --> AddMixed
    Mul1 --> AddMixed
    Input1 --> Mul2
    Mul1 --> Mul2
    Mul1 --> Mul3
```

**Sources:** [algorithms/ckks/precision_example.py L62-L118](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L62-L118)

## Command-Line Usage

The demonstration script accepts command-line arguments for parameter tuning:

```
python precision_example.py [logM] [logp] [logq]
```

* **logM**: Log₂ of ring dimension M (default: 3)
* **logp**: Log₂ of scale (default: 9)
* **logq**: Log₂ of base modulus q0 (default: 4)

If no arguments are provided, defaults are used with level fixed at 3.

**Sources:** [algorithms/ckks/precision_example.py L16-L23](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L16-L23)

## Precision and Accuracy Considerations

The demonstration uses a rounding parameter `roundCS = 2` to round results to 2 decimal places for comparison. The actual precision depends on:

1. **Scale magnitude**: Higher scale = more precision but larger ciphertexts
2. **Number of operations**: Each multiplication introduces noise
3. **Level consumption**: Running out of levels terminates computation
4. **Arithmetic backend**: `arithmetic64=False` uses arbitrary precision via `mpmath`, while `arithmetic64=True` uses 64-bit floating point

The script outputs the approximate bits of precision for the input values:

```
print("Approx Bits:", np.log2(z1[1]*scale))
```

With `scale=512` and `z1[1]=2.0`, this gives approximately 10 bits of precision per value.

**Sources:** [algorithms/ckks/precision_example.py

26](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L26-L26)

 [algorithms/ckks/precision_example.py

53](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L53-L53)

## Key Method Reference

| Method | Purpose | Inputs | Outputs | Notes |
| --- | --- | --- | --- | --- |
| `CKKSScheme(...)` | Initialize encoder | M, h, scale, P, level, q0, arithmetic64 | CKKSScheme object | Constructor |
| `keyGen(sparse)` | Generate secret key | sparse_ternary flag | Secret key polynomial | Uses distribution sampling |
| `encode(z, scale)` | Encode vector | Complex vector, scale | (m, nu) tuple | Applies DFT |
| `encrypt(m, nu)` | Encrypt plaintext | Encoded message, parameter | Ciphertext object | Adds noise |
| `Cadd(c0, c1)` | Add ciphertexts | Two ciphertexts | Ciphertext | No level change |
| `Cmul_cte(c, m)` | Multiply by plaintext | Ciphertext, plaintext | Ciphertext | Requires rescaling |
| `Cmul(c0, c1)` | Multiply ciphertexts | Two ciphertexts | Ciphertext | Requires rescaling |
| `reScale(c)` | Rescale ciphertext | Ciphertext | Ciphertext | Decreases level by 1 |
| `decrypt(c, sk)` | Decrypt ciphertext | Ciphertext, secret key | Polynomial | Removes noise |
| `decode(m, scale)` | Decode polynomial | Polynomial, scale | Complex vector | Applies inverse DFT |

**Sources:** [algorithms/ckks/precision_example.py L47-L118](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/ckks/precision_example.py#L47-L118)