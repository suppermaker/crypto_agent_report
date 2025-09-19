# Core API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [oqs/__init__.py](oqs/__init__.py)
- [oqs/oqs.py](oqs/oqs.py)

</details>



This document provides comprehensive documentation of the liboqs-python Core API, covering all primary classes, functions, and interfaces used to interact with post-quantum cryptographic algorithms. The Core API consists of three main cryptographic classes (`KeyEncapsulation`, `Signature`, `StatefulSignature`), algorithm discovery functions, exception handling, and utility functions.

For practical usage examples of these APIs, see [Examples and Tutorials](#4). For installation and setup instructions, see [Getting Started](#2).

## API Architecture Overview

The liboqs-python API is structured around three core cryptographic primitives, each implemented as a Python class that wraps the underlying liboqs C library functionality.

### Core API Structure

```mermaid
graph TB
    subgraph "Public API Interface"
        INIT["oqs/__init__.py<br/>Exported Symbols"]
    end
    
    subgraph "Core Implementation"
        OQS_PY["oqs/oqs.py<br/>Main Implementation"]
        NATIVE["native()<br/>C Library Access"]
    end
    
    subgraph "Cryptographic Classes"
        KEM["KeyEncapsulation<br/>Key Exchange Mechanisms"]
        SIG["Signature<br/>Digital Signatures"]  
        STFL["StatefulSignature<br/>Stateful Signatures"]
    end
    
    subgraph "Support Functions"
        DISCOVERY["Algorithm Discovery<br/>get_*_mechanisms()"]
        EXCEPTIONS["Exception Classes<br/>MechanismNotSupportedError<br/>MechanismNotEnabledError"]
        VERSION["Version Functions<br/>oqs_version()<br/>oqs_python_version()"]
    end
    
    subgraph "liboqs C Library"
        C_LIB["OQS_* Functions<br/>Native Implementation"]
    end
    
    INIT --> OQS_PY
    OQS_PY --> KEM
    OQS_PY --> SIG
    OQS_PY --> STFL
    OQS_PY --> DISCOVERY
    OQS_PY --> EXCEPTIONS
    OQS_PY --> VERSION
    OQS_PY --> NATIVE
    NATIVE --> C_LIB
    
    KEM --> NATIVE
    SIG --> NATIVE
    STFL --> NATIVE
    DISCOVERY --> NATIVE
```

**Sources:** [oqs/__init__.py:1-44](), [oqs/oqs.py:1-50]()

### Class Hierarchy and Relationships

```mermaid
graph TB
    subgraph "ctypes.Structure Base"
        STRUCT["ctypes.Structure<br/>C Structure Wrapper"]
    end
    
    subgraph "Cryptographic Classes"
        KEM_CLASS["KeyEncapsulation<br/>_fields_: method_name, lengths<br/>generate_keypair()<br/>encap_secret()<br/>decap_secret()"]
        SIG_CLASS["Signature<br/>_fields_: method_name, lengths<br/>generate_keypair()<br/>sign()<br/>verify()"]
        STFL_CLASS["StatefulSignature<br/>_fields_: method_name, lengths<br/>generate_keypair()<br/>sign()<br/>verify()<br/>sigs_remaining()"]
    end
    
    subgraph "Exception Hierarchy"
        BASE_EXC["Exception"]
        MECH_NOT_SUP["MechanismNotSupportedError"]
        MECH_NOT_EN["MechanismNotEnabledError"]
    end
    
    subgraph "Native Interface"
        NATIVE_FUNC["native()<br/>Returns: ct.CDLL<br/>Access to liboqs functions"]
    end
    
    STRUCT --> KEM_CLASS
    STRUCT --> SIG_CLASS
    STRUCT --> STFL_CLASS
    
    BASE_EXC --> MECH_NOT_SUP
    MECH_NOT_SUP --> MECH_NOT_EN
    
    KEM_CLASS -.-> NATIVE_FUNC
    SIG_CLASS -.-> NATIVE_FUNC
    STFL_CLASS -.-> NATIVE_FUNC
```

**Sources:** [oqs/oqs.py:346-376](), [oqs/oqs.py:586-616](), [oqs/oqs.py:944-976](), [oqs/oqs.py:307-344]()

## Core Cryptographic Classes

### KeyEncapsulation Class

The `KeyEncapsulation` class provides key encapsulation mechanism (KEM) functionality for secure key exchange in post-quantum cryptography.

#### Class Definition

```python
class KeyEncapsulation(ct.Structure):
    """An OQS KeyEncapsulation wraps native/C liboqs OQS_KEM structs."""
```

#### Key Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `__init__(alg_name, secret_key=None)` | Initialize KEM with algorithm | None |
| `generate_keypair()` | Generate new keypair | `bytes` (public key) |
| `generate_keypair_seed(seed)` | Generate keypair from seed | `bytes` (public key) |
| `encap_secret(public_key)` | Encapsulate shared secret | `tuple[bytes, bytes]` (ciphertext, secret) |
| `decap_secret(ciphertext)` | Decapsulate shared secret | `bytes` (shared secret) |
| `export_secret_key()` | Export secret key | `bytes` |
| `free()` | Release native resources | None |

#### Structure Fields

The class exposes these key properties from the underlying C structure:

- `method_name`: Algorithm name
- `length_public_key`: Public key length in bytes
- `length_secret_key`: Secret key length in bytes  
- `length_ciphertext`: Ciphertext length in bytes
- `length_shared_secret`: Shared secret length in bytes
- `claimed_nist_level`: NIST security level

**Sources:** [oqs/oqs.py:346-551]()

### Signature Class

The `Signature` class provides digital signature functionality for post-quantum signature schemes.

#### Class Definition

```python
class Signature(ct.Structure):
    """An OQS Signature wraps native/C liboqs OQS_SIG structs."""
```

#### Key Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `__init__(alg_name, secret_key=None)` | Initialize signature with algorithm | None |
| `generate_keypair()` | Generate new keypair | `bytes` (public key) |
| `sign(message)` | Sign message | `bytes` (signature) |
| `verify(message, signature, public_key)` | Verify signature | `bool` |
| `sign_with_ctx_str(message, context)` | Sign with context string | `bytes` (signature) |
| `verify_with_ctx_str(message, signature, context, public_key)` | Verify with context | `bool` |
| `export_secret_key()` | Export secret key | `bytes` |
| `free()` | Release native resources | None |

#### Context String Support

Some signature algorithms support signing with context strings. Check support with:

```python
sig_supports_context(alg_name) -> bool
```

**Sources:** [oqs/oqs.py:586-852](), [oqs/oqs.py:869-876]()

### StatefulSignature Class

The `StatefulSignature` class provides stateful signature functionality with limited signature capacity.

#### Class Definition

```python
class StatefulSignature(ct.Structure):
    """An OQS StatefulSignature wraps native/C liboqs OQS_SIG structs."""
```

#### Key Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `__init__(alg_name, secret_key=None)` | Initialize with algorithm | None |
| `generate_keypair()` | Generate new keypair | `bytes` (public key) |
| `sign(message)` | Sign message (updates state) | `bytes` (signature) |
| `verify(message, signature, public_key)` | Verify signature | `bool` |
| `sigs_remaining()` | Get remaining signature count | `int` |
| `sigs_total()` | Get total signature capacity | `int` |
| `export_secret_key()` | Serialize secret key | `bytes` |
| `export_used_keys()` | Get list of used keys | `list[bytes]` |
| `free()` | Release native resources | None |

#### State Management

Stateful signatures maintain internal state that changes with each signature operation:

```mermaid
graph LR
    subgraph "Signature Lifecycle"
        INIT["generate_keypair()<br/>Full Capacity"]
        SIGN1["sign() #1<br/>State Updated"]
        SIGN2["sign() #2<br/>State Updated"]
        SIGNN["sign() #N<br/>State Updated"]
        EXHAUSTED["Capacity Exhausted<br/>No More Signatures"]
    end
    
    INIT --> SIGN1
    SIGN1 --> SIGN2
    SIGN2 --> SIGNN
    SIGNN --> EXHAUSTED
    
    INIT -.-> |"sigs_total()"| CAPACITY["Total Capacity"]
    SIGN1 -.-> |"sigs_remaining()"| REMAINING["Remaining Count"]
    SIGN2 -.-> |"export_used_keys()"| USED["Used Key List"]
```

**Sources:** [oqs/oqs.py:944-1238]()

## Exception Handling

The API defines specific exceptions for algorithm-related errors.

### Exception Classes

```mermaid
graph TB
    BASE["Exception<br/>Python Base Exception"]
    
    subgraph "liboqs-python Exceptions"
        NOT_SUP["MechanismNotSupportedError<br/>Algorithm not supported by OQS"]
        NOT_EN["MechanismNotEnabledError<br/>Algorithm supported but not enabled"]
    end
    
    BASE --> NOT_SUP
    NOT_SUP --> NOT_EN
```

#### MechanismNotSupportedError

Raised when a requested algorithm is not supported by the underlying liboqs library.

```python
class MechanismNotSupportedError(Exception):
    def __init__(self, alg_name: str, supported: Optional[Iterable[str]] = None)
```

#### MechanismNotEnabledError

Raised when a requested algorithm is supported but not enabled in the current liboqs build.

```python
class MechanismNotEnabledError(MechanismNotSupportedError):
    def __init__(self, alg_name: str, enabled: Optional[Iterable[str]] = None)
```

**Sources:** [oqs/oqs.py:307-344]()

## Algorithm Discovery

The API provides functions to discover available cryptographic algorithms at runtime.

### Discovery Functions

| Function | Purpose | Returns |
|----------|---------|---------|
| `get_supported_kem_mechanisms()` | List all supported KEM algorithms | `tuple[str, ...]` |
| `get_enabled_kem_mechanisms()` | List enabled KEM algorithms | `tuple[str, ...]` |
| `get_supported_sig_mechanisms()` | List all supported signature algorithms | `tuple[str, ...]` |
| `get_enabled_sig_mechanisms()` | List enabled signature algorithms | `tuple[str, ...]` |
| `get_supported_stateful_sig_mechanisms()` | List all supported stateful signatures | `tuple[str, ...]` |
| `get_enabled_stateful_sig_mechanisms()` | List enabled stateful signatures | `tuple[str, ...]` |

### Algorithm Status Functions

| Function | Purpose | Returns |
|----------|---------|---------|
| `is_kem_enabled(alg_name)` | Check if KEM algorithm is enabled | `bool` |
| `is_sig_enabled(alg_name)` | Check if signature algorithm is enabled | `bool` |
| `sig_supports_context(alg_name)` | Check if signature supports context strings | `bool` |

### Algorithm Discovery Workflow

```mermaid
graph TB
    subgraph "Algorithm Discovery Process"
        START["Application Startup"]
        GET_SUP["get_supported_*_mechanisms()<br/>Query all algorithms"]
        GET_EN["get_enabled_*_mechanisms()<br/>Filter enabled algorithms"]
        CHECK["is_*_enabled(alg)<br/>Verify specific algorithm"]
        USE["Create Class Instance<br/>KeyEncapsulation(alg)"]
    end
    
    subgraph "Internal Implementation"
        C_COUNT["native().OQS_*_alg_count()"]
        C_ID["native().OQS_*_alg_identifier(i)"]
        C_ENABLED["native().OQS_*_alg_is_enabled(alg)"]
    end
    
    START --> GET_SUP
    GET_SUP --> GET_EN
    GET_EN --> CHECK
    CHECK --> USE
    
    GET_SUP -.-> C_COUNT
    GET_SUP -.-> C_ID
    GET_EN -.-> C_ENABLED
    CHECK -.-> C_ENABLED
```

**Sources:** [oqs/oqs.py:557-578](), [oqs/oqs.py:860-891](), [oqs/oqs.py:897-918]()

## Utility Functions

### Native Library Access

The `native()` function provides direct access to the underlying liboqs C library:

```python
def native() -> ct.CDLL:
    """Handle to native liboqs handler."""
```

This function returns a `ctypes.CDLL` object that can be used to call liboqs functions directly.

### Version Information

| Function | Purpose | Returns |
|----------|---------|---------|
| `oqs_version()` | Get liboqs library version | `str` |
| `oqs_python_version()` | Get liboqs-python wrapper version | `str` or `None` |

### Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `OQS_SUCCESS` | `0` | Successful operation return code |
| `OQS_ERROR` | `-1` | Error operation return code |
| `OQS_VERSION` | Version string | Current liboqs-python version |

**Sources:** [oqs/oqs.py:276-304](), [oqs/oqs.py:60-86](), [oqs/oqs.py:55-57]()

## Context Managers

All cryptographic classes support Python context manager protocol for automatic resource cleanup:

```python
with KeyEncapsulation("ML-KEM-512") as kem:
    public_key = kem.generate_keypair()
    # Resources automatically freed on exit
```

The context manager ensures that `free()` is called automatically, preventing memory leaks from the underlying C library resources.

**Sources:** [oqs/oqs.py:423-432](), [oqs/oqs.py:662-671](), [oqs/oqs.py:1171-1182]()