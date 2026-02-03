# Getting Started

> **Relevant source files**
> * [CMakeLists.txt](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/CMakeLists.txt)
> * [README.md](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md)
> * [tutorials/Tutorial 0 - Getting Started.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb)
> * [tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb)
> * [tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb)
> * [tutorials/Tutorial 3 - Benchmarks.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 3 - Benchmarks.ipynb)
> * [tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb)
> * [tutorials/assets/he-black-box.png](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/assets/he-black-box.png)
> * [tutorials/data/framingham.csv](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/data/framingham.csv)

This guide provides a step-by-step introduction to TenSEAL, a library for performing homomorphic encryption operations on tensors. You'll learn how to install TenSEAL, create your first encrypted computation, and understand the fundamental concepts needed to get started with privacy-preserving computations.

For advanced usage patterns or detailed information about the architecture, please see [Architecture](/OpenMined/TenSEAL/2-architecture) and [Core Components](/OpenMined/TenSEAL/3-core-components).

## What is TenSEAL?

TenSEAL is a library for doing homomorphic encryption operations on tensors, built on top of Microsoft SEAL. It provides ease of use through a Python API, while preserving efficiency by implementing most of its operations using C++.

Homomorphic encryption allows computations to be performed on encrypted data without needing to decrypt it first. The results, when decrypted, match those of the same operations performed on unencrypted data.

```mermaid
flowchart TD

subgraph TenSEAL_Overview ["TenSEAL Overview"]
end

User["User Code"]
PythonAPI["Python API"]
Bindings["C++/Python Bindings"]
Core["Core C++ Implementation"]
SEAL["Microsoft SEAL"]

    User --> PythonAPI
    PythonAPI --> Bindings
    Bindings --> Core
    Core --> SEAL
```

Sources: [README.md L32-L33](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L32-L33)

 [tutorials/Tutorial 0 - Getting Started.ipynb

9-11](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L9-L11)

## Installation

TenSEAL can be installed in several ways depending on your requirements:

### Using pip

The simplest way to install TenSEAL is using pip:

```
pip install tenseal
```

This installs the latest packaged version from PyPI, which is recommended for most users.

### Building from Source

To build from source, you'll need:

* **Linux**: GNU G++ (>= 6.0) or Clang++ (>= 5.0)
* **MacOS**: Xcode toolchain (>= 9.3)
* **Windows**: Microsoft Visual Studio (>= 10.0.40219.1)
* **CMake**: 3.14 or higher

Clone the repository and initialize the submodules:

```
git submodule init
git submodule update
```

Then build and install:

```
pip install .
```

### Using Docker

You can use the Docker image for a ready-to-use environment:

```
docker container run --interactive --tty openmined/tenseal
```

Sources: [README.md L82-L137](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L82-L137)

## Core Concepts

Before diving into code, let's understand the main components of TenSEAL:

```mermaid
flowchart TD

subgraph Key_Components ["Key Components"]
end

Context["TenSEALContext"]
SchemeType["Encryption Scheme (BFV or CKKS)"]
EncryptedVectors["Encrypted Vectors (BFVVector/CKKSVector)"]
EncryptedTensors["Encrypted Tensors (BFVTensor/CKKSTensor)"]
BFV["BFV"]
CKKS["CKKS"]

    Context --> SchemeType
    Context --> EncryptedVectors
    Context --> EncryptedTensors
    SchemeType --> BFV
    SchemeType --> CKKS
```

### TenSEALContext

The `TenSEALContext` is a central object that holds encryption parameters and keys. You need to create a context before performing any encrypted computations.

### Encryption Schemes

TenSEAL supports two homomorphic encryption schemes:

* **BFV**: For integers (exact arithmetic)
* **CKKS**: For real numbers (approximate arithmetic)

### Encrypted Data Types

TenSEAL provides several types to represent encrypted data:

* **BFVVector**: For vectors of integers (using BFV)
* **CKKSVector**: For vectors of real numbers (using CKKS)
* **BFVTensor**: For multi-dimensional arrays of integers
* **CKKSTensor**: For multi-dimensional arrays of real numbers

Sources: [README.md L34-L41](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L34-L41)

 [tutorials/Tutorial 0 - Getting Started.ipynb

57-59](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L57-L59)

## Encrypted Tensor Class Hierarchy

```mermaid
classDiagram
    class EncryptedTensor {
        +decrypt()
        +add()/add_()
        +sub()/sub_()
        +mul()/mul_()
    }
    class EncryptedVector {
        +size()
        +dot()/dot_()
        +sum()/sum_()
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
        +reshape()
    }
    class CKKSTensor {
        +floating-point operations
        +reshape()
    }
    EncryptedTensor -- EncryptedVector
    EncryptedVector -- BFVVector
    EncryptedVector -- CKKSVector
    EncryptedTensor -- BFVTensor
    EncryptedTensor -- CKKSTensor
```

Sources: [tutorials/Tutorial 0 - Getting Started.ipynb

181-182](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L181-L182)

 [tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb

218-282](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb#L218-L282)

## Your First TenSEAL Program

Let's walk through a simple example of using TenSEAL for encrypted computation:

### 1. Import TenSEAL

```
import tenseal as ts
```

### 2. Create a TenSEALContext

This example creates a context using the BFV scheme, which works with integers:

```
context = ts.context(ts.SCHEME_TYPE.BFV, poly_modulus_degree=4096, plain_modulus=1032193)
```

For real numbers, you would use the CKKS scheme:

```
context = ts.context(
    ts.SCHEME_TYPE.CKKS,
    poly_modulus_degree=8192,
    coeff_mod_bit_sizes=[60, 40, 40, 60]
)
context.global_scale = 2**40
```

For operations like dot products, you'll need to generate Galois keys:

```
context.generate_galois_keys()
```

### 3. Encrypt Data

For BFV (integers):

```
vector = [1, 2, 3, 4, 5]
encrypted_vector = ts.bfv_vector(context, vector)
```

For CKKS (real numbers):

```
vector = [0.1, 0.2, 0.3, 0.4, 0.5]
encrypted_vector = ts.ckks_vector(context, vector)
```

### 4. Perform Operations on Encrypted Data

Addition:

```
result_add = encrypted_vector + [1, 1, 1, 1, 1]
```

Multiplication:

```
result_mul = encrypted_vector * [2, 3, 4, 5, 6]
```

More complex operations (for CKKSVector):

```
# Dot product
other_vector = ts.ckks_vector(context, [1, 2, 3, 4, 5])
dot_product = encrypted_vector.dot(other_vector)

# Matrix multiplication
matrix = [
  [1, 2],
  [3, 4],
  [5, 6],
  [7, 8],
  [9, 10]
]
matrix_mul = encrypted_vector.matmul(matrix)
```

### 5. Decrypt Results

```
decrypted_result = result_add.decrypt()
print(decrypted_result)  # Will print [2, 3, 4, 5, 6] for the BFV example
```

Sources: [tutorials/Tutorial 0 - Getting Started.ipynb

62-84](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L62-L84)

 [README.md L46-L80](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L46-L80)

## Homomorphic Encryption Workflow

```mermaid
sequenceDiagram
  participant User
  participant Context
  participant Vector
  participant SEAL

  User->Context: Create context (scheme, parameters)
  Context->SEAL: Initialize encryption scheme
  User->Vector: Create encrypted vector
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

Sources: [README.md L46-L80](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L46-L80)

 [tutorials/Tutorial 0 - Getting Started.ipynb

135-145](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L135-L145)

## Advanced Features

### Context Management

TenSEAL's context can be configured with various options:

```
# Automatic operations
print("Automatic relinearization is:", ("on" if context.auto_relin else "off"))
print("Automatic rescaling is:", ("on" if context.auto_rescale else "off"))
print("Automatic modulus switching is:", ("on" if context.auto_mod_switch else "off"))
```

### Public/Private Context Modes

You can create a context that doesn't hold the secret key for secure delegation of computation:

```
public_context = ts.context(ts.SCHEME_TYPE.BFV, poly_modulus_degree=4096, plain_modulus=1032193)
secret_key = public_context.secret_key()
public_context.make_context_public()  # Drops the secret key
```

### Serialization

TenSEAL objects can be serialized for storage or network transmission:

```
# Serialize context
serialized_context = context.serialize()

# Deserialize context
restored_context = ts.context_from(serialized_context)

# Serialize encrypted vector
serialized_vector = encrypted_vector.serialize()

# Deserialize encrypted vector
restored_vector = ts.bfv_vector_from(context, serialized_vector)  # For BFV
# or
restored_vector = ts.ckks_vector_from(context, serialized_vector)  # For CKKS
```

Sources: [tutorials/Tutorial 0 - Getting Started.ipynb

332-390](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L332-L390)

## Examples

### Integer Vector Operations (BFV)

```
# Create a context for BFV
context = ts.context(ts.SCHEME_TYPE.BFV, poly_modulus_degree=4096, plain_modulus=1032193)

# Encrypt a vector of integers
plain_vector = [60, 66, 73, 81, 90]
encrypted_vector = ts.bfv_vector(context, plain_vector)

# Addition
add_result = encrypted_vector + [1, 2, 3, 4, 5]
print(add_result.decrypt())  # [61, 68, 76, 85, 95]

# Subtraction
sub_result = encrypted_vector - [1, 2, 3, 4, 5]
print(sub_result.decrypt())  # [59, 64, 70, 77, 85]

# Multiplication
mul_result = encrypted_vector * [1, 2, 3, 4, 5]
print(mul_result.decrypt())  # [60, 132, 219, 324, 450]
```

### Real Number Vector Operations (CKKS)

```
# Create a context for CKKS
context = ts.context(ts.SCHEME_TYPE.CKKS, poly_modulus_degree=8192, coeff_mod_bit_sizes=[60, 40, 40, 60])
context.global_scale = 2**40
context.generate_galois_keys()

# Encrypt a vector of real numbers
plain_vector = [0.1, 0.2, 0.3, 0.4, 0.5]
encrypted_vector = ts.ckks_vector(context, plain_vector)

# Addition
add_result = encrypted_vector + [0.1, 0.1, 0.1, 0.1, 0.1]
print(add_result.decrypt())  # Approximately [0.2, 0.3, 0.4, 0.5, 0.6]

# Dot product
other_vector = ts.ckks_vector(context, [0.5, 0.4, 0.3, 0.2, 0.1])
dot_result = encrypted_vector.dot(other_vector)
print(dot_result.decrypt())  # Approximately [0.1*0.5 + 0.2*0.4 + 0.3*0.3 + 0.4*0.2 + 0.5*0.1] = [0.35]

# Polynomial evaluation (e.g., sigmoid approximation)
sigmoid_approx = encrypted_vector.polyval([0.5, 0.197, 0, -0.004])
print(sigmoid_approx.decrypt())  # Applying polynomial 0.5 + 0.197*x - 0.004*x^3 to each element
```

Sources: [tutorials/Tutorial 0 - Getting Started.ipynb

169-273](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L169-L273)

 [README.md L46-L80](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L46-L80)

 [tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb

338-495](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb#L338-L495)

## Performance Considerations

1. **Ciphertext-to-Plaintext vs. Ciphertext-to-Ciphertext Operations**:

* Operations between an encrypted vector and a plain vector (c2p) are significantly faster than operations between two encrypted vectors (c2c).
* For data that doesn't need to be private, use plain vectors in operations.
2. **Parameter Selection**:

* Larger `poly_modulus_degree` provides more security and supports more operations but increases computation time.
* For CKKS, the `global_scale` parameter affects precision.
3. **Memory Usage**:

* Encrypted data is much larger than plaintext data.
* Consider serialization for storage or transmission.

Sources: [tutorials/Tutorial 0 - Getting Started.ipynb

296-324](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L296-L324)

 [tutorials/Tutorial 3 - Benchmarks.ipynb

35-94](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 3 - Benchmarks.ipynb#L35-L94)

## Next Steps

Now that you understand the basics of TenSEAL, you can explore more advanced topics:

1. **Working with Approximate Numbers**: See [Tutorial 2](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/Tutorial 2)

 for details on CKKS and real number operations.
2. **Machine Learning with Encrypted Data**: Check out [Machine Learning Applications](/OpenMined/TenSEAL/9.2-machine-learning-applications) for examples of privacy-preserving machine learning.
3. **Benchmarking and Performance Tuning**: Learn how to optimize TenSEAL for your use case in [Tutorial 3](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/Tutorial 3)
4. **Exploring Advanced Features**: Dive deeper into TenSEAL's capabilities by reviewing the [Core Components](/OpenMined/TenSEAL/3-core-components) documentation.
5. **Join the Community**: For support and discussion, join the #support channel in the [OpenMined Slack community](https://slack.openmined.org).

Sources: [README.md L170-L195](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L170-L195)

 [README.md L193-L195](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/README.md#L193-L195)