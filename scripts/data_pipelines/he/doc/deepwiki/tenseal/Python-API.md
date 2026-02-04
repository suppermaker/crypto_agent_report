# Python API

> **Relevant source files**
> * [tenseal/__init__.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py)
> * [tenseal/binding.cpp](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp)
> * [tenseal/proto/tensors.proto](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/proto/tensors.proto)
> * [tenseal/tensors/__init__.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/tensors/__init__.py)
> * [tests/python/tenseal/test_enc_dec.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/test_enc_dec.py)

The TenSEAL Python API provides a user-friendly interface for performing homomorphic encryption operations on tensors. This page documents the Python interfaces available in TenSEAL, focusing on the core classes, encryption schemes, and operations. For more details about the homomorphic encryption schemes used, see [Homomorphic Encryption Schemes](/OpenMined/TenSEAL/2.1-homomorphic-encryption-schemes).

## Overview of the Python API

TenSEAL's Python API is built on top of a C++ core library, exposed through Python bindings. The API provides a set of classes and functions for creating encrypted tensors, performing operations on them, and managing encryption contexts.

```mermaid
flowchart TD

subgraph Microsoft_SEAL ["Microsoft SEAL"]
end

subgraph C_Binding_Layer ["C++ Binding Layer"]
end

subgraph TenSEAL_Python_API ["TenSEAL Python API"]
end

subgraph Python_User_Code ["Python User Code"]
end

UserCode["User Code"]
TensealModule["tenseal Module"]
Context["Context"]
Tensors["Tensors"]
BFVVector["BFVVector (integers)"]
CKKSVector["CKKSVector (real numbers)"]
BFVTensor["BFVTensor (multi-dimensional integers)"]
CKKSTensor["CKKSTensor (multi-dimensional real numbers)"]
PlainTensor["PlainTensor (plaintext data)"]
Util["Utility Functions"]
TenSEALContext["_ts_cpp.TenSEALContext"]
CPP_BFVVector["_ts_cpp.BFVVector"]
CPP_CKKSVector["_ts_cpp.CKKSVector"]
CPP_BFVTensor["_ts_cpp.BFVTensor"]
CPP_CKKSTensor["_ts_cpp.CKKSTensor"]
SEAL["SEAL Library"]

    UserCode --> TensealModule
    TensealModule --> Context
    TensealModule --> Tensors
    Tensors --> BFVVector
    Tensors --> CKKSVector
    Tensors --> BFVTensor
    Tensors --> CKKSTensor
    Tensors --> PlainTensor
    TensealModule --> Util
    Context --> TenSEALContext
    TenSEALContext --> SEAL
```

Sources: [tenseal/__init__.py L1-L170](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L1-L170)

 [tenseal/binding.cpp L16-L715](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L16-L715)

## Key Components

### Context

The `Context` class is the entry point for all encryption operations. It manages encryption parameters, keys, and configuration options.

```
import tenseal as ts

# Create a context for BFV (integer operations)
context_bfv = ts.context(
    ts.SCHEME_TYPE.BFV,
    poly_modulus_degree=8192,
    plain_modulus=1032193,
    coeff_mod_bit_sizes=[]
)

# Create a context for CKKS (real number operations)
context_ckks = ts.context(
    ts.SCHEME_TYPE.CKKS,
    poly_modulus_degree=8192,
    coeff_mod_bit_sizes=[60, 40, 40, 60]
)
context_ckks.global_scale = 2**40
```

Main features of the Context class:

* Creation of encryption contexts for BFV and CKKS schemes
* Key management (generating and storing encryption, public, secret, and Galois keys)
* Setting global parameters like scale for CKKS
* Automatic operations like relinearization and rescaling

Sources: [tenseal/binding.cpp L28-L117](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L28-L117)

 [tenseal/__init__.py L10-L71](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L10-L71)

### Tensor Types

TenSEAL provides several tensor types to work with different kinds of data:

```mermaid
classDiagram
    class PlainTensor {
        +data
        +shape()
        +reshape()
        +tolist()
    }
    class BFVVector {
        +size()
        +decrypt()
        +add()/add_()
        +sub()/sub_()
        +mul()/mul_()
        +dot()
        +polyval()
        +sum()
    }
    class CKKSVector {
        +size()
        +decrypt()
        +add()/add_()
        +sub()/sub_()
        +mul()/mul_()
        +neg()/neg_()
        +square()/square_()
        +pow()/pow_()
        +dot()
        +polyval()
        +matmul()
        +sum()
    }
    class BFVTensor {
        +decrypt()
        +add()/add_()
        +sub()/sub_()
        +mul()/mul_()
        +shape()
        +reshape()
        +sum()
        +sum_batch()
    }
    class CKKSTensor {
        +decrypt()
        +add()/add_()
        +sub()/sub_()
        +mul()/mul_()
        +neg()/neg_()
        +square()/square_()
        +pow()/pow_()
        +dot()
        +matmul()
        +shape()
        +reshape()
        +sum()
        +sum_batch()
    }
```

Each tensor type provides specific functionality:

* **PlainTensor**: Stores plaintext data in tensor format
* **BFVVector**: Vector of integers encrypted with BFV scheme
* **CKKSVector**: Vector of real numbers encrypted with CKKS scheme
* **BFVTensor**: Multi-dimensional tensor of integers encrypted with BFV scheme
* **CKKSTensor**: Multi-dimensional tensor of real numbers encrypted with CKKS scheme

Sources: [tenseal/tensors/__init__.py L1-L14](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/tensors/__init__.py#L1-L14)

 [tenseal/binding.cpp L120-L714](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L120-L714)

## Basic Usage

### Creating Encrypted Tensors

```
import tenseal as ts
import numpy as np

# Create a context for CKKS scheme
context = ts.context(
    ts.SCHEME_TYPE.CKKS,
    poly_modulus_degree=8192,
    coeff_mod_bit_sizes=[60, 40, 40, 60]
)
context.global_scale = 2**40
context.generate_galois_keys()

# Create encrypted vector with real numbers
vec = [0.1, 0.2, 0.3, 0.4]
enc_vector = ts.ckks_vector(context, vec)

# Create encrypted multi-dimensional tensor
matrix = [[1.0, 2.0], [3.0, 4.0]]
plain_tensor = ts.plain_tensor(matrix)
enc_tensor = ts.ckks_tensor(context, plain_tensor)

# Create integer vectors with BFV
bfv_context = ts.context(ts.SCHEME_TYPE.BFV, 8192, 1032193, [])
bfv_vector = ts.bfv_vector(bfv_context, [1, 2, 3, 4])
```

Sources: [tests/python/tenseal/test_enc_dec.py L22-L95](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/test_enc_dec.py#L22-L95)

 [tenseal/__init__.py L84-L86](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L84-L86)

 [tenseal/__init__.py L100-L102](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L100-L102)

 [tenseal/__init__.py L116-L118](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L116-L118)

 [tenseal/__init__.py L132-L134](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L132-L134)

### Basic Operations

TenSEAL supports various homomorphic operations on encrypted tensors:

#### Arithmetic Operations

```
# Addition
result1 = enc_vector + enc_vector  # Add two encrypted vectors
result2 = enc_vector + 5.0  # Add a scalar
result3 = enc_vector + [1.0, 2.0, 3.0, 4.0]  # Add a plain vector

# Subtraction
result4 = enc_vector - enc_vector
result5 = enc_vector - 3.0
result6 = enc_vector - [1.0, 2.0, 3.0, 4.0]

# Multiplication
result7 = enc_vector * enc_vector
result8 = enc_vector * 2.0
result9 = enc_vector * [1.0, 2.0, 3.0, 4.0]

# In-place operations
enc_vector += enc_vector  # Same as enc_vector.add_(enc_vector)
enc_vector -= 3.0  # Same as enc_vector.sub_plain_(3.0)
enc_vector *= [1.0, 2.0, 3.0, 4.0]  # Same as enc_vector.mul_plain_([1.0, 2.0, 3.0, 4.0])
```

Sources: [tenseal/binding.cpp L185-L286](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L185-L286)

 [tenseal/binding.cpp L332-L487](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L332-L487)

### Decryption

```
# Decrypt an encrypted vector
decrypted_vec = enc_vector.decrypt()

# Decrypt using a specific secret key
secret_key = context.secret_key()
decrypted_with_key = enc_vector.decrypt(secret_key)

# Decrypt a tensor
decrypted_tensor = enc_tensor.decrypt()
```

Sources: [tenseal/binding.cpp L177-L184](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L177-L184)

 [tenseal/binding.cpp L320-L325](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L320-L325)

## Advanced Operations

### Vector Operations

```
# Dot product
vec1 = ts.ckks_vector(context, [1.0, 2.0, 3.0, 4.0])
vec2 = ts.ckks_vector(context, [5.0, 6.0, 7.0, 8.0])
dot_result = vec1.dot(vec2)  # Encrypted dot product

# Dot product with plain vector
plain_dot = vec1.dot([5.0, 6.0, 7.0, 8.0])

# Sum of elements
sum_result = vec1.sum()

# Polynomial evaluation
# Evaluates 3x^2 + 2x + 1
poly_result = vec1.polyval([1, 2, 3])
```

Sources: [tenseal/binding.cpp L374-L381](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L374-L381)

 [tenseal/binding.cpp L382-L383](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L382-L383)

### Matrix Operations

```
# Matrix multiplication
matrix = [[1.0, 2.0], [3.0, 4.0], [5.0, 6.0], [7.0, 8.0]]
matmul_result = vec1.matmul(matrix)  # Or vec1.mm(matrix)

# Matrix multiplication with in-place operations
vec1.matmul_(matrix)  # Or vec1.mm_(matrix)

# Matrix-matrix multiplication with tensors
tensor1 = ts.ckks_tensor(context, ts.plain_tensor([[1.0, 2.0], [3.0, 4.0]]))
tensor2 = ts.ckks_tensor(context, ts.plain_tensor([[5.0, 6.0], [7.0, 8.0]]))
result = tensor1.matmul(tensor2)  # Or tensor1 @ tensor2

# Convolution operation
encoded_image, windows_nb = ts.im2col_encoding(
    context, image_tensor, kernel_height, kernel_width, stride
)
conv_result = encoded_image.conv2d_im2col(kernel_weights, windows_nb)
```

Sources: [tenseal/binding.cpp L384-L387](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L384-L387)

 [tenseal/binding.cpp L388-L397](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L388-L397)

 [tenseal/binding.cpp L619-L626](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L619-L626)

 [tenseal/__init__.py L14-L40](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L14-L40)

## Serialization

TenSEAL provides methods to serialize and deserialize encrypted objects for storage or transmission:

```
# Serialize context
context_data = context.serialize(
    save_public_key=True, 
    save_secret_key=True,
    save_galois_keys=True,
    save_relin_keys=True
)

# Serialize encrypted vector
vector_data = enc_vector.serialize()

# Load context
loaded_context = ts.context_from(context_data)

# Load encrypted vector with context
loaded_vector = ts.ckks_vector_from(loaded_context, vector_data)

# Lazy loading (without a context)
lazy_vector = ts.lazy_ckks_vector_from(vector_data)
lazy_vector.link_context(loaded_context)  # Link context when needed
```

Sources: [tenseal/binding.cpp L100-L107](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L100-L107)

 [tenseal/binding.cpp L492-L493](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L492-L493)

 [tenseal/__init__.py L68-L71](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L68-L71)

 [tenseal/__init__.py L105-L113](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L105-L113)

## Workflow Example

This diagram illustrates the typical workflow for using TenSEAL's Python API:

```mermaid
sequenceDiagram
  participant User
  participant API
  participant Context
  participant Vector
  participant SEAL

  User->API: Create context
  API->Context: Initialize parameters
  Context->SEAL: Setup encryption scheme
  User->API: Generate keys
  API->Context: context.generate_galois_keys()
  Context->SEAL: Generate Galois keys
  API->Context: context.generate_relin_keys()
  Context->SEAL: Generate relinearization keys
  User->API: Create encrypted vector
  API->Vector: ts.ckks_vector(context, data)
  Vector->Context: Get encryption parameters
  Context->SEAL: Encrypt data
  User->API: Perform operations (vec1 + vec2)
  API->Vector: vec1.add(vec2)
  Vector->Context: Get evaluation keys
  Context->SEAL: Perform homomorphic addition
  User->API: Decrypt result
  API->Vector: result.decrypt()
  Vector->Context: Get secret key
  Context->SEAL: Decrypt data
  Vector->API: Return decrypted data
  API->User: Return result
```

Sources: [tenseal/binding.cpp L28-L117](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L28-L117)

 [tenseal/binding.cpp L163-L268](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L163-L268)

 [tenseal/binding.cpp L295-L500](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L295-L500)

## API Table Reference

### Main Module Functions

| Function | Description |
| --- | --- |
| `ts.context()` | Create an encryption context |
| `ts.context_from()` | Load a context from serialized data |
| `ts.plain_tensor()` | Create a plaintext tensor |
| `ts.bfv_vector()` | Create a BFV encrypted vector |
| `ts.ckks_vector()` | Create a CKKS encrypted vector |
| `ts.bfv_tensor()` | Create a BFV encrypted tensor |
| `ts.ckks_tensor()` | Create a CKKS encrypted tensor |
| `ts.im2col_encoding()` | Encode an image for convolution operations |

Sources: [tenseal/__init__.py L14-L145](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L14-L145)

### Context Methods

| Method | Description |
| --- | --- |
| `context.global_scale` | Get/set the global scale for CKKS |
| `context.auto_relin` | Get/set automatic relinearization |
| `context.auto_rescale` | Get/set automatic rescaling |
| `context.auto_mod_switch` | Get/set automatic modulus switching |
| `context.generate_galois_keys()` | Generate Galois keys |
| `context.generate_relin_keys()` | Generate relinearization keys |
| `context.make_context_public()` | Prepare context for public key encryption |
| `context.serialize()` | Serialize the context |

Sources: [tenseal/binding.cpp L38-L115](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L38-L115)

### Vector/Tensor Common Operations

| Operation | Description |
| --- | --- |
| `decrypt()` | Decrypt to plaintext |
| `add()/add_()` | Add another encrypted tensor |
| `sub()/sub_()` | Subtract another encrypted tensor |
| `mul()/mul_()` | Multiply with another encrypted tensor |
| `add_plain()/add_plain_()` | Add plaintext value/tensor |
| `sub_plain()/sub_plain_()` | Subtract plaintext value/tensor |
| `mul_plain()/mul_plain_()` | Multiply with plaintext value/tensor |
| `sum()/sum_()` | Sum elements along an axis |
| `serialize()` | Serialize the encrypted tensor |
| `copy()` | Create a deep copy |

Sources: [tenseal/binding.cpp L177-L286](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L177-L286)

 [tenseal/binding.cpp L320-L487](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L320-L487)

 [tenseal/binding.cpp L546-L714](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/binding.cpp#L546-L714)