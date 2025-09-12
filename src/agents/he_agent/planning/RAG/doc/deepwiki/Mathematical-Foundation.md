# Mathematical Foundation

> **Relevant source files**
> * [native/src/seal/util/clang.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/clang.h)
> * [native/src/seal/util/defines.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/defines.h)
> * [native/src/seal/util/dwthandler.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/dwthandler.h)
> * [native/src/seal/util/gcc.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/gcc.h)
> * [native/src/seal/util/msvc.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/msvc.h)
> * [native/src/seal/util/ntt.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.cpp)
> * [native/src/seal/util/ntt.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.h)
> * [native/src/seal/util/polyarithsmallmod.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/polyarithsmallmod.cpp)
> * [native/src/seal/util/polyarithsmallmod.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/polyarithsmallmod.h)
> * [native/src/seal/util/rns.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp)
> * [native/src/seal/util/rns.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.h)
> * [native/src/seal/util/uintarith.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.cpp)
> * [native/src/seal/util/uintarith.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h)
> * [native/src/seal/util/uintarithsmallmod.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarithsmallmod.h)
> * [native/tests/seal/util/uintarith.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/util/uintarith.cpp)

This page provides an overview of the core mathematical concepts and components that form the foundation of the Microsoft SEAL library. These mathematical components enable the efficient implementation of homomorphic encryption schemes, allowing secure computations on encrypted data. For more detailed information on specific components, please see the dedicated pages for [Residue Number System (RNS)](/microsoft/SEAL/4.1-residue-number-system-(rns)), [Number Theoretic Transform (NTT)](/microsoft/SEAL/4.2-number-theoretic-transform-(ntt)), and [Modular Arithmetic](/microsoft/SEAL/4.3-modular-arithmetic).

## Core Mathematical Components

The Microsoft SEAL library relies on several key mathematical components to implement homomorphic encryption efficiently:

```mermaid
flowchart TD

Root["Mathematical Foundation"]
MA["Modular Arithmetic"]
RNS["Residue Number System (RNS)"]
NTT["Number Theoretic Transform (NTT)"]
PA["Polynomial Arithmetic"]
HE["Homomorphic Encryption Schemes"]
BFV["BFV Scheme"]
BGV["BGV Scheme"]
CKKS["CKKS Scheme"]

    Root --> MA
    Root --> RNS
    Root --> NTT
    Root --> PA
    MA --> RNS
    MA --> NTT
    MA --> PA
    RNS --> PA
    NTT --> PA
    PA --> HE
    HE --> BFV
    HE --> BGV
    HE --> CKKS
```

Sources:

* [native/src/seal/util/uintarithsmallmod.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarithsmallmod.h)
* [native/src/seal/util/rns.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.h)
* [native/src/seal/util/ntt.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.h)
* [native/src/seal/util/polyarithsmallmod.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/polyarithsmallmod.h)

### Modular Arithmetic

Modular arithmetic forms the foundation of all cryptographic operations in SEAL. It provides efficient implementations of basic arithmetic operations (addition, subtraction, multiplication) performed modulo a specified value.

Key features of SEAL's modular arithmetic implementation include:

1. **Barrett Reduction**: An efficient algorithm for computing modular reduction without division. ``` uint64_t barrett_reduce_64(uint64_t input, const Modulus &modulus) ```
2. **Montgomery Reduction**: Used for efficient modular multiplication.
3. **Lazy Reduction**: Defers modular reduction operations to improve performance.

The modular arithmetic operations are optimized for different hardware platforms through compiler-specific intrinsics defined in [native/src/seal/util/defines.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/defines.h)

 [native/src/seal/util/msvc.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/msvc.h)

 [native/src/seal/util/gcc.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/gcc.h)

 and [native/src/seal/util/clang.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/clang.h)

Sources:

* [native/src/seal/util/uintarithsmallmod.h L166-L204](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarithsmallmod.h#L166-L204)
* [native/src/seal/util/uintarithsmallmod.h L210-L230](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarithsmallmod.h#L210-L230)
* [native/src/seal/util/uintarithsmallmod.h L236-L248](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarithsmallmod.h#L236-L248)

### Residue Number System (RNS)

The Residue Number System is used to represent large integers as vectors of smaller integers, which enables more efficient arithmetic operations. This is particularly important for homomorphic encryption, which requires operations on very large polynomials with large coefficients.

In SEAL, the RNS is implemented through several classes:

1. **RNSBase**: Represents a base of coprime moduli used in RNS operations.
2. **BaseConverter**: Enables conversion between different RNS bases.
3. **RNSTool**: Provides utility functions for RNS operations.

These components allow SEAL to efficiently implement large-integer arithmetic by decomposing operations into parallel operations on smaller integers.

```mermaid
classDiagram
    class RNSBase {
        +size() : : size_t
        +base() : : Modulus
        +decompose(uint64_t*, MemoryPoolHandle)
        +compose(uint64_t*, MemoryPoolHandle)
    }
    class BaseConverter {
        +fast_convert(ConstCoeffIter, CoeffIter, MemoryPoolHandle)
        +fast_convert_array(ConstRNSIter, RNSIter, MemoryPoolHandle)
        +exact_convert_array(ConstRNSIter, CoeffIter, MemoryPoolHandle)
    }
    class RNSTool {
        +divide_and_round_q_last_inplace(RNSIter, MemoryPoolHandle)
        +fastbconv_sk(ConstRNSIter, RNSIter, MemoryPoolHandle)
        +sm_mrq(ConstRNSIter, RNSIter, MemoryPoolHandle)
        +fast_floor(ConstRNSIter, RNSIter, MemoryPoolHandle)
    }
    RNSTool -- RNSBase : uses
    RNSTool -- BaseConverter : uses
```

Sources:

* [native/src/seal/util/rns.h L22-L127](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.h#L22-L127)
* [native/src/seal/util/rns.h L129-L188](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.h#L129-L188)
* [native/src/seal/util/rns.h L190-L401](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.h#L190-L401)
* [native/src/seal/util/rns.cpp L18-L177](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L18-L177)

### Number Theoretic Transform (NTT)

The Number Theoretic Transform is a specialized variant of the Discrete Fourier Transform (DFT) that operates over finite fields. It transforms polynomials from coefficient representation to evaluation representation, which enables efficient polynomial multiplication—a core operation in homomorphic encryption.

SEAL implements NTT using Harvey's algorithm, which offers significant performance improvements over naive NTT implementations. The key components include:

1. **NTTTables**: Precomputes and stores values needed for NTT operations.
2. **ntt_negacyclic_harvey**: Forward NTT transformation.
3. **inverse_ntt_negacyclic_harvey**: Inverse NTT transformation.

```mermaid
classDiagram
    class NTTTables {
        +get_root() : : uint64_t
        +get_from_root_powers() : : MultiplyUIntModOperand
        +get_from_inv_root_powers() : : MultiplyUIntModOperand
        +modulus() : : Modulus
        +coeff_count_power() : : int
    }
    class DWTHandler {
        +transform_to_rev(ValueType*, int, RootType*, ScalarType*)
        +transform_from_rev(ValueType*, int, RootType*, ScalarType*)
    }
    NTTTables -- DWTHandler : uses
```

SEAL optimizes NTT operations further by optionally using Intel HEXL (Hardware Enabled Acceleration Library) when available.

Sources:

* [native/src/seal/util/ntt.h L69-L183](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.h#L69-L183)
* [native/src/seal/util/ntt.cpp L229-L267](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.cpp#L229-L267)
* [native/src/seal/util/ntt.cpp L394-L436](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.cpp#L394-L436)
* [native/src/seal/util/dwthandler.h L74-L356](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/dwthandler.h#L74-L356)

### Polynomial Arithmetic

Polynomial arithmetic is essential for homomorphic encryption, as the encryption schemes are based on polynomial rings. SEAL implements efficient operations on polynomials using modular arithmetic, RNS representation, and NTT.

Key polynomial operations include:

1. **Addition and Subtraction**: `add_poly_coeffmod` and `sub_poly_coeffmod`.
2. **Multiplication**: `multiply_poly_scalar_coeffmod` and `dyadic_product_coeffmod`.
3. **NTT-based multiplication**: Using NTT to transform polynomials, perform point-wise multiplication, and inverse transform.

These operations support the core functionality of the homomorphic encryption schemes in SEAL.

Sources:

* [native/src/seal/util/polyarithsmallmod.h L21-L75](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/polyarithsmallmod.h#L21-L75)
* [native/src/seal/util/polyarithsmallmod.h L162-L248](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/polyarithsmallmod.h#L162-L248)
* [native/src/seal/util/polyarithsmallmod.cpp L18-L321](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/polyarithsmallmod.cpp#L18-L321)

## Integration in Homomorphic Encryption

The mathematical components described above are integrated to implement three homomorphic encryption schemes in SEAL:

1. **BFV (Brakerski/Fan-Vercauteren)**: Uses integer arithmetic for exact computation.
2. **BGV (Brakerski-Gentry-Vaikuntanathan)**: Uses integer arithmetic for exact computation.
3. **CKKS (Cheon-Kim-Kim-Song)**: Uses approximate arithmetic for floating-point computation.

```mermaid
flowchart TD

MA["Modular Arithmetic"]
PA["Polynomial Arithmetic"]
RNS["Residue Number System"]
NTT["Number Theoretic Transform"]
KeyGen["Key Generation"]
Encrypt["Encryption"]
Decrypt["Decryption"]
Eval["Evaluation"]
Add["Addition"]
Mult["Multiplication"]
Rotate["Rotation"]
Relin["Relinearization"]

    PA --> KeyGen
    PA --> Encrypt
    PA --> Decrypt
    PA --> Eval
    Eval --> Add
    Eval --> Mult
    Eval --> Rotate
    Eval --> Relin
subgraph Homomorphic_Operations ["Homomorphic Operations"]
    Add
    Mult
    Rotate
    Relin
end

subgraph Scheme_Implementation ["Scheme Implementation"]
    KeyGen
    Encrypt
    Decrypt
    Eval
end

subgraph Mathematical_Operations ["Mathematical Operations"]
    MA
    PA
    RNS
    NTT
    MA --> PA
    RNS --> PA
    NTT --> PA
end
```

Sources:

* [native/src/seal/util/rns.cpp L564-L565](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L564-L565)
* [native/src/seal/util/rns.cpp L578-L766](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.cpp#L578-L766)

## Performance Optimizations

SEAL implements various optimizations to enhance the performance of the mathematical operations:

1. **Compiler-Specific Intrinsics**: Uses hardware-specific intrinsics for basic arithmetic operations. ``` #define SEAL_MULTIPLY_UINT64_HW64(operand1, operand2, hw64) _umul128(operand1, operand2, hw64); ```
2. **Lazy Reduction Techniques**: Defers modular reductions to improve performance. ``` uint64_t multiply_uint_mod_lazy(uint64_t x, MultiplyUIntModOperand y, const Modulus &modulus) ```
3. **Memory Management**: Efficient memory allocation and deallocation for large arrays.
4. **Parallelization**: Various operations are designed to be parallelizable.
5. **Intel HEXL Integration**: Optional use of Intel HEXL for hardware-accelerated operations.

Sources:

* [native/src/seal/util/defines.h L93-L205](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/defines.h#L93-L205)
* [native/src/seal/util/msvc.h L60-L96](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/msvc.h#L60-L96)
* [native/src/seal/util/gcc.h L39-L76](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/gcc.h#L39-L76)
* [native/src/seal/util/clang.h L31-L68](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/clang.h#L31-L68)
* [native/src/seal/util/uintarith.h L35-L97](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h#L35-L97)

## Code Organization

The mathematical foundation of SEAL is implemented across several key files:

```mermaid
flowchart TD

defines["defines.h"]
uintcore["uintcore.h"]
uintarith["uintarith.h/cpp"]
uintarithsmallmod["uintarithsmallmod.h"]
polyarithsmallmod["polyarithsmallmod.h/cpp"]
rns["rns.h/cpp"]
ntt["ntt.h/cpp"]
dwthandler["dwthandler.h"]

    uintarith --> uintarithsmallmod
subgraph Mathematical_Components ["Mathematical Components"]
    uintarithsmallmod
    polyarithsmallmod
    rns
    ntt
    dwthandler
    uintarithsmallmod --> polyarithsmallmod
    uintarithsmallmod --> rns
    uintarithsmallmod --> ntt
    ntt --> dwthandler
end

subgraph Core_Utilities ["Core Utilities"]
    defines
    uintcore
    uintarith
    defines --> uintcore
    defines --> uintarith
    uintcore --> uintarith
end
```

The implementation uses a layered approach, with basic unsigned integer arithmetic (`uintarith`) providing a foundation for modular arithmetic (`uintarithsmallmod`), which in turn supports higher-level components like RNS, NTT, and polynomial arithmetic.

Sources:

* [native/src/seal/util/defines.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/defines.h)
* [native/src/seal/util/uintarith.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h)
* [native/src/seal/util/uintarithsmallmod.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarithsmallmod.h)
* [native/src/seal/util/polyarithsmallmod.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/polyarithsmallmod.h)
* [native/src/seal/util/rns.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/rns.h)
* [native/src/seal/util/ntt.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/ntt.h)
* [native/src/seal/util/dwthandler.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/dwthandler.h)

## Conclusion

The mathematical foundation of Microsoft SEAL provides the essential building blocks for implementing efficient homomorphic encryption. The carefully designed and optimized components—modular arithmetic, RNS, NTT, and polynomial arithmetic—work together to enable secure computation on encrypted data with reasonable performance.

Understanding these mathematical components is crucial for using SEAL effectively, extending its functionality, and optimizing its performance for specific applications. For more detailed information on each component, please refer to their dedicated wiki pages.