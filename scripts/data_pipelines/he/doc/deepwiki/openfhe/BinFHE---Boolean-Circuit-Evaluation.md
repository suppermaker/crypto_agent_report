# BinFHE - Boolean Circuit Evaluation

> **Relevant source files**
> * [src/binfhe/examples/boolean-multi-input.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-multi-input.cpp)
> * [src/binfhe/examples/boolean-truth-tables.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp)
> * [src/binfhe/include/binfhe-constants.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhe-constants.h)
> * [src/binfhe/include/binfhecontext.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h)
> * [src/binfhe/lib/binfhe-constants-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhe-constants-impl.cpp)
> * [src/binfhe/lib/binfhecontext.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp)
> * [src/pke/examples/README.md](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md)

## Purpose and Scope

This document describes the **BinFHE** system in OpenFHE, which provides Boolean circuit homomorphic encryption for evaluating binary gates on encrypted bits. BinFHE operates independently from the main PKE schemes (CKKS/BFV/BGV) and is optimized for Boolean operations rather than packed arithmetic operations.

**Scope**: This page covers `BinFHEContext` setup, parameter selection, key generation, encryption, binary gate evaluation, and bootstrapping. For scheme switching between CKKS and FHEW to enable hybrid computations, see [Scheme Switching](/pfsongzw/openfhe-development/7.3-scheme-switching). For PKE schemes that operate on packed vectors, see [CKKS](/pfsongzw/openfhe-development/4-ckks-scheme-approximate-arithmetic), [BFV](/pfsongzw/openfhe-development/5-bfv-scheme-exact-integer-arithmetic), and [BGV](/pfsongzw/openfhe-development/6-bgv-scheme-exact-integers-with-pre).

## System Overview

BinFHE implements the FHEW/CGGI family of schemes for fast Boolean circuit evaluation. Unlike PKE schemes that encrypt vectors of values, BinFHE encrypts individual bits or small integers and evaluates gates like AND, OR, XOR, NAND with automatic bootstrapping.

### BinFHE Architecture

```mermaid
flowchart TD

subgraph Operations ["Operations"]
end

subgraph Key_Material ["Key Material"]
end

subgraph Encryption_Schemes ["Encryption Schemes"]
end

subgraph Crypto_Parameters ["Crypto Parameters"]
end

subgraph User_Interface ["User Interface"]
end

Context["BinFHEContextMain entry point"]
ParamSet["BINFHE_PARAMSETTOY/MEDIUM/STD128/STD192/STD256"]
Method["BINFHE_METHODAP/GINX/LMKCDEY"]
BinParams["BinFHECryptoParamsCombines LWE + RingGSW params"]
LWEParams["LWECryptoParamsn, q, qKS, baseKS"]
RGSWParams["RingGSWCryptoParamsN, Q, baseG, baseRK"]
LWEScheme["LWEEncryptionSchemeKeyGen/Encrypt/Decrypt"]
BinScheme["BinFHESchemeBootstrap/EvalBinGate"]
SKn["LWEPrivateKey skdimension n, modulus qKS"]
SKN["LWEPrivateKey skNdimension N, modulus Q"]
PK["LWEPublicKeypublic key encryption"]
BTKeys["RingGSWBTKeyBSkey: refresh keyKSkey: switching keyPkey: public key"]
Encrypt["Encryptsk or pk → LWECiphertext"]
Gates["EvalBinGateAND/OR/XOR/NAND/NORMAJORITY/CMUX"]
Bootstrap["BootstrapNoise refresh"]
FuncEval["EvalFuncArbitrary function via LUT"]

    Context --> ParamSet
    Context --> Method
    ParamSet --> BinParams
    Method --> BinParams
    BinParams --> LWEParams
    BinParams --> RGSWParams
    Context --> LWEScheme
    Context --> BinScheme
    LWEScheme --> SKn
    LWEScheme --> SKN
    LWEScheme --> PK
    BinScheme --> BTKeys
    SKn --> Encrypt
    PK --> Encrypt
    Encrypt --> Gates
    Gates --> Bootstrap
    BTKeys --> Bootstrap
    BTKeys --> Gates
    Bootstrap --> FuncEval
```

**Sources**: [src/binfhe/include/binfhecontext.h L80-L468](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L80-L468)

 [src/binfhe/lib/binfhecontext.cpp L45-L194](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L45-L194)

The system consists of two dimensions and moduli:

* **Small dimension (n, q)**: Used for LWE ciphertexts that are fast to compute with
* **Large dimension (N, Q)**: Used for RingGSW/RLWE during bootstrapping

## Context Generation and Parameter Sets

### Predefined Parameter Sets

BinFHE provides 43 predefined parameter sets balancing security, performance, and failure probability. Parameter sets are specified using the `BINFHE_PARAMSET` enum.

| Parameter Set | Security Level | Ring Dim (N) | Lattice Param (n) | Failure Prob | Notes |
| --- | --- | --- | --- | --- | --- |
| `TOY` | None | 1024 | 64 | ~2^-360 | Testing only |
| `MEDIUM` | 108-bit classical | 2048 | 422 | ~2^-70 | - |
| `STD128` | 128-bit classical | 2048 | 503 | ~2^-40 | Default GINX |
| `STD128_3` | 128-bit classical | 2048 | 595 | ~2^-50 | 3 binary inputs |
| `STD128_4` | 128-bit classical | 2048 | 595 | ~2^-50 | 4 binary inputs |
| `STD128Q` | 128-bit quantum | 2048 | 534 | ~2^-40 | Quantum-resistant |
| `STD192` | 192-bit classical | 4096 | 790 | ~2^-40 | - |
| `STD256` | 256-bit classical | 4096 | 1076 | ~2^-80 | - |
| `STD128_LMKCDEY` | 128-bit classical | 2048 | 447 | ~2^-55 | LMKCDEY method |
| `LPF_STD128` | 128-bit classical | 2048 | 556 | ~2^-220 | Lower failure prob |

**Full parameter set table**: See [src/binfhe/lib/binfhecontext.cpp L113-L159](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L113-L159)

 for all 43 parameter sets with detailed configurations.

**Sources**: [src/binfhe/include/binfhe-constants.h L49-L96](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhe-constants.h#L49-L96)

 [src/binfhe/lib/binfhecontext.cpp L113-L159](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L113-L159)

### Context Generation Methods

`BinFHEContext` provides three overloaded `GenerateBinFHEContext` methods:

#### Method 1: Predefined Parameter Set (Recommended)

```

```

This is the simplest and recommended approach for most users. It selects from the 43 predefined parameter sets.

**Example**:

```

```

**Sources**: [src/binfhe/lib/binfhecontext.cpp L107-L179](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L107-L179)

 [src/binfhe/examples/boolean-truth-tables.cpp L42-L50](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp#L42-L50)

#### Method 2: Custom Configuration with Dynamic Parameters

```

```

This method allows customization while still using a base parameter set. Parameters:

* `arbFunc`: If `true`, sets `q = N` (for arbitrary function evaluation via LUT); if `false`, sets `q = 2*N` (maximum plaintext space)
* `logQ`: Logarithm of input ciphertext modulus (11-29 supported)
* `N`: Ring dimension override (0 uses security-based minimum)
* `timeOptimization`: Enable dynamic bootstrapping technique

**Sources**: [src/binfhe/lib/binfhecontext.cpp L55-L105](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L55-L105)

#### Method 3: Fully Custom Parameters (Advanced Users)

```

```

For experts who need full control over all parameters. The `BinFHEContextParams` struct contains:

```

```

**Sources**: [src/binfhe/lib/binfhecontext.cpp L45-L53](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L45-L53)

 [src/binfhe/lib/binfhecontext.cpp L181-L194](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L181-L194)

 [src/binfhe/include/binfhecontext.h L52-L74](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L52-L74)

### Bootstrapping Methods

```mermaid
flowchart TD

subgraph Compatibility ["Compatibility"]
end

subgraph BINFHE_METHOD_Options ["BINFHE_METHOD Options"]
end

AP["AP(Ducas-Micciancio)Original FHEW"]
GINX["GINX(CGGI variant)Faster, default"]
LMKCDEY["LMKCDEY(Lee et al.)Requires GAUSSIAN secretsor specific param sets"]
StdSets["Standard SetsTOY, MEDIUM, STD128*,STD192*, STD256*,LPF_STD128*"]
LMKSets["LMKCDEY SetsSTD128_LMKCDEY,STD192_LMKCDEY,STD256_LMKCDEY, etc."]

    AP --> StdSets
    GINX --> StdSets
    LMKCDEY --> LMKSets
```

**Method compatibility**: The `isMethodCompatible` function enforces that LMKCDEY requires parameter sets ending in `_LMKCDEY`, while AP and GINX work with standard parameter sets.

**Sources**: [src/binfhe/include/binfhe-constants.h L115-L121](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhe-constants.h#L115-L121)

 [src/binfhe/lib/binfhe-constants-impl.cpp L266-L330](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhe-constants-impl.cpp#L266-L330)

## Key Generation

### Key Generation Flow

```mermaid
flowchart TD

Start["BinFHEContextwith parameters"]
KeyGenChoice["Key Type?"]
SecretKey["KeyGen()→ LWEPrivateKey skdimension n, modulus qKS"]
KeyPair["KeyGenPair()→ LWEKeyPair"]
SK["sk: LWEPrivateKeydimension n"]
PK["pk: LWEPublicKeyfor public encryption"]
BootKey["BTKeyGen(sk)Generate bootstrapping keys"]
BTKeyStruct["RingGSWBTKey stored in contextContains:"]
BSKey["BSkey: RingGSWACCKeyRefresh key for bootstrap"]
KSKey["KSkey: LWESwitchingKeySwitch from (N,Q) to (n,q)"]
PKKey["Pkey: LWEPublicKeyFor public key encryption"]

    Start --> KeyGenChoice
    KeyGenChoice --> SecretKey
    KeyGenChoice --> KeyPair
    KeyPair --> SK
    KeyPair --> PK
    SecretKey --> BootKey
    SK --> BootKey
    BootKey --> BTKeyStruct
    BTKeyStruct --> BSKey
    BTKeyStruct --> KSKey
    BTKeyStruct --> PKKey
```

**Sources**: [src/binfhe/include/binfhecontext.h L182-L266](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L182-L266)

 [src/binfhe/lib/binfhecontext.cpp L196-L307](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L196-L307)

### Key Generation Methods

#### Secret Key Generation

```

```

The secret key distribution is determined by the `keyDist` parameter:

* `UNIFORM_TERNARY`: Elements in {-1, 0, 1} (default for most parameter sets)
* `GAUSSIAN`: Gaussian distribution (required for LMKCDEY parameter sets)

**Key generation logic**: [src/binfhe/lib/binfhecontext.cpp L196-L208](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L196-L208)

* If `keyDist == GAUSSIAN`, calls `KeyGenGaussian`
* Otherwise, calls standard `KeyGen`

**Sources**: [src/binfhe/lib/binfhecontext.cpp L196-L208](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L196-L208)

#### Public Key Generation

```

```

Public key encryption is slower than symmetric encryption but doesn't require sharing the secret key.

**Sources**: [src/binfhe/lib/binfhecontext.cpp L210-L218](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L210-L218)

#### Bootstrapping Key Generation

```

```

Generates the bootstrapping keys required for gate evaluation:

* **BSkey (RingGSWACCKey)**: The refresh key used in the accumulator during bootstrapping
* **KSkey (LWESwitchingKey)**: Switches ciphertexts from large dimension (N, Q) to small dimension (n, q)
* **Pkey (LWEPublicKey)**: Public key if `keygenMode = PUB_ENCRYPT`

The `timeOptimization` flag enables dynamic bootstrapping, which precomputes bootstrapping keys for multiple gadget bases and stores them in `m_BTKey_map`.

**Sources**: [src/binfhe/lib/binfhecontext.cpp L285-L307](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L285-L307)

 [src/binfhe/include/binfhecontext.h L260-L266](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L260-L266)

#### Key Switching Key Generation

```

```

Generates a switching key to convert ciphertexts from one secret key to another. This is used internally in `SwitchCTtoqn` to convert from (N, Q) to (n, q).

**Sources**: [src/binfhe/lib/binfhecontext.cpp L276-L283](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L276-L283)

### Key Storage and Serialization

Bootstrapping keys are stored in the context:

* `m_BTKey`: Primary bootstrapping key structure
* `m_BTKey_map`: Map from gadget base to bootstrapping keys (for time optimization)

**Key access methods**:

```

```

**Key loading and clearing**:

```

```

**Sources**: [src/binfhe/include/binfhecontext.h L142-L295](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L142-L295)

## Encryption and Decryption

### Encryption Methods

```mermaid
flowchart TD

Plain["PlaintextLWEPlaintext m(bit or small integer)"]
EncChoice["EncryptionMethod?"]
SymEnc["Encrypt(sk, m, output, p, mod)Symmetric encryption"]
PubEnc["Encrypt(pk, m, output, p, mod)Public key encryption"]
CT1["LWECiphertextdimension n, modulus q"]
CTN["LWECiphertextdimension N, modulus Q"]
OutputChoice["output flag?"]
KeepLarge["Keep (N, Q)for bootstrapping"]
Switch["SwitchCTtoqn(KSkey, ct)Switch to (n, q)"]
CT2["LWECiphertextdimension n, modulus q"]
Result["Encrypted Result"]

    Plain --> EncChoice
    EncChoice --> SymEnc
    EncChoice --> PubEnc
    SymEnc --> CT1
    PubEnc --> CTN
    CTN --> OutputChoice
    OutputChoice --> KeepLarge
    OutputChoice --> Switch
    Switch --> CT2
    CT1 --> Result
    KeepLarge --> Result
    CT2 --> Result
```

**Sources**: [src/binfhe/lib/binfhecontext.cpp L220-L252](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L220-L252)

### Encryption Parameters

```

```

**Parameters**:

* `m`: Plaintext value (integer)
* `output`:
* `SMALL_DIM` (default): Produce ciphertext with dimension n, modulus q
* `LARGE_DIM`: Produce ciphertext with dimension N, modulus Q (for public key encryption)
* `p`: Plaintext modulus (default 4 for binary operations, can be higher for multi-input gates)
* `mod`: Ciphertext modulus override (default 0 uses parameter q or Q)

**Plaintext modulus requirements**:

* Binary gates (AND, OR, XOR, etc.): `p = 4` (default)
* 3-input gates (AND3, OR3): `p = 6` (must be ≥ 2 × num_inputs)
* 4-input gates (AND4, OR4): `p = 8` (must be ≥ 2 × num_inputs)
* MAJORITY and CMUX: `p = 4` (special case, doesn't need higher modulus)

**Sources**: [src/binfhe/lib/binfhecontext.cpp L220-L252](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L220-L252)

 [src/binfhe/examples/boolean-multi-input.cpp L63-L65](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-multi-input.cpp#L63-L65)

### Dimension Switching

```

```

Converts a ciphertext from large dimension (N, Q) to small dimension (n, q). This is performed automatically when encrypting with public key and `output = SMALL_DIM`. The method uses the key switching key (KSkey) generated during `BTKeyGen`.

**Sources**: [src/binfhe/lib/binfhecontext.cpp L254-L264](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L254-L264)

### Decryption

```

```

Decrypts an LWE ciphertext using the secret key. The plaintext modulus `p` must match the value used during encryption.

**Sources**: [src/binfhe/lib/binfhecontext.cpp L266-L274](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L266-L274)

### Constant Encryption

```

```

Creates a noiseless encryption of a constant Boolean value (0 or 1). This is useful for circuit evaluation when one input is known to be constant.

**Sources**: [src/binfhe/lib/binfhecontext.cpp L336-L338](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L336-L338)

## Binary Gate Evaluation

### Supported Gates

BinFHE supports evaluation of various binary gates on encrypted bits. All gate evaluations automatically perform bootstrapping to refresh the noise.

#### Two-Input Gates

```

```

| Gate | Operation | Truth Table (0,0 / 0,1 / 1,0 / 1,1) |
| --- | --- | --- |
| `AND` | Conjunction | 0 / 0 / 0 / 1 |
| `OR` | Disjunction | 0 / 1 / 1 / 1 |
| `NAND` | Negated AND | 1 / 1 / 1 / 0 |
| `NOR` | Negated OR | 1 / 0 / 0 / 0 |
| `XOR` | Exclusive OR | 0 / 1 / 1 / 0 |
| `XNOR` | Negated XOR | 1 / 0 / 0 / 1 |
| `XOR_FAST` | Optimized XOR | Same as XOR |
| `XNOR_FAST` | Optimized XNOR | Same as XNOR |

**Sources**: [src/binfhe/include/binfhe-constants.h

126](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhe-constants.h#L126-L126)

 [src/binfhe/lib/binfhecontext.cpp L309-L317](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L309-L317)

#### Multi-Input Gates

```

```

| Gate | Inputs | Operation | Plaintext Modulus Required |
| --- | --- | --- | --- |
| `MAJORITY` | 3 | Returns 1 if ≥2 inputs are 1 | p = 4 |
| `AND3` | 3 | Conjunction of 3 inputs | p = 6 |
| `OR3` | 3 | Disjunction of 3 inputs | p = 6 |
| `AND4` | 4 | Conjunction of 4 inputs | p = 8 |
| `OR4` | 4 | Disjunction of 4 inputs | p = 8 |
| `CMUX` | 3 | Controlled multiplexer: `(ct[0] ? ct[1] : ct[2])` | p = 4 |

**Important**: For AND3, OR3, AND4, OR4 gates, the plaintext modulus must be set to `p = 2 * num_inputs` during encryption. MAJORITY and CMUX only require the default `p = 4`.

**Sources**: [src/binfhe/lib/binfhecontext.cpp L319-L322](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L319-L322)

 [src/binfhe/examples/boolean-multi-input.cpp L63-L93](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-multi-input.cpp#L63-L93)

#### Unary Operations

```

```

Evaluates logical NOT. This operation does not require bootstrapping as it only negates the ciphertext.

**Sources**: [src/binfhe/lib/binfhecontext.cpp L330-L334](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L330-L334)

### Gate Evaluation Flow

```mermaid
flowchart TD

CT1["LWECiphertext ct1"]
Gate["EvalBinGate(gate, ct1, ct2)"]
CT2["LWECiphertext ct2"]
Compute["Compute gate operation(addition/subtraction)"]
Bootstrap["Bootstrap(result)Noise refresh"]
AccPhase["Accumulator PhaseUse RingGSW refresh key"]
ModSwitch["Modulus Switching"]
KSPhase["Key Switching PhaseUse LWE switching key"]
Result["LWECiphertext result(n, q) with fresh noise"]

    CT1 --> Gate
    CT2 --> Gate
    Gate --> Compute
    Compute --> Bootstrap
    Bootstrap --> AccPhase
    AccPhase --> ModSwitch
    ModSwitch --> KSPhase
    KSPhase --> Result
```

**Sources**: [src/binfhe/lib/binfhecontext.cpp L309-L322](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L309-L322)

### Truth Tables Example

The following demonstrates all two-input gates:

| ct1 | ct2 | AND | OR | NAND | NOR | XOR | XNOR |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 0 | 0 | 1 | 1 | 0 | 1 |
| 0 | 1 | 0 | 1 | 1 | 0 | 1 | 0 |
| 1 | 0 | 0 | 1 | 1 | 0 | 1 | 0 |
| 1 | 1 | 1 | 1 | 0 | 0 | 0 | 1 |

See [src/binfhe/examples/boolean-truth-tables.cpp L40-L194](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp#L40-L194)

 for a complete working example that prints truth tables for all gates.

**Sources**: [src/binfhe/examples/boolean-truth-tables.cpp L78-L191](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp#L78-L191)

## Bootstrapping

### Bootstrapping Overview

Bootstrapping is the process of refreshing a noisy ciphertext by homomorphically decrypting and re-encrypting it. In BinFHE, bootstrapping is automatically performed during gate evaluation, but can also be called explicitly.

```

```

This method refreshes the noise in a ciphertext without performing any operation.

**Sources**: [src/binfhe/lib/binfhecontext.cpp L324-L328](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L324-L328)

### Bootstrapping Method Comparison

```mermaid
flowchart TD

subgraph LMKCDEY ["LMKCDEY"]
end

subgraph GINX_CGGI ["GINX (CGGI)"]
end

subgraph AP_DucasMicciancio ["AP (Ducas-Micciancio)"]
end

LMK_Desc["Lee-Micciancio-Kim-Choi-Deryabin-Eom-Yoo (2022)Uses automorphism keys"]
LMK_Perf["Performance: Optimized forspecific parameter setsRequires GAUSSIAN secretsor *_LMKCDEY param sets"]
LMK_Keys["numAutoKeys: 10Automorphism keys generated"]
GINX_Desc["Improved FHEWGINX accumulatorMost common choice"]
GINX_Perf["Performance: FastNoise: ExcellentDefault method"]
AP_Desc["Original FHEW methodAP accumulator"]
AP_Perf["Performance: ModerateNoise: Good"]
```

**Method selection**: Set during context generation:

```

```

**Sources**: [src/binfhe/include/binfhe-constants.h L115-L121](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhe-constants.h#L115-L121)

 [src/binfhe/lib/binfhecontext.cpp L107-L110](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L107-L110)

### Bootstrapping Keys Structure

The `RingGSWBTKey` structure contains all keys needed for bootstrapping:

```mermaid
flowchart TD

BTKey["RingGSWBTKey"]
BSkey["BSkey: RingGSWACCKeyRefresh/Accumulator keyEnables blind rotation"]
KSkey["KSkey: LWESwitchingKeyKey switching keyConverts (N,Q) to (n,q)"]
Pkey["Pkey: LWEPublicKeyPublic keyFor public encryption"]
Context["BinFHEContext"]
m_BTKey["m_BTKeyPrimary bootstrapping key"]
m_BTKey_map["m_BTKey_mapMap: baseG → RingGSWBTKeyFor time optimization"]

    BTKey --> BSkey
    BTKey --> KSkey
    BTKey --> Pkey
```

**Time optimization**: When enabled, multiple bootstrapping keys are generated for different gadget bases and stored in `m_BTKey_map`. This allows the system to choose the optimal base for each operation.

**Sources**: [src/binfhe/lib/binfhecontext.cpp L285-L307](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L285-L307)

 [src/binfhe/include/binfhecontext.h L459-L462](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L459-L462)

### Bootstrapping Process

The bootstrapping operation involves:

1. **Accumulator Phase**: Use RingGSW refresh key (BSkey) to perform blind rotation on an accumulator
2. **Modulus Switching**: Switch from large modulus Q to small modulus q
3. **Key Switching**: Convert from large dimension N to small dimension n using KSkey

This process refreshes the noise while preserving the encrypted plaintext value.

**Sources**: [src/binfhe/lib/binfhecontext.cpp L324-L328](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L324-L328)

## Advanced Operations

### Arbitrary Function Evaluation

```

```

Evaluates an arbitrary function on an encrypted value using a Look-Up Table (LUT). This is a form of functional bootstrapping where the function is encoded in the accumulator.

**LUT Generation**:

```

```

Generates a LUT for a given function `f` that maps plaintext values modulo `p`. The plaintext modulus `p` must be a power of 2.

**Requirements**:

* The context must be generated with `arbFunc = true` to enable arbitrary function evaluation
* This sets `q = N` instead of `q = 2*N` for proper function encoding

**Sources**: [src/binfhe/lib/binfhecontext.cpp L340-L387](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L340-L387)

 [src/binfhe/include/binfhecontext.h L326-L342](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L326-L342)

### Sign Evaluation

```

```

Evaluates the sign function over large precisions. The `schemeSwitch` flag indicates whether the result should be compatible with scheme switching to CKKS.

This operation uses multiple bootstrapping operations with different gadget bases when time optimization is enabled.

**Sources**: [src/binfhe/lib/binfhecontext.cpp L359-L364](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L359-L364)

### Floor Evaluation

```

```

Evaluates a round-down (floor) function on an encrypted value. The `roundbits` parameter specifies how many bits to round.

**Sources**: [src/binfhe/lib/binfhecontext.cpp L346-L357](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L346-L357)

### Ciphertext Decomposition

```

```

Decomposes a ciphertext into multiple ciphertexts, each encrypting individual bits or components of the original value. Uses the bootstrapping key map for optimization.

**Sources**: [src/binfhe/lib/binfhecontext.cpp L366-L370](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L366-L370)

### Advanced Operations Flow

```mermaid
flowchart TD

CT["LWECiphertextInput"]
OpChoice["Operation?"]
FuncSetup["Setup LUTGenerateLUTviaFunction"]
EvalFunc["EvalFunc(ct, LUT)Functional bootstrap"]
SignOp["EvalSign(ct)Multiple bootstrapswith different bases"]
FloorOp["EvalFloor(ct, bits)Round down operation"]
DecompOp["EvalDecomp(ct)Bit-wise decomposition"]
Result["LWECiphertextf(plaintext)"]
ResultVec["Vector ofLWECiphertext"]
Beta["Beta = 128Security parameter"]
BTKeyMap["m_BTKey_mapMultiple gadget bases"]

    CT --> OpChoice
    OpChoice --> FuncSetup
    FuncSetup --> EvalFunc
    OpChoice --> SignOp
    OpChoice --> FloorOp
    OpChoice --> DecompOp
    EvalFunc --> Result
    SignOp --> Result
    FloorOp --> Result
    DecompOp --> ResultVec
    Beta --> EvalFunc
    Beta --> SignOp
    Beta --> FloorOp
    BTKeyMap --> SignOp
    BTKeyMap --> DecompOp
```

**Beta parameter**: The system uses a fixed security parameter β = 128, which determines the noise tolerance. This can be accessed via `GetBeta()` and used in noise calculations.

**Sources**: [src/binfhe/lib/binfhecontext.cpp L340-L370](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L340-L370)

 [src/binfhe/include/binfhecontext.h L442-L447](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L442-L447)

## Parameter Management

### Parameter Structure

```mermaid
flowchart TD

subgraph RingGSW_Parameters ["RingGSW Parameters"]
end

subgraph LWE_Parameters ["LWE Parameters"]
end

BinParams["BinFHECryptoParamsTop-level parameters"]
LWEParams["LWECryptoParamsLWE encryption parameters"]
RGSWParams["RingGSWCryptoParamsBootstrapping parameters"]
n["n: lattice dimensionSmall (64-1305)"]
q["q: ciphertext modulusSmall (512-4096)"]
qKS["qKS: key switching modulus~2^35 or specified"]
baseKS["baseKS: key switch baseDigit decomposition"]
keyDist1["keyDist: secret distributionUNIFORM_TERNARY or GAUSSIAN"]
N["N: ring dimensionLarge (1024-4096)"]
Q["Q: bootstrap modulusLarge prime (2^27-2^50)"]
baseG["baseG: gadget base64-33554432"]
baseRK["baseRK: refresh key base23-64"]
method["method: BINFHE_METHODAP/GINX/LMKCDEY"]
numAuto["numAutoKeys: 10For LMKCDEY"]
keyDist2["keyDist: UNIFORM_TERNARYor GAUSSIAN"]

    BinParams --> LWEParams
    BinParams --> RGSWParams
    LWEParams --> n
    LWEParams --> q
    LWEParams --> qKS
    LWEParams --> baseKS
    LWEParams --> keyDist1
    RGSWParams --> N
    RGSWParams --> Q
    RGSWParams --> baseG
    RGSWParams --> baseRK
    RGSWParams --> method
    RGSWParams --> numAuto
    RGSWParams --> keyDist2
```

**Sources**: [src/binfhe/include/binfhecontext.h L52-L74](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L52-L74)

 [src/binfhe/lib/binfhecontext.cpp L48-L53](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L48-L53)

### Maximum Plaintext Space

```

```

Returns the maximum plaintext modulus supported by the current parameters. This is calculated as:

```
maxPlaintext = q / (2 * beta) = q / 256
```

where β = 128 is the security parameter.

**Sources**: [src/binfhe/include/binfhecontext.h L436-L439](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L436-L439)

### Security Parameter

```

```

Returns the fixed security parameter β = 128, which determines noise tolerance and the relationship between ciphertext modulus and plaintext space.

**Sources**: [src/binfhe/include/binfhecontext.h L445-L447](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L445-L447)

### Parameter Access

```

```

These methods provide access to the underlying parameter objects and scheme implementations.

**Sources**: [src/binfhe/include/binfhecontext.h L390-L408](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L390-L408)

## Serialization

### Context Serialization

`BinFHEContext` supports serialization for saving and loading contexts:

```

```

**Serialized data**: Only the parameters (`m_params`) are serialized. The scheme objects are reconstructed during deserialization.

**Sources**: [src/binfhe/include/binfhecontext.h L410-L423](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L410-L423)

### Key Serialization

Keys can be serialized separately and loaded back into the context:

```

```

**Sources**: [src/binfhe/include/binfhecontext.h L273-L285](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L273-L285)

## Complete Usage Example

### Basic Boolean Circuit Evaluation

```

```

**Sources**: [src/binfhe/examples/boolean-truth-tables.cpp L40-L194](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-truth-tables.cpp#L40-L194)

### Multi-Input Gate Example

```

```

**Sources**: [src/binfhe/examples/boolean-multi-input.cpp L40-L93](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-multi-input.cpp#L40-L93)

## Integration with PKE Schemes

BinFHE operates independently from the PKE schemes (CKKS/BFV/BGV) but can be integrated through scheme switching. This enables hybrid computations that combine:

* **CKKS**: Approximate arithmetic on real/complex numbers
* **BinFHE**: Boolean operations on encrypted bits

For details on scheme switching between CKKS and FHEW, including functional bootstrapping and bi-directional conversion, see [Scheme Switching](/pfsongzw/openfhe-development/7.3-scheme-switching).

**Sources**: [src/pke/examples/README.md L41-L42](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/examples/README.md#L41-L42)