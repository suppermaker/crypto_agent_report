# TFHE LWE Primitives

> **Relevant source files**
> * [algorithms/tfhe/lwe.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe.py)
> * [algorithms/tfhe/numeric_functions.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py)

## Purpose and Scope

This document describes the Learning With Errors (LWE) cryptographic primitives that form the foundation of the TFHE implementation. LWE is a lattice-based encryption scheme that provides the basic encryption and arithmetic operations used throughout TFHE. This page covers LWE parameters, keys, sample structures, symmetric encryption, phase calculation, arithmetic operations on encrypted samples, and key switching mechanisms.

For key pair generation and high-level encryption/decryption interfaces, see [TFHE Key Management and Parameters](/pfsongzw/py-he/4.1-tfhe-key-management-and-parameters). For bootstrapping operations that use LWE samples, see [TFHE Bootstrapping](/pfsongzw/py-he/4.3-tfhe-bootstrapping). For homomorphic gate operations built on these primitives, see [TFHE Homomorphic Gates](/pfsongzw/py-he/4.4-tfhe-homomorphic-gates). For the Torus32 numeric utilities used by LWE operations, see [TFHE Numeric Functions](/pfsongzw/py-he/4.6-tfhe-numeric-functions).

## LWE Overview

LWE (Learning With Errors) is a symmetric-key encryption scheme based on the computational hardness of solving noisy linear equations over a torus. In TFHE, LWE encryptions are represented as a pair `(a, b)` where:

* `a` is a random vector of length `n` (the security parameter)
* `b = <a, s> + e + m` where `s` is the secret key, `e` is Gaussian noise, and `m` is the message

The security of LWE relies on the difficulty of recovering the secret key `s` from many such samples, even when the noise `e` is small.

**Sources:**

* [algorithms/tfhe/lwe.py L1-L316](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe.py#L1-L316)

## LWE Data Structures

### LWEParams

The `LWEParams` class defines the parameters for LWE operations:

| Parameter | Type | Description |
| --- | --- | --- |
| `n` | `int` | Dimension of the secret key (security parameter) |
| `alpha_min` | `float` | Minimum standard deviation for Gaussian noise |
| `alpha_max` | `float` | Maximum standard deviation for Gaussian noise |

The parameter `n` determines the security level, while `alpha_min` and `alpha_max` define the acceptable noise range for operations.

**Sources:**

* [algorithms/tfhe/lwe.py L16-L20](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe.py#L16-L20)

### LWEKey

The `LWEKey` class represents an LWE secret key:

```
class LWEKey:
    params: LWEParams
    key: NDArray[numpy.int32]  # 1D array of Int32, length n
```

LWE keys can be generated in two ways:

1. **Random generation**: Using `LWEKey.from_rng()` which generates uniform random integers
2. **Extraction from TLWE keys**: Using `LWEKey.from_key()` which flattens the polynomial coefficients of a TLWE key into an LWE key

The extraction process converts a Ring-LWE (TLWE) key with parameters `k` and `N` into an LWE key with dimension `n = k * N`.

**Sources:**

* [algorithms/tfhe/lwe.py L23-L47](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe.py#L23-L47)

### LWESampleArray

The `LWESampleArray` class represents encrypted LWE samples:

| Field | Type | Shape | Description |
| --- | --- | --- | --- |
| `a` | `NDArray[Torus32]` | `shape + (n,)` | Random mask vectors |
| `b` | `NDArray[Torus32]` | `shape` | Masked messages |
| `current_variances` | `NDArray[float64]` | `shape` | Current noise variance |
| `params` | `LWEParams` | - | Associated parameters |
| `shape` | `Tuple[int, ...]` | - | Array dimensions |

Each LWE sample encrypts a Torus32 value (32-bit modular integer). The `shape` parameter allows batch encryption of multiple samples for efficient array operations.

**Sources:**

* [algorithms/tfhe/lwe.py L50-L68](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe.py#L50-L68)

## LWE Encryption and Decryption

### Encryption Process

```mermaid
flowchart TD

M["messages: NDArray[Torus32]Input plaintext values"]
B1["b = m + eAdd noise to message"]
A["alpha: floatNoise standard deviation"]
R2["Generate Gaussian noise erand_gaussian_torus32()"]
B2["b = b + Mask with secret key"]
K["key: LWEKeySecret key s"]
R1["Generate random arand_uniform_torus32()"]
OUT["result: LWESampleArray(a, b, variance)"]
subgraph lwe_sym_encrypt ["lwe_sym_encrypt"]
    M
    B1
    A
    R2
    B2
    K
    R1
    OUT
    M --> B1
    A --> R2
    R2 --> B1
    B1 --> B2
    K --> B2
    R1 --> B2
    B2 --> OUT
    R1 --> OUT
end
```

The `lwe_sym_encrypt` function performs symmetric LWE encryption:

1. Generate Gaussian noise `e ~ N(0, alpha)` and add to message: `b = m + e`
2. Generate random vector `a` uniformly from Torus32
3. Compute inner product with secret key: `b = b + <a, s>`
4. Store variance `alpha^2` for noise tracking

**Sources:**

* [algorithms/tfhe/lwe.py L77-L99](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe.py#L77-L99)
* [algorithms/tfhe/numeric_functions.py L15-L45](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py#L15-L45)

### Phase Calculation and Decryption

```mermaid
flowchart TD

S["sample: LWESampleArray(a, b)"]
DOT["vec_mul_mat(s, a)Compute"]
K["key: LWEKeySecret key s"]
SUB["phi = b - Remove masking"]
PHASE["phase: NDArray[Torus32]phi ≈ m + e"]
subgraph lwe_phase ["lwe_phase"]
    S
    DOT
    K
    SUB
    PHASE
    S --> DOT
    K --> DOT
    DOT --> SUB
    S --> SUB
    SUB --> PHASE
end
```

The `lwe_phase` function computes the decryption phase:

```
phi = b - <a, s> = (m + e + <a, s>) - <a, s> = m + e
```

This recovers the message with remaining noise. For boolean messages encoded as ±1/8, the sign of the phase determines the decrypted bit.

**Sources:**

* [algorithms/tfhe/lwe.py L102-L104](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe.py#L102-L104)
* [algorithms/tfhe/lwe.py L71-L74](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe.py#L71-L74)

## Arithmetic Operations on LWE Samples

TFHE provides several arithmetic operations that can be performed directly on encrypted LWE samples without decryption:

```mermaid
flowchart TD

COPY["lwe_copyresult = sample"]
NEG["lwe_negateresult = -sample"]
TRIV["lwe_noiseless_trivialresult = (0, mu)"]
ADD["lwe_add_toresult += sample"]
SUB["lwe_sub_toresult -= sample"]
ADDMUL["lwe_add_mul_toresult += p*sample"]
SUBMUL["lwe_sub_mul_toresult -= p*sample"]
subgraph LWE_Arithmetic_Operations ["LWE Arithmetic Operations"]
    COPY
    NEG
    TRIV
    ADD
    SUB
    ADDMUL
    SUBMUL
end
```

### Operation Details

| Function | Operation | `a` Component | `b` Component | Variance |
| --- | --- | --- | --- | --- |
| `lwe_copy` | `result = sample` | `a_copy` | `b_copy` | `var_copy` |
| `lwe_negate` | `result = -sample` | `-a` | `-b` | `var` (copied) |
| `lwe_noiseless_trivial` | `result = (0, mu)` | `0` | `mu` | `0` |
| `lwe_add_to` | `result += sample` | `a_r + a_s` | `b_r + b_s` | `var_r + var_s` |
| `lwe_sub_to` | `result -= sample` | `a_r - a_s` | `b_r - b_s` | `var_r + var_s` |
| `lwe_add_mul_to` | `result += p*sample` | `a_r + p*a_s` | `b_r + p*b_s` | `var_r + p²*var_s` |
| `lwe_sub_mul_to` | `result -= p*sample` | `a_r - p*a_s` | `b_r - p*b_s` | `var_r + p²*var_s` |

All arithmetic operations on LWE samples follow the homomorphic property: if `sample1` encrypts `m1` and `sample2` encrypts `m2`, then `sample1 + sample2` encrypts `m1 + m2`. The variance tracking ensures noise accumulation is properly monitored.

**Sources:**

* [algorithms/tfhe/lwe.py L107-L166](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe.py#L107-L166)

## Key Switching

Key switching is a critical operation that translates an LWE sample encrypted under one key to an equivalent sample encrypted under a different key. This is essential for bootstrapping and circuit evaluation.

### LWEKeySwitchKey Structure

```mermaid
flowchart TD

IN["in_key: LWEKeyInput key s'dimension n"]
MSG["Compute messagess'[i]*(h-1)2^(32-jbase_bit)shape: (n, t, base-1)"]
PARAMS["Parameterst: decomposition lengthbase_bit: log2(base)"]
ENC["Encrypt with external noiselwe_sym_encrypt_with_external_noise"]
OUT["out_key: LWEKeyOutput key sdimension n_out"]
NOISE["Generate Gaussian noisesrand_gaussian_float(alpha)shape: (n, t, base-1)"]
CENTER["Recenter noisesnoises -= mean(noises)"]
KS["ks: LWESampleArrayshape: (n, t, base)ks[i,j,k] encrypts k*s'[i]/base^(j+1)"]
subgraph LWEKeySwitchKey_Construction ["LWEKeySwitchKey Construction"]
    IN
    MSG
    PARAMS
    ENC
    OUT
    NOISE
    CENTER
    KS
    IN --> MSG
    PARAMS --> MSG
    MSG --> ENC
    OUT --> ENC
    NOISE --> CENTER
    CENTER --> ENC
    ENC --> KS
end
```

The `LWEKeySwitchKey` constructor creates a key switching key with the following parameters:

* **n**: Length of the input key `s'`
* **t**: Decomposition length (precision parameter)
* **base_bit**: Log₂ of decomposition base
* **base**: Decomposition base = 2^base_bit
* **ks**: 3D array of LWE samples with shape `(n, t, base)`

Each element `ks[i, j, k]` is an encryption of `k * s'[i] / base^(j+1)` under the output key. This enables approximating `<a', s'>` using the output key.

**Sources:**

* [algorithms/tfhe/lwe.py L200-L256](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe.py#L200-L256)
* [algorithms/tfhe/lwe.py L169-L197](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe.py#L169-L197)

### Key Switching Algorithm

```mermaid
flowchart TD

SAMPLE["sample: LWESampleArray(a', b') encrypted under in_key"]
INIT["Initialize resultlwe_noiseless_trivial(result, b')"]
DECOMPOSE["Decompose a'[i]into t base-base_bit digits"]
KS["ks: LWEKeySwitchKeyn x t x base array"]
SUBTRACT["For each digit:result -= ks[i,j,digit]"]
RESULT["result: LWESampleArray(a'', b'') encrypted under out_keydecrypts to same message"]
subgraph lwe_key_switch ["lwe_key_switch"]
    SAMPLE
    INIT
    DECOMPOSE
    KS
    SUBTRACT
    RESULT
    SAMPLE --> INIT
    INIT --> DECOMPOSE
    KS --> SUBTRACT
    DECOMPOSE --> SUBTRACT
    SUBTRACT --> RESULT
end
```

The `lwe_key_switch` function translates a sample from one key to another:

1. **Initialize**: Create result as noiseless encryption of `b'` (the masked message)
2. **Decompose**: Break each `a'[i]` into `t` digits in base `2^base_bit`
3. **Translate**: For each digit, subtract the corresponding `ks[i, j, digit]` entry
4. **Result**: The final sample encrypts the same message under the output key

The decomposition uses a precision offset and modular arithmetic to extract digits efficiently. The variance accumulates as key switching entries are subtracted.

**Sources:**

* [algorithms/tfhe/lwe.py L259-L315](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe.py#L259-L315)

## Torus32 Encoding

LWE operations work on the Torus32 space, which represents values modulo 2^32 as 32-bit signed integers. Messages are encoded into this space using modular switching:

```mermaid
flowchart TD

ENC["mod_switch_to_torus32:interval = 2^63 / m_size * 2phase = mu * interval >> 32"]
DEC["mod_switch_from_torus32:phase64 = (phase << 32) + half_intervalmu = phase64 / interval"]
BOOL["Boolean: 0 or 1"]
MSG["Message space: {0, 1}"]
TORUS["Torus32: ±2^29"]

    MSG -->|mod_switch_to_torus32(mu, 2)| TORUS
    TORUS -->|mod_switch_from_torus32(phase, 2)| MSG
subgraph Encoding_Details ["Encoding Details"]
    ENC
    DEC
    BOOL
    MSG
    BOOL -->|mod_switch_to_torus32(mu, 2)| MSG
    MSG -->|mod_switch_from_torus32(phase, 2)| BOOL
end

subgraph Message_Encoding ["Message Encoding"]
    TORUS
end
```

For boolean encryption in TFHE:

* `False` (0) is encoded as `mod_switch_to_torus32(0, 2)` ≈ -2^29
* `True` (1) is encoded as `mod_switch_to_torus32(1, 2)` ≈ +2^29

The modular switching functions work with 63-bit precision internally to avoid overflow issues while maintaining accuracy.

**Sources:**

* [algorithms/tfhe/numeric_functions.py L48-L74](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py#L48-L74)
* [algorithms/tfhe/numeric_functions.py L77-L79](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py#L77-L79)

## LWE in TFHE Architecture

```mermaid
flowchart TD

GATES["boot_gates.pyBoolean logic gates"]
BOOT["lwe_bootstrapping.pyNoise refresh"]
LWE["lwe.pyLWE primitives"]
KEYS["keys.pyKey generation & encryption"]
NUM["numeric_functions.pyTorus32 utilities"]
POLY["polynomials.pyFFT operations"]
subgraph TFHE_Component_Hierarchy ["TFHE Component Hierarchy"]
    GATES
    BOOT
    LWE
    KEYS
    NUM
    POLY
    GATES --> BOOT
    BOOT --> LWE
    KEYS --> LWE
    LWE --> NUM
    BOOT --> POLY
end
```

The LWE primitives provide the foundation for higher-level TFHE operations:

* **keys.py** uses `LWEKey` and `lwe_sym_encrypt` for encrypting boolean arrays
* **lwe_bootstrapping.py** uses `lwe_key_switch` to translate samples between keys during bootstrapping
* **boot_gates.py** operates on `LWESampleArray` structures to implement boolean logic gates
* **numeric_functions.py** provides `Torus32` type definitions and encoding functions used throughout LWE operations

**Sources:**

* [algorithms/tfhe/lwe.py L1-L316](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe.py#L1-L316)
* [algorithms/tfhe/numeric_functions.py L1-L88](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py#L1-L88)