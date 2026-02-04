# Randomness and Distributions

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

## Purpose and Scope

This document describes the randomness generation and distribution sampling systems used throughout the OpenFHE library. The security of Ring Learning With Errors (RLWE), which forms the foundation of all cryptographic capabilities in OpenFHE, critically depends on the quality of random number generation for creating uniform, ternary, and Gaussian distributions. This page explains the architecture of the Pseudorandom Number Generator (PRNG) system, how it's implemented, and how it interacts with various distribution generators.

## Overview of the Randomness System

OpenFHE's randomness infrastructure consists of two main components: the PRNG engine that provides the base randomness, and distribution generators that transform this randomness into specific probability distributions required by lattice-based cryptography algorithms.

```mermaid
flowchart TD

subgraph Randomness_System_Architecture ["Randomness System Architecture"]
end

PRNG["PRNG Abstract Class"]
Blake2["Blake2Engine (Default Implementation)"]
ExtPRNG["External PRNG (Optional)"]
DistGen["PseudoRandomNumberGenerator"]
Uniform["Uniform Distribution"]
Ternary["Ternary Distribution"]
Gaussian["Gaussian Distribution"]
Crypto["Cryptographic Operations"]

    PRNG --> Blake2
    PRNG --> ExtPRNG
    Blake2 --> DistGen
    ExtPRNG --> DistGen
    DistGen --> Uniform
    DistGen --> Ternary
    DistGen --> Gaussian
    Uniform --> Crypto
    Ternary --> Crypto
    Gaussian --> Crypto
```

Sources: [src/core/include/utils/prng/prng.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/prng/prng.h)

 [src/core/include/utils/prng/blake2engine.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/prng/blake2engine.h)

 [src/core/include/math/distributiongenerator.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/math/distributiongenerator.h)

## PRNG System Architecture

The PRNG system in OpenFHE follows a modular design that allows for flexibility and extensibility while maintaining high security standards.

### PRNG Base Class

The PRNG system is built around an abstract base class that defines the interface for all PRNG implementations:

```mermaid
classDiagram
    class PRNG {
        +result_type: uint32_t
        +static min() : : result_type
        +static max() : : result_type
        +virtual operator()() : : result_type
        +virtual ~PRNG()
    }
    class Blake2Engine {
        +MAX_SEED_GENS: enum
        +PRNG_BUFFER_SIZE: enum
        +blake2_seed_array_t: type
        -m_buffer: array
        -m_bufferIndex: size_t
        -m_seed: blake2_seed_array_t
        -m_counter: uint64_t
        +Blake2Engine(seed, counter)
        +operator()() : : result_type
        -Generate() : : void
    }
    class ExternalPRNG {
        +constructor(parameters)
        +operator()() : : result_type
    }
    PRNG -- Blake2Engine : implements
    PRNG -- ExternalPRNG : implements
```

Sources: [src/core/include/utils/prng/prng.h L47-L84](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/prng/prng.h#L47-L84)

 [src/core/include/utils/prng/blake2engine.h L36-L114](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/prng/blake2engine.h#L36-L114)

The PRNG abstract class defines:

* A standard result type (`uint32_t`) compatible with C++11 distribution classes
* Static methods for minimum and maximum output values
* A pure virtual operator() that derived implementations must provide
* A virtual destructor for proper cleanup

### Default Blake2 Implementation

By default, OpenFHE uses a PRNG implementation based on the Blake2b cryptographic hash function. This implementation:

1. Generates a seed array using a combination of:

* System time with nanosecond precision
* Thread ID hash
* Memory address randomness
* External entropy from `std::random_device`
2. Uses a buffering strategy to improve performance by generating multiple random values at once and serving them one at a time.

```mermaid
sequenceDiagram
  participant App
  participant PG
  participant BE
  participant Hash

  App->PG: GetPRNG()
  PG->BE: createEngineInstance()
  BE->Hash: Blake2SeedGenerator()
  PG->App: Generate seed array
  App->BE: Return PRNG reference
  BE->Hash: operator()
  Hash->BE: Generate()
  BE->App: Fill buffer with random values
```

Sources: [src/core/lib/utils/prng/blake2engine.cpp L41-L157](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/utils/prng/blake2engine.cpp#L41-L157)

 [src/core/include/utils/prng/blake2engine.h L49-L101](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/prng/blake2engine.h#L49-L101)

## PseudoRandomNumberGenerator Class

The `PseudoRandomNumberGenerator` class serves as the central access point to the PRNG functionality throughout OpenFHE. It manages PRNG engine initialization and provides thread-safe access to PRNG instances.

```mermaid
classDiagram
    class PseudoRandomNumberGenerator {
        -static m_prng: std::shared_ptr
        -static genPRNGEngine: GenPRNGEngineFuncPtr
        +static InitPRNGEngine(libPath) : : void
        +static GetPRNG() : : PRNG&
    }
    class PRNG {
        +operator()() : : result_type
    }
    PseudoRandomNumberGenerator --> PRNG : uses
```

Sources: [src/core/include/math/distributiongenerator.h L47-L83](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/math/distributiongenerator.h#L47-L83)

 [src/core/lib/math/distributiongenerator.cpp L37-L112](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/math/distributiongenerator.cpp#L37-L112)

Key features of the `PseudoRandomNumberGenerator` class include:

1. **Thread safety**: The PRNG engine is either made thread-local or protected with OpenMP critical sections depending on the build configuration.
2. **Lazy initialization**: The PRNG engine is created only when first needed.
3. **Extensibility**: Support for loading external PRNG implementations through dynamic libraries.

## Distribution Generation

While the PRNG provides uniformly distributed random numbers, cryptographic applications often require specific probability distributions like Gaussian or ternary. OpenFHE uses standard C++11 distribution classes in conjunction with its PRNG system for this purpose.

The typical pattern for generating random values with a specific distribution is:

```mermaid
flowchart TD

A["Application Code"]
B["PseudoRandomNumberGenerator::GetPRNG()"]
C["std::distribution"]
D["distribution(PRNG)"]

    A --> B
    B --> C
    C --> D
    D --> A
```

Sources: [src/core/unittest/UnitTestTransform.cpp L284-L286](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/unittest/UnitTestTransform.cpp#L284-L286)

For example, to generate uniform random integers between 0 and 100:

```
std::uniform_int_distribution<> dis(0, 100);
auto randomValue = dis(PseudoRandomNumberGenerator::GetPRNG());
```

## Security Considerations

### Secure Memory Management

OpenFHE implements secure memory handling to prevent sensitive information like PRNG seeds from remaining in memory after use:

1. The `secure_memset()` function is designed to clear memory in a way that prevents compiler optimization from removing the clearing operation.
2. PRNG implementations like Blake2Engine use this function to clear seeds and other sensitive data in their destructors.

Sources: [src/core/include/utils/memory.h L84-L88](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/memory.h#L84-L88)

 [src/core/lib/utils/memory.cpp L35-L39](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/utils/memory.cpp#L35-L39)

 [src/core/lib/utils/prng/blake2engine.cpp L42-L46](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/utils/prng/blake2engine.cpp#L42-L46)

### Entropy Sources

To ensure high-quality randomness, OpenFHE combines multiple entropy sources when generating PRNG seeds:

1. **High-resolution clock**: Provides time-based entropy with nanosecond precision
2. **Thread ID**: Adds entropy based on the current thread identifier
3. **Memory address randomness**: Uses the address of a dynamically allocated object
4. **Hardware entropy**: Attempts to use `std::random_device` which typically accesses OS/hardware entropy sources

This multiple-source approach ensures that even if one entropy source is weak or predictable, the overall seed quality remains high.

Sources: [src/core/lib/utils/prng/blake2engine.cpp L67-L143](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/utils/prng/blake2engine.cpp#L67-L143)

## External PRNG Integration

OpenFHE allows users to integrate their own PRNG implementations via dynamically loaded libraries. This feature is particularly useful for applications requiring specific security certifications or custom randomness sources.

```mermaid
flowchart TD

subgraph External_PRNG_Integration ["External PRNG Integration"]
end

App["OpenFHE Application"]
Init["PseudoRandomNumberGenerator::InitPRNGEngine(libPath)"]
DL["Dynamic Library Loader"]
ExtLib["External PRNG Library"]
Create["createEngineInstance()"]
PRNG["PRNG Instance"]

    App --> Init
    Init --> DL
    DL --> ExtLib
    Init --> Create
    Create --> PRNG
    PRNG --> App
```

Sources: [src/core/lib/math/distributiongenerator.cpp L55-L91](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/math/distributiongenerator.cpp#L55-L91)

 [src/core/examples/external-prng.cpp L40-L71](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/examples/external-prng.cpp#L40-L71)

To implement a custom PRNG engine:

1. Create a class derived from the PRNG abstract base class
2. Implement the required constructor and `operator()` method
3. Export a C function named `createEngineInstance()` that returns a dynamically allocated object of your PRNG class
4. Compile as a shared library
5. Initialize OpenFHE to use your PRNG by calling `PseudoRandomNumberGenerator::InitPRNGEngine()` with the path to your library

## Thread Safety and Performance

The PRNG system in OpenFHE is designed to work efficiently in multithreaded environments:

```mermaid
flowchart TD

subgraph Thread_Safety_Mechanisms ["Thread Safety Mechanisms"]
end

subgraph Single_Thread ["Single Thread"]
end

subgraph OpenMP_Enabled ["OpenMP Enabled"]
end

ThreadLocal["Thread-local PRNG instance"]
Config["Build Configuration"]
OpenMP["OpenMP?"]
ThreadPrivate["Thread-private PRNG instances"]
Performance["High-performance for parallel operations"]
Consistent["Consistent behavior for sequential operations"]
Critical["Critical sections for initialization"]

    Config --> OpenMP
    OpenMP --> ThreadPrivate
    OpenMP --> ThreadLocal
    ThreadPrivate --> Performance
    ThreadLocal --> Consistent
```

Sources: [src/core/include/math/distributiongenerator.h L73-L80](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/math/distributiongenerator.h#L73-L80)

 [src/core/lib/math/distributiongenerator.cpp L96-L107](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/math/distributiongenerator.cpp#L96-L107)

Key aspects of the thread safety design:

1. In OpenMP builds, each thread gets its own PRNG instance to avoid contention
2. Critical sections are used only during initialization to prevent race conditions
3. For fixed-seed debugging, thread-local PRNGs can be replaced with a shared PRNG

## Relevance to Cryptographic Security

The quality of random number generation is critical to the security of lattice-based cryptography. Random samples are used in key generation, encryption, and other cryptographic operations:

```mermaid
flowchart TD

PRNG["PRNG System"]
Uniform["Uniform Distribution"]
Ternary["Ternary Distribution"]
Gaussian["Gaussian Distribution"]
KeyGen["Key Generation"]
Encrypt["Encryption"]
KeyPair["Private/Public Keys"]
Ciphertext["Secure Ciphertext"]

    PRNG --> Uniform
    PRNG --> Ternary
    PRNG --> Gaussian
    Uniform --> KeyGen
    Ternary --> KeyGen
    Gaussian --> KeyGen
    Uniform --> Encrypt
    Ternary --> Encrypt
    Gaussian --> Encrypt
    KeyGen --> KeyPair
    Encrypt --> Ciphertext
```

The randomness and distribution sampling in OpenFHE directly impacts:

1. **Error Sampling**: The security of RLWE schemes relies on adding noise from specific distributions
2. **Key Generation**: Random values are used to generate secure keys
3. **Encryption**: Randomization during encryption prevents deterministic attacks

Without high-quality randomness, these operations would become vulnerable to cryptanalysis.

## Conclusion

The randomness and distribution system in OpenFHE provides a secure foundation for cryptographic operations through:

1. A modular PRNG architecture with Blake2 as the default implementation
2. Support for external PRNG implementations
3. Thread-safe design for high-performance parallel execution
4. Multiple entropy sources for high-quality seed generation
5. Secure memory management practices
6. Standard distribution interfaces for various probability distributions

Understanding this system is crucial for ensuring the security and performance of applications built on OpenFHE, especially when customizing or extending its functionality.