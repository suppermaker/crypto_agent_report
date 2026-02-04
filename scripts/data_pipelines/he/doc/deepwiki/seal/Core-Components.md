# Core Components

> **Relevant source files**
> * [dotnet/src/Serialization.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/src/Serialization.cs)
> * [native/src/seal/ciphertext.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ciphertext.cpp)
> * [native/src/seal/ciphertext.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ciphertext.h)
> * [native/src/seal/decryptor.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/decryptor.cpp)
> * [native/src/seal/decryptor.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/decryptor.h)
> * [native/src/seal/encryptionparams.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/encryptionparams.cpp)
> * [native/src/seal/encryptionparams.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/encryptionparams.h)
> * [native/src/seal/encryptor.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/encryptor.cpp)
> * [native/src/seal/encryptor.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/encryptor.h)
> * [native/src/seal/evaluator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.cpp)
> * [native/src/seal/evaluator.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.h)
> * [native/src/seal/keygenerator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/keygenerator.cpp)
> * [native/src/seal/keygenerator.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/keygenerator.h)
> * [native/src/seal/kswitchkeys.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/kswitchkeys.h)
> * [native/src/seal/plaintext.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/plaintext.h)
> * [native/src/seal/publickey.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/publickey.h)
> * [native/src/seal/secretkey.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/secretkey.h)
> * [native/src/seal/serialization.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/serialization.cpp)
> * [native/src/seal/serialization.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/serialization.h)
> * [native/src/seal/util/iterator.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/iterator.h)
> * [native/src/seal/util/rlwe.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rlwe.cpp)
> * [native/src/seal/util/rlwe.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rlwe.h)
> * [native/src/seal/util/scalingvariant.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/scalingvariant.cpp)
> * [native/src/seal/util/scalingvariant.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/scalingvariant.h)
> * [native/src/seal/util/streambuf.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/streambuf.h)
> * [native/tests/seal/serialization.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/serialization.cpp)
> * [native/tests/seal/util/iterator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/util/iterator.cpp)

This page provides an overview of the primary components of the Microsoft SEAL library that form the foundation of its homomorphic encryption capabilities. These components work together to enable secure computation on encrypted data. For more specific details on encryption parameters and context, see [Encryption Parameters and Context](/microsoft/SEAL/3.1-encryption-parameters-and-context).

## Overview of Core Components

Microsoft SEAL's architecture is built around several key components that work together to provide homomorphic encryption functionality:

```mermaid
flowchart TD

subgraph Core_Components ["Core Components"]
end

A["SEALContext"]
B["EncryptionParameters"]
C["KeyGenerator"]
D1["SecretKey"]
D2["PublicKey"]
D3["RelinKeys"]
D4["GaloisKeys"]
E["Encryptor"]
F["Decryptor"]
G["Evaluator"]
H1["BatchEncoder"]
H2["CKKSEncoder"]
I2["Ciphertext"]
I1["Plaintext"]

    A --> B
    C --> A
    C --> D1
    C --> D2
    C --> D3
    C --> D4
    E --> A
    E --> D1
    E --> D2
    F --> A
    F --> D1
    G --> A
    H1 --> A
    H2 --> A
    E --> I2
    F --> I1
    I2 --> F
    G --> I2
    H1 --> I1
    H2 --> I1
```

Sources: [native/src/seal/evaluator.h L21-L73](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.h#L21-L73)

 [native/src/seal/encryptor.h L19-L46](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/encryptor.h#L19-L46)

 [native/src/seal/decryptor.h L20-L42](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/decryptor.h#L20-L42)

 [native/src/seal/keygenerator.h L19-L31](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/keygenerator.h#L19-L31)

 [native/src/seal/ciphertext.h L24-L53](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ciphertext.h#L24-L53)

 [native/src/seal/plaintext.h L25-L54](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/plaintext.h#L25-L54)

## SEALContext and EncryptionParameters

The `SEALContext` serves as the central configuration hub that validates and stores encryption parameters, while performing necessary pre-computations for homomorphic operations.

```mermaid
flowchart TD

A["SEALContext"]
B["EncryptionParameters"]
C1["scheme_type"]
C2["poly_modulus_degree"]
C3["coeff_modulus"]
C4["plain_modulus"]
C5["random_generator"]
D["ContextData"]
E1["parms_id"]
E2["RNSTool"]
E3["NTTTables"]
E4["GaloisTool"]
E5["small_ntt_tables"]

    A --> B
    B --> C1
    B --> C2
    B --> C3
    B --> C4
    B --> C5
    A --> D
    D --> E1
    D --> E2
    D --> E3
    D --> E4
    D --> E5
```

The `EncryptionParameters` class maintains encryption parameters that affect security, performance, and capabilities:

* **scheme_type**: Determines the encryption scheme (BFV, BGV, or CKKS)
* **poly_modulus_degree**: Controls the number of coefficients in plaintext polynomials
* **coeff_modulus**: List of prime moduli that determine the ciphertext coefficient modulus
* **plain_modulus**: The plaintext modulus (used in BFV/BGV schemes)

Every set of parameters is associated with a unique `parms_id` that serves as an identifier for that specific configuration.

Sources: [native/src/seal/encryptionparams.h L51-L84](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/encryptionparams.h#L51-L84)

 [native/src/seal/encryptionparams.cpp L13-L14](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/encryptionparams.cpp#L13-L14)

## Key Management

Key generation and management is handled by the `KeyGenerator` class, which creates various key types necessary for homomorphic encryption operations.

```mermaid
flowchart TD

A["KeyGenerator"]
B["SecretKey"]
C["PublicKey"]
D["RelinKeys"]
E["GaloisKeys"]
F["Randomly sampled ternary polynomial"]
G["Encrypted version of zero"]
H["Collection of evaluation keysfor relinearization"]
I["Collection of evaluation keysfor Galois automorphisms"]
J["generate_sk()"]
K["create_public_key()"]
L["create_relin_keys()"]
M["create_galois_keys()"]

    A --> B
    A --> C
    A --> D
    A --> E
    B --> F
    C --> G
    D --> H
    E --> I
    J --> A
    K --> A
    L --> A
    M --> A
```

* **SecretKey**: Contains the core secret polynomial sampled from a ternary distribution.
* **PublicKey**: Mathematically connected to the secret key, enables asymmetric encryption.
* **RelinKeys**: Special evaluation keys that enable relinearization operations after multiplication.
* **GaloisKeys**: Enable rotation and conjugation operations on encrypted vectors.

Sources: [native/src/seal/keygenerator.cpp L21-L363](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/keygenerator.cpp#L21-L363)

 [native/src/seal/secretkey.h L19-L31](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/secretkey.h#L19-L31)

 [native/src/seal/publickey.h L13-L23](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/publickey.h#L13-L23)

## Data Structures

### Plaintext

The `Plaintext` class stores unencrypted data as polynomials with coefficients modulo the plaintext modulus.

```mermaid
flowchart TD

A["Plaintext"]
B["DynArray"]
C["parms_id"]
D["scale"]
E["Coefficient representation(BFV/BGV)"]
F["NTT representation(CKKS)"]

    A --> B
    A --> C
    A --> D
    E --> A
    F --> A
```

Properties of a plaintext:

* For BFV/BGV: Stores coefficients directly
* For CKKS: Stores in NTT transformed form
* Contains a `scale` parameter (mainly used in CKKS for approximate arithmetic)
* Has a `parms_id` for tracking parameter compatibility

Sources: [native/src/seal/plaintext.h L25-L54](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/plaintext.h#L25-L54)

### Ciphertext

The `Ciphertext` class stores encrypted data as multiple polynomials in a CRT representation.

```mermaid
flowchart TD

A["Ciphertext"]
B["DynArray"]
C["parms_id"]
D["is_ntt_form"]
E["scale"]
F["correction_factor"]
G["size_"]
H["poly_modulus_degree_"]
I["coeff_modulus_size_"]

    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    G --> A
    H --> A
    I --> A
```

A ciphertext contains:

* Multiple polynomials where the total size depends on the encryption parameters
* Metadata for tracking compatibility with operations
* A flag indicating whether it's in NTT form
* A `scale` parameter (for CKKS)
* A `correction_factor` (for BGV)

Sources: [native/src/seal/ciphertext.h L24-L53](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ciphertext.h#L24-L53)

 [native/src/seal/ciphertext.cpp L16-L382](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ciphertext.cpp#L16-L382)

## Encryption and Decryption

### Encryptor

The `Encryptor` class encrypts plaintexts into ciphertexts using either symmetric encryption (secret key) or asymmetric encryption (public key).

```mermaid
flowchart TD

A["Encryptor"]
B["encrypt()"]
C["encrypt_symmetric()"]
D["encrypt_zero()"]
E["Ciphertext"]
F["PublicKey"]
G["SecretKey"]
H["Plaintext"]

    A --> B
    A --> C
    A --> D
    B --> E
    C --> E
    D --> E
    F --> A
    G --> A
    H --> B
    H --> C
```

Encryption process:

1. Validates input plaintext compatibility with encryption parameters
2. Encrypts a zero ciphertext internally
3. Adds the scaled plaintext to the zero ciphertext (scheme-specific)
4. Sets proper metadata on the resulting ciphertext

Sources: [native/src/seal/encryptor.cpp L20-L317](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/encryptor.cpp#L20-L317)

 [native/src/seal/encryptor.h L19-L46](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/encryptor.h#L19-L46)

 [native/src/seal/util/rlwe.cpp L189-L406](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rlwe.cpp#L189-L406)

### Decryptor

The `Decryptor` class decrypts ciphertexts back into plaintexts using the secret key.

```mermaid
flowchart TD

A["Decryptor"]
B["decrypt()"]
C["invariant_noise_budget()"]
D["Ciphertext"]
E["Plaintext"]
F["int (bits)"]
G["SecretKey"]
H["dot_product_ct_sk_array()"]

    A --> B
    A --> C
    D --> B
    D --> C
    B --> E
    C --> F
    G --> A
    H --> B
    H --> C
```

Decryption process:

1. Computes inner product between ciphertext polynomials and secret key powers
2. Performs scheme-specific post-processing to retrieve the plaintext
3. For BFV/BGV: Divides by scaling factor and rounds
4. For CKKS: Sets the scale in the output plaintext

The `invariant_noise_budget()` method estimates remaining operations that can be performed before decryption becomes impossible.

Sources: [native/src/seal/decryptor.cpp L54-L461](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/decryptor.cpp#L54-L461)

 [native/src/seal/decryptor.h L20-L42](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/decryptor.h#L20-L42)

## Homomorphic Operations - Evaluator

The `Evaluator` class provides operations on ciphertexts that pass through the encryption layer to operate on the underlying plaintext data.

```mermaid
flowchart TD

A["Evaluator"]
B["Addition Operations"]
C["Multiplication Operations"]
D["Rotation Operations"]
E["Other Operations"]
B1["add_inplace()"]
B2["add()"]
B3["add_many()"]
B4["sub_inplace()"]
B5["sub()"]
C1["multiply_inplace()"]
C2["multiply()"]
C3["square_inplace()"]
C4["square()"]
C5["relinearize_inplace()"]
D1["rotate_rows()"]
D2["rotate_columns()"]
E1["mod_switch_to_next()"]
E2["rescale_to_next()"]
E3["transform_to_ntt()"]
E4["transform_from_ntt()"]

    A --> B
    A --> C
    A --> D
    A --> E
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    B --> B5
    C --> C1
    C --> C2
    C --> C3
    C --> C4
    C --> C5
    D --> D1
    D --> D2
    E --> E1
    E --> E2
    E --> E3
    E --> E4
```

The Evaluator provides:

1. **Arithmetic Operations**:

* Addition/subtraction of ciphertexts
* Multiplication of ciphertexts
* "Plain" operations between ciphertexts and plaintexts
2. **Relinearization**:

* Reduces ciphertext size after multiplication
* Uses relinearization keys
3. **Rotations**:

* Cyclically shifts encrypted vectors
* Requires Galois keys
4. **Scheme-specific Operations**:

* Modulus switching (BFV/BGV)
* Rescaling (CKKS)
* NTT transformations

Operations are implemented differently depending on the encryption scheme (BFV, BGV, or CKKS), with method names like `bfv_multiply`, `ckks_multiply`, and `bgv_multiply` handling scheme-specific implementations.

Sources: [native/src/seal/evaluator.cpp L21-L1428](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.cpp#L21-L1428)

 [native/src/seal/evaluator.h L22-L73](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.h#L22-L73)

## Encoders

Encoders convert user data to and from the polynomial representation required by the encryption schemes.

```mermaid
flowchart TD

subgraph Encoders ["Encoders"]
end

A["BatchEncoder(BFV/BGV)"]
B["encode()"]
C["decode()"]
D["CKKSEncoder(CKKS)"]
E["encode()"]
F["decode()"]
G["Plaintext"]
H["std::vectororstd::vector"]
I["std::vectororstd::vector>"]
J["User data"]

    A --> B
    A --> C
    D --> E
    D --> F
    B --> G
    C --> H
    E --> G
    F --> I
    J --> B
    J --> E
    G --> C
    G --> F
    C --> J
    F --> J
```

* **BatchEncoder**: Used with BFV/BGV schemes

* Encodes vectors of integers into plaintexts
* Uses "slot encoding" to pack multiple values in one plaintext
* Leverages Number Theoretic Transform (NTT) for efficient encoding
* **CKKSEncoder**: Used with CKKS scheme

* Encodes vectors of real or complex numbers
* Supports approximate arithmetic on real/complex numbers
* Manages scale parameter for controlling precision

Sources: [native/src/seal/evaluator.h L55-L67](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.h#L55-L67)

## Serialization

Microsoft SEAL provides serialization capabilities for all key objects to enable storage and transmission of encrypted data and keys.

```mermaid
flowchart TD

A["Serialization"]
B["SEALHeader"]
C["Compression Modes"]
B1["magic (0xA15E)"]
B2["header_size"]
B3["version_major"]
B4["version_minor"]
B5["compr_mode"]
B6["size"]
C1["none"]
C2["zlib (optional)"]
C3["zstd (optional)"]
D["save_size()"]
E["Object"]
F["save()"]
G["load()"]
H["SaveHeader()"]
I["LoadHeader()"]

    A --> B
    A --> C
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    B --> B5
    B --> B6
    C --> C1
    C --> C2
    C --> C3
    D --> E
    F --> E
    G --> E
    H --> A
    I --> A
```

The serialization system:

* Handles versioning through the SEALHeader
* Supports different compression modes to reduce serialized data size
* Provides save/load methods for all major SEAL objects
* Maintains backward compatibility with earlier SEAL versions (3.4+)

Sources: [native/src/seal/serialization.h L15-L42](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/serialization.h#L15-L42)

 [native/src/seal/serialization.cpp L20-L29](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/serialization.cpp#L20-L29)

 [native/src/seal/ciphertext.cpp L153-L381](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ciphertext.cpp#L153-L381)

## Inter-Component Communication

The following diagram illustrates how the core components interact during typical homomorphic encryption workflows:

```mermaid
sequenceDiagram
  participant User
  participant KeyGen
  participant Enc
  participant Eval
  participant Dec
  participant Encoder

  User->KeyGen: Create with SEALContext
  KeyGen->User: SecretKey, PublicKey, RelinKeys, GaloisKeys
  User->Encoder: Raw data
  Encoder->User: Plaintext
  User->Enc: Plaintext + PublicKey/SecretKey
  Enc->User: Ciphertext
  User->Eval: Ciphertext(s) + operation
  Eval->User: Result Ciphertext
  User->Dec: Ciphertext + SecretKey
  Dec->User: Plaintext
  User->Encoder: Plaintext
  Encoder->User: Decoded data
```

This sequence shows the typical workflow in homomorphic encryption:

1. Initialize parameters and generate keys
2. Encode and encrypt data
3. Perform operations on encrypted data
4. Decrypt and decode results

Sources: [native/src/seal/keygenerator.cpp L21-L93](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/keygenerator.cpp#L21-L93)

 [native/src/seal/encryptor.cpp L20-L317](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/encryptor.cpp#L20-L317)

 [native/src/seal/evaluator.cpp L121-L568](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.cpp#L121-L568)

 [native/src/seal/decryptor.cpp L54-L134](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/decryptor.cpp#L54-L134)

## Memory Management and Iterators

SEAL implements custom memory management and iterator systems that facilitate efficient operations on encrypted data.

```mermaid
flowchart TD

A["MemoryManager"]
B["MemoryPool"]
C["Memory Allocation"]
D["SEALIterators"]
E["PolyIter"]
F["RNSIter"]
G["CoeffIter"]
H["uint64_t&"]
I["SEAL_ITERATE macro"]

    A --> B
    B --> C
    D --> E
    D --> F
    D --> G
    E --> F
    F --> G
    G --> H
    I --> D
```

The iterator system is designed for efficient traversal of the polynomial structures within ciphertexts and provides several key iterators:

* **PolyIter**: Iterates over RNS polynomials in a ciphertext
* **RNSIter**: Iterates over RNS components in a polynomial
* **CoeffIter**: Iterates over coefficients in an RNS component

Iterators are complemented by the `SEAL_ITERATE` macro that facilitates iteration over SEAL's complex data structures.

Sources: [native/src/seal/util/iterator.h L26-L244](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/iterator.h#L26-L244)

 [native/tests/seal/util/iterator.cpp L20-L96](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/util/iterator.cpp#L20-L96)

## Integration with Other Components

The core components integrate with mathematical components (RNS tools, NTT transformations) and utility systems (serialization, memory management) to provide a complete homomorphic encryption framework.

```mermaid
flowchart TD

subgraph Utility_Systems ["Utility Systems"]
end

subgraph Mathematical_Components ["Mathematical Components"]
end

subgraph Core_Components ["Core Components"]
end

A["SEALContext"]
B["Encryptor/Decryptor"]
C["Evaluator"]
D["KeyGenerator"]
E["RNSTool"]
F["NTTTables"]
G["GaloisTool"]
H["MemoryManager"]
I["Serialization"]
J["Iterator System"]

    A --> E
    A --> F
    A --> G
    B --> H
    C --> H
    D --> H
    B --> J
    C --> J
    D --> J
    B --> I
    C --> I
    D --> I
```

Sources: [native/src/seal/evaluator.h L22-L73](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.h#L22-L73)

 [native/src/seal/util/iterator.h L26-L244](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/iterator.h#L26-L244)

 [native/src/seal/serialization.h L15-L42](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/serialization.h#L15-L42)