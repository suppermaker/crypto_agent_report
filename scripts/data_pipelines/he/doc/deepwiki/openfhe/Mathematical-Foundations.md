# Mathematical Foundations

> **Relevant source files**
> * [benchmark/src/poly-benchmark.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/benchmark/src/poly-benchmark.h)
> * [docs/sphinx_rsts/modules/core/utils/prng.rst](https://github.com/openfheorg/openfhe-development/blob/6bcca756/docs/sphinx_rsts/modules/core/utils/prng.rst)
> * [src/core/examples/external-prng.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/examples/external-prng.cpp)
> * [src/core/include/lattice/hal/dcrtpoly-interface.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/dcrtpoly-interface.h)
> * [src/core/include/lattice/hal/default/dcrtpoly.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/default/dcrtpoly.h)
> * [src/core/include/lattice/ilelement.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/ilelement.h)
> * [src/core/include/math/distributiongenerator.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/math/distributiongenerator.h)
> * [src/core/include/utils/memory.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/memory.h)
> * [src/core/include/utils/prng/blake2engine.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/prng/blake2engine.h)
> * [src/core/include/utils/prng/prng.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/prng/prng.h)
> * [src/core/lib/math/distributiongenerator.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/math/distributiongenerator.cpp)
> * [src/core/lib/utils/memory.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/utils/memory.cpp)
> * [src/core/lib/utils/prng/blake2engine.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/utils/prng/blake2engine.cpp)
> * [src/core/unittest/UnitTestTransform.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/unittest/UnitTestTransform.cpp)
> * [src/pke/unittest/utbfvrns/UnitTestBFVrnsCRTOperations.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbfvrns/UnitTestBFVrnsCRTOperations.cpp)
> * [src/pke/unittest/utils/UnitTestCCParams.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utils/UnitTestCCParams.cpp)
> * [src/pke/unittest/utils/UnitTestCCParams.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utils/UnitTestCCParams.h)
> * [src/pke/unittest/utils/UnitTestCryptoContext.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utils/UnitTestCryptoContext.cpp)

This page provides an overview of the core mathematical structures and algorithms that form the foundation of OpenFHE. It covers polynomial rings, lattice cryptography concepts, Double-CRT representation, and randomness generation that are essential for understanding the implementation of homomorphic encryption schemes in OpenFHE.

For specific scheme implementations built on these foundations, see [Encryption Schemes](/openfheorg/openfhe-development/3-encryption-schemes).

## Core Mathematical Structures

OpenFHE implements several mathematical structures that are fundamental to lattice-based cryptography and homomorphic encryption. The most important structures are polynomial rings and their representations.

```mermaid
flowchart TD

subgraph Operations ["Operations"]
end

subgraph Representations ["Representations"]
end

subgraph Mathematical_Structures ["Mathematical Structures"]
end

Poly["PolyImpl (Native/BigPoly)"]
DCRT["DCRTPolyImpl"]
ILE["ILElement Interface"]
CoefRep["Coefficient Representation"]
EvalRep["Evaluation Representation"]
SwitchFormat["SwitchFormat()"]
Add["Addition/Subtraction"]
Mul["Multiplication"]
AutoMorph["Automorphism"]
CRTOps["CRT Operations"]

    ILE --> Poly
    ILE --> DCRT
    CoefRep --> EvalRep
    EvalRep --> CoefRep
    SwitchFormat --> CoefRep
    SwitchFormat --> EvalRep
    Poly --> CoefRep
    Poly --> EvalRep
    DCRT --> CoefRep
    DCRT --> EvalRep
    DCRT --> Add
    DCRT --> Mul
    DCRT --> AutoMorph
    DCRT --> CRTOps
```

Sources:

* [src/core/include/lattice/hal/dcrtpoly-interface.h L57-L83](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/dcrtpoly-interface.h#L57-L83)
* [src/core/include/lattice/hal/default/dcrtpoly.h L59-L72](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/default/dcrtpoly.h#L59-L72)
* [src/core/include/lattice/ilelement.h L58-L60](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/ilelement.h#L58-L60)

## Polynomial Rings

The cryptographic schemes in OpenFHE operate in polynomial rings of the form R = Z[X]/(Φₘ(X), q), where:

* Z[X] is the ring of polynomials with integer coefficients
* Φₘ(X) is the m-th cyclotomic polynomial
* q is the modulus (often a product of smaller prime moduli in the RNS representation)

These rings have special properties that make them suitable for cryptographic operations:

1. Cyclotomic polynomial Φₘ(X) defines the ring structure, with m determining the ring dimension
2. The ring dimension n = φ(m), where φ is Euler's totient function
3. Operations in these rings can be accelerated using Number Theoretic Transforms (NTT)

```mermaid
flowchart TD

subgraph Ring_Operations ["Ring Operations"]
end

subgraph Polynomial_Representation ["Polynomial Representation"]
end

Coef["Coefficient Formp(X) = a₀ + a₁X + a₂X² + ... + aₙ₋₁Xⁿ⁻¹"]
Eval["Evaluation Formp(ω⁰), p(ω¹), p(ω²), ..., p(ωⁿ⁻¹)"]
AddCoef["Addition in Coefficient FormO(n)"]
MulCoef["Multiplication in Coefficient FormO(n²)"]
AddEval["Addition in Evaluation FormO(n)"]
MulEval["Multiplication in Evaluation FormO(n)"]

    Coef --> Eval
    Eval --> Coef
    Coef --> AddCoef
    Coef --> MulCoef
    Eval --> AddEval
    Eval --> MulEval
```

Sources:

* [src/core/unittest/UnitTestTransform.cpp L54-L92](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/unittest/UnitTestTransform.cpp#L54-L92)
* [src/core/include/lattice/hal/default/dcrtpoly.h L131-L189](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/default/dcrtpoly.h#L131-L189)

## Double-CRT Representation

The Double-CRT (Chinese Remainder Theorem) representation is a core optimization in OpenFHE that allows efficient polynomial operations. It represents polynomials in two dimensions:

1. **Coefficient vs. Evaluation format**: Controls how the polynomial is represented
2. **RNS decomposition**: Splits large modulus Q into a product of smaller moduli q₁, q₂, ..., qₗ

```mermaid
classDiagram
    class DCRTPolyImpl {
        +m_vectors: vector<PolyType>
        +m_params: shared_ptr<Params>
        +m_format: Format
        +SwitchFormat()
        +Times()
        +Plus()
        +Minus()
        +CRTInterpolate()
        +SwitchCRTBasis()
    }
    class PolyType {
        +m_values: NativeVector
        +m_format: Format
        +m_params: shared_ptr<Params>
    }
    DCRTPolyImpl -- PolyType : contains
```

The Double-CRT representation enables:

1. **Efficient homomorphic operations**: Addition, multiplication, and automorphisms
2. **Modulus switching**: Essential for managing noise growth
3. **Parallelizable computations**: Operations across different RNS components can be performed independently

Sources:

* [src/core/include/lattice/hal/dcrtpoly-interface.h L57-L76](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/dcrtpoly-interface.h#L57-L76)
* [src/core/include/lattice/hal/default/dcrtpoly.h L59-L72](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/default/dcrtpoly.h#L59-L72)
* [src/pke/unittest/utbfvrns/UnitTestBFVrnsCRTOperations.cpp L192-L282](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbfvrns/UnitTestBFVrnsCRTOperations.cpp#L192-L282)

## CRT Operations and Basis Extensions

OpenFHE implements several critical operations for manipulating the RNS representations:

1. **CRT Interpolation**: Combines RNS components to recover the full polynomial
2. **Basis Extension**: Converts a polynomial from one RNS basis to another
3. **Approximate Modulus Switching**: Used for noise management in homomorphic operations

```mermaid
flowchart TD

subgraph CRT_Operations ["CRT Operations"]
end

subgraph RNS_Decomposition ["RNS Decomposition"]
end

P["Polynomial mod Q"]
RNS["RNS Components"]
q1["mod q₁"]
q2["mod q₂"]
ql["mod qₗ"]
CRTInt["CRTInterpolate()Reconstructs polynomialfrom RNS components"]
BasisExt["SwitchCRTBasis()Changes RNS basiswithout changing value"]
FastBasis["FastBaseConvqToBskMontgomery()Optimized basis conversion"]
ModDown["ApproxModDown()Scale down modulusfor noise management"]

    P --> RNS
    RNS --> q1
    RNS --> q2
    RNS --> ql
    RNS --> CRTInt
    RNS --> BasisExt
    RNS --> FastBasis
    RNS --> ModDown
    CRTInt --> P
```

Sources:

* [src/core/include/lattice/hal/dcrtpoly-interface.h L857-L987](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/dcrtpoly-interface.h#L857-L987)
* [src/pke/unittest/utbfvrns/UnitTestBFVrnsCRTOperations.cpp L192-L518](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbfvrns/UnitTestBFVrnsCRTOperations.cpp#L192-L518)

## Randomness and Distributions

Cryptographic security in OpenFHE relies on properly generated randomness. The library implements a comprehensive system for pseudorandom number generation and various probability distributions.

```mermaid
flowchart TD

subgraph Security_Applications ["Security Applications"]
end

subgraph Distributions ["Distributions"]
end

subgraph Pseudorandom_Number_Generation ["Pseudorandom Number Generation"]
end

PRNG["PRNG Interface"]
Blake2Engine["Blake2EngineDefault PRNG"]
CustomPRNG["Custom PRNGExtensible via shared library"]
Randomness["Randomness Source"]
DiscreteUniform["DiscreteUniformGeneratorUniform over Zq"]
DiscreteGaussian["DiscreteGaussianGeneratorGaussian over integers"]
TernaryUniform["TernaryUniformGenerator{-1, 0, 1} distribution"]
BinaryUniform["BinaryUniformGenerator{0, 1} distribution"]
KeyGen["Key Generation"]
Encryption["Encryption"]
Noise["Noise Sampling"]

    PRNG --> Blake2Engine
    PRNG --> CustomPRNG
    Blake2Engine --> Randomness
    CustomPRNG --> Randomness
    Randomness --> DiscreteUniform
    Randomness --> DiscreteGaussian
    Randomness --> TernaryUniform
    Randomness --> BinaryUniform
    DiscreteUniform --> Encryption
    DiscreteGaussian --> Noise
    TernaryUniform --> KeyGen
    BinaryUniform --> KeyGen
```

Sources:

* [src/core/include/math/distributiongenerator.h L47-L84](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/math/distributiongenerator.h#L47-L84)
* [src/core/lib/math/distributiongenerator.cpp L47-L112](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/math/distributiongenerator.cpp#L47-L112)
* [src/core/include/utils/prng/blake2engine.h L49-L111](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/prng/blake2engine.h#L49-L111)
* [src/core/lib/utils/prng/blake2engine.cpp L41-L159](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/utils/prng/blake2engine.cpp#L41-L159)

### PRNG Security Architecture

OpenFHE's PRNG system is designed to provide strong, cryptographically secure random numbers. The architecture allows for flexibility while maintaining security:

```mermaid
sequenceDiagram
  participant App
  participant PseudoRNG
  participant Blake2
  participant SecureMem

  App->PseudoRNG: GetPRNG()
  PseudoRNG->Blake2: InitPRNGEngine()
  Blake2->SecureMem: Load shared library
  PseudoRNG-->App: Find createEngineInstance()
  App->PseudoRNG: createEngineInstance()
  PseudoRNG->Blake2: Generate seed array
  Blake2-->PseudoRNG: Mix entropy sources
  PseudoRNG-->App: (time, thread ID, random device)
```

Sources:

* [src/core/include/utils/prng/prng.h L47-L85](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/prng/prng.h#L47-L85)
* [src/core/include/utils/prng/blake2engine.h L47-L111](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/prng/blake2engine.h#L47-L111)
* [src/core/lib/utils/prng/blake2engine.cpp L41-L159](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/utils/prng/blake2engine.cpp#L41-L159)
* [src/core/include/utils/memory.h L87-L88](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/memory.h#L87-L88)
* [src/core/lib/utils/memory.cpp L35-L39](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/utils/memory.cpp#L35-L39)
* [src/core/examples/external-prng.cpp L47-L70](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/examples/external-prng.cpp#L47-L70)

## Number Theoretic Transforms

The Number Theoretic Transform (NTT) is a specialized form of the Fast Fourier Transform (FFT) over finite fields that is crucial for efficient polynomial operations in OpenFHE.

```mermaid
flowchart TD

subgraph Performance_Benefits ["Performance Benefits"]
end

subgraph OpenFHE_Implementation ["OpenFHE Implementation"]
end

subgraph Transformation_Methods ["Transformation Methods"]
end

FFT["FFT(Complex domain)"]
NTT["NTT(Finite field domain)"]
CRT["Chinese Remainder Theorem(Multiple smaller moduli)"]
FFTCRT["ChineseRemainderTransformFTT"]
ARBCRT["ChineseRemainderTransformArb(For arbitrary cyclotomics)"]
Transform["SwitchFormat() method"]
PolyMul["Polynomial MultiplicationO(n²) → O(n log n)"]
ParallelOps["Parallelizable Operations"]
ModReduction["Modular Reductionwith smaller moduli"]

    FFT --> NTT
    NTT --> CRT
    NTT --> FFTCRT
    CRT --> ARBCRT
    FFTCRT --> Transform
    ARBCRT --> Transform
    Transform --> PolyMul
    Transform --> ParallelOps
    CRT --> ModReduction
```

Sources:

* [src/core/unittest/UnitTestTransform.cpp L54-L370](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/unittest/UnitTestTransform.cpp#L54-L370)
* [src/core/include/lattice/hal/default/dcrtpoly.h L332-L333](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/hal/default/dcrtpoly.h#L332-L333)

## Memory Security

OpenFHE implements specific memory handling techniques to ensure security:

```mermaid
flowchart TD

subgraph Implementation_Guarantees ["Implementation Guarantees"]
end

subgraph Applications ["Applications"]
end

subgraph Memory_Security_Features ["Memory Security Features"]
end

SecureMem["secure_memset()Securely erases sensitive data"]
MoveAppend["MoveAppend()Safe data movement"]
KeyMaterial["Cryptographic Key Material"]
Seeds["PRNG Seeds"]
Noise["Noise Values"]
NoOptOut["Not optimized outby compiler"]
Volatile["Uses volatile keywordto prevent optimization"]

    Seeds --> SecureMem
    KeyMaterial --> SecureMem
    Noise --> SecureMem
    SecureMem --> NoOptOut
    SecureMem --> Volatile
```

Sources:

* [src/core/include/utils/memory.h L84-L88](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/utils/memory.h#L84-L88)
* [src/core/lib/utils/memory.cpp L35-L39](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/utils/memory.cpp#L35-L39)
* [src/core/lib/utils/prng/blake2engine.cpp L142-L154](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/utils/prng/blake2engine.cpp#L142-L154)

## Integration with Cryptographic Schemes

The mathematical foundations described above integrate with the cryptographic schemes in OpenFHE through the CryptoContext interface:

```mermaid
flowchart TD

subgraph CryptoContext_Interface ["CryptoContext Interface"]
end

subgraph Scheme_Layer ["Scheme Layer"]
end

subgraph Mathematical_Foundations ["Mathematical Foundations"]
end

DCRTPoly["DCRTPolyDouble-CRT Polynomials"]
PRNG["PRNGPseudorandom Number Generator"]
Transform["TransformationsNTT/FFT & CRT Operations"]
DistGen["Distribution Generators"]
BGV["BGV Scheme"]
BFV["BFV Scheme"]
CKKS["CKKS Scheme"]
FHEW["Binary FHE Schemes"]
KeyGen["KeyGen()"]
Encrypt["Encrypt()"]
Decrypt["Decrypt()"]
Eval["EvalAdd/Mult/etc."]

    DCRTPoly --> BGV
    DCRTPoly --> BFV
    DCRTPoly --> CKKS
    PRNG --> DistGen
    DistGen --> KeyGen
    DistGen --> Encrypt
    Transform --> BGV
    Transform --> BFV
    Transform --> CKKS
    BGV --> KeyGen
    BFV --> KeyGen
    CKKS --> KeyGen
    FHEW --> KeyGen
    BGV --> Encrypt
    BFV --> Encrypt
    CKKS --> Encrypt
    FHEW --> Encrypt
    BGV --> Decrypt
    BFV --> Decrypt
    CKKS --> Decrypt
    FHEW --> Decrypt
    BGV --> Eval
    BFV --> Eval
    CKKS --> Eval
    FHEW --> Eval
```

Sources:

* [src/pke/unittest/utils/UnitTestCCParams.h L42-L68](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utils/UnitTestCCParams.h#L42-L68)
* [src/pke/unittest/utils/UnitTestCryptoContext.cpp L138-L203](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utils/UnitTestCryptoContext.cpp#L138-L203)

## Performance Optimizations

OpenFHE implements several mathematical optimizations to enhance performance:

1. **RNS Decomposition**: Enables parallel processing of smaller polynomial components
2. **Fast Basis Conversions**: Specialized algorithms for switching between RNS bases
3. **Optimized Transformations**: Efficient NTT and inverse NTT implementations
4. **Parallelized Operations**: Multi-threaded implementation of polynomial operations

The benchmark suite includes tests for these optimizations:

| Operation | Native Poly Performance | DCRT Poly Performance |
| --- | --- | --- |
| Addition | O(n) | O(n), parallelized across towers |
| Multiplication | O(n log n) with NTT | O(n log n), parallelized across towers |
| NTT Transform | O(n log n) | O(n log n), parallelized across towers |
| CRT Interpolation | N/A | O(L·n log n) for L towers |
| Basis Extension | N/A | O(L²·n) for L towers |

Sources:

* [benchmark/src/poly-benchmark.h L370-L401](https://github.com/openfheorg/openfhe-development/blob/6bcca756/benchmark/src/poly-benchmark.h#L370-L401)
* [src/pke/unittest/utbfvrns/UnitTestBFVrnsCRTOperations.cpp L192-L518](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utbfvrns/UnitTestBFVrnsCRTOperations.cpp#L192-L518)