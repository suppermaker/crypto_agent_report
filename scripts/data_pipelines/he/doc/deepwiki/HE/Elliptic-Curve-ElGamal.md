# Elliptic Curve ElGamal

> **Relevant source files**
> * [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py)
> * [algorithms/lightphe/models/Homomorphic.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py)

## Purpose and Scope

This document describes the **Elliptic Curve ElGamal** cryptosystem implementation in LightPHE, an additively homomorphic encryption scheme based on elliptic curve cryptography. This page covers the implementation details, supported curves, encryption/decryption mechanics, and homomorphic operations specific to the elliptic curve variant.

For the traditional ElGamal implementation (both multiplicative and exponential variants), see [ElGamal](/pfsongzw/1213/4.2-elgamal). For general information about the cryptosystem interface, see [Homomorphic Interface](/pfsongzw/1213/3.2-homomorphic-interface).

**Sources:** [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L1-L193](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L1-L193)

---

## Overview

The `EllipticCurveElGamal` class implements an **additively homomorphic** encryption scheme using elliptic curve operations. Unlike traditional ElGamal which operates in multiplicative groups modulo a prime, this variant leverages elliptic curve point addition to achieve homomorphic properties.

**Key Characteristics:**

* **Homomorphic Property**: Additive (E(m1) + E(m2) = E(m1 + m2))
* **Security Basis**: Elliptic Curve Discrete Logarithm Problem (ECDLP)
* **Decryption Limitation**: Requires solving ECDLP, practical only for small plaintexts
* **Ciphertext Structure**: Tuple of two elliptic curve points (c1, c2)
* **Supported Operations**: Homomorphic addition, scalar multiplication

The implementation supports multiple elliptic curve forms (Weierstrass, Edwards) and named curves (ed25519, ed448, secp256k1) via the `lightecc` library.

**Sources:** [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L16-L23](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L16-L23)

 [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L25-L58](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L25-L58)

---

## Architecture and Dependencies

### Class Structure

```mermaid
flowchart TD

Homomorphic["Homomorphic(Abstract Base Class)"]
EllipticCurveElGamal["EllipticCurveElGamal"]
LightECC["LightECC(lightecc library)"]
EllipticCurvePoint["EllipticCurvePoint(lightecc.interfaces)"]
Logger["Logger(commons.logger)"]
encrypt_method["encrypt(plaintext, random_key)"]
decrypt_method["decrypt(ciphertext)"]
add_method["add(ciphertext1, ciphertext2)"]
multiply_const["multiply_by_contant(ciphertext, constant)"]

    EllipticCurveElGamal --> Homomorphic
    EllipticCurveElGamal --> LightECC
    EllipticCurveElGamal --> EllipticCurvePoint
    EllipticCurveElGamal --> Logger
```

**Diagram: EllipticCurveElGamal Class Architecture**

The `EllipticCurveElGamal` class inherits from the `Homomorphic` abstract base class and delegates elliptic curve operations to the `LightECC` library. All ciphertext components are represented as `EllipticCurvePoint` objects internally, but exposed as tuples of integers for serialization.

**Sources:** [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L6-L13](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L6-L13)

 [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py

16](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L16-L16)

 [algorithms/lightphe/models/Homomorphic.py L11-L58](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L11-L58)

### Constructor Parameters

| Parameter | Type | Description | Default |
| --- | --- | --- | --- |
| `keys` | `Optional[dict]` | Pre-generated key pair (private_key, public_key) | `None` (generates new keys) |
| `key_size` | `Optional[int]` | Key size in bits (equivalent to 1024-bit RSA at 160 bits) | Curve-dependent (e.g., 256 for ed25519) |
| `form` | `Optional[str]` | Elliptic curve form: `'weierstrass'` or `'edwards'` | `'weierstrass'` |
| `curve` | `Optional[str]` | Named curve: `'ed25519'`, `'ed448'`, `'secp256k1'` | Determined by form |

**Sources:** [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L25-L58](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L25-L58)

---

## Key Structure and Generation

### Key Components

```mermaid
flowchart TD

subgraph Key_Generation ["Key Generation"]
end

subgraph Public_Key ["Public Key"]
end

subgraph Private_Key ["Private Key"]
end

ka["ka(scalar integer)"]
Qa["Qa(elliptic curve point)"]
Qa_x["Qa.x"]
Qa_y["Qa.y"]
random_bits["random.getrandbits(key_size)"]
G["G (base point)"]
scalar_mult["G * ka"]

    Qa --> Qa
```

**Diagram: Key Generation Process**

The `generate_keys(key_size)` method creates a key pair following standard elliptic curve key generation:

1. **Private Key (`ka`)**: Random scalar generated using `random.getrandbits(key_size)` [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L72-L75](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L72-L75)
2. **Public Key (`Qa`)**: Elliptic curve point computed as `Qa = G * ka`, where `G` is the base point of the curve [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L80-L82](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L80-L82)

The public key point is stored as a tuple `(x, y)` for serialization, obtained via `Qa.get_point()`.

**Sources:** [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L59-L85](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L59-L85)

### Key Dictionary Structure

```
{
    "private_key": {
        "ka": <integer>  # Private scalar
    },
    "public_key": {
        "Qa": (x, y)     # Public point as tuple
    },
    "curve": <string>,   # Optional: curve name
    "form": <string>     # Optional: curve form
}
```

**Sources:** [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L67-L85](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L67-L85)

 [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L50-L54](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L50-L54)

---

## Encryption Mechanics

### Encryption Process

```mermaid
sequenceDiagram
  participant User
  participant encrypt
  participant ECC
  participant Point

  User->encrypt: encrypt(plaintext, random_key)
  encrypt->Point: Load Qa from keys[#quot;public_key#quot;][#quot;Qa#quot;]
  Point-->encrypt: EllipticCurvePoint(x, y, curve)
  encrypt->ECC: Qa (point object)
  ECC-->encrypt: r = random_key or generate_random_key()
  encrypt->ECC: s = G * plaintext
  ECC-->encrypt: s (point)
  encrypt->ECC: c1 = G * r
  ECC-->encrypt: c1 (point)
  encrypt-->User: c2 = (Qa * r) + s
```

**Diagram: Encryption Sequence**

The `encrypt(plaintext, random_key)` method implements the elliptic curve ElGamal encryption algorithm:

**Mathematical Formulation:**

* **Input**: Plaintext `m` (integer), public key `Qa`, random key `r`
* **Output**: Ciphertext `(c1, c2)` where both are elliptic curve points
* **Computation**:
1. `s = G * m` (encode message as elliptic curve point)
2. `c1 = G * r` (ephemeral public key)
3. `c2 = (Qa * r) + s` (encrypted message)

The random key `r` is generated per encryption using `generate_random_key()` which returns a random integer with bit length matching the curve order [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L87-L94](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L87-L94)

**Sources:** [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L96-L117](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L96-L117)

### Ciphertext Structure

The ciphertext is a tuple of two tuples:

```
ciphertext = (
    (c1_x, c1_y),  # First elliptic curve point
    (c2_x, c2_y)   # Second elliptic curve point
)
```

Each component is serialized using the `get_point()` method which returns the `(x, y)` coordinates as integers [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py

117](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L117-L117)

**Sources:** [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L96-L117](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L96-L117)

---

## Decryption and ECDLP Limitation

### Decryption Process

```mermaid
sequenceDiagram
  participant User
  participant decrypt
  participant Point
  participant ECC

  User->decrypt: decrypt((c1, c2))
  decrypt->Point: Load ka from keys[#quot;private_key#quot;][#quot;ka#quot;]
  decrypt->Point: c1 = EllipticCurvePoint(c1[0], c1[1], curve)
  decrypt->ECC: c2 = EllipticCurvePoint(c2[0], c2[1], curve)
  ECC-->decrypt: s_prime = (-c1 * ka) + c2
  Note over decrypt: s_prime = G * plaintext
  decrypt-->User: plaintext = s_prime / G
  Note over decrypt,ECC: Solves ECDLP:
```

**Diagram: Decryption and ECDLP Solving**

The `decrypt(ciphertext)` method restores the plaintext in two phases:

**Phase 1: Recover Encoded Point**

1. Load private key `ka` from `keys["private_key"]["ka"]` [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py

128](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L128-L128)
2. Reconstruct elliptic curve points from tuple coordinates [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L130-L134](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L130-L134)
3. Compute `s_prime = (-c1 * ka) + c2` [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py

136](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L136-L136)

* This cancels out the random key `r`: `s_prime = G * plaintext`

**Phase 2: Solve ECDLP**
4. Find `plaintext` such that `s_prime = G * plaintext` using point division `s_prime / G` [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py

143](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L143-L143)

**Sources:** [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L119-L143](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L119-L143)

### ECDLP Constraint

The decryption requires solving the **Elliptic Curve Discrete Logarithm Problem (ECDLP)**, which is computationally hard for large plaintexts. The implementation note states:

> "Unluckily, it requires to solve (EC)DLP to restore plaintext in decryption. However it is easy to restore plaintext while plaintext is not very large unsimilar to Benaloh or Naccache-Stern" [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L18-L21](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L18-L21)

This means:

* **Practical for**: Small plaintexts (typically < 2^30)
* **Impractical for**: Large plaintexts requiring extensive brute-force search
* **Comparison**: Unlike Benaloh or Naccache-Stern which require DLP solving during decryption, EC ElGamal's ECDLP is more tractable for typical use cases

**Sources:** [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L16-L23](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L16-L23)

 [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L119-L143](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L119-L143)

---

## Homomorphic Operations

### Additive Homomorphism

```mermaid
flowchart TD

subgraph Homomorphic_Addition ["Homomorphic Addition"]
end

c1["ciphertext1 = (c1_1, c1_2)"]
c2["ciphertext2 = (c2_1, c2_2)"]
c1_1_point["c1_1 as EllipticCurvePoint"]
c1_2_point["c1_2 as EllipticCurvePoint"]
c2_1_point["c2_1 as EllipticCurvePoint"]
c2_2_point["c2_2 as EllipticCurvePoint"]
add_op1["a = c1_1 + c2_1"]
add_op2["b = c1_2 + c2_2"]
result["result = (a.get_point(), b.get_point())"]
property["Property: E(m1) + E(m2) = E(m1 + m2)"]

    c1 --> c1
    c2 --> c2
    result --> property
```

**Diagram: Homomorphic Addition Implementation**

The `add(ciphertext1, ciphertext2)` method implements homomorphic addition by performing point addition on corresponding components of the ciphertexts:

**Algorithm:**

1. Extract point coordinates from both ciphertexts [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L155-L156](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L155-L156)
2. Convert tuples to `EllipticCurvePoint` objects [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L159-L162](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L159-L162)
3. Add corresponding points: `a = c1_1 + c2_1` and `b = c1_2 + c2_2` [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L164-L165](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L164-L165)
4. Convert result back to tuple format [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py

167](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L167-L167)

**Mathematical Correctness:**
If `ciphertext1 = E(m1)` and `ciphertext2 = E(m2)`, then:

* `ciphertext1 + ciphertext2 = ((G*r1, Qa*r1 + G*m1) + (G*r2, Qa*r2 + G*m2))`
* `= (G*(r1+r2), Qa*(r1+r2) + G*(m1+m2))`
* `= E(m1 + m2)` with combined random key `r1+r2`

**Sources:** [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L145-L167](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L145-L167)

### Scalar Multiplication

```mermaid
flowchart TD

subgraph Scalar_Multiplication ["Scalar Multiplication"]
end

input["ciphertext = (P, Q)"]
constant["constant k (integer)"]
P_point["P as EllipticCurvePoint"]
Q_point["Q as EllipticCurvePoint"]
mult1["P_prime = P * k"]
mult2["Q_prime = Q * k"]
output["result = (P_prime.get_point(), Q_prime.get_point())"]
property["Property: k * E(m) = E(k * m)"]

    constant --> mult1
    constant --> mult2
    mult1 --> output
    mult2 --> output
    output --> property
```

**Diagram: Scalar Multiplication Implementation**

The `multiply_by_contant(ciphertext, constant)` method (note the typo in the method name) multiplies an encrypted value by a known plaintext constant:

**Algorithm:**

1. Unpack ciphertext tuple into points P and Q [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py

183](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L183-L183)
2. Convert to `EllipticCurvePoint` objects [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L186-L187](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L186-L187)
3. Perform scalar multiplication: `P_prime = P * constant` and `Q_prime = Q * constant` [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L189-L190](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L189-L190)
4. Return serialized result [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py

192](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L192-L192)

**Mathematical Correctness:**
If `ciphertext = E(m) = (G*r, Qa*r + G*m)`, then:

* `k * E(m) = (k*G*r, k*Qa*r + k*G*m)`
* `= (G*(k*r), Qa*(k*r) + G*(k*m))`
* `= E(k*m)` with random key `k*r`

**Sources:** [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L171-L192](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L171-L192)

---

## Supported Curves and Forms

### Curve Configuration

The implementation supports multiple elliptic curve forms and named curves through the `lightecc` library:

| Curve Form | Supported Curves | Equation Type | Use Cases |
| --- | --- | --- | --- |
| **Edwards** | `ed25519`, `ed448` | `a*x² + y² = 1 + d*x²*y²` | Modern cryptography, fast point operations |
| **Weierstrass** | `secp256k1` | `y² = x³ + a*x + b` | Bitcoin, traditional ECC implementations |

**Default Behavior:**

* If neither `form` nor `curve` is specified, defaults to Weierstrass form [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py

46](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L46-L46)
* If `curve` is specified, it determines the form automatically (e.g., `ed25519` → Edwards)
* Curve and form parameters are stored in the key dictionary for serialization [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L50-L54](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L50-L54)

**Sources:** [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L38-L44](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L38-L44)

 [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L46-L54](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L46-L54)

### Initialization Examples

```
# Example 1: Default Weierstrass form
ec_elgamal_1 = EllipticCurveElGamal()

# Example 2: Specific curve (ed25519)
ec_elgamal_2 = EllipticCurveElGamal(curve='ed25519')

# Example 3: Explicit form specification
ec_elgamal_3 = EllipticCurveElGamal(form='edwards')

# Example 4: Custom key size with secp256k1
ec_elgamal_4 = EllipticCurveElGamal(curve='secp256k1', key_size=256)
```

**Sources:** [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L25-L58](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L25-L58)

---

## Integration with LightPHE

### Instantiation via LightPHE Facade

```mermaid
flowchart TD

User["User Code"]
LightPHE["LightPHE.init()"]
Algorithm["Algorithm.EllipticCurveElGamal"]
Constructor["EllipticCurveElGamal(keys, key_size, form, curve)"]
Instance["cs: EllipticCurveElGamal instance"]
Operations["Operations delegation"]

    User --> LightPHE
    LightPHE --> Algorithm
    Algorithm --> Constructor
    Constructor --> Instance
    LightPHE --> Instance
    Instance --> Operations
```

**Diagram: Integration Flow**

When instantiated through the LightPHE facade:

1. User specifies `algorithm_name='EllipticCurve-ElGamal'`
2. Optional parameters `form` and `curve` can be passed to customize the curve
3. LightPHE delegates all cryptographic operations to the `EllipticCurveElGamal` instance

**Modulo Properties:**

* `plaintext_modulo`: Set to `self.ecc.modulo` (the curve's field modulus) [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py

56](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L56-L56)
* `ciphertext_modulo`: Also set to `self.ecc.modulo` [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py

57](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L57-L57)

These properties are used by the LightPHE facade for input normalization via the `phe_utils` module.

**Sources:** [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L46-L57](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L46-L57)

### Homomorphic Interface Compliance

```mermaid
flowchart TD

Homomorphic["Homomorphic (ABC)"]
Required["Required Methods"]
Optional["Optional Methods"]
NotSupported["Not Supported"]
generate_keys["✓ generate_keys(key_size)"]
generate_random_key["✓ generate_random_key()"]
encrypt["✓ encrypt(plaintext, random_key)"]
decrypt["✓ decrypt(ciphertext)"]
add["✓ add(ciphertext1, ciphertext2)[Additive homomorphism]"]
multiply_by_contant["✓ multiply_by_contant(ciphertext, constant)[Scalar multiplication]"]
multiply["✗ multiply(c1, c2)[Not multiplicatively homomorphic]"]
xor["✗ xor(c1, c2)[Not XOR homomorphic]"]
reencrypt["✗ reencrypt(ciphertext)[Re-encryption not implemented]"]

    Homomorphic --> Required
    Homomorphic --> Optional
    Homomorphic --> NotSupported
    Required --> encrypt
    Required --> decrypt
    Optional --> add
    Optional --> multiply
    NotSupported --> multiply
    NotSupported --> xor
    NotSupported --> reencrypt
```

**Diagram: Homomorphic Interface Implementation Status**

The `EllipticCurveElGamal` class implements the required methods from the `Homomorphic` abstract base class and provides additive homomorphic operations. Methods not implemented will raise `ValueError` when called through the base class default implementations.

**Sources:** [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L16-L193](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L16-L193)

 [algorithms/lightphe/models/Homomorphic.py L11-L58](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L11-L58)

---

## Performance Considerations

### ECDLP Solving Complexity

The primary performance bottleneck is decryption, which requires solving the ECDLP. The complexity depends on:

| Plaintext Range | Decryption Time | Feasibility |
| --- | --- | --- |
| 0 - 2^20 (~1M) | Milliseconds | Highly practical |
| 2^20 - 2^30 (~1B) | Seconds to minutes | Practical for most use cases |
| 2^30 - 2^40 | Minutes to hours | Limited practical use |
| > 2^40 | Computationally infeasible | Not recommended |

The `lightecc` library's point division operation (`s_prime / G`) likely uses optimized algorithms such as Pollard's rho or baby-step giant-step for ECDLP solving.

**Sources:** [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L18-L21](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L18-L21)

 [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L138-L143](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L138-L143)

### Random Key Generation

The `generate_random_key()` method generates a random integer with bit length matching the curve order:

```
return random.getrandbits(self.ecc.n.bit_length())
```

This is called for each encryption operation when no explicit `random_key` is provided, ensuring semantic security through randomization [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L87-L94](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L87-L94)

**Sources:** [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L87-L94](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L87-L94)

---

## Example Usage Patterns

### Basic Encryption/Decryption

```
from lightphe import LightPHE

# Initialize with Ed25519 curve
cipher = LightPHE(
    algorithm_name='EllipticCurve-ElGamal',
    curve='ed25519'
)

# Encrypt a small plaintext
plaintext = 42
ciphertext = cipher.encrypt(plaintext)  # Returns Ciphertext wrapper

# Decrypt
decrypted = cipher.decrypt(ciphertext)
assert decrypted == plaintext
```

### Homomorphic Addition

```
# Encrypt two values
c1 = cipher.encrypt(10)
c2 = cipher.encrypt(20)

# Homomorphic addition
c_sum = c1 + c2  # Operator overloading via Ciphertext wrapper

# Decrypt result
result = cipher.decrypt(c_sum)
assert result == 30  # 10 + 20
```

### Scalar Multiplication

```
# Encrypt a value
c = cipher.encrypt(5)

# Multiply by plaintext constant
c_scaled = c * 7  # Delegates to multiply_by_contant()

# Decrypt
result = cipher.decrypt(c_scaled)
assert result == 35  # 5 * 7
```

**Note:** These examples use the LightPHE facade which wraps ciphertexts in the `Ciphertext` class (see [Data Models](/pfsongzw/1213/3.3-data-models)) for operator overloading support.

**Sources:** [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L1-L193](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L1-L193)

---

## Comparison with Traditional ElGamal

| Aspect | Traditional ElGamal | Elliptic Curve ElGamal |
| --- | --- | --- |
| **Group Structure** | Multiplicative group (mod p) | Elliptic curve point group |
| **Homomorphic Property** | Multiplicative or additive (exponential variant) | Additive |
| **Key Size** | 2048-4096 bits typical | 160-256 bits for equivalent security |
| **Ciphertext Size** | 2 integers (mod p) | 2 elliptic curve points (4 integers) |
| **Decryption** | Direct computation (exponential variant requires DLP) | Requires ECDLP solving |
| **Performance** | Slower operations on large integers | Faster point operations |
| **Security Basis** | DLP in finite field | ECDLP (believed harder) |

For traditional ElGamal implementation details, see [ElGamal](/pfsongzw/1213/4.2-elgamal).

**Sources:** [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L16-L23](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L16-L23)

---

## Summary

The `EllipticCurveElGamal` implementation provides:

* **Additive homomorphic encryption** using elliptic curve cryptography
* **Multiple curve support** (ed25519, ed448, secp256k1) via `lightecc` library
* **Compact keys** (160-256 bits) with strong security guarantees
* **Homomorphic operations**: addition and scalar multiplication
* **ECDLP-based decryption**: Practical for small to moderate plaintexts

The primary limitation is the ECDLP solving requirement during decryption, making this cryptosystem suitable for applications with bounded plaintext spaces (e.g., voting systems, privacy-preserving statistics with limited range values).

**Sources:** [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py L1-L193](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py#L1-L193)