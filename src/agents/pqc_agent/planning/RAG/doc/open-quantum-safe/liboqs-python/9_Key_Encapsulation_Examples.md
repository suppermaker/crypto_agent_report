# Key Encapsulation Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/kem.py](examples/kem.py)

</details>



This page provides practical examples demonstrating how to use Key Encapsulation Mechanisms (KEMs) in liboqs-python. It covers standard and seed-based key generation, the encapsulation/decapsulation workflow, and session resumption patterns.

For detailed API documentation of the `KeyEncapsulation` class, see [Key Encapsulation (KEM)](#3.1). For signature-related examples, see [Signature Examples](#4.2).

## Basic KEM Workflow

Key Encapsulation Mechanisms enable secure key exchange between two parties without requiring prior shared secrets. The typical workflow involves a client generating a keypair, a server encapsulating a secret using the client's public key, and the client decapsulating to recover the shared secret.

### KEM Operation Flow Diagram

```mermaid
sequenceDiagram
    participant Client as "KeyEncapsulation(client)"
    participant Server as "KeyEncapsulation(server)"
    
    Note over Client,Server: Algorithm: ML-KEM-512
    
    Client->>Client: "generate_keypair()"
    Client->>Client: "export_secret_key()" (optional)
    Client->>Server: public_key
    
    Server->>Server: "encap_secret(public_key)"
    Server->>Client: ciphertext, shared_secret_server
    
    Client->>Client: "decap_secret(ciphertext)"
    Client->>Client: shared_secret_client
    
    Note over Client,Server: Verify: shared_secret_client == shared_secret_server
```

Sources: [examples/kem.py:20-44]()

### KeyEncapsulation Class Methods

```mermaid
classDiagram
    class KeyEncapsulation {
        +generate_keypair() bytes
        +generate_keypair_seed(seed) bytes
        +export_secret_key() bytes
        +encap_secret(public_key) tuple
        +decap_secret(ciphertext) bytes
        +details dict
    }
    
    class oqs_module {
        +get_enabled_kem_mechanisms() list
        +get_supported_kem_mechanisms() list
        +is_kem_enabled(alg_name) bool
    }
    
    KeyEncapsulation ..> oqs_module : "algorithm discovery"
```

Sources: [examples/kem.py:17-18](), [examples/kem.py:22-39]()

## Standard Key Generation Example

The most common KEM usage pattern involves generating a random keypair using the default randomness source. The following table shows the key steps:

| Step | Method | Description | Return Value |
|------|--------|-------------|--------------|
| 1 | `KeyEncapsulation(algorithm)` | Initialize KEM instance | Context manager |
| 2 | `generate_keypair()` | Generate random keypair | Public key (bytes) |
| 3 | `encap_secret(public_key)` | Encapsulate shared secret | (ciphertext, shared_secret) |
| 4 | `decap_secret(ciphertext)` | Decapsulate shared secret | Shared secret (bytes) |

The implementation uses the ML-KEM-512 algorithm as demonstrated in [examples/kem.py:21-44]():

```python
kemalg = "ML-KEM-512"
with oqs.KeyEncapsulation(kemalg) as client:
    with oqs.KeyEncapsulation(kemalg) as server:
        # Client generates keypair
        public_key_client = client.generate_keypair()
        
        # Server encapsulates secret
        ciphertext, shared_secret_server = server.encap_secret(public_key_client)
        
        # Client decapsulates secret
        shared_secret_client = client.decap_secret(ciphertext)
```

Sources: [examples/kem.py:21-44]()

## Seed-Based Key Generation

For deterministic key generation or testing scenarios, `generate_keypair_seed()` allows using a specific seed value. The seed must be exactly the length required by the algorithm.

### Seed Requirements

| Algorithm | Seed Length | Example |
|-----------|-------------|---------|
| ML-KEM-512 | 64 bytes | `b"This is a 64-byte seed for key generation" + b"\x00" * 23` |

The seed-based workflow follows the same pattern as standard generation, but with deterministic results:

```mermaid
flowchart TD
    A["seed = 64-byte value"] --> B["client.generate_keypair_seed(seed)"]
    B --> C["public_key_client"]
    C --> D["server.encap_secret(public_key_client)"]
    D --> E["(ciphertext, shared_secret_server)"]
    E --> F["client.decap_secret(ciphertext)"]
    F --> G["shared_secret_client"]
    G --> H["Verify equality"]
```

Sources: [examples/kem.py:46-71]()

## Session Resumption Pattern

KEMs support session resumption through secret key export and restoration. This enables storing key material and recreating the `KeyEncapsulation` instance later.

### Session Management Workflow

```mermaid
stateDiagram-v2
    [*] --> Active: "KeyEncapsulation(algorithm)"
    Active --> Exported: "export_secret_key()"
    Exported --> Stored: "Store secret_key"
    Stored --> Restored: "KeyEncapsulation(algorithm, secret_key)"
    Restored --> Active: "Resume operations"
    Active --> [*]: "Context exit"
```

The pattern demonstrated in [examples/kem.py:28-34]() shows:

```python
# Export secret key for storage
secret_key_client = client.export_secret_key()

# Later: restore from stored key
client = oqs.KeyEncapsulation(kemalg, secret_key_client)
```

Sources: [examples/kem.py:28-34](), [examples/kem.py:56-60]()

## Algorithm Discovery

Before using a KEM algorithm, verify its availability using the discovery functions:

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `get_enabled_kem_mechanisms()` | List runtime-enabled algorithms | `list[str]` |
| `get_supported_kem_mechanisms()` | List compile-time supported algorithms | `list[str]` |
| `is_kem_enabled(algorithm)` | Check specific algorithm availability | `bool` |

The example demonstrates discovery usage in [examples/kem.py:15-18]():

```python
logger.info(
    "Enabled KEM mechanisms:\n%s",
    pformat(oqs.get_enabled_kem_mechanisms(), compact=True),
)
```

Sources: [examples/kem.py:15-18]()

## Algorithm Details and Debugging

The `KeyEncapsulation.details` property provides algorithm-specific information useful for debugging and parameter verification:

```python
with oqs.KeyEncapsulation(kemalg) as client:
    logger.info("Key encapsulation details:\n%s", pformat(client.details))
```

This includes algorithm parameters, key sizes, and implementation details.

Sources: [examples/kem.py:24](), [examples/kem.py:51]()

## Key Implementation Notes

- Always use context managers (`with` statements) for proper resource cleanup
- Verify shared secrets match on both sides before using them
- Use seed-based generation only for testing or specific deterministic requirements
- Store exported secret keys securely when implementing session resumption
- Check algorithm availability before instantiating `KeyEncapsulation` objects

Sources: [examples/kem.py:1-72]()