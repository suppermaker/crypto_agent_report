# TFHE Cryptosystem

> **Relevant source files**
> * [algorithms/tfhe/__init__.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/__init__.py)
> * [algorithms/tfhe/boot_gates.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py)
> * [algorithms/tfhe/keys.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py)
> * [algorithms/tfhe/lwe.py](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe.py)

## Purpose and Scope

This document provides an overview of the TFHE (Fast Fully Homomorphic Encryption over the Torus) implementation in the py-he repository. TFHE is a fully homomorphic encryption scheme that enables arbitrary boolean circuit evaluation on encrypted data through a complete set of logic gates and bootstrapping operations.

This page covers the system architecture, core concepts, message encoding, and the relationships between TFHE components. For detailed documentation of specific subsystems, see:

* Key generation, parameters, and encryption/decryption: [TFHE Key Management and Parameters](/pfsongzw/py-he/4.1-tfhe-key-management-and-parameters)
* LWE cryptographic primitives: [TFHE LWE Primitives](/pfsongzw/py-he/4.2-tfhe-lwe-primitives)
* Bootstrapping mechanism: [TFHE Bootstrapping](/pfsongzw/py-he/4.3-tfhe-bootstrapping)
* Boolean logic gates: [TFHE Homomorphic Gates](/pfsongzw/py-he/4.4-tfhe-homomorphic-gates)
* Polynomial operations and FFT: [TFHE Polynomial Operations](/pfsongzw/py-he/4.5-tfhe-polynomial-operations)
* Torus arithmetic utilities: [TFHE Numeric Functions](/pfsongzw/py-he/4.6-tfhe-numeric-functions)

**Sources:** [algorithms/tfhe/__init__.py L1-L9](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/__init__.py#L1-L9)

## System Overview

TFHE is a fully homomorphic encryption scheme that operates on encrypted boolean values. Unlike NTRU (which only supports encryption/decryption) and Paillier (which only supports addition), TFHE enables unlimited homomorphic operations on encrypted data by implementing a complete set of boolean logic gates with bootstrapping to refresh noise after each operation.

### Key Capabilities

| Capability | Description |
| --- | --- |
| **Input Data Type** | Boolean arrays (`numpy.ndarray` of `numpy.bool_`) |
| **Message Space** | ±1/8 encoding in Torus32 (32-bit modular integers) |
| **Supported Operations** | All boolean gates: NAND, OR, AND, XOR, XNOR, NOT, NOR, MUX, and variants |
| **Noise Management** | Bootstrapping after each gate operation to refresh noise |
| **Encryption Type** | Symmetric encryption using LWE (Learning With Errors) |
| **Unlimited Computation** | Yes - bootstrapping enables arbitrary circuit depth |
| **Security Level** | 128-bit security parameters |

**Sources:** [algorithms/tfhe/keys.py L13-L44](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L13-L44)

 [algorithms/tfhe/boot_gates.py L22-L353](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L22-L353)

## Architecture Overview

The TFHE system is organized into seven modules, each handling a specific aspect of the cryptographic system:

```mermaid
flowchart TD

INIT["init.pyExports: tfhe_key_pair, tfhe_encrypt,tfhe_decrypt, empty_ciphertext,CONSTANT, MUX, XNOR"]
KEYS["keys.pyClasses: TFHEParameters,TFHESecretKey, TFHECloudKeyFunctions: tfhe_key_pair,tfhe_encrypt, tfhe_decrypt"]
GATES["boot_gates.pyFunctions: NAND, OR, AND,XOR, XNOR, NOT, NOR,MUX, ANDNY, ANDYN,ORNY, ORYN, COPY, CONSTANT"]
LWE["lwe.pyClasses: LWEParams, LWEKey,LWESampleArray, LWEKeySwitchKeyFunctions: lwe_sym_encrypt,lwe_phase, lwe_key_switch"]
BOOT["lwe_bootstrapping.pyClasses: LWEBootstrappingKeyFFTFunctions: tfhe_bootstrap_fft,tfhe_bootstrap_wo_ks_fft"]
TGSW["tgsw.pyClasses: TGSWParams, TGSWKey,TGSWSampleFFT"]
TLWE["tlwe.pyClasses: TLWEParams, TLWEKey,TLWESampleFFT"]
POLY["polynomials.pyClasses: IntPolynomial,TorusPolynomial,LagrangeHalfCPolynomialFunctions: FFT, IFFT"]
NUM["numeric_functions.pyFunctions: mod_switch_to_torus32,rand_gaussian_torus32,rand_uniform_torus32"]

    INIT --> KEYS
    INIT --> GATES
    KEYS --> LWE
    KEYS --> TGSW
    GATES --> LWE
    GATES --> BOOT
    TGSW --> POLY
    TLWE --> POLY
    LWE --> NUM
    BOOT --> NUM
subgraph Mathematical_Utilities ["Mathematical Utilities"]
    POLY
    NUM
    POLY --> NUM
end

subgraph Cryptographic_Primitives ["Cryptographic Primitives"]
    LWE
    BOOT
    TGSW
    TLWE
    BOOT --> LWE
    BOOT --> TGSW
    BOOT --> TLWE
    TGSW --> TLWE
end

subgraph Application_Layer ["Application Layer"]
    KEYS
    GATES
end

subgraph Public_API_Layer ["Public API Layer"]
    INIT
end
```

**Sources:** [algorithms/tfhe/__init__.py L1-L9](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/__init__.py#L1-L9)

 [algorithms/tfhe/keys.py L1-L106](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L1-L106)

 [algorithms/tfhe/boot_gates.py L1-L353](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L1-L353)

 [algorithms/tfhe/lwe.py L1-L316](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe.py#L1-L316)

## Core Cryptographic Components

### Module Responsibilities

```mermaid
flowchart TD

USER["User Application"]
KEYPAIR["tfhe_key_pair()Generate keys"]
ENCRYPT["tfhe_encrypt()Boolean array → LWESampleArray"]
DECRYPT["tfhe_decrypt()LWESampleArray → Boolean array"]
NAND_GATE["NAND(bk, result, ca, cb)"]
OR_GATE["OR(bk, result, ca, cb)"]
XOR_GATE["XOR(bk, result, ca, cb)"]
MUX_GATE["MUX(bk, result, a, b, c)"]
BOOTSTRAP["tfhe_bootstrap_fft()Refresh noise in ciphertext"]
LWE_ENC["lwe_sym_encrypt()Symmetric LWE encryption"]
LWE_PHASE["lwe_phase()Compute decryption phase"]
KEY_SWITCH["lwe_key_switch()Transform key domain"]

    USER --> KEYPAIR
    USER --> ENCRYPT
    USER --> DECRYPT
subgraph lwepy__Base_Encryption ["lwe.py - Base Encryption"]
    LWE_ENC
    LWE_PHASE
    KEY_SWITCH
end

subgraph lwe_bootstrappingpy__Noise_Refresh ["lwe_bootstrapping.py - Noise Refresh"]
    BOOTSTRAP
end

subgraph boot_gatespy__Logic_Gates ["boot_gates.py - Logic Gates"]
    NAND_GATE
    AND_GATE
    OR_GATE
    XOR_GATE
    MUX_GATE
end

subgraph keyspy__Key_Management ["keys.py - Key Management"]
    KEYPAIR
    ENCRYPT
    DECRYPT
end

subgraph User_Operations ["User Operations"]
    USER
end
```

**Sources:** [algorithms/tfhe/keys.py L67-L106](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L67-L106)

 [algorithms/tfhe/boot_gates.py L22-L353](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L22-L353)

 [algorithms/tfhe/lwe.py L80-L316](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe.py#L80-L316)

## Key Hierarchy and Parameter System

TFHE uses a hierarchical key and parameter system to manage different encryption layers:

```mermaid
flowchart TD

TFHE_PARAMS["TFHEParametersTop-level confign=500, N=1024, k=1"]
LWE_PARAMS["LWEParamsInput/output layern=500"]
TLWE_PARAMS["TLWEParamsAccumulator layerN=1024, k=1"]
TGSW_PARAMS["TGSWParamsBootstrapping keyl=2, bg_bit=10"]
SECRET_KEY["TFHESecretKeyContains: lwe_key, tgsw_key"]
CLOUD_KEY["TFHECloudKeyContains: bk_fft"]
LWE_KEY["LWEKey500-bit binary key"]
TGSW_KEY["TGSWKeyPolynomial key"]
BK_FFT["LWEBootstrappingKeyFFTFFT-form bootstrapping key"]
subgraph Key_Hierarchy ["Key Hierarchy"]
    SECRET_KEY
    CLOUD_KEY
    LWE_KEY
    TGSW_KEY
    BK_FFT
end

subgraph Parameter_Hierarchy ["Parameter Hierarchy"]
    TFHE_PARAMS
    LWE_PARAMS
    TLWE_PARAMS
    TGSW_PARAMS
end
```

### Parameter Values for 128-bit Security

| Parameter | Value | Description |
| --- | --- | --- |
| `n` | 500 | LWE dimension (input/output) |
| `N` | 1024 | TLWE/TGSW polynomial degree |
| `k` | 1 | TLWE ring dimension |
| `bk_l` | 2 | Bootstrapping key decomposition length |
| `bk_bg_bit` | 10 | Bootstrapping key base bits |
| `ks_base_bit` | 2 | Key switching base bits |
| `ks_length` | 8 | Key switching decomposition length |
| `ks_stdev` | 2.85e-5 | Key switching noise standard deviation |
| `bk_stdev` | 7.18e-9 | Bootstrapping key noise standard deviation |

**Sources:** [algorithms/tfhe/keys.py L13-L59](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L13-L59)

## Data Transformation Pipeline

The following diagram shows how data flows through the TFHE system from plaintext to ciphertext and back:

```mermaid
flowchart TD

PLAIN["Boolean Arraynumpy.ndarray[numpy.bool_]"]
ENCODE["mod_switch_to_torus32(1, 8)True → +1/8False → -1/8"]
MU["Torus32 Messages±268435456 (±2^28)"]
LWE_ENC["lwe_sym_encrypt(rng, result,mus, alpha, lwe_key)Add Gaussian noise"]
CIPHER["LWESampleArrayFields: a, b, current_variances"]
GATE_INPUT["LWESampleArray inputsca, cb (message space ±1/8)"]
GATE_PREP["Prepare intermediate:lwe_noiseless_trivial() + lwe_add_to()"]
BOOTSTRAP["tfhe_bootstrap_fft(result,bk_fft, mu, temp_result)Refresh noise"]
GATE_OUTPUT["LWESampleArray resultRefreshed noise, message space ±1/8"]
DECRYPT_IN["LWESampleArray"]
PHASE["lwe_phase(ciphertext, lwe_key)Compute: b - a·s"]
SIGN_CHECK["Sign Check(mu > 0) → True(mu ≤ 0) → False"]
PLAINTEXT_OUT["Boolean Arraynumpy.ndarray[numpy.bool_]"]
subgraph Decryption_Flow ["Decryption Flow"]
    DECRYPT_IN
    PHASE
    SIGN_CHECK
    PLAINTEXT_OUT
end

subgraph Gate_Operations ["Gate Operations"]
    GATE_INPUT
    GATE_PREP
    BOOTSTRAP
    GATE_OUTPUT
end

subgraph Encryption_Flow ["Encryption Flow"]
    PLAIN
    ENCODE
    MU
    LWE_ENC
    CIPHER
    PLAIN --> ENCODE
    ENCODE --> MU
end
```

**Sources:** [algorithms/tfhe/keys.py L82-L102](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L82-L102)

 [algorithms/tfhe/boot_gates.py L22-L44](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L22-L44)

 [algorithms/tfhe/lwe.py L80-L105](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe.py#L80-L105)

## LWE Encryption Scheme

At the core of TFHE is the LWE (Learning With Errors) encryption scheme. An LWE ciphertext encrypting a message `μ` with key `s` consists of:

### LWESampleArray Structure

```mermaid
flowchart TD

A["a: NDArray[Torus32]shape: (batch_size, n)Random uniform values"]
B["b: NDArray[Torus32]shape: (batch_size,)b = μ + a·s + e"]
VAR["current_variances:NDArray[float64]Noise variance tracking"]
FORMULA["b = message + Σ(a[i] × key[i]) + noisewhere noise ~ Gaussian(0, α)"]

    A --> FORMULA
    B --> FORMULA
subgraph Encryption_Formula ["Encryption Formula"]
    FORMULA
end

subgraph LWESampleArray_Components ["LWESampleArray Components"]
    A
    B
    VAR
end
```

### LWE Operations

| Operation | Function | Formula | Variance Change |
| --- | --- | --- | --- |
| **Addition** | `lwe_add_to(result, sample)` | `(a₁+a₂, b₁+b₂)` | `σ₁² + σ₂²` |
| **Subtraction** | `lwe_sub_to(result, sample)` | `(a₁-a₂, b₁-b₂)` | `σ₁² + σ₂²` |
| **Negation** | `lwe_negate(result, sample)` | `(-a, -b)` | `σ²` |
| **Scalar Mult** | `lwe_add_mul_to(result, p, sample)` | `(a₁+p·a₂, b₁+p·b₂)` | `σ₁² + p²σ₂²` |
| **Trivial** | `lwe_noiseless_trivial(result, μ)` | `(0, μ)` | `0` |

**Sources:** [algorithms/tfhe/lwe.py L50-L166](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe.py#L50-L166)

## Message Space and Encoding

TFHE uses a Torus32 representation where messages are encoded in the interval [-1/8, 1/8]:

### Torus32 Encoding

```
# From numeric_functions.py
Torus32 = numpy.int32  # 32-bit signed integer representing a point on the torus

# Encoding boolean values
mu = mod_switch_to_torus32(1, 8)  # Returns 2^28 = 268435456 for True
# True  → +1/8 → +268435456 (in int32)
# False → -1/8 → -268435456 (in int32)
```

### Message Space Properties

| Property | Value | Description |
| --- | --- | --- |
| **Representation** | Torus32 (int32) | 32-bit signed integers mod 2³² |
| **Message Encoding** | ±1/8 | Boolean values encoded as ±2²⁸ |
| **Noise Tolerance** | < 1/16 | Noise must be less than 1/16 for correct decryption |
| **Gate Constants** | Various | NAND: 1/8, AND: -1/8, XOR: 1/4, etc. |
| **Decryption** | Sign of phase | Phase > 0 → True, Phase ≤ 0 → False |

**Sources:** [algorithms/tfhe/numeric_functions.py L1-L100](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/numeric_functions.py#L1-L100)

 [algorithms/tfhe/keys.py L88-L101](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L88-L101)

## Bootstrapping Mechanism

Bootstrapping is the key innovation that enables unlimited homomorphic operations. After each gate operation, noise accumulates in the ciphertext. Bootstrapping refreshes the noise to a low level while preserving the encrypted message.

### Bootstrapping Flow

```mermaid
flowchart TD

INPUT_LWE["LWESampleArrayHigh noise, message space ±1/8LWE dimension n=500"]
ACC["Initialize TLWE accumulatorTorusPolynomial of degree N=1024"]
BK["Use LWEBootstrappingKeyFFTTGSW encryptions in FFT form"]
CMUX["Perform blind rotation:Multiply by X^(a[i]·s[i]) usingCMUX operations on TGSW"]
EXTRACT["Extract LWE samplefrom TLWE result"]
EXTRACTED["Extracted LWEdimension N·k=1024"]
KS["lwe_key_switch(result, ks, sample)Convert to dimension n=500"]
OUTPUT_LWE["LWESampleArrayRefreshed noise, message space ±1/8LWE dimension n=500"]

    EXTRACT --> EXTRACTED
subgraph Output ["Output"]
    OUTPUT_LWE
end

subgraph Key_Switching ["Key Switching"]
    EXTRACTED
    KS
    EXTRACTED --> KS
end

subgraph Blind_Rotation ["Blind Rotation"]
    ACC
    BK
    CMUX
    EXTRACT
    ACC --> BK
    BK --> CMUX
    CMUX --> EXTRACT
end

subgraph Input ["Input"]
    INPUT_LWE
end
```

**Sources:** [algorithms/tfhe/lwe_bootstrapping.py L1-L200](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/lwe_bootstrapping.py#L1-L200)

 (not shown in provided files but referenced)

## Boolean Gate Implementation

All boolean gates in TFHE follow a common pattern:

1. Create intermediate `LWESampleArray`
2. Prepare the gate-specific linear combination using `lwe_noiseless_trivial()` and arithmetic operations
3. Call `tfhe_bootstrap_fft()` to refresh noise
4. Result is a fresh ciphertext with the gate output

### Gate Implementation Pattern

```mermaid
flowchart TD

INPUTS["Inputs: ca, cbLWESampleArray, message ±1/8"]
ALLOC["Allocate temp_result =LWESampleArray(in_out_params)"]
CONST["Set constant:and_const = mod_switch_to_torus32(-1, 8)"]
LINEAR["Linear combination:lwe_noiseless_trivial(temp_result, and_const)lwe_add_to(temp_result, ca)lwe_add_to(temp_result, cb)"]
BOOT["Bootstrap:tfhe_bootstrap_fft(result, bk_fft, mu, temp_result)where mu = mod_switch_to_torus32(1, 8)"]
OUTPUT["Output: resultLWESampleArray, refreshed noise"]
subgraph Gate_Template_Example_AND ["Gate Template Example: AND"]
    INPUTS
    ALLOC
    CONST
    LINEAR
    BOOT
    OUTPUT
    INPUTS --> ALLOC
    ALLOC --> CONST
    CONST --> LINEAR
    LINEAR --> BOOT
    BOOT --> OUTPUT
end
```

### Gate Constant Values

| Gate | Linear Combination | Constant Value |
| --- | --- | --- |
| **AND** | `-1/8 + ca + cb` | `mod_switch_to_torus32(-1, 8)` |
| **OR** | `1/8 + ca + cb` | `mod_switch_to_torus32(1, 8)` |
| **NAND** | `1/8 - ca - cb` | `mod_switch_to_torus32(1, 8)` |
| **NOR** | `-1/8 - ca - cb` | `mod_switch_to_torus32(-1, 8)` |
| **XOR** | `1/4 + 2·ca + 2·cb` | `mod_switch_to_torus32(1, 4)` |
| **XNOR** | `-1/4 - 2·ca - 2·cb` | `mod_switch_to_torus32(-1, 4)` |

**Sources:** [algorithms/tfhe/boot_gates.py L22-L145](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L22-L145)

## Non-Bootstrapped Operations

Some operations do not require bootstrapping as they do not increase noise beyond acceptable levels:

### Noise-Preserving Operations

```mermaid
flowchart TD

NOT_OP["NOT(result, ca)lwe_negate(result, ca)Noise unchanged"]
COPY_OP["COPY(result, ca)lwe_copy(result, ca)Noise unchanged"]
CONST_OP["CONSTANT(result, vals)lwe_noiseless_trivial(result, mus)Zero noise"]
INPUT["LWESampleArray input"]
BOOL_VAL["Boolean value(s)"]
subgraph No_Bootstrapping_Required ["No Bootstrapping Required"]
    NOT_OP
    COPY_OP
    CONST_OP
end
```

**Sources:** [algorithms/tfhe/boot_gates.py L147-L181](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/boot_gates.py#L147-L181)

## Public API Summary

The TFHE module exports a minimal public API through `__init__.py`:

### Exported Functions

| Function | Purpose | Return Type |
| --- | --- | --- |
| `tfhe_key_pair(rng)` | Generate secret and cloud keys | `Tuple[TFHESecretKey, TFHECloudKey]` |
| `tfhe_encrypt(rng, key, message)` | Encrypt boolean array | `LWESampleArray` |
| `tfhe_decrypt(key, ciphertext)` | Decrypt to boolean array | `NDArray[numpy.bool_]` |
| `empty_ciphertext(params, shape)` | Allocate ciphertext | `LWESampleArray` |
| `CONSTANT(result, vals)` | Create constant ciphertext | `None` (modifies result) |
| `MUX(bk, result, a, b, c)` | Multiplexer: `a ? b : c` | `None` (modifies result) |
| `XNOR(bk, result, ca, cb)` | XNOR gate | `None` (modifies result) |

### Typical Usage Pattern

```
import numpy
from algorithms.tfhe import tfhe_key_pair, tfhe_encrypt, tfhe_decrypt
from algorithms.tfhe.boot_gates import AND, OR

# Generate keys
rng = numpy.random.RandomState(seed=42)
secret_key, cloud_key = tfhe_key_pair(rng)

# Encrypt boolean arrays
message_a = numpy.array([True, False, True], dtype=numpy.bool_)
message_b = numpy.array([False, True, True], dtype=numpy.bool_)
ciphertext_a = tfhe_encrypt(rng, secret_key, message_a)
ciphertext_b = tfhe_encrypt(rng, secret_key, message_b)

# Compute AND gate on encrypted data
from algorithms.tfhe import empty_ciphertext
result = empty_ciphertext(secret_key.params, message_a.shape)
AND(cloud_key, result, ciphertext_a, ciphertext_b)

# Decrypt result
plaintext_result = tfhe_decrypt(secret_key, result)
# plaintext_result = [False, False, True]
```

**Sources:** [algorithms/tfhe/__init__.py L1-L9](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/__init__.py#L1-L9)

 [algorithms/tfhe/keys.py L67-L106](https://github.com/pfsongzw/py-he/blob/2c89dd3c/algorithms/tfhe/keys.py#L67-L106)

## Comparison with Other Schemes

| Feature | NTRU | Paillier | TFHE |
| --- | --- | --- | --- |
| **Homomorphic Operations** | None | Addition only | All boolean gates |
| **Operation Depth** | N/A | Limited (noise grows) | Unlimited (bootstrapping) |
| **Encryption Type** | Asymmetric | Asymmetric | Symmetric |
| **Data Type** | Strings | Numbers | Booleans |
| **Primary Use Case** | Secure communication | Secure aggregation | Private computation |
| **Noise Management** | N/A | Noise accumulates | Bootstrapping refreshes |
| **Computational Cost** | Low | Medium | High (due to bootstrapping) |

For comparison with NTRU, see [NTRU Cryptosystem](/pfsongzw/py-he/2-ntru-cryptosystem). For comparison with Paillier, see [Paillier Cryptosystem](/pfsongzw/py-he/3-paillier-cryptosystem).

**Sources:** High-level architecture diagrams and system comparisons