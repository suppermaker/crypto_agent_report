# Supported Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [docs/.Doxyfile](docs/.Doxyfile)
- [docs/algorithms/kem/classic_mceliece.md](docs/algorithms/kem/classic_mceliece.md)
- [docs/algorithms/kem/classic_mceliece.yml](docs/algorithms/kem/classic_mceliece.yml)
- [docs/algorithms/kem/hqc.md](docs/algorithms/kem/hqc.md)
- [docs/algorithms/kem/hqc.yml](docs/algorithms/kem/hqc.yml)
- [docs/algorithms/kem/kyber.md](docs/algorithms/kem/kyber.md)
- [docs/algorithms/kem/kyber.yml](docs/algorithms/kem/kyber.yml)
- [docs/algorithms/kem/ntruprime.md](docs/algorithms/kem/ntruprime.md)
- [docs/algorithms/sig/dilithium.md](docs/algorithms/sig/dilithium.md)
- [docs/algorithms/sig/dilithium.yml](docs/algorithms/sig/dilithium.yml)
- [docs/algorithms/sig/falcon.md](docs/algorithms/sig/falcon.md)
- [docs/algorithms/sig/falcon.yml](docs/algorithms/sig/falcon.yml)
- [docs/algorithms/sig/sphincs.md](docs/algorithms/sig/sphincs.md)
- [docs/algorithms/sig/sphincs.yml](docs/algorithms/sig/sphincs.yml)
- [scripts/copy_from_upstream/copy_from_upstream.py](scripts/copy_from_upstream/copy_from_upstream.py)
- [scripts/copy_from_upstream/copy_from_upstream.yml](scripts/copy_from_upstream/copy_from_upstream.yml)
- [scripts/doxyfy.py](scripts/doxyfy.py)
- [scripts/run_doxygen.sh](scripts/run_doxygen.sh)
- [src/kem/hqc/kem_hqc_128.c](src/kem/hqc/kem_hqc_128.c)
- [src/kem/hqc/kem_hqc_192.c](src/kem/hqc/kem_hqc_192.c)
- [src/kem/hqc/kem_hqc_256.c](src/kem/hqc/kem_hqc_256.c)

</details>



This page provides an overview of the post-quantum cryptographic algorithms implemented in liboqs, their security levels, implementation characteristics, and standardization status. For information about the general architecture of the library, see [Library Architecture](#2).

## Algorithm Categories and Standards Status

The liboqs library implements three categories of post-quantum cryptographic algorithms:

1. **Key Encapsulation Mechanisms (KEMs)** - Used for establishing shared secrets
2. **Digital Signature Algorithms (SIGs)** - Used for message authentication
3. **Stateful Signature Algorithms (SIG_STFL)** - Signature schemes that maintain state between operations

Among these algorithms, only ML-KEM (for key encapsulation) and ML-DSA (for digital signatures) are currently NIST standards. Other algorithms are either in the standardization process, continuing in the NIST competition, or are experimental in nature.

### Algorithm Classification by Standardization Status

```mermaid
graph TD
    A["Algorithm Categories"]
    A --> B["Key Encapsulation Mechanisms (KEMs)"]
    A --> C["Digital Signature Algorithms (SIGs)"]
    A --> D["Stateful Signature Algorithms (SIG_STFL)"]
    
    B --> B1["ML-KEM (FIPS 203)"]
    B --> B2["BIKE"]
    B --> B3["Classic McEliece"]
    B --> B4["FrodoKEM"]
    B --> B5["HQC"]
    B --> B6["Kyber"]
    B --> B7["NTRU-Prime"]
    
    C --> C1["ML-DSA (FIPS 204)"]
    C --> C2["Falcon"]
    C --> C3["SPHINCS+"]
    C --> C4["CROSS"]
    C --> C5["Dilithium"]
    C --> C6["MAYO"]
    C --> C7["SNOVA"]
    C --> C8["UOV"]
    
    D --> D1["XMSS"]
    D --> D2["LMS"]
    
    subgraph "Standardization Status"
        S1["NIST Standard: ML-KEM, ML-DSA"]
        S2["Selected for Standardization: Falcon, SPHINCS+"]
        S3["NIST Competition/Experimental: Others"]
    end
```

Sources: [README.md:42-88](), [scripts/copy_from_upstream/copy_from_upstream.yml:88-595]()

## Algorithm Implementation Strategy

The liboqs library uses a sophisticated approach to algorithm implementation that enables it to provide optimal performance across different platforms while maintaining compatibility.

### Implementation Architecture

```mermaid
flowchart TD
    A["Algorithm Implementation"]
    
    A --> B["Reference/Clean Implementation"]
    A --> C["Optimized Implementations"]
    
    B --> B1["Portable C code"]
    
    C --> C1["Architecture-Specific Optimizations"]
    C --> C2["Hardware Acceleration"]
    
    C1 --> C1a["x86_64 AVX2"]
    C1 --> C1b["ARM64/AArch64 NEON"]
    
    C2 --> C2a["GPU Acceleration (cuPQC)"]
    C2 --> C2b["Formal Verification (libjade)"]
    
    D["Runtime CPU Feature Detection"]
    D --- C1
    
    E["Configuration Options"]
    E --> E1["OQS_DIST_BUILD"]
    E --> E2["OQS_ALGS_ENABLED"]
    E --> E3["OQS_USE_CUPQC"]
    E --> E4["OQS_LIBJADE_BUILD"]
```

Sources: [CMakeLists.txt:15-30](), [.CMake/compiler_opts.cmake:1-38](), [README.md:30-38]()

## Key Encapsulation Mechanisms (KEMs)

Key Encapsulation Mechanisms are cryptographic primitives used to establish shared secrets between parties. The following KEMs are implemented in liboqs:

### ML-KEM (NIST Standard)

ML-KEM is the first NIST-standardized post-quantum key encapsulation mechanism, previously known as Kyber. The standard was finalized in FIPS 203.

| Parameter Set | Security Level | Public Key (bytes) | Secret Key (bytes) | Ciphertext (bytes) | Shared Secret (bytes) |
|---------------|---------------:|-------------------:|-------------------:|-------------------:|----------------------:|
| ML-KEM-512    | NIST Level 1   | 800                | 1632               | 768                | 32                    |
| ML-KEM-768    | NIST Level 3   | 1184               | 2400               | 1088               | 32                    |
| ML-KEM-1024   | NIST Level 5   | 1568               | 3168               | 1568               | 32                    |

In liboqs, ML-KEM has multiple implementations:
- Reference implementation (portable C)
- Optimized implementations (AVX2, AArch64)
- Formally verified implementations from libjade
- GPU-accelerated implementation via Nvidia cuPQC

Sources: [README.md:64-65](), [docs/algorithms/kem/kyber.yml:34-217]()

### BIKE

| Parameter Set | Security Level | Public Key (bytes) | Secret Key (bytes) | Ciphertext (bytes) | Shared Secret (bytes) |
|---------------|---------------:|-------------------:|-------------------:|-------------------:|----------------------:|
| BIKE-L1       | NIST Level 1   | 1541               | 281                | 1573               | 32                    |
| BIKE-L3       | NIST Level 3   | 3083               | 349                | 3114               | 32                    |
| BIKE-L5       | NIST Level 5   | 5122               | 413                | 5193               | 32                    |

Sources: [README.md:59](), [scripts/copy_from_upstream/copy_from_upstream.yml:141-157]()

### Classic McEliece

Classic McEliece includes numerous parameter sets with large public keys but small ciphertexts.

| Parameter Set             | Security Level | Public Key (bytes) | Secret Key (bytes) | Ciphertext (bytes) | Shared Secret (bytes) |
|---------------------------|---------------:|-------------------:|-------------------:|-------------------:|----------------------:|
| Classic-McEliece-348864   | NIST Level 1   | 261120             | 6492               | 96                 | 32                    |
| Classic-McEliece-348864f  | NIST Level 1   | 261120             | 6492               | 96                 | 32                    |
| Classic-McEliece-460896   | NIST Level 3   | 524160             | 13608              | 156                | 32                    |
| Classic-McEliece-460896f  | NIST Level 3   | 524160             | 13608              | 156                | 32                    |
| Classic-McEliece-6688128  | NIST Level 5   | 1044992            | 13932              | 208                | 32                    |
| Classic-McEliece-6688128f | NIST Level 5   | 1044992            | 13932              | 208                | 32                    |
| Classic-McEliece-6960119  | NIST Level 5   | 1047319            | 13948              | 194                | 32                    |
| Classic-McEliece-6960119f | NIST Level 5   | 1047319            | 13948              | 194                | 32                    |
| Classic-McEliece-8192128  | NIST Level 5   | 1357824            | 14120              | 208                | 32                    |
| Classic-McEliece-8192128f | NIST Level 5   | 1357824            | 14120              | 208                | 32                    |

Note: Parameter sets marked with † in the README have at least one implementation that uses a large amount of stack space, which may cause failures when run in threads or in constrained environments.

Sources: [README.md:60-61](), [docs/algorithms/kem/classic_mceliece.md:19-32]()

### FrodoKEM

| Parameter Set     | Security Level | Public Key (bytes) | Secret Key (bytes) | Ciphertext (bytes) | Shared Secret (bytes) |
|-------------------|---------------:|-------------------:|-------------------:|-------------------:|----------------------:|
| FrodoKEM-640-AES  | NIST Level 1   | 9616               | 19888              | 9720               | 16                    |
| FrodoKEM-640-SHAKE| NIST Level 1   | 9616               | 19888              | 9720               | 16                    |
| FrodoKEM-976-AES  | NIST Level 3   | 15632              | 31296              | 15744              | 24                    |
| FrodoKEM-976-SHAKE| NIST Level 3   | 15632              | 31296              | 15744              | 24                    |
| FrodoKEM-1344-AES | NIST Level 5   | 21520              | 43088              | 21632              | 32                    |
| FrodoKEM-1344-SHAKE| NIST Level 5  | 21520              | 43088              | 21632              | 32                    |

Sources: [README.md:61](), [scripts/copy_from_upstream/copy_from_upstream.yml:141-157]()

### HQC

| Parameter Set | Security Level | Public Key (bytes) | Secret Key (bytes) | Ciphertext (bytes) | Shared Secret (bytes) |
|---------------|---------------:|-------------------:|-------------------:|-------------------:|----------------------:|
| HQC-128       | NIST Level 1   | 2249               | 2305               | 4433               | 64                    |
| HQC-192       | NIST Level 3   | 4522               | 4586               | 8978               | 64                    |
| HQC-256       | NIST Level 5   | 7245               | 7317               | 14421              | 64                    |

Sources: [README.md:62](), [docs/algorithms/kem/hqc.md:17-21]()

### Kyber

The original Kyber implementation (now standardized as ML-KEM) remains available in liboqs.

| Parameter Set | Security Level | Public Key (bytes) | Secret Key (bytes) | Ciphertext (bytes) | Shared Secret (bytes) |
|---------------|---------------:|-------------------:|-------------------:|-------------------:|----------------------:|
| Kyber512      | NIST Level 1   | 800                | 1632               | 768                | 32                    |
| Kyber768      | NIST Level 3   | 1184               | 2400               | 1088               | 32                    |
| Kyber1024     | NIST Level 5   | 1568               | 3168               | 1568               | 32                    |

Sources: [README.md:63-64](), [docs/algorithms/kem/kyber.md:22-28]()

### NTRU Prime

| Parameter Set | Security Level | Public Key (bytes) | Secret Key (bytes) | Ciphertext (bytes) | Shared Secret (bytes) |
|---------------|---------------:|-------------------:|-------------------:|-------------------:|----------------------:|
| sntrup761     | NIST Level 2   | 1158               | 1763               | 1039               | 32                    |

Note: sntrup761 is included for interoperability testing only.

Sources: [README.md:65](), [docs/algorithms/kem/ntruprime.md:14-19]()

## Digital Signature Algorithms (SIGs)

Digital signature algorithms are cryptographic primitives used for message authentication and integrity verification. The following signature algorithms are implemented in liboqs:

### ML-DSA (NIST Standard)

ML-DSA is the NIST-standardized digital signature algorithm, previously known as Dilithium. The standard was finalized in FIPS 204.

| Parameter Set | Security Level | Public Key (bytes) | Secret Key (bytes) | Signature (bytes) |
|---------------|---------------:|-------------------:|-------------------:|-----------------:|
| ML-DSA-44     | NIST Level 1   | 1312               | 2528               | 2420             |
| ML-DSA-65     | NIST Level 3   | 1952               | 4000               | 3293             |
| ML-DSA-87     | NIST Level 5   | 2592               | 4864               | 4595             |

Sources: [README.md:75-76](), [scripts/copy_from_upstream/copy_from_upstream.yml:237-255]()

### Falcon (Selected for Standardization)

Falcon has been selected for standardization by NIST as an additional signature algorithm.

| Parameter Set     | Security Level | Public Key (bytes) | Secret Key (bytes) | Signature (bytes) |
|-------------------|---------------:|-------------------:|-------------------:|-----------------:|
| Falcon-512        | NIST Level 1   | 897                | 1281               | 752              |
| Falcon-1024       | NIST Level 5   | 1793               | 2305               | 1462             |
| Falcon-padded-512 | NIST Level 1   | 897                | 1281               | 666              |
| Falcon-padded-1024| NIST Level 5   | 1793               | 2305               | 1280             |

Sources: [README.md:72-73](), [docs/algorithms/sig/falcon.md:19-26]()

### SPHINCS+ (Selected for Standardization)

SPHINCS+ has been selected for standardization by NIST as an additional signature algorithm.

| Parameter Set                 | Security Level | Public Key (bytes) | Secret Key (bytes) | Signature (bytes) |
|-------------------------------|---------------:|-------------------:|-------------------:|-----------------:|
| SPHINCS+-SHA2-128f-simple     | NIST Level 1   | 32                 | 64                 | 17088            |
| SPHINCS+-SHA2-128s-simple     | NIST Level 1   | 32                 | 64                 | 7856             |
| SPHINCS+-SHA2-192f-simple     | NIST Level 3   | 48                 | 96                 | 35664            |
| SPHINCS+-SHA2-192s-simple     | NIST Level 3   | 48                 | 96                 | 16224            |
| SPHINCS+-SHA2-256f-simple     | NIST Level 5   | 64                 | 128                | 49856            |
| SPHINCS+-SHA2-256s-simple     | NIST Level 5   | 64                 | 128                | 29792            |
| SPHINCS+-SHAKE-128f-simple    | NIST Level 1   | 32                 | 64                 | 17088            |
| SPHINCS+-SHAKE-128s-simple    | NIST Level 1   | 32                 | 64                 | 7856             |
| SPHINCS+-SHAKE-192f-simple    | NIST Level 3   | 48                 | 96                 | 35664            |
| SPHINCS+-SHAKE-192s-simple    | NIST Level 3   | 48                 | 96                 | 16224            |
| SPHINCS+-SHAKE-256f-simple    | NIST Level 5   | 64                 | 128                | 49856            |
| SPHINCS+-SHAKE-256s-simple    | NIST Level 5   | 64                 | 128                | 29792            |

Sources: [README.md:73-79](), [docs/algorithms/sig/sphincs.md:19-33]()

### CROSS

CROSS provides multiple variants organized by security level, optimization priority (balanced, fast, small), and algorithm variant (RSDP or RSDPG).

| Parameter Set            | Security Level | Public Key (bytes) | Secret Key (bytes) | Signature (bytes) |
|--------------------------|---------------:|-------------------:|-------------------:|-----------------:|
| cross-rsdp-128-balanced  | NIST Level 1   | Varies             | Varies             | Varies           |
| cross-rsdp-128-fast      | NIST Level 1   | Varies             | Varies             | Varies           |
| cross-rsdp-128-small     | NIST Level 1   | Varies             | Varies             | Varies           |
| cross-rsdp-192-balanced  | NIST Level 3   | Varies             | Varies             | Varies           |
| cross-rsdp-192-fast      | NIST Level 3   | Varies             | Varies             | Varies           |
| cross-rsdp-192-small     | NIST Level 3   | Varies             | Varies             | Varies           |
| cross-rsdp-256-balanced  | NIST Level 5   | Varies             | Varies             | Varies           |
| cross-rsdp-256-fast      | NIST Level 5   | Varies             | Varies             | Varies           |
| cross-rsdp-256-small     | NIST Level 5   | Varies             | Varies             | Varies           |
| cross-rsdpg-128-balanced | NIST Level 1   | Varies             | Varies             | Varies           |
| cross-rsdpg-128-fast     | NIST Level 1   | Varies             | Varies             | Varies           |
| cross-rsdpg-128-small    | NIST Level 1   | Varies             | Varies             | Varies           |
| cross-rsdpg-192-balanced | NIST Level 3   | Varies             | Varies             | Varies           |
| cross-rsdpg-192-fast     | NIST Level 3   | Varies             | Varies             | Varies           |
| cross-rsdpg-192-small    | NIST Level 3   | Varies             | Varies             | Varies           |
| cross-rsdpg-256-balanced | NIST Level 5   | Varies             | Varies             | Varies           |
| cross-rsdpg-256-fast     | NIST Level 5   | Varies             | Varies             | Varies           |
| cross-rsdpg-256-small    | NIST Level 5   | Varies             | Varies             | Varies           |

Sources: [README.md:71](), [scripts/copy_from_upstream/copy_from_upstream.yml:372-465]()

### Dilithium

The original Dilithium implementation (now standardized as ML-DSA) remains available in liboqs.

| Parameter Set | Security Level | Public Key (bytes) | Secret Key (bytes) | Signature (bytes) |
|---------------|---------------:|-------------------:|-------------------:|-----------------:|
| Dilithium2    | NIST Level 2   | 1312               | 2528               | 2420             |
| Dilithium3    | NIST Level 3   | 1952               | 4000               | 3293             |
| Dilithium5    | NIST Level 5   | 2592               | 4864               | 4595             |

Sources: [README.md:72](), [docs/algorithms/sig/dilithium.md:19-24]()

### MAYO

| Parameter Set | Security Level | Public Key (bytes) | Secret Key (bytes) | Signature (bytes) |
|---------------|---------------:|-------------------:|-------------------:|-----------------:|
| MAYO-1        | NIST Level 1   | 46                 | 24                 | 260              |
| MAYO-2        | NIST Level 2   | 63                 | 32                 | 355              |
| MAYO-3        | NIST Level 3   | 74                 | 32                 | 416              |
| MAYO-5        | NIST Level 5   | 106                | 49                 | 595              |

Sources: [README.md:74](), [scripts/copy_from_upstream/copy_from_upstream.yml:347-370]()

### SNOVA

SNOVA provides multiple parameter sets with different security levels and optimizations.

| Parameter Set          | Security Level | Public Key (bytes) | Secret Key (bytes) | Signature (bytes) |
|------------------------|---------------:|-------------------:|-------------------:|-----------------:|
| SNOVA_24_5_4           | Varies         | Varies             | Varies             | Varies           |
| SNOVA_24_5_4_SHAKE     | Varies         | Varies             | Varies             | Varies           |
| SNOVA_24_5_4_esk       | Varies         | Varies             | Varies             | Varies           |
| SNOVA_24_5_4_SHAKE_esk | Varies         | Varies             | Varies             | Varies           |
| SNOVA_37_17_2          | Varies         | Varies             | Varies             | Varies           |
| SNOVA_25_8_3           | Varies         | Varies             | Varies             | Varies           |
| SNOVA_56_25_2          | Varies         | Varies             | Varies             | Varies           |
| SNOVA_49_11_3          | Varies         | Varies             | Varies             | Varies           |
| SNOVA_37_8_4           | Varies         | Varies             | Varies             | Varies           |
| SNOVA_24_5_5           | Varies         | Varies             | Varies             | Varies           |
| SNOVA_60_10_4          | Varies         | Varies             | Varies             | Varies           |
| SNOVA_29_6_5           | Varies         | Varies             | Varies             | Varies           |

Sources: [README.md:76](), [scripts/copy_from_upstream/copy_from_upstream.yml:532-595]()

### UOV

UOV provides multiple parameter sets with different security levels and optimizations.

| Parameter Set    | Security Level | Public Key (bytes) | Secret Key (bytes) | Signature (bytes) |
|------------------|---------------:|-------------------:|-------------------:|-----------------:|
| OV-Is            | Varies         | Varies             | Varies             | Varies           |
| OV-Ip            | Varies         | Varies             | Varies             | Varies           |
| OV-III           | Varies         | Varies             | Varies             | Varies           |
| OV-V             | Varies         | Varies             | Varies             | Varies           |
| OV-Is-pkc        | Varies         | Varies             | Varies             | Varies           |
| OV-Ip-pkc        | Varies         | Varies             | Varies             | Varies           |
| OV-III-pkc       | Varies         | Varies             | Varies             | Varies           |
| OV-V-pkc         | Varies         | Varies             | Varies             | Varies           |
| OV-Is-pkc-skc    | Varies         | Varies             | Varies             | Varies           |
| OV-Ip-pkc-skc    | Varies         | Varies             | Varies             | Varies           |
| OV-III-pkc-skc   | Varies         | Varies             | Varies             | Varies           |
| OV-V-pkc-skc     | Varies         | Varies             | Varies             | Varies           |

Sources: [README.md:77](), [scripts/copy_from_upstream/copy_from_upstream.yml:467-530]()

## Stateful Signature Algorithms (SIG_STFL)

Stateful signature algorithms maintain state between operations, unlike the stateless algorithms above. These algorithms typically offer better performance but require careful state management to avoid security issues.

### XMSS

XMSS (eXtended Merkle Signature Scheme) supports numerous parameter sets with different hash functions (SHA2, SHAKE), tree heights, and security levels.

| Parameter Set Category | Description | Number of Variants |
|-----------------------|-------------|------------------:|
| XMSS-SHA2             | Uses SHA2 hash function | 9 variants |
| XMSS-SHAKE            | Uses SHAKE hash function | 9 variants |
| XMSSMT-SHA2           | Multi-tree variant with SHA2 | 7 variants |
| XMSSMT-SHAKE          | Multi-tree variant with SHAKE | 7 variants |

Sources: [README.md:81-82]()

### LMS

LMS (Leighton-Micali Signature) supports numerous parameter sets with different parameters.

| Parameter Set Category | Description | Number of Variants |
|-----------------------|-------------|------------------:|
| LMS_SHA256            | Single-tree variants | 20 variants |
| LMS_SHA256 Hierarchical | Two-level tree variants | 13 variants |

Sources: [README.md:82-83]()

## Implementation Characteristics

The library provides multiple implementations for many algorithms, optimized for different architectures. These implementations are chosen at runtime based on CPU feature detection.

### Runtime Implementation Selection

```mermaid
flowchart TD
    A["Algorithm Instantiation"] --> B{"CPU Feature\nDetection"}
    
    B -->|"x86_64 + AVX2"| C["AVX2 Implementation"]
    B -->|"ARM64 + NEON"| D["AArch64 Implementation"]
    B -->|"CUDA GPU available"| E["CUDA Implementation (ML-KEM)"]
    B -->|"No special features"| F["Reference Implementation"]
    
    C --> G["Algorithm Instance"]
    D --> G
    E --> G
    F --> G
```

Sources: [docs/algorithms/kem/kyber.md:31-43](), [docs/algorithms/sig/dilithium.md:26-34]()

### Implementation Characteristics Matrix

Key implementation characteristics for each algorithm variant include:
- Supported architectures (x86_64, ARM64, etc.)
- Supported operating systems (Linux, Darwin/macOS, Windows)
- Required CPU extensions (AVX2, BMI2, POPCNT, etc.)
- Constant-time implementation (to protect against timing side-channels)
- Stack usage characteristics

For example, ML-KEM-512 has the following implementations:

| Implementation | Architecture | OS Support | CPU Extensions | Constant-Time | Large Stack |
|----------------|--------------|------------|----------------|---------------|-------------|
| Reference      | All          | All        | None           | Yes           | No          |
| AVX2           | x86_64       | Linux/macOS| AVX2, BMI2, POPCNT | Yes      | No          |
| AArch64        | ARM64_V8     | Linux/macOS| None           | Yes           | No          |
| libjade ref    | x86_64       | Linux/macOS| None           | Yes           | No          |
| libjade avx2   | x86_64       | Linux/macOS| AVX2, BMI2, POPCNT | Yes      | No          |

Sources: [docs/algorithms/kem/kyber.md:31-43](), [docs/algorithms/sig/dilithium.md:26-34](), [docs/algorithms/kem/classic_mceliece.md:34-124]()

### API Structure and Implementation Mapping

```mermaid
classDiagram
    class OQS_KEM {
        +char* method_name
        +char* alg_version
        +uint8_t claimed_nist_level
        +bool ind_cca
        +size_t length_public_key
        +size_t length_secret_key
        +size_t length_ciphertext
        +size_t length_shared_secret
        +OQS_STATUS (*keypair)(uint8_t*, uint8_t*)
        +OQS_STATUS (*encaps)(uint8_t*, uint8_t*, const uint8_t*)
        +OQS_STATUS (*decaps)(uint8_t*, const uint8_t*, const uint8_t*)
    }
    
    class OQS_SIG {
        +char* method_name
        +char* alg_version
        +uint8_t claimed_nist_level
        +bool euf_cma
        +size_t length_public_key
        +size_t length_secret_key
        +size_t length_signature
        +OQS_STATUS (*keypair)(uint8_t*, uint8_t*)
        +OQS_STATUS (*sign)(uint8_t*, size_t*, const uint8_t*, size_t, const uint8_t*)
        +OQS_STATUS (*verify)(const uint8_t*, size_t, const uint8_t*, size_t, const uint8_t*)
    }
    
    class OQS_SIG_STFL {
        +char* method_name
        +char* alg_version
        +uint8_t claimed_nist_level
        +bool euf_cma
        +size_t length_public_key
        +size_t length_secret_key
        +size_t length_signature
        +OQS_STATUS (*keypair)(uint8_t*, OQS_SIG_STFL_SECRET_KEY*)
        +OQS_STATUS (*sign)(uint8_t*, size_t*, const uint8_t*, size_t, OQS_SIG_STFL_SECRET_KEY*)
        +OQS_STATUS (*verify)(const uint8_t*, size_t, const uint8_t*, size_t, const uint8_t*)
    }
    
    OQS_KEM <|-- ML_KEM_512
    OQS_KEM <|-- ML_KEM_768
    OQS_KEM <|-- ML_KEM_1024
    OQS_KEM <|-- BIKE_L1
    OQS_KEM <|-- Classic_McEliece_348864
    
    OQS_SIG <|-- ML_DSA_44
    OQS_SIG <|-- ML_DSA_65
    OQS_SIG <|-- ML_DSA_87
    OQS_SIG <|-- Falcon_512
    OQS_SIG <|-- SPHINCS_SHA2_128f_simple
    
    OQS_SIG_STFL <|-- XMSS_SHA2_10_256
    OQS_SIG_STFL <|-- LMS_SHA256_H5_W1
```

Sources: [README.md:11-36]()

## Security Considerations

When implementing post-quantum cryptography, there are important security considerations:

1. Not all algorithms have received the same level of scrutiny as traditionally deployed algorithms
2. Some algorithms include implementations that may not be constant-time, potentially leaking information through timing side-channels
3. Some implementations use large amounts of stack space and may cause failures in constrained environments
4. For the most security-critical applications, it is recommended to use hybrid cryptography that combines post-quantum algorithms with traditional algorithms

In particular:
- Only ML-KEM and ML-DSA are NIST standards
- NIST has also selected Falcon and SPHINCS+ for standardization
- HQC is temporarily disabled by default due to a recently discovered security flaw
- Some Classic McEliece parameter sets have known memory leak issues when built with certain compiler optimizations

Sources: [README.md:84-92](), [SECURITY.md:19-29](), [RELEASE.md:48]()

## Runtime Algorithm Selection

Liboqs provides a mechanism to control which algorithms are available through the `OQS_ALGS_ENABLED` configuration variable, which allows selecting algorithms from different categories:

- `NIST_R4`: Includes NIST Round 4 finalists
- `NIST_SIG_ONRAMP`: Includes NIST Signature On-Ramp algorithms
- `STD`: Includes only standardized algorithms (ML-KEM and ML-DSA)
- `ALL`: Includes all algorithms (default)

Sources: [README.md:53](), [.github/workflows/linux.yml:46-65]()

## New Features in Recent Releases

Recent releases of liboqs have added several new features:

1. Deterministic key generation API for KEMs (currently only supported by ML-KEM)
2. Support for ML-KEM implementations from new sources:
   - Formally verified portable C, AVX2, and AArch64 implementations from PQCP's mlkem-native
   - GPU-accelerated CUDA implementation from Nvidia cuPQC
3. Updated CROSS and MAYO to NIST Additional Signatures Round 2 versions
4. Added UOV algorithm from NIST Additional Signatures Round 2
5. Support for new architectures, including loongarch64

Sources: [RELEASE.md:30-106]()