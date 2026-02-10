# Noise Budget and Modulus Switching

> **Relevant source files**
> * [native/examples/1_bfv_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp)
> * [native/examples/2_encoders.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp)
> * [native/examples/3_levels.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp)
> * [native/examples/examples.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp)
> * [native/examples/examples.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.h)
> * [native/src/seal/context.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.cpp)
> * [native/src/seal/context.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h)
> * [native/src/seal/evaluator.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp)
> * [native/src/seal/evaluator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h)
> * [native/src/seal/util/iterator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/iterator.h)

## Purpose and Scope

This page explains noise accumulation during homomorphic operations and the techniques used to manage it. We cover noise budget tracking in BFV/BGV schemes, modulus switching for noise management, rescaling in the CKKS scheme, and strategies for maximizing computational depth.

For information about setting up encryption parameters and the modulus chain structure, see [Encryption Parameters and SEALContext](/pfsongzw/SEAL/3.1-encryption-parameters-and-sealcontext). For details on specific homomorphic operations, see [Evaluator - Homomorphic Operations](/pfsongzw/SEAL/4.3-evaluator-homomorphic-operations). For scheme-specific details, see [Homomorphic Encryption Schemes](/pfsongzw/SEAL/3.2-homomorphic-encryption-schemes).

---

## Noise Budget: The Computational Fuel

In homomorphic encryption, each ciphertext contains inherent **noise** that ensures security. The **noise budget** measures how much noise a ciphertext can tolerate before decryption fails, measured in bits. When the noise budget reaches zero, the ciphertext becomes undecryptable.

### Initial Noise Budget

A freshly encrypted ciphertext's noise budget is determined by the encryption parameters:

```
Initial Noise Budget ≈ log₂(coeff_modulus / plain_modulus) bits
```

For BFV/BGV schemes, typical fresh ciphertexts have 50-60 bits of noise budget with standard parameters.

**Sources:** [native/examples/1_bfv_basics.cpp L238-L241](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L238-L241)

 [native/examples/1_bfv_basics.cpp L110-L116](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L110-L116)

### Tracking Noise Budget

The `Decryptor` class provides the `invariant_noise_budget()` method to inspect remaining noise budget:

```
// Check remaining noise budget
int noise_bits = decryptor.invariant_noise_budget(encrypted);
```

**Sources:** [native/src/seal/decryptor.h L145-L156](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.h#L145-L156)

 [native/examples/1_bfv_basics.cpp

240](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L240-L240)

---

## Noise Accumulation During Operations

Different homomorphic operations consume noise budget at vastly different rates.

### Noise Consumption by Operation Type

| Operation | Noise Cost | Ciphertext Size Change |
| --- | --- | --- |
| `add` / `sub` | ~1-2 bits | No change |
| `add_plain` / `sub_plain` | Negligible | No change |
| `multiply_plain` | ~log₂(plain_modulus) bits | No change |
| `multiply` | ~log₂(plain_modulus) + overhead | Size M + N - 1 |
| `square` | ~log₂(plain_modulus) + overhead | Size N → 2N - 1 |
| `relinearize` | Moderate | Size 3 → 2 |

**Sources:** [native/examples/1_bfv_basics.cpp L28-L41](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L28-L41)

 [native/src/seal/evaluator.cpp L155-L240](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L155-L240)

### Multiplication: The Expensive Operation

Homomorphic multiplication is the primary consumer of noise budget. After multiplication, the ciphertext size grows:

```
evaluator.multiply(encrypted1, encrypted2, result);
// If encrypted1.size() = 2 and encrypted2.size() = 2
// Then result.size() = 3
```

**Relinearization** reduces the size back to 2, which is critical for performance:

```
evaluator.relinearize_inplace(result, relin_keys);
// result.size() is now 2 again
```

**Sources:** [native/examples/1_bfv_basics.cpp L278-L286](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L278-L286)

 [native/examples/1_bfv_basics.cpp L337-L343](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L337-L343)

 [native/src/seal/evaluator.cpp L214-L247](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L214-L247)

### Example: Noise Consumption Pattern

```mermaid
flowchart TD

Fresh["Fresh Ciphertext~54 bits noise budgetsize = 2"]
AfterSquare["After Square~32 bits noise budgetsize = 3"]
AfterRelin["After Relinearize~30 bits noise budgetsize = 2"]
AfterSquare2["After Second Square~8 bits noise budgetsize = 3"]
AfterRelin2["After Second Relinearize~6 bits noise budgetsize = 2"]

    Fresh --> AfterSquare
    AfterSquare --> AfterRelin
    AfterRelin --> AfterSquare2
    AfterSquare2 --> AfterRelin2
```

**Sources:** [native/examples/1_bfv_basics.cpp L270-L310](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L270-L310)

 [native/examples/1_bfv_basics.cpp L362-L388](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L362-L388)

---

## The Modulus Switching Chain

When a `SEALContext` is created, SEAL automatically constructs a **modulus switching chain** by progressively removing primes from the coefficient modulus.

### Chain Structure

```mermaid
flowchart TD

L4["Level 4: Key Levelcoeff_modulus = {q₀, q₁, q₂, q₃, q_special}Total: 210 bitsUsed for: SecretKey, PublicKey, RelinKeys"]
L3["Level 3: First Data Levelcoeff_modulus = {q₀, q₁, q₂, q₃}Total: 160 bitsUsed for: Fresh ciphertexts"]
L2["Level 2coeff_modulus = {q₀, q₁, q₂}Total: 110 bits"]
L1["Level 1coeff_modulus = {q₀, q₁}Total: 80 bits"]
L0["Level 0: Lowest Levelcoeff_modulus = {q₀}Total: 50 bits"]

    L4 --> L3
    L3 --> L2
    L2 --> L1
    L1 --> L0
```

### Accessing Chain Elements

```
// Access different levels
auto key_context = context.key_context_data();      // Level 4
auto first_context = context.first_context_data();  // Level 3
auto last_context = context.last_context_data();    // Level 0

// Navigate the chain
auto next_level = first_context->next_context_data();
auto prev_level = next_level->prev_context_data();

// Check chain position
size_t chain_index = context_data->chain_index();
```

**Sources:** [native/src/seal/context.h L409-L436](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h#L409-L436)

 [native/examples/3_levels.cpp L96-L161](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp#L96-L161)

 [native/src/seal/context.cpp L422-L453](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.cpp#L422-L453)

### Parameter Identifiers

Each level has a unique `parms_id`:

```
// Every SEAL object tracks its parameter level
parms_id_type encrypted_parms_id = encrypted.parms_id();
parms_id_type key_parms_id = context.key_parms_id();
parms_id_type first_parms_id = context.first_parms_id();
```

**Sources:** [native/examples/3_levels.cpp L18-L43](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp#L18-L43)

 [native/src/seal/context.h L278-L283](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h#L278-L283)

---

## Modulus Switching (BFV/BGV)

Modulus switching transitions a ciphertext to a lower level in the chain, reducing its computational cost without significantly affecting the noise budget.

### The Key Insight

After sufficient computation, a ciphertext's noise budget naturally decreases. At that point, the full coefficient modulus is no longer necessary to maintain security. Modulus switching removes the last prime, reducing:

* Ciphertext size
* Computation cost for subsequent operations
* Communication bandwidth

**Critically:** Modulus switching does **not** harm the noise budget if done at the right time.

### Modulus Switching Operations

```mermaid
flowchart TD

subgraph Evaluator_Methods ["Evaluator Methods"]
end

MSN["mod_switch_to_next()Switch to next lower level"]
MST["mod_switch_to(parms_id)Switch to specific level"]
MSIN["mod_switch_to_next_inplace()In-place variant"]
MSTI["mod_switch_to_inplace(parms_id)In-place variant"]
Encrypted["Ciphertextat Level 3"]
Result1["Ciphertextat Level 2"]
Encrypted2["Ciphertextat Level 3"]
Result2["Ciphertextat Level 0"]

    Encrypted --> MSN
    MSN --> Result1
    Encrypted2 --> MST
    MST --> Result2
```

**Sources:** [native/src/seal/evaluator.h L334-L415](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L334-L415)

 [native/src/seal/evaluator.cpp L1173-L1292](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L1173-L1292)

### Example: Optimal Modulus Switching Timing

```
// Encrypt at highest data level
encryptor.encrypt(plain, encrypted);
cout << "Noise budget: " << decryptor.invariant_noise_budget(encrypted) 
     << " bits" << endl;  // ~54 bits

// Compute 4th power
evaluator.square_inplace(encrypted);
evaluator.relinearize_inplace(encrypted, relin_keys);
cout << "Noise budget: " << decryptor.invariant_noise_budget(encrypted) 
     << " bits" << endl;  // ~32 bits

evaluator.square_inplace(encrypted);
evaluator.relinearize_inplace(encrypted, relin_keys);
cout << "Noise budget: " << decryptor.invariant_noise_budget(encrypted) 
     << " bits" << endl;  // ~8 bits

// NOW is the ideal time to switch - noise budget utilized but not exhausted
evaluator.mod_switch_to_next_inplace(encrypted);
cout << "Noise budget: " << decryptor.invariant_noise_budget(encrypted) 
     << " bits" << endl;  // Still ~8 bits (no significant loss!)
```

**Sources:** [native/examples/3_levels.cpp L245-L281](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp#L245-L281)

 [native/examples/1_bfv_basics.cpp L361-L401](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L361-L401)

### When NOT to Modulus Switch

```
// BAD: Switching too early wastes the modulus chain
encryptor.encrypt(plain, encrypted);
evaluator.mod_switch_to_next_inplace(encrypted);  // Premature!
// Subsequent operations would have been cheaper at higher level

// BAD: Switching when noise budget is already low
// (no computational benefit, potential noise budget loss)
```

**Sources:** [native/examples/3_levels.cpp L220-L242](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp#L220-L242)

---

## Rescaling (CKKS)

The CKKS scheme uses **rescaling** instead of modulus switching. While similar in mechanics, rescaling serves a fundamentally different purpose: managing the **scale** of approximate arithmetic.

### Scale in CKKS

In CKKS, plaintexts and ciphertexts carry a `scale` parameter:

```
// Encode with initial scale
double scale = pow(2.0, 40);
encoder.encode(input_vector, scale, plain);

// After multiplication, scale squares
evaluator.multiply_inplace(encrypted1, encrypted2);
// encrypted1.scale() is now scale²
```

**Sources:** [native/examples/2_encoders.cpp L294-L331](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L294-L331)

 [native/src/seal/evaluator.cpp L569-L708](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L569-L708)

### Rescaling Operation

```mermaid
flowchart TD

subgraph CKKS_Rescaling ["CKKS Rescaling"]
end

Before["CiphertextLevel 3scale = 2⁸⁰"]
After["CiphertextLevel 2scale = 2⁴⁰"]

    Before --> After
```

Rescaling:

1. Divides ciphertext coefficients by the last prime in the current modulus
2. Moves to the next level (removes that prime)
3. Reduces the scale proportionally

```
// After multiplication
cout << "Scale: " << encrypted.scale() << endl;  // 2^80

// Rescale to manage precision
evaluator.rescale_to_next_inplace(encrypted);
cout << "Scale: " << encrypted.scale() << endl;  // 2^40
```

**Sources:** [native/src/seal/evaluator.h L490-L555](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L490-L555)

 [native/src/seal/evaluator.cpp L1294-L1395](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L1294-L1395)

### Rescaling vs Modulus Switching

| Aspect | Modulus Switching (BFV/BGV) | Rescaling (CKKS) |
| --- | --- | --- |
| **Purpose** | Reduce computation cost | Manage scale/precision |
| **When to use** | After noise budget decreases | After every multiplication |
| **Effect on data** | Preserves exact values | Maintains precision |
| **Frequency** | Optional, strategic | Mandatory after multiply |

**Sources:** [native/src/seal/evaluator.cpp L1173-L1292](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L1173-L1292)

 [native/src/seal/evaluator.cpp L1294-L1395](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L1294-L1395)

---

## Managing Computational Depth

The modulus switching chain depth determines the maximum **multiplicative depth** of your computation.

### Depth Calculation

```mermaid
flowchart TD

Setup["Choose Parameterspoly_modulus_degree = Ncoeff_modulus = {q₀, q₁, ..., qₖ}"]
Chain["Modulus Chain LevelsLevel k (key)Level k-1 (first data)...Level 0 (last)"]
Depth["Available Depth= k - 1 levels(excluding key level)"]
Mult["Multiplication BudgetDepends on:- Initial noise budget- plain_modulus- When to switch/rescale"]

    Setup --> Chain
    Chain --> Depth
    Depth --> Mult
```

### Parameter Selection Strategy

```
// For BFV with multiplicative depth 5:
size_t poly_modulus_degree = 8192;

// Need 5 data levels + 1 key level = 6 primes
// Choose sizes: special prime (large), then decreasing
vector<int> bit_sizes = {60, 40, 40, 40, 40, 40};  // 6 primes
parms.set_coeff_modulus(CoeffModulus::Create(poly_modulus_degree, bit_sizes));

// This gives:
// - Level 5 (key): all 6 primes
// - Level 4 (data): 5 primes
// - Level 3 (data): 4 primes
// - Level 2 (data): 3 primes
// - Level 1 (data): 2 primes
// - Level 0 (data): 1 prime
```

**Sources:** [native/examples/3_levels.cpp L45-L84](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp#L45-L84)

 [native/src/seal/context.cpp L422-L453](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.cpp#L422-L453)

### Depth Management Example

```
// Track depth usage
auto context_data = context.first_context_data();

// Multiplication 1
evaluator.multiply_inplace(encrypted, encrypted2);
evaluator.relinearize_inplace(encrypted, relin_keys);
// Still at Level 3

// Multiplication 2
evaluator.multiply_inplace(encrypted, encrypted3);
evaluator.relinearize_inplace(encrypted, relin_keys);
// Still at Level 3, but noise budget lower

// Switch to next level when beneficial
evaluator.mod_switch_to_next_inplace(encrypted);
// Now at Level 2

// Multiplication 3 (cheaper at Level 2)
evaluator.multiply_inplace(encrypted, encrypted4);
evaluator.relinearize_inplace(encrypted, relin_keys);

// Continue pattern...
```

**Sources:** [native/examples/3_levels.cpp L200-L219](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp#L200-L219)

 [native/examples/3_levels.cpp L245-L281](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp#L245-L281)

### CKKS Depth Planning

For CKKS, the chain depth must accommodate one rescale per multiplication:

```
// CKKS: Need one level per multiplication
size_t multiplicative_depth = 5;

// Total levels needed = depth + 1 (for final result) + 1 (special/key)
// = 5 + 1 + 1 = 7 primes
vector<int> bit_sizes = {60, 40, 40, 40, 40, 40, 60};  // 7 primes

parms.set_coeff_modulus(CoeffModulus::Create(poly_modulus_degree, bit_sizes));
```

**Sources:** [native/examples/5_ckks_basics.cpp L60-L95](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/5_ckks_basics.cpp#L60-L95)

 [native/examples/2_encoders.cpp L224-L229](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L224-L229)

---

## Code Entity Map

### Key Classes and Methods

```mermaid
flowchart TD

subgraph Ciphertext_State ["Ciphertext State"]
end

subgraph Level_Switching ["Level Switching"]
end

subgraph Noise_Budget_Management ["Noise Budget Management"]
end

subgraph Modulus_Chain ["Modulus Chain"]
end

SEALContext["SEALContextkey_context_data()first_context_data()last_context_data()"]
ContextData["SEALContext::ContextDatachain_index()parms_id()next_context_data()prev_context_data()"]
Decryptor["Decryptorinvariant_noise_budget()"]
Evaluator["Evaluator"]
ModSwitch["mod_switch_to_next()mod_switch_to()mod_switch_to_next_inplace()mod_switch_to_inplace()"]
Rescale["rescale_to_next()rescale_to()rescale_to_next_inplace()rescale_to_inplace()"]
Ciphertext["Ciphertextparms_id()scale()size()"]

    Evaluator --> ModSwitch
    Evaluator --> Rescale
    Decryptor --> Ciphertext
    ModSwitch --> Ciphertext
    Rescale --> Ciphertext
    SEALContext --> ContextData
```

**Sources:** [native/src/seal/decryptor.h L145-L156](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.h#L145-L156)

 [native/src/seal/context.h L250-L481](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h#L250-L481)

 [native/src/seal/evaluator.h L334-L555](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.h#L334-L555)

 [native/src/seal/ciphertext.h L1-L500](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h#L1-L500)

### Example File Map

| Example File | Demonstrates |
| --- | --- |
| `1_bfv_basics.cpp` | Noise budget tracking, relinearization strategy |
| `3_levels.cpp` | Modulus chain structure, strategic modulus switching |
| `5_ckks_basics.cpp` | Rescaling after multiplication, scale management |
| `2_encoders.cpp` | Scale in CKKS encoding |

**Sources:** [native/examples/1_bfv_basics.cpp L1-L435](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L1-L435)

 [native/examples/3_levels.cpp L1-L331](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp#L1-L331)

 [native/examples/5_ckks_basics.cpp L1-L400](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/5_ckks_basics.cpp#L1-L400)

 [native/examples/2_encoders.cpp L1-L358](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L1-L358)

---

## Summary

Noise budget management is fundamental to successful homomorphic computation:

1. **Track noise budget** using `Decryptor::invariant_noise_budget()`
2. **Minimize multiplicative depth** by optimizing computation structure
3. **Relinearize after multiplication** to keep ciphertext size = 2
4. **For BFV/BGV:** Use modulus switching strategically after noise budget decreases
5. **For CKKS:** Rescale after every multiplication to manage scale
6. **Plan chain depth** based on required multiplicative depth during parameter selection

**Sources:** [native/src/seal/evaluator.cpp L1-L2500](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/evaluator.cpp#L1-L2500)

 [native/src/seal/context.cpp L135-L524](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.cpp#L135-L524)

 [native/examples/1_bfv_basics.cpp L1-L435](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L1-L435)

 [native/examples/3_levels.cpp L1-L331](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp#L1-L331)