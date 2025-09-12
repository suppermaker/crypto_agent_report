# Residue Number System (RNS)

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

This document explains the Residue Number System (RNS) implementation in Microsoft SEAL, a core mathematical foundation that enables efficient arithmetic operations on large polynomials. RNS is a number representation technique that breaks down large integers into smaller components, making computations more efficient. In SEAL, RNS enables fast modular arithmetic operations on polynomials, which is essential for homomorphic encryption operations.

For information about the Number Theoretic Transform, which works together with RNS for polynomial multiplication, see [Number Theoretic Transform (NTT)](/microsoft/SEAL/4.2-number-theoretic-transform-(ntt)).

## What is the Residue Number System?

The Residue Number System represents a large integer as a set of smaller integers (residues) with respect to a set of coprime moduli. Given a set of coprime moduli {m₁, m₂, ..., mₙ}, any integer X smaller than the product M = m₁×m₂×...×mₙ can be uniquely represented by its remainder when divided by each modulus: {X mod m₁, X mod m₂, ..., X mod mₙ}.

The key advantage of RNS is that arithmetic operations (addition, subtraction, and multiplication) can be performed independently and in parallel on each residue. This makes RNS particularly useful for cryptographic applications like SEAL where operations are performed on very large integers.

```mermaid
flowchart TD

X["Large Integer X"]
X1["x₁ = X mod m₁"]
X2["x₂ = X mod m₂"]
X3["..."]
X4["xₙ = X mod mₙ"]

    X -->|Composition (CRT)| X1
    X -->|Decomposition| X2
    X -->|Decomposition| X3
    X -->|Composition (CRT)| X4
    X1 -->|Composition (CRT)| X
    X2 -->|Composition (CRT)| X
    X3 -->|Composition (CRT)| X
    X4 -->|Composition (CRT)| X
subgraph RNS_Space ["RNS Space"]
    X1
    X2
    X3
    X4
end

subgraph Integer_Space ["Integer Space"]
    X
end
```

Sources: [native/src/seal/util/rns.h L76-L84](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.h#L76-L84)

 [native/src/seal/util/rns.cpp L259-L280](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L259-L280)

 [native/src/seal/util/rns.cpp L321-L352](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L321-L352)

## Core RNS Classes in SEAL

SEAL implements RNS through three main classes: `RNSBase`, `BaseConverter`, and `RNSTool`. These classes work together to provide a comprehensive RNS implementation.

```mermaid
classDiagram
    class RNSBase {
        -Modulus* base_
        -uint64_t* base_prod_
        -uint64_t* punctured_prod_array_
        -MultiplyUIntModOperand* inv_punctured_prod_mod_base_array_
        +decompose()
        +compose()
        +extend()
        +drop()
        +contains()
        +is_subbase_of()
    }
    class BaseConverter {
        -RNSBase ibase_
        -RNSBase obase_
        -Pointer<uint64_t>* base_change_matrix_
        +fast_convert()
        +fast_convert_array()
        +exact_convert_array()
    }
    class RNSTool {
        -RNSBase* base_q_
        -RNSBase* base_B_
        -RNSBase* base_Bsk_
        -RNSBase* base_Bsk_m_tilde_
        -BaseConverter* base_q_to_Bsk_conv_
        -BaseConverter* base_q_to_m_tilde_conv_
        +divide_and_round_q_last_inplace()
        +fastbconv_sk()
        +sm_mrq()
        +fast_floor()
        +fastbconv_m_tilde()
    }
    BaseConverter -- RNSBase : "uses for conversion"
    RNSTool -- RNSBase : "uses multiple bases"
    RNSTool -- BaseConverter : "uses for conversion"
```

Sources: [native/src/seal/util/rns.h L22-L127](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.h#L22-L127)

 [native/src/seal/util/rns.h L129-L188](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.h#L129-L188)

 [native/src/seal/util/rns.h L190-L401](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.h#L190-L401)

### RNSBase

`RNSBase` represents a base in the RNS system - a set of coprime moduli used for representing large integers. It stores the base elements (moduli), their product, and precomputed values for fast Chinese Remainder Theorem (CRT) operations.

Key components:

* `base_`: Array of moduli that form the RNS base
* `base_prod_`: Product of all moduli in the base
* `punctured_prod_array_`: Array of products where each element is the product of all moduli except one
* `inv_punctured_prod_mod_base_array_`: Inverses of the punctured products modulo corresponding moduli

Key operations:

* `decompose()`: Converts an integer to its RNS representation
* `compose()`: Converts from RNS representation back to an integer using CRT
* `extend()`: Extends a base by adding new moduli
* `drop()`: Removes moduli from a base

Sources: [native/src/seal/util/rns.h L22-L127](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.h#L22-L127)

 [native/src/seal/util/rns.cpp L18-L210](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L18-L210)

### BaseConverter

`BaseConverter` provides functionality to convert values between different RNS bases. It uses a precomputed matrix of values to make these conversions efficient.

Key components:

* `ibase_`: Input RNS base
* `obase_`: Output RNS base
* `base_change_matrix_`: Precomputed values for efficient conversion

Key operations:

* `fast_convert()`: Converts a single value from input base to output base
* `fast_convert_array()`: Converts an array of values from input base to output base
* `exact_convert_array()`: Performs exact base conversion with rounding

Sources: [native/src/seal/util/rns.h L129-L188](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.h#L129-L188)

 [native/src/seal/util/rns.cpp L402-L562](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L402-L562)

### RNSTool

`RNSTool` is a higher-level utility class that combines multiple RNS bases and converters to perform specialized operations needed for homomorphic encryption.

Key components:

* Multiple RNS bases: `base_q_`, `base_B_`, `base_Bsk_`, `base_Bsk_m_tilde_`
* Multiple base converters: `base_q_to_Bsk_conv_`, `base_q_to_m_tilde_conv_`, etc.

Key operations:

* `divide_and_round_q_last_inplace()`: Division and rounding operation used in rescaling
* `fastbconv_sk()`: Shenoy-Kumaresan conversion from Bsk to q
* `sm_mrq()`: Montgomery reduction modulo q
* `fast_floor()`: Fast floor operation from q U Bsk to Bsk

Sources: [native/src/seal/util/rns.h L190-L401](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.h#L190-L401)

 [native/src/seal/util/rns.cpp L564-L787](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L564-L787)

## RNS Operations in Detail

### Decomposition and Composition

Decomposition transforms a large integer into its RNS representation, while composition does the reverse using the Chinese Remainder Theorem.

```mermaid
flowchart TD

Decompose["decompose()"]
ModOperation["X mod mi"]
Compose["compose()"]
CRT["∑(xi·Pi·Pi^(-1) mod mi) mod M"]
RNSValues["[x1, x2, ..., xn]"]
Value["Original X"]
Integer["Large Integer"]
RNSRep["RNS Representation"]

    ModOperation -->|Store residues| RNSValues
    CRT -->|Reconstruct value| Value
subgraph Implementation_Details ["Implementation Details"]
    RNSValues
    Value
end

subgraph RNSBase_Operations ["RNSBase Operations"]
    Decompose
    ModOperation
    Compose
    CRT
    Integer
    RNSRep
    Decompose -->|RNSBase::decompose()| ModOperation
    Compose -->|Chinese Remainder Theorem| CRT
    Integer -->|RNSBase::decompose()| RNSRep
    RNSRep -->|RNSBase::compose()| Integer
end
```

Sources: [native/src/seal/util/rns.cpp L259-L280](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L259-L280)

 [native/src/seal/util/rns.cpp L321-L352](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L321-L352)

 [native/src/seal/util/rns.cpp L282-L319](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L282-L319)

 [native/src/seal/util/rns.cpp L354-L400](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L354-L400)

#### Decomposition Algorithm

The `decompose` method converts a large integer into its RNS representation by computing the remainder modulo each base element:

1. Copy the input value to a temporary buffer
2. For each modulus in the base, compute the remainder of the input when divided by that modulus
3. Store each remainder in the output array

The decomposition is performed in [native/src/seal/util/rns.cpp L259-L280](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L259-L280)

 and [native/src/seal/util/rns.cpp L282-L319](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L282-L319)

 for array variants.

#### Composition Algorithm (Chinese Remainder Theorem)

The `compose` method uses the Chinese Remainder Theorem to reconstruct the original value from its RNS representation:

1. Initialize the result to zero
2. For each residue: * Multiply by the precomputed inverse of the punctured product modulo the corresponding modulus * Multiply by the punctured product * Add to the result modulo the full product
3. The final result is the original value modulo the product of all moduli

The composition is implemented in [native/src/seal/util/rns.cpp L321-L352](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L321-L352)

 and [native/src/seal/util/rns.cpp L354-L400](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L354-L400)

 for array variants.

### Base Conversion

SEAL implements two types of base conversion through the `BaseConverter` class: fast conversion and exact conversion.

```mermaid
flowchart TD

FastConvert["fast_convert()"]
FastResult["∑(xi·base_change_matrix_[j][i])"]
ExactConvert["exact_convert_array()"]
ExactResult["Handles rounding correctly"]
InputBase["Input Base (ibase_)"]
OutputBase["Output Base (obase_)"]

    FastConvert -->|Dot product calculation| FastResult
    ExactConvert -->|With rounding| ExactResult
subgraph Implementation_Details ["Implementation Details"]
    FastResult
    ExactResult
end

subgraph BaseConverter_Operations ["BaseConverter Operations"]
    FastConvert
    ExactConvert
    InputBase
    OutputBase
    InputBase -->|fast_convert()| OutputBase
    InputBase -->|exact_convert_array()| OutputBase
end
```

Sources: [native/src/seal/util/rns.cpp L402-L416](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L402-L416)

 [native/src/seal/util/rns.cpp L418-L463](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L418-L463)

 [native/src/seal/util/rns.cpp L466-L539](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L466-L539)

#### Fast Conversion

The `fast_convert` and `fast_convert_array` methods implement a method based on a precomputed `base_change_matrix_`. This matrix contains, for each output modulus, the modular reduction of each input base's punctured product.

The algorithm:

1. Multiply each input residue by the corresponding precomputed inverse
2. Compute the dot product with the precomputed base change matrix elements
3. Reduce modulo the output modulus

Sources: [native/src/seal/util/rns.cpp L402-L416](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L402-L416)

 [native/src/seal/util/rns.cpp L418-L463](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L418-L463)

#### Exact Conversion

The `exact_convert_array` method implements an improved conversion algorithm described in "An Improved RNS Variant of the BFV Homomorphic Encryption Scheme" (CT-RSA 2019). It provides more precise conversion by correctly handling rounding.

The algorithm:

1. Compute fractional values by dividing each residue by its modulus
2. Aggregate these values and add 0.5 for rounding
3. Perform the final multiplication and modular reduction

Sources: [native/src/seal/util/rns.cpp L466-L539](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L466-L539)

### RNS Arithmetic in SEAL

SEAL implements various modular arithmetic operations that work with RNS representations. These operations are critical for efficient homomorphic encryption.

```mermaid
flowchart TD

Addition["add_poly_coeffmod()"]
Subtraction["sub_poly_coeffmod()"]
Multiplication["multiply_poly_scalar_coeffmod()"]
DyadicProduct["dyadic_product_coeffmod()"]
AddMod["add_uint_mod()"]
SubMod["sub_uint_mod()"]
MulMod["multiply_uint_mod()"]
BarrettReduce["barrett_reduce_64()"]

    Addition --> AddMod
    Subtraction --> SubMod
    Multiplication --> MulMod
    DyadicProduct --> MulMod
subgraph Modular_Arithmetic ["Modular Arithmetic"]
    AddMod
    SubMod
    MulMod
    BarrettReduce
    AddMod --> BarrettReduce
    SubMod --> BarrettReduce
    MulMod --> BarrettReduce
end

subgraph RNS_Arithmetic_Operations ["RNS Arithmetic Operations"]
    Addition
    Subtraction
    Multiplication
    DyadicProduct
end
```

Sources: [native/src/seal/util/polyarithsmallmod.cpp L43-L86](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/polyarithsmallmod.cpp#L43-L86)

 [native/src/seal/util/polyarithsmallmod.cpp L88-L131](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/polyarithsmallmod.cpp#L88-L131)

 [native/src/seal/util/polyarithsmallmod.cpp L197-L224](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/polyarithsmallmod.cpp#L197-L224)

 [native/src/seal/util/uintarithsmallmod.h L114-L130](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarithsmallmod.h#L114-L130)

 [native/src/seal/util/uintarithsmallmod.h L138-L159](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarithsmallmod.h#L138-L159)

 [native/src/seal/util/uintarithsmallmod.h L236-L248](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarithsmallmod.h#L236-L248)

#### Modular Operations

SEAL provides a comprehensive set of modular arithmetic operations implemented in `uintarithsmallmod.h` and `polyarithsmallmod.cpp`:

1. **Modular Addition**: `add_uint_mod` and `add_poly_coeffmod` for element-wise addition
2. **Modular Subtraction**: `sub_uint_mod` and `sub_poly_coeffmod` for element-wise subtraction
3. **Modular Multiplication**: `multiply_uint_mod` and `multiply_poly_scalar_coeffmod` for multiplication
4. **Barrett Reduction**: `barrett_reduce_64` and `barrett_reduce_128` for efficient modular reduction

These operations are optimized to work efficiently with the RNS representation, taking advantage of the parallelism inherent in RNS.

Sources: [native/src/seal/util/uintarithsmallmod.h L114-L130](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarithsmallmod.h#L114-L130)

 [native/src/seal/util/uintarithsmallmod.h L138-L159](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarithsmallmod.h#L138-L159)

 [native/src/seal/util/uintarithsmallmod.h L236-L248](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarithsmallmod.h#L236-L248)

 [native/src/seal/util/polyarithsmallmod.cpp L43-L86](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/polyarithsmallmod.cpp#L43-L86)

 [native/src/seal/util/polyarithsmallmod.cpp L88-L131](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/polyarithsmallmod.cpp#L88-L131)

 [native/src/seal/util/polyarithsmallmod.cpp L197-L224](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/polyarithsmallmod.cpp#L197-L224)

## Integration with Other Components

### RNS and Number Theoretic Transform (NTT)

RNS works closely with the Number Theoretic Transform (NTT) to enable efficient polynomial multiplication in SEAL. The NTT transforms polynomials from coefficient representation to a form where multiplication becomes element-wise multiplication.

```mermaid
flowchart TD

PolyA["Polynomial A (RNS form)"]
PolyA_NTT["Polynomial A (NTT form)"]
PolyB["Polynomial B (RNS form)"]
PolyB_NTT["Polynomial B (NTT form)"]
PolyC_NTT["Polynomial C = A*B (NTT form)"]
PolyC["Polynomial C = A*B (RNS form)"]
subgraph Polynomial_Operations_with_RNS_and_NTT ["Polynomial Operations with RNS and NTT"]
    PolyA
    PolyA_NTT
    PolyB
    PolyB_NTT
    PolyC_NTT
    PolyC
    PolyA -->|ntt_negacyclic_harvey()| PolyA
    PolyB -->|ntt_negacyclic_harvey()| PolyB
end
```

Sources: [native/src/seal/util/ntt.cpp L394-L437](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.cpp#L394-L437)

 [native/src/seal/util/ntt.cpp L453-L474](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.cpp#L453-L474)

 [native/src/seal/util/polyarithsmallmod.cpp L226-L284](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/polyarithsmallmod.cpp#L226-L284)

The `RNSTool` class maintains NTT tables for various bases it uses, allowing for efficient switching between RNS form and NTT form:

* `NTTTables base_Bsk_ntt_tables_`: NTT tables for the extended base Bsk
* `ntt_negacyclic_harvey`: Transforms polynomial to NTT domain
* `inverse_ntt_negacyclic_harvey`: Transforms from NTT domain back to coefficient domain

Sources: [native/src/seal/util/rns.h L250-L254](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.h#L250-L254)

 [native/src/seal/util/ntt.cpp L394-L437](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.cpp#L394-L437)

 [native/src/seal/util/ntt.cpp L453-L474](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.cpp#L453-L474)

### RNS in Homomorphic Encryption Operations

The `RNSTool` class provides specialized operations that are fundamental to homomorphic encryption schemes implemented in SEAL:

```mermaid
flowchart TD

Rescaling["divide_and_round_q_last_inplace()"]
BaseConversion["fastbconv_sk()"]
MontgomeryRed["sm_mrq()"]
Floor["fast_floor()"]
Decrypt["decrypt_scale_and_round()"]
CKKS["CKKS Scheme: Rescaling"]
BFV["BFV Scheme: Decryption"]
BGV["BGV Scheme: Modulus switching"]

    Rescaling --> CKKS
    Rescaling --> BFV
    BaseConversion --> BFV
    MontgomeryRed --> BFV
    Floor --> BGV
    Decrypt --> BGV
subgraph Used_In ["Used In"]
    CKKS
    BFV
    BGV
end

subgraph RNSTool_Operations_for_HE ["RNSTool Operations for HE"]
    Rescaling
    BaseConversion
    MontgomeryRed
    Floor
    Decrypt
end
```

Sources: [native/src/seal/util/rns.cpp L789-L828](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L789-L828)

 [native/src/seal/util/rns.cpp L830-L901](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L830-L901)

 [native/src/seal/util/rns.h L205-L209](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.h#L205-L209)

 [native/src/seal/util/rns.h L211-L218](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.h#L211-L218)

 [native/src/seal/util/rns.h L221-L223](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.h#L221-L223)

 [native/src/seal/util/rns.h L231-L233](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.h#L231-L233)

Key operations include:

1. **Rescaling (divide_and_round_q_last_inplace)**: * Used in the CKKS scheme to scale down ciphertexts and manage precision * Divides by the last prime in the coefficient modulus and rounds
2. **Base Conversion (fastbconv_sk, fastbconv_m_tilde)**: * Converts between different RNS bases * Implements Shenoy-Kumaresan algorithm for efficient conversion
3. **Montgomery Reduction (sm_mrq)**: * Performs Montgomery reduction modulo q * Changes base from Bsk U {m_tilde} to Bsk
4. **Decryption (decrypt_scale_and_round, decrypt_modt)**: * Specialized operations for decryption in BFV and BGV schemes

Sources: [native/src/seal/util/rns.cpp L789-L828](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L789-L828)

 [native/src/seal/util/rns.cpp L830-L901](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L830-L901)

 [native/src/seal/util/rns.h L213-L218](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.h#L213-L218)

 [native/src/seal/util/rns.h L220-L228](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.h#L220-L228)

 [native/src/seal/util/rns.h L231-L244](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.h#L231-L244)

## Summary

The Residue Number System (RNS) implementation in Microsoft SEAL provides the mathematical foundation for efficient operations on large polynomials. Through classes like `RNSBase`, `BaseConverter`, and `RNSTool`, SEAL offers a comprehensive set of RNS operations that enable efficient homomorphic encryption.

The key advantages of using RNS in SEAL are:

1. **Parallelism**: Operations can be performed independently on each residue
2. **Efficiency**: Working with smaller integers improves computational efficiency
3. **Precision Control**: Specialized operations for managing precision in homomorphic encryption

The RNS system integrates closely with other components like the Number Theoretic Transform (NTT) to provide the full suite of operations required for homomorphic encryption.