# Key Encapsulation Mechanisms (KEM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kem/kem.c](src/kem/kem.c)
- [src/kem/kem.h](src/kem/kem.h)
- [src/sig/sig.c](src/sig/sig.c)
- [src/sig/sig.h](src/sig/sig.h)
- [tests/ACVP_Vectors/ML-DSA-keyGen-FIPS204/internalProjection.json](tests/ACVP_Vectors/ML-DSA-keyGen-FIPS204/internalProjection.json)
- [tests/ACVP_Vectors/ML-DSA-sigGen-FIPS204/internalProjection.json](tests/ACVP_Vectors/ML-DSA-sigGen-FIPS204/internalProjection.json)
- [tests/ACVP_Vectors/ML-DSA-sigVer-FIPS204/internalProjection.json](tests/ACVP_Vectors/ML-DSA-sigVer-FIPS204/internalProjection.json)
- [tests/ACVP_Vectors/ML-KEM-encapDecap-FIPS203/internalProjection.json](tests/ACVP_Vectors/ML-KEM-encapDecap-FIPS203/internalProjection.json)
- [tests/ACVP_Vectors/ML-KEM-keyGen-FIPS203/internalProjection.json](tests/ACVP_Vectors/ML-KEM-keyGen-FIPS203/internalProjection.json)
- [tests/ACVP_Vectors/fetch_values.sh](tests/ACVP_Vectors/fetch_values.sh)
- [tests/Wycheproof_Vectors/fetch_values.sh](tests/Wycheproof_Vectors/fetch_values.sh)
- [tests/Wycheproof_Vectors/mlkem_test/mlkem_test.json](tests/Wycheproof_Vectors/mlkem_test/mlkem_test.json)
- [tests/ds_benchmark.h](tests/ds_benchmark.h)
- [tests/speed_kem.c](tests/speed_kem.c)
- [tests/speed_sig.c](tests/speed_sig.c)
- [tests/speed_sig_stfl.c](tests/speed_sig_stfl.c)
- [tests/test_acvp_vectors.py](tests/test_acvp_vectors.py)
- [tests/test_aes.c](tests/test_aes.c)
- [tests/test_kem.c](tests/test_kem.c)
- [tests/test_kem_mem.c](tests/test_kem_mem.c)
- [tests/test_kem_vectors.sh](tests/test_kem_vectors.sh)
- [tests/test_sig.c](tests/test_sig.c)
- [tests/test_sig_mem.c](tests/test_sig_mem.c)
- [tests/test_sig_stfl.c](tests/test_sig_stfl.c)
- [tests/test_spdx.sh](tests/test_spdx.sh)
- [tests/test_wycheproof_vectors.py](tests/test_wycheproof_vectors.py)
- [tests/tmp_store.c](tests/tmp_store.c)
- [tests/vectors_kem.c](tests/vectors_kem.c)
- [tests/vectors_sig.c](tests/vectors_sig.c)

</details>



This page documents the Key Encapsulation Mechanisms (KEM) subsystem in liboqs. KEMs are cryptographic algorithms that allow two parties to establish a shared secret key over an insecure channel. They are a core component of post-quantum cryptography, designed to resist attacks from both classical and quantum computers.

For information about Digital Signatures, see [Digital Signatures (SIG)](#2.3). For information about Stateful Signatures, see [Stateful Signatures (SIG_STFL)](#2.4).

## Overview

Key Encapsulation Mechanisms provide a way to securely exchange symmetric keys using asymmetric cryptography. In liboqs, the KEM subsystem implements multiple post-quantum KEM algorithms with a consistent API, allowing applications to use these algorithms interchangeably.

The primary operations supported by the KEM API are:
- **Key pair generation**: Creating a public key and a corresponding secret key
- **Encapsulation**: Using a public key to generate a shared secret and an encapsulation (ciphertext)
- **Decapsulation**: Using a secret key and a ciphertext to recover the shared secret

### KEM Algorithm Workflow

```mermaid
sequenceDiagram
    participant A as "Party A"
    participant B as "Party B"
    Note over A,B: Key Exchange Process
    
    B->>B: OQS_KEM_keypair()
    Note right of B: Generates public key (pk)<br>and secret key (sk)
    
    B->>A: Send public key (pk)
    
    A->>A: OQS_KEM_encaps(pk)
    Note left of A: Generates shared secret (ss)<br>and ciphertext (ct)
    
    A->>B: Send ciphertext (ct)
    
    B->>B: OQS_KEM_decaps(ct, sk)
    Note right of B: Recovers the same<br>shared secret (ss)
    
    Note over A,B: Both parties now have the same shared secret
```

Sources: [src/kem/kem.h:133-218](), [tests/test_kem.c:113-235]()

## KEM API Structure

The KEM API is designed to provide a consistent interface for all supported algorithms. The central data structure is the `OQS_KEM` object, which encapsulates algorithm-specific details and operations.

```mermaid
classDiagram
    class OQS_KEM {
        +const char* method_name
        +const char* alg_version
        +uint8_t claimed_nist_level
        +bool ind_cca
        +size_t length_public_key
        +size_t length_secret_key
        +size_t length_ciphertext
        +size_t length_shared_secret
        +size_t length_keypair_seed
        +OQS_STATUS (*keypair_derand)(uint8_t*, uint8_t*, const uint8_t*)
        +OQS_STATUS (*keypair)(uint8_t*, uint8_t*)
        +OQS_STATUS (*encaps)(uint8_t*, uint8_t*, const uint8_t*)
        +OQS_STATUS (*decaps)(uint8_t*, const uint8_t*, const uint8_t*)
    }
```

Sources: [src/kem/kem.h:133-218]()

The KEM API provides the following main functions:

1. **Algorithm Selection and Management**:
   - `OQS_KEM_alg_identifier(size_t i)`: Returns the name of the i-th supported algorithm
   - `OQS_KEM_alg_count()`: Returns the number of supported algorithms
   - `OQS_KEM_alg_is_enabled(const char *method_name)`: Checks if a specific algorithm is enabled
   - `OQS_KEM_new(const char *method_name)`: Creates a new KEM object for the specified algorithm
   - `OQS_KEM_free(OQS_KEM *kem)`: Frees a KEM object

2. **Cryptographic Operations**:
   - `OQS_KEM_keypair(const OQS_KEM *kem, uint8_t *public_key, uint8_t *secret_key)`: Generates a key pair
   - `OQS_KEM_keypair_derand(const OQS_KEM *kem, uint8_t *public_key, uint8_t *secret_key, const uint8_t *seed)`: Deterministic key pair generation
   - `OQS_KEM_encaps(const OQS_KEM *kem, uint8_t *ciphertext, uint8_t *shared_secret, const uint8_t *public_key)`: Encapsulates a shared secret
   - `OQS_KEM_decaps(const OQS_KEM *kem, uint8_t *shared_secret, const uint8_t *ciphertext, const uint8_t *secret_key)`: Decapsulates a shared secret

Sources: [src/kem/kem.h:100-295](), [src/kem/kem.c:14-262]()

## Supported KEM Algorithms

liboqs implements multiple post-quantum KEM algorithms representing different cryptographic approaches. Each algorithm may have multiple parameter sets with different security levels and performance characteristics.

```mermaid
graph TD
    subgraph "KEM Algorithms in liboqs"
        KEM["OQS_KEM"]
        KEM --> BIKE["BIKE"]
        KEM --> CM["Classic McEliece"]
        KEM --> FM["FrodoKEM"]
        KEM --> HQC["HQC"]
        KEM --> KB["Kyber"]
        KEM --> ML["ML-KEM"]
        KEM --> NP["NTRU Prime"]
        
        BIKE --> BIKEL1["bike_l1"]
        BIKE --> BIKEL3["bike_l3"]
        BIKE --> BIKEL5["bike_l5"]
        
        CM --> CM1["classic_mceliece_*"]
        
        FM --> FM1["frodokem_640_aes"]
        FM --> FM2["frodokem_640_shake"]
        FM --> FM3["frodokem_976_aes"]
        FM --> FM4["frodokem_976_shake"]
        FM --> FM5["frodokem_1344_aes"]
        FM --> FM6["frodokem_1344_shake"]
        
        HQC --> HQC1["hqc_128"]
        HQC --> HQC2["hqc_192"]
        HQC --> HQC3["hqc_256"]
        
        KB --> KB1["kyber_512"]
        KB --> KB2["kyber_768"]
        KB --> KB3["kyber_1024"]
        
        ML --> ML1["ml_kem_512"]
        ML --> ML2["ml_kem_768"]
        ML --> ML3["ml_kem_1024"]
        
        NP --> NP1["ntruprime_sntrup761"]
    end
```

Sources: [src/kem/kem.h:34-93](), [.CMake/alg_support.cmake:82-143]()

The table below lists all supported KEM algorithms in liboqs:

| Algorithm Family | Variants | Cryptographic Assumption | NIST Level |
|------------------|----------|--------------------------|------------|
| BIKE | BIKE-L1, BIKE-L3, BIKE-L5 | Quasi-Cyclic Codes | 1, 3, 5 |
| Classic McEliece | Multiple variants | Goppa codes | 1, 3, 5 |
| FrodoKEM | 640/976/1344 with AES/SHAKE | Learning With Errors (LWE) | 1, 3, 5 |
| HQC | HQC-128, HQC-192, HQC-256 | Quasi-Cyclic Codes | 1, 3, 5 |
| Kyber | Kyber512, Kyber768, Kyber1024 | Module Learning With Errors (MLWE) | 1, 3, 5 |
| ML-KEM | ML-KEM-512, ML-KEM-768, ML-KEM-1024 | Module Learning With Errors (MLWE) | 1, 3, 5 |
| NTRU Prime | sntrup761 | NTRU Problem variant | 3 |

Sources: [src/kem/kem.h:34-93](), [.CMake/alg_support.cmake:82-143]()

## KEM Implementation Details

### Algorithm Selection and Initialization

The KEM subsystem follows a factory pattern for algorithm instantiation:

1. List available algorithms with `OQS_KEM_alg_identifier` and `OQS_KEM_alg_count`
2. Check if a specific algorithm is enabled with `OQS_KEM_alg_is_enabled`
3. Create an algorithm instance with `OQS_KEM_new`
4. Free the instance when done with `OQS_KEM_free`

Each KEM algorithm is implemented in its own module and can be independently enabled or disabled at compile time.

```mermaid
flowchart TD
    A["Application"] -->|"OQS_KEM_new(alg_name)"| B["src/kem/kem.c: OQS_KEM_new()"]
    B --> C{Switch on algorithm name}
    C -->|"alg_name = ml_kem_512"| D["OQS_KEM_ml_kem_512_new()"]
    C -->|"alg_name = kyber_768"| E["OQS_KEM_kyber_768_new()"]
    C -->|"alg_name = bike_l1"| F["OQS_KEM_bike_l1_new()"]
    C -->|"..."| G["..."]
    D --> H["Return OQS_KEM object"]
    E --> H
    F --> H
    G --> H
    H --> I["Application uses OQS_KEM object"]
```

Sources: [src/kem/kem.c:264-597]()

### Memory Management

The KEM API requires the caller to allocate sufficient memory for public keys, secret keys, ciphertexts, and shared secrets. The required sizes are specified in the `OQS_KEM` object:

- `length_public_key`: Size of the public key in bytes
- `length_secret_key`: Size of the secret key in bytes
- `length_ciphertext`: Size of the ciphertext in bytes
- `length_shared_secret`: Size of the shared secret in bytes
- `length_keypair_seed`: Size of the seed for deterministic keypair generation

Sources: [src/kem/kem.h:133-218](), [tests/test_kem.c:143-148]()

### KEM Operations

#### Keypair Generation

Generates a public key and a secret key for a specified KEM algorithm. Two variants are provided:

1. **Random keypair generation**: `OQS_KEM_keypair`
2. **Deterministic keypair generation**: `OQS_KEM_keypair_derand` (using a seed)

```mermaid
flowchart TD
    A["Application"] -->|"OQS_KEM_keypair(kem, pk, sk)"| B["src/kem/kem.c: OQS_KEM_keypair()"]
    B --> C["Call kem->keypair(pk, sk)"]
    C --> D["Algorithm-specific keypair generation"]
    D --> E["Return public key and secret key"]
    E --> F["Application stores keys"]
```

Sources: [src/kem/kem.h:177-188](), [tests/test_kem.c:179-208]()

#### Encapsulation

Uses a public key to generate a ciphertext and a shared secret:

```mermaid
flowchart TD
    A["Application"] -->|"OQS_KEM_encaps(kem, ct, ss, pk)"| B["src/kem/kem.c: OQS_KEM_encaps()"]
    B --> C["Call kem->encaps(ct, ss, pk)"]
    C --> D["Algorithm-specific encapsulation"]
    D --> E["Return ciphertext and shared secret"]
    E --> F["Application uses shared secret and sends ciphertext"]
```

Sources: [src/kem/kem.h:190-202](), [tests/test_kem.c:210-216]()

#### Decapsulation

Uses a secret key and a ciphertext to recover the shared secret:

```mermaid
flowchart TD
    A["Application"] -->|"OQS_KEM_decaps(kem, ss, ct, sk)"| B["src/kem/kem.c: OQS_KEM_decaps()"]
    B --> C["Call kem->decaps(ss, ct, sk)"]
    C --> D["Algorithm-specific decapsulation"]
    D --> E["Return shared secret"]
    E --> F["Application uses shared secret"]
```

Sources: [src/kem/kem.h:204-216](), [tests/test_kem.c:218-226]()

## Building and Configuring KEMs

The liboqs build system allows selectively enabling or disabling KEM algorithms using CMake options:

1. **Algorithm Families**: Enable or disable entire families
   - `OQS_ENABLE_KEM_BIKE`
   - `OQS_ENABLE_KEM_CLASSIC_MCELIECE`
   - `OQS_ENABLE_KEM_FRODOKEM`
   - `OQS_ENABLE_KEM_HQC`
   - `OQS_ENABLE_KEM_KYBER`
   - `OQS_ENABLE_KEM_ML_KEM`
   - `OQS_ENABLE_KEM_NTRUPRIME`

2. **Specific Algorithms**: Enable or disable specific algorithms
   - `OQS_ENABLE_KEM_bike_l1`
   - `OQS_ENABLE_KEM_ml_kem_512`
   - etc.

3. **Optimized Implementations**: Enable or disable platform-specific optimizations
   - `OQS_ENABLE_KEM_kyber_512_avx2`
   - `OQS_ENABLE_KEM_ml_kem_768_aarch64`
   - etc.

Sources: [.CMake/alg_support.cmake:82-143](), [.CMake/alg_support.cmake:238-408](), [src/oqsconfig.h.cmake:74-143]()

## Usage Example

Here's a general pattern for using the KEM API:

1. **Create a KEM object**:
   ```c
   OQS_KEM *kem = OQS_KEM_new("ML-KEM-768");
   if (kem == NULL) {
       // Algorithm not enabled or not found
       return ERROR;
   }
   ```

2. **Allocate memory for keys, ciphertext, and shared secret**:
   ```c
   uint8_t *public_key = malloc(kem->length_public_key);
   uint8_t *secret_key = malloc(kem->length_secret_key);
   uint8_t *ciphertext = malloc(kem->length_ciphertext);
   uint8_t *shared_secret_e = malloc(kem->length_shared_secret);
   uint8_t *shared_secret_d = malloc(kem->length_shared_secret);
   ```

3. **Generate a key pair**:
   ```c
   OQS_KEM_keypair(kem, public_key, secret_key);
   ```

4. **Perform encapsulation**:
   ```c
   OQS_KEM_encaps(kem, ciphertext, shared_secret_e, public_key);
   ```

5. **Perform decapsulation**:
   ```c
   OQS_KEM_decaps(kem, shared_secret_d, ciphertext, secret_key);
   ```

6. **Check if shared secrets match**:
   ```c
   if (memcmp(shared_secret_e, shared_secret_d, kem->length_shared_secret) == 0) {
       // Success: both parties have the same shared secret
   }
   ```

7. **Cleanup**:
   ```c
   OQS_MEM_secure_free(secret_key, kem->length_secret_key);
   OQS_MEM_secure_free(shared_secret_e, kem->length_shared_secret);
   OQS_MEM_secure_free(shared_secret_d, kem->length_shared_secret);
   free(public_key);
   free(ciphertext);
   OQS_KEM_free(kem);
   ```

Sources: [tests/test_kem.c:113-302]()

## Special Considerations

### ML-KEM Rejection Sampling

ML-KEM (formerly Kyber) implements a security feature called rejection sampling during decapsulation. If the ciphertext is invalid or the secret key is corrupted, the algorithm will generate a pseudorandom shared secret rather than failing. This provides protection against certain side-channel attacks.

Sources: [tests/test_kem.c:27-106](), [tests/test_kem.c:238-243]()

### Deterministic Key Generation

Some applications require deterministic key generation for testing or other specific purposes. The KEM API provides `OQS_KEM_keypair_derand` for this case, which takes an additional seed parameter to generate deterministic key pairs.

Sources: [src/kem/kem.h:163-176](), [tests/test_kem.c:179-195]()

### Platform-Specific Optimizations

Many KEM algorithms provide optimized implementations for specific platforms and CPU features:

- **x86_64**: AVX2, BMI2, POPCNT optimizations
- **ARM**: NEON optimizations
- **GPU**: CUDA optimizations via cuPQC

These optimizations are automatically selected at runtime based on CPU feature detection.

Sources: [.CMake/alg_support.cmake:238-408](), [src/oqsconfig.h.cmake:47-64]()