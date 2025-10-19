# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/kem.py](examples/kem.py)
- [examples/sig.py](examples/sig.py)
- [oqs/__init__.py](oqs/__init__.py)

</details>



This page provides an overview of practical examples and usage patterns for liboqs-python. The examples demonstrate real-world applications of post-quantum cryptographic operations including key encapsulation, digital signatures, and random number generation.

For detailed API documentation of the classes and functions used in these examples, see [Core API Reference](#3). For installation and initial setup before running examples, see [Getting Started](#2).

## Overview of Available Examples

The liboqs-python repository includes several example files that demonstrate the three main cryptographic primitives:

| Example File | Primary Class | Purpose |
|--------------|---------------|---------|
| `examples/kem.py` | `KeyEncapsulation` | Key exchange using post-quantum KEMs |
| `examples/sig.py` | `Signature` | Digital signing and verification |
| (Additional examples) | `StatefulSignature` | State-managed signature schemes |

Each example follows a consistent pattern of algorithm discovery, object instantiation, cryptographic operations, and result validation.

## Common Example Patterns

### Algorithm Discovery and Version Information

All examples begin by discovering available algorithms and displaying version information:

```mermaid
graph LR
    START["Example Start"] --> VERSION["oqs.oqs_version()"]
    VERSION --> DISCOVERY["get_enabled_*_mechanisms()"]
    DISCOVERY --> SELECTION["Select Algorithm"]
    SELECTION --> OPERATIONS["Cryptographic Operations"]
```

**Example Discovery Pattern**
```mermaid
graph TB
    subgraph "Discovery Functions"
        KEM_DISC["get_enabled_kem_mechanisms()"]
        SIG_DISC["get_enabled_sig_mechanisms()"] 
        STFL_DISC["get_enabled_stateful_sig_mechanisms()"]
    end
    
    subgraph "Version Functions"
        OQS_VER["oqs_version()"]
        PY_VER["oqs_python_version()"]
    end
    
    subgraph "Algorithm Selection"
        KEM_ALG["ML-KEM-512"]
        SIG_ALG["ML-DSA-44"]
        STFL_ALG["LMS variants"]
    end
    
    KEM_DISC --> KEM_ALG
    SIG_DISC --> SIG_ALG
    STFL_DISC --> STFL_ALG
    
    OQS_VER --> KEM_DISC
    PY_VER --> SIG_DISC
```

Sources: [examples/kem.py:13-18](), [examples/sig.py:13-18](), [oqs/__init__.py:19-20]()

### Object Lifecycle and Context Management

Examples use Python context managers (`with` statements) for proper resource management:

```mermaid
graph TD
    CONTEXT_START["with oqs.Class(algorithm)"] --> KEYPAIR["generate_keypair()"]
    KEYPAIR --> OPERATIONS["Cryptographic Operations"]
    OPERATIONS --> CONTEXT_END["Context Exit (cleanup)"]
    
    subgraph "Resource Management"
        AUTO_CLEANUP["Automatic cleanup"]
        EXCEPTION_SAFE["Exception safety"]
    end
    
    CONTEXT_END --> AUTO_CLEANUP
    CONTEXT_END --> EXCEPTION_SAFE
```

Sources: [examples/kem.py:22-23](), [examples/sig.py:24]()

## Example-to-API Mapping

### Key Encapsulation Example Structure

```mermaid
graph TB
    subgraph "examples/kem.py"
        KEM_EXAMPLE["KEM Example"]
        STANDARD_GEN["Standard Generation"]
        SEED_GEN["Seed-based Generation"]
    end
    
    subgraph "oqs.KeyEncapsulation Methods"
        GENERATE["generate_keypair()"]
        GENERATE_SEED["generate_keypair_seed()"]
        ENCAP["encap_secret()"]
        DECAP["decap_secret()"]
        EXPORT["export_secret_key()"]
        DETAILS["details property"]
    end
    
    subgraph "Data Flow"
        PUBLIC_KEY["public_key"]
        CIPHERTEXT["ciphertext"]
        SHARED_SECRET["shared_secret"]
        SEED["64-byte seed"]
    end
    
    STANDARD_GEN --> GENERATE
    SEED_GEN --> GENERATE_SEED
    GENERATE --> PUBLIC_KEY
    GENERATE_SEED --> PUBLIC_KEY
    PUBLIC_KEY --> ENCAP
    ENCAP --> CIPHERTEXT
    ENCAP --> SHARED_SECRET
    CIPHERTEXT --> DECAP
    DECAP --> SHARED_SECRET
    
    KEM_EXAMPLE --> DETAILS
    SEED --> GENERATE_SEED
```

Sources: [examples/kem.py:22-71](), [oqs/__init__.py:4]()

### Signature Example Structure

```mermaid
graph TB
    subgraph "examples/sig.py"
        SIG_EXAMPLE["Signature Example"]
        MESSAGE["message = b'This is the message to sign'"]
    end
    
    subgraph "oqs.Signature Methods"
        SIG_GENERATE["generate_keypair()"]
        SIGN["sign()"]
        VERIFY["verify()"]
        SIG_EXPORT["export_secret_key()"]
        SIG_DETAILS["details property"]
    end
    
    subgraph "Roles and Data"
        SIGNER["signer object"]
        VERIFIER["verifier object"]
        PUBLIC_KEY_SIG["signer_public_key"]
        SIGNATURE["signature"]
        IS_VALID["is_valid boolean"]
    end
    
    SIG_EXAMPLE --> SIGNER
    SIG_EXAMPLE --> VERIFIER
    SIGNER --> SIG_GENERATE
    SIG_GENERATE --> PUBLIC_KEY_SIG
    SIGNER --> SIGN
    MESSAGE --> SIGN
    SIGN --> SIGNATURE
    VERIFIER --> VERIFY
    MESSAGE --> VERIFY
    SIGNATURE --> VERIFY
    PUBLIC_KEY_SIG --> VERIFY
    VERIFY --> IS_VALID
    
    SIG_EXAMPLE --> SIG_DETAILS
```

Sources: [examples/sig.py:20-42](), [oqs/__init__.py:7]()

## Running the Examples

### Prerequisites

Before running examples, ensure liboqs-python is properly installed and the required algorithms are enabled:

| Check Function | Purpose |
|----------------|---------|
| `is_kem_enabled()` | Verify KEM algorithm availability |
| `is_sig_enabled()` | Verify signature algorithm availability |
| `get_enabled_*_mechanisms()` | List all available algorithms |

### Example Execution Flow

```mermaid
graph TD
    PYTHON_ENV["Python Environment"] --> IMPORT["import oqs"]
    IMPORT --> VERSION_CHECK["Version Information"]
    VERSION_CHECK --> ALGORITHM_CHECK["Algorithm Discovery"]
    ALGORITHM_CHECK --> EXAMPLE_LOGIC["Example Logic"]
    
    subgraph "Example Logic Patterns"
        CONTEXT_MGR["Context Manager Setup"]
        KEYPAIR_GEN["Keypair Generation"]
        CRYPTO_OPS["Cryptographic Operations"]
        VALIDATION["Result Validation"]
    end
    
    EXAMPLE_LOGIC --> CONTEXT_MGR
    CONTEXT_MGR --> KEYPAIR_GEN
    KEYPAIR_GEN --> CRYPTO_OPS
    CRYPTO_OPS --> VALIDATION
    
    subgraph "Output and Logging"
        LOGGER_INFO["logger.info() calls"]
        PFORMAT["pformat() for structured output"]
        RESULTS["Operation results"]
    end
    
    VALIDATION --> LOGGER_INFO
    VALIDATION --> RESULTS
    VERSION_CHECK --> PFORMAT
```

Sources: [examples/kem.py:3-11](), [examples/sig.py:3-11]()

## Next Steps

For detailed walkthroughs of specific cryptographic operations:

- **Key Encapsulation**: See [Key Encapsulation Examples](#4.1) for complete KEM workflows including both standard and seed-based key generation
- **Digital Signatures**: See [Signature Examples](#4.2) for signing, verification, and stateful signature examples  
- **Random Number Generation**: See [Random Number Generation Examples](#4.3) for RNG algorithm usage and switching

For understanding the underlying API classes and methods used in these examples, refer to [Core API Reference](#3).

Sources: [examples/kem.py](), [examples/sig.py](), [oqs/__init__.py]()