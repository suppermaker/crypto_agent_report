# Polynomial and Modular Arithmetic

> **Relevant source files**
> * [native/src/seal/evaluator.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp)
> * [native/src/seal/evaluator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h)
> * [native/src/seal/util/dwthandler.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/dwthandler.h)
> * [native/src/seal/util/iterator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h)
> * [native/src/seal/util/ntt.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.cpp)
> * [native/src/seal/util/ntt.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/ntt.h)
> * [native/src/seal/util/polyarithsmallmod.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.cpp)
> * [native/src/seal/util/polyarithsmallmod.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.h)
> * [native/src/seal/util/rns.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.cpp)
> * [native/src/seal/util/rns.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rns.h)
> * [native/src/seal/util/uintarithsmallmod.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarithsmallmod.cpp)
> * [native/src/seal/util/uintarithsmallmod.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarithsmallmod.h)

This page documents the low-level polynomial and modular arithmetic operations that form the computational foundation of Microsoft SEAL. These operations are implemented in the `seal::util` namespace and provide efficient primitives for coefficient-wise polynomial operations and modular arithmetic with large 64-bit primes. This page also covers the iterator abstraction system that enables clean, efficient traversal of SEAL's nested polynomial data structures.

For information about the Residue Number System (RNS) that uses these operations for multi-prime arithmetic, see [5.1](/pfsongzw/SEAL/5.1-residue-number-system-(rns)). For information about the Number Theoretic Transform (NTT) that accelerates polynomial multiplication, see [5.2](/pfsongzw/SEAL/5.2-number-theoretic-transform-(ntt)). For rotation operations that use polynomial arithmetic, see [5.4](/pfsongzw/SEAL/5.4-galois-automorphisms-and-rotations).

## Overview of Arithmetic Layers

SEAL's arithmetic operations are organized in three layers, from lowest to highest level:

```mermaid
flowchart TD

subgraph Layer_1_Modular_Arithmetic_Primitives ["Layer 1: Modular Arithmetic Primitives"]
end

subgraph Layer_2_Polynomial_Operations ["Layer 2: Polynomial Operations"]
end

subgraph Layer_3_HighLevel_Operations ["Layer 3: High-Level Operations"]
end

EVAL["Evaluator::add_inplaceEvaluator::multiply_inplaceEvaluator::relinearize_inplace"]
POLY_ADD["add_poly_coeffmodOperates on full polynomials"]
POLY_MUL["dyadic_product_coeffmodElement-wise multiplication"]
POLY_NEG["negate_poly_coeffmodNegate all coefficients"]
POLY_SCALAR["multiply_poly_scalar_coeffmodScalar multiplication"]
ADD_MOD["add_uint_moda + b mod p"]
MUL_MOD["multiply_uint_moda * b mod p"]
BARRETT["barrett_reduce_64barrett_reduce_128"]
PRECOMP["MultiplyUIntModOperandPrecomputed quotients"]
```

**Sources:** [native/src/seal/evaluator.cpp L1-L900](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L1-L900)

 [native/src/seal/util/polyarithsmallmod.h L1-L650](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.h#L1-L650)

 [native/src/seal/util/uintarithsmallmod.h L1-L456](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarithsmallmod.h#L1-L456)

## Modular Arithmetic Primitives

The modular arithmetic layer provides operations on 64-bit unsigned integers modulo primes up to 61 bits. All operations are optimized for the constraint that SEAL's coefficient moduli are primes less than 2^61.

### Barrett Reduction

Barrett reduction is the core modular reduction algorithm used throughout SEAL. It avoids expensive division operations by precomputing quotient information.

```mermaid
flowchart TD

subgraph Barrett_Reduction_for_64bit_Input ["Barrett Reduction for 64-bit Input"]
end

INPUT64["Input: x (64-bit)"]
MUL64["Multiply high 64 bits:tmp1 = (x * const_ratio[1]) >> 64"]
CONST64["Precomputed:const_ratio[1]≈ 2^64 / modulus"]
SUB64["Barrett subtraction:tmp = x - tmp1 * modulus"]
COND64["Conditional subtraction:result = tmp >= modulus ? tmp - modulus : tmp"]

    INPUT64 --> MUL64
    CONST64 --> MUL64
    MUL64 --> SUB64
    SUB64 --> COND64
```

The `barrett_reduce_64` function reduces a 64-bit integer modulo a prime p < 2^61:

```
result = x mod p
```

Implementation: [native/src/seal/util/uintarithsmallmod.h L210-L230](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarithsmallmod.h#L210-L230)

For 128-bit inputs (e.g., products of two 64-bit numbers), `barrett_reduce_128` performs a similar computation using a 128-bit precomputed ratio:

**Sources:** [native/src/seal/util/uintarithsmallmod.h L166-L230](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarithsmallmod.h#L166-L230)

### Basic Modular Operations

All basic modular arithmetic operations assume inputs are already reduced modulo the given prime (i.e., less than the modulus value).

| Operation | Function | Input Constraints | Description |
| --- | --- | --- | --- |
| Addition | `add_uint_mod(a, b, modulus)` | `a + b < 2 * modulus` | Returns `(a + b) mod p` |
| Subtraction | `sub_uint_mod(a, b, modulus)` | `a, b < modulus` | Returns `(a - b) mod p` |
| Multiplication | `multiply_uint_mod(a, b, modulus)` | `a, b < modulus` | Returns `(a * b) mod p` |
| Negation | `negate_uint_mod(a, modulus)` | `a < modulus` | Returns `(-a) mod p` |

**Implementation details:**

* Addition uses conditional subtraction to avoid full modular reduction
* Subtraction uses conditional addition to handle underflow
* Multiplication computes full 128-bit product then applies Barrett reduction
* All operations are branchless when compiled with appropriate optimization flags

**Sources:** [native/src/seal/util/uintarithsmallmod.h L22-L159](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarithsmallmod.h#L22-L159)

### MultiplyUIntModOperand Optimization

For repeated multiplications by the same value, SEAL precomputes a quotient to accelerate Barrett reduction:

```mermaid
flowchart TD

subgraph Optimized_Multiplication ["Optimized Multiplication"]
end

subgraph Standard_Multiplication ["Standard Multiplication"]
end

OPT_A["x: uint64_t"]
OPT_HIGH["High multiply: tmp1 = (x * y.quotient) >> 64"]
OPT_B["y: MultiplyUIntModOperand{operand, quotient}"]
OPT_COMP["Compute: tmp2 = y.operand * x - tmp1 * p"]
OPT_COND["Conditional subtract: result = tmp2 >= p ? tmp2 - p : tmp2"]
OPT_RES["Result: uint64_t"]
STD_A["operand1: uint64_t"]
STD_MUL["Full 128-bit multiplyBarrett reduce with const_ratio"]
STD_B["operand2: uint64_t"]
STD_RES["Result: uint64_t"]
```

The `MultiplyUIntModOperand` struct stores:

* `operand`: the value to multiply (< modulus)
* `quotient`: precomputed `(operand << 64) / modulus`

This optimization is used extensively for:

* NTT twiddle factors (powers of roots of unity)
* RNS base conversion coefficients
* Repeated scalar multiplications

**Sources:** [native/src/seal/util/uintarithsmallmod.h L255-L306](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarithsmallmod.h#L255-L306)

### Specialized Operations

Additional optimized operations for specific use cases:

| Operation | Function | Description |
| --- | --- | --- |
| Multiply-accumulate | `multiply_add_uint_mod(a, b, c, modulus)` | Returns `(a * b + c) mod p` |
| Exponentiation | `exponentiate_uint_mod(base, exp, modulus)` | Returns `base^exp mod p` using binary exponentiation |
| Dot product | `dot_product_mod(arr1, arr2, count, modulus)` | Returns `Σ(arr1[i] * arr2[i]) mod p` with batched reduction |
| Modular inverse | `try_invert_uint_mod(a, modulus, result)` | Computes `a^(-1) mod p` using extended Euclidean algorithm |

**Sources:** [native/src/seal/util/uintarithsmallmod.h L407-L453](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarithsmallmod.h#L407-L453)

 [native/src/seal/util/uintarithsmallmod.cpp L18-L176](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarithsmallmod.cpp#L18-L176)

## Polynomial Arithmetic Operations

Polynomial operations work on arrays of coefficients, where each coefficient is a 64-bit integer modulo a prime. All operations support three levels of granularity through function overloading.

### Operation Granularity Levels

```mermaid
flowchart TD

subgraph Level_3_Array_of_Polynomials_PolyIter ["Level 3: Array of Polynomials PolyIter"]
end

subgraph Level_2_Full_RNS_Polynomial_RNSIter ["Level 2: Full RNS Polynomial RNSIter"]
end

subgraph Level_1_Single_RNS_Component_CoeffIter ["Level 1: Single RNS Component CoeffIter"]
end

COEFF_OP["add_poly_coeffmodoperand1: CoeffIteroperand2: CoeffItercoeff_count: size_tmodulus: Modulusresult: CoeffIter"]
RNS_OP["add_poly_coeffmodoperand1: RNSIteroperand2: RNSItercoeff_modulus_size: size_tmodulus: ModulusIterresult: RNSIter"]
POLY_OP["add_poly_coeffmodoperand1: PolyIteroperand2: PolyItersize: size_tmodulus: ModulusIterresult: PolyIter"]
```

**Sources:** [native/src/seal/util/polyarithsmallmod.h L1-L650](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.h#L1-L650)

### Core Polynomial Operations

#### Coefficient-wise Arithmetic

These operations treat polynomials as vectors and perform element-wise modular operations:

**`add_poly_coeffmod`** - Adds two polynomials coefficient-wise:

```
result[i] = (operand1[i] + operand2[i]) mod p  for i = 0..coeff_count-1
```

**`sub_poly_coeffmod`** - Subtracts two polynomials coefficient-wise:

```
result[i] = (operand1[i] - operand2[i]) mod p  for i = 0..coeff_count-1
```

**`negate_poly_coeffmod`** - Negates all coefficients:

```
result[i] = (-operand[i]) mod p  for i = 0..coeff_count-1
```

**`dyadic_product_coeffmod`** - Element-wise multiplication (Hadamard product):

```
result[i] = (operand1[i] * operand2[i]) mod p  for i = 0..coeff_count-1
```

This operation is used for:

* Computing ciphertext products in NTT form
* Component-wise multiplication in RNS representation
* Tiled multiplication optimizations (as seen in BFV/BGV/CKKS multiply)

**Sources:** [native/src/seal/util/polyarithsmallmod.cpp L18-L284](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.cpp#L18-L284)

#### Scalar Operations

Operations involving a scalar value applied to all coefficients:

**`add_poly_scalar_coeffmod`** - Adds scalar to each coefficient:

```
result[i] = (poly[i] + scalar) mod p
```

**`multiply_poly_scalar_coeffmod`** - Multiplies all coefficients by scalar:

```
result[i] = (poly[i] * scalar) mod p
```

Uses `MultiplyUIntModOperand` for the scalar to optimize repeated multiplications.

**Sources:** [native/src/seal/util/polyarithsmallmod.cpp L133-L224](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.cpp#L133-L224)

#### Special Operations

**`modulo_poly_coeffs`** - Reduces all coefficients modulo the given modulus:

```
result[i] = poly[i] mod p
```

**`poly_infty_norm_coeffmod`** - Computes infinity norm (maximum absolute coefficient value):

```
result = max(|poly[i]|) where coefficients are in symmetric representation [-p/2, p/2]
```

**`negacyclic_shift_poly_coeffmod`** - Performs negacyclic shift:

```
For shift s:
  result[i] = poly[(i-s) mod N]           if (i-s) >= 0
  result[i] = -poly[(i-s+N) mod N]        if (i-s) < 0
```

This operation is fundamental to Galois automorphisms and rotations.

**Sources:** [native/src/seal/util/polyarithsmallmod.cpp L18-L370](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.cpp#L18-L370)

### Intel HEXL Acceleration

When SEAL is compiled with Intel HEXL support (`SEAL_USE_INTEL_HEXL`), many polynomial operations are automatically dispatched to optimized AVX-512 implementations:

| Operation | HEXL Function |
| --- | --- |
| `modulo_poly_coeffs` | `intel::hexl::EltwiseReduceMod` |
| `add_poly_coeffmod` | `intel::hexl::EltwiseAddMod` |
| `sub_poly_coeffmod` | `intel::hexl::EltwiseSubMod` |
| `multiply_poly_scalar_coeffmod` | `intel::hexl::EltwiseFMAMod` |
| `dyadic_product_coeffmod` | `intel::hexl::EltwiseMultMod` |

**Sources:** [native/src/seal/util/polyarithsmallmod.cpp L8-L284](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.cpp#L8-L284)

## Iterator Abstraction

SEAL uses a three-level iterator hierarchy to traverse the nested structure of ciphertext data efficiently. This abstraction enables generic algorithms that work at different levels of granularity.

### Three-Level Iterator Hierarchy

```mermaid
flowchart TD

CIPHER["Ciphertext Data StructureMultiple polynomials in memory"]
POLYITER["PolyIterIterates over polynomialssize = number of polynomials (e.g., 2 for fresh ciphertext)"]
RNSITER["RNSIterIterates over RNS componentscoeff_modulus_size = number of primes"]
COEFFITER["CoeffIterIterates over coefficientspoly_modulus_degree = N"]
UINT64["uint64_tIndividual coefficient value"]

    CIPHER --> POLYITER
    POLYITER --> RNSITER
    RNSITER --> COEFFITER
    COEFFITER --> UINT64
```

**Memory layout traversed:**

```
Ciphertext with size=2, coeff_modulus_size=3, poly_modulus_degree=4096:

[Polynomial 0, RNS component 0, coefficients 0..4095]
[Polynomial 0, RNS component 1, coefficients 0..4095]
[Polynomial 0, RNS component 2, coefficients 0..4095]
[Polynomial 1, RNS component 0, coefficients 0..4095]
[Polynomial 1, RNS component 1, coefficients 0..4095]
[Polynomial 1, RNS component 2, coefficients 0..4095]
```

**Sources:** [native/src/seal/util/iterator.h L28-L284](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h#L28-L284)

### Iterator Types

#### Basic Iterator Types

| Iterator | Template | Dereferences To | Usage |
| --- | --- | --- | --- |
| `CoeffIter` | `PtrIter<uint64_t *>` | `uint64_t &` | Traverse coefficients in a single RNS component |
| `ConstCoeffIter` | `PtrIter<const uint64_t *>` | `const uint64_t &` | Read-only coefficient access |
| `RNSIter` | Custom class | `CoeffIter` | Traverse RNS components of a polynomial |
| `ConstRNSIter` | Custom class | `ConstCoeffIter` | Read-only RNS component access |
| `PolyIter` | Custom class | `RNSIter` | Traverse polynomials in a ciphertext |
| `ConstPolyIter` | Custom class | `ConstRNSIter` | Read-only polynomial access |

**Sources:** [native/src/seal/util/iterator.h L289-L323](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h#L289-L323)

#### Specialized Iterator Types

**`PtrIter<T *>`** - Simple pointer wrapper that increments by 1:

```
T *ptr;  // Wrapped pointer
*ptrIter;  // Returns T &
ptrIter++;  // Advances ptr by 1
```

**`StrideIter<T *>`** - Pointer wrapper with custom stride:

```
T *ptr;
size_t stride;
*strideIter;  // Returns T &
strideIter++;  // Advances ptr by stride
```

`RNSIter` is similar to `StrideIter<uint64_t *>` with stride = `poly_modulus_degree`.

**Sources:** [native/src/seal/util/iterator.h L587-L1020](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h#L587-L1020)

#### Utility Iterators

**`SeqIter<T>`** - Sequence iterator for indexing:

```
SeqIter<size_t> idx = seq_iter(0);
*idx;      // Returns 0
idx++;
*idx;      // Returns 1
```

**`ReverseIter<SEALIter>`** - Reverses iteration direction:

```
auto rev = reverse_iter(some_iter);
rev++;  // Moves backwards through the container
```

**Sources:** [native/src/seal/util/iterator.h L416-L580](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h#L416-L580)

### Iterator Composition with IterTuple

`IterTuple<...>` zips multiple iterators together, enabling parallel iteration:

```mermaid
flowchart TD

subgraph Dereferenced_Value ["Dereferenced Value"]
end

subgraph Combined_with_IterTuple ["Combined with IterTuple"]
end

subgraph Three_Separate_Iterators ["Three Separate Iterators"]
end

IT1["PolyIter iter1(source1)"]
IT2["PolyIter iter2(source2)"]
IT3["PolyIter result(destination)"]
TUPLE["IterTuple<PolyIter, PolyIter, PolyIter>tuple_iter = iter(source1, source2, destination)"]
DEREFTUPLE["std::tuple<RNSIter, RNSIter, RNSIter>*tuple_iter"]

    IT1 --> TUPLE
    IT2 --> TUPLE
    IT3 --> TUPLE
    TUPLE --> DEREFTUPLE
```

**Creating IterTuples:**

```
// Manual construction
IterTuple<PolyIter, PolyIter> I(encrypted1, encrypted2);

// Using iter() helper (recommended)
auto I = iter(encrypted1, encrypted2, destination);
```

**Accessing components:**

```
auto tuple_iter = iter(encrypted1, encrypted2, destination);
// Access using get<index>
get<0>(tuple_iter);  // Returns first iterator
get<1>(tuple_iter);  // Returns second iterator
get<2>(tuple_iter);  // Returns third iterator

// Dereference and access
auto dereferenced = *tuple_iter;  // Returns std::tuple<RNSIter, RNSIter, RNSIter>
get<0>(dereferenced);  // Returns RNSIter from first polynomial
```

**Nested access:**

```
// For nested IterTuples, use multi-index get<>
auto J = iter(I, destination);  // J is IterTuple<IterTuple<...>, PolyIter>
get<0, 0>(J);  // Access first element of nested tuple
get<0, 1>(J);  // Access second element of nested tuple
```

**Sources:** [native/src/seal/util/iterator.h L103-L177](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h#L103-L177)

 [native/src/seal/util/iterator.h L1545-L1820](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h#L1545-L1820)

### Creating Iterators

The `iter()` function is the primary way to create iterators and automatically deduces the correct iterator type:

```mermaid
flowchart TD

subgraph Output_Types ["Output Types"]
end

subgraph Iterator_Creation ["Iterator Creation"]
end

subgraph Input_Types ["Input Types"]
end

CT["Ciphertext &"]
PTR["uint64_t *"]
VEC["std::vector<T>"]
ARITH["Arithmetic type(int, size_t)"]
SEALITR["Existing SEALIter"]
ITER["iter(...) function"]
POLYITR["PolyIter orConstPolyIter"]
PTRITR["PtrIter<T *>"]
SEQITR["SeqIter<T>"]
COPY["Copy of input"]
TUPLE["IterTuple<...>"]

    CT --> ITER
    PTR --> ITER
    VEC --> ITER
    ARITH --> ITER
    SEALITR --> ITER
    ITER --> POLYITR
    ITER --> PTRITR
    ITER --> SEQITR
    ITER --> COPY
    ITER --> TUPLE
```

**Examples:**

```
// From Ciphertext
auto poly_iter = iter(encrypted);  // Returns PolyIter

// From raw pointer
uint64_t *data = ...;
auto ptr_iter = iter(data);  // Returns PtrIter<uint64_t *>

// From arithmetic type (for indexing)
auto idx = iter(0);  // Returns SeqIter<int>

// Multiple arguments create IterTuple
auto tuple = iter(encrypted1, encrypted2, destination);
// Returns IterTuple<PolyIter, PolyIter, PolyIter>
```

**Sources:** [native/src/seal/util/iterator.h L162-L177](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h#L162-L177)

 [native/src/seal/util/iterator.h L1821-L2070](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h#L1821-L2070)

### Allocation Macros for Iterators

SEAL provides macros to allocate temporary buffers and create iterators in one step, reducing boilerplate and preventing size mismatches:

| Macro | Iterator Type | Description |
| --- | --- | --- |
| `SEAL_ALLOCATE_GET_COEFF_ITER(name, count, pool)` | `CoeffIter` | Allocate `count` coefficients |
| `SEAL_ALLOCATE_GET_RNS_ITER(name, count, size, pool)` | `RNSIter` | Allocate `size` RNS components of `count` coefficients |
| `SEAL_ALLOCATE_GET_POLY_ITER(name, num, count, size, pool)` | `PolyIter` | Allocate `num` polynomials |
| `SEAL_ALLOCATE_GET_STRIDE_ITER(name, T, count, stride, pool)` | `StrideIter<T *>` | Allocate with custom stride |
| `SEAL_ALLOCATE_ZERO_GET_*` variants | Same as above | Zero-initialize allocated memory |

**Example usage from BFV multiply:**

```
// Instead of error-prone:
// auto temp_alloc(allocate_poly_array(dest_size, coeff_count, base_q_size, pool));
// PolyIter temp(temp_alloc.get(), coeff_count, base_q_size);

// Use macro:
SEAL_ALLOCATE_ZERO_GET_POLY_ITER(temp_dest_q, dest_size, coeff_count, base_q_size, pool);
```

**Sources:** [native/src/seal/util/iterator.h L270-L284](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h#L270-L284)

### SEAL_ITERATE Macro

The `SEAL_ITERATE` macro is the primary pattern for using iterators. It expands to `std::for_each_n` in C++17:

```
SEAL_ITERATE(iterator, count, lambda_function);
```

**Example from evaluator addition:**

```
// Add polynomials coefficient-wise
SEAL_ITERATE(iter(operand1, operand2, result), coeff_count, [&](auto I) {
    get<2>(I) = add_uint_mod(get<0>(I), get<1>(I), modulus);
});
```

**Nested iteration example from BFV multiply:**

```
SEAL_ITERATE(iter(encrypted1_q, encrypted2_q, base_q, temp_dest_q), dest_size, [&](auto I) {
    SEAL_ITERATE(iter(get<0>(I), get<1>(I), get<2>(I), get<3>(I)), base_q_size, [&](auto J) {
        SEAL_ALLOCATE_GET_COEFF_ITER(temp, coeff_count, pool);
        dyadic_product_coeffmod(get<0>(J), get<1>(J), coeff_count, get<2>(J), temp);
        add_poly_coeffmod(temp, get<3>(J), coeff_count, get<2>(J), get<3>(J));
    });
});
```

**Sources:** [native/src/seal/util/iterator.h L189-L244](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h#L189-L244)

 [native/src/seal/evaluator.cpp L496-L541](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L496-L541)

## Usage Patterns in Evaluator

Here are common patterns showing how polynomial and modular arithmetic operations are used in high-level operations:

### Pattern 1: Ciphertext Addition

```mermaid
flowchart TD

subgraph add_poly_coeffmod_Implementation ["add_poly_coeffmod Implementation"]
end

subgraph Evaluatoradd_inplace ["Evaluator::add_inplace"]
end

VERIFY["Verify parametersCheck parms_id, NTT form, scale"]
RESIZE["Resize encrypted1to max(size1, size2)"]
ADD_POLY["add_poly_coeffmod(encrypted1, encrypted2, min_count, coeff_modulus, encrypted1)"]
COPY["Copy remainingpolynomials if needed"]
ITER["SEAL_ITERATE overPolyIter pairs"]
RNS_ITER["For each RNS component"]
COEFF_ADD["For each coefficient:add_uint_mod"]

    VERIFY --> RESIZE
```

**Sources:** [native/src/seal/evaluator.cpp L155-L240](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L155-L240)

### Pattern 2: Dyadic Product in Multiplication

From CKKS/BGV multiplication, tiled for cache efficiency:

```mermaid
flowchart TD

subgraph dyadic_product_coeffmod_on_Tile ["dyadic_product_coeffmod on Tile"]
end

subgraph Multiplication_Loop_tile_size256 ["Multiplication Loop tile_size=256"]
end

SETUP["Setup RNSIterfor each RNS component"]
OUTER["Outer loop: coeff_modulus_size iterations"]
INNER["Inner loop: num_tiles iterationsProcess 256 coefficients at a time"]
DYADIC["dyadic_product_coeffmodon tile_size coefficients"]
ADD["add_poly_coeffmodaccumulate result"]
ELEM["Element-wise multiply:result[i] = op1[i] * op2[i] mod p"]
BARRETT["Barrett reductionon each product"]

    SETUP --> OUTER
    OUTER --> INNER
    INNER --> DYADIC
    DYADIC --> ADD
    ADD --> INNER
    INNER --> OUTER
    ELEM --> BARRETT
    DYADIC --> ELEM
```

**Sources:** [native/src/seal/evaluator.cpp L604-L663](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L604-L663)

### Pattern 3: Polynomial Scalar Multiplication

Used in BGV correction factor balancing:

```mermaid
flowchart TD

subgraph multiply_poly_scalar_coeffmod ["multiply_poly_scalar_coeffmod"]
end

subgraph BGV_Correction_Factor_Adjustment ["BGV Correction Factor Adjustment"]
end

BALANCE["balance_correction_factorsCompute e1, e2, f"]
MUL1["multiply_poly_scalar_coeffmod(encrypted1, e1, coeff_modulus, encrypted1)"]
MUL2["multiply_poly_scalar_coeffmod(encrypted2, e2, coeff_modulus, encrypted2_copy)"]
UPDATE["Update correction_factor = f"]
RECURSE["Recursively call add_inplacewith balanced ciphertexts"]
SCALAR_SETUP["Convert scalar toMultiplyUIntModOperand"]
ITERATE["SEAL_ITERATE over coefficients"]
MUL_MOD["multiply_uint_mod(coeff, scalar, modulus)"]

    BALANCE --> MUL1
    BALANCE --> MUL2
    MUL1 --> UPDATE
    MUL2 --> UPDATE
    UPDATE --> RECURSE
```

**Sources:** [native/src/seal/evaluator.cpp L197-L231](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L197-L231)

### Pattern 4: Negacyclic Shift for Rotations

Used in Galois key switching:

```
// Conceptual flow (actual implementation in galois.cpp)
// 1. Compute permutation from Galois element
// 2. For each coefficient index i:
//    - New index j = permute(i)
//    - If permutation crosses boundary: negate coefficient
// 3. Apply negacyclic_shift_poly_coeffmod
```

The negacyclic property ensures that `X^N = -1` in the polynomial ring `Z[X]/(X^N + 1)`.

**Sources:** [native/src/seal/util/polyarithsmallmod.cpp L319-L369](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.cpp#L319-L369)

## Performance Considerations

### Memory Access Patterns

The iterator abstraction enables cache-friendly access patterns:

1. **Coalesced access**: Iterating through coefficients with `CoeffIter` accesses consecutive memory
2. **Strided access**: `RNSIter` uses stride = `poly_modulus_degree` for RNS components
3. **Tiled operations**: Large polynomials are processed in tiles (e.g., 256 coefficients) to fit in L1 cache

**Sources:** [native/src/seal/evaluator.cpp L606-L612](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L606-L612)

### Lazy Reduction

Some operations use "lazy" reduction, allowing intermediate results to be in `<FileRef file-url="https://github.com/pfsongzw/SEAL/blob/c9c807c3/0, 2*modulus)`#LNaN-LNaN" NaN  file-path="0, 2*modulus)`">Hii

### Barrett Reduction vs. Division

Barrett reduction replaces expensive 64-bit division with:

* One 64×64→128 bit multiplication
* One 128-bit subtraction
* One conditional subtraction (for final reduction)

This is significantly faster than general modular reduction, especially for repeated operations with the same modulus.

**Sources:** [native/src/seal/util/uintarithsmallmod.h L166-L230](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/uintarithsmallmod.h#L166-L230)

### Intel HEXL Optimization

When available, Intel HEXL provides AVX-512 vectorized implementations that process multiple coefficients in parallel. Performance gains of 2-4× are typical for polynomial operations on compatible hardware.

**Sources:** [native/src/seal/util/polyarithsmallmod.cpp L8-L283](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/polyarithsmallmod.cpp#L8-L283)