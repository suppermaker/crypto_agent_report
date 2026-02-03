# Core Components

> **Relevant source files**
> * [docs/sphinx_rsts/modules/core/utils/prng.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/core/utils/prng.rst)
> * [src/core/examples/external-prng.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/examples/external-prng.cpp)
> * [src/core/include/math/distributiongenerator.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/math/distributiongenerator.h)
> * [src/core/include/utils/memory.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/memory.h)
> * [src/core/include/utils/prng/blake2engine.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/prng/blake2engine.h)
> * [src/core/include/utils/prng/prng.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/prng/prng.h)
> * [src/core/lib/math/distributiongenerator.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/math/distributiongenerator.cpp)
> * [src/core/lib/utils/memory.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/utils/memory.cpp)
> * [src/core/lib/utils/prng/blake2engine.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/utils/prng/blake2engine.cpp)
> * [src/core/unittest/UnitTestTransform.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/unittest/UnitTestTransform.cpp)
> * [src/pke/include/cryptocontext.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/cryptocontext.h)
> * [src/pke/include/encoding/plaintextfactory.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/encoding/plaintextfactory.h)
> * [src/pke/include/schemebase/base-advancedshe.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-advancedshe.h)
> * [src/pke/include/schemebase/base-scheme.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-scheme.h)
> * [src/pke/lib/cryptocontext.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/cryptocontext.cpp)
> * [src/pke/lib/schemebase/base-advancedshe.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemebase/base-advancedshe.cpp)
> * [src/pke/lib/schemebase/base-scheme.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/schemebase/base-scheme.cpp)

The Core Components section provides an overview of the fundamental building blocks that make up the OpenFHE library. These components form the foundation upon which the various homomorphic encryption schemes (BGV, BFV, CKKS, and FHEW/TFHE) are built. This page covers the essential structures, interfaces, and utilities that underpin the library's functionality, focusing on the components that are common across all encryption schemes.

For information about specific encryption schemes implemented in OpenFHE, see [Encryption Schemes](/openfheorg/openfhe-development/3-encryption-schemes). For advanced features like bootstrapping, proxy re-encryption, and multiparty computation, see [Advanced Features](/openfheorg/openfhe-development/4-advanced-features).

## High-Level Component Architecture

The following diagram illustrates the high-level architecture of the core components in OpenFHE and their relationships.

```mermaid
flowchart TD

subgraph Utility_Layer ["Utility Layer"]
end

subgraph Scheme_Layer ["Scheme Layer"]
end

subgraph CryptoContext_Layer ["CryptoContext Layer"]
end

CryptoContextImpl["CryptoContextImpl"]
CCFactory["CryptoContextFactory"]
SchemeBase["SchemeBase"]
SchemeInterface["Scheme Interface Components"]
PKEBase["PKEBase"]
KeySwitchBase["KeySwitchBase"]
LeveledSHEBase["LeveledSHEBase"]
AdvancedSHEBase["AdvancedSHEBase"]
ParamsGenBase["ParamGenBase"]
PREBase["PREBase"]
MultipartyBase["MultipartyBase"]
FHEBase["FHEBase"]
MemUtils["Memory Utilities"]
PRNG["Pseudorandom Number Generator"]
DistGen["Distribution Generator"]

    SchemeInterface --> PKEBase
    SchemeInterface --> KeySwitchBase
    SchemeInterface --> LeveledSHEBase
    SchemeInterface --> AdvancedSHEBase
    SchemeInterface --> ParamsGenBase
    SchemeInterface --> PREBase
    SchemeInterface --> MultipartyBase
    SchemeInterface --> FHEBase
    CryptoContextImpl --> SchemeBase
    SchemeBase --> SchemeInterface
    SchemeBase --> DistGen
    DistGen --> PRNG
    CryptoContextImpl --> MemUtils
    CCFactory --> CryptoContextImpl
```

Sources: [src/pke/include/cryptocontext.h L73-L587](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/cryptocontext.h#L73-L587)

(Detailed structure of CryptoContextImpl), [src/pke/include/schemebase/base-scheme.h L73-L304](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-scheme.h#L73-L304)

(SchemeBase implementation), [src/core/include/math/distributiongenerator.h L47-L87](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/math/distributiongenerator.h#L47-L87)

(PRNG structure)

## CryptoContext

The `CryptoContext` is the primary interface through which users interact with the OpenFHE library. It provides a unified way to access cryptographic operations regardless of the underlying encryption scheme.

```mermaid
classDiagram
    class CryptoContextImpl {
        -params: CryptoParametersBase<element></element>
        -scheme: SchemeBase<element></element>
        -m_schemeId: SCHEME
        +KeyGen() : KeyPair<element></element>
        +Encrypt() : Ciphertext<element></element>
        +Decrypt() : DecryptResult
        +EvalAdd() : Ciphertext<element></element>
        +EvalMult() : Ciphertext<element></element>
        +EvalMultKeyGen() : EvalKey<element></element>
        +EvalAtIndexKeyGen() : map>
        +EvalSum() : Ciphertext<element></element>
        +SerializeEvalKey() : bool
        +DeserializeEvalKey() : bool
    }
    class CryptoParameters {
        +GetElementParams() : Params
        +GetEncodingParams() : EncodingParams
    }
    class SchemeBase {
        +Enable(feature)
        +KeyGen() : KeyPair<element></element>
        +Encrypt() : Ciphertext<element></element>
        +Decrypt() : DecryptResult
        +EvalAdd() : Ciphertext<element></element>
        +EvalMult() : Ciphertext<element></element>
    }
    CryptoContextImpl --> SchemeBase : uses
    CryptoContextImpl --> CryptoParameters : contains
```

The `CryptoContextImpl<Element>` class is the main implementation of the CryptoContext interface. It encapsulates:

* **Cryptographic Parameters**: Configuration settings for the encryption scheme
* **Scheme Implementation**: Reference to the specific scheme implementation (BGV, BFV, CKKS, etc.)
* **Key Management**: Storage and management of evaluation keys for homomorphic operations
* **Serialization**: Functions for saving and loading cryptographic objects

Key functions of the `CryptoContextImpl` include:

* `KeyGen()`: Generates key pairs for encryption/decryption
* `Encrypt()/Decrypt()`: Performs encryption and decryption operations
* `EvalAdd()/EvalMult()`: Performs homomorphic addition and multiplication
* `EvalMultKeyGen()/EvalAtIndexKeyGen()`: Generates special keys for evaluation operations

The CryptoContext also includes static maps for managing evaluation keys:

* `s_evalMultKeyMap`: Stores multiplication evaluation keys
* `s_evalAutomorphismKeyMap`: Stores automorphism evaluation keys

Sources: [src/pke/include/cryptocontext.h L73-L144](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/cryptocontext.h#L73-L144)

(CryptoContextImpl class definition), [src/pke/lib/cryptocontext.cpp L44-L52](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/cryptocontext.cpp#L44-L52)

(Static member initialization), [src/pke/lib/cryptocontext.cpp L70-L202](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/cryptocontext.cpp#L70-L202)

(Key management implementation)

## SchemeBase and Feature Enablement

The `SchemeBase<Element>` class serves as the foundation for all encryption scheme implementations in OpenFHE. It provides a modular architecture where different cryptographic capabilities can be enabled as needed.

```mermaid
flowchart TD

subgraph Feature_Interfaces ["Feature Interfaces"]
end

subgraph Feature_Flags ["Feature Flags"]
end

PKE_FLAG["PKE"]
KEYSWITCH_FLAG["KEYSWITCH"]
LEVELEDSHE_FLAG["LEVELEDSHE"]
ADVANCEDSHE_FLAG["ADVANCEDSHE"]
PRE_FLAG["PRE"]
MULTIPARTY_FLAG["MULTIPARTY"]
FHE_FLAG["FHE"]
SCHEMESWITCH_FLAG["SCHEMESWITCH"]
SchemeBase["SchemeBase"]
PKE["PKEBase"]
KeySwitch["KeySwitchBase"]
LeveledSHE["LeveledSHEBase"]
AdvancedSHE["AdvancedSHEBase"]
PRE["PREBase"]
Multiparty["MultipartyBase"]
FHE["FHEBase"]
SchemeSwitch["SchemeSwitchingBase"]
ParamsGen["ParameterGenerationBase"]
Feature_Flags["Feature_Flags"]

    SchemeBase --> PKE
    SchemeBase --> KeySwitch
    SchemeBase --> LeveledSHE
    SchemeBase --> AdvancedSHE
    SchemeBase --> PRE
    SchemeBase --> Multiparty
    SchemeBase --> FHE
    SchemeBase --> SchemeSwitch
    SchemeBase --> ParamsGen
```

The SchemeBase implements a feature enablement system that allows selective activation of cryptographic capabilities:

* **Basic PKE**: Public-key encryption/decryption operations
* **Key Switching**: Techniques for transforming ciphertexts encrypted under one key to another
* **Leveled SHE**: Homomorphic operations with limited multiplication depth
* **Advanced SHE**: Complex operations like rotations, permutations, and sums
* **PRE**: Proxy re-encryption capabilities
* **Multiparty**: Distributed key generation and operations
* **FHE**: Full homomorphic encryption with bootstrapping
* **Scheme Switching**: Conversion between different encryption schemes

Each feature corresponds to a specific base class that implements its functionality. When a feature is enabled, SchemeBase instantiates the corresponding component and delegates operations to it.

Sources: [src/pke/include/schemebase/base-scheme.h L73-L187](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-scheme.h#L73-L187)

(SchemeBase definition), [src/pke/include/schemebase/base-advancedshe.h L60-L358](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-advancedshe.h#L60-L358)

(AdvancedSHEBase definition)

## Pseudorandom Number Generator (PRNG)

A critical component of OpenFHE's security is its PRNG system, which provides the randomness required for key generation, encryption, and noise sampling.

```mermaid
classDiagram
    class PRNG {
        «abstract»
        +result_type: uint32_t
        +min() : result_type
        +max() : result_type
        +operator()() : result_type
    }
    class PseudoRandomNumberGenerator {
        -m_prng: std::shared_ptr
        -genPRNGEngine: GenPRNGEngineFuncPtr
        +InitPRNGEngine(libPath) : void
        +GetPRNG() : PRNG&
    }
    class Blake2Engine {
        -m_buffer: array
        -m_bufferIndex: size_t
        -m_seed: blake2_seed_array_t
        -m_counter: uint64_t
        +operator()() : result_type
        -Generate() : void
    }
    class DistributionGenerator {
        +GenerateVector() : Vector
        +GenerateInteger() : Integer
    }
    PRNG -- Blake2Engine : manages
    PseudoRandomNumberGenerator --> PRNG : uses
    DistributionGenerator --> PseudoRandomNumberGenerator
```

The PRNG system consists of:

* **PRNG Abstract Class**: Defines the interface for random number generators
* **PseudoRandomNumberGenerator**: Manages PRNG instances and provides thread-safe access
* **Blake2Engine**: The default PRNG implementation based on the BLAKE2 cryptographic hash function
* **External PRNG Support**: Allows using custom PRNG implementations via shared libraries

The PRNG system supports:

* Thread-safety with thread-local storage when using OpenMP
* Switchable PRNG implementations at runtime
* Security through proper seed generation and secure memory management

Distribution generators built on top of the PRNG provide sampling from various probability distributions used in lattice cryptography, such as:

* Uniform distributions
* Gaussian distributions
* Ternary distributions

Sources: [src/core/include/math/distributiongenerator.h L47-L87](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/math/distributiongenerator.h#L47-L87)

(PseudoRandomNumberGenerator definition), [src/core/include/utils/prng/prng.h L47-L85](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/prng/prng.h#L47-L85)

(PRNG abstract class), [src/core/include/utils/prng/blake2engine.h L49-L110](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/prng/blake2engine.h#L49-L110)

(Blake2Engine implementation), [src/core/lib/math/distributiongenerator.cpp L46-L112](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/math/distributiongenerator.cpp#L46-L112)

(PRNG initialization)

## Memory Management

OpenFHE implements specialized memory management utilities to ensure secure handling of cryptographic materials.

```mermaid
flowchart TD

subgraph Memory_Utils ["Memory Utils"]
end

SecMem["secure_memset()"]
MakeUnique["make_unique()"]
MoveAppend["MoveAppend()"]
SensitiveMem["Sensitive Memory"]
UniquePtr["std::unique_ptr"]
Vectors["std::vector"]

    SecMem --> SensitiveMem
    MakeUnique --> UniquePtr
    MoveAppend --> Vectors
```

Key memory utilities include:

* **secure_memset()**: A memory clearing function that is never optimized out by the compiler, ensuring sensitive data is properly erased
* **make_unique()**: Template function for creating std::unique_ptr objects, provided for compatibility across different compilers
* **MoveAppend()**: Efficiently transfers elements from one vector to another using move semantics

Proper memory management is especially critical in cryptographic applications to prevent leakage of sensitive data such as private keys and plaintexts.

Sources: [src/core/include/utils/memory.h L47-L92](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/memory.h#L47-L92)

(Memory utilities declaration), [src/core/lib/utils/memory.cpp L35-L41](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/utils/memory.cpp#L35-L41)

(secure_memset implementation)

## Parameter Generation

The parameter generation system is responsible for creating appropriate cryptographic parameters for different encryption schemes based on desired security levels and functionality requirements.

```mermaid
flowchart TD

subgraph Parameter_Settings ["Parameter Settings"]
end

CCParams["CCParams"]
GenCryptoContext["GenCryptoContext()"]
Security["Security Parameters:- SecurityLevel- RingDimension- DistributionParameter"]
Technique["Technique Selection:- KeySwitchTechnique- ScalingTechnique- EncryptionTechnique- MultiplicationTechnique"]
Capabilities["Supported Operations:- MultiplicativeDepth- ScalingModSize- BatchSize- NumLargeDigits"]
ParamGen["ParameterGenerationBase"]
CryptoParams["CryptoParameters"]

    CCParams --> GenCryptoContext
    GenCryptoContext --> CryptoContext
    CCParams --> Security
    CCParams --> Technique
    CCParams --> Capabilities
    ParamGen --> CryptoParams
    Security --> ParamGen
    Technique --> ParamGen
    Capabilities --> ParamGen
    CryptoParams --> CryptoContext
```

The parameter generation process involves:

1. **User Configuration**: Users specify desired security levels, performance parameters, and functionality through a `CCParams` object
2. **Parameter Calculation**: The system calculates appropriate mathematical parameters (moduli sizes, dimensions, etc.)
3. **CryptoParameters Creation**: A CryptoParameters object is created encapsulating all the necessary parameters
4. **CryptoContext Initialization**: The parameters are used to initialize a CryptoContext with the requested capabilities

Each scheme has its own parameter generation logic to ensure parameters are both secure and optimized for the specific scheme's operations.

Sources: [src/pke/include/schemebase/base-scheme.h L197-L222](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-scheme.h#L197-L222)

(Parameter generation methods), [src/pke/include/schemebase/base-parametergeneration.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-parametergeneration.h)

(ParameterGenerationBase class)

## Type System and Element Template

OpenFHE is built on a flexible template-based architecture where most classes are templated on an `Element` type, which represents the underlying mathematical structure used for cryptographic operations.

```mermaid
classDiagram
    class Element {
        «template»
        +Integer
        +Vector
        +Params
        +DugType
        +DggType
        +TugType
    }
    class DCRTPoly {
        +GetParams() : DCRTPolyParams
        +GetValues() : std::vector
        +SwitchFormat() : void
        +GetElementAtIndex() : NativePoly
    }
    class Poly {
        +GetParams() : PolyParams
        +GetValues() : std::vector
        +SwitchFormat() : void
    }
    class NativePoly {
        +GetParams() : NativePolyParams
        +GetValues() : std::vector
        +SwitchFormat() : void
    }
    class CryptoContextImpl {
        «template»
    }
    class SchemeBase {
        «template»
    }
    Element -- DCRTPoly : instance
    Element -- Poly : instance
    Element -- NativePoly : instance
    CryptoContextImpl --> Element : uses
    SchemeBase --> Element : uses
```

The Element template parameter allows:

* **Implementation Flexibility**: Different mathematical representations can be used (Poly, NativePoly, DCRTPoly)
* **Performance Optimization**: Specialized implementations for different use cases
* **Code Reusability**: Algorithms written once work across different element types

The most common Element type used is `DCRTPoly` (Double-CRT Polynomial), which represents polynomials in a double Chinese Remainder Theorem representation for efficient modular arithmetic.

Sources: [src/pke/include/cryptocontext.h L88-L91](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/cryptocontext.h#L88-L91)

(Element template usage), [src/pke/include/schemebase/base-scheme.h L73-L76](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-scheme.h#L73-L76)

(Element-dependent type definitions)

## Summary

The core components of OpenFHE provide the foundation for implementing various homomorphic encryption schemes. They are designed with modularity, extensibility, and security in mind:

* **CryptoContext**: The primary interface for using the library
* **SchemeBase**: Flexible base class for implementing different encryption schemes with a feature enablement system
* **PRNG System**: Secure random number generation for cryptographic operations
* **Memory Management**: Utilities for secure handling of sensitive data
* **Parameter Generation**: System for creating appropriate cryptographic parameters
* **Type System**: Template-based architecture for flexibility and performance

These components work together to provide a comprehensive framework for homomorphic encryption that can be adapted to different security requirements and use cases.

Sources: [src/pke/include/cryptocontext.h L73-L587](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/cryptocontext.h#L73-L587)

(CryptoContextImpl), [src/pke/include/schemebase/base-scheme.h L73-L304](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-scheme.h#L73-L304)

(SchemeBase), [src/core/include/math/distributiongenerator.h L47-L87](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/math/distributiongenerator.h#L47-L87)

(PRNG)