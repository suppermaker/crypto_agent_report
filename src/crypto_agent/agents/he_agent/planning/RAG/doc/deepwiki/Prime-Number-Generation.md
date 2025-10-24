# Prime Number Generation

> **Relevant source files**
> * [algorithms/bfv/generate_prime.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py)

## Purpose and Scope

This document explains the prime number generation system used in the BFV homomorphic encryption scheme. The system generates large cryptographically-secure prime numbers using the Miller-Rabin probabilistic primality test with pre-screening optimization. These primes are essential for constructing the polynomial ring parameters in BFV encryption.

For information about how these primes are used in BFV parameter generation, see [Helper Utilities](/pfsongzw/HE/2.3.3-helper-utilities). For the overall BFV mathematical foundation, see [BFV Mathematical Foundation](/pfsongzw/HE/2.3-bfv-mathematical-foundation).

**Sources:** [algorithms/bfv/generate_prime.py L1-L85](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L1-L85)

---

## Overview

The prime generation module provides three core functions that work together to efficiently generate large prime numbers suitable for cryptographic use:

| Function | Purpose | Key Parameters |
| --- | --- | --- |
| `is_prime(n, s)` | Determines if a number is prime | `n`: candidate number`s`: security parameter (default 11) |
| `miller_rabin(p, s)` | Probabilistic primality test | `p`: candidate prime`s`: number of test rounds |
| `generate_large_prime(k, s)` | Generates a k-bit prime | `k`: desired bit length`s`: security parameter |

The system achieves efficiency through a two-stage testing process: fast pre-screening against small primes, followed by Miller-Rabin testing for candidates that pass the initial filter. With the default security parameter `s=11`, the error probability is less than 2^-80.

**Sources:** [algorithms/bfv/generate_prime.py L19-L84](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L19-L84)

---

## Architecture and Data Flow

```mermaid
flowchart TD

Helper["helper.pyParamGen / GetProperPrime"]
GenLarge["generate_large_prime(k, s=11)Generate k-bit prime"]
IsPrime["is_prime(n, s=11)Pre-screen + Test"]
MillerRabin["miller_rabin(p, s)Probabilistic primality test"]
Random["random.randrangeMersenne Twister RNG"]

    Helper -->|request k-bit prime| GenLarge
    GenLarge -->|sample candidates| Random
    GenLarge -->|return prime| Helper
subgraph External_Dependencies ["External Dependencies"]
    Random
end

subgraph Prime_Generation_Module_generate_primepy ["Prime Generation Module (generate_prime.py)"]
    GenLarge
    IsPrime
    MillerRabin
    GenLarge -->|candidate n| IsPrime
    IsPrime -->|if passes pre-screen| MillerRabin
    MillerRabin -->|True/False| IsPrime
    IsPrime -->|True/False| GenLarge
end

subgraph BFV_Parameter_Generation ["BFV Parameter Generation"]
    Helper
end
```

**Prime Generation Data Flow Diagram**

This diagram shows how the prime generation module integrates with BFV's parameter generation and how the three main functions interact. The `generate_large_prime` function repeatedly samples candidates, which are filtered through `is_prime`, which may invoke `miller_rabin` for more thorough testing.

**Sources:** [algorithms/bfv/generate_prime.py L19-L84](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L19-L84)

---

## Miller-Rabin Primality Test

The Miller-Rabin test is a probabilistic algorithm that determines whether a number is composite or probably prime. The implementation in `miller_rabin(p, s=11)` follows the standard algorithm:

### Algorithm Steps

1. **Decompose p-1 into 2^u × r** where r is odd [algorithms/bfv/generate_prime.py L20-L25](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L20-L25) * Initialize `r = p - 1` and `u = 0` * While r is even, divide r by 2 and increment u * Result: `p - 1 = 2^u × r`
2. **Perform s test rounds** [algorithms/bfv/generate_prime.py L28-L42](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L28-L42) * For each round, choose random base `a` in range [2, p-2] * Compute `z = a^r mod p` * If `z ≠ 1` and `z ≠ p-1`, perform witness check: * Square z repeatedly (up to u-1 times) * If `z = 1` before reaching `p-1`, return False (composite) * If `z = p-1`, break early (passed this round) * If z never reaches `p-1`, return False (composite)
3. **Return result** * If all s rounds pass, return True (probably prime)

```mermaid
flowchart TD

Start["miller_rabin(p, s)"]
Decompose["Decompose p-1 = 2^u × r(r odd)"]
LoopStart["Round i < s?"]
ChooseA["Choose random a ∈ [2, p-2]"]
ComputeZ["z = a^r mod p"]
CheckZ1["z = 1 orz = p-1?"]
InnerLoop["j < u-1?"]
CheckZ2["z = p-1?"]
Square["z = z^2 mod p"]
CheckZ3["z = 1?"]
ReturnFalse["Return False(Composite)"]
NextRound["i++"]
ReturnTrue["Return True(Probably Prime)"]

    Start --> Decompose
    Decompose -->|No| LoopStart
    LoopStart -->|Yes| ChooseA
    LoopStart -->|No| ReturnTrue
    ChooseA -->|Yes| ComputeZ
    ComputeZ -->|Yes| CheckZ1
    CheckZ1 -->|No| NextRound
    CheckZ1 -->|No| InnerLoop
    InnerLoop -->|Yes| CheckZ2
    InnerLoop -->|Yes| ReturnFalse
    CheckZ2 -->|Yes| NextRound
    CheckZ2 -->|No| Square
    Square -->|No| CheckZ3
    CheckZ3 -->|Yes| ReturnFalse
    CheckZ3 -->|No| InnerLoop
    NextRound -->|No| LoopStart
```

**Miller-Rabin Algorithm Flowchart**

### Security Parameter

The security parameter `s` (default 11) controls the number of test rounds. Each round that a composite number passes has probability at most 1/4 of being a false positive. Therefore, with 11 rounds, the error probability is at most (1/4)^11 ≈ 2^-22. However, for numbers that pass the pre-screening, empirical analysis suggests much better bounds, achieving less than 2^-80 error probability [algorithms/bfv/generate_prime.py L73-L74](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L73-L74)

**Sources:** [algorithms/bfv/generate_prime.py L19-L42](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L19-L42)

---

## Prime Pre-Screening

The `is_prime(n, s=11)` function optimizes primality testing by filtering out obvious composites before invoking the expensive Miller-Rabin test:

### Pre-Screening Strategy

1. **Trivial checks** [algorithms/bfv/generate_prime.py L59-L60](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L59-L60) * Ensure `n >= 3` * Check if n is odd (using bitwise AND: `n & 1 != 0`)
2. **Small prime divisibility** [algorithms/bfv/generate_prime.py L49-L65](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L49-L65) * Test divisibility by all primes under 1000 * The `lowPrimes` array contains 168 primes: [3, 5, 7, 11, ..., 997] * If `n % p == 0` for any small prime p (and n ≠ p), return False
3. **Miller-Rabin test** [algorithms/bfv/generate_prime.py 66](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L66-L66) * Only if n passes all pre-screening tests * Call `miller_rabin(n, s)`

### Small Primes List

The implementation maintains a hardcoded list of all primes from 3 to 997 (2 is excluded since even numbers are filtered by the bitwise check):

```mermaid
flowchart TD

Range1["3, 5, 7, 11, ... 97"]
Range2["101, 103, 107, ... 199"]
Range3["211, 223, 227, ... 293"]
Range4["307, 311, 313, ... 397"]
Range5["401, 409, 419, ... 499"]
Range6["503, 509, 521, ... 599"]
Range7["601, 607, 613, ... 691"]
Range8["701, 709, 719, ... 769"]
Range9["787, 797, 809, ... 883"]
Range10["887, 907, 911, ... 997"]
Candidate["Candidate n"]
Check1["Check n % 3"]
Check2["Check n % 5"]
Check3["Check n % 7"]
DotDot["..."]
CheckN["Check n % 997"]
MR["miller_rabin(n, s)"]

    Candidate --> Check1
    Check1 --> Check2
    Check2 --> Check3
    Check3 --> DotDot
    DotDot --> CheckN
    CheckN --> MR
subgraph lowPrimes_Array_168_primes ["lowPrimes Array [168 primes]"]
    Range1
    Range2
    Range3
    Range4
    Range5
    Range6
    Range7
    Range8
    Range9
    Range10
end
```

**Pre-Screening Process with Small Primes**

This pre-screening dramatically reduces the number of Miller-Rabin invocations, as most composite numbers are eliminated in this phase.

**Sources:** [algorithms/bfv/generate_prime.py L45-L67](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L45-L67)

---

## Large Prime Generation

The `generate_large_prime(k, s=11)` function generates a prime of exactly k bits using random sampling with primality testing:

### Generation Process

[ERROR_PROCESSING_ELEMENT: PRE]

**Large Prime Generation Sequence**

### Implementation Details

| Aspect | Implementation |
| --- | --- |
| **Bit length** | Candidates sampled from range <FileRef file-url="[https://github.com/pfsongzw/HE/blob/114f87de/2^(k-1)](https://github.com/pfsongzw/HE/blob/114f87de/2%5E(k-1)), 2^k) to ensure exactly k bits |

### Expected Performance

By the Prime Number Theorem, approximately 1 in ln(n) numbers near n is prime. For k-bit numbers around 2^k, this is approximately 1 in (k × ln(2)) ≈ k/1.44. With pre-screening eliminating most composites quickly, the expected number of candidates tested is quite small.

**Sources:** [algorithms/bfv/generate_prime.py L69-L84](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L69-L84)

---

## Integration with BFV Parameters

The prime generation module is invoked during BFV parameter setup to create the ciphertext modulus q. The process follows this workflow:

### Parameter Generation Workflow

```mermaid
flowchart TD

BFVDemo["BFV_demo.pyInitialize BFV scheme"]
ParamGen["helper.ParamGen(n, logq)Generate all parameters"]
GetPrime["helper.GetProperPrime(n, logq)Find suitable prime"]
GenLarge["generate_prime.generate_large_prime(k)Generate k-bit prime"]
Validate["Validate:q ≡ 1 (mod 2n)q is prime"]
FindRoot["helper.FindPrimitiveRoot(2n, q)Find ψ and ω"]

    BFVDemo -->|n, logq| ParamGen
    ParamGen -->|n, logq| GetPrime
    GetPrime -->|k = logq| GenLarge
    GenLarge -->|candidate q| Validate
    Validate -->|if invalid| GenLarge
    Validate -->|if valid| FindRoot
    FindRoot -->|if valid| ParamGen
    ParamGen -->|q, ψ, ψ⁻¹, ω, ω⁻¹| BFVDemo
```

**BFV Parameter Generation Integration**

### Required Prime Properties

For BFV to function correctly, the generated prime q must satisfy:

1. **Bit length**: `q` must be approximately `logq` bits to control noise growth
2. **Congruence**: `q ≡ 1 (mod 2n)` to ensure 2n-th roots of unity exist in Z_q
3. **Size**: `q` must be large enough to support the desired number of homomorphic operations

The `GetProperPrime` function in `helper.py` repeatedly calls `generate_large_prime` until it finds a prime satisfying these constraints. Once found, the prime enables construction of the polynomial ring R_q = Z_q[X]/(X^n + 1) used throughout BFV encryption.

**Sources:** [algorithms/bfv/generate_prime.py L69-L84](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L69-L84)

---

## Function Reference

### miller_rabin(p, s=11)

Performs the Miller-Rabin probabilistic primality test on candidate p.

**Parameters:**

* `p` (int): Candidate number to test
* `s` (int): Security parameter, number of test rounds (default 11)

**Returns:**

* `bool`: True if p is probably prime, False if p is composite

**Location:** [algorithms/bfv/generate_prime.py L19-L42](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L19-L42)

---

### is_prime(n, s=11)

Determines if n is prime using pre-screening followed by Miller-Rabin testing.

**Parameters:**

* `n` (int): Number to test for primality
* `s` (int): Security parameter for Miller-Rabin (default 11)

**Returns:**

* `bool`: True if n is prime (or passes with error < 2^-80), False if composite

**Location:** [algorithms/bfv/generate_prime.py L45-L67](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L45-L67)

---

### generate_large_prime(k, s=11)

Generates a random prime number with exactly k bits.

**Parameters:**

* `k` (int): Desired bit length of the prime
* `s` (int): Security parameter for primality testing (default 11)

**Returns:**

* `int`: A k-bit prime number

**Raises:**

* `Exception`: If no prime found after maximum attempts

**Location:** [algorithms/bfv/generate_prime.py L69-L84](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L69-L84)

---

## Module Dependencies

```mermaid
flowchart TD

GenPrime["generate_prime.py"]
Helper["helper.py(Section 2.3.3)"]
BFV["BFV.py(Section 2.1)"]
Random["random (stdlib)"]
Math["math (stdlib)"]

    Helper -->|calls generate_large_prime| GenPrime
    BFV -->|calls ParamGen| Helper
    GenPrime -->|uses randrange| Random
    GenPrime -->|uses log| Math
```

**Module Dependency Graph**

The prime generation module is a leaf node in the dependency graph, depending only on Python standard library modules (`random` and `math`). It is called by `helper.py` during parameter generation, which in turn is used by the core `BFV.py` implementation.

**Sources:** [algorithms/bfv/generate_prime.py L15-L17](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/bfv/generate_prime.py#L15-L17)