# Paillier

> **Relevant source files**
> * [algorithms/lightphe/cryptosystems/Paillier.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py)
> * [algorithms/lightphe/models/Homomorphic.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py)

## Purpose and Scope

This page documents the **Paillier cryptosystem** implementation in LightPHE, an additively homomorphic encryption scheme that supports encrypted addition and scalar multiplication operations. The Paillier class implements the `Homomorphic` abstract interface and provides cryptographic operations based on decisional composite residuosity assumptions.

For information about the abstract `Homomorphic` interface that Paillier implements, see [Homomorphic Interface](/pfsongzw/1213/3.2-homomorphic-interface). For the generalized Damgård-Jurik cryptosystem (which reduces to Paillier when `s=1`), see [Damgård-Jurik](/pfsongzw/1213/4.5-damgard-jurik). For the standalone Paillier CLI implementation, see [Standalone Paillier Package](/pfsongzw/1213/6-standalone-paillier-package).

---

## Overview

The `Paillier` class is located at [algorithms/lightphe/cryptosystems/Paillier.py L11-L161](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L11-L161)

 and provides an implementation of the Paillier partially homomorphic encryption scheme. This cryptosystem is **additively homomorphic**, meaning:

* **Homomorphic Addition**: `E(m1) ⊕ E(m2) = E(m1 + m2)`
* **Scalar Multiplication**: `E(m1) ^ k = E(m1 × k)` for plaintext constant `k`

### Key Properties

| Property | Value |
| --- | --- |
| Homomorphic Type | Additive |
| Key Size | Configurable (default: 1024 bits) |
| Plaintext Modulo | `n` (product of two primes) |
| Ciphertext Modulo | `n²` |
| Re-encryption | Supported |
| Semantic Security | Probabilistic (requires random key per encryption) |

**Sources**: [algorithms/lightphe/cryptosystems/Paillier.py L11-L16](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L11-L16)

---

## Class Architecture

```mermaid
classDiagram
    class Homomorphic {
        «abstract»
        +keys: dict
        +plaintext_modulo: int
        +ciphertext_modulo: int
        +generate_keys(key_size) : dict
        +generate_random_key() : int
        +encrypt(plaintext, random_key) : int
        +decrypt(ciphertext) : int
        +add(ciphertext1, ciphertext2) : int
        +multiply_by_contant(ciphertext, constant) : int
        +reencrypt(ciphertext) : int
    }
    class Paillier {
        +keys: dict
        +plaintext_modulo: int
        +ciphertext_modulo: int
        +init(keys, key_size)
        +generate_keys(key_size) : dict
        +generate_random_key() : int
        +encrypt(plaintext, random_key) : int
        +decrypt(ciphertext) : int
        +add(ciphertext1, ciphertext2) : int
        +multiply_by_contant(ciphertext, constant) : int
        +reencrypt(ciphertext) : int
        -lx(x) : int
    }
    Homomorphic -- Paillier
```

**Diagram**: Paillier class hierarchy and method implementation

The `Paillier` class implements all abstract methods from `Homomorphic` and adds a private helper method `lx()` for logarithm calculation over cyclic groups.

**Sources**: [algorithms/lightphe/cryptosystems/Paillier.py L11-L161](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L11-L161)

 [algorithms/lightphe/models/Homomorphic.py L11-L58](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L11-L58)

---

## Initialization

The constructor accepts either pre-generated keys or generates new keys automatically:

```
def __init__(self, keys: Optional[dict] = None, key_size: Optional[int] = None)
```

**Initialization Flow**:

```mermaid
flowchart TD

A["Paillier.init"]
B["keys provided?"]
C["Use provided keys"]
D["generate_keys(key_size or 1024)"]
E["Calculate n from keys"]
F["Set plaintext_modulo = n"]
G["Set ciphertext_modulo = n²"]
H["Initialization Complete"]

    A --> B
    B --> C
    B --> D
    D --> E
    C --> E
    E --> F
    E --> G
    F --> H
    G --> H
```

**Diagram**: Paillier initialization process

After initialization, the instance stores:

* `self.keys`: Dictionary containing private and public keys
* `self.plaintext_modulo`: Maximum plaintext value (`n`)
* `self.ciphertext_modulo`: Modulus for ciphertext operations (`n²`)

**Sources**: [algorithms/lightphe/cryptosystems/Paillier.py L18-L28](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L18-L28)

---

## Key Generation

The `generate_keys()` method creates a public-private key pair using the following cryptographic parameters:

```mermaid
flowchart TD

A["generate_keys(key_size)"]
B["Generate prime psympy.randprime(200, 2^(key_size/2)-1)"]
C["Generate prime qsympy.randprime(200, 2^(key_size/2)-1)"]
D["Calculate n = p × q"]
E["Calculate φ = (p-1) × (q-1)"]
F["Set g = 1 + n"]
G["Build keys dict"]
H["Return keys"]

    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
    D --> F
    E --> G
    F --> G
    G --> H
```

**Diagram**: Paillier key generation flow

### Key Structure

The returned `keys` dictionary has the following structure:

```
keys = {
    "public_key": {
        "g": 1 + n,      # Generator (simplified form)
        "n": p * q       # Modulus
    },
    "private_key": {
        "phi": (p-1)*(q-1)  # Euler's totient function
    }
}
```

| Key Component | Location | Purpose |
| --- | --- | --- |
| `p`, `q` | Not stored (computed temporarily) | Prime factors of `n` |
| `n` | `keys["public_key"]["n"]` | Modulus for plaintext space |
| `g` | `keys["public_key"]["g"]` | Generator (always `1 + n`) |
| `φ(n)` | `keys["private_key"]["phi"]` | Euler's totient, used in decryption |

**Implementation Notes**:

* Both primes `p` and `q` are generated in the range `[200, 2^(key_size/2)-1]`
* The generator `g` is simplified to `1 + n` (instead of a random value) for computational efficiency
* Prime factors `p` and `q` are not stored in the keys dictionary after computing `n` and `φ`

**Sources**: [algorithms/lightphe/cryptosystems/Paillier.py L30-L56](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L30-L56)

---

## Encryption

The encryption operation converts a plaintext integer to a ciphertext using probabilistic encryption:

```
def encrypt(self, plaintext: int, random_key: Optional[int] = None) -> int
```

### Encryption Formula

```
E(m) = (g^m × r^n) mod n²
```

Where:

* `m` = plaintext message
* `g` = generator (public key component)
* `r` = random key (co-prime to `n`)
* `n` = modulus (public key component)

### Random Key Generation

The `generate_random_key()` method generates a one-time random value that is co-prime to `n`:

```mermaid
flowchart TD

A["generate_random_key()"]
B["r = random.randint(0, n)"]
C["gcd(r, n) == 1?"]
D["Return r"]

    A --> B
    B --> C
    C --> B
    C --> D
```

**Diagram**: Random key generation with co-primality check

**Critical Requirement**: The encryption method asserts that `gcd(r, n) == 1` at [algorithms/lightphe/cryptosystems/Paillier.py

84](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L84-L84)

 If a custom random key is provided, it must satisfy this constraint.

### Encryption Flow

```mermaid
sequenceDiagram
  participant Client
  participant Paillier
  participant generate_random_key

  Client->Paillier: encrypt(plaintext, random_key=None)
  Paillier->generate_random_key: Request new random key
  generate_random_key-->Paillier: Return r (co-prime to n)
  Paillier-->Client: Assert gcd(random_key, n) == 1
```

**Diagram**: Encryption sequence with random key handling

**Sources**: [algorithms/lightphe/cryptosystems/Paillier.py L58-L85](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L58-L85)

---

## Decryption

The decryption operation recovers the plaintext from a ciphertext using the private key:

```
def decrypt(self, ciphertext: int) -> int
```

### Decryption Formula

```
D(c) = (L(c^φ mod n²) × μ) mod n
```

Where:

* `c` = ciphertext
* `φ` = Euler's totient `(p-1)(q-1)` (private key)
* `μ` = modular inverse of `φ` with respect to `n`
* `L(x)` = `(x-1)/n` (logarithm over cyclic group)

### The L-Function

The helper method `lx()` computes the logarithm function `L(x) = (x-1)/n`:

```mermaid
flowchart TD

A["lx(x)"]
B["Calculate y = (x - 1) // n"]
C["Assert y is integer"]
D["Return int(y)"]

    A --> B
    B --> C
    C --> D
```

**Diagram**: L-function calculation for decryption

This function is critical for extracting the discrete logarithm during decryption and includes an assertion to verify the result is an integer [algorithms/lightphe/cryptosystems/Paillier.py

159](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L159-L159)

### Decryption Process

```mermaid
flowchart TD

A["decrypt(ciphertext)"]
B["Get φ from private_key"]
C["Get n from public_key"]
D["Calculate μ = φ^-1 mod n"]
E["Calculate c^φ mod n²"]
F["Apply L-function: L(c^φ mod n²)"]
G["Multiply: L_result × μ"]
H["Reduce mod n"]
I["Return plaintext"]

    A --> B
    A --> C
    B --> D
    C --> E
    E --> F
    D --> G
    F --> G
    G --> H
    H --> I
```

**Diagram**: Decryption computation flow

**Sources**: [algorithms/lightphe/cryptosystems/Paillier.py L87-L100](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L87-L100)

 [algorithms/lightphe/cryptosystems/Paillier.py L149-L160](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L149-L160)

---

## Homomorphic Operations

### Additive Homomorphism

The `add()` method performs homomorphic addition by multiplying two ciphertexts:

```
def add(self, ciphertext1: int, ciphertext2: int) -> int
```

**Mathematical Property**:

```
E(m1) × E(m2) mod n² = E(m1 + m2)
```

```mermaid
flowchart TD

A["E(m1)"]
C["Multiply"]
B["E(m2)"]
D["Reduce mod n²"]
E["E(m1 + m2)"]

    A --> C
    B --> C
    C --> D
    D --> E
```

**Diagram**: Homomorphic addition operation

The implementation is straightforward: `(ciphertext1 * ciphertext2) % (n * n)` [algorithms/lightphe/cryptosystems/Paillier.py

113](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L113-L113)

**Sources**: [algorithms/lightphe/cryptosystems/Paillier.py L101-L113](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L101-L113)

### Scalar Multiplication

The `multiply_by_contant()` method multiplies an encrypted value by a plaintext constant:

```
def multiply_by_contant(self, ciphertext: int, constant: int) -> int
```

**Mathematical Property**:

```
E(m)^k mod n² = E(m × k)
```

```mermaid
flowchart TD

A["multiply_by_contant(ciphertext, constant)"]
B["constant > plaintext_modulo?"]
C["Reduce constant mod n"]
D["Use constant as-is"]
E["Log warning about reduction"]
F["Calculate ciphertext^constant mod n²"]
G["Return result"]

    A --> B
    B --> C
    B --> D
    C --> E
    E --> F
    D --> F
    F --> G
```

**Diagram**: Scalar multiplication with modulo handling

**Important Behavior**: If the constant exceeds the plaintext modulo `n`, it is automatically reduced modulo `n` and a debug log is emitted [algorithms/lightphe/cryptosystems/Paillier.py L128-L133](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L128-L133)

**Sources**: [algorithms/lightphe/cryptosystems/Paillier.py L115-L135](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L115-L135)

---

## Re-encryption

The `reencrypt()` method generates a different ciphertext for the same plaintext, providing semantic security:

```
def reencrypt(self, ciphertext: int) -> int
```

### Re-encryption Strategy

Paillier re-encryption works by adding a neutral element (encrypted zero) to the existing ciphertext:

```mermaid
flowchart TD

A["reencrypt(ciphertext)"]
B["Encrypt neutral element (0)"]
C["E(0) with new random key"]
D["add(ciphertext, E(0))"]
E["Return new ciphertext"]

    A --> B
    B --> C
    C --> D
    D --> E
```

**Diagram**: Re-encryption using neutral element addition

**Mathematical Justification**:

```
E(m) × E(0) = E(m + 0) = E(m)
```

Since each encryption uses a different random key `r`, the resulting ciphertext has a different value but decrypts to the same plaintext. This provides probabilistic semantic security.

**Sources**: [algorithms/lightphe/cryptosystems/Paillier.py L137-L147](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L137-L147)

---

## Summary of Operations

| Operation | Method | Formula | Modulus |
| --- | --- | --- | --- |
| Key Generation | `generate_keys(key_size)` | `n = p×q`, `φ = (p-1)(q-1)`, `g = 1+n` | N/A |
| Encryption | `encrypt(plaintext, random_key)` | `(g^m × r^n) mod n²` | `n²` |
| Decryption | `decrypt(ciphertext)` | `(L(c^φ mod n²) × μ) mod n` | `n` |
| Homomorphic Add | `add(c1, c2)` | `(c1 × c2) mod n²` | `n²` |
| Scalar Multiply | `multiply_by_contant(c, k)` | `c^k mod n²` | `n²` |
| Re-encryption | `reencrypt(c)` | `add(c, E(0))` | `n²` |

---

## Usage Example

```
# Initialize with random keys (1024-bit)
paillier = Paillier(key_size=1024)

# Encrypt two values
c1 = paillier.encrypt(plaintext=15)
c2 = paillier.encrypt(plaintext=25)

# Homomorphic addition: E(15) + E(25) = E(40)
c3 = paillier.add(c1, c2)
result = paillier.decrypt(c3)  # Returns 40

# Scalar multiplication: E(15) × 3 = E(45)
c4 = paillier.multiply_by_contant(c1, constant=3)
result2 = paillier.decrypt(c4)  # Returns 45

# Re-encrypt for semantic security
c1_new = paillier.reencrypt(c1)
# c1_new != c1, but both decrypt to 15
```

**Sources**: [algorithms/lightphe/cryptosystems/Paillier.py L11-L161](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L11-L161)

---

## Implementation Details

### Computational Complexity

| Operation | Time Complexity | Notes |
| --- | --- | --- |
| Key Generation | O(key_size²) | Prime generation dominates |
| Encryption | O(log n) | Two modular exponentiations |
| Decryption | O(log n) | One modular exponentiation + modular inverse |
| Homomorphic Add | O(1) | Simple multiplication mod n² |
| Scalar Multiply | O(log k) | Modular exponentiation with constant |

### Security Considerations

1. **Random Key Requirement**: Each encryption must use a unique random key `r` co-prime to `n` to ensure semantic security [algorithms/lightphe/cryptosystems/Paillier.py L58-L69](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L58-L69)
2. **Plaintext Range**: Valid plaintexts are in the range `[0, n-1]`. Values outside this range are reduced modulo `n` [algorithms/lightphe/cryptosystems/Paillier.py L128-L133](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L128-L133)
3. **Key Size**: The default 1024-bit key size provides approximately 80 bits of security. For production use, consider 2048-bit or larger keys
4. **Re-encryption**: Use `reencrypt()` to randomize ciphertexts before sharing to prevent ciphertext comparison attacks [algorithms/lightphe/cryptosystems/Paillier.py L137-L147](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L137-L147)

### Logging

The module uses the LightPHE logger for debugging:

```
logger = Logger(module="lightphe/cryptosystems/Paillier.py")
```

Debug logs are emitted when constants are reduced during scalar multiplication [algorithms/lightphe/cryptosystems/Paillier.py L130-L133](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L130-L133)

**Sources**: [algorithms/lightphe/cryptosystems/Paillier.py

8](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L8-L8)

 [algorithms/lightphe/cryptosystems/Paillier.py L130-L133](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L130-L133)