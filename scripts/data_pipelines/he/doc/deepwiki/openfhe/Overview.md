# Overview

> **Relevant source files**
> * [CMakeLists.txt](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt)
> * [README.md](https://github.com/openfheorg/openfhe-development/blob/6bcca756/README.md)
> * [docs/sphinx_rsts/intro/quickstart.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/intro/quickstart.rst)
> * [docs/sphinx_rsts/intro/using_the_library.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/intro/using_the_library.rst)
> * [docs/sphinx_rsts/misc/contributors.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/misc/contributors.rst)
> * [docs/sphinx_rsts/misc/publications.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/misc/publications.rst)
> * [docs/sphinx_rsts/modules/binfhe.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/binfhe.rst)
> * [docs/sphinx_rsts/modules/pke/pke_keyswitch.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/pke/pke_keyswitch.rst)
> * [docs/sphinx_rsts/modules/pke/pke_scheme.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/pke/pke_scheme.rst)
> * [docs/static_docs/Best_Performance.md](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/static_docs/Best_Performance.md)
> * [docs/static_docs/Release_Notes.md](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/static_docs/Release_Notes.md)
> * [src/pke/examples/README.md](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md)
> * [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp)

OpenFHE is an open-source Fully Homomorphic Encryption (FHE) library that provides efficient implementations of multiple FHE schemes, enabling computation over encrypted data without revealing the data to the computing environment. This overview page introduces the high-level architecture, key components, and main features of the OpenFHE library.

For information about installation, see [Installation and Build System](/openfheorg/openfhe-development/1.1-installation-and-build-system).

## Library Purpose and Scope

OpenFHE currently supports several FHE schemes:

* **BFV** and **BGV** schemes for integer arithmetic
* **CKKS** scheme for real-number arithmetic (including bootstrapping)
* **DM/FHEW**, **CGGI/TFHE**, and **LMKCDEY** schemes for boolean circuit evaluation

The library also includes multiparty extensions like threshold FHE, interactive bootstrapping, and proxy re-encryption, as well as scheme switching between CKKS and FHEW/TFHE for evaluating non-smooth functions.

Sources: [README.md L4-L16](https://github.com/openfheorg/openfhe-development/blob/6bcca756/README.md#L4-L16)

 [CMakeLists.txt L26-L31](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L26-L31)

 [docs/static_docs/Release_Notes.md L1-L3](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/static_docs/Release_Notes.md#L1-L3)

## High-Level Architecture

```mermaid
flowchart TD

subgraph PKE_Public_Key_Encryption ["PKE (Public Key Encryption)"]
end

subgraph BinFHE_Binary_FHE ["BinFHE (Binary FHE)"]
end

subgraph Core_Library ["Core Library"]
end

BinFHEContext["BinFHEContext(Main interface)"]
BooleanGates["Boolean Gates"]
FHEW["FHEW/TFHE Bootstrapping"]
Math["Math Layer(Lattice operations, distributions)"]
Utils["Utilities(Serialization, memory management)"]
HAL["Hardware Abstraction Layer"]
CryptoContext["CryptoContext(Main interface)"]
Schemes["Encryption Schemes(BGV, BFV, CKKS)"]
SHE["Somewhat Homomorphic Encryption"]
FHE["Fully Homomorphic Encryption"]
PRE["Proxy Re-Encryption"]
SS["Scheme Switching"]
Multiparty["Multiparty Computation"]
Core["Core"]
PKE["PKE"]
BinFHE["BinFHE"]

    Core --> PKE
    Core --> BinFHE
    CryptoContext --> Schemes
    Schemes --> SHE
    SHE --> FHE
    PKE --> PRE
    PKE --> SS
    PKE --> Multiparty
```

Sources: [CMakeLists.txt L667-L670](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L667-L670)

 [README.md L4-L16](https://github.com/openfheorg/openfhe-development/blob/6bcca756/README.md#L4-L16)

The OpenFHE library is organized into three main modules:

1. **Core Library**: Provides fundamental math operations, utility functions, and hardware abstraction.
2. **PKE (Public Key Encryption)**: Implements lattice-based encryption schemes for integer and real number arithmetic.
3. **BinFHE (Binary FHE)**: Implements boolean circuit evaluation over encrypted data.

The library adopts a modular design where components can be used independently or together. Each module has its own interfaces and implementations while sharing common core functionality.

## Key Components

### CryptoContext: The Central Interface

```mermaid
classDiagram
    class CryptoContext {
        +KeyGen()
        +Encrypt()
        +Decrypt()
        +EvalAdd()
        +EvalMult()
        +EvalRotate()
        +Bootstrap()
        +SchemeSwitch()
    }
    class CCParams {
        +SetRingDim()
        +SetMultiplicativeDepth()
        +SetSecurityLevel()
        +SetScalingModSize()
        +SetBatchSize()
    }
    class Ciphertext {
        +GetElements()
        +GetLevel()
    }
    class Keys {
        PrivateKey
        PublicKey
        EvalKey
        EvalMultKey
        RotationKey
    }
    class Plaintext {
        +GetLength()
        +GetEncodingType()
    }
    CryptoContext --> CCParams : "configured by"
    CryptoContext --> Keys : "generates"
    CryptoContext --> Ciphertext : "operates on"
    CryptoContext --> Plaintext : "encrypts/decrypts"
```

Sources: [src/pke/examples/README.md L65-L112](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md#L65-L112)

 [docs/sphinx_rsts/intro/using_the_library.rst L1-L43](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/intro/using_the_library.rst#L1-L43)

`CryptoContext` is the primary interface for performing cryptographic operations in OpenFHE. It:

* Manages parameter selection and scheme configuration
* Handles key generation, encryption, and decryption
* Performs homomorphic operations on encrypted data
* Controls feature enablement (encryption, key switching, SHE, multiparty)

To create a CryptoContext:

1. Create a parameter object (CCParams) with desired settings
2. Call `GenCryptoContext()` to generate the context
3. Enable the required features (ENCRYPTION, KEYSWITCH, LEVELEDSHE, etc.)

### BinFHEContext: Boolean FHE Interface

`BinFHEContext` is the main interface for boolean FHE operations, supporting:

* Binary gates (AND, OR, NAND, NOR, XOR, XNOR)
* Bootstrapping using different methods (AP/DM, GINX/CGGI, LMKCDEY)
* Arbitrary function evaluation via lookup tables

Sources: [docs/sphinx_rsts/modules/binfhe.rst L1-L75](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/binfhe.rst#L1-L75)

## Parameter Generation System

```mermaid
flowchart TD

CCParams["CCParams (User Parameters)"]
CryptoContext["CryptoContext"]
Security["Security Parameters:SecurityLevelRingDimensionDistributionParameter"]
Technique["Technique Selection:KeySwitchTechniqueScalingTechniqueEncryptionTechniqueMultiplicationTechnique"]
Capabilities["Supported Operations:MultiplicativeDepthScalingModSizeBatchSize"]
Features["Features:ENCRYPTIONKEYSWITCHLEVELEDSHEADVANCEDSHEPREMULTIPARTYFHESCHEMESWITCH"]

    CCParams --> CryptoContext
    CCParams --> Security
    CCParams --> Technique
    CCParams --> Capabilities
    CryptoContext --> Features
```

Sources: [src/pke/examples/README.md L114-L192](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/README.md#L114-L192)

 [src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp L37-L146](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/gen-cryptocontext-params-validation.cpp#L37-L146)

Parameter selection is critical for achieving the right balance between security, performance, and functionality. OpenFHE provides a comprehensive parameter generation system that:

* Validates parameter combinations for correctness and security
* Automatically selects appropriate internal parameters based on user requirements
* Enforces scheme-specific constraints

Key parameters include:

* **SecurityLevel**: Determines the security strength (typically 128, 192, or 256 bits)
* **RingDimension**: Controls the underlying lattice dimension
* **MultiplicativeDepth**: Maximum supported multiplication depth before bootstrapping
* **ScalingModSize**: Controls precision in CKKS or modulus size in BGV
* **BatchSize**: Number of slots for SIMD-like operations

## Supported Encryption Schemes

```mermaid
flowchart TD

subgraph Boolean_FHE ["Boolean FHE"]
end

subgraph Real_Number_Arithmetic ["Real Number Arithmetic"]
end

subgraph Integer_Arithmetic ["Integer Arithmetic"]
end

BaseScheme["Base Scheme (Abstract)"]
BaseRNS["Base RNS (Abstract)"]
BFVRNS["BFV RNS"]
BGVRNS["BGV RNS"]
CKKRNS["CKKS RNS"]
BFV["BFV (Fixed-point)"]
BGV["BGV (Fixed-point)"]
CKKS["CKKS (Approximate)"]
BinFHE["BinFHE (Main)"]
AP["AP (DM/FHEW)"]
GINX["GINX (CGGI/TFHE)"]
LMKCDEY["LMKCDEY"]
SchemeSwitch["Scheme Switching"]

    BaseScheme --> BaseRNS
    BaseRNS --> BFVRNS
    BaseRNS --> BGVRNS
    BaseRNS --> CKKRNS
    BFVRNS --> BFV
    BGVRNS --> BGV
    CKKRNS --> CKKS
    BinFHE --> AP
    BinFHE --> GINX
    BinFHE --> LMKCDEY
    CKKS --> SchemeSwitch
    SchemeSwitch --> BinFHE
```

Sources: [README.md L4-L16](https://github.com/openfheorg/openfhe-development/blob/6bcca756/README.md#L4-L16)

 [docs/sphinx_rsts/modules/pke/pke_scheme.rst L1-L21](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/pke/pke_scheme.rst#L1-L21)

 [docs/sphinx_rsts/modules/binfhe.rst L1-L75](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/binfhe.rst#L1-L75)

OpenFHE supports multiple encryption schemes, each with specific characteristics:

1. **BFV**: Integer arithmetic with good performance for applications requiring exact computation
2. **BGV**: Integer arithmetic with support for packed ciphertexts and high-precision bootstrapping
3. **CKKS**: Real number arithmetic with support for approximate computation and bootstrapping
4. **BinFHE (FHEW/TFHE)**: Efficient boolean circuit evaluation with three bootstrapping methods:
* AP (DM): Original FHEW scheme
* GINX (CGGI): TFHE scheme with improved bootstrapping
* LMKCDEY: Newer method with smaller evaluation keys

All lattice-based schemes in OpenFHE utilize efficient RNS (Residue Number System) implementations for improved performance.

## Key Features and Capabilities

### Homomorphic Operations

OpenFHE supports various homomorphic operations:

* **Basic operations**: Addition, subtraction, multiplication
* **Advanced operations**: Rotation, arbitrary function evaluation
* **Bootstrapping**: Refreshing ciphertexts to enable unlimited computations
* **Scheme switching**: Converting between schemes to leverage their strengths

### Multiparty Extensions

The library includes several multiparty extensions:

* **Threshold FHE**: Distributing trust across multiple parties
* **Interactive bootstrapping**: Collaborative refreshing of ciphertexts
* **Proxy Re-Encryption**: Secure delegation of decryption rights

### Performance Optimization

OpenFHE includes multiple optimization options:

* Hardware acceleration through the Hardware Abstraction Layer
* Parallel execution using OpenMP
* Compiler optimizations via build configuration

Sources: [docs/static_docs/Best_Performance.md L1-L67](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/static_docs/Best_Performance.md#L1-L67)

 [README.md L17-L19](https://github.com/openfheorg/openfhe-development/blob/6bcca756/README.md#L17-L19)

## Development and Extensions

OpenFHE is an open-source project with active community development. It provides:

* Comprehensive examples for all supported schemes
* Detailed documentation and API references
* Serialization support for all major components
* Extension points for implementing new schemes and optimizations

Sources: [docs/sphinx_rsts/misc/contributors.rst L1-L109](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/misc/contributors.rst#L1-L109)