# Using the API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.CMake/toolchain_armel.cmake](.CMake/toolchain_armel.cmake)
- [.CMake/toolchain_armhf.cmake](.CMake/toolchain_armhf.cmake)
- [.CMake/toolchain_x86.cmake](.CMake/toolchain_x86.cmake)
- [src/kem/kem.c](src/kem/kem.c)
- [src/kem/kem.h](src/kem/kem.h)
- [src/sig/sig.c](src/sig/sig.c)
- [src/sig/sig.h](src/sig/sig.h)
- [tests/example_kem.c](tests/example_kem.c)
- [tests/example_sig.c](tests/example_sig.c)
- [tests/helpers.py](tests/helpers.py)
- [tests/test_cmdline.py](tests/test_cmdline.py)
- [tests/test_code_conventions.py](tests/test_code_conventions.py)
- [tests/test_hash.py](tests/test_hash.py)
- [tests/test_kat.py](tests/test_kat.py)
- [tests/test_mem.py](tests/test_mem.py)

</details>



This document provides practical guidance on how to use the liboqs API in your applications. It covers both Key Encapsulation Mechanisms (KEM), Digital Signature (SIG), and Stateful Signature (SIG_STFL) APIs, with examples of the two supported programming styles. For information about the specific algorithms, see [Supported Algorithms](#1.2). For integration with other cryptographic libraries, see [External Library Integration](#3.4).

## API Overview

The liboqs library provides a C API for post-quantum cryptographic operations through three main components:

1. **Key Encapsulation Mechanisms (KEMs)** - Used for key exchange/encryption
2. **Digital Signatures (SIGs)** - Used for message signing and verification
3. **Stateful Signatures (SIG_STFLs)** - Used for stateful signature schemes like XMSS and LMS

```mermaid
flowchart TD
    subgraph "API Entry Points"
        A["OQS_init()"] --> B["Algorithm Selection"]
        B --> C1["OQS_KEM_new()"]
        B --> C2["OQS_SIG_new()"]
        B --> C3["OQS_SIG_STFL_new()"]
        
        C1 --> D1["OQS_KEM Object"]
        C2 --> D2["OQS_SIG Object"]
        C3 --> D3["OQS_SIG_STFL Object"]
        
        D1 --> E1["KEM Operations"]
        D2 --> E2["SIG Operations"]
        D3 --> E3["SIG_STFL Operations"]
        
        E1 --> F1["OQS_KEM_free()"]
        E2 --> F2["OQS_SIG_free()"]
        E3 --> F3["OQS_SIG_STFL_free()"]
        
        F1 --> G["OQS_destroy()"]
        F2 --> G
        F3 --> G
    end
```

Sources: [src/kem/kem.h:133-218](), [src/sig/sig.h:211-317]()

## Two Ways to Use the API

There are two approaches to using the liboqs API:

1. **Direct algorithm approach** - Uses compile-time macros for specific algorithms
2. **Generic object approach** - Uses runtime algorithm selection and heap allocation

### Direct Algorithm Approach

This approach:
- Uses algorithm-specific functions directly
- Allocates buffers on the stack using predefined size macros
- Requires compile-time checks using `#ifdef` statements
- Avoids dynamic memory allocation

### Generic Object Approach

This approach:
- Uses a generic algorithm object (OQS_KEM, OQS_SIG, or OQS_SIG_STFL)
- Requires dynamic memory allocation
- Allows runtime algorithm selection
- Needs NULL checks on returned objects

```mermaid
flowchart LR
    subgraph "Programming Approaches"
        direction TB
        
        subgraph "Direct Algorithm"
            A1["#ifdef OQS_ENABLE_*"] --> B1["Use predefined macros\nfor buffer sizes"]
            B1 --> C1["Call algorithm-specific\nfunctions directly"]
            C1 --> D1["Static memory allocation"]
        end
        
        subgraph "Generic Object"
            A2["OQS_*_new(algorithm_name)"] --> B2["Check for NULL return"]
            B2 --> C2["Use object's length\nfields for buffer sizes"]
            C2 --> D2["Dynamic memory allocation"]
        end
    end
```

Sources: [tests/example_kem.c:41-84](), [tests/example_sig.c:38-82](), [tests/example_kem.c:95-154](), [tests/example_sig.c:93-152]()

## Library Lifecycle

All applications using liboqs must initialize the library before use and clean up afterward:

```mermaid
flowchart LR
    A["OQS_init()"] --> B["Use liboqs APIs"]
    B --> C["OQS_destroy()"]
```

Sources: [tests/example_kem.c:156-164](), [tests/example_sig.c:155-163]()

## Using the KEM API

Key Encapsulation Mechanisms (KEMs) allow two parties to establish a shared secret. The typical workflow involves three operations:

1. **Key Generation** - One party generates a public/private key pair
2. **Encapsulation** - The other party encapsulates a shared secret using the public key
3. **Decapsulation** - The first party recovers the shared secret using their private key

```mermaid
sequenceDiagram
    participant A as "Party A"
    participant B as "Party B"
    
    A->>A: keypair()
    A->>B: Send public key
    B->>B: encaps()
    B->>A: Send ciphertext
    A->>A: decaps()
    
    Note over A,B: Both parties now have the same shared secret
```

### Example Using Direct Algorithm Approach

This example uses algorithm-specific functions and macros for ML-KEM-768:

```c
// Check if the algorithm is enabled
#ifdef OQS_ENABLE_KEM_ml_kem_768
    // Allocate buffers on the stack
    uint8_t public_key[OQS_KEM_ml_kem_768_length_public_key];
    uint8_t secret_key[OQS_KEM_ml_kem_768_length_secret_key];
    uint8_t ciphertext[OQS_KEM_ml_kem_768_length_ciphertext];
    uint8_t shared_secret_e[OQS_KEM_ml_kem_768_length_shared_secret];
    uint8_t shared_secret_d[OQS_KEM_ml_kem_768_length_shared_secret];

    // Generate key pair
    OQS_STATUS rc = OQS_KEM_ml_kem_768_keypair(public_key, secret_key);

    // Encapsulate shared secret
    rc = OQS_KEM_ml_kem_768_encaps(ciphertext, shared_secret_e, public_key);

    // Decapsulate shared secret
    rc = OQS_KEM_ml_kem_768_decaps(shared_secret_d, ciphertext, secret_key);
#endif
```

Sources: [tests/example_kem.c:41-84]()

### Example Using Generic Object Approach

This example uses the generic OQS_KEM object:

```c
// Create KEM object for ML-KEM-768
OQS_KEM *kem = OQS_KEM_new(OQS_KEM_alg_ml_kem_768);
if (kem == NULL) {
    // Algorithm not enabled at compile-time
    return;
}

// Allocate memory using length fields from kem object
uint8_t *public_key = OQS_MEM_malloc(kem->length_public_key);
uint8_t *secret_key = OQS_MEM_malloc(kem->length_secret_key);
uint8_t *ciphertext = OQS_MEM_malloc(kem->length_ciphertext);
uint8_t *shared_secret_e = OQS_MEM_malloc(kem->length_shared_secret);
uint8_t *shared_secret_d = OQS_MEM_malloc(kem->length_shared_secret);

// Generate key pair
OQS_STATUS rc = OQS_KEM_keypair(kem, public_key, secret_key);

// Encapsulate shared secret
rc = OQS_KEM_encaps(kem, ciphertext, shared_secret_e, public_key);

// Decapsulate shared secret
rc = OQS_KEM_decaps(kem, shared_secret_d, ciphertext, secret_key);

// Free resources
OQS_MEM_secure_free(secret_key, kem->length_secret_key);
OQS_MEM_secure_free(shared_secret_e, kem->length_shared_secret);
OQS_MEM_secure_free(shared_secret_d, kem->length_shared_secret);
OQS_MEM_insecure_free(public_key);
OQS_MEM_insecure_free(ciphertext);
OQS_KEM_free(kem);
```

Sources: [tests/example_kem.c:95-154]()

### KEM API Reference

The KEM API provides these main functions:

| Function | Description |
|----------|-------------|
| `OQS_KEM_new(const char *method_name)` | Creates a new KEM object for the specified algorithm |
| `OQS_KEM_keypair(const OQS_KEM *kem, uint8_t *public_key, uint8_t *secret_key)` | Generates a key pair |
| `OQS_KEM_keypair_derand(const OQS_KEM *kem, uint8_t *public_key, uint8_t *secret_key, const uint8_t *seed)` | Generates a deterministic key pair using the provided seed |
| `OQS_KEM_encaps(const OQS_KEM *kem, uint8_t *ciphertext, uint8_t *shared_secret, const uint8_t *public_key)` | Encapsulates a shared secret |
| `OQS_KEM_decaps(const OQS_KEM *kem, uint8_t *shared_secret, const uint8_t *ciphertext, const uint8_t *secret_key)` | Decapsulates a shared secret |
| `OQS_KEM_free(OQS_KEM *kem)` | Frees a KEM object |

Sources: [src/kem/kem.h:229-295]()

## Using the SIG API

Digital Signature Algorithms (SIGs) allow one party to sign a message and others to verify the signature. The typical workflow involves:

1. **Key Generation** - Generate a public/private key pair
2. **Signing** - Sign a message using the private key
3. **Verification** - Verify a signature using the public key

```mermaid
sequenceDiagram
    participant A as "Signer"
    participant B as "Verifier"
    
    A->>A: keypair()
    A->>B: Send public key
    A->>A: sign()
    A->>B: Send message and signature
    B->>B: verify()
    
    Note over B: Verification success/failure
```

### Example Using Direct Algorithm Approach

This example uses algorithm-specific functions and macros for ML-DSA-65:

```c
// Check if the algorithm is enabled
#ifdef OQS_ENABLE_SIG_ml_dsa_65
    // Allocate buffers on the stack
    uint8_t public_key[OQS_SIG_ml_dsa_65_length_public_key];
    uint8_t secret_key[OQS_SIG_ml_dsa_65_length_secret_key];
    uint8_t message[MESSAGE_LEN];
    uint8_t signature[OQS_SIG_ml_dsa_65_length_signature];
    size_t signature_len;

    // Generate random message
    OQS_randombytes(message, MESSAGE_LEN);

    // Generate key pair
    OQS_STATUS rc = OQS_SIG_ml_dsa_65_keypair(public_key, secret_key);

    // Sign message
    rc = OQS_SIG_ml_dsa_65_sign(signature, &signature_len, message, MESSAGE_LEN, secret_key);

    // Verify signature
    rc = OQS_SIG_ml_dsa_65_verify(message, MESSAGE_LEN, signature, signature_len, public_key);
#endif
```

Sources: [tests/example_sig.c:38-82]()

### Example Using Generic Object Approach

This example uses the generic OQS_SIG object:

```c
// Create SIG object for ML-DSA-65
OQS_SIG *sig = OQS_SIG_new(OQS_SIG_alg_ml_dsa_65);
if (sig == NULL) {
    // Algorithm not enabled at compile-time
    return;
}

// Allocate memory using length fields from sig object
uint8_t *public_key = OQS_MEM_malloc(sig->length_public_key);
uint8_t *secret_key = OQS_MEM_malloc(sig->length_secret_key);
uint8_t *message = OQS_MEM_malloc(message_len);
uint8_t *signature = OQS_MEM_malloc(sig->length_signature);
size_t signature_len;

// Generate random message
OQS_randombytes(message, message_len);

// Generate key pair
OQS_STATUS rc = OQS_SIG_keypair(sig, public_key, secret_key);

// Sign message
rc = OQS_SIG_sign(sig, signature, &signature_len, message, message_len, secret_key);

// Verify signature
rc = OQS_SIG_verify(sig, message, message_len, signature, signature_len, public_key);

// Free resources
OQS_MEM_secure_free(secret_key, sig->length_secret_key);
OQS_MEM_insecure_free(public_key);
OQS_MEM_insecure_free(message);
OQS_MEM_insecure_free(signature);
OQS_SIG_free(sig);
```

Sources: [tests/example_sig.c:93-152]()

### SIG API with Context Strings

Some signature algorithms support context strings, which can be used to bind signatures to a specific context. This is supported via additional API functions:

```c
// Sign with context string
OQS_SIG_sign_with_ctx_str(sig, signature, &signature_len, message, message_len, 
                         ctx_str, ctx_str_len, secret_key);

// Verify with context string
OQS_SIG_verify_with_ctx_str(sig, message, message_len, signature, signature_len,
                           ctx_str, ctx_str_len, public_key);
```

Sources: [src/sig/sig.h:248-290]()

### SIG API Reference

The SIG API provides these main functions:

| Function | Description |
|----------|-------------|
| `OQS_SIG_new(const char *method_name)` | Creates a new SIG object for the specified algorithm |
| `OQS_SIG_keypair(const OQS_SIG *sig, uint8_t *public_key, uint8_t *secret_key)` | Generates a key pair |
| `OQS_SIG_sign(const OQS_SIG *sig, uint8_t *signature, size_t *signature_len, const uint8_t *message, size_t message_len, const uint8_t *secret_key)` | Signs a message |
| `OQS_SIG_sign_with_ctx_str(const OQS_SIG *sig, uint8_t *signature, size_t *signature_len, const uint8_t *message, size_t message_len, const uint8_t *ctx_str, size_t ctx_str_len, const uint8_t *secret_key)` | Signs a message with a context string |
| `OQS_SIG_verify(const OQS_SIG *sig, const uint8_t *message, size_t message_len, const uint8_t *signature, size_t signature_len, const uint8_t *public_key)` | Verifies a signature |
| `OQS_SIG_verify_with_ctx_str(const OQS_SIG *sig, const uint8_t *message, size_t message_len, const uint8_t *signature, size_t signature_len, const uint8_t *ctx_str, size_t ctx_str_len, const uint8_t *public_key)` | Verifies a signature with a context string |
| `OQS_SIG_free(OQS_SIG *sig)` | Frees a SIG object |
| `OQS_SIG_supports_ctx_str(const char *alg_name)` | Checks if an algorithm supports context strings |

Sources: [src/sig/sig.h:328-421]()

## Using the SIG_STFL API

Stateful Signature Algorithms (SIG_STFLs) like XMSS and LMS require maintaining state between signature operations. The typical workflow is similar to regular signatures but with special handling for the secret key state:

1. **Key Generation** - Generate a public key and a stateful secret key
2. **Signing** - Sign a message using the stateful secret key, which updates the state
3. **Verification** - Verify a signature using the public key (stateless operation)

```mermaid
sequenceDiagram
    participant A as "Signer"
    participant B as "Verifier"
    
    A->>A: keypair()
    A->>B: Send public key
    A->>A: sign() (updates state)
    A->>B: Send message and signature
    B->>B: verify()
    
    Note over A: Secret key state changes after each signature
```

### SIG_STFL API Reference

The SIG_STFL API provides these main functions:

| Function | Description |
|----------|-------------|
| `OQS_SIG_STFL_new(const char *method_name)` | Creates a new SIG_STFL object for the specified algorithm |
| `OQS_SIG_STFL_keypair(const OQS_SIG_STFL *sig, uint8_t *public_key, OQS_SIG_STFL_SECRET_KEY *secret_key)` | Generates a key pair with a stateful secret key |
| `OQS_SIG_STFL_sign(const OQS_SIG_STFL *sig, uint8_t *signature, size_t *signature_len, const uint8_t *message, size_t message_len, OQS_SIG_STFL_SECRET_KEY *secret_key)` | Signs a message and updates the secret key state |
| `OQS_SIG_STFL_verify(const OQS_SIG_STFL *sig, const uint8_t *message, size_t message_len, const uint8_t *signature, size_t signature_len, const uint8_t *public_key)` | Verifies a signature |
| `OQS_SIG_STFL_free(OQS_SIG_STFL *sig)` | Frees a SIG_STFL object |
| `OQS_SIG_STFL_SECRET_KEY_free(OQS_SIG_STFL_SECRET_KEY *secret_key)` | Frees a stateful secret key |

## Algorithm Selection

To select a specific algorithm, you can use the predefined algorithm identifiers:

### KEM Algorithm Identifiers

```c
// ML-KEM (formerly Kyber)
OQS_KEM_alg_ml_kem_512
OQS_KEM_alg_ml_kem_768
OQS_KEM_alg_ml_kem_1024

// BIKE
OQS_KEM_alg_bike_l1
OQS_KEM_alg_bike_l3
OQS_KEM_alg_bike_l5

// Classic McEliece
OQS_KEM_alg_classic_mceliece_348864
OQS_KEM_alg_classic_mceliece_460896
// ...

// HQC
OQS_KEM_alg_hqc_128
OQS_KEM_alg_hqc_192
OQS_KEM_alg_hqc_256

// FrodoKEM
OQS_KEM_alg_frodokem_640_aes
OQS_KEM_alg_frodokem_976_aes
OQS_KEM_alg_frodokem_1344_aes
// ...

// Other KEM algorithms...
```

Sources: [src/kem/kem.h:34-93]()

### SIG Algorithm Identifiers

```c
// ML-DSA (formerly Dilithium)
OQS_SIG_alg_ml_dsa_44
OQS_SIG_alg_ml_dsa_65
OQS_SIG_alg_ml_dsa_87

// Dilithium (original)
OQS_SIG_alg_dilithium_2
OQS_SIG_alg_dilithium_3
OQS_SIG_alg_dilithium_5

// Falcon
OQS_SIG_alg_falcon_512
OQS_SIG_alg_falcon_1024
OQS_SIG_alg_falcon_padded_512
OQS_SIG_alg_falcon_padded_1024

// SPHINCS+
OQS_SIG_alg_sphincs_sha2_128f_simple
OQS_SIG_alg_sphincs_sha2_128s_simple
// ...

// Other SIG algorithms...
```

Sources: [src/sig/sig.h:35-170]()

### SIG_STFL Algorithm Identifiers

```c
// XMSS
OQS_SIG_STFL_alg_xmss_SHA2_10_256
OQS_SIG_STFL_alg_xmss_SHA2_16_256
OQS_SIG_STFL_alg_xmss_SHA2_20_256
// ...

// LMS
OQS_SIG_STFL_alg_lms_sha256_m32_h5
OQS_SIG_STFL_alg_lms_sha256_m32_h10
OQS_SIG_STFL_alg_lms_sha256_m32_h15
// ...
```

## Algorithm Availability Checking

You can check if an algorithm is enabled at runtime:

```c
// Check if a KEM algorithm is enabled
if (OQS_KEM_alg_is_enabled(OQS_KEM_alg_ml_kem_768)) {
    // Use the algorithm
}

// Check if a SIG algorithm is enabled  
if (OQS_SIG_alg_is_enabled(OQS_SIG_alg_ml_dsa_65)) {
    // Use the algorithm
}

// Check if a SIG_STFL algorithm is enabled
if (OQS_SIG_STFL_alg_is_enabled(OQS_SIG_STFL_alg_xmss_SHA2_10_256)) {
    // Use the algorithm
}
```

You can also enumerate all available algorithms:

```c
// Print all available KEM algorithms
for (size_t i = 0; i < OQS_KEM_alg_count(); i++) {
    const char *alg_name = OQS_KEM_alg_identifier(i);
    printf("KEM algorithm %zu: %s (%s)\n", i, alg_name,
           OQS_KEM_alg_is_enabled(alg_name) ? "enabled" : "disabled");
}

// Print all available SIG algorithms
for (size_t i = 0; i < OQS_SIG_alg_count(); i++) {
    const char *alg_name = OQS_SIG_alg_identifier(i);
    printf("SIG algorithm %zu: %s (%s)\n", i, alg_name,
           OQS_SIG_alg_is_enabled(alg_name) ? "enabled" : "disabled");
}

// Print all available SIG_STFL algorithms
for (size_t i = 0; i < OQS_SIG_STFL_alg_count(); i++) {
    const char *alg_name = OQS_SIG_STFL_alg_identifier(i);
    printf("SIG_STFL algorithm %zu: %s (%s)\n", i, alg_name,
           OQS_SIG_STFL_alg_is_enabled(alg_name) ? "enabled" : "disabled");
}
```

Sources: [src/kem/kem.h:100-128](), [src/sig/sig.h:179-206]()

## Memory Management

liboqs provides secure memory management functions that should be used to handle cryptographic data:

| Function | Description |
|----------|-------------|
| `OQS_MEM_malloc(size_t size)` | Allocates memory |
| `OQS_MEM_secure_free(void *ptr, size_t size)` | Securely frees memory (zeros memory before freeing) |
| `OQS_MEM_insecure_free(void *ptr)` | Frees memory without zeroing |
| `OQS_MEM_cleanse(void *ptr, size_t size)` | Securely zeroes memory |
| `OQS_MEM_secure_bcmp(const void *a, const void *b, size_t len)` | Constant-time memory comparison |

Notes on memory management:
- Secret keys and shared secrets should use `OQS_MEM_secure_free`
- Public keys and ciphertexts can use `OQS_MEM_insecure_free`
- Always zero out sensitive stack-allocated buffers with `OQS_MEM_cleanse`
- For stateful signatures, use `OQS_SIG_STFL_SECRET_KEY_free` to free secret keys

Sources: [tests/example_kem.c:167-186](), [tests/example_sig.c:166-180]()

## Error Handling

All the main API functions return an `OQS_STATUS` value, which can be either:
- `OQS_SUCCESS` - The operation completed successfully
- `OQS_ERROR` - An error occurred

```c
OQS_STATUS rc = OQS_KEM_keypair(kem, public_key, secret_key);
if (rc != OQS_SUCCESS) {
    // Handle error
    fprintf(stderr, "Error generating key pair\n");
    // Clean up resources
    return;
}
```

Sources: [tests/example_kem.c:124-131](), [tests/example_sig.c:126-130]()

## Algorithm Properties

The KEM, SIG, and SIG_STFL objects contain metadata about the algorithms:

### KEM Object Properties

```c
typedef struct OQS_KEM {
    const char *method_name;            // Algorithm name
    const char *alg_version;            // Algorithm version
    uint8_t claimed_nist_level;         // NIST security level (1-5)
    bool ind_cca;                       // IND-CCA security flag
    size_t length_public_key;           // Public key length in bytes
    size_t length_secret_key;           // Secret key length in bytes
    size_t length_ciphertext;           // Ciphertext length in bytes
    size_t length_shared_secret;        // Shared secret length in bytes
    size_t length_keypair_seed;         // Keypair seed length in bytes
    // Function pointers...
} OQS_KEM;
```

Sources: [src/kem/kem.h:133-218]()

### SIG Object Properties

```c
typedef struct OQS_SIG {
    const char *method_name;            // Algorithm name
    const char *alg_version;            // Algorithm version
    uint8_t claimed_nist_level;         // NIST security level (1-5)
    bool euf_cma;                       // EUF-CMA security flag
    bool suf_cma;                       // SUF-CMA security flag
    bool sig_with_ctx_support;          // Context string support flag
    size_t length_public_key;           // Public key length in bytes
    size_t length_secret_key;           // Secret key length in bytes
    size_t length_signature;            // Signature length in bytes
    // Function pointers...
} OQS_SIG;
```

Sources: [src/sig/sig.h:211-317]()

### SIG_STFL Object Properties

```c
typedef struct OQS_SIG_STFL {
    const char *method_name;            // Algorithm name
    const char *alg_version;            // Algorithm version
    uint8_t claimed_nist_level;         // NIST security level (1-5)
    bool euf_cma;                       // EUF-CMA security flag
    bool suf_cma;                       // SUF-CMA security flag
    size_t length_public_key;           // Public key length in bytes
    size_t length_secret_key;           // Secret key length in bytes
    size_t length_signature;            // Signature length in bytes
    // Function pointers...
} OQS_SIG_STFL;
```

## Complete Flow Diagram

This diagram illustrates the complete flow of using the liboqs API:

```mermaid
flowchart TD
    A["Start"] --> B["OQS_init()"]
    
    subgraph "Algorithm Selection"
        C1["OQS_KEM_new(alg_name)"] 
        C2["OQS_SIG_new(alg_name)"]
    end
    
    B --> C1
    B --> C2
    
    C1 --> D1{"NULL?"}
    C2 --> D2{"NULL?"}
    
    D1 -- "Yes" --> E1["Algorithm not enabled"]
    D2 -- "Yes" --> E2["Algorithm not enabled"]
    
    D1 -- "No" --> F1["Allocate buffers\nbased on kem->length_*"]
    D2 -- "No" --> F2["Allocate buffers\nbased on sig->length_*"]
    
    F1 --> G1["OQS_KEM_keypair()"]
    G1 --> H1["OQS_KEM_encaps()/OQS_KEM_decaps()"]
    H1 --> I1["Clean up memory"]
    I1 --> J1["OQS_KEM_free()"]
    
    F2 --> G2["OQS_SIG_keypair()"]
    G2 --> H2["OQS_SIG_sign()/OQS_SIG_verify()"]
    H2 --> I2["Clean up memory"]
    I2 --> J2["OQS_SIG_free()"]
    
    J1 --> K["OQS_destroy()"]
    J2 --> K
    
    E1 --> K
    E2 --> K
    
    K --> L["End"]
```

Sources: [tests/example_kem.c](), [tests/example_sig.c]()