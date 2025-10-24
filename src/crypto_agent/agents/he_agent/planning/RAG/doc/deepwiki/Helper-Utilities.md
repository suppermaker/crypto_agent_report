# Helper Utilities

> **Relevant source files**
> * [algorithms/bfv/helper.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py)

## Purpose and Scope

The `helper.py` module provides fundamental mathematical utilities that support BFV encryption operations. This module implements modular arithmetic, bit-reversal transformations, polynomial multiplication routines, root of unity operations, and cryptographic parameter generation. These utilities are used by the BFV core implementation [algorithms/bfv/BFV.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/BFV.py)

 and other mathematical components.

For polynomial arithmetic operations encapsulated in the `Poly` class, see [Polynomial Arithmetic](/pfsongzw/HE/2.3.1-polynomial-arithmetic-(poly-class)). For NTT-optimized multiplication, see [Number Theoretic Transform](/pfsongzw/HE/2.3.2-number-theoretic-transform-(ntt)). For the Miller-Rabin primality testing used in prime generation, see [Prime Number Generation](/pfsongzw/HE/2.3.4-prime-number-generation).

**Sources:** [algorithms/bfv/helper.py L1-L122](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L1-L122)

## Module Overview

The helper module organizes utilities into six functional categories:

```mermaid
flowchart TD

Helper["helper.pyHelper Utilities Module"]
ModArith["Modular Arithmeticegcd, modinv, gcd"]
BitRev["Bit-ReversalintReverse, indexReverse"]
PolMul["Reference Polynomial MultiplicationRefPolMul, RefPolMulv2"]
RootOps["Root of Unity Operationsisrootofunity, FindPrimitiveRoot"]
PrimeOps["Prime OperationsGetProperPrime"]
ParamGen["Parameter GenerationParamGen"]
ExtPrime["generate_prime.is_prime"]

    Helper --> ModArith
    Helper --> BitRev
    Helper --> PolMul
    Helper --> RootOps
    Helper --> PrimeOps
    Helper --> ParamGen
    ParamGen --> PrimeOps
    ParamGen --> RootOps
    ParamGen --> ModArith
    PrimeOps --> ExtPrime
    RootOps --> ModArith
```

**Sources:** [algorithms/bfv/helper.py L1-L122](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L1-L122)

## Modular Arithmetic Operations

These functions implement fundamental number-theoretic operations required for cryptographic computations.

### Function Reference

| Function | Purpose | Parameters | Returns |
| --- | --- | --- | --- |
| `egcd(a, b)` | Extended Euclidean algorithm | Two integers | Tuple `(gcd, x, y)` where `ax + by = gcd` |
| `modinv(a, m)` | Modular multiplicative inverse | Integer `a`, modulus `m` | `a^(-1) mod m` |
| `gcd(n1, n2)` | Greatest common divisor | Two integers | Their GCD |

### Implementation Details

**Extended GCD**: The `egcd` function [algorithms/bfv/helper.py L6-L11](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L6-L11)

 uses recursion to compute Bézout coefficients. For inputs `a` and `b`, it returns `(g, x, y)` such that `ax + by = g` where `g = gcd(a, b)`.

**Modular Inverse**: The `modinv` function [algorithms/bfv/helper.py L13-L18](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L13-L18)

 leverages `egcd` to compute the multiplicative inverse. It raises an exception if the inverse does not exist (when `gcd(a, m) ≠ 1`). This is critical for computing reciprocals in NTT operations and key generation.

**GCD**: The `gcd` function [algorithms/bfv/helper.py L21-L26](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L21-L26)

 implements Euclid's algorithm iteratively using the remainder operation.

**Sources:** [algorithms/bfv/helper.py L5-L26](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L5-L26)

## Bit-Reversal Operations

Bit-reversal operations are essential for the NTT butterfly algorithm, which requires input/output permutations.

```mermaid
flowchart TD

Input["Input Array[a₀, a₁, a₂, a₃, a₄, a₅, a₆, a₇]"]
intReverse["intReverse(index, bits)"]
indexReverse["indexReverse(array, bits)"]
Output["Bit-Reversed Array[a₀, a₄, a₂, a₆, a₁, a₅, a₃, a₇]"]
Note["Example: n=8, bits=3Index 1 (001) → 4 (100)Index 2 (010) → 2 (010)Index 3 (011) → 6 (110)"]

    Input --> indexReverse
    indexReverse --> intReverse
    intReverse --> Output
```

### Function Reference

| Function | Purpose | Algorithm |
| --- | --- | --- |
| `intReverse(a, n)` | Reverse n-bit binary representation of integer a | Convert to binary string, reverse, convert back |
| `indexReverse(a, r)` | Permute array elements by bit-reversed indices | Apply `intReverse` to each index |

The `intReverse` function [algorithms/bfv/helper.py L29-L31](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L29-L31)

 converts an integer to its n-bit binary representation, reverses the bit string, and converts back to integer. For example, with `n=3`, the value `1` (binary `001`) becomes `4` (binary `100`).

The `indexReverse` function [algorithms/bfv/helper.py L34-L40](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L34-L40)

 applies this transformation to array indices, producing the bit-reversed permutation required by NTT. For an array of length `n = 2^r`, it uses `r` bits for reversal.

**Sources:** [algorithms/bfv/helper.py L28-L40](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L28-L40)

## Reference Polynomial Multiplication

These functions provide reference implementations of polynomial multiplication modulo `f(x) = x^n + 1`. They are used for testing and validation, not for performance-critical operations (which use NTT-based multiplication in the `Poly` class).

### Function Comparison

| Function | Modular Reduction | Use Case |
| --- | --- | --- |
| `RefPolMul(A, B, M)` | Coefficient-wise modulo M | Testing with specific modulus |
| `RefPolMulv2(A, B)` | No modular reduction | Testing polynomial structure only |

### Algorithm

Both functions implement schoolbook polynomial multiplication:

1. **Expansion**: Compute the product polynomial of degree `2n-2` by convolving coefficients [algorithms/bfv/helper.py L47-L49](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L47-L49)
2. **Reduction**: Apply the relation `x^n = -1` (equivalently `x^n + 1 = 0`) to fold high-degree terms back into degree `< n` [algorithms/bfv/helper.py L51-L52](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L51-L52)

For polynomials `A(x)` and `B(x)` of degree `< n`, the product `C(x) = A(x) * B(x)` has degree `< 2n`. The reduction step computes:

```
D[i] = C[i] - C[i+n] mod M
```

This corresponds to the identity `x^i * x^n = -x^i` in the quotient ring `Z_M[x]/(x^n + 1)`.

**Sources:** [algorithms/bfv/helper.py L42-L66](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L42-L66)

## Root of Unity Operations

These functions find and validate primitive roots of unity, which are fundamental to NTT-friendly parameter selection. For BFV to use NTT optimization, we need a prime modulus `q` and a primitive `2n`-th root of unity `ψ` in `Z_q`.

### Root of Unity Validation

```mermaid
flowchart TD

Input["isrootofunity(w, m, q)"]
CheckZero["w = 0?"]
CheckPower["w^(m/2) ≡ -1 (mod q)?"]
RetTrue["Return Truew is primitive m-th root"]
RetFalse["Return False"]

    Input -->|No| CheckZero
    CheckZero -->|Yes| RetFalse
    CheckZero -->|No| CheckPower
    CheckPower -->|Yes| RetTrue
    CheckPower -->|No| RetFalse
```

The `isrootofunity` function [algorithms/bfv/helper.py L69-L75](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L69-L75)

 verifies whether `w` is a primitive `m`-th root of unity modulo `q`. The test checks if `w^(m/2) ≡ -1 (mod q)`, which ensures:

* `w^m ≡ 1 (mod q)` (order divides m)
* `w^(m/2) ≡ -1 (mod q)` (order is exactly m, not a smaller divisor)

### Finding Primitive Roots

The `FindPrimitiveRoot` function [algorithms/bfv/helper.py L90-L108](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L90-L108)

 searches for a primitive `m`-th root of unity modulo `q`:

| Step | Description | Code Reference |
| --- | --- | --- |
| 1. Validate structure | Check that `q-1` is divisible by `m` | [algorithms/bfv/helper.py L91-L94](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L91-L94) |
| 2. Compute generator exponent | `g = (q-1)/m` | [algorithms/bfv/helper.py <br> 91](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L91-L91) |
| 3. Random search | Try random bases `a` and compute `b = a^g mod q` | [algorithms/bfv/helper.py L99-L106](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L99-L106) |
| 4. Validate candidate | Use `isrootofunity(b, m, q)` to verify | [algorithms/bfv/helper.py <br> 103](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L103-L103) |

The function attempts up to 100 random candidates before giving up. By Lagrange's theorem, if `q-1` is divisible by `m`, primitive roots exist and have density proportional to `φ(m)/m`, so the search typically succeeds quickly.

**Sources:** [algorithms/bfv/helper.py L68-L108](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L68-L108)

## Prime and Parameter Generation

The parameter generation functions produce NTT-friendly cryptographic parameters for BFV.

### NTT-Friendly Prime Generation

```mermaid
flowchart TD

Start["GetProperPrime(n, logq)"]
Compute["Compute search parametersfactor = 2nvalue = 2^logq - 2n + 1lbound = 2^(logq-1)"]
Loop["value > lbound?"]
CheckPrime["is_prime(value)?"]
Found["Return value"]
Decrement["value -= 2n"]
Fail["Raise Exception"]

    Start --> Compute
    Compute -->|No| Loop
    Loop -->|Yes| CheckPrime
    Loop -->|No| Fail
    CheckPrime -->|Yes| Found
    CheckPrime -->|No| Decrement
    Decrement -->|No| Loop
```

The `GetProperPrime` function [algorithms/bfv/helper.py L78-L87](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L78-L87)

 finds a prime `q` such that:

1. `q ≈ 2^logq` (target bit length)
2. `q ≡ 1 (mod 2n)` (divisibility requirement for `2n`-th roots of unity)

The search starts from `2^logq - 2n + 1` and decrements by `2n` until a prime is found. This ensures `q-1` is divisible by `2n`, which guarantees primitive `2n`-th roots exist.

### Complete Parameter Generation

The `ParamGen` function [algorithms/bfv/helper.py L111-L121](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L111-L121)

 orchestrates the complete parameter generation workflow:

| Parameter | Description | Computation |
| --- | --- | --- |
| `q` | NTT-friendly prime modulus | `GetProperPrime(n, logq)` |
| `psi` | Primitive `2n`-th root of unity | `FindPrimitiveRoot(2n, q)` |
| `psiv` | Inverse of `psi` modulo `q` | `modinv(psi, q)` |
| `w` | Primitive `n`-th root of unity | `psi^2 mod q` |
| `wv` | Inverse of `w` modulo `q` | `modinv(w, q)` |

The function loops until both a suitable prime and its corresponding root are found [algorithms/bfv/helper.py L112-L117](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L112-L117)

 The relationship `w = psi^2` ensures that if `psi` is a primitive `2n`-th root, then `w` is a primitive `n`-th root, which is used in the NTT forward transform.

**Sources:** [algorithms/bfv/helper.py L78-L121](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L78-L121)

## Function Dependency Graph

The following diagram shows how helper functions depend on each other and external modules:

```mermaid
flowchart TD

GenPrime["generate_prime.is_prime"]
Random["random.randint"]
egcd["egcd(a, b)"]
modinv["modinv(a, m)"]
isroot["isrootofunity(w, m, q)"]
findroot["FindPrimitiveRoot(m, q)"]
getprime["GetProperPrime(n, logq)"]
paramgen["ParamGen(n, logq)"]
intrev["intReverse(a, n)"]
idxrev["indexReverse(a, r)"]
refmul["RefPolMul(A, B, M)"]
refmulv2["RefPolMulv2(A, B)"]
BFV["BFV.py"]
Poly["poly.py"]
NTT["ntt.py"]

    findroot --> Random
    getprime --> GenPrime
    paramgen --> getprime
    paramgen --> findroot
    paramgen --> modinv
    BFV --> paramgen
    BFV --> modinv
    Poly --> refmul
    NTT --> idxrev
subgraph Polynomial_Multiplication ["Polynomial Multiplication"]
    refmul
    refmulv2
end

subgraph Bit_Reversal ["Bit Reversal"]
    intrev
    idxrev
    idxrev --> intrev
end

subgraph Parameter_Generation ["Parameter Generation"]
    paramgen
end

subgraph Prime_Generation ["Prime Generation"]
    getprime
end

subgraph Root_of_Unity ["Root of Unity"]
    isroot
    findroot
    findroot --> isroot
end

subgraph Modular_Arithmetic ["Modular Arithmetic"]
    egcd
    modinv
    gcd
    modinv --> egcd
end

subgraph External_Dependencies ["External Dependencies"]
    GenPrime
    Random
end
```

The diagram illustrates the modular design where:

* Low-level utilities (`egcd`, `gcd`, `isrootofunity`) have no dependencies
* Mid-level functions (`modinv`, `FindPrimitiveRoot`, `GetProperPrime`) compose low-level utilities
* High-level `ParamGen` orchestrates multiple mid-level functions
* External callers (`BFV.py`, `poly.py`, `ntt.py`) depend on specific helper functions

**Sources:** [algorithms/bfv/helper.py L1-L122](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/helper.py#L1-L122)