# Key Encapsulation (KEM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/kem.py](examples/kem.py)
- [oqs/oqs.py](oqs/oqs.py)
- [tests/test_kem.py](tests/test_kem.py)

</details>



This document covers the Key Encapsulation Mechanism (KEM) functionality provided by the `KeyEncapsulation` class in liboqs-python. KEMs are cryptographic primitives used for secure key exchange in post-quantum cryptography scenarios. For information about digital signatures, see [Digital Signatures](#3.2). For stateful signature mechanisms, see [Stateful Signatures](#3.3).

## Overview

Key Encapsulation Mechanisms enable two parties to establish a shared secret key over an insecure channel. The `KeyEncapsulation` class provides a Python interface to the post-quantum KEM algorithms implemented in the underlying liboqs C library.

## KeyEncapsulation Class Architecture

The `KeyEncapsulation` class wraps the native C `OQS_KEM` structures and provides Python-friendly methods for key exchange operations.

```mermaid
graph TB
    subgraph "Python Layer"
        KEM["KeyEncapsulation"]
        INIT["__init__(alg_name, secret_key)"]
        GEN["generate_keypair()"]
        GEN_SEED["generate_keypair_seed(seed)"]
        ENCAP["encap_secret(public_key)"]
        DECAP["decap_secret(ciphertext)"]
        EXPORT["export_secret_key()"]
        FREE["free()"]
    end
    
    subgraph "Native Layer"
        OQS_KEM["OQS_KEM struct"]
        OQS_KEM_NEW["OQS_KEM_new"]
        OQS_KEM_KEYPAIR["OQS_KEM_keypair"]
        OQS_KEM_KEYPAIR_DERAND["OQS_KEM_keypair_derand"]
        OQS_KEM_ENCAPS["OQS_KEM_encaps"]
        OQS_KEM_DECAPS["OQS_KEM_decaps"]
        OQS_KEM_FREE["OQS_KEM_free"]
    end
    
    INIT --> OQS_KEM_NEW
    GEN --> OQS_KEM_KEYPAIR
    GEN_SEED --> OQS_KEM_KEYPAIR_DERAND
    ENCAP --> OQS_KEM_ENCAPS
    DECAP --> OQS_KEM_DECAPS
    FREE --> OQS_KEM_FREE
    
    KEM --> OQS_KEM
```

Sources: [oqs/oqs.py:346-551]()

## Class Structure and Properties

The `KeyEncapsulation` class inherits from `ctypes.Structure` and exposes algorithm properties through both direct attributes and a `details` dictionary.

| Property | Type | Description |
|----------|------|-------------|
| `method_name` | `bytes` | Algorithm identifier |
| `alg_version` | `bytes` | Algorithm version string |
| `claimed_nist_level` | `int` | NIST security level (1-5) |
| `ind_cca` | `bool` | IND-CCA security property |
| `length_public_key` | `int` | Public key size in bytes |
| `length_secret_key` | `int` | Secret key size in bytes |
| `length_ciphertext` | `int` | Ciphertext size in bytes |
| `length_shared_secret` | `int` | Shared secret size in bytes |
| `length_keypair_seed` | `int` | Seed length for deterministic key generation |

Sources: [oqs/oqs.py:361-415]()

## Key Generation Operations

The `KeyEncapsulation` class provides two methods for generating key pairs:

### Standard Key Generation

```mermaid
graph LR
    subgraph "generate_keypair Flow"
        START["generate_keypair()"]
        CREATE_BUFS["create_string_buffer(length_public_key)<br/>create_string_buffer(length_secret_key)"]
        CALL_NATIVE["OQS_KEM_keypair(kem, pk_buf, sk_buf)"]
        CHECK_RV["rv == OQS_SUCCESS?"]
        RETURN_PK["return bytes(public_key)"]
        ERROR["raise RuntimeError"]
    end
    
    START --> CREATE_BUFS
    CREATE_BUFS --> CALL_NATIVE
    CALL_NATIVE --> CHECK_RV
    CHECK_RV -->|Yes| RETURN_PK
    CHECK_RV -->|No| ERROR
```

### Seed-Based Key Generation

```mermaid
graph LR
    subgraph "generate_keypair_seed Flow"
        START_SEED["generate_keypair_seed(seed)"]
        VALIDATE["len(seed) == length_keypair_seed?"]
        CREATE_SEED_BUF["create_string_buffer(seed)"]
        CALL_DERAND["OQS_KEM_keypair_derand(kem, pk, sk, seed)"]
        CHECK_RV_SEED["rv == OQS_SUCCESS?"]
        RETURN_PK_SEED["return bytes(public_key)"]
        ERROR_SEED["raise RuntimeError/ValueError"]
    end
    
    START_SEED --> VALIDATE
    VALIDATE -->|Yes| CREATE_SEED_BUF
    VALIDATE -->|No| ERROR_SEED
    CREATE_SEED_BUF --> CALL_DERAND
    CALL_DERAND --> CHECK_RV_SEED
    CHECK_RV_SEED -->|Yes| RETURN_PK_SEED
    CHECK_RV_SEED -->|No| ERROR_SEED
```

Sources: [oqs/oqs.py:434-483]()

## Encapsulation and Decapsulation

### Encapsulation Process

The `encap_secret` method generates a shared secret and encrypts it using the peer's public key:

```mermaid
graph TD
    subgraph "encap_secret Operation"
        PK_INPUT["public_key: bytes"]
        CREATE_PK_BUF["create_string_buffer(public_key, length_public_key)"]
        CREATE_CT_BUF["create_string_buffer(length_ciphertext)"]
        CREATE_SS_BUF["create_string_buffer(length_shared_secret)"]
        ENCAPS_CALL["OQS_KEM_encaps(kem, ct_buf, ss_buf, pk_buf)"]
        RETURN_TUPLE["return (ciphertext, shared_secret)"]
    end
    
    PK_INPUT --> CREATE_PK_BUF
    CREATE_PK_BUF --> CREATE_CT_BUF
    CREATE_CT_BUF --> CREATE_SS_BUF
    CREATE_SS_BUF --> ENCAPS_CALL
    ENCAPS_CALL --> RETURN_TUPLE
```

### Decapsulation Process

The `decap_secret` method decrypts the ciphertext using the local secret key:

```mermaid
graph TD
    subgraph "decap_secret Operation"
        CT_INPUT["ciphertext: bytes"]
        CREATE_CT_BUF_D["create_string_buffer(ciphertext, length_ciphertext)"]
        CREATE_SS_BUF_D["create_string_buffer(length_shared_secret)"]
        DECAPS_CALL["OQS_KEM_decaps(kem, ss_buf, ct_buf, secret_key)"]
        RETURN_SS["return bytes(shared_secret)"]
    end
    
    CT_INPUT --> CREATE_CT_BUF_D
    CREATE_CT_BUF_D --> CREATE_SS_BUF_D
    CREATE_SS_BUF_D --> DECAPS_CALL
    DECAPS_CALL --> RETURN_SS
```

Sources: [oqs/oqs.py:489-538]()

## Algorithm Discovery and Validation

The module provides functions to discover available KEM algorithms and validate their support status:

| Function | Return Type | Description |
|----------|-------------|-------------|
| `get_supported_kem_mechanisms()` | `tuple[str, ...]` | All algorithms supported by liboqs |
| `get_enabled_kem_mechanisms()` | `tuple[str, ...]` | Algorithms enabled in current build |
| `is_kem_enabled(alg_name)` | `bool` | Check if specific algorithm is enabled |

```mermaid
graph TB
    subgraph "Algorithm Discovery Flow"
        OQS_COUNT["OQS_KEM_alg_count()"]
        GET_IDS["OQS_KEM_alg_identifier(i)"]
        SUPPORTED["_supported_KEMs tuple"]
        CHECK_ENABLED["is_kem_enabled(alg)"]
        ENABLED["_enabled_KEMs tuple"]
        
        PUBLIC_SUPPORTED["get_supported_kem_mechanisms()"]
        PUBLIC_ENABLED["get_enabled_kem_mechanisms()"]
    end
    
    OQS_COUNT --> GET_IDS
    GET_IDS --> SUPPORTED
    SUPPORTED --> CHECK_ENABLED
    CHECK_ENABLED --> ENABLED
    
    SUPPORTED --> PUBLIC_SUPPORTED
    ENABLED --> PUBLIC_ENABLED
```

Sources: [oqs/oqs.py:557-578]()

## Error Handling

The `KeyEncapsulation` class implements comprehensive error handling for various failure scenarios:

### Exception Types

- **`MechanismNotSupportedError`**: Raised when the requested algorithm is not supported by liboqs
- **`MechanismNotEnabledError`**: Raised when the algorithm is supported but not enabled in the current build
- **`RuntimeError`**: Raised for operational failures (key generation, encapsulation, decapsulation)
- **`ValueError`**: Raised for invalid input parameters (incorrect seed length)

### Validation Logic

```mermaid
graph TD
    subgraph "Algorithm Validation in __init__"
        ALG_NAME["alg_name parameter"]
        CHECK_ENABLED_LIST["alg_name in _enabled_KEMs?"]
        CHECK_SUPPORTED_LIST["alg_name in _supported_KEMs?"]
        RAISE_NOT_ENABLED["raise MechanismNotEnabledError"]
        RAISE_NOT_SUPPORTED["raise MechanismNotSupportedError"]
        CREATE_KEM["OQS_KEM_new(alg_name)"]
        SUCCESS["KeyEncapsulation instance created"]
    end
    
    ALG_NAME --> CHECK_ENABLED_LIST
    CHECK_ENABLED_LIST -->|No| CHECK_SUPPORTED_LIST
    CHECK_ENABLED_LIST -->|Yes| CREATE_KEM
    CHECK_SUPPORTED_LIST -->|Yes| RAISE_NOT_ENABLED
    CHECK_SUPPORTED_LIST -->|No| RAISE_NOT_SUPPORTED
    CREATE_KEM --> SUCCESS
```

Sources: [oqs/oqs.py:387-392](), [oqs/oqs.py:307-344]()

## Context Management

The `KeyEncapsulation` class supports Python context management protocols for automatic resource cleanup:

```python
# Automatic resource management
with oqs.KeyEncapsulation("ML-KEM-512") as kem:
    public_key = kem.generate_keypair()
    # ... operations ...
# kem.free() called automatically
```

The `free()` method performs secure memory cleanup by calling `OQS_MEM_cleanse` on the secret key buffer before releasing the native `OQS_KEM` structure.

Sources: [oqs/oqs.py:423-432](), [oqs/oqs.py:540-547]()

## Usage Patterns

### Basic Key Exchange

The typical KEM usage pattern involves two parties establishing a shared secret:

1. **Client**: Generate key pair using `generate_keypair()`
2. **Server**: Encapsulate secret using `encap_secret(public_key)`
3. **Client**: Decapsulate secret using `decap_secret(ciphertext)`
4. **Both**: Use shared secret for symmetric encryption

### Deterministic Key Generation

For scenarios requiring reproducible key generation, use `generate_keypair_seed()` with a fixed seed value. The seed length must match `length_keypair_seed` property.

Sources: [examples/kem.py:21-71](), [tests/test_kem.py:14-34]()