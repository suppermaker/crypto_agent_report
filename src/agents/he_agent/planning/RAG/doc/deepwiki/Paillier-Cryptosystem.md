# Paillier Cryptosystem

> **Relevant source files**
> * [algorithms/paillier/__about__.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/__about__.py)
> * [algorithms/paillier/__init__.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/__init__.py)
> * [algorithms/paillier/encoding.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py)
> * [algorithms/paillier/paillier.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py)

## Purpose and Scope

This document provides an overview of the Paillier partially homomorphic encryption implementation in the py-he repository. The Paillier cryptosystem supports additive homomorphic operations, allowing encrypted numbers to be added together and multiplied by scalars without decryption. This page covers the system architecture, core concepts, data transformation pipeline, and supported operations.

For detailed information about specific components, see:

* [Paillier Core Cryptography](/pfsongzw/py-he/3.1-paillier-core-cryptography) - key generation, encryption/decryption algorithms, and homomorphic operations
* [Paillier Number Encoding](/pfsongzw/py-he/3.2-paillier-number-encoding) - the EncodedNumber system for handling integers and floats
* [Paillier Mathematical Utilities](/pfsongzw/py-he/3.3-paillier-mathematical-utilities) - modular arithmetic and prime generation utilities
* [Paillier Command-Line Interface](/pfsongzw/py-he/3.4-paillier-command-line-interface) - the `pheutil` CLI tool

For comparison with other cryptosystems, see [Comparison and Selection Guide](/pfsongzw/py-he/5-comparison-and-selection-guide).

**Sources:** [algorithms/paillier/__init__.py L1-L14](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/__init__.py#L1-L14)

 [algorithms/paillier/__about__.py L1-L19](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/__about__.py#L1-L19)

## System Overview

The Paillier cryptosystem is a probabilistic asymmetric algorithm for public-key cryptography. Unlike fully homomorphic schemes, Paillier supports only additive homomorphic operations, making it efficient for specific use cases such as secure voting, private information retrieval, and encrypted data aggregation.

The implementation provides:

* **Additive homomorphism**: `D(E(a) + E(b)) = a + b`
* **Scalar multiplication**: `D(E(a) * b) = a * b` (where `b` is plaintext)
* **Fixed-precision arithmetic** for integers and floating-point numbers
* **Security parameter**: 3072-bit keys (128-bit security level)
* **Optional performance optimizations** using gmpy2 and PyCrypto libraries

**Sources:** [algorithms/paillier/paillier.py L20-L34](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L20-L34)

 [algorithms/paillier/__about__.py L8-L10](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/__about__.py#L8-L10)

## Architecture

### Module Structure

```mermaid
flowchart TD

INIT["init.pyPublic API exports"]
ABOUT["about.pyPackage metadata"]
PAILLIER["paillier.pyEncryption/Decryption"]
ENCODING["encoding.pyNumber encoding"]
UTIL["util.pyMath utilities"]
CLI["command_line.pyCLI tool"]
PUBKEY["PaillierPublicKeyn, g, nsquare, max_int"]
PRIVKEY["PaillierPrivateKeyp, q, hp, hq, p_inverse"]
KEYRING["PaillierPrivateKeyringMulti-key management"]
ENCNUM["EncryptedNumberciphertext, exponent"]
KEYGEN["generate_paillier_keypair()Key generation"]
ENCODED["EncodedNumberencoding, exponent, BASE"]
ENCODE_METHOD["encode()classmethod"]
DECODE_METHOD["decode()method"]

    INIT -->|optional| PAILLIER
    INIT -->|optional| ENCODING
    INIT -->|optional| UTIL
    INIT -->|optional| CLI
    PAILLIER --> PUBKEY
    PAILLIER --> PRIVKEY
    PAILLIER --> KEYRING
    PAILLIER --> ENCNUM
    PAILLIER --> KEYGEN
    ENCODING --> ENCODED
    ENCNUM --> ENCODED
subgraph Encoding_Classes ["Encoding Classes"]
    ENCODED
    ENCODE_METHOD
    DECODE_METHOD
end

subgraph Key_Classes_in_paillierpy ["Key Classes in paillier.py"]
    PUBKEY
    PRIVKEY
    KEYRING
    ENCNUM
    KEYGEN
end

subgraph algorithmspaillier ["algorithms/paillier/"]
    INIT
    ABOUT
end

subgraph Core_Modules ["Core Modules"]
    PAILLIER
    ENCODING
    UTIL
    CLI
    PAILLIER --> UTIL
end
```

**Sources:** [algorithms/paillier/__init__.py L1-L14](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/__init__.py#L1-L14)

 [algorithms/paillier/paillier.py L71-L752](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L71-L752)

 [algorithms/paillier/encoding.py L6-L266](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L6-L266)

### Key Components

| Component | File | Purpose |
| --- | --- | --- |
| `PaillierPublicKey` | [paillier.py L71-L195](https://github.com/pfsongzw/py-he/blob/2c89dd3c/paillier.py#L71-L195) | Public key storage and encryption operations |
| `PaillierPrivateKey` | [paillier.py L197-L381](https://github.com/pfsongzw/py-he/blob/2c89dd3c/paillier.py#L197-L381) | Private key storage and decryption with CRT optimization |
| `PaillierPrivateKeyring` | [paillier.py L383-L440](https://github.com/pfsongzw/py-he/blob/2c89dd3c/paillier.py#L383-L440) | Manage multiple private keys indexed by public key |
| `EncryptedNumber` | [paillier.py L442-L752](https://github.com/pfsongzw/py-he/blob/2c89dd3c/paillier.py#L442-L752) | Encrypted value with homomorphic operation support |
| `EncodedNumber` | [encoding.py L6-L266](https://github.com/pfsongzw/py-he/blob/2c89dd3c/encoding.py#L6-L266) | Fixed-precision encoding for integers and floats |
| `generate_paillier_keypair()` | [paillier.py L37-L68](https://github.com/pfsongzw/py-he/blob/2c89dd3c/paillier.py#L37-L68) | Generate public/private key pair |

**Sources:** [algorithms/paillier/paillier.py L1-L752](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L1-L752)

 [algorithms/paillier/encoding.py L1-L266](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L1-L266)

## Data Transformation Pipeline

```mermaid
flowchart TD

INT["int or floatvalue"]
ENC1["EncodedNumber.encode()"]
ENC_OBJ["EncodedNumberencoding: intexponent: intBASE = 16"]
DEC1["encoded.decode()"]
ENC2["public_key.encrypt()"]
ENC_NUM["EncryptedNumberciphertext: intexponent: intis_obfuscated: bool"]
DEC2["private_key.decrypt()"]
ADD["add()E(a) + E(b) = E(a+b)"]
MUL["mul()E(a) * b = E(a*b)"]
OBFUSC["obfuscate()r^n * ciphertext"]

    INT --> ENC1
    DEC1 --> INT
subgraph Homomorphic_Operations ["Homomorphic Operations"]
    ADD
    MUL
    OBFUSC
    ADD --> OBFUSC
    MUL --> OBFUSC
end

subgraph Encryption_Layer ["Encryption Layer"]
    ENC2
    ENC_NUM
    DEC2
end

subgraph Encoding_Layer ["Encoding Layer"]
    ENC1
    ENC_OBJ
    DEC1
end

subgraph Plaintext_Domain ["Plaintext Domain"]
    INT
end
```

**Sources:** [algorithms/paillier/encoding.py L111-L199](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L111-L199)

 [algorithms/paillier/paillier.py L145-L195](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L145-L195)

 [algorithms/paillier/paillier.py L268-L291](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L268-L291)

 [algorithms/paillier/paillier.py L490-L752](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L490-L752)

### Encoding Process

The encoding system converts signed integers and floating-point numbers into non-negative integers suitable for Paillier encryption:

1. **Float to Fixed-Precision**: For a float `scalar`, find an integer representation `int_rep` and exponent `e` such that: ``` scalar = int_rep * (BASE^e) ``` where `BASE = 16` and `e` is typically negative for floats.
2. **Signed to Unsigned**: Map negative integers by adding `n` (the public key modulus): ``` encoding = int_rep % n ```
3. **Range Validation**: Ensure `abs(int_rep) < max_int` where `max_int ≈ n/3` to allow overflow detection.

The exponent is never encrypted, allowing homomorphic operations to track precision correctly.

**Sources:** [algorithms/paillier/encoding.py L6-L96](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L6-L96)

 [algorithms/paillier/encoding.py L111-L199](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L111-L199)

## Core Cryptographic Operations

### Encryption Algorithm

The `raw_encrypt` method implements the Paillier encryption formula:

```
ciphertext = g^m * r^n mod n^2
```

where:

* `m` is the plaintext (an encoded number)
* `g = n + 1` (chosen for optimization)
* `r` is a random value `< n`
* `n` is the public key modulus

The implementation uses the optimization `g^m = n*m + 1 mod n^2` when `g = n+1`.

**Sources:** [algorithms/paillier/paillier.py L102-L139](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L102-L139)

### Decryption Algorithm

The `raw_decrypt` method uses the Chinese Remainder Theorem for efficient decryption:

1. Decrypt modulo `p`: `m_p = L(c^(p-1) mod p^2) * h_p mod p`
2. Decrypt modulo `q`: `m_q = L(c^(q-1) mod q^2) * h_q mod q`
3. Combine using CRT: `m = CRT(m_p, m_q)`

where `L(x) = (x-1)/p` and `h_p`, `h_q` are precomputed values.

**Sources:** [algorithms/paillier/paillier.py L328-L374](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L328-L374)

### Homomorphic Operations

```mermaid
flowchart TD

EA2["E(a)EncryptedNumber"]
POW["Power ciphertextpowmod(E(a), b_encoded, n²)"]
SCALAR["bint or float"]
ENCODE["Encode bEncodedNumber.encode()"]
RESULT_MUL["E(a*b)EncryptedNumberexponent = exp_a + exp_b"]
EA["E(a)EncryptedNumber"]
MATCH["Match exponentsdecrease_exponent_to()"]
EB["E(b)int, float, orEncryptedNumber"]
MULT["Multiply ciphertextsmulmod(E(a), E(b), n²)"]
RESULT_ADD["E(a+b)EncryptedNumber"]
subgraph Scalar_Multiplication_Ea__b__Eab ["Scalar Multiplication: E(a) * b = E(a*b)"]
end

subgraph Addition_Ea__Eb__Eab ["Addition: E(a) + E(b) = E(a+b)"]
    EA2
    POW
    SCALAR
    ENCODE
    RESULT_MUL
    EA
    MATCH
    EB
    MULT
    RESULT_ADD
    EA2 --> POW
    SCALAR --> ENCODE
    ENCODE --> POW
    EA --> MATCH
    EB --> MATCH
    MATCH --> MULT
end
```

**Sources:** [algorithms/paillier/paillier.py L490-L752](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L490-L752)

## Security and Obfuscation

### Ciphertext Obfuscation

To prevent attackers from deducing relationships between ciphertexts, every `EncryptedNumber` shared with untrusted parties must be obfuscated. The `obfuscate()` method multiplies the ciphertext by `r^n mod n^2` for random `r`:

```
obfuscated_ciphertext = ciphertext * r^n mod n^2
```

Without obfuscation, operations like `E(a) * 3.14` would leak the scalar `3.14` through ciphertext analysis.

**Sources:** [algorithms/paillier/paillier.py L603-L624](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L603-L624)

 [algorithms/paillier/paillier.py L531-L568](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L531-L568)

### Key Size and Security

| Key Size (bits) | Security Level | Description |
| --- | --- | --- |
| 2048 | ~112 bits | Minimum for legacy systems |
| 3072 | ~128 bits | **Default** - recommended minimum |
| 4096 | ~152 bits | Higher security applications |

The default key size of 3072 bits provides 128-bit security based on NIST recommendations for RSA-based cryptosystems.

**Sources:** [algorithms/paillier/paillier.py L31-L34](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L31-L34)

## Usage Example

```
# Generate key pair
from phe import generate_paillier_keypair
public_key, private_key = generate_paillier_keypair()

# Encrypt numbers
a = public_key.encrypt(15.5)
b = public_key.encrypt(20.3)

# Homomorphic addition
sum_encrypted = a + b
sum_decrypted = private_key.decrypt(sum_encrypted)
# Result: 35.8

# Scalar multiplication
product_encrypted = a * 2
product_decrypted = private_key.decrypt(product_encrypted)
# Result: 31.0

# Mixed operations
result = (a + b) * 3 - 10
decrypted = private_key.decrypt(result)
# Result: 97.4
```

**Sources:** [algorithms/paillier/paillier.py L37-L68](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L37-L68)

 [algorithms/paillier/paillier.py L145-L175](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L145-L175)

 [algorithms/paillier/paillier.py L490-L529](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L490-L529)

## Precision and Exponent Management

The encoding system tracks precision using base-16 exponents:

| Exponent | Meaning | Example |
| --- | --- | --- |
| 0 | Integer, no fractional part | `42` → `encoding=42, exp=0` |
| -1 | Precision to 1/16 | `0.0625` → `encoding=1, exp=-1` |
| -2 | Precision to 1/256 | `0.00390625` → `encoding=1, exp=-2` |
| -N | Precision to 1/16^N | Smaller fractions |

When adding encrypted numbers, exponents must match. The `decrease_exponent_to()` method adjusts exponents by multiplying the encoding by powers of `BASE`:

```
new_encoding = old_encoding * BASE^(old_exp - new_exp) mod n
```

**Sources:** [algorithms/paillier/encoding.py L97-L103](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L97-L103)

 [algorithms/paillier/encoding.py L235-L265](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L235-L265)

 [algorithms/paillier/paillier.py L570-L601](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L570-L601)

## Overflow Detection

The encoding scheme reserves a range for overflow detection:

* **Valid positive**: `0 ≤ encoding < n/3`
* **Valid negative**: `2n/3 < encoding < n`
* **Overflow range**: `n/3 ≤ encoding ≤ 2n/3`

If a decrypted value falls in the overflow range, an `OverflowError` is raised.

**Sources:** [algorithms/paillier/encoding.py L36-L43](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L36-L43)

 [algorithms/paillier/encoding.py L201-L233](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L201-L233)

## Multi-Key Management

The `PaillierPrivateKeyring` class manages multiple private keys, allowing decryption of values encrypted under different public keys:

```
keyring = PaillierPrivateKeyring()
pub1, priv1 = generate_paillier_keypair(keyring)
pub2, priv2 = generate_paillier_keypair(keyring)

enc1 = pub1.encrypt(100)
enc2 = pub2.encrypt(200)

# Keyring automatically selects correct private key
val1 = keyring.decrypt(enc1)  # Uses priv1
val2 = keyring.decrypt(enc2)  # Uses priv2
```

**Sources:** [algorithms/paillier/paillier.py L383-L440](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L383-L440)

## Implementation Notes

### Optional Dependencies

The implementation conditionally uses performance libraries:

* **gmpy2**: Faster modular arithmetic for large numbers
* **PyCrypto**: Cryptographically secure prime generation

When unavailable, the system falls back to pure Python implementations with minimal performance impact.

**Sources:** [algorithms/paillier/util.py L10-L21](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L10-L21)

 (referenced in system diagrams)

### Performance Characteristics

| Operation | Complexity | Notes |
| --- | --- | --- |
| Key generation | O(1) | Two prime generations |
| Encryption | O(log n) | One modular exponentiation |
| Decryption | O(log n) | CRT optimization, two modular exponentiations |
| Addition | O(1) | One modular multiplication |
| Scalar multiplication | O(log n) | One modular exponentiation |

**Sources:** [algorithms/paillier/paillier.py L102-L139](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L102-L139)

 [algorithms/paillier/paillier.py L328-L354](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L328-L354)