# Core Components

> **Relevant source files**
> * [tenseal/__init__.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py)
> * [tenseal/binding.cpp](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp)
> * [tenseal/proto/tensors.proto](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/proto/tensors.proto)
> * [tenseal/tensors/__init__.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/tensors/__init__.py)
> * [tests/python/tenseal/test_enc_dec.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/test_enc_dec.py)

This page provides an overview of the primary components that make up TenSEAL, a library for homomorphic encryption operations on tensors. These core components are the building blocks that enable privacy-preserving computations on encrypted data.

For information about the overall architecture, see [Architecture](/OpenMined/TenSEAL/2-architecture). For details on the specific encryption schemes, see [Homomorphic Encryption Schemes](/OpenMined/TenSEAL/2.1-homomorphic-encryption-schemes).

## Component Overview

TenSEAL is built around several key components that work together to provide homomorphic encryption functionality for tensor operations:

```mermaid
flowchart TD

subgraph Core_Components ["Core Components"]
end

Context["TenSEALContext"]
EncryptedVectors["Encrypted Vectors"]
EncryptedTensors["Encrypted Tensors"]
PlainT["PlainTensor"]
BFVVec["BFVVector (integers)"]
CKKSVec["CKKSVector (floating-point)"]
BFVTen["BFVTensor (integers)"]
CKKSTen["CKKSTensor (floating-point)"]
Serialization["Serialization System"]

    Context --> EncryptedVectors
    Context --> EncryptedTensors
    Context --> PlainT
    EncryptedVectors --> BFVVec
    EncryptedVectors --> CKKSVec
    EncryptedTensors --> BFVTen
    EncryptedTensors --> CKKSTen
    BFVVec --> Serialization
    CKKSVec --> Serialization
    BFVTen --> Serialization
    CKKSTen --> Serialization
    Context --> Serialization
```

Sources: [tenseal/__init__.py L1-L170](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L1-L170)

 [tenseal/binding.cpp L16-L120](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L16-L120)

## TenSEALContext

The `TenSEALContext` is the central component in TenSEAL. It manages encryption parameters and cryptographic keys, and provides the foundation for all encryption operations.

### Key Features

* **Scheme Selection**: Supports both BFV (for integers) and CKKS (for real numbers) schemes
* **Key Management**: Handles public keys, secret keys, relinearization keys, and Galois keys
* **Encryption Parameters**: Controls polynomial modulus degree, coefficient modulus, and other parameters
* **Automation Controls**: Provides flags for automatic relinearization, rescaling, and modulus switching

```mermaid
classDiagram
    class TenSEALContext {
        +global_scale : double
        +auto_relin : bool
        +auto_rescale : bool
        +auto_mod_switch : bool
        +seal_context()
        +encryptor()
        +decryptor()
        +public_key()
        +secret_key()
        +relin_keys()
        +galois_keys()
        +has_public_key()
        +has_secret_key()
        +has_relin_keys()
        +has_galois_keys()
        +is_public()
        +is_private()
        +make_context_public()
        +generate_galois_keys()
        +generate_relin_keys()
        +serialize()
        +deserialize()
    }
```

Sources: [tenseal/binding.cpp L28-L118](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L28-L118)

 [tenseal/enc_context.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/enc_context.py)

### Context Creation

Contexts can be created with different encryption schemes and parameters:

```
# BFV context (for integers)
context = ts.context(
    ts.SCHEME_TYPE.BFV,
    poly_modulus_degree=8192,
    plain_modulus=1032193
)

# CKKS context (for floating-point)
context = ts.context(
    ts.SCHEME_TYPE.CKKS,
    poly_modulus_degree=8192,
    coeff_mod_bit_sizes=[60, 40, 40, 60]
)
```

Sources: [tenseal/binding.cpp L152-L159](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L152-L159)

 [tenseal/binding.cpp L288-L294](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L288-L294)

 [tests/python/tenseal/test_enc_dec.py L27-L28](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/test_enc_dec.py#L27-L28)

 [tests/python/tenseal/test_enc_dec.py L67-L74](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/test_enc_dec.py#L67-L74)

## Encrypted Vectors

TenSEAL provides two main classes for encrypted vector operations: `BFVVector` for integers and `CKKSVector` for floating-point values.

### BFVVector

`BFVVector` encrypts and operates on integer vectors using the BFV homomorphic encryption scheme.

#### Key Operations

* **Arithmetic**: Addition, subtraction, multiplication (with both encrypted and plaintext values)
* **Vector Operations**: Dot products, polynomial evaluation, sum
* **Serialization**: Save and load encrypted vectors

```mermaid
flowchart TD

subgraph BFVVector_Operations ["BFVVector Operations"]
end

Create["Create vector"]
Encrypt["Encrypt data"]
Operations["Perform operations"]
Decrypt["Decrypt result"]
Add["add/add_plain"]
Sub["sub/sub_plain"]
Mul["mul/mul_plain"]
Dot["dot/dot_plain"]
Poly["polyval"]
Sum["sum"]

    Create --> Encrypt
    Encrypt --> Operations
    Operations --> Decrypt
    Operations --> Add
    Operations --> Sub
    Operations --> Mul
    Operations --> Dot
    Operations --> Poly
    Operations --> Sum
```

Sources: [tenseal/binding.cpp L151-L285](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L151-L285)

### CKKSVector

`CKKSVector` encrypts and operates on floating-point vectors using the CKKS homomorphic encryption scheme.

#### Key Operations

* **Arithmetic**: Addition, subtraction, multiplication, negation, powers (with both encrypted and plaintext values)
* **Vector Operations**: Dot products, polynomial evaluation, sum
* **Matrix Operations**: Matrix multiplication, convolution
* **Scaling**: Control precision through scale parameters

```mermaid
flowchart TD

subgraph CKKSVector_Operations ["CKKSVector Operations"]
end

Create["Create vector"]
Encrypt["Encrypt data"]
Operations["Perform operations"]
Decrypt["Decrypt result"]
BasicOps["Basic operations"]
VectorOps["Vector operations"]
MatrixOps["Matrix operations"]
Add["add/add_plain"]
Sub["sub/sub_plain"]
Mul["mul/mul_plain"]
Neg["neg"]
Pow["pow"]
Dot["dot"]
Poly["polyval"]
Sum["sum"]
MM["matmul/mm"]
Conv["conv2d_im2col"]

    Create --> Encrypt
    Encrypt --> Operations
    Operations --> Decrypt
    Operations --> BasicOps
    Operations --> VectorOps
    Operations --> MatrixOps
    BasicOps --> Add
    BasicOps --> Sub
    BasicOps --> Mul
    BasicOps --> Neg
    BasicOps --> Pow
    VectorOps --> Dot
    VectorOps --> Poly
    VectorOps --> Sum
    MatrixOps --> MM
    MatrixOps --> Conv
```

Sources: [tenseal/binding.cpp L287-L505](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L287-L505)

## Encrypted Tensors

For multi-dimensional data, TenSEAL provides `BFVTensor` and `CKKSTensor` classes, which extend vector functionality to tensors of arbitrary dimensions.

### BFVTensor and CKKSTensor

Both tensor implementations share similar interfaces but operate on different data types:

* **BFVTensor**: For integer tensor operations
* **CKKSTensor**: For floating-point tensor operations

#### Key Features

* **Shape Management**: Shape control, reshaping, broadcasting, transpose
* **Tensor Operations**: Element-wise operations, matrix multiplication, dot products
* **Batch Processing**: Efficient parallel processing of multiple tensors
* **Serialization**: Save and load encrypted tensors

```mermaid
classDiagram
    class EncryptedTensor {
        +decrypt()
        +add()/add_plain()
        +sub()/sub_plain()
        +mul()/mul_plain()
        +sum()/sum_batch()
        +shape()
        +reshape()/reshape_()
        +broadcast()/broadcast_()
        +transpose()/transpose_()
        +serialize()
    }
    class CKKSTensor {
        +scale
        +neg()/neg_()
        +square()/square_()
        +pow()/pow_()
        +polyval()/polyval_()
        +dot()/dot_()
        +matmul()/matmul_()
    }
    class BFVTensor {
        +neg()/neg_()
        +square()/square_()
        +pow()/pow_()
        +polyval()/polyval_()
        +dot()/dot_()
    }
    EncryptedTensor -- CKKSTensor
    EncryptedTensor -- BFVTensor
```

Sources: [tenseal/binding.cpp L545-L715](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L545-L715)

 [tenseal/binding.cpp L717-L787](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L717-L787)

## PlainTensor

`PlainTensor` represents unencrypted tensor data and is used both for input to encryption and output from decryption. It serves as the interface between regular tensor operations and homomorphic operations.

### Key Features

* **Shape Management**: Supports multi-dimensional data with flexible shapes
* **Tensor Operations**: Provides methods like `reshape`, `transpose`, and scanning operations
* **Interoperability**: Seamlessly works with encrypted tensors for operations requiring plaintext data

```mermaid
flowchart TD

subgraph PlainTensor_Workflow ["PlainTensor Workflow"]
end

Create["Create PlainTensor"]
Encrypt["Encrypt into BFV/CKKS Tensor"]
PlainOps["Perform plaintext operations"]
PlainOpsWith["Operations with encrypted tensors"]
Decrypt["Decrypt from BFV/CKKS Tensor"]
Result["PlainTensor result"]
Reshape["reshape"]
Transpose["transpose"]
Scan["horizontal/vertical scan"]

    Create --> Encrypt
    Create --> PlainOps
    PlainOps --> PlainOpsWith
    Decrypt --> Result
    PlainOps --> Reshape
    PlainOps --> Transpose
    PlainOps --> Scan
```

Sources: [tenseal/binding.cpp L120-L149](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L120-L149)

 [tenseal/tensors/plaintensor.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/tensors/plaintensor.py)

## Serialization System

TenSEAL includes a comprehensive serialization system that allows all components to be saved to and loaded from binary data. This is crucial for real-world applications where encrypted data needs to be stored or transmitted.

### Key Features

* **Protocol Buffers**: Uses protobuf for efficient binary serialization
* **Context Serialization**: Save/load encryption contexts with optional key inclusion
* **Tensor Serialization**: Save/load encrypted vectors and tensors
* **Lazy Loading**: Support for loading encrypted objects without an immediate context

```mermaid
flowchart TD

subgraph Serialization_System ["Serialization System"]
end

Context["TenSEALContext"]
ContextBytes["Serialized Context"]
RestoredContext["Restored Context"]
Vector["Encrypted Vector"]
VectorBytes["Serialized Vector"]
RestoredVector["Restored Vector"]
LazyVector["Lazy Vector"]
LinkedVector["Vector with Context"]
Tensor["Encrypted Tensor"]
TensorBytes["Serialized Tensor"]
RestoredTensor["Restored Tensor"]

    Context --> ContextBytes
    ContextBytes --> RestoredContext
    Vector --> VectorBytes
    VectorBytes --> RestoredVector
    VectorBytes --> LazyVector
    LazyVector --> LinkedVector
    Tensor --> TensorBytes
    TensorBytes --> RestoredTensor
```

Sources: [tenseal/binding.cpp L100-L110](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L100-L110)

 [tenseal/binding.cpp L272-L284](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L272-L284)

 [tenseal/binding.cpp L492-L504](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L492-L504)

 [tenseal/proto/tensors.proto L1-L42](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/proto/tensors.proto#L1-L42)

## Component Relationships and Workflow

The following diagram illustrates how these components work together in a typical workflow:

```mermaid
sequenceDiagram
  participant App
  participant Context
  participant PlainT
  participant EncVector
  participant EncTensor

  App->Context: Create context with scheme and parameters
  Context-->App: Return initialized context
  App->PlainT: Create plain tensor with data
  App->EncVector: Encrypt data using context
  PlainT->EncVector: Provide data for encryption
  Context->EncVector: Provide encryption parameters
  App->EncVector: Perform homomorphic operations
  EncVector->Context: Use context for operations
  App->EncTensor: Create from vector or directly encrypt
  App->EncTensor: Perform tensor operations
  EncTensor->Context: Use context for operations
  App->EncVector: Decrypt
  EncVector->Context: Use context for decryption
  EncVector-->App: Return decrypted data
  App->EncTensor: Decrypt
  EncTensor->Context: Use context for decryption
  EncTensor-->App: Return decrypted tensor
  App->EncVector: serialize()
  EncVector-->App: Return serialized bytes
  App->EncVector: Store/transmit bytes
```

Sources: [tenseal/__init__.py L1-L170](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L1-L170)

 [tenseal/binding.cpp L16-L715](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L16-L715)

## Mapping to Code Structure

The core components map directly to specific classes in the TenSEAL codebase:

| Component | Primary Class | File Path |
| --- | --- | --- |
| Context | `TenSEALContext` | `tenseal/binding.cpp:36-117` |
| BFV Vector | `BFVVector` | `tenseal/binding.cpp:161-284` |
| CKKS Vector | `CKKSVector` | `tenseal/binding.cpp:295-504` |
| CKKS Tensor | `CKKSTensor` | `tenseal/binding.cpp:546-714` |
| BFV Tensor | `BFVTensor` | `tenseal/binding.cpp:718-787` |
| Plain Tensor | `PlainTensor` | `tenseal/binding.cpp:121-148` |

Sources: [tenseal/binding.cpp L1-L787](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L1-L787)

 [tenseal/tensors/__init__.py L1-L14](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/tensors/__init__.py#L1-L14)

These core components provide the foundation for performing homomorphic encryption operations on tensors in TenSEAL, enabling privacy-preserving computations in machine learning and other applications.