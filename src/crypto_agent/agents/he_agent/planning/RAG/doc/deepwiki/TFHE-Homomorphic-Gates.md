# TFHE Homomorphic Gates

> **Relevant source files**
> * [algorithms/tfhe/boot_gates.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py)
> * [algorithms/tfhe/lwe.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe.py)
> * [algorithms/tfhe/lwe_bootstrapping.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe_bootstrapping.py)

## Purpose and Scope

This page documents the homomorphic boolean logic gates implemented in the TFHE cryptosystem, which enable arbitrary boolean circuit evaluation on encrypted data. These gates operate on encrypted boolean values represented as `LWESampleArray` instances and produce encrypted boolean results without requiring decryption.

For information about the underlying LWE encryption primitives used by these gates, see [TFHE LWE Primitives](/pfsongzw/py-he/4.2-tfhe-lwe-primitives). For details on the bootstrapping procedure that refreshes noise in gate outputs, see [TFHE Bootstrapping](/pfsongzw/py-he/4.3-tfhe-bootstrapping). For key generation and basic encryption/decryption operations, see [TFHE Key Management and Parameters](/pfsongzw/py-he/4.1-tfhe-key-management-and-parameters).

**Sources:** [algorithms/tfhe/boot_gates.py L1-L353](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L1-L353)

## Gate Architecture Overview

The TFHE gate library provides 14 boolean logic gates that enable fully homomorphic computation. All gates are implemented as functions in `boot_gates.py` that operate on encrypted data without access to secret keys.

### Gate Classification by Bootstrapping

```mermaid
flowchart TD

NBG1["NOT(result, ca)"]
NEGATE["lwe_negate()"]
NBG2["COPY(result, ca)"]
COPY_OP["lwe_copy()"]
NBG3["CONSTANT(result, vals)"]
TRIVIAL["lwe_noiseless_trivial()"]
BG4["NOR(bk, result, ca, cb)"]
BG5["XOR(bk, result, ca, cb)"]
BG6["XNOR(bk, result, ca, cb)"]
BG7["ANDNY(bk, result, ca, cb)"]
BG8["ANDYN(bk, result, ca, cb)"]
BG9["ORNY(bk, result, ca, cb)"]
BG10["ORYN(bk, result, ca, cb)"]
BG11["MUX(bk, result, a, b, c)"]
BOOT["tfhe_bootstrap_fft()"]
BOOT2["tfhe_bootstrap_wo_ks_fft() + lwe_key_switch()"]
REFRESH["Noise Refresh + Key Switching"]

    BOOT --> REFRESH
    BOOT2 --> REFRESH
subgraph Bootstrapped_Gates_11_gates ["Bootstrapped Gates (11 gates)"]
    BG1
    BG2
    BG3
    BG4
    BG5
    BG6
    BG7
    BG8
    BG9
    BG10
    BG11
    BOOT
    BOOT2
    BG1 --> BOOT
    BG2 --> BOOT
    BG3 --> BOOT
    BG4 --> BOOT
    BG5 --> BOOT
    BG6 --> BOOT
    BG7 --> BOOT
    BG8 --> BOOT
    BG9 --> BOOT
    BG10 --> BOOT
    BG11 --> BOOT2
end

subgraph NonBootstrapped_Gates_3_gates ["Non-Bootstrapped Gates (3 gates)"]
    NBG1
    NEGATE
    NBG2
    COPY_OP
    NBG3
    TRIVIAL
    NBG1 --> NEGATE
    NBG3 --> TRIVIAL
end
```

**Sources:** [algorithms/tfhe/boot_gates.py L22-L353](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L22-L353)

### Gate Function Signature Pattern

All gate functions follow consistent signature patterns:

| Gate Type | Signature Pattern | Key Parameter |
| --- | --- | --- |
| Binary Bootstrapped | `(bk: TFHECloudKey, result: LWESampleArray, ca: LWESampleArray, cb: LWESampleArray) -> None` | Requires cloud key for bootstrapping |
| Unary Bootstrapped | Not present in this implementation | N/A |
| Unary Non-Bootstrapped | `(result: LWESampleArray, ca: LWESampleArray) -> None` | No cloud key needed |
| Constant Generation | `(result: LWESampleArray, vals: bool \| NDArray[numpy.int32]) -> None` | No cloud key needed |
| Ternary Bootstrapped | `(bk: TFHECloudKey, result: LWESampleArray, a: LWESampleArray, b: LWESampleArray, c: LWESampleArray) -> None` | MUX gate only |

**Sources:** [algorithms/tfhe/boot_gates.py L22-L353](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L22-L353)

## Message Space and Encoding

All gates operate on encrypted boolean values using a specific encoding in the Torus32 space:

### Encoding Scheme

```mermaid
flowchart TD

TRUE["Boolean True"]
ENC_TRUE["Torus32 value: +1/8"]
FALSE["Boolean False"]
ENC_FALSE["Torus32 value: -1/8"]
LWE["LWESampleArraymessage space: [-1/8, 1/8]noise variance: < 1/16"]
GATE["Gate Operation"]
BOOT["tfhe_bootstrap_fft()"]
LWE_OUT["LWESampleArray (refreshed)message space: [-1/8, 1/8]noise variance: < 1/16"]

    LWE --> GATE
    GATE --> BOOT
    BOOT --> LWE
```

The encoding is created using `mod_switch_to_torus32(1, 8)` which produces the Torus32 value `±2^29` (approximately ±1/8 in the modular arithmetic space).

**Sources:** [algorithms/tfhe/boot_gates.py L31-L82](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L31-L82)

 [algorithms/tfhe/numeric_functions.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py)

### Noise Management

* **Input noise requirement**: Each input `LWESampleArray` must have noise variance < 1/16
* **Output noise guarantee**: Bootstrapped gates output samples with refreshed noise < 1/16
* **Non-bootstrapped gates**: Preserve or linearly combine input noise without refreshing

**Sources:** [algorithms/tfhe/boot_gates.py L27-L78](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L27-L78)

## Gate Implementation Patterns

All gate implementations follow a common pattern consisting of three phases:

### Common Implementation Structure

```mermaid
flowchart TD

INPUT["Input LWESampleArray(s)ca, cb with message space [-1/8, 1/8]"]
PHASE1["Phase 1: Linear Combination"]
CREATE["Create temp_result = LWESampleArray(in_out_params, result.shape)"]
TRIVIAL["lwe_noiseless_trivial(temp_result, gate_constant)"]
COMBINE["Apply lwe_add_to/lwe_sub_toor lwe_add_mul_to/lwe_sub_mul_to"]
PHASE2["Phase 2: Bootstrapping"]
BOOT["tfhe_bootstrap_fft(result, bk.bk_fft, mu, temp_result)"]
OUTPUT["Output LWESampleArrayresult with refreshed noise < 1/16"]

    INPUT --> PHASE1
    PHASE1 --> CREATE
    CREATE --> TRIVIAL
    TRIVIAL --> COMBINE
    COMBINE --> PHASE2
    PHASE2 --> BOOT
    BOOT --> OUTPUT
```

**Sources:** [algorithms/tfhe/boot_gates.py L34-L94](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L34-L94)

### Phase 1: Linear Combination

Each gate constructs an intermediate LWE sample by:

1. Creating a noiseless trivial encryption of a gate-specific constant
2. Adding or subtracting the input samples (potentially scaled)

The linear combination ensures that the phase of the result encodes the correct boolean function.

### Phase 2: Bootstrapping

The `tfhe_bootstrap_fft` function:

* Evaluates whether the phase is positive or negative
* Returns `mu` (+1/8) if phase > 0, `-mu` (-1/8) if phase < 0
* Refreshes noise to keep it below the 1/16 threshold

**Sources:** [algorithms/tfhe/boot_gates.py L44-L94](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L44-L94)

 [algorithms/tfhe/lwe_bootstrapping.py L244-L260](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe_bootstrapping.py#L244-L260)

## Basic Logic Gates

### NAND Gate

```
def NAND(bk: TFHECloudKey, result: LWESampleArray, 
         ca: LWESampleArray, cb: LWESampleArray) -> None
```

**Truth Table:**

| ca | cb | result |
| --- | --- | --- |
| 0 | 0 | 1 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 0 |

**Implementation:** Computes `(0, 1/8) - ca - cb`, then bootstraps with `mu = 1/8`.

**Sources:** [algorithms/tfhe/boot_gates.py L22-L44](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L22-L44)

### AND Gate

```
def AND(bk: TFHECloudKey, result: LWESampleArray, 
        ca: LWESampleArray, cb: LWESampleArray) -> None
```

**Truth Table:**

| ca | cb | result |
| --- | --- | --- |
| 0 | 0 | 0 |
| 0 | 1 | 0 |
| 1 | 0 | 0 |
| 1 | 1 | 1 |

**Implementation:** Computes `(0, -1/8) + ca + cb`, then bootstraps with `mu = 1/8`.

**Sources:** [algorithms/tfhe/boot_gates.py L72-L94](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L72-L94)

### OR Gate

```
def OR(bk: TFHECloudKey, result: LWESampleArray, 
       ca: LWESampleArray, cb: LWESampleArray) -> None
```

**Truth Table:**

| ca | cb | result |
| --- | --- | --- |
| 0 | 0 | 0 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 1 |

**Implementation:** Computes `(0, 1/8) + ca + cb`, then bootstraps with `mu = 1/8`.

**Sources:** [algorithms/tfhe/boot_gates.py L47-L69](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L47-L69)

### NOR Gate

```
def NOR(bk: TFHECloudKey, result: LWESampleArray, 
        ca: LWESampleArray, cb: LWESampleArray) -> None
```

**Truth Table:**

| ca | cb | result |
| --- | --- | --- |
| 0 | 0 | 1 |
| 0 | 1 | 0 |
| 1 | 0 | 0 |
| 1 | 1 | 0 |

**Implementation:** Computes `(0, -1/8) - ca - cb`, then bootstraps with `mu = 1/8`.

**Sources:** [algorithms/tfhe/boot_gates.py L183-L205](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L183-L205)

### XOR Gate

```
def XOR(bk: TFHECloudKey, result: LWESampleArray, 
        ca: LWESampleArray, cb: LWESampleArray) -> None
```

**Truth Table:**

| ca | cb | result |
| --- | --- | --- |
| 0 | 0 | 0 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 0 |

**Implementation:** Computes `(0, 1/4) + 2*ca + 2*cb` using `lwe_add_mul_to`, then bootstraps with `mu = 1/8`.

**Sources:** [algorithms/tfhe/boot_gates.py L97-L119](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L97-L119)

### XNOR Gate

```
def XNOR(bk: TFHECloudKey, result: LWESampleArray, 
         ca: LWESampleArray, cb: LWESampleArray) -> None
```

**Truth Table:**

| ca | cb | result |
| --- | --- | --- |
| 0 | 0 | 1 |
| 0 | 1 | 0 |
| 1 | 0 | 0 |
| 1 | 1 | 1 |

**Implementation:** Computes `(0, -1/4) + 2*(-ca - cb)` using `lwe_sub_mul_to`, then bootstraps with `mu = 1/8`.

**Sources:** [algorithms/tfhe/boot_gates.py L122-L144](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L122-L144)

## Unary Gates

### NOT Gate

```
def NOT(result: LWESampleArray, ca: LWESampleArray) -> None
```

**Operation:** Computes logical negation without bootstrapping by negating the LWE sample.

**Implementation:** Directly calls `lwe_negate(result, ca)` which computes `result.a = -ca.a` and `result.b = -ca.b`.

**Note:** This is the only logical gate that doesn't require bootstrapping because negation preserves the noise characteristics.

**Sources:** [algorithms/tfhe/boot_gates.py L147-L153](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L147-L153)

 [algorithms/tfhe/lwe.py L117-L121](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe.py#L117-L121)

### COPY Gate

```
def COPY(result: LWESampleArray, ca: LWESampleArray) -> None
```

**Operation:** Creates a copy of an encrypted boolean value.

**Implementation:** Calls `lwe_copy(result, ca)` which copies the `a`, `b`, and `current_variances` arrays.

**Use case:** Needed when the same encrypted value must be used multiple times in different branches of a circuit.

**Sources:** [algorithms/tfhe/boot_gates.py L156-L162](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L156-L162)

 [algorithms/tfhe/lwe.py L110-L114](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe.py#L110-L114)

### CONSTANT Gate

```
def CONSTANT(result: LWESampleArray, vals: bool | NDArray[numpy.int32]) -> None
```

**Operation:** Creates noiseless trivial encryptions of constant boolean values.

**Implementation:**

1. Computes `mu = mod_switch_to_torus32(1, 8)`
2. Creates an array of `±mu` values based on input booleans
3. Calls `lwe_noiseless_trivial(result, mus)` to create zero-noise encryptions

**Use case:** Initializing encrypted constants in boolean circuits without requiring encryption operations.

**Sources:** [algorithms/tfhe/boot_gates.py L165-L180](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L165-L180)

## Composite Gates

These gates implement combinations of basic operations with negation, providing convenient shorthand for common patterns.

### Gate Definitions

| Gate | Full Name | Logical Expression | Implementation |
| --- | --- | --- | --- |
| ANDNY | AND-NOT-Y | `NOT(ca) AND cb` | `(0, -1/8) - ca + cb` |
| ANDYN | AND-Y-NOT | `ca AND NOT(cb)` | `(0, -1/8) + ca - cb` |
| ORNY | OR-NOT-Y | `NOT(ca) OR cb` | `(0, 1/8) - ca + cb` |
| ORYN | OR-Y-NOT | `ca OR NOT(cb)` | `(0, 1/8) + ca - cb` |

### ANDNY Gate

```
def ANDNY(bk: TFHECloudKey, result: LWESampleArray, 
          ca: LWESampleArray, cb: LWESampleArray) -> None
```

**Logical function:** `NOT(ca) AND cb`

**Truth Table:**

| ca | cb | result |
| --- | --- | --- |
| 0 | 0 | 0 |
| 0 | 1 | 1 |
| 1 | 0 | 0 |
| 1 | 1 | 0 |

**Sources:** [algorithms/tfhe/boot_gates.py L208-L230](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L208-L230)

### ANDYN Gate

```
def ANDYN(bk: TFHECloudKey, result: LWESampleArray, 
          ca: LWESampleArray, cb: LWESampleArray) -> None
```

**Logical function:** `ca AND NOT(cb)`

**Truth Table:**

| ca | cb | result |
| --- | --- | --- |
| 0 | 0 | 0 |
| 0 | 1 | 0 |
| 1 | 0 | 1 |
| 1 | 1 | 0 |

**Sources:** [algorithms/tfhe/boot_gates.py L233-L255](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L233-L255)

### ORNY Gate

```
def ORNY(bk: TFHECloudKey, result: LWESampleArray, 
         ca: LWESampleArray, cb: LWESampleArray) -> None
```

**Logical function:** `NOT(ca) OR cb`

**Truth Table:**

| ca | cb | result |
| --- | --- | --- |
| 0 | 0 | 1 |
| 0 | 1 | 1 |
| 1 | 0 | 0 |
| 1 | 1 | 1 |

**Sources:** [algorithms/tfhe/boot_gates.py L258-L280](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L258-L280)

### ORYN Gate

```
def ORYN(bk: TFHECloudKey, result: LWESampleArray, 
         ca: LWESampleArray, cb: LWESampleArray) -> None
```

**Logical function:** `ca OR NOT(cb)`

**Truth Table:**

| ca | cb | result |
| --- | --- | --- |
| 0 | 0 | 1 |
| 0 | 1 | 0 |
| 1 | 0 | 1 |
| 1 | 1 | 1 |

**Sources:** [algorithms/tfhe/boot_gates.py L283-L305](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L283-L305)

## Multiplexer Gate

### MUX Gate

```
def MUX(bk: TFHECloudKey, result: LWESampleArray, 
        a: LWESampleArray, b: LWESampleArray, c: LWESampleArray) -> None
```

**Logical function:** `a ? b : c` (equivalent to `(a AND b) OR (NOT(a) AND c)`)

**Truth Table:**

| a | b | c | result |
| --- | --- | --- | --- |
| 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 1 |
| 0 | 1 | 0 | 0 |
| 0 | 1 | 1 | 1 |
| 1 | 0 | 0 | 0 |
| 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 1 |
| 1 | 1 | 1 | 1 |

### MUX Implementation Details

The MUX gate uses a more complex implementation requiring multiple parameter spaces:

```mermaid
flowchart TD

INPUT["Inputs: a (selector), b, c"]
U1_COMP["Compute u1: AND(a, b)(0, -1/8) + a + b"]
U2_COMP["Compute u2: AND(NOT(a), c)(0, -1/8) - a + c"]
U1_BOOT["tfhe_bootstrap_wo_ks_fft(u1, ...)extracted_lwe_params space"]
U2_BOOT["tfhe_bootstrap_wo_ks_fft(u2, ...)extracted_lwe_params space"]
COMBINE["temp_result1 = (0, 1/8) + u1 + u2in extracted_lwe_params space"]
KS["lwe_key_switch(result, bk.bk_fft.ks, temp_result1)Switch to in_out_params space"]
OUTPUT["Output in in_out_params space"]

    COMBINE --> KS
    KS --> OUTPUT
```

The MUX gate uniquely uses:

* `tfhe_bootstrap_wo_ks_fft` instead of `tfhe_bootstrap_fft` for intermediate results
* Three different parameter spaces: `in_out_params`, `extracted_params`, and `tgsw_params.tlwe_params.extracted_lwe_params`
* Explicit key switching at the end via `lwe_key_switch`

**Sources:** [algorithms/tfhe/boot_gates.py L308-L352](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L308-L352)

 [algorithms/tfhe/lwe_bootstrapping.py L209-L260](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe_bootstrapping.py#L209-L260)

## LWE Operations Used by Gates

The gate implementations rely on a set of LWE primitive operations from the `lwe` module:

### LWE Sample Manipulation

```mermaid
flowchart TD

KS["lwe_key_switch(result, ks, sample)Switch parameter spaces"]
NEGATE["lwe_negate(result, sample)result = -sample"]
COPY["lwe_copy(result, sample)result = sample"]
ADD["lwe_add_to(result, sample)result = result + sample"]
SUB["lwe_sub_to(result, sample)result = result - sample"]
ADD_MUL["lwe_add_mul_to(result, p, sample)result = result + p * sample"]
SUB_MUL["lwe_sub_mul_to(result, p, sample)result = result - p * sample"]
TRIVIAL["lwe_noiseless_trivial(result, mus)Creates (0, μ) with no noise"]
subgraph Key_Operations ["Key Operations"]
    KS
    NEGATE
    ADD
    TRIVIAL
end

subgraph Unary_Operations ["Unary Operations"]
    COPY
    SUB
end

subgraph Arithmetic_Operations ["Arithmetic Operations"]
    ADD_MUL
    SUB_MUL
end

subgraph Creation_and_Initialization ["Creation and Initialization"]
end
```

### Operation Details

| Function | Purpose | Noise Behavior |
| --- | --- | --- |
| `lwe_noiseless_trivial` | Create constant encryption | Sets variance to 0 |
| `lwe_add_to` | Add two samples | Variances add: `σ₁² + σ₂²` |
| `lwe_sub_to` | Subtract samples | Variances add: `σ₁² + σ₂²` |
| `lwe_add_mul_to` | Scaled addition | Variance adds: `σ₁² + p²σ₂²` |
| `lwe_sub_mul_to` | Scaled subtraction | Variance adds: `σ₁² + p²σ₂²` |
| `lwe_negate` | Negate sample | Variance unchanged |
| `lwe_copy` | Copy sample | Variance unchanged |
| `lwe_key_switch` | Change parameter space | Adds switching noise |

**Sources:** [algorithms/tfhe/lwe.py L107-L315](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe.py#L107-L315)

 [algorithms/tfhe/boot_gates.py L7-L17](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L7-L17)

## Bootstrapping in Gate Operations

All bootstrapped gates ultimately call `tfhe_bootstrap_fft` which performs:

### Bootstrapping Workflow

```mermaid
flowchart TD

INPUT["Input: temp_result (linear combination)with accumulated noise"]
MS["Modulus Switchingmod_switch_from_torus32(temp_result, 2*N)"]
BARA["bara (array of n coefficients)"]
BARB["barb (single coefficient)"]
BR["Blind Rotationtfhe_blind_rotate_fft(accum, bk_fft, bara, ...)"]
EXTRACT["Extract LWE Sampletlwe_extract_lwe_sample(u, accum, ...)"]
U["Intermediate result uin extracted_lwe_params space"]
KS["Key Switchinglwe_key_switch(result, bk.ks, u)"]
OUTPUT["Output: result in in_out_params spacewith refreshed noise < 1/16"]

    INPUT --> MS
    MS --> BARA
    MS --> BARB
    BARA --> BR
    BARB --> BR
    BR --> EXTRACT
    EXTRACT --> U
    U --> KS
    KS --> OUTPUT
```

### Bootstrapping Phases

1. **Modulus Switching**: Convert Torus32 coefficients to indices in range [0, 2N-1]
2. **Blind Rotation**: Multiply accumulator by X^(sum of bara_i * s_i) using TGSW operations
3. **Extraction**: Convert TLWE sample to LWE sample in extracted parameter space
4. **Key Switching**: Convert from extracted parameter space back to input/output parameter space

**Sources:** [algorithms/tfhe/lwe_bootstrapping.py L166-L260](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe_bootstrapping.py#L166-L260)

 [algorithms/tfhe/boot_gates.py L44-L94](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L44-L94)

## Performance Considerations

### Computational Cost by Gate Type

| Gate Category | Bootstrapping | Approximate Cost | Primary Operations |
| --- | --- | --- | --- |
| NOT, COPY, CONSTANT | No | Very low | Simple array operations |
| NAND, AND, OR, NOR | Yes (1×) | High | 1× `tfhe_bootstrap_fft` |
| XOR, XNOR | Yes (1×) | High | 1× `tfhe_bootstrap_fft` + scalar multiplication |
| ANDNY, ANDYN, ORNY, ORYN | Yes (1×) | High | 1× `tfhe_bootstrap_fft` |
| MUX | Yes (2×) + KS | Very high | 2× `tfhe_bootstrap_wo_ks_fft` + key switching |

### Optimization Strategies

1. **Use non-bootstrapped gates when possible**: NOT, COPY, and CONSTANT are orders of magnitude faster
2. **Minimize MUX usage**: Each MUX requires two bootstrapping operations
3. **Leverage gate equivalences**: Some logical expressions can be optimized by choosing different gate combinations
4. **Batch operations**: The `LWESampleArray` structure supports vectorized operations across multiple samples

### Memory Allocation Patterns

All bootstrapped gates allocate temporary `LWESampleArray` objects:

* Standard gates: 1 temporary array in `in_out_params` space
* MUX gate: 4 temporary arrays across different parameter spaces

```
# Typical allocation pattern from NAND gate
temp_result = LWESampleArray(in_out_params, result.shape)
```

**Sources:** [algorithms/tfhe/boot_gates.py L34-L328](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L34-L328)

## Dependencies and Imports

The `boot_gates.py` module depends on the following TFHE components:

```mermaid
flowchart TD

GATES["boot_gates.py"]
KEYS["keys.pyTFHECloudKey"]
LWE["lwe.pyLWESampleArraylwe_* operations"]
BOOT["lwe_bootstrapping.pytfhe_bootstrap_ffttfhe_bootstrap_wo_ks_fft"]
NUM["numeric_functions.pyTorus32mod_switch_to_torus32"]
TGSW["tgsw.pyTGSW operations"]
TLWE["tlwe.pyTLWE operations"]
POLY["polynomials.pyPolynomial types"]

    GATES --> KEYS
    GATES --> LWE
    GATES --> BOOT
    GATES --> NUM
    BOOT --> LWE
    BOOT --> TGSW
    BOOT --> TLWE
    BOOT --> POLY
```

### Key Type Dependencies

* `TFHECloudKey`: Contains `bk_fft` (bootstrapping key in FFT form) and `params`
* `LWESampleArray`: Encrypted boolean array with `a`, `b`, `current_variances`, `params`, and `shape`
* `Torus32`: Type alias for `numpy.int32` representing values in Z/(2^32)Z

**Sources:** [algorithms/tfhe/boot_gates.py L1-L19](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L1-L19)

 [algorithms/tfhe/keys.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py)

 [algorithms/tfhe/lwe.py L50-L68](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe.py#L50-L68)