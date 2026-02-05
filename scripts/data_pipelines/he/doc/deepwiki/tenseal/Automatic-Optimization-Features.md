# Automatic Optimization Features

> **Relevant source files**
> * [Tutorial 0 - Getting Started.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb)
> * [Tutorial 2 - Working with Approximate Numbers.ipynb](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb)

## Purpose and Scope

This page documents TenSEAL's automatic optimization features that manage ciphertext size, noise growth, and modulus levels during homomorphic encryption operations. These features simplify development by automatically applying cryptographic maintenance operations that would otherwise require manual intervention.

For information about manually selecting HE parameters that affect these features, see [Understanding HE Parameters](/pfsongzw/TenSEAL/5.1-understanding-he-parameters). For general operation usage, see [Basic Operations](/pfsongzw/TenSEAL/4.2-basic-operations) and [Advanced Operations](/pfsongzw/TenSEAL/4.3-advanced-operations).

---

## Overview

TenSEAL provides four automatic optimization features controlled through the `TenSEALContext`:

| Feature | Purpose | Applies To | Default State |
| --- | --- | --- | --- |
| `auto_relin` | Reduces ciphertext size after multiplication | BFV, CKKS | Enabled |
| `auto_rescale` | Manages noise and scaling factors after multiplication | CKKS only | Enabled |
| `auto_mod_switch` | Aligns modulus levels between operands | BFV, CKKS | Enabled |
| `global_scale` | Provides default scaling factor for CKKS operations | CKKS only | Not set (must be configured) |

These features are enabled by default to provide a simplified development experience where cryptographic details are managed transparently.

**Sources:** [Tutorial 0 - Getting Started.ipynb

332-366](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L332-L366)

---

## Automatic Optimization Flow

```mermaid
flowchart TD

subgraph Automatic_Optimizations ["Automatic Optimizations"]
end

subgraph Encrypted_Operation_Lifecycle ["Encrypted Operation Lifecycle"]
end

INPUT["Encrypted Input(CKKSVector/BFVVector)"]
OP["Homomorphic Operation(addition, multiplication, etc.)"]
RESULT["Raw Result(potentially degraded)"]
CHECK_MUL["Is operationmultiplication?"]
RELIN["auto_relin:Relinearization(size: K+1 → 2)"]
RESCALE["auto_rescale:Rescaling(noise management)"]
MOD_SWITCH["auto_mod_switch:Modulus Switching(level alignment)"]
OUTPUT["Optimized Output(ready for next operation)"]
CTX["TenSEALContext- auto_relin flag- auto_rescale flag- auto_mod_switch flag- global_scale value"]

    INPUT --> OP
    OP --> RESULT
    RELIN --> RESCALE
    CTX --> RELIN
    CTX --> RESCALE
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

332-366](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L332-L366)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

125-142](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L125-L142)

---

## Automatic Relinearization

### Purpose

Relinearization reduces ciphertext size after multiplication operations. Without relinearization, multiplying ciphertexts of sizes K and L produces a ciphertext of size K+L-1, which slows subsequent operations and increases noise growth.

### Behavior

When `auto_relin` is enabled:

* Triggered automatically after every **ciphertext-to-ciphertext multiplication**
* Reduces ciphertext size from K+1 back to 2
* Requires **relinearization keys** to be present in the context
* Does **not** apply to ciphertext-to-plaintext multiplication (no size growth occurs)

```mermaid
flowchart TD

subgraph With_auto_relin_Enabled ["With auto_relin Enabled"]
end

subgraph Without_Relinearization ["Without Relinearization"]
end

CT1["Ciphertext A(size 2)"]
MUL1["Multiplication"]
CT2["Ciphertext B(size 2)"]
RESULT1["Result(size 3)"]
CT3["Ciphertext C(size 2)"]
CT4["Ciphertext D(size 2)"]
MUL2["Multiplication"]
RAW["Raw Result(size 3)"]
RELIN_OP["Relinearization"]
RESULT2["Result(size 2)"]
KEYS["Context must haverelinearization keys"]

    CT3 --> MUL2
    CT4 --> MUL2
    MUL2 --> RAW
    CT1 --> MUL1
    CT2 --> MUL1
    MUL1 --> RESULT1
```

### Configuration

Relinearization keys are generated automatically when creating a context. The `auto_relin` flag controls whether relinearization is applied automatically:

```
# Check status
context.auto_relin  # True by default

# Disable for manual control
context.auto_relin = False

# Manual relinearization (when disabled)
encrypted_result = encrypted_a * encrypted_b
encrypted_result.relinearize()
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

332-356](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L332-L356)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

108-132](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L108-L132)

---

## Automatic Rescaling

### Purpose

Rescaling manages approximation error in CKKS operations. Without rescaling, error grows **exponentially** with each multiplication. Rescaling converts exponential error growth to **linear** growth, enabling deeper computation circuits.

### Mechanism

When `auto_rescale` is enabled:

* Triggered after every **encrypted or plain multiplication** in CKKS
* Switches modulus down from q₁...qₖ to q₁...qₖ₋₁
* Scales the message down accordingly
* **Consumes one prime** from the coefficient modulus chain

```mermaid
flowchart TD

subgraph CKKS_Multiplication_Flow ["CKKS Multiplication Flow"]
end

MULT["Encrypted Multiplicationct1 * ct2"]
RELIN["Relinearization(if auto_relin enabled)"]
RESCALE["Rescaling Operation"]
STATE1["State Before:- Modulus: q₁ × q₂ × q₃ × q₄- Scale: Δ²- Error: ε₁ × ε₂"]
STATE2["State After:- Modulus: q₁ × q₂ × q₃- Scale: Δ- Error: (ε₁ × ε₂) / q₄"]
PRIMES["Coefficient Modulus ChainEach rescale consumes one prime"]
DEPTH["Multiplicative Depth Limit= Number of primes - 2"]

    MULT --> RELIN
    RELIN --> RESCALE
    MULT --> STATE1
    RESCALE --> STATE2
    RESCALE --> PRIMES
    PRIMES --> DEPTH
```

### Error Growth Comparison

| Scenario | Error After N Multiplications |
| --- | --- |
| Without rescaling | ε^(2^N) (exponential) |
| With rescaling | ε^N (linear) |

### Configuration

Rescaling is controlled by the `auto_rescale` flag. It only applies to CKKS scheme operations:

```
# CKKS context with rescaling enabled (default)
context = ts.context(ts.SCHEME_TYPE.CKKS, poly_modulus_degree=8192, 
                     coeff_mod_bit_sizes=[40, 21, 21, 21, 40])
context.auto_rescale  # True by default

# Each multiplication consumes one prime
result = enc_a * enc_b  # Automatically rescales, consumes one prime
result = result * enc_c  # Automatically rescales, consumes another prime
```

**Sources:** [Tutorial 2 - Working with Approximate Numbers.ipynb

133-142](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L133-L142)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

384-400](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L384-L400)

---

## Automatic Modulus Switching

### Purpose

Modulus switching aligns operands to the same modulus level before operations. When operands are at different levels in the coefficient modulus chain, operations would fail or produce incorrect results.

### When It Applies

The `auto_mod_switch` feature:

* Aligns modulus levels between ciphertext operands
* Switches down to the **lower** level of the two operands
* Applies before addition, subtraction, and multiplication
* Works with both BFV and CKKS schemes

```mermaid
flowchart TD

subgraph auto_mod_switch_Disabled ["auto_mod_switch Disabled"]
end

subgraph auto_mod_switch_Enabled ["auto_mod_switch Enabled"]
end

subgraph Mismatched_Modulus_Levels ["Mismatched Modulus Levels"]
end

CT_A["Ciphertext ALevel: 3Modulus: q₁×q₂×q₃"]
CT_B["Ciphertext BLevel: 1Modulus: q₁"]
OP["Operation Request(A + B or A * B)"]
SWITCH["Modulus SwitchA to Level 1"]
CT_A_NEW["Ciphertext A'Level: 1Modulus: q₁"]
OPERATION["Perform OperationA' ⊕ B"]
RESULT["Result at Level 1"]
ERROR["Error:Modulus mismatch"]

    OP --> SWITCH
    OPERATION --> RESULT
    OP --> ERROR
```

### Typical Scenario

This feature is particularly important when mixing operations:

```
# After different numbers of multiplications
result1 = enc_a * enc_b * enc_c  # Level: 2 (consumed 2 primes)
result2 = enc_d * enc_e           # Level: 1 (consumed 1 prime)

# Without auto_mod_switch: would fail
# With auto_mod_switch: result1 switched to level 1, then added
final = result1 + result2  # Automatically aligns levels
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

332-356](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L332-L356)

---

## Global Scale

### Purpose

The `global_scale` attribute provides a default scaling factor for CKKS operations when not explicitly specified. Since most CKKS computations use a consistent scale throughout, setting it globally eliminates repetitive parameter passing.

### Role in CKKS

The scaling factor Δ (delta) controls:

* **Encoding precision**: How many bits represent the fractional part
* **Noise budget**: Higher scale consumes more coefficient modulus bits
* **Decryption accuracy**: Affects final approximation error

```mermaid
flowchart TD

subgraph With_global_scale ["With global_scale"]
end

subgraph Without_global_scale ["Without global_scale"]
end

CTX["context.global_scale = 2**40"]
ENC4["ts.ckks_vector(ctx, data)"]
ENC5["ts.ckks_tensor(ctx, data)"]
ENC6["ts.im2col_encoding(ctx, data, ...)"]
ENC1["ts.ckks_vector(ctx, data,scale=2**40)"]
SCALE1["scale=2**40"]
ENC2["ts.ckks_tensor(ctx, data,scale=2**40)"]
SCALE2["scale=2**40"]
ENC3["ts.im2col_encoding(ctx, data,..., scale=2**40)"]
SCALE3["scale=2**40"]

    CTX --> ENC4
    CTX --> ENC5
    CTX --> ENC6
    ENC1 --> SCALE1
    ENC2 --> SCALE2
    ENC3 --> SCALE3
```

### Configuration

The `global_scale` must be set explicitly when using CKKS:

```
# Create CKKS context
context = ts.context(ts.SCHEME_TYPE.CKKS, 8192, coeff_mod_bit_sizes=[60, 40, 40, 60])

# Set global scale (common values: 2^20, 2^21, 2^26, 2^40)
context.global_scale = 2 ** 40  # High precision
# OR
context.global_scale = pow(2, 40)

# Now encryption operations use this scale by default
enc_vector = ts.ckks_vector(context, [1.0, 2.0, 3.0])  # Uses 2^40
```

### Scale Selection Guidelines

| Scale Value | Precision | Use Case | Notes |
| --- | --- | --- | --- |
| 2²⁰ | Moderate | Simple evaluation, shallow circuits | Lower noise growth |
| 2²¹ | Good | Logistic regression training | Balanced precision/performance |
| 2²⁶ | High | CNN inference | Deep circuits with many multiplications |
| 2⁴⁰ | Very High | Complex approximations | Requires larger coefficient modulus |

**Sources:** [Tutorial 0 - Getting Started.ipynb

362-391](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L362-L391)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

174-210](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L174-L210)

---

## Configuration and Control

### Checking Current Settings

All automatic features can be queried from the `TenSEALContext`:

```
import tenseal as ts

context = ts.context(ts.SCHEME_TYPE.CKKS, 8192, coeff_mod_bit_sizes=[60, 40, 40, 60])

# Check automatic feature status
print("auto_relin:", context.auto_relin)        # True
print("auto_rescale:", context.auto_rescale)    # True
print("auto_mod_switch:", context.auto_mod_switch)  # True

# Check global scale (raises ValueError if not set)
try:
    print("global_scale:", context.global_scale)
except ValueError:
    print("global_scale not defined")
```

### Enabling/Disabling Features

Features can be toggled at any time:

```
# Disable automatic relinearization
context.auto_relin = False

# Disable automatic rescaling
context.auto_rescale = False

# Disable automatic modulus switching
context.auto_mod_switch = False

# Re-enable later
context.auto_relin = True
```

### Use Cases for Disabling

Experienced users may disable automatic features for:

1. **Performance optimization**: Batching multiple operations before relinearization
2. **Explicit control**: Custom optimization strategies for specific computation patterns
3. **Debugging**: Understanding exact state at each operation step
4. **Research**: Experimenting with alternative HE protocols

**Sources:** [Tutorial 0 - Getting Started.ipynb

332-366](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L332-L366)

---

## Impact on Operations

### Operation-Specific Behavior

The following table shows which automatic features apply to each operation type:

| Operation | auto_relin | auto_rescale | auto_mod_switch | Notes |
| --- | --- | --- | --- | --- |
| `enc + enc` | No | No | Yes | Aligns levels before addition |
| `enc + plain` | No | No | Yes | Aligns if necessary |
| `enc - enc` | No | No | Yes | Aligns levels before subtraction |
| `enc - plain` | No | No | Yes | Aligns if necessary |
| `enc * enc` | Yes | Yes (CKKS) | Yes | All features may apply |
| `enc * plain` | No | Yes (CKKS) | Yes | No relinearization needed |
| `enc ** n` | Yes | Yes (CKKS) | N/A | Multiple multiplications |
| `polyval` | Yes | Yes (CKKS) | Yes | Contains multiplications |
| `matmul` | Yes | Yes (CKKS) | Yes | Contains multiplications |
| `conv2d_im2col` | Yes | Yes (CKKS) | Yes | Contains multiplications |

### Performance Implications

```mermaid
flowchart TD

subgraph CiphertexttoPlaintext_Multiplication ["Ciphertext-to-Plaintext Multiplication"]
end

subgraph CiphertexttoCiphertext_Multiplication ["Ciphertext-to-Ciphertext Multiplication"]
end

C2C_INPUT["Input Size: 2 + 2"]
C2C_MUL["Multiplication(expensive)"]
C2C_RAW["Raw Result Size: 3"]
C2C_RELIN["Relinearization(expensive if auto_relin)"]
C2C_RESCALE["Rescaling(moderate cost)"]
C2C_OUTPUT["Output Size: 2"]
C2C_COST["Total Cost: HIGH"]
C2P_INPUT["Input Size: 2 + plain"]
C2P_MUL["Multiplication(moderate)"]
C2P_RESCALE["Rescaling only(no relinearization)"]
C2P_OUTPUT["Output Size: 2"]
C2P_COST["Total Cost: MODERATE"]
NOTE["Prefer plaintext operationswhen data is not sensitive"]
```

### Multiplicative Depth Tracking

With `auto_rescale` enabled, each multiplication consumes one prime:

```
# Context with 4 primes: [60, 40, 40, 60]
# Usable depth = 2 (middle primes: 40, 40)
context = ts.context(ts.SCHEME_TYPE.CKKS, 8192, 
                     coeff_mod_bit_sizes=[60, 40, 40, 60])
context.global_scale = 2 ** 40

enc_x = ts.ckks_vector(context, [1, 2, 3])

# Depth 1: First multiplication
result = enc_x * enc_x  # Consumes first 40-bit prime

# Depth 2: Second multiplication
result = result * enc_x  # Consumes second 40-bit prime

# Depth 3: Would fail - no more primes
# result = result * enc_x  # Error: insufficient modulus chain
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

296-325](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L296-L325)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

133-142](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L133-L142)

---

## Complete Example

The following example demonstrates all automatic features working together:

```
import tenseal as ts

# 1. Create context with automatic features enabled
context = ts.context(
    ts.SCHEME_TYPE.CKKS,
    poly_modulus_degree=8192,
    coeff_mod_bit_sizes=[60, 40, 40, 40, 60]  # Depth = 3
)
context.global_scale = 2 ** 40
context.generate_galois_keys()

# 2. Verify automatic features are enabled
assert context.auto_relin == True
assert context.auto_rescale == True
assert context.auto_mod_switch == True

# 3. Create encrypted data
enc_a = ts.ckks_vector(context, [1.5, 2.5, 3.5])  # Uses global_scale
enc_b = ts.ckks_vector(context, [0.5, 1.5, 2.5])
plain_c = [2.0, 2.0, 2.0]

# 4. Perform operations - automatic optimizations apply
result = enc_a * enc_b  # auto_relin + auto_rescale applied (depth 1)
result = result + enc_a  # auto_mod_switch aligns levels
result = result * plain_c  # auto_rescale only (no relinearization needed)
result = result ** 2  # auto_relin + auto_rescale applied (depth 3)

# 5. Decrypt final result
output = result.decrypt()
print("Result:", output)
```

**Sources:** [Tutorial 0 - Getting Started.ipynb

79-391](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 0 - Getting Started.ipynb#L79-L391)

 [Tutorial 2 - Working with Approximate Numbers.ipynb

198-210](https://github.com/pfsongzw/TenSEAL/blob/90faf603/Tutorial 2 - Working with Approximate Numbers.ipynb#L198-L210)