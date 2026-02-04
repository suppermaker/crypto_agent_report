# Architecture

> **Relevant source files**
> * [CMakeLists.txt](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/CMakeLists.txt)
> * [README.md](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md)
> * [tenseal/__init__.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py)
> * [tenseal/binding.cpp](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp)
> * [tenseal/proto/tensors.proto](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/proto/tensors.proto)
> * [tenseal/tensors/__init__.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/tensors/__init__.py)
> * [tests/python/tenseal/test_enc_dec.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/test_enc_dec.py)

This document describes the overall architecture of TenSEAL and how its components interact. TenSEAL is a library that enables homomorphic encryption operations on tensors, providing both C++ implementation for performance and Python bindings for usability. For details about specific encryption schemes used in TenSEAL, see [Homomorphic Encryption Schemes](/OpenMined/TenSEAL/2.1-homomorphic-encryption-schemes).

## High-Level Architecture

TenSEAL employs a layered architecture that separates concerns between the user interface, core functionality, and cryptographic backend.

```mermaid
flowchart TD

subgraph Backend_Layer ["Backend Layer"]
end

subgraph Core_Library_Layer ["Core Library Layer"]
end

subgraph User_Interface_Layer ["User Interface Layer"]
end

Python["Python API"]
Context["TenSEALContext"]
BFV["BFV Scheme"]
CKKS["CKKS Scheme"]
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

**Key Components:**

1. **User Interface Layer**: Provides a Python API for creating contexts, encrypting data, and performing operations on encrypted data.
2. **Core Library Layer**: Implements the core functionality in C++, including the context management, encryption schemes, and tensor operations.
3. **Backend Layer**: Integrates with Microsoft SEAL for the underlying homomorphic encryption operations.

Sources: [tenseal/binding.cpp L10-L14](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L10-L14)

 [tenseal/__init__.py L1-L8](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L1-L8)

 [README.md L32-L33](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L32-L33)

## Component Structure and Relationships

TenSEAL organizes its functionality around several key classes that work together to provide homomorphic encryption capabilities.

```mermaid
classDiagram
    class TenSEALContext {
        +auto_relin
        +auto_rescale
        +auto_mod_switch
        +global_scale
        +seal_context()
        +encryptor()
        +decryptor()
        +public_key()
        +secret_key()
        +generate_galois_keys()
        +generate_relin_keys()
        +serialize()
    }
    class EncryptedTensor {
        +decrypt()
        +add()/add_()
        +sub()/sub_()
        +mul()/mul_()
        +serialize()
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
        +matmul()/mm()
        +conv2d_im2col()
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
        +matmul()/mm()
    }
    EncryptedTensor -- EncryptedVector : references
    EncryptedVector -- BFVVector : references
    EncryptedVector -- CKKSVector : references
    EncryptedTensor -- BFVTensor : references
    EncryptedTensor -- CKKSTensor
    TenSEALContext -- BFVVector
    TenSEALContext -- CKKSVector
    TenSEALContext -- BFVTensor
    TenSEALContext -- CKKSTensor
```

The component structure features:

1. **`TenSEALContext`**: Central class that manages encryption parameters and keys, providing services to all encrypted objects. It encapsulates a SEAL context and exposes methods for working with keys.
2. **Encrypted Tensor Classes**: A hierarchy of classes that handle different types of encrypted data:

* `EncryptedTensor`: Abstract base class with common operations
* `EncryptedVector`: Specialized for vector operations
* `BFVVector`/`CKKSVector`: Concrete implementations for integer/floating-point vectors
* `BFVTensor`/`CKKSTensor`: Multi-dimensional implementations for integer/floating-point tensors
3. **Plain Tensor**: A class for working with unencrypted tensor data that serves as input to and output from the encrypted classes.

Sources: [tenseal/binding.cpp L36-L117](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L36-L117)

 [tenseal/binding.cpp L151-L284](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L151-L284)

 [tenseal/binding.cpp L287-L505](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L287-L505)

 [tenseal/binding.cpp L545-L714](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L545-L714)

 [tenseal/binding.cpp L717-L781](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L717-L781)

## Operational Workflow

The diagram below illustrates the typical workflow for performing homomorphic encryption operations in TenSEAL:

```mermaid
sequenceDiagram
  participant User
  participant Context
  participant Vector
  participant SEAL

  User->Context: Create context(scheme_type, parameters)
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

The workflow follows these steps:

1. **Context Creation**: User creates a `TenSEALContext` with specific encryption parameters
2. **Data Encryption**: User encrypts data into an encrypted vector or tensor
3. **Operations**: User performs encrypted operations (addition, multiplication, etc.)
4. **Decryption**: User decrypts results when needed

Sources: [tenseal/__init__.py L63-L65](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L63-L65)

 [tenseal/__init__.py L84-L96](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L84-L96)

 [tenseal/__init__.py L100-L113](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L100-L113)

 [tests/python/tenseal/test_enc_dec.py L26-L32](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/test_enc_dec.py#L26-L32)

 [tests/python/tenseal/test_enc_dec.py L66-L77](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/test_enc_dec.py#L66-L77)

## Serialization System

TenSEAL implements a comprehensive serialization system to save and load encryption contexts and encrypted data.

```mermaid
flowchart TD

subgraph VectorTensor_Serialization ["Vector/Tensor Serialization"]
end

subgraph TenSEALContext_Serialization ["TenSEALContext Serialization"]
end

Vector["BFV/CKKSVector/Tensor"]
VectorSerialize["serialize()"]
SerializedVector["Serialized Vector/Tensor"]
VectorDeserialize["*_from(context, data)"]
LazyDeserialize["lazy_*_from(data)"]
RecreatedVector["Recreated Vector/Tensor"]
LazyVector["Lazy Vector/Tensor"]
LinkContext["link_context()"]
ContextSerialize["serialize(save_keys)"]
SerializedContext["Serialized Context"]
ContextDeserialize["context_from(data)"]
RecreatedContext["Recreated Context"]

    Vector --> VectorSerialize
    VectorSerialize --> SerializedVector
    SerializedVector --> VectorDeserialize
    SerializedVector --> LazyDeserialize
    VectorDeserialize --> RecreatedVector
    LazyDeserialize --> LazyVector
    LazyVector --> LinkContext
    LinkContext --> RecreatedVector
    Context --> ContextSerialize
    ContextSerialize --> SerializedContext
    SerializedContext --> ContextDeserialize
    ContextDeserialize --> RecreatedContext
```

Key features of the serialization system:

1. **Protocol Buffers**: TenSEAL uses Google's Protocol Buffers for serialization format
2. **Context Serialization**: Saves encryption parameters and optionally keys
3. **Vector/Tensor Serialization**: Saves encrypted data in a compact format
4. **Lazy Loading**: Supports loading encrypted objects without context for deferred binding

The protocol buffer definitions for different tensor types include:

* `BFVVectorProto`: Stores ciphertexts and size information for BFV vectors
* `BFVTensorProto`: Stores ciphertexts, shape, and optional batch size for BFV tensors
* `CKKSVectorProto`: Stores ciphertexts, size information, and scale for CKKS vectors
* `CKKSTensorProto`: Stores ciphertexts, shape, scale, and optional batch size for CKKS tensors

Sources: [tenseal/binding.cpp L100-L117](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L100-L117)

 [tenseal/binding.cpp L272-L279](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L272-L279)

 [tenseal/binding.cpp L492-L498](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L492-L498)

 [tenseal/binding.cpp L698-L704](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L698-L704)

 [tenseal/proto/tensors.proto L4-L42](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/proto/tensors.proto#L4-L42)

## Build System

TenSEAL uses a flexible build system that supports multiple build tools and platforms.

```mermaid
flowchart TD

subgraph Output ["Output"]
end

subgraph Dependencies ["Dependencies"]
end

subgraph Build_Tools ["Build Tools"]
end

CMake["CMake (Primary)"]
CMakeFiles["cmake/*.cmake"]
Bazel["Bazel (Alternative)"]
BazelFiles["tenseal_deps()"]
SEAL["Microsoft SEAL"]
ProtoBuf["Protocol Buffers"]
PyBind11["PyBind11"]
XTensor["XTensor"]
PythonModule["_tenseal_cpp Python Module"]
CPPLibrary["tenseal C++ Library"]

    CMake --> CMakeFiles
    Bazel --> BazelFiles
    CMake --> SEAL
    CMake --> ProtoBuf
    CMake --> PyBind11
    CMake --> XTensor
    Bazel --> SEAL
    Bazel --> ProtoBuf
    Bazel --> PyBind11
    Bazel --> XTensor
    CMake --> PythonModule
    CMake --> CPPLibrary
    Bazel --> CPPLibrary
```

The build system consists of:

1. **CMake Configuration**: Primary build system using modular configuration files

* `cmake/seal.cmake`: Configuration for Microsoft SEAL
* `cmake/protobuf.cmake`: Configuration for Protocol Buffers
* `cmake/pybind11.cmake`: Configuration for Python bindings
* `cmake/xtensor.cmake`: Configuration for tensor operations
* `cmake/tenseal.cmake`: Main TenSEAL configuration
2. **Bazel Support**: Alternative build system for integration in Bazel projects

* Uses `tenseal_deps()` function to manage dependencies
3. **Platform Support**:

* Linux: GCC or Clang
* MacOS: Xcode toolchain
* Windows: Microsoft Visual Studio

Sources: [CMakeLists.txt L1-L23](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/CMakeLists.txt#L1-L23)

 [README.md L92-L105](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L92-L105)

 [README.md L139-L158](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L139-L158)

## Integration with Microsoft SEAL

TenSEAL is built on top of Microsoft SEAL, which provides the underlying homomorphic encryption functionality.

```mermaid
flowchart TD

subgraph Microsoft_SEAL ["Microsoft SEAL"]
end

subgraph TenSEAL ["TenSEAL"]
end

TenSEALContext["TenSEALContext"]
BFVScheme["BFV Implementation"]
CKKSScheme["CKKS Implementation"]
Encryptor["Encryptor"]
Evaluator["Evaluator"]
Decryptor["Decryptor"]
KeyGenerator["KeyGenerator"]

    TenSEALContext --> SEALContext
    TenSEALContext --> Encryptor
    TenSEALContext --> Evaluator
    TenSEALContext --> Decryptor
    TenSEALContext --> KeyGenerator
    BFVScheme --> Evaluator
    CKKSScheme --> Evaluator
```

The integration includes:

1. **Context Wrapping**: `TenSEALContext` wraps a SEAL context and manages its lifecycle
2. **Scheme Parameters**:
* BFV parameters via `ts.bfv_parameters()`
* CKKS parameters via `ts.ckks_parameters()`
3. **Key Management**: TenSEAL manages public keys, secret keys, Galois keys, and relinearization keys
4. **Operations**: TenSEAL translates high-level tensor operations into SEAL primitive operations

Sources: [tenseal/binding.cpp L22-L26](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L22-L26)

 [tenseal/binding.cpp L28-L35](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L28-L35)

 [tenseal/binding.cpp L152-L159](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L152-L159)

 [tenseal/binding.cpp L288-L293](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L288-L293)

## Python API Layer

The Python API provides a user-friendly interface to the C++ library, handling parameter validation and offering Pythonic operations.

| Function | Purpose |
| --- | --- |
| `ts.context()` | Create a new encryption context |
| `ts.context_from()` | Load a serialized context |
| `ts.bfv_vector()` | Create an encrypted vector of integers |
| `ts.ckks_vector()` | Create an encrypted vector of real numbers |
| `ts.bfv_tensor()` | Create an encrypted tensor of integers |
| `ts.ckks_tensor()` | Create an encrypted tensor of real numbers |
| `ts.plain_tensor()` | Create a plaintext tensor |

The Python API also provides operator overloading for arithmetic operations such as `+`, `-`, `*`, and `@` (matrix multiplication), making encrypted computations resemble standard Python operations.

Sources: [tenseal/__init__.py L13-L145](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L13-L145)

 [tenseal/tensors/__init__.py L1-L14](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/tensors/__init__.py#L1-L14)

## Summary

TenSEAL's architecture is designed to provide a balance between usability and performance for homomorphic encryption operations on tensors. By layering a Python API on top of C++ implementation, it offers an accessible interface while maintaining computational efficiency. The integration with Microsoft SEAL allows it to leverage advanced homomorphic encryption capabilities while adding tensor-specific operations and abstractions.