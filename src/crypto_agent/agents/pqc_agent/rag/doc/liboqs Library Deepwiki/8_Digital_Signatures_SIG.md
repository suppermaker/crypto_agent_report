# Digital Signatures (SIG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/kem/kem.c](src/kem/kem.c)
- [src/kem/kem.h](src/kem/kem.h)
- [src/sig/sig.c](src/sig/sig.c)
- [src/sig/sig.h](src/sig/sig.h)
- [tests/ds_benchmark.h](tests/ds_benchmark.h)
- [tests/kat_kem.c](tests/kat_kem.c)
- [tests/kat_sig.c](tests/kat_sig.c)
- [tests/speed_kem.c](tests/speed_kem.c)
- [tests/speed_sig.c](tests/speed_sig.c)
- [tests/speed_sig_stfl.c](tests/speed_sig_stfl.c)
- [tests/test_aes.c](tests/test_aes.c)
- [tests/test_kem.c](tests/test_kem.c)
- [tests/test_kem_mem.c](tests/test_kem_mem.c)
- [tests/test_sig.c](tests/test_sig.c)
- [tests/test_sig_mem.c](tests/test_sig_mem.c)
- [tests/test_sig_stfl.c](tests/test_sig_stfl.c)
- [tests/test_spdx.sh](tests/test_spdx.sh)
- [tests/tmp_store.c](tests/tmp_store.c)

</details>



This document covers the Digital Signature (SIG) component of the liboqs library, which provides implementations of post-quantum digital signature algorithms. For information about stateful signature schemes, see [Stateful Signatures (SIG_STFL)](2.4). For key encapsulation mechanisms, see [Key Encapsulation Mechanisms (KEM)](2.2).

## Overview

Digital signatures in liboqs provide quantum-resistant alternatives to classical digital signature schemes like RSA and ECDSA. The SIG component implements various post-quantum signature algorithms with a consistent API, allowing applications to use these algorithms in a uniform way.

The library provides implementations of several signature algorithm families, including:

- ML-DSA (formerly Dilithium)
- Falcon
- SPHINCS+
- MAYO
- CROSS
- UOV

Sources: [src/sig/sig.h:34-146](), [.CMake/alg_support.cmake:135-203]()

## API Structure

### Core Components

The Digital Signature API is structured around the `OQS_SIG` object, which encapsulates all the information about a specific signature scheme along with function pointers to algorithm-specific implementations.

#### OQS_SIG Structure

```mermaid
classDiagram
    class "OQS_SIG" {
        +const char* method_name
        +const char* alg_version
        +uint8_t claimed_nist_level
        +bool euf_cma
        +bool suf_cma
        +bool sig_with_ctx_support
        +size_t length_public_key
        +size_t length_secret_key
        +size_t length_signature
        +OQS_STATUS(*keypair)(uint8_t*, uint8_t*)
        +OQS_STATUS(*sign)(uint8_t*, size_t*, const uint8_t*, size_t, const uint8_t*)
        +OQS_STATUS(*sign_with_ctx_str)(uint8_t*, size_t*, const uint8_t*, size_t, const uint8_t*, size_t, const uint8_t*)
        +OQS_STATUS(*verify)(const uint8_t*, size_t, const uint8_t*, size_t, const uint8_t*)
        +OQS_STATUS(*verify_with_ctx_str)(const uint8_t*, size_t, const uint8_t*, size_t, const uint8_t*, size_t, const uint8_t*)
    }
```

Sources: [src/sig/sig.h:211-317]()

### API Functions

The SIG API provides the following main functions:

1. **Algorithm Selection and Management**:
   - `OQS_SIG_alg_identifier(size_t i)`: Returns the identifier for algorithm `i`
   - `OQS_SIG_alg_count()`: Returns the number of available algorithms
   - `OQS_SIG_alg_is_enabled(const char *method_name)`: Checks if an algorithm is enabled
   - `OQS_SIG_new(const char *method_name)`: Creates a new SIG object for the specified algorithm

2. **Cryptographic Operations**:
   - `OQS_SIG_keypair(const OQS_SIG *sig, uint8_t *public_key, uint8_t *secret_key)`: Generates a keypair
   - `OQS_SIG_sign(const OQS_SIG *sig, uint8_t *signature, size_t *signature_len, const uint8_t *message, size_t message_len, const uint8_t *secret_key)`: Signs a message
   - `OQS_SIG_verify(const OQS_SIG *sig, const uint8_t *message, size_t message_len, const uint8_t *signature, size_t signature_len, const uint8_t *public_key)`: Verifies a signature

3. **Context-Based Signatures**:
   - `OQS_SIG_sign_with_ctx_str(const OQS_SIG *sig, uint8_t *signature, size_t *signature_len, const uint8_t *message, size_t message_len, const uint8_t *ctx_str, size_t ctx_str_len, const uint8_t *secret_key)`: Signs a message with context string
   - `OQS_SIG_verify_with_ctx_str(const OQS_SIG *sig, const uint8_t *message, size_t message_len, const uint8_t *signature, size_t signature_len, const uint8_t *ctx_str, size_t ctx_str_len, const uint8_t *public_key)`: Verifies a signature with context string
   - `OQS_SIG_supports_ctx_str(const char *alg_name)`: Checks if an algorithm supports context strings

4. **Memory Management**:
   - `OQS_SIG_free(OQS_SIG *sig)`: Frees an OQS_SIG object

Sources: [src/sig/sig.h:180-421](), [src/sig/sig.c:14-413]()

## Signature Algorithm Families

The liboqs library implements several post-quantum signature algorithm families:

### Algorithm Overview

```mermaid
graph TD
    subgraph "Digital Signature Algorithms (SIG)"
        DILITHIUM["Dilithium<br>Lattice-based"]
        MLDSA["ML-DSA<br>Lattice-based"]
        FALCON["Falcon<br>Lattice-based"]
        SPHINCS["SPHINCS+<br>Hash-based"]
        MAYO["MAYO<br>Oil-and-Vinegar"]
        CROSS["CROSS<br>Code-based"]
        UOV["UOV<br>Multivariate"]
        SNOVA["SNOVA<br>Multivariate"]
    end
    
    DILITHIUM --> DIL2["Dilithium2<br>(NIST Level 2)"]
    DILITHIUM --> DIL3["Dilithium3<br>(NIST Level 3)"]
    DILITHIUM --> DIL5["Dilithium5<br>(NIST Level 5)"]
    
    MLDSA --> MLDSA44["ML-DSA-44<br>(NIST Level 2)"]
    MLDSA --> MLDSA65["ML-DSA-65<br>(NIST Level 3)"]
    MLDSA --> MLDSA87["ML-DSA-87<br>(NIST Level 5)"]
    
    FALCON --> FALCON512["Falcon-512<br>(NIST Level 1)"]
    FALCON --> FALCON1024["Falcon-1024<br>(NIST Level 5)"]
    FALCON --> FALCONPadded["Falcon-padded<br>variants"]
    
    SPHINCS --> SPHINCSsha2["SPHINCS+-SHA2<br>variants"]
    SPHINCS --> SPHINCSshake["SPHINCS+-SHAKE<br>variants"]
    
    MAYO --> MAYO1["MAYO-1"]
    MAYO --> MAYO2["MAYO-2"]
    MAYO --> MAYO3["MAYO-3"]
    MAYO --> MAYO5["MAYO-5"]
    
    CROSS --> CROSSRSDP["CROSS-RSDP<br>variants"]
    CROSS --> CROSSRSDPG["CROSS-RSDPG<br>variants"]
    
    UOV --> UOVIS["OV-Is variants"]
    UOV --> UOVIP["OV-Ip variants"]
    UOV --> UOVIII["OV-III variants"]
    UOV --> UOVV["OV-V variants"]
    
    SNOVA --> SNOVA1["SNOVA_24_5_4<br>variants"]
    SNOVA --> SNOVA2["SNOVA_37_17_2"]
    SNOVA --> SNOVA3["Other SNOVA<br>parameter sets"]
```

Sources: [src/sig/sig.h:34-170](), [src/sig/sig.c:16-85]()

### Standardized Algorithms

The following signature algorithms have been selected for standardization by NIST:

1. **ML-DSA** (formerly Dilithium)
   - Lattice-based scheme
   - Parameters: ML-DSA-44, ML-DSA-65, ML-DSA-87
   - NIST security levels: 2, 3, 5 respectively
   - Standardized in FIPS 204

2. **Falcon**
   - Lattice-based scheme
   - Parameters: Falcon-512, Falcon-1024, plus padded variants
   - NIST security levels: 1, 5 respectively
   - Selected for standardization by NIST

3. **SPHINCS+**
   - Hash-based scheme
   - Multiple parameter sets with different trade-offs
   - Various security levels
   - Selected for standardization by NIST

### Additional Algorithm Families

The library also includes implementations of other post-quantum signature candidates:

1. **MAYO**
   - Oil-and-Vinegar-based scheme
   - Parameters: MAYO-1, MAYO-2, MAYO-3, MAYO-5

2. **CROSS**
   - Code-based signature scheme
   - Multiple variants (rsdp/rsdpg with balanced, fast, small configurations)
   - Different security levels (128, 192, 256)

3. **UOV** (Unbalanced Oil and Vinegar)
   - Multivariate-based scheme
   - Various parameter sets (Is, Ip, III, V) with different optimizations
   - Variants with public key compression (pkc) and secret key compression (skc)

4. **SNOVA**
   - Multivariate-based scheme
   - Multiple parameter sets with different security levels
   - Variants with enhanced secret key (esk) and different hash functions (SHAKE)

Sources: [src/sig/sig.h:34-170](), [src/sig/sig.c:16-85](), [src/sig/sig.c:103-578]()

## Implementation Details

### Security Properties

The `OQS_SIG` struct includes boolean flags to indicate security properties:

- `euf_cma`: Existential Unforgeability under Chosen Message Attack
- `suf_cma`: Strong Unforgeability under Chosen Message Attack
- `sig_with_ctx_support`: Support for signing with context strings

These properties are set by each algorithm implementation when creating the OQS_SIG object, allowing applications to check the security guarantees provided by each algorithm.

### Algorithm Selection and Enable/Disable System

The library allows selective enabling/disabling of algorithms through compile-time options:

```mermaid
flowchart TD
    A["Algorithm Selection"] --> B["CMake Configuration<br>OQS_ENABLE_SIG_*"]
    B --> C["Configure Enabled<br>Algorithm Families"]
    C --> D["Configure Enabled<br>Parameter Sets"]
    D --> E["Configure Platform-Specific<br>Optimizations"]
    
    B -.-> F["Configured via:<br>CMake options"]
    C -.-> G["e.g., OQS_ENABLE_SIG_DILITHIUM"]
    C -.-> G2["e.g., OQS_ENABLE_SIG_ML_DSA"]
    D -.-> H["e.g., OQS_ENABLE_SIG_dilithium_2"]
    D -.-> H2["e.g., OQS_ENABLE_SIG_ml_dsa_44"]
    E -.-> I["e.g., AVX2 optimizations"]
```

The `OQS_SIG_alg_is_enabled` function checks if a specific algorithm is enabled at runtime:

```c
int OQS_SIG_alg_is_enabled(const char *method_name) {
    if (method_name == NULL) {
        return 0;
    }
    if (0) {
    } else if (0 == strcasecmp(method_name, OQS_SIG_alg_dilithium_2)) {
#ifdef OQS_ENABLE_SIG_dilithium_2
        return 1;
#else
        return 0;
#endif
    }
    // ... checks for other algorithms
}
```

Sources: [src/sig/sig.c:98-583](), [src/sig/sig.h:211-235]()

### Optimized Implementations

Many signature algorithms in liboqs include optimized implementations for specific platforms:

- **AVX2**: x86_64 optimizations using AVX2 instructions
- **AARCH64**: ARM 64-bit optimizations using NEON instructions

These optimizations are automatically selected at runtime based on CPU capabilities. The library uses a system of preprocessor directives to conditionally compile optimized implementations:

```mermaid
flowchart TD
    A["CPU Feature Detection<br>at Runtime"] --> B{"AVX2 Available?"}
    B -->|Yes| C["Use AVX2 Implementation"]
    B -->|No| D{"NEON Available?"}
    D -->|Yes| E["Use NEON Implementation"]
    D -->|No| F["Use Reference Implementation"]
    
    G["Compile-time<br>Configuration"] --> H{"OQS_ENABLE_SIG_*_avx2?"}
    H -->|Yes| I["Include AVX2 Code"]
    H -->|No| J["Exclude AVX2 Code"]
```

The library's build system automatically detects available CPU features and enables the appropriate optimizations. Applications can also manually configure which optimizations to include at compile time.

Sources: [src/sig/sig.c:98-583](), [tests/test_sig.c:24-229]()

## Signature Workflow

### Basic Signature Workflow

```mermaid
sequenceDiagram
    participant "Application" as App
    participant "OQS_SIG API" as API
    participant "Algorithm Implementation" as Alg
    
    App->>+API: OQS_SIG_new("ML-DSA-44")
    API->>+Alg: Create algorithm-specific object
    Alg-->>-API: Return initialized object
    API-->>-App: OQS_SIG object
    
    App->>+API: OQS_SIG_keypair(sig, public_key, secret_key)
    API->>+Alg: sig->keypair(public_key, secret_key)
    Alg-->>-API: OQS_SUCCESS
    API-->>-App: OQS_SUCCESS
    
    App->>+API: OQS_SIG_sign(sig, signature, &signature_len, message, message_len, secret_key)
    API->>+Alg: sig->sign(signature, &signature_len, message, message_len, secret_key)
    Alg-->>-API: OQS_SUCCESS
    API-->>-App: OQS_SUCCESS
    
    App->>+API: OQS_SIG_verify(sig, message, message_len, signature, signature_len, public_key)
    API->>+Alg: sig->verify(message, message_len, signature, signature_len, public_key)
    Alg-->>-API: OQS_SUCCESS
    API-->>-App: OQS_SUCCESS
    
    App->>+API: OQS_SIG_free(sig)
    API->>Alg: Free algorithm-specific resources
    API-->>-App: void
```

The workflow demonstrates how the OQS_SIG API provides a consistent interface to different signature algorithms. The API functions are thin wrappers around the algorithm-specific implementations accessed through function pointers in the OQS_SIG structure.

Sources: [src/sig/sig.h:342-413](), [src/sig/sig.c:585-413](), [tests/test_sig.c:24-229]()

### Context-Based Signatures

Some signature algorithms support context strings, which can be used to ensure signatures are only valid in a specific context. This is useful for domain separation, ensuring that signatures created for one purpose cannot be reused for another.

```mermaid
sequenceDiagram
    participant "Application" as App
    participant "OQS_SIG API" as API
    participant "Algorithm Implementation" as Alg
    
    App->>+App: Check sig->sig_with_ctx_support
    App->>+API: OQS_SIG_supports_ctx_str(alg_name)
    API-->>-App: true/false
    
    App->>+API: OQS_SIG_sign_with_ctx_str(sig, signature, &signature_len, message, message_len, ctx_str, ctx_str_len, secret_key)
    API->>+Alg: sig->sign_with_ctx_str(signature, &signature_len, message, message_len, ctx_str, ctx_str_len, secret_key)
    Alg-->>-API: OQS_SUCCESS
    API-->>-App: OQS_SUCCESS
    
    App->>+API: OQS_SIG_verify_with_ctx_str(sig, message, message_len, signature, signature_len, ctx_str, ctx_str_len, public_key)
    API->>+Alg: sig->verify_with_ctx_str(message, message_len, signature, signature_len, ctx_str, ctx_str_len, public_key)
    Alg-->>-API: OQS_SUCCESS
    API-->>-App: OQS_SUCCESS
```

The context string can be up to 255 bytes long and is incorporated into the signature generation process. The same context string must be provided during verification. If an algorithm doesn't support context strings, the API will return an error when attempting to use these functions.

The test suite includes specific tests for context string functionality:

```c
if (sig->sig_with_ctx_support) {
    for (size_t i = 0; i < 256; ++i) {
        rc = OQS_SIG_sign_with_ctx_str(sig, signature, &signature_len, message, message_len, ctx, i, secret_key);
        // Test verification with the same context
        rc = OQS_SIG_verify_with_ctx_str(sig, message, message_len, signature, signature_len, ctx, i, public_key);
    }
}
```

Sources: [src/sig/sig.h:362-406](), [tests/test_sig.c:127-188]()

## Algorithm Properties and Selection

### Algorithm Parameters Comparison

The following table provides an overview of key properties for the main signature algorithm families:

| Algorithm Family | Security Basis | Signature Size | Public Key Size | Private Key Size | Signing Speed | Verification Speed | NIST Level |
|------------------|----------------|----------------|-----------------|------------------|---------------|-------------------|------------|
| ML-DSA (Dilithium) | Lattice-based | Medium | Medium | Medium | Fast | Very Fast | 2-5 |
| Falcon | Lattice-based | Small | Medium | Large | Medium | Fast | 1-5 |
| SPHINCS+ | Hash-based | Large | Small | Small | Slow | Medium | 1-5 |
| MAYO | Oil-and-Vinegar | Medium | Large | Medium | Medium | Fast | 1-5 |
| CROSS | Code-based | Medium | Large | Medium | Medium | Medium | 1-5 |
| UOV | Multivariate | Large | Very Large | Large | Fast | Very Fast | 1-5 |
| SNOVA | Multivariate | Medium | Large | Medium | Medium | Fast | 1-5 |

The performance characteristics can be measured using the benchmarking tools provided in the library:

```
./speed_sig ML-DSA-44
```

This will output detailed timing information for key generation, signing, and verification operations.

Sources: [tests/speed_sig.c:35-96](), [src/sig/sig.h:34-170]()

### Algorithm Selection Considerations

When selecting a signature algorithm, consider these factors:

1. **Security Level**: Choose an algorithm with an appropriate NIST security level for your application
2. **Size Constraints**: Consider signature, public key, and private key sizes based on your application's constraints
3. **Performance Requirements**: Consider the computational requirements for key generation, signing, and verification
4. **Platform Support**: Check if optimized implementations are available for your target platform
5. **Standardization Status**: Consider whether the algorithm has been standardized or selected for standardization
6. **Context String Support**: If your application requires domain separation, check if the algorithm supports context strings

The library provides information about these properties through the `OQS_SIG` structure:

```c
OQS_SIG *sig = OQS_SIG_new(OQS_SIG_alg_ml_dsa_44);
if (sig != NULL) {
    printf("NIST Level: %d\n", sig->claimed_nist_level);
    printf("EUF-CMA: %s\n", sig->euf_cma ? "Yes" : "No");
    printf("SUF-CMA: %s\n", sig->suf_cma ? "Yes" : "No");
    printf("Context String Support: %s\n", sig->sig_with_ctx_support ? "Yes" : "No");
    printf("Public Key Size: %zu bytes\n", sig->length_public_key);
    printf("Secret Key Size: %zu bytes\n", sig->length_secret_key);
    printf("Signature Size: %zu bytes\n", sig->length_signature);
}
```

Sources: [src/sig/sig.h:211-235](), [tests/speed_sig.c:73-77]()

## Usage Examples

The following example demonstrates the basic usage of the SIG API for creating and verifying signatures:

```c
// Initialize the library
OQS_init();

// Create a new signature object
OQS_SIG *sig = OQS_SIG_new(OQS_SIG_alg_ml_dsa_44);
if (sig == NULL) {
    // Algorithm not enabled
    return;
}

// Allocate memory for keys and signature
uint8_t *public_key = OQS_MEM_malloc(sig->length_public_key);
uint8_t *secret_key = OQS_MEM_malloc(sig->length_secret_key);
uint8_t *signature = OQS_MEM_malloc(sig->length_signature);
size_t signature_len;

// Message to be signed
uint8_t message[] = "Example message";
size_t message_len = strlen((char *)message);

// Generate a keypair
OQS_STATUS rc = OQS_SIG_keypair(sig, public_key, secret_key);
if (rc != OQS_SUCCESS) {
    // Error handling
}

// Sign the message
rc = OQS_SIG_sign(sig, signature, &signature_len, message, message_len, secret_key);
if (rc != OQS_SUCCESS) {
    // Error handling
}

// Verify the signature
rc = OQS_SIG_verify(sig, message, message_len, signature, signature_len, public_key);
if (rc != OQS_SUCCESS) {
    // Verification failed
}

// Example with context string (if supported)
if (sig->sig_with_ctx_support) {
    uint8_t ctx[] = "Application context";
    size_t ctx_len = strlen((char *)ctx);
    
    rc = OQS_SIG_sign_with_ctx_str(sig, signature, &signature_len, 
                                  message, message_len, 
                                  ctx, ctx_len, 
                                  secret_key);
    
    rc = OQS_SIG_verify_with_ctx_str(sig, message, message_len, 
                                    signature, signature_len, 
                                    ctx, ctx_len, 
                                    public_key);
}

// Clean up
OQS_MEM_secure_free(secret_key, sig->length_secret_key);
OQS_MEM_insecure_free(public_key);
OQS_MEM_insecure_free(signature);
OQS_SIG_free(sig);
OQS_destroy();
```

This example shows the complete workflow for using digital signatures, including proper memory management with secure freeing of sensitive data.

Sources: [tests/test_sig.c:24-229](), [src/sig/sig.h:342-413]()

## Testing and Validation

The library includes comprehensive tests for signature algorithms:

### Test Types

1. **Correctness Tests**: Verify that signatures generated with a secret key can be verified with the corresponding public key
2. **EUF-CMA Tests**: Test existential unforgeability by flipping bits in the message
3. **SUF-CMA Tests**: Test strong unforgeability by flipping bits in the signature
4. **Context String Tests**: Verify that signatures with context strings work correctly
5. **Memory Tests**: Verify proper memory handling and absence of memory leaks
6. **Performance Benchmarks**: Measure the performance of key generation, signing, and verification operations

### Test Implementation

The test suite in `test_sig.c` implements a comprehensive testing framework:

```mermaid
flowchart TD
    A["test_sig.c<br>Main Test Driver"] --> B["sig_test_correctness()"]
    A --> C["test_sig_bitflip()"]
    
    B --> D["OQS_SIG_keypair()"]
    B --> E["OQS_SIG_sign()"]
    B --> F["OQS_SIG_verify()"]
    B --> G["Context String Tests"]
    
    C --> H["EUF-CMA Tests<br>(Message Bitflips)"]
    C --> I["SUF-CMA Tests<br>(Signature Bitflips)"]
    
    J["speed_sig.c<br>Performance Tests"] --> K["TIME_OPERATION_SECONDS()"]
    K --> L["OQS_SIG_keypair()"]
    K --> M["OQS_SIG_sign()"]
    K --> N["OQS_SIG_verify()"]
```

The test suite can be run for a specific algorithm:

```
./test_sig ML-DSA-44
```

This will run all the tests for the specified algorithm and report any failures.

Sources: [tests/test_sig.c:24-356](), [tests/speed_sig.c:35-213]()

## Integration with Applications

When integrating liboqs signature algorithms into applications, consider:

1. **Memory Management**: Use the appropriate allocation and deallocation functions, especially for secret keys
2. **Algorithm Selection**: Allow dynamic algorithm selection based on security needs and platform capabilities
3. **Error Handling**: Check return codes from all API calls
4. **Thread Safety**: The signature API functions are generally thread-safe, but shared objects should be protected