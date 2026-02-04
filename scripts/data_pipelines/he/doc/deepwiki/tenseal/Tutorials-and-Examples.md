# Tutorials and Examples

> **Relevant source files**
> * [tutorials/Tutorial 0 - Getting Started.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb)
> * [tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb)
> * [tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb)
> * [tutorials/Tutorial 3 - Benchmarks.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 3 - Benchmarks.ipynb)
> * [tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb)
> * [tutorials/assets/he-black-box.png](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/assets/he-black-box.png)
> * [tutorials/data/framingham.csv](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/data/framingham.csv)

This page provides an overview of the tutorials and examples available in the TenSEAL repository. These resources are designed to help users understand the fundamentals of homomorphic encryption and how to use the TenSEAL library effectively. The tutorials progress from basic operations to more complex applications such as encrypted machine learning.

## Tutorial Structure and Learning Path

TenSEAL offers a series of Jupyter notebook tutorials that build upon each other, gradually introducing more complex concepts and applications. The following diagram illustrates the recommended learning path:

```mermaid
flowchart TD

T0["Tutorial 0: Getting Started"]
T1["Tutorial 1: Logistic Regression"]
T2["Tutorial 2: Working with Approximate Numbers"]
T3["Tutorial 3: Benchmarks"]
T4["Tutorial 4: Encrypted Convolution"]

    T0 --> T1
    T0 --> T2
    T2 --> T3
    T2 --> T4
```

Sources:

* [tutorials/Tutorial 0 - Getting Started.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb)
* [tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb)
* [tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb)
* [tutorials/Tutorial 3 - Benchmarks.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 3 - Benchmarks.ipynb)
* [tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb)

## Available Tutorials

The following table summarizes the available tutorials and their content:

| Tutorial | Description | Key Concepts |
| --- | --- | --- |
| Tutorial 0: Getting Started | Introduction to homomorphic encryption and basic TenSEAL operations | TenSEALContext, encryption, basic operations |
| Tutorial 1: Logistic Regression | Training and evaluation of logistic regression models on encrypted data | Encrypted ML training, sigmoid approximation |
| Tutorial 2: Working with Approximate Numbers | Working with the CKKS scheme for real number operations | CKKS parameters, polynomial evaluation |
| Tutorial 3: Benchmarks | How to benchmark HE applications and choose parameters | Context serialization, parameter selection |
| Tutorial 4: Encrypted Convolution | Implementing convolution operations on encrypted data | Encrypted CNN, MNIST classification |

## Tutorial 0: Getting Started

The first tutorial introduces the fundamentals of homomorphic encryption and the TenSEAL library. It covers:

* Basic concepts of homomorphic encryption
* Creating and configuring a `TenSEALContext`
* Encrypting vectors with BFV scheme
* Performing basic operations (addition, subtraction, multiplication) on encrypted data

### Key Components Covered

```mermaid
flowchart TD

A["TenSEALContext"]
B["BFVVector"]
C["CKKSVector"]
D["Encrypted Operations"]
E["Addition/Subtraction"]
F["Multiplication"]
G["Element-wise Operations"]

    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
    D --> F
    D --> G
```

Sources: [tutorials/Tutorial 0 - Getting Started.ipynb

52-124](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L52-L124)

### Example from Tutorial 0

The tutorial demonstrates how to create a TenSEALContext for the BFV scheme:

```
context = ts.context(ts.SCHEME_TYPE.BFV, poly_modulus_degree=4096, plain_modulus=1032193)
```

Then encrypt a vector of integers and perform operations:

```
plain_vector = [60, 66, 73, 81, 90]
encrypted_vector = ts.bfv_vector(context, plain_vector)
```

Operations like addition, subtraction, and multiplication are demonstrated with both ciphertext-to-ciphertext and ciphertext-to-plaintext variants.

Sources: [tutorials/Tutorial 0 - Getting Started.ipynb

62-90](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L62-L90)

 [tutorials/Tutorial 0 - Getting Started.ipynb

185-200](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L185-L200)

## Tutorial 1: Logistic Regression on Encrypted Data

This tutorial demonstrates how to perform both evaluation and training of a logistic regression model on encrypted data. It covers:

* Encrypted evaluation of pre-trained models
* Training logistic regression models on encrypted data
* Approximation of activation functions (sigmoid) in the encrypted domain
* Parameter updates in encrypted space

### Architecture for Encrypted Logistic Regression

```mermaid
flowchart TD

A["Encrypted Data"]
B["Encrypted Evaluation"]
C["Encrypted Training"]
D["Forward Pass"]
E["Sigmoid Approximation"]
F["Result Decryption"]
G["Forward Pass"]
H["Loss Computation"]
I["Backward Pass"]
J["Parameter Update"]

    A --> B
    A --> C
    B --> D
    D --> E
    E --> F
    C --> G
    G --> H
    H --> I
    I --> J
```

Sources: [tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

234-300](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L234-L300)

 [tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

401-499](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L401-L499)

### Sigmoid Approximation

One key aspect of this tutorial is the polynomial approximation of the sigmoid function to make it compatible with homomorphic encryption:

```
σ(x) = 0.5 + 0.197x - 0.004x³
```

This approximation fits the function well in the range [-5,5] and requires fewer multiplications than the exact sigmoid function.

Sources: [tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

424-429](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L424-L429)

## Tutorial 2: Working with Approximate Numbers

This tutorial focuses on the CKKS scheme for working with encrypted real numbers (as opposed to integers in BFV). Topics include:

* Understanding the CKKS scheme for floating-point operations
* CKKS parameters and their impact on precision and performance
* Creating and manipulating encrypted vectors and tensors of real numbers
* Polynomial evaluation and function approximation
* Implementing a simple neural network for MNIST classification

### CKKS Components and Operations

```mermaid
flowchart TD

A["TenSEALContext (CKKS)"]
B["Scaling Factor"]
C["Polynomial Modulus Degree"]
D["Coefficient Modulus"]
E["CKKS Operations"]
F["Addition/Subtraction"]
G["Multiplication"]
H["Rotation"]
I["Polynomial Evaluation"]

    A --> B
    A --> C
    A --> D
    A --> E
    E --> F
    E --> G
    E --> H
    E --> I
```

Sources: [tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb

47-93](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb#L47-L93)

### PlainTensor and EncryptedTensor Classes

The tutorial explains the relationship between plain tensors and encrypted tensors:

```mermaid
classDiagram
    class PlainTensor {
        +shape
        +data
        +tolist()
    }
    class EncryptedTensor {
        +shape
        +decrypt()
        +add()/add_()
        +sub()/sub_()
        +mul()/mul_()
    }
    class CKKSVector {
        +dot()
        +sum()
        +polyval()
        +conv2d_im2col()
    }
    class CKKSTensor {
        +reshape()
        +matmul()
    }
    PlainTensor -- EncryptedTensor
    EncryptedTensor -- CKKSVector
    EncryptedTensor -- CKKSTensor
```

Sources: [tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb

214-235](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb#L214-L235)

 [tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb

307-335](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 2 - Working with Approximate Numbers.ipynb#L307-L335)

## Tutorial 3: Benchmarks

This tutorial focuses on benchmarking homomorphic encryption operations and understanding how different parameters affect performance and security. It covers:

* Choosing appropriate encryption parameters
* Context serialization and size considerations
* Performance benchmarks for different operations
* Memory usage analysis

### Encryption Parameters and Their Impact

The tutorial explains key parameters that affect security, performance, and accuracy:

| Parameter | Description | Impact |
| --- | --- | --- |
| Polynomial Modulus Degree | Degree of the polynomial modulus | Higher values increase security but reduce performance |
| Coefficient Modulus | List of prime numbers defining the coefficient modulus | Longer lists support more multiplications but reduce security |
| Scaling Factor | Controls precision for CKKS | Higher values increase precision but may reduce performance |

Sources: [tutorials/Tutorial 3 - Benchmarks.ipynb

35-66](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 3 - Benchmarks.ipynb#L35-L66)

## Tutorial 4: Encrypted Convolution on MNIST

This advanced tutorial demonstrates how to perform encrypted evaluation on MNIST examples using a convolutional neural network. It covers:

* Implementing convolutional layers on encrypted data
* Matrix multiplication with encrypted values
* Activation functions on encrypted data
* Full CNN inference on encrypted MNIST images

### Encrypted CNN Architecture

```mermaid
flowchart TD

A["Encrypted Input Image"]
B["im2col Encoding"]
C["Encrypted Convolution"]
D["Square Activation"]
E["Linear Layer 1"]
F["Square Activation"]
G["Linear Layer 2"]
H["Encrypted Output"]
I["Decryption"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

Sources: [tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb

24-40](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L24-L40)

 [tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb

280-314](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L280-L314)

### Convolution on Encrypted Data

The tutorial explains how to implement convolution on encrypted data using the image-to-column (im2col) approach:

```mermaid
flowchart TD

A["Input Image"]
B["im2col Transformation"]
C["Encrypted Vector"]
D["Convolution Kernel"]
E["Replicated Kernel"]
F["Ciphertext-Plaintext Multiplication"]
G["Rotate and Sum"]
H["Convolution Result"]

    A --> B
    B --> C
    D --> E
    C --> F
    E --> F
    F --> G
    G --> H
```

Sources: [tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb

43-69](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L43-L69)

## Running the Tutorials

To run the tutorials, you'll need:

1. TenSEAL installed in your Python environment
2. Jupyter Notebook or JupyterLab
3. Additional dependencies specified in each tutorial (e.g., PyTorch, NumPy)

The tutorials can be found in the `tutorials` directory of the TenSEAL repository and can be run in sequential order to build up your understanding of homomorphic encryption and the TenSEAL library.

Sources: [tutorials/Tutorial 0 - Getting Started.ipynb

1-18](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 0 - Getting Started.ipynb#L1-L18)

 [tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb

1-17](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 1 - Training and Evaluation of Logistic Regression on Encrypted Data.ipynb#L1-L17)

 [tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb

1-17](https://github.com/OpenMined/TenSEAL/blob/29eb3d64/tutorials/Tutorial 4 - Encrypted Convolution on MNIST.ipynb#L1-L17)

## Conclusion

TenSEAL's tutorials provide a comprehensive introduction to homomorphic encryption and demonstrate practical applications ranging from basic operations to complex machine learning tasks. By following these tutorials, users can gain the knowledge needed to implement privacy-preserving computations for their own applications.

For more detailed information about the core components used in these tutorials, see the [Core Components](/OpenMined/TenSEAL/3-core-components) and [Python API](/OpenMined/TenSEAL/5-python-api) sections of this wiki.