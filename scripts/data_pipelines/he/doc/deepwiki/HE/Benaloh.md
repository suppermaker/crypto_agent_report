# Benaloh

> **Relevant source files**
> * [algorithms/lightphe/cryptosystems/Benaloh.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py)
> * [algorithms/lightphe/models/Homomorphic.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py)

This document describes the Benaloh cryptosystem implementation in LightPHE, explaining its additive homomorphic properties and the critical constraint that necessitates smaller key sizes: decryption requires solving a Discrete Logarithm Problem (DLP). For information about Naccache-Stern (a generalization of Benaloh), see [4.8](/pfsongzw/1213/4.8-naccache-stern). For general homomorphic encryption concepts, see [1](/pfsongzw/1213/1-overview).

## Overview

The Benaloh cryptosystem is an additive homomorphic encryption scheme that supports encrypted addition and scalar multiplication operations. Unlike other cryptosystems in LightPHE that typically use 2048-bit or larger keys, Benaloh requires significantly smaller keys (default ~50 bits) because its decryption algorithm must solve a Discrete Logarithm Problem through exhaustive search.

The implementation is located in [algorithms/lightphe/cryptosystems/Benaloh.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py)

 and implements the `Homomorphic` abstract interface defined in [algorithms/lightphe/models/Homomorphic.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py)

**Sources:** [algorithms/lightphe/cryptosystems/Benaloh.py L1-L204](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L1-L204)

## Discrete Logarithm Problem Constraint

The fundamental limitation of Benaloh is that decryption requires solving `x^m ≡ a (mod n)` for `m` by exhaustively testing values from 0 to `r` (the message space size). This brute-force search is computationally expensive for large message spaces, making it impractical to use large keys or encrypt large messages.

```mermaid
flowchart TD

subgraph Decryption_Process ["Decryption Process"]
end

CIPHER["Ciphertext c"]
COMPUTE["Compute a = c^(φ/r) mod n"]
SEARCH["Exhaustive Search:Find m where x^m = a"]
FOUND["Foundmatch?"]
INCREMENT["m = m + 1"]
PLAINTEXT["Return m"]
ERROR["Throw ValueError"]
NOTE["Note: This O(r) complexitylimits practical key sizes"]

    CIPHER --> COMPUTE
    COMPUTE --> SEARCH
    SEARCH --> FOUND
    FOUND --> PLAINTEXT
    FOUND --> INCREMENT
    INCREMENT --> SEARCH
    FOUND --> ERROR
    SEARCH --> NOTE
```

**Diagram: Benaloh Decryption DLP Solving**

The decryption implementation at [algorithms/lightphe/cryptosystems/Benaloh.py L134-L156](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L134-L156)

 demonstrates this exhaustive search:

```
md = 0
while True:
    if pow(x, md, n) == a:
        break
    md = md + 1
    if md > r:
        raise ValueError(f"Message cannot be restored in [{0}, {n}]")
return md
```

**Sources:** [algorithms/lightphe/cryptosystems/Benaloh.py L134-L156](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L134-L156)

 [algorithms/lightphe/cryptosystems/Benaloh.py L18-L19](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L18-L19)

## Key Structure and Generation

### Key Components

The Benaloh key structure consists of public and private components with specific mathematical constraints:

```mermaid
flowchart TD

subgraph Private_Key_keysprivate_key ["Private Key (keys['private_key'])"]
end

subgraph Public_Key_keyspublic_key ["Public Key (keys['public_key'])"]
end

Y["y: generator"]
R["r: message space size(plaintext modulo)"]
N["n: modulus (p × q)"]
P["p: large prime"]
Q["q: prime < p"]
PHI["φ: (p-1)(q-1)"]
X["x: y^(φ/r) mod n"]

    P --> N
    Q --> N
    P --> PHI
    Q --> PHI
    Y --> X
    PHI --> X
    R --> X
```

**Diagram: Benaloh Key Structure**

**Sources:** [algorithms/lightphe/cryptosystems/Benaloh.py L32-L90](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L32-L90)

### Key Generation Constraints

The `generate_keys` method at [algorithms/lightphe/cryptosystems/Benaloh.py L24-L90](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L24-L90)

 enforces several cryptographic constraints:

| Constraint | Mathematical Requirement | Purpose |
| --- | --- | --- |
| Prime Selection | `p` is prime, `200 < p < 2^key_size``q` is prime, `100 < q < p` | Forms modulus `n = p × q` |
| Parameter r | `r` divides `(p-1)` without remainder | Defines message space [0, r) |
| Coprimality 1 | `gcd(r, (p-1)/r) = 1` | Ensures proper structure |
| Coprimality 2 | `gcd(r, q-1) = 1` | Prevents decryption failures |
| Generator y | `gcd(y, n) = 1` | Random element coprime with n |
| Decryption Guarantee | For all prime factors f of r:`y^(φ/f) mod n ≠ 1` | Ensures unique decryption |

The key generation includes a loop that retries until all constraints are satisfied:

```mermaid
flowchart TD

START["Start Key Generation"]
PICK_P["Pick prime p in [200, 2^key_size]"]
PICK_Q["Pick prime q in [100, p)"]
COMPUTE_N["n = p × q"]
COMPUTE_PHI["φ = (p-1)(q-1)"]
DERIVE_R["r = p - 1while gcd(q-1, r) ≠ 1:  r = r / gcd(q-1, r)"]
CHECK_R["r divides (p-1)?gcd(r, (p-1)/r) = 1?gcd(r, q-1) = 1?"]
PICK_Y["Pick random y in [2, n)"]
CHECK_Y_GCD["gcd(y, n) = 1?"]
CHECK_FACTORS["Check all prime factors f of r:y^(φ/f) mod n ≠ 1"]
CHECK_DECRYPTION["Decryptionguaranteed?"]
COMPUTE_X["x = y^(φ/r) mod n"]
CHECK_X["x ≠ 1?"]
RETURN_KEYS["Return keys"]
```

**Diagram: Benaloh Key Generation Constraints**

**Sources:** [algorithms/lightphe/cryptosystems/Benaloh.py L24-L90](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L24-L90)

## Class Structure and Initialization

The `Benaloh` class extends the `Homomorphic` abstract base class:

```mermaid
classDiagram
    class Homomorphic {
        «abstract»
        +keys: dict
        +plaintext_modulo: int
        +ciphertext_modulo: int
        +generate_keys(key_size, s)
        +generate_random_key()
        +encrypt(plaintext, random_key)
        +decrypt(ciphertext)
        +add(c1, c2)
        +multiply_by_contant(c, constant)
        +reencrypt(ciphertext)
    }
    class Benaloh {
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
    }
    Homomorphic -- Benaloh
```

**Diagram: Benaloh Class Hierarchy**

The constructor at [algorithms/lightphe/cryptosystems/Benaloh.py L12-L22](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L12-L22)

 initializes the moduli:

* `self.plaintext_modulo = keys["public_key"]["r"]` - defines the message space [0, r)
* `self.ciphertext_modulo = keys["public_key"]["n"]` - defines the encryption modulus

**Sources:** [algorithms/lightphe/cryptosystems/Benaloh.py L11-L22](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L11-L22)

 [algorithms/lightphe/models/Homomorphic.py L11-L58](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L11-L58)

## Encryption Process

Encryption uses the formula: **c = (y^m × u^r) mod n**

Where:

* `m` is the plaintext message (must be in [0, r))\n- `y` is the public generator\n- `u` is a random value coprime with `n` (provides semantic security)\n- `r` is the message space size\n- `n` is the modulus\n\n```mermaid\nsequenceDiagram\n    participant Client\n    participant Benaloh\n    participant generate_random_key\n    \n    Client->>Benaloh](https://github.com/pfsongzw/1213/blob/c60864e0/0, r))\n- `y` is the public generator\n- `u` is a random value coprime with `n` (provides semantic security)\n- `r` is the message space size\n- `n` is the modulus\n\n```mermaid\nsequenceDiagram\n    participant Client\n    participant Benaloh\n    participant generate_random_key\n    \n    Client->>Benaloh#LNaN-LNaN)

 includes automatic plaintext normalization if the message exceeds the message space:

```
if plaintext > r:
    plaintext = plaintext % r
    logger.debug(f"Benaloh lets you to encrypt messages in [0, {r=}].")
```

**Sources:** [algorithms/lightphe/cryptosystems/Benaloh.py L103-L132](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L103-L132)

 [algorithms/lightphe/cryptosystems/Benaloh.py L92-L101](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L92-L101)

## Decryption Process

Decryption solves for the plaintext through the following steps:

1. Compute `a = c^(φ/r) mod n`
2. Find `m` by exhaustively testing: `x^m mod n = a` for `m ∈ [0, r]`

The algorithm implementation at [algorithms/lightphe/cryptosystems/Benaloh.py L134-L156](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L134-L156)

 performs the exhaustive search with a safety check that raises `ValueError` if no solution is found within the valid range.

**Time Complexity:** O(r) - Linear in the message space size, which is why `r` must be small.

**Sources:** [algorithms/lightphe/cryptosystems/Benaloh.py L134-L156](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L134-L156)

## Homomorphic Operations

### Additive Homomorphism

Benaloh supports additive homomorphic encryption: **E(m₁) × E(m₂) = E(m₁ + m₂)**

The `add` method at [algorithms/lightphe/cryptosystems/Benaloh.py L158-L170](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L158-L170)

 implements this by multiplying ciphertexts:

```
c₃ = (c₁ × c₂) mod n
```

### Scalar Multiplication

The `multiply_by_contant` method (note: typo in original code) at [algorithms/lightphe/cryptosystems/Benaloh.py L172-L191](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L172-L191)

 implements scalar multiplication: **E(m)^k = E(m × k)**

```
c_result = c^k mod n
```

The constant is automatically normalized to the message space if it exceeds `plaintext_modulo`.

```mermaid
flowchart TD

subgraph Homomorphic_Operations ["Homomorphic Operations"]
end

subgraph Scalar_Multiplication_k__Em__Ek__m ["Scalar Multiplication: k × E(m) = E(k × m)"]
end

subgraph Addition_Em1__Em2__Em1__m2 ["Addition: E(m1) + E(m2) = E(m1 + m2)"]
end

C4["c = E(m)"]
MUL_OP["c_result = c^k mod n"]
K["k: plaintext constant"]
C5["c_result = E(k × m)"]
C1["c1 = E(m1)"]
ADD_OP["c3 = (c1 × c2) mod n"]
C2["c2 = E(m2)"]
C3["c3 = E(m1 + m2)"]
```

**Diagram: Benaloh Homomorphic Operations**

**Sources:** [algorithms/lightphe/cryptosystems/Benaloh.py L158-L191](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L158-L191)

## Re-encryption and Semantic Security

The `reencrypt` method at [algorithms/lightphe/cryptosystems/Benaloh.py L193-L203](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L193-L203)

 provides semantic security by generating a new ciphertext that decrypts to the same plaintext:

1. Encrypt the neutral element (0): `c_neutral = E(0)`
2. Add it to the existing ciphertext: `c_new = c × c_neutral mod n`

Since `E(m) × E(0) = E(m + 0) = E(m)`, the result has the same plaintext but a different ciphertext value due to the new random key used in encrypting 0.

```mermaid
sequenceDiagram
  participant Client
  participant reencrypt
  participant encrypt
  participant add

  Client->reencrypt: reencrypt(ciphertext=c)
  reencrypt->encrypt: encrypt(plaintext=0)
  Note over encrypt: Generates new random key u
  encrypt-->reencrypt: c_neutral
  reencrypt->add: add(c, c_neutral)
  add-->reencrypt: c_new = (c × c_neutral) mod n
  reencrypt-->Client: c_new (same plaintext, different ciphertext)
```

**Diagram: Benaloh Re-encryption Flow**

**Sources:** [algorithms/lightphe/cryptosystems/Benaloh.py L193-L203](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L193-L203)

## Implementation Details and Limitations

### Key Size Recommendations

The default key size in [algorithms/lightphe/cryptosystems/Benaloh.py

39](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L39-L39)

 is capped at 50 bits because:

```
p = sympy.randprime(200, 2**(key_size or 50))
# benaloh requires to solve DLP in decryption, so small key is recommended
```

For comparison, other cryptosystems in LightPHE typically use 2048-bit keys or larger.

### Message Space Constraint

The plaintext message space is [0, r), where `r` is derived from `p-1` during key generation. Messages are automatically normalized via modulo operation if they exceed this range, as shown in [algorithms/lightphe/cryptosystems/Benaloh.py

119-125](https://github.com/pfsongzw/1213/blob/c60864e0/0, r), where `r` is derived from `p-1` during key generation. Messages are automatically normalized via modulo operation if they exceed this range, as shown in [algorithms/lightphe/cryptosystems/Benaloh.py#L119-L125)

### Unsupported Operations

Unlike multiplicative homomorphic schemes, Benaloh does **not** support:

* Homomorphic multiplication of two ciphertexts (the `multiply` method is not implemented)
* XOR operations (the `xor` method is not implemented)

These methods would raise `ValueError` from the base `Homomorphic` class if called, as defined in [algorithms/lightphe/models/Homomorphic.py L39-L45](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L39-L45)

### Random Key Generation

The `generate_random_key` method at [algorithms/lightphe/cryptosystems/Benaloh.py L92-L101](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L92-L101)

 ensures the random value `u` is coprime with `n`:

```
while True:
    u = random.randint(1, n)
    if gcd(u, n) == 1:
        break
return u
```

This coprimality is essential for correct decryption.

**Sources:** [algorithms/lightphe/cryptosystems/Benaloh.py L39-L40](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L39-L40)

 [algorithms/lightphe/cryptosystems/Benaloh.py L119-L125](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L119-L125)

 [algorithms/lightphe/cryptosystems/Benaloh.py L92-L101](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L92-L101)

## Usage Within LightPHE Framework

The Benaloh cryptosystem is integrated into the LightPHE framework and can be accessed through the unified `LightPHE` facade by specifying the algorithm name during initialization:

```
from lightphe import LightPHE

# Initialize with Benaloh
cipher = LightPHE(algorithm_name="Benaloh", key_size=50)

# Encryption and decryption
ciphertext = cipher.encrypt(42)
plaintext = cipher.decrypt(ciphertext)

# Homomorphic addition
c1 = cipher.encrypt(10)
c2 = cipher.encrypt(32)
c3 = c1 + c2  # E(10) + E(32) = E(42)
```

The `Algorithm` enum (referenced in [algorithms/lightphe/models/Homomorphic.py

6](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L6-L6)

) maps the string "Benaloh" to the `Benaloh` class for instantiation by the LightPHE facade.

**Sources:** [algorithms/lightphe/cryptosystems/Benaloh.py L1-L204](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L1-L204)

 [algorithms/lightphe/models/Homomorphic.py L53-L57](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L53-L57)