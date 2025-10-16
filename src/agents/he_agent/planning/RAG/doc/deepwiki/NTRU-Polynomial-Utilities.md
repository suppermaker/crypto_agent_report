# NTRU Polynomial Utilities

> **Relevant source files**
> * [algorithms/ntru/NTRUutil.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py)

## Purpose and Scope

This document covers the utility functions provided in [algorithms/ntru/NTRUutil.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py)

 These utilities support the core NTRU encryption and decryption operations by providing:

* Polynomial inversion in Galois fields (essential for key generation)
* Random polynomial generation following NTRU specifications
* Data conversion between strings, binary arrays, and polynomial coefficients
* Mathematical helper functions for primality testing and array padding

For information about how these utilities are used in key generation and decryption, see [NTRU Key Generation and Decryption](/pfsongzw/py-he/2.1-ntru-key-generation-and-decryption). For encryption operations that consume these utilities, see [NTRU Encryption](/pfsongzw/py-he/2.2-ntru-encryption).

**Sources:** [algorithms/ntru/NTRUutil.py L1-L214](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L1-L214)

## Utility Function Categories

The NTRUutil module provides four main categories of utilities that form the mathematical and data processing foundation for NTRU operations:

```mermaid
flowchart TD

POLY["Polynomial Operations"]
RAND["Random Generation"]
CONV["Data Conversion"]
HELP["Helper Functions"]
POLYINV["poly_inv()"]
POLYINV_DESC["Invert polynomials in GF(p) or GF(2^k)"]
GENRAND["genRand10()"]
GENRAND_DESC["Generate random polynomialswith specified +1/-1/0 counts"]
STR2BIT["str2bit()"]
BIT2STR["bit2str()"]
ARR2STR["arr2str()"]
STR2BIT_DESC["String → Binary array"]
BIT2STR_DESC["Binary array → String"]
ARR2STR_DESC["NumPy array → String"]
CHECKPRIME["checkPrime()"]
PADARR["padArr()"]
CHECKPRIME_DESC["Test integer primality"]
PADARR_DESC["Pad arrays with leading zeros"]

    POLY --> POLYINV
    RAND --> GENRAND
    CONV --> STR2BIT
    CONV --> BIT2STR
    CONV --> ARR2STR
    HELP --> CHECKPRIME
    HELP --> PADARR
subgraph Helper_Functions ["Helper Functions"]
    CHECKPRIME
    PADARR
    CHECKPRIME_DESC
    PADARR_DESC
    CHECKPRIME --> CHECKPRIME
    PADARR --> PADARR
end

subgraph Data_Conversion ["Data Conversion"]
    STR2BIT
    BIT2STR
    ARR2STR
    STR2BIT_DESC
    BIT2STR_DESC
    ARR2STR_DESC
    STR2BIT --> STR2BIT
    BIT2STR --> BIT2STR
    ARR2STR --> ARR2STR
end

subgraph Random_Generation ["Random Generation"]
    GENRAND
    GENRAND_DESC
    GENRAND --> GENRAND
end

subgraph Polynomial_Operations ["Polynomial Operations"]
    POLYINV
    POLYINV_DESC
    POLYINV --> POLYINV
end

subgraph NTRUutil_Module ["NTRUutil Module"]
    POLY
    RAND
    CONV
    HELP
end
```

**Sources:** [algorithms/ntru/NTRUutil.py L1-L214](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L1-L214)

## Polynomial Inversion in Galois Fields

### poly_inv Function

The `poly_inv()` function computes the multiplicative inverse of a polynomial in the quotient ring `Z/poly_mod[X]/poly_I`. This is critical for NTRU key generation, where the private key polynomials `f` must be invertible modulo both `p` and `q`.

```mermaid
flowchart TD

INPUT["Input:poly_in (coefficients)poly_I (ideal polynomial)poly_mod (modulus)"]
CHECK["checkPrime(poly_mod)"]
PRIME_PATH["Prime Modulus Path"]
PRIME_INV["Use sympy invert()in GF(poly_mod)"]
POWER2_PATH["Power-of-2 Path"]
POWER2_INV["Iterative Hensel Lifting:inv = 2inv - poly_ininv^2"]
VERIFY["Verify:(inv * poly_in) % poly_I = 1"]
OUTPUT["Return inverseas coefficient array"]
EMPTY["Return empty array"]

    INPUT --> CHECK
    CHECK -->|is 2^k| EMPTY
    VERIFY -->|success| OUTPUT
    VERIFY -->|failure| EMPTY
```

**Sources:** [algorithms/ntru/NTRUutil.py L33-L83](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L33-L83)

### Inversion Algorithm Details

The polynomial inversion uses different strategies based on the modulus value:

| Modulus Type | Algorithm | Implementation |
| --- | --- | --- |
| Prime `p` | Direct inversion in `GF(p)` | `sympy.invert()` with `GF(poly_mod, symmetric=False)` |
| Power of 2 (`2^k`) | Hensel lifting from `GF(2)` | Iterative: `inv = (2*inv - poly_in*inv^2) % poly_I` |
| Other | Not supported | Returns empty array |

The Hensel lifting approach for power-of-2 moduli follows the procedure from [arXiv:1311.1779](https://arxiv.org/abs/1311.1779):

1. Compute initial inverse in `GF(2)`
2. Lift to `GF(4)`, then `GF(8)`, ..., up to `GF(2^k)`
3. At each step: `inv ← (2·inv - poly_in·inv²) mod poly_I`

**Input Format:** Polynomials are represented as coefficient arrays where `[1, 0, 5, 0, 3]` represents `x^4 + 5x^2 + 3`.

**Output:** Returns coefficient array of the inverse polynomial, or empty array if inversion fails.

**Error Handling:** After computing the inverse, the function verifies that `(inv × poly_in) mod poly_I ≡ 1`. If verification fails, the program exits with an error message.

**Sources:** [algorithms/ntru/NTRUutil.py L33-L83](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L33-L83)

## Random Polynomial Generation

### genRand10 Function

The `genRand10()` function generates random polynomials with specified counts of `+1`, `-1`, and `0` coefficients. This is used to generate the private key polynomials `f`, `g` and the blinding polynomial `r` in NTRU encryption.

```mermaid
flowchart TD

INPUT["genRand10(L, P, M)"]
DESC["L: array lengthP: count of +1sM: count of -1s"]
CHECK["Validate: P + M ≤ L"]
ERROR["Exit with error"]
INIT["Initialize zero arrayof length L"]
POPULATE["Populate first P elements with +1Populate next M elements with -1Remaining elements stay 0"]
SHUFFLE["np.random.shuffle()"]
OUTPUT["Return randomized array"]

    INPUT --> DESC
    DESC -->|P + M > L| CHECK
    CHECK -->|P + M > L| ERROR
    CHECK -->|valid| INIT
    INIT -->|valid| POPULATE
    POPULATE --> SHUFFLE
    SHUFFLE --> OUTPUT
```

**Sources:** [algorithms/ntru/NTRUutil.py L96-L136](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L96-L136)

### Usage in NTRU

The random polynomial generation follows the NTRU specification from Hoffstein, Pipher, and Silverman (1998). Typical NTRU parameter sets specify the number of `+1` and `-1` coefficients to balance security and efficiency:

* **Private key `f`:** Generated with specific counts to ensure invertibility
* **Private key `g`:** Generated similarly to `f`
* **Blinding polynomial `r`:** Generated fresh for each encryption to provide semantic security

The function uses `np.random.shuffle()` to ensure uniform randomization of the coefficient positions.

**Sources:** [algorithms/ntru/NTRUutil.py L96-L136](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L96-L136)

## Data Conversion Functions

NTRU encryption operates on strings but internally works with polynomial coefficients. The conversion functions bridge these representations:

```mermaid
flowchart TD

BIN2["Binary Array"]
STR3["Recovered String"]
BLOCKS2["Coefficient Blocks"]
ARR["Array Representation"]
STR2["String"]
STR1["String"]
BIN1["Binary Array"]
BLOCKS["Coefficient Blocks"]

    ARR -->|Storage/transmission| STR2
    BIN1 -->|Block splitting| BLOCKS
subgraph Decryption_Pipeline ["Decryption Pipeline"]
    BIN2
    STR3
    BLOCKS2
    ARR
    STR1
    BIN1
    BIN2 -->|bit2str()| STR3
    BLOCKS2 -->|arr2str()| ARR
    STR1 -->|str2bit()| BIN1
end

subgraph Ciphertext_to_String_Pipeline ["Ciphertext to String Pipeline"]
end

subgraph String_to_Ciphertext_Pipeline ["String to Ciphertext Pipeline"]
    STR2
    BLOCKS
end
```

**Sources:** [algorithms/ntru/NTRUutil.py L139-L212](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L139-L212)

### str2bit Function

Converts a string to a binary representation as a NumPy integer array.

**Algorithm:**

1. Encode string to bytes using UTF-8
2. Convert bytes to integer (`int.from_bytes()`)
3. Convert integer to binary string (`bin()`)
4. Remove `"0b"` prefix
5. Convert each binary digit to array element

**Example:** The string `"Hi"` becomes an array of binary digits representing the UTF-8 encoding.

**Sources:** [algorithms/ntru/NTRUutil.py L162-L176](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L162-L176)

### bit2str Function

Converts a binary array back to the original string.

**Algorithm:**

1. Pad array length to be divisible by 8 (8 bits per character)
2. Convert array to string representation and remove spaces
3. Process in 8-bit chunks from the end (to handle padding correctly)
4. Convert each 8-bit chunk to a byte
5. Decode bytes to UTF-8 string

**Error Handling:** Uses `errors="ignore"` parameter in UTF-8 decoding to handle invalid byte sequences gracefully.

**Sources:** [algorithms/ntru/NTRUutil.py L180-L211](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L180-L211)

### arr2str Function

Converts a NumPy array to a space-separated string representation.

**Algorithm:**

1. Convert array to string using `np.array_str()`
2. Remove square brackets
3. Remove newlines
4. Normalize whitespace (replace multiple spaces with single space)

This function is used to serialize polynomial coefficients for storage or transmission.

**Sources:** [algorithms/ntru/NTRUutil.py L139-L159](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L139-L159)

## Helper Functions

### checkPrime Function

Tests whether an integer is prime using trial division.

```mermaid
flowchart TD

INPUT["checkPrime(P)"]
CHECK1["P ≤ 1?"]
CHECK2["P = 2 or P = 3?"]
LOOP["Test divisibility:for i in range(4, P//2):if P % i = 0: not prime"]
FALSE["Return False"]
TRUE["Return True"]

    INPUT -->|no| CHECK1
    CHECK1 -->|yes| FALSE
    CHECK1 -->|no| CHECK2
    CHECK2 -->|yes| TRUE
    CHECK2 -->|no| LOOP
    LOOP -->|divisible| FALSE
    LOOP -->|no divisors| TRUE
```

**Performance Note:** This is a naive O(n) primality test suitable for small primes. It is used by `poly_inv()` to determine which inversion algorithm to apply.

**Sources:** [algorithms/ntru/NTRUutil.py L10-L29](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L10-L29)

### padArr Function

Pads a NumPy integer array with leading zeros to reach a specified length.

**Parameters:**

* `A_in`: Input array to pad
* `A_out_size`: Desired output length

**Implementation:** Uses `np.pad()` with `(A_out_size - len(A_in), 0)` padding on the left side and constant value `0`.

**Usage:** This function ensures polynomial coefficient arrays have consistent length, which is necessary for proper polynomial operations in the ring `Z[X]/(X^N - 1)`.

**Sources:** [algorithms/ntru/NTRUutil.py L87-L92](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L87-L92)

## Dependencies

The NTRUutil module relies on the following external libraries:

| Library | Purpose | Usage |
| --- | --- | --- |
| `numpy` | Efficient array operations | Array creation, shuffling, padding |
| `sympy` | Symbolic polynomial algebra | Polynomial inversion in Galois fields |
| `math` | Basic math functions | `log()` for power-of-2 detection, `gcd()` |
| `random` | Random number generation | Used by NumPy's shuffle |

**Key Import:** The module uses `from sympy import Poly, symbols, GF, invert` to access sympy's symbolic polynomial capabilities, particularly for computing inverses in Galois fields.

**Configuration:** Sets NumPy print options to `threshold=sys.maxsize` to ensure full array printing without truncation.

**Sources:** [algorithms/ntru/NTRUutil.py L1-L8](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/ntru/NTRUutil.py#L1-L8)