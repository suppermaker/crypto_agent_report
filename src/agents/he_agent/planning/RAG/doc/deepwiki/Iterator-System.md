# Iterator System

> **Relevant source files**
> * [native/src/seal/evaluator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.cpp)
> * [native/src/seal/evaluator.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.h)
> * [native/src/seal/util/iterator.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/iterator.h)
> * [native/tests/seal/util/iterator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/util/iterator.cpp)

The Iterator System in Microsoft SEAL provides a set of specialized iterators designed for efficient traversal of polynomials, their RNS (Residue Number System) components, and coefficients within homomorphic encryption operations. This system serves as a critical abstraction layer that simplifies operations on the complex mathematical structures used in homomorphic encryption while maintaining high performance.

## Purpose and Overview

The Microsoft SEAL Iterator System:

* Provides efficient traversal of ciphertext polynomials, RNS components, and coefficients
* Enables clean, readable code for complex polynomial operations
* Supports memory-efficient operations through specialized iteration patterns
* Reduces code duplication through reusable iteration mechanisms
* Optimizes performance with cache-friendly traversal patterns

The iterators satisfy the C++ LegacyRandomAccessIterator requirements, making them suitable for use with standard algorithms and custom iteration patterns.

## Iterator Hierarchy

The iterator system is organized into a hierarchical structure that matches the mathematical representation of ciphertexts in homomorphic encryption.

```mermaid
flowchart TD

A["Ciphertext/PolyIter"]
B["RNSIter"]
C["CoeffIter"]
D["uint64_t&"]
E["Ciphertext"]
F["RNS Polynomials"]
G["RNS Components"]
H["Coefficients"]

    A -->|Dereference| E
    B -->|Dereference| G
    C -->|Dereference| H
    D -->|Dereference| H
subgraph Memory_Layout ["Memory Layout"]
    E
    F
    G
    H
    E -->|contains| F
    F -->|contains| G
    G -->|contains| H
end

subgraph Iterator_Hierarchy ["Iterator Hierarchy"]
    A
    B
    C
    D
    A -->|Dereference| B
    B -->|Dereference| C
    C -->|Dereference| D
end
```

Sources: [native/src/seal/util/iterator.h L28-L70](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/iterator.h#L28-L70)

## Core Iterator Classes

### Polynomial Iterators

```mermaid
classDiagram
    class SEALIterBase {
        «Base Class»
    }
    class PolyIter {
        poly_modulus_degree()
        coeff_modulus_size()
        operator*() : -> RNSIter
    }
    class ConstPolyIter {
        poly_modulus_degree()
        coeff_modulus_size()
        operator*() : -> ConstRNSIter
    }
    class RNSIter {
        poly_modulus_degree()
        operator*() : -> CoeffIter
    }
    class ConstRNSIter {
        poly_modulus_degree()
        operator*() : -> ConstCoeffIter
    }
    class CoeffIter {
        operator*() : -> uint64_t&
    }
    class ConstCoeffIter {
        operator*() : -> const uint64_t&
    }
    SEALIterBase <|-- PolyIter
    SEALIterBase <|-- ConstPolyIter
    SEALIterBase <|-- RNSIter
    SEALIterBase <|-- ConstRNSIter
    SEALIterBase <|-- CoeffIter
    SEALIterBase <|-- ConstCoeffIter
```

* **PolyIter/ConstPolyIter**: Iterates over RNS polynomials in a ciphertext, with each polynomial containing multiple RNS components
* **RNSIter/ConstRNSIter**: Iterates over RNS components in a polynomial, with each component containing coefficients
* **CoeffIter/ConstCoeffIter**: Iterates over coefficients (uint64_t values) in an RNS component

Sources: [native/src/seal/util/iterator.h L950-L1298](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/iterator.h#L950-L1298)

 [native/src/seal/util/iterator.h L312-L322](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/iterator.h#L312-L322)

### Utility Iterators

```mermaid
classDiagram
    class SEALIterBase {
        «Base Class»
    }
    class PtrIter {
        ptr()
        operator*() : -> T&
    }
    class StrideIter {
        stride()
        ptr()
        operator*() : -> PtrIter<T*>
    }
    class SeqIter {
        operator*() : -> T
    }
    class ReverseIter {
        operator*() : -> Varies
    }
    class IterTuple {
        get<i>()
        operator*() : -> tuple<...>
    }
    SEALIterBase <|-- PtrIter
    SEALIterBase <|-- StrideIter
    SEALIterBase <|-- SeqIter
    SEALIterBase <|-- ReverseIter
    SEALIterBase <|-- IterTuple
```

* **PtrIter<T*>**: Simple wrapper around raw pointers with standardized iterator interface
* **StrideIter<T*>**: Wraps raw pointers with custom stride size for advancing iterators
* **SeqIter**: Numeric sequence iterator for integer ranges
* **ReverseIter**: Reverses the direction of any SEAL iterator
* **IterTuple<...>**: Combines multiple SEAL iterators into a single composite iterator

Sources: [native/src/seal/util/iterator.h L416-L582](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/iterator.h#L416-L582)

 [native/src/seal/util/iterator.h L587-L756](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/iterator.h#L587-L756)

 [native/src/seal/util/iterator.h L757-L949](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/iterator.h#L757-L949)

## Iterator Usage Patterns

### Creating Iterators

SEAL provides the `iter` function that automatically selects the appropriate iterator type based on input arguments:

```mermaid
flowchart TD

A["Ciphertext"]
D["PolyIter"]
B["int, size_t, etc."]
E["SeqIter"]
C["T* pointer"]
F["PtrIterUnsupported markdown: del"]
G["Multiple arguments"]
H["IterTupleUnsupported markdown: del"]
subgraph Input_Types ["Input Types"]
    A
    D
    B
    E
    C
    F
    G
    H
    A -->|iter()| D
    B -->|iter()| E
    C -->|iter()| F
    G -->|iter(arg1, arg2, ...)| H
end
```

The `iter` function creates the appropriate iterator type:

* `iter(ciphertext)` → `PolyIter` (or `ConstPolyIter` for const cipher)
* `iter(0)` → `SeqIter<int>`
* `iter(ptr)` → `PtrIter<T*>`
* `iter(arg1, arg2, ...)` → `IterTuple<...>`

Reversing direction of iteration is done with `reverse_iter`:

* `reverse_iter(iter)` creates a `ReverseIter<SEALIter>` that reverses direction

Sources: [native/src/seal/util/iterator.h L166-L171](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/iterator.h#L166-L171)

 [native/src/seal/util/iterator.h L581-L585](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/iterator.h#L581-L585)

### The SEAL_ITERATE Macro

The primary way to use iterators is with the `SEAL_ITERATE` macro:

```
SEAL_ITERATE(iterator, count, lambda_function);
```

This expands to `std::for_each_n` in C++17 or a custom implementation in C++14, iterating `count` times and calling the lambda function with the dereferenced iterator for each step.

Example from the codebase:

```
SEAL_ITERATE(iter(encrypted1, encrypted1_q, encrypted1_Bsk),
    encrypted1_size,
    behz_extend_base_convert_to_ntt);
```

This processes each polynomial in `encrypted1`, `encrypted1_q`, and `encrypted1_Bsk` by calling the lambda function `behz_extend_base_convert_to_ntt`.

Sources: [native/src/seal/evaluator.cpp L456-L473](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.cpp#L456-L473)

 [native/src/seal/util/iterator.h L192-L209](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/iterator.h#L192-L209)

### IterTuple and Nested Access

The `IterTuple` class allows combining multiple iterators. Components can be accessed with `get<i>()`:

```mermaid
flowchart TD

F["IterTupleUnsupported markdown: del"]
G["std::tupleUnsupported markdown: del"]
H["getUnsupported markdown: del(J)"]
I["getUnsupported markdown: del(getUnsupported markdown: del(J))"]
A["IterTupleUnsupported markdown: del"]
B["std::tupleUnsupported markdown: del"]
C["RNSIter"]
D["CoeffIter"]
E["uint64_t&"]

    A -->|Dereference| B
    B -->|getUnsupported markdown: del()| C
    B -->|getUnsupported markdown: del()| D
    B -->|getUnsupported markdown: del()| E
subgraph Nested_Access ["Nested Access"]
    F
    G
    H
    I
    F -->|Dereference| G
    H -->|Equivalent to| I
end
```

For deeply nested iterator tuples, SEAL provides an alternate `get<i, j, ...>()` syntax:

```
auto I = iter(encrypted1, encrypted2);
auto J = iter(I, destination);
auto encrypted1_iter = get<0, 0>(J); // Instead of get<0>(get<0>(J))
```

Sources: [native/src/seal/util/iterator.h L103-L154](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/iterator.h#L103-L154)

### Memory Allocation with Iterators

For temporary allocations, SEAL provides macros that handle both memory allocation and iterator creation:

* `SEAL_ALLOCATE_GET_COEFF_ITER(name, size, pool)` - Creates a `CoeffIter`
* `SEAL_ALLOCATE_GET_RNS_ITER(name, size, rb_size, pool)` - Creates an `RNSIter`
* `SEAL_ALLOCATE_GET_POLY_ITER(name, count, poly_size, rb_size, pool)` - Creates a `PolyIter`

Example from evaluator.cpp:

```
SEAL_ALLOCATE_GET_POLY_ITER(temp_dest_q, dest_size, coeff_count, base_q_size, pool);
```

This allocates memory for `dest_size` polynomials and creates a `PolyIter` named `temp_dest_q`.

Sources: [native/src/seal/util/iterator.h L273-L282](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/iterator.h#L273-L282)

 [native/src/seal/evaluator.cpp L493-L494](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.cpp#L493-L494)

## Example Usage Patterns

### Basic Iteration

Simple iteration over coefficients:

```
// Iterate through coefficients in an RNS component
SEAL_ITERATE(coeff_iter, coeff_count, [&](auto &coeff) {
    // Process each coefficient
});
```

### Polynomial Operations

A common pattern for polynomial operations is to iterate through multiple polynomials simultaneously:

```
SEAL_ITERATE(iter(destination, source), poly_count, [&](auto I) {
    // get<0>(I) is an RNSIter for destination
    // get<1>(I) is an RNSIter for source
    set_poly(get<1>(I), coeff_count, base_size, get<0>(I));
});
```

### Nested Iteration

For complex operations like homomorphic multiplication, nested iteration patterns are common:

```
SEAL_ITERATE(iter(size_t(0)), dest_size, [&](auto I) {
    // Create iterators for relevant components
    auto shifted_in1_iter = in1_iter + curr_encrypted1_first;
    auto shifted_reversed_in2_iter = reverse_iter(in2_iter + curr_encrypted2_first);
    
    SEAL_ITERATE(iter(shifted_in1_iter, shifted_reversed_in2_iter), steps, [&](auto J) {
        // Perform the dyadic product
    });
});
```

This pattern is used in the `behz_ciphertext_product` lambda function in `bfv_multiply`.

Sources: [native/src/seal/evaluator.cpp L518-L536](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.cpp#L518-L536)

 [native/src/seal/evaluator.cpp L497-L541](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.cpp#L497-L541)

## Performance Considerations

### Cache Optimization

The `ckks_multiply` function demonstrates cache-optimized iteration by processing data in small tiles that fit in L1 cache:

```
size_t tile_size = min<size_t>(coeff_count, size_t(256));
size_t num_tiles = coeff_count / tile_size;

SEAL_ITERATE(coeff_modulus, coeff_modulus_size, [&](auto I) {
    SEAL_ITERATE(iter(size_t(0)), num_tiles, [&](SEAL_MAYBE_UNUSED auto J) {
        // Process coefficient tiles that fit in L1 cache
    });
});
```

This tiling approach improves cache locality when processing large polynomials.

Sources: [native/src/seal/evaluator.cpp L611-L662](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.cpp#L611-L662)

### Lambda Function Parameters

For best performance when using the `SEAL_ITERATE` macro:

1. Use `auto` for lambda parameters when iterating over complex iterator types
2. Use `auto &` for lambda parameters only when iterating over simple `PtrIter<T*>` to get reference semantics
3. Complex iterators like `IterTuple` already contain references, so passing by value (with `auto`) is sufficient

```
// Correct for complex iterators
SEAL_ITERATE(iter(a, b), count, [&](auto I) {
    // I contains references inside the tuple
});

// Correct for simple iterators when reference is needed
SEAL_ITERATE(ptr_iter, count, [&](auto &value) {
    // value is a reference
});
```

Sources: [native/src/seal/util/iterator.h L226-L244](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/iterator.h#L226-L244)

## Conclusion

The Iterator System in Microsoft SEAL provides a powerful abstraction for traversing the complex polynomial data structures used in homomorphic encryption. By using this system, developers can write cleaner, more efficient code that clearly expresses the mathematical operations being performed while maintaining high performance through cache-friendly access patterns.

The system is designed to work well with modern C++ features and provides a familiar iterator interface that integrates with both standard library algorithms and specialized homomorphic encryption operations.