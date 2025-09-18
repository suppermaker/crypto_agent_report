# Random Number Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rand.py](examples/rand.py)
- [oqs/rand.py](oqs/rand.py)

</details>



This document covers the random number generation capabilities provided by liboqs-python, including the core functions for generating cryptographically secure random bytes and switching between different random number generation algorithms.

For examples of using random number generation in practice, see [Random Number Generation Examples](#4.3). For information about the cryptographic algorithms that use these random bytes, see [Key Encapsulation (KEM)](#3.1), [Digital Signatures](#3.2), and [Stateful Signatures](#3.3).

## Overview

The `oqs.rand` module provides Python bindings to the liboqs random number generation functionality defined in `<oqs/rand.h>`. This module enables generation of cryptographically secure random bytes using different underlying algorithms and allows runtime switching between available random number generators.

The module consists of two primary functions that interface directly with the liboqs C library:

| Function | Purpose | C Library Function |
|----------|---------|-------------------|
| `randombytes` | Generate random bytes | `OQS_randombytes` |
| `randombytes_switch_algorithm` | Switch RNG algorithm | `OQS_randombytes_switch_algorithm` |

Sources: [oqs/rand.py:1-43]()

## Function Call Architecture

```mermaid
graph TD
    subgraph "Python Application Layer"
        APP["Application Code"]
    end
    
    subgraph "oqs.rand Module"
        RB["randombytes(bytes_to_read)"]
        RSA["randombytes_switch_algorithm(alg_name)"]
    end
    
    subgraph "ctypes Interface"
        CTB["ct.create_string_buffer()"]
        CTS["ct.c_size_t()"]
    end
    
    subgraph "oqs.native() C Bindings"
        OQSRB["OQS_randombytes()"]
        OQSRSA["OQS_randombytes_switch_algorithm()"]
    end
    
    subgraph "liboqs C Library"
        CRAND["Random Number Generation"]
        ALGOS["Algorithm Implementations"]
    end
    
    APP --> RB
    APP --> RSA
    
    RB --> CTB
    RB --> CTS
    RB --> OQSRB
    
    RSA --> CTB
    RSA --> OQSRSA
    
    OQSRB --> CRAND
    OQSRSA --> ALGOS
    
    CRAND --> ALGOS
```

Sources: [oqs/rand.py:15-42]()

## Core Functions

### randombytes Function

The `randombytes` function generates cryptographically secure random bytes using the currently selected algorithm. It accepts an integer parameter specifying the number of bytes to generate and returns a `bytes` object.

**Function signature:** `randombytes(bytes_to_read: int) -> bytes`

**Implementation details:**
- Creates a C string buffer using `ctypes.create_string_buffer`
- Calls `OQS_randombytes` from the native library
- Converts the result to Python `bytes`
- Uses the currently active RNG algorithm (default is "system")

Sources: [oqs/rand.py:15-25]()

### randombytes_switch_algorithm Function

The `randombytes_switch_algorithm` function changes the underlying random number generation algorithm used by subsequent calls to `randombytes`.

**Function signature:** `randombytes_switch_algorithm(alg_name: str) -> None`

**Implementation details:**
- Encodes the algorithm name to bytes for C library compatibility
- Calls `OQS_randombytes_switch_algorithm` from the native library
- Raises `RuntimeError` if the algorithm switch fails
- Checks return value against `oqs.OQS_SUCCESS`

Sources: [oqs/rand.py:28-42]()

## Supported Algorithms

The liboqs-python random number generation supports the following algorithms:

| Algorithm | Description | Platform Support |
|-----------|-------------|------------------|
| `"system"` | System default RNG (default) | All platforms |
| `"OpenSSL"` | OpenSSL-based RNG | Unix/Linux/macOS only |

**Platform limitations:**
- Windows systems do not support the `"OpenSSL"` algorithm
- The `"system"` algorithm is available on all platforms and serves as the default

Sources: [oqs/rand.py:33-34](), [examples/rand.py:23-29]()

## Algorithm Selection Flow

```mermaid
graph TD
    subgraph "Algorithm Selection Process"
        START["Application Startup"]
        DEFAULT["Default: system algorithm"]
        SWITCH["Call randombytes_switch_algorithm()"]
        CHECK{"Platform Check"}
        WINDOWS["Windows Platform"]
        UNIX["Unix/Linux/macOS"]
        SYSTEMONLY["Only system available"]
        BOTH["system and OpenSSL available"]
        SUCCESS["Algorithm switched"]
        ERROR["RuntimeError raised"]
        GENERATE["Generate random bytes"]
    end
    
    START --> DEFAULT
    DEFAULT --> SWITCH
    SWITCH --> CHECK
    
    CHECK --> WINDOWS
    CHECK --> UNIX
    
    WINDOWS --> SYSTEMONLY
    UNIX --> BOTH
    
    SYSTEMONLY --> SUCCESS
    BOTH --> SUCCESS
    SWITCH --> ERROR
    
    SUCCESS --> GENERATE
    DEFAULT --> GENERATE
```

Sources: [oqs/rand.py:35-42](), [examples/rand.py:24-29]()

## Usage Patterns

### Basic Random Byte Generation

The most common usage pattern involves generating random bytes with the default system algorithm:

```python
import oqs.rand as oqsrand
random_data = oqsrand.randombytes(32)  # Generate 32 random bytes
```

### Algorithm Switching

Applications can switch between available algorithms at runtime:

```python
import oqs.rand as oqsrand

# Use system algorithm (default)
oqsrand.randombytes_switch_algorithm("system")
system_random = oqsrand.randombytes(32)

# Switch to OpenSSL (if available)
try:
    oqsrand.randombytes_switch_algorithm("OpenSSL")
    openssl_random = oqsrand.randombytes(32)
except RuntimeError:
    print("OpenSSL algorithm not available")
```

Sources: [examples/rand.py:17-29]()

## Integration with Cryptographic Operations

The random number generation module integrates with other liboqs-python components by providing the underlying entropy source for cryptographic operations:

```mermaid
graph TD
    subgraph "Random Number Generation"
        RANDMOD["oqs.rand module"]
        SYSTEM["system algorithm"]
        OPENSSL["OpenSSL algorithm"]
    end
    
    subgraph "Cryptographic Operations"
        KEM["KeyEncapsulation"]
        SIG["Signature"]
        STFL["StatefulSignature"]
    end
    
    subgraph "Key Generation Operations"
        KEMGEN["generate_keypair()"]
        SIGGEN["generate_keypair()"]
        STFLGEN["generate_keypair()"]
        SEEDGEN["generate_keypair_seed()"]
    end
    
    RANDMOD --> SYSTEM
    RANDMOD --> OPENSSL
    
    SYSTEM --> KEMGEN
    SYSTEM --> SIGGEN
    SYSTEM --> STFLGEN
    SYSTEM --> SEEDGEN
    
    OPENSSL --> KEMGEN
    OPENSSL --> SIGGEN
    OPENSSL --> STFLGEN
    OPENSSL --> SEEDGEN
    
    KEMGEN --> KEM
    SIGGEN --> SIG
    STFLGEN --> STFL
    SEEDGEN --> KEM
    SEEDGEN --> SIG
```

Sources: [oqs/rand.py:1-43]()

## Error Handling

The random number generation module handles errors through the following mechanisms:

| Error Condition | Exception Type | Cause |
|----------------|---------------|-------|
| Algorithm switch failure | `RuntimeError` | Invalid algorithm name or platform limitation |
| Memory allocation failure | System exception | Insufficient memory for buffer creation |

**Error handling implementation:**
- `randombytes_switch_algorithm` checks the return value from `OQS_randombytes_switch_algorithm`
- Compares against `oqs.OQS_SUCCESS` constant
- Raises `RuntimeError` with descriptive message on failure

Sources: [oqs/rand.py:35-42]()

## Module Dependencies

The `oqs.rand` module has the following dependencies:

```mermaid
graph TD
    subgraph "Python Standard Library"
        CTYPES["ctypes module"]
    end
    
    subgraph "liboqs-python Core"
        OQS["oqs module"]
        NATIVE["oqs.native()"]
        CONSTANTS["oqs.OQS_SUCCESS"]
    end
    
    subgraph "External Dependencies"
        LIBOQS["liboqs C library"]
        RANDH["oqs/rand.h"]
    end
    
    CTYPES --> OQS
    OQS --> NATIVE
    OQS --> CONSTANTS
    
    NATIVE --> LIBOQS
    LIBOQS --> RANDH
```

Sources: [oqs/rand.py:10-12]()