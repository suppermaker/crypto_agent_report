# Naccache-Stern

> **Relevant source files**
> * [algorithms/lightphe/cryptosystems/Benaloh.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py)
> * [algorithms/lightphe/cryptosystems/NaccacheStern.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/NaccacheStern.py)

## Purpose and Scope

This document describes the Naccache-Stern cryptosystem implementation in LightPHE, located at [algorithms/lightphe/cryptosystems/NaccacheStern.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/NaccacheStern.py)

 Naccache-Stern is an additive homomorphic encryption scheme that generalizes the Benaloh cryptosystem (see [Benaloh](/pfsongzw/1213/4.7-benaloh)). The implementation supports both deterministic and probabilistic encryption modes and uses the Chinese Remainder Theorem for decryption.

For general cryptosystem architecture and the `Homomorphic` interface, see [Homomorphic Interface](/pfsongzw/1213/3.2-homomorphic-interface). For usage within the LightPHE facade, see [LightPHE Facade](/pfsongzw/1213/3.1-lightphe-facade).

**Sources:** [algorithms/lightphe/cryptosystems/NaccacheStern.py L14-L20](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/NaccacheStern.py#L14-L20)

---

## Cryptosystem Overview

The `NaccacheStern` class implements a partially homomorphic encryption scheme that supports additive operations on encrypted data. Unlike many other cryptosystems in LightPHE, Naccache-Stern requires solving the Discrete Logarithm Problem (DLP) during decryption, which necessitates smaller key sizes than schemes like RSA or Paillier.

### Class Structure

```mermaid
flowchart TD

Homomorphic["Homomorphic(Abstract Base Class)"]
Benaloh["Benalohalgorithms/lightphe/cryptosystems/Benaloh.py"]
NaccacheStern["NaccacheSternalgorithms/lightphe/cryptosystems/NaccacheStern.py"]
Keys["keys: dictpublic_key, private_key"]
Moduli["plaintext_modulo: sigmaciphertext_modulo: n"]
Mode["deterministic: bool"]
PublicKey["public_key:g, n, sigma"]
PrivateKey["private_key:p, q, phi, prime_set"]

    Homomorphic --> Benaloh
    Homomorphic --> NaccacheStern
    Benaloh --> NaccacheStern
    NaccacheStern --> Keys
    NaccacheStern --> Moduli
    NaccacheStern --> Mode
    Keys --> PublicKey
    Keys --> PrivateKey
```

**Sources:** [algorithms/lightphe/cryptosystems/NaccacheStern.py L14-L36](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/NaccacheStern.py#L14-L36)

 [algorithms/lightphe/cryptosystems/Benaloh.py L11-L23](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L11-L23)

---

## Deterministic vs Probabilistic Modes

Naccache-Stern supports two operational modes controlled by the `deterministic` parameter:

| Mode | Encryption Formula | Random Key Required | Semantic Security | Re-encryption Support |
| --- | --- | --- | --- | --- |
| Deterministic | `c = g^m mod n` | No | Not semantically secure | Not supported |
| Probabilistic | `c = r^σ * g^m mod n` | Yes | Semantically secure | Supported |

### Mode Selection

```mermaid
flowchart TD

Init["init(keys, key_size,deterministic)"]
Check["deterministic?"]
DetMode["Deterministic Modeencrypt: pow(g, m, n)"]
ProbMode["Probabilistic Modeencrypt: r^σ * g^m mod n"]
NoReenc["reencrypt() raisesValueError"]

    Init --> Check
    Check --> DetMode
    Check --> ProbMode
    DetMode --> NoReenc
    ProbMode --> Reenc
```

The deterministic mode is simpler but does not provide semantic security (identical plaintexts produce identical ciphertexts). The probabilistic mode adds randomness via the parameter `r`, ensuring different ciphertexts for the same plaintext.

**Sources:** [algorithms/lightphe/cryptosystems/NaccacheStern.py L22-L36](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/NaccacheStern.py#L22-L36)

 [algorithms/lightphe/cryptosystems/NaccacheStern.py L200-L204](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/NaccacheStern.py#L200-L204)

 [algorithms/lightphe/cryptosystems/NaccacheStern.py L288-L293](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/NaccacheStern.py#L288-L293)

---

## Prime Set and Sigma Parameter

A key distinguishing feature of Naccache-Stern is the use of a **prime set** to construct the plaintext space. This generalizes Benaloh's approach, which uses a single prime `r`.

### Prime Set Construction

The implementation uses a hardcoded set of small primes:

```
prime_set = [3, 5, 7, 11, 13, 17]
k = 6 (length of prime_set)
```

The **sigma** parameter is computed as the product of all primes in the set:

```
σ = 3 × 5 × 7 × 11 × 13 × 17 = 255,255
```

This defines the plaintext modulo space: `plaintext ∈ [0, σ-1]`.

```mermaid
flowchart TD

PrimeSet["prime_set = [3, 5, 7, 11, 13, 17]"]
Split["Split into halves"]
U["u = 3 × 5 × 7 = 105"]
V["v = 11 × 13 × 17 = 2,431"]
Sigma["σ = u × v = 255,255"]
Plaintext["plaintext_modulo = σ"]
P["p = (2 × a × u) + 1"]
Q["q = (2 × b × v) + 1"]
N["n = p × q"]
Ciphertext["ciphertext_modulo = n"]

    PrimeSet --> Split
    Split --> U
    Split --> V
    U --> Sigma
    V --> Sigma
    Sigma --> Plaintext
    Sigma --> P
    Sigma --> Q
    P --> N
    Q --> N
    N --> Ciphertext
```

**Sources:** [algorithms/lightphe/cryptosystems/NaccacheStern.py L50-L69](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/NaccacheStern.py#L50-L69)

---

## Key Generation Process

Key generation for Naccache-Stern is complex, requiring multiple conditions to be satisfied. The process iterates until valid keys are found.

### Key Generation Algorithm

```

```

### Key Validation Conditions

The implementation enforces several mathematical constraints:

1. **φ divisibility**: `φ % σ == 0` and `gcd(σ, φ/σ) == 1` [line 84-90](https://github.com/pfsongzw/1213/blob/c60864e0/line 84-90)
2. **p conditions** for first half of prime_set [lines 92-106](https://github.com/pfsongzw/1213/blob/c60864e0/lines 92-106)
3. **q conditions** for second half of prime_set [lines 108-123](https://github.com/pfsongzw/1213/blob/c60864e0/lines 108-123)
4. **Prime validation**: Both `p` and `q` must be prime [lines 126-127](https://github.com/pfsongzw/1213/blob/c60864e0/lines 126-127)
5. **Generator validation**: `g` must be coprime with `n`, not a `pi`-th power, and have order `φ/4` [lines 130-143](https://github.com/pfsongzw/1213/blob/c60864e0/lines 130-143)
6. **Decryption guarantee**: Similar to Benaloh, ensures DLP can be solved [lines 147-154](https://github.com/pfsongzw/1213/blob/c60864e0/lines 147-154)

**Sources:** [algorithms/lightphe/cryptosystems/NaccacheStern.py L38-L168](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/NaccacheStern.py#L38-L168)

---

## Encryption Process

Encryption differs based on the selected mode.

### Encryption Methods

```mermaid
flowchart TD

Encrypt["encrypt(plaintext, random_key)"]
Normalize["plaintext > σ?"]
Modulo["plaintext = plaintext % σ(log warning)"]
Continue["Continue"]
CheckMode["deterministic?"]
DetEnc["c = g^plaintext mod n"]
ProbEnc["Generate r if not providedc = (r^σ × g^plaintext) mod n"]
Return["return ciphertext"]

    Encrypt --> Normalize
    Normalize --> Modulo
    Normalize --> Continue
    Modulo --> Continue
    Continue --> CheckMode
    CheckMode --> DetEnc
    CheckMode --> ProbEnc
    DetEnc --> Return
    ProbEnc --> Return
```

### Code Mapping

The encryption logic is straightforward:

* **Plaintext normalization**: [algorithms/lightphe/cryptosystems/NaccacheStern.py L193-L198](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/NaccacheStern.py#L193-L198)
* **Deterministic encryption**: `pow(g, plaintext, n)` [line 201](https://github.com/pfsongzw/1213/blob/c60864e0/line 201)
* **Probabilistic encryption**: `(pow(r, sigma, n) * pow(g, plaintext, n)) % n` [line 204](https://github.com/pfsongzw/1213/blob/c60864e0/line 204)
* **Random key generation**: [algorithms/lightphe/cryptosystems/NaccacheStern.py L170-L177](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/NaccacheStern.py#L170-L177)

**Sources:** [algorithms/lightphe/cryptosystems/NaccacheStern.py L179-L204](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/NaccacheStern.py#L179-L204)

---

## Decryption Process

Decryption uses the **Chinese Remainder Theorem (CRT)** to solve for the plaintext. This is the most computationally intensive operation and the reason for small key size recommendations.

### Chinese Remainder Theorem Approach

```mermaid
flowchart TD

Decrypt["decrypt(ciphertext)"]
Loop["For each prime p_i in prime_set"]
ComputeCI["c_i = ciphertext^(φ/p_i) mod n"]
SolveDLP["Solve DLP:Find j wherec_i = g^(j×φ/p_i) mod n"]
BruteForce["Brute force search:j = 0, 1, 2, ...until match found"]
CheckLimit["j > p_i²?"]
Error["Raise ValueError:cannot restore"]
Found["Store remainder: m_i = j"]
NextPrime["More primes?"]
CRT["Apply Chinese Remainder Theorem:solve_congruence((m_0, p_0), (m_1, p_1), ...)"]
Result["return plaintext m"]

    Decrypt --> Loop
    Loop --> ComputeCI
    ComputeCI --> SolveDLP
    SolveDLP --> BruteForce
    BruteForce --> CheckLimit
    CheckLimit --> Error
    CheckLimit --> Found
    Found --> NextPrime
    NextPrime --> Loop
    NextPrime --> CRT
    CRT --> Result
```

### Decryption Algorithm Steps

1. **Compute residues**: For each prime `p_i` in `prime_set`, compute `c_i = ciphertext^(φ/p_i) mod n` [line 221](https://github.com/pfsongzw/1213/blob/c60864e0/line 221)
2. **Solve DLP**: Find `j` such that `c_i = g^(j×φ/p_i) mod n` using brute force search [lines 224-234](https://github.com/pfsongzw/1213/blob/c60864e0/lines 224-234)
3. **Build congruences**: Create system of equations `m ≡ m_i (mod p_i)` for all `i` [lines 236-239](https://github.com/pfsongzw/1213/blob/c60864e0/lines 236-239)
4. **Apply CRT**: Use `sympy.ntheory.modular.solve_congruence()` to find the unique solution modulo `σ` [lines 241-245](https://github.com/pfsongzw/1213/blob/c60864e0/lines 241-245)

### Example Congruence System

If `prime_set = [3, 5, 7, 11, 13, 17]` and we find remainders `[2, 3, 1, 5, 7, 9]`, the system becomes:

```
m ≡ 2 (mod 3)
m ≡ 3 (mod 5)
m ≡ 1 (mod 7)
m ≡ 5 (mod 11)
m ≡ 7 (mod 13)
m ≡ 9 (mod 17)
```

The CRT finds the unique `m` in `[0, σ-1]` satisfying all congruences.

**Sources:** [algorithms/lightphe/cryptosystems/NaccacheStern.py L206-L245](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/NaccacheStern.py#L206-L245)

---

## Homomorphic Operations

Naccache-Stern supports additive homomorphic operations, similar to Benaloh but with a larger plaintext space.

### Supported Operations

```mermaid
flowchart TD

subgraph Homomorphic_Operations ["Homomorphic Operations"]
end

Add["add(c1, c2)"]
Mult["multiply_by_contant(c, k)"]
Reenc["reencrypt(c)"]
AddResult["E(m1 + m2)"]
MultResult["E(m × k)"]
ReencResult["E'(m)(different ciphertext)"]
Error["ValueError:not supported"]

    Add --> AddResult
    Mult --> MultResult
    Reenc --> ReencResult
    Reenc --> Error
```

### Operation Implementations

| Operation | Formula | Implementation | Line Reference |
| --- | --- | --- | --- |
| **Addition** | `E(m1 + m2) = E(m1) × E(m2) mod n` | `(ciphertext1 * ciphertext2) % self.ciphertext_modulo` | [258](https://github.com/pfsongzw/1213/blob/c60864e0/258) |
| **Scalar Multiplication** | `E(m × k) = E(m)^k mod n` | `pow(ciphertext, constant, self.ciphertext_modulo)` | [278](https://github.com/pfsongzw/1213/blob/c60864e0/278) |
| **Re-encryption** | `E'(m) = E(m) × E(0)` | Multiply by encrypted zero | [295-296](https://github.com/pfsongzw/1213/blob/c60864e0/295-296) |

### Constant Normalization

Both multiplication and re-encryption handle constant overflow:

```
if constant > self.plaintext_modulo:
    constant = constant % self.plaintext_modulo
```

This ensures the constant remains within the valid plaintext space `[0, σ-1]`.

**Sources:** [algorithms/lightphe/cryptosystems/NaccacheStern.py L247-L296](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/NaccacheStern.py#L247-L296)

---

## Implementation Considerations

### Key Size Recommendations

The implementation defaults to a **37-bit key size** [line 33](https://github.com/pfsongzw/1213/blob/c60864e0/line 33)

 significantly smaller than other cryptosystems:

| Cryptosystem | Default Key Size | Reason |
| --- | --- | --- |
| RSA | 2048+ bits | Factorization difficulty |
| Paillier | 2048+ bits | Factorization difficulty |
| Naccache-Stern | 37 bits | DLP solving required |
| Benaloh | 50 bits | DLP solving required |

The small key size is necessary because decryption involves brute-force DLP solving with complexity `O(p_i²)` for each prime in the set.

### Prime Set Limitations

The current implementation uses a **hardcoded prime set** [line 52](https://github.com/pfsongzw/1213/blob/c60864e0/line 52)

:

```
prime_set = [3, 5, 7, 11, 13, 17]
```

The comment at [line 51](https://github.com/pfsongzw/1213/blob/c60864e0/line 51)

 indicates this should be made generic: `"TODO: do something generic instead of constant primes"`. This limits the plaintext modulo to `σ = 255,255`, which may be restrictive for some applications.

### Comparison with Benaloh

| Feature | Benaloh | Naccache-Stern |
| --- | --- | --- |
| Prime parameter | Single prime `r` | Set of primes `{p_i}` |
| Plaintext space | `[0, r-1]` | `[0, σ-1]` where `σ = ∏p_i` |
| Decryption method | Direct DLP | CRT + multiple DLPs |
| Complexity | `O(r)` | `O(∑p_i²)` |
| Flexibility | Less flexible | More flexible (can tune prime set) |

Naccache-Stern achieves a larger plaintext space by distributing the DLP solving across multiple smaller primes, which can be more efficient than solving a single large DLP as in Benaloh.

**Sources:** [algorithms/lightphe/cryptosystems/NaccacheStern.py L28-L33](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/NaccacheStern.py#L28-L33)

 [algorithms/lightphe/cryptosystems/NaccacheStern.py L50-L53](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/NaccacheStern.py#L50-L53)

 [algorithms/lightphe/cryptosystems/Benaloh.py L39-L40](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py#L39-L40)

---

## Usage Example Flow

```mermaid
sequenceDiagram
  participant User
  participant LightPHE
  participant NaccacheStern
  participant CRT

  User->LightPHE: LightPHE(algorithm_name=#quot;NaccacheStern#quot;,
  LightPHE->NaccacheStern: key_size=37, deterministic=False)
  NaccacheStern-->LightPHE: __init__(keys=None, key_size=37,
  User->LightPHE: deterministic=False)
  LightPHE->NaccacheStern: generate_keys(37)
  Note over NaccacheStern: Iterate until valid
  NaccacheStern-->LightPHE: keys = {public_key, private_key}
  LightPHE-->User: encrypt(plaintext=150)
  User->LightPHE: encrypt(150, random_key=None)
  LightPHE->NaccacheStern: generate_random_key()
  NaccacheStern->CRT: c = (r^σ × g^150) mod n
  CRT-->NaccacheStern: ciphertext
  NaccacheStern-->LightPHE: Ciphertext(value)
  LightPHE-->User: decrypt(ciphertext)
```

**Sources:** [algorithms/lightphe/cryptosystems/NaccacheStern.py L22-L36](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/NaccacheStern.py#L22-L36)

 [algorithms/lightphe/cryptosystems/NaccacheStern.py L179-L204](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/NaccacheStern.py#L179-L204)

 [algorithms/lightphe/cryptosystems/NaccacheStern.py L206-L245](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/NaccacheStern.py#L206-L245)

---

## Error Handling

The implementation includes several error conditions:

### Decryption Failures

1. **DLP solving timeout**: If brute force exceeds `p_i²` iterations [lines 231-234](https://github.com/pfsongzw/1213/blob/c60864e0/lines 231-234)

```
if j > prime**2:
    raise ValueError(f"c_{i} cannot be restored from {ci} = {g}^(j*{phi}/{prime}) mod {n}")
```
2. **CRT failure**: If no solution exists for the congruence system [lines 243-244](https://github.com/pfsongzw/1213/blob/c60864e0/lines 243-244)

```
if not ms:
    raise ValueError("message cannot be restored with Chinese Remainder!")
```

### Re-encryption Restriction

Attempting to re-encrypt in deterministic mode raises an error [lines 289-293](https://github.com/pfsongzw/1213/blob/c60864e0/lines 289-293)

:

```
if self.deterministic is True:
    raise ValueError(
        "Deterministic version of Naccache-Stern does not support reencryption."
        "If you still want to perform ciphertext regeneration, then you may "
        "consider to use its probabilistic version."
    )
```

**Sources:** [algorithms/lightphe/cryptosystems/NaccacheStern.py L231-L234](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/NaccacheStern.py#L231-L234)

 [algorithms/lightphe/cryptosystems/NaccacheStern.py L243-L244](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/NaccacheStern.py#L243-L244)

 [algorithms/lightphe/cryptosystems/NaccacheStern.py L288-L293](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/NaccacheStern.py#L288-L293)