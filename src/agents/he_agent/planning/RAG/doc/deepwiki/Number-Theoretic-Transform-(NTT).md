# Number Theoretic Transform (NTT)

> **Relevant source files**
> * [native/src/seal/util/dwthandler.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/dwthandler.h)
> * [native/src/seal/util/ntt.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.cpp)
> * [native/src/seal/util/ntt.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.h)
> * [native/src/seal/util/polyarithsmallmod.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/polyarithsmallmod.cpp)
> * [native/src/seal/util/polyarithsmallmod.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/polyarithsmallmod.h)
> * [native/src/seal/util/rns.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp)
> * [native/src/seal/util/rns.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.h)
> * [native/src/seal/util/uintarithsmallmod.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarithsmallmod.h)

## Purpose and Scope

This page describes the Number Theoretic Transform (NTT) implementation in Microsoft SEAL, a core mathematical component that enables efficient polynomial multiplication for homomorphic encryption operations. NTT is crucial for the performance of the library as it reduces the complexity of polynomial multiplication from O(n²) to O(n log n). For related mathematical components, see [Residue Number System (RNS)](/microsoft/SEAL/4.1-residue-number-system-(rns)) and [Modular Arithmetic](/microsoft/SEAL/4.3-modular-arithmetic).

## Overview of NTT

The Number Theoretic Transform (NTT) is an integer version of the Discrete Fourier Transform (DFT) that operates over finite fields or rings rather than complex numbers. In homomorphic encryption, NTT is used to efficiently perform polynomial multiplication, which is one of the most computationally intensive operations.

```mermaid
flowchart TD

A["Polynomial A in coefficient form"]
B["Forward NTT"]
C["Polynomial B in coefficient form"]
D["Forward NTT"]
E["Element-wise Multiplication"]
F["Inverse NTT"]
G["Resulting Polynomial C = A * B"]
subgraph NTT_Operation_Overview ["NTT Operation Overview"]
    A
    B
    C
    D
    E
    F
    G
    A --> B
    C --> D
    B --> E
    D --> E
    E --> F
    F --> G
end
```

Sources:

* [native/src/seal/util/ntt.h L195-L231](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.h#L195-L231)
* [native/src/seal/util/ntt.h L266-L302](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.h#L266-L302)

## Mathematical Foundation

### NTT Definition

The NTT of a polynomial a(x) = a₀ + a₁x + a₂x² + ... + aₙ₋₁xⁿ⁻¹ is defined as:

A(k) = Σⁿ⁻¹ᵢ₌₀ aᵢ · ωⁱᵏ mod q

where:

* ω is a primitive n-th root of unity in the ring Z_q
* q is the modulus
* n is the transform length (typically a power of 2)

Unlike the DFT which uses complex roots of unity (e^(-2πi/N)), NTT uses modular arithmetic with primitive roots in a finite field.

### Negacyclic NTT

SEAL primarily uses the negacyclic NTT, where the polynomial is considered under the ring Z_q[x]/(x^n + 1). This requires a primitive 2n-th root of unity. The negacyclic property refers to the boundary condition where x^n = -1, which is crucial for homomorphic encryption schemes.

```mermaid
flowchart TD

A["Modulus q"]
B["Must be prime"]
C["q = 1 mod 2n"]
D["Allows existence of2n-th roots of unity"]
E["Root ψ"]
F["Primitive 2n-th root of unity"]
G["ψ^n = -1 mod q"]
H["Enables negacyclic convolution"]
subgraph Requirements_for_Negacyclic_NTT ["Requirements for Negacyclic NTT"]
    A
    B
    C
    D
    E
    F
    G
    H
    A --> B
    B --> C
    C --> D
    E --> F
    F --> G
    G --> H
end
```

Sources:

* [native/src/seal/util/ntt.cpp L229-L300](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.cpp#L229-L300)
* [native/src/seal/util/dwthandler.h L46-L59](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/dwthandler.h#L46-L59)

## NTT Tables and Precomputation

The `NTTTables` class stores precomputed values to accelerate NTT operations. These include:

1. Powers of the root of unity in bit-reversed order
2. Powers of the inverse root of unity
3. The modulus and related constants

The precomputation is done during initialization to avoid redundant calculations during encryption, decryption, and homomorphic operations.

```mermaid
classDiagram
    class NTTTables {
        -uint64_t root_
        -uint64_t inv_root_
        -int coeff_count_power_
        -size_t coeff_count_
        -Modulus modulus_
        -MultiplyUIntModOperand inv_degree_modulo_
        -Pointer<MultiplyUIntModOperand> root_powers_
        -Pointer<MultiplyUIntModOperand> inv_root_powers_
        -ModArithLazy mod_arith_lazy_
        -NTTHandler ntt_handler_
        +NTTTables(int coeff_count_power, const Modulus& modulus)
        +get_root() : uint64_t
        +get_from_root_powers() : const MultiplyUIntModOperand
        +get_from_inv_root_powers() : const MultiplyUIntModOperand
        +inv_degree_modulo() : const MultiplyUIntModOperand&
        +modulus() : const Modulus&
        +coeff_count_power() : const int
        +coeff_count() : const size_t
    }
```

Sources:

* [native/src/seal/util/ntt.h L69-L183](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.h#L69-L183)
* [native/src/seal/util/ntt.cpp L229-L299](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.cpp#L229-L299)

## NTT Algorithm Implementation

SEAL implements the NTT using the Harvey butterfly method, which is an optimization of the Cooley-Tukey algorithm. The implementation supports both "lazy" and standard reduction variants.

### Forward NTT (Coefficient to Evaluation Representation)

The forward NTT transforms a polynomial from coefficient form to evaluation form. The algorithm is implemented in the `ntt_negacyclic_harvey` and `ntt_negacyclic_harvey_lazy` functions.

```mermaid
flowchart TD

E["X = a[j]"]
F["Y = a[j+m]·ω^k"]
G["a[j] = X + Y"]
H["a[j+m] = X - Y"]
A["Input: Polynomial coefficients"]
B["Bit-reverse shuffle (implicit)"]
C["Butterfly operationsacross log(n) stages"]
D["Output: Evaluation form"]
subgraph Forward_NTT_Process ["Forward NTT Process"]
    A
    B
    C
    D
    A --> B
    B --> C
    C --> D
end

subgraph Butterfly_Operation ["Butterfly Operation"]
    E
    F
    G
    H
    E --> F
    F --> G
    F --> H
end
```

Sources:

* [native/src/seal/util/ntt.cpp L394-L437](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.cpp#L394-L437)
* [native/src/seal/util/dwthandler.h L94-L191](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/dwthandler.h#L94-L191)

### Inverse NTT (Evaluation to Coefficient Representation)

The inverse NTT transforms a polynomial from evaluation form back to coefficient form. It is implemented in the `inverse_ntt_negacyclic_harvey` and `inverse_ntt_negacyclic_harvey_lazy` functions.

```mermaid
flowchart TD

E["X = a[j]"]
F["Y = a[j+m]"]
G["a[j] = X + Y"]
H["a[j+m] = (X - Y)·ω^(-k)"]
A["Input: Polynomial in evaluation form"]
B["Inverse butterflyoperations across log(n) stages"]
C["Multiply by n^(-1) mod q"]
D["Output: Coefficient form"]
subgraph Inverse_NTT_Process ["Inverse NTT Process"]
    A
    B
    C
    D
    A --> B
    B --> C
    C --> D
end

subgraph Inverse_Butterfly_Operation ["Inverse Butterfly Operation"]
    E
    F
    G
    H
    E --> F
    F --> G
    F --> H
end
```

Sources:

* [native/src/seal/util/ntt.cpp L439-L474](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.cpp#L439-L474)
* [native/src/seal/util/dwthandler.h L202-L356](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/dwthandler.h#L202-L356)

## Lazy Reduction Technique

SEAL implements "lazy" variants of NTT operations that delay modular reductions until necessary, reducing the total number of modular reductions required.

The "lazy" variants allow intermediate results to grow beyond the modulus (but within controlled bounds), performing fewer modular reductions during the transform. The final reduction step brings all values back within the proper range.

```mermaid
flowchart TD

A["Standard Reduction"]
B["Reduce after each operation"]
C["Values always < q"]
D["Lazy Reduction"]
E["Fewer reductions during transform"]
F["Final values may be up to 4q"]
G["Final reduction step at the end"]
subgraph Standard_vs_Lazy_Reduction ["Standard vs. Lazy Reduction"]
    A
    B
    C
    D
    E
    F
    G
    A --> B
    B --> C
    D --> E
    E --> F
    F --> G
end
```

Sources:

* [native/src/seal/util/ntt.cpp L394-L400](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.cpp#L394-L400)
* [native/src/seal/util/ntt.cpp L417-L436](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.cpp#L417-L436)
* [native/src/seal/util/uintarithsmallmod.h L313-L326](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarithsmallmod.h#L313-L326)

## Integration with RNS Representation

For large polynomials, SEAL uses the Residue Number System (RNS) to represent polynomials as a collection of smaller polynomials modulo different primes. NTT operations are performed independently on each RNS component.

```mermaid
flowchart TD

B["RNS Decompositioninto multiple components"]
A["Large polynomial"]
C["NTT mod q₁"]
D["NTT mod q₂"]
E["NTT mod q₃"]
F["..."]
G["Component-wise operations"]
H["Inverse NTT on each component"]
I["RNS Reconstruction"]

    A --> B
    C --> G
    D --> G
    E --> G
    F --> G
subgraph NTT_with_RNS ["NTT with RNS"]
    A
    G
    H
    I
    G --> H
    H --> I
end

subgraph Parallel_NTT_Operations ["Parallel NTT Operations"]
    B
    C
    D
    E
    F
    B --> C
    B --> D
    B --> E
    B --> F
end
```

Sources:

* [native/src/seal/util/ntt.h L197-L229](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.h#L197-L229)
* [native/src/seal/util/rns.h L192-L240](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.h#L192-L240)
* [native/src/seal/util/rns.cpp L564-L787](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L564-L787)

## Hardware Acceleration

SEAL can be optionally compiled with Intel HEXL (Intel® Homomorphic Encryption Acceleration Library) support for hardware-accelerated NTT operations.

```mermaid
flowchart TD

A["NTT Implementation"]
B["SEAL_USE_INTEL_HEXLdefined?"]
C["Intel HEXL ImplementationHardware-accelerated"]
D["Native SEAL Implementation"]
E["HEXL NTT Implementationwith AVX2/AVX512 optimizations"]
F["Software-basedHarvey butterfly implementation"]
subgraph NTT_Implementation_Options ["NTT Implementation Options"]
    A
    B
    C
    D
    E
    F
    A --> B
    B -->|Yes| C
    B -->|No| D
    C -->|Yes| E
    D -->|No| F
end
```

Sources:

* [native/src/seal/util/ntt.cpp L8-L223](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.cpp#L8-L223)
* [native/src/seal/util/ntt.cpp L396-L415](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.cpp#L396-L415)

## Table of Key NTT Functions

| Function Name | Description | Source |
| --- | --- | --- |
| `ntt_negacyclic_harvey` | Forward NTT transform with full modular reduction | [native/src/seal/util/ntt.cpp L408-L437](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.cpp#L408-L437) |
| `ntt_negacyclic_harvey_lazy` | Forward NTT transform with lazy reduction | [native/src/seal/util/ntt.cpp L394-L406](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.cpp#L394-L406) |
| `inverse_ntt_negacyclic_harvey` | Inverse NTT transform with full modular reduction | [native/src/seal/util/ntt.cpp L454-L474](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.cpp#L454-L474) |
| `inverse_ntt_negacyclic_harvey_lazy` | Inverse NTT transform with lazy reduction | [native/src/seal/util/ntt.cpp L439-L452](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.cpp#L439-L452) |
| `CreateNTTTables` | Creates tables for NTT operations | [native/src/seal/util/ntt.cpp L377-L392](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.cpp#L377-L392) |

## NTT in Polynomial Arithmetic

NTT is primarily used to accelerate polynomial multiplication, which is the core operation in homomorphic encryption. By transforming polynomials to the evaluation domain, multiplication becomes a simple element-wise product.

```mermaid
flowchart TD

A["a(x) and b(x) incoefficient form"]
B["NTT(a) and NTT(b)"]
C["Element-wise multiplicationNTT(a) · NTT(b)"]
D["Inverse NTT to getc(x) = a(x) · b(x)"]
subgraph Polynomial_Multiplication_using_NTT ["Polynomial Multiplication using NTT"]
    A
    B
    C
    D
    A --> B
    B --> C
    C --> D
end
```

This approach reduces the complexity of polynomial multiplication from O(n²) to O(n log n), which is essential for the performance of homomorphic encryption operations.

Sources:

* [native/src/seal/util/polyarithsmallmod.cpp L226-L283](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/polyarithsmallmod.cpp#L226-L283)
* [native/src/seal/util/dwthandler.h L46-L59](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/dwthandler.h#L46-L59)

## Conclusion

The Number Theoretic Transform is a fundamental component of Microsoft SEAL that enables efficient polynomial operations. Its implementation is highly optimized through techniques like lazy reduction, bit-reversal optimization, and hardware acceleration. The NTT, together with the RNS representation, forms the mathematical foundation that makes homomorphic encryption practical for real-world applications.