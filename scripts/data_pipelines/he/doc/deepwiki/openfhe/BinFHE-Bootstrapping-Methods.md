# BinFHE Bootstrapping Methods

> **Relevant source files**
> * [src/binfhe/examples/boolean-multi-input.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-multi-input.cpp)
> * [src/binfhe/include/binfhe-constants.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhe-constants.h)
> * [src/binfhe/include/binfhecontext.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h)
> * [src/binfhe/lib/binfhe-constants-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhe-constants-impl.cpp)
> * [src/binfhe/lib/binfhecontext.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp)

## Purpose and Scope

This page documents the three bootstrapping methods available in OpenFHE's BinFHE system (GINX, AP, and LMKCDEY), the 43 predefined parameter sets optimized for different security levels and use cases, and the mechanisms for generating and using bootstrapping keys. Bootstrapping is the core operation that refreshes noise in BinFHE ciphertexts, enabling unlimited depth circuit evaluation.

For general BinFHE context setup and binary gate operations, see [BinFHE Context and Operations](/pfsongzw/openfhe-development/7.1-binfhe-context-and-operations). For information about switching between CKKS and BinFHE schemes, see [Scheme Switching](/pfsongzw/openfhe-development/7.3-scheme-switching).

**Sources**: [src/binfhe/include/binfhecontext.h L1-L470](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L1-L470)

 [src/binfhe/include/binfhe-constants.h L1-L142](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhe-constants.h#L1-L142)

---

## Bootstrapping Methods Overview

OpenFHE BinFHE supports three bootstrapping methods, each with different performance and security characteristics. These methods determine how the bootstrapping operation refreshes ciphertext noise.

### Method Comparison

| Method | Enum Value | Alternative Name | Description | Key Distribution Support |
| --- | --- | --- | --- | --- |
| **GINX** | `GINX` | CGGI | Chillotti-Gama-Georgieva-Izabachene variant. Default method with broad parameter set support. | `UNIFORM_TERNARY` |
| **AP** | `AP` | DM | Ducas-Micciancio variant. Alternative approach with similar security properties. | `UNIFORM_TERNARY` |
| **LMKCDEY** | `LMKCDEY` | - | Lee-Micciancio-Kim-Choi-Deryabin-Eom-Yoo variant (ia.cr/2022/198). Optimized method supporting Gaussian secret key distributions. | `GAUSSIAN`, `UNIFORM_TERNARY` |

The bootstrapping method is specified when creating the `BinFHEContext` and determines which predefined parameter sets are compatible.

**Sources**: [src/binfhe/include/binfhe-constants.h L113-L121](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhe-constants.h#L113-L121)

 [src/binfhe/lib/binfhe-constants-impl.cpp L201-L217](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhe-constants-impl.cpp#L201-L217)

---

## Predefined Parameter Sets

OpenFHE provides 43 predefined parameter sets organized by security level, method compatibility, and use case. Each parameter set is defined in the `BINFHE_PARAMSET` enum and configured in the internal `paramsMap`.

### Parameter Set Organization

```mermaid
flowchart TD

subgraph Method_Variants ["Method Variants"]
end

subgraph Security_Levels ["Security Levels"]
end

subgraph Special_Purpose ["Special Purpose"]
end

LPF["Low Failure ProbabilityLPF_STD128: 2^-220LPF_STD128Q: 2^-75LPF_STD128_LMKCDEY: 2^-120LPF_STD128Q_LMKCDEY: 2^-120"]
MultiInput["Multi-Input Gates_3 suffix: 3 binary inputs_4 suffix: 4 binary inputs"]
TOY["TOYNo securityTesting only"]
STD128["STD128 Family≥128-bit classical"]
STD192["STD192 Family≥192-bit classical"]
STD256["STD256 Family≥256-bit classical"]
STDQ["Quantum VariantsSTD128Q/192Q/256Q"]
GINX_Sets["GINX/AP CompatibleSTD128, STD128_3, STD128_4STD128Q, STD128Q_3, STD128Q_4STD192, STD192_3, STD192_4STD192Q, STD192Q_3, STD192Q_4STD256, STD256_3, STD256_4STD256Q, STD256Q_3, STD256Q_4"]
LMKCDEY_Sets["LMKCDEY OptimizedSTD128_LMKCDEY, STD128_3_LMKCDEYSTD128Q_LMKCDEY, STD128Q_3_LMKCDEYSTD192_LMKCDEY, STD192_3_LMKCDEYSTD192Q_LMKCDEY, STD192Q_3_LMKCDEYSTD256_LMKCDEY, STD256_3_LMKCDEYSTD256Q_LMKCDEY, STD256Q_3_LMKCDEY"]
```

### Complete Parameter Set Table

The following table lists all 43 parameter sets with their key characteristics:

| Parameter Set | Security Level | Failure Prob | Ring Dim (N) | LWE Dim (n) | Method Compatibility | Key Distribution |
| --- | --- | --- | --- | --- | --- | --- |
| `TOY` | None | 2^-360 | 1024 | 512 | All | `UNIFORM_TERNARY` |
| `MEDIUM` | 108-bit classical | 2^-70 | 2048 | 1024 | All | `UNIFORM_TERNARY` |
| `STD128_AP` | ≥128-bit classical | 2^-50 | 2048 | 1024 | GINX/AP | `UNIFORM_TERNARY` |
| `STD128` | ≥128-bit classical | 2^-40 | 2048 | 1024 | GINX/AP | `UNIFORM_TERNARY` |
| `STD128_3` | ≥128-bit classical | 2^-50 | 2048 | 1024 | GINX/AP | `UNIFORM_TERNARY` |
| `STD128_4` | ≥128-bit classical | 2^-50 | 2048 | 2048 | GINX/AP | `UNIFORM_TERNARY` |
| `STD128Q` | ≥128-bit quantum | 2^-40 | 2048 | 1024 | GINX/AP | `UNIFORM_TERNARY` |
| `STD128Q_3` | ≥128-bit quantum | 2^-50 | 4096 | 2048 | GINX/AP | `UNIFORM_TERNARY` |
| `STD128Q_4` | ≥128-bit quantum | 2^-50 | 4096 | 2048 | GINX/AP | `UNIFORM_TERNARY` |
| `STD192` | ≥192-bit classical | 2^-40 | 4096 | 2048 | GINX/AP | `UNIFORM_TERNARY` |
| `STD192_3` | ≥192-bit classical | 2^-60 | 4096 | 4096 | GINX/AP | `UNIFORM_TERNARY` |
| `STD192_4` | ≥192-bit classical | 2^-70 | 4096 | 4096 | GINX/AP | `UNIFORM_TERNARY` |
| `STD192Q` | ≥192-bit quantum | 2^-80 | 4096 | 1024 | GINX/AP | `UNIFORM_TERNARY` |
| `STD192Q_3` | ≥192-bit quantum | 2^-80 | 4096 | 2048 | GINX/AP | `UNIFORM_TERNARY` |
| `STD192Q_4` | ≥192-bit quantum | 2^-50 | 4096 | 2048 | GINX/AP | `UNIFORM_TERNARY` |
| `STD256` | ≥256-bit classical | 2^-80 | 4096 | 2048 | GINX/AP | `UNIFORM_TERNARY` |
| `STD256_3` | ≥256-bit classical | 2^-70 | 4096 | 2048 | GINX/AP | `UNIFORM_TERNARY` |
| `STD256_4` | ≥256-bit classical | 2^-50 | 4096 | 4096 | GINX/AP | `UNIFORM_TERNARY` |
| `STD256Q` | ≥256-bit quantum | 2^-60 | 4096 | 1024 | GINX/AP | `UNIFORM_TERNARY` |
| `STD256Q_3` | ≥256-bit quantum | 2^-80 | 4096 | 4096 | GINX/AP | `UNIFORM_TERNARY` |
| `STD256Q_4` | ≥256-bit quantum | 2^-50 | 4096 | 4096 | GINX/AP | `UNIFORM_TERNARY` |
| `STD128_LMKCDEY` | ≥128-bit classical | 2^-55 | 2048 | 2048 | LMKCDEY | `GAUSSIAN` |
| `STD128_3_LMKCDEY` | ≥128-bit classical | 2^-40 | 2048 | 2048 | LMKCDEY | `UNIFORM_TERNARY` |
| `STD128_4_LMKCDEY` | ≥128-bit classical | 2^-60 | 2048 | 2048 | LMKCDEY | `UNIFORM_TERNARY` |
| `STD128Q_LMKCDEY` | ≥128-bit quantum | 2^-50 | 2048 | 2048 | LMKCDEY | `GAUSSIAN` |
| `STD128Q_3_LMKCDEY` | ≥128-bit quantum | 2^-45 | 2048 | 2048 | LMKCDEY | `UNIFORM_TERNARY` |
| `STD128Q_4_LMKCDEY` | ≥128-bit quantum | 2^-80 | 4096 | 4096 | LMKCDEY | `UNIFORM_TERNARY` |
| `STD192_LMKCDEY` | ≥192-bit classical | 2^-60 | 4096 | 2048 | LMKCDEY | `GAUSSIAN` |
| `STD192_3_LMKCDEY` | ≥192-bit classical | 2^-60 | 4096 | 4096 | LMKCDEY | `GAUSSIAN` |
| `STD192_4_LMKCDEY` | ≥192-bit classical | 2^-70 | 4096 | 4096 | LMKCDEY | `UNIFORM_TERNARY` |
| `STD192Q_LMKCDEY` | ≥192-bit quantum | 2^-70 | 4096 | 4096 | LMKCDEY | `GAUSSIAN` |
| `STD192Q_3_LMKCDEY` | ≥192-bit quantum | 2^-55 | 4096 | 4096 | LMKCDEY | `GAUSSIAN` |
| `STD192Q_4_LMKCDEY` | ≥192-bit quantum | 2^-70 | 4096 | 4096 | LMKCDEY | `UNIFORM_TERNARY` |
| `STD256_LMKCDEY` | ≥256-bit classical | 2^-50 | 4096 | 2048 | LMKCDEY | `GAUSSIAN` |
| `STD256_3_LMKCDEY` | ≥256-bit classical | 2^-50 | 4096 | 4096 | LMKCDEY | `UNIFORM_TERNARY` |
| `STD256_4_LMKCDEY` | ≥256-bit classical | 2^-60 | 4096 | 4096 | LMKCDEY | `UNIFORM_TERNARY` |
| `STD256Q_LMKCDEY` | ≥256-bit quantum | 2^-60 | 4096 | 4096 | LMKCDEY | `GAUSSIAN` |
| `STD256Q_3_LMKCDEY` | ≥256-bit quantum | 2^-50 | 4096 | 4096 | LMKCDEY | `UNIFORM_TERNARY` |
| `STD256Q_4_LMKCDEY` | ≥256-bit quantum | 2^-45 | 4096 | 4096 | LMKCDEY | `UNIFORM_TERNARY` |
| `LPF_STD128` | ≥128-bit classical | 2^-220 | 2048 | 2048 | GINX/AP | `UNIFORM_TERNARY` |
| `LPF_STD128Q` | ≥128-bit quantum | 2^-75 | 2048 | 2048 | GINX/AP | `UNIFORM_TERNARY` |
| `LPF_STD128_LMKCDEY` | ≥128-bit classical | 2^-120 | 2048 | 2048 | LMKCDEY | `UNIFORM_TERNARY` |
| `LPF_STD128Q_LMKCDEY` | ≥128-bit quantum | 2^-120 | 2048 | 2048 | LMKCDEY | `UNIFORM_TERNARY` |
| `SIGNED_MOD_TEST` | Testing only | 2^-40 | 2048 | 1024 | GINX/AP | `UNIFORM_TERNARY` |

**Sources**: [src/binfhe/include/binfhe-constants.h L48-L96](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhe-constants.h#L48-L96)

 [src/binfhe/lib/binfhecontext.cpp L113-L159](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L113-L159)

---

## Parameter Set Structure

Each parameter set is internally represented by the `BinFHEContextParams` structure, which defines all cryptographic parameters needed for bootstrapping.

### BinFHEContextParams Fields

```mermaid
flowchart TD

Params["BinFHEContextParams"]
RingGSW["Ring GSW ParametersnumberBits: Q bit lengthcyclOrder: 2NgadgetBase: BgbaseRK: base for refresh keynumAutoKeys: for LMKCDEY"]
LWE["LWE ParameterslatticeParam: nmod: qmodKS: key switch modulusbaseKS: base for key switchstdDev: noise std deviation"]
Keys["Key DistributionkeyDist: GAUSSIAN orUNIFORM_TERNARY"]

    Params --> RingGSW
    Params --> LWE
    Params --> Keys
```

| Field | Type | Description |
| --- | --- | --- |
| `numberBits` | `uint32_t` | Bit length of intermediate prime Q for RingGSW/RLWE |
| `cyclOrder` | `uint32_t` | Cyclotomic order (2N where N is ring dimension) |
| `latticeParam` | `uint32_t` | LWE dimension n |
| `mod` | `uint32_t` | Modulus q for additive LWE |
| `modKS` | `uint32_t` | Modulus for key switching (0 means use Q) |
| `stdDev` | `double` | Standard deviation for error distribution (typically 3.19) |
| `baseKS` | `uint32_t` | Base for key switching decomposition |
| `gadgetBase` | `uint32_t` | Gadget base Bg used in bootstrapping |
| `baseRK` | `uint32_t` | Base for refreshing key |
| `numAutoKeys` | `uint32_t` | Number of automorphism keys for LMKCDEY (typically 10) |
| `keyDist` | `SecretKeyDist` | Secret key distribution (`GAUSSIAN` or `UNIFORM_TERNARY`) |

**Example parameter mapping** for `STD128`:

* `numberBits = 27` → Q is 27-bit prime
* `cyclOrder = 2048` → N = 1024
* `latticeParam = 503` → n = 503 (actual implementation uses n=1305)
* `mod = 1024` → q = 1024
* `gadgetBase = 512` → Bg = 512
* `baseRK = 32` → refresh key base = 32

**Sources**: [src/binfhe/include/binfhecontext.h L52-L74](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L52-L74)

 [src/binfhe/lib/binfhecontext.cpp L113-L159](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L113-L159)

---

## Bootstrapping Key Generation

Bootstrapping keys enable the noise refresh operation. The `BTKeyGen` method generates these keys, which include the refresh key (RingGSW accumulator key), switching key (dimension reduction), and optionally a public key.

### BTKeyGen Flow

```mermaid
flowchart TD

Start["BinFHEContext::BTKeyGen(sk, keygenMode)"]
GetParams["Get RingGSWCryptoParams"]
CheckTimeOpt["m_timeOptimizationenabled?"]
GenMultiple["Generate keys formultiple baseG valuesfrom GPowerMap"]
GenSingle["Generate single keywith default baseG"]
Loop["For each baseG in GPowerMap"]
ChangeBase["RGSWParams->Change_BaseG(k)"]
CallKeyGen["m_binfhescheme->KeyGen(m_params, sk, keygenMode)"]
StoreMap["m_BTKey_map[k] = key"]
RestoreBase["Restore original baseG"]
CallKeyGenSingle["m_binfhescheme->KeyGen(m_params, sk, keygenMode)"]
SetDefault["m_BTKey = m_BTKey_map[baseG]"]
KeyStruct["RingGSWBTKey contains:BSkey: RingGSWACCKeyKSkey: LWESwitchingKeyPkey: LWEPublicKey (optional)"]
End["Keys stored in context"]

    Start --> GetParams
    GetParams --> CheckTimeOpt
    CheckTimeOpt --> GenMultiple
    CheckTimeOpt --> GenSingle
    GenMultiple --> Loop
    Loop --> ChangeBase
    ChangeBase --> CallKeyGen
    CallKeyGen --> StoreMap
    StoreMap --> Loop
    Loop --> RestoreBase
    GenSingle --> CallKeyGenSingle
    RestoreBase --> SetDefault
    CallKeyGenSingle --> SetDefault
    SetDefault --> KeyStruct
    KeyStruct --> End
```

### Key Generation Modes

The `keygenMode` parameter in `BTKeyGen` determines what keys are generated:

| Mode | Enum Value | Keys Generated | Use Case |
| --- | --- | --- | --- |
| Symmetric | `SYM_ENCRYPT` | BSkey (refresh), KSkey (switching) | Private key encryption only |
| Public | `PUB_ENCRYPT` | BSkey, KSkey, Pkey (public) | Public key encryption support |

### RingGSWBTKey Structure

The bootstrapping key structure contains three components:

```
struct RingGSWBTKey {
    RingGSWACCKey BSkey;      // Refresh key for accumulator
    LWESwitchingKey KSkey;    // Key switching from (Q,N) to (q,n)
    LWEPublicKey Pkey;        // Optional public key
};
```

**Sources**: [src/binfhe/lib/binfhecontext.cpp L285-L307](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L285-L307)

 [src/binfhe/include/binfhecontext.h L260-L266](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L260-L266)

---

## Bootstrap Operation

The `Bootstrap` method is the core operation that refreshes a ciphertext's noise. It is called automatically by binary gate evaluation methods and can be invoked directly.

### Bootstrap Execution Flow

```mermaid
flowchart TD

Input["LWECiphertext with noise"]
CallBootstrap["BinFHEContext::Bootstrap(ct, extended)"]
Validate["Validate ciphertextis not null"]
Delegate["m_binfhescheme->Bootstrap(m_params, m_BTKey, ct, extended)"]
Method["BootstrappingMethod?"]
GINX_Boot["GINX Bootstrap:1. Blind rotation2. Sample extraction3. Modulus switch"]
AP_Boot["AP Bootstrap:1. Different blind rotation2. Sample extraction3. Modulus switch"]
LMKCDEY_Boot["LMKCDEY Bootstrap:1. Automorphism-based rotation2. Multiple key usage3. Sample extraction4. Modulus switch"]
UseKey["Use m_BTKey.BSkeyfor accumulator"]
UseAutoKeys["Use automorphism keysfrom m_BTKey.BSkey"]
Output["Fresh ciphertextwith refreshed noise"]
Return["Return LWECiphertext"]

    Input --> CallBootstrap
    CallBootstrap --> Validate
    Validate --> Delegate
    Delegate --> Method
    UseKey --> Output
    UseAutoKeys --> Output
    Output --> Return
```

### Bootstrap Method Signatures

```
// Direct bootstrap invocation
LWECiphertext Bootstrap(ConstLWECiphertext& ct, bool extended = false) const;

// Bootstrap is also called internally by binary gates
LWECiphertext EvalBinGate(BINGATE gate, ConstLWECiphertext& ct1, 
                          ConstLWECiphertext& ct2, bool extended = false) const;
```

The `extended` parameter controls whether extended precision is used during the blind rotation phase.

### Integration with Binary Gates

Binary gate evaluation automatically performs bootstrapping:

```mermaid
flowchart TD

Gate["EvalBinGate(AND/OR/XOR/etc.)"]
Combine["Combine inputciphertexts"]
Boot["Bootstrapto refresh noise"]
Result["Output freshciphertext"]

    Gate --> Combine
    Combine --> Boot
    Boot --> Result
```

**Sources**: [src/binfhe/lib/binfhecontext.cpp L324-L328](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L324-L328)

 [src/binfhe/lib/binfhecontext.cpp L309-L322](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L309-L322)

 [src/binfhe/include/binfhecontext.h L318-L323](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L318-L323)

---

## Dynamic Bootstrapping Optimization

OpenFHE supports dynamic bootstrapping optimization for operations that require multiple bootstraps with different gadget bases. This is controlled by the `m_timeOptimization` flag.

### Time Optimization Architecture

```mermaid
flowchart TD

subgraph Key_Map_Structure ["Key Map Structure"]
end

subgraph Optimized_Mode ["Optimized Mode"]
end

subgraph Standard_Mode ["Standard Mode"]
end

Standard["m_timeOptimization = false"]
SingleKey["Single m_BTKeywith default baseG"]
SingleBoot["All bootstraps usesame key"]
Optimized["m_timeOptimization = true"]
MultiKey["m_BTKey_map storeskeys for multiple baseG"]
SelectKey["Select optimal keybased on operation"]
OptBoot["Use appropriate keyfrom map"]
Map["std::mapm_BTKey_map"]
Entry1["baseG1 -> RingGSWBTKey"]
Entry2["baseG2 -> RingGSWBTKey"]
Entry3["baseGn -> RingGSWBTKey"]

    Optimized --> MultiKey
    MultiKey --> SelectKey
    SelectKey --> OptBoot
    Map --> Entry1
    Map --> Entry2
    Map --> Entry3
    MultiKey --> Map
    Standard --> SingleKey
    SingleKey --> SingleBoot
```

### Usage in EvalSign

The time optimization is particularly beneficial for complex operations like `EvalSign` that require multiple bootstraps:

```
LWECiphertext EvalSign(ConstLWECiphertext& ct, bool schemeSwitch = false);
```

This method internally uses `m_BTKey_map` to select appropriate keys for different stages of the sign evaluation.

### Enabling Time Optimization

Time optimization is enabled through specific `GenerateBinFHEContext` overloads:

```
// Enable time optimization
void GenerateBinFHEContext(BINFHE_PARAMSET set, bool arbFunc, 
                          uint32_t logQ = 11, uint32_t N = 0,
                          BINFHE_METHOD method = GINX, 
                          bool timeOptimization = true);  // Enable here
```

When enabled and `logQ != 11`, multiple bootstrapping keys are generated with different gadget bases from the `GPowerMap` defined in `RingGSWCryptoParams`.

**Sources**: [src/binfhe/lib/binfhecontext.cpp L292-L306](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L292-L306)

 [src/binfhe/lib/binfhecontext.cpp L359-L364](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L359-L364)

 [src/binfhe/include/binfhecontext.h L462-L465](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L462-L465)

---

## Context Creation with Parameter Sets

The `GenerateBinFHEContext` method has three overloads for creating contexts with different parameter specifications.

### Context Generation Methods

#### 1. Using Predefined Parameter Set

```
void GenerateBinFHEContext(BINFHE_PARAMSET set, BINFHE_METHOD method = GINX);
```

**Example**:

```
BinFHEContext cc;
cc.GenerateBinFHEContext(STD128, GINX);  // Use predefined STD128 parameters
```

This is the recommended method for most users. It automatically configures all parameters based on the selected set.

#### 2. Using Custom logQ and Ring Dimension

```
void GenerateBinFHEContext(BINFHE_PARAMSET set, bool arbFunc, 
                          uint32_t logQ = 11, uint32_t N = 0,
                          BINFHE_METHOD method = GINX, 
                          bool timeOptimization = false);
```

**Parameters**:

* `set`: Base parameter set (currently only `STD128` and `TOY` supported)
* `arbFunc`: If true, sets q = N (for arbitrary function evaluation); if false, q = 2N
* `logQ`: Logarithm of ciphertext modulus (11 to 29)
* `N`: Ring dimension override (0 for automatic selection based on security)
* `timeOptimization`: Enable dynamic bootstrapping optimization

**Example**:

```
BinFHEContext cc;
cc.GenerateBinFHEContext(STD128, false, 15, 2048, GINX, true);
```

#### 3. Using Custom BinFHEContextParams

```
void GenerateBinFHEContext(const BinFHEContextParams& params, 
                          BINFHE_METHOD method = GINX);
```

This provides full control over all parameters. Advanced users can specify exact values for all cryptographic parameters.

### Parameter Set Compatibility Checking

The `isMethodCompatible` function validates that the selected method and parameter set are compatible:

```
void isMethodCompatible(BINFHE_METHOD m, BINFHE_PARAMSET p);
```

* LMKCDEY method requires `*_LMKCDEY` parameter sets
* GINX/AP methods require non-LMKCDEY parameter sets

**Sources**: [src/binfhe/lib/binfhecontext.cpp L107-L179](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L107-L179)

 [src/binfhe/lib/binfhecontext.cpp L55-L105](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L55-L105)

 [src/binfhe/lib/binfhe-constants-impl.cpp L266-L330](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhe-constants-impl.cpp#L266-L330)

---

## Complete Bootstrap Workflow Example

The following diagram shows the complete workflow from context creation to bootstrap execution:

```

```

**Sources**: [src/binfhe/lib/binfhecontext.cpp L45-L194](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L45-L194)

 [src/binfhe/lib/binfhecontext.cpp L196-L307](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L196-L307)

 [src/binfhe/lib/binfhecontext.cpp L324-L328](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L324-L328)

---

## Method-Specific Characteristics

### GINX (CGGI) Method

* **Default method** recommended for most applications
* Compatible with all non-LMKCDEY parameter sets
* Uses `UNIFORM_TERNARY` key distribution
* Efficient blind rotation using RingGSW accumulator
* Well-studied security properties

### AP (DM) Method

* Alternative to GINX with similar security and performance
* Compatible with same parameter sets as GINX
* Uses different accumulator update strategy
* Can be more efficient for certain parameter choices

### LMKCDEY Method

* Optimized method from recent research (ia.cr/2022/198)
* Supports both `GAUSSIAN` and `UNIFORM_TERNARY` key distributions
* Requires 10 automorphism keys (`numAutoKeys = 10`)
* Can provide better performance for specific operations
* Compatible only with `*_LMKCDEY` parameter sets
* Uses automorphism-based techniques for rotation

**Sources**: [src/binfhe/include/binfhe-constants.h L113-L121](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhe-constants.h#L113-L121)

 [src/binfhe/lib/binfhecontext.cpp L113-L159](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L113-L159)

---

## Serialization Support

Bootstrapping keys can be serialized for storage and transmission:

```
// Get keys for serialization
const RingGSWACCKey& GetRefreshKey() const;
const LWESwitchingKey& GetSwitchKey() const;
const LWEPublicKey& GetPublicKey() const;

// Load keys after deserialization
void BTKeyLoad(const RingGSWBTKey& key);
void BTKeyMapLoadSingleElement(uint32_t baseG, const RingGSWBTKey& key);

// Clear keys
void ClearBTKeys();
```

The context itself can be serialized, storing the parameter configuration but not the keys:

```
template <class Archive>
void save(Archive& ar, std::uint32_t const version) const {
    ar(::cereal::make_nvp("params", m_params));
}
```

Keys must be serialized separately from the context.

**Sources**: [src/binfhe/include/binfhecontext.h L142-L295](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L142-L295)

 [src/binfhe/include/binfhecontext.h L410-L430](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L410-L430)