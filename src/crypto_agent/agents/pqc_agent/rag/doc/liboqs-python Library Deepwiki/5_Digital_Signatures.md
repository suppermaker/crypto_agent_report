# Digital Signatures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/sig.py](examples/sig.py)
- [oqs/oqs.py](oqs/oqs.py)
- [tests/test_sig.py](tests/test_sig.py)

</details>



This page covers the standard digital signature functionality provided by liboqs-python through the `Signature` class. This includes keypair generation, message signing, signature verification, and context string operations for post-quantum signature algorithms.

For stateful signature algorithms (LMS, XMSS families), see [Stateful Signatures](#3.3). For key encapsulation mechanisms, see [Key Encapsulation (KEM)](#3.1).

## Overview

The `Signature` class provides a Python interface to liboqs post-quantum signature algorithms. It wraps the native C `OQS_SIG` structures and provides methods for standard signature operations including keypair generation, message signing, and signature verification.

```mermaid
graph TB
    subgraph "Python API Layer"
        SigClass["Signature Class<br/>(oqs.py:586-852)"]
        GenKeypair["generate_keypair()<br/>(oqs.py:673-691)"]
        Sign["sign()<br/>(oqs.py:697-722)"]
        Verify["verify()<br/>(oqs.py:724-750)"]
        SignCtx["sign_with_ctx_str()<br/>(oqs.py:752-792)"]
        VerifyCtx["verify_with_ctx_str()<br/>(oqs.py:794-839)"]
    end
    
    subgraph "Algorithm Discovery"
        GetEnabled["get_enabled_sig_mechanisms()<br/>(oqs.py:883-885)"]
        GetSupported["get_supported_sig_mechanisms()<br/>(oqs.py:888-890)"]
        IsEnabled["is_sig_enabled()<br/>(oqs.py:860-866)"]
        SupportsCtx["sig_supports_context()<br/>(oqs.py:869-875)"]
    end
    
    subgraph "Native C Library"
        OQS_SIG_new["OQS_SIG_new"]
        OQS_SIG_keypair["OQS_SIG_keypair"] 
        OQS_SIG_sign["OQS_SIG_sign"]
        OQS_SIG_verify["OQS_SIG_verify"]
        OQS_SIG_sign_with_ctx_str["OQS_SIG_sign_with_ctx_str"]
        OQS_SIG_verify_with_ctx_str["OQS_SIG_verify_with_ctx_str"]
    end
    
    SigClass --> GenKeypair
    SigClass --> Sign  
    SigClass --> Verify
    SigClass --> SignCtx
    SigClass --> VerifyCtx
    
    GenKeypair --> OQS_SIG_keypair
    Sign --> OQS_SIG_sign
    Verify --> OQS_SIG_verify
    SignCtx --> OQS_SIG_sign_with_ctx_str
    VerifyCtx --> OQS_SIG_verify_with_ctx_str
    
    GetEnabled --> IsEnabled
    SupportsCtx --> OQS_SIG_supports_ctx_str
```

**Sources:** [oqs/oqs.py:586-890]()

## Signature Class Structure

The `Signature` class is implemented as a ctypes Structure that directly maps to the native OQS_SIG struct. Key attributes include algorithm metadata, key lengths, and security properties.

| Attribute | Type | Description |
|-----------|------|-------------|
| `method_name` | `ct.c_char_p` | Algorithm name as bytes |
| `alg_version` | `ct.c_char_p` | Algorithm version string |
| `claimed_nist_level` | `ct.c_ubyte` | NIST security level (1-5) |
| `euf_cma` | `ct.c_bool` | Existentially unforgeable under chosen message attack |
| `sig_with_ctx_support` | `ct.c_bool` | Support for context string signing |
| `length_public_key` | `ct.c_size_t` | Public key length in bytes |
| `length_secret_key` | `ct.c_size_t` | Secret key length in bytes |
| `length_signature` | `ct.c_size_t` | Signature length in bytes |

The `details` dictionary provides a more accessible Python interface to these attributes:

```python
{
    "name": str,                        # Algorithm name
    "version": str,                     # Algorithm version  
    "claimed_nist_level": int,          # Security level
    "is_euf_cma": bool,                # EUF-CMA security
    "is_suf_cma": bool,                # SUF-CMA security
    "supports_context_signing": bool,   # Context string support
    "length_public_key": int,          # Key/signature lengths
    "length_secret_key": int,
    "length_signature": int
}
```

**Sources:** [oqs/oqs.py:600-654](), [examples/sig.py:25]()

## Basic Signature Operations

### Keypair Generation

The `generate_keypair()` method creates a new public/private key pair and returns the public key. The secret key is stored internally in the `Signature` instance.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Sig as "Signature Instance"
    participant Native as "OQS_SIG_keypair"
    
    App->>Sig: generate_keypair()
    Sig->>Sig: create_string_buffer(length_public_key)
    Sig->>Sig: create_string_buffer(length_secret_key)
    Sig->>Native: OQS_SIG_keypair(sig, public_key, secret_key)
    Native-->>Sig: OQS_SUCCESS/OQS_ERROR
    Sig->>Sig: store secret_key internally
    Sig-->>App: public_key (bytes)
```

The secret key can be exported using `export_secret_key()` for persistence or session resumption.

**Sources:** [oqs/oqs.py:673-691](), [oqs/oqs.py:693-695](), [examples/sig.py:28-34]()

### Message Signing

The `sign(message)` method signs a message and returns the signature bytes. The message is passed as a bytes object.

**Sources:** [oqs/oqs.py:697-722](), [examples/sig.py:37]()

### Signature Verification  

The `verify(message, signature, public_key)` method verifies a signature against a message and public key, returning `True` if valid.

**Sources:** [oqs/oqs.py:724-750](), [examples/sig.py:40]()

## Context String Signing

Some signature algorithms support signing with an additional context string that provides domain separation or additional binding information.

### Context Support Detection

Use `sig_supports_context(alg_name)` to check if an algorithm supports context strings, or check the `sig_with_ctx_support` attribute of a `Signature` instance.

```mermaid
graph LR
    CheckSupport["sig_supports_context(alg_name)"]
    NativeCheck["OQS_SIG_supports_ctx_str"]
    SigInstance["Signature.sig_with_ctx_support"]
    
    CheckSupport --> NativeCheck
    SigInstance --> NativeCheck
    
    NativeCheck --> Result["bool: True/False"]
```

**Sources:** [oqs/oqs.py:869-875](), [oqs/oqs.py:638](), [tests/test_sig.py:47-70]()

### Context String Operations

For algorithms that support context strings:

- `sign_with_ctx_str(message, context)` - Sign with context string
- `verify_with_ctx_str(message, signature, context, public_key)` - Verify with context string

If context string signing is not supported, these methods raise `RuntimeError`.

**Sources:** [oqs/oqs.py:752-792](), [oqs/oqs.py:794-839](), [tests/test_sig.py:38-44]()

## Algorithm Discovery

### Supported vs Enabled Mechanisms

liboqs distinguishes between *supported* algorithms (compiled into the library) and *enabled* algorithms (available at runtime):

| Function | Returns | Description |
|----------|---------|-------------|
| `get_supported_sig_mechanisms()` | `tuple[str, ...]` | All algorithms compiled into liboqs |
| `get_enabled_sig_mechanisms()` | `tuple[str, ...]` | Algorithms available at runtime |
| `is_sig_enabled(alg_name)` | `bool` | Check if specific algorithm is enabled |

```mermaid
graph TB
    Compiled["Compiled Algorithms<br/>get_supported_sig_mechanisms()"]
    Runtime["Runtime Available<br/>get_enabled_sig_mechanisms()"]
    Check["Algorithm Check<br/>is_sig_enabled(alg_name)"]
    
    Compiled --> Runtime
    Runtime --> Check
    
    subgraph "Native Functions"
        OQS_SIG_alg_identifier["OQS_SIG_alg_identifier(i)"]
        OQS_SIG_alg_is_enabled["OQS_SIG_alg_is_enabled(name)"]
        OQS_SIG_alg_count["OQS_SIG_alg_count()"]
    end
    
    Compiled --> OQS_SIG_alg_identifier
    Runtime --> OQS_SIG_alg_is_enabled
    Check --> OQS_SIG_alg_is_enabled
```

**Sources:** [oqs/oqs.py:878-890](), [oqs/oqs.py:860-866](), [oqs/oqs.py:566-568]()

## Error Handling

The signature module defines specific exceptions for different error conditions:

### Algorithm Availability Errors

- `MechanismNotSupportedError` - Algorithm not compiled into liboqs
- `MechanismNotEnabledError` - Algorithm supported but not enabled at runtime

These exceptions are raised during `Signature` instantiation if the requested algorithm is unavailable.

**Sources:** [oqs/oqs.py:307-344](), [oqs/oqs.py:626-630](), [tests/test_sig.py:120-149]()

### Runtime Errors

Standard signature operations raise `RuntimeError` for operational failures:

- Keypair generation failure
- Signing failure  
- Context string operations on unsupported algorithms

**Sources:** [oqs/oqs.py:690](), [oqs/oqs.py:721](), [oqs/oqs.py:763-764]()

## Resource Management

The `Signature` class implements context manager protocol for automatic resource cleanup:

```python
with oqs.Signature(alg_name) as sig:
    public_key = sig.generate_keypair()
    signature = sig.sign(message)
    # Resources automatically freed on exit
```

Manual cleanup is available via the `free()` method, which cleanses the secret key from memory and releases native resources.

**Sources:** [oqs/oqs.py:662-671](), [oqs/oqs.py:841-848](), [examples/sig.py:24]()

## Algorithm Examples

Current post-quantum signature algorithms supported by liboqs include:

- **ML-DSA** (FIPS 204) - ML-DSA-44, ML-DSA-65, ML-DSA-87
- **Dilithium** - Various parameter sets  
- **Falcon** - Falcon-512, Falcon-1024
- **SPHINCS+** - Multiple variants with different security/performance tradeoffs

Algorithm availability depends on the liboqs build configuration and may vary between installations.

**Sources:** [examples/sig.py:23](), [examples/sig.py:15-18]()