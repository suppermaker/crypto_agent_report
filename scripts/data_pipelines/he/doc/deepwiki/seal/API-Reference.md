# API Reference

> **Relevant source files**
> * [native/src/seal/ciphertext.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.cpp)
> * [native/src/seal/ciphertext.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h)
> * [native/src/seal/decryptor.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp)
> * [native/src/seal/decryptor.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.h)
> * [native/src/seal/encryptionparams.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.cpp)
> * [native/src/seal/encryptionparams.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.h)
> * [native/src/seal/encryptor.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.cpp)
> * [native/src/seal/encryptor.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.h)
> * [native/src/seal/evaluator.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp)
> * [native/src/seal/evaluator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h)
> * [native/src/seal/keygenerator.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp)
> * [native/src/seal/keygenerator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.h)
> * [native/src/seal/kswitchkeys.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/kswitchkeys.h)
> * [native/src/seal/plaintext.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/plaintext.h)
> * [native/src/seal/publickey.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/publickey.h)
> * [native/src/seal/secretkey.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/secretkey.h)
> * [native/src/seal/serialization.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.cpp)
> * [native/src/seal/serialization.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.h)
> * [native/src/seal/util/iterator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h)
> * [native/src/seal/util/rlwe.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp)
> * [native/src/seal/util/rlwe.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.h)
> * [native/src/seal/util/scalingvariant.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/scalingvariant.cpp)
> * [native/src/seal/util/scalingvariant.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/scalingvariant.h)
> * [native/src/seal/util/streambuf.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/streambuf.h)

This page provides a comprehensive reference for all public-facing SEAL classes and methods. It covers the main API components used to perform homomorphic encryption operations, including parameter setup, key generation, encryption, evaluation, and decryption. For detailed information on specific operations, see the sub-pages for [Encryptor and Decryptor](/pfsongzw/SEAL/4.1-encryptor-and-decryptor), [KeyGenerator](/pfsongzw/SEAL/4.2-keygenerator), [Evaluator](/pfsongzw/SEAL/4.3-evaluator-homomorphic-operations), [Encoders](/pfsongzw/SEAL/4.4-encoders-data-encoding), and [Data Structures](/pfsongzw/SEAL/4.5-data-structures).

## Core API Components

The Microsoft SEAL API is organized around several primary classes that work together to enable homomorphic encryption operations:

| Class | Header File | Purpose |
| --- | --- | --- |
| `EncryptionParameters` | [native/src/seal/encryptionparams.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.h) | Defines encryption scheme settings (poly_modulus_degree, coeff_modulus, plain_modulus) |
| `SEALContext` | [native/src/seal/context.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h) | Validates parameters and maintains pre-computed data |
| `KeyGenerator` | [native/src/seal/keygenerator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.h) | Generates secret key, public key, relinearization keys, and Galois keys |
| `Encryptor` | [native/src/seal/encryptor.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.h) | Encrypts `Plaintext` objects into `Ciphertext` objects |
| `Evaluator` | [native/src/seal/evaluator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h) | Performs homomorphic operations on ciphertexts |
| `Decryptor` | [native/src/seal/decryptor.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.h) | Decrypts `Ciphertext` objects back to `Plaintext` objects |
| `BatchEncoder` | [native/src/seal/batchencoder.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.h) | Encodes integer vectors for BFV/BGV schemes (SIMD batching) |
| `CKKSEncoder` | [native/src/seal/ckksencoder.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckksencoder.h) | Encodes real/complex vectors for CKKS scheme |

**Sources:** [native/src/seal/encryptionparams.h L86-L100](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.h#L86-L100)

 [native/src/seal/keygenerator.h L30-L39](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.h#L30-L39)

 [native/src/seal/encryptor.h L47-L59](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.h#L47-L59)

 [native/src/seal/evaluator.h L74-L83](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L74-L83)

 [native/src/seal/decryptor.h L50-L62](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.h#L50-L62)

## Typical Usage Workflow

```mermaid
flowchart TD

EP["EncryptionParameters(scheme, poly_modulus_degree,coeff_modulus, plain_modulus)"]
CTX["SEALContext(validates parameters)"]
KG["KeyGenerator"]
SK["SecretKey"]
PK["PublicKey"]
RLK["RelinKeys"]
GLK["GaloisKeys"]
ENC["Encryptor"]
DEC["Decryptor"]
EVAL["Evaluator"]
ENCODER["BatchEncoder orCKKSEncoder"]
PT["Plaintext"]
CT["Ciphertext"]
CT2["Ciphertext (result)"]
PT2["Plaintext"]
RESULT["Result vector"]

    EP --> CTX
    CTX --> KG
    CTX --> ENCODER
    KG --> SK
    KG --> PK
    KG --> RLK
    KG --> GLK
    CTX --> ENC
    PK --> ENC
    SK --> ENC
    CTX --> DEC
    SK --> DEC
    CTX --> EVAL
    RLK --> EVAL
    GLK --> EVAL
    ENCODER --> PT
    PT --> ENC
    ENC --> CT
    CT --> EVAL
    EVAL --> CT2
    CT2 --> DEC
    DEC --> PT2
    PT2 --> ENCODER
    ENCODER --> RESULT
```

**Sources:** [native/src/seal/encryptionparams.h L51-L85](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.h#L51-L85)

 [native/src/seal/keygenerator.cpp L21-L34](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L21-L34)

 [native/src/seal/encryptor.cpp L20-L40](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.cpp#L20-L40)

 [native/src/seal/decryptor.cpp L54-L76](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp#L54-L76)

## Parameter and Context Management

### EncryptionParameters Class

The `EncryptionParameters` class configures the cryptographic scheme:

**Key Methods:**

* `set_poly_modulus_degree(size_t)` - Sets polynomial degree N (must be power of 2: 1024, 2048, 4096, 8192, 16384, or 32768)
* `set_coeff_modulus(vector<Modulus>)` - Sets coefficient modulus as product of primes
* `set_plain_modulus(Modulus)` - Sets plaintext modulus (BFV/BGV only, must be prime)
* `set_plain_modulus(uint64_t)` - Convenience overload for plaintext modulus
* `scheme()` - Returns the scheme type (`scheme_type::bfv`, `scheme_type::bgv`, or `scheme_type::ckks`)

**Sources:** [native/src/seal/encryptionparams.h L160-L172](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.h#L160-L172)

 [native/src/seal/encryptionparams.h L175-L196](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.h#L175-L196)

 [native/src/seal/encryptionparams.h L199-L222](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.h#L199-L222)

### SEALContext Class

The `SEALContext` class validates parameters and maintains the modulus switching chain:

**Key Methods:**

* `parameters_set()` - Returns `true` if parameters are valid
* `key_context_data()` - Returns context data for the key level (top of chain)
* `first_context_data()` - Returns context data for first data level
* `last_context_data()` - Returns context data for last (lowest) level
* `get_context_data(parms_id_type)` - Gets context data for specific parameters
* `first_parms_id()` - Returns parms_id for the first data level
* `last_parms_id()` - Returns parms_id for the last level

**Sources:** [native/src/seal/context.h L1-L200](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h#L1-L200)

## Key Generation and Management

```mermaid
flowchart TD

subgraph Generated_Keys ["Generated Keys"]
end

KG["KeyGenerator(context)"]
SK["SecretKeysecret_key()"]
PK["PublicKeycreate_public_key()"]
RLK["RelinKeyscreate_relin_keys()"]
GLK["GaloisKeyscreate_galois_keys(galois_elts)"]
DEC["Decryptor"]
ENC["Encryptor(symmetric encryption)"]
EVAL["Evaluator::relinearize_inplace()"]
ROT["Evaluator::rotate_rows()rotate_columns()complex_conjugate()"]

    KG --> SK
    KG --> PK
    KG --> RLK
    KG --> GLK
    SK --> DEC
    SK --> ENC
    PK --> ENC
    RLK --> EVAL
    GLK --> ROT
```

**Sources:** [native/src/seal/keygenerator.h L34-L54](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.h#L34-L54)

 [native/src/seal/keygenerator.cpp L92-L120](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L92-L120)

 [native/src/seal/keygenerator.cpp L122-L160](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L122-L160)

 [native/src/seal/keygenerator.cpp L162-L221](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L162-L221)

### KeyGenerator Class

**Constructors:**

* `KeyGenerator(const SEALContext &context)` - Generates new secret key automatically
* `KeyGenerator(const SEALContext &context, const SecretKey &secret_key)` - Uses existing secret key

**Key Generation Methods:**

* `secret_key()` - Returns const reference to the secret key
* `create_public_key(PublicKey &destination)` - Generates public key
* `create_public_key()` - Returns serializable public key (seeded version)
* `create_relin_keys(RelinKeys &destination)` - Generates relinearization keys
* `create_relin_keys()` - Returns serializable relinearization keys (seeded version)
* `create_galois_keys(const vector<uint32_t> &galois_elts, GaloisKeys &destination)` - Generates specific Galois keys
* `create_galois_keys(const vector<int> &steps, GaloisKeys &destination)` - Generates Galois keys for rotation steps
* `create_galois_keys()` - Generates all Galois keys (expensive, not recommended)

**Sources:** [native/src/seal/keygenerator.h L34-L54](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.h#L34-L54)

 [native/src/seal/keygenerator.h L57-L86](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.h#L57-L86)

 [native/src/seal/keygenerator.h L88-L118](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.h#L88-L118)

 [native/src/seal/keygenerator.h L120-L181](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.h#L120-L181)

## Encryption and Decryption

### Encryptor Class

The `Encryptor` class supports both asymmetric (public key) and symmetric (secret key) encryption:

**Constructors:**

* `Encryptor(const SEALContext &context, const PublicKey &public_key)` - Asymmetric encryption only
* `Encryptor(const SEALContext &context, const SecretKey &secret_key)` - Symmetric encryption only
* `Encryptor(const SEALContext &context, const PublicKey &public_key, const SecretKey &secret_key)` - Both modes

**Encryption Methods:**

* `encrypt(const Plaintext &plain, Ciphertext &destination)` - Asymmetric encryption (uses public key)
* `encrypt_symmetric(const Plaintext &plain, Ciphertext &destination)` - Symmetric encryption (uses secret key)
* `encrypt_zero(Ciphertext &destination)` - Encrypts zero (used internally for key generation)
* `encrypt_zero(parms_id_type parms_id, Ciphertext &destination)` - Encrypts zero at specific level

**Sources:** [native/src/seal/encryptor.h L50-L82](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.h#L50-L82)

 [native/src/seal/encryptor.cpp L20-L86](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.cpp#L20-L86)

 [native/src/seal/encryptor.cpp L176-L317](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.cpp#L176-L317)

### Decryptor Class

The `Decryptor` class decrypts ciphertexts and computes noise budgets:

**Constructor:**

* `Decryptor(const SEALContext &context, const SecretKey &secret_key)`

**Decryption Methods:**

* `decrypt(const Ciphertext &encrypted, Plaintext &destination)` - Decrypts ciphertext
* `invariant_noise_budget(const Ciphertext &encrypted)` - Returns remaining noise budget in bits (BFV/BGV only)

**Sources:** [native/src/seal/decryptor.h L52-L62](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.h#L52-L62)

 [native/src/seal/decryptor.cpp L54-L76](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp#L54-L76)

 [native/src/seal/decryptor.cpp L78-L112](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp#L78-L112)

 [native/src/seal/decryptor.cpp L383-L460](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp#L383-L460)

## Homomorphic Operations

```mermaid
flowchart TD

subgraph Evaluator_Methods ["Evaluator Methods"]
end

ADD["add(ct1, ct2, dest)add_inplace(ct1, ct2)add_plain(ct, pt, dest)"]
SUB["sub(ct1, ct2, dest)sub_inplace(ct1, ct2)sub_plain(ct, pt, dest)"]
MUL["multiply(ct1, ct2, dest)multiply_inplace(ct1, ct2)multiply_plain(ct, pt, dest)"]
SQ["square(ct, dest)square_inplace(ct)"]
RELIN["relinearize(ct, relin_keys, dest)relinearize_inplace(ct, relin_keys)"]
ROT["rotate_rows(ct, steps, galois_keys, dest)rotate_columns(ct, galois_keys, dest)complex_conjugate(ct, galois_keys, dest)"]
MOD["mod_switch_to_next(ct, dest)mod_switch_to_inplace(ct, parms_id)rescale_to_next(ct, dest) [CKKS]"]
NTT["transform_to_ntt(ct, dest)transform_from_ntt(ct, dest)"]
CT1["Ciphertext"]
CT2["Ciphertext"]
PT["Plaintext"]

    CT1 --> ADD
    CT2 --> ADD
    CT1 --> SUB
    CT2 --> SUB
    CT1 --> MUL
    CT2 --> MUL
    PT --> ADD
    PT --> SUB
    PT --> MUL
    CT1 --> SQ
    SQ --> RELIN
    MUL --> RELIN
    CT1 --> ROT
    CT1 --> MOD
    CT1 --> NTT
```

**Sources:** [native/src/seal/evaluator.h L85-L106](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L85-L106)

 [native/src/seal/evaluator.h L108-L143](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L108-L143)

 [native/src/seal/evaluator.h L199-L247](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L199-L247)

 [native/src/seal/evaluator.h L285-L331](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L285-L331)

### Evaluator Class

**Constructor:**

* `Evaluator(const SEALContext &context)`

**Arithmetic Operations:**

* `negate(const Ciphertext &encrypted, Ciphertext &destination)` / `negate_inplace(Ciphertext &encrypted)`
* `add(const Ciphertext &encrypted1, const Ciphertext &encrypted2, Ciphertext &destination)` / `add_inplace(...)`
* `add_many(const vector<Ciphertext> &encrypteds, Ciphertext &destination)`
* `sub(const Ciphertext &encrypted1, const Ciphertext &encrypted2, Ciphertext &destination)` / `sub_inplace(...)`
* `multiply(const Ciphertext &encrypted1, const Ciphertext &encrypted2, Ciphertext &destination)` / `multiply_inplace(...)`
* `square(const Ciphertext &encrypted, Ciphertext &destination)` / `square_inplace(...)`
* `exponentiate(const Ciphertext &encrypted, uint64_t exponent, const RelinKeys &relin_keys, Ciphertext &destination)` / `exponentiate_inplace(...)`

**Plain Operations (Ciphertext-Plaintext):**

* `add_plain(const Ciphertext &encrypted, const Plaintext &plain, Ciphertext &destination)` / `add_plain_inplace(...)`
* `sub_plain(const Ciphertext &encrypted, const Plaintext &plain, Ciphertext &destination)` / `sub_plain_inplace(...)`
* `multiply_plain(const Ciphertext &encrypted, const Plaintext &plain, Ciphertext &destination)` / `multiply_plain_inplace(...)`

**Relinearization:**

* `relinearize(const Ciphertext &encrypted, const RelinKeys &relin_keys, Ciphertext &destination)` / `relinearize_inplace(...)`

**Modulus Operations:**

* `mod_switch_to_next(const Ciphertext &encrypted, Ciphertext &destination)` / `mod_switch_to_next_inplace(...)`
* `mod_switch_to(const Ciphertext &encrypted, parms_id_type parms_id, Ciphertext &destination)` / `mod_switch_to_inplace(...)`
* `rescale_to_next(const Ciphertext &encrypted, Ciphertext &destination)` / `rescale_to_next_inplace(...)` - CKKS only

**Rotation Operations (requires Galois keys):**

* `rotate_rows(const Ciphertext &encrypted, int steps, const GaloisKeys &galois_keys, Ciphertext &destination)` / `rotate_rows_inplace(...)`
* `rotate_columns(const Ciphertext &encrypted, const GaloisKeys &galois_keys, Ciphertext &destination)` / `rotate_columns_inplace(...)`
* `complex_conjugate(const Ciphertext &encrypted, const GaloisKeys &galois_keys, Ciphertext &destination)` / `complex_conjugate_inplace(...)`

**NTT Transformations:**

* `transform_to_ntt(Plaintext &plain)` - Transforms plaintext to NTT form
* `transform_to_ntt(const Ciphertext &encrypted, Ciphertext &destination)` / `transform_to_ntt_inplace(...)`
* `transform_from_ntt(const Ciphertext &encrypted, Ciphertext &destination)` / `transform_from_ntt_inplace(...)`

**Sources:** [native/src/seal/evaluator.h L85-L511](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L85-L511)

 [native/src/seal/evaluator.cpp L130-L393](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L130-L393)

## Data Structures

### Ciphertext Class

The `Ciphertext` class stores encrypted data as 2 or more RNS polynomials:

**Key Properties:**

* `size()` - Number of polynomials (typically 2, increases after multiplication)
* `poly_modulus_degree()` - Polynomial degree N
* `coeff_modulus_size()` - Number of RNS primes
* `parms_id()` - Identifies which parameters this ciphertext is associated with
* `scale()` - Scale value (CKKS only)
* `is_ntt_form()` - Whether data is in NTT form
* `correction_factor()` - Correction factor (BGV only)

**Memory Management:**

* `reserve(const SEALContext &context, parms_id_type parms_id, size_t size_capacity)` - Reserves memory
* `resize(const SEALContext &context, parms_id_type parms_id, size_t size)` - Resizes ciphertext

**Serialization:**

* `save(ostream &stream, compr_mode_type compr_mode)` - Saves to stream
* `load(const SEALContext &context, istream &stream)` - Loads from stream
* `save_size(compr_mode_type compr_mode)` - Returns serialized size

**Sources:** [native/src/seal/ciphertext.h L55-L390](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h#L55-L390)

 [native/src/seal/ciphertext.cpp L16-L382](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.cpp#L16-L382)

### Plaintext Class

The `Plaintext` class stores plaintext data as polynomial coefficients:

**Key Properties:**

* `coeff_count()` - Number of coefficients
* `capacity()` - Allocated capacity
* `parms_id()` - Associated parameters (CKKS only)
* `scale()` - Scale value (CKKS only)

**Data Access:**

* `data()` - Returns pointer to coefficient data
* `operator[](size_t index)` - Accesses coefficient at index
* `set_zero()` - Sets all coefficients to zero

**Serialization:**

* `save(ostream &stream, compr_mode_type compr_mode)` - Saves to stream
* `load(const SEALContext &context, istream &stream)` - Loads from stream

**Sources:** [native/src/seal/plaintext.h L56-L450](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/plaintext.h#L56-L450)

### Key Classes

```mermaid
flowchart TD

KSK["KSwitchKeys(base class)"]
RLK["RelinKeys(relinearization keys)"]
GLK["GaloisKeys(rotation keys)"]
PK["PublicKey(pk0, pk1)"]

    KSK --> RLK
    KSK --> GLK
    SK --> PK
    SK --> RLK
    SK --> GLK
```

**Sources:** [native/src/seal/kswitchkeys.h L36-L47](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/kswitchkeys.h#L36-L47)

 [native/src/seal/secretkey.h L32-L40](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/secretkey.h#L32-L40)

 [native/src/seal/publickey.h L26-L35](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/publickey.h#L26-L35)

**SecretKey:**

* Stores the secret key polynomial in NTT form
* Inherits from `Plaintext` but uses secure memory pool with `clear_on_destruction`
* Methods: `data()`, `parms_id()`, `save()`, `load()`

**PublicKey:**

* Stores two polynomials (pk₀, pk₁) where pk₀ = -(a·s + e), pk₁ = a
* Inherits from `Ciphertext`
* Methods: `data()`, `parms_id()`, `save()`, `load()`

**RelinKeys:**

* Stores keys for relinearization (reducing ciphertext size from 3 to 2)
* Inherits from `KSwitchKeys`
* Methods: `size()`, `key(size_t)`, `has_key(size_t)`, `parms_id()`, `save()`, `load()`

**GaloisKeys:**

* Stores keys for Galois automorphisms (rotations and conjugation)
* Inherits from `KSwitchKeys`
* Methods: `size()`, `key(uint32_t galois_elt)`, `has_key(uint32_t galois_elt)`, `parms_id()`, `save()`, `load()`
* Static method: `get_index(uint32_t galois_elt)` - Maps Galois element to array index

**Sources:** [native/src/seal/secretkey.h L32-L150](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/secretkey.h#L32-L150)

 [native/src/seal/publickey.h L26-L150](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/publickey.h#L26-L150)

 [native/src/seal/kswitchkeys.h L36-L300](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/kswitchkeys.h#L36-L300)

## Serialization Support

All SEAL objects support serialization with optional compression:

```mermaid
flowchart TD

subgraph Compression_Options ["Compression Options"]
end

OBJ["SEAL Object(Ciphertext, Plaintext,Keys, etc.)"]
SAVE["save(ostream, compr_mode)"]
LOAD["load(SEALContext, istream)"]
HEADER["SEALHeader(magic: 0xA15E,version, size,compr_mode)"]
DATA["Serialized Data"]
NONE["compr_mode_type::none"]
ZLIB["compr_mode_type::zlib"]
ZSTD["compr_mode_type::zstd(default, fastest)"]

    OBJ --> SAVE
    SAVE --> HEADER
    HEADER --> DATA
    NONE --> DATA
    ZLIB --> DATA
    ZSTD --> DATA
    DATA --> LOAD
    LOAD --> OBJ
```

**Sources:** [native/src/seal/serialization.h L42-L255](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.h#L42-L255)

 [native/src/seal/serialization.cpp L85-L238](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.cpp#L85-L238)

### Serialization API

**SEALHeader Structure:**

* `magic` (2 bytes) - Magic number `0xA15E`
* `header_size` (1 byte) - Size of header (16 bytes)
* `version_major`, `version_minor` (1 byte each) - SEAL version
* `compr_mode` (1 byte) - Compression mode used
* `size` (8 bytes) - Total serialized size including header

**Compression Modes:**

* `compr_mode_type::none` - No compression
* `compr_mode_type::zlib` - ZLIB compression (if available)
* `compr_mode_type::zstd` - Zstandard compression (default, 20-30× faster than ZLIB)

**Common Methods (all SEAL objects):**

* `save(ostream &stream, compr_mode_type compr_mode = Serialization::compr_mode_default)` - Saves object
* `load(const SEALContext &context, istream &stream)` - Loads object
* `save_size(compr_mode_type compr_mode)` - Returns exact serialized size

**Seeded Serialization:**
Some key generation methods return `Serializable<T>` objects that use pseudo-random seeds to reduce size:

* `KeyGenerator::create_public_key()` - Returns `Serializable<PublicKey>`
* `KeyGenerator::create_relin_keys()` - Returns `Serializable<RelinKeys>`
* `KeyGenerator::create_galois_keys(...)` - Returns `Serializable<GaloisKeys>`

**Sources:** [native/src/seal/serialization.h L66-L91](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.h#L66-L91)

 [native/src/seal/serialization.h L137-L238](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.h#L137-L238)

 [native/src/seal/ciphertext.h L305-L330](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h#L305-L330)

## API Usage Pattern Summary

**Typical workflow with specific class methods:**

1. **Setup:** Create `EncryptionParameters`, validate with `SEALContext`
2. **Key Generation:** Use `KeyGenerator` to create keys via `secret_key()`, `create_public_key()`, `create_relin_keys()`, `create_galois_keys()`
3. **Encoding:** Use `BatchEncoder::encode()` or `CKKSEncoder::encode()` to convert data to `Plaintext`
4. **Encryption:** Use `Encryptor::encrypt()` or `Encryptor::encrypt_symmetric()` to create `Ciphertext`
5. **Evaluation:** Use `Evaluator` methods (`add()`, `multiply()`, `relinearize()`, `rotate_rows()`, etc.)
6. **Decryption:** Use `Decryptor::decrypt()` to recover `Plaintext`
7. **Decoding:** Use `BatchEncoder::decode()` or `CKKSEncoder::decode()` to extract result

**Sources:** [native/src/seal/encryptionparams.h L86-L100](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.h#L86-L100)

 [native/src/seal/keygenerator.h L30-L39](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.h#L30-L39)

 [native/src/seal/encryptor.h L47-L59](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.h#L47-L59)

 [native/src/seal/evaluator.h L74-L83](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L74-L83)

 [native/src/seal/decryptor.h L50-L62](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.h#L50-L62)