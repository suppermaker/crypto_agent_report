# Math Libraries

> **Relevant source files**
> * [.changeset/blue-nails-give.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/.changeset/blue-nails-give.md)
> * [.changeset/fair-pumpkins-compete.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/.changeset/fair-pumpkins-compete.md)
> * [contracts/access/IAccessControl.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/IAccessControl.sol)
> * [contracts/interfaces/IERC4626.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/interfaces/IERC4626.sol)
> * [contracts/utils/math/Math.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/math/Math.sol)
> * [test/helpers/enums.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/helpers/enums.js)
> * [test/utils/math/Math.t.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/utils/math/Math.t.sol)
> * [test/utils/math/Math.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/utils/math/Math.test.js)

## Purpose and Scope

This document provides a comprehensive overview of the mathematical utilities available in the OpenZeppelin Contracts library. The Math Libraries consist of a collection of functions that provide safe, efficient, and gas-optimized implementations of common mathematical operations beyond what is natively available in Solidity. These utilities form a foundational layer that supports many other components in the OpenZeppelin ecosystem, including token implementations, governance mechanisms, and financial primitives.

Sources: [contracts/utils/math/Math.sol L9-L12](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/math/Math.sol#L9-L12)

## Overview

The Math Libraries primarily consist of the `Math` library, which offers standard math utilities missing in the Solidity language. These utilities include basic arithmetic operations with additional safety guarantees, high-precision functions, bit manipulation, and advanced mathematical operations like modular exponentiation and multiplicative inverses.

```mermaid
flowchart TD

ArithmeticOps["Arithmetic Operations"]
SafeArithmetic["Safe Arithmetic<br>tryAdd, trySub, tryMul, tryDiv, tryMod"]
SaturatingArithmetic["Saturating Arithmetic<br>saturatingAdd, saturatingSub, saturatingMul"]
ExtendedArithmetic["512-bit Arithmetic<br>add512, mul512"]
PrecisionMath["Precision Mathematics"]
FixedPoint["Fixed-Point Operations<br>mulDiv, mulShr"]
Comparison["Comparison & Basic Utilities<br>min, max, average, ceilDiv"]
AdvancedMath["Advanced Mathematics"]
ModularArithmetic["Modular Arithmetic<br>invMod, modExp"]
RootAndLog["Roots & Logarithms<br>sqrt, log2, log10, log256"]
Support["Supporting Features"]
Rounding["Rounding<br>Floor, Ceil, Trunc, Expand"]
BitManipulation["Bit Manipulation<br>ternary"]

subgraph subGraph0 ["Math Library Components"]
    ArithmeticOps
    SafeArithmetic
    SaturatingArithmetic
    ExtendedArithmetic
    PrecisionMath
    FixedPoint
    Comparison
    AdvancedMath
    ModularArithmetic
    RootAndLog
    Support
    Rounding
    BitManipulation
    ArithmeticOps --> SafeArithmetic
    ArithmeticOps --> SaturatingArithmetic
    ArithmeticOps --> ExtendedArithmetic
    PrecisionMath --> FixedPoint
    PrecisionMath --> Comparison
    AdvancedMath --> ModularArithmetic
    AdvancedMath --> RootAndLog
    Support --> Rounding
    Support --> BitManipulation
end
```

Sources: [contracts/utils/math/Math.sol L12-L749](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/math/Math.sol#L12-L749)

## Core Features

### Rounding Modes

Many Math Library functions support different rounding modes through the `Rounding` enum, providing consistent behavior across various mathematical operations.

```python
enum Rounding {
    Floor,   // Toward negative infinity
    Ceil,    // Toward positive infinity
    Trunc,   // Toward zero
    Expand   // Away from zero
}
```

This rounding system allows developers to control numerical precision behavior in a consistent way across multiple operations.

Sources: [contracts/utils/math/Math.sol L13-L18](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/math/Math.sol#L13-L18)

 [test/helpers/enums.js L11](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/helpers/enums.js#L11-L11)

### 512-bit Arithmetic

The Math Library provides functions for working with numbers larger than the 256-bit limit of standard Solidity integers, returning results as high and low 256-bit components.

```mermaid
flowchart TD

add512["add512()"]
Result1["high, low components"]
mul512["mul512()"]
Result2["high, low components"]
PMFP["Precise Mathematical<br>Fixed-Point Operations"]
LargeNumbers["Large Number<br>Arithmetic"]
MulDiv["Support for mulDiv<br>and mulShr"]

add512 --> PMFP
mul512 --> PMFP
add512 --> LargeNumbers
mul512 --> LargeNumbers
mul512 --> MulDiv

subgraph subGraph1 ["Use Cases"]
    PMFP
    LargeNumbers
    MulDiv
end

subgraph subGraph0 ["512-bit Operations"]
    add512
    Result1
    mul512
    Result2
    add512 --> Result1
    mul512 --> Result2
end
```

These functions are essential for operations that might overflow a single 256-bit integer, such as multiplying two large numbers before division in fixed-point arithmetic.

Sources: [contracts/utils/math/Math.sol L25-L46](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/math/Math.sol#L25-L46)

 [.changeset/blue-nails-give.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/.changeset/blue-nails-give.md)

### Safe Arithmetic Operations

The library provides functions that perform arithmetic operations with explicit success flags, allowing for safe handling of potential overflows:

| Function | Purpose | Returns |
| --- | --- | --- |
| `tryAdd(a, b)` | Addition with overflow check | `(success, result)` |
| `trySub(a, b)` | Subtraction with underflow check | `(success, result)` |
| `tryMul(a, b)` | Multiplication with overflow check | `(success, result)` |
| `tryDiv(a, b)` | Division with zero-division check | `(success, result)` |
| `tryMod(a, b)` | Modulo with zero-division check | `(success, result)` |

These functions are preferable to unchecked arithmetic when you need to handle overflow/underflow conditions explicitly rather than reverting.

Sources: [contracts/utils/math/Math.sol L51-L110](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/math/Math.sol#L51-L110)

### Saturating Arithmetic

Saturating arithmetic functions provide clamping behavior rather than reverting or wrapping on overflow/underflow:

| Function | Behavior |
| --- | --- |
| `saturatingAdd(a, b)` | Adds `a` and `b`, returning max uint256 on overflow |
| `saturatingSub(a, b)` | Subtracts `b` from `a`, returning 0 on underflow |
| `saturatingMul(a, b)` | Multiplies `a` and `b`, returning max uint256 on overflow |

These are useful when you want to ensure your contract continues execution even in edge cases, with predictable behavior at the boundaries.

Sources: [contracts/utils/math/Math.sol L115-L134](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/math/Math.sol#L115-L134)

 [.changeset/fair-pumpkins-compete.md](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/.changeset/fair-pumpkins-compete.md)

### Utility Functions

The Math Library provides several basic utility functions for common operations:

| Function | Purpose |
| --- | --- |
| `ternary(condition, a, b)` | Branchless ternary evaluation: returns `a` if `condition` is true, otherwise `b` |
| `max(a, b)` | Returns the larger of two numbers |
| `min(a, b)` | Returns the smaller of two numbers |
| `average(a, b)` | Calculates the arithmetic mean of two numbers |
| `ceilDiv(a, b)` | Performs ceiling division (rounding up) |

These functions optimize gas usage and are important building blocks for more complex operations.

Sources: [contracts/utils/math/Math.sol L143-L195](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/math/Math.sol#L143-L195)

## Precision Mathematics

### Fixed-Point Arithmetic

The library offers solutions for fixed-point arithmetic, crucial for financial calculations and other high-precision use cases:

```mermaid
flowchart TD

mulDiv["mulDiv(x, y, denominator, rounding)"]
mulShr["mulShr(x, y, n, rounding)"]
step1["Unsupported markdown: list"]
step2["Unsupported markdown: list"]
step3A["3a. Division: Divide by denominator"]
step3B["3b. Shift: Right-shift by n bits"]
step4["Unsupported markdown: list"]
app1["ERC4626 Tokenized Vaults"]
app2["Financial Calculations"]
app3["Rate Conversions"]

mulDiv --> step1
mulShr --> step1
mulDiv --> step3A
mulShr --> step3B
mulDiv --> app1
mulDiv --> app2
mulShr --> app3

subgraph Applications ["Applications"]
    app1
    app2
    app3
end

subgraph subGraph1 ["Internal Process"]
    step1
    step2
    step3A
    step3B
    step4
    step1 --> step2
    step2 --> step3A
    step2 --> step3B
    step3A --> step4
    step3B --> step4
end

subgraph subGraph0 ["Fixed-Point Operations"]
    mulDiv
    mulShr
end
```

`mulDiv` performs multiplication followed by division with full precision, crucial for maintaining accurate ratios. `mulShr` similarly handles multiplication followed by bit shifting for efficient fixed-point operations.

Sources: [contracts/utils/math/Math.sol L204-L302](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/math/Math.sol#L204-L302)

 [contracts/interfaces/IERC4626.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/interfaces/IERC4626.sol)

### Modular Arithmetic

The library provides functions for modular arithmetic, important for cryptographic operations and certain mathematical algorithms:

| Function | Purpose |
| --- | --- |
| `invMod(a, n)` | Computes the modular multiplicative inverse of `a` modulo `n` |
| `invModPrime(a, p)` | More efficient variant for when `p` is a prime > 2 |
| `modExp(b, e, m)` | Computes modular exponentiation (`b^e mod m`) |

These functions use optimized algorithms including the Extended Euclidean Algorithm for modular inverses and exponentiation by precompiled contract.

Sources: [contracts/utils/math/Math.sol L315-L471](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/math/Math.sol#L315-L471)

## Root and Logarithmic Functions

The library provides a suite of functions for computing roots and logarithms with various bases:

```mermaid
flowchart TD

sqrt["sqrt(a, rounding)"]
SqrtResult["Square root of a"]
log2["log2(x, rounding)"]
Log2Result["log₂(x)"]
log10["log10(x, rounding)"]
Log10Result["log₁₀(x)"]
log256["log256(x, rounding)"]
Log256Result["log₂₅₆(x)"]
TokenDecimals["Token Decimal<br>Calculations"]
DataSizing["Data Size<br>Estimations"]
ScalingOperations["Scaling<br>Operations"]

sqrt --> ScalingOperations
log2 --> DataSizing
log10 --> TokenDecimals
log256 --> DataSizing

subgraph Applications ["Applications"]
    TokenDecimals
    DataSizing
    ScalingOperations
end

subgraph subGraph1 ["Logarithmic Functions"]
    log2
    Log2Result
    log10
    Log10Result
    log256
    Log256Result
    log2 --> Log2Result
    log10 --> Log10Result
    log256 --> Log256Result
end

subgraph subGraph0 ["Root Functions"]
    sqrt
    SqrtResult
    sqrt --> SqrtResult
end
```

The `sqrt` function uses an optimized version of Newton's method for computing square roots with integer operations only. The logarithmic functions use bit manipulation techniques for efficiency.

Sources: [contracts/utils/math/Math.sol L492-L741](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/math/Math.sol#L492-L741)

## Integration with Other Components

The Math Libraries serve as a foundation for many other OpenZeppelin components:

```mermaid
flowchart TD

Math["Math Library"]
Tokens["Token Standards<br>ERC20, ERC721, ERC1155"]
Governance["Governance<br>Vote Calculations"]
Access["Access Control<br>Permission Systems"]
Finance["Financial Primitives<br>ERC4626 Vaults"]
mulDiv["mulDiv()"]
sqrt["sqrt()"]
saturatingAdd["saturatingAdd()"]
tryOps["try* Operations"]

Math --> Tokens
Math --> Governance
Math --> Access
Math --> Finance
mulDiv --> Tokens
mulDiv --> Finance
sqrt --> Governance
saturatingAdd --> Finance
tryOps --> Access

subgraph subGraph0 ["Key Math Functions Used"]
    mulDiv
    sqrt
    saturatingAdd
    tryOps
end
```

The safe and precise mathematical operations are particularly important in financial contexts and governance mechanisms where numerical accuracy is critical.

Sources: [contracts/utils/math/Math.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/math/Math.sol)

 [contracts/interfaces/IERC4626.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/interfaces/IERC4626.sol)

 [contracts/access/IAccessControl.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/access/IAccessControl.sol)

## Usage Considerations

When using the Math Libraries, consider the following:

1. **Gas Efficiency**: The library is optimized for gas usage, but operations like `mulDiv` and modular exponentiation can be relatively expensive.
2. **Rounding Behavior**: Many functions accept a `Rounding` parameter - choose carefully based on your application's needs.
3. **Overflow Safety**: Use `try*` functions when you want to handle overflows programmatically rather than reverting.
4. **Precision Requirements**: For high-precision calculations, use the fixed-point arithmetic functions with appropriate scaling factors.
5. **Testing**: The Math Library has comprehensive tests, but your specific use case should also be thoroughly tested, especially for edge cases.

Sources: [test/utils/math/Math.t.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/utils/math/Math.t.sol)

 [test/utils/math/Math.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/utils/math/Math.test.js)

## Conclusion

The Math Libraries in OpenZeppelin Contracts provide a robust set of mathematical functions that go beyond Solidity's native capabilities. By offering safe arithmetic, precision math operations, and optimized implementations of common algorithms, these libraries enable developers to build more secure and functionally rich smart contracts.

For related mathematical utilities, you might also want to explore the [Cryptography Utilities](/OpenZeppelin/openzeppelin-contracts/6.1-cryptography) for cryptographic operations and [Data Structures](/OpenZeppelin/openzeppelin-contracts/6.3-data-structures) for specialized data handling.