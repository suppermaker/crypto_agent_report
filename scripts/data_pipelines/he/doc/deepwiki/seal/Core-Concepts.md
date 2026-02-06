# Core Concepts

> **Relevant source files**
> * [native/examples/1_bfv_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp)
> * [native/examples/2_encoders.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp)
> * [native/examples/3_levels.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp)
> * [native/examples/examples.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp)
> * [native/examples/examples.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.h)
> * [native/src/seal/context.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.cpp)
> * [native/src/seal/context.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h)

## Purpose and Scope

This page introduces the fundamental concepts required to understand and use Microsoft SEAL effectively. It covers the three homomorphic encryption schemes supported by SEAL, the parameter configuration system, the modulus switching chain, and noise budget management. For detailed information on specific topics, see:

* [Encryption Parameters and SEALContext](/pfsongzw/SEAL/3.1-encryption-parameters-and-sealcontext) for parameter validation and configuration
* [Homomorphic Encryption Schemes](/pfsongzw/SEAL/3.2-homomorphic-encryption-schemes) for scheme-specific details
* [Noise Budget and Modulus Switching](/pfsongzw/SEAL/3.3-noise-budget-and-modulus-switching) for computational depth management

---

## Homomorphic Encryption Schemes

Microsoft SEAL supports three distinct homomorphic encryption schemes, each optimized for different computational requirements:

| Scheme | Data Type | Use Case | Plaintext Modulus | Encoding |
| --- | --- | --- | --- | --- |
| **BFV** | Exact integers | Integer arithmetic with batching | Prime or power of 2 | `BatchEncoder` |
| **BGV** | Exact integers | Integer arithmetic with correction factors | Prime or power of 2 | `BatchEncoder` |
| **CKKS** | Approximate reals/complex | Floating-point computations | Set to 0 | `CKKSEncoder` |

### Scheme Selection in Code

The scheme is specified when creating `EncryptionParameters`:

```
EncryptionParameters parms(scheme_type::bfv);   // BFV scheme
EncryptionParameters parms(scheme_type::bgv);   // BGV scheme  
EncryptionParameters parms(scheme_type::ckks);  // CKKS scheme
```

**Sources:** [native/examples/1_bfv_basics.cpp

43](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L43-L43)

 [native/examples/2_encoders.cpp

51](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L51-L51)

 [native/examples/2_encoders.cpp

224](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L224-L224)

---

## Encryption Parameters

Three fundamental parameters configure all SEAL schemes:

### 1. Polynomial Modulus Degree (poly_modulus_degree)

Must be a power of 2 (e.g., 1024, 2048, 4096, 8192, 16384, 32768). This determines:

* **Ciphertext size**: Larger degree = larger ciphertexts
* **Slot count**: For BFV/BGV, equals `poly_modulus_degree`; for CKKS, equals `poly_modulus_degree / 2`
* **Security level**: Larger degree allows larger coefficient modulus

### 2. Coefficient Modulus (coeff_modulus)

A vector of distinct prime numbers, each up to 60 bits. The product of these primes determines:

* **Noise budget**: Larger modulus = more noise budget
* **Security constraint**: Total bit-length bounded by `poly_modulus_degree`

| poly_modulus_degree | Max coeff_modulus bit-length |
| --- | --- |
| 1024 | 27 |
| 2048 | 54 |
| 4096 | 109 |
| 8192 | 218 |
| 16384 | 438 |
| 32768 | 881 |

### 3. Plaintext Modulus (plain_modulus)

* **BFV/BGV**: Any positive integer (typically prime for batching)
* **CKKS**: Must be set to 0

**Sources:** [native/examples/1_bfv_basics.cpp L18-L120](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L18-L120)

 [native/src/seal/context.h L219-L228](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h#L219-L228)

---

## SEALContext and Parameter Validation

### SEALContext Construction Flow

```mermaid
flowchart TD

EP["EncryptionParameterspoly_modulus_degreecoeff_modulusplain_modulus"]
CTX["SEALContext(parms)"]
VALIDATE["validate()Checks parameter validity"]
QUALIFIERS["EncryptionParameterQualifiersparameter_errorusing_nttusing_batchingusing_fast_plain_liftsec_level"]
CHAIN["Create Modulus Chainkey_context_data()first_context_data()last_context_data()"]
PRECOMP["Pre-computationsRNSBaseRNSToolNTTTablesGaloisTool"]
VALID["parameters_set()?"]
READY["Ready for use"]
ERROR["parameter_error_message()"]

    EP --> CTX
    CTX --> VALIDATE
    VALIDATE --> QUALIFIERS
    VALIDATE --> PRECOMP
    CTX --> CHAIN
    QUALIFIERS --> VALID
    VALID --> READY
    VALID --> ERROR
```

**Diagram: SEALContext Creation and Validation**

The `SEALContext` class validates parameters and performs expensive pre-computations:

1. **Validation checks** ([native/src/seal/context.cpp L135-L419](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.cpp#L135-L419)

):

* Scheme is BFV, BGV, or CKKS
* `coeff_modulus` size within bounds (1-64 primes)
* Each prime in `coeff_modulus` is 2-60 bits
* Primes congruent to 1 mod `2*poly_modulus_degree` (NTT requirement)
* For BFV/BGV: `plain_modulus` coprime to `coeff_modulus`
* Security level compliance
2. **Pre-computations stored in `ContextData`**:

* `RNSBase`: Residue Number System representation
* `RNSTool`: Base conversion and modulus operations
* `NTTTables`: Number Theoretic Transform tables
* `GaloisTool`: Rotation and automorphism support
3. **Parameter qualifiers** indicate available optimizations ([native/src/seal/context.h L28-L209](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h#L28-L209)

):

* `using_ntt`: NTT-based multiplication available
* `using_batching`: SIMD batching supported
* `using_fast_plain_lift`: Optimized plaintext lifting
* `sec_level`: Security level achieved

**Sources:** [native/src/seal/context.cpp L135-L420](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.cpp#L135-L420)

 [native/src/seal/context.h L211-L249](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h#L211-L249)

 [native/examples/1_bfv_basics.cpp L123-L140](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L123-L140)

---

## The Modulus Switching Chain

### Chain Structure

The modulus switching chain is a linked list of parameter sets, each differing only in the `coeff_modulus` size:

```mermaid
flowchart TD

L4["Level 4: Key Levelcoeff_modulus: {q0, q1, q2, q3, q_special}chain_index = 4SecretKey, PublicKey,RelinKeys, GaloisKeys"]
L3["Level 3: First Data Levelcoeff_modulus: {q0, q1, q2, q3}chain_index = 3Fresh Ciphertext"]
L2["Level 2coeff_modulus: {q0, q1, q2}chain_index = 2"]
L1["Level 1coeff_modulus: {q0, q1}chain_index = 1"]
L0["Level 0: Lowest Levelcoeff_modulus: {q0}chain_index = 0"]

    L4 --> L3
    L3 --> L2
    L2 --> L1
    L1 --> L0
```

**Diagram: Modulus Switching Chain Levels**

### Key Concepts

1. **Key Level (highest)**: Contains the special prime, used exclusively for key objects

* Accessed via `SEALContext::key_context_data()`
* Contains `SecretKey`, `PublicKey`, `RelinKeys`, `GaloisKeys`
2. **Data Levels**: Used for ciphertexts and plaintexts

* `first_context_data()`: Highest data level, where fresh ciphertexts reside
* `last_context_data()`: Lowest level, smallest parameters
3. **parms_id**: 256-bit hash uniquely identifying each parameter set

* All objects carry their `parms_id()`
* Used to verify parameter compatibility
4. **chain_index**: Position in chain (higher index = earlier in chain)

### Modulus Switching Operations

```
// Switch to next lower level
evaluator.mod_switch_to_next_inplace(ciphertext);

// Switch to specific level by parms_id
evaluator.mod_switch_to_inplace(ciphertext, target_parms_id);
```

**Purpose:**

* **BFV/BGV**: Reduce computation cost without affecting noise budget significantly
* **CKKS**: Essential operation (rescaling) to manage scale after multiplication

**Sources:** [native/examples/3_levels.cpp L9-L331](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp#L9-L331)

 [native/src/seal/context.cpp L422-L453](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.cpp#L422-L453)

 [native/src/seal/context.h L230-L245](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h#L230-L245)

---

## Noise Budget Management

### Noise Budget Concept

Ciphertexts in BFV and BGV accumulate noise during homomorphic operations. The **noise budget** (measured in bits) indicates how much computation remains possible before decryption fails.

```mermaid
flowchart TD

FRESH["Fresh CiphertextNoise Budget: ~log2(Q/t) bitsExample: 54 bits"]
ADD["After AdditionNoise cost: 1-2 bitsExample: 52 bits"]
MUL["After MultiplicationNoise cost: ~log2(t) bitsExample: 40 bits"]
RELIN["After RelinearizationAdditional noise costExample: 38 bits"]
MODSWITCH["After Modulus SwitchNoise preservedExample: 38 bits"]
ZERO["Noise Budget = 0Decryption FAILS"]

    FRESH --> ADD
    ADD --> MUL
    MUL --> RELIN
    RELIN --> MODSWITCH
    MODSWITCH --> ZERO
```

**Diagram: Noise Budget Consumption Flow**

### Operation Costs

| Operation | Noise Cost | Ciphertext Size Change |
| --- | --- | --- |
| `add()` / `sub()` | ~1-2 bits | No change |
| `add_plain()` | Minimal | No change |
| `multiply()` | ~log₂(plain_modulus) + overhead | Size 2 → 3 |
| `multiply_plain()` | ~log₂(plain_modulus) | No change |
| `square()` | ~log₂(plain_modulus) + overhead | Size 2 → 3 |
| `relinearize()` | Moderate | Size 3 → 2 |
| `mod_switch_to_next()` | ~0 (BFV/BGV) | No change |

### Checking Noise Budget

```
Decryptor decryptor(context, secret_key);
int noise_bits = decryptor.invariant_noise_budget(ciphertext);

if (noise_bits == 0) {
    // Decryption will fail or produce incorrect results
}
```

**Sources:** [native/examples/1_bfv_basics.cpp L26-L42](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L26-L42)

 [native/examples/1_bfv_basics.cpp L238-L241](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L238-L241)

 [native/examples/1_bfv_basics.cpp L270-L324](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L270-L324)

---

## Core SEAL Objects

### Object Hierarchy and Relationships

```mermaid
flowchart TD

PARMS["EncryptionParametersscheme_typepoly_modulus_degreecoeff_modulusplain_modulus"]
CONTEXT["SEALContextvalidate()key_context_data()first_context_data()"]
KEYGEN["KeyGeneratorsecret_key()create_public_key()create_relin_keys()create_galois_keys()"]
SK["SecretKeyparms_id()"]
PK["PublicKeyparms_id()"]
RK["RelinKeysparms_id()"]
GK["GaloisKeysparms_id()"]
ENC["Encryptorencrypt()"]
DEC["Decryptordecrypt()invariant_noise_budget()"]
EVAL["Evaluatoradd(), multiply()relinearize()rotate_rows/columns()"]
BENC["BatchEncoderencode()decode()"]
CENC["CKKSEncoderencode()decode()"]
PT["Plaintextparms_id()scale (CKKS)"]
CT["Ciphertextparms_id()size()scale (CKKS)"]

    PARMS --> CONTEXT
    CONTEXT --> KEYGEN
    CONTEXT --> ENC
    CONTEXT --> DEC
    CONTEXT --> EVAL
    CONTEXT --> BENC
    CONTEXT --> CENC
    KEYGEN --> SK
    KEYGEN --> PK
    KEYGEN --> RK
    KEYGEN --> GK
    PK --> ENC
    SK --> DEC
    RK --> EVAL
    GK --> EVAL
    BENC --> PT
    CENC --> PT
    PT --> ENC
    ENC --> CT
    CT --> EVAL
    CT --> DEC
    DEC --> PT
```

**Diagram: SEAL Object Dependencies**

### Key Object Descriptions

1. **EncryptionParameters**: Immutable parameter configuration
* Created by user, validated by `SEALContext`
2. **SEALContext**: Heavy-weight validation and pre-computation object
* Thread-safe after construction
* Shared across all operations
3. **KeyGenerator**: Creates cryptographic keys
* Requires `SEALContext`
* Automatically generates `SecretKey` on construction
4. **Encryptor**: Encrypts plaintexts to ciphertexts
* Requires `PublicKey` (asymmetric) or `SecretKey` (symmetric)
5. **Evaluator**: Performs homomorphic operations
* Add, multiply, relinearize, rotate, modulus switch
6. **Decryptor**: Decrypts ciphertexts to plaintexts
* Requires `SecretKey`
* Can inspect noise budget (BFV/BGV)
7. **BatchEncoder**: Encodes integer vectors (BFV/BGV)
* Slot count = `poly_modulus_degree`
* Arranged as 2×(N/2) matrix
8. **CKKSEncoder**: Encodes real/complex vectors (CKKS)
* Slot count = `poly_modulus_degree / 2`
* Requires scale parameter

**Sources:** [native/examples/1_bfv_basics.cpp L162-L187](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L162-L187)

 [native/examples/2_encoders.cpp L75-L88](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L75-L88)

 [native/examples/2_encoders.cpp L240-L262](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L240-L262)

---

## Typical Workflow

### Setup Phase

```mermaid
flowchart TD

START[""]
SET_SCHEME["Set scheme_type"]
SET_POLY["Set poly_modulus_degree"]
SET_COEFF["Set coeff_modulus"]
SET_PLAIN["Set plain_modulus (BFV/BGV only)"]
CREATE_CTX[""]
VALIDATE["Validate parameters"]
CREATE_KEYS[""]
GEN_SK["KeyGenerator generates SecretKey"]
GEN_PK["create_public_key()"]
GEN_RK["create_relin_keys()"]
GEN_GK["create_galois_keys() if needed"]
CREATE_OPS[""]
CREATE_ENC["Encryptor (requires PublicKey)"]
CREATE_EVAL["Evaluator"]
CREATE_DEC["Decryptor (requires SecretKey)"]
CREATE_ENCODER["BatchEncoder or CKKSEncoder"]
```

**Diagram: SEAL Setup Workflow**

### Computation Phase

```mermaid
flowchart TD

DATA["Input Data(integers or reals)"]
ENCODE["Encoder.encode()→ Plaintext"]
ENCRYPT["Encryptor.encrypt()→ Ciphertext"]
OPS["Homomorphic OperationsEvaluator.add()Evaluator.multiply()Evaluator.relinearize()Evaluator.rotate_rows()"]
DECRYPT["Decryptor.decrypt()→ Plaintext"]
DECODE["Encoder.decode()→ Result Data"]

    DATA --> ENCODE
    ENCODE --> ENCRYPT
    ENCRYPT --> OPS
    OPS --> DECRYPT
    DECRYPT --> DECODE
```

**Diagram: SEAL Computation Flow**

### Code Example Structure

The following shows the typical code structure following the workflow above:

```
// 1. Parameters
EncryptionParameters parms(scheme_type::bfv);
parms.set_poly_modulus_degree(4096);
parms.set_coeff_modulus(CoeffModulus::BFVDefault(4096));
parms.set_plain_modulus(1024);

// 2. Context
SEALContext context(parms);

// 3. Keys
KeyGenerator keygen(context);
SecretKey secret_key = keygen.secret_key();
PublicKey public_key;
keygen.create_public_key(public_key);
RelinKeys relin_keys;
keygen.create_relin_keys(relin_keys);

// 4. Operators
Encryptor encryptor(context, public_key);
Evaluator evaluator(context);
Decryptor decryptor(context, secret_key);

// 5. Computation
Plaintext plain("6");
Ciphertext encrypted;
encryptor.encrypt(plain, encrypted);

evaluator.square_inplace(encrypted);
evaluator.relinearize_inplace(encrypted, relin_keys);

Plaintext result;
decryptor.decrypt(encrypted, result);
```

**Sources:** [native/examples/1_bfv_basics.cpp L43-L187](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L43-L187)

 [native/examples/2_encoders.cpp L51-L88](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L51-L88)

---

## Parameter Selection Guidelines

### Choosing poly_modulus_degree

* **1024-2048**: Very limited computation (demos, testing)
* **4096-8192**: Light to moderate computation depth
* **16384-32768**: Deep computations (machine learning, analytics)

### Choosing coeff_modulus

1. **Determine security level**: 128-bit (default), 192-bit, or 256-bit
2. **Check maximum bits**: `CoeffModulus::MaxBitCount(poly_modulus_degree, sec_level)`
3. **Use helpers**:
* `CoeffModulus::BFVDefault(poly_modulus_degree)`: Balanced choice
* `CoeffModulus::Create(poly_modulus_degree, {bit_sizes})`: Custom chain

### Choosing plain_modulus (BFV/BGV)

* **For batching**: Use `PlainModulus::Batching(poly_modulus_degree, bit_size)` to get prime ≡ 1 (mod 2N)
* **For non-batching**: Any prime or power of 2
* **Trade-off**: Larger modulus → more noise consumption but larger data range

### Security Considerations

All parameter choices must satisfy HomomorphicEncryption.org security standards:

* `total_coeff_modulus_bit_count ≤ CoeffModulus::MaxBitCount(poly_modulus_degree, sec_level)`
* Enforced by `SEALContext` unless `sec_level_type::none` is specified

**Sources:** [native/examples/1_bfv_basics.cpp L46-L120](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L46-L120)

 [native/src/seal/context.cpp L210-L221](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.cpp#L210-L221)