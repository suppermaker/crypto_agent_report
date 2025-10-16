# TFHE Key Management and Parameters

> **Relevant source files**
> * [algorithms/tfhe/keys.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py)
> * [algorithms/tfhe/numeric_functions.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py)

## Purpose and Scope

This document describes the TFHE key management system, parameter configuration, and basic encryption/decryption operations. It covers the `TFHEParameters` class for 128-bit security configuration, the generation of `TFHESecretKey` and `TFHECloudKey` pairs via `tfhe_key_pair()`, and the core `tfhe_encrypt()` and `tfhe_decrypt()` functions for boolean array data.

For documentation of the underlying LWE primitives (LWEKey, LWESampleArray), see [4.2](/pfsongzw/py-he/4.2-tfhe-lwe-primitives). For bootstrapping operations enabled by cloud keys, see [4.3](/pfsongzw/py-he/4.3-tfhe-bootstrapping). For homomorphic gate operations that use these keys, see [4.4](/pfsongzw/py-he/4.4-tfhe-homomorphic-gates).

**Sources:** [algorithms/tfhe/keys.py L1-L106](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L1-L106)

---

## System Overview

### Key Components

The TFHE key management system consists of three primary classes:

| Class | Purpose | Location |
| --- | --- | --- |
| `TFHEParameters` | Hardcoded security parameters for 128-bit security | [algorithms/tfhe/keys.py L13-L44](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L13-L44) |
| `TFHESecretKey` | Private key containing LWE and TGSW keys for encryption/decryption | [algorithms/tfhe/keys.py L46-L52](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L46-L52) |
| `TFHECloudKey` | Public key containing bootstrapping key FFT for homomorphic operations | [algorithms/tfhe/keys.py L55-L58](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L55-L58) |

**Diagram: TFHE Key System Architecture**

```mermaid
flowchart TD

RNG["numpy.random.RandomState"]
TFHE_KEY_PAIR["tfhe_key_pair()"]
PARAMS["TFHEParameters"]
IN_OUT["in_out_params:LWEParamsn=500, stdev"]
TGSW["tgsw_params:TGSWParamsN=1024, k=1"]
KS_PARAMS["ks_t=8ks_base_bit=2"]
SECRET["TFHESecretKey"]
LWE_KEY["lwe_key:LWEKey"]
TGSW_KEY["tgsw_key:TGSWKey"]
CLOUD["TFHECloudKey"]
BK_FFT["bk_fft:LWEBootstrappingKeyFFT"]

    SECRET --> TGSW
    SECRET --> PARAMS
    CLOUD --> PARAMS
subgraph Cloud_Key ["Cloud Key"]
    CLOUD
    BK_FFT
end

subgraph Secret_Key ["Secret Key"]
    SECRET
    LWE_KEY
    TGSW_KEY
end

subgraph TFHEParameters ["TFHEParameters"]
    PARAMS
    IN_OUT
    TGSW
    KS_PARAMS
    PARAMS -->|configures| TGSW
end

subgraph Key_Generation ["Key Generation"]
    RNG
    TFHE_KEY_PAIR
end
```

**Sources:** [algorithms/tfhe/keys.py L13-L79](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L13-L79)

---

## TFHEParameters Class

### Security Configuration

The `TFHEParameters` class provides a hardcoded configuration targeting approximately 128-bit security. All instances use identical parameter values.

**Key Parameters:**

| Parameter | Value | Description |
| --- | --- | --- |
| `N` | 1024 | TLWE dimension (polynomial degree) |
| `k` | 1 | Number of TLWE polynomials |
| `n` | 500 | LWE dimension |
| `bk_l` | 2 | Bootstrapping key decomposition length |
| `bk_bg_bit` | 10 | Bootstrapping key base bits |
| `ks_base_bit` | 2 | Key switching base bits |
| `ks_length` | 8 | Key switching decomposition length |
| `ks_stdev` | `mul_by_sqrt_two_over_pi(1/2^15)` | Key switching standard deviation |
| `bk_stdev` | `mul_by_sqrt_two_over_pi(9e-9)` | Bootstrapping standard deviation |
| `max_stdev` | `mul_by_sqrt_two_over_pi(1/2^4/4)` | Maximum standard deviation for 1/4 message space |

The helper function `mul_by_sqrt_two_over_pi()` scales standard deviations by √(2/π) for compatibility with the reference implementation [algorithms/tfhe/keys.py L20-L21](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L20-L21)

**Sources:** [algorithms/tfhe/keys.py L13-L44](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L13-L44)

### Parameter Objects

`TFHEParameters` constructs three nested parameter objects:

```mermaid
flowchart TD

TFHE_PARAMS["TFHEParameters"]
IN_OUT["in_out_params:LWEParams(n=500)"]
TGSW_P["tgsw_params:TGSWParams"]
ACCUM["params_accum:TLWEParams(N=1024, k=1)"]
KS_T["KS_T"]
KS_BASE["KS_BASE"]
```

* **`in_out_params`**: `LWEParams` for input/output LWE samples [algorithms/tfhe/keys.py 36](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L36-L36)
* **`tgsw_params`**: `TGSWParams` containing `TLWEParams` for accumulator operations [algorithms/tfhe/keys.py L37-L38](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L37-L38)
* **`ks_t`** and **`ks_base_bit`**: Key switching parameters stored directly [algorithms/tfhe/keys.py L40-L41](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L40-L41)

**Sources:** [algorithms/tfhe/keys.py L36-L43](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L36-L43)

---

## Key Types

### TFHESecretKey

The secret key contains cryptographic keys for encryption and decryption operations:

```
class TFHESecretKey:
    def __init__(
        self, params: TFHEParameters, lwe_key: LWEKey, tgsw_key: TGSWKey
    ) -> None:
        self.params = params
        self.lwe_key = lwe_key
        self.tgsw_key = tgsw_key
```

**Attributes:**

| Attribute | Type | Purpose |
| --- | --- | --- |
| `params` | `TFHEParameters` | Reference to security parameters |
| `lwe_key` | `LWEKey` | LWE secret key for encrypting/decrypting individual samples |
| `tgsw_key` | `TGSWKey` | TGSW secret key for bootstrapping key generation |

The `lwe_key` is used directly in `tfhe_encrypt()` and `tfhe_decrypt()`, while `tgsw_key` is used to construct the bootstrapping key contained in `TFHECloudKey` [algorithms/tfhe/keys.py L46-L52](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L46-L52)

**Sources:** [algorithms/tfhe/keys.py L46-L52](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L46-L52)

### TFHECloudKey

The cloud key contains only the bootstrapping key in FFT form, enabling homomorphic operations without access to secret key material:

```
class TFHECloudKey:
    def __init__(self, params: TFHEParameters, bk_fft: LWEBootstrappingKeyFFT) -> None:
        self.params = params
        self.bk_fft = bk_fft
```

**Attributes:**

| Attribute | Type | Purpose |
| --- | --- | --- |
| `params` | `TFHEParameters` | Reference to security parameters |
| `bk_fft` | `LWEBootstrappingKeyFFT` | Bootstrapping key in FFT domain for gate operations |

The `bk_fft` bootstrapping key is constructed from both `lwe_key` and `tgsw_key` during key generation, but after construction it can perform homomorphic gates without revealing secret information [algorithms/tfhe/keys.py L55-L58](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L55-L58)

**Sources:** [algorithms/tfhe/keys.py L55-L58](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L55-L58)

---

## Key Generation

### tfhe_key_pair Function

The `tfhe_key_pair()` function generates both secret and cloud keys from a single random number generator:

```mermaid
flowchart TD

RNG["numpy.random.RandomState(input)"]
PARAMS["TFHEParameters()"]
LWE["LWEKey.from_rng(rng,params.in_out_params)"]
TGSW["TGSWKey(rng,params.tgsw_params)"]
SECRET["TFHESecretKey(params, lwe_key, tgsw_key)"]
BK_FFT["LWEBootstrappingKeyFFT(rng, ks_t, ks_base_bit,lwe_key, tgsw_key)"]
CLOUD["TFHECloudKey(params, bk_fft)"]
OUTPUT["(TFHESecretKey, TFHECloudKey)"]

    RNG --> PARAMS
    PARAMS --> LWE
    PARAMS --> TGSW
    RNG --> LWE
    RNG --> TGSW
    LWE -->|return tuple| SECRET
    TGSW -->|return tuple| SECRET
    PARAMS --> SECRET
    PARAMS -->|ks_t, ks_base_bit| CLOUD
    SECRET -->|return tuple| OUTPUT
    CLOUD -->|return tuple| OUTPUT
```

**Generation Process:**

1. Create `TFHEParameters` instance [algorithms/tfhe/keys.py 68](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L68-L68)
2. Generate `LWEKey` from RNG using `params.in_out_params` [algorithms/tfhe/keys.py 70](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L70-L70)
3. Generate `TGSWKey` from RNG using `params.tgsw_params` [algorithms/tfhe/keys.py 71](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L71-L71)
4. Construct `TFHESecretKey` with both keys [algorithms/tfhe/keys.py 72](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L72-L72)
5. Construct `LWEBootstrappingKeyFFT` using both keys and key switching parameters [algorithms/tfhe/keys.py L74-L76](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L74-L76)
6. Construct `TFHECloudKey` with the bootstrapping key [algorithms/tfhe/keys.py 77](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L77-L77)
7. Return tuple of `(secret_key, cloud_key)` [algorithms/tfhe/keys.py 79](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L79-L79)

**Sources:** [algorithms/tfhe/keys.py L67-L79](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L67-L79)

---

## Encryption and Decryption

### tfhe_encrypt Function

The `tfhe_encrypt()` function encrypts boolean arrays using the LWE symmetric encryption scheme:

**Diagram: Encryption Flow**

```mermaid
flowchart TD

MSG["message:NDArray[bool]"]
KEY["TFHESecretKey"]
RNG["RandomState"]
EMPTY["empty_ciphertext()"]
SHAPE["message.shape"]
CONVERT["Boolean to Torus32:True → +1/8False → -1/8"]
MUS["mus:Torus32 array"]
ALPHA["alpha = params.in_out_params.alpha_min"]
LWE_ENC["lwe_sym_encrypt(rng,result, mus, alpha,lwe_key)"]
RESULT["LWESampleArray"]

    MSG --> SHAPE
    SHAPE --> EMPTY
    EMPTY -->|params| RESULT
    MSG --> CONVERT
    CONVERT --> MUS
    KEY -->|params| ALPHA
```

**Encryption Steps:**

1. **Allocate ciphertext array**: Call `empty_ciphertext()` with message shape to create `LWESampleArray` [algorithms/tfhe/keys.py 87](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L87-L87)
2. **Convert boolean to Torus32**: Map `True` to `+1/8` and `False` to `-1/8` using `mod_switch_to_torus32(1, 8)` [algorithms/tfhe/keys.py L88-L89](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L88-L89)
3. **Determine noise level**: Extract `alpha_min` from `key.params.in_out_params` [algorithms/tfhe/keys.py L90-L92](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L90-L92)
4. **Symmetric encryption**: Call `lwe_sym_encrypt()` with RNG, result array, message values, noise level, and LWE key [algorithms/tfhe/keys.py 93](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L93-L93)
5. **Return encrypted samples**: Return the populated `LWESampleArray` [algorithms/tfhe/keys.py 94](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L94-L94)

**Message Encoding:** The encoding uses ±1/8 in the Torus32 space. The value `mod_switch_to_torus32(1, 8)` computes the Torus32 representation of 1/8, which is then negated for False values [algorithms/tfhe/keys.py L88-L89](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L88-L89)

**Sources:** [algorithms/tfhe/keys.py L82-L94](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L82-L94)

 [algorithms/tfhe/numeric_functions.py L70-L74](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py#L70-L74)

### tfhe_decrypt Function

The `tfhe_decrypt()` function decrypts `LWESampleArray` back to boolean arrays:

**Diagram: Decryption Flow**

```mermaid
flowchart TD

CT["ciphertext:LWESampleArray"]
KEY["TFHESecretKey"]
PHASE["lwe_phase(ciphertext,lwe_key)"]
MUS["mus:Torus32 array"]
SIGN["Sign check:mu > 0 → Truemu ≤ 0 → False"]
RESULT["NDArray[bool]"]

    CT -->|lwe_key| PHASE
    KEY -->|lwe_key| PHASE
    PHASE --> MUS
    MUS --> SIGN
    SIGN --> RESULT
```

**Decryption Steps:**

1. **Compute LWE phase**: Call `lwe_phase()` with ciphertext and secret LWE key to extract noisy message values [algorithms/tfhe/keys.py 100](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L100-L100)
2. **Sign check**: For each phase value `mu`, return `True` if `mu > 0`, `False` otherwise [algorithms/tfhe/keys.py 101](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L101-L101)
3. **Return boolean array**: Return the decoded boolean array [algorithms/tfhe/keys.py 101](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L101-L101)

**Phase Interpretation:** The LWE phase is a noisy version of the original ±1/8 encoding. Positive values decode to `True`, non-positive values decode to `False`. The noise is small enough that the sign correctly identifies the original boolean value.

**Sources:** [algorithms/tfhe/keys.py L97-L101](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L97-L101)

---

## Helper Functions

### empty_ciphertext

Creates an uninitialized `LWESampleArray` for storing encrypted samples:

```
def empty_ciphertext(params: TFHEParameters, shape: Tuple[int, ...]) -> LWESampleArray:
    return LWESampleArray(params.in_out_params, shape)
```

This function extracts the `in_out_params` (LWEParams) from `TFHEParameters` and constructs an empty array with the specified shape. Used by `tfhe_encrypt()` to allocate result storage [algorithms/tfhe/keys.py L104-L105](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L104-L105)

**Sources:** [algorithms/tfhe/keys.py L104-L106](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L104-L106)

### tfhe_parameters

Extracts `TFHEParameters` from either secret or cloud keys:

```
def tfhe_parameters(
    key: TFHECloudKey,  # union(TFHESecretKey, TFHECloudKey)
) -> TFHEParameters:
    return key.params
```

Since both `TFHESecretKey` and `TFHECloudKey` store a reference to the same `TFHEParameters` instance, this function provides uniform access to parameters [algorithms/tfhe/keys.py L61-L64](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L61-L64)

**Sources:** [algorithms/tfhe/keys.py L61-L64](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L61-L64)

---

## Parameter Dependencies

**Diagram: Parameter Flow Through TFHE System**

```mermaid
flowchart TD

TFHE_PARAMS["TFHEParameters"]
LWE_PARAMS["in_out_params:LWEParams(n=500, ks_stdev, max_stdev)"]
LWE_KEY["LWEKey"]
LWE_SAMPLE["LWESampleArray"]
TGSW_PARAMS["tgsw_params:TGSWParams(bk_l=2, bk_bg_bit=10)"]
TLWE_PARAMS["params_accum:TLWEParams(N=1024, k=1)"]
TGSW_KEY["TGSWKey"]
KS_T["ks_t = 8"]
KS_BASE["ks_base_bit = 2"]
BK_FFT["LWEBootstrappingKeyFFT"]
subgraph Key_Switching_Parameters ["Key Switching Parameters"]
    KS_T
    KS_BASE
end

subgraph TGSW_Parameters ["TGSW Parameters"]
    TGSW_PARAMS
    TLWE_PARAMS
    TGSW_KEY
end

subgraph LWE_Parameters ["LWE Parameters"]
    LWE_PARAMS
    LWE_KEY
    LWE_SAMPLE
end
```

**Parameter Usage:**

* **`in_out_params`**: Used to construct `LWEKey` and `LWESampleArray` for input/output operations [algorithms/tfhe/keys.py L70-L105](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L70-L105)
* **`tgsw_params`**: Used to construct `TGSWKey` for bootstrapping [algorithms/tfhe/keys.py 71](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L71-L71)
* **`ks_t` and `ks_base_bit`**: Used to construct `LWEBootstrappingKeyFFT` for key switching during bootstrapping [algorithms/tfhe/keys.py L74-L76](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L74-L76)

All parameter objects are immutable and shared across the secret and cloud keys through the `params` reference.

**Sources:** [algorithms/tfhe/keys.py L36-L79](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L36-L79)

---

## Security Considerations

### Fixed Security Level

The implementation provides only 128-bit security with hardcoded parameters. The comment at line 18 explicitly states: "the parameters are only implemented for about 128bit of security!" [algorithms/tfhe/keys.py

18](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L18-L18)

 There is no mechanism to adjust security levels.

### Standard Deviation Scaling

The noise standard deviations are scaled by √(2/π) via `mul_by_sqrt_two_over_pi()` [algorithms/tfhe/keys.py L20-L21](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L20-L21)

 This scaling factor converts between different standard deviation conventions used in cryptographic literature.

### Parameter Values

The specific parameter choices (N=1024, n=500, etc.) balance security and performance for the 128-bit security target. Larger values would provide higher security but slower operations, while smaller values would reduce security.

**Sources:** [algorithms/tfhe/keys.py L13-L44](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L13-L44)