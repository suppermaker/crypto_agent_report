# Integration and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.CMake/toolchain_armel.cmake](.CMake/toolchain_armel.cmake)
- [.CMake/toolchain_armhf.cmake](.CMake/toolchain_armhf.cmake)
- [.CMake/toolchain_x86.cmake](.CMake/toolchain_x86.cmake)
- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [docs/.Doxyfile](docs/.Doxyfile)
- [scripts/doxyfy.py](scripts/doxyfy.py)
- [scripts/run_doxygen.sh](scripts/run_doxygen.sh)
- [tests/example_kem.c](tests/example_kem.c)
- [tests/example_sig.c](tests/example_sig.c)
- [tests/helpers.py](tests/helpers.py)
- [tests/test_cmdline.py](tests/test_cmdline.py)
- [tests/test_code_conventions.py](tests/test_code_conventions.py)
- [tests/test_hash.py](tests/test_hash.py)
- [tests/test_kat.py](tests/test_kat.py)
- [tests/test_mem.py](tests/test_mem.py)

</details>



This page provides technical guidance on how to integrate liboqs into your applications and effectively use its APIs. The focus is on practical integration patterns, API usage examples, and best practices for working with the Open Quantum Safe library in various contexts.

## Integration Methods Overview

liboqs can be integrated into applications through three main approaches, as illustrated in the diagram below:

```mermaid
flowchart TD
    subgraph "Integration Methods"
        A["Direct C API Usage"]
        B["Language Bindings"]
        C["System Integrations"]
    end
    
    subgraph "Direct C API"
        A --> A1["Include <oqs/oqs.h>"]
        A --> A2["Link with liboqs.a/.so/.dylib"]
        A --> A3["Use OQS_KEM_* and OQS_SIG_* APIs"]
    end
    
    subgraph "Language Bindings"
        B --> B1["Python (liboqs-python)"]
        B --> B2["Java (liboqs-java)"]
        B --> B3["C++ (liboqs-cpp)"]
        B --> B4["Go (liboqs-go)"]
        B --> B5["Rust (liboqs-rust)"]
    end
    
    subgraph "System Integrations"
        C --> C1["OpenSSL (oqs-provider)"]
        C --> C2["BoringSSL (OQS-BoringSSL)"]
        C --> C3["OpenSSH (OQS-OpenSSH)"]
        C --> C4["Application demos"]
    end
```

Sources: [README.md:30-38](), [README.md:191-193]()

## Building and Linking with liboqs

### Building the Library

To build liboqs, follow these steps:

```mermaid
flowchart TD
    A["Install Dependencies"] --> B["Get Source Code"]
    B --> C["Create Build Directory"]
    C --> D["Configure with CMake"]
    D --> E["Build with Ninja/Make"]
    E --> F["Install (Optional)"]
```

Sources: [README.md:109-143]()

The basic commands for building liboqs on Linux/macOS are:

1. Install dependencies:
   ```
   # Ubuntu
   sudo apt install astyle cmake gcc ninja-build libssl-dev python3-pytest python3-pytest-xdist unzip xsltproc doxygen graphviz python3-yaml valgrind
   
   # macOS
   brew install cmake ninja openssl@3 wget doxygen graphviz astyle valgrind
   pip3 install pytest pytest-xdist pyyaml
   ```

2. Clone the repository:
   ```
   git clone -b main https://github.com/open-quantum-safe/liboqs.git
   cd liboqs
   ```

3. Configure and build:
   ```
   mkdir build && cd build
   cmake -GNinja ..
   ninja
   ```

### Linking with Your Application

To link liboqs with your application, add the include directories and link against the liboqs library:

```mermaid
flowchart LR
    subgraph "Your Application"
        A["Source Files"] --> B["Compiler"]
        C["Include Paths"] --> B
        B --> D["Object Files"]
        D --> E["Linker"]
        F["Library Paths"] --> E
        G["Libraries"] --> E
        E --> H["Executable"]
    end

    C -.- I["liboqs/include"]
    F -.- J["liboqs/lib"]
    G -.- K["liboqs.a/.so/.dylib"]
```

Sources: [README.md:142-146](), [README.md:174-176]()

If using CMake for your project, you can use:

```cmake
find_package(liboqs REQUIRED)
target_link_libraries(your_app PRIVATE OQS::oqs)
```

For manual linking in a Makefile:

```makefile
CFLAGS += -I/path/to/liboqs/include
LDFLAGS += -L/path/to/liboqs/lib -loqs
```

## API Architecture

The liboqs API is organized around three main cryptographic primitives:

```mermaid
flowchart TD
    subgraph "liboqs Core API"
        A["OQS Main API"] --> B["KEM API"]
        A --> C["Signature API"]
        A --> D["Stateful Signature API"]
    end
    
    subgraph "Algorithm Objects"
        B --> B1["OQS_KEM struct"]
        C --> C1["OQS_SIG struct"]
        D --> D1["OQS_SIG_STFL struct"]
    end
    
    subgraph "Operations"
        B1 --> BO1["OQS_KEM_keypair() / OQS_KEM_keypair_derand()"]
        B1 --> BO2["OQS_KEM_encaps()"]
        B1 --> BO3["OQS_KEM_decaps()"]
        
        C1 --> CO1["OQS_SIG_keypair()"]
        C1 --> CO2["OQS_SIG_sign() / OQS_SIG_sign_with_ctx_str()"]
        C1 --> CO3["OQS_SIG_verify() / OQS_SIG_verify_with_ctx_str()"]
        
        D1 --> DO1["OQS_SIG_STFL_keypair()"]
        D1 --> DO2["OQS_SIG_STFL_sign_state_init()"]
        D1 --> DO3["OQS_SIG_STFL_sign()"]
        D1 --> DO4["OQS_SIG_STFL_verify()"]
    end
```

Sources: [include/oqs/kem.h](), [include/oqs/sig.h](), [include/oqs/sig_stfl.h]()

## Using the KEM API

Key Encapsulation Mechanisms (KEMs) are used for secure key exchange. The workflow is:

```mermaid
sequenceDiagram
    participant Sender
    participant Receiver
    
    Note over Receiver: Key Generation
    Receiver->>Receiver: OQS_KEM_keypair(kem, public_key, secret_key)
    Receiver->>Sender: Send public_key
    
    Note over Sender: Encapsulation
    Sender->>Sender: OQS_KEM_encaps(kem, ciphertext, shared_secret, public_key)
    Sender->>Receiver: Send ciphertext
    
    Note over Receiver: Decapsulation
    Receiver->>Receiver: OQS_KEM_decaps(kem, shared_secret, ciphertext, secret_key)
    
    Note over Sender,Receiver: Both parties now have the same shared_secret
```

Sources: [include/oqs/kem.h](), [tests/example_kem.c:95-154]()

### KEM Usage Example

Here's how to use the KEM API:

1. Create a KEM object
2. Generate a keypair
3. Encapsulate a shared secret
4. Decapsulate the shared secret

```c
// Initialize OQS
OQS_init();

// Create a KEM object
OQS_KEM *kem = OQS_KEM_new(OQS_KEM_alg_ml_kem_768);
if (kem == NULL) {
    // Algorithm not enabled
    return;
}

// Allocate memory
uint8_t *public_key = OQS_MEM_malloc(kem->length_public_key);
uint8_t *secret_key = OQS_MEM_malloc(kem->length_secret_key);
uint8_t *ciphertext = OQS_MEM_malloc(kem->length_ciphertext);
uint8_t *shared_secret_e = OQS_MEM_malloc(kem->length_shared_secret);
uint8_t *shared_secret_d = OQS_MEM_malloc(kem->length_shared_secret);

// Generate keypair
OQS_STATUS rc = OQS_KEM_keypair(kem, public_key, secret_key);
if (rc != OQS_SUCCESS) {
    // Handle error
}

// Encapsulate shared secret
rc = OQS_KEM_encaps(kem, ciphertext, shared_secret_e, public_key);
if (rc != OQS_SUCCESS) {
    // Handle error
}

// Decapsulate shared secret
rc = OQS_KEM_decaps(kem, shared_secret_d, ciphertext, secret_key);
if (rc != OQS_SUCCESS) {
    // Handle error
}

// Clean up
OQS_MEM_secure_free(secret_key, kem->length_secret_key);
OQS_MEM_secure_free(shared_secret_e, kem->length_shared_secret);
OQS_MEM_secure_free(shared_secret_d, kem->length_shared_secret);
OQS_MEM_insecure_free(public_key);
OQS_MEM_insecure_free(ciphertext);
OQS_KEM_free(kem);
OQS_destroy();
```

Sources: [tests/example_kem.c:95-186]()

### Deterministic KEM Key Generation

liboqs supports deterministic key generation for some algorithms:

```c
// Allocate memory for seed
uint8_t *seed = OQS_MEM_malloc(kem->length_keypair_seed);

// Generate random seed
OQS_randombytes(seed, kem->length_keypair_seed);

// Generate deterministic keypair
OQS_STATUS rc = OQS_KEM_keypair_derand(kem, public_key, secret_key, seed);
if (rc != OQS_SUCCESS) {
    // Handle error
}

// Clean up
OQS_MEM_secure_free(seed, kem->length_keypair_seed);
```

This allows reproducible key generation when needed, currently supported only by ML-KEM.

Sources: [include/oqs/kem.h]()

## Using the Signature API

Digital signature schemes are used to sign and verify messages. The workflow is:

```mermaid
sequenceDiagram
    participant Signer
    participant Verifier
    
    Note over Signer: Key Generation
    Signer->>Signer: OQS_SIG_keypair(sig, public_key, secret_key)
    Signer->>Verifier: Send public_key
    
    Note over Signer: Signing
    Signer->>Signer: OQS_SIG_sign(sig, signature, &signature_len, message, message_len, secret_key)
    Signer->>Verifier: Send message and signature
    
    Note over Verifier: Verification
    Verifier->>Verifier: OQS_SIG_verify(sig, message, message_len, signature, signature_len, public_key)
    Note over Verifier: Returns OQS_SUCCESS if valid
```

Sources: [include/oqs/sig.h](), [tests/example_sig.c:93-153]()

### Signature Usage Example

Here's how to use the Signature API:

1. Create a SIG object
2. Generate a keypair
3. Sign a message
4. Verify the signature

```c
// Initialize OQS
OQS_init();

// Create a SIG object
OQS_SIG *sig = OQS_SIG_new(OQS_SIG_alg_ml_dsa_65);
if (sig == NULL) {
    // Algorithm not enabled
    return;
}

// Allocate memory
uint8_t *public_key = OQS_MEM_malloc(sig->length_public_key);
uint8_t *secret_key = OQS_MEM_malloc(sig->length_secret_key);
uint8_t *signature = OQS_MEM_malloc(sig->length_signature);
size_t signature_len;
uint8_t message[100] = "This is a test message to sign";
size_t message_len = strlen((char *)message);

// Generate keypair
OQS_STATUS rc = OQS_SIG_keypair(sig, public_key, secret_key);
if (rc != OQS_SUCCESS) {
    // Handle error
}

// Sign message
rc = OQS_SIG_sign(sig, signature, &signature_len, message, message_len, secret_key);
if (rc != OQS_SUCCESS) {
    // Handle error
}

// Verify signature
rc = OQS_SIG_verify(sig, message, message_len, signature, signature_len, public_key);
if (rc == OQS_SUCCESS) {
    // Signature is valid
}

// Clean up
OQS_MEM_secure_free(secret_key, sig->length_secret_key);
OQS_MEM_insecure_free(public_key);
OQS_MEM_insecure_free(signature);
OQS_SIG_free(sig);
OQS_destroy();
```

Sources: [tests/example_sig.c:93-180]()

### Context-Aware Signatures

Some signature algorithms support adding context information to the signature:

```c
// Check if algorithm supports context
if (sig->sig_with_ctx_support) {
    // Sign with context
    const uint8_t *ctx_str = (uint8_t*)"Application context";
    size_t ctx_str_len = strlen((char *)ctx_str);

    rc = OQS_SIG_sign_with_ctx_str(sig, signature, &signature_len, message, message_len, 
                              ctx_str, ctx_str_len, secret_key);
    if (rc != OQS_SUCCESS) {
        // Handle error
    }

    // Verify with context
    rc = OQS_SIG_verify_with_ctx_str(sig, message, message_len, signature, signature_len,
                                ctx_str, ctx_str_len, public_key);
    if (rc == OQS_SUCCESS) {
        // Signature is valid
    }
}
```

Sources: [include/oqs/sig.h]()

## Using the Stateful Signature API

Stateful signatures (XMSS, LMS) provide high security but require state management:

```mermaid
sequenceDiagram
    participant Signer
    participant Verifier
    
    Note over Signer: Key Generation
    Signer->>Signer: OQS_SIG_STFL_keypair(sig_stfl, public_key, secret_key_struct)
    Signer->>Verifier: Send public_key
    
    Note over Signer: Initialize State
    Signer->>Signer: OQS_SIG_STFL_sign_state_init(sig_stfl, state, secret_key_struct)
    
    loop For each message
        Note over Signer: Signing
        Signer->>Signer: OQS_SIG_STFL_sign(sig_stfl, signature, &signature_len, message, message_len, state)
        Signer->>Verifier: Send message and signature
        
        Note over Verifier: Verification
        Verifier->>Verifier: OQS_SIG_STFL_verify(sig_stfl, message, message_len, signature, signature_len, public_key)
    end
```

The key difference from regular signatures is the explicit state that must be maintained between signatures. The state must be properly managed to avoid signature reuse, which would compromise security.

Sources: [include/oqs/sig_stfl.h](), [tests/example_sig_stfl.c]()

### Stateful Signature Example

```c
// Initialize OQS
OQS_init();

// Create a SIG_STFL object
OQS_SIG_STFL *sig_stfl = OQS_SIG_STFL_new(OQS_SIG_STFL_alg_xmss_sha2_10_256);
if (sig_stfl == NULL) {
    // Algorithm not enabled
    return;
}

// Allocate memory
uint8_t *public_key = OQS_MEM_malloc(sig_stfl->length_public_key);
OQS_SIG_STFL_SECRET_KEY *secret_key = OQS_MEM_malloc(sizeof(OQS_SIG_STFL_SECRET_KEY));
uint8_t *signature = OQS_MEM_malloc(sig_stfl->length_signature);
size_t signature_len;
uint8_t message[100] = "This is a test message to sign";
size_t message_len = strlen((char *)message);

// Generate keypair
OQS_STATUS rc = OQS_SIG_STFL_keypair(sig_stfl, public_key, secret_key);
if (rc != OQS_SUCCESS) {
    // Handle error
}

// Initialize signing state
OQS_SIG_STFL_SIGN_STATE *state = OQS_MEM_malloc(sizeof(OQS_SIG_STFL_SIGN_STATE));
rc = OQS_SIG_STFL_sign_state_init(sig_stfl, state, secret_key);
if (rc != OQS_SUCCESS) {
    // Handle error
}

// Sign message
rc = OQS_SIG_STFL_sign(sig_stfl, signature, &signature_len, message, message_len, state);
if (rc != OQS_SUCCESS) {
    // Handle error
}

// Verify signature
rc = OQS_SIG_STFL_verify(sig_stfl, message, message_len, signature, signature_len, public_key);
if (rc == OQS_SUCCESS) {
    // Signature is valid
}

// Clean up
OQS_MEM_insecure_free(public_key);
OQS_SIG_STFL_free_secret_key(sig_stfl, secret_key);
OQS_SIG_STFL_free_sign_state(sig_stfl, state);
OQS_MEM_insecure_free(signature);
OQS_SIG_STFL_free(sig_stfl);
OQS_destroy();
```

Sources: [include/oqs/sig_stfl.h](), [tests/example_sig_stfl.c]()

## Memory Management

liboqs provides specialized memory management functions to handle cryptographic material securely:

```mermaid
flowchart TD
    subgraph "Memory Allocation"
        A["OQS_MEM_malloc()"] --> B["Standard allocation"]
    end
    
    subgraph "Memory Deallocation"
        C["OQS_MEM_insecure_free()"] --> D["For non-sensitive data"]
        E["OQS_MEM_secure_free()"] --> F["For sensitive data (keys, secrets)"]
    end
    
    subgraph "Memory Operations"
        G["OQS_MEM_cleanse()"] --> H["Securely erase memory"]
        I["OQS_MEM_secure_bcmp()"] --> J["Constant-time memory comparison"]
    end
```

The key functions are:

1. `OQS_MEM_malloc()` - Allocate memory
2. `OQS_MEM_insecure_free()` - Free non-sensitive data (public keys, ciphertexts)
3. `OQS_MEM_secure_free()` - Securely erase and free sensitive data (secret keys, shared secrets)
4. `OQS_MEM_cleanse()` - Securely erase memory without freeing it

Example usage:

```c
// Allocate memory
uint8_t *public_key = OQS_MEM_malloc(kem->length_public_key);
uint8_t *secret_key = OQS_MEM_malloc(kem->length_secret_key);
uint8_t *shared_secret = OQS_MEM_malloc(kem->length_shared_secret);

// Use the memory...

// Free memory
OQS_MEM_insecure_free(public_key);  // Public key is not sensitive
OQS_MEM_secure_free(secret_key, kem->length_secret_key);  // Securely erase secret key
OQS_MEM_secure_free(shared_secret, kem->length_shared_secret);  // Securely erase shared secret
```

Sources: [include/oqs/common.h](), [tests/example_kem.c:175-186](), [tests/example_sig.c:166-180]()

## Error Handling

The liboqs APIs use the `OQS_STATUS` enum for error reporting:

```mermaid
flowchart TD
    A["OQS_STATUS"] --> B["OQS_SUCCESS (0)"]
    A --> C["OQS_ERROR (-1)"]
    A --> D["OQS_EXTERNAL_LIB_ERROR_OPENSSL (-2)"]
```

All API functions that can fail return an `OQS_STATUS` value that should be checked:

```c
// Check function return codes
OQS_STATUS rc = OQS_KEM_keypair(kem, public_key, secret_key);
if (rc != OQS_SUCCESS) {
    // Handle error - could be OQS_ERROR or OQS_EXTERNAL_LIB_ERROR_OPENSSL
    fprintf(stderr, "Error generating keypair\n");
    // Clean up and return
}

// Check for NULL pointers when creating algorithm objects
OQS_KEM *kem = OQS_KEM_new(OQS_KEM_alg_ml_kem_768);
if (kem == NULL) {
    // Algorithm not enabled or available
    fprintf(stderr, "Algorithm not available\n");
    return;
}

// Check for memory allocation failures
uint8_t *public_key = OQS_MEM_malloc(kem->length_public_key);
if (public_key == NULL) {
    fprintf(stderr, "Memory allocation failed\n");
    OQS_KEM_free(kem);
    return;
}
```

Sources: [include/oqs/common.h](), [tests/example_kem.c:124-131](), [tests/example_sig.c:125-130]()

## Integration with Other Systems

liboqs is designed to be integrated with various cryptographic systems and protocols. The Open Quantum Safe project maintains several integrations:

```mermaid
flowchart TD
    subgraph "liboqs Core"
        A["liboqs Library"]
    end
    
    subgraph "Protocol Integrations"
        B["oqs-provider (OpenSSL 3)"]
        C["OQS-BoringSSL"]
        D["OQS-OpenSSH"]
    end
    
    subgraph "Applications"
        E["Apache httpd"]
        F["Chromium"]
        G["curl"]
        H["haproxy"]
        I["nginx"]
        J["Wireshark"]
    end
    
    A --> B
    A --> C
    A --> D
    
    B --> E
    B --> G
    B --> H
    B --> I
    
    C --> F
    C --> J
```

Sources: [README.md:36-38]()

### OpenSSL Integration

The [oqs-provider](https://github.com/open-quantum-safe/oqs-provider) is a standalone OpenSSL 3 provider that enables:

- Quantum-safe key exchange and authentication in TLS 1.3
- X.509 certificate generation with post-quantum algorithms
- CMS operations with post-quantum algorithms

### BoringSSL and OpenSSH

OQS also maintains forks of BoringSSL and OpenSSH with post-quantum algorithm support:

- [OQS-BoringSSL](https://github.com/open-quantum-safe/boringssl) - Integrates liboqs into BoringSSL for TLS 1.3
- [OQS-OpenSSH](https://github.com/open-quantum-safe/openssh) - Integrates liboqs into OpenSSH for secure shell

Sources: [README.md:36-38]()

## Language Bindings

The Open Quantum Safe project provides bindings for several programming languages, allowing liboqs to be used from languages other than C:

```mermaid
flowchart LR
    subgraph "liboqs C Library"
        A["Core C API"]
    end
    
    subgraph "Language Bindings Repositories"
        B["liboqs-python"]
        C["liboqs-java"]
        D["liboqs-cpp"]
        E["liboqs-go"]
        F["liboqs-rust"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
```

These bindings are maintained in separate repositories in the Open Quantum Safe organization on GitHub.

### Python Example

```python
from oqs import KeyEncapsulation, Signature

# KEM example
kem = KeyEncapsulation('ML-KEM-768')
public_key = kem.generate_keypair()
ciphertext, shared_secret_sender = kem.encap_secret(public_key)
shared_secret_receiver = kem.decap_secret(ciphertext)
assert shared_secret_sender == shared_secret_receiver

# Signature example
sig = Signature('ML-DSA-65')
public_key = sig.generate_keypair()
message = b'This is a test message'
signature = sig.sign(message)
assert sig.verify(message, signature, public_key)
```

Sources: [README.md:36-38]()

## Security and Performance Considerations

### Security Considerations

When using liboqs, keep these security considerations in mind:

```mermaid
flowchart TD
    A["Security Considerations"] --> B["Use Hybrid Cryptography"]
    A --> C["Securely Erase Sensitive Data"]
    A --> D["Prefer Standardized Algorithms"]
    A --> E["Be Aware of Side-Channel Risks"]
    A --> F["Follow NIST Guidance"]
```

1. **Hybrid Cryptography**: Consider using post-quantum algorithms alongside traditional algorithms for enhanced security
2. **Memory Management**: Use `OQS_MEM_secure_free()` to securely erase sensitive material like secret keys
3. **Algorithm Selection**: Prefer standardized algorithms (ML-KEM, ML-DSA) for production systems
4. **Side-Channel Protection**: Some implementations may not be protected against all side-channel attacks
5. **Algorithm Status**: Be aware of the standardization status of algorithms (see README.md)

Sources: [README.md:84-93](), [README.md:44-53]()

### Performance Optimizations

liboqs offers several build-time optimizations:

1. **CPU Features**: Configure with appropriate CPU feature detection and optimization
2. **Algorithm Selection**: Use `OQS_ALGS_ENABLED` to select only the algorithms you need
3. **Platform-Specific Options**: Set `OQS_OPT_TARGET` for your target platform

When benchmarking post-quantum algorithms, use the provided benchmark tools:

```bash
# Benchmark KEM algorithms
./speed_kem

# Benchmark signature algorithms
./speed_sig

# Benchmark stateful signature algorithms
./speed_sig_stfl

# For help on benchmark options
./speed_kem --help
```

Sources: [README.md:153-157]()

## Embedded and Resource-Constrained Environments

For embedded or resource-constrained environments:

1. Use selective algorithm builds with `OQS_MINIMAL_BUILD`
2. Consider the algorithm's memory footprint (check `test_kem_mem` and `test_sig_mem` outputs)
3. Enable embedded build mode with `-DOQS_EMBEDDED_BUILD=ON`

```mermaid
flowchart TD
    A["Embedded Considerations"] --> B["Selective Algorithm Builds"]
    A --> C["Memory Footprint Analysis"]
    A --> D["Embedded Build Mode"]
    A --> E["Static Linking"]
    A --> F["Platform-Specific Optimizations"]
```

Sources: [CMakeLists.txt:25-29](), [README.md:142-159]()

## Conclusion

liboqs provides a flexible framework for integrating post-quantum cryptography into applications. Whether through direct C API usage, language bindings, or system integrations, the library offers standardized access to quantum-resistant algorithms.

For further information, refer to:
- [Building and Configuring](#3) for more build options
- [API Documentation](#2.1) for detailed API references
- [Testing Framework](#4) for testing your integration