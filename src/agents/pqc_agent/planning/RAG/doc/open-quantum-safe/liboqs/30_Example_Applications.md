# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.CMake/toolchain_armel.cmake](.CMake/toolchain_armel.cmake)
- [.CMake/toolchain_armhf.cmake](.CMake/toolchain_armhf.cmake)
- [.CMake/toolchain_x86.cmake](.CMake/toolchain_x86.cmake)
- [tests/ds_benchmark.h](tests/ds_benchmark.h)
- [tests/example_kem.c](tests/example_kem.c)
- [tests/example_sig.c](tests/example_sig.c)
- [tests/helpers.py](tests/helpers.py)
- [tests/speed_kem.c](tests/speed_kem.c)
- [tests/speed_sig.c](tests/speed_sig.c)
- [tests/speed_sig_stfl.c](tests/speed_sig_stfl.c)
- [tests/test_aes.c](tests/test_aes.c)
- [tests/test_cmdline.py](tests/test_cmdline.py)
- [tests/test_code_conventions.py](tests/test_code_conventions.py)
- [tests/test_hash.py](tests/test_hash.py)
- [tests/test_kat.py](tests/test_kat.py)
- [tests/test_kem.c](tests/test_kem.c)
- [tests/test_kem_mem.c](tests/test_kem_mem.c)
- [tests/test_mem.py](tests/test_mem.py)
- [tests/test_sig.c](tests/test_sig.c)
- [tests/test_sig_mem.c](tests/test_sig_mem.c)
- [tests/test_sig_stfl.c](tests/test_sig_stfl.c)
- [tests/test_spdx.sh](tests/test_spdx.sh)
- [tests/tmp_store.c](tests/tmp_store.c)

</details>



This page provides an overview of the example applications included with liboqs, which demonstrate how to use the library's core cryptographic functionality through minimal, practical code samples. For more detailed information about the API itself, see [Using the API](#5.1). For guidance on embedded environments, see [Embedded and Resource-Constrained Environments](#5.3).

## Example Applications Overview

The liboqs library includes several example applications that demonstrate how to use its APIs for key encapsulation mechanisms (KEM), digital signatures, and stateful signatures. These examples serve as references for developers integrating liboqs into their applications.

### Example Applications Structure

```mermaid
flowchart TD
    subgraph "Example Applications"
        exKEM["example_kem.c"]
        exSIG["example_sig.c"]
        exSIG_STFL["example_sig_stfl.c"]
    end

    subgraph "liboqs APIs"
        KEM_API["OQS_KEM API"]
        SIG_API["OQS_SIG API"]
        SIG_STFL_API["OQS_SIG_STFL API"]
    end

    exKEM --> KEM_API
    exSIG --> SIG_API
    exSIG_STFL --> SIG_STFL_API

    subgraph "Test Applications"
        testKEM["test_kem.c"]
        testSIG["test_sig.c"]
        testSIG_STFL["test_sig_stfl.c"]
        speedKEM["speed_kem.c"]
        speedSIG["speed_sig.c"]
        speedSIG_STFL["speed_sig_stfl.c"]
    end

    testKEM --> KEM_API
    testSIG --> SIG_API
    testSIG_STFL --> SIG_STFL_API
    speedKEM --> KEM_API
    speedSIG --> SIG_API
    speedSIG_STFL --> SIG_STFL_API
```

Sources: [tests/example_kem.c](), [tests/example_sig.c](), [tests/example_sig_stfl.c](), [tests/test_kem.c](), [tests/test_sig.c](), [tests/test_sig_stfl.c](), [tests/speed_kem.c](), [tests/speed_sig.c](), [tests/speed_sig_stfl.c]()

Each example demonstrates two different implementation approaches:

1. **Stack-based approach**: Uses compile-time macros and static memory allocation, directly calling algorithm-specific functions.
2. **Heap-based approach**: Uses dynamic memory allocation and algorithm-agnostic function calls through the generic API.

## Building and Running Example Applications

The example applications are built automatically when compiling liboqs:

```bash
mkdir build && cd build
cmake -GNinja ..
ninja
```

After building, the example executables are located in the `build/tests` directory and can be run without any additional arguments:

```bash
./tests/example_kem
./tests/example_sig
./tests/example_sig_stfl
```

Sources: [tests/test_cmdline.py:8-13]()

## Key Encapsulation Mechanism Example

The `example_kem.c` file demonstrates how to use liboqs for post-quantum key encapsulation, a process similar to Diffie-Hellman key exchange but designed to be secure against quantum attacks.

### KEM Protocol Flow

```mermaid
sequenceDiagram
    participant Alice as "Encapsulator (Alice)"
    participant Bob as "Decapsulator (Bob)"
    
    Note over Bob: OQS_KEM_keypair()
    Bob->>Bob: Generate keypair (pk, sk)
    Bob->>Alice: Send public key (pk)
    
    Note over Alice: OQS_KEM_encaps()
    Alice->>Alice: Encapsulate shared secret using pk
    Alice->>Bob: Send ciphertext (ct)
    
    Note over Bob: OQS_KEM_decaps()
    Bob->>Bob: Decapsulate shared secret using ct and sk
    
    Note over Alice,Bob: Both parties now have the same shared secret
```

Sources: [tests/example_kem.c]()

### KEM Implementation Approaches

```mermaid
flowchart TD
    subgraph "Stack-Based Implementation"
        stack_check["#ifdef OQS_ENABLE_KEM_ml_kem_768"]
        stack_alloc["Allocate on stack:\npublic_key[OQS_KEM_ml_kem_768_length_public_key]\nsecret_key[OQS_KEM_ml_kem_768_length_secret_key]\nciphertext[OQS_KEM_ml_kem_768_length_ciphertext]\nshared_secret[OQS_KEM_ml_kem_768_length_shared_secret]"]
        stack_keygen["OQS_KEM_ml_kem_768_keypair(public_key, secret_key)"]
        stack_encaps["OQS_KEM_ml_kem_768_encaps(ciphertext, shared_secret_e, public_key)"]
        stack_decaps["OQS_KEM_ml_kem_768_decaps(shared_secret_d, ciphertext, secret_key)"]
        stack_cleanup["cleanup_stack()"]
    end

    subgraph "Heap-Based Implementation"
        heap_create["kem = OQS_KEM_new(OQS_KEM_alg_ml_kem_768)"]
        heap_alloc["Allocate on heap:\npublic_key = OQS_MEM_malloc(kem->length_public_key)\nsecret_key = OQS_MEM_malloc(kem->length_secret_key)\nciphertext = OQS_MEM_malloc(kem->length_ciphertext)\nshared_secret = OQS_MEM_malloc(kem->length_shared_secret)"]
        heap_keygen["OQS_KEM_keypair(kem, public_key, secret_key)"]
        heap_encaps["OQS_KEM_encaps(kem, ciphertext, shared_secret_e, public_key)"]
        heap_decaps["OQS_KEM_decaps(kem, shared_secret_d, ciphertext, secret_key)"]
        heap_cleanup["cleanup_heap()"]
    end

    stack_check --> stack_alloc
    stack_alloc --> stack_keygen
    stack_keygen --> stack_encaps
    stack_encaps --> stack_decaps
    stack_decaps --> stack_cleanup

    heap_create --> heap_alloc
    heap_alloc --> heap_keygen
    heap_keygen --> heap_encaps
    heap_encaps --> heap_decaps
    heap_decaps --> heap_cleanup
```

Sources: [tests/example_kem.c:40-84]() (stack-based), [tests/example_kem.c:95-154]() (heap-based)

### Key Points:

1. **Algorithm Selection**: The example uses ML-KEM-768 (previously known as Kyber-768), which is a NIST-standardized post-quantum KEM.

2. **Stack-Based Usage Example**:
   - Uses compile-time macros to check if ML-KEM-768 is enabled
   - Allocates memory on the stack for keys, ciphertext, and shared secrets
   - Directly calls algorithm-specific functions: `OQS_KEM_ml_kem_768_*`

3. **Heap-Based Usage Example**:
   - Creates a generic `OQS_KEM` object
   - Allocates memory dynamically using `OQS_MEM_malloc`
   - Uses generic functions: `OQS_KEM_keypair`, `OQS_KEM_encaps`, `OQS_KEM_decaps`

4. **Memory Management**:
   - Secure memory cleanup with `OQS_MEM_cleanse` and `OQS_MEM_secure_free`
   - Proper release of resources in all cases (success and error)

Sources: [tests/example_kem.c:40-84]() (stack-based), [tests/example_kem.c:95-154]() (heap-based), [tests/example_kem.c:167-186]() (cleanup functions)

## Digital Signature Example

The `example_sig.c` file demonstrates how to use liboqs for post-quantum digital signatures, allowing one party to sign a message that can be verified by anyone with the corresponding public key.

### Digital Signature Protocol Flow

```mermaid
sequenceDiagram
    participant Signer
    participant Verifier
    
    Note over Signer: OQS_SIG_keypair()
    Signer->>Signer: Generate keypair (pk, sk)
    Signer->>Verifier: Send public key (pk)
    
    Note over Signer: OQS_SIG_sign()
    Signer->>Signer: Create signature for message
    Signer->>Verifier: Send message and signature
    
    Note over Verifier: OQS_SIG_verify()
    Verifier->>Verifier: Verify signature using pk
    Note over Verifier: Accept message if verification succeeds
```

Sources: [tests/example_sig.c]()

### Signature Implementation Approaches

```mermaid
flowchart TD
    subgraph "Stack-Based Implementation"
        stack_check["#ifdef OQS_ENABLE_SIG_ml_dsa_65"]
        stack_alloc["Allocate on stack:\npublic_key[OQS_SIG_ml_dsa_65_length_public_key]\nsecret_key[OQS_SIG_ml_dsa_65_length_secret_key]\nmessage[MESSAGE_LEN]\nsignature[OQS_SIG_ml_dsa_65_length_signature]"]
        stack_rand["OQS_randombytes(message, message_len)"]
        stack_keygen["OQS_SIG_ml_dsa_65_keypair(public_key, secret_key)"]
        stack_sign["OQS_SIG_ml_dsa_65_sign(signature, &signature_len, message, message_len, secret_key)"]
        stack_verify["OQS_SIG_ml_dsa_65_verify(message, message_len, signature, signature_len, public_key)"]
        stack_cleanup["cleanup_stack()"]
    end

    subgraph "Heap-Based Implementation"
        heap_create["sig = OQS_SIG_new(OQS_SIG_alg_ml_dsa_65)"]
        heap_alloc["Allocate on heap:\npublic_key = OQS_MEM_malloc(sig->length_public_key)\nsecret_key = OQS_MEM_malloc(sig->length_secret_key)\nmessage = OQS_MEM_malloc(message_len)\nsignature = OQS_MEM_malloc(sig->length_signature)"]
        heap_rand["OQS_randombytes(message, message_len)"]
        heap_keygen["OQS_SIG_keypair(sig, public_key, secret_key)"]
        heap_sign["OQS_SIG_sign(sig, signature, &signature_len, message, message_len, secret_key)"]
        heap_verify["OQS_SIG_verify(sig, message, message_len, signature, signature_len, public_key)"]
        heap_cleanup["cleanup_heap()"]
    end

    stack_check --> stack_alloc
    stack_alloc --> stack_rand
    stack_rand --> stack_keygen
    stack_keygen --> stack_sign
    stack_sign --> stack_verify
    stack_verify --> stack_cleanup

    heap_create --> heap_alloc
    heap_alloc --> heap_rand
    heap_rand --> heap_keygen
    heap_keygen --> heap_sign
    heap_sign --> heap_verify
    heap_verify --> heap_cleanup
```

Sources: [tests/example_sig.c:38-83]() (stack-based), [tests/example_sig.c:93-153]() (heap-based)

### Key Points:

1. **Algorithm Selection**: The example uses ML-DSA-65 (previously known as Dilithium2), a NIST-standardized post-quantum signature algorithm.

2. **Stack-Based Usage Example**:
   - Uses compile-time macros to check if ML-DSA-65 is enabled
   - Allocates memory on the stack for keys, message, and signature
   - Directly calls algorithm-specific functions: `OQS_SIG_ml_dsa_65_*`

3. **Heap-Based Usage Example**:
   - Creates a generic `OQS_SIG` object
   - Allocates memory dynamically using `OQS_MEM_malloc`
   - Uses generic functions: `OQS_SIG_keypair`, `OQS_SIG_sign`, `OQS_SIG_verify`

4. **Memory Management**:
   - Secure memory cleanup for secret keys
   - Proper release of resources in all cases (success and error)

Sources: [tests/example_sig.c:38-83]() (stack-based), [tests/example_sig.c:93-153]() (heap-based), [tests/example_sig.c:166-180]() (cleanup functions)

## Stateful Signature Example

The `example_sig_stfl.c` file demonstrates how to use liboqs for stateful signatures, which differ from standard signatures by maintaining state between operations.

### Table: Comparison between Standard and Stateful Signatures

| Feature | Standard Signatures | Stateful Signatures |
|---------|-------------------|---------------------|
| State Management | Stateless - No state between operations | Maintains state between signing operations |
| Security | Security depends on cryptographic assumptions | Often has stronger security properties |
| Example Algorithms | ML-DSA, Falcon, SPHINCS+ | XMSS, LMS |
| Key Reuse | Same key can be used multiple times | State must be carefully managed to avoid key reuse |
| Implementation | Simpler, no state to track | More complex, requires state tracking |
| API Structure | Uses `OQS_SIG` object | Uses `OQS_SIG_STFL` object and `OQS_SIG_STFL_SECRET_KEY` |

Sources: [tests/test_sig_stfl.c:198-207](), [tests/test_sig_stfl.c:254-351]()

### Stateful Signature Protocol Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant SIGSTFL as "OQS_SIG_STFL"
    participant SecretKey as "OQS_SIG_STFL_SECRET_KEY"
    participant Storage as "Storage Callback"
    
    App->>SIGSTFL: OQS_SIG_STFL_new(method_name)
    App->>SecretKey: OQS_SIG_STFL_SECRET_KEY_new(method_name)
    App->>SecretKey: OQS_SIG_STFL_SECRET_KEY_SET_store_cb(secret_key, callback, context)
    
    App->>SIGSTFL: OQS_SIG_STFL_keypair(sig, public_key, secret_key)
    SIGSTFL->>SecretKey: Initialize state
    SecretKey->>Storage: Store updated state
    
    App->>SIGSTFL: OQS_SIG_STFL_sign(sig, signature, &signature_len, message, message_len, secret_key)
    SIGSTFL->>SecretKey: Update state after signing
    SecretKey->>Storage: Store updated state
    
    App->>SIGSTFL: OQS_SIG_STFL_verify(sig, message, message_len, signature, signature_len, public_key)
    SIGSTFL->>App: Return verification result
    
    App->>SecretKey: OQS_SIG_STFL_SECRET_KEY_free(secret_key)
    App->>SIGSTFL: OQS_SIG_STFL_free(sig)
```

Sources: [tests/test_sig_stfl.c:402-597](), [tests/speed_sig_stfl.c:20-34]()

### Stateful Signature State Management

```mermaid
flowchart TD
    subgraph "Application"
        app_init["Initialize OQS"]
        app_create["Create OQS_SIG_STFL object"]
        app_create_sk["Create OQS_SIG_STFL_SECRET_KEY object"]
        app_set_cb["Set storage callback"]
        app_keygen["Generate keypair"]
        app_sign["Sign message"]
        app_verify["Verify signature"]
        app_cleanup["Cleanup resources"]
    end
    
    subgraph "State Management"
        state_init["Initialize state"]
        state_update["Update state after signing"]
        state_store["Store state via callback"]
        state_query["Query remaining signatures"]
    end
    
    app_init --> app_create
    app_create --> app_create_sk
    app_create_sk --> app_set_cb
    app_set_cb --> app_keygen
    app_keygen --> state_init
    state_init --> state_store
    app_keygen --> app_sign
    app_sign --> state_update
    state_update --> state_store
    app_sign --> app_verify
    app_verify --> app_cleanup
    
    state_query --> app_sign
```

Sources: [tests/test_sig_stfl.c:599-730](), [tests/speed_sig_stfl.c:51-149]()

## Test Applications

In addition to the example applications, liboqs includes several test applications that can be useful for understanding the library's functionality:

### Table: Test Applications in liboqs

| Application | Description |
|-------------|-------------|
| `test_kem` | Test harness for key encapsulation mechanisms |
| `test_sig` | Test harness for signature schemes |
| `test_sig_stfl` | Test harness for stateful signature schemes |
| `kat_kem` | Generates known answer test values for KEMs |
| `kat_sig` | Generates known answer test values for signatures |
| `kat_sig_stfl` | Tests stateful signatures against known answers |
| `speed_kem` | Benchmarks performance of KEM operations |
| `speed_sig` | Benchmarks performance of signature operations |
| `speed_sig_stfl` | Benchmarks performance of stateful signature operations |

Sources: [README.md:143-158]()

## Implementing Your Application

When implementing your own application using liboqs, consider these best practices derived from the example applications:

1. **Algorithm Selection**:
   - Use conditional compilation when targeting specific algorithms
   - Check if algorithms are enabled before using them
   - Consider algorithm-agnostic code for better flexibility

2. **Error Handling**:
   - Always check return values from API functions
   - Implement proper cleanup in error cases
   - Consider using a consistent error handling pattern

3. **Memory Management**:
   - Use `OQS_MEM_malloc` instead of standard `malloc`
   - Use `OQS_MEM_secure_free` for sensitive data
   - Cleanse sensitive material with `OQS_MEM_cleanse`
   - Implement appropriate cleanup in all code paths

4. **API Initialization**:
   - Call `OQS_init()` at the beginning of your application
   - Call `OQS_destroy()` before exiting

Sources: [tests/example_kem.c:156-164](), [tests/example_sig.c:155-164]()

The example applications demonstrate minimal implementations of liboqs functionality. For production use, you'll likely need to integrate these patterns with more robust error handling, state management, and security considerations appropriate to your application's requirements.