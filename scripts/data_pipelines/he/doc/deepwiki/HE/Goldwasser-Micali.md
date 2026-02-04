# Goldwasser-Micali

> **Relevant source files**
> * [algorithms/lightphe/cryptosystems/GoldwasserMicali.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/GoldwasserMicali.py)
> * [algorithms/lightphe/models/Homomorphic.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py)

## Purpose and Scope

This document details the Goldwasser-Micali cryptosystem implementation in LightPHE. Goldwasser-Micali is unique among the supported cryptosystems as it provides **XOR homomorphic encryption** rather than additive or multiplicative homomorphism. The system encrypts data bit-by-bit, enabling homomorphic exclusive-or operations on encrypted binary data.

For information about the abstract interface that Goldwasser-Micali implements, see [Homomorphic Interface](/pfsongzw/1213/3.2-homomorphic-interface). For comparison with other cryptosystems and their homomorphic properties, see [Cryptosystems Overview](/pfsongzw/1213/4-cryptosystems).

**Sources:** [algorithms/lightphe/cryptosystems/GoldwasserMicali.py L19-L23](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/GoldwasserMicali.py#L19-L23)

## Algorithm Overview

The Goldwasser-Micali cryptosystem is a probabilistic encryption scheme based on the **quadratic residuosity problem**. Unlike other cryptosystems in LightPHE that operate on integer messages directly, Goldwasser-Micali encrypts each bit of the plaintext separately, producing a ciphertext that is a list of integers with length equal to the number of bits in the plaintext.

### Key Characteristics

| Property | Value |
| --- | --- |
| Homomorphic Type | XOR (Exclusive OR) |
| Ciphertext Format | `List[int]` (one element per bit) |
| Encryption Determinism | Probabilistic (requires random key per bit) |
| Security Basis | Quadratic Residuosity Problem |
| Re-encryption Support | No |

The cryptosystem operates on the principle that distinguishing quadratic residues from non-residues modulo a composite number is computationally hard without knowing the factorization.

**Sources:** [algorithms/lightphe/cryptosystems/GoldwasserMicali.py L19-L23](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/GoldwasserMicali.py#L19-L23)

## Class Structure

```mermaid
flowchart TD

subgraph Key_Structure ["Key Structure"]
end

subgraph GoldwasserMicali_Implementation ["GoldwasserMicali Implementation"]
end

subgraph Abstract_Layer ["Abstract Layer"]
end

HOMO["Homomorphic(ABC)"]
GM["GoldwasserMicali"]
INIT["initkeys, key_size"]
GEN_KEYS["generate_keys→ dict"]
GEN_RANDOM["generate_random_key→ int"]
ENCRYPT["encryptplaintext:int → List[int]"]
DECRYPT["decryptciphertext:List[int] → int"]
XOR["xorc1:List[int], c2:List[int]→ List[int]"]
ADD["addraises ValueError"]
MUL["multiplyraises ValueError"]
PUBKEY["public_key:n (modulus)x (non-residue)"]
PRIVKEY["private_key:p (prime)q (prime)"]

    GM --> INIT
    GM --> ENCRYPT
    GM --> DECRYPT
    GM --> XOR
    GM --> ADD
    GM --> MUL
    KEYS --> PUBKEY
    KEYS --> PRIVKEY
    GM --> HOMO
    INIT --> KEYS
```

**Sources:** [algorithms/lightphe/cryptosystems/GoldwasserMicali.py L19-L196](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/GoldwasserMicali.py#L19-L196)

 [algorithms/lightphe/models/Homomorphic.py L11-L58](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L11-L58)

## Key Generation

The `generate_keys` method creates public and private key pairs based on two large prime numbers and a carefully selected non-residue.

### Key Generation Algorithm

```mermaid
flowchart TD

START["generate_keys(key_size)"]
GEN_P["Generate prime prandprime(200, 2^(key_size/2))"]
GEN_Q["Generate prime qrandprime(200, 2^(key_size/2))"]
CALC_N["Calculate n = p × q"]
FIND_X_START["Find non-residue x"]
RAND_X["Select random x ∈ [1, n-1]"]
CHECK_GCD["gcd(x, n) = 1 ?"]
CHECK_JP["jacobi_symbol(x, p) = -1 ?"]
CHECK_JQ["jacobi_symbol(x, q) = -1 ?"]
STORE_PUB["Store public_key:n, x"]
STORE_PRIV["Store private_key:p, q"]
RETURN["Return keys dict"]
```

### Key Selection Details

The non-residue `x` must satisfy three critical conditions:

1. **Coprimality**: `gcd(x, n) = 1` ensures x is relatively prime to n
2. **Jacobi symbol with p**: `jacobi_symbol(x, p) = -1` ensures x is a non-residue mod p
3. **Jacobi symbol with q**: `jacobi_symbol(x, q) = -1` ensures x is a non-residue mod q

This ensures that `x` is a **quadratic non-residue modulo n** with Jacobi symbol +1, which is essential for the security of the scheme.

**Implementation:**

[algorithms/lightphe/cryptosystems/GoldwasserMicali.py L38-L76](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/GoldwasserMicali.py#L38-L76)

**Sources:** [algorithms/lightphe/cryptosystems/GoldwasserMicali.py L38-L76](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/GoldwasserMicali.py#L38-L76)

## Encryption Process

The encryption process converts the plaintext into binary representation and encrypts each bit separately.

### Bit-by-Bit Encryption

```mermaid
flowchart TD

START["encrypt(plaintext, random_key=None)"]
CONVERT["Convert plaintext to binarym_binary = bin(plaintext)[2:]"]
GET_K["k = len(m_binary)"]
VALIDATE["Validate random_key lengthif provided"]
INIT_C["Initialize c = []"]
LOOP_START["For each bit i in [0, k)"]
GET_BIT["mi = int(m_binary[i])"]
GET_RI["ri = random_key[i] orgenerate_random_key()"]
CALC_CI["ci = (ri² × x^mi) mod n"]
APPEND["c.append(ci)"]
LOOP_END["Next bit"]
RETURN["Return c: List[int]"]

    START --> CONVERT
```

### Encryption Formula

For each bit `mi` in the binary representation:

```
ci = (ri² × x^mi) mod n
```

Where:

* `ri` is a random value coprime to `n`
* `x` is the public non-residue
* `mi` is either 0 or 1
* `n` is the public modulus

**Key Properties:**

* If `mi = 0`: `ci = ri² mod n` (a quadratic residue)
* If `mi = 1`: `ci = ri² × x mod n` (a quadratic non-residue, since x is a non-residue)

**Implementation:**

[algorithms/lightphe/cryptosystems/GoldwasserMicali.py L91-L124](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/GoldwasserMicali.py#L91-L124)

**Sources:** [algorithms/lightphe/cryptosystems/GoldwasserMicali.py L91-L124](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/GoldwasserMicali.py#L91-L124)

## Decryption Process

Decryption tests each ciphertext element to determine whether it is a quadratic residue, reconstructing the binary plaintext bit by bit.

### Decryption Algorithm

```mermaid
flowchart TD

START["decrypt(ciphertext: List[int])"]
INIT["Initialize m_binaries = []"]
GET_KEYS["Get p, q from private_key"]
LOOP_START["For each ci in ciphertext"]
MOD_P["xp = ci mod p"]
MOD_Q["xq = ci mod q"]
CHECK_RESIDUE["xp^((p-1)/2) mod p = 1ANDxq^((q-1)/2) mod q = 1"]
APPEND_0["m_binaries.append('0')"]
APPEND_1["m_binaries.append('1')"]
LOOP_END["Next element"]
JOIN["m_binary = ''.join(m_binaries)"]
CONVERT["return int(m_binary, 2)"]

    START --> INIT
    JOIN --> CONVERT
```

### Quadratic Residuosity Test

The decryption uses **Euler's criterion** to test whether each ciphertext element is a quadratic residue:

For a value `ci`:

* Compute `ci^((p-1)/2) mod p` and `ci^((q-1)/2) mod q`
* If both equal 1, then `ci` is a quadratic residue → bit is `0`
* Otherwise, `ci` is a non-residue → bit is `1`

**Implementation:**

[algorithms/lightphe/cryptosystems/GoldwasserMicali.py L126-L154](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/GoldwasserMicali.py#L126-L154)

**Sources:** [algorithms/lightphe/cryptosystems/GoldwasserMicali.py L126-L154](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/GoldwasserMicali.py#L126-L154)

## XOR Homomorphic Operation

The defining feature of Goldwasser-Micali is its support for **homomorphic XOR operations** on encrypted data.

### XOR Operation Mechanics

```mermaid
flowchart TD

subgraph Ciphertext_Domain ["Ciphertext Domain"]
end

subgraph Plaintext_Domain ["Plaintext Domain"]
end

M1["m1"]
M2["m2"]
M_XOR["m1 ⊕ m2"]
C1["E(m1) = [c1_0, c1_1, ..., c1_k]"]
C2["E(m2) = [c2_0, c2_1, ..., c2_k]"]
C_XOR["E(m1) ⊗ E(m2)= [(c1_0×c2_0) mod n,(c1_1×c2_1) mod n, ...]"]

    M1 --> C1
    M2 --> C2
```

### XOR Implementation Details

The `xor` method performs element-wise multiplication of corresponding ciphertext elements:

```
xor(c1, c2)[i] = (c1[i] × c2[i]) mod n
```

**Length Handling:** If the ciphertexts have different lengths (different number of bits), the shorter one is padded with encrypted zeros on the left to match lengths.

| Scenario | Action |
| --- | --- |
| `len(c1) > len(c2)` | Pad c2 with `encrypt(0)[0]` elements |
| `len(c2) > len(c1)` | Pad c1 with `encrypt(0)[0]` elements |
| Equal lengths | Proceed directly |

**Implementation:**

[algorithms/lightphe/cryptosystems/GoldwasserMicali.py L166-L195](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/GoldwasserMicali.py#L166-L195)

**Mathematical Justification:**

For each bit position:

* If `m1_i = 0` and `m2_i = 0`: `c1_i × c2_i = r1² × r2² = (r1×r2)²` → residue → decrypts to 0 ✓
* If `m1_i = 1` and `m2_i = 0`: `c1_i × c2_i = r1²×x × r2² = (r1×r2)²×x` → non-residue → decrypts to 1 ✓
* If `m1_i = 0` and `m2_i = 1`: `c1_i × c2_i = r1² × r2²×x = (r1×r2)²×x` → non-residue → decrypts to 1 ✓
* If `m1_i = 1` and `m2_i = 1`: `c1_i × c2_i = r1²×x × r2²×x = (r1×r2)²×x²` → residue → decrypts to 0 ✓

This matches the XOR truth table: `0⊕0=0`, `0⊕1=1`, `1⊕0=1`, `1⊕1=0`.

**Sources:** [algorithms/lightphe/cryptosystems/GoldwasserMicali.py L166-L195](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/GoldwasserMicali.py#L166-L195)

## Unsupported Operations

Unlike other cryptosystems in LightPHE, Goldwasser-Micali does **not** support additive or multiplicative homomorphic operations.

### Operation Support Matrix

| Operation | Supported | Method Behavior |
| --- | --- | --- |
| `xor(c1, c2)` | ✓ Yes | Returns `List[int]` XOR result |
| `add(c1, c2)` | ✗ No | Raises `ValueError` |
| `multiply(c1, c2)` | ✗ No | Raises `ValueError` |
| `reencrypt(c)` | ✗ No | Raises `ValueError` (inherited from base) |
| `multiply_by_contant(c, k)` | ✗ No | Raises `ValueError` (inherited from base) |

**Implementation:**

[algorithms/lightphe/cryptosystems/GoldwasserMicali.py L156-L164](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/GoldwasserMicali.py#L156-L164)

The `add` and `multiply` methods explicitly raise `ValueError` to prevent misuse:

```
def add(self, ciphertext1: list, ciphertext2: list) -> list:
    raise ValueError(
        "Goldwasser-Micali is not homomorphic with respect to the addition"
    )

def multiply(self, ciphertext1: int, ciphertext2: int) -> int:
    raise ValueError(
        "Goldwasser-Micali is not homomorphic with respect to the multiplication"
    )
```

**Sources:** [algorithms/lightphe/cryptosystems/GoldwasserMicali.py L156-L164](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/GoldwasserMicali.py#L156-L164)

 [algorithms/lightphe/models/Homomorphic.py L34-L51](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L34-L51)

## Implementation Integration

### Initialization and Configuration

The `GoldwasserMicali` class implements the `Homomorphic` interface defined in [algorithms/lightphe/models/Homomorphic.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py)

```mermaid
flowchart TD

subgraph Initialization_Flow ["Initialization Flow"]
end

INIT["GoldwasserMicali.init(keys=None, key_size=None)"]
CHECK_KEYS["keys provided?"]
USE_KEYS["self.keys = keys"]
GEN_KEYS["self.keys = generate_keys(key_size or 100)"]
SET_CIPHER_MOD["self.ciphertext_modulo = keys['public_key']['n']"]
SET_PLAIN_MOD["self.plaintext_modulo = keys['public_key']['n']"]
```

**Default Key Size:** If no key size is specified, the system uses **100 bits** as the default. The comment in the code notes that "key size should be several hundred bits or more" for production use.

**Modulo Configuration:** Both `ciphertext_modulo` and `plaintext_modulo` are set to `n` (the public modulus), though there is a TODO comment indicating uncertainty about the plaintext modulo.

**Implementation:**

[algorithms/lightphe/cryptosystems/GoldwasserMicali.py L25-L36](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/GoldwasserMicali.py#L25-L36)

**Sources:** [algorithms/lightphe/cryptosystems/GoldwasserMicali.py L25-L36](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/GoldwasserMicali.py#L25-L36)

## Random Key Generation

Each bit encryption requires a unique random value that is coprime to the modulus.

### Random Key Selection

The `generate_random_key` method produces a random integer `r` where:

1. `1 ≤ r ≤ n`
2. `gcd(r, n) = 1`

```
def generate_random_key(self) -> int:
    n = self.keys["public_key"]["n"]
    while True:
        r = random.randint(1, n)
        if math.gcd(r, n) == 1:
            break
    return r
```

This random key is critical for the **probabilistic nature** of the encryption. Even encrypting the same bit multiple times produces different ciphertexts due to different random keys.

**Implementation:**

[algorithms/lightphe/cryptosystems/GoldwasserMicali.py L78-L89](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/GoldwasserMicali.py#L78-L89)

**Sources:** [algorithms/lightphe/cryptosystems/GoldwasserMicali.py L78-L89](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/GoldwasserMicali.py#L78-L89)

## Usage Considerations

### Security Parameters

For secure operation, consider the following:

| Parameter | Recommended Value | Rationale |
| --- | --- | --- |
| Key Size | 2048+ bits | Factorization resistance |
| Prime Selection | Random primes > 200 | Prevent small factor attacks |
| Random Keys | Fresh for each bit | Semantic security |

### Ciphertext Expansion

Goldwasser-Micali has significant **ciphertext expansion**:

**Expansion Ratio:**

* Plaintext: `k` bits
* Ciphertext: `k` integers of size `log₂(n)` bits each
* Expansion factor: Approximately `key_size` (e.g., 2048× for 2048-bit keys)

**Example:**

* Plaintext: `42` (6 bits in binary: `101010`)
* Key size: 2048 bits
* Ciphertext: 6 integers, each ~2048 bits = 12,288 bits total
* Expansion: ~2048×

### When to Use Goldwasser-Micali

**Appropriate Use Cases:**

* Binary operations on encrypted data (voting systems, privacy-preserving protocols)
* Applications requiring XOR homomorphism (secure multiparty computation)
* Systems with small plaintext space (flags, boolean values)

**Not Suitable For:**

* Large numeric computations (use Paillier [#4.4](/pfsongzw/1213/4.4-paillier) or Damgård-Jurik [#4.5](/pfsongzw/1213/4.5-damgard-jurik))
* Multiplication operations (use RSA [#4.1](/pfsongzw/1213/4.1-rsa) or ElGamal [#4.2](/pfsongzw/1213/4.2-elgamal))
* Applications sensitive to ciphertext size

**Sources:** [algorithms/lightphe/cryptosystems/GoldwasserMicali.py L1-L196](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/GoldwasserMicali.py#L1-L196)

## Dependencies

The implementation relies on the following modules:

| Dependency | Purpose | Source |
| --- | --- | --- |
| `sympy` | Prime generation (`randprime`), Jacobi symbol computation | External |
| `sympy.jacobi_symbol` | Testing quadratic residuosity during key generation | External |
| `random` | Random number generation for keys and encryption | Built-in |
| `math` | GCD computation for coprimality testing | Built-in |
| `lightphe.models.Homomorphic` | Abstract base class interface | Internal |
| `lightphe.commons.logger` | Debug logging capabilities | Internal |

**Implementation:**

[algorithms/lightphe/cryptosystems/GoldwasserMicali.py L1-L14](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/GoldwasserMicali.py#L1-L14)

**Sources:** [algorithms/lightphe/cryptosystems/GoldwasserMicali.py L1-L14](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/GoldwasserMicali.py#L1-L14)