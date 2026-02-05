# Encryptor and Decryptor

> **Relevant source files**
> * [native/examples/1_bfv_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp)
> * [native/examples/2_encoders.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp)
> * [native/examples/3_levels.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp)
> * [native/examples/examples.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp)
> * [native/examples/examples.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.h)
> * [native/src/seal/ciphertext.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.cpp)
> * [native/src/seal/ciphertext.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h)
> * [native/src/seal/decryptor.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp)
> * [native/src/seal/decryptor.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.h)
> * [native/src/seal/encryptionparams.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.cpp)
> * [native/src/seal/encryptionparams.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.h)
> * [native/src/seal/encryptor.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.cpp)
> * [native/src/seal/encryptor.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.h)
> * [native/src/seal/keygenerator.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp)
> * [native/src/seal/keygenerator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.h)
> * [native/src/seal/kswitchkeys.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/kswitchkeys.h)
> * [native/src/seal/plaintext.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/plaintext.h)
> * [native/src/seal/publickey.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/publickey.h)
> * [native/src/seal/secretkey.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/secretkey.h)
> * [native/src/seal/serialization.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.cpp)
> * [native/src/seal/serialization.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.h)
> * [native/src/seal/util/rlwe.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp)
> * [native/src/seal/util/rlwe.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.h)
> * [native/src/seal/util/scalingvariant.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/scalingvariant.cpp)
> * [native/src/seal/util/scalingvariant.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/scalingvariant.h)
> * [native/src/seal/util/streambuf.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/streambuf.h)

## Purpose and Scope

This document describes the `Encryptor` and `Decryptor` classes, which provide encryption and decryption functionality in Microsoft SEAL. The `Encryptor` class converts `Plaintext` objects into `Ciphertext` objects, while the `Decryptor` class reverses this process. Both classes support the three homomorphic encryption schemes available in SEAL: BFV, BGV, and CKKS.

For information about key generation, see [KeyGenerator](/pfsongzw/SEAL/4.2-keygenerator). For details on homomorphic operations on ciphertexts, see [Evaluator](/pfsongzw/SEAL/4.3-evaluator-homomorphic-operations). For encoding/decoding data into plaintexts, see [Encoders](/pfsongzw/SEAL/4.4-encoders-data-encoding).

## Class Structure and Initialization

```mermaid
flowchart TD

subgraph Decryptor_Initialization ["Decryptor Initialization"]
end

subgraph Encryptor_Initialization ["Encryptor Initialization"]
end

SEALContext2["SEALContext"]
Dec["Decryptor(context, secret_key)"]
SecretKey2["SecretKey"]
SEALContext1["SEALContext"]
Enc1["Encryptor(context, public_key)"]
PublicKey1["PublicKey"]
Enc2["Encryptor(context, secret_key)"]
SecretKey1["SecretKey"]
Enc3["Encryptor(context, public_key, secret_key)"]
EncAsym["Asymmetric Encryption Only"]
EncSym["Symmetric Encryption Only"]
EncBoth["Both Modes Available"]

    SEALContext2 --> Dec
    SecretKey2 --> Dec
    SEALContext1 --> Enc1
    PublicKey1 --> Enc1
    SEALContext1 --> Enc2
    SecretKey1 --> Enc2
    SEALContext1 --> Enc3
    PublicKey1 --> Enc3
    SecretKey1 --> Enc3
    Enc1 --> EncAsym
    Enc2 --> EncSym
    Enc3 --> EncBoth
```

**Sources:** [native/src/seal/encryptor.h L20-L86](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.h#L20-L86)

 [native/src/seal/encryptor.cpp L20-L86](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.cpp#L20-L86)

 [native/src/seal/decryptor.h L50-L62](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.h#L50-L62)

 [native/src/seal/decryptor.cpp L54-L76](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp#L54-L76)

### Encryptor Constructors

The `Encryptor` class provides three constructors depending on which keys are available:

| Constructor | Parameters | Capabilities | Use Case |
| --- | --- | --- | --- |
| `Encryptor(context, public_key)` | `SEALContext`, `PublicKey` | Asymmetric encryption only | Multi-party scenarios where only encryption is needed |
| `Encryptor(context, secret_key)` | `SEALContext`, `SecretKey` | Symmetric encryption only | Single-party scenarios requiring faster encryption |
| `Encryptor(context, public_key, secret_key)` | `SEALContext`, `PublicKey`, `SecretKey` | Both asymmetric and symmetric | Flexible scenarios requiring both modes |

Keys can be set or updated after construction using `set_public_key()` and `set_secret_key()` methods.

**Sources:** [native/src/seal/encryptor.h L50-L112](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.h#L50-L112)

 [native/src/seal/encryptor.cpp L20-L86](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.cpp#L20-L86)

### Decryptor Constructor

The `Decryptor` class has a single constructor requiring the `SEALContext` and `SecretKey`. The constructor initializes an internal secret key array with the first power of the secret key in NTT form.

**Sources:** [native/src/seal/decryptor.h L54-L62](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.h#L54-L62)

 [native/src/seal/decryptor.cpp L54-L76](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp#L54-L76)

## Encryption Methods

```mermaid
flowchart TD

subgraph LowLevel_RLWE_Functions ["Low-Level RLWE Functions"]
end

subgraph Internal_Implementation ["Internal Implementation"]
end

subgraph Encryption_Entry_Points ["Encryption Entry Points"]
end

Plaintext["Plaintext"]
encrypt["encrypt(plain, destination)"]
encrypt_serializable["encrypt(plain) → Serializable<Ciphertext>"]
encrypt_zero["encrypt_zero(destination)"]
encrypt_zero_parms["encrypt_zero(parms_id, destination)"]
encrypt_symmetric["encrypt_symmetric(plain, destination)"]
encrypt_symmetric_zero["encrypt_zero_symmetric(parms_id, destination)"]
encrypt_internal["encrypt_internal(plain, is_asymmetric, save_seed, dest, pool)"]
encrypt_zero_internal["encrypt_zero_internal(parms_id, is_asymmetric, save_seed, dest, pool)"]
encrypt_zero_asymmetric["util::encrypt_zero_asymmetric(public_key, context, parms_id, is_ntt_form, dest)"]
encrypt_zero_symmetric["util::encrypt_zero_symmetric(secret_key, context, parms_id, is_ntt_form, save_seed, dest)"]
Ciphertext["Ciphertext"]

    Plaintext --> encrypt
    encrypt --> encrypt
```

**Sources:** [native/src/seal/encryptor.h L114-L310](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.h#L114-L310)

 [native/src/seal/encryptor.cpp L88-L318](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.cpp#L88-L318)

### Public Encryption Methods

The `Encryptor` class provides several public methods for different encryption scenarios:

| Method | Description | Requirements |
| --- | --- | --- |
| `encrypt(plain, destination)` | Encrypts plaintext with public key | Public key must be set |
| `encrypt(plain) → Serializable<Ciphertext>` | Encrypts and returns serializable (seeded) ciphertext | Public key must be set |
| `encrypt_zero(destination)` | Encrypts zero at highest data level | Public key must be set |
| `encrypt_zero(parms_id, destination)` | Encrypts zero at specific level | Public key must be set |
| `encrypt_symmetric(plain, destination)` | Encrypts plaintext with secret key | Secret key must be set |
| `encrypt_zero_symmetric(parms_id, destination)` | Encrypts zero symmetrically at specific level | Secret key must be set |

**Sources:** [native/src/seal/encryptor.h L114-L310](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.h#L114-L310)

### Scheme-Specific Encryption Behavior

The encryption process varies by scheme as implemented in `encrypt_internal()`:

#### BFV Scheme

```mermaid
flowchart TD

Plain["Plaintext(coefficient form)"]
EncZero["encrypt_zero_internal()Generate (c₀, c₁)"]
Scale["multiply_add_plain_with_scaling_variant()c₀ += ⌊q/t⌋·m + ⌊((q mod t)·m + ⌊(t+1)/2⌋)/t⌋"]
Result["Ciphertext(coefficient form)"]

    Plain --> EncZero
    EncZero --> Scale
    Scale --> Result
```

**Sources:** [native/src/seal/encryptor.cpp L203-L214](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.cpp#L203-L214)

 [native/src/seal/util/scalingvariant.cpp L69-L113](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/scalingvariant.cpp#L69-L113)

#### BGV Scheme

```mermaid
flowchart TD

Plain["Plaintext(coefficient form)"]
EncZero["encrypt_zero_internal()Generate (c₀, c₁)"]
Lift["Lift plaintext to RNSHandle upper half threshold"]
NTT["Transform to NTT form"]
Add["Add to c₀"]
Result["Ciphertext(NTT form)"]

    Plain --> EncZero
    EncZero --> Lift
    Lift --> NTT
    NTT --> Add
    Add --> Result
```

**Sources:** [native/src/seal/encryptor.cpp L242-L312](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.cpp#L242-L312)

#### CKKS Scheme

```mermaid
flowchart TD

Plain["Plaintext(NTT form)"]
EncZero["encrypt_zero_internal()Generate (c₀, c₁)"]
Add["Add plaintext to c₀add_poly_coeffmod()"]
Result["Ciphertext(NTT form)scale = plain.scale"]

    Plain --> EncZero
    EncZero --> Add
    Add --> Result
```

**Sources:** [native/src/seal/encryptor.cpp L216-L241](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.cpp#L216-L241)

### RLWE Encryption Primitives

The low-level encryption functions in [native/src/seal/util/rlwe.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp)

 implement the RLWE encryption scheme:

#### Asymmetric Encryption (Public Key)

`encrypt_zero_asymmetric()` generates a ciphertext encrypting zero using the public key:

**BFV/CKKS:** c[j] = public_key[j] · u + e[j]
**BGV:** c[j] = public_key[j] · u + p · e[j]

Where:

* u is sampled from R₃ (ternary polynomial)
* e[j] is sampled from error distribution (noise)
* p is the plaintext modulus (BGV only)

**Sources:** [native/src/seal/util/rlwe.cpp L189-L274](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L189-L274)

#### Symmetric Encryption (Secret Key)

`encrypt_zero_symmetric()` generates a ciphertext encrypting zero using the secret key:

**BFV/CKKS:** (c₀, c₁) = (-(a·s + e), a)
**BGV:** (c₀, c₁) = (-(a·s + p·e), a)

Where:

* a is sampled uniformly at random
* s is the secret key
* e is sampled from error distribution
* p is the plaintext modulus (BGV only)

**Sources:** [native/src/seal/util/rlwe.cpp L276-L406](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L276-L406)

### Seeded Encryption

When `save_seed = true`, symmetric encryption stores only a seed instead of the full second polynomial (a), significantly reducing ciphertext size:

```mermaid
flowchart TD

subgraph Seeded_Symmetric_Encryption ["Seeded Symmetric Encryption"]
end

subgraph Normal_Symmetric_Encryption ["Normal Symmetric Encryption"]
end

NormalC0["c₀: full polynomial(N × K uint64_t)"]
NormalC1["c₁: full polynomial(N × K uint64_t)"]
SeededC0["c₀: full polynomial(N × K uint64_t)"]
SeededSeed["c₁: seed + marker(~32 bytes)"]
Note["Seed can regenerate c₁ on demandusing sample_poly_uniform()"]

    SeededSeed --> Note
```

The seed is stored in the ciphertext with a marker value `0xFFFFFFFFFFFFFFFFULL` at position `c₁[0]`, followed by the `UniformRandomGeneratorInfo` structure.

**Sources:** [native/src/seal/util/rlwe.cpp L298-L405](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L298-L405)

 [native/src/seal/ciphertext.cpp L118-L151](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.cpp#L118-L151)

### Noise Sampling

Encryption uses different noise distributions based on security configuration:

| Function | Distribution | Standard Deviation | Use Case |
| --- | --- | --- | --- |
| `sample_poly_ternary()` | Ternary {-1, 0, 1} | √(2/3) | Secret key, u polynomial |
| `sample_poly_normal()` | Gaussian | Configurable (default 3.2) | Error terms (standard) |
| `sample_poly_cbd()` | Centered Binomial | 3.2 | Error terms (alternative) |
| `sample_poly_uniform()` | Uniform | N/A | Random polynomial a |

The macro `SEAL_NOISE_SAMPLER` selects between `sample_poly_normal()` and `sample_poly_cbd()` based on compile-time configuration.

**Sources:** [native/src/seal/util/rlwe.cpp L21-L131](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L21-L131)

## Decryption Process

```mermaid
flowchart TD

subgraph SchemeSpecific_PostProcessing ["Scheme-Specific Post-Processing"]
end

subgraph Core_Computation ["Core Computation"]
end

subgraph Scheme_Dispatch ["Scheme Dispatch"]
end

subgraph Decryption_Entry_Point ["Decryption Entry Point"]
end

Ciphertext["Ciphertext(c₀, c₁, ..., c_{n-1})"]
decrypt["decrypt(encrypted, destination)"]
bfv_decrypt["bfv_decrypt()"]
bgv_decrypt["bgv_decrypt()"]
ckks_decrypt["ckks_decrypt()"]
compute_sk_array["compute_secret_key_array(size - 1)Ensure s, s², ..., s^(n-1) cached"]
dot_product["dot_product_ct_sk_array()m' = c₀ + c₁·s + ... + c_{n-1}·s^{n-1}"]
bfv_scale["BFV: decrypt_scale_and_round()⌊(t/q) · m'⌉ mod t"]
bgv_modt["BGV: inverse_ntt() → decrypt_modt()m' mod t, apply correction_factor"]
ckks_none["CKKS: no post-processingplaintext = m' in NTT form"]
Plaintext["Plaintext"]

    Ciphertext --> decrypt
```

**Sources:** [native/src/seal/decryptor.cpp L78-L231](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp#L78-L231)

 [native/src/seal/decryptor.cpp L297-L381](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp#L297-L381)

### Decryption Methods

The `Decryptor` class provides:

| Method | Description | Scheme Support |
| --- | --- | --- |
| `decrypt(encrypted, destination)` | Decrypts ciphertext to plaintext | BFV, BGV, CKKS |
| `invariant_noise_budget(encrypted)` | Computes remaining noise budget in bits | BFV, BGV only |

**Sources:** [native/src/seal/decryptor.h L64-L100](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.h#L64-L100)

### Dot Product Computation

The core of decryption is computing the polynomial:

**m' = c₀ + c₁·s + c₂·s² + ... + c_{n-1}·s^{n-1} mod q**

The `dot_product_ct_sk_array()` method implements this efficiently:

```mermaid
flowchart TD

subgraph Size__2_After_Multiplication ["Size > 2 (After Multiplication)"]
end

subgraph Size_2_Common_Case ["Size 2 (Common Case)"]
end

Check["Check ciphertext size n"]
Size2["c₀ + c₁·s"]
Fast["Optimized path:single dyadic_product_coeffmod()"]
SizeN["c₀ + c₁·s + ... + c_{n-1}·s^{n-1}"]
Transform["Transform c₁,...,c_{n-1} to NTT if needed"]
Multiply["Dyadic product with s, s², ..., s^{n-1}"]
Sum["Sum all products"]
InvNTT["Inverse NTT if needed"]
Result["Result in same NTT form as input"]

    Check --> Size2
    Check --> SizeN
    Size2 --> Fast
    SizeN --> Transform
    Transform --> Multiply
    Multiply --> Sum
    Sum --> InvNTT
    Fast --> Result
    InvNTT --> Result
```

**Sources:** [native/src/seal/decryptor.cpp L297-L381](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp#L297-L381)

### Secret Key Array Management

The `Decryptor` maintains cached powers of the secret key in NTT form:

* **Initial state:** Only s¹ is stored (from constructor)
* **On demand:** When decrypting size-n ciphertext, powers s¹, s², ..., s^{n-1} are computed if not already cached
* **Thread safety:** Uses reader-writer lock to allow concurrent decryption while safely extending the array
* **Computation:** Each new power is computed as dyadic product: s^{i+1} = s^i · s

This caching significantly speeds up decryption of ciphertexts with size > 2, which commonly occur after homomorphic multiplication without relinearization.

**Sources:** [native/src/seal/decryptor.cpp L233-L295](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp#L233-L295)

### Scheme-Specific Decryption

#### BFV Decryption

After computing m', BFV requires scaling and rounding to recover the plaintext modulo t:

**plaintext = ⌊(t/q) · m'⌉ mod t**

This is implemented by `decrypt_scale_and_round()` using BEHZ RNS techniques for efficiency.

**Sources:** [native/src/seal/decryptor.cpp L114-L152](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp#L114-L152)

#### BGV Decryption

BGV decryption:

1. Computes m' in NTT form
2. Applies inverse NTT to get coefficient representation
3. Reduces modulo plaintext modulus t using `decrypt_modt()`
4. If correction factor ≠ 1, multiplies by its modular inverse

**Sources:** [native/src/seal/decryptor.cpp L189-L231](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp#L189-L231)

#### CKKS Decryption

CKKS decryption is simplest:

* Result m' remains in NTT form
* No scaling or modular reduction
* Scale and parms_id are copied from ciphertext to plaintext

**Sources:** [native/src/seal/decryptor.cpp L154-L187](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp#L154-L187)

## Noise Budget Tracking

```mermaid
flowchart TD

subgraph Noise_Budget_Computation ["Noise Budget Computation"]
end

Ciphertext["Ciphertext (BFV or BGV)"]
DotProduct["Compute m' = c(s) mod q"]
MultiplyT["BFV: m' ← t·m' mod qBGV: skip this step"]
Compose["CRT compose to full precision"]
InfNorm["Compute ‖noise‖∞"]
CalcBudget["budget = log₂(q/‖noise‖∞) - 1"]
Note1["Fresh BFV ciphertext: ~50-60 bits"]
Note2["Addition: consumes ~1-2 bits"]
Note3["Multiplication: consumes ~log₂(t) + overhead"]
Note4["Budget = 0: ciphertext corrupted"]

    Ciphertext --> DotProduct
    DotProduct --> MultiplyT
    MultiplyT --> Compose
    Compose --> InfNorm
    InfNorm --> CalcBudget
    CalcBudget --> Budget
    Budget --> Note1
    Budget --> Note2
    Budget --> Note3
    Budget --> Note4
```

**Sources:** [native/src/seal/decryptor.cpp L383-L460](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp#L383-L460)

### Invariant Noise Budget

The `invariant_noise_budget()` method measures the remaining noise capacity in a BFV or BGV ciphertext:

**Formula:** budget = log₂(q) - log₂(2·‖noise‖∞) - 1

Where:

* q is the coefficient modulus
* ‖noise‖∞ is the infinity norm of the noise polynomial
* The -1 accounts for the factor of 2 scaling

**Interpretation:**

* **Budget > 0:** Ciphertext will decrypt correctly
* **Budget = 0:** Ciphertext at threshold of corruption
* **Budget < 0:** Ciphertext too noisy to decrypt

**Restrictions:** Only works for BFV and BGV schemes. Throws error if called on CKKS ciphertexts or if ciphertext is in incorrect NTT form.

**Sources:** [native/src/seal/decryptor.cpp L383-L460](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp#L383-L460)

 [native/src/seal/decryptor.h L76-L100](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.h#L76-L100)

## Usage Patterns

### Basic Encryption and Decryption

```
// Setup
SEALContext context(parms);
KeyGenerator keygen(context);
SecretKey secret_key = keygen.secret_key();
PublicKey public_key;
keygen.create_public_key(public_key);

// Create encryptor and decryptor
Encryptor encryptor(context, public_key);
Decryptor decryptor(context, secret_key);

// Encrypt
Plaintext plain("1x^2 + 2x^1 + 3");
Ciphertext encrypted;
encryptor.encrypt(plain, encrypted);

// Decrypt
Plaintext result;
decryptor.decrypt(encrypted, result);
```

**Sources:** [native/examples/1_bfv_basics.cpp L162-L247](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L162-L247)

### Symmetric Encryption for Performance

```
// Symmetric encryption is faster but requires secret key
Encryptor encryptor(context, secret_key);  // Only secret key

Plaintext plain = ...;
Ciphertext encrypted;
encryptor.encrypt_symmetric(plain, encrypted);

// Or use seeded encryption to reduce size
Serializable<Ciphertext> seeded = encryptor.encrypt_symmetric(plain);
```

**Sources:** [native/src/seal/encryptor.h L233-L310](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.h#L233-L310)

### Monitoring Noise Budget

```
Decryptor decryptor(context, secret_key);

Ciphertext encrypted = ...;
int budget = decryptor.invariant_noise_budget(encrypted);
cout << "Remaining noise budget: " << budget << " bits" << endl;

// Perform operation
evaluator.multiply_inplace(encrypted, encrypted);
budget = decryptor.invariant_noise_budget(encrypted);
cout << "After multiplication: " << budget << " bits" << endl;
```

**Sources:** [native/examples/1_bfv_basics.cpp L236-L336](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L236-L336)

### NTT Form Requirements

| Scheme | Plaintext NTT Form | Ciphertext NTT Form | Notes |
| --- | --- | --- | --- |
| BFV | Coefficient (false) | Coefficient (false) | Must not be in NTT form |
| BGV | Coefficient (false) for encrypt | NTT (true) | Converted to NTT during encryption |
| CKKS | NTT (true) | NTT (true) | Must be in NTT form |

Attempting to encrypt or decrypt with incorrect NTT form will throw `std::invalid_argument`.

**Sources:** [native/src/seal/encryptor.cpp L205-L247](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.cpp#L205-L247)

 [native/src/seal/decryptor.cpp L96-L111](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp#L96-L111)

## Implementation Details

### Memory Management

Both `Encryptor` and `Decryptor` use a private memory pool with `clear_on_destruction` enabled for security:

```
MemoryPoolHandle pool_ = MemoryManager::GetPool(mm_prof_opt::mm_force_new, true);
```

This ensures sensitive data (plaintext, noise) is securely erased when temporary allocations are released.

**Sources:** [native/src/seal/util/rlwe.cpp L200-L287](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp#L200-L287)

 [native/src/seal/keygenerator.h

366](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.h#L366-L366)

### Thread Safety

| Class | Thread Safety | Notes |
| --- | --- | --- |
| `Encryptor` | Read-only thread-safe | Can be shared if keys not mutated. Use thread-local `MemoryPoolHandle` for allocations |
| `Decryptor` | Read-only thread-safe | Secret key array uses reader-writer lock. Use thread-local `MemoryPoolHandle` for allocations |

**Sources:** [native/src/seal/encryptor.h L30-L37](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.h#L30-L37)

 [native/src/seal/decryptor.h L34-L38](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.h#L34-L38)

### Modulus Switching During Encryption

For schemes with modulus switching chains, encryption behavior depends on the target level:

* **BFV/BGV:** Fresh ciphertexts encrypt at `first_parms_id` (highest data level)
* **CKKS:** Ciphertexts encrypt at the plaintext's `parms_id` level
* **Zero encryption:** Can target any level via `encrypt_zero(parms_id, destination)`

If the target level requires modulus switching from the key level, `encrypt_zero_internal()` performs automatic modulus switching using scheme-specific methods:

* **BFV:** `divide_and_round_q_last_inplace()`
* **BGV:** `mod_t_and_divide_q_last_ntt_inplace()`
* **CKKS:** `divide_and_round_q_last_ntt_inplace()`

**Sources:** [native/src/seal/encryptor.cpp L125-L174](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.cpp#L125-L174)