# Paillier Mathematical Utilities

> **Relevant source files**
> * [algorithms/paillier/util.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py)

## Purpose and Scope

This document covers the mathematical utility functions in [algorithms/paillier/util.py L1-L444](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L1-L444)

 that provide foundational operations for the Paillier cryptosystem. These utilities implement modular arithmetic, prime number generation and testing, integer square roots, and base64 encoding for large integers. The module includes optional optimizations using GMP (via `gmpy2`) and PyCrypto libraries, with pure Python fallbacks when these libraries are unavailable.

For information about how these utilities are used in Paillier encryption operations, see [Paillier Core Cryptography](/pfsongzw/py-he/3.1-paillier-core-cryptography). For the command-line interface that uses these utilities for key generation, see [Paillier Command-Line Interface](/pfsongzw/py-he/3.4-paillier-command-line-interface).

**Sources:** [algorithms/paillier/util.py L1-L444](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L1-L444)

---

## Module Architecture and Dependencies

The utility module is designed with a two-tier implementation strategy: optimized operations using external libraries when available, and pure Python fallbacks to ensure portability.

### Dependency Detection and Thresholds

```mermaid
flowchart TD

IMPORT["Import Attempts"]
GMP_TRY["try: import gmpy2"]
CRYPTO_TRY["try: import Crypto.Util.number"]
GMP_TRUE["HAVE_GMP = True"]
GMP_FALSE["HAVE_GMP = False"]
CRYPTO_TRUE["HAVE_CRYPTO = True"]
CRYPTO_FALSE["HAVE_CRYPTO = False"]
POWMOD_THRESH["_USE_MOD_FROM_GMP_SIZE= 1 << 16(2^16 = 65536)"]
MULMOD_THRESH["_USE_MULMOD_FROM_GMP_SIZE= 1 << 1000(2^1000)"]
subgraph Performance_Thresholds ["Performance Thresholds"]
    POWMOD_THRESH
    MULMOD_THRESH
end

subgraph Optional_Library_Detection ["Optional Library Detection"]
    IMPORT
    GMP_TRY
    CRYPTO_TRY
    GMP_TRUE
    GMP_FALSE
    CRYPTO_TRUE
    CRYPTO_FALSE
end
```

**Sources:** [algorithms/paillier/util.py L21-L36](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L21-L36)

The module detects availability of two optional libraries at import time:

| Library | Variable | Purpose | Fallback |
| --- | --- | --- | --- |
| `gmpy2` | `HAVE_GMP` | Optimized arbitrary-precision arithmetic | Pure Python arithmetic |
| `Crypto.Util.number` | `HAVE_CRYPTO` | Cryptographically secure prime generation | Custom Miller-Rabin implementation |

**Sources:** [algorithms/paillier/util.py L21-L31](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L21-L31)

---

## Modular Arithmetic Operations

The module provides three core modular arithmetic operations with intelligent switching between GMP and Python implementations based on operand size.

### powmod Function

```mermaid
flowchart TD

START["powmod(a, b, c)"]
CHECK_ONE["a == 1?"]
RETURN_ONE["return 1"]
CHECK_SIZE["max(a,b,c) < 65536or HAVE_GMP == False?"]
PYTHON_POW["return pow(a, b, c)(Python built-in)"]
GMP_POW["return int(gmpy2.powmod(a, b, c))(GMP optimized)"]
```

**Function:** `powmod(a, b, c)` computes `(a ** b) % c`

**Optimization Strategy:**

* Returns `1` immediately if `a == 1` (early exit)
* Uses Python's built-in `pow(a, b, c)` for small operands (< 65,536) or when GMP unavailable
* Uses `gmpy2.powmod()` for large operands when GMP is available

**Sources:** [algorithms/paillier/util.py L38-L50](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L38-L50)

### mulmod Function

**Function:** `mulmod(a, b, c)` computes `(a * b) % c`

**Optimization Strategy:**

* Uses Python's `a * b % c` for operands below 2^1000 or when GMP unavailable
* Converts operands to `gmpy2.mpz` and uses `gmpy2.mod(gmpy2.mul(a, b), c)` for very large operands

The threshold for `mulmod` is much higher (2^1000) than for `powmod` (2^16) because modular multiplication has less overhead difference between Python and GMP implementations.

**Sources:** [algorithms/paillier/util.py L53-L64](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L53-L64)

### invert Function

**Function:** `invert(a, b)` computes the multiplicative inverse of `a` modulo `b`, returning `x` where `a * x ≡ 1 (mod b)`

**Implementation:**

```mermaid
flowchart TD

START["invert(a, b)"]
CHECK_GMP["HAVE_GMP?"]
GMP_PATH["s = gmpy2.invert(a, b)"]
CHECK_ZERO["s == 0?"]
RAISE_GMP["raise ZeroDivisionError"]
RETURN_GMP["return s"]
PYTHON_PATH["r, s, _ = extended_euclidean_algorithm(a, b)"]
CHECK_GCD["r != 1?"]
RAISE_PYTHON["raise ZeroDivisionError"]
RETURN_PYTHON["return s % b"]
```

When GMP is unavailable, `invert` uses the Extended Euclidean Algorithm to compute the inverse.

**Sources:** [algorithms/paillier/util.py L85-L103](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L85-L103)

---

## Extended Euclidean Algorithm

**Function:** `extended_euclidean_algorithm(a, b)` returns `(r, s, t)` such that `r = s*a + t*b` and `r = gcd(a, b)`

**Algorithm Implementation:**

The function implements the standard iterative Extended Euclidean Algorithm:

1. Initialize: `r₀, r₁ = a, b`; `s₀, s₁ = 1, 0`; `t₀, t₁ = 0, 1`
2. While `r₁ ≠ 0`: * `q = r₀ // r₁` * Update: `r₀, r₁ = r₁, r₀ - q*r₁` * Update: `s₀, s₁ = s₁, s₀ - q*s₁` * Update: `t₀, t₁ = t₁, t₀ - q*t₁`
3. Return `(r₀, s₀, t₀)`

This algorithm is used by `invert` to compute modular inverses when GMP is not available.

**Sources:** [algorithms/paillier/util.py L67-L82](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L67-L82)

---

## Prime Number Generation and Testing

The module provides a complete suite of functions for generating and verifying prime numbers, essential for Paillier key generation.

### Prime Generation Strategy

```mermaid
flowchart TD

START["getprimeover(N)Generate N-bit prime"]
CHECK_GMP["HAVE_GMP?"]
GMP_RAND["randfunc = SystemRandom()r = gmpy2.mpz(randfunc.getrandbits(N))"]
GMP_SET["r = gmpy2.bit_set(r, N-1)(ensure N bits)"]
GMP_NEXT["return gmpy2.next_prime(r)"]
CHECK_CRYPTO["HAVE_CRYPTO?"]
CRYPTO_PATH["return number.getPrime(N, os.urandom)"]
PYTHON_RAND["randfunc = SystemRandom()n = randfunc.randrange(2^(N-1), 2^N) | 1"]
PYTHON_LOOP["while not is_prime(n):    n += 2"]
PYTHON_RETURN["return n"]
```

**Sources:** [algorithms/paillier/util.py L106-L124](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L106-L124)

The `getprimeover` function has three implementation tiers:

| Priority | Condition | Implementation | Method |
| --- | --- | --- | --- |
| 1 | `HAVE_GMP == True` | `gmpy2.next_prime()` | Generate random N-bit number, find next prime |
| 2 | `HAVE_CRYPTO == True` | `number.getPrime()` | PyCrypto's cryptographic prime generator |
| 3 | Neither available | Custom implementation | Random odd number + `is_prime()` loop |

**Sources:** [algorithms/paillier/util.py L106-L124](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L106-L124)

### Primality Testing Functions

#### is_prime Function

```mermaid
flowchart TD

START["is_prime(n, mr_rounds=25)"]
CHECK_SMALL["n <= 17863?(last in first_primes)"]
CHECK_LIST["n in first_primes?"]
RETURN_TRUE["return True"]
RETURN_FALSE["return False"]
TRIAL_DIV["for p in first_primes:    if n % p == 0:        return False"]
MILLER["return miller_rabin(n, mr_rounds)"]
```

**Function:** `is_prime(n, mr_rounds=25)` tests whether `n` is probably prime

**Algorithm:**

1. **Small prime lookup:** If `n ≤ 17863`, check against `first_primes` list for instant result
2. **Trial division:** Test divisibility by all primes in `first_primes` (quick rejection of composites)
3. **Miller-Rabin test:** Run `mr_rounds` iterations (default 25) for probabilistic verification

**Accuracy:** With 25 rounds, probability of false positive is `2^(-50)` (extremely low)

**Sources:** [algorithms/paillier/util.py L421-L443](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L421-L443)

#### miller_rabin Function

**Function:** `miller_rabin(n, k)` implements the probabilistic Miller-Rabin primality test

**Algorithm Steps:**

1. Write `n-1 = 2^r × d` where `d` is odd
2. For each of `k` iterations: * Choose random witness `a ∈ [2, n-2]` * Compute `x = a^d mod n` * If `x = 1` or `x = n-1`, continue to next witness * Square `x` repeatedly `r-1` times, checking if `x = n-1` * If no `x = n-1` found, return `False` (composite)
3. Return `True` (probably prime)

**Probability:** Each iteration reduces false positive probability by factor of 4, so `k` iterations give probability < `4^(-k)`

**Sources:** [algorithms/paillier/util.py L381-L418](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L381-L418)

#### first_primes List

The module includes a precomputed list of the first 2048 prime numbers (from 2 to 17863) stored in `first_primes`. This list is used for:

* Quick primality verification of small numbers
* Trial division to quickly eliminate composites before Miller-Rabin testing

**Sources:** [algorithms/paillier/util.py L195-L378](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L195-L378)

---

## Integer Square Root

The module provides integer square root computation, used in certain cryptographic operations.

### isqrt Function

```mermaid
flowchart TD

START["isqrt(N)"]
CHECK["HAVE_GMP?"]
GMP["return int(gmpy2.isqrt(N))"]
PYTHON["return improved_i_sqrt(N)"]

    START -->|True| CHECK
    CHECK -->|True| GMP
    CHECK -->|False| PYTHON
```

**Function:** `isqrt(N)` returns the integer square root of `N` (the largest integer `m` such that `m² ≤ N`)

**Sources:** [algorithms/paillier/util.py L127-L132](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L127-L132)

### improved_i_sqrt Implementation

**Function:** `improved_i_sqrt(n)` is a pure Python implementation using bit manipulation

**Algorithm:**

1. Handle base cases: `n = 0` returns `0`
2. Compute initial guess: `i = floor((1 + floor(log₂(n))) / 2)`, `m = 2^i`
3. Refine using binary search in the bit space
4. Return final result `m`

The algorithm works by constructing the square root bit-by-bit from most significant to least significant, maintaining the invariant that `m²` is the largest perfect square not exceeding `n` with the bits processed so far.

**Sources:** [algorithms/paillier/util.py L135-L161](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L135-L161)

---

## Base64 Encoding for Large Integers

The module provides Base64url encoding/decoding for large integers, used for serializing cryptographic keys and ciphertexts in JSON Web Key (JWK) format.

### Encoding/Decoding Pipeline

```mermaid
flowchart TD

STR2["Base64url String"]
PAD["Add '=' paddingif needed"]
DECODE["urlsafe_b64decode()"]
HEXLIFY["hexlify()Convert to hex"]
INT2["int(hex_string, 16)"]
INT["Large Integer"]
HEX["hex(source)Add padding if odd length"]
BYTES["unhexlify()Convert to bytes"]
B64["urlsafe_b64encode()Base64 encode"]
STRIP["Strip trailing '='"]
STR["Base64url String"]

    STRIP --> STR
subgraph Base64url_to_Integer ["Base64url to Integer"]
    STR2
    PAD
    DECODE
    HEXLIFY
    INT2
    INT
    HEX
    BYTES
    B64
    STRIP
    STR2 --> PAD
    PAD --> DECODE
    DECODE --> HEXLIFY
    HEXLIFY --> INT2
    INT --> HEX
    HEX --> BYTES
    BYTES --> B64
    B64 --> STRIP
end

subgraph Integer_to_Base64url ["Integer to Base64url"]
    STR
end
```

**Sources:** [algorithms/paillier/util.py L165-L190](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L165-L190)

### Base64url Utility Functions

| Function | Input | Output | Purpose |
| --- | --- | --- | --- |
| `base64url_encode(payload)` | `bytes` or `str` | `str` | Encode to Base64url (no padding) |
| `base64url_decode(payload)` | `str` | `bytes` | Decode from Base64url (add padding) |
| `int_to_base64(source)` | `int` | `str` | Convert integer → hex → bytes → Base64url |
| `base64_to_int(source)` | `str` | `int` | Convert Base64url → bytes → hex → integer |

**Key Features:**

* Uses URL-safe Base64 alphabet (replaces `+/` with `-_`)
* Strips padding `=` characters for compact representation
* Handles odd-length hex strings by prepending `0`
* Asserts that source integer is non-zero in `int_to_base64`

**Sources:** [algorithms/paillier/util.py L165-L190](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L165-L190)

---

## Utility Function Dependencies in Paillier Core

The following diagram shows how the utility functions support the Paillier cryptosystem:

```mermaid
flowchart TD

KEYGEN["generate_paillier_keypair()"]
PUBKEY["PaillierPublicKey"]
PRIVKEY["PaillierPrivateKey"]
ENCRYPT["raw_encrypt()"]
DECRYPT["raw_decrypt()"]
GETPRIME["getprimeover(N)Generate primes p, q"]
INVERT["invert(a, b)Compute modular inverse"]
POWMOD["powmod(a, b, c)Modular exponentiation"]
MULMOD["mulmod(a, b, c)Modular multiplication"]
BASE64_ENC["int_to_base64()Serialize keys"]
BASE64_DEC["base64_to_int()Deserialize keys"]

    KEYGEN -->|Generate p, q| GETPRIME
    KEYGEN -->|Compute λ inverse| INVERT
    ENCRYPT -->|c = g^m * r^n mod n²| POWMOD
    ENCRYPT -->|Multiply encrypted values| MULMOD
    DECRYPT -->|m = L(c^λ mod n²) * μ mod n| POWMOD
    DECRYPT -->|Multiply during decryption| MULMOD
subgraph algorithmspaillierutilpy_Functions ["algorithms/paillier/util.py Functions"]
    GETPRIME
    INVERT
    POWMOD
    MULMOD
    BASE64_ENC
    BASE64_DEC
end

subgraph algorithmspaillierpaillierpy ["algorithms/paillier/paillier.py"]
    KEYGEN
    PUBKEY
    PRIVKEY
    ENCRYPT
    DECRYPT
    PRIVKEY -->|Store public key| PUBKEY
end
```

**Sources:** [algorithms/paillier/util.py L1-L444](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L1-L444)

 [algorithms/paillier/paillier.py L1-L500](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/paillier.py#L1-L500)

---

## Performance Characteristics

### GMP Optimization Thresholds

The module uses empirically determined thresholds to decide when to use GMP implementations:

| Operation | Threshold | Reason |
| --- | --- | --- |
| `powmod` | 2^16 (65,536) | GMP overhead vs. performance crossover point |
| `mulmod` | 2^1000 | Multiplication has less benefit from GMP until very large numbers |

These thresholds balance the overhead of converting to GMP types against the performance benefits for large-integer arithmetic.

**Sources:** [algorithms/paillier/util.py L33-L36](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L33-L36)

### Library Performance Comparison

| Function | Pure Python | With GMP | With PyCrypto | Notes |
| --- | --- | --- | --- | --- |
| `powmod` (large) | Slower | **Fastest** | N/A | GMP implementation highly optimized |
| `mulmod` (large) | Slower | **Fastest** | N/A | Significant speedup for 1000+ bit numbers |
| `invert` | Uses extended Euclidean | **Faster** | N/A | GMP native implementation |
| `getprimeover` | Trial division loop | **Fast** next_prime | **Fast** getPrime | GMP and PyCrypto comparable |
| `is_prime` | Miller-Rabin | Same algorithm | N/A | No GMP optimization for primality testing |
| `isqrt` | Iterative algorithm | **Instant** | N/A | GMP uses optimized algorithm |

**Sources:** [algorithms/paillier/util.py L1-L444](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L1-L444)

---

## Usage Examples

### Generating a Large Prime

```
# Generate a 2048-bit prime for Paillier key generation
from algorithms.paillier.util import getprimeover

p = getprimeover(2048)  # Returns a random 2048-bit prime
# Uses gmpy2.next_prime if available, falls back to PyCrypto or custom implementation
```

### Modular Inverse Computation

```
from algorithms.paillier.util import invert

# Compute multiplicative inverse of 7 mod 26
# 7 * x ≡ 1 (mod 26)
x = invert(7, 26)  # Returns 15 (since 7 * 15 = 105 ≡ 1 mod 26)
```

### Testing Primality

```
from algorithms.paillier.util import is_prime

n = 2**127 - 1  # Mersenne prime M127
is_prime(n)  # Returns True after 25 Miller-Rabin rounds
```

### Large Integer Serialization

```
from algorithms.paillier.util import int_to_base64, base64_to_int

# Serialize a large public key modulus
n = 12345678901234567890123456789012345678901234567890
encoded = int_to_base64(n)  # Returns Base64url string

# Deserialize back to integer
decoded = base64_to_int(encoded)  # Returns original integer
assert decoded == n
```

**Sources:** [algorithms/paillier/util.py L38-L190](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/paillier/util.py#L38-L190)