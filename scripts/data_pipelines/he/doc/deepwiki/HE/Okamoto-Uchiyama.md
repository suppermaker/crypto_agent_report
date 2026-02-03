# Okamoto-Uchiyama

> **Relevant source files**
> * [algorithms/lightphe/cryptosystems/OkamotoUchiyama.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/OkamotoUchiyama.py)
> * [algorithms/lightphe/models/Homomorphic.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py)

## Purpose and Scope

This document describes the Okamoto-Uchiyama cryptosystem implementation in LightPHE. Okamoto-Uchiyama is a partially homomorphic encryption scheme that supports **additive homomorphism** and **re-encryption** for semantic security. The implementation is found in the `OkamotoUchiyama` class which implements the `Homomorphic` interface.

For information about other additive cryptosystems, see [Paillier](/pfsongzw/1213/4.4-paillier), [Damgård-Jurik](/pfsongzw/1213/4.5-damgard-jurik), [Benaloh](/pfsongzw/1213/4.7-benaloh), and [Naccache-Stern](/pfsongzw/1213/4.8-naccache-stern). For the abstract interface all cryptosystems implement, see [Homomorphic Interface](/pfsongzw/1213/3.2-homomorphic-interface).

**Sources:** [algorithms/lightphe/cryptosystems/OkamotoUchiyama.py L1-L180](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/OkamotoUchiyama.py#L1-L180)

---

## Cryptosystem Overview

The Okamoto-Uchiyama cryptosystem is a probabilistic public-key encryption scheme that provides **additive homomorphism**. This means that for two encrypted messages E(m₁) and E(m₂), multiplying the ciphertexts produces the encryption of their sum: E(m₁) × E(m₂) = E(m₁ + m₂).

### Mathematical Foundation

The security of Okamoto-Uchiyama is based on the difficulty of factoring the modulus n = p²q, where p and q are large prime numbers. The cryptosystem uses a generator g that satisfies Fermat's Little Theorem: g^(p-1) ≡ 1 (mod p²).

### Homomorphic Properties

| Operation | Supported | Ciphertext Operation | Result |
| --- | --- | --- | --- |
| Addition | ✓ | c₁ × c₂ mod n | E(m₁ + m₂) |
| Scalar Multiplication | ✓ | c^k mod n | E(m × k) |
| Multiplication | ✗ | Not supported | N/A |
| XOR | ✗ | Not supported | N/A |
| Re-encryption | ✓ | c × E(0) mod n | New ciphertext for same plaintext |

**Sources:** [algorithms/lightphe/cryptosystems/OkamotoUchiyama.py L11-L15](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/OkamotoUchiyama.py#L11-L15)

 [algorithms/lightphe/cryptosystems/OkamotoUchiyama.py L116-L160](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/OkamotoUchiyama.py#L116-L160)

---

## Class Structure

The `OkamotoUchiyama` class implements the `Homomorphic` abstract base class, providing all required methods for integration with the LightPHE framework.

### OkamotoUchiyama Class Hierarchy

```mermaid
classDiagram
    class Homomorphic {
        «abstract»
        +keys: dict
        +plaintext_modulo: int
        +ciphertext_modulo: int
        +generate_keys(key_size)
        +generate_random_key()
        +encrypt(plaintext, random_key)
        +decrypt(ciphertext)
        +add(ciphertext1, ciphertext2)
        +multiply_by_contant(ciphertext, constant)
        +reencrypt(ciphertext)
    }
    class OkamotoUchiyama {
        +keys: dict
        +plaintext_modulo: int
        +ciphertext_modulo: int
        +init(keys, key_size)
        +generate_keys(key_size)
        +generate_random_key()
        +encrypt(plaintext, random_key)
        +decrypt(ciphertext)
        +add(ciphertext1, ciphertext2)
        +multiply_by_contant(ciphertext, constant)
        +reencrypt(ciphertext)
        +lx(x)
    }
    Homomorphic -- OkamotoUchiyama
```

### Constructor Parameters

The `OkamotoUchiyama` constructor accepts optional parameters for key management:

| Parameter | Type | Default | Description |
| --- | --- | --- | --- |
| `keys` | `Optional[dict]` | `None` | Pre-existing key pair (public and private keys) |
| `key_size` | `Optional[int]` | `1024` | Key size in bits when generating new keys |

When `keys` is `None`, the constructor automatically generates a new key pair using the specified `key_size`.

**Sources:** [algorithms/lightphe/cryptosystems/OkamotoUchiyama.py L11-L26](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/OkamotoUchiyama.py#L11-L26)

 [algorithms/lightphe/models/Homomorphic.py L11-L58](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L11-L58)

---

## Key Generation

The key generation process creates both public and private keys based on two large prime numbers.

### Key Generation Process Flow

```mermaid
flowchart TD

Start["generate_keys(key_size)"]
GenP["Generate prime prange: [200, 2^(key_size/2)-1]"]
GenQ["Generate prime qrange: [200, 2^(key_size/2)-1]"]
CalcN["Calculate n = p² × q"]
GenG["Generate random grange: [2, n-1]"]
CheckFermat["Check Fermat'sLittle Theorem:g^(p-1) ≡ 1 (mod p²)?"]
Error["Raise ValueError"]
CalcH["Calculate h = g^n mod n"]
BuildKeys["Build keys dict:public: {n, g, h}private: {p, q}"]
Return["Return keys"]

    Start --> GenP
    GenP --> GenQ
    GenQ --> CalcN
    CalcN --> GenG
    GenG --> CheckFermat
    CheckFermat --> Error
    CheckFermat --> CalcH
    CalcH --> BuildKeys
    BuildKeys --> Return
```

### Key Structure

The generated keys dictionary contains:

**Public Key:**

* `n`: The modulus (n = p²q)
* `g`: The generator
* `h`: Computed as g^n mod n

**Private Key:**

* `p`: First prime number
* `q`: Second prime number

### Fermat's Little Theorem Validation

The generator `g` must satisfy: g^(p-1) ≡ 1 (mod p²)

If this condition is not met, key generation raises a `ValueError` to ensure cryptographic security.

**Sources:** [algorithms/lightphe/cryptosystems/OkamotoUchiyama.py L28-L63](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/OkamotoUchiyama.py#L28-L63)

---

## Encryption Process

Encryption in Okamoto-Uchiyama is probabilistic, requiring a random key for each encryption operation to achieve semantic security.

### Encryption Algorithm

The encryption function implements the formula:

**E(m) = (g^m × h^r) mod n**

Where:

* `m` is the plaintext message
* `r` is a random key in range [1, n-1]
* `g`, `h`, `n` are public key parameters

### Encryption Implementation Details

```mermaid
flowchart TD

Start["encrypt(plaintext, random_key)"]
ExtractKeys["Extract public keys:g, n, h"]
GenRandom["random_keyprovided?"]
CallGenRandom["r = generate_random_key()"]
UseRandom["r = random_key"]
CheckPrivate["Private keyavailable?"]
ValidateRange["plaintext > p?"]
ModPlaintext["plaintext = plaintext % pLog warning"]
Encrypt["ciphertext = (g^plaintext × h^r) mod n"]
Return["Return ciphertext"]

    Start --> ExtractKeys
    ExtractKeys --> GenRandom
    GenRandom --> CallGenRandom
    GenRandom --> UseRandom
    CallGenRandom --> CheckPrivate
    UseRandom --> CheckPrivate
    CheckPrivate --> ValidateRange
    ValidateRange --> ModPlaintext
    ValidateRange --> Encrypt
    CheckPrivate --> Encrypt
    ModPlaintext --> Encrypt
    Encrypt --> Return
```

### Random Key Generation

Each encryption requires a fresh random key to ensure that the same plaintext produces different ciphertexts:

The `generate_random_key()` method returns a random integer in range [1, n-1].

### Plaintext Validation

When the private key is available during encryption, the implementation validates that the plaintext is within the valid range [0, p]. If exceeded, the plaintext is reduced modulo p with a debug warning logged.

**Sources:** [algorithms/lightphe/cryptosystems/OkamotoUchiyama.py L65-L99](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/OkamotoUchiyama.py#L65-L99)

---

## Decryption Process

Decryption uses the private key parameters and the special `lx` function to recover the plaintext from a ciphertext.

### Decryption Algorithm

The decryption formula is:

**m = (L(c^(p-1) mod p²) × L(g^(p-1) mod p²)^(-1)) mod p**

Where L is the logarithm function over a cyclic group.

### Decryption Steps

```mermaid
flowchart TD

Start["decrypt(ciphertext)"]
Extract["Extract keys:p (private), g (public)"]
CalcA["a = lx(ciphertext^(p-1) mod p²)"]
CalcB["b = lx(g^(p-1) mod p²)"]
CalcInverse["b_inv = b^(-1) mod p"]
CalcPlaintext["plaintext = (a × b_inv) mod p"]
Return["Return plaintext"]

    Start --> Extract
    Extract --> CalcA
    CalcA --> CalcB
    CalcB --> CalcInverse
    CalcInverse --> CalcPlaintext
    CalcPlaintext --> Return
```

### The L_x Function

The `lx` function (L subscript x) computes a logarithm over a cyclic group and is essential to the decryption process. It implements:

**L(x) = (x - 1) / p**

The function includes validation to ensure:

1. x ≡ 1 (mod p) - The input must be congruent to 1 modulo p
2. gcd(x, p²) = 1 - The input and p² must be coprime

If either condition fails, a `ValueError` is raised.

**Sources:** [algorithms/lightphe/cryptosystems/OkamotoUchiyama.py L101-L179](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/OkamotoUchiyama.py#L101-L179)

---

## Homomorphic Operations

### Additive Homomorphism

The core homomorphic property of Okamoto-Uchiyama is **additive**: multiplying two ciphertexts produces the encryption of the sum of their plaintexts.

#### Addition Operation

```mermaid
flowchart TD

C1["c₁ = E(m₁)"]
Mult["c₃ = (c₁ × c₂) mod n"]
C2["c₂ = E(m₂)"]
C3["c₃ = E(m₁ + m₂)"]

    C1 --> Mult
    C2 --> Mult
    Mult --> C3
```

The `add` method implements this by performing modular multiplication:

```
result = (ciphertext1 * ciphertext2) % n
```

This operation is performed in modulo n, where n is the public key modulus (n = p²q).

### Scalar Multiplication

Scalar multiplication allows multiplying an encrypted value by a known plaintext constant. This is achieved by raising the ciphertext to the power of the constant.

#### Scalar Multiplication Operation

```mermaid
flowchart TD

C1["c = E(m)"]
Power["c' = c^k mod n"]
K["constant k"]
C2["c' = E(m × k)"]

    C1 --> Power
    K --> Power
    Power --> C2
```

The `multiply_by_contant` method (note the typo in the method name, which is preserved for API consistency) implements:

```
result = ciphertext^constant mod n
```

**Constant Validation:** If the constant exceeds `plaintext_modulo`, it is automatically reduced modulo `plaintext_modulo` with a debug log message.

**Sources:** [algorithms/lightphe/cryptosystems/OkamotoUchiyama.py L116-L148](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/OkamotoUchiyama.py#L116-L148)

---

## Re-encryption

Re-encryption is a critical feature for achieving **semantic security**. It allows generating a new ciphertext for the same plaintext, making it impossible to determine if two ciphertexts encrypt the same value by simply comparing them.

### Re-encryption Process

```mermaid
flowchart TD

Start["reencrypt(ciphertext)"]
EncryptZero["neutral_encrypted = encrypt(0)"]
Add["new_ciphertext = add(ciphertext, neutral_encrypted)"]
Return["Return new_ciphertext"]
Note1["E(0) is encryption ofneutral element for addition"]
Note2["Adding E(0) changes ciphertextbut preserves plaintext"]

    Start --> EncryptZero
    EncryptZero --> Add
    Add --> Return
    Note1 --> EncryptZero
    Note2 --> Add
```

### How Re-encryption Works

The `reencrypt` method leverages the additive homomorphic property:

1. **Encrypt the neutral element:** E(0) is computed with a fresh random key
2. **Add to original ciphertext:** c' = c × E(0) = E(m + 0) = E(m)

The result is a different ciphertext that decrypts to the same plaintext. This works because:

* The neutral element for addition is 0
* E(m) × E(0) = E(m + 0) = E(m)
* Each encryption uses a different random key, so E(0) is different each time

### Use Cases for Re-encryption

Re-encryption is important for:

* **Semantic security:** Preventing ciphertext comparison attacks
* **Privacy preservation:** Making it impossible to track when the same value is encrypted multiple times
* **Data obfuscation:** Changing ciphertext representation without decryption

**Sources:** [algorithms/lightphe/cryptosystems/OkamotoUchiyama.py L150-L160](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/OkamotoUchiyama.py#L150-L160)

---

## Implementation Details

### Modulo Operations

The Okamoto-Uchiyama implementation uses different moduli for different operations:

| Operation Type | Modulus | Code Reference |
| --- | --- | --- |
| Encryption | n (p²q) | `pow(g, plaintext, n) * pow(h, r, n)) % n` |
| Decryption (intermediate) | p² | `pow(ciphertext, p - 1, p * p)` |
| Decryption (final) | p | `(a * pow(b, -1, p)) % p` |
| Addition | n | `(ciphertext1 * ciphertext2) % n` |
| Scalar multiplication | n | `pow(ciphertext, constant, n)` |

### Plaintext and Ciphertext Spaces

The `OkamotoUchiyama` class sets both `plaintext_modulo` and `ciphertext_modulo` to the public key modulus `n`:

* **Plaintext space:** [0, p) - Messages must be less than the prime p
* **Ciphertext space:** [0, n) - Ciphertexts are in modulo n = p²q

When a plaintext exceeds p (and the private key is available), it is automatically reduced modulo p with a debug warning.

### Logger Integration

The implementation uses LightPHE's logging system for debugging:

```
from lightphe.commons.logger import Logger
logger = Logger(module="lightphe/cryptosystems/OkamotoUchiyama.py")
```

Debug messages are logged when:

* Plaintext exceeds the valid range and is reduced modulo p
* Constant in scalar multiplication exceeds the plaintext modulo

For information on enabling debug logging, see [Logging and Debugging](/pfsongzw/1213/7.4-logging-and-debugging).

**Sources:** [algorithms/lightphe/cryptosystems/OkamotoUchiyama.py L1-L180](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/OkamotoUchiyama.py#L1-L180)

---

## Constraints and Limitations

### Key Size Considerations

The default key size is **1024 bits**, which determines the bit length of the modulus n. Larger key sizes provide stronger security but slower performance:

* Minimum practical key size: 1024 bits
* Recommended for high security: 2048 bits or larger

### Plaintext Size Limitation

Unlike some cryptosystems (e.g., Paillier), Okamoto-Uchiyama restricts plaintexts to the range [0, p), where p is one of the private key primes. This is a smaller range than Paillier's [0, n)](https://github.com/pfsongzw/1213/blob/c60864e0/0, p), where p is one of the private key primes. This is a smaller range than Paillier's [0, n)#LNaN-LNaN)

 [algorithms/lightphe/cryptosystems/OkamotoUchiyama.py L40-L63](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/OkamotoUchiyama.py#L40-L63)

 [algorithms/lightphe/cryptosystems/OkamotoUchiyama.py L91-L98](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/OkamotoUchiyama.py#L91-L98)

---

## Usage Example

### Basic Encryption and Decryption

```
from lightphe import LightPHE

# Initialize with Okamoto-Uchiyama
phe = LightPHE(algorithm_name="Okamoto-Uchiyama", key_size=1024)

# Encrypt two values
c1 = phe.encrypt(15)
c2 = phe.encrypt(25)

# Homomorphic addition
c3 = c1 + c2  # E(15) + E(25) = E(40)

# Decrypt
result = phe.decrypt(c3)  # Returns 40
```

### Scalar Multiplication

```
# Encrypt a value
c1 = phe.encrypt(10)

# Multiply by constant
c2 = c1 * 5  # E(10) * 5 = E(50)

# Decrypt
result = phe.decrypt(c2)  # Returns 50
```

### Re-encryption for Semantic Security

```
# Encrypt a value
c1 = phe.encrypt(42)

# Re-encrypt to get different ciphertext
c2 = phe.regenerate_ciphertext(c1)

# Both decrypt to the same value
assert phe.decrypt(c1) == phe.decrypt(c2) == 42

# But ciphertexts are different
assert c1.value != c2.value
```

**Sources:** This section references the general LightPHE usage pattern. See [LightPHE Facade](/pfsongzw/1213/3.1-lightphe-facade) for details on the facade interface.