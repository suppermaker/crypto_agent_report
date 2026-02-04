# Damgård-Jurik

> **Relevant source files**
> * [algorithms/lightphe/cryptosystems/DamgardJurik.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/DamgardJurik.py)
> * [algorithms/lightphe/cryptosystems/Paillier.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py)

## Purpose and Scope

This document describes the **Damgård-Jurik** cryptosystem implementation in LightPHE, an additive homomorphic encryption scheme that generalizes the Paillier cryptosystem. The key distinguishing feature is the `s` parameter, which controls the ciphertext modulus `n^(s+1)`. When `s=1`, Damgård-Jurik reduces to standard Paillier encryption.

For details on the Paillier cryptosystem, see [4.4](/pfsongzw/1213/4.4-paillier). For information on how Damgård-Jurik fits into the overall cryptosystem architecture and the Homomorphic interface, see [3.2](/pfsongzw/1213/3.2-homomorphic-interface).

**Sources:** [algorithms/lightphe/cryptosystems/DamgardJurik.py L1-L172](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/DamgardJurik.py#L1-L172)

---

## Overview

The `DamgardJurik` class implements the Damgård-Jurik cryptosystem, which extends Paillier by introducing a parameter `s` that allows encryption into higher-order groups. This generalization provides additional flexibility in the encryption scheme while maintaining additive homomorphic properties.

### Class Structure

```mermaid
classDiagram
    class Homomorphic {
        «abstract»
        +encrypt(plaintext: int) : int
        +decrypt(ciphertext: int) : int
        +add(c1: int, c2: int) : int
        +multiply_by_contant(c: int, k: int) : int
        +reencrypt(ciphertext: int) : int
    }
    class DamgardJurik {
        -keys: dict
        -plaintext_modulo: int
        -ciphertext_modulo: int
        +init(s: int, keys: dict, key_size: int)
        +generate_keys(key_size: int, s: int) : dict
        +generate_random_key() : int
        +encrypt(plaintext: int, random_key: int) : int
        +decrypt(ciphertext: int) : int
        +add(ciphertext1: int, ciphertext2: int) : int
        +multiply_by_contant(ciphertext: int, constant: int) : int
        +reencrypt(ciphertext: int) : int
        +lx(x: int) : int
    }
    class Paillier {
        -keys: dict
        -plaintext_modulo: int
        -ciphertext_modulo: int
        +encrypt(plaintext: int, random_key: int) : int
        +decrypt(ciphertext: int) : int
    }
    Homomorphic -- DamgardJurik : "s=1 special case"
    Homomorphic -- Paillier
    DamgardJurik <|-- Paillier
```

**Relationship to Paillier:** When the `s` parameter is set to 1, Damgård-Jurik produces the same ciphertext modulus as Paillier (`n^2`), making it functionally equivalent to Paillier encryption.

**Sources:** [algorithms/lightphe/cryptosystems/DamgardJurik.py L11-L29](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/DamgardJurik.py#L11-L29)

 [algorithms/lightphe/cryptosystems/Paillier.py L11-L28](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L11-L28)

---

## The 's' Parameter

The `s` parameter is the defining characteristic that distinguishes Damgård-Jurik from Paillier. It controls the order of the cyclic group used for encryption.

### Modulus Calculation

| Parameter | Value | Description |
| --- | --- | --- |
| `plaintext_modulo` | `n` | Maximum plaintext value, where `n = p * q` |
| `ciphertext_modulo` | `n^(s+1)` | Modulus for ciphertext operations |

**When s=1:** `ciphertext_modulo = n^2` (Paillier)
**When s=2:** `ciphertext_modulo = n^3` (Extended Damgård-Jurik)
**When s=3:** `ciphertext_modulo = n^4` (Further extension)

```mermaid
flowchart TD

subgraph Special_Cases ["Special Cases"]
end

subgraph Modulus_Configuration ["Modulus Configuration"]
end

subgraph Initialization ["Initialization"]
end

INIT["DamgardJurik.init()"]
S_PARAM["s parameter"]
N["n = p * q"]
PLAIN["plaintext_modulo = n"]
CIPHER["ciphertext_modulo = n^(s+1)"]
PAILLIER["s=1 → n^2(Paillier mode)"]
EXTENDED["s>1 → n^(s+1)(Extended mode)"]

    INIT --> N
    N --> PLAIN
    N --> CIPHER
    CIPHER --> PAILLIER
    CIPHER --> EXTENDED
```

**Sources:** [algorithms/lightphe/cryptosystems/DamgardJurik.py L18-L29](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/DamgardJurik.py#L18-L29)

 [algorithms/lightphe/cryptosystems/DamgardJurik.py L86-L88](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/DamgardJurik.py#L86-L88)

---

## Key Structure

Damgård-Jurik uses a key structure nearly identical to Paillier, with the addition of the `s` parameter stored in the public key.

### Key Generation Process

```mermaid
flowchart TD

START["generate_keys(key_size, s)"]
GEN_P["Generate prime prandprime(200, 2^(key_size/2) - 1)"]
GEN_Q["Generate prime qrandprime(200, 2^(key_size/2) - 1)"]
CALC_N["Calculate n = p * q"]
CALC_PHI["Calculate φ = (p-1) * (q-1)"]
CALC_G["Calculate g = 1 + n"]
BUILD_KEYS["Build key structure:private_key: {phi}public_key: {g, n, s}"]
RETURN["Return keys"]
```

### Key Structure Table

| Key Component | Location | Description |
| --- | --- | --- |
| `phi` | `keys["private_key"]["phi"]` | Euler's totient: `(p-1) * (q-1)` |
| `g` | `keys["public_key"]["g"]` | Generator: `1 + n` |
| `n` | `keys["public_key"]["n"]` | Modulus: `p * q` |
| `s` | `keys["public_key"]["s"]` | Extension parameter (stored but passed during init) |

**Note:** The generator `g = 1 + n` is a simplification that works for Damgård-Jurik. More general forms exist but are not required for this implementation.

**Sources:** [algorithms/lightphe/cryptosystems/DamgardJurik.py L31-L59](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/DamgardJurik.py#L31-L59)

---

## Encryption and Decryption

### Encryption Algorithm

The encryption process uses a probabilistic approach with a random key to ensure semantic security.

**Encryption Formula:**

```
c = (g^m mod n^(s+1)) * (r^n mod n^(s+1)) mod n^(s+1)
```

Where:

* `m` = plaintext
* `g` = generator (1 + n)
* `r` = random key (co-prime to n)
* `n` = modulus
* `s` = extension parameter

```mermaid
flowchart TD

ENCRYPT_START["encrypt(plaintext, random_key)"]
GET_PARAMS["Get parameters:g, n, s from public key"]
CHECK_R["random_keyprovided?"]
GEN_R["Generate random r:generate_random_key()"]
USE_R["Use provided r"]
CALC_G["Calculate g^plaintext mod n^(s+1)"]
CALC_R["Calculate r^n mod n^(s+1)"]
CALC_C["Calculate c = (g^m * r^n) mod n^(s+1)"]
VALIDATE["Validate gcd(c, modulo) = 1(optional warning)"]
RETURN_C["Return ciphertext c"]
```

**Sources:** [algorithms/lightphe/cryptosystems/DamgardJurik.py L74-L95](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/DamgardJurik.py#L74-L95)

### Random Key Generation

The `generate_random_key()` method produces a random integer `r` such that `gcd(r, n) = 1`. This ensures the encryption is probabilistic and semantically secure.

**Sources:** [algorithms/lightphe/cryptosystems/DamgardJurik.py L61-L72](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/DamgardJurik.py#L61-L72)

### Decryption Algorithm

**Decryption Formula:**

```
m = (L(c^φ mod n^(s+1)) * μ) mod n
```

Where:

* `L(x) = (x - 1) / n` (implemented in the `lx()` method)
* `μ = φ^(-1) mod n` (modular inverse)
* `φ` = Euler's totient

```mermaid
flowchart TD

DECRYPT_START["decrypt(ciphertext)"]
GET_PARAMS["Get parameters:φ from private keyn, s from public key"]
CALC_MU["Calculate μ = φ^(-1) mod n"]
CALC_MODULO["Calculate modulo = n^(s+1)"]
CALC_POW["Calculate c^φ mod n^(s+1)"]
CALC_LX["Calculate L(c^φ) using lx()"]
CALC_M["Calculate m = (L * μ) mod n"]
RETURN_M["Return plaintext m"]
```

**Sources:** [algorithms/lightphe/cryptosystems/DamgardJurik.py L97-L110](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/DamgardJurik.py#L97-L110)

### The lx() Function

The `lx()` function computes the discrete logarithm over the cyclic group:

```
L(x) = (x - 1) / n
```

This is a helper function used during decryption. The implementation uses integer division and asserts that the result is an integer.

**Sources:** [algorithms/lightphe/cryptosystems/DamgardJurik.py L160-L171](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/DamgardJurik.py#L160-L171)

---

## Homomorphic Operations

Damgård-Jurik supports **additive homomorphism**, meaning encrypted values can be added together or multiplied by plaintext constants without decryption.

### Homomorphic Addition

**Property:** `E(m1) ⊕ E(m2) = E(m1 + m2)`

**Operation:** Multiplication of ciphertexts in the ciphertext space

```
c3 = (c1 * c2) mod n^(s+1)
```

```mermaid
flowchart TD

C1["Ciphertext c1E(m1)"]
C2["Ciphertext c2E(m2)"]
ADD["add(c1, c2)"]
MULT["c3 = (c1 * c2) mod n^(s+1)"]
C3["Ciphertext c3E(m1 + m2)"]

    C1 --> ADD
    C2 --> ADD
    ADD --> MULT
    MULT --> C3
```

**Sources:** [algorithms/lightphe/cryptosystems/DamgardJurik.py L112-L126](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/DamgardJurik.py#L112-L126)

### Scalar Multiplication

**Property:** `E(m1) ⊗ k = E(m1 * k)` where `k` is a plaintext constant

**Operation:** Exponentiation of ciphertext by the constant

```
c2 = c1^k mod n^(s+1)
```

```mermaid
flowchart TD

C1["Ciphertext cE(m)"]
K["Plaintext constant k"]
CHECK["k > plaintext_modulo?"]
REDUCE["k = k mod n"]
USE_K["Use k as-is"]
MULT["multiply_by_contant(c, k)"]
POW["c2 = c^k mod n^(s+1)"]
C2["Ciphertext c2E(m * k)"]

    C1 --> MULT
    K --> CHECK
    CHECK --> REDUCE
    REDUCE --> MULT
    MULT --> POW
    POW --> C2
```

**Important:** If the constant exceeds `plaintext_modulo`, it is automatically reduced modulo `n` to ensure correctness. A debug log message is emitted when this occurs.

**Sources:** [algorithms/lightphe/cryptosystems/DamgardJurik.py L128-L146](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/DamgardJurik.py#L128-L146)

---

## Re-encryption

Re-encryption provides **semantic security** by generating multiple valid ciphertexts for the same plaintext. This prevents attackers from determining if two ciphertexts encrypt the same message.

### Re-encryption Strategy

The implementation encrypts the additive identity (0) with a fresh random key, then homomorphically adds it to the original ciphertext:

```
c_new = c_old ⊕ E(0)
```

Since adding 0 doesn't change the plaintext value, `decrypt(c_new) = decrypt(c_old)`, but `c_new ≠ c_old`.

```mermaid
flowchart TD

REENCRYPT_START["reencrypt(ciphertext)"]
NEUTRAL["Set neutral_element = 0"]
ENCRYPT_NEUTRAL["neutral_encrypted = encrypt(0)(with fresh random key)"]
ADD_CIPHER["result = add(ciphertext, neutral_encrypted)"]
RETURN["Return new ciphertext"]
NOTE["New ciphertext decrypts tosame plaintext but hasdifferent ciphertext value"]
```

**Sources:** [algorithms/lightphe/cryptosystems/DamgardJurik.py L148-L158](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/DamgardJurik.py#L148-L158)

---

## Comparison with Paillier

The following table highlights the differences between Damgård-Jurik and Paillier implementations:

| Feature | Paillier | Damgård-Jurik |
| --- | --- | --- |
| **Ciphertext Modulus** | `n^2` (fixed) | `n^(s+1)` (configurable) |
| **s Parameter** | Implicit (s=1) | Explicit in public key |
| **Key Generation** | `generate_keys(key_size)` | `generate_keys(key_size, s)` |
| **Initialization** | `__init__(keys, key_size)` | `__init__(s, keys, key_size)` |
| **Encryption Formula** | `(g^m * r^n) mod n^2` | `(g^m * r^n) mod n^(s+1)` |
| **Decryption Formula** | `(L(c^φ mod n^2) * μ) mod n` | `(L(c^φ mod n^(s+1)) * μ) mod n` |
| **Homomorphic Add** | `(c1 * c2) mod n^2` | `(c1 * c2) mod n^(s+1)` |
| **Scalar Multiply** | `c^k mod n^2` | `c^k mod n^(s+1)` |

**Code Structure Similarity:** Both classes share nearly identical method signatures and logic, differing primarily in the calculation of `ciphertext_modulo` and the presence of the `s` parameter.

**Sources:** [algorithms/lightphe/cryptosystems/DamgardJurik.py L1-L172](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/DamgardJurik.py#L1-L172)

 [algorithms/lightphe/cryptosystems/Paillier.py L1-L161](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L1-L161)

---

## Implementation Details

### Initialization Parameters

The `DamgardJurik.__init__()` method accepts three parameters:

| Parameter | Type | Default | Description |
| --- | --- | --- | --- |
| `s` | `int` | `2` | Extension parameter controlling ciphertext modulus |
| `keys` | `Optional[dict]` | `None` | Pre-generated key pair; if None, generates new keys |
| `key_size` | `Optional[int]` | `None` | Key size in bits; defaults to 1024 if not specified |

**Typical Usage:**

```
# Create with default s=2
dj = DamgardJurik()

# Create with s=1 (equivalent to Paillier)
dj_paillier = DamgardJurik(s=1)

# Create with custom key size
dj_large = DamgardJurik(s=3, key_size=2048)
```

**Sources:** [algorithms/lightphe/cryptosystems/DamgardJurik.py L18-L29](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/DamgardJurik.py#L18-L29)

### Logging and Validation

The implementation includes logging and validation checks:

1. **Random Key Validation:** Ensures `gcd(r, n) = 1` during key generation [algorithms/lightphe/cryptosystems/DamgardJurik.py L61-L72](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/DamgardJurik.py#L61-L72)
2. **Ciphertext GCD Warning:** Logs a warning if `gcd(ciphertext, modulo) ≠ 1` after encryption, though this is informational rather than an error [algorithms/lightphe/cryptosystems/DamgardJurik.py L93-L94](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/DamgardJurik.py#L93-L94)
3. **Constant Overflow Handling:** Automatically reduces large constants modulo `n` during scalar multiplication and logs the adjustment [algorithms/lightphe/cryptosystems/DamgardJurik.py L140-L145](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/DamgardJurik.py#L140-L145)
4. **Integer Division Assertion:** Asserts that the `lx()` function produces an integer result [algorithms/lightphe/cryptosystems/DamgardJurik.py

170](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/DamgardJurik.py#L170-L170)

**Sources:** [algorithms/lightphe/cryptosystems/DamgardJurik.py L1-L172](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/DamgardJurik.py#L1-L172)

---

## Integration with LightPHE

The `DamgardJurik` class integrates into the LightPHE framework through the `Homomorphic` abstract base class:

```mermaid
flowchart TD

subgraph DamgardJurik_Implementation ["DamgardJurik Implementation"]
end

subgraph Homomorphic_Interface ["Homomorphic Interface"]
end

subgraph LightPHE_Facade ["LightPHE Facade"]
end

LIGHTPHE["LightPHE class"]
INIT["init(algorithm_name='Damgard-Jurik', s=2)"]
HOMO["Homomorphic ABC"]
ENCRYPT["encrypt()"]
DECRYPT["decrypt()"]
ADD["add()"]
MULTIPLY["multiply_by_contant()"]
REENCRYPT["reencrypt()"]
DJ["DamgardJurik class"]
DJ_ENCRYPT["encrypt(plaintext, random_key)"]
DJ_DECRYPT["decrypt(ciphertext)"]
DJ_ADD["add(c1, c2)"]
DJ_MULTIPLY["multiply_by_contant(c, k)"]
DJ_REENCRYPT["reencrypt(c)"]

    LIGHTPHE --> INIT
    INIT --> DJ
    HOMO --> ENCRYPT
    HOMO --> DECRYPT
    HOMO --> ADD
    HOMO --> MULTIPLY
    HOMO --> REENCRYPT
    DJ --> DJ
    ENCRYPT --> DJ
    DECRYPT --> DJ
    ADD --> DJ
    MULTIPLY --> DJ
    REENCRYPT --> DJ
    DJ --> HOMO
```

**Algorithm Selection:** Users can instantiate Damgård-Jurik through the LightPHE facade by specifying `algorithm_name="Damgard-Jurik"` or `algorithm_name="DamgardJurik"` (case-insensitive).

**Sources:** [algorithms/lightphe/cryptosystems/DamgardJurik.py

11](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/DamgardJurik.py#L11-L11)