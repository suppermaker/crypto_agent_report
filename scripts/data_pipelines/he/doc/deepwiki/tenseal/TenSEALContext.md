# TenSEALContext

> **Relevant source files**
> * [tenseal/__init__.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py)
> * [tenseal/cpp/context/tensealcontext.cpp](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/context/tensealcontext.cpp)
> * [tenseal/cpp/context/tensealcontext.h](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/context/tensealcontext.h)
> * [tenseal/proto/tensors.proto](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/proto/tensors.proto)
> * [tenseal/tensors/__init__.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/tensors/__init__.py)
> * [tests/cpp/tensealcontext_test.cpp](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/cpp/tensealcontext_test.cpp)
> * [tests/python/tenseal/test_enc_dec.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/test_enc_dec.py)
> * [tutorials/Tutorial 0 - Getting Started.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb)
> * [tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb)
> * [tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb)
> * [tutorials/Tutorial 3 - Benchmarks.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 3 - Benchmarks.ipynb)
> * [tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb)
> * [tutorials/assets/he-black-box.png](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/assets/he-black-box.png)
> * [tutorials/data/framingham.csv](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/data/framingham.csv)

TenSEALContext is the core component of TenSEAL that manages encryption parameters and keys for homomorphic encryption operations. It serves as a bridge between the high-level tensor operations and the underlying Microsoft SEAL library, providing a framework for secure computations on encrypted data.

For information about specific encrypted tensor types, see [Encrypted Vectors](/OpenMined/TenSEAL/3.2-encrypted-vectors) and [Encrypted Tensors](/OpenMined/TenSEAL/3.3-encrypted-tensors).

## Overview

TenSEALContext acts as a central repository for all parameters and keys required for homomorphic encryption operations. It encapsulates both Microsoft SEAL's components and TenSEAL-specific functionality, providing a unified interface for working with encrypted tensors.

```mermaid
flowchart TD

subgraph Microsoft_SEAL ["Microsoft SEAL"]
end

subgraph Encryption_Keys ["Encryption Keys"]
end

subgraph TenSEALContext ["TenSEALContext"]
end

EncParams["Encryption Parameters"]
Keys["Keys (Secret, Public, Relin, Galois)"]
Evaluator["Evaluator"]
Encoder["Encoder Factory"]
AutoFlags["Auto Flags"]
GlobalScale["Global Scale (CKKS)"]
Dispatcher["Thread Pool Dispatcher"]
SecretKey["Secret Key"]
PublicKey["Public Key (Asymmetric)"]
RelinKeys["Relinearization Keys"]
GaloisKeys["Galois Keys"]
SEALContext["SEAL Context"]
SEALEncryptor["SEAL Encryptor"]
SEALDecryptor["SEAL Decryptor"]
SEALEvaluator["SEAL Evaluator"]

    EncParams --> SEALContext
    Keys --> SecretKey
    Keys --> PublicKey
    Keys --> RelinKeys
    Keys --> GaloisKeys
    Evaluator --> SEALEvaluator
    SecretKey --> SEALDecryptor
    PublicKey --> SEALEncryptor
    SecretKey --> SEALEncryptor
```

Sources: [tenseal/cpp/context/tensealcontext.h](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/context/tensealcontext.h)

 [tenseal/cpp/context/tensealcontext.cpp](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/context/tensealcontext.cpp)

## Creating a TenSEALContext

TenSEALContext can be created using static factory methods. The primary method is the `Create` function, which accepts parameters specific to the chosen encryption scheme.

```mermaid
flowchart TD

subgraph Encryption_Schemes ["Encryption Schemes"]
end

subgraph Context_Creation_Methods ["Context Creation Methods"]
end

Create1["Create(scheme, poly_mod_degree, plain_modulus, coeff_mod_bit_sizes, enc_type)"]
Create2["Create(serialized_string)"]
Create3["Create(proto_buffer)"]
BFV["BFV(Integers)"]
CKKS["CKKS(Real Numbers)"]
TenSEALContext["TenSEALContext Instance"]

    Create1 --> BFV
    Create1 --> CKKS
    Create2 --> TenSEALContext
    Create3 --> TenSEALContext
    BFV --> TenSEALContext
    CKKS --> TenSEALContext
```

### Python Interface

The Python API simplifies context creation through the `context` function:

```
# Create a context for BFV (integer operations)
context = ts.context(ts.SCHEME_TYPE.BFV, 
                    poly_modulus_degree=4096, 
                    plain_modulus=1032193)

# Create a context for CKKS (real number operations)
context = ts.context(ts.SCHEME_TYPE.CKKS, 
                    poly_modulus_degree=8192, 
                    coeff_mod_bit_sizes=[60, 40, 40, 60])
context.global_scale = 2**40
context.generate_galois_keys()
```

Sources: [tenseal/__init__.py L63-L65](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L63-L65)

 [tutorials/Tutorial 0 - Getting Started.ipynb

81-82](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L81-L82)

## Key Parameters

TenSEALContext requires several parameters that determine the capabilities, performance, and security of the homomorphic encryption system:

| Parameter | Description | BFV | CKKS |
| --- | --- | --- | --- |
| Polynomial Modulus Degree | Size of polynomial ring (powers of 2: 1024, 2048, 4096, 8192, etc). Larger values enable more operations but decrease performance. | ✓ | ✓ |
| Plain Modulus | Integer modulus for plaintexts in BFV scheme. | ✓ | ✗ |
| Coefficient Modulus Bit Sizes | Bit sizes for the coefficient modulus primes. Determines the level of the scheme (number of multiplications supported). | ✓ | ✓ |
| Global Scale | Scaling factor used in CKKS for maintaining precision in approximate arithmetic. | ✗ | ✓ |
| Encryption Type | Symmetric or asymmetric encryption. | ✓ | ✓ |

Sources: [tenseal/cpp/context/tensealcontext.h L51-L55](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/context/tensealcontext.h#L51-L55)

 [tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb

76-91](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb#L76-L91)

## Key Management

TenSEALContext manages several types of keys that serve different purposes in homomorphic encryption:

```mermaid
classDiagram
    class TenSEALContext {
        +secret_key()
        +public_key()
        +relin_keys()
        +galois_keys()
        +generate_galois_keys()
        +generate_relin_keys()
        +make_context_public()
        +is_public()
        +is_private()
        +has_galois_key()
        +has_relin_keys()
        +has_secret_key()
        +has_public_key()
    }
    class Keys {
        SecretKey
        PublicKey
        RelinKeys
        GaloisKeys
    }
    TenSEALContext -- Keys : manages
```

### Key Types

1. **Secret Key**: Required for decryption. In symmetric encryption, it's also used for encryption.
2. **Public Key**: Used for encryption in asymmetric encryption mode.
3. **Relinearization Keys**: Used to reduce ciphertext size after multiplication operations.
4. **Galois Keys**: Required for operations like rotations, dot products, and other advanced operations.

### Public/Private Context

A TenSEALContext can be either private (containing the secret key) or public (without the secret key):

* A private context can perform both encryption and decryption.
* A public context can only perform encryption (in asymmetric mode) and homomorphic operations.

You can make a private context public by calling `make_context_public()`, which removes the secret key but optionally generates Galois and relinearization keys first.

Sources: [tenseal/cpp/context/tensealcontext.h L86-L101](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/context/tensealcontext.h#L86-L101)

 [tenseal/cpp/context/tensealcontext.cpp L227-L343](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/context/tensealcontext.cpp#L227-L343)

 [tutorials/Tutorial 0 - Getting Started.ipynb

112-122](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L112-L122)

## Automatic Operations

TenSEALContext provides automatic management of operations that would otherwise require manual handling. These can be toggled on or off:

| Auto Flag | Description | Default |
| --- | --- | --- |
| `auto_relin` | Performs automatic relinearization after multiplication | Enabled |
| `auto_rescale` | Performs automatic rescaling after multiplication (CKKS only) | Enabled |
| `auto_mod_switch` | Performs automatic modulus switching | Enabled |

Example of checking and modifying auto flags:

```
# Check auto flags
print(f"Automatic relinearization is: {('on' if context.auto_relin else 'off')}")
print(f"Automatic rescaling is: {('on' if context.auto_rescale else 'off')}")
print(f"Automatic modulus switching is: {('on' if context.auto_mod_switch else 'off')}")

# Disable auto relinearization
context.auto_relin = False
```

Sources: [tenseal/cpp/context/tensealcontext.h L209-L218](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/context/tensealcontext.h#L209-L218)

 [tenseal/cpp/context/tensealcontext.cpp L368-L402](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/context/tensealcontext.cpp#L368-L402)

 [tutorials/Tutorial 0 - Getting Started.ipynb

341-355](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L341-L355)

## Global Scale (CKKS)

For the CKKS scheme, which operates on real numbers, the global scale is an important parameter that affects precision:

```
# Set the global scale
context.global_scale = 2**40

# Get the global scale
scale = context.global_scale
```

The global scale determines the precision of the fractional part in approximate arithmetic operations and is set as a power of 2 (typically 2^20 to 2^60).

Sources: [tenseal/cpp/context/tensealcontext.h L195-L204](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/context/tensealcontext.h#L195-L204)

 [tutorials/Tutorial 0 - Getting Started.ipynb

382-390](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L382-L390)

## Encryption and Decryption

TenSEALContext provides methods for encryption and decryption of data:

```mermaid
sequenceDiagram
  participant App
  participant Context
  participant Enc
  participant Dec
  participant PT
  participant CT

  App->Context: Create context
  App->PT: Create plaintext
  App->Context: encrypt(plaintext)
  Context->Enc: Call encryptor
  Enc->CT: Create ciphertext
  CT-->App: Return ciphertext
  App->Context: decrypt(ciphertext)
  Context->Dec: Call decryptor
  Dec->PT: Decrypt to plaintext
  PT-->App: Return plaintext
```

Low-level encryption and decryption methods include:

```
void encrypt(const Plaintext& plain, Ciphertext& destination) const;
void encrypt_zero(Ciphertext& destination) const;
void encrypt_zero(parms_id_type parms_id, Ciphertext& destination) const;
void decrypt(const Ciphertext& encrypted, Plaintext& destination) const;
void decrypt(const SecretKey& sk, const Ciphertext& encrypted, Plaintext& destination) const;
```

Higher-level encryption and decryption is typically done through encrypted tensor classes (BFVVector, CKKSVector, etc.) that use TenSEALContext internally.

Sources: [tenseal/cpp/context/tensealcontext.h L159-L169](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/context/tensealcontext.h#L159-L169)

 [tenseal/cpp/context/tensealcontext.cpp L176-L219](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/context/tensealcontext.cpp#L176-L219)

 [tests/python/tenseal/test_enc_dec.py L22-L116](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/test_enc_dec.py#L22-L116)

## Serialization

TenSEALContext supports serialization and deserialization, allowing contexts to be saved and loaded:

```
# Serialize a context
serialized_ctx = context.save(save_public_key=True, 
                             save_secret_key=True,
                             save_galois_keys=True, 
                             save_relin_keys=True)

# Deserialize a context
loaded_ctx = ts.context_from(serialized_ctx)
```

The serialization API allows selective saving of keys, which is useful for creating public versions of contexts for secure sharing.

The serialization format is based on Protocol Buffers, as defined in `tensealcontext.proto`.

Sources: [tenseal/cpp/context/tensealcontext.h L227-L240](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/context/tensealcontext.h#L227-L240)

 [tenseal/cpp/context/tensealcontext.cpp L491-L626](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/context/tensealcontext.cpp#L491-L626)

 [tenseal/__init__.py L68-L71](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L68-L71)

## Thread Pool Dispatcher

TenSEALContext includes a thread pool dispatcher for parallel computation:

```
shared_ptr<sync::ThreadPool> dispatcher() const { return _dispatcher; }
size_t dispatcher_size() const { return _threads; }
```

The dispatcher is created during context initialization and can be used by operations that support parallelization.

Sources: [tenseal/cpp/context/tensealcontext.h L253-L254](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/context/tensealcontext.h#L253-L254)

 [tenseal/cpp/context/tensealcontext.cpp L32-L37](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/context/tensealcontext.cpp#L32-L37)

## Homomorphic Encryption Workflow

TenSEALContext is central to the homomorphic encryption workflow in TenSEAL:

```mermaid
flowchart TD

subgraph Context_Operations ["Context Operations"]
end

subgraph TenSEAL_Workflow ["TenSEAL Workflow"]
end

A["Create TenSEALContext"]
B["Set Parameters"]
C["Generate Keys"]
D["Create Encrypted Tensors"]
E["Perform Operations"]
F["Decrypt Results"]
B1["Set global_scale (CKKS)"]
B2["Set auto flags"]
C1["Generate Galois keys"]
C2["Generate Relin keys"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    B --> B1
    B --> B2
    C --> C1
    C --> C2
```

1. **Create Context**: Initialize with scheme type and encryption parameters
2. **Set Parameters**: Configure global scale, auto flags, etc.
3. **Generate Keys**: Create necessary keys (Galois, relinearization)
4. **Create Encrypted Tensors**: Use context to encrypt tensors
5. **Perform Operations**: Execute homomorphic operations
6. **Decrypt Results**: Decrypt results if the context has the secret key

Sources: [tutorials/Tutorial 0 - Getting Started.ipynb

57-90](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L57-L90)

 [tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb

382-404](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L382-L404)

## API Reference

The table below summarizes key methods of the TenSEALContext class:

| Method | Description |
| --- | --- |
| `Create(...)` | Static factory method to create a new context |
| `public_key()` | Returns the public key |
| `secret_key()` | Returns the secret key (if available) |
| `relin_keys()` | Returns the relinearization keys |
| `galois_keys()` | Returns the Galois keys |
| `generate_galois_keys()` | Generates Galois keys |
| `generate_relin_keys()` | Generates relinearization keys |
| `make_context_public()` | Makes the context public (removes secret key) |
| `is_public()` | Checks if the context is public |
| `is_private()` | Checks if the context is private |
| `auto_relin()` | Gets/sets automatic relinearization |
| `auto_rescale()` | Gets/sets automatic rescaling |
| `auto_mod_switch()` | Gets/sets automatic modulus switching |
| `global_scale()` | Gets/sets the global scale (CKKS) |
| `save(...)` | Serializes the context |
| `seal_context()` | Returns the underlying SEAL context |
| `encryptor()` | Returns the encryptor |
| `decryptor()` | Returns the decryptor |
| `encrypt(...)` | Encrypts a plaintext |
| `decrypt(...)` | Decrypts a ciphertext |

Sources: [tenseal/cpp/context/tensealcontext.h L50-L263](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/context/tensealcontext.h#L50-L263)