# Key Generation Patterns

> **Relevant source files**
> * [algorithms/lightphe/cryptosystems/Benaloh.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py)
> * [algorithms/lightphe/cryptosystems/Paillier.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py)
> * [algorithms/lightphe/cryptosystems/RSA.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py)

This document details the common patterns used across cryptosystem implementations in LightPHE for key generation, parameter selection, and validation. These patterns ensure cryptographic security through proper prime selection, parameter validation, and key structure organization.

For information about how these keys are used in encryption operations, see [Re-encryption and Semantic Security](/pfsongzw/1213/7.3-re-encryption-and-semantic-security). For details on how floating-point values are encrypted with these keys, see [Float Encryption Strategy](/pfsongzw/1213/7.1-float-encryption-strategy).

---

## Overview of Key Generation Workflow

All cryptosystems in LightPHE follow a common workflow pattern for key generation, though the specific parameters and validation rules differ significantly based on the mathematical properties of each scheme.

```mermaid
flowchart TD

INIT["init(keys, key_size)"]
CHECK["keysprovided?"]
USE["Use provided keys"]
GEN["generate_keys(key_size)"]
PRIME["Prime Selectionsympy.randprime()"]
PARAM["Parameter Computationn, phi, etc."]
VALID["ValidationRequired?"]
VALIDATE["Validate ParametersGCD, coprimality, etc."]
PASS["Valid?"]
STRUCT["Structure Keyspublic_key & private_key"]
STORE["Store in self.keys"]
MODULO["Set plaintext_modulo& ciphertext_modulo"]

    INIT --> CHECK
    CHECK --> USE
    CHECK --> GEN
    GEN --> PRIME
    PRIME --> PARAM
    PARAM --> VALID
    VALID --> VALIDATE
    VALIDATE --> PASS
    PASS --> PRIME
    PASS --> STRUCT
    VALID --> STRUCT
    USE --> STORE
    STRUCT --> STORE
    STORE --> MODULO
```

**Sources:**

* [algorithms/lightphe/cryptosystems/RSA.py L17-L33](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py#L17-L33)
* [algorithms/lightphe/cryptosystems/Paillier.py L18-L28](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L18-L28)
* [algorithms/lightphe/cryptosystems/Benaloh.py L12-L22](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L12-L22)

---

## Prime Selection Patterns

All cryptosystems use `sympy.randprime()` for cryptographically secure prime generation, but differ in their range selection and size constraints.

### Prime Generation Comparison

| Cryptosystem | Prime p Range | Prime q Range | Key Size Default |
| --- | --- | --- | --- |
| RSA | `[200, 2^(key_size/2) - 1]` | `[200, 2^(key_size/2) - 1]` | 1024 bits |
| Paillier | `[200, 2^(key_size/2) - 1]` | `[200, 2^(key_size/2) - 1]` | 1024 bits |
| Benaloh | `[200, 2^key_size]` | `[100, p]` | 50 bits |

```mermaid
flowchart TD

subgraph Benaloh_Pattern ["Benaloh Pattern"]
end

subgraph RSA__Paillier_Pattern ["RSA & Paillier Pattern"]
end

BEN_P["p = sympy.randprime(200, 2**key_size)"]
BEN_Q["q = sympy.randprime(100, p)"]
BEN_NOTE["Note: q < p"]
BEN_N["n = p * q"]
BEN_PHI["phi = (p-1) * (q-1)"]
RSA_P["p = sympy.randprime(200, 2**(key_size/2) - 1)"]
RSA_N["n = p * q"]
RSA_Q["q = sympy.randprime(200, 2**(key_size/2) - 1)"]
RSA_PHI["phi = (p-1) * (q-1)"]
```

### Key Size Considerations

Benaloh uses significantly smaller key sizes (default 50 bits vs 1024 bits) because decryption requires solving the Discrete Logarithm Problem (DLP), which becomes computationally expensive for larger keys.

**Sources:**

* [algorithms/lightphe/cryptosystems/RSA.py L49-L51](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py#L49-L51)
* [algorithms/lightphe/cryptosystems/Paillier.py L43-L46](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L43-L46)
* [algorithms/lightphe/cryptosystems/Benaloh.py L38-L43](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L38-L43)

---

## Key Structure Patterns

All cryptosystems organize keys into a two-level dictionary structure with `public_key` and `private_key` sub-dictionaries, but the specific parameters vary by scheme.

### Standard Key Dictionary Structure

```mermaid
flowchart TD

KEYS["keys: dict"]
PUBLIC["public_key: dict"]
PRIVATE["private_key: dict"]
PUB_PARAMS["Algorithm-specificpublic parameters"]
PRIV_PARAMS["Algorithm-specificprivate parameters"]

    KEYS --> PUBLIC
    KEYS --> PRIVATE
```

### Key Parameters by Cryptosystem

| Cryptosystem | Public Key Parameters | Private Key Parameters |
| --- | --- | --- |
| RSA | `n`, `e` | `d` |
| Paillier | `n`, `g` | `phi` |
| Benaloh | `n`, `r`, `y` | `p`, `q`, `phi`, `x` |

```mermaid
flowchart TD

subgraph Benaloh_Key_Structure ["Benaloh Key Structure"]
end

subgraph Paillier_Key_Structure ["Paillier Key Structure"]
end

subgraph RSA_Key_Structure ["RSA Key Structure"]
end

BEN_KEYS["keys = {}"]
BEN_PUB["keys['public_key'] = {'n': n, 'r': r, 'y': y}"]
BEN_PRIV["keys['private_key'] = {'p': p, 'q': q, 'phi': phi, 'x': x}"]
PAIL_KEYS["keys = {}"]
PAIL_PUB["keys['public_key'] = {'n': n, 'g': g}"]
PAIL_PRIV["keys['private_key'] = {'phi': phi}"]
RSA_KEYS["keys = {}"]
RSA_PUB["keys['public_key'] = {'n': n, 'e': e}"]
RSA_PRIV["keys['private_key'] = {'d': d}"]
```

The initialization pattern in all cryptosystems follows:

1. Initialize empty `keys` dictionary
2. Create nested `private_key` and `public_key` dictionaries
3. Populate with algorithm-specific parameters
4. Return complete structure

**Sources:**

* [algorithms/lightphe/cryptosystems/RSA.py L43-L70](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py#L43-L70)
* [algorithms/lightphe/cryptosystems/Paillier.py L38-L56](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L38-L56)
* [algorithms/lightphe/cryptosystems/Benaloh.py L32-L90](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L32-L90)

---

## Parameter Validation Patterns

Different cryptosystems require varying levels of parameter validation to ensure mathematical correctness and security properties.

### Validation Complexity Comparison

```mermaid
flowchart TD

subgraph Benaloh__Complex_Validation ["Benaloh - Complex Validation"]
end

subgraph Paillier__No_Validation ["Paillier - No Validation"]
end

subgraph RSA__Minimal_Validation ["RSA - Minimal Validation"]
end

BEN_LOOP["while x == 1:"]
BEN_R["Compute r from p-1"]
BEN_COND1["(p-1) % r == 0"]
BEN_COND2["gcd(r, (p-1)/r) == 1"]
BEN_COND3["gcd(r, q-1) == 1"]
BEN_Y["Select random y"]
BEN_YGCD["gcd(y, n) == 1"]
BEN_PRIME["Validate prime factors"]
BEN_X["x = y^(phi/r) mod n"]
BEN_FINAL["x != 1 to break"]
PAIL_DIRECT["Direct computationg = 1 + n"]
PAIL_NO["No validation loop"]
RSA_GCD["gcd(e, n) == 1"]
RSA_INV["d = pow(e, -1, phi)"]
RSA_RETRY["try-except loop for retry"]
```

### Benaloh Parameter r Computation

Benaloh requires computing a parameter `r` that divides `p-1` and satisfies multiple coprimality conditions:

```mermaid
flowchart TD

START["r = p - 1"]
LOOP["while gcd(q-1, r) != 1:"]
DIVIDE["r = r / gcd(q-1, r)"]
CHECK1["(p-1) % r == 0"]
CHECK2["gcd(r, (p-1)/r) == 1"]
CHECK3["gcd(r, q-1) == 1"]
FAIL["Continue to next iteration"]
SUCCESS["r is valid"]

    START --> LOOP
    LOOP --> DIVIDE
    DIVIDE --> LOOP
    LOOP --> CHECK1
    CHECK1 --> FAIL
    CHECK1 --> CHECK2
    CHECK2 --> FAIL
    CHECK2 --> CHECK3
    CHECK3 --> FAIL
    CHECK3 --> SUCCESS
```

The validation logic at [algorithms/lightphe/cryptosystems/Benaloh.py L48-L60](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L48-L60)

 ensures:

* `r` divides `p-1` without remainder
* `r` and `(p-1)/r` are coprime
* `r` and `q-1` are coprime

### Prime Factor Validation in Benaloh

Benaloh also validates the selected `y` parameter against prime factors of `r`:

```mermaid
flowchart TD

FACTORS["prime_factors = sympy.factorint(r).keys()"]
ASSUME["decryption_guaranteed = True"]
LOOP["for prime_factor in prime_factors:"]
COMPUTE["a = y^(phi/prime_factor) mod n"]
CHECK["a == 1"]
FAIL["decryption_guaranteed = Falsebreak"]
CONTINUE["Continue loop"]
DECISION["decryption_guaranteed"]
RETRY["Retry with new y"]
SUCCESS["y is valid"]

    FACTORS --> ASSUME
    ASSUME --> LOOP
    LOOP --> COMPUTE
    COMPUTE --> CHECK
    CHECK --> FAIL
    CHECK --> CONTINUE
    CONTINUE --> LOOP
    LOOP --> DECISION
    DECISION --> RETRY
    DECISION --> SUCCESS
```

This validation at [algorithms/lightphe/cryptosystems/Benaloh.py L67-L75](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L67-L75)

 ensures that decryption will succeed by verifying none of `r`'s prime factors satisfy the power condition.

**Sources:**

* [algorithms/lightphe/cryptosystems/RSA.py L47-L65](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py#L47-L65)
* [algorithms/lightphe/cryptosystems/Benaloh.py L36-L79](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L36-L79)
* [algorithms/lightphe/cryptosystems/Paillier.py L30-L56](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L30-L56)

---

## Random Key Generation for Encryption

Several cryptosystems require generating a fresh random value for each encryption operation to achieve semantic security. These random values must be coprime to the modulus `n`.

### Random Key Generation Pattern

```mermaid
flowchart TD

METHOD["generate_random_key()"]
GET_N["n = self.keys['public_key']['n']"]
LOOP["while True:"]
RAND["Generate random: r"]
GCD["gcd(r, n) == 1"]
RETURN["return r"]

    LOOP --> RAND
    RAND --> GCD
    GCD --> LOOP
    GCD --> RETURN
```

### Implementation Variants

| Cryptosystem | Random Range | Coprimality Check |
| --- | --- | --- |
| Paillier | `[0, n]` | `math.gcd(r, n) == 1` |
| Benaloh | `[1, n]` | `gcd(u, n) == 1` |
| RSA | N/A | No random key needed |

**Paillier implementation** at [algorithms/lightphe/cryptosystems/Paillier.py L58-L69](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L58-L69)

:

```
while True:
    r = random.randint(0, n)
    if math.gcd(r, n) == 1:
        break
return r
```

**Benaloh implementation** at [algorithms/lightphe/cryptosystems/Benaloh.py L92-L101](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L92-L101)

:

```
while True:
    u = random.randint(1, n)
    if gcd(u, n) == 1:
        break
return u
```

The random key is then used in encryption formulas:

* **Paillier**: `c = (g^m mod n²) * (r^n mod n²) mod n²`
* **Benaloh**: `c = (y^m mod n) * (u^r mod n) mod n`

**Sources:**

* [algorithms/lightphe/cryptosystems/Paillier.py L58-L69](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L58-L69)
* [algorithms/lightphe/cryptosystems/Benaloh.py L92-L101](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L92-L101)
* [algorithms/lightphe/cryptosystems/Paillier.py L71-L85](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L71-L85)
* [algorithms/lightphe/cryptosystems/Benaloh.py L103-L132](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L103-L132)

---

## Modular Arithmetic Setup

After key generation, each cryptosystem stores modulo values for plaintext and ciphertext operations. These values determine the valid range for encryption and the modular arithmetic operations.

### Modulo Configuration by Cryptosystem

```mermaid
flowchart TD

subgraph Benaloh ["Benaloh"]
end

subgraph Paillier ["Paillier"]
end

subgraph RSA ["RSA"]
end

BEN_R["r from p-1"]
BEN_PLAIN["plaintext_modulo = r"]
BEN_N["n = p * q"]
BEN_CIPHER["ciphertext_modulo = n"]
PAIL_N["n = p * q"]
PAIL_PLAIN["plaintext_modulo = n"]
PAIL_CIPHER["ciphertext_modulo = n * n"]
RSA_N["n = p * q"]
RSA_PLAIN["plaintext_modulo = n"]
RSA_CIPHER["ciphertext_modulo = n"]
```

### Modulo Value Summary

| Cryptosystem | Plaintext Modulo | Ciphertext Modulo | Note |
| --- | --- | --- | --- |
| RSA | `n` | `n` | Same modulus for both |
| Paillier | `n` | `n²` | Ciphertext space is squared |
| Benaloh | `r` | `n` | Plaintext limited by r, not n |

The modulo values are set in the `__init__` method after key generation or restoration:

**RSA** at [algorithms/lightphe/cryptosystems/RSA.py L31-L32](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py#L31-L32)

:

```
self.plaintext_modulo = self.keys["public_key"]["n"]
self.ciphertext_modulo = self.keys["public_key"]["n"]
```

**Paillier** at [algorithms/lightphe/cryptosystems/Paillier.py L26-L28](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L26-L28)

:

```
n = self.keys["public_key"]["n"]
self.plaintext_modulo = n
self.ciphertext_modulo = n * n
```

**Benaloh** at [algorithms/lightphe/cryptosystems/Benaloh.py L21-L22](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L21-L22)

:

```
self.plaintext_modulo = self.keys["public_key"]["r"]
self.ciphertext_modulo = self.keys["public_key"]["n"]
```

These modulo values are critical for:

1. Input validation during encryption (checking plaintext range)
2. Performing homomorphic operations correctly
3. Normalizing inputs via `phe_utils.normalize_input()`

**Sources:**

* [algorithms/lightphe/cryptosystems/RSA.py L31-L32](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py#L31-L32)
* [algorithms/lightphe/cryptosystems/Paillier.py L26-L28](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L26-L28)
* [algorithms/lightphe/cryptosystems/Benaloh.py L21-L22](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L21-L22)

---

## Key Generation Error Handling

Different cryptosystems employ different error handling strategies during key generation to ensure valid parameters are produced.

### Error Handling Strategies

```mermaid
flowchart TD

subgraph Paillier_No_Error_Handling ["Paillier: No Error Handling"]
end

subgraph Benaloh_Validation_Loop ["Benaloh: Validation Loop"]
end

subgraph RSA_TryExcept_Loop ["RSA: Try-Except Loop"]
end

PAIL_GEN["Direct computation"]
PAIL_RETURN["Return keys"]
BEN_X["x = 1"]
BEN_WHILE["while x == 1:"]
BEN_GEN["Generate parameters"]
BEN_VALIDATE["Validate conditions"]
BEN_CONTINUE["Valid?"]
BEN_X_CALC["x = y^(phi/r) mod n"]
BEN_CHECK["x != 1?"]
BEN_SUCCESS["break"]
RSA_WHILE["while True:"]
RSA_TRY["try:"]
RSA_GEN["Generate p, q, e, d"]
RSA_SUCCESS["break"]
RSA_EXCEPT["except:"]
RSA_RETRY["pass (retry)"]
```

**RSA** uses a try-except wrapper at [algorithms/lightphe/cryptosystems/RSA.py L47-L65](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py#L47-L65)

 to catch any exceptions during key generation (e.g., modular inverse failures) and retry with new primes.

**Benaloh** uses explicit validation with `continue` statements at [algorithms/lightphe/cryptosystems/Benaloh.py L52-L75](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L52-L75)

 to skip invalid parameter combinations and retry within the main loop.

**Paillier** requires no validation loop because the parameters (`g = 1 + n`) are deterministically valid once `p` and `q` are selected.

**Sources:**

* [algorithms/lightphe/cryptosystems/RSA.py L47-L65](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py#L47-L65)
* [algorithms/lightphe/cryptosystems/Benaloh.py L36-L79](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L36-L79)
* [algorithms/lightphe/cryptosystems/Paillier.py L30-L56](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L30-L56)

---

## Key Size vs Security Trade-offs

The key size parameter has different implications for each cryptosystem, balancing security against computational performance.

### Key Size Defaults and Rationale

| Cryptosystem | Default Key Size | Rationale |
| --- | --- | --- |
| RSA | 1024 bits | Standard security level, efficient encryption/decryption |
| Paillier | 1024 bits | Standard security, efficient homomorphic operations |
| Benaloh | 50 bits | **Requires DLP solving during decryption** |

The most significant trade-off occurs in Benaloh, where decryption complexity grows with plaintext size because it must solve a discrete logarithm problem. The decryption loop at [algorithms/lightphe/cryptosystems/Benaloh.py L148-L156](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L148-L156)

 iterates to find the plaintext:

```
md = 0
while True:
    if pow(x, md, n) == a:
        break
    md = md + 1
    if md > r:
        raise ValueError(f"Message cannot be restored in [{0}, {n}]")
return md
```

This brute-force search means:

* Larger `r` values → longer decryption time
* Smaller key sizes are mandatory for practical use
* Trade-off between plaintext range and performance

The comment at [algorithms/lightphe/cryptosystems/Benaloh.py

40](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L40-L40)

 explicitly states: "benaloh requires to solve DLP in decryption, so small key is recommended"

**Sources:**

* [algorithms/lightphe/cryptosystems/RSA.py

30](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py#L30-L30)
* [algorithms/lightphe/cryptosystems/Paillier.py

25](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L25-L25)
* [algorithms/lightphe/cryptosystems/Benaloh.py L18-L19](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L18-L19)
* [algorithms/lightphe/cryptosystems/Benaloh.py L38-L40](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L38-L40)
* [algorithms/lightphe/cryptosystems/Benaloh.py L148-L156](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L148-L156)