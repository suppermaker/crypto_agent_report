# ElGamal

> **Relevant source files**
> * [algorithms/lightphe/cryptosystems/ElGamal.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py)
> * [algorithms/lightphe/models/Homomorphic.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py)

## Purpose and Scope

This page documents the ElGamal cryptosystem implementation in LightPHE, which provides **dual-mode homomorphic encryption**: regular ElGamal (multiplicative homomorphism) and exponential ElGamal (additive homomorphism). The implementation supports encryption, decryption, homomorphic operations, and re-encryption for semantic security.

For the elliptic curve variant of ElGamal, see [Elliptic Curve ElGamal](/pfsongzw/1213/4.3-elliptic-curve-elgamal). For general information about homomorphic encryption interfaces, see [Homomorphic Interface](/pfsongzw/1213/3.2-homomorphic-interface).

**Sources:** [algorithms/lightphe/cryptosystems/ElGamal.py L16-L21](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L16-L21)

---

## Overview

The `ElGamal` class implements the ElGamal cryptosystem with two distinct operational modes controlled by the `exponential` parameter:

| Mode | Homomorphic Property | Use Case |
| --- | --- | --- |
| **Regular ElGamal** (`exponential=False`) | Multiplicative: `E(m1) × E(m2) = E(m1 × m2)` | Computing products on encrypted data |
| **Exponential ElGamal** (`exponential=True`) | Additive: `E(m1) ⊕ E(m2) = E(m1 + m2)` | Computing sums on encrypted data |

The exponential variant uses `g^m` during encryption instead of `m` directly, enabling additive homomorphism at the cost of requiring discrete logarithm problem (DLP) solving during decryption.

**Sources:** [algorithms/lightphe/cryptosystems/ElGamal.py L16-L35](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L16-L35)

---

## Class Structure and Inheritance

```mermaid
classDiagram
    class Homomorphic {
        «abstract»
        +dict keys
        +int plaintext_modulo
        +int ciphertext_modulo
        +generate_keys(key_size)
        +encrypt(plaintext, random_key)
        +decrypt(ciphertext)
        +add(ciphertext1, ciphertext2)
        +multiply(ciphertext1, ciphertext2)
        +reencrypt(ciphertext)
    }
    class ElGamal {
        +bool exponential
        +dict keys
        +int plaintext_modulo
        +int ciphertext_modulo
        +init(keys, exponential, key_size)
        +generate_keys(key_size)
        +generate_random_key()
        +encrypt(plaintext, random_key)
        +decrypt(ciphertext)
        +multiply(ciphertext1, ciphertext2)
        +add(ciphertext1, ciphertext2)
        +multiply_by_contant(ciphertext, constant)
        +reencrypt(ciphertext)
    }
    Homomorphic -- ElGamal
```

The `ElGamal` class extends the `Homomorphic` abstract base class, implementing all required methods. The `exponential` attribute determines which homomorphic operations are enabled.

**Sources:** [algorithms/lightphe/cryptosystems/ElGamal.py

16](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L16-L16)

 [algorithms/lightphe/models/Homomorphic.py L11-L58](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L11-L58)

---

## Key Structure

ElGamal uses asymmetric keys with the following structure:

```mermaid
flowchart TD

subgraph keys ["keys"]
end

subgraph private_key ["private_key"]
end

subgraph public_key ["public_key"]
end

X["x: secret exponent"]
Y["y = g^x mod p"]
P["p: prime modulus"]
G["g: generator"]

    X --> Y
    P --> G
    P --> Y
```

| Component | Type | Description |
| --- | --- | --- |
| `p` | Public | Prime modulus defining the cyclic group |
| `g` | Public | Generator element, chosen as random value in [2, √p] |
| `y` | Public | `y = g^x mod p`, derived from private key |
| `x` | Private | Secret exponent in range [1, p-2] |

Both `plaintext_modulo` and `ciphertext_modulo` are set to `p`, meaning all operations occur modulo the prime `p`.

**Sources:** [algorithms/lightphe/cryptosystems/ElGamal.py L34-L35](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L34-L35)

 [algorithms/lightphe/cryptosystems/ElGamal.py L63-L70](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L63-L70)

---

## Key Generation

The key generation process creates cryptographically secure parameters:

```mermaid
sequenceDiagram
  participant Client
  participant ElGamal
  participant sympy
  participant random

  Client->ElGamal: generate_keys(key_size)
  ElGamal->sympy: randprime(100, 2^(key_size/2)-1)
  sympy-->ElGamal: p (prime modulus)
  ElGamal->random: randint(2, sqrt(p))
  random-->ElGamal: g (generator)
  ElGamal->random: randint(1, p-2)
  random-->ElGamal: x (private key)
  ElGamal-->Client: compute y = pow(g, x, p)
```

The implementation uses:

* `sympy.randprime()` to generate a prime `p` with size approximately `key_size/2` bits
* `random.randint()` to select generator `g` from [2, √p]
* `random.randint()` to select private key `x` from [1, p-2]
* Modular exponentiation `pow(g, x, p)` to compute public key component `y`

Default key size is 1024 bits if not specified during initialization.

**Sources:** [algorithms/lightphe/cryptosystems/ElGamal.py L37-L71](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L37-L71)

---

## Encryption Process

ElGamal encryption produces a ciphertext tuple `(c1, c2)` using a one-time random key:

```mermaid
flowchart TD

subgraph Exponential_Mode_exponentialTrue ["Exponential Mode (exponential=True)"]
end

subgraph Regular_Mode_exponentialFalse ["Regular Mode (exponential=False)"]
end

E1["plaintext m"]
EC2["c2 = g^m × y^r mod p"]
EK1["random key r"]
EC1["c1 = g^r mod p"]
R1["plaintext m"]
RC2["c2 = m × y^r mod p"]
RK1["random key r"]
RC1["c1 = g^r mod p"]

    E1 --> EC2
    EK1 --> EC1
    EK1 --> EC2
    R1 --> RC2
    RK1 --> RC1
    RK1 --> RC2
```

### Encryption Algorithm

**Regular ElGamal:**

* `c1 = g^r mod p`
* `c2 = m × y^r mod p`

**Exponential ElGamal:**

* `c1 = g^r mod p`
* `c2 = g^m × y^r mod p`

The `random_key` parameter `r` must be freshly generated for each encryption to ensure semantic security. If not provided, `generate_random_key()` creates a random value in [1, p-1].

### Plaintext Normalization

If the plaintext exceeds the modulus `p`, it is automatically reduced via modulo operation [algorithms/lightphe/cryptosystems/ElGamal.py L96-L101](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L96-L101)

:

```
if plaintext > p:
    plaintext = plaintext % p
```

**Sources:** [algorithms/lightphe/cryptosystems/ElGamal.py L82-L109](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L82-L109)

 [algorithms/lightphe/cryptosystems/ElGamal.py L73-L80](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L73-L80)

---

## Decryption Process

Decryption differs significantly between the two modes:

```mermaid
flowchart TD

Start["ciphertext (c1, c2)"]
Compute["m' = c2 × c1^(-x) mod p"]
CheckMode["exponential mode?"]
ReturnRegular["return m'"]
SolveDLP["Solve DLP: find m where g^m = m'"]
LoopCheck["g^m == m'?"]
Increment["m = m + 1"]
ReturnExp["return m"]
Error["Error: m > p"]

    Start --> Compute
    Compute --> CheckMode
    CheckMode --> ReturnRegular
    CheckMode --> SolveDLP
    SolveDLP --> LoopCheck
    LoopCheck --> Increment
    LoopCheck --> ReturnExp
    Increment --> LoopCheck
    LoopCheck --> Error
```

### Regular Mode Decryption

The plaintext is directly recovered:

```
m = c2 × c1^(-x) mod p
```

This computation is efficient using modular arithmetic [algorithms/lightphe/cryptosystems/ElGamal.py L125-L128](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L125-L128)

### Exponential Mode Decryption

The decryption computes `m' = g^m mod p`, then solves the discrete logarithm problem to find `m`:

```
m' = c2 × c1^(-x) mod p = g^m
Find m such that g^m = m'
```

The implementation uses **brute force search** [algorithms/lightphe/cryptosystems/ElGamal.py L130-L138](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L130-L138)

 iterating through values of `m` until `g^m mod p == m'`. This limits exponential ElGamal to **small plaintext values** in practice.

**Sources:** [algorithms/lightphe/cryptosystems/ElGamal.py L111-L140](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L111-L140)

---

## Homomorphic Operations

The supported homomorphic operations depend on the operational mode:

### Regular ElGamal: Multiplicative Homomorphism

```mermaid
flowchart TD

C1["E(m1) = (c1₁, c2₁)"]
C2["E(m2) = (c1₂, c2₂)"]
Mult["multiply()"]
Result["E(m1 × m2) = (c1₁×c1₂ mod p, c2₁×c2₂ mod p)"]

    C1 --> Mult
    C2 --> Mult
    Mult --> Result
```

The `multiply()` operation computes:

* `c1 = (c1₁ × c1₂) mod p`
* `c2 = (c2₁ × c2₂) mod p`

Attempting to call `add()` in regular mode raises a `ValueError` [algorithms/lightphe/cryptosystems/ElGamal.py L167-L168](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L167-L168)

**Sources:** [algorithms/lightphe/cryptosystems/ElGamal.py L142-L155](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L142-L155)

### Exponential ElGamal: Additive Homomorphism

```mermaid
flowchart TD

C1["E(m1) = (c1₁, c2₁)"]
C2["E(m2) = (c1₂, c2₂)"]
Add["add()"]
Result["E(m1 + m2) = (c1₁×c1₂ mod p, c2₁×c2₂ mod p)"]

    C1 --> Add
    C2 --> Add
    Add --> Result
```

The `add()` operation computes:

* `c1 = (c1₁ × c1₂) mod p`
* `c2 = (c2₁ × c2₂) mod p`

Note that the **formula is identical** to multiplication, but the semantic meaning is addition due to the exponential encoding. Attempting to call `multiply()` in exponential mode raises a `ValueError` [algorithms/lightphe/cryptosystems/ElGamal.py L152-L153](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L152-L153)

**Sources:** [algorithms/lightphe/cryptosystems/ElGamal.py L157-L170](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L157-L170)

### Scalar Multiplication (Exponential Mode Only)

Exponential ElGamal supports multiplying an encrypted value by a plaintext constant:

```mermaid
flowchart TD

CT["E(m) = (c1, c2)"]
K["constant k"]
MultConst["multiply_by_contant()"]
Result["E(m × k) = (c1^k mod p, c2^k mod p)"]

    CT --> MultConst
    K --> MultConst
    MultConst --> Result
```

This operation computes `E(m × k)` by raising both ciphertext components to the power of `k`:

* `c1' = c1^k mod p`
* `c2' = c2^k mod p`

If the constant exceeds the modulus, it is automatically reduced [algorithms/lightphe/cryptosystems/ElGamal.py L176-L181](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L176-L181)

Regular ElGamal does not support this operation [algorithms/lightphe/cryptosystems/ElGamal.py L173-L174](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L173-L174)

**Sources:** [algorithms/lightphe/cryptosystems/ElGamal.py L172-L183](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L172-L183)

---

## Re-encryption for Semantic Security

ElGamal supports re-encryption to provide semantic security by generating different ciphertexts for the same plaintext:

```mermaid
flowchart TD

Original["Original ciphertext E(m)"]
Neutral["Encrypt neutral element"]
CheckMode["exponential mode?"]
NeutralAdd["neutral = 0"]
NeutralMult["neutral = 1"]
EncryptNeutral["E(neutral)"]
PerformOp["Operation"]
AddOp["E(m) + E(0) = E(m)"]
MultOp["E(m) × E(1) = E(m)"]
NewCiphertext["New ciphertext E(m) with different randomness"]

    Original --> Neutral
    Neutral --> CheckMode
    CheckMode --> NeutralAdd
    CheckMode --> NeutralMult
    NeutralAdd --> EncryptNeutral
    NeutralMult --> EncryptNeutral
    EncryptNeutral --> PerformOp
    PerformOp --> AddOp
    PerformOp --> MultOp
    AddOp --> NewCiphertext
    MultOp --> NewCiphertext
```

The `reencrypt()` method works by:

1. Identifying the neutral element (0 for addition, 1 for multiplication)
2. Encrypting the neutral element with fresh randomness
3. Performing the homomorphic operation with the original ciphertext
4. Returning a new ciphertext that decrypts to the same plaintext

This ensures that multiple encryptions of the same message produce different ciphertexts, preventing attackers from recognizing patterns.

**Sources:** [algorithms/lightphe/cryptosystems/ElGamal.py L185-L207](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L185-L207)

---

## Implementation Details and Constraints

### Plaintext Range Limitations

| Mode | Valid Range | Constraint Reason |
| --- | --- | --- |
| Regular | [0, p-1] | Direct modular arithmetic |
| Exponential | [0, ~1000] | DLP solving during decryption is computationally expensive |

The exponential mode's plaintext range is limited by the brute-force DLP solving approach. For plaintexts larger than a few thousand, decryption becomes impractically slow [algorithms/lightphe/cryptosystems/ElGamal.py L130-L138](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L130-L138)

### Random Key Generation

Each encryption requires a unique random key `r` in [1, p-1]. The implementation generates this via:

```
random.randint(1, p - 1)
```

Reusing random keys across multiple encryptions breaks semantic security and can leak information about the private key.

**Sources:** [algorithms/lightphe/cryptosystems/ElGamal.py L73-L80](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L73-L80)

### Modulo Operations

All arithmetic operations are performed modulo `p`:

* Encryption: `c1, c2` are computed mod `p`
* Decryption: `m'` is computed mod `p`
* Homomorphic operations: results are reduced mod `p`

The modulus `p` is accessible via both `plaintext_modulo` and `ciphertext_modulo` attributes, both set to the same prime value.

**Sources:** [algorithms/lightphe/cryptosystems/ElGamal.py L34-L35](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L34-L35)

### Ciphertext Format

ElGamal ciphertexts are represented as Python tuples `(c1, c2)` where both components are integers. This format is consistent across both operational modes, though the semantic interpretation differs.

**Sources:** [algorithms/lightphe/cryptosystems/ElGamal.py L82-L109](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L82-L109)

---

## Usage Example Patterns

The ElGamal cryptosystem is typically instantiated through the LightPHE facade:

```
# Regular ElGamal (multiplicative)
from lightphe import LightPHE
cs = LightPHE(algorithm_name="ElGamal", key_size=1024)

# Exponential ElGamal (additive)
cs = LightPHE(algorithm_name="ElGamal-Exponential", key_size=1024)
```

The `exponential` parameter is controlled by the algorithm name suffix. Direct instantiation is also possible for advanced use cases requiring custom key management [algorithms/lightphe/cryptosystems/ElGamal.py L22-L35](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L22-L35)

**Sources:** [algorithms/lightphe/cryptosystems/ElGamal.py L16-L35](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L16-L35)