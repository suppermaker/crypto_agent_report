# Comparison and Selection Guide

> **Relevant source files**
> * [algorithms/ntru/NTRUdecrypt.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py)
> * [algorithms/ntru/NTRUencrypt.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUencrypt.py)
> * [algorithms/paillier/encoding.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py)
> * [algorithms/paillier/paillier.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py)
> * [algorithms/tfhe/boot_gates.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py)
> * [algorithms/tfhe/keys.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py)

This document provides a systematic comparison of the three homomorphic encryption implementations in the py-he repository: NTRU, Paillier, and TFHE. It analyzes their cryptographic capabilities, performance characteristics, security properties, and implementation details to guide selection for specific use cases.

For detailed documentation of individual systems, see [NTRU Cryptosystem](/pfsongzw/py-he/2-ntru-cryptosystem), [Paillier Cryptosystem](/pfsongzw/py-he/3-paillier-cryptosystem), and [TFHE Cryptosystem](/pfsongzw/py-he/4-tfhe-cryptosystem).

---

## Capability Overview

The three systems represent fundamentally different points on the homomorphic encryption spectrum, from basic public-key encryption to fully homomorphic computation.

```mermaid
flowchart TD

T1["TFHESecretKey"]
T2["tfhe_encrypt()"]
T3["LWESampleArray"]
T4["NAND()"]
T5["AND()"]
T6["XOR()"]
T7["MUX()"]
T8["LWESampleArray"]
T9["tfhe_decrypt()"]
P1["PaillierPublicKey"]
P2["encrypt()"]
P3["EncryptedNumber"]
P4["add()"]
P5["mul()"]
P6["EncryptedNumber"]
P7["PaillierPrivateKey"]
P8["decrypt()"]
N1["NTRUencrypt"]
N2["encrypt()"]
N3["NTRUdecrypt"]
N4["decrypt()"]

    T3 -->|ciphertext| T4
    T3 -->|ciphertext| T5
    T3 -->|ciphertext| T6
    T3 --> T7
    T7 --> T8
    T1 --> T9
    P3 -->|ciphertext| P4
    P3 -->|ciphertext| P5
subgraph TFHE_Fully_Homomorphic ["TFHE (Fully Homomorphic)"]
    T7
end

subgraph Paillier_Additive_Homomorphic ["Paillier (Additive Homomorphic)"]
    T4
    T5
    T6
    T8
    T9
    P4
    P5
    P6
    P7
    P8
    T4 -->|ciphertext| T8
    T5 -->|ciphertext| T8
    T6 -->|ciphertext| T8
    T8 -->|ciphertext| T9
    P4 -->|ciphertext| P6
    P5 -->|ciphertext| P6
    P7 -->|ciphertext| P8
    P6 -->|ciphertext| P8
end

subgraph NTRU_No_Homomorphic_Ops ["NTRU (No Homomorphic Ops)"]
    T1
    T2
    T3
    P1
    P2
    P3
    N1
    N2
    N3
    N4
    T1 -->|ciphertext| T2
    T2 -->|ciphertext| T3
    P1 -->|ciphertext| P2
    P2 -->|ciphertext| P3
    N1 -->|ciphertext| N2
    N3 -->|ciphertext| N4
    N2 -->|ciphertext| N4
end
```

**Sources:**

* [algorithms/ntru/NTRUencrypt.py L6-L130](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUencrypt.py#L6-L130)
* [algorithms/ntru/NTRUdecrypt.py L7-L278](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L7-L278)
* [algorithms/paillier/paillier.py L71-L195](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L71-L195)
* [algorithms/paillier/paillier.py L442-L752](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L442-L752)
* [algorithms/tfhe/keys.py L46-L106](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L46-L106)
* [algorithms/tfhe/boot_gates.py L22-L353](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L22-L353)

---

## Cryptographic Operations Matrix

| System | Encryption | Decryption | Addition | Multiplication | Boolean Ops | Arbitrary Computation |
| --- | --- | --- | --- | --- | --- | --- |
| **NTRU** | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ |
| **Paillier** | ✓ | ✓ | ✓ | Scalar only | ✗ | ✗ |
| **TFHE** | ✓ | ✓ | Via gates | Via gates | ✓ | ✓ |

### NTRU: Basic Public-Key Encryption

NTRU provides only encryption and decryption operations via `NTRUencrypt.encrypt()` and `NTRUdecrypt.decrypt()`. No homomorphic operations are supported.

**Key Classes:**

* `NTRUencrypt` - handles encryption operations
* `NTRUdecrypt` - handles key generation and decryption

**Sources:**

* [algorithms/ntru/NTRUencrypt.py L6-L130](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUencrypt.py#L6-L130)
* [algorithms/ntru/NTRUdecrypt.py L7-L278](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L7-L278)

### Paillier: Additive Homomorphic

Paillier supports homomorphic addition of encrypted numbers and scalar multiplication through operator overloading in the `EncryptedNumber` class.

**Supported Operations:**

* `EncryptedNumber.__add__()` - add two encrypted numbers or add plaintext to encrypted
* `EncryptedNumber.__mul__()` - multiply encrypted number by plaintext scalar
* `EncryptedNumber.__sub__()` - subtract via addition of negation
* `EncryptedNumber.__truediv__()` - divide by plaintext scalar

**Sources:**

* [algorithms/paillier/paillier.py L490-L530](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L490-L530)

### TFHE: Fully Homomorphic

TFHE provides complete boolean circuit evaluation through bootstrapped gates in `boot_gates.py`.

**Available Gates:**

* Basic: `NAND()`, `AND()`, `OR()`, `XOR()`, `XNOR()`, `NOT()`, `NOR()`
* Composite: `ANDNY()`, `ANDYN()`, `ORNY()`, `ORYN()`
* Advanced: `MUX()` - multiplexer for conditional selection

**Sources:**

* [algorithms/tfhe/boot_gates.py L22-L353](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L22-L353)

---

## Data Type Support

```mermaid
flowchart TD

TS1["numpy.ndarray[bool]"]
TS2["mod_switch_to_torus32()"]
TS3["±1/8 encoding"]
TS4["lwe_sym_encrypt()"]
TS5["LWESampleArray(a, b, variance)"]
TS6["lwe_phase()"]
TS7["numpy.ndarray[bool]"]
PS1["int / float"]
PS2["EncodedNumber.encode()"]
PS3["EncodedNumber(encoding, exponent)"]
PS4["raw_encrypt()"]
PS5["EncryptedNumber(ciphertext, exponent)"]
PS6["raw_decrypt()"]
PS7["EncodedNumber"]
PS8["decode()"]
PS9["int / float"]
NS1["Python str"]
NS2["str2bit()"]
NS3["numpy.ndarray[int](binary)"]
NS4["Block splittingN coefficients"]
NS5["encrypt()"]
NS6["Ciphertext blocks(space-separated)"]
NS7["decrypt()"]
NS8["bit2str()"]
NS9["Python str"]

    PS7 --> PS8
    PS8 --> PS9
subgraph TFHE_Data_Flow ["TFHE Data Flow"]
    TS1
    TS2
    TS3
    TS4
    TS5
    TS6
    TS7
    PS1
    PS2
    PS3
    PS4
    PS5
    PS6
    PS7
    NS1
    NS2
    NS3
    NS4
    NS5
    NS6
    NS7
    NS8
    NS9
    TS1 --> TS2
    TS2 --> TS3
    TS3 --> TS4
    TS4 --> TS5
    TS5 --> TS6
    TS6 --> TS7
    PS1 --> PS2
    PS2 --> PS3
    PS3 --> PS4
    PS4 --> PS5
    PS5 --> PS6
    PS6 --> PS7
    NS1 --> NS2
    NS2 --> NS3
    NS3 --> NS4
    NS4 --> NS5
    NS5 --> NS6
    NS6 --> NS7
    NS7 --> NS8
    NS8 --> NS9
end

subgraph Paillier_Data_Flow ["Paillier Data Flow"]
    PS9
end

subgraph NTRU_Data_Flow ["NTRU Data Flow"]
    PS8
end
```

| System | Input Type | Encoding | Ciphertext Type | Output Type |
| --- | --- | --- | --- | --- |
| **NTRU** | `str` | Binary array via `str2bit()` | Space-separated integers | `str` |
| **Paillier** | `int`, `float` | Fixed-precision via `EncodedNumber.encode()` | Single integer modulo n² | `int`, `float` |
| **TFHE** | `numpy.ndarray[bool]` | Torus32 via `mod_switch_to_torus32()` | `LWESampleArray` structure | `numpy.ndarray[bool]` |

**Sources:**

* [algorithms/ntru/NTRUencrypt.py L103-L128](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUencrypt.py#L103-L128)
* [algorithms/ntru/NTRUdecrypt.py L259-L276](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L259-L276)
* [algorithms/paillier/encoding.py L111-L199](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L111-L199)
* [algorithms/paillier/encoding.py L201-L233](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L201-L233)
* [algorithms/tfhe/keys.py L82-L101](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L82-L101)
* [algorithms/tfhe/numeric_functions.py L122-L135](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py#L122-L135)

---

## Key Structure and Security

```mermaid
flowchart TD

TK1["TFHEParameters128-bit security"]
TK2["tfhe_key_pair()"]
TK3["TFHESecretKeyLWEKey + TGSWKey"]
TK4["TFHECloudKeyLWEBootstrappingKeyFFT"]
PK1["DEFAULT_KEYSIZE=3072"]
PK2["generate_paillier_keypair()"]
PK3["PaillierPrivateKeyp, q, hp, hq, p_inverse"]
PK4["PaillierPublicKeyn=p*q, g=n+1"]
PK5["PaillierPrivateKeyring(optional)"]
NK1["N=503p=3q=256"]
NK2["genPubPriv()"]
NK3["Private Keyf, fp, fq, gpolynomials"]
NK4["Public Keyh = pfqg mod q"]
NK5[".priv file"]
NK6[".pub file"]

    PK3 --> PK5
subgraph TFHE_Key_Structure ["TFHE Key Structure"]
    TK1
    TK2
    TK3
    TK4
    PK1
    PK2
    PK3
    PK4
    NK1
    NK2
    NK3
    NK4
    NK5
    NK6
    TK1 --> TK2
    TK2 --> TK3
    TK2 --> TK4
    PK1 --> PK2
    PK2 --> PK3
    PK2 --> PK4
    NK1 --> NK2
    NK2 --> NK3
    NK2 --> NK4
    NK3 --> NK5
    NK4 --> NK6
end

subgraph Paillier_Key_Structure ["Paillier Key Structure"]
    PK5
end

subgraph NTRU_Key_Structure ["NTRU Key Structure"]
end
```

### NTRU Security Parameters

Default parameters in `NTRUdecrypt.__init__()`:

* **N=503** (prime, polynomial ring degree)
* **p=3** (small modulus)
* **q=256** (large modulus)
* **df=61**, **dg=20**, **d=18** (sparsity parameters)

Security relies on the hardness of lattice problems in polynomial rings modulo X^N-1.

**Sources:**

* [algorithms/ntru/NTRUdecrypt.py L18-L48](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L18-L48)
* [algorithms/ntru/NTRUdecrypt.py L54-L127](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L54-L127)

### Paillier Security Parameters

Default key size set by `DEFAULT_KEYSIZE=3072` bits, providing approximately 128 bits of security according to [keylength.com](https://www.keylength.com/en/4/).

**Key Generation:** `generate_paillier_keypair()` selects two large primes p and q where n=p*q has exactly `n_length` bits.

**Key Components:**

* Public: n, g=n+1, nsquare=n²
* Private: p, q, precomputed values for Chinese Remainder Theorem optimization

**Sources:**

* [algorithms/paillier/paillier.py L34-L68](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L34-L68)
* [algorithms/paillier/paillier.py L86-L100](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L86-L100)
* [algorithms/paillier/paillier.py L217-L236](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L217-L236)

### TFHE Security Parameters

`TFHEParameters.__init__()` implements 128-bit security parameters:

* **N=1024** (TLWE dimension)
* **n=500** (LWE dimension)
* **k=1** (TLWE ring count)
* Noise parameters: `ks_stdev`, `bk_stdev`, `max_stdev`

**Key Separation:**

* `TFHESecretKey` - holds LWE and TGSW keys for encryption/decryption
* `TFHECloudKey` - holds bootstrapping key in FFT form for homomorphic operations without exposing secret

**Sources:**

* [algorithms/tfhe/keys.py L13-L44](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L13-L44)
* [algorithms/tfhe/keys.py L46-L59](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L46-L59)
* [algorithms/tfhe/keys.py L67-L79](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L67-L79)

---

## Performance Characteristics

```mermaid
flowchart TD

P1["NTRUFast"]
P2["Encrypt/Decrypt"]
P3["PaillierMedium"]
P4["Encrypt/Decrypt"]
P5["Homomorphic Ops"]
P6["TFHESlow"]
P7["Encrypt/Decrypt"]
P8["Gate Operations"]
subgraph Operation_Complexity ["Operation Complexity"]
    P1
    P2
    P3
    P4
    P5
    P6
    P7
    P8
    P1 -->|Polynomial opsO(N log N)| P2
    P3 -->|Modular expO(log n)³| P4
    P3 -->|Modular multFast| P5
    P6 -->|LWE encryptionFast| P7
    P6 -->|BootstrappingFFT, Very Slow| P8
end
```

### NTRU Performance Profile

**Strengths:**

* Fast encryption/decryption using polynomial operations
* Polynomial multiplication via `sympy.Poly` operations
* Efficient for bulk string encryption

**Bottlenecks:**

* Key generation requires finding invertible polynomial f (up to 100 attempts in `genfg()`)
* Polynomial inversion via extended Euclidean algorithm in `poly_inv()`

**Sources:**

* [algorithms/ntru/NTRUdecrypt.py L150-L166](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L150-L166)
* [algorithms/ntru/NTRUutil.py L14-L110](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L14-L110)
* [algorithms/ntru/NTRUencrypt.py L83-L101](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUencrypt.py#L83-L101)

### Paillier Performance Profile

**Strengths:**

* Fast homomorphic operations (modular multiplication)
* Optional `gmpy2` library acceleration for large integer arithmetic
* Chinese Remainder Theorem optimization in `raw_decrypt()`

**Bottlenecks:**

* Key generation requires large prime finding
* Encryption/decryption require modular exponentiation

**Optimization Detection:**

```
# util.py lines 10-21
try:
    import gmpy2
    HAVE_GMP = True
except ImportError:
    HAVE_GMP = False

# Threshold-based usage in powmod()
if HAVE_GMP and a.bit_length() > 1024:
    return int(gmpy2.powmod(a, b, c))
```

**Sources:**

* [algorithms/paillier/paillier.py L328-L354](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L328-L354)
* [algorithms/paillier/util.py L10-L21](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L10-L21)
* [algorithms/paillier/util.py L24-L57](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L24-L57)

### TFHE Performance Profile

**Strengths:**

* Fast LWE encryption (linear operations)
* Unlimited computation depth via bootstrapping

**Bottlenecks:**

* Bootstrapping is very expensive (FFT operations on degree-1024 polynomials)
* Each gate operation requires bootstrapping to refresh noise
* `tfhe_bootstrap_fft()` performs blind rotation and key switching

**Performance Note:** TFHE gates are 3-5 orders of magnitude slower than native boolean operations but enable computation on encrypted data.

**Sources:**

* [algorithms/tfhe/lwe_bootstrapping.py L1-L185](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe_bootstrapping.py#L1-L185)
* [algorithms/tfhe/boot_gates.py L22-L353](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L22-L353)

---

## Dependency and Integration Requirements

| System | Required | Optional | CLI Tools | File I/O |
| --- | --- | --- | --- | --- |
| **NTRU** | numpy, sympy | None | None | `.pub`, `.priv` key files |
| **Paillier** | numpy | gmpy2, PyCrypto | `pheutil` command | None (in-memory keys) |
| **TFHE** | numpy | None | None | None (in-memory keys) |

### NTRU Dependencies

```
# NTRUutil.py imports
import numpy as np
from sympy import symbols, Poly, GF, gcd, factor
from sympy.abc import x
```

Requires `sympy` for Galois field polynomial operations and symbolic computation.

**Sources:**

* [algorithms/ntru/NTRUutil.py L1-L4](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L1-L4)

### Paillier Dependencies

```
# util.py conditional imports
try:
    import gmpy2
    HAVE_GMP = True
except ImportError:
    HAVE_GMP = False

try:
    from Crypto.Util import number
    HAVE_CRYPTO = True
except ImportError:
    HAVE_CRYPTO = False
```

**CLI Tool:** The `pheutil` command provides key generation, encryption, decryption, and homomorphic operations via command line.

```
pheutil genpkey -s 2048 > key.json
pheutil encrypt key.json 42 > encrypted.json
pheutil add encrypted1.json encrypted2.json > sum.json
```

**Sources:**

* [algorithms/paillier/util.py L10-L21](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L10-L21)
* [algorithms/paillier/command_line.py L1-L220](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L1-L220)

### TFHE Dependencies

Pure numpy implementation with no optional dependencies. All cryptographic primitives implemented from scratch including FFT operations in `polynomials.py`.

**Sources:**

* [algorithms/tfhe/polynomials.py L1-L223](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/polynomials.py#L1-L223)

---

## Use Case Selection Matrix

```mermaid
flowchart TD

Start["Select Encryption System"]
Q1["Need operationson encrypted data?"]
NTRU_Choice["NTRU"]
Q2["What type ofoperations?"]
Q3["Need fastperformance?"]
Paillier_Choice["Paillier"]
Q4["Performanceacceptable?"]
TFHE_Choice["TFHE"]
Consider["Consider alternativeor hybrid approach"]
NTRU_Apps["• Secure messaging• File encryption• Key exchange"]
Paillier_Apps["• Secure voting• Private aggregation• Encrypted search• Financial data"]
TFHE_Apps["• Privacy-preserving ML• Secure computation• Encrypted decision trees• Boolean circuits"]

    Start --> Q1
    Q1 -->|Yes| Q2
    Q2 -->|Numeric sums,weighted averages| Q3
    Q2 -->|Boolean logic,arbitrary circuits| Q4
    Q4 -->|No| Consider
```

### NTRU: Secure Communication

**Ideal For:**

* Encrypting text messages or files
* Key exchange protocols
* Scenarios requiring only confidentiality

**Not Suitable For:**

* Any computation on encrypted data
* Numeric operations
* Protocol requiring homomorphic properties

**Example Workflow:**

```
# Key generation
dec = NTRUdecrypt(N=503, p=3, q=256)
dec.genPubPriv("mykey")

# Encryption
enc = NTRUencrypt()
enc.readPub("mykey.pub")
enc.encryptString("Secret message")

# Decryption
dec.readPriv("mykey.priv")
dec.decryptString(enc.Me)
```

**Sources:**

* [algorithms/ntru/NTRUdecrypt.py L232-L241](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L232-L241)
* [algorithms/ntru/NTRUencrypt.py L39-L54](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUencrypt.py#L39-L54)
* [algorithms/ntru/NTRUencrypt.py L103-L128](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUencrypt.py#L103-L128)

### Paillier: Private Data Aggregation

**Ideal For:**

* Encrypted database queries
* Secure multi-party sum computation
* Private statistical analysis
* Encrypted machine learning (linear operations)
* E-voting systems

**Limitations:**

* No encrypted-encrypted multiplication
* Precision limited by exponent management
* Not suitable for arbitrary computation

**Example Workflow:**

```
# Key generation
public_key, private_key = generate_paillier_keypair(n_length=3072)

# Encrypt multiple values
encrypted_values = [public_key.encrypt(x) for x in [10, 20, 30]]

# Homomorphic sum
encrypted_sum = sum(encrypted_values)

# Decrypt result
plaintext_sum = private_key.decrypt(encrypted_sum)  # 60
```

**CLI Workflow:**

```
# Generate keys
pheutil genpkey -s 2048 > private.json
pheutil extractpub private.json > public.json

# Encrypt data
echo "100" | pheutil encrypt public.json > enc1.json
echo "200" | pheutil encrypt public.json > enc2.json

# Compute on encrypted data
pheutil add enc1.json enc2.json > sum.json

# Decrypt result
pheutil decrypt private.json sum.json
```

**Sources:**

* [algorithms/paillier/paillier.py L37-L68](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L37-L68)
* [algorithms/paillier/paillier.py L145-L176](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L145-L176)
* [algorithms/paillier/paillier.py L490-L530](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L490-L530)
* [algorithms/paillier/command_line.py L1-L220](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L1-L220)

### TFHE: Fully Private Computation

**Ideal For:**

* Arbitrary boolean circuit evaluation
* Privacy-preserving machine learning inference
* Encrypted decision trees and neural networks
* Secure function evaluation
* Cloud computing on sensitive data

**Trade-offs:**

* Very slow compared to plaintext operations
* High computational cost per gate
* Suitable only when privacy is paramount

**Example Workflow:**

```
# Key generation
rng = numpy.random.RandomState(seed=42)
secret_key, cloud_key = tfhe_key_pair(rng)

# Encrypt boolean values
plaintext = numpy.array([True, False, True])
ciphertext = tfhe_encrypt(rng, secret_key, plaintext)

# Compute encrypted AND gate
result = empty_ciphertext(cloud_key.params, (1,))
AND(cloud_key, result, ciphertext[0:1], ciphertext[2:3])

# Decrypt result
decrypted = tfhe_decrypt(secret_key, result)  # [True]
```

**Sources:**

* [algorithms/tfhe/keys.py L67-L79](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L67-L79)
* [algorithms/tfhe/keys.py L82-L101](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L82-L101)
* [algorithms/tfhe/boot_gates.py L72-L94](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L72-L94)

---

## Implementation Complexity

```mermaid
flowchart TD

T1["numeric_functions.pyTorus arithmetic"]
T2["polynomials.pyFFT operations"]
T3["lwe.pyLWE primitives"]
T4["tlwe.pyTLWE operations"]
T5["tgsw.pyTGSW encryption"]
T6["lwe_bootstrapping.pyBootstrapping"]
T7["boot_gates.pyLogic gates"]
T8["keys.pyKey management"]
P1["util.pyMath primitives"]
P2["encoding.pyNumber encoding"]
P3["paillier.pyCore crypto"]
P4["command_line.pyCLI tool"]
P5["about.pyMetadata"]
P6["init.pyPackage"]
N1["NTRUutil.pyPolynomial utilities"]
N2["NTRUencrypt.pyEncryption logic"]
N3["NTRUdecrypt.pyKey gen + decryption"]
subgraph TFHE_7_Modules ["TFHE: 7 Modules"]
    T7
    T8
end

subgraph Paillier_6_Modules ["Paillier: 6 Modules"]
    T4
    T5
    T6
    P4
    P5
    P6
end

subgraph NTRU_3_Modules ["NTRU: 3 Modules"]
    T1
    T2
    T3
    P1
    P2
    P3
    N1
    N2
    N3
end
```

| System | Lines of Code | Module Count | Core Complexity | Learning Curve |
| --- | --- | --- | --- | --- |
| **NTRU** | ~400 | 3 | Low | Low |
| **Paillier** | ~1200 | 6 | Medium | Low-Medium |
| **TFHE** | ~1800 | 8 | High | High |

### NTRU Simplicity

Minimal implementation focused on core polynomial operations. Easy to understand and modify. No complex bootstrapping or noise management.

**Sources:**

* [algorithms/ntru/NTRUutil.py L1-L140](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L1-L140)
* [algorithms/ntru/NTRUencrypt.py L1-L130](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUencrypt.py#L1-L130)
* [algorithms/ntru/NTRUdecrypt.py L1-L278](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L1-L278)

### Paillier Maturity

Well-structured with clear separation of concerns. Includes production features like operator overloading, encoding abstraction, and CLI tools. Most accessible for practical applications.

**Sources:**

* [algorithms/paillier/paillier.py L1-L753](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L1-L753)
* [algorithms/paillier/encoding.py L1-L266](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/encoding.py#L1-L266)
* [algorithms/paillier/command_line.py L1-L220](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/command_line.py#L1-L220)

### TFHE Sophistication

Complex multi-layer architecture reflecting the sophistication of fully homomorphic encryption. Requires understanding of lattice cryptography, FFT, and bootstrapping theory.

**Sources:**

* [algorithms/tfhe/keys.py L1-L106](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L1-L106)
* [algorithms/tfhe/lwe_bootstrapping.py L1-L185](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe_bootstrapping.py#L1-L185)
* [algorithms/tfhe/boot_gates.py L1-L353](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L1-L353)
* [algorithms/tfhe/polynomials.py L1-L223](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/polynomials.py#L1-L223)

---

## Selection Decision Tree Summary

**Choose NTRU if:**

* You only need encryption/decryption (no computation on ciphertext)
* Working with text/string data
* Performance is important
* Simple implementation is preferred

**Choose Paillier if:**

* You need addition and scalar multiplication on encrypted data
* Working with numeric data (integers or floats)
* Need practical performance for aggregation tasks
* Want production-ready features (CLI, operator overloading)
* Acceptable to leak operation structure (addition vs multiplication)

**Choose TFHE if:**

* You need arbitrary computation on encrypted data
* Working with boolean/bit-level operations
* Privacy is absolutely paramount (even operation types hidden)
* Can tolerate significant computational overhead
* Building privacy-preserving ML or complex secure protocols

**Sources:**

* All files referenced throughout this document