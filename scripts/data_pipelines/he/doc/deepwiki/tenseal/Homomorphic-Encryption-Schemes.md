# Homomorphic Encryption Schemes

> **Relevant source files**
> * [tenseal/cpp/context/tensealcontext.cpp](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/context/tensealcontext.cpp)
> * [tenseal/cpp/context/tensealcontext.h](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/context/tensealcontext.h)
> * [tenseal/cpp/tensors/bfvvector.h](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/bfvvector.h)
> * [tenseal/cpp/tensors/ckksvector.h](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckksvector.h)
> * [tenseal/cpp/tensors/encrypted_tensor.h](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/encrypted_tensor.h)
> * [tests/cpp/tensealcontext_test.cpp](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tests/cpp/tensealcontext_test.cpp)
> * [tutorials/Tutorial 0 - Getting Started.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb)
> * [tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb)
> * [tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb)
> * [tutorials/Tutorial 3 - Benchmarks.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 3 - Benchmarks.ipynb)
> * [tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb)
> * [tutorials/assets/he-black-box.png](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/assets/he-black-box.png)
> * [tutorials/data/framingham.csv](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/data/framingham.csv)

This document explains the homomorphic encryption schemes implemented in TenSEAL, specifically the BFV scheme for integer operations and the CKKS scheme for real number operations. These schemes serve as the cryptographic foundation for performing computations on encrypted data without decryption.

## Introduction to Homomorphic Encryption

Homomorphic encryption (HE) is an encryption technique that allows computations to be performed on ciphertexts, generating results that when decrypted match the results of operations performed on the original plaintexts.

In simple terms, if we have two values x and y, we can encrypt them to get encrypted versions, perform operations on these encrypted values, and decrypt the result to get the same answer as if we had performed the operations on the original values.

```mermaid
flowchart TD

subgraph Ciphertext_Domain ["Ciphertext Domain"]
end

subgraph Plaintext_Domain ["Plaintext Domain"]
end

X["x"]
Op1[""]
Y["y"]
Result["x + y"]
EncX["Enc(x)"]
EncOp[""]
EncY["Enc(y)"]
EncResult["Enc(x + y)"]

    X --> Op1
    Op1 --> Y
    Op1 --> Result
    EncX --> EncOp
    EncOp --> EncY
    EncOp --> EncResult
    X --> EncX
    Y --> EncY
    EncResult --> Result
```

TenSEAL uses Microsoft SEAL as its cryptographic backend and implements two homomorphic encryption schemes:

1. **BFV**: Designed for integer arithmetic
2. **CKKS**: Designed for approximate real number arithmetic

Sources: [tutorials/Tutorial 0 - Getting Started.ipynb

25-31](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L25-L31)

 [tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb

25-39](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb#L25-L39)

## Encryption Schemes Comparison

```mermaid
flowchart TD

subgraph TenSEAL_Homomorphic_Encryption_Schemes ["TenSEAL Homomorphic Encryption Schemes"]
end

BFV["BFV Scheme"]
CKKS["CKKS Scheme"]
BFV_Data["Data Type: Integers"]
BFV_Ops["Operations: Exact Integer Arithmetic"]
BFV_Class["Implementation: BFVVector class"]
BFV_Params["Parameters: poly_modulus_degree, plain_modulus"]
CKKS_Data["Data Type: Real Numbers"]
CKKS_Ops["Operations: Approximate Floating-Point Arithmetic"]
CKKS_Class["Implementation: CKKSVector class"]
CKKS_Params["Parameters: poly_modulus_degree, scale, coeff_mod_bit_sizes"]

    BFV --> BFV
    CKKS --> CKKS
```

Sources: [tenseal/cpp/tensors/bfvvector.h L12-L16](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/bfvvector.h#L12-L16)

 [tenseal/cpp/tensors/ckksvector.h L12-L15](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckksvector.h#L12-L15)

 [tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb

46-61](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb#L46-L61)

## BFV Scheme

The BFV (Brakerski-Fan-Vercauteren) scheme is designed for exact computations on encrypted integers. It's implemented in TenSEAL through the `BFVVector` class.

### Key Features

* Works with integer data
* Provides exact computation results (no approximation)
* Requires a plain modulus parameter
* Operations include addition, multiplication, subtraction, dot product, etc.

### Implementation

In TenSEAL, BFV is implemented in the `BFVVector` class, which inherits from `EncryptedVector`:

```mermaid
classDiagram
    class EncryptedTensor {
        +decrypt()
        +add()/add_inplace()
        +sub()/sub_inplace()
        +mul()/mul_inplace()
    }
    class EncryptedVector {
        +size()
        +dot()/dot_inplace()
        +sum()/sum_inplace()
        +polyval()/polyval_inplace()
    }
    class BFVVector {
        +int64_t data type
        +add_plain()/add_plain_inplace()
        +sub_plain()/sub_plain_inplace()
        +mul_plain()/mul_plain_inplace()
        +matmul_plain()/matmul_plain_inplace()
    }
    EncryptedTensor -- EncryptedVector
    EncryptedVector -- BFVVector
```

Sources: [tenseal/cpp/tensors/bfvvector.h L13-L57](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/bfvvector.h#L13-L57)

 [tenseal/cpp/tensors/encrypted_tensor.h L20-L150](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/encrypted_tensor.h#L20-L150)

## CKKS Scheme

The CKKS (Cheon-Kim-Kim-Song) scheme is designed for approximate computations on encrypted real numbers. It's implemented in TenSEAL through the `CKKSVector` class.

### Key Features

* Works with real number data (floating-point values)
* Provides approximate computation results
* Requires a scale parameter for encoding precision
* Supports the same operations as BFV but for real numbers

### Scale Parameter

The scale parameter is fundamental to CKKS and defines the encoding precision for the binary representation of real numbers. Think of it like binary precision:

```
Real number = Integer part + Fractional part × 2^(-scale)
```

A larger scale provides more precision but limits the number of multiplications that can be performed before rescaling is needed.

### Implementation

In TenSEAL, CKKS is implemented in the `CKKSVector` class:

```mermaid
classDiagram
    class EncryptedTensor {
        +decrypt()
        +add()/add_inplace()
        +sub()/sub_inplace()
        +mul()/mul_inplace()
    }
    class EncryptedVector {
        +size()
        +dot()/dot_inplace()
        +sum()/sum_inplace()
        +polyval()/polyval_inplace()
    }
    class CKKSVector {
        +double data type
        +scale parameter
        +add_plain()/add_plain_inplace()
        +sub_plain()/sub_plain_inplace()
        +mul_plain()/mul_plain_inplace()
        +matmul_plain()/matmul_plain_inplace()
    }
    EncryptedTensor -- EncryptedVector
    EncryptedVector -- CKKSVector
```

Sources: [tenseal/cpp/tensors/ckksvector.h L13-L57](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckksvector.h#L13-L57)

 [tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb

62-94](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb#L62-L94)

## CKKS Internal Operations

The CKKS scheme requires several internal operations that TenSEAL manages automatically:

1. **Encoding and Decoding**: Converts vectors of real numbers into plaintext polynomials and back
2. **Relinearization**: Reduces the size of ciphertexts after multiplication operations, required to maintain efficient computation
3. **Rescaling**: Manages noise growth after multiplication operations by scaling down values, which helps maintain precision but consumes one coefficient modulus

These operations are automatically executed by TenSEAL unless explicitly disabled by the user.

Sources: [tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb

123-141](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb#L123-L141)

## Encryption Parameters

Both schemes require specific parameters for initialization, managed through the `TenSEALContext` class.

### Common Parameters

* **Polynomial Modulus Degree**: Affects security level, number of slots for vector encoding, and computational efficiency. Must be a power of 2 (e.g., 4096, 8192, 16384). Larger values provide more security but slower computation.
* **Coefficient Modulus Sizes**: A list of bit sizes used to generate primes for the coefficient modulus. The length of this list determines how many multiplications can be performed before failure occurs (especially important for CKKS).

### Scheme-Specific Parameters

* **BFV**: Requires a plain modulus parameter, which is a prime number that determines the arithmetic used for plaintext operations
* **CKKS**: Requires a global scale parameter, which affects the precision of real number encoding

```mermaid
flowchart TD

subgraph TenSEALContext_Parameters ["TenSEALContext Parameters"]
end

CommonParams["Common Parameters"]
BFVParams["BFV-Specific Parameters"]
CKKSParams["CKKS-Specific Parameters"]
PolyMod["Polynomial Modulus Degree (8192, 16384, etc.)"]
CoeffMod["Coefficient Modulus Sizes (array of bit lengths)"]
PlainMod["Plain Modulus (prime number)"]
Scale["Global Scale (typically 2^40)"]

    CommonParams --> PolyMod
    CommonParams --> CoeffMod
    BFVParams --> PlainMod
    CKKSParams --> Scale
```

Sources: [tenseal/cpp/context/tensealcontext.h L51-L55](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/context/tensealcontext.h#L51-L55)

 [tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb

73-95](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb#L73-L95)

 [tutorials/Tutorial 3 - Benchmarks.ipynb

35-67](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 3 - Benchmarks.ipynb#L35-L67)

## Keys in Homomorphic Encryption

Several types of keys are used in homomorphic encryption:

1. **Secret Key**: Used for decryption. Should never be shared.
2. **Public Key** (for asymmetric encryption): Used for encryption in public key setups.
3. **Relinearization Keys**: Used to reduce ciphertext size after multiplication operations.
4. **Galois Keys**: Used for vector rotation operations, like when computing the sum of a vector.

The `TenSEALContext` manages all these keys, with options to create, save, and load them as needed.

Sources: [tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb

100-119](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb#L100-L119)

 [tenseal/cpp/context/tensealcontext.h L86-L129](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/context/tensealcontext.h#L86-L129)

## Homomorphic Operations Workflow

The general workflow for working with homomorphic encryption in TenSEAL:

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

Sources: [tutorials/Tutorial 0 - Getting Started.ipynb

57-62](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L57-L62)

 [tutorials/Tutorial 0 - Getting Started.ipynb

169-180](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L169-L180)

## Supported Operations

Both BFV and CKKS encryption schemes support a similar set of operations:

### Basic Operations

* **Unary Operations**: negate, square, power
* **Binary Operations**: add, subtract, multiply, dot product

### Matrix Operations

* Matrix-vector multiplication
* Vector-matrix multiplication
* Convolution (through image-to-column transformation)

### Vector-specific Operations

* Sum of elements
* Polynomial evaluation (evaluating polynomials with the encrypted vector as variable)

Each operation has both in-place (modifying the original encrypted data) and out-of-place (returning a new encrypted object) versions.

Sources: [tenseal/cpp/tensors/encrypted_tensor.h L27-L150](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/encrypted_tensor.h#L27-L150)

 [tenseal/cpp/tensors/bfvvector.h L39-L110](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/bfvvector.h#L39-L110)

 [tenseal/cpp/tensors/ckksvector.h L36-L107](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tenseal/cpp/tensors/ckksvector.h#L36-L107)

## Choosing Between BFV and CKKS

The choice between BFV and CKKS depends on your data type and computational needs:

* **Use BFV if**:

* Your data consists of integers
* You need exact results
* You're performing simple arithmetic operations
* **Use CKKS if**:

* Your data consists of real numbers (floating-point)
* Approximate results are acceptable
* You need complex operations like those in machine learning

It's also worth noting that CKKS generally requires more careful parameter selection due to its approximation nature and the need to manage the scale.

Sources: [tutorials/Tutorial 0 - Getting Started.ipynb

47-62](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L47-L62)

 [tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb

45-67](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb#L45-L67)

## Conclusion

TenSEAL's implementation of BFV and CKKS homomorphic encryption schemes provides a powerful toolkit for performing computations on encrypted data. By understanding the differences between these schemes and their parameter requirements, developers can choose the appropriate scheme for their specific use case and ensure both security and computational efficiency.