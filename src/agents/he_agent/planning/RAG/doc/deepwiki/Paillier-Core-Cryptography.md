# Paillier Core Cryptography

> **Relevant source files**
> * [algorithms/paillier/encoding.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py)
> * [algorithms/paillier/paillier.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py)

## Purpose and Scope

This page documents the core cryptographic primitives of the Paillier partially homomorphic encryption system as implemented in [algorithms/paillier/paillier.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py)

 It covers key pair generation, encryption/decryption algorithms, homomorphic operations (addition and scalar multiplication), the obfuscation mechanism for ciphertext security, and the private key keyring system.

For information about encoding numbers (integers and floats) for Paillier encryption, see [Paillier Number Encoding](/pfsongzw/py-he/3.2-paillier-number-encoding). For mathematical utility functions used by the cryptographic operations, see [Paillier Mathematical Utilities](/pfsongzw/py-he/3.3-paillier-mathematical-utilities).

**Sources:** [algorithms/paillier/paillier.py L1-L752](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L1-L752)

---

## Core Class Architecture

The Paillier implementation consists of four primary classes that work together to provide encryption, decryption, and homomorphic computation capabilities.

```mermaid
flowchart TD

GenFunc["generate_paillier_keypair()"]
PubKey["PaillierPublicKey"]
PrivKey["PaillierPrivateKey"]
Keyring["PaillierPrivateKeyring"]
EncNum["EncryptedNumber"]
EncodedNum["EncodedNumber(from encoding.py)"]

    PubKey -->|encrypts to| EncNum
    PrivKey -->|decrypts from| EncNum
    EncNum -->|holds reference to| PubKey
subgraph Data_Structures ["Data Structures"]
    EncNum
    EncodedNum
    EncodedNum -->|encrypted to| EncNum
    EncNum -->|decrypted to| EncodedNum
end

subgraph Key_Management ["Key Management"]
    GenFunc
    PubKey
    PrivKey
    Keyring
    GenFunc -->|creates| PubKey
    GenFunc -->|creates| PrivKey
    PrivKey -->|references| PubKey
    Keyring -->|manages multiple| PrivKey
end
```

**Sources:** [algorithms/paillier/paillier.py L37-L752](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L37-L752)

---

## Key Pair Generation

The `generate_paillier_keypair()` function generates a public-private key pair based on the integer factorization problem. It selects two large prime numbers and constructs the Paillier key structures.

### Generation Process

```mermaid
flowchart TD

Start["generate_paillier_keypair(n_length=3072)"]
GenP["Generate prime pn_length/2 bitsusing getprimeover()"]
GenQ["Generate prime qn_length/2 bitsq ≠ p"]
CalcN["Calculate n = p * q"]
CheckLen["n.bit_length()== n_length?"]
CreatePub["Create PaillierPublicKey(n)"]
CreatePriv["Create PaillierPrivateKey(public_key, p, q)"]
AddKeyring["private_keyringprovided?"]
AddKey["keyring.add(private_key)"]
Return["Return (public_key, private_key)"]

    Start --> GenP
    GenP -->|No| GenQ
    GenQ -->|No| CalcN
    CalcN -->|No| CheckLen
    CheckLen -->|No| GenP
    CheckLen -->|Yes| CreatePub
    CreatePub -->|Yes| CreatePriv
    CreatePriv --> AddKeyring
    AddKeyring -->|Yes| AddKey
    AddKeyring -->|No| Return
    AddKey -->|Yes| Return
```

### Implementation Details

| Parameter | Type | Default | Description |
| --- | --- | --- | --- |
| `private_keyring` | `PaillierPrivateKeyring` or `None` | `None` | Optional keyring to store the generated private key |
| `n_length` | `int` | `3072` | Key size in bits (minimum 128-bit security) |

**Returns:** A tuple `(PaillierPublicKey, PaillierPrivateKey)`

The algorithm ensures that the modulus `n` has exactly the requested bit length by regenerating primes if necessary. The default key size of 3072 bits provides 128-bit security according to NIST recommendations.

**Sources:** [algorithms/paillier/paillier.py L37-L68](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L37-L68)

 [algorithms/paillier/paillier.py L31-L34](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L31-L34)

---

## PaillierPublicKey Structure

The `PaillierPublicKey` class contains the public parameters and encryption methods. It is initialized with a single parameter `n`, the product of two secret primes.

### Attributes

```mermaid
classDiagram
    class PaillierPublicKey {
        +int n
        +int g
        +int nsquare
        +int max_int
        +raw_encrypt(plaintext, r_value) : int
        +encrypt(value, precision, r_value) : EncryptedNumber
        +encrypt_encoded(encoding, r_value) : EncryptedNumber
        +get_random_lt_n() : int
    }
```

| Attribute | Type | Calculation | Description |
| --- | --- | --- | --- |
| `n` | `int` | constructor parameter | Modulus (product of secret primes p and q) |
| `g` | `int` | `n + 1` | Generator for encryption (optimization of standard Paillier) |
| `nsquare` | `int` | `n * n` | Pre-computed n² for frequent use in modular operations |
| `max_int` | `int` | `n // 3 - 1` | Maximum safe integer (reserves space for overflow detection) |

The choice of `g = n + 1` is an optimization that simplifies the encryption formula. With this choice, `g^m mod n² = (n+1)^m mod n² = n*m + 1 mod n²` due to the binomial theorem, eliminating the need for a full modular exponentiation.

**Sources:** [algorithms/paillier/paillier.py L71-L101](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L71-L101)

---

## PaillierPrivateKey Structure

The `PaillierPrivateKey` class contains the secret prime factors and pre-computed values for efficient decryption using the Chinese Remainder Theorem (CRT).

### Attributes and Pre-computation

```mermaid
classDiagram
    class PaillierPrivateKey {
        +PaillierPublicKey public_key
        +int p
        +int q
        +int psquare
        +int qsquare
        +int p_inverse
        +int hp
        +int hq
        +decrypt(encrypted_number) : int/float
        +decrypt_encoded(encrypted_number, Encoding) : EncodedNumber
        +raw_decrypt(ciphertext) : int
        -h_function(x, xsquare) : int
        -l_function(x, p) : int
        -crt(mp, mq) : int
    }
```

| Attribute | Type | Calculation | Description |
| --- | --- | --- | --- |
| `public_key` | `PaillierPublicKey` | constructor parameter | Reference to corresponding public key |
| `p` | `int` | constructor parameter (smaller prime) | First secret prime factor |
| `q` | `int` | constructor parameter (larger prime) | Second secret prime factor |
| `psquare` | `int` | `p * p` | Pre-computed p² for CRT decryption |
| `qsquare` | `int` | `q * q` | Pre-computed q² for CRT decryption |
| `p_inverse` | `int` | `invert(p, q)` | Modular inverse of p mod q for CRT |
| `hp` | `int` | `h_function(p, psquare)` | Pre-computed h-function value for p |
| `hq` | `int` | `h_function(q, qsquare)` | Pre-computed h-function value for q |

The private key ensures `p < q` during initialization by swapping them if necessary. This standardization simplifies the CRT implementation.

### Alternative Construction

The class provides a static method `from_totient(public_key, totient)` that reconstructs the private key from the totient `φ(n) = (p-1)(q-1)` by factorizing the modulus using the relationship:

* `p + q = n - φ(n) + 1`
* `p - q = sqrt((p+q)² - 4n)`

**Sources:** [algorithms/paillier/paillier.py L197-L263](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L197-L263)

---

## Raw Encryption Algorithm

The `raw_encrypt()` method implements the core Paillier encryption algorithm for non-negative integers less than `n`.

### Encryption Formula

For plaintext `m` and random `r < n`:

**E(m) = g^m · r^n mod n²**

With the optimization `g = n + 1`, this becomes:

**E(m) = (n·m + 1) · r^n mod n²**

### Implementation Flow

```mermaid
flowchart TD

Start["raw_encrypt(plaintext, r_value)"]
CheckType["isinstance(plaintext, int)?"]
TypeErr["raise TypeError"]
CheckRange["plaintext in[n - max_int, n)?"]
LargePath["Large plaintext optimization:neg_plaintext = n - plaintextneg_ciphertext = (n * neg_plaintext + 1) % nsquarenude_ciphertext = invert(neg_ciphertext, nsquare)"]
NormalPath["Standard path:nude_ciphertext = (n * plaintext + 1) % nsquare"]
GetR["r_valueprovided?"]
UseR["r = r_value"]
GenR["r = get_random_lt_n()"]
CalcObf["obfuscator = powmod(r, n, nsquare)"]
Multiply["ciphertext = mulmod(nude_ciphertext, obfuscator, nsquare)"]
Return["return ciphertext"]

    Start --> CheckType
    CheckType -->|No| TypeErr
    CheckType -->|Yes| CheckRange
    CheckRange -->|Yes| LargePath
    CheckRange -->|No| NormalPath
    LargePath -->|No (None)| GetR
    NormalPath --> GetR
    GetR -->|No (None)| GenR
    GetR -->|Yes| UseR
    GenR -->|No (None)| CalcObf
    UseR -->|Yes| CalcObf
    CalcObf --> Multiply
    Multiply --> Return
```

### Optimization for Large Plaintexts

When `plaintext` is in the range `<FileRef file-url="https://github.com/pfsongzw/py-he/blob/2c89dd3c/n - max_int, n)`, the implementation uses a shortcut#LNaN-LNaN" NaN  file-path="n - max_int, n)`, the implementation uses a shortcut">Hii

---

## Raw Decryption Algorithm

The `raw_decrypt()` method implements Paillier decryption using the Chinese Remainder Theorem for efficiency.

### Decryption Using CRT

```mermaid
flowchart TD

Start["raw_decrypt(ciphertext)"]
CheckType["isinstance(ciphertext, int)?"]
TypeErr["raise TypeError"]
DecryptP["Decrypt modulo p:c_to_p = powmod(ciphertext, p-1, psquare)l_p = l_function(c_to_p, p)decrypt_to_p = mulmod(l_p, hp, p)"]
DecryptQ["Decrypt modulo q:c_to_q = powmod(ciphertext, q-1, qsquare)l_q = l_function(c_to_q, q)decrypt_to_q = mulmod(l_q, hq, q)"]
CRT["Combine using CRT:plaintext = crt(decrypt_to_p, decrypt_to_q)"]
Return["return plaintext"]

    Start --> CheckType
    CheckType -->|No| TypeErr
    CheckType -->|Yes| DecryptP
    DecryptP --> DecryptQ
    DecryptQ --> CRT
    CRT --> Return
```

### CRT Reconstruction

The Chinese Remainder Theorem combines the decryptions modulo `p` and `q`:

```
u = (decrypt_to_q - decrypt_to_p) * p_inverse mod q
plaintext = decrypt_to_p + u * p
```

This gives the result modulo `n = p * q`.

### Helper Functions

| Function | Formula | Purpose |
| --- | --- | --- |
| `l_function(x, p)` | `(x - 1) // p` | L-function from Paillier's paper |
| `h_function(x, xsquare)` | `invert(l_function(powmod(g, x-1, xsquare), x), x)` | Pre-computation for decryption |
| `crt(mp, mq)` | `mp + ((mq - mp) * p_inverse mod q) * p` | Chinese Remainder Theorem |

**Sources:** [algorithms/paillier/paillier.py L328-L374](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L328-L374)

---

## High-Level Encryption and Decryption

The public key's `encrypt()` and private key's `decrypt()` methods provide user-friendly interfaces that work with `EncryptedNumber` and `EncodedNumber` instances.

### Encryption Pipeline

```mermaid
flowchart TD

Input["int/float value"]
IsEncoded["AlreadyEncodedNumber?"]
Encode["EncodedNumber.encode(public_key, value, precision)"]
EncryptEnc["encrypt_encoded(encoding, r_value)"]
RawEnc["raw_encrypt(encoding.encoding, obfuscator)"]
CreateObj["EncryptedNumber(public_key, ciphertext, exponent)"]
Obfuscate["r_valueis None?"]
DoObf["encrypted_number.obfuscate()"]
Output["EncryptedNumber"]

    Input --> IsEncoded
    IsEncoded -->|No| Encode
    IsEncoded -->|No| EncryptEnc
    Encode -->|Yes| EncryptEnc
    EncryptEnc --> RawEnc
    RawEnc --> CreateObj
    CreateObj -->|Yes| Obfuscate
    Obfuscate -->|Yes| DoObf
    Obfuscate -->|Yes| Output
    DoObf -->|No| Output
```

The `encrypt()` method handles:

* Automatic encoding of integers and floats into `EncodedNumber` instances
* Preservation of the exponent from encoding to encryption
* Optional specification of precision for floats
* Optional provision of a specific random value `r_value` for deterministic encryption

### Decryption Pipeline

```mermaid
flowchart TD

Input["EncryptedNumber"]
CheckKey["public_keymatches?"]
KeyErr["raise ValueError"]
GetCipher["ciphertext(be_secure=False)"]
RawDec["raw_decrypt(ciphertext)"]
CreateEnc["EncodedNumber(public_key, plaintext, exponent)"]
Decode["encoded.decode()"]
Output["int/float"]

    Input -->|No| CheckKey
    CheckKey -->|No| KeyErr
    CheckKey -->|Yes| GetCipher
    GetCipher --> RawDec
    RawDec --> CreateEnc
    CreateEnc --> Decode
    Decode --> Output
```

The `decrypt()` method:

* Validates that the encrypted number was encrypted with the matching public key
* Extracts the raw ciphertext (without obfuscating if not already obfuscated)
* Decrypts to obtain the encoded plaintext
* Preserves the exponent from the encrypted number
* Decodes the result back to the original numeric type

**Sources:** [algorithms/paillier/paillier.py L145-L327](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L145-L327)

---

## Homomorphic Operations

The `EncryptedNumber` class implements homomorphic addition and scalar multiplication through operator overloading.

### Addition Operations

The Paillier cryptosystem supports homomorphic addition through ciphertext multiplication modulo n²:

**E(a) · E(b) mod n² = E(a + b)**

```mermaid
flowchart TD

AddOp["add(other)"]
CheckType["type(other)?"]
EncryptedPath["_add_encrypted(other)Both already encrypted"]
EncodedPath["_add_encoded(other)Encode other first"]
ScalarPath["_add_scalar(other)Encode scalar first"]
MatchExp["Match exponents:decrease_exponent_to()"]
RawEncrypt["raw_encrypt(b.encoding, 1)"]
RawAdd["_raw_add(e_a, e_b)= mulmod(e_a, e_b, nsquare)"]
Result["EncryptedNumber(public_key, sum, exponent)"]

    AddOp -->|EncodedNumber| CheckType
    CheckType -->|EncryptedNumber| EncryptedPath
    CheckType -->|EncodedNumber| EncodedPath
    CheckType -->|int/float| ScalarPath
    EncryptedPath -->|EncryptedNumber| MatchExp
    EncodedPath -->|EncodedNumber| MatchExp
    ScalarPath -->|int/float| MatchExp
    MatchExp --> RawEncrypt
    RawEncrypt --> RawAdd
    RawAdd --> Result
```

### Scalar Multiplication

Homomorphic scalar multiplication is implemented through ciphertext exponentiation:

**E(a)^b mod n² = E(a · b)**

```mermaid
flowchart TD

MulOp["mul(other)"]
CheckEnc["isinstance(other,EncryptedNumber)?"]
NotImpl["raise NotImplementedError'Good luck with that...'"]
CheckType["isinstance(other,EncodedNumber)?"]
UseEnc["encoding = other"]
Encode["encoding = EncodedNumber.encode(public_key, other)"]
RawMul["_raw_mul(encoding.encoding)= powmod(ciphertext, plaintext, nsquare)"]
AddExp["exponent = self.exponent + encoding.exponent"]
Result["EncryptedNumber(public_key, product, exponent)"]

    MulOp --> CheckEnc
    CheckEnc -->|Yes| NotImpl
    CheckEnc -->|No| CheckType
    CheckType -->|Yes| UseEnc
    CheckType -->|No| Encode
    UseEnc -->|Yes| RawMul
    Encode -->|No| RawMul
    RawMul --> AddExp
    AddExp --> Result
```

### Exponent Matching

Before adding two `EncryptedNumber` instances, their exponents must match. The `decrease_exponent_to()` method adjusts the exponent:

1. Multiply the underlying ciphertext by `BASE^(old_exp - new_exp)`
2. Update the exponent to the new value

This preserves the decoded value while aligning precision.

### Optimization for Large Scalars

The `_raw_mul()` method uses an optimization for large scalar multipliers near `n`:

* If `plaintext >= n - max_int`, compute the inverse: `invert(ciphertext, nsquare)^(n - plaintext)`
* Otherwise, use standard exponentiation: `ciphertext^plaintext mod nsquare`

**Sources:** [algorithms/paillier/paillier.py L490-L752](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L490-L752)

---

## Obfuscation Mechanism

Obfuscation is critical for security when sharing ciphertexts. Without obfuscation, relationships between ciphertexts can be deduced through brute-force attacks.

### Security Model

```mermaid
flowchart TD

Original["E(m) = g^m · r₁^n mod n²"]
Operation["Homomorphic operation(addition or multiplication)"]
Unobf["Result = g^m' · r₁^n mod n²(r₁ is known from original)"]
Shared1["Share withuntrusted party?"]
NoObf1["Internal use onlyFast computation"]
Obfuscate["obfuscate()r₂ = random()result *= r₂^n mod n²"]
ObfResult["Result = g^m' · (r₁·r₂)^n mod n²(effective r is unknown)"]
Shared2["Share with untrusted partySecure against brute-force"]

    Original --> Operation
    Operation --> Unobf
    Unobf --> Shared1
    Shared1 -->|No| NoObf1
    Shared1 -->|Yes| Obfuscate
    Obfuscate -->|Yes| ObfResult
    ObfResult --> Shared2
```

### Implementation

The `obfuscate()` method:

1. Generates a cryptographically random number `r` less than `n` using `get_random_lt_n()`
2. Computes `r^n mod n²`
3. Multiplies the ciphertext by this value modulo n²
4. Sets the `__is_obfuscated` flag to `True`

### Ciphertext Access Control

The `ciphertext()` method provides controlled access to the underlying ciphertext:

| Parameter | Behavior |
| --- | --- |
| `be_secure=True` (default) | Obfuscates before returning if not already obfuscated |
| `be_secure=False` | Returns raw ciphertext without obfuscation |

This design allows internal operations to skip obfuscation for performance (e.g., when computing an encrypted dot product), while ensuring that any ciphertext shared externally is secure.

**Sources:** [algorithms/paillier/paillier.py L531-L625](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L531-L625)

---

## PaillierPrivateKeyring

The `PaillierPrivateKeyring` class manages multiple private keys indexed by their corresponding public keys, enabling decryption of ciphertexts encrypted under different keys.

### Class Structure

```mermaid
classDiagram
    class PaillierPrivateKeyring {
        -dict<PaillierPublicKey,PaillierPrivateKey> __keyring
        +init(private_keys)
        +getitem(public_key) : PaillierPrivateKey
        +len() : int
        +iter() : Iterator
        +delitem(public_key) : None
        +add(private_key) : None
        +decrypt(encrypted_number) : int/float
    }
    class Mapping {
        «interface»
    }
    PaillierPrivateKeyring <|-- Mapping
```

### Operations

The keyring implements the Python `Mapping` interface, providing dictionary-like behavior:

| Operation | Syntax | Description |
| --- | --- | --- |
| Add key | `keyring.add(private_key)` | Adds a private key (indexed by its public key) |
| Access key | `private_key = keyring[public_key]` | Retrieves the private key for a given public key |
| Delete key | `del keyring[public_key]` | Removes a key pair from the keyring |
| Check size | `len(keyring)` | Returns the number of keys stored |
| Iterate | `for pub_key in keyring:` | Iterates over public keys |

### Decryption with Keyring

The `decrypt()` method automatically selects the correct private key:

```
encrypted_number.public_key → __keyring[encrypted_number.public_key] → decrypt(encrypted_number)
```

If no matching private key is found, a `KeyError` is raised.

**Sources:** [algorithms/paillier/paillier.py L383-L440](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L383-L440)

---

## Class Relationships Summary

```mermaid
flowchart TD

Gen["generate_paillier_keypair()"]
PubKey["PaillierPublicKey• n, g, nsquare, max_int• raw_encrypt()• encrypt()• get_random_lt_n()"]
PrivKey["PaillierPrivateKey• p, q, hp, hq, p_inverse• raw_decrypt()• decrypt()• h_function(), l_function(), crt()"]
Keyring["PaillierPrivateKeyring• add(private_key)• decrypt(encrypted_number)• getitem, delitem"]
EncNum["EncryptedNumber• __ciphertext, exponent• add(), mul()• obfuscate()• decrease_exponent_to()"]
Encoded["EncodedNumber• encoding, exponent• encode(), decode()• decrease_exponent_to()"]

    Gen -->|creates| PubKey
    Gen --> PrivKey
    PrivKey -->|references| PubKey
    Encoded --> PubKey
    PubKey -->|produces| EncNum
    EncNum -->|decrypt()| PrivKey
    PrivKey -->|produces| Encoded
    EncNum -->|stores ref| PubKey
subgraph External_encodingpy ["External (encoding.py)"]
    Encoded
end

subgraph Encrypted_Data ["Encrypted Data"]
    EncNum
end

subgraph Private_Key_Operations ["Private Key Operations"]
    PrivKey
    Keyring
    Keyring -->|manages| PrivKey
end

subgraph Public_Key_Operations ["Public Key Operations"]
    PubKey
end

subgraph Key_Generation ["Key Generation"]
    Gen
end
```

**Sources:** [algorithms/paillier/paillier.py L1-L752](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L1-L752)