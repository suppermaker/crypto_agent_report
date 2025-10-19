# Stateful Signatures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [docker/minitest.py](docker/minitest.py)
- [examples/stfl_sig.py](examples/stfl_sig.py)
- [oqs/oqs.py](oqs/oqs.py)
- [tests/test_stfl_sig.py](tests/test_stfl_sig.py)

</details>



## Purpose and Scope

This document covers the `StatefulSignature` class and related functionality for stateful signature algorithms in liboqs-python. Stateful signatures differ from traditional digital signatures in that they maintain internal state and have a limited number of signatures that can be generated from a single key pair before the key becomes unusable.

For traditional digital signatures that can generate unlimited signatures from a single key pair, see [Digital Signatures](#3.2). For key encapsulation mechanisms, see [Key Encapsulation (KEM)](#3.1).

## Overview

Stateful signature algorithms like LMS (Leighton-Micali Signature) and XMSS (eXtended Merkle Signature Scheme) provide post-quantum security but come with the constraint that each secret key can only generate a finite number of signatures. Once this limit is reached, the key must be discarded and a new one generated.

The `StatefulSignature` class in liboqs-python provides a Python interface to these algorithms through the underlying liboqs C library, handling state management and key lifecycle operations.

```mermaid
graph TB
    subgraph "Application Layer"
        APP["User Application"]
    end
    
    subgraph "liboqs-python API"
        STFL["StatefulSignature"]
        DISCOVERY["get_enabled_stateful_sig_mechanisms()"]
        CHECK["is_stateful_sig_enabled()"]
    end
    
    subgraph "State Management"
        SIGS_REM["sigs_remaining()"]
        SIGS_TOT["sigs_total()"]
        EXPORT["export_secret_key()"]
        STORE_CB["_attach_store_cb()"]
    end
    
    subgraph "Core Operations"
        KEYGEN["generate_keypair()"]
        SIGN["sign()"]
        VERIFY["verify()"]
        FREE["free()"]
    end
    
    subgraph "Native Interface"
        NATIVE["OQS_SIG_STFL_*"]
        C_LIB["liboqs C Library"]
    end
    
    APP --> DISCOVERY
    APP --> STFL
    STFL --> SIGS_REM
    STFL --> SIGS_TOT
    STFL --> EXPORT
    STFL --> STORE_CB
    STFL --> KEYGEN
    STFL --> SIGN
    STFL --> VERIFY
    STFL --> FREE
    
    KEYGEN --> NATIVE
    SIGN --> NATIVE
    VERIFY --> NATIVE
    SIGS_REM --> NATIVE
    SIGS_TOT --> NATIVE
    
    NATIVE --> C_LIB
```

Sources: [oqs/oqs.py:944-1158](), [examples/stfl_sig.py:1-45]()

## StatefulSignature Class

The `StatefulSignature` class is implemented as a ctypes Structure that wraps the native OQS_SIG_STFL structs from liboqs. The class provides methods that map directly to C library functions:

| Python Method | C liboqs Function | Purpose |
|---------------|------------------|---------|
| `generate_keypair()` | `OQS_SIG_STFL_keypair` | Generate new key pair |
| `sign()` | `OQS_SIG_STFL_sign` | Sign a message |
| `verify()` | `OQS_SIG_STFL_verify` | Verify a signature |
| `sigs_remaining()` | `OQS_SIG_STFL_sigs_remaining` | Check remaining signatures |
| `sigs_total()` | `OQS_SIG_STFL_sigs_total` | Get total signature capacity |
| `free()` | `OQS_SIG_STFL_free` | Release resources |

The class structure includes these key fields from [oqs/oqs.py:961-975]():

```python
_fields_ = [
    ("oid", ct.c_uint32),
    ("method_name", ct.c_char_p),
    ("alg_version", ct.c_char_p),
    ("euf_cma", ct.c_bool),
    ("suf_cma", ct.c_bool),
    ("length_public_key", ct.c_size_t),
    ("length_secret_key", ct.c_size_t),
    ("length_signature", ct.c_size_t),
    # ... callback pointers
]
```

Sources: [oqs/oqs.py:944-975]()

## Key Lifecycle and State Management

Stateful signature keys follow a specific lifecycle that must be carefully managed to prevent key exhaustion and maintain security:

```mermaid
graph LR
    subgraph "Key States"
        NEW["New Key"]
        ACTIVE["Active Key"]
        DEPLETED["Depleted Key"]
    end
    
    subgraph "Operations"
        GEN["generate_keypair()"]
        SIGN_OP["sign()"]
        CHECK["sigs_remaining()"]
        EXPORT["export_secret_key()"]
        SERIALIZE["Serialization"]
    end
    
    subgraph "State Tracking"
        STORE_CB["_attach_store_cb()"]
        USED_KEYS["_used_keys[]"]
        SECRET_KEY["_secret_key"]
    end
    
    NEW -->|GEN| ACTIVE
    ACTIVE -->|SIGN_OP| ACTIVE
    ACTIVE -->|"sigs_remaining() == 0"| DEPLETED
    ACTIVE -->|CHECK| ACTIVE
    ACTIVE -->|EXPORT| SERIALIZE
    
    SIGN_OP --> STORE_CB
    STORE_CB --> USED_KEYS
    USED_KEYS --> SECRET_KEY
    
    DEPLETED -->|"Must generate new key"| NEW
```

The `StatefulSignature` class includes several mechanisms for state management:

- **Callback Storage**: The `_attach_store_cb()` method sets up a callback to track used key material in `_used_keys`
- **Key Serialization**: Keys can be exported and later loaded using `export_secret_key()` and the constructor's `secret_key` parameter
- **Signature Limits**: `sigs_remaining()` and `sigs_total()` methods provide information about key capacity

Sources: [oqs/oqs.py:1015-1032](), [oqs/oqs.py:1034-1051]()

## Algorithm Support

The system supports two main families of stateful signature algorithms, with discovery functions to determine availability:

| Function | Purpose |
|----------|---------|
| `get_supported_stateful_sig_mechanisms()` | Returns all stateful algorithms supported by liboqs |
| `get_enabled_stateful_sig_mechanisms()` | Returns algorithms enabled in current build |
| `is_stateful_sig_enabled()` | Check if specific algorithm is enabled |

Algorithm families supported include:

- **LMS Family**: Leighton-Micali signatures with various parameter sets
- **XMSS Family**: eXtended Merkle Signature Scheme variants
- **XMSS-MT**: Multi-tree XMSS variants for larger signature capacities

The algorithms must be explicitly enabled during liboqs compilation using CMake flags like those shown in [Dockerfile:11-15]():

```cmake
-DOQS_ENABLE_SIG_STFL_LMS=ON
-DOQS_ENABLE_SIG_STFL_XMSS=ON
-DOQS_HAZARDOUS_EXPERIMENTAL_ENABLE_SIG_STFL_KEY_SIG_GEN=ON
```

Sources: [oqs/oqs.py:897-918](), [oqs/oqs.py:921-942](), [Dockerfile:11-15]()

## Usage Patterns

### Basic Usage

The typical usage pattern involves creating a `StatefulSignature` instance, generating a key pair, signing messages while monitoring remaining signatures, and properly cleaning up:

```python
# From examples/stfl_sig.py
stfl_sigalg = "XMSS-SHA2_10_256"
with StatefulSignature(stfl_sigalg) as signer:
    signer_public_key = signer.generate_keypair()
    signature = signer.sign(message)
    is_valid = signer.verify(message, signature, signer_public_key)
```

### Key Persistence

For applications requiring key persistence across sessions, the key export and loading pattern is used:

```python
# Generate and export key
signer = StatefulSignature(alg_name)
public_key = signer.generate_keypair()
secret_key = signer.export_secret_key()

# Later session: load existing key
signer = StatefulSignature(alg_name, secret_key=secret_key)
```

### Testing and Validation

The test suite in [tests/test_stfl_sig.py]() demonstrates comprehensive validation patterns including correctness testing, error cases, and attribute validation. The `gen_or_load_stateful_signature_key` utility function provides key management for testing scenarios.

Sources: [examples/stfl_sig.py:24-44](), [tests/test_stfl_sig.py:23-31]()

## Important Considerations

### State Tracking and Security

- **One-Time Use**: Each signature operation consumes one from the finite signature count
- **State Synchronization**: The internal state must be carefully maintained and synchronized across application sessions
- **Key Exhaustion**: Applications must monitor `sigs_remaining()` and generate new keys before depletion

### Error Handling

The system provides specific exception types for stateful signature errors:

- `MechanismNotSupportedError`: Algorithm not supported by liboqs
- `MechanismNotEnabledError`: Algorithm supported but not enabled in build

The `_check_alg()` function at [oqs/oqs.py:932-942]() validates algorithm availability and provides filtered error messages for algorithm families.

### Performance and Scalability

- **Key Generation**: More expensive than traditional signatures due to tree construction
- **Signature Size**: Generally larger than traditional signatures
- **Memory Usage**: May require significant memory for large trees (XMSS-MT variants)

### Platform Considerations

Some algorithms may be disabled on certain platforms, as indicated by the `disabled_sig_patterns` handling in [tests/test_stfl_sig.py:17-21]().

Sources: [oqs/oqs.py:932-942](), [oqs/oqs.py:307-344](), [tests/test_stfl_sig.py:17-21]()