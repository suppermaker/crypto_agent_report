# Known Answer Tests (KAT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/ACVP_Vectors/ML-DSA-keyGen-FIPS204/internalProjection.json](tests/ACVP_Vectors/ML-DSA-keyGen-FIPS204/internalProjection.json)
- [tests/ACVP_Vectors/ML-DSA-sigGen-FIPS204/internalProjection.json](tests/ACVP_Vectors/ML-DSA-sigGen-FIPS204/internalProjection.json)
- [tests/ACVP_Vectors/ML-DSA-sigVer-FIPS204/internalProjection.json](tests/ACVP_Vectors/ML-DSA-sigVer-FIPS204/internalProjection.json)
- [tests/ACVP_Vectors/ML-KEM-encapDecap-FIPS203/internalProjection.json](tests/ACVP_Vectors/ML-KEM-encapDecap-FIPS203/internalProjection.json)
- [tests/ACVP_Vectors/ML-KEM-keyGen-FIPS203/internalProjection.json](tests/ACVP_Vectors/ML-KEM-keyGen-FIPS203/internalProjection.json)
- [tests/ACVP_Vectors/fetch_values.sh](tests/ACVP_Vectors/fetch_values.sh)
- [tests/Wycheproof_Vectors/fetch_values.sh](tests/Wycheproof_Vectors/fetch_values.sh)
- [tests/Wycheproof_Vectors/mlkem_test/mlkem_test.json](tests/Wycheproof_Vectors/mlkem_test/mlkem_test.json)
- [tests/kat_kem.c](tests/kat_kem.c)
- [tests/kat_sig.c](tests/kat_sig.c)
- [tests/test_acvp_vectors.py](tests/test_acvp_vectors.py)
- [tests/test_kem_vectors.sh](tests/test_kem_vectors.sh)
- [tests/test_wycheproof_vectors.py](tests/test_wycheproof_vectors.py)
- [tests/vectors_kem.c](tests/vectors_kem.c)
- [tests/vectors_sig.c](tests/vectors_sig.c)

</details>



Known Answer Tests (KAT) are a critical component of the liboqs testing framework. They provide a mechanism for verifying that cryptographic algorithm implementations consistently produce the expected outputs for predetermined inputs. This page documents the KAT system in liboqs, its architecture, implementation, and usage across different algorithm types.

For information about the broader testing framework, see [Testing Framework](#4), and for performance benchmarking specifically, see [Performance Benchmarking](#4.3).

## Purpose and Overview

The primary purposes of the KAT system in liboqs are:

1. **Implementation Verification**: Ensure that algorithm implementations produce the expected outputs for known inputs
2. **Regression Testing**: Detect unintended changes in behavior when modifying code
3. **Interoperability Testing**: Verify compatibility with reference implementations or standards
4. **Debugging**: Provide reproducible test cases for diagnosing issues

The KAT system supports three main types of post-quantum cryptographic algorithms:
- Key Encapsulation Mechanisms (KEMs)
- Digital Signatures (SIGs)
- Stateful Signatures (SIG_STFL)

## KAT System Architecture

The KAT system consists of several integrated components that work together to provide deterministic testing of cryptographic implementations.

```mermaid
flowchart TD
    subgraph "KAT Core Components"
        A["Deterministic PRNG"] --> B["KAT Generation"]
        B --> C["KAT Storage"]
        C --> D["KAT Verification"]
        A --> D
    end
    
    subgraph "Algorithm Types"
        E["KEM KATs"] --> B
        F["SIG KATs"] --> B
        G["SIG_STFL KATs"] --> B
    end
    
    subgraph "Testing Integration"
        D --> H["Correctness Tests"]
        D --> I["CI/CD Verification"]
    end
    
    J["Seed Values"] --> A
```

Sources: [src/common/rand/rand_nist.c:74-102](), [tests/kat_kem.c:23-137](), [tests/kat_sig.c]()

### KAT Workflow

The following diagram illustrates the typical workflow for generating and using KATs in liboqs:

```mermaid
sequenceDiagram
    participant User
    participant KAT_Generator
    participant DRBG as "Deterministic PRNG"
    participant Algorithm as "Algorithm Implementation"
    participant KAT_Storage

    User->>KAT_Generator: Request KAT generation
    KAT_Generator->>DRBG: Initialize with seed
    DRBG-->>KAT_Generator: Deterministic random stream
    
    loop For each test vector
        KAT_Generator->>DRBG: Get random bytes
        DRBG-->>KAT_Generator: Deterministic bytes
        KAT_Generator->>Algorithm: Execute with controlled inputs
        Algorithm-->>KAT_Generator: Outputs (keys, ciphertexts, signatures)
        KAT_Generator->>KAT_Storage: Store inputs and outputs
    end
    
    KAT_Storage-->>User: KAT data for verification
```

Sources: [tests/kat_kem.c:70-114](), [tests/kat_sig.c]()

## Deterministic Randomness for KATs

The foundation of the KAT system is a deterministic pseudo-random number generator (PRNG) that ensures reproducible results. liboqs implements a NIST-compliant deterministic random bit generator (DRBG) specifically for KAT testing.

### NIST DRBG Implementation

The NIST DRBG is implemented in `rand_nist.c` and provides the following key functions:

- `OQS_randombytes_nist_kat_init_256bit`: Initializes the DRBG with a seed
- `OQS_randombytes_nist_kat`: Generates deterministic random bytes
- `OQS_randombytes_nist_kat_get_state`/`OQS_randombytes_nist_kat_set_state`: Manages DRBG state

```mermaid
classDiagram
    class OQS_NIST_DRBG_struct {
        +uint8_t Key[32]
        +uint8_t V[16]
        +int32_t reseed_counter
    }
    
    class PRNG_Functions {
        +OQS_randombytes_nist_kat_init_256bit()
        +OQS_randombytes_nist_kat()
        +OQS_randombytes_nist_kat_get_state()
        +OQS_randombytes_nist_kat_set_state()
    }
    
    OQS_NIST_DRBG_struct -- PRNG_Functions
```

Sources: [src/common/rand/rand_nist.c:30-120]()

### Seeding Process

The KAT system uses fixed seed values to ensure deterministic behavior:

1. For standard KAT generation, a predefined entropy input is used (often sequential bytes)
2. Personalization strings can be used to modify the initial seed
3. The seed is processed through the DRBG to initialize the Key and V values
4. This state is then used to generate deterministic random bytes

Sources: [src/common/rand/rand_nist.c:62-73](), [tests/kat_kem.c:50-55]()

## KAT Implementation by Algorithm Type

### KEM KATs

KEM (Key Encapsulation Mechanism) KATs test the three core operations of KEM algorithms:
- Key generation
- Encapsulation
- Decapsulation

The KAT vectors include:
- Random seed
- Public key
- Secret key
- Ciphertext
- Shared secret

```
Example KAT format for KEMs:
count = 0
seed = [48 bytes of seed data]
pk = [public key bytes]
sk = [secret key bytes]
ct = [ciphertext bytes]
ss = [shared secret bytes]
```

Sources: [tests/kat_kem.c:23-137]()

### Signature KATs

Signature KATs test the three core operations of signature algorithms:
- Key generation
- Signature generation
- Signature verification

The KAT vectors include:
- Random seed
- Public key
- Secret key
- Message
- Signature

For each signature algorithm, the KAT process may have algorithm-specific formatting for the combined message and signature.

Sources: [tests/kat_sig.c:32-425]()

### Stateful Signature KATs

Stateful signature algorithms like XMSS and LMS have additional KAT requirements due to their stateful nature:

1. The KAT files contain pre-generated keypairs, as key generation can be time-consuming
2. State management is essential during testing
3. Special handling is needed for serializing and deserializing keys

The KAT files for stateful signatures are stored in JSON format and contain cryptographic hashes of the expected outputs.

Sources: [tests/test_sig_stfl.c:244-350](), [tests/KATs/sig_stfl/kats.json:1-53]()

## KAT Generation and Usage

### KAT Generation

The KAT generation process follows these steps:

1. Initialize the DRBG with a fixed seed
2. Save the PRNG state
3. Generate a keypair
4. For KEMs: Perform encapsulation to generate a ciphertext and shared secret
5. For Signatures: Generate a signature for a test message
6. Verify the result (decapsulation or signature verification)
7. Output the test vectors (inputs and expected outputs)
8. Restore the PRNG state for the next test case

Sources: [tests/kat_kem.c:70-114]()

### KAT Usage in Testing

KATs are used in the liboqs testing framework in several ways:

1. **Validation Testing**: Verifying that implementations produce the expected outputs
2. **Regression Testing**: Ensuring that code changes don't modify output values
3. **Interoperability Testing**: Verifying compatibility with reference implementations

The following table shows how KATs are integrated with different test types:

| Test Type | KAT Usage | Implementation File |
|-----------|-----------|---------------------|
| KEM Correctness | Uses KATs for deterministic testing | `tests/test_kem.c` |
| Signature Correctness | Uses KATs for deterministic testing | `tests/test_sig.c` |
| Stateful Signature | Loads keypairs from KAT files | `tests/test_sig_stfl.c` |
| CI/CD Verification | Runs KAT tests to verify implementations | GitHub Actions workflows |

Sources: [tests/test_kem.c:1-416](), [tests/test_sig.c:1-351](), [tests/test_sig_stfl.c:1-662]()

## Deterministic Testing API

liboqs provides a set of APIs for integrating KATs into the testing process:

```mermaid
classDiagram
    class OQS_KAT_PRNG {
        +size_t max_kats
    }
    
    class KAT_API {
        +OQS_KAT_PRNG_new(const char *alg_name)
        +OQS_KAT_PRNG_free(OQS_KAT_PRNG *prng)
        +OQS_KAT_PRNG_seed(OQS_KAT_PRNG *prng, const uint8_t *seed, const uint8_t *personalization_string)
        +OQS_KAT_PRNG_save_state(OQS_KAT_PRNG *prng)
        +OQS_KAT_PRNG_restore_state(OQS_KAT_PRNG *prng)
    }
    
    OQS_KAT_PRNG -- KAT_API
```

This API is used within the test files to create a controlled environment for deterministic testing.

Sources: [tests/kat_kem.c:37-39](), [tests/kat_kem.c:75-113]()

## Rejection Testing for ML-KEM

For ML-KEM (Kyber), the KAT system includes special tests for the rejection sampling mechanism:

1. **Scenario 1**: Testing with a corrupted secret key
2. **Scenario 2**: Testing with a corrupted ciphertext

In both cases, when rejection sampling occurs, the system verifies that the correct pseudorandom fallback mechanism is used.

Sources: [tests/test_kem.c:26-107]()

## KAT File Storage and Formats

Different algorithm types use different storage formats for KATs:

| Algorithm Type | Storage Format | Location |
|----------------|---------------|----------|
| KEMs | Plaintext with key-value pairs | Generated by `kat_kem` |
| Signatures | Plaintext with key-value pairs | Generated by `kat_sig` |
| Stateful Signatures | JSON file with hash values | `tests/KATs/sig_stfl/kats.json` |

For stateful signatures, the KAT files contain cryptographic hashes of expected outputs rather than the full outputs, due to the large size of some stateful signature keys and outputs.

Sources: [tests/KATs/sig_stfl/kats.json:1-53]()

## Integration with CI/CD Pipeline

The KAT system is integrated into the CI/CD pipeline to ensure continuous verification of algorithm implementations:

```mermaid
flowchart LR
    A["Code Changes"] --> B["CI/CD Workflow"]
    B --> C["Run KAT Tests"]
    C --> D{Tests Pass?}
    D -->|Yes| E["Merge Changes"]
    D -->|No| F["Fix Implementation"]
    F --> A
```

This ensures that all algorithm implementations consistently produce the expected outputs, maintaining interoperability and correctness.

Sources: [.CMake/alg_support.cmake:1-579]()

## Conclusion

The Known Answer Tests system in liboqs provides a robust framework for verifying the correctness of post-quantum cryptographic implementations. By using deterministic randomness and carefully designed test vectors, it enables reliable validation of algorithm behavior across different platforms and code changes.

For more information on testing specific algorithm types, refer to the relevant test files and the broader testing framework documentation.