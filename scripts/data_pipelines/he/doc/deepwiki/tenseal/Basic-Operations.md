# Basic Operations

> **Relevant source files**
> * [tenseal/__init__.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py)
> * [tenseal/proto/tensors.proto](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/proto/tensors.proto)
> * [tenseal/tensors/__init__.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/tensors/__init__.py)
> * [tests/python/tenseal/test_enc_dec.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/test_enc_dec.py)
> * [tutorials/Tutorial 0 - Getting Started.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb)
> * [tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb)
> * [tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb)
> * [tutorials/Tutorial 3 - Benchmarks.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 3 - Benchmarks.ipynb)
> * [tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb)
> * [tutorials/assets/he-black-box.png](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/assets/he-black-box.png)
> * [tutorials/data/framingham.csv](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/data/framingham.csv)

This page provides an overview of the fundamental operations in TenSEAL, a library for performing homomorphic encryption operations on tensors. These operations form the building blocks for developing privacy-preserving applications using homomorphic encryption. For advanced operations like matrix multiplication and convolution, see [Advanced Operations](/OpenMined/TenSEAL/5.2-advanced-operations).

## Overview of Basic Operations

The core workflow in TenSEAL involves creating an encryption context, encrypting data, performing operations on the encrypted data, and finally decrypting the results when needed.

```mermaid
flowchart TD

A["Create Context"]
B["Encrypt Data"]
C["Perform Operations"]
D["Decrypt Result"]
E["Serialize/Deserialize"]

    A --> B
    B --> C
    C --> D
    B --> E
    E --> C
```

Sources: [tenseal/__init__.py](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py)

 [tutorials/Tutorial 0 - Getting Started.ipynb

56-90](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L56-L90)

## Context Creation and Management

The `TenSEALContext` is the central object that manages encryption parameters and keys. You must create a context before performing any encryption operations.

```

```

### Creating a Context

You can create a context using the `context()` function, specifying the encryption scheme and parameters:

**For BFV scheme (integers):**

```
import tenseal as ts
context = ts.context(ts.SCHEME_TYPE.BFV, poly_modulus_degree=4096, plain_modulus=1032193)
```

**For CKKS scheme (real numbers):**

```
import tenseal as ts
context = ts.context(ts.SCHEME_TYPE.CKKS, 
                    poly_modulus_degree=8192, 
                    coeff_mod_bit_sizes=[40, 20, 40])
context.global_scale = 2**20  # Sets the scaling factor for CKKS
```

### Generating Keys

For some operations like dot products and rotations, you need to generate Galois keys:

```
context.generate_galois_keys()
```

### Automatic Operations

TenSEAL provides automatic management of certain homomorphic operations:

```
# Check the status of automatic operations
print("Automatic relinearization:", "on" if context.auto_relin else "off")
print("Automatic rescaling:", "on" if context.auto_rescale else "off")
print("Automatic modulus switching:", "on" if context.auto_mod_switch else "off")

# Disable an automatic operation if needed
context.auto_relin = False
```

### Public and Private Contexts

By default, contexts contain the secret key and are "private", allowing both encryption and decryption. You can make a context "public" by removing the secret key:

```
# Save the secret key before making context public
secret_key = context.secret_key()

# Make the context public (removes the secret key)
context.make_context_public()
```

Sources: [tenseal/__init__.py L63-L71](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L63-L71)

 [tutorials/Tutorial 0 - Getting Started.ipynb

56-129](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L56-L129)

## Basic Encryption and Decryption

TenSEAL offers different types of encrypted tensors depending on your data type (integers or real numbers) and needs.

```

```

### PlainTensor

Before encrypting, you can optionally create a `PlainTensor` as an intermediate step:

```
plain_tensor = ts.plain_tensor([1, 2, 3, 4], [2, 2])  # 2x2 tensor
```

### BFV Encryption (Integers)

For encrypting integer vectors:

```
# Create a BFVVector
plain_vector = [60, 66, 73, 81, 90]
encrypted_vector = ts.bfv_vector(context, plain_vector)

# Decrypt
decrypted_vector = encrypted_vector.decrypt()
print(decrypted_vector)  # [60, 66, 73, 81, 90]
```

### CKKS Encryption (Real Numbers)

For encrypting real number vectors:

```
# Create a CKKSVector
plain_vector = [0.1, 0.2, 0.3, 0.4, 0.5]
encrypted_vector = ts.ckks_vector(context, plain_vector)

# Decrypt
decrypted_vector = encrypted_vector.decrypt()
print(decrypted_vector)  # Approximately [0.1, 0.2, 0.3, 0.4, 0.5]
```

### Decryption with Secret Key

If you're working with a public context, you need to provide the secret key for decryption:

```
decrypted_vector = encrypted_vector.decrypt(secret_key)
```

Sources: [tenseal/__init__.py L84-L97](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L84-L97)

 [tenseal/__init__.py L100-L113](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L100-L113)

 [tutorials/Tutorial 0 - Getting Started.ipynb

136-174](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L136-L174)

 [tests/python/tenseal/test_enc_dec.py L22-L94](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/python/tenseal/test_enc_dec.py#L22-L94)

## Basic Arithmetic Operations

TenSEAL supports various arithmetic operations on encrypted data, with syntax similar to regular Python operations.

### Addition

```
# Addition between encrypted and plain data
add_result = encrypted_vector + [1, 2, 3, 4, 5]
print(add_result.decrypt())  # Element-wise addition

# Addition between two encrypted vectors
encrypted_sum = encrypted_vector1 + encrypted_vector2
```

### Subtraction

```
# Subtraction between encrypted and plain data
sub_result = encrypted_vector - [1, 2, 3, 4, 5]
print(sub_result.decrypt())  # Element-wise subtraction

# Subtraction between two encrypted vectors
encrypted_diff = encrypted_vector1 - encrypted_vector2
```

### Multiplication

```
# Multiplication between encrypted and plain data
mul_result = encrypted_vector * [1, 2, 3, 4, 5]
print(mul_result.decrypt())  # Element-wise multiplication

# Multiplication between two encrypted vectors
encrypted_product = encrypted_vector1 * encrypted_vector2
```

### Performance Considerations

Ciphertext-to-plaintext (c2p) operations are significantly faster than ciphertext-to-ciphertext (c2c) operations:

```
# c2c multiplication is slower
result1 = encrypted_vector1 * encrypted_vector2  

# c2p multiplication is faster
result2 = encrypted_vector * [1, 2, 3, 4, 5]
```

Sources: [tutorials/Tutorial 0 - Getting Started.ipynb

175-325](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L175-L325)

## Additional Operations

### Dot Product

The dot product operation is available for vector calculations:

```
# Dot product with a plain vector
result = encrypted_vector.dot([1, 2, 3, 4, 5])

# Dot product with another encrypted vector
result = encrypted_vector1.dot(encrypted_vector2)
```

### Polynomial Evaluation

For CKKS vectors, you can evaluate polynomials on encrypted data:

```
# Evaluate polynomial 0.5 + 0.197x - 0.004x³
result = encrypted_vector.polyval([0.5, 0.197, 0, -0.004])
```

### Vector Sum

Sum all elements in an encrypted vector:

```
sum_result = encrypted_vector.sum()
```

Sources: [tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb

300-335](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb#L300-L335)

## Serialization and Deserialization

TenSEAL provides functions to serialize and deserialize both contexts and encrypted data.

```mermaid
flowchart TD

A["Context/Encrypted Data"]
B["Serialized Bytes"]
C["Deserialized Object"]
D["Lazy Object"]

    A --> B
    B --> C
    B --> D
    D --> C
```

### Serializing Objects

```
# Serialize a context
serialized_context = context.serialize()

# Serialize an encrypted vector
serialized_vector = encrypted_vector.serialize()
```

### Deserializing Objects

```
# Deserialize a context
loaded_context = ts.context_from(serialized_context)

# Deserialize an encrypted BFV vector
loaded_bfv = ts.bfv_vector_from(context, serialized_bfv)

# Deserialize an encrypted CKKS vector
loaded_ckks = ts.ckks_vector_from(context, serialized_ckks)
```

### Lazy Deserialization

You can also perform "lazy" deserialization, which doesn't require a context immediately:

```
# Lazy deserialization
lazy_vector = ts.lazy_bfv_vector_from(serialized_bfv)

# Later, link with a context
lazy_vector.link_context(context)
```

Sources: [tenseal/__init__.py L68-L71](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L68-L71)

 [tenseal/__init__.py L89-L97](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L89-L97)

 [tenseal/__init__.py L105-L113](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L105-L113)

 [tenseal/proto/tensors.proto](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/proto/tensors.proto)

## Special Encoding Operations

TenSEAL provides special encoding operations for specific use cases.

### Image-to-Column Encoding

This encoding is used for efficient convolution operations:

```
# Encode an image for convolution
enc_image, windows_nb = ts.im2col_encoding(
    context,
    image_matrix,
    kernel_n_rows=3,
    kernel_n_cols=3,
    stride=1
)
```

### Matrix Multiplication Encoding

This encoding is optimized for matrix-vector multiplication:

```
# Encode a matrix for later multiplication with vectors
enc_matrix = ts.enc_matmul_encoding(context, matrix)
```

Sources: [tenseal/__init__.py L14-L40](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L14-L40)

 [tenseal/__init__.py L43-L60](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/__init__.py#L43-L60)

 [tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb

25-66](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L25-L66)

## Conclusion

This page covered the basic operations in TenSEAL, providing the foundation for building privacy-preserving applications using homomorphic encryption. These operations allow you to encrypt data, perform computations on the encrypted data, and decrypt the results when necessary.