# Library Structure

> **Relevant source files**
> * [CMakeLists.txt](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt)
> * [README.md](https://github.com/openfheorg/openfhe-development/blob/6bcca756/README.md)
> * [benchmark/src/fft-ckks-encoding.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/benchmark/src/fft-ckks-encoding.cpp)
> * [docs/sphinx_rsts/misc/contributors.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/misc/contributors.rst)
> * [docs/sphinx_rsts/misc/publications.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/misc/publications.rst)
> * [docs/static_docs/Best_Performance.md](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/static_docs/Best_Performance.md)
> * [docs/static_docs/Release_Notes.md](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/static_docs/Release_Notes.md)
> * [src/core/include/lattice/stdlatticeparms.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/stdlatticeparms.h)
> * [src/core/lib/lattice/stdlatticeparms.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/lattice/stdlatticeparms.cpp)
> * [src/core/lib/math/dftransform.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/math/dftransform.cpp)
> * [src/pke/include/constants.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/constants.h)
> * [src/pke/include/scheme/scheme-swch-params.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/scheme-swch-params.h)
> * [src/pke/lib/constants-impl.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/constants-impl.cpp)

This document provides an overview of the OpenFHE library's structure, explaining its main components and their relationships. This guide helps developers understand how the library is organized, where to find specific functionality, and how different parts interact.

## Overview of OpenFHE Structure

OpenFHE is organized into three main modules, each addressing different aspects of homomorphic encryption:

```mermaid
flowchart TD

subgraph OpenFHE_Library ["OpenFHE Library"]
end

Core["Core Module"]
PKE["Public Key Encryption (PKE) Module"]
BinFHE["Binary FHE Module"]

    Core --> PKE
    Core --> BinFHE
    PKE --> BinFHE
```

Sources: [CMakeLists.txt L667-L669](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L667-L669)

### Module Organization

```mermaid
flowchart TD

subgraph srcbinfhe ["src/binfhe"]
end

subgraph srcpke ["src/pke"]
end

subgraph srccore ["src/core"]
end

CoreMath["Math Layer (lattice operations, transforms)"]
CoreUtils["Utilities (memory, serialization, PRNG)"]
CoreHAL["Hardware Abstraction Layer"]
PKESchemes["Encryption Schemes (BGV, BFV, CKKS)"]
PKESHE["Somewhat Homomorphic Encryption"]
PKEFHE["Fully Homomorphic Encryption"]
PKEPRE["Proxy Re-Encryption"]
PKEMulti["Multiparty Computation"]
PKESwitch["Scheme Switching"]
PKEContext["CryptoContext (main interface)"]
BinContext["BinFHEContext (main interface)"]
BinGates["Boolean Gates"]
BinBootstrap["FHEW/TFHE Bootstrapping"]

    CoreMath --> PKESchemes
    CoreMath --> BinBootstrap
    CoreUtils --> PKEContext
    CoreUtils --> BinContext
    CoreHAL --> PKESchemes
    CoreHAL --> BinBootstrap
    PKEContext --> PKESchemes
    PKESchemes --> PKESHE
    PKESHE --> PKEFHE
    PKEContext --> PKEPRE
    PKEContext --> PKEMulti
    PKEContext --> PKESwitch
    BinContext --> BinGates
    BinContext --> BinBootstrap
    PKESwitch --> BinContext
```

Sources: [CMakeLists.txt L667-L669](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L667-L669)

## Core Module

The Core module provides the fundamental mathematical structures and utilities necessary for implementing lattice-based cryptography.

### Key Components of Core Module

```mermaid
classDiagram
    class Math {
        +Number Theoretic Transforms
        +Lattice Operations
        +Distributions
        +DCRTPoly(Double-CRT Polynomials)
    }
    class Utils {
        +Memory Management
        +Serialization
        +Pseudo-Random Number Generation
        +Exception Handling
    }
    class HAL {
        +Hardware Abstraction Layer
        +Platform-specific Optimizations
    }
    class StdLatticeParm {
        +SecurityLevel
        +DistributionType
        +FindMaxQ()
        +FindRingDim()
    }
    class DiscreteFourierTransform {
        +FFTSpecial()
        +FFTSpecialInv()
        +BitReverse()
    }
    Math -- StdLatticeParm
    Math -- DiscreteFourierTransform
```

Sources: [src/core/lib/lattice/stdlatticeparms.cpp L46-L264](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/lattice/stdlatticeparms.cpp#L46-L264)

 [src/core/lib/math/dftransform.cpp L36-L284](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/math/dftransform.cpp#L36-L284)

### Standard Lattice Parameters

The Core module defines standard lattice parameters through the `StdLatticeParm` class, which provides secure parameter sets for different security levels and distribution types.

| Distribution Type | Security Levels |
| --- | --- |
| HEStd_uniform | HEStd_128_classic, HEStd_192_classic, HEStd_256_classic, etc. |
| HEStd_error | HEStd_128_quantum, HEStd_192_quantum, HEStd_256_quantum, etc. |
| HEStd_ternary | (All security levels) |

Sources: [src/core/include/lattice/stdlatticeparms.h L62-L76](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/stdlatticeparms.h#L62-L76)

## PKE Module (Public Key Encryption)

The PKE module implements various homomorphic encryption schemes with a unified interface through the `CryptoContext` class.

### Key Components of PKE Module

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
    class SchemeBase {
        «abstract»
        +KeyGen()
        +Encrypt()
        +Decrypt()
    }
    class BGVScheme {
        +BGV-specific operations
    }
    class BFVScheme {
        +BFV-specific operations
    }
    class CKKSScheme {
        +CKKS-specific operations
    }
    class ParameterGeneration {
        +CCParams
        +GenCryptoContext()
    }
    class Constants {
        +KeySwitchTechnique
        +EncryptionTechnique
        +ScalingTechnique
        +MultiplicationTechnique
    }
    CryptoContext --> SchemeBase
    SchemeBase -- BGVScheme
    SchemeBase -- BFVScheme
    SchemeBase -- CKKSScheme
    ParameterGeneration --> CryptoContext
    Constants --> ParameterGeneration
```

Sources: [src/pke/include/constants.h L43-L87](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/constants.h#L43-L87)

 [src/pke/lib/constants-impl.cpp L38-L481](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/constants-impl.cpp#L38-L481)

### PKE Scheme Hierarchy

The PKE module implements a hierarchical structure for encryption schemes:

```mermaid
flowchart TD

BaseScheme["Base Scheme (Abstract)"]
BaseRNS["Base RNS (Abstract)"]
BFVRNS["BFV RNS"]
BGVRNS["BGV RNS"]
CKKRNS["CKKS RNS"]
BFV_SHE["BFV Leveled SHE"]
BFV_PRE["BFV PRE"]
BFV_Multi["BFV Multiparty"]
BGV_SHE["BGV Leveled SHE"]
BGV_FHE["BGV FHE (Bootstrap)"]
BGV_PRE["BGV PRE"]
BGV_Multi["BGV Multiparty"]
CKKS_SHE["CKKS Leveled SHE"]
CKKS_FHE["CKKS FHE (Bootstrap)"]
CKKS_PRE["CKKS PRE"]
CKKS_Multi["CKKS Multiparty"]

    BaseScheme --> BaseRNS
    BaseRNS --> BFVRNS
    BaseRNS --> BGVRNS
    BaseRNS --> CKKRNS
```

Sources: [src/pke/include/constants.h L43-L87](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/constants.h#L43-L87)

 [src/pke/lib/constants-impl.cpp L38-L481](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/constants-impl.cpp#L38-L481)

### Constants and Enumerated Types

The PKE module defines various enumerated types for configuring the encryption schemes:

| Enumeration Type | Options | Purpose |
| --- | --- | --- |
| PKESchemeFeature | PKE, KEYSWITCH, PRE, LEVELEDSHE, ADVANCEDSHE, etc. | Features to enable in CryptoContext |
| ScalingTechnique | FIXEDMANUAL, FIXEDAUTO, FLEXIBLEAUTO, etc. | Rescaling methods for CKKS |
| KeySwitchTechnique | BV, HYBRID | Key switching algorithms |
| MultiplicationTechnique | BEHZ, HPS, HPSPOVERQ, HPSPOVERQLEVELED | Ciphertext multiplication methods |
| EncryptionTechnique | STANDARD, EXTENDED | Encryption algorithm variants |

Sources: [src/pke/include/constants.h L43-L87](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/constants.h#L43-L87)

 [src/pke/lib/constants-impl.cpp L38-L481](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/constants-impl.cpp#L38-L481)

## BinFHE Module (Binary FHE)

The BinFHE module implements homomorphic encryption optimized for boolean circuit evaluation with the `BinFHEContext` class as its main interface.

### Key Components of BinFHE Module

```mermaid
classDiagram
    class BinFHEContext {
        +GenerateBinFHEContext()
        +KeyGen()
        +BTKeyGen()
        +Encrypt()
        +Decrypt()
        +EvalBinGate()
        +EvalNOT()
        +EvalFunc()
    }
    class BootstrapMethod {
        +LMKCDEY
        +AP(DM/FHEW)
        +GINX(CGGI/TFHE)
    }
    class BooleanGates {
        +AND, OR, NAND, NOR
        +XOR, XNOR
        +MAJORITY
    }
    BinFHEContext --> BootstrapMethod
    BinFHEContext --> BooleanGates
```

Sources: [README.md L1-L147](https://github.com/openfheorg/openfhe-development/blob/6bcca756/README.md#L1-L147)

## Cross-Module Interactions

### Scheme Switching

OpenFHE supports switching between encryption schemes, particularly between CKKS and FHEW/TFHE:

```mermaid
flowchart TD

subgraph Applications ["Applications"]
end

CKKS["CKKS Scheme (Real Numbers)"]
SchemeSwitch["Scheme Switching"]
FHEW["FHEW/TFHE (Boolean Operations)"]
Comparison["Comparison Operations"]
ArgMin["ArgMin Evaluation"]
NonSmooth["Non-Smooth Functions"]

    CKKS --> SchemeSwitch
    SchemeSwitch --> FHEW
    SchemeSwitch --> Comparison
    SchemeSwitch --> ArgMin
    SchemeSwitch --> NonSmooth
```

Sources: [src/pke/include/scheme/scheme-swch-params.h L31-L233](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/scheme-swch-params.h#L31-L233)

The `SchSwchParams` class manages parameters for scheme switching operations, supporting various configurations:

| Parameter | Purpose |
| --- | --- |
| securityLevelCKKS | Security level for CKKS context |
| securityLevelFHEW | Security level for FHEW context |
| numSlotsCKKS | Number of slots in CKKS encryption |
| numValues | Number of values to switch |
| computeArgmin | Configure for argmin computation |
| arbitraryFunctionEvaluation | Enable arbitrary function evaluation |

Sources: [src/pke/include/scheme/scheme-swch-params.h L31-L233](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/scheme-swch-params.h#L31-L233)

## Build System and Configuration

OpenFHE uses CMake as its build system with multiple configuration options:

### Main Build Options

| Option | Default | Purpose |
| --- | --- | --- |
| BUILD_SHARED | ON | Build shared libraries |
| BUILD_STATIC | OFF | Build static libraries |
| WITH_BE2 | OFF | Include Math Backend 2 |
| WITH_BE4 | OFF | Include Math Backend 4 |
| WITH_NTL | OFF | Include Math Backend 6 and NTL |
| WITH_OPENMP | ON | Enable OpenMP for multithreading |
| WITH_NATIVEOPT | OFF | Enable machine-specific optimizations |
| NATIVE_SIZE | 64 | Native integer size (32 or 64 bits) |

Sources: [CMakeLists.txt L62-L109](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L62-L109)

```mermaid
flowchart TD

subgraph Build_Configuration ["Build Configuration"]
end

subgraph Math_Backends ["Math Backends"]
end

subgraph Library_Types ["Library Types"]
end

subgraph Components ["Components"]
end

CORE["Core Library"]
PKE["PKE Library"]
BINFHE["BinFHE Library"]
TESTS["Unit Tests"]
EXAMPLES["Examples"]
BENCHMARKS["Benchmarks"]
CMAKE["CMake Build System"]
SHARED["Shared Libraries"]
STATIC["Static Libraries"]
BE2["Backend 2"]
BE4["Backend 4 (Default)"]
BE6["Backend 6 (with NTL)"]

    CMAKE --> SHARED
    CMAKE --> STATIC
    CMAKE --> BE2
    CMAKE --> BE4
    CMAKE --> BE6
    CORE --> PKE
    CORE --> BINFHE
    PKE --> TESTS
    BINFHE --> TESTS
    PKE --> EXAMPLES
    BINFHE --> EXAMPLES
    PKE --> BENCHMARKS
    BINFHE --> BENCHMARKS
```

Sources: [CMakeLists.txt L667-L669](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L667-L669)

 [CMakeLists.txt L26-L109](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L26-L109)

### Hardware Optimization

OpenFHE supports hardware-specific optimizations that can significantly improve performance:

* Native optimizations can be enabled with `WITH_NATIVEOPT=ON`
* For BinFHE (FHEW/TFHE) operations, setting `NATIVE_SIZE=32` can improve performance
* OpenMP parallelization can be configured with `WITH_OPENMP`
* Specialized hardware backends are supported (e.g., Intel HEXL for AVX-512)

Sources: [docs/static_docs/Best_Performance.md L1-L67](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/static_docs/Best_Performance.md#L1-L67)

## Version Information

The current OpenFHE version is 1.2.4, defined in [CMakeLists.txt L28-L31](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L28-L31)

Sources: [CMakeLists.txt L28-L31](https://github.com/openfheorg/openfhe-development/blob/6bcca756/CMakeLists.txt#L28-L31)

 [docs/static_docs/Release_Notes.md L1-L14](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/static_docs/Release_Notes.md#L1-L14)