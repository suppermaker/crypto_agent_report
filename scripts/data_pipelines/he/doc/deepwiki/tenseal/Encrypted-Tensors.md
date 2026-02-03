# Encrypted Tensors

> **Relevant source files**
> * [tenseal/cpp/tensors/ckkstensor.cpp](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckkstensor.cpp)
> * [tenseal/cpp/tensors/ckkstensor.h](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckkstensor.h)
> * [tenseal/cpp/tensors/plain_tensor.h](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/plain_tensor.h)
> * [tenseal/cpp/tensors/tensor_storage.h](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/tensor_storage.h)
> * [tests/cpp/tensors/ckkstensor_test.cpp](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/cpp/tensors/ckkstensor_test.cpp)
> * [tests/cpp/tensors/plaintensor_test.cpp](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/cpp/tensors/plaintensor_test.cpp)
> * [tests/python/tenseal/tensors/test_ckks_tensor.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_ckks_tensor.py)

This page documents the encrypted tensor functionality in TenSEAL, which enables operations on multi-dimensional data arrays while keeping them encrypted. TenSEAL's encrypted tensors support various homomorphic operations, such as element-wise arithmetic, matrix multiplication, and polynomial evaluation, all performed on encrypted data without intermediate decryption.

For basic vector operations, see [Encrypted Vectors](/OpenMined/TenSEAL/3.2-encrypted-vectors).

## Class Hierarchy

TenSEAL provides encrypted tensor support through a hierarchical class structure that extends the encrypted vectors discussed in the previous section.

```mermaid
classDiagram
    class EncryptedTensor {
        +decrypt()
        +add()/add_()
        +sub()/sub_()
        +mul()/mul_()
        +negate()/negate_()
        +serialize()/deserialize()
    }
    class EncryptedVector {
    }
    class BFVVector {
    }
    class CKKSVector {
    }
    class BFVTensor {
        +integer operations
        +shape()
        +reshape()
        +transpose()
        +sum()
    }
    class CKKSTensor {
        +floating-point operations
        +shape()
        +reshape()
        +transpose()
        +sum()
        +dot()
        +matmul()
        +polyval()
    }
    EncryptedTensor -- EncryptedVector
    EncryptedVector -- BFVVector
    EncryptedVector -- CKKSVector
    EncryptedTensor -- BFVTensor
    EncryptedTensor -- CKKSTensor
```

Sources: [tenseal/cpp/tensors/ckkstensor.h L13-L194](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckkstensor.h#L13-L194)

 [tenseal/cpp/tensors/ckkstensor.cpp L1-L769](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckkstensor.cpp#L1-L769)

## Tensor Storage

All encrypted tensors use a specialized tensor storage system to manage the multi-dimensional data layout.

```mermaid
flowchart TD

subgraph Plain_vs_Encrypted ["Plain vs Encrypted"]
end

subgraph Tensor_Storage_System ["Tensor Storage System"]
end

TS["TensorStorage<T>"]
XT["xt::xarray (xtensor)"]
PT["PlainTensor<T>"]
ET["EncryptedTensor"]
PTD["PlainTensor<double>"]
PTI["PlainTensor<int64_t>"]
CKT["CKKSTensor"]
BFT["BFVTensor"]

    TS --> XT
    PT --> TS
    ET --> TS
    PT --> PTD
    PT --> PTI
    ET --> CKT
    ET --> BFT
    PTD --> CKT
    PTI --> BFT
    CKT --> PTD
    BFT --> PTI
```

Sources: [tenseal/cpp/tensors/tensor_storage.h L49-L402](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/tensor_storage.h#L49-L402)

 [tenseal/cpp/tensors/plain_tensor.h L16-L265](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/plain_tensor.h#L16-L265)

## CKKS Tensor

`CKKSTensor` provides support for floating-point operations on encrypted data using the CKKS homomorphic encryption scheme. This is the more commonly used tensor implementation due to its support for real numbers.

### Creating CKKS Tensors

A `CKKSTensor` can be created with various dimensions:

```
import tenseal as ts
import numpy as np

# Create a context
context = ts.context(ts.SCHEME_TYPE.CKKS, 8192, coeff_mod_bit_sizes=[60, 40, 40, 60])
context.global_scale = 2**40

# From a 1D array
vector = ts.ckks_tensor(context, [1.0, 2.0, 3.0, 4.0])

# From a 2D array
matrix = ts.ckks_tensor(context, [[1.0, 2.0], [3.0, 4.0]])

# From a multi-dimensional array
tensor = ts.ckks_tensor(context, np.random.randn(2, 3, 4))
```

Sources: [tenseal/cpp/tensors/ckkstensor.cpp L8-L50](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckkstensor.cpp#L8-L50)

### Basic Operations

CKKS tensors support various element-wise arithmetic operations:

```
# Addition
result = tensor1 + tensor2  # Creates a new tensor
tensor1 += tensor2  # In-place addition

# Subtraction
result = tensor1 - tensor2
tensor1 -= tensor2

# Multiplication
result = tensor1 * tensor2
tensor1 *= tensor2

# Operations with plaintext
result = tensor + 5.0
tensor -= 3.0
tensor *= 2.0

# Negation
result = -tensor
tensor.neg_()
```

Sources: [tenseal/cpp/tensors/ckkstensor.cpp L152-L349](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckkstensor.cpp#L152-L349)

### Shape Manipulation

CKKS tensors provide methods to change the tensor shape without affecting the underlying data:

```
# Reshape
new_shape = [2, 6]
reshaped = tensor.reshape(new_shape)  # Creates a new tensor
tensor.reshape_(new_shape)  # In-place reshape

# Transpose
transposed = tensor.transpose()  # Creates a new tensor
tensor.transpose_()  # In-place transpose

# Broadcasting
new_shape = [3, 2, 3, 4]
broadcasted = tensor.broadcast(new_shape)  # Creates a new tensor
tensor.broadcast_(new_shape)  # In-place broadcast
```

Sources: [tenseal/cpp/tensors/ckkstensor.cpp L738-L766](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckkstensor.cpp#L738-L766)

### Advanced Operations

CKKS tensors support several advanced operations:

```
# Sum over an axis
sum_result = tensor.sum(axis=1)

# Dot product
dot_result = vector1.dot(vector2)

# Matrix multiplication
matmul_result = matrix1.matmul(matrix2)
# Or using Python's @ operator
matmul_result = matrix1 @ matrix2

# Polynomial evaluation: p(x) = coefficients[0] + coefficients[1]*x + ... + coefficients[n]*x^n
poly_result = tensor.polyval([1.0, 2.0, 3.0])  # 1.0 + 2.0*x + 3.0*x^2

# Power
squared = tensor.square()  # or tensor ** 2
cubed = tensor ** 3
```

Sources: [tenseal/cpp/tensors/ckkstensor.cpp L351-L630](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckkstensor.cpp#L351-L630)

### Batching

CKKS tensors support batched operations to improve performance:

```
# Create a batched tensor
batched_tensor = ts.ckks_tensor(context, data, batch=True)

# Sum over the batch dimension
sum_batch = batched_tensor.sum_batch()
```

Sources: [tenseal/cpp/tensors/ckkstensor.cpp L391-L401](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckkstensor.cpp#L391-L401)

## Tensor Subscripting

Encrypted tensors support subscripting (slicing) operations similar to NumPy arrays:

```
# Access specific elements or slices
sub_tensor = tensor[1:3, 0:2]  # Creates a new tensor with the slice
first_row = tensor[0]  # Get the first row
```

Sources: [tenseal/cpp/tensors/ckkstensor.cpp L632-L636](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckkstensor.cpp#L632-L636)

 [tests/python/tenseal/tensors/test_ckks_tensor.py L121-L176](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/tensors/test_ckks_tensor.py#L121-L176)

## Serialization

Encrypted tensors can be serialized for storage or transmission:

```
# Save to a string
serialized = tensor.save()

# Load from a string
loaded_tensor = ts.ckks_tensor_from(context, serialized)

# Lazy loading (context can be linked later)
lazy_tensor = ts.lazy_ckks_tensor_from(serialized)
lazy_tensor.link_context(context)
```

Sources: [tenseal/cpp/tensors/ckkstensor.cpp L643-L724](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckkstensor.cpp#L643-L724)

## Performance Considerations

Operations on encrypted tensors have specific performance implications:

1. **Computational Overhead**: Homomorphic operations are significantly more expensive than plaintext operations.
2. **Noise Budget**: Each operation consumes some of the "noise budget" of the ciphertext. When this budget is depleted, the ciphertext can no longer be decrypted correctly.
3. **Automatic Maintenance**: TenSEAL performs automatic rescaling and modulus switching to manage the noise budget.
4. **Parallelization**: Operations are internally parallelized where possible using a thread pool.

## Example: Linear Regression with Encrypted Tensors

This example shows how to perform basic linear regression computations on encrypted data:

```
import tenseal as ts
import numpy as np

# Create a context
context = ts.context(ts.SCHEME_TYPE.CKKS, 8192, coeff_mod_bit_sizes=[60, 40, 40, 60])
context.global_scale = 2**40
context.generate_galois_keys()

# Prepare data
X = np.array([[1, 2], [3, 4], [5, 6]], dtype=float)  # Features
y = np.array([3, 7, 11], dtype=float)  # Target
weights = np.array([1.0, 1.0], dtype=float)  # Initial weights

# Encrypt the data
enc_X = ts.ckks_tensor(context, X)
enc_y = ts.ckks_tensor(context, y)
enc_weights = ts.ckks_tensor(context, weights)

# Compute predictions: y_pred = X @ weights
enc_y_pred = enc_X.matmul(enc_weights.reshape([2, 1])).reshape([3])

# Compute error: error = y_pred - y
enc_error = enc_y_pred - enc_y

# Compute gradient: gradient = X.T @ error
enc_gradient = enc_X.transpose().matmul(enc_error)

# Update weights: weights = weights - learning_rate * gradient
learning_rate = 0.01
enc_weights -= enc_gradient * learning_rate

# Decrypt updated weights
updated_weights = enc_weights.decrypt()
print(f"Updated weights: {updated_weights}")
```

This demonstrates how you can perform machine learning computations while keeping the data encrypted throughout the process.

## BFV Tensor

While this documentation focuses on CKKS tensors for floating-point operations, TenSEAL also provides `BFVTensor` for integer operations. The API is similar, but operations are restricted to integers and there are differences in the supported operations due to the limitations of the BFV encryption scheme.

Sources: [tenseal/cpp/tensors/ckkstensor.h L13-L194](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckkstensor.h#L13-L194)

 [tenseal/cpp/tensors/ckkstensor.cpp L1-L769](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckkstensor.cpp#L1-L769)