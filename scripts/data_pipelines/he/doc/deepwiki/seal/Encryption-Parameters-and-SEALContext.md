# Encryption Parameters and SEALContext

> **Relevant source files**
> * [native/examples/1_bfv_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp)
> * [native/examples/2_encoders.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp)
> * [native/examples/3_levels.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp)
> * [native/examples/examples.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp)
> * [native/examples/examples.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.h)
> * [native/src/seal/ciphertext.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.cpp)
> * [native/src/seal/ciphertext.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h)
> * [native/src/seal/context.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.cpp)
> * [native/src/seal/context.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h)
> * [native/src/seal/encryptionparams.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.cpp)
> * [native/src/seal/encryptionparams.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.h)
> * [native/src/seal/kswitchkeys.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/kswitchkeys.h)
> * [native/src/seal/plaintext.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/plaintext.h)
> * [native/src/seal/publickey.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/publickey.h)
> * [native/src/seal/secretkey.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/secretkey.h)
> * [native/src/seal/serialization.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.cpp)
> * [native/src/seal/serialization.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.h)
> * [native/src/seal/util/streambuf.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/streambuf.h)

**Purpose**: This document explains how to configure encryption parameters using the `EncryptionParameters` class and how Microsoft SEAL validates and organizes these parameters through the `SEALContext` class. This includes understanding the modulus switching chain, parameter identifiers (`parms_id`), and parameter validation.

**Scope**: For information about how these parameters affect computational depth and noise management, see [Noise Budget and Modulus Switching](/pfsongzw/SEAL/3.3-noise-budget-and-modulus-switching). For scheme-specific parameter requirements, see [Homomorphic Encryption Schemes](/pfsongzw/SEAL/3.2-homomorphic-encryption-schemes).

---

## Overview

Every homomorphic encryption operation in Microsoft SEAL requires a set of encryption parameters that determine security, performance, and computational capabilities. The `EncryptionParameters` class stores these settings, while the `SEALContext` class validates them and performs expensive pre-computations needed for cryptographic operations.

```mermaid
flowchart TD

User["User Application"]
EP["EncryptionParametersscheme, poly_modulus_degree,coeff_modulus, plain_modulus"]
SC["SEALContextValidation & Pre-computation"]
CD["ContextDataPre-computed valuesQualifiers"]
Chain["Modulus Switching Chainkey_context_data()first_context_data()last_context_data()"]

    User --> EP
    EP --> SC
    SC --> EP
    SC --> CD
    SC --> Chain
    CD --> Chain
```

**Diagram: Parameter Configuration and Validation Flow**

Sources: [native/src/seal/encryptionparams.h L86-L505](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.h#L86-L505)

 [native/src/seal/context.h L250-L680](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h#L250-L680)

---

## EncryptionParameters Class

The `EncryptionParameters` class is a lightweight container for storing the four core parameters that define an encryption scheme instance.

### Core Parameters

| Parameter | Type | Purpose | Required For |
| --- | --- | --- | --- |
| `scheme_type` | `enum` | Selects BFV, BGV, or CKKS | All schemes |
| `poly_modulus_degree` | `size_t` | Degree of polynomial modulus (power of 2) | All schemes |
| `coeff_modulus` | `vector<Modulus>` | Coefficient modulus as product of primes | All schemes |
| `plain_modulus` | `Modulus` | Plaintext modulus | BFV/BGV only |

Sources: [native/src/seal/encryptionparams.h L86-L147](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.h#L86-L147)

### Parameter Identifier (parms_id)

Each unique combination of parameters is identified by a `parms_id`, which is a 256-bit hash computed from all parameter values. This identifier is used throughout SEAL to verify compatibility between objects.

```mermaid
flowchart TD

subgraph Parameter_Values ["Parameter Values"]
end

S["scheme_type"]
P["poly_modulus_degree"]
C["coeff_modulus[]"]
T["plain_modulus"]
Hash["HashFunction::hash()SHA-3"]
PID["parms_id(256-bit hash)"]

    S --> Hash
    P --> Hash
    C --> Hash
    T --> Hash
    Hash --> PID
```

**Diagram: parms_id Computation**

The `parms_id` is automatically recomputed whenever any parameter changes via the private `compute_parms_id()` method.

Sources: [native/src/seal/encryptionparams.h L65-L74](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.h#L65-L74)

 [native/src/seal/encryptionparams.cpp L124-L158](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.cpp#L124-L158)

### Setting Parameters

```
// Example from 1_bfv_basics.cpp
EncryptionParameters parms(scheme_type::bfv);
size_t poly_modulus_degree = 4096;
parms.set_poly_modulus_degree(poly_modulus_degree);
parms.set_coeff_modulus(CoeffModulus::BFVDefault(poly_modulus_degree));
parms.set_plain_modulus(1024);
```

Key setter methods:

* `set_poly_modulus_degree(size_t)` - Must be a power of 2 (1024, 2048, 4096, 8192, 16384, 32768)
* `set_coeff_modulus(vector<Modulus>)` - Helper: `CoeffModulus::BFVDefault()` or `CoeffModulus::Create()`
* `set_plain_modulus(Modulus)` or `set_plain_modulus(uint64_t)` - Required for BFV/BGV, must be zero for CKKS

Sources: [native/src/seal/encryptionparams.h L160-L254](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.h#L160-L254)

 [native/examples/1_bfv_basics.cpp L43-L120](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L43-L120)

---

## SEALContext Class

The `SEALContext` class is a heavy-weight object that validates encryption parameters and performs all necessary pre-computations. It should be created once and shared across all operations using the same parameters.

### Construction and Validation

```mermaid
flowchart TD

subgraph Validation_Checks ["Validation Checks"]
end

EP["EncryptionParameters"]
Create["SEALContext(parms,expand_mod_chain=true,sec_level=tc128)"]
Validate["validate(parms)"]
V1["Scheme valid?"]
V2["poly_modulus_degreepower of 2?"]
V3["coeff_moduluscount & bit sizes OK?"]
V4["NTT compatible?"]
V5["plain_moduluscoprime & size OK?"]
V6["Security level met?"]
Result["ContextDatawith qualifiers"]

    EP --> Create
    Create --> Validate
    Validate --> V1
    V1 --> V2
    V2 --> V3
    V3 --> V4
    V4 --> V5
    V5 --> V6
    V6 --> Result
```

**Diagram: SEALContext Validation Process**

Sources: [native/src/seal/context.cpp L135-L420](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.cpp#L135-L420)

### EncryptionParameterQualifiers

During validation, `SEALContext` populates an `EncryptionParameterQualifiers` object that describes parameter properties and any errors:

```
struct EncryptionParameterQualifiers {
    error_type parameter_error;      // success or specific error code
    bool using_fft;                  // Can use FFT (always true if valid)
    bool using_ntt;                  // NTT compatible primes
    bool using_batching;             // BatchEncoder available
    bool using_fast_plain_lift;      // Optimization available
    bool using_descending_modulus_chain;  // Performance optimization
    sec_level_type sec_level;        // Security level (tc128, tc192, tc256, or none)
};
```

Sources: [native/src/seal/context.h L28-L209](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h#L28-L209)

### Validation Error Types

The `error_type` enum provides detailed failure reasons:

| Error Code | Meaning | Common Cause |
| --- | --- | --- |
| `success` | Parameters are valid | - |
| `invalid_scheme` | Scheme not BFV/BGV/CKKS | Wrong scheme type |
| `invalid_poly_modulus_degree` | Degree out of bounds | Not power of 2, or < 1024, > 32768 |
| `invalid_poly_modulus_degree_non_power_of_two` | Degree not power of 2 | Must be 2^n |
| `invalid_coeff_modulus_size` | Too many/few primes | Count not in [1, 64] |
| `invalid_coeff_modulus_bit_count` | Prime bit sizes wrong | Primes not in [2, 60] bits |
| `invalid_coeff_modulus_no_ntt` | Primes not NTT-compatible | Prime ≠ 1 (mod 2N) |
| `invalid_plain_modulus_coprimality` | Not coprime to coeff_modulus | GCD(t, q) ≠ 1 |
| `invalid_parameters_insecure` | Security level not met | Total coeff_modulus too large |

Sources: [native/src/seal/context.h L34-L115](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h#L34-L115)

 [native/src/seal/context.cpp L21-L133](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.cpp#L21-L133)

---

## Modulus Switching Chain

When `expand_mod_chain=true` (default), `SEALContext` automatically creates a **modulus switching chain** - a doubly-linked list of parameter sets derived by progressively removing primes from the coefficient modulus.

### Chain Structure

```mermaid
flowchart TD

subgraph Last_Data_Level_Chain_Index_0 ["Last Data Level (Chain Index 0)"]
end

subgraph Chain_Index_1 ["Chain Index 1"]
end

subgraph Chain_Index_2 ["Chain Index 2"]
end

subgraph First_Data_Level_Chain_Index_3 ["First Data Level (Chain Index 3)"]
end

subgraph Key_Level_Chain_Index_4 ["Key Level (Chain Index 4)"]
end

K["coeff_modulus:{q₀, q₁, q₂, q₃, q_special}parms_id: 0xABC..."]
D3["coeff_modulus:{q₀, q₁, q₂, q₃}parms_id: 0xDEF..."]
D2["coeff_modulus:{q₀, q₁, q₂}parms_id: 0x123..."]
D1["coeff_modulus:{q₀, q₁}parms_id: 0x456..."]
D0["coeff_modulus:{q₀}parms_id: 0x789..."]

    K --> D3
    D3 --> K
    D3 --> D2
    D2 --> D3
    D2 --> D1
    D1 --> D2
    D1 --> D0
    D0 --> D1
```

**Diagram: Modulus Switching Chain Structure**

### Key Level vs Data Levels

The chain has two distinct parts:

1. **Key Level** (highest in chain): Contains the special prime used for key switching operations. All key objects (`SecretKey`, `PublicKey`, `RelinKeys`, `GaloisKeys`) exist at this level.
2. **Data Levels**: All other levels in the chain. Ciphertexts and plaintexts can only exist at these levels. Fresh ciphertexts are encrypted at the first data level.

Sources: [native/src/seal/context.h L230-L245](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h#L230-L245)

 [native/examples/3_levels.cpp L13-L94](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp#L13-L94)

### Accessing Chain Levels

The `SEALContext` provides convenience methods for accessing important chain positions:

```
SEALContext context(parms);

// Key level (highest)
auto key_data = context.key_context_data();
auto key_parms_id = context.key_parms_id();

// First data level (where fresh ciphertexts start)
auto first_data = context.first_context_data();
auto first_parms_id = context.first_parms_id();

// Last data level (lowest in chain)
auto last_data = context.last_context_data();
auto last_parms_id = context.last_parms_id();

// Access by parms_id
auto some_data = context.get_context_data(some_parms_id);
```

Sources: [native/src/seal/context.h L527-L621](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h#L527-L621)

### Chain Traversal

Each `ContextData` node in the chain provides navigation:

```
auto context_data = context.first_context_data();
while (context_data) {
    // Access current level's parameters
    const auto& parms = context_data->parms();
    auto chain_idx = context_data->chain_index();
    
    // Move to next (lower) level
    context_data = context_data->next_context_data();
}
```

Sources: [native/src/seal/context.h L413-L435](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h#L413-L435)

 [native/examples/3_levels.cpp L106-L161](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp#L106-L161)

---

## ContextData Class

Each node in the modulus switching chain is a `SEALContext::ContextData` object containing:

### Pre-computed Objects

| Member | Type | Purpose |
| --- | --- | --- |
| `parms_` | `EncryptionParameters` | The parameter set for this level |
| `qualifiers_` | `EncryptionParameterQualifiers` | Validation results |
| `total_coeff_modulus_` | `uint64_t*` | Product of all primes in coeff_modulus |
| `total_coeff_modulus_bit_count_` | `int` | Bit length of total modulus |
| `rns_tool_` | `RNSTool*` | RNS arithmetic operations |
| `small_ntt_tables_` | `NTTTables*` | NTT tables for coeff_modulus primes |
| `plain_ntt_tables_` | `NTTTables*` | NTT tables for plain_modulus (if batching) |
| `galois_tool_` | `GaloisTool*` | Galois automorphism permutations |

### BFV/BGV-Specific Pre-computations

| Member | Purpose |
| --- | --- |
| `coeff_div_plain_modulus_` | Delta = ⌊q/t⌋ in RNS form |
| `plain_upper_half_threshold_` | (t+1)/2 for centered mod reduction |
| `plain_upper_half_increment_` | q - t for lifting negative coefficients |

### CKKS-Specific Pre-computations

| Member | Purpose |
| --- | --- |
| `upper_half_threshold_` | (q+1)/2 for centered mod reduction |

Sources: [native/src/seal/context.h L256-L481](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h#L256-L481)

### Accessing Pre-computed Data

```
auto context_data = context.first_context_data();

// Get parameters
const auto& parms = context_data->parms();
size_t degree = parms.poly_modulus_degree();
const auto& coeff_mod = parms.coeff_modulus();

// Get pre-computed tools
auto rns_tool = context_data->rns_tool();
auto ntt_tables = context_data->small_ntt_tables();
auto galois_tool = context_data->galois_tool();

// Get qualifiers
auto quals = context_data->qualifiers();
bool can_batch = quals.using_batching;
```

Sources: [native/src/seal/context.h L272-L406](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h#L272-L406)

---

## Parameter Selection Guidelines

### Polynomial Modulus Degree

Must be a power of 2. Common values and their maximum coefficient modulus bit counts (for 128-bit security):

| `poly_modulus_degree` | Max `coeff_modulus` Bits | Typical Use |
| --- | --- | --- |
| 1024 | 27 | Minimal security testing only |
| 2048 | 54 | Lightweight applications |
| 4096 | 109 | General applications |
| 8192 | 218 | Complex computations |
| 16384 | 438 | Deep circuits |
| 32768 | 881 | Very deep circuits |

Sources: [native/examples/1_bfv_basics.cpp L71-L82](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L71-L82)

### Coefficient Modulus

The `coeff_modulus` is a vector of distinct primes. Each prime must:

* Be at most 60 bits
* Be congruent to 1 modulo 2×`poly_modulus_degree` (for NTT compatibility)
* Be coprime to all other primes in the vector

Helper functions:

```
// Default choice for BFV
auto coeff_mod = CoeffModulus::BFVDefault(poly_modulus_degree);

// Custom primes (specify bit sizes)
auto coeff_mod = CoeffModulus::Create(poly_modulus_degree, {60, 40, 40, 60});
```

**Special Prime**: The last prime in the coefficient modulus is reserved for key switching and should be approximately the same size as the largest other prime.

Sources: [native/src/seal/encryptionparams.h L175-L207](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.h#L175-L207)

 [native/examples/3_levels.cpp L59-L70](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp#L59-L70)

### Plaintext Modulus (BFV/BGV only)

For BFV/BGV, the `plain_modulus` must:

* Be at most 60 bits
* Be coprime to all primes in `coeff_modulus`
* Be less than the total coefficient modulus product

For batching support, use:

```
parms.set_plain_modulus(PlainModulus::Batching(poly_modulus_degree, bit_size));
```

This finds a prime `t ≡ 1 (mod 2N)` of the specified bit size, enabling `BatchEncoder`.

Sources: [native/src/seal/encryptionparams.h L223-L254](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.h#L223-L254)

 [native/examples/2_encoders.cpp L57-L62](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L57-L62)

### Security Levels

`SEALContext` can enforce security standards from HomomorphicEncryption.org:

```
// 128-bit security (default)
SEALContext context(parms, true, sec_level_type::tc128);

// 192-bit security
SEALContext context(parms, true, sec_level_type::tc192);

// 256-bit security
SEALContext context(parms, true, sec_level_type::tc256);

// No security enforcement (not recommended for production)
SEALContext context(parms, true, sec_level_type::none);
```

Security is determined by `CoeffModulus::MaxBitCount(poly_modulus_degree, sec_level)`. If the total coefficient modulus exceeds this limit, validation fails (unless `sec_level_type::none` is used).

Sources: [native/src/seal/context.h L493-L497](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h#L493-L497)

 [native/src/seal/context.cpp L207-L221](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.cpp#L207-L221)

---

## Using SEALContext in Practice

### Typical Workflow

```mermaid
flowchart TD

P1[""]
P2[""]
P3[""]
P4[""]
P5[""]
E["Error: Checkparameter_error_message()"]

    P1 --> P2
    P2 --> P3
    P3 --> P4
    P3 --> E
    P4 --> P5
```

**Diagram: SEALContext Usage Workflow**

### Example: Parameter Validation

```
EncryptionParameters parms(scheme_type::bfv);
parms.set_poly_modulus_degree(4096);
parms.set_coeff_modulus(CoeffModulus::BFVDefault(4096));
parms.set_plain_modulus(1024);

SEALContext context(parms);

// Check if parameters are valid
if (!context.parameters_set()) {
    std::cerr << "Error: " << context.parameter_error_name() << std::endl;
    std::cerr << context.parameter_error_message() << std::endl;
    return;
}

// Parameters are valid - proceed with operations
KeyGenerator keygen(context);
// ...
```

Sources: [native/examples/1_bfv_basics.cpp L122-L141](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L122-L141)

### Inspecting the Chain

```
// Print all levels in the chain
auto context_data = context.key_context_data();
std::cout << "Key Level - Chain Index: " << context_data->chain_index() << std::endl;
std::cout << "  parms_id: " << context_data->parms_id() << std::endl;
std::cout << "  coeff_modulus size: " 
          << context_data->parms().coeff_modulus().size() << std::endl;

context_data = context.first_context_data();
while (context_data) {
    std::cout << "Data Level - Chain Index: " << context_data->chain_index() << std::endl;
    std::cout << "  parms_id: " << context_data->parms_id() << std::endl;
    context_data = context_data->next_context_data();
}
```

Sources: [native/examples/3_levels.cpp L106-L161](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp#L106-L161)

---

## Summary

The `EncryptionParameters` and `SEALContext` classes form the foundation of Microsoft SEAL:

1. **EncryptionParameters** is a lightweight container for the four core parameters (scheme, poly_modulus_degree, coeff_modulus, plain_modulus) and provides a unique `parms_id` hash identifier.
2. **SEALContext** validates parameters, creates the modulus switching chain, and performs expensive pre-computations stored in `ContextData` objects.
3. The **modulus switching chain** is a linked list of progressively smaller parameter sets, with the key level at the top and data levels below.
4. **Parameter selection** must balance security (determined by total coeff_modulus bits), performance (larger degrees are slower), and computational depth (more primes allow more operations).

All cryptographic objects in SEAL (keys, ciphertexts, plaintexts) carry a `parms_id` to ensure they are used with compatible parameters and at the correct chain level.

Sources: [native/src/seal/encryptionparams.h L51-L85](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.h#L51-L85)

 [native/src/seal/context.h L211-L249](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h#L211-L249)