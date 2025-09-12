# Encryption and Key Management

> **Relevant source files**
> * [native/src/seal/decryptor.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/decryptor.cpp)
> * [native/src/seal/decryptor.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/decryptor.h)
> * [native/src/seal/encryptor.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/encryptor.cpp)
> * [native/src/seal/encryptor.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/encryptor.h)
> * [native/src/seal/keygenerator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/keygenerator.cpp)
> * [native/src/seal/keygenerator.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/keygenerator.h)
> * [native/src/seal/util/rlwe.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rlwe.cpp)
> * [native/src/seal/util/rlwe.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rlwe.h)
> * [native/src/seal/util/scalingvariant.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/scalingvariant.cpp)
> * [native/src/seal/util/scalingvariant.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/scalingvariant.h)

This page documents the encryption, decryption, and key generation processes in the Microsoft SEAL library. It explains how cryptographic keys are created and managed, how data is encrypted using either public or secret keys, and how ciphertexts are decrypted.

For information about the homomorphic encryption schemes themselves (BFV, BGV, CKKS), see [Homomorphic Encryption Schemes](/microsoft/SEAL/2-homomorphic-encryption-schemes). For details about core data structures like ciphertexts and plaintexts, see [Core Data Structures](/microsoft/SEAL/3.2-core-data-structures).

## Key Generation

SEAL's key generation process begins with the `KeyGenerator` class, which can generate several types of keys needed for homomorphic encryption operations.

### Secret Key Generation

The secret key is the foundation of security in SEAL. It's generated as a polynomial with coefficients sampled from a ternary distribution (values in {-1, 0, 1}).

```mermaid
flowchart TD

KG["KeyGenerator"]
GS["generate_sk()"]
SPT["sample_poly_ternary()"]
TP["Ternary Polynomial s"]
NTT["NTT Transform"]
SK["SecretKey (stored in NTT form)"]

    KG --> GS
    GS --> SPT
    SPT --> TP
    TP --> NTT
    NTT --> SK
```

Sources: [native/src/seal/keygenerator.cpp L56-L92](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/keygenerator.cpp#L56-L92)

 [native/src/seal/util/rlwe.cpp L21-L38](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rlwe.cpp#L21-L38)

### Public Key Generation

The public key consists of two polynomials that form an encryption of zero under the secret key, following the Ring Learning With Errors (RLWE) encryption scheme:

```mermaid
flowchart TD

KG["KeyGenerator"]
GPK["generate_pk()"]
EZS["encrypt_zero_symmetric()"]
SR["Sample random a"]
SE["Sample error e"]
C1["c1 = a"]
C0["c0 = -(a·s + e)"]

    KG --> GPK
    GPK --> EZS
    EZS --> SR
    EZS --> SE
    SR --> C1
    SE --> C0
    C0 --> PK
    C1 --> PK
```

Sources: [native/src/seal/keygenerator.cpp L93-L120](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/keygenerator.cpp#L93-L120)

 [native/src/seal/util/rlwe.cpp L276-L406](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rlwe.cpp#L276-L406)

### Evaluation Keys

The `KeyGenerator` can also create special evaluation keys used for homomorphic operations:

```mermaid
flowchart TD

KG["KeyGenerator"]
CRK["create_relin_keys()"]
CGK["create_galois_keys()"]
CSKA["compute_secret_key_array()"]
PSK["Powers of Secret Key"]
GKK["generate_kswitch_keys()"]
REL["RelinKeys"]
GAL["GaloisKeys"]

    KG --> CRK
    KG --> CGK
    CRK --> CSKA
    CGK --> CSKA
    CSKA --> PSK
    PSK --> GKK
    GKK --> REL
    GKK --> GAL
```

* **Relinearization Keys**: Enable multiplication operations by encrypting powers of the secret key
* **Galois Keys**: Enable rotation and conjugation operations by encrypting automorphisms of the secret key

Sources: [native/src/seal/keygenerator.cpp L122-L221](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/keygenerator.cpp#L122-L221)

 [native/src/seal/keygenerator.cpp L232-L298](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/keygenerator.cpp#L232-L298)

## Encryption Process

SEAL supports both asymmetric (public key) and symmetric (secret key) encryption through the `Encryptor` class.

### Encryption Architecture

The encryption process has a similar structure for both symmetric and asymmetric modes:

```mermaid
flowchart TD

ENC["Encryptor"]
ENC_PUB["encrypt() - Public Key"]
ENC_SEC["encrypt_symmetric() - Secret Key"]
ENC_Z_PUB["encrypt_zero() - Zero with Public Key"]
ENC_Z_SEC["encrypt_zero_symmetric() - Zero with Secret Key"]
ENC_INT["encrypt_internal(is_asymmetric=true)"]
ENC_INT2["encrypt_internal(is_asymmetric=false)"]
ENC_Z_INT["encrypt_zero_internal()"]
ADD_P["Add plaintext to encrypted zero"]
ENC_Z_INT2["encrypt_zero_internal(is_asymmetric=true)"]
ENC_Z_INT3["encrypt_zero_internal(is_asymmetric=false)"]

    ENC --> ENC
    ENC --> ENC
    ENC --> ENC
    ENC --> ENC
```

Sources: [native/src/seal/encryptor.cpp L20-L86](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/encryptor.cpp#L20-L86)

 [native/src/seal/encryptor.cpp L176-L317](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/encryptor.cpp#L176-L317)

### Asymmetric Encryption Process

When encrypting with a public key, the process works as follows:

```mermaid
flowchart TD

EZA["encrypt_zero_asymmetric()"]
SU["Sample u ~ ternary"]
NTT["Transform u to NTT form"]
DYN["Dyadic product: u·pk"]
SE["Sample error e"]
C0["c0 = pk[0]·u + e"]
C1["c1 = pk[1]·u + e"]
CT["Ciphertext (c0, c1)"]

    EZA --> SU
    SU --> NTT
    NTT --> DYN
    NTT --> SE
    DYN --> C0
    DYN --> C1
    C0 --> CT
    C1 --> CT
```

The security is based on the hardness of the RLWE problem - given the ciphertext, it's computationally difficult to recover the plaintext without the secret key.

Sources: [native/src/seal/util/rlwe.cpp L189-L274](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rlwe.cpp#L189-L274)

### Symmetric Encryption Process

When encrypting with the secret key, the process is:

```mermaid
flowchart TD

EZS["encrypt_zero_symmetric()"]
SA["Sample a uniformly"]
SE["Sample error e"]
C1["c1 = a"]
C0["c0 = -(a·s + e)"]
CT["Ciphertext (c0, c1)"]
SS["save_seed option"]
RPS["Replace c1 with seed"]
SZ["Smaller ciphertext size"]

    EZS --> SA
    SA --> SE
    SE --> C1
    SE --> C0
    C0 --> CT
    C1 --> CT
    EZS --> SS
    SS --> RPS
    RPS --> SZ
```

The `save_seed` option allows storing just the seed used to generate the random polynomial instead of the full polynomial, reducing storage requirements.

Sources: [native/src/seal/util/rlwe.cpp L276-L406](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rlwe.cpp#L276-L406)

## Decryption Process

The `Decryptor` class is responsible for decrypting ciphertexts using the secret key.

### Decryption Flow

```mermaid
flowchart TD

DEC["Decryptor::decrypt()"]
SCH["Check encryption scheme"]
BFV["bfv_decrypt()"]
CKKS["ckks_decrypt()"]
BGV["bgv_decrypt()"]
DOT["dot_product_ct_sk_array()"]
COMP["c0 + c1·s + c2·s² + ..."]
BFV_POST["BFV: Scale and round"]
CKKS_POST["CKKS: Keep in NTT form"]
BGV_POST["BGV: Mod t and divide"]
PT["Plaintext result"]

    DEC --> SCH
    SCH --> BFV
    SCH --> CKKS
    SCH --> BGV
    BFV --> DOT
    CKKS --> DOT
    BGV --> DOT
    DOT --> COMP
    COMP --> BFV
    COMP --> CKKS
    COMP --> BGV
```

Each encryption scheme (BFV, CKKS, BGV) has its own decryption procedure, but all share the core step of computing the dot product of the ciphertext with the secret key.

Sources: [native/src/seal/decryptor.cpp L78-L112](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/decryptor.cpp#L78-L112)

 [native/src/seal/decryptor.cpp L114-L231](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/decryptor.cpp#L114-L231)

### Secret Key Array

For decryption, especially with ciphertexts that have undergone multiplication, the Decryptor needs powers of the secret key:

```mermaid
flowchart TD

CSKA["compute_secret_key_array()"]
PS["Powers: s, s², s³, ..."]
NT["Store in NTT form"]
DOT["dot_product_ct_sk_array()"]
GP["Get needed powers"]
DP["Compute dot product"]
RES["c0 + c1·s + c2·s² + ..."]

    CSKA --> PS
    PS --> NT
    DOT --> GP
    GP --> DP
    DP --> RES
```

The `compute_secret_key_array()` method lazily generates and caches powers of the secret key as needed for decryption.

Sources: [native/src/seal/decryptor.cpp L233-L295](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/decryptor.cpp#L233-L295)

 [native/src/seal/decryptor.cpp L299-L381](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/decryptor.cpp#L299-L381)

### Noise Budget Calculation

For the BFV and BGV schemes, SEAL can estimate the remaining "noise budget" in a ciphertext:

```mermaid
flowchart TD

INB["invariant_noise_budget()"]
DOT["dot_product_ct_sk_array()"]
EXN["Extract noise polynomial"]
CRT["CRT-compose the noise"]
NORM["Compute infinity norm"]
BIT["Calculate bit difference"]
RET["Return noise budget in bits"]

    INB --> DOT
    DOT --> EXN
    EXN --> CRT
    CRT --> NORM
    NORM --> BIT
    BIT --> RET
```

The noise budget indicates how many more operations can be performed on the ciphertext before decryption will fail.

Sources: [native/src/seal/decryptor.cpp L383-L460](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/decryptor.cpp#L383-L460)

## SEAL's Encryption and Key Management Components

The following table summarizes the core classes involved in encryption and key management:

| Class | Purpose | Key Methods |
| --- | --- | --- |
| `KeyGenerator` | Generates all types of cryptographic keys | `generate_sk()`, `generate_pk()`, `create_relin_keys()`, `create_galois_keys()` |
| `Encryptor` | Encrypts plaintexts using public or secret keys | `encrypt()`, `encrypt_symmetric()`, `encrypt_zero()`, `encrypt_zero_symmetric()` |
| `Decryptor` | Decrypts ciphertexts using the secret key | `decrypt()`, `invariant_noise_budget()` |
| `SecretKey` | Stores the secret key | Data container with serialization |
| `PublicKey` | Stores the public key components | Data container with serialization |
| `RelinKeys` | Stores relinearization keys | Inherits from `KSwitchKeys` |
| `GaloisKeys` | Stores Galois keys | Inherits from `KSwitchKeys` |

Sources: [native/src/seal/keygenerator.h L30-L380](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/keygenerator.h#L30-L380)

 [native/src/seal/encryptor.h L47-L432](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/encryptor.h#L47-L432)

 [native/src/seal/decryptor.h L50-L135](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/decryptor.h#L50-L135)

## Class Relationships

```mermaid
flowchart TD

SC["SEALContext"]
KG["KeyGenerator"]
ENC["Encryptor"]
DEC["Decryptor"]
SK["SecretKey"]
PK["PublicKey"]
RK["RelinKeys"]
GK["GaloisKeys"]
CT["Ciphertext"]
PT["Plaintext"]

    SC --> KG
    SC --> ENC
    SC --> DEC
    ENC --> PK
    ENC --> SK
    DEC --> SK
    CT --> DEC
subgraph Decryption ["Decryption"]
    DEC
    PT
    DEC --> PT
end

subgraph Encryption ["Encryption"]
    ENC
    CT
    ENC --> CT
end

subgraph Key_Generation ["Key Generation"]
    KG
    SK
    PK
    RK
    GK
    KG --> SK
    KG --> PK
    KG --> RK
    KG --> GK
end
```

Sources: [native/src/seal/keygenerator.h L30-L380](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/keygenerator.h#L30-L380)

 [native/src/seal/encryptor.h L47-L432](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/encryptor.h#L47-L432)

 [native/src/seal/decryptor.h L50-L135](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/decryptor.h#L50-L135)

## Performance and Security Considerations

When implementing encryption and key management with SEAL, consider the following:

1. **Key Generation Complexity**: The `KeyGenerator` operations, especially for Galois keys, can be computationally expensive. Generate keys once and serialize them for reuse.
2. **Symmetric vs. Asymmetric Encryption**: * Asymmetric encryption (`encrypt()`) uses the public key and is suitable when the encryptor doesn't have access to the secret key * Symmetric encryption (`encrypt_symmetric()`) uses the secret key and can be more efficient
3. **Serialization with Seeds**: When serializing keys or ciphertexts, the `save_seed` option (as in `create_public_key()` or `encrypt_symmetric()`) can significantly reduce the size of the serialized data by storing only a random seed instead of a full polynomial.
4. **Noise Budget Management**: For BFV and BGV schemes, monitor the noise budget of ciphertexts using `invariant_noise_budget()` to know when a refresh operation (like bootstrapping or modulus switching) may be necessary.

Sources: [native/src/seal/encryptor.cpp L88-L174](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/encryptor.cpp#L88-L174)

 [native/src/seal/decryptor.cpp L383-L460](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/decryptor.cpp#L383-L460)