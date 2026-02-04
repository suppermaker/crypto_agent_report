# RSA

> **Relevant source files**
> * [algorithms/lightphe/cryptosystems/RSA.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py)
> * [algorithms/lightphe/models/Homomorphic.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py)

## Purpose and Scope

This document describes the RSA cryptosystem implementation in LightPHE, located at [algorithms/lightphe/cryptosystems/RSA.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py)

 RSA is a **multiplicative partially homomorphic encryption** scheme, meaning encrypted values can be multiplied homomorphically: `E(m1) × E(m2) = E(m1 × m2)`.

The RSA implementation supports **dual-mode operation**: encryption can be performed with either the public key (for secure messaging) or the private key (for digital signatures). This is unique to RSA among the LightPHE cryptosystems.

For information about:

* The abstract interface all cryptosystems implement, see [Homomorphic Interface](/pfsongzw/1213/3.2-homomorphic-interface)
* Other multiplicative cryptosystems, see [ElGamal](/pfsongzw/1213/4.2-elgamal) (regular mode)
* The main LightPHE facade that instantiates RSA, see [LightPHE Facade](/pfsongzw/1213/3.1-lightphe-facade)

---

## Class Structure and Inheritance

The `RSA` class implements the `Homomorphic` abstract base class, providing RSA-specific implementations for encryption, decryption, and multiplicative homomorphic operations.

```mermaid
classDiagram
    class Homomorphic {
        «abstract»
        +keys: dict
        +plaintext_modulo: int
        +ciphertext_modulo: int
        +generate_keys(key_size)
        +generate_random_key()
        +encrypt(plaintext)
        +decrypt(ciphertext)
        +multiply(c1, c2)
        +add(c1, c2)
    }
    class RSA {
        +keys: dict
        +plaintext_modulo: int
        +ciphertext_modulo: int
        +encrypt_with_public: bool
        +init(keys, key_size, encrypt_with_public)
        +generate_keys(key_size)
        +generate_random_key()
        +encrypt(plaintext)
        +decrypt(ciphertext)
        +multiply(ciphertext1, ciphertext2)
    }
    class KeyStructure {
        +public_key: dict
        +private_key: dict
    }
    class PublicKey {
        +n: int
        +e: int
    }
    class PrivateKey {
        +d: int
    }
    Homomorphic -- RSA
    RSA --> KeyStructure
    KeyStructure --> PublicKey
    KeyStructure --> PrivateKey
```

**Sources:** [algorithms/lightphe/cryptosystems/RSA.py L11-L16](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py#L11-L16)

 [algorithms/lightphe/models/Homomorphic.py L11-L58](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L11-L58)

---

## Initialization and Configuration

The `RSA` class constructor accepts three parameters that configure its behavior:

| Parameter | Type | Default | Description |
| --- | --- | --- | --- |
| `keys` | `Optional[dict]` | `None` | Pre-generated key pair. If `None`, generates random keys. |
| `key_size` | `Optional[int]` | `1024` | Key size in bits. Only used if `keys` is `None`. |
| `encrypt_with_public` | `bool` | `True` | Controls dual-mode operation (see below). |

The initialization sets three critical attributes:

```
self.plaintext_modulo = self.keys["public_key"]["n"]
self.ciphertext_modulo = self.keys["public_key"]["n"]
self.encrypt_with_public = encrypt_with_public
```

Both modulos are set to `n` (the RSA modulus), enforcing that plaintext and ciphertext values must be in the range `[0, n-1]`.

**Sources:** [algorithms/lightphe/cryptosystems/RSA.py L17-L33](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py#L17-L33)

---

## Dual-Mode Operation

RSA's unique feature is its **dual-mode operation**, controlled by the `encrypt_with_public` parameter:

```mermaid
flowchart TD

subgraph Mode_2_Digital_Signatures_encrypt_with_publicFalse ["Mode 2: Digital Signatures (encrypt_with_public=False)"]
end

subgraph Mode_1_Secure_Messaging_encrypt_with_publicTrue ["Mode 1: Secure Messaging (encrypt_with_public=True)"]
end

M2["Plaintext m"]
E2["encrypt() uses private key d"]
C2["Ciphertext c = m^d mod n"]
D2["decrypt() uses public key e"]
M2_OUT["Plaintext m = c^e mod n"]
M1["Plaintext m"]
E1["encrypt() uses public key e"]
C1["Ciphertext c = m^e mod n"]
D1["decrypt() uses private key d"]
M1_OUT["Plaintext m = c^d mod n"]

    M2 --> E2
    E2 --> C2
    C2 --> D2
    D2 --> M2
    M1 --> E1
    E1 --> C1
    C1 --> D1
    D1 --> M1
```

### Mode 1: Secure Messaging (Default)

* **Encryption:** Uses public key `e` → `c = m^e mod n`
* **Decryption:** Uses private key `d` → `m = c^d mod n`
* **Use case:** Sending encrypted messages to a recipient who alone can decrypt them

### Mode 2: Digital Signatures

* **Encryption:** Uses private key `d` → `c = m^d mod n`
* **Decryption:** Uses public key `e` → `m = c^e mod n`
* **Use case:** Signing messages where anyone can verify authenticity using the public key

**Sources:** [algorithms/lightphe/cryptosystems/RSA.py L17-L29](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py#L17-L29)

 [algorithms/lightphe/cryptosystems/RSA.py L92-L97](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py#L92-L97)

 [algorithms/lightphe/cryptosystems/RSA.py L116-L121](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py#L116-L121)

---

## Key Generation

The `generate_keys` method creates RSA key pairs using the following algorithm:

```mermaid
flowchart TD

START["generate_keys(key_size)"]
GEN_P["Generate prime p = randprime(200, 2^(key_size/2)-1)"]
GEN_Q["Generate prime q = randprime(200, 2^(key_size/2)-1)"]
CALC_N["Calculate n = p × q"]
CALC_PHI["Calculate φ(n) = (p-1) × (q-1)"]
SEL_E_START["Select random e ∈ [1, φ(n)-1]"]
CHECK_GCD["gcd(e, n) = 1?"]
SEL_E_RETRY["Try another e"]
CALC_D["Calculate d = e^(-1) mod φ(n)"]
BUILD_KEYS["Build key dictionary:public_key: {n, e}private_key: {d}"]
RETURN["Return keys"]
```

### Key Structure

The returned dictionary has the following structure:

```
{
    "public_key": {
        "n": int,  # Modulus (p × q)
        "e": int   # Public exponent
    },
    "private_key": {
        "d": int   # Private exponent (e^-1 mod φ(n))
    }
}
```

### Implementation Details

* **Prime generation:** Uses `sympy.randprime()` with range `[200, 2^(key_size/2)-1]` to ensure primes are large enough
* **Public exponent selection:** Random selection with constraint `gcd(e, n) = 1` ensures `e` is coprime to `n`
* **Private exponent calculation:** Uses Python's `pow(e, -1, phi)` for modular multiplicative inverse
* **Error handling:** Entire process wrapped in `while True` loop with try/except to retry on failures

**Sources:** [algorithms/lightphe/cryptosystems/RSA.py L35-L70](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py#L35-L70)

---

## Encryption

The `encrypt` method implements modular exponentiation with automatic plaintext reduction:

```mermaid
sequenceDiagram
  participant Caller
  participant encrypt
  participant Logger

  Caller->encrypt: encrypt(plaintext)
  encrypt->Logger: plaintext = plaintext % n
  encrypt-->Caller: debug(#quot;Exceeded limit, reduced to...#quot;)
```

### Plaintext Bounds Enforcement

RSA can only encrypt values in the range `[1, n]`. If the input exceeds this:

* The plaintext is automatically reduced: `plaintext = plaintext % n`
* A debug log message is emitted via the `Logger` utility

This is implemented at [algorithms/lightphe/cryptosystems/RSA.py L85-L90](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py#L85-L90)

### Modular Exponentiation

Python's built-in `pow(base, exponent, modulus)` function is used for efficient modular exponentiation:

* **Mode 1 (secure messaging):** `c = pow(plaintext, e, n)` - [RSA.py

94](https://github.com/pfsongzw/1213/blob/c60864e0/RSA.py#L94-L94)
* **Mode 2 (digital signatures):** `c = pow(plaintext, d, n)` - [RSA.py

97](https://github.com/pfsongzw/1213/blob/c60864e0/RSA.py#L97-L97)

**Sources:** [algorithms/lightphe/cryptosystems/RSA.py L75-L99](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py#L75-L99)

---

## Decryption

The `decrypt` method reverses the encryption operation:

| Mode | Encryption Key | Decryption Key | Formula |
| --- | --- | --- | --- |
| Secure Messaging (`encrypt_with_public=True`) | Public `e` | Private `d` | `m = c^d mod n` |
| Digital Signatures (`encrypt_with_public=False`) | Private `d` | Public `e` | `m = c^e mod n` |

The decryption logic mirrors the encryption logic, using the complementary key:

```
if self.encrypt_with_public is True:
    d = self.keys["private_key"]["d"]
    p = pow(ciphertext, d, n)
else:
    e = self.keys["public_key"]["e"]
    p = pow(ciphertext, e, n)
```

**Sources:** [algorithms/lightphe/cryptosystems/RSA.py L101-L123](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py#L101-L123)

---

## Homomorphic Multiplication

RSA supports **multiplicative homomorphic encryption**: the product of two ciphertexts equals the encryption of the product of their plaintexts.

```mermaid
flowchart TD

subgraph Verification ["Verification"]
end

subgraph Ciphertext_Domain ["Ciphertext Domain"]
end

subgraph Plaintext_Domain ["Plaintext Domain"]
end

M1["m₁"]
M2["m₂"]
M_PROD["m₁ × m₂"]
C1["c₁ = E(m₁)"]
C2["c₂ = E(m₂)"]
C_PROD["c₁ × c₂ mod n"]
DECRYPT["D(c₁ × c₂)"]
EQUALS["="]
M_PROD_V["m₁ × m₂"]

    M1 --> C1
    M2 --> C2
    DECRYPT --> EQUALS
```

### Implementation

The `multiply` method performs simple modular multiplication:

```
def multiply(self, ciphertext1: int, ciphertext2: int) -> int:
    n = self.keys["public_key"]["n"]
    return (ciphertext1 * ciphertext2) % n
```

### Mathematical Proof

Given:

* `c₁ = m₁^e mod n`
* `c₂ = m₂^e mod n`

Then:

* `c₁ × c₂ mod n = (m₁^e × m₂^e) mod n = (m₁ × m₂)^e mod n = E(m₁ × m₂)`

**Sources:** [algorithms/lightphe/cryptosystems/RSA.py L125-L131](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py#L125-L131)

---

## Unsupported Operations

RSA is **not homomorphic** with respect to addition or XOR. Attempting these operations will raise exceptions:

| Operation | Method | Behavior |
| --- | --- | --- |
| Addition | `add(c1, c2)` | Raises `ValueError` from base `Homomorphic` class |
| XOR | `xor(c1, c2)` | Raises `ValueError` from base `Homomorphic` class |
| Scalar Multiplication | `multiply_by_contant(c, k)` | Raises `ValueError` from base `Homomorphic` class |
| Re-encryption | `reencrypt(c)` | Raises `ValueError` from base `Homomorphic` class |

These methods are inherited from the `Homomorphic` abstract base class and not overridden in `RSA`, so they raise exceptions by default.

**Sources:** [algorithms/lightphe/models/Homomorphic.py L34-L51](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L34-L51)

---

## Integration with LightPHE Framework

The `RSA` class is instantiated by the `LightPHE` facade when `algorithm_name="RSA"` is specified:

```mermaid
sequenceDiagram
  participant User
  participant LightPHE
  participant RSA
  participant Logger

  User->LightPHE: LightPHE(algorithm_name=#quot;RSA#quot;, key_size=2048)
  LightPHE->RSA: RSA(keys=None, key_size=2048, encrypt_with_public=True)
  RSA-->LightPHE: generate_keys(2048)
  User->LightPHE: RSA instance
  LightPHE->RSA: encrypt(plaintext=42)
  RSA-->LightPHE: encrypt(42)
  LightPHE-->User: ciphertext
  User->LightPHE: Ciphertext wrapper
  LightPHE->RSA: c1 * c2 (Ciphertext objects)
  RSA-->LightPHE: multiply(c1.value, c2.value)
  LightPHE-->User: result_ciphertext
```

### Default Parameters

When instantiated through `LightPHE`, RSA uses:

* **Key size:** User-specified or 1024 bits (default)
* **Mode:** Always `encrypt_with_public=True` (secure messaging mode)
* **Keys:** Always randomly generated (no key import support in standard flow)

### Algorithm Name Resolution

The `get_algorithm_name()` method inherited from `Homomorphic` maps the class name `"RSA"` to the enum value `Algorithm.RSA`, enabling error messages that reference the algorithm by name.

**Sources:** [algorithms/lightphe/models/Homomorphic.py L53-L57](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L53-L57)

 [algorithms/lightphe/cryptosystems/RSA.py L11-L16](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py#L11-L16)

---

## Usage Example

```
from lightphe import LightPHE

# Initialize RSA with 2048-bit keys
cipher = LightPHE(algorithm_name="RSA", key_size=2048)

# Encrypt two numbers
m1, m2 = 7, 9
c1 = cipher.encrypt(m1)
c2 = cipher.encrypt(m2)

# Homomorphic multiplication: c1 * c2 = E(7 * 9)
c_product = c1 * c2

# Decrypt to verify
result = cipher.decrypt(c_product)
assert result == 63  # 7 * 9 = 63
```

For more details on the `Ciphertext` wrapper that enables operator overloading (`c1 * c2`), see [Data Models](/pfsongzw/1213/3.3-data-models).

**Sources:** [algorithms/lightphe/cryptosystems/RSA.py L13-L14](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py#L13-L14)