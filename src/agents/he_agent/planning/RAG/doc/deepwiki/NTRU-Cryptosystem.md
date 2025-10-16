# NTRU Cryptosystem

> **Relevant source files**
> * [algorithms/ntru/NTRUdecrypt.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py)
> * [algorithms/ntru/NTRUencrypt.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUencrypt.py)
> * [algorithms/ntru/NTRUutil.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py)
> * [algorithms/ntru/__init__.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/__init__.py)

## Purpose and Scope

This document provides an overview of the NTRU (Nth-degree Truncated polynomial Ring Units) cryptosystem implementation in the py-he repository. NTRU is a lattice-based public-key cryptosystem designed for encryption and decryption of string data. Unlike the other systems in this repository, NTRU does not support homomorphic operations—it provides only basic public-key encryption capabilities for secure communication.

For detailed documentation of specific NTRU components, see:

* Key generation and decryption operations: [NTRU Key Generation and Decryption](/pfsongzw/py-he/2.1-ntru-key-generation-and-decryption)
* Encryption operations: [NTRU Encryption](/pfsongzw/py-he/2.2-ntru-encryption)
* Polynomial utility functions: [NTRU Polynomial Utilities](/pfsongzw/py-he/2.3-ntru-polynomial-utilities)

For comparison with other cryptosystems in this repository, see [Comparison and Selection Guide](/pfsongzw/py-he/5-comparison-and-selection-guide).

**Sources:** [algorithms/ntru/NTRUdecrypt.py L1-L278](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L1-L278)

 [algorithms/ntru/NTRUencrypt.py L1-L130](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUencrypt.py#L1-L130)

 [algorithms/ntru/NTRUutil.py L1-L214](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L1-L214)

## System Architecture

The NTRU implementation consists of three modules that work together to provide public-key encryption:

```mermaid
flowchart TD

DECRYPT["NTRUdecrypt(NTRUdecrypt.py)"]
ENCRYPT["NTRUencrypt(NTRUencrypt.py)"]
UTIL["NTRUutil(NTRUutil.py)"]
KEYGEN["genPubPriv()"]
READPRIV["readPriv()"]
READPUB["readPub()"]
WRITEPRIV["writePriv()"]
WRITEPUB["writePub()"]
ENC["encrypt()"]
DEC["decrypt()"]
ENCSTR["encryptString()"]
DECSTR["decryptString()"]
POLYINV["poly_inv()"]
GENRAND["genRand10()"]
STR2BIT["str2bit()"]
BIT2STR["bit2str()"]

    DECRYPT -->|uses| KEYGEN
    DECRYPT -->|uses| READPRIV
    DECRYPT -->|uses| WRITEPRIV
    DECRYPT -->|uses| DEC
    DECRYPT -->|uses| DECSTR
    ENCRYPT -->|uses| READPUB
    ENCRYPT -->|uses| ENC
    ENCRYPT -->|uses| ENCSTR
    KEYGEN --> POLYINV
    KEYGEN --> GENRAND
    DEC --> POLYINV
    ENC --> GENRAND
    ENCSTR --> STR2BIT
    ENCSTR --> GENRAND
    DECSTR --> BIT2STR
subgraph Polynomial_Utilities ["Polynomial Utilities"]
    POLYINV
    GENRAND
    STR2BIT
    BIT2STR
end

subgraph Core_Operations ["Core Operations"]
    ENC
    DEC
    ENCSTR
    DECSTR
end

subgraph Key_Management ["Key Management"]
    KEYGEN
    READPRIV
    READPUB
    WRITEPRIV
    WRITEPUB
end

subgraph NTRU_System_Modules ["NTRU System Modules"]
    DECRYPT
    ENCRYPT
    UTIL
    DECRYPT -->|uses| UTIL
    ENCRYPT -->|uses| UTIL
end
```

**Sources:** [algorithms/ntru/NTRUdecrypt.py L7-L278](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L7-L278)

 [algorithms/ntru/NTRUencrypt.py L6-L130](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUencrypt.py#L6-L130)

 [algorithms/ntru/NTRUutil.py L1-L214](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L1-L214)

## Cryptographic Primitives

### Polynomial Ring Structure

NTRU operates in the polynomial ring **Z[X]/(X^N - 1)** where N is a prime number. All polynomial operations are performed modulo the ideal polynomial **I = X^N - 1**.

```mermaid
flowchart TD

RING["Z[X] / (X^N - 1)"]
IDEAL["I = X^N - 1"]
ARRAY["np.array coefficients"]
SYMPY["sympy.Poly objects"]
MODP["Operations mod p"]
MODQ["Operations mod q"]

    ARRAY --> SYMPY
    SYMPY --> MODP
    SYMPY --> MODQ
subgraph Modular_Reductions ["Modular Reductions"]
    MODP
    MODQ
end

subgraph Polynomial_Representations ["Polynomial Representations"]
    SYMPY
end

subgraph Polynomial_Ring ["Polynomial Ring"]
    RING
    IDEAL
    ARRAY
    RING --> IDEAL
end
```

The ideal polynomial is stored as an array: `I[N] = -1`, `I[0] = 1`, with all other elements zero ([algorithms/ntru/NTRUdecrypt.py L46-L48](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L46-L48)

).

**Sources:** [algorithms/ntru/NTRUdecrypt.py L46-L48](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L46-L48)

 [algorithms/ntru/NTRUencrypt.py L28-L31](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUencrypt.py#L28-L31)

### Parameter System

NTRU encryption relies on five primary parameters:

| Parameter | Symbol | Default Value | Constraints | Purpose |
| --- | --- | --- | --- | --- |
| Ring order | `N` | 503 | Must be prime | Degree of polynomial ring |
| Small modulus | `p` | 3 | Coprime with q, 8p ≤ q | Modulus for private key inverse |
| Large modulus | `q` | 256 | Power of 2, coprime with p | Modulus for public key operations |
| f density | `df` | 61 | 2×df ≤ N | Number of ±1 coefficients in f |
| g density | `dg` | 20 | 2×dg ≤ N | Number of ±1 coefficients in g |
| r density | `dr` (or `d`) | 18 | 2×dr ≤ N | Number of ±1 coefficients in r |

Parameter validation occurs in the `setNpq()` method ([algorithms/ntru/NTRUdecrypt.py L54-L127](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L54-L127)

):

* **N must be prime** (checked via `checkPrime()` from NTRUutil)
* **8p ≤ q** (security requirement from NTRU specification)
* **gcd(p, q) = 1** (p and q must be coprime)
* **Density constraints**: 2×df ≤ N, 2×dg ≤ N, 2×dr ≤ N

**Sources:** [algorithms/ntru/NTRUdecrypt.py L18-L37](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L18-L37)

 [algorithms/ntru/NTRUdecrypt.py L54-L127](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L54-L127)

 [algorithms/ntru/NTRUencrypt.py L11-L19](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUencrypt.py#L11-L19)

### Key Components

```mermaid
flowchart TD

F["f: N coefficientsdf ones, df-1 negative ones"]
FP["fp: inverse of f mod p"]
FQ["fq: inverse of f mod q"]
G["g: N coefficientsdg ones, dg negative ones"]
H["h = p × fq × g mod (q, X^N-1)"]
R["r: N coefficientsdr ones, dr negative ones(random per encryption)"]
ENC["Encryption"]

    FQ --> H
    G --> H
    R -->|used in| ENC
    H -->|used in| ENC
subgraph Blinding_Polynomial ["Blinding Polynomial"]
    R
end

subgraph Public_Key ["Public Key"]
    H
end

subgraph Private_Key_Polynomials ["Private Key Polynomials"]
    F
    FP
    FQ
    G
    F --> FP
    F --> FQ
end
```

The private key consists of four polynomials stored in `NTRUdecrypt`:

* `self.f`: Base private polynomial ([algorithms/ntru/NTRUdecrypt.py 39](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L39-L39) )
* `self.fp`: Inverse of f modulo p ([algorithms/ntru/NTRUdecrypt.py 40](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L40-L40) )
* `self.fq`: Inverse of f modulo q ([algorithms/ntru/NTRUdecrypt.py 41](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L41-L41) )
* `self.g`: Secondary private polynomial ([algorithms/ntru/NTRUdecrypt.py 42](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L42-L42) )

The public key `h` is computed as **h = p × fq × g mod (q, X^N-1)** ([algorithms/ntru/NTRUdecrypt.py L168-L174](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L168-L174)

).

**Sources:** [algorithms/ntru/NTRUdecrypt.py L39-L43](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L39-L43)

 [algorithms/ntru/NTRUdecrypt.py L168-L174](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L168-L174)

 [algorithms/ntru/NTRUencrypt.py L21-L26](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUencrypt.py#L21-L26)

## Data Flow

### Encryption Pipeline

```mermaid
flowchart TD

INPUT["Plaintext String"]
STR2BIT["str2bit()Convert to binary array"]
PAD["padArr()Pad to N×k length"]
BLOCK["Split intoN-coefficient blocks"]
LOOP["For each block"]
GENR["genr()Generate random r"]
SETM["setM()Set message block"]
ENCRYPT["encrypt()e = r×h + m mod (q, I)"]
ARR2STR["arr2str()Convert to string"]
CONCAT["Concatenate blocks"]
OUTPUT["Ciphertext String"]
PUBKEY["Public Key h"]

    INPUT --> STR2BIT
    STR2BIT --> PAD
    PAD --> BLOCK
    BLOCK --> LOOP
    LOOP --> GENR
    GENR --> SETM
    SETM -->|used by| ENCRYPT
    ENCRYPT --> ARR2STR
    ARR2STR --> CONCAT
    CONCAT --> OUTPUT
    PUBKEY -->|used by| ENCRYPT
```

The `encryptString()` method ([algorithms/ntru/NTRUencrypt.py L103-L128](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUencrypt.py#L103-L128)

) performs the following steps:

1. **Convert to binary**: String → binary array using `str2bit()`
2. **Pad**: Ensure length is multiple of N
3. **Block splitting**: Divide into N-coefficient chunks
4. **Per-block encryption**: * Generate fresh random polynomial `r` via `genr()` * Encrypt using formula: **e = r × h + m mod (q, X^N-1)**
5. **Concatenation**: Join encrypted blocks into output string

**Sources:** [algorithms/ntru/NTRUencrypt.py L103-L128](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUencrypt.py#L103-L128)

 [algorithms/ntru/NTRUencrypt.py L83-L101](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUencrypt.py#L83-L101)

 [algorithms/ntru/NTRUencrypt.py L56-L60](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUencrypt.py#L56-L60)

### Decryption Pipeline

```mermaid
flowchart TD

INPUT["Ciphertext String"]
PARSE["np.fromstring()Parse to array"]
CHECK["Verify length ismultiple of N"]
SPLIT["Split intoN-coefficient blocks"]
LOOP["For each block"]
DECRYPT["decrypt()Apply decryption formula"]
PADARR["padArr()Pad to N coefficients"]
CONCAT["Concatenate blocks"]
BIT2STR["bit2str()Convert to string"]
OUTPUT["Plaintext String"]
PRIVKEY["Private Key f, fp"]

    INPUT --> PARSE
    PARSE --> CHECK
    CHECK --> SPLIT
    SPLIT --> LOOP
    LOOP -->|used by| DECRYPT
    DECRYPT --> PADARR
    PADARR --> CONCAT
    CONCAT --> BIT2STR
    BIT2STR --> OUTPUT
    PRIVKEY -->|used by| DECRYPT
```

The decryption formula ([algorithms/ntru/NTRUdecrypt.py L243-L256](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L243-L256)

) performs:

1. **a = f × e mod (q, X^N-1)**: Multiply ciphertext by private polynomial f
2. **b = a mod p**: Reduce coefficients modulo p
3. **m = fp × b mod (p, X^N-1)**: Multiply by inverse of f modulo p to recover message

String decryption via `decryptString()` ([algorithms/ntru/NTRUdecrypt.py L259-L277](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L259-L277)

) processes blocks and uses `bit2str()` to convert the final binary array back to text.

**Sources:** [algorithms/ntru/NTRUdecrypt.py L243-L256](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L243-L256)

 [algorithms/ntru/NTRUdecrypt.py L259-L277](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L259-L277)

## Key File Format

NTRU provides file-based key persistence with human-readable formats.

### Public Key File Format

```
# p ::: 3
# q ::: 256
# N ::: 503
# d ::: 18
# h ::: [space-separated h coefficients]
```

Generated by `writePub()` ([algorithms/ntru/NTRUdecrypt.py L177-L183](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L177-L183)

) and read by `readPub()` ([algorithms/ntru/NTRUdecrypt.py L186-L198](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L186-L198)

 and [algorithms/ntru/NTRUencrypt.py L39-L53](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUencrypt.py#L39-L53)

).

### Private Key File Format

```
# p ::: 3
# q ::: 256
# N ::: 503
# df ::: 61
# dg ::: 20
# d ::: 18
# f/fp/fq/g :::
[space-separated f coefficients]
[space-separated fp coefficients]
[space-separated fq coefficients]
[space-separated g coefficients]
```

Generated by `writePriv()` ([algorithms/ntru/NTRUdecrypt.py L201-L208](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L201-L208)

) and read by `readPriv()` ([algorithms/ntru/NTRUdecrypt.py L211-L229](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L211-L229)

).

**Sources:** [algorithms/ntru/NTRUdecrypt.py L177-L229](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L177-L229)

 [algorithms/ntru/NTRUencrypt.py L39-L53](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUencrypt.py#L39-L53)

## Polynomial Operations and Invertibility

The security and correctness of NTRU depend on the invertibility of polynomial `f` in two different modular rings:

```mermaid
flowchart TD

F["Polynomial f"]
INVP["poly_inv(f, I, p)Compute fp"]
INVQ["poly_inv(f, I, q)Compute fq"]
CHECKP["Inverseexists?"]
CHECKQ["Inverseexists?"]
FP["fp: inverse mod p"]
RETRY["Regenerate f(up to 100 attempts)"]
FQ["fq: inverse mod q"]
SUCCESS["Valid key pair"]

    F --> INVP
    F --> INVQ
    INVP -->|Yes| CHECKP
    INVQ -->|No| CHECKQ
    CHECKP -->|Yes| FP
    CHECKP -->|No| RETRY
    CHECKQ -->|Yes| FQ
    CHECKQ -->|No| RETRY
    RETRY -->|Yes| F
    FP -->|Yes| SUCCESS
    FQ -->|Yes| SUCCESS
```

The `invf()` method ([algorithms/ntru/NTRUdecrypt.py L129-L147](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L129-L147)

) computes both inverses using the `poly_inv()` utility function. Key generation via `genfg()` ([algorithms/ntru/NTRUdecrypt.py L150-L165](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L150-L165)

) attempts up to 100 times to find an invertible `f`.

The `poly_inv()` function ([algorithms/ntru/NTRUutil.py L33-L83](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L33-L83)

) handles two cases:

* **Prime modulus**: Uses sympy's `invert()` directly in GF(p)
* **Power-of-2 modulus**: Uses Hensel lifting algorithm to compute inverse from GF(2) up to GF(2^k)

**Sources:** [algorithms/ntru/NTRUdecrypt.py L129-L165](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L129-L165)

 [algorithms/ntru/NTRUutil.py L33-L83](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L33-L83)

## Random Polynomial Generation

NTRU uses specially structured "ternary" polynomials with coefficients from {-1, 0, 1}:

```mermaid
flowchart TD

INPUT["Parameters:L=lengthP=num positiveM=num negative"]
ZEROS["Create array of L zeros"]
POPULATE["Set first P elements to 1Set next M elements to -1"]
SHUFFLE["np.random.shuffle()"]
OUTPUT["Random ternary polynomial"]
F_GEN["f polynomialgenRand10(N, df, df-1)"]
G_GEN["g polynomialgenRand10(N, dg, dg)"]
R_GEN["r polynomialgenRand10(N, dr, dr)"]
subgraph Usage ["Usage"]
    F_GEN
    G_GEN
    R_GEN
end

subgraph genRand10_Function ["genRand10 Function"]
    INPUT
    ZEROS
    POPULATE
    SHUFFLE
    OUTPUT
    INPUT --> ZEROS
    ZEROS --> POPULATE
    POPULATE --> SHUFFLE
    SHUFFLE --> OUTPUT
end
```

The `genRand10()` function ([algorithms/ntru/NTRUutil.py L96-L136](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L96-L136)

) creates polynomials with:

* **P** coefficients equal to +1
* **M** coefficients equal to -1
* **L - P - M** coefficients equal to 0

These are randomly shuffled to ensure unpredictability. This structure is essential for NTRU's security properties.

**Sources:** [algorithms/ntru/NTRUutil.py L96-L136](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L96-L136)

 [algorithms/ntru/NTRUdecrypt.py L150-L165](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L150-L165)

 [algorithms/ntru/NTRUencrypt.py L56-L60](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUencrypt.py#L56-L60)

## String Encoding and Decoding

NTRU converts between string and binary representations using two utility functions:

| Function | Input | Output | Purpose |
| --- | --- | --- | --- |
| `str2bit()` | String | Binary array (0s and 1s) | Encode text for encryption |
| `bit2str()` | Binary array | String | Decode after decryption |

The `str2bit()` function ([algorithms/ntru/NTRUutil.py L162-L176](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L162-L176)

) converts a string to binary by:

1. Encoding string to bytes
2. Converting bytes to integer
3. Converting integer to binary representation
4. Removing "0b" prefix and returning as integer array

The `bit2str()` function ([algorithms/ntru/NTRUutil.py L180-L211](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L180-L211)

) reverses the process:

1. Pads array to multiple of 8 bits
2. Processes 8-bit chunks from right to left
3. Converts each chunk to a character
4. Concatenates to form output string

**Sources:** [algorithms/ntru/NTRUutil.py L162-L211](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L162-L211)

## Dependencies

The NTRU implementation relies on two external libraries:

```mermaid
flowchart TD

DECRYPT["NTRUdecrypt"]
ENCRYPT["NTRUencrypt"]
UTIL["NTRUutil"]
NUMPY["numpyArray operations andpolynomial coefficient storage"]
SYMPY["sympyPolynomial algebra inGalois fields GF(p)"]

    DECRYPT --> NUMPY
    DECRYPT --> SYMPY
    ENCRYPT --> NUMPY
    ENCRYPT --> SYMPY
    UTIL --> NUMPY
    UTIL --> SYMPY
subgraph External_Libraries ["External Libraries"]
    NUMPY
    SYMPY
end

subgraph NTRU_Modules ["NTRU Modules"]
    DECRYPT
    ENCRYPT
    UTIL
end
```

* **numpy**: Used for array storage, manipulation, and random shuffling ([algorithms/ntru/NTRUdecrypt.py 1](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L1-L1)  [algorithms/ntru/NTRUencrypt.py 1](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUencrypt.py#L1-L1)  [algorithms/ntru/NTRUutil.py 1](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L1-L1) )
* **sympy**: Provides polynomial algebra operations in Galois fields, including polynomial multiplication, modular reduction, and inversion ([algorithms/ntru/NTRUutil.py 6](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L6-L6) )

**Sources:** [algorithms/ntru/NTRUdecrypt.py L1-L5](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUdecrypt.py#L1-L5)

 [algorithms/ntru/NTRUencrypt.py L1-L4](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUencrypt.py#L1-L4)

 [algorithms/ntru/NTRUutil.py L1-L6](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L1-L6)