# Stateful Signatures (SIG_STFL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/rand/rand_nist.c](src/common/rand/rand_nist.c)
- [src/kem/kem.c](src/kem/kem.c)
- [src/kem/kem.h](src/kem/kem.h)
- [src/sig/sig.c](src/sig/sig.c)
- [src/sig/sig.h](src/sig/sig.h)
- [src/sig_stfl/lms/external/hss_alloc.c](src/sig_stfl/lms/external/hss_alloc.c)
- [src/sig_stfl/lms/external/hss_reserve.c](src/sig_stfl/lms/external/hss_reserve.c)
- [src/sig_stfl/lms/external/hss_sign.c](src/sig_stfl/lms/external/hss_sign.c)
- [src/sig_stfl/lms/sig_stfl_lms.c](src/sig_stfl/lms/sig_stfl_lms.c)
- [src/sig_stfl/lms/sig_stfl_lms_functions.c](src/sig_stfl/lms/sig_stfl_lms_functions.c)
- [src/sig_stfl/xmss/external/xmss_core_fast.c](src/sig_stfl/xmss/external/xmss_core_fast.c)
- [src/sig_stfl/xmss/sig_stfl_xmss_secret_key_functions.c](src/sig_stfl/xmss/sig_stfl_xmss_secret_key_functions.c)
- [tests/kat_kem.c](tests/kat_kem.c)
- [tests/kat_sig.c](tests/kat_sig.c)
- [tests/kat_sig_stfl.c](tests/kat_sig_stfl.c)
- [zephyr/samples/KEMs/src/main.c](zephyr/samples/KEMs/src/main.c)
- [zephyr/samples/Signatures/src/main.c](zephyr/samples/Signatures/src/main.c)

</details>



This document describes the stateful signature schemes implemented in liboqs, their unique properties, and how to use them securely. Unlike regular signatures (covered in [Digital Signatures (SIG)](#2.3)), stateful signatures require additional management of key state across signature operations.

## 1. Overview of Stateful Signatures

Stateful signatures are based on the one-time use of a secret key component. A pool of secret key components is created during key generation, and the state of these keys must be tracked to ensure each component is used only once to generate a signature. This stateful approach provides different security characteristics compared to stateless signature schemes.

```mermaid
flowchart TD
    subgraph "Stateful Signature"
        A["OQS_SIG_STFL_keypair()"] --> |"generates"| B["Public Key"]
        A --> |"generates"| C["Secret Key with State"]
        D["OQS_SIG_STFL_sign()"] --> |"updates"| C
        D --> |"produces"| E["Signature"]
        F["OQS_SIG_STFL_verify()"] --> |"validates"| E
        C --> |"one-time use components"| G["State Management"]
        G --> |"requires"| H["Application Callbacks"]
        H --> |"lock/unlock/store"| C
    end
```

Sources: [src/sig_stfl/sig_stfl.h:18-39](), [README.md:78-82]()

### 1.1 Key Differences from Stateless Signatures

Stateful signatures differ from stateless signature schemes in several important ways:

1. **State Management**: Each signing operation consumes a one-time key component and updates the state.
2. **Security Requirements**: The key state must be securely stored, ensuring each key component is used exactly once.
3. **Thread Safety**: Concurrent access to the secret key must be properly synchronized.
4. **Application Integration**: Applications must provide environment-specific callback functions for state persistence and protection.
5. **Key Generation Time**: Key generation can be much more expensive, potentially taking hours for some parameter sets.

Sources: [src/sig_stfl/sig_stfl.h:18-39](), [tests/test_sig_stfl.c:36-39]()

## 2. Supported Algorithms

liboqs implements two stateful signature algorithm families:

### 2.1 XMSS (eXtended Merkle Signature Scheme)

XMSS is a hash-based stateful signature scheme defined in RFC 8391. It is available with various parameter sets that differ in their tree height, hash function, and security level.

XMSS parameters follow the naming convention:
- `XMSS-[HASH]_[HEIGHT]_[SIZE]`: Single-tree XMSS schemes
- `XMSSMT-[HASH]_[HEIGHT]/[LAYERS]_[SIZE]`: Multi-tree XMSS schemes (MT)

Where:
- `HASH`: Hash function (SHA2 or SHAKE)
- `HEIGHT`: Tree height (10, 16, 20, etc.)
- `SIZE`: Hash output size in bits (192, 256, 512)
- `LAYERS`: Number of tree layers (for MT variants)

Sources: [src/sig_stfl/xmss/sig_stfl_xmss.h:15-32](), [docs/algorithms/sig_stfl/xmss.md:1-13]()

### 2.2 LMS (Leighton-Micali Signature)

LMS is another hash-based stateful signature scheme with various parameter sets that differ in tree height and Winternitz parameter.

LMS parameters follow the naming convention:
- `LMS_SHA256_H[HEIGHT]_W[WINTERNITZ]`: Single-tree LMS schemes
- `LMS_SHA256_H[HEIGHT1]_W[WINTERNITZ1]_H[HEIGHT2]_W[WINTERNITZ2]`: Two-level LMS schemes

Where:
- `HEIGHT`: Tree height (5, 10, 15, 20, 25)
- `WINTERNITZ`: Winternitz parameter (1, 2, 4, 8)

Sources: [src/sig_stfl/sig_stfl.h:123-190]()

## 3. API Architecture

The stateful signature API is designed to complement the existing stateless signature API while providing the necessary functionality for state management.

```mermaid
classDiagram
    class OQS_SIG_STFL {
        +char* method_name
        +char* alg_version
        +uint8_t length_public_key
        +uint8_t length_secret_key
        +uint8_t length_signature
        +OQS_STATUS (*keypair)(struct OQS_SIG_STFL*, uint8_t*, OQS_SIG_STFL_SECRET_KEY*)
        +OQS_STATUS (*sign)(struct OQS_SIG_STFL*, uint8_t*, size_t*, const uint8_t*, size_t, OQS_SIG_STFL_SECRET_KEY*)
        +OQS_STATUS (*verify)(struct OQS_SIG_STFL*, const uint8_t*, size_t, const uint8_t*, size_t, const uint8_t*)
    }
    
    class OQS_SIG_STFL_SECRET_KEY {
        +uint8_t* secret_key_data
        +void* app_ctx
        +OQS_SIG_STFL_store_cb store
        +OQS_SIG_STFL_lock_cb lock
        +OQS_SIG_STFL_unlock_cb unlock
        +void* mutex
    }
    
    OQS_SIG_STFL --> OQS_SIG_STFL_SECRET_KEY
```

Sources: [src/sig_stfl/sig_stfl.h:580-734]()

### 3.1 Key Functions and Types

The stateful signature API is defined by the following key functions and types:

1. **OQS_SIG_STFL**: Main algorithm structure containing function pointers and metadata
2. **OQS_SIG_STFL_SECRET_KEY**: Structure containing secret key data and state management callbacks
3. **OQS_SIG_STFL_new**: Creates a new instance of a stateful signature algorithm
4. **OQS_SIG_STFL_free**: Frees an algorithm instance
5. **OQS_SIG_STFL_keypair**: Generates a new key pair
6. **OQS_SIG_STFL_sign**: Signs a message (updating the secret key state)
7. **OQS_SIG_STFL_verify**: Verifies a signature
8. **OQS_SIG_STFL_SECRET_KEY functions**: Handle setting up state management callbacks

Sources: [src/sig_stfl/sig_stfl.h:580-734](), [tests/test_sig_stfl.c:134-196]()

### 3.2 State Management Callbacks

Applications must provide several callback functions to manage the secret key state:

1. **Store Callback**: Securely persists the updated secret key after signing
2. **Lock Callback**: Obtains exclusive access to the secret key before signing
3. **Unlock Callback**: Releases exclusive access to the secret key after signing

The callback functions are set through the following API calls:
- `OQS_SIG_STFL_SECRET_KEY_SET_store_cb`
- `OQS_SIG_STFL_SECRET_KEY_SET_lock`
- `OQS_SIG_STFL_SECRET_KEY_SET_unlock`
- `OQS_SIG_STFL_SECRET_KEY_SET_mutex`

Sources: [src/sig_stfl/sig_stfl.h:735-872](), [tests/test_sig_stfl.c:138-150](), [tests/test_sig_stfl.c:167-188]()

## 4. Implementation Details

### 4.1 Core Operation Flow

The stateful signature API follows this operational flow:

```mermaid
sequenceDiagram
    participant App as Application
    participant API as OQS_SIG_STFL API
    participant Algo as Algorithm Implementation
    participant Store as Secret Key Storage
    
    App->>API: OQS_SIG_STFL_new(alg_name)
    API->>App: Return algorithm structure
    
    App->>API: Set callback functions
    App->>API: OQS_SIG_STFL_keypair()
    API->>Algo: Generate key pair
    Algo->>Store: Initial key storage (via callback)
    Algo->>API: Return key pair
    API->>App: Return success/error
    
    Note over App,Store: Signing Process (Concurrent Access Protected)
    App->>API: OQS_SIG_STFL_sign(message, secret_key)
    API->>Store: Lock secret key (via callback)
    API->>Algo: Sign message
    Algo->>Store: Update secret key state
    Store->>Store: Store updated key (via callback)
    Algo->>API: Return signature
    API->>Store: Unlock secret key (via callback)
    API->>App: Return success/error
    
    App->>API: OQS_SIG_STFL_verify(message, signature, public_key)
    API->>Algo: Verify signature
    Algo->>API: Return verification result
    API->>App: Return success/error
```

Sources: [src/sig_stfl/sig_stfl.h:580-734](), [tests/test_sig_stfl.c:198-241]()

### 4.2 State Management Integration Example

The following example demonstrates how the state management callbacks are used:

```mermaid
flowchart TD
    A["Application"] --> |"1. Set callbacks"| B["OQS_SIG_STFL_SECRET_KEY"]
    A --> |"2. Call sign()"| C["OQS_SIG_STFL_sign()"]
    C --> |"3. Acquire lock"| D["lock_cb()"]
    D --> |"4. Return success"| C
    C --> |"5. Generate signature"| E["Algorithm implementation"]
    E --> |"6. Update key state"| F["OQS_SIG_STFL_SECRET_KEY"]
    F --> |"7. Store updated key"| G["store_cb()"]
    G --> |"8. Persist key"| H["File system/secure storage"]
    G --> |"9. Return success"| C
    C --> |"10. Release lock"| I["unlock_cb()"]
    I --> |"11. Return success"| C
    C --> |"12. Return signature"| A
```

Sources: [tests/test_sig_stfl.c:138-154](), [tests/test_sig_stfl.c:167-196]()

## 5. Thread Safety

Thread safety is a critical aspect of stateful signatures, as concurrent signing operations with the same key could lead to security vulnerabilities.

### 5.1 Thread-Safe Implementation

The stateful signature API provides thread safety through the following mechanisms:

1. **Locking Mechanism**: The API uses application-provided lock/unlock callbacks to ensure exclusive access to the secret key during signing operations.
2. **Mutex Object**: Applications can provide a mutex object that will be passed to the lock/unlock callbacks.
3. **Atomic Updates**: The secret key state is updated atomically during signing operations.

Sources: [tests/test_sig_stfl.c:154-196](), [src/sig_stfl/sig_stfl.h:735-872]()

### 5.2 Lock/Unlock Implementation Example

Here's an example of lock and unlock functions using pthreads:

```mermaid
graph TD
    A["OQS_SIG_STFL_sign()"] --> B["lock_sk_key(mutex)"]
    B --> C["pthread_mutex_lock(mutex)"]
    C --> D["signing operation"]
    D --> E["update secret key state"]
    E --> F["store_secret_key()"]
    F --> G["unlock_sk_key(mutex)"]
    G --> H["pthread_mutex_unlock(mutex)"]
```

Sources: [tests/test_sig_stfl.c:167-196]()

## 6. Testing and Performance Considerations

### 6.1 Test Tools

liboqs provides several tools for testing and benchmarking stateful signatures:

1. **test_sig_stfl**: Tests the correctness of the stateful signature implementations
2. **speed_sig_stfl**: Benchmarks the performance of the stateful signature implementations
3. **kat_sig_stfl**: Generates and validates known-answer tests for stateful signatures
4. **example_sig_stfl**: Provides a simple example of using the stateful signature API

Sources: [tests/CMakeLists.txt:170-187](), [README.md:147-155]()

### 6.2 Special Testing Considerations

Testing stateful signatures presents unique challenges:

1. **Key Generation Time**: For some parameter sets, key generation can take hours, so tests often use pre-generated keys from known-answer tests.
2. **State Persistence**: Tests must include state persistence mechanisms appropriate for the testing environment.
3. **Thread Safety**: Tests should verify the thread-safety mechanisms work correctly.

Sources: [tests/test_sig_stfl.c:36-39](), [tests/test_sig_stfl.c:198-242]()

## 7. Usage Guidelines

### 7.1 Best Practices

1. **Secure Storage**: Always use secure storage for the secret key state.
2. **Atomic Updates**: Ensure the secret key state is updated atomically.
3. **Thread Safety**: Always use the provided locking mechanisms for thread safety.
4. **Backup Strategy**: Implement a backup strategy for the secret key state to avoid loss.
5. **Error Handling**: Handle errors appropriately, especially during state updates.

### 7.2 Common Pitfalls

1. **State Reuse**: Reusing the same key state for multiple signatures is a critical security vulnerability.
2. **Insecure Storage**: Storing the secret key state insecurely can lead to key compromise.
3. **Missing Thread Safety**: Not implementing proper thread safety can lead to state corruption.
4. **Ignoring State Updates**: Failing to persist state updates can lead to key state reuse.

Sources: [src/sig_stfl/sig_stfl.h:18-39]()

## 8. Algorithm Specific Details

### 8.1 XMSS Implementation Details

XMSS is implemented based on the reference implementation from the XMSS authors. The implementation supports both single-tree (XMSS) and multi-tree (XMSSMT) variants.

Key sizes and performance characteristics vary depending on the parameter set:

| Parameter Set | Public Key (bytes) | Secret Key (bytes) | Signature (bytes) |
|---------------|---------------------|---------------------|-------------------|
| XMSS-SHA2_10_256 | 64 | 1373 | 2500 |
| XMSS-SHA2_16_256 | 64 | 2093 | 2692 |
| XMSS-SHA2_20_256 | 64 | 2573 | 2820 |
| ... | ... | ... | ... |

Sources: [docs/algorithms/sig_stfl/xmss.md:13-21](), [src/sig_stfl/xmss/sig_stfl_xmss.h:15-32]()

### 8.2 LMS Implementation Details

LMS is implemented according to its specification with support for different parameter sets. LMS has similar state management requirements to XMSS but uses a different internal structure.

Sources: [src/sig_stfl/sig_stfl.h:123-190]()

## 9. Integration with Other liboqs Components

Stateful signatures are integrated with the rest of the liboqs library but maintain their separate API due to their unique state management requirements.

```mermaid
graph TD
    subgraph "liboqs Library"
        A["Core API"] --> B["Common Utilities"]
        A --> C["Key Encapsulation Mechanisms (KEM)"]
        A --> D["Digital Signatures (SIG)"]
        A --> E["Stateful Signatures (SIG_STFL)"]
        
        B --> F["Memory Management"]
        B --> G["Randomness"]
        B --> H["Cryptographic Primitives"]
        
        E --> I["XMSS Implementation"]
        E --> J["LMS Implementation"]
    end
    
    subgraph "External Integration"
        K["Application"] --> L["Secure Storage"]
        K --> M["Thread Safety Mechanisms"]
        K --> N["Error Handling"]
    end
    
    K --> A
    K --> E
```

Sources: [src/CMakeLists.txt:86-88](), [CMakeLists.txt:219]()

## 10. Building and Configuration

The stateful signature implementations can be selectively enabled or disabled during the build process using CMake options.

### 10.1 CMake Options

- `OQS_ENABLE_SIG_STFL_XMSS`: Enable/disable all XMSS variants
- `OQS_ENABLE_SIG_STFL_xmss_[variant]`: Enable/disable specific XMSS variants
- `OQS_ENABLE_SIG_STFL_LMS`: Enable/disable all LMS variants
- `OQS_ENABLE_SIG_STFL_lms_[variant]`: Enable/disable specific LMS variants

Sources: [.CMake/alg_support.cmake:306-382](), [src/sig_stfl/xmss/CMakeLists.txt:1-14]()

### 10.2 Build Process

The stateful signature implementations are built as part of the main liboqs library. The build system compiles each supported algorithm separately and links them into the final library.

Sources: [src/CMakeLists.txt:72-80]()