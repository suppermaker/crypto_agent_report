# TFHE Numeric Functions

> **Relevant source files**
> * [algorithms/tfhe/numeric_functions.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py)

## Purpose and Scope

This document covers the low-level numeric utility functions provided by the TFHE implementation for working with Torus32 arithmetic, random number generation, and type conversions. These functions form the mathematical foundation for TFHE encryption, noise generation, and message encoding.

For information about how these numeric functions are used in encryption and decryption, see [TFHE Key Management and Parameters](/pfsongzw/py-he/4.1-tfhe-key-management-and-parameters). For details on polynomial operations that also use these numeric types, see [TFHE Polynomial Operations](/pfsongzw/py-he/4.5-tfhe-polynomial-operations). For the bootstrapping operations that rely on Torus arithmetic, see [TFHE Bootstrapping](/pfsongzw/py-he/4.3-tfhe-bootstrapping).

**Sources:** [algorithms/tfhe/numeric_functions.py L1-L88](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py#L1-L88)

---

## Torus32 Type Definition

The `Torus32` type is a NewType wrapper around `numpy.int32` that represents elements of the 32-bit torus group ℤ/2³²ℤ. This type is fundamental to TFHE's encryption scheme, where messages and noise are encoded as points on this cyclic group.

```
Torus32 = NewType("Torus32", numpy.int32)
```

The Torus32 type provides:

* **Modular arithmetic**: Operations wrap around at 2³² boundaries
* **Type safety**: Distinguishes torus elements from regular integers in the type system
* **Efficient representation**: Uses 32-bit signed integers for compact storage
* **Noise encoding**: Represents fractional values in [0, 1) as integers in [-2³¹, 2³¹)\n\nThe torus representation maps the unit interval [0, 1) to the integer range [-2³¹, 2³¹) where](https://github.com/pfsongzw/py-he/blob/2c89dd3c/0, 1) as integers in [-2³¹, 2³¹)\n\nThe torus representation maps the unit interval [0, 1) to the integer range [-2³¹, 2³¹) where#LNaN-L0)

---

## Random Number Generation Functions

The module provides four random number generation functions that support encryption, noise generation, and cryptographic operations. All functions accept a `numpy.random.RandomState` object to enable deterministic testing and reproducible encryption.

### Random Generation Function Overview

```mermaid
flowchart TD

RNG["rng: RandomState"]
SHAPE["shape: Tuple[int, ...]"]
SIGMA["sigma: float"]
MESSAGE["message: Torus32"]
UNIF_INT["rand_uniform_int32()"]
UNIF_TOR["rand_uniform_torus32()"]
GAUSS_FLOAT["rand_gaussian_float()"]
GAUSS_TOR["rand_gaussian_torus32()"]
INT32["NDArray[numpy.int32]"]
TORUS32["Torus32 | NDArray[Torus32]"]
FLOAT64["NDArray[numpy.float64]"]
subgraph Output_Types ["Output Types"]
    INT32
    TORUS32
    FLOAT64
end

subgraph Random_Generation_Functions ["Random Generation Functions"]
    UNIF_INT
    UNIF_TOR
    GAUSS_FLOAT
    GAUSS_TOR
end

subgraph Input_Parameters ["Input Parameters"]
    RNG
    SHAPE
    SIGMA
    MESSAGE
end
```

**Sources:** [algorithms/tfhe/numeric_functions.py L9-L45](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py#L9-L45)

### rand_uniform_int32

Generates uniformly distributed binary (0 or 1) values as int32 arrays. This function is used for generating random bits in polynomial coefficients.

```
def rand_uniform_int32(
    rng: numpy.random.RandomState, shape: Tuple[int, ...]
) -> NDArray[numpy.int32]
```

**Parameters:**

* `rng`: Random state for deterministic generation
* `shape`: Desired output array shape

**Returns:** Array of int32 values, each randomly chosen as 0 or 1

**Sources:** [algorithms/tfhe/numeric_functions.py L9-L12](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py#L9-L12)

---

### rand_uniform_torus32

Generates uniformly distributed values across the entire Torus32 range [-2³¹, 2³¹). This function is essential for generating LWE mask components (`a` vectors) during encryption.

```
def rand_uniform_torus32(
    rng: numpy.random.RandomState, shape: Tuple[int, ...]
) -> Torus32 | NDArray[Torus32]
```

**Parameters:**

* `rng`: Random state for deterministic generation
* `shape`: Desired output array shape

**Returns:** Torus32 value or array uniformly distributed over the full 32-bit range

**Implementation Note:** The function includes a TODO comment noting type instability when `shape == ()` (scalar case), where the return value is not an array. This affects type consistency across different dimensionalities.

**Sources:** [algorithms/tfhe/numeric_functions.py L15-L25](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py#L15-L25)

---

### rand_gaussian_float

Generates floating-point values from a Gaussian (normal) distribution with specified standard deviation. This is used for intermediate calculations before converting to Torus32 noise.

```
def rand_gaussian_float(
    rng: numpy.random.RandomState, sigma: float, shape: Tuple[int, ...]
) -> NDArray[numpy.float64]
```

**Parameters:**

* `rng`: Random state for deterministic generation
* `sigma`: Standard deviation of the Gaussian distribution
* `shape`: Desired output array shape

**Returns:** Array of float64 values from N(0, σ²) distribution

**Sources:** [algorithms/tfhe/numeric_functions.py L28-L31](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py#L28-L31)

---

### rand_gaussian_torus32

Generates Gaussian-distributed noise on the torus, centered at a given message value. This is the primary noise generation function for LWE encryption, where noise is added to the encrypted phase.

```
def rand_gaussian_torus32(
    rng: numpy.random.RandomState,
    message: Torus32,
    sigma: float,
    shape: Tuple[int, ...],
) -> Torus32
```

**Parameters:**

* `rng`: Random state for deterministic generation
* `message`: Center point (Torus32 message value) for the Gaussian distribution
* `sigma`: Standard deviation of the noise
* `shape`: Desired output array shape

**Returns:** Torus32 value sampled from Gaussian distribution centered at `message`

**Implementation:** Generates Gaussian float noise, converts to Torus32 using `double_to_torus32`, then adds to the message. The implementation uses standard deviation (σ) rather than the Gaussian Fourier parameter.

**Sources:** [algorithms/tfhe/numeric_functions.py L34-L45](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py#L34-L45)

---

## Modular Switching Operations

Modular switching functions convert between the message space (discrete integer messages) and the Torus32 space (continuous encrypted values). These operations are critical for encoding plaintext messages before encryption and decoding after decryption.

### Modular Switching Data Flow

```mermaid
flowchart TD

MSG["mu: int(discrete message)"]
MSIZE1["m_size: int(message space cardinality)"]
INTERVAL1["interval = (2^63 // m_size) * 2"]
MULT["phase64 = mu * interval"]
SHIFT1["phase32 = phase64 >> 32"]
PHASE["phase: Torus32(continuous encoding)"]
EXTEND["phase64 = phase << 32+ half_interval"]
DIV["result = phase64 // interval"]
CAST["cast to int32"]
RESULT["NDArray[numpy.int32](recovered message)"]
MSIZE2["m_size: int(message space cardinality)"]

    MSG --> INTERVAL1
    MSIZE1 --> INTERVAL1
    SHIFT1 --> PHASE
    PHASE --> EXTEND
    MSIZE2 --> INTERVAL1
    CAST --> RESULT
subgraph Decoded_Message ["Decoded Message"]
    RESULT
    MSIZE2
end

subgraph mod_switch_from_torus32 ["mod_switch_from_torus32"]
    EXTEND
    DIV
    CAST
    EXTEND --> DIV
    DIV --> CAST
end

subgraph Torus32_Space ["Torus32 Space"]
    PHASE
end

subgraph mod_switch_to_torus32 ["mod_switch_to_torus32"]
    INTERVAL1
    MULT
    SHIFT1
    INTERVAL1 --> MULT
    MULT --> SHIFT1
end

subgraph Message_Space ["Message Space"]
    MSG
    MSIZE1
end
```

**Sources:** [algorithms/tfhe/numeric_functions.py L48-L74](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py#L48-L74)

---

### mod_switch_to_torus32

Encodes a discrete integer message into the Torus32 space by mapping it to the center of its corresponding interval. This function is used before encryption to convert plaintext messages to their torus representation.

```
def mod_switch_to_torus32(mu: int, m_size: int) -> Torus32
```

**Parameters:**

* `mu`: Integer message to encode (0 ≤ mu < m_size)
* `m_size`: Size of the message space (number of possible distinct messages)

**Returns:** Torus32 representation of the message

**Algorithm:**

1. Calculate interval width: `interval = ((2⁶³ / m_size) * 2)` (63-bit working space for precision)
2. Multiply message by interval: `phase64 = mu * interval`
3. Shift to 32-bit representation: `phase32 = phase64 >> 32`

**Example:** For binary messages (m_size=8, encoding ±1/8 values):

* mu=0 → Torus32 value representing 0
* mu=1 → Torus32 value representing 1/8
* mu=7 → Torus32 value representing 7/8

**Sources:** [algorithms/tfhe/numeric_functions.py L70-L74](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py#L70-L74)

---

### mod_switch_from_torus32

Decodes a Torus32 phase value back to the nearest discrete message in the message space. This function is used after decryption to recover the plaintext message from the noisy phase.

```
def mod_switch_from_torus32(phase: Torus32, m_size: int) -> NDArray[numpy.int32]
```

**Parameters:**

* `phase`: Torus32 phase value to decode
* `m_size`: Size of the message space (number of possible distinct messages)

**Returns:** Integer array representing the decoded message

**Algorithm:**

1. Calculate interval width: `interval = (2⁶³ / m_size) * 2`
2. Calculate half-interval offset: `half_interval = interval // 2`
3. Extend phase to 64-bit: `phase64 = (phase << 32) + half_interval`
4. Round to nearest interval: `result = phase64 // interval`
5. Convert to int32

**Precision Note:** The implementation operates on 63 bits instead of 64 for increased precision in practical cases, as noted in the code comments.

**Sources:** [algorithms/tfhe/numeric_functions.py L48-L62](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py#L48-L62)

---

## Type Conversion Functions

The module provides three type conversion utilities for converting between different numeric representations used throughout TFHE operations.

### Type Conversion Function Mapping

| Function | Input Type | Output Type | Purpose |
| --- | --- | --- | --- |
| `double_to_torus32` | `NDArray[numpy.float64]` | `Torus32` | Convert fractional [0,1) values to torus encoding |
| `int64_to_int32` | `numpy.int64` | `numpy.int32` | Downcast 64-bit integers to 32-bit |
| `float_to_int32` | `NDArray[numpy.float64]` | `numpy.int32` | Round and convert floats to 32-bit integers |

**Sources:** [algorithms/tfhe/numeric_functions.py L77-L87](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py#L77-L87)

---

### double_to_torus32

Converts floating-point values in the range [0, 1) to their Torus32 representation. This is the fundamental conversion used when adding Gaussian noise to encrypted values.

```
def double_to_torus32(d: NDArray[numpy.float64]) -> Torus32
```

**Parameters:**

* `d`: Floating-point array with values in [0, 1)\n\n**Returns](https://github.com/pfsongzw/py-he/blob/2c89dd3c/0, 1)\n\n**Returns#LNaN-LNaN)

---

### int64_to_int32

Simple downcast operation from 64-bit to 32-bit integers. This is used when converting intermediate calculations back to the standard TFHE working precision.

```
def int64_to_int32(x: numpy.int64) -> numpy.int32
```

**Parameters:**

* `x`: 64-bit integer value

**Returns:** 32-bit integer (truncated if necessary)

**Sources:** [algorithms/tfhe/numeric_functions.py L82-L83](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py#L82-L83)

---

### float_to_int32

Rounds floating-point values to the nearest integer and converts to int32. This is used for converting polynomial coefficients and other floating-point intermediate results.

```
def float_to_int32(x: NDArray[numpy.float64]) -> numpy.int32
```

**Parameters:**

* `x`: Floating-point array

**Returns:** Rounded and cast int32 value

**Algorithm:**

1. Round to nearest integer: `rounded = numpy.round(x)`
2. Convert to int64: `as_int64 = rounded.astype(numpy.int64)`
3. Downcast to int32: `result = as_int64.astype(numpy.int32)`

**Sources:** [algorithms/tfhe/numeric_functions.py L86-L87](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py#L86-L87)

---

## Numeric Space Relationships

The following diagram illustrates how the different numeric spaces and conversion functions interact within the TFHE numeric system:

```mermaid
flowchart TD

INT["int (unlimited precision)"]
MSGSPACE["0 ≤ mu < m_size(discrete messages)"]
I64["numpy.int64"]
I32["numpy.int32"]
F64["numpy.float64[0, 1) fractional values"]
T32["Torus32ℤ/2^32ℤ cyclic group"]
UNIF["Uniform: rand_uniform_torus32()"]
GAUSS["Gaussian: rand_gaussian_torus32()"]

    MSGSPACE -->|mod_switch_to_torus32()| T32
    T32 -->|mod_switch_from_torus32()| MSGSPACE
    F64 -->|double_to_torus32()| T32
    F64 -->|double_to_torus32()| I32
    I32 -->|cast via NewType| T32
    UNIF -->|generates| T32
    GAUSS -->|generates| T32
subgraph Random_Distributions ["Random Distributions"]
    UNIF
    GAUSS
end

subgraph Torus32_Space ["Torus32 Space"]
    T32
end

subgraph FloatingPoint_Space ["Floating-Point Space"]
    F64
end

subgraph NumPy_Integer_Types ["NumPy Integer Types"]
    I64
    I32
    I64 -->|int64_to_int32()| I32
end

subgraph Message_Space ["Message Space"]
    MSGSPACE
end

subgraph Python_Integer_Space ["Python Integer Space"]
    INT
end
```

**Sources:** [algorithms/tfhe/numeric_functions.py L1-L88](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py#L1-L88)

---

## Usage in TFHE Operations

The numeric functions in this module support the following TFHE operations:

**Encryption (via keys.py):**

* `rand_uniform_torus32`: Generates LWE mask vector `a`
* `rand_gaussian_torus32`: Generates encryption noise
* `mod_switch_to_torus32`: Encodes plaintext boolean messages as ±1/8 on the torus

**Decryption (via keys.py):**

* `mod_switch_from_torus32`: Decodes the LWE phase back to boolean message

**Bootstrapping (via lwe_bootstrapping.py):**

* `mod_switch_from_torus32`: Extracts the rotated accumulator value
* Type conversions: Support polynomial coefficient arithmetic

**Gate Operations (via boot_gates.py):**

* `mod_switch_to_torus32`: Encodes gate truth table outputs

For detailed usage examples, see [TFHE Key Management and Parameters](/pfsongzw/py-he/4.1-tfhe-key-management-and-parameters) and [TFHE Bootstrapping](/pfsongzw/py-he/4.3-tfhe-bootstrapping).

**Sources:** [algorithms/tfhe/numeric_functions.py L1-L88](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py#L1-L88)