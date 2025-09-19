## Library Initialization and Cleanup

The liboqs library provides functions for initialization and cleanup:

```c
OQS_API void OQS_init(void);
OQS_API void OQS_thread_stop(void);
OQS_API void OQS_destroy(void);
OQS_API const char *OQS_version(void);
```

- `OQS_init()`: Initializes the library, including CPU feature detection
- `OQS_thread_stop()`: Stops OpenSSL threads (if used) to allow proper resource cleanup
- `OQS_destroy()`: Frees resources used by the library
- `OQS_version()`: Returns the library version string

Applications should call `OQS_init()` before using any other liboqs functions, and `OQS_destroy()` when they're done with the library. In multithreaded applications, each thread should call `OQS_thread_stop()` before exiting.

```mermaid
sequenceDiagram
    participant App as Application
    participant Lib as liboqs Library
    
    App->>Lib: OQS_init()
    Note over Lib: Initialize CPU feature detection
    Note over Lib: Prefetch OpenSSL objects (if used)
    
    App->>Lib: Use liboqs functions...
    
    opt Multithreaded Application
        App->>Lib: OQS_thread_stop()
        Note over Lib: Stop OpenSSL threads
    end
    
    App->>Lib: OQS_destroy()
    Note over Lib: Free OpenSSL objects (if used)
    Note over Lib: Clean up resources
```

Sources: [src/common/common.h:157-181](), [src/common/common.c:237-257](), [src/common/ossl_helpers.c:86-102]()
# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTORS](CONTRIBUTORS)
- [RELEASE.md](RELEASE.md)
- [SECURITY.md](SECURITY.md)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/common/common.c](src/common/common.c)
- [src/common/common.h](src/common/common.h)
- [src/common/ossl_functions.h](src/common/ossl_functions.h)
- [src/common/ossl_helpers.c](src/common/ossl_helpers.c)
- [src/common/ossl_helpers.h](src/common/ossl_helpers.h)
- [src/common/rand/rand.c](src/common/rand/rand.c)
- [tests/CMakeLists.txt](tests/CMakeLists.txt)

</details>



This document explains the core Application Programming Interface (API) of liboqs, the Open Quantum Safe library for quantum-resistant cryptography. The Core API provides a common interface for interacting with the library's key encapsulation mechanisms (KEMs), digital signature algorithms (SIGs), and stateful signature algorithms (SIG_STFL). For specific details about implementing these cryptographic mechanisms, see [Key Encapsulation Mechanisms (KEM)](#2.2), [Digital Signatures (SIG)](#2.3), and [Stateful Signatures (SIG_STFL)](#2.4).

## API Structure Overview

The liboqs Core API is designed around three main components:

1. **Algorithm Registry** - Functions to discover and check availability of algorithms
2. **Algorithm Objects** - Structures representing cryptographic algorithms and their operations
3. **Common Utilities** - Support functions for memory management, CPU features, and randomness

These components work together to provide a consistent interface for quantum-safe cryptography, allowing applications to use post-quantum algorithms without needing to understand their specific implementations.

```mermaid
graph TD
    subgraph "Core API Structure"
        A["liboqs Core API"] --> B["Algorithm Registry"]
        A --> C["Algorithm Objects"]
        A --> D["Common Utilities"]
        
        B --> B1["Algorithm Identification"]
        B --> B2["Availability Checking"]
        B --> B3["Algorithm Enumeration"]
        
        C --> C1["OQS_KEM Object"]
        C --> C2["OQS_SIG Object"]
        C --> C3["OQS_SIG_STFL Object"]
        
        D --> D1["Memory Management<br/>OQS_MEM_*"]
        D --> D2["CPU Feature Detection<br/>OQS_CPU_has_extension()"]
        D --> D3["Random Number Generation<br/>OQS_randombytes()"]
        
        C1 --> E1["KEM Operations<br/>keypair/encaps/decaps"]
        C2 --> E2["Signature Operations<br/>keypair/sign/verify"]
        C3 --> E3["Stateful Signature Operations<br/>keypair/sign/verify"]
    end
```

Sources: [src/oqs.h](), [src/kem/kem.h](), [src/sig/sig.h](), [src/sig_stfl/sig_stfl.h](), [src/common/common.h]()

## Algorithm Registry

The Algorithm Registry provides functions to discover and check the availability of post-quantum cryptographic algorithms in the library. Each algorithm type (KEM, SIG, SIG_STFL) has its own set of registry functions.

### Algorithm Identification

Algorithms are identified by string names defined as macros in the respective header files. For example:

- KEM algorithms: `OQS_KEM_alg_ml_kem_512`, `OQS_KEM_alg_ml_kem_768`
- SIG algorithms: `OQS_SIG_alg_ml_dsa_44`, `OQS_SIG_alg_falcon_512`
- SIG_STFL algorithms: `OQS_SIG_STFL_alg_xmss_SHA2_10_256`, `OQS_SIG_STFL_alg_lms_sha256_n32_h10`

```mermaid
graph LR
    subgraph "Algorithm Registry Structure"
        A1["Algorithm Macros"] --> B1["KEM Algorithm Names<br/>OQS_KEM_alg_*"]
        A1 --> B2["SIG Algorithm Names<br/>OQS_SIG_alg_*"]
        A1 --> B3["SIG_STFL Algorithm Names<br/>OQS_SIG_STFL_alg_*"]
        
        A2["Registry Functions"] --> C1["KEM Registry<br/>OQS_KEM_alg_count()<br/>OQS_KEM_alg_identifier()<br/>OQS_KEM_alg_is_enabled()"]
        A2 --> C2["SIG Registry<br/>OQS_SIG_alg_count()<br/>OQS_SIG_alg_identifier()<br/>OQS_SIG_alg_is_enabled()"]
        A2 --> C3["SIG_STFL Registry<br/>OQS_SIG_STFL_alg_count()<br/>OQS_SIG_STFL_alg_identifier()<br/>OQS_SIG_STFL_alg_is_enabled()"]
    end
```

### Registry Functions

Each algorithm category has three main registry functions:

```c
// For KEM algorithms
OQS_API const char *OQS_KEM_alg_identifier(size_t i);
OQS_API int OQS_KEM_alg_count(void);
OQS_API int OQS_KEM_alg_is_enabled(const char *method_name);

// For SIG algorithms
OQS_API const char *OQS_SIG_alg_identifier(size_t i);
OQS_API int OQS_SIG_alg_count(void);
OQS_API int OQS_SIG_alg_is_enabled(const char *method_name);

// For SIG_STFL algorithms
OQS_API const char *OQS_SIG_STFL_alg_identifier(size_t i);
OQS_API int OQS_SIG_STFL_alg_count(void);
OQS_API int OQS_SIG_STFL_alg_is_enabled(const char *method_name);
```

These functions allow applications to:
1. Count available algorithms using `*_alg_count()`
2. Get algorithm names using `*_alg_identifier(i)`
3. Check if a specific algorithm is enabled using `*_alg_is_enabled(name)`

The registry system enables runtime algorithm selection, allowing applications to adapt to available algorithms while maintaining compatibility across different builds of liboqs.

Sources: [src/kem/kem.h:101-128](), [src/sig/sig.h:155-182](), [src/sig_stfl/sig_stfl.h]()

## Algorithm Objects

Algorithm objects are C structures that contain all necessary information about a specific quantum-safe algorithm, including metadata and function pointers for cryptographic operations.

### Object Structure

All algorithm objects follow a similar structure, with the `OQS_KEM`, `OQS_SIG`, and `OQS_SIG_STFL` objects being the primary interfaces:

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
    
    class OQS_SIG {
        +const char* method_name
        +const char* alg_version
        +uint8_t claimed_nist_level
        +bool euf_cma
        +bool suf_cma
        +bool sig_with_ctx_support
        +size_t length_public_key
        +size_t length_secret_key
        +size_t length_signature
        +OQS_STATUS (*keypair)(uint8_t*, uint8_t*)
        +OQS_STATUS (*sign)(uint8_t*, size_t*, const uint8_t*, size_t, const uint8_t*)
        +OQS_STATUS (*sign_with_ctx_str)(uint8_t*, size_t*, const uint8_t*, size_t, const uint8_t*, size_t, const uint8_t*)
        +OQS_STATUS (*verify)(const uint8_t*, size_t, const uint8_t*, size_t, const uint8_t*)
        +OQS_STATUS (*verify_with_ctx_str)(const uint8_t*, size_t, const uint8_t*, size_t, const uint8_t*, size_t, const uint8_t*)
    }
    
    class OQS_SIG_STFL_SECRET_KEY {
        +uint8_t* secret_key_data
        +size_t secret_key_len
        +void* state
    }
    
    class OQS_SIG_STFL {
        +const char* method_name
        +const char* alg_version
        +uint8_t claimed_nist_level
        +bool euf_cma
        +bool suf_cma
        +size_t length_public_key
        +size_t length_secret_key
        +size_t length_signature
        +OQS_STATUS (*keypair)(uint8_t*, OQS_SIG_STFL_SECRET_KEY*)
        +OQS_STATUS (*sign)(uint8_t*, size_t*, const uint8_t*, size_t, OQS_SIG_STFL_SECRET_KEY*)
        +OQS_STATUS (*verify)(const uint8_t*, size_t, const uint8_t*, size_t, const uint8_t*)
    }
```

These structures include:
- Algorithm metadata (name, version, security level)
- Key and output length information
- Function pointers for cryptographic operations

### Working with Algorithm Objects

For each algorithm type, liboqs provides functions to create, use, and free algorithm objects:

```c
// For KEM
OQS_API OQS_KEM *OQS_KEM_new(const char *method_name);
OQS_API OQS_STATUS OQS_KEM_keypair(const OQS_KEM *kem, uint8_t *public_key, uint8_t *secret_key);
OQS_API OQS_STATUS OQS_KEM_encaps(const OQS_KEM *kem, uint8_t *ciphertext, uint8_t *shared_secret, const uint8_t *public_key);
OQS_API OQS_STATUS OQS_KEM_decaps(const OQS_KEM *kem, uint8_t *shared_secret, const uint8_t *ciphertext, const uint8_t *secret_key);
OQS_API void OQS_KEM_free(OQS_KEM *kem);

// For SIG
OQS_API OQS_SIG *OQS_SIG_new(const char *method_name);
OQS_API OQS_STATUS OQS_SIG_keypair(const OQS_SIG *sig, uint8_t *public_key, uint8_t *secret_key);
OQS_API OQS_STATUS OQS_SIG_sign(const OQS_SIG *sig, uint8_t *signature, size_t *signature_len, const uint8_t *message, size_t message_len, const uint8_t *secret_key);
OQS_API OQS_STATUS OQS_SIG_verify(const OQS_SIG *sig, const uint8_t *message, size_t message_len, const uint8_t *signature, size_t signature_len, const uint8_t *public_key);
OQS_API void OQS_SIG_free(OQS_SIG *sig);

// For SIG_STFL
OQS_API OQS_SIG_STFL *OQS_SIG_STFL_new(const char *method_name);
OQS_API OQS_STATUS OQS_SIG_STFL_keypair(const OQS_SIG_STFL *sig, uint8_t *public_key, OQS_SIG_STFL_SECRET_KEY *secret_key);
OQS_API OQS_STATUS OQS_SIG_STFL_sign(const OQS_SIG_STFL *sig, uint8_t *signature, size_t *signature_len, const uint8_t *message, size_t message_len, OQS_SIG_STFL_SECRET_KEY *secret_key);
OQS_API OQS_STATUS OQS_SIG_STFL_verify(const OQS_SIG_STFL *sig, const uint8_t *message, size_t message_len, const uint8_t *signature, size_t signature_len, const uint8_t *public_key);
OQS_API void OQS_SIG_STFL_free(OQS_SIG_STFL *sig);
OQS_API void OQS_SIG_STFL_SECRET_KEY_free(OQS_SIG_STFL_SECRET_KEY *secret_key);
```

The usage pattern is consistent across all algorithm types:
1. Create an algorithm object with `OQS_*_new()`
2. Perform cryptographic operations using the object's functions
3. Free the object with `OQS_*_free()` when done

Sources: [src/kem/kem.h:133-295](), [src/sig/sig.h:187-389](), [src/sig_stfl/sig_stfl.h]()

## KEM API

The KEM (Key Encapsulation Mechanism) API provides functions to perform key encapsulation operations, which are used to establish shared secrets between parties.

### KEM Operations

```mermaid
sequenceDiagram
    participant Alice
    participant Bob
    
    Note over Alice,Bob: Key Generation Phase
    Alice->>Alice: OQS_KEM_keypair(kem, pk, sk)
    Alice->>Bob: Send public key (pk)
    
    Note over Alice,Bob: Encapsulation Phase
    Bob->>Bob: OQS_KEM_encaps(kem, ct, ss, pk)
    Bob->>Alice: Send ciphertext (ct)
    
    Note over Alice,Bob: Decapsulation Phase
    Alice->>Alice: OQS_KEM_decaps(kem, ss, ct, sk)
    
    Note over Alice,Bob: Both Alice and Bob now have the same shared secret (ss)
```

The KEM API consists of the following primary functions:

1. `OQS_KEM_keypair(kem, public_key, secret_key)` - Generates a keypair for the specified KEM algorithm
2. `OQS_KEM_encaps(kem, ciphertext, shared_secret, public_key)` - Encapsulates a shared secret using a public key
3. `OQS_KEM_decaps(kem, shared_secret, ciphertext, secret_key)` - Decapsulates a shared secret using a ciphertext and secret key

### Deterministic Key Generation API

As of version 0.13.0, liboqs added a new API for deterministic key generation:

```c
OQS_API OQS_STATUS OQS_KEM_keypair_derand(const OQS_KEM *kem, uint8_t *public_key, uint8_t *secret_key, const uint8_t *seed);
```

This function allows for generating keypairs deterministically from a seed, which is useful for testing and in certain protocols where reproducible keys are needed. Currently, this functionality is only supported by ML-KEM algorithms.

The seed must be of length `kem->length_keypair_seed` bytes. If the algorithm doesn't support deterministic key generation, the function returns `OQS_ERROR`.

Sources: [src/kem/kem.h:133-218](), [src/kem/kem.h:232-244](), [RELEASE.md:43-44]()

## SIG API

The SIG (Signature) API provides functions for digital signatures, allowing a signer to authenticate messages and verifiers to validate signatures.

### Signature Operations

```mermaid
sequenceDiagram
    participant Signer
    participant Verifier
    
    Note over Signer,Verifier: Key Generation Phase
    Signer->>Signer: OQS_SIG_keypair(sig, pk, sk)
    Signer->>Verifier: Send public key (pk)
    
    Note over Signer,Verifier: Signing Phase
    Signer->>Signer: OQS_SIG_sign(sig, signature, &sig_len, message, msg_len, sk)
    Signer->>Verifier: Send message and signature
    
    Note over Signer,Verifier: Verification Phase
    Verifier->>Verifier: OQS_SIG_verify(sig, message, msg_len, signature, sig_len, pk)
    Note over Verifier: Verification result: success or failure
```

The SIG API consists of the following primary functions:

1. `OQS_SIG_keypair(sig, public_key, secret_key)` - Generates a keypair for the specified signature algorithm
2. `OQS_SIG_sign(sig, signature, signature_len, message, message_len, secret_key)` - Signs a message using a secret key
3. `OQS_SIG_verify(sig, message, message_len, signature, signature_len, public_key)` - Verifies a signature using a public key

### Context String Support

Some signature algorithms support the use of context strings during signing and verification:

```c
OQS_API OQS_STATUS OQS_SIG_sign_with_ctx_str(const OQS_SIG *sig, uint8_t *signature, size_t *signature_len, const uint8_t *message, size_t message_len, const uint8_t *ctx_str, size_t ctx_str_len, const uint8_t *secret_key);

OQS_API OQS_STATUS OQS_SIG_verify_with_ctx_str(const OQS_SIG *sig, const uint8_t *message, size_t message_len, const uint8_t *signature, size_t signature_len, const uint8_t *ctx_str, size_t ctx_str_len, const uint8_t *public_key);

OQS_API int OQS_SIG_ctx_str_is_supported(const OQS_SIG *sig);
```

Context strings can be used to bind additional information to a signature, such as a domain separator or application-specific data. The `sig_with_ctx_support` field in the `OQS_SIG` structure indicates whether an algorithm supports context strings. The `OQS_SIG_ctx_str_is_supported` function provides a programmatic way to check for this support.

Sources: [src/sig/sig.h:187-293](), [src/sig/sig.h:336-382](), [RELEASE.md:58-59]()

## Usage Patterns

There are two main patterns for using the liboqs Core API:

### Direct Algorithm Usage

When the desired algorithm is known at compile time:

```c
#include <oqs/oqs.h>

// Buffer sizes known at compile time
uint8_t public_key[OQS_KEM_ml_kem_768_length_public_key];
uint8_t secret_key[OQS_KEM_ml_kem_768_length_secret_key];
uint8_t ciphertext[OQS_KEM_ml_kem_768_length_ciphertext];
uint8_t shared_secret[OQS_KEM_ml_kem_768_length_shared_secret];

// Key generation
OQS_STATUS result = OQS_KEM_ml_kem_768_keypair(public_key, secret_key);
if (result != OQS_SUCCESS) {
    // Handle error
}

// Encapsulation
result = OQS_KEM_ml_kem_768_encaps(ciphertext, shared_secret, public_key);
if (result != OQS_SUCCESS) {
    // Handle error
}

// Decapsulation
result = OQS_KEM_ml_kem_768_decaps(shared_secret, ciphertext, secret_key);
if (result != OQS_SUCCESS) {
    // Handle error
}
```

### Runtime Algorithm Selection

When the algorithm is selected at runtime:

```c
#include <oqs/oqs.h>

// Get an OQS_KEM object for the desired algorithm
OQS_KEM *kem = OQS_KEM_new(OQS_KEM_alg_ml_kem_768);
if (kem == NULL) {
    // Algorithm not enabled or not found
    return;
}

// Allocate memory dynamically based on algorithm requirements
uint8_t *public_key = OQS_MEM_malloc(kem->length_public_key);
uint8_t *secret_key = OQS_MEM_malloc(kem->length_secret_key);
uint8_t *ciphertext = OQS_MEM_malloc(kem->length_ciphertext);
uint8_t *shared_secret = OQS_MEM_malloc(kem->length_shared_secret);

if (!public_key || !secret_key || !ciphertext || !shared_secret) {
    // Handle memory allocation failure
    // ...
    return;
}

// Key generation
OQS_STATUS result = OQS_KEM_keypair(kem, public_key, secret_key);
if (result != OQS_SUCCESS) {
    // Handle error
}

// Encapsulation
result = OQS_KEM_encaps(kem, ciphertext, shared_secret, public_key);
if (result != OQS_SUCCESS) {
    // Handle error
}

// Decapsulation
result = OQS_KEM_decaps(kem, shared_secret, ciphertext, secret_key);
if (result != OQS_SUCCESS) {
    // Handle error
}

// Clean up
OQS_KEM_free(kem);
OQS_MEM_insecure_free(public_key);
OQS_MEM_secure_free(secret_key, kem->length_secret_key);
OQS_MEM_insecure_free(ciphertext);
OQS_MEM_secure_free(shared_secret, kem->length_shared_secret);
```

These patterns can be applied similarly for signature operations using the SIG API and stateful signature operations using the SIG_STFL API.

Sources: [README.md:27-36](), [src/common/common.h:183-280]()

## Common Utilities

The liboqs library provides several common utilities that support the cryptographic operations:

### Memory Management

The API includes secure memory management functions:

```c
// Memory allocation
OQS_API void *OQS_MEM_malloc(size_t size);
OQS_API void *OQS_MEM_calloc(size_t num_elements, size_t element_size);
OQS_API char *OQS_MEM_strdup(const char *str);

// Secure memory operations
OQS_API int OQS_MEM_secure_bcmp(const void *a, const void *b, size_t len);
OQS_API void OQS_MEM_cleanse(void *ptr, size_t len);
OQS_API void OQS_MEM_secure_free(void *ptr, size_t len);
OQS_API void OQS_MEM_insecure_free(void *ptr);

// Aligned memory operations
void *OQS_MEM_aligned_alloc(size_t alignment, size_t size);
void OQS_MEM_aligned_free(void *ptr);
void OQS_MEM_aligned_secure_free(void *ptr, size_t len);
```

These functions help ensure that sensitive cryptographic material is properly handled, including zeroing memory before freeing it. The secure memory functions should be used for any data that contains secret information, while the insecure functions can be used for public data.

```mermaid
graph TD
    subgraph "Memory Management Hierarchy"
        A["Memory Allocation"] --> B["OQS_MEM_malloc()"]
        A --> C["OQS_MEM_calloc()"]
        A --> D["OQS_MEM_strdup()"]
        
        E["Memory Deallocation"] --> F["OQS_MEM_secure_free()"]
        E --> G["OQS_MEM_insecure_free()"]
        
        H["Memory Operations"] --> I["OQS_MEM_cleanse()"]
        H --> J["OQS_MEM_secure_bcmp()"]
        
        K["Aligned Memory"] --> L["OQS_MEM_aligned_alloc()"]
        K --> M["OQS_MEM_aligned_free()"]
        K --> N["OQS_MEM_aligned_secure_free()"]
    end
```

### Random Number Generation

Cryptographic operations require strong randomness. The API provides functions to access a cryptographically secure random number generator:

```c
OQS_API void OQS_randombytes(uint8_t *random_array, size_t bytes_requested);
OQS_API OQS_STATUS OQS_randombytes_switch_algorithm(const char *algorithm);
OQS_API void OQS_randombytes_custom_algorithm(void (*algorithm)(uint8_t *, size_t));
```

The library supports multiple randomness sources:
- `OQS_RAND_alg_system`: Uses the operating system's random number generator
- `OQS_RAND_alg_openssl`: Uses OpenSSL's random number generator (if available)

Applications can also provide their own randomness source using `OQS_randombytes_custom_algorithm()`.

### CPU Feature Detection

The library includes functions to detect CPU features, enabling optimized algorithm implementations:

```c
OQS_API int OQS_CPU_has_extension(OQS_CPU_EXT ext);
OQS_API void OQS_init(void);
```

The `OQS_CPU_has_extension()` function checks if a specific CPU extension is available, allowing the library to select the most efficient implementation. The `OQS_init()` function initializes the CPU feature detection system and should be called before using any other liboqs functions.

The library supports detection of various CPU extensions, including:
- x86_64: AES, AVX, AVX2, AVX512, PCLMULQDQ, POPCNT, BMI1, BMI2, ADX
- ARM: AES, SHA2, SHA3, NEON

Sources: [src/common/common.h:183-280](), [src/common/common.c:219-442](), [src/common/rand/rand.c:32-54](), [src/common/common.h:116-158]()

## Error Handling

The Core API uses the `OQS_STATUS` type to indicate the success or failure of operations. Functions return either `OQS_SUCCESS` or `OQS_ERROR`, and applications should always check these return values.

For algorithm creation functions (`OQS_KEM_new`, `OQS_SIG_new`), a `NULL` return value indicates that the requested algorithm was not found or not enabled at compile time.

Proper error handling is essential for security and reliability when using the liboqs API.

Sources: [src/oqs.h]()