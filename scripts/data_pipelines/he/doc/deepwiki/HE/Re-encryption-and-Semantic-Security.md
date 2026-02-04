# Re-encryption and Semantic Security

> **Relevant source files**
> * [algorithms/lightphe/__init__.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py)
> * [algorithms/lightphe/cryptosystems/ElGamal.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py)
> * [algorithms/lightphe/cryptosystems/Paillier.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py)

## Purpose and Scope

This document explains how re-encryption provides semantic security in LightPHE's cryptosystems. Re-encryption generates different ciphertexts for the same plaintext, preventing adversaries from determining if two ciphertexts encrypt the same message.

For information about key generation patterns, see [Key Generation Patterns](/pfsongzw/1213/7.2-key-generation-patterns). For details on the abstract cryptosystem interface, see [Homomorphic Interface](/pfsongzw/1213/3.2-homomorphic-interface).

---

## Semantic Security

**Semantic security** (also known as IND-CPA: indistinguishability under chosen-plaintext attack) is a property where encrypting the same plaintext multiple times produces different ciphertexts. This prevents an attacker from learning anything about the plaintext by observing ciphertexts, even if they can encrypt chosen plaintexts.

### Why Semantic Security Matters

Without semantic security:

* Identical plaintexts produce identical ciphertexts
* Attackers can detect patterns (e.g., if two encrypted values are equal)
* Frequency analysis becomes possible
* System is vulnerable to chosen-plaintext attacks

With semantic security:

* Same plaintext encrypts to different ciphertexts each time
* No information leaks from observing ciphertexts
* Pattern detection is prevented

### Achieving Semantic Security

LightPHE cryptosystems achieve semantic security through **randomization**. Each encryption operation incorporates a fresh random value, making the output non-deterministic.

Sources: [algorithms/lightphe/cryptosystems/ElGamal.py L185-L207](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L185-L207)

 [algorithms/lightphe/cryptosystems/Paillier.py L137-L147](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L137-L147)

---

## Re-encryption Mechanism

### Definition: Re-encryption Diagram

```mermaid
flowchart TD

subgraph Property ["Property"]
end

EQ["c1 ≠ c2 but D(c1) = D(c2) = m"]
P["Plaintext m"]
C1["Ciphertext c1 = E(m, r1)"]
C2["Ciphertext c2 = E(m, r2)"]

    P --> C1
    P --> C2
    C1 --> C2
    C1 --> P
    C2 --> P
```

**Re-encryption** (`reencrypt` method) transforms an existing ciphertext into a new ciphertext that decrypts to the same plaintext but has a different encrypted value. This is achieved without decrypting the original ciphertext.

### Core Principle

Re-encryption exploits the homomorphic property of the cryptosystem by encrypting the **neutral element** and combining it with the original ciphertext:

* **Additive homomorphism**: Neutral element is 0
* `reencrypt(c) = c ⊕ E(0)` where ⊕ is homomorphic addition
* **Multiplicative homomorphism**: Neutral element is 1
* `reencrypt(c) = c ⊗ E(1)` where ⊗ is homomorphic multiplication

Since each `E(0)` or `E(1)` uses a fresh random value, the result is a different ciphertext.

Sources: [algorithms/lightphe/cryptosystems/ElGamal.py L185-L207](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L185-L207)

 [algorithms/lightphe/cryptosystems/Paillier.py L137-L147](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L137-L147)

---

## Implementation Patterns

### Common Pattern Across Cryptosystems

All cryptosystems implementing re-encryption follow this pattern:

```mermaid
sequenceDiagram
  participant Client
  participant Cryptosystem
  participant RNG

  Client->Cryptosystem: reencrypt(ciphertext)
  Cryptosystem->RNG: Determine neutral element
  Note over Cryptosystem: neutral = 0 (additive)
  RNG-->Cryptosystem: generate_random_key()
  Cryptosystem-->Client: fresh random r
  Note over Cryptosystem: add(c, E(0)) for additive
```

### Cryptosystem Interface

The abstract `Homomorphic` interface defines the `reencrypt` method signature that all cryptosystems must implement.

| Method | Signature | Purpose |
| --- | --- | --- |
| `reencrypt` | `(ciphertext) -> new_ciphertext` | Generate different ciphertext for same plaintext |
| `generate_random_key` | `() -> int` | Generate one-time random value for encryption |

Sources: [algorithms/lightphe/models/Homomorphic.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py)

---

## Cryptosystem-Specific Implementations

### Paillier Re-encryption

**Algorithm**: Additive homomorphic cryptosystem

**Implementation** ([algorithms/lightphe/cryptosystems/Paillier.py L137-L147](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L137-L147)

):

```mermaid
flowchart TD

subgraph Module ["Module"]
end

MOD["All operations mod n²"]
C["ciphertext"]
E0["E(0) with fresh r"]
ADD["add(c, E(0))"]
C2["new ciphertext"]

    C --> ADD
    E0 --> ADD
    ADD --> C2
```

**Key properties**:

* Neutral element: `0`
* Operation: Homomorphic addition
* Result: `(ciphertext * E(0)) mod n²`
* Each `E(0)` uses fresh random `r` coprime to `n`

**Code structure**:

```
reencrypt(ciphertext):
    neutral_element = 0
    neutral_encrypted = encrypt(plaintext=0)  # uses fresh random r
    return add(ciphertext, neutral_encrypted)
```

Sources: [algorithms/lightphe/cryptosystems/Paillier.py L137-L147](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L137-L147)

---

### ElGamal Re-encryption

**Algorithm**: Multiplicative or additive homomorphic (depending on mode)

**Implementation** ([algorithms/lightphe/cryptosystems/ElGamal.py L185-L207](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L185-L207)

):

```mermaid
flowchart TD

START["reencrypt(ciphertext)"]
CHECK["exponential mode?"]
ADD_MODE["neutral = 0"]
MULT_MODE["neutral = 1"]
ENC_ADD["E(0) with fresh r"]
ENC_MULT["E(1) with fresh r"]
HOMO_ADD["add(c, E(0))"]
HOMO_MULT["multiply(c, E(1))"]
RESULT["new ciphertext"]

    START --> CHECK
```

**Key properties**:

* **Regular ElGamal** (multiplicative):
* Neutral element: `1`
* Operation: Homomorphic multiplication
* Result: `(c1₁ * c1₂ mod p, c2₁ * c2₂ mod p)`
* **Exponential ElGamal** (additive):
* Neutral element: `0`
* Operation: Homomorphic addition
* Result: `(c1₁ * c1₂ mod p, c2₁ * c2₂ mod p)`

**Code structure**:

```
reencrypt(ciphertext):
    if exponential:
        neutral_element = 0
        neutral_encrypted = encrypt(0)
        return add(ciphertext, neutral_encrypted)
    else:
        neutral_element = 1
        neutral_encrypted = encrypt(1)
        return multiply(ciphertext, neutral_encrypted)
```

Sources: [algorithms/lightphe/cryptosystems/ElGamal.py L185-L207](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L185-L207)

---

### Random Key Generation

All re-encryption implementations depend on random key generation for semantic security:

#### Paillier Random Key

[algorithms/lightphe/cryptosystems/Paillier.py L58-L69](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L58-L69)

**Requirements**:

* Random integer `r` where `0 < r < n`
* Must satisfy `gcd(r, n) = 1` (coprime)
* Generated fresh for each encryption

```
generate_random_key():
    while True:
        r = random.randint(0, n)
        if gcd(r, n) == 1:
            return r
```

#### ElGamal Random Key

[algorithms/lightphe/cryptosystems/ElGamal.py L73-L80](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L73-L80)

**Requirements**:

* Random integer `r` where `1 < r < p-1`
* No coprimality requirement
* Generated fresh for each encryption

```
generate_random_key():
    return random.randint(1, p - 1)
```

Sources: [algorithms/lightphe/cryptosystems/Paillier.py L58-L69](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L58-L69)

 [algorithms/lightphe/cryptosystems/ElGamal.py L73-L80](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L73-L80)

---

## Using Re-encryption

### LightPHE API

The `LightPHE` class provides a high-level `regenerate_ciphertext` method ([algorithms/lightphe/__init__.py L301-L315](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L301-L315)

):

```mermaid
sequenceDiagram
  participant User
  participant LightPHE
  participant Cryptosystem
  participant Ciphertext

  User->LightPHE: regenerate_ciphertext(ciphertext)
  LightPHE->Cryptosystem: Verify public_key exists
  Cryptosystem-->LightPHE: reencrypt(ciphertext.value)
  LightPHE->Ciphertext: encrypt(neutral_element)
  Ciphertext-->User: combine with original
```

### Method Signature

| Parameter | Type | Description |
| --- | --- | --- |
| `ciphertext` | `Ciphertext` | Original encrypted message |
| **Returns** | `Ciphertext` | New ciphertext for same plaintext |

### Example Usage Pattern

```
# Initial encryption
cs = LightPHE(algorithm_name="Paillier")
c1 = cs.encrypt(plaintext=42)

# Re-encryption generates different ciphertext
c2 = cs.regenerate_ciphertext(ciphertext=c1)

# Both decrypt to same value
assert cs.decrypt(c1) == cs.decrypt(c2) == 42

# But ciphertexts are different
assert c1.value != c2.value
```

### Requirements

Re-encryption requires only the **public key** ([algorithms/lightphe/__init__.py L309-L310](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L309-L310)

):

```
if self.cs.keys.get("public_key") is None:
    raise ValueError("You must have public key to perform decryption")
```

This allows parties with only public keys to re-randomize ciphertexts without accessing the private key.

Sources: [algorithms/lightphe/__init__.py L301-L315](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L301-L315)

---

## Re-encryption in Homomorphic Operations

### Implicit Re-encryption

Re-encryption happens implicitly during homomorphic operations because each operation involves encrypting neutral elements or new values with fresh randomness:

#### Tensor Addition Example

When adding encrypted tensors, the system performs:

1. Element-wise homomorphic addition
2. Each addition effectively re-randomizes the result

#### Scalar Multiplication Example

When multiplying by a constant:

1. Raises ciphertext to power of constant
2. Result is implicitly re-randomized

Sources: [algorithms/lightphe/models/Tensor.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py)

---

## Security Implications

### Semantic Security Guarantees

| Property | Without Re-encryption | With Re-encryption |
| --- | --- | --- |
| **Pattern Detection** | Same plaintext → same ciphertext | Same plaintext → different ciphertexts |
| **Frequency Analysis** | Possible | Prevented |
| **Equality Testing** | Direct comparison works | Comparison reveals nothing |
| **CPA Security** | Not secure | IND-CPA secure |

### Computational Cost

Re-encryption requires:

1. One random number generation
2. One encryption operation (neutral element)
3. One homomorphic operation (add or multiply)

This is approximately **2x the cost** of a single encryption operation.

### When to Use Re-encryption

Use `regenerate_ciphertext` when:

* Storing ciphertexts long-term (prevent pattern analysis over time)
* Transmitting ciphertexts multiple times (prevent traffic analysis)
* Before releasing ciphertexts to untrusted parties
* When ciphertexts might be compared

Do not use when:

* Performance is critical and data lifetime is short
* Ciphertexts are used immediately and discarded
* Operating in a fully trusted environment

Sources: [algorithms/lightphe/__init__.py L301-L315](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L301-L315)

---

## Implementation Details by Cryptosystem

### Summary Table

| Cryptosystem | Homomorphic Property | Neutral Element | Operation | Random Key Constraint |
| --- | --- | --- | --- | --- |
| **RSA** | Multiplicative | 1 | multiply | N/A (deterministic) |
| **ElGamal** | Multiplicative | 1 | multiply | `1 < r < p-1` |
| **Exponential ElGamal** | Additive | 0 | add | `1 < r < p-1` |
| **Paillier** | Additive | 0 | add | `gcd(r, n) = 1` |
| **Damgård-Jurik** | Additive | 0 | add | `gcd(r, n) = 1` |
| **Okamoto-Uchiyama** | Additive | 0 | add | `gcd(r, n) = 1` |
| **Benaloh** | Additive | 0 | add | `gcd(r, n) = 1` |
| **Naccache-Stern** | Additive | 0 | add | `gcd(r, σ) = 1` |
| **Goldwasser-Micali** | XOR | 0 | xor | `gcd(r, n) = 1` |
| **EllipticCurve ElGamal** | Additive | Identity point | add | Random scalar |

### Common Pattern

All additive cryptosystems follow this pattern:

```
reencrypt(c) = add(c, encrypt(0, fresh_random_r))
```

All multiplicative cryptosystems follow this pattern:

```
reencrypt(c) = multiply(c, encrypt(1, fresh_random_r))
```

Sources: [algorithms/lightphe/cryptosystems/ElGamal.py L185-L207](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py#L185-L207)

 [algorithms/lightphe/cryptosystems/Paillier.py L137-L147](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py#L137-L147)

---

## Relationship to Other Security Properties

### IND-CPA Security

Re-encryption is the mechanism that provides **IND-CPA** (Indistinguishability under Chosen-Plaintext Attack) security:

```mermaid
flowchart TD

subgraph Security_Hierarchy ["Security Hierarchy"]
end

RANDOM["Fresh random per encryption"]
REENC["Re-encryption capability"]
SEMANTIC["Semantic Security"]
IND_CPA["IND-CPA Security"]

    RANDOM --> REENC
    REENC --> SEMANTIC
```

### Deterministic vs Probabilistic

| Type | Example | Semantic Security | Re-encryption |
| --- | --- | --- | --- |
| **Deterministic** | RSA without padding | ❌ No | ❌ Not supported |
| **Probabilistic** | Paillier, ElGamal | ✅ Yes | ✅ Supported |

LightPHE cryptosystems (except basic RSA) are all probabilistic and support re-encryption.

Sources: [algorithms/lightphe/cryptosystems/RSA.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py)

 [algorithms/lightphe/cryptosystems/Paillier.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py)