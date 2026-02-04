# DCRTPoly Arithmetic

> **Relevant source files**
> * [benchmark/src/poly-benchmark.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/benchmark/src/poly-benchmark.h)
> * [src/core/include/lattice/hal/dcrtpoly-interface.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/dcrtpoly-interface.h)
> * [src/core/include/lattice/hal/default/dcrtpoly.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/default/dcrtpoly.h)
> * [src/core/include/lattice/ilelement.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/ilelement.h)
> * [src/pke/unittest/utbfvrns/UnitTestBFVrnsCRTOperations.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbfvrns/UnitTestBFVrnsCRTOperations.cpp)
> * [src/pke/unittest/utils/UnitTestCCParams.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utils/UnitTestCCParams.cpp)
> * [src/pke/unittest/utils/UnitTestCCParams.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utils/UnitTestCCParams.h)
> * [src/pke/unittest/utils/UnitTestCryptoContext.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utils/UnitTestCryptoContext.cpp)

## Introduction

DCRTPoly (Double Chinese Remainder Theorem Polynomial) is a fundamental mathematical construct in OpenFHE that enables efficient arithmetic operations on large polynomials used in homomorphic encryption schemes. This page explains the mathematical representation of DCRTPoly and the arithmetic operations it supports.

The DCRTPoly class is designed to represent polynomials in a double-CRT representation, which allows large-modulus polynomials to be represented as multiple smaller-modulus polynomials. This representation is crucial for the efficiency of lattice-based cryptography operations in the OpenFHE library.

Sources:

* [src/core/include/lattice/hal/dcrtpoly-interface.h L56-L67](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/dcrtpoly-interface.h#L56-L67)
* [src/core/include/lattice/hal/default/dcrtpoly.h L32-L34](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/default/dcrtpoly.h#L32-L34)

## DCRTPoly Structure and Representation

DCRTPoly is implemented as a collection of native polynomials (NativePoly), each working with a different modulus. This collection is called a "tower" in the OpenFHE documentation. The primary structure of DCRTPoly can be represented as follows:

```mermaid
classDiagram
    class DCRTPolyImpl {
        -std::shared_ptr<Params> m_params
        -Format m_format
        -std::vector<PolyType> m_vectors
        +GetAllElements()
        +GetElementAtIndex(usint i)
        +SetElementAtIndex(usint i, PolyType element)
    }
    class PolyType {
        +Vector coefficients
        +Format format
        +Operations(+, -, *, etc.)
    }
    class ILDCRTParams {
        +std::vector<std::shared_ptr<ILNativeParams>> params
        +GetParams()
        +GetCyclotomicOrder()
        +GetRingDimension()
        +GetModulus()
    }
    DCRTPolyImpl -- PolyType : contains
    DCRTPolyImpl --> ILDCRTParams : uses
```

### Components of DCRTPoly:

1. **m_params**: Contains parameters like cyclotomic order, moduli, and root of unity for each tower.
2. **m_format**: Indicates whether the polynomial is in coefficient or evaluation form.
3. **m_vectors**: The actual tower of native polynomials, each with its own modulus.

Sources:

* [src/core/include/lattice/hal/default/dcrtpoly.h L394-L397](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/default/dcrtpoly.h#L394-L397)
* [src/core/include/lattice/hal/dcrtpoly-interface.h L85-L95](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/dcrtpoly-interface.h#L85-L95)

### Double-CRT Representation

The double-CRT representation combines two important concepts in lattice cryptography:

1. **Chinese Remainder Theorem (CRT) across moduli**: Rather than working with one large modulus Q, DCRTPoly uses multiple smaller moduli q₁, q₂, ..., qₗ where Q = q₁·q₂·...·qₗ.
2. **Number Theoretic Transform (NTT)**: Each native polynomial can be represented in either coefficient form or evaluation form (via NTT, which is similar to FFT but over finite fields).

```mermaid
flowchart TD

subgraph DCRTPoly_Structure ["DCRTPoly Structure"]
end

subgraph Tower_of_Native_Polynomials ["Tower of Native Polynomials"]
end

subgraph Each_Native_Polynomial ["Each Native Polynomial"]
end

NPi["Native Polynomial i"]
CF["Coefficient Forma₀, a₁, ..., aₙ₋₁"]
EF["Evaluation FormNTT(a₀, a₁, ..., aₙ₋₁)"]
P["Polynomial p(x) with large modulus Q"]
NP1["Native Polynomial 1Modulus q₁"]
NP2["Native Polynomial 2Modulus q₂"]
NPL["Native Polynomial LModulus qₗ"]

    P --> NP1
    P --> NP2
    P --> NPL
    NPi --> CF
    NPi --> EF
    CF --> EF
```

Sources:

* [src/core/include/lattice/hal/dcrtpoly-interface.h L56-L67](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/dcrtpoly-interface.h#L56-L67)
* [src/core/include/lattice/hal/default/dcrtpoly.h L57-L72](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/default/dcrtpoly.h#L57-L72)

## Arithmetic Operations

DCRTPoly supports various arithmetic operations, which are performed component-wise across each tower. The key operations include:

### 1. Basic Arithmetic Operations

```mermaid
flowchart TD

subgraph Addition_a__b ["Addition (a + b)"]
end

A1["a mod q₁"]
C1["c mod q₁"]
B1["b mod q₁"]
A2["a mod q₂"]
C2["c mod q₂"]
B2["b mod q₂"]
AL["a mod qₗ"]
CL["c mod qₗ"]
BL["b mod qₗ"]

    A1 --> C1
    B1 --> C1
    A2 --> C2
    B2 --> C2
    AL --> CL
    BL --> CL
```

The library implements these basic operations:

* **Addition/Subtraction**: Component-wise addition/subtraction in each tower.
* **Multiplication**: Component-wise multiplication in each tower (requires polynomials to be in evaluation format).
* **Scalar Operations**: Similar operations with a scalar applied to each component.

Sources:

* [src/core/include/lattice/hal/default/dcrtpoly.h L125-L139](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/default/dcrtpoly.h#L125-L139)
* [src/core/include/lattice/hal/dcrtpoly-interface.h L472-L599](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/dcrtpoly-interface.h#L472-L599)
* [benchmark/src/poly-benchmark.h L371-L383](https://github.com/openfheorg/openfhe-development/blob/6bcca756/benchmark/src/poly-benchmark.h#L371-L383)

### 2. Format Switching Operations

DCRTPoly can be represented in two forms:

* **Coefficient Format**: The standard polynomial representation with coefficients.
* **Evaluation Format**: Transformation of the polynomial using Number Theoretic Transform (NTT).

Format switching is critical for efficient operations:

```mermaid
flowchart TD

subgraph When_to_Use_Each_Format ["When to Use Each Format"]
end

subgraph Format_Switching_Tower_i ["Format Switching (Tower i)"]
end

ADD["Addition/Subtraction(Both Formats)"]
MUL["Multiplication(Evaluation Format)"]
MOD["Modular Reduction(Coefficient Format)"]
CF["Coefficient Formata₀, a₁, ..., aₙ₋₁ mod qᵢ"]
EF["Evaluation FormatNTT(a₀, a₁, ..., aₙ₋₁) mod qᵢ"]

    CF --> EF
    EF --> CF
```

The `SwitchFormat()` method transforms between these representations for all towers simultaneously.

Sources:

* [src/core/include/lattice/hal/default/dcrtpoly.h

332](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/default/dcrtpoly.h#L332-L332)
* [benchmark/src/poly-benchmark.h L385-L388](https://github.com/openfheorg/openfhe-development/blob/6bcca756/benchmark/src/poly-benchmark.h#L385-L388)

### 3. CRT-Related Operations

DCRTPoly implements several specialized operations for working with the CRT representation:

* **CRTInterpolate()**: Recovers the full polynomial from its CRT representation.
* **ApproxSwitchCRTBasis()**: Efficiently switches between different CRT bases.
* **FastBaseConvqToBskMontgomery()**: Fast base conversion algorithm used in homomorphic multiplication.

```mermaid
flowchart TD

subgraph CRT_Basis_Operations ["CRT Basis Operations"]
end

CRTInterp["CRTInterpolate()Recovers full polynomial"]
DCRTPoly["DCRTPoly"]
SwitchBasis["SwitchCRTBasis()Changes modulus basis"]
ApproxSwitch["ApproxSwitchCRTBasis()Approximate basis switch"]

    DCRTPoly --> CRTInterp
    DCRTPoly --> SwitchBasis
    DCRTPoly --> ApproxSwitch
```

These operations are crucial for the efficiency of the various homomorphic encryption schemes implemented in OpenFHE.

Sources:

* [src/core/include/lattice/hal/dcrtpoly-interface.h L857-L880](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/dcrtpoly-interface.h#L857-L880)
* [src/core/include/lattice/hal/default/dcrtpoly.h L217-L238](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/default/dcrtpoly.h#L217-L238)
* [src/pke/unittest/utbfvrns/UnitTestBFVrnsCRTOperations.cpp L192-L257](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbfvrns/UnitTestBFVrnsCRTOperations.cpp#L192-L257)

## Implementation Optimizations

DCRTPoly uses several optimization techniques to improve performance:

### 1. Parallel Processing

Many DCRTPoly operations are parallelized using OpenMP to take advantage of multi-core processors. This is particularly important for operations that process each tower independently.

```mermaid
flowchart TD

subgraph Parallelized_Tower_Operations ["Parallelized Tower Operations"]
end

subgraph Parallel_Processing ["Parallel Processing"]
end

t1["Process Tower 1"]
start["Operation Start"]
split["Split Work"]
t2["Process Tower 2"]
t3["Process Tower n"]
merge["Combine Results"]
finish["Operation Complete"]

    start --> split
    split --> t1
    split --> t2
    split --> t3
    t1 --> merge
    t2 --> merge
    t3 --> merge
    merge --> finish
```

Sources:

* [src/core/include/lattice/hal/default/dcrtpoly.h L132-L136](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/default/dcrtpoly.h#L132-L136)
* [src/core/include/lattice/hal/default/dcrtpoly.h L164-L167](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/default/dcrtpoly.h#L164-L167)
* [src/core/include/lattice/hal/default/dcrtpoly.h L186-L187](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/default/dcrtpoly.h#L186-L187)

### 2. Memory Management

DCRTPoly uses smart pointers and move semantics to efficiently manage memory, particularly important when dealing with large polynomials and multiple towers.

```mermaid
classDiagram
    class DCRTPolyImpl {
        +DCRTPolyImpl() : default
        +DCRTPolyImpl(const DCRTPolyType& e)
        +DCRTPolyImpl(DCRTPolyType&& e) : noexcept
        +operator=(const DCRTPolyType& rhs)
        +operator=(DCRTPolyType&& rhs) : noexcept
    }
```

Sources:

* [src/core/include/lattice/hal/default/dcrtpoly.h L74-L97](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/default/dcrtpoly.h#L74-L97)

## Role in the OpenFHE System Architecture

DCRTPoly is a critical component in the OpenFHE architecture, serving as the foundation for polynomial operations in lattice-based cryptography:

```mermaid
flowchart TD

subgraph OpenFHE_Architecture ["OpenFHE Architecture"]
end

subgraph Encryption_Schemes ["Encryption Schemes"]
end

subgraph Core_Library ["Core Library"]
end

BGV["BGV Scheme"]
Math["Math Layer"]
DCRTPoly["DCRTPoly(Double-CRT Representation)"]
Lattice["Lattice Operations"]
BFV["BFV Scheme"]
CKKS["CKKS Scheme"]

    Math --> DCRTPoly
    DCRTPoly --> Lattice
    Lattice --> BGV
    Lattice --> BFV
    Lattice --> CKKS
```

The table below shows how the DCRTPoly arithmetic operations support different encryption schemes:

| Operation | BGV | BFV | CKKS | Purpose |
| --- | --- | --- | --- | --- |
| Addition/Subtraction | ✓ | ✓ | ✓ | Homomorphic addition |
| Multiplication | ✓ | ✓ | ✓ | Homomorphic multiplication |
| Format Switching | ✓ | ✓ | ✓ | Efficiency optimization |
| CRT Basis Switching | ✓ | ✓ | ✓ | Modulus switching |
| ScaleAndRound | ✓ | ✓ |  | Noise management |
| FastBaseConversion |  | ✓ |  | RNS variant of BFV |
| ApproxModUp/ModDown |  |  | ✓ | Approximate arithmetic |

Sources:

* [src/pke/unittest/utbfvrns/UnitTestBFVrnsCRTOperations.cpp L58-L190](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbfvrns/UnitTestBFVrnsCRTOperations.cpp#L58-L190)
* [src/pke/unittest/utbfvrns/UnitTestBFVrnsCRTOperations.cpp L418-L546](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbfvrns/UnitTestBFVrnsCRTOperations.cpp#L418-L546)

## Interfacing with DCRTPoly

The OpenFHE library provides a well-defined interface for working with DCRTPoly objects through the `DCRTPolyInterface` template class. This interface ensures consistent functionality across different implementations and arithmetic backends.

```mermaid
classDiagram
    class ILElement {
        «interface»
        +Clone()
        +GetFormat()
        +operator+()
        +operator-()
        +operator*()
    }
    class DCRTPolyInterface {
        «interface»
        +GetAllElements()
        +GetNumOfElements()
        +DropLastElement()
        +SwitchFormat()
        +CRTInterpolate()
    }
    class DCRTPolyImpl {
        -m_params
        -m_format
        -m_vectors
        +implementation methods
    }
    ILElement -- DCRTPolyInterface : implements
    DCRTPolyInterface -- DCRTPolyImpl
```

Sources:

* [src/core/include/lattice/hal/dcrtpoly-interface.h L81-L95](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/dcrtpoly-interface.h#L81-L95)
* [src/core/include/lattice/ilelement.h L58-L66](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/ilelement.h#L58-L66)

## Key Usage Patterns

When working with DCRTPoly in OpenFHE applications, some common usage patterns emerge:

1. **Creating DCRTPoly objects**:

* From parameters (with specific ring dimension and moduli)
* From random distributions (for key generation)
* From plaintext data (for encryption)
2. **Format Management**:

* Set to evaluation format before multiplication
* Set to coefficient format for certain operations
* Use `SwitchFormat()` to convert between formats
3. **Tower Management**:

* Use `DropLastElement()` to reduce the modulus
* Use CRT basis extension to work with different moduli
4. **Serialization**:

* Serialize/deserialize for storage or transmission

The arithmetic operations provided by DCRTPoly form the foundation of homomorphic operations in OpenFHE, making this class one of the most critical components in the library.

Sources:

* [src/core/include/lattice/hal/dcrtpoly-interface.h L105-L195](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/dcrtpoly-interface.h#L105-L195)
* [src/core/include/lattice/hal/default/dcrtpoly.h L99-L121](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/default/dcrtpoly.h#L99-L121)