# Random Number Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/common.c](src/common/common.c)
- [src/common/common.h](src/common/common.h)
- [src/common/ossl_functions.h](src/common/ossl_functions.h)
- [src/common/ossl_helpers.c](src/common/ossl_helpers.c)
- [src/common/ossl_helpers.h](src/common/ossl_helpers.h)
- [src/common/rand/rand_nist.c](src/common/rand/rand_nist.c)
- [src/sig_stfl/lms/external/hss_alloc.c](src/sig_stfl/lms/external/hss_alloc.c)
- [src/sig_stfl/lms/external/hss_reserve.c](src/sig_stfl/lms/external/hss_reserve.c)
- [src/sig_stfl/lms/external/hss_sign.c](src/sig_stfl/lms/external/hss_sign.c)
- [src/sig_stfl/lms/sig_stfl_lms.c](src/sig_stfl/lms/sig_stfl_lms.c)
- [src/sig_stfl/lms/sig_stfl_lms_functions.c](src/sig_stfl/lms/sig_stfl_lms_functions.c)
- [src/sig_stfl/xmss/external/xmss_core_fast.c](src/sig_stfl/xmss/external/xmss_core_fast.c)
- [src/sig_stfl/xmss/sig_stfl_xmss_secret_key_functions.c](src/sig_stfl/xmss/sig_stfl_xmss_secret_key_functions.c)
- [tests/kat_sig_stfl.c](tests/kat_sig_stfl.c)
- [zephyr/samples/KEMs/src/main.c](zephyr/samples/KEMs/src/main.c)
- [zephyr/samples/Signatures/src/main.c](zephyr/samples/Signatures/src/main.c)

</details>



This page documents the random number generation subsystem in liboqs, which provides cryptographically secure random bytes for key generation, nonce creation, and other cryptographic operations. The random number generation functionality is a critical component that underpins the security of all cryptographic algorithms implemented in the library.

## Overview

The liboqs random number generation subsystem offers multiple implementations that can be selected at runtime. It provides a unified interface through `OQS_randombytes()` while supporting different backend implementations, including system-provided randomness sources, OpenSSL-based generation, and deterministic generation for testing.

```mermaid
flowchart TD
    subgraph "Random Number Generation System"
        A["OQS_randombytes()"] --> B["randombytes_implementation"]
        B --> C1["randombytes_system()"]
        B --> C2["randombytes_openssl()"]
        B --> C3["randombytes_custom_algorithm()"]
        B --> C4["OQS_randombytes_nist_kat()"]
    end
    
    subgraph "Applications"
        D1["KEM/SIG Key Generation"] --> A
        D2["Nonce Generation"] --> A
        D3["Parameter Selection"] --> A
        D4["KAT Testing"] --> C4
    end
```

Sources: [src/common/rand/rand.c:48-54](). [src/common/rand/rand.c:32-46]()

## RNG Implementations

### Default Random Number Generator

The default RNG implementation varies based on configuration:

- When built with OpenSSL support, the library defaults to using OpenSSL's RAND_bytes
- Otherwise, it uses platform-specific system randomness sources

```mermaid
flowchart TD
    A["OQS_randombytes()"] --> B{"OQS_USE_OPENSSL\ndefined?"}
    B -->|Yes| C1["randombytes_openssl()"]
    B -->|No| C2["randombytes_system()"]
    
    C2 -->|Windows| D1["BCryptGenRandom()"]
    C2 -->|macOS| D2["arc4random_buf()"]
    C2 -->|Linux| D3["getentropy() or\n/dev/urandom"]
    C2 -->|Embedded| D4["randombytes_custom_algorithm()"]
```

Sources: [src/common/rand/rand.c:25-31](). [src/common/rand/rand.c:56-108]()

### System RNG

The system RNG implementation uses platform-specific mechanisms to gather entropy:

| Platform | Implementation | Source |
|----------|---------------|--------|
| Windows | BCryptGenRandom | [src/common/rand/rand.c:58-65]() |
| macOS | arc4random_buf | [src/common/rand/rand.c:67-69]() |
| Linux/Unix with getentropy | getentropy | [src/common/rand/rand.c:77-88]() |
| Other Unix-like systems | /dev/urandom | [src/common/rand/rand.c:90-107]() |
| Embedded systems | User-provided function | [src/common/rand/rand.c:70-75]() |

The system RNG implementation is defined in the `randombytes_system` function, which selects the appropriate platform-specific implementation at runtime.

Sources: [src/common/rand/rand.c:56-108]()

### OpenSSL RNG

When built with OpenSSL support (`OQS_USE_OPENSSL` defined), the library can use OpenSSL's RAND_bytes function through the `randombytes_openssl` implementation. The function follows this process:

1. Checks if the PRNG is properly seeded using `RAND_status()`
2. If not, attempts to seed it with `RAND_poll()`
3. Generates the requested number of random bytes with `RAND_bytes()`
4. Handles errors by checking return values and aborting if randomness cannot be obtained

```mermaid
flowchart TD
    A["randombytes_openssl()"] --> B{"RAND_status()\nPRNG seeded?"}
    B -->|No| C["RAND_poll()\nSeed PRNG"]
    C --> D{"Seeding\nsuccessful?"}
    D -->|No| E["abort()"]
    D -->|Yes| F["RAND_bytes()"]
    B -->|Yes| F
    F --> G{"RAND_bytes()\nsuccess?"}
    G -->|No| E
    G -->|Yes| H["Return random bytes"]
```

Sources: [src/common/rand/rand.c:110-128]()

### NIST DRBG for Testing

For testing purposes, the library includes a deterministic random bit generator based on NIST SP 800-90A CTR_DRBG. This implementation uses AES-256 in CTR mode to generate pseudorandom bytes from a seed, ensuring reproducible test vectors.

```mermaid
flowchart TD
    A["OQS_randombytes_nist_kat_init_256bit()"] --> B["Initialize DRBG_ctx"]
    B --> B1["Set DRBG_ctx.Key (32 bytes)"]
    B --> B2["Set DRBG_ctx.V (16 bytes)"]
    B --> B3["Set DRBG_ctx.reseed_counter = 1"]
    B --> B4["Call AES256_CTR_DRBG_Update()"]
    
    C["OQS_randombytes_nist_kat()"] --> D["Generate Random Bytes"]
    D --> D1["Increment DRBG_ctx.V"]
    D1 --> D2["AES256_ECB(DRBG_ctx.Key, DRBG_ctx.V, block)"]
    D2 --> D3["Copy block to output"]
    D3 --> D4{"More Bytes\nNeeded?"}
    D4 -->|Yes| D1
    D4 -->|No| E["AES256_CTR_DRBG_Update(NULL, DRBG_ctx.Key, DRBG_ctx.V)"]
    E --> F["Increment DRBG_ctx.reseed_counter"]
```

The implementation maintains an internal state in the `DRBG_ctx` static variable of type `OQS_NIST_DRBG_struct` consisting of:
- `Key`: A 32-byte array (256 bits) used as the AES key
- `V`: A 16-byte array used as the input block to AES (and incremented for each block)
- `reseed_counter`: A counter tracking how many requests have been made

The implementation also provides state management functions:
- `OQS_randombytes_nist_kat_get_state()`: Copies the current DRBG state
- `OQS_randombytes_nist_kat_set_state()`: Restores a previously saved DRBG state

Sources: [src/common/rand/rand_nist.c:62-102](). [src/common/rand/rand_nist.c:104-120](). [src/common/rand/rand_nist.h:14-18]()

## Usage and Configuration

### Basic Usage

The primary interface for obtaining random bytes is `OQS_randombytes()`:

```c
void OQS_randombytes(uint8_t *random_array, size_t bytes_to_read);
```

This function fills the provided buffer with the specified number of random bytes using the currently selected RNG implementation. The implementation is stored in a function pointer called `randombytes_implementation` which points to one of the available RNG implementations.

```mermaid
classDiagram
    class RNG_Interface {
        +void (*randombytes_implementation)(uint8_t*, size_t)
        +OQS_randombytes(uint8_t*, size_t)
        +OQS_randombytes_switch_algorithm(const char*)
        +OQS_randombytes_custom_algorithm(void (*)(uint8_t*, size_t))
    }
```

Sources: [src/common/rand/rand.c:52-54]()

### Switching RNG Implementations

The active RNG implementation can be changed at runtime using:

```c
OQS_STATUS OQS_randombytes_switch_algorithm(const char *algorithm);
```

Available algorithm options:
- `OQS_RAND_alg_system`: Use the system-provided RNG (`randombytes_system`)
- `OQS_RAND_alg_openssl`: Use OpenSSL's RNG (`randombytes_openssl`, if available)

The function validates the requested algorithm and updates the `randombytes_implementation` function pointer to point to the selected implementation.

Sources: [src/common/rand/rand.c:32-46]()

### Custom RNG Implementation

Applications can provide their own RNG implementation using:

```c
void OQS_randombytes_custom_algorithm(void (*algorithm_ptr)(uint8_t *, size_t));
```

This function directly sets the `randombytes_implementation` function pointer to the provided implementation. This is particularly useful for embedded platforms that may require a specific RNG implementation, such as in the Zephyr RTOS samples.

Sources: [src/common/rand/rand.c:48-50](). [zephyr/samples/KEMs/src/main.c:24-28](). [zephyr/samples/Signatures/src/main.c:25-29]()

## RNG for Known Answer Tests (KAT)

The library includes a deterministic RNG implementation based on NIST SP 800-90A for generating reproducible test vectors. This is used by the test suite to ensure consistent behavior across platforms.

### Key Components of NIST DRBG Implementation

```mermaid
classDiagram
    class OQS_NIST_DRBG_struct {
        +unsigned char Key[32]
        +unsigned char V[16]
        +int reseed_counter
    }
    
    class NIST_KAT_Functions {
        +OQS_randombytes_nist_kat_init_256bit(const uint8_t*, const uint8_t*)
        +OQS_randombytes_nist_kat(unsigned char*, size_t)
        +OQS_randombytes_nist_kat_get_state(void*)
        +OQS_randombytes_nist_kat_set_state(const void*)
    }
    
    class Internal_Functions {
        -AES256_ECB(unsigned char*, unsigned char*, unsigned char*)
        -AES256_CTR_DRBG_Update(unsigned char*, unsigned char*, unsigned char*)
    }
    
    OQS_NIST_DRBG_struct <-- NIST_KAT_Functions : uses
    NIST_KAT_Functions --> Internal_Functions : calls
```

The implementation includes:

1. A static `DRBG_ctx` variable of type `OQS_NIST_DRBG_struct` that maintains the DRBG state
2. Public functions for initializing, using, and managing the DRBG state
3. Internal helper functions for AES operations and state updates

The AES implementation used by the NIST DRBG can come from either:
- OpenSSL (when `OQS_USE_OPENSSL` is defined)
- Internal AES implementation (otherwise)

This deterministic RNG is specifically used in KAT (Known Answer Tests) for algorithms, ensuring that test vectors are reproducible across different platforms and builds.

Sources: [src/common/rand/rand_nist.c:30-144](). [src/common/rand/rand_nist.h:9-47](). [src/common/rand/rand_nist.c:39-60]()

## Usage in Testing

The NIST DRBG implementation is extensively used in the test suite to generate deterministic inputs for testing cryptographic algorithms:

```mermaid
flowchart TD
    A["KAT Tests"] --> B["OQS_KAT_PRNG_new()"]
    B --> C["OQS_randombytes_nist_kat_init_256bit()"]
    C --> D["Set Seed from Test Vector"]
    D --> E["OQS_KAT_PRNG_seed()"]
    E --> F["OQS_randombytes = OQS_randombytes_nist_kat"]
    F --> G["Generate Deterministic\nTest Inputs"]
    G --> H["Test Algorithm\nImplementation"]
    H --> I["Compare with\nExpected Outputs"]
    J["OQS_KAT_PRNG_free()"] --> K["Restore Original\nRNG Implementation"]
```

The test framework uses the NIST DRBG through a wrapper called `OQS_KAT_PRNG` that:
1. Temporarily replaces the global RNG implementation with the NIST KAT implementation
2. Initializes the RNG with a known seed from test vectors
3. Generates deterministic inputs for cryptographic algorithms
4. Verifies that the outputs match expected values
5. Restores the original RNG implementation when testing is complete

This approach is used in both KEM and signature algorithm tests to ensure reproducible test vectors. For example, in the stateful signature tests (`kat_sig_stfl.c`), the NIST DRBG is used to generate deterministic messages and verify that the signatures match expected values.

Sources: [tests/kat_kem.c:39-55](). [tests/kat_sig.c:639-666](). [tests/kat_sig_stfl.c:152-240]()

## Security Considerations

The security of cryptographic operations in liboqs depends directly on the quality of randomness provided by the RNG subsystem. The library takes several measures to ensure this:

1. The default implementation prioritizes cryptographically secure RNG sources (OpenSSL or system RNG)
2. If randomness cannot be obtained, the library fails rather than continuing with potentially weak randomness
3. For embedded systems, the library requires explicit configuration of a suitable RNG

It's important to note that the NIST DRBG implementation is deterministic and designed for testing purposes only. It should never be used for security-sensitive applications.

Sources: [src/common/rand/rand.c:62-62](). [src/common/rand/rand.c:86-87](). [src/common/rand/rand.c:101-104](). [src/common/rand/rand.c:121-126]()