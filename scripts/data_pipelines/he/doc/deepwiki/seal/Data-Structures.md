# Data Structures

> **Relevant source files**
> * [native/src/seal/ciphertext.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.cpp)
> * [native/src/seal/ciphertext.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h)
> * [native/src/seal/encryptionparams.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.cpp)
> * [native/src/seal/encryptionparams.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.h)
> * [native/src/seal/evaluator.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp)
> * [native/src/seal/evaluator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h)
> * [native/src/seal/kswitchkeys.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/kswitchkeys.h)
> * [native/src/seal/plaintext.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/plaintext.h)
> * [native/src/seal/publickey.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/publickey.h)
> * [native/src/seal/secretkey.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/secretkey.h)
> * [native/src/seal/serialization.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.cpp)
> * [native/src/seal/serialization.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.h)
> * [native/src/seal/util/iterator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h)
> * [native/src/seal/util/streambuf.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/streambuf.h)

This page documents the core data structure classes in Microsoft SEAL that store encrypted data, plaintext data, and cryptographic keys. These classes define the memory layout, metadata, and serialization formats used throughout the library.

For information about encoding data into plaintexts, see [Encoders - Data Encoding](/pfsongzw/SEAL/4.4-encoders-data-encoding). For operations that manipulate these data structures, see [Evaluator - Homomorphic Operations](/pfsongzw/SEAL/4.3-evaluator-homomorphic-operations).

## Overview

Microsoft SEAL provides five primary data structure classes that users interact with:

| Class | Purpose | Stored As |
| --- | --- | --- |
| `Ciphertext` | Encrypted data | 2+ RNS polynomials |
| `Plaintext` | Plaintext data | 1 polynomial (BFV/BGV) or RNS polynomial (CKKS) |
| `SecretKey` | Secret key | 1 polynomial |
| `PublicKey` | Public key | 2 RNS polynomials (stored as Ciphertext) |
| `RelinKeys` / `GaloisKeys` | Evaluation keys | Vector of key-switching keys |

All data structures support serialization with optional compression (ZLIB or Zstandard) and carry metadata to validate compatibility with encryption parameters.

**Sources:** [native/src/seal/ciphertext.h L24-L54](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h#L24-L54)

 [native/src/seal/plaintext.h L25-L55](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/plaintext.h#L25-L55)

 [native/src/seal/secretkey.h L19-L31](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/secretkey.h#L19-L31)

 [native/src/seal/publickey.h L13-L25](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/publickey.h#L13-L25)

## Class Hierarchy and Relationships

```mermaid
flowchart TD

subgraph Underlying_Storage ["Underlying Storage"]
end

subgraph Key_Switching_Keys ["Key Switching Keys"]
end

subgraph Core_Data_Structures ["Core Data Structures"]
end

Ciphertext["Ciphertext2+ polynomialsencrypted data"]
Plaintext["Plaintext1 polynomialplaintext data"]
SecretKey["SecretKeycontains Plaintextsecret polynomial"]
PublicKey["PublicKeycontains Ciphertext2 polynomials"]
KSwitchKeys["KSwitchKeysbase classvector of PublicKey"]
RelinKeys["RelinKeysrelinearization keysfor size reduction"]
GaloisKeys["GaloisKeysrotation keysfor permutations"]
DynArray["DynArray<uint64_t>dynamic arraymemory pool allocation"]

    SecretKey --> Plaintext
    PublicKey --> Ciphertext
    KSwitchKeys --> PublicKey
    RelinKeys --> KSwitchKeys
    GaloisKeys --> KSwitchKeys
    Ciphertext --> DynArray
    Plaintext --> DynArray
```

**Sources:** [native/src/seal/ciphertext.h L55-L58](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h#L55-L58)

 [native/src/seal/plaintext.h L56-L59](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/plaintext.h#L56-L59)

 [native/src/seal/secretkey.h L32-L96](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/secretkey.h#L32-L96)

 [native/src/seal/publickey.h L26-L79](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/publickey.h#L26-L79)

 [native/src/seal/kswitchkeys.h L36-L101](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/kswitchkeys.h#L36-L101)

## Ciphertext Structure

The `Ciphertext` class stores encrypted data as an array of polynomials in RNS (Residue Number System) form. Each polynomial is represented modulo all primes in the coefficient modulus.

### Memory Layout

```mermaid
flowchart TD

subgraph Memory_Layout_data_ ["Memory Layout: data_"]
end

subgraph Ciphertext_Object ["Ciphertext Object"]
end

Meta["Metadataparms_idis_ntt_formscalecorrection_factor"]
Size["Size Parameterssize_ (# polynomials)poly_modulus_degree_coeff_modulus_size_"]
Data["data_DynArray<uint64_t>"]
Poly0["Polynomial 0"]
Poly1["Polynomial 1"]
PolyN["Polynomial size_-1"]
RNS0["RNS Component 0N coefficients mod q0"]
RNS1["RNS Component 1N coefficients mod q1"]
RNSK["RNS Component K-1N coefficients mod qK-1"]

    Poly0 --> RNS0
    Poly0 --> RNS1
    Poly0 --> RNSK
    Data --> Poly0
    Data --> Poly1
    Data --> PolyN
```

**Total Memory:** `size_ × poly_modulus_degree_ × coeff_modulus_size_ × 8 bytes`

For a ciphertext with:

* Size T = 2 (typical after encryption)
* Polynomial degree N = 4096
* Coefficient modulus with K = 3 primes

The backing array requires: 2 × 4096 × 3 × 8 = 196,608 bytes

**Sources:** [native/src/seal/ciphertext.h L24-L34](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h#L24-L34)

 [native/src/seal/ciphertext.cpp L101-L116](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.cpp#L101-L116)

### Ciphertext Metadata

| Field | Type | Purpose |
| --- | --- | --- |
| `parms_id_` | `parms_id_type` | Identifies associated encryption parameters |
| `is_ntt_form_` | `bool` | Indicates if data is in NTT form |
| `scale_` | `double` | Scale factor (CKKS only) |
| `correction_factor_` | `uint64_t` | Correction factor (BGV only) |
| `size_` | `size_t` | Number of polynomials (typically 2 or 3) |
| `poly_modulus_degree_` | `size_t` | Degree of polynomial modulus |
| `coeff_modulus_size_` | `size_t` | Number of primes in coefficient modulus |

**Sources:** [native/src/seal/ciphertext.h L303-L442](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h#L303-L442)

 [native/src/seal/ciphertext.cpp L16-L37](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.cpp#L16-L37)

### Data Access Methods

The `Ciphertext` class provides several methods to access the underlying data:

```
// Access entire backing array
ct_coeff_type *data()                    // [ciphertext.h:313-316]
const ct_coeff_type *data() const        // [ciphertext.h:321-324]

// Access specific polynomial (0 to size_-1)
ct_coeff_type *data(size_t poly_index)         // [ciphertext.h:337-349]
const ct_coeff_type *data(size_t poly_index) const  // [ciphertext.h:361-373]

// Access individual coefficient
ct_coeff_type &operator[](size_t coeff_index)       // [ciphertext.h:385-388]
```

**Sources:** [native/src/seal/ciphertext.h L311-L403](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h#L311-L403)

### Seeded Ciphertexts

For bandwidth optimization, ciphertexts can be serialized in "seeded" form where only the first polynomial is stored, and the second polynomial is replaced by a PRNG seed.

```mermaid
flowchart TD

subgraph Seeded_Ciphertext ["Seeded Ciphertext"]
end

subgraph Normal_Ciphertext ["Normal Ciphertext"]
end

C0["c0 polynomialN×K uint64"]
C1["c1 polynomialN×K uint64"]
C0S["c0 polynomialN×K uint64"]
Seed["PRNG seed64 bytes"]
Expand["expand_seed()regenerates c1"]
C1R["c1 polynomialregenerated"]

    C0S --> Expand
    Seed --> Expand
    Expand --> C1R
```

**Sources:** [native/src/seal/ciphertext.cpp L118-L151](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.cpp#L118-L151)

 [native/src/seal/ciphertext.cpp L318-L353](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.cpp#L318-L353)

## Plaintext Structure

The `Plaintext` class stores plaintext data as a polynomial with coefficients modulo the plaintext modulus (BFV/BGV) or as an RNS polynomial in NTT form (CKKS).

### BFV/BGV Plaintext Layout

```mermaid
flowchart TD

subgraph Plaintext_Object_BFVBGV ["Plaintext Object (BFV/BGV)"]
end

PMeta["parms_id_(parms_id_zero)"]
PCoeff["coeff_count_number of coefficients"]
PScale["scale_ = 1.0"]
PData["data_DynArray<uint64_t>"]
Coeffs["c0, c1, ..., c_N-1coefficients mod t"]

    PData --> Coeffs
```

**Sources:** [native/src/seal/plaintext.h L56-L131](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/plaintext.h#L56-L131)

### CKKS Plaintext Layout

For CKKS, plaintexts are stored in NTT form with respect to the coefficient modulus:

```mermaid
flowchart TD

subgraph Plaintext_Object_CKKS ["Plaintext Object (CKKS)"]
end

CMeta["parms_id_(specific parms_id)"]
CCoeff["coeff_count_= N × K"]
CScale["scale_CKKS scale factor"]
CData["data_DynArray<uint64_t>"]
CRNS0["RNS Component 0N coefficients mod q0"]
CRNS1["RNS Component 1N coefficients mod q1"]
CRNSK["RNS Component K-1N coefficients mod qK-1"]

    CData --> CRNS0
    CData --> CRNS1
    CData --> CRNSK
```

**Sources:** [native/src/seal/plaintext.h L41-L47](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/plaintext.h#L41-L47)

### Plaintext String Representation

Plaintexts can be constructed from and converted to hexadecimal string representations:

**Format:** `"7FFx^3 + 1x^1 + 3"` (terms in decreasing exponent order)

**Sources:** [native/src/seal/plaintext.h L132-L164](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/plaintext.h#L132-L164)

## Key Classes

### SecretKey

The `SecretKey` class wraps a `Plaintext` object and uses a special memory pool with the `clear_on_destruction` property to securely erase the secret key data when destroyed.

```
class SecretKey {
private:
    Plaintext sk_;  // Secret key polynomial, special memory pool
};
```

**Security Feature:** The secret key uses `MemoryManager::GetPool(mm_prof_opt::mm_force_new, true)` to ensure the memory is cleared on destruction.

**Sources:** [native/src/seal/secretkey.h L32-L104](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/secretkey.h#L32-L104)

 [native/src/seal/secretkey.h L46-L56](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/secretkey.h#L46-L56)

### PublicKey

The `PublicKey` class wraps a `Ciphertext` object containing two polynomials `(pk[0], pk[1])`.

```
class PublicKey {
private:
    Ciphertext pk_;  // Public key stored as 2-polynomial ciphertext
};
```

**Sources:** [native/src/seal/publickey.h L26-L79](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/publickey.h#L26-L79)

 [native/src/seal/publickey.h L256-L266](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/publickey.h#L256-L266)

### RelinKeys and GaloisKeys

Both `RelinKeys` and `GaloisKeys` inherit from `KSwitchKeys`, which stores a 2D vector of key-switching keys:

```mermaid
flowchart TD

subgraph KSwitchKeys_Structure ["KSwitchKeys Structure"]
end

KMeta["parms_id_pool_"]
KData["keys_vector<vector<PublicKey>>"]
Key0["keys_[0]vector<PublicKey>"]
Key1["keys_[1]vector<PublicKey>"]
KeyN["keys_[n]vector<PublicKey>"]
PK00["PublicKeydecomposition component"]
PK01["PublicKeydecomposition component"]

    KData --> Key0
    KData --> Key1
    KData --> KeyN
    Key0 --> PK00
    Key0 --> PK01
```

**RelinKeys:** Each outer index corresponds to a power of the secret key (s², s³, etc.). Typically only index 0 is used for relinearization from size 3 to size 2.

**GaloisKeys:** Each outer index corresponds to a Galois element for rotation operations.

**Sources:** [native/src/seal/kswitchkeys.h L16-L101](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/kswitchkeys.h#L16-L101)

 [native/src/seal/kswitchkeys.h L328-L341](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/kswitchkeys.h#L328-L341)

## Metadata Fields Explained

### parms_id

A 256-bit hash uniquely identifying the encryption parameters:

```mermaid
flowchart TD

Params["EncryptionParametersschemepoly_modulus_degreecoeff_modulusplain_modulus"]
Hash["HashFunction::hash()"]
ParmsID["parms_id_type4 × uint64_t256-bit hash"]

    Params --> Hash
    Hash --> ParmsID
```

**Purpose:** Validates that ciphertexts, plaintexts, and keys are compatible with specific encryption parameters. Operations check that operands have matching `parms_id` values.

**Special Value:** `parms_id_zero` indicates that a plaintext is not in NTT form (BFV/BGV scheme).

**Sources:** [native/src/seal/encryptionparams.h L40-L74](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.h#L40-L74)

 [native/src/seal/encryptionparams.cpp L124-L158](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.cpp#L124-L158)

 [native/src/seal/evaluator.cpp L166-L169](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L166-L169)

### is_ntt_form

Boolean flag indicating whether polynomial data is in Number Theoretic Transform (NTT) form:

| Scheme | Default State | Purpose |
| --- | --- | --- |
| BFV/BGV | `false` | Coefficient representation |
| CKKS | `true` | NTT form for fast multiplication |

**Validation:** Operations like `add_inplace` check that operands have matching NTT form states.

**Sources:** [native/src/seal/ciphertext.h L500-L512](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h#L500-L512)

 [native/src/seal/evaluator.cpp L170-L173](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L170-L173)

### scale

Double-precision floating-point value used in CKKS scheme to track the scale of encoded values:

**CKKS Operations:**

* Multiplication: `encrypted1.scale() *= encrypted2.scale()` [evaluator.cpp:702-707]
* Rescaling: Divides scale by the last prime in coefficient modulus
* Addition: Requires operands to have the same scale

**BFV/BGV:** Scale is always 1.0 and not used.

**Sources:** [native/src/seal/ciphertext.h L514-L526](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h#L514-L526)

 [native/src/seal/evaluator.cpp L702-L707](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L702-L707)

### correction_factor

64-bit unsigned integer used in BGV scheme to maintain correctness during homomorphic operations:

**BGV Addition with Mismatched Factors:**

```
// Balance correction factors before addition
auto factors = balance_correction_factors(
    encrypted1.correction_factor(), 
    encrypted2.correction_factor(), 
    plain_modulus);
// Multiply polynomials by balancing scalars
// Set new correction factor
```

**BFV/CKKS:** Correction factor is always 1 and not used.

**Sources:** [native/src/seal/ciphertext.h L528-L540](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h#L528-L540)

 [native/src/seal/evaluator.cpp L197-L216](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L197-L216)

## RNS Representation and Memory Organization

Polynomials in SEAL are stored in RNS (Residue Number System) form, where each polynomial is represented modulo each prime in the coefficient modulus.

### RNS Layout

```mermaid
flowchart TD

subgraph Memory_Layout_contiguous ["Memory Layout (contiguous)"]
end

subgraph RNS_Components_K_primes ["RNS Components (K primes)"]
end

subgraph Polynomial_in_RNS_Form ["Polynomial in RNS Form"]
end

P["Polynomial p(X)degree N-1"]
P0["p(X) mod q0N coefficients"]
P1["p(X) mod q1N coefficients"]
PK["p(X) mod qK-1N coefficients"]
M["[coeff0_q0, coeff1_q0, ..., coeffN-1_q0, coeff0_q1, coeff1_q1, ..., coeffN-1_q1, ... coeff0_qK-1, coeff1_qK-1, ..., coeffN-1_qK-1]"]

    P --> P0
    P --> P1
    P --> PK
    P0 --> M
    P1 --> M
    PK --> M
```

**Iterator Access:** The library provides `PolyIter`, `RNSIter`, and `CoeffIter` to traverse this structure hierarchically. See [Polynomial and Modular Arithmetic](/pfsongzw/SEAL/5.3-polynomial-and-modular-arithmetic) for details on iterators.

**Sources:** [native/src/seal/util/iterator.h L28-L68](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h#L28-L68)

 [native/src/seal/evaluator.cpp L424-L431](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L424-L431)

### Multi-Polynomial Ciphertexts

A ciphertext with size T contains T polynomials stored sequentially:

```
[Polynomial 0: N×K coefficients][Polynomial 1: N×K coefficients]...[Polynomial T-1: N×K coefficients]
```

**Accessing Polynomial i:** `ciphertext.data(i)` returns pointer to the start of polynomial i at offset `i × N × K` in the backing array.

**Sources:** [native/src/seal/ciphertext.h L327-L373](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h#L327-L373)

## Serialization Format

All SEAL data structures support serialization with a common format:

### SEALHeader Structure

```mermaid
flowchart TD

subgraph SEALHeader_16_bytes ["SEALHeader (16 bytes)"]
end

Magic["magic0xA15E2 bytes"]
HSize["header_size0x101 byte"]
VMajor["version_major1 byte"]
VMinor["version_minor1 byte"]
Compr["compr_mode1 byte"]
Resv["reserved2 bytes"]
```

**Sources:** [native/src/seal/serialization.h L66-L91](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.h#L66-L91)

### Serialized Object Format

```mermaid
flowchart TD

Header["SEALHeader"]
Meta["Object Metadataparms_id, size, etc."]
Data["Object Data(optionally compressed)"]

    Header --> Meta
    Meta --> Data
```

**Compression Modes:**

* `compr_mode_type::none` - No compression
* `compr_mode_type::zlib` - ZLIB compression
* `compr_mode_type::zstd` - Zstandard compression (preferred, 20-30× faster)

**Sources:** [native/src/seal/serialization.h L15-L35](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.h#L15-L35)

 [native/src/seal/serialization.cpp L85-L109](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.cpp#L85-L109)

### Ciphertext Serialization Example

```mermaid
flowchart TD

subgraph Ciphertext_Serialization ["Ciphertext Serialization"]
end

CH["SEALHeader"]
CM["Ciphertext Metadataparms_id (32 bytes)is_ntt_form (1 byte)size (8 bytes)poly_modulus_degree (8 bytes)coeff_modulus_size (8 bytes)scale (8 bytes)correction_factor (8 bytes)"]
CD["Coefficient DataorSeeded Data + PRNG Info"]

    CH --> CM
    CM --> CD
```

**Seeded Serialization:** When a ciphertext has only 2 polynomials, it can be saved in seeded form with just the first polynomial plus PRNG seed information, significantly reducing size.

**Sources:** [native/src/seal/ciphertext.cpp L153-L188](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.cpp#L153-L188)

 [native/src/seal/ciphertext.cpp L190-L247](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.cpp#L190-L247)

### Key Serialization

`SecretKey`, `PublicKey`, `RelinKeys`, and `GaloisKeys` all serialize through their underlying structures (`Plaintext`, `Ciphertext`, or nested `PublicKey` vectors).

**Example - RelinKeys Serialization:**

```
SEALHeader
parms_id
keys_dim1 (number of outer vector elements)
  keys_dim2[0] (number of PublicKeys in first vector)
    PublicKey[0][0] serialized data
    PublicKey[0][1] serialized data
  keys_dim2[1]
    PublicKey[1][0] serialized data
    ...
```

**Sources:** [native/src/seal/kswitchkeys.h L154-L182](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/kswitchkeys.h#L154-L182)

 [native/src/seal/secretkey.h L114-L138](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/secretkey.h#L114-L138)

 [native/src/seal/publickey.h L82-L110](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/publickey.h#L82-L110)

## Memory Management

All data structures use `DynArray<uint64_t>` for storage, which integrates with SEAL's memory pool system:

| Memory Pool Type | Description |
| --- | --- |
| Global pool | Shared across all objects |
| Thread-local pool | Per-thread allocation |
| Custom pool | User-specified pool |
| Clear-on-destruction | Securely erases memory (SecretKey) |

**Custom Pools:** Objects can be constructed with a `MemoryPoolHandle` to control allocation:

```
Ciphertext ct(pool);                    // Use custom pool
SecretKey sk;                           // Automatically uses clear-on-destruction pool
Plaintext pt(copy, pool);               // Copy with custom pool
```

See [Memory Management](/pfsongzw/SEAL/6.1-memory-management) for details on memory pool configuration and behavior.

**Sources:** [native/src/seal/ciphertext.h L61-L157](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h#L61-L157)

 [native/src/seal/secretkey.h L46-L56](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/secretkey.h#L46-L56)

 [native/src/seal/plaintext.h L63-L190](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/plaintext.h#L63-L190)