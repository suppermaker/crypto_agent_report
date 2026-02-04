# Overview

> **Relevant source files**
> * [CMakeLists.txt](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/CMakeLists.txt)
> * [README.md](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md)
> * [setup.cfg](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/setup.cfg)
> * [tenseal/version.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/version.py)

TenSEAL is a library for performing homomorphic encryption operations on tensors, built on top of Microsoft SEAL. It provides a Python API for ease of use while maintaining high performance by implementing core functionality in C++. This document introduces TenSEAL's purpose, key features, and high-level architecture. For detailed information about specific components, please refer to their respective pages in this wiki.

## Purpose and Scope

TenSEAL enables privacy-preserving computations on encrypted data, particularly for machine learning applications. The library allows users to:

* Encrypt and decrypt vectors and tensors using homomorphic encryption schemes
* Perform mathematical operations on encrypted data without decryption
* Build privacy-preserving machine learning models that operate on encrypted data

TenSEAL bridges the gap between homomorphic encryption and tensor operations, making it accessible to data scientists and machine learning practitioners while leveraging cryptographic primitives from Microsoft SEAL.

Sources: [README.md L32-L33](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L32-L33)

## Key Features

TenSEAL provides a comprehensive set of features for homomorphic encryption operations:

* Encryption/Decryption of vectors of integers using BFV scheme
* Encryption/Decryption of vectors of real numbers using CKKS scheme
* Element-wise operations (addition, subtraction, multiplication) on encrypted data
* Advanced operations like dot product and vector-matrix multiplication
* Complete SEAL API accessible via `tenseal.sealapi`
* Serialization for storing and transmitting encrypted objects

Sources: [README.md L34-L40](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L34-L40)

## System Architecture

TenSEAL follows a layered architecture design that balances usability and performance.

### High-Level Architecture

```mermaid
flowchart TD

subgraph Backend ["Backend"]
end

subgraph Core_Library ["Core Library"]
end

subgraph User_Interface ["User Interface"]
end

Python["Python API"]
Context["TenSEALContext"]
BFV["BFV Scheme (Integers)"]
CKKS["CKKS Scheme (Real Numbers)"]
Tensors["Encrypted Tensors/Vectors"]
Bindings["C++/Python Bindings"]
SEAL["Microsoft SEAL"]

    Python --> Bindings
    Bindings --> Context
    Context --> BFV
    Context --> CKKS
    BFV --> Tensors
    CKKS --> Tensors
    Context --> SEAL
    BFV --> SEAL
    CKKS --> SEAL
```

The architecture consists of three main layers:

1. **User Interface**: Python API for interacting with the library
2. **Core Library**: Implements encryption schemes and tensor operations
3. **Backend**: Microsoft SEAL integration and C++/Python bindings

At the center of all operations is the `TenSEALContext` class, which manages encryption parameters and keys. TenSEAL supports two homomorphic encryption schemes: BFV for integers and CKKS for real numbers.

Sources: [README.md L32-L33](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L32-L33)

 [CMakeLists.txt L17-L21](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/CMakeLists.txt#L17-L21)

### Component Hierarchy

```mermaid
classDiagram
    class EncryptedTensor {
        +decrypt()
        +add()/add_()
        +sub()/sub_()
        +mul()/mul_()
        +save()/load()
    }
    class EncryptedVector {
        +size()
        +dot()/dot_()
        +sum()/sum_()
        +polyval()
    }
    class BFVVector {
        +integer operations
    }
    class CKKSVector {
        +floating-point operations
        +scale()
    }
    class BFVTensor {
        +integer operations
        +shape()
        +reshape()
    }
    class CKKSTensor {
        +floating-point operations
        +scale()
        +shape()
        +reshape()
    }
    EncryptedTensor -- EncryptedVector
    EncryptedVector -- BFVVector
    EncryptedVector -- CKKSVector
    EncryptedTensor -- BFVTensor
    EncryptedTensor -- CKKSTensor
```

TenSEAL implements a clear class hierarchy for encrypted data types:

* `EncryptedTensor`: Base class for all encrypted tensors
* `EncryptedVector`: Specialization for vector operations
* `BFVVector` and `CKKSVector`: Implementations for integer and real number vectors
* `BFVTensor` and `CKKSTensor`: Implementations for multi-dimensional data

Each class provides specific operations appropriate for its data type and encryption scheme.

Sources: [README.md L46-L80](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L46-L80)

## Homomorphic Encryption Workflow

```mermaid
sequenceDiagram
  participant User
  participant Context
  participant Vector
  participant SEAL

  User->Context: Create context (scheme, parameters)
  Context->SEAL: Initialize encryption scheme
  User->Vector: Create encrypted vector/tensor
  Vector->Context: Get encryption parameters
  Context->SEAL: Encrypt data
  SEAL-->Vector: Return encrypted data
  User->Vector: Perform operations (add, mul, etc.)
  Vector->Context: Get evaluation parameters
  Context->SEAL: Perform homomorphic operations
  SEAL-->Vector: Return modified encrypted data
  User->Vector: decrypt()
  Vector->Context: Get decryption parameters
  Context->SEAL: Decrypt data
  SEAL-->Vector: Return decrypted data
  Vector-->User: Return plaintext result
```

This diagram illustrates the typical workflow in TenSEAL:

1. Create a context with specified encryption parameters
2. Create encrypted vectors or tensors using the context
3. Perform operations on encrypted data
4. Decrypt results when needed

Sources: [README.md L46-L80](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L46-L80)

## Basic Usage Example

The following example demonstrates the basic usage of TenSEAL with the CKKS scheme for floating-point operations:

```
import tenseal as ts

# Setup TenSEAL context
context = ts.context(
    ts.SCHEME_TYPE.CKKS,
    poly_modulus_degree=8192,
    coeff_mod_bit_sizes=[60, 40, 40, 60]
)
context.generate_galois_keys()
context.global_scale = 2**40

# Create and encrypt vectors
v1 = [0, 1, 2, 3, 4]
v2 = [4, 3, 2, 1, 0]
enc_v1 = ts.ckks_vector(context, v1)
enc_v2 = ts.ckks_vector(context, v2)

# Element-wise addition
result = enc_v1 + enc_v2
result.decrypt()  # ~ [4, 4, 4, 4, 4]

# Dot product
result = enc_v1.dot(enc_v2)
result.decrypt()  # ~ [10]

# Matrix multiplication
matrix = [
  [73, 0.5, 8],
  [81, -5, 66],
  [-100, -78, -2],
  [0, 9, 17],
  [69, 11, 10],
]
result = enc_v1.matmul(matrix)
result.decrypt()  # ~ [157, -90, 153]
```

This example demonstrates vector operations on encrypted data without ever decrypting the intermediate results, showcasing the homomorphic encryption capabilities of TenSEAL.

Sources: [README.md L46-L80](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L46-L80)

## Current Version and Development

The current version of TenSEAL is 0.3.16. The library is actively maintained by the OpenMined community.

For in-depth tutorials and examples, see [Tutorials and Examples](/OpenMined/TenSEAL/9-tutorials-and-examples). For details about specific encryption schemes, see [Homomorphic Encryption Schemes](/OpenMined/TenSEAL/2.1-homomorphic-encryption-schemes).

Sources: [tenseal/version.py

1](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/version.py#L1-L1)

 [README.md L170-L176](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L170-L176)

## Installation Options

TenSEAL can be installed in several ways:

| Method | Command | Notes |
| --- | --- | --- |
| PyPI | `pip install tenseal` | Easiest method for most users |
| Source | `pip install .` | Requires build dependencies |
| Docker | `docker container run --interactive --tty openmined/tenseal` | Pre-built environment |
| Bazel | Include in WORKSPACE | For integration with Bazel projects |

See [Build System](/OpenMined/TenSEAL/4-build-system) for more details on building from source.

Sources: [README.md L82-L158](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L82-L158)

## Citation and Academic Recognition

TenSEAL has been published academically in the ICLR 2021 Workshop on Distributed and Private Machine Learning (DPML 2021):

A. Benaissa, B. Retiat, B. Cebere, A.E. Belfedhal, "TenSEAL: A Library for Encrypted Tensor Operations Using Homomorphic Encryption"

Sources: [README.md L178-L191](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L178-L191)