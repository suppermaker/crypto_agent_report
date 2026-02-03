# Encrypted Vectors

> **Relevant source files**
> * [tenseal/BUILD](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/BUILD)
> * [tenseal/cpp/tensors/bfvvector.cpp](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/bfvvector.cpp)
> * [tenseal/cpp/tensors/ckksvector.cpp](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckksvector.cpp)
> * [tenseal/cpp/tensors/encrypted_vector.h](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/encrypted_vector.h)
> * [tenseal/cpp/tensors/utils/utils.cpp](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/utils/utils.cpp)
> * [tenseal/cpp/tensors/utils/utils.h](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/utils/utils.h)
> * [tenseal/tensors/BUILD](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/tensors/BUILD)
> * [tenseal/tensors/bfvvector.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/tensors/bfvvector.py)
> * [tenseal/tensors/ckksvector.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/tensors/ckksvector.py)
> * [tests/cpp/tensors/bfvvector_test.cpp](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/cpp/tensors/bfvvector_test.cpp)
> * [tests/cpp/tensors/ckksvector_test.cpp](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/cpp/tensors/ckksvector_test.cpp)
> * [tests/python/tenseal/tensors/test_bfv_vector.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_bfv_vector.py)
> * [tests/python/tenseal/tensors/test_ckks_vector.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_ckks_vector.py)

## Purpose and Scope

This document describes the encrypted vector implementations in TenSEAL, which provide homomorphic operations on one-dimensional data structures. TenSEAL offers two main vector implementations:

1. `BFVVector`: For encrypted integer vector operations
2. `CKKSVector`: For encrypted floating-point vector operations

For multi-dimensional encrypted data, see [Encrypted Tensors](/OpenMined/TenSEAL/3.3-encrypted-tensors).

## Vector Class Hierarchy

```mermaid
classDiagram
    class EncryptedTensor {
        +decrypt()
        +save()/load()
        +copy()/deepcopy()
    }
    class EncryptedVector {
        +size() : : int
        +chunked_size() : : vector
        +ciphertext_size() : : vector
        +ciphertext() : : vector
        +replicate_first_slot()
        +broadcast_or_throw()
        +enc_matmul_plain()
        +conv2d_im2col()
        +polyval()
    }
    class BFVVector {
        +prepare_context()
        +encrypt()/decrypt()
        +add()/sub()/mul()
        +add_plain()/sub_plain()/mul_plain()
        +dot()/dot_plain()
        +sum()
        +power()/square()
        +negate()
    }
    class CKKSVector {
        +prepare_context()
        +encrypt()/decrypt()
        +add()/sub()/mul()
        +add_plain()/sub_plain()/mul_plain()
        +dot()/dot_plain()
        +sum()
        +power()/square()
        +negate()
        +scale()
    }
    EncryptedTensor -- EncryptedVector
    EncryptedVector -- BFVVector
    EncryptedVector -- CKKSVector
```

TenSEAL's encrypted vector implementations derive from the `EncryptedVector` class, which itself specializes the `EncryptedTensor` interface for one-dimensional operations. The `EncryptedVector` class provides common vector functionality, while the BFV and CKKS vector implementations handle the scheme-specific operations.

Sources: [tenseal/cpp/tensors/encrypted_vector.h L1-L291](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/encrypted_vector.h#L1-L291)

## Encrypted Vector Base Class

The `EncryptedVector` template class provides core functionality for all encrypted vector types:

```mermaid
flowchart TD

subgraph EncryptedVector_Interface ["EncryptedVector Interface"]
end

Size["size() - Returns vector size"]
ChunkedSize["chunked_size() - Returns size of each chunk"]
CiphertextSize["ciphertext_size() - Information about ciphertext"]
Replicate["replicate_first_slot() - Replicates first slot n times"]
Broadcast["broadcast_or_throw() - Matches vector sizes"]
MatMul["enc_matmul_plain() - Matrix multiplication with plain vector"]
Conv["conv2d_im2col() - Image Block to Columns operation"]
PolyVal["polyval() - Polynomial evaluation"]
DiagCTVectorMatmul["diagonal_ct_vector_matmul() - Matrix multiplication"]
```

Key capabilities of the base class include:

* Size management for vectors that may span multiple ciphertexts
* Vector replication operations
* Size matching for binary operations
* Matrix and convolution operations
* Polynomial evaluation

Sources: [tenseal/cpp/tensors/encrypted_vector.h L50-L291](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/encrypted_vector.h#L50-L291)

## Vector Implementations

### BFVVector (Integer Vectors)

`BFVVector` implements homomorphic operations on integer vectors using the BFV encryption scheme.

```mermaid
sequenceDiagram
  participant App
  participant BFV
  participant Ctx
  participant SEAL

  App->BFV: Create(context, vector<int64_t>)
  BFV->Ctx: prepare_context(context)
  BFV->Ctx: slot_count<BatchEncoder>()
  BFV->Ctx: Split into chunks if needed
  Ctx->SEAL: encrypt(ctx, chunk)
  BFV->Ctx: encode<BatchEncoder>(data)
  Ctx->SEAL: BatchEncoder::encode
  BFV-->App: encrypt(plaintext)
  App->BFV: Encryptor::encrypt
  BFV->Ctx: Return encrypted vector
  Ctx->SEAL: operation(other_vector)
  BFV-->App: Perform operation (add/mul/etc.)
  App->BFV: evaluator->operation
  BFV->Ctx: Evaluator::operation
  Ctx->SEAL: Return result vector
  BFV->Ctx: decrypt()
  Ctx->SEAL: decrypt(*secret_key)
  BFV-->App: Decryptor::decrypt
```

Key features:

* Operates on integer vectors
* Uses SEAL's BatchEncoder for encoding integers
* Supports chunking for vectors larger than the polynomial modulus degree
* Automatic memory management via shared pointers
* Supports serialization for storage and transmission

Sources: [tenseal/cpp/tensors/bfvvector.cpp L1-L510](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/bfvvector.cpp#L1-L510)

### CKKSVector (Floating-Point Vectors)

`CKKSVector` implements homomorphic operations on floating-point vectors using the CKKS encryption scheme.

```mermaid
sequenceDiagram
  participant App
  participant CKKS
  participant Ctx
  participant SEAL

  App->CKKS: Create(context, vector<double>, scale)
  CKKS->Ctx: link_tenseal_context(context)
  CKKS->Ctx: slot_count<CKKSEncoder>()
  CKKS->Ctx: Split into chunks if needed
  Ctx->SEAL: encrypt(ctx, scale, chunk)
  CKKS->Ctx: encode<CKKSEncoder>(data, scale)
  Ctx->SEAL: CKKSEncoder::encode
  CKKS-->App: encrypt(plaintext)
  App->CKKS: Encryptor::encrypt
  CKKS->Ctx: Return encrypted vector
  Ctx->SEAL: operation(other_vector)
  CKKS-->App: auto_same_mod() if needed
  App->CKKS: evaluator->operation
  CKKS->Ctx: Evaluator::operation
  Ctx->SEAL: auto_relin() if needed
  CKKS->Ctx: auto_rescale() if needed
  Ctx->SEAL: Return result vector
  CKKS-->App: decrypt()
```

Key features:

* Operates on floating-point vectors
* Uses SEAL's CKKSEncoder for encoding real numbers
* Manages scale parameter for controlling precision
* Handles rescaling and modulus switching automatically
* Supports chunking for vectors larger than the polynomial modulus degree
* Supports advanced operations like matrix multiplication and convolution

Sources: [tenseal/cpp/tensors/ckksvector.cpp L1-L644](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckksvector.cpp#L1-L644)

## Common Operations

Both vector implementations support a consistent set of homomorphic operations:

| Operation | Method | Description |
| --- | --- | --- |
| Negate | `negate_inplace()` | Negates all elements |
| Square | `square_inplace()` | Squares all elements |
| Power | `power_inplace(power)` | Raises elements to a power |
| Add | `add_inplace(vector)` | Adds another encrypted vector |
| Add plain | `add_plain_inplace(value/vector)` | Adds plaintext value or vector |
| Subtract | `sub_inplace(vector)` | Subtracts another encrypted vector |
| Subtract plain | `sub_plain_inplace(value/vector)` | Subtracts plaintext value or vector |
| Multiply | `mul_inplace(vector)` | Multiplies by another encrypted vector |
| Multiply plain | `mul_plain_inplace(value/vector)` | Multiplies by plaintext value or vector |
| Dot product | `dot_inplace(vector)` | Dot product with another vector |
| Dot product plain | `dot_plain_inplace(vector)` | Dot product with plaintext vector |
| Sum | `sum_inplace()` | Sums all elements |
| Polynomial eval | `polyval_inplace(coefficients)` | Evaluates polynomial at each vector element |
| Replicate first slot | `replicate_first_slot_inplace(n)` | Replicates first value n times |

Each operation has both an in-place version (modifying the current vector) and a version that returns a new vector.

Sources:

* [tenseal/cpp/tensors/bfvvector.cpp L141-L440](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/bfvvector.cpp#L141-L440)
* [tenseal/cpp/tensors/ckksvector.cpp L148-L567](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckksvector.cpp#L148-L567)

## Advanced Operations

### Vector-Matrix Operations

CKKSVector provides specialized operations for matrix computations:

```mermaid
flowchart TD

subgraph Matrix_Operations ["Matrix Operations"]
end

MatMulPlain["matmul_plain() - Vector-matrix multiplication"]
EncMatMulPlain["enc_matmul_plain() - Encrypted matrix multiplication"]
DiagMethod["diagonal_ct_vector_matmul() - Using diagonalization technique"]
```

The matrix multiplication is implemented using a variant of the diagonal method described by Halevi & Shoup, allowing efficient matrix operations while maintaining encryption.

Sources: [tenseal/cpp/tensors/encrypted_vector.h L151-L252](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/encrypted_vector.h#L151-L252)

 [tenseal/cpp/tensors/ckksvector.cpp L374-L517](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckksvector.cpp#L374-L517)

### Convolution Operations

CKKSVector also supports convolution operations:

```mermaid
flowchart TD

subgraph Convolution_Operations ["Convolution Operations"]
end

Conv2dIm2col["conv2d_im2col() - Convolution using image-to-column"]
Im2colProcess["Flattens kernel → Uses enc_matmul_plain"]
```

The convolution implementation uses the im2col (image-to-column) approach to transform the convolution into a matrix multiplication.

Sources: [tenseal/cpp/tensors/ckksvector.cpp L441-L459](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckksvector.cpp#L441-L459)

### Polynomial Evaluation

Both vector implementations support polynomial evaluation:

```mermaid
flowchart TD

subgraph Polynomial_Evaluation ["Polynomial Evaluation"]
end

PolyEval["polyval() - Evaluates polynomial at each vector element"]
ComputeTerm["compute_polynomial_term() - Helper for efficient computation"]
PowerOpt["Optimizes by computing powers of 2 of x"]
```

The polynomial evaluation uses an efficient approach, pre-computing squares of the input and using those to build higher powers.

Sources:

* [tenseal/cpp/tensors/bfvvector.cpp L353-L405](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/bfvvector.cpp#L353-L405)
* [tenseal/cpp/tensors/ckksvector.cpp L387-L439](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckksvector.cpp#L387-L439)
* [tenseal/cpp/tensors/utils/utils.h L36-L57](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/utils/utils.h#L36-L57)

## Python Interface

TenSEAL provides Python wrappers for both BFVVector and CKKSVector:

```mermaid
flowchart TD

subgraph Python_Interface ["Python Interface"]
end

PyCKKS["CKKSVector class"]
PyMethods["Methods matching C++ interface"]
PyOperators["Operator overloading (+, -, *, @)"]
PyBFV["BFVVector class"]

    PyCKKS --> PyMethods
    PyCKKS --> PyOperators
    PyBFV --> PyMethods
```

The Python interface provides convenient wrappers around the C++ functionality, including operator overloading for natural syntax:

```
# Example (pseudocode)
encrypted_vector1 + encrypted_vector2  # calls add()
encrypted_vector * 5                   # calls mul_plain()
encrypted_vector @ matrix              # calls matmul()
```

Sources:

* [tenseal/tensors/bfvvector.py L1-L126](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/tensors/bfvvector.py#L1-L126)
* [tenseal/tensors/ckksvector.py L1-L214](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/tensors/ckksvector.py#L1-L214)

## Serialization and Lazy Loading

Both vector implementations support serialization and deserialization for storage and transmission:

```mermaid
flowchart TD

subgraph Lazy_Loading ["Lazy Loading"]
end

subgraph Serialization ["Serialization"]
end

Save["save() - Serializes to string"]
Load["load(string) - Deserializes from string"]
SaveProto["save_proto() - Creates protobuf"]
LoadProto["load_proto() - Loads from protobuf"]
LazyBuffer["_lazy_buffer - For delayed context binding"]
LinkContext["link_context() - Connects to context"]

    Save --> SaveProto
    Load --> LoadProto
    Load --> LazyBuffer
    LazyBuffer --> LinkContext
```

Lazy loading allows vectors to be deserialized without immediately binding to a context, which can be done later with `link_context()`.

Sources:

* [tenseal/cpp/tensors/bfvvector.cpp L442-L499](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/bfvvector.cpp#L442-L499)
* [tenseal/cpp/tensors/ckksvector.cpp L569-L642](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckksvector.cpp#L569-L642)

## Vector Chunking

For vectors larger than the polynomial modulus degree, TenSEAL automatically chunks them into multiple ciphertexts:

```mermaid
flowchart TD

subgraph Vector_Chunking ["Vector Chunking"]
end

Chunks["_ciphertexts - Vector of ciphertexts"]
Sizes["_sizes - Size of each chunk"]
Operations["Operations apply to each chunk"]
```

This chunking is mostly transparent to users but can affect which operations are available. Operations like `matmul_plain` and `replicate_first_slot` can only be used on vectors small enough to fit in a single ciphertext.

Sources:

* [tenseal/cpp/tensors/bfvvector.cpp L24-L40](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/bfvvector.cpp#L24-L40)
* [tenseal/cpp/tensors/ckksvector.cpp L24-L44](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckksvector.cpp#L24-L44)