/home/nss/miniconda3/envs/cryptoai/bin/python /home/nss/PyCharmProjects/cryptollm/agent/MPCAgent/crawler/deepwiki.py
# NssMPClib Overview

Relevant source files

* [.gitignore](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/.gitignore)
* [LICENSE](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/LICENSE)
* [README.md](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md)

## Purpose and Scope

This document provides a comprehensive overview of NssMPClib, a secure multi-
party computation (MPC) library designed for privacy-preserving computation
protocols. It introduces the library's architecture, core components, and
primary functionalities. For detailed information about specific components,
please refer to their dedicated pages in this wiki.

## Introduction

NssMPClib is a Python library that implements privacy-preserving computation
protocols based on arithmetic secret sharing and function secret sharing
techniques. The library enables secure computation between multiple parties
without revealing their private inputs, with particular emphasis on privacy-
preserving machine learning applications such as neural network inference.

The library provides implementations for both 2-party and 3-party computation
settings, supporting various security models including semi-honest security
(2-party) and honest-majority security (3-party).

Sources:
[README.md3-8](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L3-L8)

## System Architecture

NssMPClib is organized into several core modules, each responsible for a
specific aspect of secure computation.

Sources:
[README.md57-82](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L57-L82)

### Key Components

1. **common** : Contains core data structures and utilities

    * `RingTensor`: Fundamental data type for secure computation
    * Network communication facilities
    * Random number generation
    * CUDA optimization utilities
2. **crypto** : Implements cryptographic primitives and protocols

    * Secret sharing schemes (Arithmetic, Replicated, Function)
    * Secure computation protocols
    * Auxiliary parameter management
3. **secure_model** : Defines party models and security assumptions

    * Semi-honest client-server model (2-party)
    * Honest majority model (3-party)
4. **application** : Implements practical applications

    * Privacy-preserving neural network inference
    * Automatic conversion from plaintext to privacy-preserving models
5. **config** : Configuration management for the library

6. **csprng** : External dependency for cryptographically secure random number generation

Sources:
[README.md57-82](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L57-L82)

## Data Flow and Processing

The following diagram illustrates how data flows through NssMPClib during
secure computation:

The workflow typically consists of:

1. **Data Preparation** : Converting standard PyTorch tensors to `RingTensor` objects
2. **Secret Sharing** : Distributing data among parties using appropriate secret sharing schemes
3. **Protocol Execution** : Performing secure operations using cryptographic protocols
4. **Result Reconstruction** : Reconstructing the final results from shared values

Sources:
[README.md31-55](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L31-L55)

## Computation Models

NssMPClib supports two primary computation models:

### 2-Party Semi-Honest Model

In the 2-party setting:

* Data is split between two parties (client and server)
* Uses Arithmetic Secret Sharing (ASS)
* Suitable for scenarios like privacy-preserving inference where a client wants to keep their data private while using a server's model

For more details, see [Semi-Honest Client-Server
Model](/XidianNSS/NssMPClib/5.1-semi-honest-client-server-model).

### 3-Party Honest-Majority Model

In the 3-party setting:

* Data is split between three parties
* Uses Replicated Secret Sharing (RSS)
* Provides security as long as a majority of parties (at least 2 out of 3) are honest
* Often more efficient for certain operations than 2-party protocols

For more details, see [Honest Majority Model](/XidianNSS/NssMPClib/5.2-honest-
majority-model).

Sources:
[README.md31-55](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L31-L55)

## Core Functionalities

NssMPClib provides a comprehensive set of secure computation functionalities:

### Basic Arithmetic Operations

* Secure addition and subtraction
* Secure multiplication (using Beaver triples)
* Secure division and truncation

### Advanced Operations

* Secure comparison (equality, greater-than)
* Secure bit operations
* Non-linear function approximations (tanh, sigmoid, ReLU, etc.)

### Neural Network Components

* Secure linear layers
* Secure convolution
* Secure activation functions
* Secure pooling operations

Sources:
[README.md31-55](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L31-L55)

## Function Secret Sharing (FSS)

Function Secret Sharing is a key technique used in NssMPClib for efficient
secure comparison operations:

FSS allows for efficient secure evaluation of functionalities like:

* Point functions (for equality tests)
* Comparison functions (for greater-than tests)
* Interval containment (for range checks)

For more details on FSS, see [Function Secret Sharing
(FSS)](/XidianNSS/NssMPClib/3.3-function-secret-sharing-\(fss\)).

Sources:
[README.md46-51](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L46-L51)

## Auxiliary Parameter System

Many secure protocols require pre-generated auxiliary data (also called
"correlated randomness"). NssMPClib implements a comprehensive system for
generating, managing, and using these parameters:

The auxiliary parameter system operates in two phases:

1. **Offline Phase** : Parameters are generated ahead of time
2. **Online Phase** : Parameters are consumed during secure computation

For more details, see [Auxiliary Parameter
System](/XidianNSS/NssMPClib/6-auxiliary-parameter-system).

Sources:
[README.md45-51](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L45-L51)

## Getting Started

To start using NssMPClib:

1. **Installation** :

       pip install .

2. **Explore Tutorials** : NssMPClib provides a series of tutorials in the form of Jupyter notebooks that explain key concepts and usage patterns:

    * Basic data types (`RingTensor`)
    * Secret sharing schemes (Arithmetic, Replicated)
    * Function Secret Sharing
    * Neural Network Inference
    * Parameter generation and management

For detailed installation instructions and configuration, see [Installation
and Configuration](/XidianNSS/NssMPClib/8.1-installation-and-configuration).
For a guide to the available tutorials, see [Tutorial
Overview](/XidianNSS/NssMPClib/8.2-tutorial-overview).

Sources:
[README.md10-55](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L10-L55)

## License and Contact

NssMPClib is released under the MIT License and is maintained by the XDU NSS
Lab.

Contact: [xidiannss@gmail.com](mailto:xidiannss@gmail.com)

Sources:
[README.md92-98](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L92-L98)
[LICENSE1-21](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/LICENSE#L1-L21)


# Core Data Structures

Relevant source files

* [NssMPC/common/ring/ring_tensor.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py)
* [tutorials/Tutorial_1_Ring_Tensor.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb)

This page explains the fundamental data structures used in NssMPClib, which
form the foundation for secure multiparty computation. The primary focus is on
the `RingTensor` class, which serves as the core data structure for all secure
computations. For details about CUDA optimizations used with these structures,
see [CUDA Utilities](/XidianNSS/NssMPClib/2.2-cuda-utilities). For information
about random number generation, see [Pseudo-Random Number
Generation](/XidianNSS/NssMPClib/2.3-pseudo-random-number-generation).

## Introduction to Core Data Structures

NssMPClib is built around the concept of secure computation on tensor data. To
achieve this, the library implements a specialized data structure called
`RingTensor` that provides the necessary abstractions for operating on data
within a mathematical ring. This structure serves as the foundation for
implementing secret sharing schemes and secure protocols.

Sources:
[NssMPC/common/ring/ring_tensor.py13-26](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L13-L26)

## RingTensor: The Fundamental Data Type

The `RingTensor` class encapsulates tensor data in a mathematical ring
structure, providing a foundation for secure computation. It wraps PyTorch
tensors and adds functionality specific to secure multiparty computation.

### Definition and Attributes

A `RingTensor` contains three key attributes:

1. **tensor** : A PyTorch tensor that holds the actual data
2. **dtype** : The data type of the RingTensor ('int' or 'float')
3. **bit_len** : The expected bit length for binary representation

Sources:
[NssMPC/common/ring/ring_tensor.py26-58](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L26-L58)

### Data Type and Scale

`RingTensor` supports two primary data types:

1. **Integer type** ('int'): Represents exact integer values with scale=1
2. **Floating-point type** ('float'): Represents fixed-point values with a scaling factor (default is 2^16=65536)

The scaling factor is crucial for maintaining precision when working with
fractional values in secure computation settings. For floating-point
operations, values are multiplied by the scale to convert them to integers,
and operations are performed on these scaled integers.

Sources:
[NssMPC/common/ring/ring_tensor.py50-57](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L50-L57)
[NssMPC/common/ring/ring_tensor.py923-934](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L923-L934)

### Conversion Between Torch Tensors and RingTensor

NssMPClib provides methods to convert between PyTorch tensors and `RingTensor`
objects:

1. **convert_to_ring()** : Converts a PyTorch tensor to a `RingTensor`
2. **convert_to_real_field()** : Converts a `RingTensor` back to a PyTorch tensor

These conversion functions handle the scaling automatically based on the data
type.

Sources:
[NssMPC/common/ring/ring_tensor.py660-683](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L660-L683)
[NssMPC/common/ring/ring_tensor.py923-934](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L923-L934)
[tutorials/Tutorial_1_Ring_Tensor.ipynb72-82](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb#L72-L82)

### Supported Data Types

`RingTensor` supports conversions from multiple PyTorch data types:

PyTorch Type| RingTensor Type| Scale Applied  
---|---|---  
torch.int64| 'int'| 1  
torch.int32| 'int'| 1  
torch.float64| 'float'| 65536  
torch.float32| 'float'| 65536  

Sources:
[tutorials/Tutorial_1_Ring_Tensor.ipynb132-155](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb#L132-L155)

## Operations on RingTensor

The `RingTensor` class supports a wide range of operations that allow for
computation on the ring.

### Arithmetic Operations

`RingTensor` supports basic arithmetic operations that are fundamental for
secure computation:

Operation| Symbol| Method| Notes  
---|---|---|---  
Addition| +| **add**|  Preserves scale  
Subtraction| -| **sub**|  Preserves scale  
Multiplication| *|  **mul**|  Automatically applies scaling  
Division| /| **truediv**|  Automatically applies scaling  
Matrix Multiplication| @| **matmul**|  Uses optimized implementation for CUDA  

For multiplication between two `RingTensor` objects, the system automatically
handles the scaling to ensure correct fixed-point arithmetic.

Sources:
[NssMPC/common/ring/ring_tensor.py137-318](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L137-L318)
[tutorials/Tutorial_1_Ring_Tensor.ipynb202-223](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb#L202-L223)

### Comparison Operations

`RingTensor` supports comparison operations that follow the semantics of
PyTorch tensors:

Operation| Symbol| Method| Result Type  
---|---|---|---  
Less than| <| **lt**|  Boolean RingTensor  
Less than or equal| <=| **le**|  Boolean RingTensor  
Greater than| >| **gt**|  Boolean RingTensor  
Greater than or equal| >=| **ge**|  Boolean RingTensor  
Equal| ==| **eq**|  Boolean RingTensor  
Not equal| !=| **ne**|  Boolean RingTensor  

Unlike arithmetic operations, comparisons return `RingTensor` objects
containing boolean values.

Sources:
[NssMPC/common/ring/ring_tensor.py420-549](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L420-L549)
[tutorials/Tutorial_1_Ring_Tensor.ipynb290-316](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb#L290-L316)

### Tensor Manipulation Operations

`RingTensor` provides methods for reshaping and manipulating tensors:

Operation| Method| Description  
---|---|---  
Reshaping| reshape| Changes the shape of the tensor  
Stacking| stack| Combines multiple tensors along a new dimension  
Concatenation| cat| Combines multiple tensors along an existing dimension  
Unsqueeze| unsqueeze| Adds a dimension of size 1  
Squeeze| squeeze| Removes dimensions of size 1  
View| view| Changes shape while preserving data layout  
Permute| permute| Rearranges dimensions  
Flatten| flatten| Combines multiple dimensions into one  


Sources:
[NssMPC/common/ring/ring_tensor.py741-1255](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L741-L1255)
[tutorials/Tutorial_1_Ring_Tensor.ipynb366-383](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb#L366-L383)

### Additional Utility Operations

`RingTensor` includes several utility operations that are useful for secure
computation:

Operation| Method| Description  
---|---|---  
Where| where| Select elements based on a condition  
Random| random| Generate random tensor values  
Arange| arange| Create a sequence of values  
Bit extraction| get_bit| Extract a specific bit  
Bit slicing| bit_slice| Extract a slice of bits  
Ones/Zeros| ones/zeros| Create tensors filled with 1s/0s  

Sources:
[NssMPC/common/ring/ring_tensor.py1352-1602](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L1352-L1602)
[tutorials/Tutorial_1_Ring_Tensor.ipynb422-440](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb#L422-L440)

## RingTensor Construction

`RingTensor` provides multiple ways to create new instances:

Sources:
[NssMPC/common/ring/ring_tensor.py27-48](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L27-L48)
[NssMPC/common/ring/ring_tensor.py1380-1602](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L1380-L1602)

## Memory Management and Device Support

`RingTensor` supports both CPU and CUDA operations, allowing for efficient
computation on different hardware:

Method| Description  
---|---  
to()| Move tensor to a specific device or convert type  
cpu()| Move tensor to CPU  
cuda()| Move tensor to CUDA device  
clone()| Create a copy of the tensor  

For matrix multiplication on CUDA devices, the library uses optimized
implementations to improve performance.

Sources:
[NssMPC/common/ring/ring_tensor.py968-1031](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L968-L1031)
[NssMPC/common/ring/ring_tensor.py294-318](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L294-L318)

## Relationship to Secret Sharing Schemes

The `RingTensor` class serves as the foundation for secret sharing schemes in
NssMPClib. These schemes, such as Arithmetic Secret Sharing (ASS) and
Replicated Secret Sharing (RSS), build upon `RingTensor` to implement secure
multiparty computation protocols.

For more details on the secret sharing schemes, see [Secret Sharing
Schemes](/XidianNSS/NssMPClib/3-secret-sharing-schemes).

Sources:
[NssMPC/common/ring/ring_tensor.py13-26](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L13-L26)

## Summary

The `RingTensor` class is the fundamental data structure in NssMPClib,
providing a bridge between PyTorch tensors and secure computation. It supports
a wide range of operations, handles fixed-point arithmetic through scaling,
and serves as the building block for implementing secret sharing schemes and
secure protocols.

Understanding the `RingTensor` class is essential for developing and using
secure multiparty computation protocols in NssMPClib.


# RingTensor

Relevant source files

* [NssMPC/common/ring/ring_tensor.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py)
* [debug/crypto/tensor/ring_tensor/test_ringtensor.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/crypto/tensor/ring_tensor/test_ringtensor.py)
* [tutorials/Tutorial_1_Ring_Tensor.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb)

RingTensor is the fundamental data structure in NssMPClib that serves as the
foundation for secure computation operations. It provides a way to represent
and manipulate tensors in a mathematical ring structure, which is essential
for implementing cryptographic protocols such as secret sharing.

This documentation covers the definition, initialization, conversion methods,
and operations of the RingTensor class. For information about how RingTensor
is used in Secret Sharing schemes, see [Secret Sharing
Schemes](/XidianNSS/NssMPClib/3-secret-sharing-schemes).

## Overview

RingTensor wraps PyTorch tensors and provides a comprehensive set of
operations to work with them in secure computation contexts. It supports
conversion between regular PyTorch tensors and their ring representation, with
multiple data types (int64, int32, float64, float32).

Sources:
[NssMPC/common/ring/ring_tensor.py13-35](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L13-L35)
[tutorials/Tutorial_1_Ring_Tensor.ipynb10-14](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb#L10-L14)

## Class Definition and Initialization

The RingTensor class is defined with several initialization methods to support
creating a RingTensor from different input types.

### Class Definition

Sources:
[NssMPC/common/ring/ring_tensor.py13-42](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L13-L42)

### Initialization Methods

RingTensor provides multiple initialization methods using Python's
`@singledispatchmethod` decorator to support different input types:

1. Default initialization (empty)
2. Initialization from a PyTorch tensor
3. Initialization from integers or lists



    # Example initialization
    x_on_ring = RingTensor.convert_to_ring(torch.tensor([1.0, 2.0, 3.0]))
    y_on_ring = RingTensor([[1, 2, 3], [4, 5, 6]])  # From list

Sources:
[NssMPC/common/ring/ring_tensor.py26-48](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L26-L48)
[tutorials/Tutorial_1_Ring_Tensor.ipynb71-82](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb#L71-L82)

## Conversion Between PyTorch Tensors and RingTensor

### Converting to RingTensor

The `convert_to_ring` static method converts PyTorch tensors to RingTensor
objects. This method handles the scaling process for different data types.



    # Converting a PyTorch tensor to RingTensor
    x = torch.tensor([1.0, 2.0, 3.0])
    x_on_ring = RingTensor.convert_to_ring(x)

Sources:
[NssMPC/common/ring/ring_tensor.py660-683](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L660-L683)
[tutorials/Tutorial_1_Ring_Tensor.ipynb71-82](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb#L71-L82)

### Converting to Real Field

The `convert_to_real_field` method converts a RingTensor back to a regular
PyTorch tensor.



    # Converting a RingTensor back to a PyTorch tensor
    x_real_field = x_on_ring.convert_to_real_field()

Sources:
[NssMPC/common/ring/ring_tensor.py923-934](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L923-L934)
[tutorials/Tutorial_1_Ring_Tensor.ipynb71-82](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb#L71-L82)

### Data Type Support

RingTensor supports the following PyTorch data types:

* torch.int64
* torch.int32
* torch.float64
* torch.float32

Sources:
[tutorials/Tutorial_1_Ring_Tensor.ipynb92-156](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb#L92-L156)

## Core Properties and Attributes

### Main Attributes

1. **tensor** : The underlying PyTorch tensor
2. **dtype** : The data type of the RingTensor ('int' or 'float')
3. **bit_len** : The expected length of the binary representation

### Key Properties

1. **scale** : Returns the scale factor for the data type (1 for int, typically 65536 for float)
2. **device** : Returns the device where the tensor is stored (e.g., 'cpu', 'cuda')
3. **shape** : Returns the shape of the tensor
4. **T** : Returns the transpose of the tensor

Sources:
[NssMPC/common/ring/ring_tensor.py50-84](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L50-L84)

## Basic Operations

RingTensor supports a wide range of operations, including:

### Arithmetic Operations

* Addition (`+`)
* Subtraction (`-`)
* Multiplication (`*`)
* Division (`/`, `//`)
* Negation (`-x`)
* Modulo (`%`)
* Matrix multiplication (`@`)



    # Arithmetic operations
    result = x_on_ring + y_on_ring  # Addition
    result = x_on_ring - y_on_ring  # Subtraction
    result = x_on_ring * y_on_ring  # Multiplication
    result = x_on_ring / y_on_ring  # Division
    result = x_on_ring @ y_on_ring  # Matrix multiplication

Sources:
[NssMPC/common/ring/ring_tensor.py137-405](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L137-L405)
[tutorials/Tutorial_1_Ring_Tensor.ipynb166-224](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb#L166-L224)

### Comparison Operations

* Equal (`==`)
* Not equal (`!=`)
* Greater than (`>`)
* Greater than or equal (`>=`)
* Less than (`<`)
* Less than or equal (`<=`)



    # Comparison operations
    result = x_on_ring < y_on_ring  # Less than
    result = x_on_ring <= y_on_ring  # Less than or equal
    result = x_on_ring > y_on_ring  # Greater than
    result = x_on_ring >= y_on_ring  # Greater than or equal
    result = x_on_ring == y_on_ring  # Equal
    result = x_on_ring != y_on_ring  # Not equal

Sources:
[NssMPC/common/ring/ring_tensor.py420-549](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L420-L549)
[tutorials/Tutorial_1_Ring_Tensor.ipynb234-317](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb#L234-L317)

### Bitwise Operations

* Bitwise NOT (`~`)
* Bitwise XOR (`^`)
* Bitwise OR (`|`)
* Bitwise AND (`&`)
* Right shift (`>>`)
* Left shift (`<<`)

Sources:
[NssMPC/common/ring/ring_tensor.py128-658](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L128-L658)

## Advanced Operations

RingTensor provides many advanced operations to manipulate tensors:

### Tensor Manipulation

* `reshape`: Changes the shape of the tensor
* `view`: Returns a new tensor with the same data but different shape
* `flatten`: Flattens the tensor
* `permute`: Permutes the dimensions of the tensor
* `transpose`: Transposes specific dimensions of the tensor
* `unsqueeze`: Adds a dimension of size 1
* `squeeze`: Removes dimensions of size 1



    # Reshaping operations
    result = x_on_ring.reshape(-1, 6)  # Reshape to a 1×6 tensor
    result = x_on_ring.unsqueeze(dim=1)  # Add a dimension

Sources:
[NssMPC/common/ring/ring_tensor.py1059-1255](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L1059-L1255)
[tutorials/Tutorial_1_Ring_Tensor.ipynb365-384](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb#L365-L384)

### Concatenation and Stacking

* `cat`: Concatenates tensors along a specific dimension
* `stack`: Stacks tensors along a new dimension



    # Concatenation and stacking
    result = RingTensor.cat((x_on_ring, y_on_ring))  # Concatenate tensors
    result = RingTensor.stack((x_on_ring, y_on_ring))  # Stack tensors

Sources:
[NssMPC/common/ring/ring_tensor.py741-791](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L741-L791)
[tutorials/Tutorial_1_Ring_Tensor.ipynb365-384](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb#L365-L384)

### Special Functions

* `where`: Conditional selection of elements
* `random`: Generate random tensors
* `arange`: Create a tensor with a range of values
* `exp`: Calculate exponential
* `tanh`: Calculate hyperbolic tangent



    # Special functions
    condition = x_on_ring > y_on_ring
    result = RingTensor.where(condition, x_on_ring, y_on_ring)  # Where
    
    # Random tensor
    result = RingTensor.random(shape=(2, 3), dtype='int', device='cpu', down_bound=0, upper_bound=10)
    
    # Arange function
    result = RingTensor.arange(start=0, end=10, step=2, dtype='int', device='cpu')

Sources:
[NssMPC/common/ring/ring_tensor.py1352-1602](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/ring/ring_tensor.py#L1352-L1602)
[tutorials/Tutorial_1_Ring_Tensor.ipynb422-441](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb#L422-L441)

## RingTensor in NssMPClib Architecture

The RingTensor class is a fundamental component in the NssMPClib architecture,
serving as the foundation for secure computation:

Sources:
[tutorials/Tutorial_1_Ring_Tensor.ipynb10-14](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb#L10-L14)

## Usage Patterns

Below are the common usage patterns for RingTensor:

### 1\. Create RingTensors from PyTorch tensors



    from NssMPC import RingTensor
    import torch
    
    # Create PyTorch tensor
    x = torch.tensor([1.0, 2.0, 3.0])
    
    # Convert to RingTensor
    x_on_ring = RingTensor.convert_to_ring(x)

### 2\. Perform operations on RingTensors



    # Arithmetic operations
    y_on_ring = RingTensor.convert_to_ring(torch.tensor([2.0]))
    result = x_on_ring + y_on_ring  # Addition
    result = x_on_ring - y_on_ring  # Subtraction
    result = x_on_ring * y_on_ring  # Multiplication
    result = x_on_ring @ y_on_ring.T  # Matrix multiplication

### 3\. Convert results back to PyTorch tensors



    # Convert back to PyTorch tensor
    result_torch = result.convert_to_real_field()

Sources:
[tutorials/Tutorial_1_Ring_Tensor.ipynb71-224](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb#L71-L224)

## Conclusion

RingTensor is the cornerstone of secure computation in NssMPClib. It provides
the foundational data structure upon which secret sharing schemes and
protocols are built. By understanding RingTensor operations, developers can
effectively utilize the higher-level secure computation features of NssMPClib.


# CUDA Utilities

Relevant source files

* [NssMPC/common/utils/cuda_utils.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/utils/cuda_utils.py)
* [NssMPC/crypto/primitives/arithmetic_secret_sharing/_arithmetic_base.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/_arithmetic_base.py)

This page documents the CUDA optimization utilities used for tensor operations
in NssMPClib. These utilities address specific challenges in performing
integer matrix multiplications on CUDA-enabled devices, providing efficient
implementations for both 32-bit and 64-bit integer operations.

For information about other core data structures, see [Core Data
Structures](/XidianNSS/NssMPClib/2-core-data-structures) or
[RingTensor](/XidianNSS/NssMPClib/2.1-ringtensor).

## 1\. Overview

The CUDA utilities module provides specialized functions for efficiently
performing integer matrix multiplications on CUDA-enabled GPU devices. Since
CUDA does not natively support efficient integer matrix multiplication, these
utilities implement optimized algorithms that decompose integer matrices into
smaller bit components that can be computed efficiently using floating-point
operations.

Sources:
[NssMPC/common/utils/cuda_utils.py1-117](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/utils/cuda_utils.py#L1-L117)

## 2\. Core Functions

The CUDA utilities module provides several key functions for integer matrix
multiplication:

### 2.1 Matrix Multiplication Dispatcher

The main entry point for CUDA-optimized matrix multiplication is the
`cuda_matmul` function. This function dispatches to the appropriate
implementation based on the data type of the input tensors:

Sources:
[NssMPC/common/utils/cuda_utils.py12-27](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/utils/cuda_utils.py#L12-L27)

### 2.2 32-bit Integer Matrix Multiplication

The `cuda_matmul_32` function implements an optimized algorithm for
multiplying 32-bit integer matrices on CUDA:

1. Split each matrix element into high (8-bit) and low (24-bit) parts
2. Convert these parts to floating-point representation (`torch.float64`)
3. Perform four floating-point matrix multiplications
4. Combine the results with appropriate bit shifting to obtain the final integer result

Sources:
[NssMPC/common/utils/cuda_utils.py30-59](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/utils/cuda_utils.py#L30-L59)

### 2.3 64-bit Integer Matrix Multiplication

The `cuda_matmul_64` function implements a more complex algorithm for 64-bit
integer matrix multiplication, based on the approach described in the CrypTen
paper:

1. Split each matrix into 4 blocks of 16 bits each
2. Perform matrix multiplications between all pairs of blocks
3. Combine the results with appropriate bit shifting to obtain the final integer result

Sources:
[NssMPC/common/utils/cuda_utils.py62-89](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/utils/cuda_utils.py#L62-L89)

### 2.4 Matrix Splitting Utility

The `split_matrix` function supports the 64-bit implementation by splitting
matrices into blocks:

Sources:
[NssMPC/common/utils/cuda_utils.py92-117](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/utils/cuda_utils.py#L92-L117)

## 3\. Technical Details

### 3.1 Implementation Approach

The CUDA optimization approach addresses a fundamental limitation: CUDA's lack
of direct support for integer matrix multiplication. The implementation uses
two different strategies based on the integer bit-width:

Integer Type| Strategy| Algorithm  
---|---|---  
32-bit (int32)| High/Low Split| Split each value into 8-bit and 24-bit parts,
perform floating-point matrix multiplications, then recombine  
64-bit (int64)| Block Split| Split each value into four 16-bit blocks, perform
floating-point matrix multiplications between all block pairs, then recombine

Sources:
[NssMPC/common/utils/cuda_utils.py12-117](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/utils/cuda_utils.py#L12-L117)

### 3.2 Ring Arithmetic Considerations

The implementations take care to respect the ring arithmetic properties
required by the secure computation protocols in NssMPClib by applying modulo
operations:



    result = (operations) % RING_MAX


This ensures that all results remain within the defined ring, which is
essential for the correctness of the secure computation protocols.

Sources:
[NssMPC/common/utils/cuda_utils.py53-56](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/utils/cuda_utils.py#L53-L56)

### 3.3 CrypTen Inspiration

The 64-bit implementation is inspired by the approach described in the CrypTen
paper, "Secure Multi-Party Computation Meets Machine Learning"
(<https://arxiv.org/abs/2109.00984>), which provides an efficient method for
performing large integer matrix multiplications on GPU hardware.

Sources:
[NssMPC/common/utils/cuda_utils.py62-75](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/utils/cuda_utils.py#L62-L75)

## 4\. Usage in NssMPClib

These CUDA utilities are used throughout the library whenever matrix
multiplication operations are performed on integer tensors in a CUDA context.
They provide the performance benefits of GPU acceleration while maintaining
the integer precision required for secure computation protocols.

The primary consumer of these utilities is the `RingTensor` class, which forms
the foundation of the secure computation framework. The CUDA utilities enable
efficient implementation of core operations like matrix multiplication, which
are essential for machine learning applications.

Additionally, the `ArithmeticBase` class, which is the foundation for both
Arithmetic Secret Sharing (ASS) and Replicated Secret Sharing (RSS)
implementations, delegates operations to these utilities through the
`RingTensor` class.

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/_arithmetic_base.py1-583](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/_arithmetic_base.py#L1-L583)

## 5\. Limitations and Considerations

### 5.1 Precision Limitations

The CUDA implementations have precision limitations to consider:

* For `cuda_matmul_32`, the precision is limited by the conversion to 64-bit floating-point numbers
* For larger matrices or values close to the ring size, numerical errors may occur

### 5.2 Performance Considerations

While these utilities provide GPU acceleration, there are trade-offs:

* The block-splitting approach adds computational overhead
* For small matrices, the CPU implementation might outperform the CUDA implementation due to data transfer overhead
* The 64-bit implementation is more complex and may have higher overhead than the 32-bit implementation

Sources:
[NssMPC/common/utils/cuda_utils.py12-27](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/utils/cuda_utils.py#L12-L27)


# Pseudo-Random Number Generation

Relevant source files

* [NssMPC/common/random/prg.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/random/prg.py)
* [NssMPC/config/__init__.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/config/__init__.py)
* [NssMPC/config/configs.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/config/configs.py)

## Purpose and Scope

This page documents the pseudo-random number generation (PRNG) system in
NssMPClib. The PRNG system provides the randomness required for secure multi-
party computation protocols, including generating shares for secret sharing
schemes, creating random masks, and producing auxiliary values for
cryptographic operations.

For information about the core data structure that uses these random numbers,
see [RingTensor](/XidianNSS/NssMPClib/2.1-ringtensor).

## PRNG System Overview

NssMPClib implements two main PRNG approaches:

1. **`PRG` class**: An AES-based implementation (default) that supports parallel random number generation
2. **`MT19937_PRG` class**: A Mersenne Twister implementation for single-seed generation

### PRNG Class Architecture

Sources:
[NssMPC/common/random/prg.py12-201](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/random/prg.py#L12-L201)

## PRG Class (AES-based PRNG)

The `PRG` class implemented in
[NssMPC/common/random/prg.py12-160](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/random/prg.py#L12-L160)
is the primary PRNG implementation in NssMPClib. It acts as a wrapper around
the AES-based PRG from the `torchcsprng` library, providing a convenient
interface for generating cryptographically secure random numbers for secure
computation protocols.

### Key Features

* **Parallel Generation** : Supports simultaneous generation of multiple random numbers from different seeds
* **Multiple Output Formats** : Can generate both raw `torch.Tensor` and `RingTensor` objects
* **Bit-Length Control** : Allows specifying either the exact bit length or the tensor length for generated random numbers

### Important Methods

Method| Description  
---|---  
`__init__(kernel='AES', device=None)`| Initializes a PRG instance with
specified kernel and device  
`set_seeds(seeds)`| Sets multiple seeds for parallel generation as either a
`RingTensor` or a `torch.Tensor`  
`bit_random_tensor(bits, device=None)`| Generates `torch.Tensor` with n-bit
random numbers  
`random_tensor(length, device=None)`| Generates `torch.Tensor` with random
numbers of specified length  
`bit_random(bits, dtype=None, device=None)`| Generates `RingTensor` with n-bit
random numbers  
`random(length, dtype=None, device=None)`| Generates `RingTensor` with random
numbers of specified length

Sources:
[NssMPC/common/random/prg.py18-160](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/random/prg.py#L18-L160)

### Parallel Generation

A key feature of the `PRG` class is its support for parallel random number
generation. When multiple seeds are provided via the `set_seeds` method, the
system can generate multiple streams of random numbers simultaneously:



    # Set two seeds for parallel generation
    seeds = torch.tensor([12345, 67890], dtype=torch.int64)
    prg.set_seeds(seeds)
    
    # The parallel_num property will return 2
    parallel_count = prg.parallel_num
    
    # Generate random numbers - will produce multiple streams simultaneously
    random_values = prg.bit_random_tensor(bits=32)

Sources:
[NssMPC/common/random/prg.py54-71](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/random/prg.py#L54-L71)
[NssMPC/common/random/prg.py44-52](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/random/prg.py#L44-L52)

### Random Number Generation Flow

Sources:
[NssMPC/common/random/prg.py73-160](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/random/prg.py#L73-L160)

## MT19937_PRG Class (Mersenne Twister)

The `MT19937_PRG` class provides an alternative PRNG implementation using the
Mersenne Twister algorithm via `torchcsprng.create_mt19937_generator`. Unlike
the `PRG` class, it uses a single seed and only provides direct generation of
`RingTensor` objects.

### Key Methods

Method| Description  
---|---  
`__init__(dtype=data_type, device=DEVICE)`| Initializes an MT19937_PRG
instance with the specified data type and device  
`set_seeds(seed)`| Sets a single seed (integer) for the generator  
`random(length, dtype=DTYPE)`| Generates random numbers of specified length as
a `RingTensor`

Sources:
[NssMPC/common/random/prg.py163-201](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/random/prg.py#L163-L201)

### Implementation Details

The `MT19937_PRG` class uses the Mersenne Twister algorithm from torchcsprng:



    def set_seeds(self, seed):
        # Create a Mersenne Twister generator with the provided seed
        self.generator = torchcsprng.create_mt19937_generator(seed)
    
    def random(self, length, dtype=DTYPE):
        # Generate random integers in the full range of the data type
        return RingTensor(
            torch.empty(length, dtype=self.dtype, device=self.device).random_(
                torch.iinfo(self.dtype).min, to=None, generator=self.generator
            ), dtype
        )

Sources:
[NssMPC/common/random/prg.py177-201](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/random/prg.py#L177-L201)

## Configuration

The PRNG system can be configured through the NssMPClib configuration system.
The relevant configuration parameter is `PRG_TYPE`, which determines the
default PRNG implementation to use:



    # Loaded from config.json in configs.py
    PRG_TYPE = config['PRG_TYPE']

Sources:
[NssMPC/config/configs.py22](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/config/configs.py#L22-L22)

## Integration with Secure Computation

The PRNG system is a foundational component of NssMPClib, generating the
random values needed for various secure computation protocols.

### PRNG in the NssMPClib Architecture

Sources:
[NssMPC/common/random/prg.py12-201](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/random/prg.py#L12-L201)

## Usage Examples

### Using PRG (AES-based)



    from NssMPC.common.random.prg import PRG
    import torch
    
    # Create a PRG instance
    prg = PRG()
    
    # Set multiple seeds for parallel generation
    seeds = torch.tensor([12345, 67890], dtype=torch.int64)
    prg.set_seeds(seeds)
    
    # Get the number of parallel PRGs
    num_parallel = prg.parallel_num  # Should be 2
    
    # Generate random tensors
    # Each tensor will have a dimension corresponding to the number of parallel PRGs
    random_tensor = prg.bit_random_tensor(bits=32)  # Generate 32-bit random numbers
    random_ring_tensor = prg.bit_random(bits=64)    # Generate 64-bit random numbers as RingTensor

### Using MT19937_PRG



    from NssMPC.common.random.prg import MT19937_PRG
    
    # Create an MT19937_PRG instance
    mt_prg = MT19937_PRG()
    
    # Set a seed
    mt_prg.set_seeds(seed=12345)
    
    # Generate a random RingTensor
    random_ring_tensor = mt_prg.random(length=100)  # Generate 100 random numbers as RingTensor

Sources:
[NssMPC/common/random/prg.py12-201](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/common/random/prg.py#L12-L201)


# Secret Sharing Schemes

Relevant source files

* [NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py)
* [NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py)

This page provides an overview of the secret sharing schemes implemented in
NssMPClib. Secret sharing is a fundamental building block for secure multi-
party computation (MPC), enabling multiple parties to jointly compute
functions over their private inputs without revealing those inputs to each
other.

For details about specific secret sharing implementations, see [Arithmetic
Secret Sharing (ASS)](/XidianNSS/NssMPClib/3.1-arithmetic-secret-
sharing-\(ass\)), [Replicated Secret Sharing
(RSS)](/XidianNSS/NssMPClib/3.2-replicated-secret-sharing-\(rss\)), and
[Function Secret Sharing (FSS)](/XidianNSS/NssMPClib/3.3-function-secret-
sharing-\(fss\)).

## Secret Sharing Overview

Secret sharing splits sensitive data into multiple "shares" that individually
reveal nothing about the original data. The original data can only be
reconstructed when a sufficient number of shares are combined. In MPC
protocols, parties perform computations directly on these shares, allowing
them to jointly compute results without exposing their private inputs.

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py505-530](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L505-L530)
[NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py452-468](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L452-L468)

## Secret Sharing Schemes in NssMPClib

NssMPClib implements three main types of secret sharing schemes:

### 1\. Arithmetic Secret Sharing (ASS)

Arithmetic Secret Sharing is the foundation for 2-party secure computation in
NssMPClib. In this scheme, a value `x` is split into two shares `x₁` and `x₂`
such that `x = x₁ + x₂`. Each party receives one share, and neither share
reveals information about the original value on its own.

The implementation is in the `ArithmeticSecretSharing` class, which provides
methods for performing arithmetic operations (addition, subtraction,
multiplication, etc.) directly on shares.

### 2\. Replicated Secret Sharing (RSS)

Replicated Secret Sharing is used for 3-party computation in NssMPClib. In
this scheme, a value `x` is split into three shares `x₀`, `x₁`, and `x₂` such
that `x = x₀ + x₁ + x₂`. Each party receives two shares in a circular pattern:

* Party 0 holds [x₀, x₁]
* Party 1 holds [x₁, x₂]
* Party 2 holds [x₂, x₀]

This replication pattern enables more efficient computation protocols,
particularly for multiplication.

The implementation is in the `ReplicatedSecretSharing` class, which provides
methods similar to ASS but optimized for the 3-party setting.

### 3\. Function Secret Sharing (FSS)

Function Secret Sharing allows for the evaluation of specific functions on
secret-shared data. NssMPClib implements several FSS primitives including
Distributed Point Function (DPF), Distributed Comparison Function (DCF), and
Distributed Interval Containment Function (DICF).

These FSS primitives are particularly important for implementing comparison
operations (equality, greater than, etc.) which are not naturally compatible
with arithmetic secret sharing alone.

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py13-557](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L13-L557)
[NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py20-550](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L20-L550)

## Class Structure and Implementation

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py13-42](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L13-L42)
[NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py20-49](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L20-L49)

## Share Distribution Patterns

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py533-556](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L533-L556)
[NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py452-468](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L452-L468)

## Core Operations on Secret Shares

Both ASS and RSS implement a comprehensive set of operations on secret-shared
values:

### Arithmetic Operations

Operation| ASS Implementation| RSS Implementation  
---|---|---  
Addition| Direct addition of shares| Direct addition of shares  
Subtraction| Direct subtraction of shares| Direct subtraction of shares  
Multiplication| Uses Beaver triples protocol| Uses specialized protocols based
on party model  
Matrix Multiplication| Secure matrix multiplication protocol| Vectorized
matrix multiplication  
Division| Secure division protocol| Composition of other operations

### Comparison Operations

Operation| Implementation  
---|---  
Equality (==)| Uses secure equality protocol  
Greater than or equal (>=)| Uses secure comparison protocol  
Less than or equal (<=)| Derived from >=  
Greater than (>)| Derived from <=  
Less than (<)| Derived from >=  

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py93-362](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L93-L362)
[NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py97-346](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L97-L346)

## Sharing and Reconstruction

Both schemes implement methods for creating shares from a value and
reconstructing the original value from shares:

### Arithmetic Secret Sharing (ASS)

### Replicated Secret Sharing (RSS)

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py517-556](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L517-L556)
[NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py470-508](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L470-L508)

## Key Methods for Working with Secret Shares

### ArithmeticSecretSharing

* **share** : Creates shares from a RingTensor for 2-party computation
* **restore** : Reconstructs the original value from shares
* **restore_from_shares** : Static method to combine shares without communication

### ReplicatedSecretSharing

* **share** : Creates shares from a RingTensor for 3-party computation
* **restore** : Reconstructs the original value from shares
* **reshare** : Converts single shares to replicated shares
* **random** : Generates random shared values
* **rand_like** : Generates random shared values with the same shape as input

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py503-557](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L503-L557)
[NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py426-550](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L426-L550)

## Integration with Party Models

The secret sharing schemes in NssMPClib are designed to work with specific
party models:

* **ArithmeticSecretSharing** is designed to work with the `SemiHonestCS` party model for 2-party computation
* **ReplicatedSecretSharing** is designed to work with the `HonestMajorityParty` model for 3-party computation

Both classes include parameters for party objects, allowing operations on
shares to be tied to specific parties. This integration enables secure
communication and computation across the network.

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py24-41](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L24-L41)
[NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py30-49](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L30-L49)


# Arithmetic Secret Sharing (ASS)

Relevant source files

* [NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py)
* [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py)
* [debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py)
* [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb)

Arithmetic Secret Sharing (ASS) is a cryptographic primitive implemented in
NssMPClib for secure two-party computation. It enables two parties to jointly
compute functions on their private data without revealing anything beyond the
final result. ASS serves as the foundation for semi-honest security in the
two-party setting.

For information about the three-party sharing scheme, see [Replicated Secret
Sharing (RSS)](/XidianNSS/NssMPClib/3.2-replicated-secret-sharing-\(rss\)).

## Secret Sharing Mechanism

In Arithmetic Secret Sharing, a value x is split into two random shares x₀ and
x₁ such that x = x₀ + x₁. The sharing process:

1. The party with the original data generates a random value x₀
2. Calculates x₁ = x - x₀
3. Keeps one share and sends the other to the second party

This way, each individual share appears random and reveals nothing about the
original value x, but when combined, they reconstruct the exact original
value.

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py533-556](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L533-L556)
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb118-121](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L118-L121)

## Implementation Structure

The Arithmetic Secret Sharing implementation consists of a class that provides
methods for creating, manipulating, and operating on shared values.

### Class Hierarchy

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py13-31](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L13-L31)
[NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py43-47](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L43-L47)

### System Architecture

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py7-11](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L7-L11)
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb23-29](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L23-L29)

## Key Operations

### Creating and Reconstructing Shared Values

To use Arithmetic Secret Sharing:

1. **Create a RingTensor** from original data
2. **Share** the RingTensor between parties
3. **Create ASS objects** from these shares on each party
4. **Perform operations** on the shared data
5. **Reconstruct** the result



    # Creating shares
    x = RingTensor.convert_to_ring(tensor_data)
    shares = ArithmeticSecretSharing.share(x, 2)  # Returns [share0, share1]
    
    # Creating ASS objects
    shared_x_server = ArithmeticSecretSharing(shares[0], server)
    shared_x_client = ArithmeticSecretSharing(shares[1], client)
    
    # Reconstructing
    result = shared_x_server.restore()  # Requires communication with client
    real_result = result.convert_to_real_field()

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py517-556](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L517-L556)
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb176-185](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L176-L185)
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb260-277](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L260-L277)

### Supported Operations

The `ArithmeticSecretSharing` class supports various operations on shared
values:

Operation Type| Operations| Implementation| Communication Required  
---|---|---|---  
Basic Arithmetic| Addition, Subtraction| Local operations| No  
| Multiplication| Beaver triples protocol| Yes  
| Division| Secure division protocol| Yes  
Matrix Operations| Matrix multiplication| Matrix Beaver triples| Yes  
Comparison| ==, >=, >, <=, <| Function Secret Sharing| Yes  
Non-linear Functions| exp, rsqrt, tanh| Specialized protocols| Yes  
Tensor Manipulation| cat, stack, gather, roll, rotate| Local operations| No  

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py93-501](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L93-L501)

#### Addition and Subtraction

Addition and subtraction are performed locally without communication:



    # Addition
    result = shared_x + shared_y
    
    # Subtraction
    result = shared_x - shared_y

The operations are executed by each party on their respective shares.

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py93-124](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L93-L124)
[NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py125-156](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L125-L156)

#### Multiplication

Multiplication uses the Beaver triples technique, which requires pre-generated
auxiliary data:



    # Multiplication
    result = shared_x * shared_y  # Internally calls beaver_mul

The multiplication protocol:

1. Uses pre-generated Beaver triples (a, b, c) where c = a × b
2. Computes masked values of the inputs
3. Exchanges masked values between parties
4. Combines the masked values and triples to compute the result

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py158-183](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L158-L183)
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb398-416](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L398-L416)

#### Comparison Operations

The ASS class implements comparison operations that work on shared values:



    # Equality check
    eq_result = shared_x == shared_y  # Returns 1 if equal, 0 otherwise
    
    # Greater than or equal
    ge_result = shared_x >= shared_y
    
    # Less than
    lt_result = shared_x < shared_y

These operations rely on Function Secret Sharing (FSS) protocols that allow
the parties to evaluate comparison functions without revealing their inputs.

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py277-362](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L277-L362)
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb499-576](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L499-L576)

## Protocol Flow in ASS Computation

The following diagram illustrates the complete workflow of a secure two-party
computation using ASS:

Sources:
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb75-104](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L75-L104)
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb176-217](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L176-L217)
[debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py14-37](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py#L14-L37)
[debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py12-24](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py#L12-L24)

## Example Party Interaction

The following diagram illustrates the communication between server and client
during a secure computation:

Sources:
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb75-104](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L75-L104)
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb190-217](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L190-L217)

## Security Properties

The ASS implementation in NssMPClib provides:

1. **Input Privacy** : Each party's input remains hidden from the other party
2. **Semi-honest Security** : Protection against parties that follow the protocol but try to learn additional information
3. **Correctness** : The computation produces the same result as if performed on the original, non-shared data

The security relies on:

* The randomness of the shares
* The security of the underlying communication channel
* The pre-generated auxiliary data used in protocols

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py7-20](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/arithmetic_secret_sharing.py#L7-L20)
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb7-9](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L7-L9)

## References

* For details on the RingTensor data structure, see [RingTensor](/XidianNSS/NssMPClib/2.1-ringtensor)
* For information about the semi-honest party model, see [Semi-Honest Client-Server Model](/XidianNSS/NssMPClib/5.1-semi-honest-client-server-model)
* For auxiliary parameters used in secure computation protocols, see [Auxiliary Parameter System](/XidianNSS/NssMPClib/6-auxiliary-parameter-system)
* For an alternative sharing scheme for three parties, see [Replicated Secret Sharing (RSS)](/XidianNSS/NssMPClib/3.2-replicated-secret-sharing-\(rss\))


# Replicated Secret Sharing (RSS)

Relevant source files

* [NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py)
* [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb)
* [tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb)
* [tutorials/Tutorial_5_Parameter.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_5_Parameter.ipynb)
* [tutorials/Tutorial_6_Function_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb)
* [tutorials/Tutorial_7_Neural_Network_Inference.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_7_Neural_Network_Inference.ipynb)

Replicated Secret Sharing (RSS) is a cryptographic primitive that enables
secure 3-party computation in NssMPClib using an honest majority model. It
splits a secret value into shares that are distributed among three parties in
a replicated manner, allowing them to perform secure computations without
revealing the underlying data.

For 2-party secure computation using Arithmetic Secret Sharing (ASS), see
[Arithmetic Secret Sharing (ASS)](/XidianNSS/NssMPClib/3.1-arithmetic-secret-
sharing-\(ass\)).

## Core Concepts

RSS is built on the principle that a secret can be securely shared among
multiple parties such that no individual party can learn the secret, but
together they can perform computations on it.

Key properties:

* Each party holds two out of three shares in a replicated pattern
* No single party has enough information to recover the secret
* Secure computation requires at least 2 honest parties (honest majority)
* Addition and linear operations can be performed locally
* Multiplication and non-linear operations require interaction between parties

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py19-35](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L19-L35)

## Implementation

The RSS scheme is implemented in the `ReplicatedSecretSharing` class which
extends the `ArithmeticBase` class.

The `ReplicatedSecretSharing` class holds a `RingPair` object that contains
two `RingTensor` objects representing the two shares held by the party.

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py38-49](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L38-L49)

## Share Generation and Distribution

### Share Creation

The `share` method splits a secret `RingTensor` into three RSS instances:

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py451-468](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L451-L468)

### Share Distribution

The `gen_and_share` method handles the distribution of shares among parties:

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py426-449](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L426-L449)

## Secret Restoration

The `restore` method reconstructs the original secret by combining the shares:

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py470-483](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L470-L483)

## Operations on Secret Shares

The `ReplicatedSecretSharing` class supports various operations on shared
data:

### Arithmetic Operations

Operation| Implementation| Description  
---|---|---  
Addition| `__add__`| Adds corresponding shares component-wise  
Subtraction| `__sub__`| Subtracts corresponding shares component-wise  
Multiplication| `__mul__`| Uses secure protocols for multiplication  
Matrix Multiplication| `__matmul__`| Uses secure protocols for matrix
multiplication

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py97-268](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L97-L268)

### Comparison Operations

Operation| Implementation| Description  
---|---|---  
Greater than or equal to| `__ge__`| Uses secure comparison protocols  
Less than or equal to| `__le__`| Based on negated `__ge__`  
Greater than| `__gt__`| Based on negated `__le__`  
Less than| `__lt__`| Based on negated `__ge__`  

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py271-346](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L271-L346)

### Secure Multiplication Flow

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py164-198](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L164-L198)

### Other Operations

The class also supports:

* Indexing with `__getitem__` and `__setitem__`
* Tensor concatenation with `cat`
* Tensor stacking with `stack`
* Tensor rolling with `roll`
* Tensor rotation with `rotate`

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py51-424](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L51-L424)

## Utility Methods

### Random Share Generation

The class provides methods to generate random shared values:

* `random(shape, party)`: Creates a random RSS instance with the specified shape
* `rand_like(x, party)`: Creates a random RSS instance with the same shape as x

These methods are useful for various protocols that require random shared
values as inputs.

Sources:
[NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py510-550](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/primitives/arithmetic_secret_sharing/replicated_secret_sharing.py#L510-L550)

## Usage Example

Below is a simplified usage flow based on
`Tutorial_3_Replicated_Secret_Sharing.ipynb`:

Sources:
[tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb101-210](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb#L101-L210)

## Integration with MPC Framework

RSS is a fundamental building block in NssMPClib's 3-party computation
framework:

The RSS scheme is primarily used with the `HonestMajorityParty` class for
3-party computation scenarios where at most one party may be corrupt.

Sources:
[NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional.py12-14](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional.py#L12-L14)
[tutorials/Tutorial_7_Neural_Network_Inference.ipynb1-150](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L1-L150)

## Performance Considerations

* RSS operations are generally more efficient than other MPC approaches
* The honest majority model allows for more efficient protocols than dishonest majority
* Special care is needed with floating-point operations due to required truncation
* Matrix operations should use optimized implementations like `v_matmul` for better performance


# Function Secret Sharing (FSS)

Relevant source files

* [debug/crypto/primitives/function_secret_sharing/test_fss.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/crypto/primitives/function_secret_sharing/test_fss.py)
* [debug/crypto/protocol/function_secret_sharing/test_fss.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/crypto/protocol/function_secret_sharing/test_fss.py)
* [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb)
* [tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb)
* [tutorials/Tutorial_5_Parameter.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_5_Parameter.ipynb)
* [tutorials/Tutorial_6_Function_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb)
* [tutorials/Tutorial_7_Neural_Network_Inference.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_7_Neural_Network_Inference.ipynb)

Function Secret Sharing (FSS) is a cryptographic primitive in NssMPClib that
enables efficient secure comparison operations in multi-party computation
(MPC) protocols. FSS allows a function to be split into multiple shares that
reveal nothing individually but can be combined to reproduce the function's
output. This document covers the FSS implementations, their applications, and
usage within the NssMPClib framework.

For information about other secret sharing schemes like Arithmetic Secret
Sharing or Replicated Secret Sharing, see [Arithmetic Secret Sharing
(ASS)](/XidianNSS/NssMPClib/3.1-arithmetic-secret-sharing-\(ass\)) and
[Replicated Secret Sharing (RSS)](/XidianNSS/NssMPClib/3.2-replicated-secret-
sharing-\(rss\)).

## FSS Types and Definitions

NssMPClib implements three primary types of Function Secret Sharing:

Sources:
[tutorials/Tutorial_6_Function_Secret_Sharing.ipynb7-10](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L7-L10)

### Distributed Point Function (DPF)

A Distributed Point Function evaluates to a specific value at a particular
point and zero elsewhere:



    f_{α,β}(x) = {
      β, if x = α
      0, otherwise
    }


Where:

* α is the special input point (hidden)
* β is the output value at that point (hidden)

Sources:
[tutorials/Tutorial_6_Function_Secret_Sharing.ipynb18-24](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L18-L24)
[debug/crypto/primitives/function_secret_sharing/test_fss.py39-52](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/crypto/primitives/function_secret_sharing/test_fss.py#L39-L52)

### Distributed Comparison Function (DCF)

A Distributed Comparison Function evaluates to a specific value when the input
is less than a threshold:



    f_{α,β}(x) = {
      β, if x < α
      0, otherwise
    }


Where:

* α is the comparison threshold (hidden)
* β is the output value when the comparison is true (hidden)

Sources:
[tutorials/Tutorial_6_Function_Secret_Sharing.ipynb88-96](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L88-L96)
[debug/crypto/primitives/function_secret_sharing/test_fss.py24-37](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/crypto/primitives/function_secret_sharing/test_fss.py#L24-L37)

### Distributed Interval Containment Function (DICF)

A Distributed Interval Containment Function evaluates to 1 when the input
falls within a specified interval:



    f_{p,q}(x) = {
      1, if p ≤ x ≤ q
      0, otherwise
    }


Where:

* p is the lower bound of the interval
* q is the upper bound of the interval

NssMPClib implements three variants of DICF:

1. **Standard DICF** : The original implementation based on the 2021 FSS paper
2. **GrottoDICF** : Based on the paper "Grotto: Screaming fast (2+ 1)-PC for ℤ2n via (2, 2)-DPFs"
3. **SigmaDICF** : Based on the paper "SIGMA: Secure GPT Inference with Function Secret Sharing"

Sources:
[tutorials/Tutorial_6_Function_Secret_Sharing.ipynb153-163](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L153-L163)
[debug/crypto/protocol/function_secret_sharing/test_fss.py23-72](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/crypto/protocol/function_secret_sharing/test_fss.py#L23-L72)

## FSS Architecture and Implementation

Each FSS type in NssMPClib is implemented with two main components:

1. **Key Generation (`gen`)**: Executed in the offline phase to create FSS keys
2. **Function Evaluation (`eval`)**: Executed in the online phase to evaluate the function at specific points

Sources:
[debug/crypto/primitives/function_secret_sharing/test_fss.py5-68](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/crypto/primitives/function_secret_sharing/test_fss.py#L5-L68)
[debug/crypto/protocol/function_secret_sharing/test_fss.py6-72](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/crypto/protocol/function_secret_sharing/test_fss.py#L6-L72)

## FSS Key Generation and Evaluation Process

FSS follows a two-phase process for secure function evaluation:

Sources:
[tutorials/Tutorial_6_Function_Secret_Sharing.ipynb29-81](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L29-L81)
[tutorials/Tutorial_6_Function_Secret_Sharing.ipynb182-282](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L182-L282)

## FSS Integration with Auxiliary Parameters

FSS keys are managed through NssMPClib's auxiliary parameter system, which
inherits from the base `Parameter` class:

Sources:
[tutorials/Tutorial_5_Parameter.ipynb7-13](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_5_Parameter.ipynb#L7-L13)
[tutorials/Tutorial_5_Parameter.ipynb92-106](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_5_Parameter.ipynb#L92-L106)

## Usage Examples

### Basic DPF Usage

The following example demonstrates how to use Distributed Point Function:



    # Import libraries
    from NssMPC.crypto.primitives import DPF
    from NssMPC.crypto.aux_parameter import DPFKey
    from NssMPC import RingTensor
    
    # Generate keys in offline phase
    num_of_keys = 10
    alpha = RingTensor(5)         # Point of interest
    beta = RingTensor(1)          # Value at point of interest
    key0, key1 = DPF.gen(num_of_keys=num_of_keys, alpha=alpha, beta=beta)
    
    # Online phase: evaluate function at multiple points
    x = RingTensor([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
    x = x.reshape(-1, 1)          # Reshape for evaluation
    
    # Party 0:
    res_0 = DPF.eval(x=x, keys=key0, party_id=0)
    
    # Party 1:
    res_1 = DPF.eval(x=x, keys=key1, party_id=1)
    
    # Combine results (arithmetic sharing)
    res = res_0 + res_1
    res = res.reshape(x.shape)

The result would be a tensor with value 1 at position 5 (where x equals alpha)
and 0 elsewhere.

Sources:
[tutorials/Tutorial_6_Function_Secret_Sharing.ipynb29-81](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L29-L81)

### DICF Example

For evaluating whether values fall within an interval:



    # Import libraries
    from NssMPC.crypto.primitives.function_secret_sharing.dicf import DICF
    from NssMPC.crypto.aux_parameter import DICFKey
    from NssMPC import RingTensor
    
    # Generate keys in offline phase
    num_of_keys = 10
    down_bound = RingTensor(3)    # Lower bound
    upper_bound = RingTensor(7)   # Upper bound
    
    key0, key1 = DICF.gen(num_of_keys=num_of_keys, down_bound=down_bound, upper_bound=upper_bound)
    
    # Online phase evaluation
    x = RingTensor([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
    x_shift = x + key0.r_in.reshape(x.shape) + key1.r_in.reshape(x.shape)
    
    # Party 0:
    res_0 = DICF.eval(x_shift=x_shift, keys=key0, party_id=0, 
                      down_bound=down_bound, upper_bound=upper_bound)
    
    # Party 1:
    res_1 = DICF.eval(x_shift=x_shift, keys=key1, party_id=1, 
                      down_bound=down_bound, upper_bound=upper_bound)
    
    # Combine results (arithmetic sharing)
    res = res_0 + res_1

The result will be 1 for values within [3, 7] and 0 otherwise.

Sources:
[tutorials/Tutorial_6_Function_Secret_Sharing.ipynb194-221](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L194-L221)

### GrottoDICF Example

GrottoDICF implements DICF using prefix sum and DPF for better performance:



    from NssMPC.crypto.primitives.function_secret_sharing.dicf import GrottoDICF
    from NssMPC.crypto.aux_parameter import GrottoDICFKey
    from NssMPC import RingTensor
    
    # Generate keys in offline phase
    num_of_keys = 10
    down_bound = RingTensor(3)
    upper_bound = RingTensor(7)
    beta = RingTensor(1)
    
    key0, key1 = GrottoDICF.gen(num_of_keys=num_of_keys, beta=beta)
    
    # Online phase evaluation
    x = RingTensor([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
    x_shift = key0.r_in.reshape(x.shape) + key1.r_in.reshape(x.shape) - x
    
    # Party 0:
    res_0 = GrottoDICF.eval(x_shift=x_shift, key=key0, party_id=0, 
                            down_bound=down_bound, upper_bound=upper_bound)
    
    # Party 1:
    res_1 = GrottoDICF.eval(x_shift=x_shift, key=key1, party_id=1, 
                            down_bound=down_bound, upper_bound=upper_bound)
    
    # Combine results using XOR (boolean sharing)
    res = res_0 ^ res_1

Note that GrottoDICF returns Boolean secret shares, so results are combined
using XOR (`^`) instead of addition.

Sources:
[tutorials/Tutorial_6_Function_Secret_Sharing.ipynb228-281](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L228-L281)

## Applications in Secure Computation

FSS is primarily used for implementing secure comparison operations in
NssMPClib:

To select a specific FSS implementation for comparison operations, you can
configure the `GE_TYPE` setting in `NssMPC.config.configs.py` to one of:

* `DICF`: Standard DICF implementation
* `PPQ`: Prefix Parity Query (based on DPF)
* `SIGMA`: SigmaDICF implementation

Sources:
[tutorials/Tutorial_6_Function_Secret_Sharing.ipynb340-342](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L340-L342)

## Performance Characteristics

Different FSS implementations offer different performance characteristics:

FSS Type| Secret Sharing Type| Performance| Main Advantages  
---|---|---|---  
Standard DICF| Arithmetic| Baseline| Original implementation from the 2021
paper  
GrottoDICF| Boolean| Faster| Uses prefix sum and DPF for improved efficiency  
SigmaDICF| Boolean| Optimized| Designed specifically for transformer model
inference

The choice of FSS implementation depends on the specific requirements of your
application, particularly in terms of performance and integration with other
secure computation protocols.

Sources:
[tutorials/Tutorial_6_Function_Secret_Sharing.ipynb227-230](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L227-L230)
[tutorials/Tutorial_6_Function_Secret_Sharing.ipynb289-291](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L289-L291)

## FSS in Neural Network Inference

FSS is an important component in secure neural network inference, particularly
for comparison operations required in activation functions like ReLU, which
depend on secure comparison protocols:



    # Example of configuring a party for neural network inference with FSS
    from NssMPC.application.neural_network.party.neural_network_party import NeuralNetworkCS
    
    # Create party and set up comparison provider (which uses FSS)
    server = NeuralNetworkCS(type='server')
    server.set_comparison_provider()  # This configures FSS for comparisons

Sources:
[tutorials/Tutorial_7_Neural_Network_Inference.ipynb80-101](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L80-L101)

## Integration with Auxiliary Parameter System

FSS keys are generated in advance and managed as auxiliary parameters. Like
other auxiliary parameters in NssMPClib, they inherit from the `Parameter`
base class and can be generated, saved, and loaded using the parameter
provider:



    from NssMPC.secure_model.utils.param_provider import ParamProvider
    from NssMPC.crypto.aux_parameter import DPFKey
    
    # Generate FSS keys
    DPFKey.gen_and_save(100, 'dpf_keys', alpha, beta)
    
    # Configure a party to use these keys
    party = SemiHonestCS('client')
    party.append_provider(ParamProvider(DPFKey, 'dpf_keys'))
    party.online()
    
    # Get FSS keys when needed
    dpf_keys = party.get_param(DPFKey, num_keys_needed)

Sources:
[tutorials/Tutorial_5_Parameter.ipynb37-106](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_5_Parameter.ipynb#L37-L106)


# Secure Computation Protocols

Relevant source files

* [NssMPC/crypto/aux_parameter/truncation_keys/rss_trunc_aux_param.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/aux_parameter/truncation_keys/rss_trunc_aux_param.py)
* [NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py)
* [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py)
* [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py)
* [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py)
* [NssMPC/secure_model/mpc_party/party.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/party.py)
* [data/AlexNet/Alexnet_MNIST_train.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/data/AlexNet/Alexnet_MNIST_train.py)

## Introduction

This page documents the secure computation protocols implemented in NssMPClib.
Secure computation protocols enable multiple parties to jointly compute
functions over their inputs while keeping those inputs private. These
protocols form the core computational layer of the library, built on top of
the [Secret Sharing Schemes](/XidianNSS/NssMPClib/3-secret-sharing-schemes)
and utilized by the different [Party Models](/XidianNSS/NssMPClib/5-party-
models).

## Protocol Architecture

The secure computation protocols in NssMPClib are organized based on two key
dimensions:

1. **Security model** : Semi-honest (2-party) vs. Honest majority (3-party)
2. **Operation type** : Arithmetic, comparison, and non-linear operations

Sources:
[NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py)
[NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py)
[NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py)
[NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py)

## Arithmetic Operations

### Multiplication

#### Semi-Honest 2-Party Multiplication (ASS)

For 2-party computation, NssMPClib implements Beaver's multiplication
protocol, which uses pre-computed multiplication triples to perform secure
multiplication without revealing the input values.

#### Honest Majority 3-Party Multiplication (RSS)

The 3-party honest majority protocol `v_mul` implements secure multiplication
using Replicated Secret Sharing with validation to detect malicious behavior.



    def v_mul(x, y):
        # Get Beaver triples
        a, b, c = x.party.get_param(RssMulTriples, res.numel())
        
        # Calculate masked values
        e = x + a
        f = y + b
        
        # Open masked values
        e_and_f = x.__class__.cat([e, f], dim=0)
        common_e_f = open(e_and_f)
        e = common_e_f[:length]
        f = common_e_f[length:]
        
        # Compute check value to validate correctness
        check = -c + b * e + a * f - e * f
        
        # Verify computation with zero-check
        check_zero(res + check)
        
        # Truncate if working with floating-point values
        if ori_type == 'float':
            res = truncate(res)
        
        return res.reshape(shape)

Sources:
[NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py12-49](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py#L12-L49)

### Matrix Multiplication

For matrix multiplication in the 3-party setting, NssMPClib provides the
`v_matmul` function, which extends the multiplication protocol to matrices.



    def v_matmul(x, y):
        # Get matrix multiplication triples
        a, b, c = x.party.get_param(RssMatmulTriples, x.shape, y.shape)
        
        # Calculate and open masked values
        e = x + a
        f = y + b
        e_and_f = x.__class__.cat([e.flatten(), f.flatten()], dim=0)
        common_e_f = open(e_and_f)
        
        # Reshape back to matrices
        e = common_e_f[:x.numel()].reshape(x.shape)
        f = common_e_f[x.numel():].reshape(y.shape)
        
        # Calculate validation terms
        mat_1 = ReplicatedSecretSharing([e @ b.item[0], e @ b.item[1]], x.party)
        mat_2 = ReplicatedSecretSharing([a.item[0] @ f, a.item[1] @ f], x.party)
        
        # Verify computation
        check = -c + mat_1 + mat_2 - e @ f
        check_zero(res + check)
        
        # Truncate result if needed
        if ori_type == 'float':
            res = truncate(res)
        return res

Sources:
[NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py52-94](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py#L52-L94)

### Division and Truncation

#### Semi-Honest 2-Party Division (ASS)

Division is implemented for the 2-party setting using an iterative
approximation method based on Goldschmidt's algorithm.

The implementation allows for both scalar and vector division:



    def secure_div(x, y):
        """
        Implement ASS division protocols using iterative method
        Correct only if y > 0 and y < 2 ** 2f
        """
        if x.numel() > y.numel():
            return x * secure_inv(y)
        else:
            neg_exp2_k = get_neg_exp2_k(y)
            a = x * neg_exp2_k
            b = y * neg_exp2_k
            w = b * (-2) + 2.9142
            e0 = -(b * w) + 1
            e1 = e0 * e0
    
            return a * w * (e0 + 1) * (e1 + 1)

Sources:
[NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py12-41](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py#L12-L41)

#### Honest Majority 3-Party Truncation (RSS)

The `truncate` function implements fixed-point division by a power of 2
(truncation) for the 3-party setting using the following protocol:

The protocol is implemented as follows:



    def truncate(share, scale=SCALE):
        # Skip if no scaling needed
        if scale == 1:
            return share
            
        # Get auxiliary parameters
        tag = 'RssTruncAuxParams' if scale == SCALE else f'RssTruncAuxParams_{scale}'
        r, r_t = share.party.get_param(tag, share.numel())
        
        # Preserve shape and flatten for processing
        shape = share.shape
        share = share.flatten()
        
        # Set party and data type information
        r.party = share.party
        r_t.party = share.party
        r_t.dtype = 'float'
        r.dtype = 'float'
        
        # Mask the share with r
        delta_share = share - r
        
        # Open the masked value
        delta = open(delta_share)
        
        # Truncate in the clear
        delta_trunc = delta // scale
        
        # Combine with r_hat to get final result
        result = r_t + delta_trunc
        return result.reshape(shape)

Sources:
[NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py11-36](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py#L11-L36)

## Comparison Operations

### Greater Than or Equal

The `secure_ge` function implements the greater-than-or-equal comparison for
RSS shares by computing the most significant bit (MSB) of the difference
between values.



    def secure_ge(x, y):
        # Compute difference
        z = x - y
        dtype = x.dtype
        x.dtype = y.dtype = 'int'
    
        shape = z.shape
        # Compute MSB of z (which tells us if z ≥ 0)
        res, mac_v, mac_key = msb_with_os_without_mac_check(z)
    
        # Add to MAC buffer for later verification
        MAC_BUFFER.add(res, mac_v, mac_key)
    
        # Format result
        res.dtype = dtype
        return (res.view(shape) * res.scale - 1) * -1

Sources:
[NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py8-28](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py#L8-L28)

## Auxiliary Parameter Generation

The secure computation protocols rely on pre-generated auxiliary parameters
that are used during protocol execution. For example, the truncation protocol
uses `RssTruncAuxParams`:



    @staticmethod
    def gen(num_of_params, scale=SCALE):
        """Generates parameters for truncation operations of RSS"""
        # Generate random values for r_hat and r
        r_hat = RingTensor.random([num_of_params], 
                               down_bound=-HALF_RING // (2 * scale),
                               upper_bound=HALF_RING // (2 * scale))
        r = r_hat * scale
        
        # Create shares for all parties
        r_list = ReplicatedSecretSharing.share(r)
        r_hat_list = ReplicatedSecretSharing.share(r_hat)
        
        # Create parameter objects for each party
        aux_params = []
        for i in range(3):
            param = RssTruncAuxParams()
            param.r = r_list[i].to('cpu')
            param.r_hat = r_hat_list[i].to('cpu')
            param.size = num_of_params
            aux_params.append(param)
        return aux_params

Sources:
[NssMPC/crypto/aux_parameter/truncation_keys/rss_trunc_aux_param.py36-62](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/aux_parameter/truncation_keys/rss_trunc_aux_param.py#L36-L62)

## Protocol Integration with Party Models

The secure computation protocols are integrated with the party models that
handle communication and coordination between parties.

Sources:
[NssMPC/secure_model/mpc_party/party.py25-347](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/party.py#L25-L347)

The party model provides access to auxiliary parameters through the
`get_param` method:



    def get_param(self, param_tag, *args):
        """
        Get the parameter of a certain type.
        
        :param param_tag: A label used to identify parameters
        :param args: the arguments needed to get the parameter
        """
        if isinstance(param_tag, str):
            return self.providers[param_tag].get_parameters(*args)
        else:
            return self.providers[param_tag.__name__].get_parameters(*args)

Sources:
[NssMPC/secure_model/mpc_party/party.py86-102](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/party.py#L86-L102)

## Applications

The secure computation protocols in NssMPClib serve as building blocks for
privacy-preserving applications, particularly secure neural network inference.
For example, secure matrix multiplication is used for fully connected layers,
while comparison operations are used for activation functions.

For more details on applications of these protocols, see
[Applications](/XidianNSS/NssMPClib/7-applications).

Sources:
[data/AlexNet/Alexnet_MNIST_train.py72-93](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/data/AlexNet/Alexnet_MNIST_train.py#L72-L93)

## Summary

The secure computation protocols in NssMPClib provide essential operations for
privacy-preserving computation across different security models. These
protocols build on [Secret Sharing Schemes](/XidianNSS/NssMPClib/3-secret-
sharing-schemes) and are executed through the [Party
Models](/XidianNSS/NssMPClib/5-party-models) to enable secure computation
applications. The next pages will cover specific operation types in more
detail: [Arithmetic Operations](/XidianNSS/NssMPClib/4.1-arithmetic-
operations) and [Comparison Operations](/XidianNSS/NssMPClib/4.2-comparison-
operations).


# Arithmetic Operations

Relevant source files

* [NssMPC/crypto/aux_parameter/truncation_keys/rss_trunc_aux_param.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/aux_parameter/truncation_keys/rss_trunc_aux_param.py)
* [NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py)
* [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py)
* [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py)
* [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb)
* [tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb)
* [tutorials/Tutorial_5_Parameter.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_5_Parameter.ipynb)
* [tutorials/Tutorial_6_Function_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb)
* [tutorials/Tutorial_7_Neural_Network_Inference.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_7_Neural_Network_Inference.ipynb)

## Purpose and Scope

This page documents the secure arithmetic operations implemented in NssMPClib.
These operations form the foundation for secure multi-party computation (MPC)
protocols, enabling computations on secret-shared data without revealing the
underlying values. The page covers basic operations like addition and
multiplication, as well as more complex operations like division and
truncation, in both 2-party and 3-party settings.

For information about comparison operations, see [Comparison
Operations](/XidianNSS/NssMPClib/4.2-comparison-operations). For details about
the underlying secret sharing schemes, see [Arithmetic Secret
Sharing](/XidianNSS/NssMPClib/3.1-arithmetic-secret-sharing-\(ass\)) and
[Replicated Secret Sharing](/XidianNSS/NssMPClib/3.2-replicated-secret-
sharing-\(rss\)).

## Overview of Arithmetic Operations

Secure arithmetic operations in MPC allow parties to jointly compute functions
on their private inputs without revealing those inputs to each other.
NssMPClib implements these operations for two secret sharing schemes:

1. **Arithmetic Secret Sharing (ASS)** \- For 2-party computation in a semi-honest model
2. **Replicated Secret Sharing (RSS)** \- For 3-party computation in an honest majority model

Sources:

* [NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py)
* [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py)
* [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py)

## Basic Arithmetic Operations

### Addition and Subtraction

Addition and subtraction are the simplest operations in secure computation.
Because of the additive nature of both ASS and RSS, these operations can be
performed locally without requiring interaction between parties:

* Each party adds/subtracts their respective shares
* No communication or auxiliary data is required
* Result is a valid secret share of the sum/difference

For both ASS and RSS, addition and subtraction operations are performed
element-wise on the shares.

### Multiplication

Multiplication in secure MPC is more complex than addition and requires
interaction between parties. NssMPClib implements multiplication using Beaver
triples, which are pre-computed in an offline phase.

#### 2-Party Multiplication (ASS)

The multiplication protocol in the 2-party setting uses Beaver triples. A
Beaver triple consists of three values (a, b, c) where a and b are random
values, and c = a * b.

Sources:

* [tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb114-130](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb#L114-L130)
* [tutorials/Tutorial_5_Parameter.ipynb36-60](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_5_Parameter.ipynb#L36-L60)

#### 3-Party Multiplication (RSS)

In the 3-party setting, the `v_mul` function implements secure multiplication
using Beaver triples with an honest majority assumption.

Sources:

* [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py12-49](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py#L12-L49)

### Matrix Multiplication

The `v_matmul` function implements secure matrix multiplication in the 3-party
setting:

Sources:

* [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py52-93](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py#L52-L93)
* [tutorials/Tutorial_7_Neural_Network_Inference.ipynb156-158](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L156-L158)

## Advanced Arithmetic Operations

### Division (2-Party)

The division protocol in NssMPClib is implemented for the 2-party setting
using Arithmetic Secret Sharing. It uses the Goldschmidt's algorithm for
approximate division, which works by iteratively refining an initial
approximation.

The secure division protocol has the following constraints:

* Only works correctly if y > 0
* Only works correctly if y < 2^(2f) where f is the scale bit of y

Sources:

* [NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py12-41](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py#L12-L41)
* [NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py44-51](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py#L44-L51)
* [NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py54-67](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py#L54-L67)

### Truncation (3-Party)

Fixed-point arithmetic in MPC requires truncation operations to maintain the
correct scale after multiplication. NssMPClib implements a truncation protocol
for Replicated Secret Sharing based on the ABY3 method:

The truncation protocol works as follows:

1. It gets pre-generated auxiliary parameters r and r_t
2. Computes delta = share - r and opens it
3. Truncates delta by dividing it by the scale factor
4. Computes the result as r_t + truncated_delta

Sources:

* [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py11-36](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py#L11-L36)
* [NssMPC/crypto/aux_parameter/truncation_keys/rss_trunc_aux_param.py11-84](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/aux_parameter/truncation_keys/rss_trunc_aux_param.py#L11-L84)

## Auxiliary Parameters for Arithmetic Operations

Secure arithmetic operations often require pre-computed auxiliary parameters.
These parameters are generated during an offline phase and used during the
online computation phase.

### Beaver Triples

Beaver triples are essential for secure multiplication. They consist of three
values (a, b, c), where a and b are random values, and c = a * b. In
NssMPClib, these can be generated using homomorphic encryption:

Sources:

* [tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb114-130](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb#L114-L130)

### Truncation Parameters

For the truncation protocol, specific auxiliary parameters need to be
generated:

Sources:

* [NssMPC/crypto/aux_parameter/truncation_keys/rss_trunc_aux_param.py36-62](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/aux_parameter/truncation_keys/rss_trunc_aux_param.py#L36-L62)

## Implementing Secure Computation with Arithmetic Operations

The arithmetic operations are the building blocks for more complex secure
computation tasks, such as neural network inference:

Sources:

* [tutorials/Tutorial_7_Neural_Network_Inference.ipynb156-246](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L156-L246)

## Performance and Optimization Considerations

Arithmetic operations in MPC have different performance characteristics:

Operation| Communication Rounds| Auxiliary Data Required| Complexity  
---|---|---|---  
Addition/Subtraction| 0 (local)| None| O(n)  
Multiplication| 1| Beaver triples| O(n)  
Matrix Multiplication| 1| Matrix Beaver triples| O(n^3)  
Division| Multiple| DivKey, SigmaDICF keys| O(n)  
Truncation| 1| Truncation parameters| O(n)  

Where n is the size of the input data.

Sources:

* [NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/arithmetic_secret_sharing/semi_honest_functional/division.py)
* [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/multiplication.py)
* [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/truncate.py)


# Comparison Operations

Relevant source files

* [NssMPC/crypto/aux_parameter/mac_keys/__init__.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/aux_parameter/mac_keys/__init__.py)
* [NssMPC/crypto/aux_parameter/mac_keys/mac_key.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/aux_parameter/mac_keys/mac_key.py)
* [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py)
* [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py)
* [NssMPC/secure_model/mpc_party/party.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/party.py)
* [data/AlexNet/Alexnet_MNIST_train.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/data/AlexNet/Alexnet_MNIST_train.py)

This document details the secure comparison operations available in NssMPClib.
Comparison operations (equality, greater than, less than) are fundamental
building blocks in secure multi-party computation (MPC) but are significantly
more complex to implement than basic arithmetic operations due to their non-
linear nature. This page covers how NssMPClib implements these operations
securely across different party models.

For information about basic arithmetic operations, see [Arithmetic
Operations](/XidianNSS/NssMPClib/4.1-arithmetic-operations).

## 1\. Overview of Comparison Operations

In secure computation, comparison operations must be performed without
revealing the underlying values being compared. NssMPClib implements several
secure comparison primitives that work on secret-shared values:

* Greater than or equal (≥)
* Equality (==)
* Most significant bit (MSB) extraction

These operations are primarily implemented using the Most Significant Bit
(MSB) extraction technique combined with Function Secret Sharing (FSS)
primitives.

Sources:
[NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py1-29](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py#L1-L29)
[NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py1-94](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py#L1-L94)

## 2\. Greater Than or Equal (≥) Implementation

The primary comparison operation is `secure_ge`, which securely determines if
one secret-shared value is greater than or equal to another.

### 2.1 Implementation Workflow

Sources:
[NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py8-29](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py#L8-L29)

### 2.2 Implementation Details

The `secure_ge` function works as follows:

1. It computes the difference z = x - y
2. It extracts the most significant bit (MSB) of z using the `msb_with_os_without_mac_check` function
3. It transforms the MSB to get the comparison result (since the MSB indicates the sign of the difference)

The function signature is:



    def secure_ge(x, y):
        """
        Gets the most significant bit of an RSS sharing ⟨x⟩
        :param x: an RSS sharing ⟨x⟩
        :param y: an RSS sharing ⟨y⟩
        :return: the most significant bit of x
        """

The implementation heavily relies on the MSB extraction protocol which is
based on the VSigma function secret sharing protocol.

Sources:
[NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py8-29](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py#L8-L29)

## 3\. Most Significant Bit Extraction

The MSB extraction is a cornerstone of secure comparison operations. In
NssMPClib, it's implemented using the `msb_with_os_without_mac_check`
function, which extracts the most significant bit of a secret-shared value
using Function Secret Sharing techniques.

### 3.1 Implementation Flow

Sources:
[NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py20-93](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py#L20-L93)

### 3.2 Implementation Details

The MSB extraction protocol:

1. Retrieves VSigma function secret sharing keys
2. Computes delta values by adding random masks to the input
3. Reconstructs partial shares at each party
4. Evaluates the VSigma function on these shares
5. Converts the boolean outputs to arithmetic shares
6. Reshares the result to ensure security

The protocol also includes MAC (Message Authentication Code) verification to
ensure integrity of the computation, though the actual MAC check is deferred
as indicated by the function name.

Sources:
[NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py20-93](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py#L20-L93)
[NssMPC/crypto/aux_parameter/mac_keys/mac_key.py1-27](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/aux_parameter/mac_keys/mac_key.py#L1-L27)

## 4\. Security Models and Party Interactions

NssMPClib implements comparison operations primarily in the 3-party honest
majority model using Replicated Secret Sharing (RSS).

Sources:
[NssMPC/secure_model/mpc_party/party.py25-163](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/party.py#L25-L163)
[NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py8-29](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py#L8-L29)

## 5\. Auxiliary Parameters for Comparison

Comparison operations require specific auxiliary parameters, particularly for
the Function Secret Sharing components:

Parameter Type| Purpose| Generation  
---|---|---  
VSigma Keys| Used in MSB extraction| Generated in offline phase  
MAC Keys| Provide integrity verification| Generated as random values with
secret shares

These parameters are managed by the party instances and loaded during
initialization.

Sources:
[NssMPC/crypto/aux_parameter/mac_keys/mac_key.py1-27](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/aux_parameter/mac_keys/mac_key.py#L1-L27)
[NssMPC/secure_model/mpc_party/party.py44-67](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/party.py#L44-L67)

## 6\. Integration with Applications

Comparison operations are fundamental building blocks for many secure
computation applications, particularly in machine learning inference. For
example, in neural networks, comparisons are used in:

* ReLU activation functions (max(0, x))
* Max pooling operations
* Decision trees and random forests

Sources:
[data/AlexNet/Alexnet_MNIST_train.py1-94](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/data/AlexNet/Alexnet_MNIST_train.py#L1-L94)

## 7\. Performance Considerations

Comparison operations are significantly more computationally intensive than
basic arithmetic operations. The complexity comes from:

1. The non-linear nature of comparisons
2. The need for interactive protocols
3. The round complexity of the MSB extraction

The implementation in NssMPClib attempts to optimize these operations through:

* Function Secret Sharing to reduce communication complexity
* Batched operations to amortize costs
* Deferred MAC checking to reduce round complexity

Sources:
[NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py8-29](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py#L8-L29)
[NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py20-93](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py#L20-L93)

## 8\. Summary

Secure comparison operations in NssMPClib are implemented primarily using MSB
extraction and Function Secret Sharing techniques. The core operation is
`secure_ge`, which determines if one secret-shared value is greater than or
equal to another. These operations are crucial building blocks for more
complex secure computation applications, particularly in machine learning
inference.

The implementation focuses on the 3-party honest majority model using
Replicated Secret Sharing, with consideration for both security and
performance.

Sources:
[NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py1-29](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py#L1-L29)
[NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py1-94](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/msb_with_os.py#L1-L94)


# Party Models

Relevant source files

* [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py)
* [NssMPC/secure_model/mpc_party/honest_majority.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py)
* [NssMPC/secure_model/mpc_party/party.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/party.py)
* [data/AlexNet/Alexnet_MNIST_train.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/data/AlexNet/Alexnet_MNIST_train.py)

## Purpose and Scope

This document describes the party models in NssMPClib, which define the
structure and behavior of participants in secure multi-party computation (MPC)
protocols. Party models abstract the communication, parameter management, and
protocol execution for different security settings. The page focuses on the
implementation details of the party classes and their roles in secure
computation.

For details on the secret sharing schemes used by these parties, see [Secret
Sharing Schemes](/XidianNSS/NssMPClib/3-secret-sharing-schemes). For
information on secure computation protocols, see [Secure Computation
Protocols](/XidianNSS/NssMPClib/4-secure-computation-protocols).

## Party Structure Overview

The party models in NssMPClib are organized in a hierarchical structure, with
specialized implementations for different security settings. The library
currently supports two main party models: 2-party semi-honest computation and
3-party honest majority computation.

Sources:
[NssMPC/secure_model/mpc_party/party.py25-283](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/party.py#L25-L283)
[NssMPC/secure_model/mpc_party/party.py284-348](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/party.py#L284-L348)
[NssMPC/secure_model/mpc_party/honest_majority.py15-121](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L15-L121)

## Base Party Class

The `Party` class serves as the foundation for all party models in NssMPClib.
It provides core functionality for communication and auxiliary parameter
management.

Key attributes:

* `communicator`: Handles network communication
* `party_id`: Unique identifier for the party
* `providers`: Dictionary of parameter providers
* `provider_threads`: Dictionary of threads for asynchronous parameter generation

Key methods:

* `load_aux_params()`: Loads auxiliary parameters from providers
* `append_provider()`: Adds a parameter provider to the party
* `get_param()`: Retrieves parameters from a specific provider

Sources:
[NssMPC/secure_model/mpc_party/party.py25-102](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/party.py#L25-L102)

## 3-Party Computation Model

The 3-party honest majority model is implemented through the `Party3PC` and
`HonestMajorityParty` classes. This model assumes that at most one party can
be corrupted, providing security against a single malicious party.

Sources:
[NssMPC/secure_model/mpc_party/party.py105-282](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/party.py#L105-L282)
[NssMPC/secure_model/mpc_party/honest_majority.py15-121](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L15-L121)

### Party3PC Class

The `Party3PC` class extends the base `Party` class with functionality
specific to 3-party computation:

1. **Virtual Party Management** : Creates two `VirtualParty2PC` instances to manage two-party interactions within the three-party setting
2. **Network Communication** : Sets up communication channels between all three parties
3. **Pseudorandom Generation** : Manages PRG seeds for secure randomness
4. **Online/Offline Status** : Handles party initialization and connection setup

Key methods:

* `online()`: Initializes the party, establishes connections, and starts parameter threads
* `send()` and `receive()`: Manages communication with other parties
* `generate_prg_seed()`: Creates and exchanges PRG seeds for shared randomness
* `close()`: Terminates connections and cleans up resources

Sources:
[NssMPC/secure_model/mpc_party/party.py105-282](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/party.py#L105-L282)

### HonestMajorityParty Class

The `HonestMajorityParty` class specializes `Party3PC` with implementations
specific to honest majority protocols:

1. **Auxiliary Parameter Management** : Loads parameters needed for honest majority protocols
2. **Provider Setup** : Sets up various parameter providers for different protocol operations

Key methods:

* `load_aux_params()`: Loads auxiliary parameters for secure computation
* `set_oblivious_selection_provider()`: Sets up providers for oblivious selection operations
* `set_comparison_provider()`: Sets up providers for comparison operations
* `set_multiplication_provider()`: Sets up providers for secure multiplication
* `set_trunc_provider()`: Sets up providers for truncation operations

Sources:
[NssMPC/secure_model/mpc_party/honest_majority.py15-121](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L15-L121)

## Virtual Parties for 2-Party Operations

In the 3-party model, each real party creates two virtual parties to handle
operations that involve only two parties at a time. This enables the
implementation of more efficient protocols for certain operations.

The `VirtualParty2PC` class:

* Represents a virtual party for 2-party interactions
* Contains a reference to its real party (`real_party`)
* Delegates communication to the real party
* Manages its own set of auxiliary parameters

Sources:
[NssMPC/secure_model/mpc_party/party.py284-348](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/party.py#L284-L348)

## Auxiliary Parameter Management

Parties in NssMPClib manage various auxiliary parameters required for secure
computation protocols. These parameters include:

1. **Multiplication Triples** : For secure multiplication operations
2. **Function Secret Sharing Keys** : For comparison operations
3. **Truncation Parameters** : For fixed-point arithmetic

The parameter management workflow is as follows:

1. A party initializes its parameter providers in its constructor
2. When coming online, the party calls `load_aux_params()` to load parameters
3. Parameter providers either generate parameters locally or load them from disk
4. During protocol execution, parties access parameters using the `get_param()` method

Sources:
[NssMPC/secure_model/mpc_party/party.py44-102](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/party.py#L44-L102)
[NssMPC/secure_model/mpc_party/honest_majority.py29-57](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L29-L57)
[NssMPC/secure_model/mpc_party/honest_majority.py58-122](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L58-L122)

## Protocol Execution Flow

When executing secure protocols, parties follow a standard flow pattern:

For operations like secure comparison, the flow involves multiple rounds of
communication between parties:

Sources:
[NssMPC/secure_model/mpc_party/party.py135-184](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/party.py#L135-L184)
[NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py8-28](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/compare.py#L8-L28)

## Network Communication

The party models in NssMPClib rely on a communication system to exchange
messages. The key components are:

1. **Communicator** : Either `NCommunicator` or `MCommunicator` depending on configuration
2. **Address Mapping** : Maps party IDs to network addresses
3. **Socket Configuration** : Loaded from configuration files based on party ID

Party classes provide high-level methods for communication:

* `send(target_id, x)`: Sends data `x` to party with ID `target_id`
* `receive(target_id)`: Receives data from party with ID `target_id`

The communication setup occurs during the `online()` method:

1. Loading socket configuration
2. Setting up address mappings
3. Initializing the server
4. Connecting to other parties
5. Checking all parties are online

Sources:
[NssMPC/secure_model/mpc_party/party.py135-262](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/party.py#L135-L262)

## Summary

Party models in NssMPClib provide the foundational structure for implementing
secure multi-party computation protocols. The library supports:

1. A 3-party honest majority model via `HonestMajorityParty`
2. Virtual parties for 2-party interactions via `VirtualParty2PC`

These models handle:

* Communication between parties
* Management of auxiliary parameters
* Integration with cryptographic protocols
* Execution of secure computation operations

For detailed information about specific protocols implemented on top of these
party models, see [Secure Computation
Protocols](/XidianNSS/NssMPClib/4-secure-computation-protocols).


# Semi-Honest Client-Server Model

Relevant source files

* [debug/application/neural_network/2pc/neural_network_client.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_client.py)
* [debug/application/neural_network/2pc/neural_network_server.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_server.py)
* [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb)

## Purpose and Scope

This document describes the Semi-Honest Client-Server Model in NssMPClib,
which provides a framework for secure two-party computation under semi-honest
security assumptions. This model enables two parties (a client and a server)
to jointly compute functions on their private inputs without revealing those
inputs to each other.

For information about the three-party computation model, see [Honest Majority
Model](/XidianNSS/NssMPClib/5.2-honest-majority-model).

## Overview

The Semi-Honest Client-Server Model implements a two-party computation
protocol where both parties follow the protocol specifications correctly
(honest), but may attempt to learn additional information from the messages
they receive (curious). This security model strikes a balance between
efficiency and security, making it suitable for many practical applications.

_Diagram: Basic Semi-Honest Client-Server Architecture_

Sources:
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb42-47](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L42-L47)

## Key Components

### SemiHonestCS Class

The `SemiHonestCS` class is the core component of the Semi-Honest Client-
Server Model. It can be instantiated as either a server or client and provides
the necessary methods for secure computation.

_Diagram: SemiHonestCS Class Structure_

Sources:
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb73-95](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L73-L95)

### Auxiliary Parameter Providers

The Semi-Honest Client-Server model relies on several auxiliary parameter
providers for different types of secure operations:

Provider Type| Purpose| Examples  
---|---|---  
Multiplication Provider| Facilitates secure multiplication| Beaver triples,
matrix multiplication  
Comparison Provider| Enables secure comparison operations| <, ≤, >, ≥  
Nonlinear Operation Provider| Supports nonlinear functions| tanh, sigmoid,
etc.

Sources:
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb76-81](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L76-L81)
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb87-91](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L87-L91)

## Setup and Communication

### Initialization

To use the Semi-Honest Client-Server Model, you must instantiate the
`SemiHonestCS` class with the appropriate type ('server' or 'client') and set
up the necessary providers:

_Diagram: Semi-Honest Model Initialization Process_

Sources:
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb73-104](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L73-L104)

### Network Communication

The Semi-Honest Client-Server Model uses TCP/IP for communication between
parties. Each party has both a TCP server (to receive data) and a TCP client
(to send data) component.

_Diagram: TCP Communication in Semi-Honest Model_

Sources:
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb63-69](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L63-L69)

## Secret Sharing and Computation

### Data Sharing Process

Before computation, each party's private data must be secret-shared. The
process involves:

1. Converting regular data to `RingTensor` format
2. Splitting the data into two shares using `ArithmeticSecretSharing.share()`
3. Each party keeping one share and sending the other to the other party

_Diagram: Secret Sharing Process in Semi-Honest Model_

Sources:
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb176-217](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L176-L217)

### Secure Operations

The Semi-Honest Client-Server Model supports a variety of secure operations:

Operation| Description| Protocol  
---|---|---  
Addition| Secret-shared addition| Local computation (no communication)  
Subtraction| Secret-shared subtraction| Local computation (no communication)  
Multiplication| Secret-shared multiplication| Beaver multiplication protocol  
Matrix Multiplication| Secret-shared matrix product| Matrix Beaver protocol  
Comparison (<, ≤, >, ≥)| Secret-shared comparison| Function Secret Sharing
(FSS)

Sources:
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb314-333](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L314-L333)
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb357-375](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L357-L375)
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb397-415](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L397-L415)
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb453-487](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L453-L487)
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb499-656](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L499-L656)

## Applications

### Neural Network Inference

One significant application of the Semi-Honest Client-Server Model is secure
neural network inference. This allows two parties to jointly perform inference
without revealing the model or input data.

_Diagram: Secure Neural Network Inference with Semi-Honest Model_

Sources:
[debug/application/neural_network/2pc/neural_network_server.py9-26](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_server.py#L9-L26)
[debug/application/neural_network/2pc/neural_network_client.py14-59](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_client.py#L14-L59)

### Implementation Example

The semi-honest client-server model is implemented in neural network inference
as follows:

_Diagram: Neural Network Inference Implementation with Semi-Honest Model_

Sources:
[debug/application/neural_network/2pc/neural_network_server.py9-26](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_server.py#L9-L26)
[debug/application/neural_network/2pc/neural_network_client.py14-59](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_client.py#L14-L59)

## Security Considerations

The Semi-Honest Client-Server Model provides security against semi-honest
adversaries, meaning:

1. Parties follow the protocol correctly but may try to learn additional information
2. No security against active adversaries who may deviate from the protocol
3. If one party is compromised, some information leakage may occur

For applications requiring stronger security guarantees, consider using the
[Honest Majority Model](/XidianNSS/NssMPClib/5.2-honest-majority-model) which
provides security against a single malicious party in a three-party setting.

Sources:
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb7-9](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L7-L9)

## Conclusion

The Semi-Honest Client-Server Model provides an efficient framework for secure
two-party computation in NssMPClib. It enables a wide range of secure
operations through arithmetic secret sharing and is suitable for applications
like secure neural network inference where performance is a priority and the
semi-honest security model is sufficient.

For more advanced operations and integration with other components, see:

* [Arithmetic Secret Sharing (ASS)](/XidianNSS/NssMPClib/3.1-arithmetic-secret-sharing-\(ass\))
* [Secure Computation Protocols](/XidianNSS/NssMPClib/4-secure-computation-protocols)
* [Arithmetic Operations](/XidianNSS/NssMPClib/4.1-arithmetic-operations)
* [Comparison Operations](/XidianNSS/NssMPClib/4.2-comparison-operations)


# Honest Majority Model

Relevant source files

* [NssMPC/secure_model/mpc_party/honest_majority.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py)
* [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb)
* [tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb)
* [tutorials/Tutorial_5_Parameter.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_5_Parameter.ipynb)
* [tutorials/Tutorial_6_Function_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb)
* [tutorials/Tutorial_7_Neural_Network_Inference.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_7_Neural_Network_Inference.ipynb)

The Honest Majority Model in NssMPClib provides a secure multi-party
computation framework for 3-party computation with security against one
corrupted party. This model uses Replicated Secret Sharing (RSS) as its
cryptographic foundation and is implemented through the `HonestMajorityParty`
class.

For information about the 2-party semi-honest computation model, see [Semi-
Honest Client-Server Model](/XidianNSS/NssMPClib/5.1-semi-honest-client-
server-model).

## 1\. Overview

The Honest Majority Model assumes that at least two out of three participating
parties are honest (follow the protocol correctly). This security model
enables secure computation even when one party behaves maliciously by
providing incorrect information or deviating from the protocol.

Sources:
[NssMPC/secure_model/mpc_party/honest_majority.py14-27](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L14-L27)

## 2\. Implementation Architecture

The Honest Majority Model is implemented through the `HonestMajorityParty`
class, which inherits from `Party3PC`. Each party maintains two virtual
2-party connections with the other parties, enabling efficient implementation
of secure protocols.

Sources:
[NssMPC/secure_model/mpc_party/honest_majority.py15-122](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L15-L122)

## 3\. Replicated Secret Sharing in Honest Majority

The Honest Majority Model uses Replicated Secret Sharing (RSS) for
distributing secrets among the three parties. In RSS:

1. A secret `s` is split into three shares `[s0, s1, s2]` such that `s = s0 + s1 + s2`
2. Each party receives two shares:
    * Party 0 holds shares `[s0, s2]`
    * Party 1 holds shares `[s1, s0]`
    * Party 2 holds shares `[s2, s1]`

This replication of shares enables efficient secure computation while
maintaining security against one corrupted party.

Sources:
[tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb1-42](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb#L1-L42)

## 4\. Virtual Parties

A key element of the `HonestMajorityParty` implementation is the concept of
virtual parties. Each `HonestMajorityParty` instance maintains two virtual
2-party connections:

* `virtual_party_with_previous`: Handles 2PC interactions with the previous party (party_id - 1 mod 3)
* `virtual_party_with_next`: Handles 2PC interactions with the next party (party_id + 1 mod 3)

Sources:
[NssMPC/secure_model/mpc_party/honest_majority.py55-56](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L55-L56)

## 5\. Auxiliary Parameter Management

The `HonestMajorityParty` class includes mechanisms for loading and managing
auxiliary parameters required for secure computation. The `load_aux_params()`
method iterates through all registered providers and loads the corresponding
parameters.



    def load_aux_params(self):
        for name, provider in self.providers.items():
            if provider.param_type == RssMatmulTriples:
                continue
            if provider.param_type == VOSKey or provider.param_type == VSigmaKey:
                provider.load_param()
                if hasattr(provider.param, 'set_party'):
                    provider.param.set_party(self)
                continue
            param_saved_name = provider.saved_name + '_' + str(self.party_id) + '.pth'
            provider.load_param(saved_name=param_saved_name)
            if hasattr(provider.param, 'set_party'):
                provider.param.set_party(self)
        self.virtual_party_with_previous.load_aux_params()
        self.virtual_party_with_next.load_aux_params()

Sources:
[NssMPC/secure_model/mpc_party/honest_majority.py29-56](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L29-L56)

## 6\. Secure Operation Providers

The `HonestMajorityParty` class includes methods to set up various secure
operation providers:

### 6.1 Oblivious Selection Provider

Sources:
[NssMPC/secure_model/mpc_party/honest_majority.py58-72](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L58-L72)

### 6.2 Comparison Provider

The `set_comparison_provider()` method sets up providers for secure comparison
operations:

Sources:
[NssMPC/secure_model/mpc_party/honest_majority.py74-103](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L74-L103)

### 6.3 Multiplication and Truncation Providers

The `set_multiplication_provider()` method sets up providers for secure
multiplication:



    def set_multiplication_provider(self):
        self.append_provider(ParamProvider(RssMulTriples))
        self.append_provider(RssMatrixBeaverProvider(party=self))
        self.set_trunc_provider()

The `set_trunc_provider()` method sets up providers for secure truncation:



    def set_trunc_provider(self):
        self.append_provider(ParamProvider(RssTruncAuxParams))

Sources:
[NssMPC/secure_model/mpc_party/honest_majority.py105-121](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L105-L121)

## 7\. Usage Examples

### 7.1 Party Setup

Setting up three `HonestMajorityParty` instances for secure computation:



    # Create party instances
    party0 = HonestMajorityParty(id=0)
    party1 = HonestMajorityParty(id=1)
    party2 = HonestMajorityParty(id=2)
    
    # Set up necessary providers
    party0.set_comparison_provider()
    party0.set_multiplication_provider()
    party1.set_comparison_provider()
    party1.set_multiplication_provider()
    party2.set_comparison_provider()
    party2.set_multiplication_provider()
    
    # Connect the parties
    party0.online()
    party1.online()
    party2.online()

Sources:
[tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb78-110](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb#L78-L110)

### 7.2 Sharing Data



    # At party 0
    x = RingTensor.convert_to_ring([1.1, 1.1, 1.3])
    shares_X = ReplicatedSecretSharing.share(x)
    
    # Send shares to other parties
    party0.send(1, shares_X[1])
    party0.send(2, shares_X[2])
    
    # At party 1
    shared_x_1 = party1.receive(0)
    
    # At party 2
    shared_x_2 = party2.receive(0)

Sources:
[tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb158-196](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb#L158-L196)

### 7.3 Neural Network Inference

The Honest Majority Model can be used for applications such as secure neural
network inference. This requires:

1. Setting up the three parties
2. Distributing the model parameters
3. Sharing the input data
4. Performing secure computation for forward propagation

Sources:
[tutorials/Tutorial_7_Neural_Network_Inference.ipynb1-261](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L1-L261)

## 8\. Auxiliary Parameter Generation

Before using the Honest Majority Model, auxiliary parameters must be generated
during the offline phase. These parameters include:

* `RssMulTriples`: For secure multiplication
* `RssMatmulTriples`: For secure matrix multiplication
* `VSigmaKey`: For conditional oblivious selection
* `VOSKey`: For oblivious selection
* `RssTruncAuxParams`: For secure truncation

These parameters can be generated using methods from the `Parameter` class:



    # Generate multiplication triples
    RssMulTriples.gen_and_save(num_of_triples, num_of_party)
    
    # Generate truncation parameters
    RssTruncAuxParams.gen_and_save(num_of_params, num_of_party)

Sources:
[tutorials/Tutorial_5_Parameter.ipynb1-138](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_5_Parameter.ipynb#L1-L138)

## 9\. Security Guarantees

The Honest Majority Model provides the following security guarantees:

1. **Privacy** : No single party can learn the private inputs of other parties
2. **Correctness** : The computation produces the correct result even if one party deviates from the protocol
3. **Integrity** : A single malicious party cannot corrupt the computation result

These guarantees hold under the assumption that at least two out of the three
parties are honest.

## 10\. Limitations

1. **Corruption Threshold** : Security guarantees only hold if at most one party is corrupted
2. **Communication Overhead** : More communication required compared to the 2-party semi-honest model
3. **Parameter Generation** : Requires offline phase for generating auxiliary parameters

## 11\. Comparison with Semi-Honest Model

Feature| Honest Majority Model| Semi-Honest Client-Server Model  
---|---|---  
Number of parties| 3| 2  
Secret sharing scheme| Replicated Secret Sharing| Arithmetic Secret Sharing  
Security assumption| At least 2 out of 3 parties are honest| Both parties
follow the protocol  
Corruption tolerance| 1 out of 3| 0 out of 2  
Implementation| `HonestMajorityParty`| `SemiHonestCS`  
Virtual parties| Yes| No  
Suitable for| Applications requiring stronger security| Applications with
limited parties

Sources:
[NssMPC/secure_model/mpc_party/honest_majority.py14-122](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L14-L122)

## 12\. Conclusion

The Honest Majority Model in NssMPClib provides a robust framework for secure
three-party computation with protection against one corrupted party. By
leveraging Replicated Secret Sharing and the virtual party concept, it enables
efficient implementation of complex secure computations such as neural network
inference while maintaining strong security guarantees.


# Auxiliary Parameter System

Relevant source files

* [NssMPC/secure_model/mpc_party/honest_majority.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py)
* [tutorials/Tutorial_0_Before_Starting.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb)

## Purpose and Scope

The Auxiliary Parameter System in NssMPClib provides the cryptographic
building blocks necessary for secure multi-party computation (MPC) protocols.
These pre-computed values are generated during an offline phase and enable
more efficient secure computations during the online phase.

This page explains the types of auxiliary parameters used in NssMPClib, how
they are generated, managed, and used within the secure computation protocols.
For details on how these parameters are specifically generated, see [Parameter
Generation](/XidianNSS/NssMPClib/6.1-parameter-generation). For information on
how they are managed during protocol execution, see [Parameter
Management](/XidianNSS/NssMPClib/6.2-parameter-management).

## Auxiliary Parameter Overview

In secure multi-party computation, many protocols rely on pre-computed
cryptographic material that is independent of the actual computation inputs.
Generating these parameters in advance (offline phase) significantly optimizes
the performance of the online computation phase.

### Parameter Flow in MPC

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb15-103](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L15-L103)
[NssMPC/secure_model/mpc_party/honest_majority.py29-56](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L29-L56)

## Types of Auxiliary Parameters

NssMPClib supports a variety of auxiliary parameters, each serving a specific
role in secure computation protocols:

### Parameter Type Hierarchy

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb80-95](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L80-L95)
[NssMPC/secure_model/mpc_party/honest_majority.py5-8](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L5-L8)

## Parameter Generation System

Auxiliary parameters are generated using the `gen_and_save` static method
available in each parameter class. The parameters are saved to a directory
named `data` in the user's home directory.

### Parameter Generation Process

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb33-73](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L33-L73)

### Example Parameter Classes and Generation

The following table summarizes key parameter types and their generation
options:

Parameter Class| Purpose| Generation Options  
---|---|---  
`AssMulTriples`| Multiplication for arithmetic secret sharing| `num_of_party`,
`type_of_generation`  
`RssMulTriples`| Multiplication for replicated secret sharing| -  
`GrottoDICFKey`| Interval containment comparison| -  
`GeLUKey`| GeLU activation function| -  
`VOSKey`| Oblivious selection| Custom saved name (e.g., `VOSKey_0`)  
`VSigmaKey`| Verifiable sigma comparison| Custom saved name (e.g.,
`VSigmaKey_0`)  
`RssTruncAuxParams`| Truncation for replicated secret sharing| -  
`MACKey`| Message authentication for comparison| -

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb40-73](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L40-L73)

## Parameter Management in Parties

Parties in MPC load and manage auxiliary parameters through a provider system.
Each party maintains a collection of parameter providers that handle the
loading and usage of specific parameter types.

### Provider Structure and Parameter Loading

Sources:
[NssMPC/secure_model/mpc_party/honest_majority.py29-121](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L29-L121)

### Parameter Loading Process

The `load_aux_params` method in the `HonestMajorityParty` class handles
loading parameters from files:

1. Iterates through all providers registered with the party
2. Special handling for matrix multiplication triples and selection keys
3. Loads parameters from files with party-specific names
4. Sets the party reference in the loaded parameters when needed
5. Recursively loads parameters for virtual parties (used in 3-party computation)

Sources:
[NssMPC/secure_model/mpc_party/honest_majority.py29-56](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L29-L56)

## Parameter Providers for Different Operations

Parties set up different providers for different types of operations:

### Provider Setup for Core Operations

Sources:
[NssMPC/secure_model/mpc_party/honest_majority.py58-121](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L58-L121)

## Integration with Secure Protocols

The auxiliary parameters are used by various secure protocols during
computation:

1. **Beaver Triples** enable efficient secure multiplication without revealing inputs
2. **Function Secret Sharing Keys** support operations like comparison and selection
3. **Look-Up Table Keys** allow efficient computation of non-linear functions
4. **Truncation Parameters** support secure fixed-point arithmetic with truncation
5. **Conversion Keys** allow transitioning between different sharing schemes

When a protocol needs an auxiliary parameter, it requests it from the
appropriate provider, which manages accessing and potentially consuming the
parameter.

Sources:
[NssMPC/secure_model/mpc_party/honest_majority.py29-121](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L29-L121)
[tutorials/Tutorial_0_Before_Starting.ipynb80-95](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L80-L95)

## Matrix Parameters and Dynamic Generation

Some parameters, like matrix Beaver triples for matrix multiplication, depend
on the dimensions of matrices in the actual computation. These parameters
can't be fully pre-generated and are created dynamically as needed.

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb101-103](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L101-L103)

## Conclusion

The Auxiliary Parameter System in NssMPClib provides the cryptographic
building blocks necessary for efficient secure computation. By separating
parameter generation (offline phase) from protocol execution (online phase),
the system achieves better performance for secure operations while maintaining
the necessary security properties.

For detailed information on how parameters are generated, see [Parameter
Generation](/XidianNSS/NssMPClib/6.1-parameter-generation). For more on how
parameters are managed during execution, see [Parameter
Management](/XidianNSS/NssMPClib/6.2-parameter-management).


# Parameter Generation

Relevant source files

* [tutorials/Tutorial_0_Before_Starting.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb)
* [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb)
* [tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb)
* [tutorials/Tutorial_5_Parameter.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_5_Parameter.ipynb)
* [tutorials/Tutorial_6_Function_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb)
* [tutorials/Tutorial_7_Neural_Network_Inference.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_7_Neural_Network_Inference.ipynb)

## Purpose and Scope

This page explains how auxiliary parameters are generated in NssMPClib for
secure multi-party computation. These parameters are typically created in an
offline phase before computation begins, and they enable efficient secure
operations during the online phase. Parameter generation is a critical
component of the library's performance optimization strategy.

For information about how parameters are managed and used during secure
computations, see [Parameter Management](/XidianNSS/NssMPClib/6.2-parameter-
management).

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb14-17](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L14-L17)

## Parameter Generation Workflow

The parameter generation workflow in NssMPClib follows a structured process
that bridges the offline preparation phase with online computation.

The workflow consists of:

1. Determining which parameters are needed and in what quantities
2. Selecting an appropriate generation method
3. Generating the parameters
4. Saving parameters for later use
5. Loading parameters during the online computation phase

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb14-103](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L14-L103)

## Parameter Class Architecture

In NssMPClib, all auxiliary parameters inherit from a base `Parameter` class.
This architecture enables consistent handling of different parameter types
through a unified interface.

To create a custom parameter type:

1. Create a class that inherits from `Parameter`
2. Implement an `__init__` method defining the parameter's attributes
3. Implement a static `gen` method that generates instances of the parameter

Sources:
[tutorials/Tutorial_5_Parameter.ipynb37-60](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_5_Parameter.ipynb#L37-L60)

## Generation Methods

NssMPClib supports multiple methods for generating auxiliary parameters:

### Trusted Third Party (TTP) Generation

TTP generation is primarily used for simulations and testing. In this
approach, parameters are generated by a single entity and then distributed to
the participating parties.



    # Example of TTP parameter generation
    AssMulTriples.gen_and_save(gen_num, saved_name='2PCBeaver', num_of_party=2, type_of_generation='TTP')
    GrottoDICFKey.gen_and_save(gen_num)

This method is simpler but assumes trust in the generating entity.

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb32-73](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L32-L73)

### Homomorphic Encryption (HE) Based Generation

For more secure parameter generation, NssMPClib supports collaborative
generation using homomorphic encryption, where parties generate parameters
without revealing their inputs.



    # Example of HE-based parameter generation
    def server_gen_beaver():
        AssMulTriples.gen_and_save(10, 2, type_of_generation='HE', party=server)
    
    def client_gen_beaver():
        AssMulTriples.gen_and_save(10, 2, type_of_generation='HE', party=client)

This method provides stronger security guarantees for real-world deployments.

Sources:
[tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb114-130](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb#L114-L130)

## Types of Parameters

NssMPClib generates several types of auxiliary parameters, each serving
specific purposes in secure computation protocols:

### Beaver Triples

Beaver triples are used for multiplication in secret sharing protocols. A
triple consists of three values (a, b, c) where c = a × b.

**Types of Beaver Triples:**

* `AssMulTriples`: For arithmetic secret sharing (2-party and 3-party)
* `BooleanTriples`: For boolean secret sharing
* `RssMulTriples`: For replicated secret sharing

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb80-81](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L80-L81)

### Function Secret Sharing Keys

FSS keys enable secure evaluation of specific functions without revealing
inputs:

* `DPFKey`: For point functions (output is non-zero at only one point)
* `DCFKey`: For comparison functions
* `DICFKey`, `GrottoDICFKey`, `SigmaDICFKey`: For interval containment checks
* `VSigmaKey`: For verifiable sigma protocols
* `VOSKey`: For oblivious selection

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb82-87](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L82-L87)
[tutorials/Tutorial_6_Function_Secret_Sharing.ipynb7-10](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L7-L10)

### Look-Up Table Keys

Look-up table keys are used for approximating complex non-linear functions:

* `GeLUKey`: For Gaussian Error Linear Unit activation function
* `TanhKey`: For hyperbolic tangent activation function
* `ReciprocalSqrtKey`: For reciprocal square root operations
* `DivKey`: For division operations

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb88-91](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L88-L91)

### Truncation-related Keys

Keys used for secure truncation operations:

* `Wrap`: For handling overflows during truncation
* `RssTruncAuxParams`: For truncation in replicated secret sharing

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb92-93](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L92-L93)

### Other Parameter Types

* `B2AKey`: Converts boolean secret shares to arithmetic secret shares
* `MACKey`: For message authentication in secure protocols
* Matrix Beaver triples: For efficient matrix multiplication (generated on-demand)

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb94-95](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L94-L95)

## Parameter Generation in Practice

When generating parameters for a secure application, you typically go through
these steps:

1. **Generate Standard Parameters**



    # Example of generating multiple parameter types
    gen_num = 100  # Number of parameters to generate
    
    # Beaver Triples
    AssMulTriples.gen_and_save(gen_num, saved_name='2PCBeaver', num_of_party=2, type_of_generation='TTP')
    AssMulTriples.gen_and_save(gen_num, saved_name='3PCBeaver', num_of_party=3, type_of_generation='TTP')
    BooleanTriples.gen_and_save(gen_num, num_of_party=2, type_of_generation='TTP')
    RssMulTriples.gen_and_save(gen_num)
    
    # FSS Keys
    GrottoDICFKey.gen_and_save(gen_num)
    DICFKey.gen_and_save(gen_num)
    SigmaDICFKey.gen_and_save(gen_num)
    
    # LUT Keys
    GeLUKey.gen_and_save(gen_num)
    TanhKey.gen_and_save(gen_num)
    ReciprocalSqrtKey.gen_and_save(gen_num)
    DivKey.gen_and_save(gen_num)
    
    # Truncation Keys
    Wrap.gen_and_save(gen_num)
    RssTruncAuxParams.gen_and_save(gen_num)
    
    # Other Parameters
    B2AKey.gen_and_save(gen_num)
    MACKey.gen_and_save(gen_num)

2. **Generate Party-Specific Parameters**

Some parameters need to be generated specifically for each party:



    # Party-specific parameters
    VOSKey.gen_and_save(gen_num, 'VOSKey_0')
    VOSKey.gen_and_save(gen_num, 'VOSKey_1')
    VOSKey.gen_and_save(gen_num, 'VOSKey_2')
    
    VSigmaKey.gen_and_save(gen_num, 'VSigmaKey_0')
    VSigmaKey.gen_and_save(gen_num, 'VSigmaKey_1')
    VSigmaKey.gen_and_save(gen_num, 'VSigmaKey_2')
    
    B2AKey.gen_and_save(gen_num, 'B2AKey_0')
    B2AKey.gen_and_save(gen_num, 'B2AKey_1')
    B2AKey.gen_and_save(gen_num, 'B2AKey_2')

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb40-73](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L40-L73)

### Storage Location

Generated parameters are saved to a directory named `data` at the path
`$HOME/.NssMPClib/data/`, where `$HOME` is the user's home directory:

* Linux/Unix: `/home/{username}/.NssMPClib/data/`
* macOS: `/Users/{username}/.NssMPClib/data/`
* Windows: `C:\Users\{username}\.NssMPClib\data\`

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb16](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L16-L16)

## Custom Parameter Implementation

Creating custom parameters requires implementing a class that inherits from
`Parameter`:



    from NssMPC.crypto.aux_parameter import Parameter
    
    class MyParameter(Parameter):
        def __init__(self, a=None, b=None, c=None):
            # Parameter attributes
            self.attr_a = a
            self.attr_b = b
            self.attr_c = c
        
        @staticmethod
        def gen(num, param0):
            # Parameter generation logic
            a = RingTensor.random((num,))
            b = RingTensor.convert_to_ring(param0).repeat((num,))
            c = a + b
            a_0, a_1 = ArithmeticSecretSharing.share(a)
            b_0, b_1 = ArithmeticSecretSharing.share(b)
            c_0, c_1 = ArithmeticSecretSharing.share(c)
            return MyParameter(a_0, b_0, c_0), MyParameter(a_1, b_1, c_1)

To generate and save instances of the custom parameter:



    MyParameter.gen_and_save(100, 'testParam', 72)

To use the custom parameter in secure computation:



    from NssMPC.secure_model.utils.param_provider import ParamProvider
    from NssMPC.secure_model.mpc_party import SemiHonestCS
    
    # Initialize party with parameter provider
    party = SemiHonestCS('client')
    party.append_provider(ParamProvider(MyParameter, 'testParam'))
    party.online()
    
    # Retrieve parameters during computation
    my_param = party.get_param(MyParameter, 3)  # Get 3 instances of MyParameter

Sources:
[tutorials/Tutorial_5_Parameter.ipynb37-106](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_5_Parameter.ipynb#L37-L106)

## Dynamic Parameter Generation

While most parameters are generated in advance, some parameters depend on
runtime information and must be generated dynamically:



    # Example from neural network inference
    # Matrix beaver triples are generated based on matrix dimensions
    server.dummy_model(net)  # Simulates operations to determine required parameters

This is particularly important for operations like matrix multiplication in
neural network inference, where the dimensions of the matrices depend on the
specific model architecture.

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb101-103](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L101-L103)
[tutorials/Tutorial_7_Neural_Network_Inference.ipynb198-199](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L198-L199)

## Conclusion

Parameter generation is a critical component of NssMPClib that enables
efficient secure computation. By pre-generating necessary cryptographic
material in an offline phase, the library can perform complex operations
efficiently during the online phase. Understanding how to generate, customize,
and manage these parameters is essential for developing secure multi-party
computation applications with NssMPClib.

For information about how to effectively manage these parameters during
computation, see [Parameter Management](/XidianNSS/NssMPClib/6.2-parameter-
management).


# Parameter Management

Relevant source files

* [NssMPC/secure_model/mpc_party/honest_majority.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py)
* [tutorials/Tutorial_0_Before_Starting.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb)

## Introduction

Parameter Management in NssMPClib refers to the system that handles how
auxiliary parameters are organized, loaded, and used within secure computation
protocols. This page explains the parameter management architecture, provider
system, and how parties access and utilize these parameters during protocol
execution. For information about how parameters are initially generated, see
[Parameter Generation](/XidianNSS/NssMPClib/6.1-parameter-generation).

Auxiliary parameters are pre-computed values essential for efficient secure
computation, which are typically generated during an offline phase before the
main protocol execution begins.

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb15-21](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L15-L21)

## Parameter Management Architecture

Parameter management in NssMPClib follows a provider-based architecture where
each party maintains a collection of parameter providers that handle different
types of auxiliary parameters. This architecture enables clean separation
between parameter generation and usage, allowing protocols to request
parameters without concern for their origin.

Sources:
[NssMPC/secure_model/mpc_party/honest_majority.py29-56](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L29-L56)

## Parameter Loading Process

When a party is initialized, it configures various parameter providers and
then loads auxiliary parameters before protocol execution. The parameter
loading process follows a specific flow to ensure all required parameters are
available.

The loading process handles special cases for certain parameter types and
ensures parameters are correctly associated with the party that will use them.

Sources:
[NssMPC/secure_model/mpc_party/honest_majority.py29-56](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L29-L56)

## Parameter Providers

NssMPClib implements several specialized parameter providers to handle
different types of auxiliary parameters:

Provider Type| Purpose| Parameter Types Handled  
---|---|---  
`ParamProvider`| Basic provider for standard parameters| `RssMulTriples`,
`B2AKey`, `MACKey`, `RssTruncAuxParams`  
`OSProvider`| Provider for oblivious selection parameters| `VOSKey`,
`VSigmaKey`  
`RssMatrixBeaverProvider`| Provider for matrix multiplication parameters|
Matrix Beaver Triples

Each provider is responsible for loading, storing, and providing access to its
specific parameter types when requested by protocol operations.

Sources:
[NssMPC/secure_model/mpc_party/honest_majority.py10-12](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L10-L12)
[NssMPC/secure_model/mpc_party/honest_majority.py58-121](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L58-L121)

## Parameter Configuration in Parties

Different party implementations configure their parameter providers according
to the protocols they need to support. For example, the `HonestMajorityParty`
class sets up specialized providers for multiplication, comparison, and
oblivious selection operations.

The `HonestMajorityParty` configures parameter providers not only for itself
but also for its virtual parties that handle pairwise interactions with other
real parties.

Sources:
[NssMPC/secure_model/mpc_party/honest_majority.py58-121](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L58-L121)

## Parameter Types and Their Usage

The parameter management system handles various types of auxiliary parameters,
each serving a specific purpose in secure computation protocols:

Parameter Type| Purpose| Protocol Usage  
---|---|---  
Beaver Triples| Used for secure multiplication| Beaver multiplication protocol  
VSigmaKey, VOSKey| Function Secret Sharing keys for selections| Comparison and
selection operations  
B2AKey| Boolean to Arithmetic conversion| Converting between sharing types  
MACKey| Message Authentication Codes| Verifying computation integrity  
RssTruncAuxParams| Truncation parameters| Secure fixed-point arithmetic

Parameters are organized by type and party ID to ensure the correct parameter
is used in each context.

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb80-95](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L80-L95)

## Parameter Storage and Naming Conventions

Auxiliary parameters are stored as files in a specific directory structure
following a consistent naming pattern. For parameter types that are party-
specific, the file name includes the party ID to ensure each party loads the
correct parameters.

The naming convention `paramType_partyId_suffix.pth` helps organize parameters
and ensure they are loaded by the correct party during initialization.

Sources:
[NssMPC/secure_model/mpc_party/honest_majority.py51-52](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L51-L52)
[tutorials/Tutorial_0_Before_Starting.ipynb63-73](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L63-L73)

## Parameter Consumption and Management

As protocols execute, they consume auxiliary parameters from their providers.
The parameter management system must ensure that:

1. Sufficient parameters are available for the computation
2. Parameters are not reused (which would compromise security)
3. New parameters are generated as needed

When parameters are exhausted, the system can either fail with an error or
trigger the generation of additional parameters depending on configuration.

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb170-173](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L170-L173)

## Integration with Virtual Parties

In the 3-party honest majority setting, each real party interacts with the
other two parties through "virtual parties." These virtual parties also need
access to auxiliary parameters, which are managed through the parent party's
parameter management system.

When a real party loads its parameters, it also triggers parameter loading in
its virtual parties, ensuring that all necessary parameters are available for
protocol execution.

Sources:
[NssMPC/secure_model/mpc_party/honest_majority.py55-56](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L55-L56)
[NssMPC/secure_model/mpc_party/honest_majority.py65-72](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/mpc_party/honest_majority.py#L65-L72)

## Conclusion

The parameter management system in NssMPClib provides a flexible and
extensible architecture for handling auxiliary parameters in secure
computation protocols. By organizing parameters into specialized providers and
clearly defining the loading and usage processes, the system enables efficient
protocol execution while maintaining the separation between offline
preparation and online computation.


# Applications

Relevant source files

* [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/base.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/base.py)
* [NssMPC/secure_model/utils/param_provider/matrix_beaver_provider.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/utils/param_provider/matrix_beaver_provider.py)
* [csprng/version.txt](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/csprng/version.txt)
* [data/AlexNet/Alexnet.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/data/AlexNet/Alexnet.py)
* [debug/application/neural_network/2pc/neural_network_client.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_client.py)
* [debug/application/neural_network/2pc/neural_network_server.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_server.py)

NssMPClib is designed to support secure multiparty computation (MPC)
applications, with a primary focus on secure neural network inference. This
page provides an overview of the application capabilities available in
NssMPClib, their architecture, and implementation details. For more detailed
information about secure neural network inference, see [Secure Neural Network
Inference](/XidianNSS/NssMPClib/7.1-secure-neural-network-inference).

## Secure Neural Network Inference Overview

Traditional neural network inference compromises either the privacy of input
data or the confidentiality of the model, depending on where computation
occurs. NssMPClib addresses this challenge by enabling secure neural network
inference that protects both input data and model parameters through advanced
secret sharing techniques.

The library currently supports secure inference using both 2-party computation
with Arithmetic Secret Sharing (ASS) and 3-party computation with Replicated
Secret Sharing (RSS).

Diagram: Secure Neural Network Inference Workflow

Sources:
[debug/application/neural_network/2pc/neural_network_client.py14-59](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_client.py#L14-L59)
[debug/application/neural_network/2pc/neural_network_server.py9-27](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_server.py#L9-L27)

The diagram illustrates the high-level workflow of secure neural network
inference in NssMPClib. The client and server each possess part of the
computation inputs: the client has the input data, and the server has the
pretrained model. Through secret sharing, they can compute the inference
without revealing their private information to each other.

## Client-Server Model for 2-Party Computation

NssMPClib implements a client-server model for 2-party secure neural network
inference using the `NeuralNetworkCS` class. The interaction follows these
steps:

1. The server loads a pretrained neural network model
2. The server splits the model parameters and sends the client's share
3. The client loads input data (e.g., an image for classification)
4. The client splits the input data and sends the server's share
5. Both parties compute inference on their respective shares
6. The client reconstructs the output to obtain the final prediction

Diagram: Client-Server Interaction for 2-Party Neural Network Inference

Sources:
[debug/application/neural_network/2pc/neural_network_client.py14-59](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_client.py#L14-L59)
[debug/application/neural_network/2pc/neural_network_server.py9-27](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_server.py#L9-L27)

## Example: AlexNet Inference on MNIST

NssMPClib includes an example implementation of secure inference using AlexNet
on the MNIST dataset. AlexNet is a convolutional neural network architecture,
and MNIST is a dataset of handwritten digits.

Diagram: AlexNet Implementation in NssMPClib Example

Sources:
[debug/application/neural_network/2pc/neural_network_client.py14-59](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_client.py#L14-L59)
[debug/application/neural_network/2pc/neural_network_server.py9-27](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_server.py#L9-L27)
[data/AlexNet/Alexnet.py8-62](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/data/AlexNet/Alexnet.py#L8-L62)

The example demonstrates secure inference of AlexNet on MNIST using
NssMPClib's 2-party computation model. The key components and steps are:

### Server Side Implementation

The server initializes the secure computation party, loads a pretrained model,
shares it with the client, and computes inference on the shared data:



    # Initialize the server party
    server = nn.party.NeuralNetworkCS(type='server')
    server.online()
    
    # Load and share the model
    net = AlexNet()
    net.load_state_dict(torch.load(NN_path + 'AlexNet_MNIST.pkl'))
    shared_param, shared_param_for_other = nn.utils.share_model(net)
    server.send(shared_param_for_other)
    
    # Load the server's share of the model
    net = nn.utils.load_model(net, shared_param)
    
    # Process incoming shared data
    while num:
        shared_data = server.receive()
        server.inference(net, shared_data)
        num -= 1

Sources:
[debug/application/neural_network/2pc/neural_network_server.py9-27](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_server.py#L9-L27)

### Client Side Implementation

The client initializes the secure computation party, receives the shared
model, loads and shares input data, computes inference, and reconstructs the
result:



    # Initialize the client party
    client = nn.party.NeuralNetworkCS(type='client')
    client.online()
    
    # Prepare the dataset
    test_loader = torch.utils.data.DataLoader(subset_data, batch_size=1, shuffle=False)
    
    # Receive the shared model
    shared_param = client.receive()
    net = AlexNet()
    net = nn.utils.load_model(net, shared_param)
    
    # Process each input
    for data in test_loader:
        images, labels = data
        
        # Share the input data
        shared_data, shared_data_for_other = nn.utils.share_data(images)
        client.send(shared_data_for_other)
        
        # Compute inference and get the result
        res = client.inference(net, shared_data)
        
        # Process the result
        _, predicted = torch.max(res, 1)
        correct += (predicted == labels).sum().item()

Sources:
[debug/application/neural_network/2pc/neural_network_client.py14-59](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_client.py#L14-L59)

## Performance Considerations

Secure neural network inference is more computationally expensive than
traditional inference due to the overhead of secret sharing and secure
computation protocols. NssMPClib implements several optimizations to improve
performance:

1. **Matrix Beaver Triples** : NssMPClib provides efficient implementations of matrix Beaver triples for both ASS and RSS, which are essential for secure matrix multiplication:

    * `MatrixBeaverProvider` for ASS: [NssMPC/secure_model/utils/param_provider/matrix_beaver_provider.py17-106](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/utils/param_provider/matrix_beaver_provider.py#L17-L106)
    * `RssMatrixBeaverProvider` for RSS: [NssMPC/secure_model/utils/param_provider/matrix_beaver_provider.py109-192](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/utils/param_provider/matrix_beaver_provider.py#L109-L192)
2. **Offline Parameter Generation** : Auxiliary parameters like Beaver triples can be generated offline to improve online performance.

3. **CUDA Acceleration** : NssMPClib supports CUDA acceleration for tensor operations, which can significantly improve performance, especially for large neural network models.

4. **Optimized Protocols** : NssMPClib implements optimized protocols for secure operations such as comparison and truncation, which are essential for neural network inference. The replicated secret sharing protocols include efficient implementations of operations like secure open, random generation, and multiplication.

When using NssMPClib for secure neural network inference, it's important to
consider the tradeoffs between security, performance, and accuracy. For
applications with strict privacy requirements, the additional computational
overhead of secure inference may be justified by the privacy guarantees
provided.

Sources:
[NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/base.py11-205](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/base.py#L11-L205)


# Secure Neural Network Inference

Relevant source files

* [NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/base.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/crypto/protocols/replicated_secret_sharing/honest_majority_functional/base.py)
* [NssMPC/secure_model/utils/param_provider/matrix_beaver_provider.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/utils/param_provider/matrix_beaver_provider.py)
* [csprng/version.txt](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/csprng/version.txt)
* [data/AlexNet/Alexnet.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/data/AlexNet/Alexnet.py)
* [debug/application/neural_network/2pc/neural_network_client.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_client.py)
* [debug/application/neural_network/2pc/neural_network_server.py](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_server.py)
* [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb)
* [tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb)
* [tutorials/Tutorial_5_Parameter.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_5_Parameter.ipynb)
* [tutorials/Tutorial_6_Function_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb)
* [tutorials/Tutorial_7_Neural_Network_Inference.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_7_Neural_Network_Inference.ipynb)

## Purpose and Scope

This document describes the secure neural network inference functionality in
NssMPClib. Secure neural network inference enables parties to collaboratively
compute neural network outputs on private inputs without revealing either the
model parameters or the input data. NssMPClib implements this capability using
secure multi-party computation (MPC) protocols, specifically through secret
sharing techniques.

The library supports both 2-party computation (2PC) in a semi-honest client-
server model and 3-party computation (3PC) with an honest majority security
model.

For information about the secret sharing schemes used in these protocols, see
[Secret Sharing Schemes](/XidianNSS/NssMPClib/3-secret-sharing-schemes). For
details about the secure computation protocols, see [Secure Computation
Protocols](/XidianNSS/NssMPClib/4-secure-computation-protocols).

Sources:
[tutorials/Tutorial_7_Neural_Network_Inference.ipynb7-11](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L7-L11)

## System Architecture

The secure neural network inference system in NssMPClib is built on the
library's core cryptographic primitives and protocols. Here is a high-level
architecture of the system:

Sources:
[debug/application/neural_network/2pc/neural_network_client.py42-46](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_client.py#L42-L46)
[debug/application/neural_network/2pc/neural_network_server.py13-15](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_server.py#L13-L15)
[tutorials/Tutorial_7_Neural_Network_Inference.ipynb156-157](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L156-L157)

## Implementation Details

### Core Components

The secure neural network inference implementation consists of these key
components:

Sources:
[NssMPC/secure_model/utils/param_provider/matrix_beaver_provider.py17-106](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/utils/param_provider/matrix_beaver_provider.py#L17-L106)
[tutorials/Tutorial_7_Neural_Network_Inference.ipynb81-83](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L81-L83)

### Workflow

The process for secure neural network inference follows these key steps:

1. **Model Sharing** : The model provider shares the neural network parameters with the data provider.
2. **Auxiliary Parameter Generation** : Both parties generate or load the necessary auxiliary parameters (e.g., Beaver triples) for secure computation.
3. **Data Sharing** : The data provider shares the input data with the model provider.
4. **Secure Inference** : Both parties collaboratively compute the neural network inference on the shared data using secure computation protocols.
5. **Result Reconstruction** : The final output is reconstructed from the shares.

Sources:
[debug/application/neural_network/2pc/neural_network_client.py13-59](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_client.py#L13-L59)
[debug/application/neural_network/2pc/neural_network_server.py9-27](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_server.py#L9-L27)

## Two-Party Computation Model

In the 2PC setting, NssMPClib uses a client-server model where:

* The server is the model provider, holding the neural network model parameters
* The client is the data provider, holding the input data

Both parties use the `NeuralNetworkCS` class for secure computation.

The following diagram illustrates the 2PC workflow:

Sources:
[debug/application/neural_network/2pc/neural_network_client.py13-59](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_client.py#L13-L59)
[debug/application/neural_network/2pc/neural_network_server.py9-27](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_server.py#L9-L27)
[tutorials/Tutorial_7_Neural_Network_Inference.ipynb186-246](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L186-L246)

## Matrix Multiplication in Secure Neural Network Inference

Neural networks heavily rely on matrix multiplication operations. NssMPClib
provides specialized protocols for secure matrix multiplication using Beaver
triples.

Sources:
[NssMPC/secure_model/utils/param_provider/matrix_beaver_provider.py17-106](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/NssMPC/secure_model/utils/param_provider/matrix_beaver_provider.py#L17-L106)
[tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb7-9](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb#L7-L9)

## Neural Network Model Example: AlexNet

NssMPClib supports various neural network architectures, including AlexNet.
Here's an example of AlexNet architecture:

Sources:
[data/AlexNet/Alexnet.py8-62](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/data/AlexNet/Alexnet.py#L8-L62)

## Usage Example

Below is a simplified example of how to use NssMPClib for secure neural
network inference:

### Server (Model Provider) Side:



    server = NeuralNetworkCS(type='server')
    server.online()
    
    # Load pre-trained model
    net = AlexNet()
    net.load_state_dict(torch.load(model_path))
    
    # Share model parameters
    shared_param, shared_param_for_other = share_model(net)
    server.send(shared_param_for_other)
    
    # Generate auxiliary parameters
    num = server.dummy_model(net)
    net = load_model(net, shared_param)
    
    # Inference phase
    while num:
        shared_data = server.receive()
        server.inference(net, shared_data)
        num -= 1
    
    server.close()

### Client (Data Provider) Side:



    client = NeuralNetworkCS(type='client')
    client.online()
    
    # Load test data
    test_loader = torch.utils.data.DataLoader(test_dataset, batch_size=1)
    
    # Receive shared model parameters
    shared_param = client.receive()
    num = client.dummy_model(test_loader)
    net = load_model(net, shared_param)
    
    # Inference phase
    for data in test_loader:
        images, labels = data
        
        # Share input data
        shared_data, shared_data_for_other = share_data(images)
        client.send(shared_data_for_other)
        
        # Perform secure inference
        res = client.inference(net, shared_data)
        
        # Process result
        _, predicted = torch.max(res, 1)
        print("Predicted result:", predicted)
    
    client.close()

Sources:
[tutorials/Tutorial_7_Neural_Network_Inference.ipynb186-246](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L186-L246)
[debug/application/neural_network/2pc/neural_network_client.py13-59](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_client.py#L13-L59)
[debug/application/neural_network/2pc/neural_network_server.py9-27](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/debug/application/neural_network/2pc/neural_network_server.py#L9-L27)

## Performance Considerations

Secure neural network inference involves significant computational and
communication overhead compared to plaintext inference:

Factor| Impact on Performance  
---|---  
Network size| Larger networks require more computation and communication  
Batch size| Larger batches increase throughput but require more memory  
Number of parties| More parties require additional communication rounds  
Network latency| Higher latency increases overall execution time  
Pre-generated parameters| Generating Beaver triples in advance improves online
phase performance

The communication cost is a major bottleneck in secure neural network
inference. For example, in the tutorial example, processing just 5 MNIST
images required approximately:

* Server sending: 163MB in 212 rounds
* Client sending: 197MB in 307 rounds

Sources:
[tutorials/Tutorial_7_Neural_Network_Inference.ipynb167-182](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L167-L182)

## Future Directions

While the current implementation focuses on inference, the techniques could be
extended to support:

1. Secure training of neural networks
2. Support for more complex neural network architectures
3. Optimization techniques to reduce communication overhead
4. Integration with other MPC protocols for enhanced security guarantees

## Related Documentation

* For more details on the Parameter system used for auxiliary data in secure neural network inference, see [Parameter System](/XidianNSS/NssMPClib/6-auxiliary-parameter-system)
* For information about the core RingTensor data structure, see [RingTensor](/XidianNSS/NssMPClib/2.1-ringtensor)
* For more examples, see [Tutorial 7](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/Tutorial 7#LNaN-LNaN)


# Getting Started

Relevant source files

* [.gitignore](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/.gitignore)
* [LICENSE](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/LICENSE)
* [README.md](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md)
* [tutorials/Tutorial_0_Before_Starting.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb)

This guide provides a comprehensive introduction to setting up and beginning
to use NssMPClib, a secure multi-party computation library that implements
privacy-preserving computation protocols. For in-depth information about
specific components of the library, please refer to the relevant wiki pages
throughout this documentation.

## System Requirements and Installation

NssMPClib requires PyTorch version 1.8.0 or higher, with PyTorch 2.3.0 being
recommended. To install the library, follow these steps:

1. Clone the repository:

       git clone https://github.com/XidianNSS/NssMPClib.git
       cd NssMPClib

2. Install the package:

       pip install .

If you encounter issues with the external dependency `csprng` during
installation, it may be due to missing C++ compiler or CUDA toolkit. Ensure
these tools are properly installed on your system.

For Jupyter notebook tutorials, you'll also need to install:



    conda install ipython jupyter

Sources:
[README.md10-21](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L10-L21)

## Library Architecture Overview

NssMPClib is organized into several key modules that work together to provide
secure multi-party computation capabilities:



    NssMPClib
    
    common  
    (core data structures)
    
    crypto  
    (cryptographic primitives)
    
    secure_model  
    (party implementations)
    
    application  
    (neural network inference)
    
    config  
    (system configuration)
    
    tutorials  
    (learning resources)
    
    RingTensor  
    (fundamental data structure)
    
    Network Communication
    
    Utilities
    
    Secret Sharing Schemes
    
    Secure Protocols
    
    Auxiliary Parameters
    
    Arithmetic Secret Sharing  
    (2-party)
    
    Replicated Secret Sharing  
    (3-party)
    
    Function Secret Sharing
    
    SemiHonestCS  
    (client-server model)
    
    HonestMajorityParty  
    (3-party model)
    
    Neural Network Inference

Sources:
[README.md57-82](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L57-L82)

## Getting Started Workflow

The typical workflow for using NssMPClib involves the following steps:



    Unsupported markdown: list
    
    Arithmetic Operations
    
    Comparison Operations
    
    Neural Network Layers
    
    Unsupported markdown: list
    
    RingTensor
    
    Secret Sharing Types
    
    Unsupported markdown: list
    
    Generate Offline Parameters
    
    Load Parameters in Application
    
    Unsupported markdown: list
    
    Install Library
    
    Configure System
    
    Unsupported markdown: list
    
    Unsupported markdown: list
    
    Unsupported markdown: list
    
    Unsupported markdown: list
    
    Unsupported markdown: list

Sources:
[README.md22-56](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L22-L56)
[tutorials/Tutorial_0_Before_Starting.ipynb15-173](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L15-L173)

## Configuration Setup

NssMPClib uses a configuration file `config.json` which is automatically
generated in your home directory. This file contains important settings for
the library's operation, including:

* Network configuration for party communication
* System settings
* Auxiliary parameter locations
* Debug settings

You can customize this configuration according to your specific needs.

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb109-112](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L109-L112)

## Auxiliary Parameter Generation

NssMPClib relies on auxiliary parameters for many secure computation
operations. These parameters are typically generated in an offline phase
before actual computation begins.

### Generating Parameters

To generate auxiliary parameters, run:



    python debug/offline_parameter_generation.py

This will create a directory `.NssMPClib/data/` in your home directory
containing the generated parameters.

You can also generate parameters programmatically:



    from NssMPC.crypto.aux_parameter import *
    
    # Specify number of parameters to generate
    gen_num = 100
    
    # Generate Beaver triples for multiplication
    AssMulTriples.gen_and_save(gen_num, saved_name='2PCBeaver', num_of_party=2, type_of_generation='TTP')
    RssMulTriples.gen_and_save(gen_num)
    
    # Generate FSS keys for comparison operations
    GrottoDICFKey.gen_and_save(gen_num)
    DICFKey.gen_and_save(gen_num)
    SigmaDICFKey.gen_and_save(gen_num)
    
    # Generate keys for non-linear functions
    GeLUKey.gen_and_save(gen_num)
    TanhKey.gen_and_save(gen_num)

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb15-74](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L15-L74)

### Parameter Types

The following table summarizes key auxiliary parameter types:

Parameter Type| Description| Usage  
---|---|---  
Beaver Triples| Used for multiplication operations| 2PC/3PC arithmetic and
boolean operations  
DICF Keys| Distributed Interval Containment Function keys| Secure comparison
operations  
LUT Keys| Look-Up Table keys| Non-linear functions (GeLU, Tanh, etc.)  
Truncation Keys| Used for truncation operations| Fixed-point arithmetic  
B2A Keys| Boolean to Arithmetic conversion keys| Protocol conversion  
VOSKey| Verifiable Oblivious Selection keys| Oblivious selection operations

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb80-95](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L80-L95)

## Learning Path: Tutorials

NssMPClib provides a series of tutorials to help you learn the library. The
recommended learning path is:

1. **Tutorial 0: Before Starting** \- Configuration and auxiliary parameters
2. **Tutorial 1: Ring Tensor** \- Basic data type and operations
3. **Tutorial 2: Arithmetic Secret Sharing** \- 2-party secure computation
4. **Tutorial 3: Replicated Secret Sharing** \- 3-party secure computation
5. **Tutorial 4: Generate Beaver Triples** \- Using homomorphic encryption
6. **Tutorial 5: Parameter** \- Designing, implementing, and using auxiliary parameters
7. **Tutorial 6: Function Secret Sharing** \- DPF, DCF, and DICF operations
8. **Tutorial 7: Neural Network Inference** \- Privacy-preserving neural network inference

These tutorials are available as Jupyter notebooks in the `tutorials`
directory.

Sources:
[README.md22-55](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L22-L55)

## Debug Utilities

NssMPClib provides several utilities to help with debugging and performance
analysis:

### Timing Functions

To measure the execution time of a function:



    from NssMPC.common.utils import get_time
    result = get_time(your_function, *args)

### Communication Cost Analysis

To measure communication costs in secure computation:



    from NssMPC.common.utils import comm_count
    result = comm_count(communicator, your_function, *args)

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb122-161](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L122-L161)

## Example Workflow: From Setup to Application

The following diagram illustrates a concrete example of how to progress from
setup to implementation of a privacy-preserving neural network inference
application:



    Application Example: Neural Network Inference
    
    Implementation Phase
    
    Setup Phase
    
    Install NssMPClib
    
    Configure system
    
    Generate auxiliary parameters
    
    Create party instances  
    (SemiHonestCS/HonestMajorityParty)
    
    Share input data  
    (RingTensor → secret shares)
    
    Perform secure operations  
    (using protocol primitives)
    
    Reconstruct output
    
    Convert plaintext model
    
    Run secure inference
    
    Obtain private prediction

Sources:
[README.md66-80](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L66-L80)
[tutorials/Tutorial_0_Before_Starting.ipynb15-173](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L15-L173)

## License and Support

NssMPClib is released under the MIT License. For support, contact the
maintainers at [xidiannss@gmail.com](mailto:xidiannss@gmail.com).

Sources:
[README.md92-98](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L92-L98)
[LICENSE1-22](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/LICENSE#L1-L22)

For detailed information on specific components of the library, please refer
to the respective wiki pages:

* For core data structures, see [Core Data Structures](/XidianNSS/NssMPClib/2-core-data-structures)
* For secret sharing schemes, see [Secret Sharing Schemes](/XidianNSS/NssMPClib/3-secret-sharing-schemes)
* For secure computation protocols, see [Secure Computation Protocols](/XidianNSS/NssMPClib/4-secure-computation-protocols)
* For application examples, see [Applications](/XidianNSS/NssMPClib/7-applications)


# Installation and Configuration

Relevant source files

* [.gitignore](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/.gitignore)
* [LICENSE](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/LICENSE)
* [README.md](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md)
* [tutorials/Tutorial_0_Before_Starting.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb)

This document provides detailed instructions for installing the NssMPClib
library and configuring it for use in secure multi-party computation tasks. It
covers the installation process, dependency management, configuration file
setup, and auxiliary parameter generation required before using the library's
functionality.

For information on using the library after installation, see [Tutorial
Overview](/XidianNSS/NssMPClib/8.2-tutorial-overview). For details about the
library's architecture, see [NssMPClib
Overview](/XidianNSS/NssMPClib/1-nssmpclib-overview).

## 1\. Prerequisites

Before installing NssMPClib, ensure your system meets the following
requirements:

* Python 3.6 or higher
* PyTorch >= 1.8.0 (PyTorch 2.3.0 is recommended)
* C++ compiler (for compiling the external dependency csprng)
* CUDA toolkit (optional, for GPU acceleration)

For tutorials and examples, you'll also need:

* IPython
* Jupyter Notebook

Sources:
[README.md10-20](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L10-L20)

## 2\. Installation Process

### 2.1 Basic Installation

NssMPClib can be installed using pip:



    pip install .

This command should be run from the root directory of the repository after
cloning it from GitHub.

### 2.2 Installation Workflow



    Success
    
    Error with csprng
    
    Clone Repository
    
    Install Dependencies
    
    Run pip install .
    
    Installation Complete
    
    Install C++ Compiler/CUDA Toolkit
    
    Generate Auxiliary Parameters
    
    Configure System
    
    Ready to Use NssMPClib

### 2.3 Troubleshooting Common Issues

If the installation fails with errors related to the external dependency
csprng, it may be due to:

* Missing C++ compiler
* Missing CUDA toolkit (if GPU support is needed)

In such cases, install the required components and retry the installation.

Sources:
[README.md10-20](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L10-L20)

## 3\. Configuration System

NssMPClib uses a configuration file to define various operating parameters.
The configuration file is automatically generated at the user's home
directory:

* Linux/Unix: `/home/{username}/config.json`
* macOS: `/Users/{username}/config.json`
* Windows: `C:\Users\{username}\config.json`

### 3.1 Configuration Structure



    config.json
    
    Network Settings
    
    Computation Parameters
    
    Storage Paths
    
    Party Addresses
    
    Connection Ports
    
    Protocol Settings
    
    Security Parameters
    
    Precision Settings
    
    Performance Optimization
    
    Auxiliary Parameter Path
    
    Model Storage
    
    Log Directories

Further details about specific configuration parameters can be found in the
API documentation in the config section.

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb109-113](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L109-L113)

## 4\. Auxiliary Parameter Generation

Before using NssMPClib for secure computation, you need to generate auxiliary
parameters. These parameters are essential for various cryptographic
operations and protocols implemented in the library.

### 4.1 Parameter Generation Process

The auxiliary parameters are stored in a directory structure under the user's
home directory:

* Linux/Unix: `/home/{username}/.NssMPClib/data/`
* macOS: `/Users/{username}/.NssMPClib/data/`
* Windows: `C:\Users\{username}\.NssMPClib\data\`

To generate the parameters, you can run the script:



    python ./debug/offline_parameter_generation.py

Alternatively, you can generate parameters programmatically:



    from NssMPC.crypto.aux_parameter import *
    
    # Set the number of parameters to generate
    gen_num = 100
    
    # Generate various types of parameters
    AssMulTriples.gen_and_save(gen_num, saved_name='2PCBeaver', num_of_party=2, type_of_generation='TTP')
    RssMulTriples.gen_and_save(gen_num)
    GrottoDICFKey.gen_and_save(gen_num)
    # ... other parameter types

### 4.2 Types of Auxiliary Parameters



    Auxiliary Parameters
    
    Beaver Triples
    
    Function Secret Sharing Keys
    
    Look-Up Table Keys
    
    Truncation Parameters
    
    Other Parameters
    
    AssMulTriples (2-party)
    
    AssMulTriples (3-party)
    
    BooleanTriples
    
    RssMulTriples
    
    GrottoDICFKey
    
    DICFKey
    
    SigmaDICFKey
    
    VSigmaKey
    
    VOSKey
    
    GeLUKey
    
    TanhKey
    
    ReciprocalSqrtKey
    
    DivKey
    
    Wrap
    
    RssTruncAuxParams
    
    B2AKey
    
    MACKey

#### 4.2.1 Beaver Triples

Used for secure multiplication in various sharing schemes:

* Two-party arithmetic secret sharing
* Three-party arithmetic secret sharing
* Boolean secret sharing
* Replicated secret sharing

#### 4.2.2 Function Secret Sharing Keys

Used for comparison methods and distributed functions:

* DICFKey, GrottoDICFKey, SigmaDICFKey (for DICF comparison methods)
* VSigmaKey (for verifiable sigma)
* VOSKey (for oblivious selection)

#### 4.2.3 Look-Up Table Keys

Used for non-linear function approximation:

* GeLUKey (for GeLU activation)
* TanhKey (for Tanh activation)
* ReciprocalSqrtKey (for square root reciprocal)
* DivKey (for division operations)

#### 4.2.4 Truncation Parameters

Used for fixed-point arithmetic operations:

* Wrap (for general truncation)
* RssTruncAuxParams (for RSS truncation)

#### 4.2.5 Other Parameters

* B2AKey (for boolean to arithmetic conversion)
* MACKey (for message authentication)

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb15-103](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L15-L103)

## 5\. Verification and Testing

After installation and configuration, you can verify that everything is
working correctly by running a simple test.

### 5.1 Running Jupyter Notebooks

To utilize the tutorials, install Jupyter:



    conda install ipython jupyter

Then navigate to the `tutorials` directory and run any of the notebook files
to test functionality.

### 5.2 Debug Utilities

NssMPClib provides utilities for debugging and performance measurement:



    # Time measurement utility
    from NssMPC.common.utils import get_time
    result = get_time(some_function, *args)
    
    # Communication cost measurement
    from NssMPC.common.utils import comm_count
    result = comm_count(communicator, some_function, *args)

Sources:
[README.md22-55](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L22-L55)
[tutorials/Tutorial_0_Before_Starting.ipynb123-161](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L123-L161)

## 6\. Next Steps

After successful installation and configuration, proceed to:

1. Complete the tutorial series, starting with "Tutorial_0_Before_Starting.ipynb"
2. Experiment with basic data structures (RingTensor)
3. Explore secret sharing schemes (Arithmetic and Replicated)
4. Learn how to implement secure computation protocols

For a complete list of available tutorials, see [Tutorial
Overview](/XidianNSS/NssMPClib/8.2-tutorial-overview).

Sources:
[README.md22-55](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L22-L55)


# Tutorial Overview

Relevant source files

* [.gitignore](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/.gitignore)
* [LICENSE](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/LICENSE)
* [README.md](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md)
* [tutorials/Tutorial_0_Before_Starting.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb)
* [tutorials/Tutorial_1_Ring_Tensor.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb)
* [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb)
* [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb)
* [tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb)
* [tutorials/Tutorial_5_Parameter.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_5_Parameter.ipynb)
* [tutorials/Tutorial_6_Function_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb)
* [tutorials/Tutorial_7_Neural_Network_Inference.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_7_Neural_Network_Inference.ipynb)

This document provides a comprehensive overview of the NssMPClib tutorial
system, explaining what each tutorial covers and how they relate to each
other. The tutorials are designed to guide users through understanding and
using the library for secure multi-party computation, from basic concepts to
advanced applications.

For information about installation and configuration, see [Installation and
Configuration](/XidianNSS/NssMPClib/8.1-installation-and-configuration).

## Tutorial Series Organization

The NssMPClib tutorial series consists of 8 interactive Jupyter notebooks,
located in the `tutorials` directory. These tutorials are designed to be
followed sequentially, with each building upon concepts introduced in previous
tutorials.



    Tutorial 0: Before Starting
    
    Tutorial 1: Ring Tensor
    
    Tutorial 2: Arithmetic Secret Sharing
    
    Tutorial 3: Replicated Secret Sharing
    
    Tutorial 4: Generate Beaver Triples by HE
    
    Tutorial 5: Parameter
    
    Tutorial 6: Function Secret Sharing
    
    Tutorial 7: Neural Network Inference

Sources:
[README.md24-56](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L24-L56)/[tutorials/Tutorial_0_Before_Starting.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb)/[tutorials/Tutorial_1_Ring_Tensor.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb)/[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb)/[tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb)/[tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb)/[tutorials/Tutorial_5_Parameter.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_5_Parameter.ipynb)/[tutorials/Tutorial_6_Function_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb)/[tutorials/Tutorial_7_Neural_Network_Inference.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_7_Neural_Network_Inference.ipynb)

## Tutorial Contents

### Tutorial 0: Before Starting

**Purpose** : Introduces preliminary setup and configuration required for
library usage.

**Key Topics** :

* Generating auxiliary parameters for secure computations
* Understanding the configuration file
* Utility functions for debugging and performance measurement

This tutorial explains how to generate necessary auxiliary parameters like
Beaver triples, FSS keys, and other cryptographic materials needed by the
protocols. It also covers configuration file settings and debugging utilities.

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb15-95](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L15-L95)/[README.md31-32](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L31-L32)

### Tutorial 1: Ring Tensor

**Purpose** : Introduces the fundamental `RingTensor` data structure that all
computations in NssMPClib are built upon.

**Key Topics** :

* Converting between PyTorch tensors and RingTensor
* Arithmetic operations (addition, subtraction, multiplication, matrix multiplication)
* Comparison operations
* Other operations (reshape, stack, cat, etc.)

This tutorial is critical as `RingTensor` is the foundation for all secure
computations in the library.

Sources:
[tutorials/Tutorial_1_Ring_Tensor.ipynb10-452](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb#L10-L452)/[README.md33-34](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L33-L34)

### Tutorial 2: Arithmetic Secret Sharing

**Purpose** : Explains how to use arithmetic secret sharing for secure two-
party computation.

**Key Topics** :

* Setting up client and server for semi-honest 2PC
* Secret sharing between parties
* Restoring shared secrets
* Secure arithmetic operations
* Secure comparison operations

The tutorial demonstrates the practical implementation of the semi-honest
client-server model for two-party computation.

Sources:
[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb7-657](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L7-L657)/[README.md35-39](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L35-L39)

### Tutorial 3: Replicated Secret Sharing

**Purpose** : Introduces replicated secret sharing for secure three-party
computation.

**Key Topics** :

* Setting up three parties under honest majority assumption
* Secret sharing among three parties
* Basic operations using replicated secret sharing

This tutorial covers the honest majority protocol where data is distributed
into multiple shares across three participating parties.

Sources:
[tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb7-217](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb#L7-L217)/[README.md40-44](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L40-L44)

### Tutorial 4: Generate Beaver Triples by HE

**Purpose** : Explains how to generate Beaver triples using homomorphic
encryption.

**Key Topics** :

* Setting up parties for Beaver triple generation
* Generating arithmetic Beaver triples for multiplication
* Generating Boolean triples for comparison operations

Instead of relying on a trusted third party, this tutorial shows how two
parties can collaboratively generate these critical auxiliary parameters.

Sources:
[tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb7-166](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb#L7-L166)/[README.md45-46](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L45-L46)

### Tutorial 5: Parameter

**Purpose** : Explains the parameter system in NssMPClib.

**Key Topics** :

* Creating new parameter types by inheriting from the `Parameter` class
* Generating parameters for offline computations
* Using parameters in online computations with `ParamProvider`

This tutorial demonstrates how to design, implement, generate, and use
auxiliary parameters required for secure computations.

Sources:
[tutorials/Tutorial_5_Parameter.ipynb7-114](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_5_Parameter.ipynb#L7-L114)/[README.md47-48](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L47-L48)

### Tutorial 6: Function Secret Sharing

**Purpose** : Covers function secret sharing (FSS) techniques for efficient
operations.

**Key Topics** :

* Distributed Point Functions (DPF)
* Distributed Comparison Functions (DCF)
* Distributed Interval Containment Functions (DICF)
* Applications of FSS in secure comparison operations

The tutorial introduces various FSS implementations including those from
papers like GROTTO and SIGMA.

Sources:
[tutorials/Tutorial_6_Function_Secret_Sharing.ipynb7-342](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb#L7-L342)/[README.md49-53](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L49-L53)

### Tutorial 7: Neural Network Inference

**Purpose** : Demonstrates privacy-preserving neural network inference.

**Key Topics** :

* Setting up parties for secure neural network inference
* Sharing models and data securely
* Performing secure inference
* Measuring communication costs

This application-focused tutorial shows how to use the library's primitives
for a practical privacy-preserving machine learning task.

Sources:
[tutorials/Tutorial_7_Neural_Network_Inference.ipynb7-261](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L7-L261)/[README.md54-55](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L54-L55)

## Tutorials and Library Architecture Mapping

The following diagram shows how the tutorials correspond to different
components of the NssMPClib architecture:



    Tutorials
    
    Application Layer
    
    Protocol Components
    
    Secret Sharing Schemes
    
    Core Data Structures
    
    RingTensor  
    (Fundamental Data Type)
    
    ArithmeticSecretSharing  
    (2-Party)
    
    ReplicatedSecretSharing  
    (3-Party)
    
    Function Secret Sharing
    
    Beaver Triples
    
    Auxiliary Parameters
    
    Comparison Protocols
    
    Neural Network Inference
    
    Tutorial 0:  
    Before Starting
    
    Tutorial 1:  
    Ring Tensor
    
    Tutorial 2:  
    Arithmetic Secret Sharing
    
    Tutorial 3:  
    Replicated Secret Sharing
    
    Tutorial 4:  
    Beaver Triples by HE
    
    Tutorial 5:  
    Parameter
    
    Tutorial 6:  
    Function Secret Sharing
    
    Tutorial 7:  
    Neural Network Inference

Sources:
[README.md57-98](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L57-L98)/[tutorials/Tutorial_0_Before_Starting.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb)/[tutorials/Tutorial_1_Ring_Tensor.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_1_Ring_Tensor.ipynb)/[tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb)/[tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb)/[tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb)/[tutorials/Tutorial_5_Parameter.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_5_Parameter.ipynb)/[tutorials/Tutorial_6_Function_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_6_Function_Secret_Sharing.ipynb)/[tutorials/Tutorial_7_Neural_Network_Inference.ipynb](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_7_Neural_Network_Inference.ipynb)

## Recommended Learning Paths

Depending on your interests and goals, you may want to follow different paths
through the tutorials:

### For Beginners in Secure Computation

1. Tutorial 0: Before Starting
2. Tutorial 1: Ring Tensor
3. Tutorial 2: Arithmetic Secret Sharing
4. Tutorial 5: Parameter
5. Tutorial 7: Neural Network Inference

### For Three-Party Computation Focus

1. Tutorial 0: Before Starting
2. Tutorial 1: Ring Tensor
3. Tutorial 3: Replicated Secret Sharing
4. Tutorial 5: Parameter
5. Tutorial 7: Neural Network Inference

### For Advanced Protocol Development

1. Tutorial 0: Before Starting
2. Tutorial 1: Ring Tensor
3. Tutorial 2: Arithmetic Secret Sharing
4. Tutorial 4: Generate Beaver Triples by HE
5. Tutorial 6: Function Secret Sharing
6. Tutorial 7: Neural Network Inference

## Practical Usage Tips

When working with the tutorials, consider these practical tips:

1. **Environment Setup** : Ensure you have PyTorch>=1.8.0 (recommended version 2.3.0) and Jupyter installed.

       conda install ipython jupyter

2. **Auxiliary Parameters** : Run Tutorial 0 first to generate necessary auxiliary parameters.

3. **Multi-Threading Model** : The tutorials use multi-threading to simulate multiple parties in a single process. In real applications, parties would run on separate machines.

4. **Debug Tools** : Use the utility functions from `NssMPC.common.utils` (introduced in Tutorial 0) for timing functions and measuring communication costs:

       from NssMPC.common.utils import get_time, comm_count

5. **Real-World Examples** : For examples of real-world applications, refer to the debug directory files that correspond to each tutorial concept.

6. **Parameter Insufficiency** : If you encounter errors related to insufficient auxiliary parameters, generate more as shown in Tutorial 0.

Sources:
[tutorials/Tutorial_0_Before_Starting.ipynb123-173](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/tutorials/Tutorial_0_Before_Starting.ipynb#L123-L173)/[README.md12-23](https://github.com/XidianNSS/NssMPClib/blob/6bea8db7/README.md#L12-L23)

By systematically working through these tutorials, you'll gain a comprehensive
understanding of secure multi-party computation using NssMPClib, from
foundational concepts to practical applications.
