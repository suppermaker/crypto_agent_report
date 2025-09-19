# Signature Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [examples/sig.py](examples/sig.py)
- [examples/stfl_sig.py](examples/stfl_sig.py)

</details>



This page provides practical examples demonstrating how to use liboqs-python for digital signature operations. It covers both standard signatures using the `Signature` class and stateful signatures using the `StatefulSignature` class, including key generation, signing, and verification workflows.

For detailed API reference documentation, see [Digital Signatures](#3.2) and [Stateful Signatures](#3.3). For Key Encapsulation examples, see [Key Encapsulation Examples](#4.1).

## Standard Digital Signature Workflow

Standard digital signatures in liboqs-python use the `oqs.Signature` class, which provides stateless signature operations suitable for most use cases. The following example demonstrates a complete signature workflow using the ML-DSA-44 algorithm.

### Basic Signature Operations

The standard signature workflow involves three main steps: key generation, signing, and verification. The example in [examples/sig.py:23-42]() demonstrates this pattern:

```mermaid
flowchart TD
    A["Application"] --> B["oqs.Signature('ML-DSA-44')"]
    B --> C["signer.generate_keypair()"]
    C --> D["signer_public_key"]
    C --> E["private_key (internal)"]
    E --> F["signer.sign(message)"]
    F --> G["signature"]
    D --> H["verifier.verify(message, signature, public_key)"]
    G --> H
    H --> I["boolean result"]
```

**Standard Signature Workflow**

The implementation shown in [examples/sig.py:24-42]() creates two `Signature` instances using context managers, generates a keypair, signs a message, and verifies the signature. The `generate_keypair()` method returns the public key while keeping the private key internal to the signer instance.

### Key Export and Session Resumption

For applications requiring key persistence, the `export_secret_key()` method allows extraction of the private key for later use:

As demonstrated in [examples/sig.py:29-34](), the private key can be exported and used to recreate the signer in a subsequent session. This enables persistent signature operations across application restarts.

Sources: [examples/sig.py:1-43]()

## Stateful Digital Signature Workflow

Stateful signatures use the `StatefulSignature` class and maintain internal state that changes with each signature operation. These signatures have a limited number of signatures per keypair and require careful state management.

### Stateful Signature Operations

The stateful signature workflow follows the same basic pattern as standard signatures but with additional state considerations:

```mermaid
flowchart TD
    A["Application"] --> B["StatefulSignature('XMSS-SHA2_10_256')"]
    B --> C["signer.generate_keypair()"]
    C --> D["signer_public_key"]
    C --> E["private_key with state"]
    E --> F["signer.sign(message)"]
    F --> G["signature + state update"]
    F --> H["sigs_remaining decrements"]
    D --> I["verifier.verify(message, signature, public_key)"]
    G --> I
    I --> J["boolean result"]
    
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
```

**Stateful Signature Workflow with State Management**

The example in [examples/stfl_sig.py:24-44]() shows stateful signature usage with the XMSS-SHA2_10_256 algorithm. Unlike standard signatures, each signing operation modifies the internal state and reduces the number of remaining signatures.

### Key Differences from Standard Signatures

| Feature | Standard Signatures | Stateful Signatures |
|---------|-------------------|-------------------|
| Class | `oqs.Signature` | `StatefulSignature` |
| State Management | Stateless | Stateful |
| Signature Limit | Unlimited | Limited per keypair |
| Algorithm Examples | ML-DSA-44, Dilithium | XMSS, LMS variants |
| State Tracking | Not required | `sigs_remaining` tracking |

Sources: [examples/stfl_sig.py:1-45]()

## Algorithm Discovery and Selection

Both signature types provide mechanisms to discover available algorithms at runtime:

```mermaid
graph LR
    A["Application"] --> B["oqs.get_enabled_sig_mechanisms()"]
    A --> C["oqs.get_enabled_stateful_sig_mechanisms()"]
    B --> D["['ML-DSA-44', 'ML-DSA-65', ...]"]
    C --> E["['XMSS-SHA2_10_256', 'LMS-SHA256-M32-H10', ...]"]
    D --> F["oqs.Signature(algorithm)"]
    E --> G["StatefulSignature(algorithm)"]
```

**Algorithm Discovery and Instantiation**

The discovery functions shown in [examples/sig.py:16-18]() and [examples/stfl_sig.py:16-19]() return lists of available algorithms. Applications should check algorithm availability before instantiation to handle environments where specific algorithms may not be compiled or enabled.

### Error Handling

When an algorithm is not available, the constructors will raise appropriate exceptions. The discovery functions help prevent runtime errors by checking availability beforehand.

Sources: [examples/sig.py:16-18](), [examples/stfl_sig.py:16-19]()

## Code Entity Relationships

The following diagram shows how the main code entities interact in signature operations:

```mermaid
classDiagram
    class oqs {
        +get_enabled_sig_mechanisms()
        +get_enabled_stateful_sig_mechanisms()
        +oqs_version()
        +oqs_python_version()
    }
    
    class Signature {
        +generate_keypair() bytes
        +sign(message) bytes
        +verify(message, signature, public_key) bool
        +export_secret_key() bytes
        +details dict
    }
    
    class StatefulSignature {
        +generate_keypair() bytes
        +sign(message) bytes
        +verify(message, signature, public_key) bool
        +export_secret_key() bytes
        +sigs_remaining int
        +details dict
    }
    
    oqs --> Signature : creates
    oqs --> StatefulSignature : creates
    Signature --> Signature : verifier instance
    StatefulSignature --> StatefulSignature : verifier instance
```

**Core Signature Classes and Their Relationships**

This diagram illustrates the key classes and methods used in signature operations. Both `Signature` and `StatefulSignature` provide similar interfaces but with different underlying behavior regarding state management.

The examples demonstrate the typical pattern of creating separate instances for signing and verification, though a single instance can perform both operations when appropriate.

Sources: [examples/sig.py:1-43](), [examples/stfl_sig.py:1-45]()