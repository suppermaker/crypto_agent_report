# Modular Arithmetic

> **Relevant source files**
> * [native/src/seal/util/clang.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/clang.h)
> * [native/src/seal/util/defines.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/defines.h)
> * [native/src/seal/util/gcc.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/gcc.h)
> * [native/src/seal/util/msvc.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/msvc.h)
> * [native/src/seal/util/uintarith.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.cpp)
> * [native/src/seal/util/uintarith.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h)
> * [native/tests/seal/util/uintarith.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/util/uintarith.cpp)

This page documents the modular arithmetic operations implemented in the Microsoft SEAL library. These operations form a critical part of the mathematical foundation supporting efficient homomorphic encryption. Modular arithmetic serves as the basis for operations in the Residue Number System (RNS) representation ([RNS](/microsoft/SEAL/4.1-residue-number-system-(rns))) and the Number Theoretic Transform ([NTT](/microsoft/SEAL/4.2-number-theoretic-transform-(ntt))).

## Overview

SEAL implements highly optimized modular arithmetic operations to support efficient homomorphic encryption. These operations include:

1. Basic arithmetic operations (addition, subtraction, multiplication)
2. Compiler-specific optimizations for different platforms
3. Extended precision arithmetic for multi-word integers

The modular arithmetic implementation focuses on unsigned integers (`uint64_t`) and provides optimized functions for various bit widths.

```mermaid
flowchart TD

A["Basic Operations"]
A1["Addition with Carry"]
A2["Subtraction with Borrow"]
A3["Multiplication"]
A4["Division"]
B["Platform-Specific Optimizations"]
B1["MSVC Implementation"]
B2["GCC Implementation"]
B3["Clang Implementation"]
B4["Generic Fallback"]
C["Extended Precision Arithmetic"]
C1["128-bit Operations"]
C2["192-bit Operations"]
C3["Multi-word Operations"]
subgraph Modular_Arithmetic_Components ["Modular Arithmetic Components"]
    A
    A1
    A2
    A3
    A4
    B
    B1
    B2
    B3
    B4
    C
    C1
    C2
    C3
    A --> A1
    A --> A2
    A --> A3
    A --> A4
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    C --> C1
    C --> C2
    C --> C3
end
```

Sources: [native/src/seal/util/defines.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/defines.h)

 [native/src/seal/util/uintarith.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h)

## Basic Arithmetic Operations

SEAL implements fundamental modular arithmetic operations that serve as building blocks for more complex calculations. These operations are optimized for different compilers and architectures.

### Addition with Carry

The addition with carry operation adds two 64-bit unsigned integers and a carry bit, producing a 64-bit result and a carry flag. The implementation follows:

```mermaid
flowchart TD

A["SEAL_ADD_CARRY_UINT64 Macro"]
B["Platform-Specific Implementation"]
C["Generic Implementation"]
B1["MSVC: _addcarry_u64"]
B2["Clang: _addcarry_u64"]
B3["GCC: add_uint64_generic"]
D["add_uint64_generic"]
subgraph Addition_with_Carry ["Addition with Carry"]
    A
    B
    C
    B1
    B2
    B3
    D
    A -->|Compiler Detection| B
    A -->|Fallback| C
    B1 -->|Compiler Detection| B
    B2 --> B
    B3 --> B
    C -->|Fallback| D
end
```

Sources: [native/src/seal/util/defines.h L192-L194](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/defines.h#L192-L194)

 [native/src/seal/util/msvc.h L78-L81](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/msvc.h#L78-L81)

 [native/src/seal/util/clang.h L72-L74](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/clang.h#L72-L74)

 [native/src/seal/util/uintarith.h L21-L33](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h#L21-L33)

 [native/src/seal/util/uintarith.h L36-L40](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h#L36-L40)

The `add_uint64_generic` function provides a generic implementation of addition with carry that works across all platforms:

```
template <typename T, typename S, typename = std::enable_if_t<is_uint64_v<T, S>>>
SEAL_NODISCARD inline unsigned char add_uint64_generic(
    T operand1, S operand2, unsigned char carry, unsigned long long *result)
{
    operand1 += operand2;
    *result = operand1 + carry;
    return (operand1 < operand2) || (~operand1 < carry);
}
```

This function adds two operands and a carry bit, storing the result and returning the new carry bit for further calculations.

### Subtraction with Borrow

The subtraction with borrow operation subtracts two 64-bit unsigned integers and a borrow bit, producing a 64-bit result and a borrow flag:

```mermaid
flowchart TD

A["SEAL_SUB_BORROW_UINT64 Macro"]
B["Platform-Specific Implementation"]
C["Generic Implementation"]
B1["MSVC: _subborrow_u64"]
B2["Clang: _subborrow_u64"]
B3["GCC: _subborrow_u64*"]
D["sub_uint64_generic"]
subgraph Subtraction_with_Borrow ["Subtraction with Borrow"]
    A
    B
    C
    B1
    B2
    B3
    D
    A -->|Compiler Detection| B
    A -->|Fallback| C
    B1 -->|Compiler Detection| B
    B2 --> B
    B3 --> B
    C -->|Fallback| D
end
```

*Note: In GCC, the argument order might differ between versions before and after 7.2.

Sources: [native/src/seal/util/defines.h L196-L198](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/defines.h#L196-L198)

 [native/src/seal/util/msvc.h L84-L86](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/msvc.h#L84-L86)

 [native/src/seal/util/clang.h L76-L78](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/clang.h#L76-L78)

 [native/src/seal/util/gcc.h L83-L91](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/gcc.h#L83-L91)

 [native/src/seal/util/uintarith.h L178-L190](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h#L178-L190)

 [native/src/seal/util/uintarith.h L193-L197](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h#L193-L197)

### Multiplication

SEAL implements several multiplication operations:

1. **64-bit multiplication**: Multiplies two 64-bit numbers, producing a 128-bit result
2. **High-word 64-bit multiplication**: Multiplies two 64-bit numbers, extracting only the high 64 bits
3. **Multi-word multiplication**: Multiplies multi-word integers of arbitrary precision

```mermaid
flowchart TD

A["SEAL_MULTIPLY_UINT64 Macro"]
A1["Platform-Specific Implementation"]
A2["Generic Implementation: multiply_uint64_generic"]
B["SEAL_MULTIPLY_UINT64_HW64 Macro"]
B1["Platform-Specific Implementation"]
B2["Generic Implementation: multiply_uint64_hw64_generic"]
C["multiply_uint Function"]
C1["Single-Word × Single-Word"]
C2["Multi-Word × Single-Word"]
C3["Multi-Word × Multi-Word"]
subgraph Multiplication_Operations ["Multiplication Operations"]
    A
    A1
    A2
    B
    B1
    B2
    C
    C1
    C2
    C3
    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    C --> C2
    C --> C3
end
```

Sources: [native/src/seal/util/defines.h L201-L208](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/defines.h#L201-L208)

 [native/src/seal/util/msvc.h L66-L71](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/msvc.h#L66-L71)

 [native/src/seal/util/gcc.h L46-L75](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/gcc.h#L46-L75)

 [native/src/seal/util/clang.h L40-L69](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/clang.h#L40-L69)

 [native/src/seal/util/uintarith.h L776-L798](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h#L776-L798)

 [native/src/seal/util/uintarith.h L800-L834](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h#L800-L834)

 [native/src/seal/util/uintarith.cpp L16-L159](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.cpp#L16-L159)

## Platform-Specific Optimizations

SEAL implements platform-specific optimizations for different compilers to maximize performance. The choice of implementation is determined at compile time through preprocessor macros.

```mermaid
flowchart TD

A["SEAL_COMPILER Detection"]
B["SEAL_COMPILER_MSVC"]
C["SEAL_COMPILER_CLANG"]
D["SEAL_COMPILER_GCC"]
B1["msvc.h Implementation"]
C1["clang.h Implementation"]
D1["gcc.h Implementation"]
E["SEAL_USE_INTRIN Check"]
F["Intrinsic Functions"]
G["Generic Implementations"]
subgraph Compiler_Detection_and_Implementation_Selection ["Compiler Detection and Implementation Selection"]
    A
    B
    C
    D
    B1
    C1
    D1
    E
    F
    G
    A --> B
    A --> C
    A --> D
    B --> B1
    C --> C1
    D --> D1
    B1 --> E
    C1 --> E
    D1 --> E
    E -->|Enabled| F
    E -->|Disabled| G
end
```

Sources: [native/src/seal/util/defines.h L87-L100](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/defines.h#L87-L100)

 [native/src/seal/util/msvc.h L6-L92](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/msvc.h#L6-L92)

 [native/src/seal/util/gcc.h L6-L96](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/gcc.h#L6-L96)

 [native/src/seal/util/clang.h L6-L82](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/clang.h#L6-L82)

### MSVC Implementation

For Microsoft Visual C++, SEAL uses the following intrinsic functions:

* `_umul128`: For 64-bit multiplication (returns 128-bit product)
* `_BitScanReverse64`: For finding the most significant bit
* `_addcarry_u64`: For addition with carry
* `_subborrow_u64`: For subtraction with borrow

These are enabled when `SEAL_USE_INTRIN` is defined and the platform is x64.

Sources: [native/src/seal/util/msvc.h L63-L88](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/msvc.h#L63-L88)

### GCC Implementation

For GCC, SEAL uses:

* `__int128`: For 128-bit arithmetic operations
* `__builtin_clzll`: For finding the most significant bit
* Custom implementations for `_subborrow_u64` with adjusted argument order

Sources: [native/src/seal/util/gcc.h L39-L92](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/gcc.h#L39-L92)

### Clang Implementation

For Clang, the implementation is similar to GCC:

* `__int128`: For 128-bit arithmetic operations
* `__builtin_clzll`: For finding the most significant bit
* `_addcarry_u64` and `_subborrow_u64`: For addition with carry and subtraction with borrow

Sources: [native/src/seal/util/clang.h L33-L78](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/clang.h#L33-L78)

### Generic Fallback

When platform-specific optimizations are not available, SEAL uses generic implementations:

```mermaid
flowchart TD

A["add_uint64_generic"]
E["SEAL_ADD_CARRY_UINT64 Macro"]
F["SEAL_SUB_BORROW_UINT64 Macro"]
B["sub_uint64_generic"]
G["SEAL_MULTIPLY_UINT64 Macro"]
C["multiply_uint64_generic"]
H["SEAL_MULTIPLY_UINT64_HW64 Macro"]
D["multiply_uint64_hw64_generic"]
subgraph Generic_Fallback_Implementation ["Generic Fallback Implementation"]
    A
    E
    F
    B
    G
    C
    H
    D
    E --> A
    F --> B
    G --> C
    H --> D
end
```

Sources: [native/src/seal/util/defines.h L192-L216](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/defines.h#L192-L216)

 [native/src/seal/util/uintarith.h L21-L33](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h#L21-L33)

 [native/src/seal/util/uintarith.h L178-L190](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h#L178-L190)

 [native/src/seal/util/uintarith.h L776-L798](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h#L776-L798)

 [native/src/seal/util/uintarith.h L807-L828](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h#L807-L828)

## Extended Precision Arithmetic

SEAL implements extended precision arithmetic operations to support multi-word integers of arbitrary precision.

### 128-bit Operations

The library includes specialized functions for 128-bit arithmetic:

* `add_uint128`: Addition of two 128-bit integers
* `left_shift_uint128`: Left shift a 128-bit integer
* `right_shift_uint128`: Right shift a 128-bit integer
* `divide_uint128_uint64_inplace_generic`: Division of a 128-bit integer by a 64-bit integer

Sources: [native/src/seal/util/uintarith.h L50-L68](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h#L50-L68)

 [native/src/seal/util/uintarith.h L461-L504](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h#L461-L504)

 [native/src/seal/util/uintarith.h L507-L546](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h#L507-L546)

 [native/src/seal/util/uintarith.cpp L296-L409](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.cpp#L296-L409)

### 192-bit Operations

Similarly, SEAL provides specialized functions for 192-bit arithmetic:

* `left_shift_uint192`: Left shift a 192-bit integer
* `right_shift_uint192`: Right shift a 192-bit integer
* `divide_uint192_inplace`: Division of a 192-bit integer by a 64-bit integer

Sources: [native/src/seal/util/uintarith.h L549-L598](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h#L549-L598)

 [native/src/seal/util/uintarith.h L601-L650](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h#L601-L650)

 [native/src/seal/util/uintarith.cpp L411-L537](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.cpp#L411-L537)

### Multi-word Operations

For arbitrary-precision integers, SEAL implements:

* `add_uint`: Addition of multi-word integers
* `sub_uint`: Subtraction of multi-word integers
* `multiply_uint`: Multiplication of multi-word integers
* `divide_uint_inplace`: Division of multi-word integers

The implementation uses the basic 64-bit operations and combines them appropriately based on the bit width.

Sources: [native/src/seal/util/uintarith.h L70-L145](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h#L70-L145)

 [native/src/seal/util/uintarith.h L206-L265](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h#L206-L265)

 [native/src/seal/util/uintarith.cpp L16-L159](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.cpp#L16-L159)

 [native/src/seal/util/uintarith.cpp L161-L294](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.cpp#L161-L294)

## Integration with Homomorphic Encryption

Modular arithmetic operations form the foundation for implementing homomorphic encryption in SEAL. They are particularly important for the following components:

```mermaid
flowchart TD

A["Modular Arithmetic"]
B["RNS Representation"]
C["Number Theoretic Transform"]
D["Polynomial Arithmetic"]
E["Homomorphic Operations"]
F["BFV/BGV Schemes"]
G["CKKS Scheme"]
subgraph Modular_Arithmetic_in_SEAL ["Modular Arithmetic in SEAL"]
    A
    B
    C
    D
    E
    F
    G
    A --> B
    A --> C
    A --> D
    B --> E
    C --> E
    D --> E
    E --> F
    E --> G
end
```

Sources: [native/src/seal/util/uintarith.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.h)

 [native/src/seal/util/uintarith.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.cpp)

### Bounds and Constraints

SEAL defines specific bounds for modular arithmetic operations:

* `SEAL_MOD_BIT_COUNT_MAX`: Maximum bit-length of coefficient moduli (61 bits)
* `SEAL_MOD_BIT_COUNT_MIN`: Minimum bit-length of coefficient moduli (2 bits)
* `SEAL_INTERNAL_MOD_BIT_COUNT`: Bit-length of internally used coefficient moduli (61 bits)
* `SEAL_USER_MOD_BIT_COUNT_MAX`: Maximum bit-length of user-defined coefficient moduli (60 bits)

These bounds ensure that arithmetic operations can be performed efficiently and correctly within the constraints of the hardware.

Sources: [native/src/seal/util/defines.h L32-L45](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/defines.h#L32-L45)

### Performance Optimization

SEAL implements several performance optimizations for modular arithmetic:

1. **Compile-time selection of implementation**: Using preprocessor macros to choose the most efficient implementation
2. **Specialized functions for common bit widths**: Dedicated functions for 128-bit and 192-bit arithmetic
3. **Early termination for special cases**: Special handling for zero, one, and other common values
4. **Efficient exponentiation**: Binary exponentiation algorithm for fast power computation

Sources: [native/src/seal/util/uintarith.cpp L539-L611](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/uintarith.cpp#L539-L611)

## Testing

The modular arithmetic implementation includes comprehensive test cases to verify correctness and performance. The tests cover:

1. Basic operations with various input values
2. Edge cases (zeros, ones, maximum values)
3. Platform-specific implementations
4. Extended precision arithmetic

These tests ensure that the modular arithmetic operations work correctly across different platforms and compilers.

Sources: [native/tests/seal/util/uintarith.cpp L15-L1526](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/util/uintarith.cpp#L15-L1526)

## Conclusion

Modular arithmetic forms a critical foundation for the SEAL library's implementation of homomorphic encryption. By providing highly optimized arithmetic operations with platform-specific implementations, SEAL achieves the performance necessary for practical homomorphic encryption applications. These operations directly support the higher-level mathematical constructs such as the RNS representation and Number Theoretic Transform, which in turn enable the efficient implementation of homomorphic encryption schemes like BFV, BGV, and CKKS.