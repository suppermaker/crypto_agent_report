# BinFHE Context and Operations

> **Relevant source files**
> * [src/binfhe/examples/boolean-multi-input.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-multi-input.cpp)
> * [src/binfhe/include/binfhe-constants.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhe-constants.h)
> * [src/binfhe/include/binfhecontext.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h)
> * [src/binfhe/lib/binfhe-constants-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhe-constants-impl.cpp)
> * [src/binfhe/lib/binfhecontext.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp)

## Purpose and Scope

This page documents the **BinFHEContext** class and its operations for Boolean circuit evaluation using Fully Homomorphic Encryption (FHE). The BinFHE system enables encrypted computation on individual bits using Learning With Errors (LWE) encryption and supports binary gates (AND, OR, XOR, NAND, etc.) through fast bootstrapping.

This page covers context creation, key generation, encryption/decryption, and gate evaluation operations. For details on bootstrapping methods (GINX, AP, LMKCDEY), see [7.2](/pfsongzw/openfhe-development/7.2-binfhe-bootstrapping-methods). For scheme switching between BinFHE and CKKS, see [7.3](/pfsongzw/openfhe-development/7.3-scheme-switching).

## BinFHEContext Architecture

The `BinFHEContext` class serves as the main entry point for Boolean FHE operations. Unlike the PKE schemes (CKKS, BFV, BGV) which operate on packed vectors, BinFHE operates on individual encrypted bits using LWE ciphertexts.

### Core Components

```mermaid
flowchart TD

subgraph Parameter_Sets ["Parameter Sets"]
end

subgraph BinFHEContext_Class ["BinFHEContext Class"]
end

Context["BinFHEContext[binfhecontext.h]"]
Params["m_paramsBinFHECryptoParams"]
LWEScheme["m_LWEschemeLWEEncryptionScheme"]
BinFHEScheme["m_binfheschemeBinFHEScheme"]
BTKey["m_BTKeyRingGSWBTKey"]
BTKeyMap["m_BTKey_mapmap<uint32_t, RingGSWBTKey>"]
LWEParams["LWECryptoParamsn, q, qKS, baseKS"]
RGSWParams["RingGSWCryptoParamsN, Q, baseG, baseR"]
BSkey["BSkeyRingGSWACCKey(Refresh Key)"]
KSkey["KSkeyLWESwitchingKey(Switching Key)"]
Pkey["PkeyLWEPublicKey(Public Key)"]
ParamSet["BINFHE_PARAMSET"]
Toy["TOY(no security)"]
STD128["STD128/STD128Q(128-bit security)"]
STD192["STD192/STD192Q(192-bit security)"]
STD256["STD256/STD256Q(256-bit security)"]
Variants["Variants: _3, _4LMKCDEY, LPF*"]

    Context --> Params
    Context --> LWEScheme
    Context --> BinFHEScheme
    Context --> BTKey
    Context --> BTKeyMap
    Params --> LWEParams
    Params --> RGSWParams
    BTKey --> BSkey
    BTKey --> KSkey
    BTKey --> Pkey
    ParamSet --> Toy
    ParamSet --> STD128
    ParamSet --> STD192
    ParamSet --> STD256
    ParamSet --> Variants
    ParamSet --> Params
```

**Sources:** [src/binfhe/include/binfhecontext.h L449-L466](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L449-L466)

 [src/binfhe/lib/binfhecontext.cpp L45-L53](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L45-L53)

### Key Data Structures

| Component | Type | Purpose |
| --- | --- | --- |
| `m_params` | `std::shared_ptr<BinFHECryptoParams>` | Contains LWE and RingGSW parameters |
| `m_LWEscheme` | `std::shared_ptr<LWEEncryptionScheme>` | Handles LWE encryption/decryption |
| `m_binfhescheme` | `std::shared_ptr<BinFHEScheme>` | Handles bootstrapping and gate evaluation |
| `m_BTKey` | `RingGSWBTKey` | Bootstrapping keys (refresh, switching, public) |
| `m_BTKey_map` | `std::map<uint32_t, RingGSWBTKey>` | Multiple bootstrapping keys for time optimization |
| `m_timeOptimization` | `bool` | Flag for dynamic bootstrapping technique |

**Sources:** [src/binfhe/include/binfhecontext.h L449-L466](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L449-L466)

## Context Creation

### GenerateBinFHEContext Methods

The `BinFHEContext` provides multiple overloaded methods for context creation, ranging from simple predefined parameter sets to fully custom configurations.

```mermaid
flowchart TD

User["User Application"]
Method1["GenerateBinFHEContext(BINFHE_PARAMSET, BINFHE_METHOD)"]
Method2["GenerateBinFHEContext(set, arbFunc, logQ, N, method, timeOpt)"]
Method3["GenerateBinFHEContext(BinFHEContextParams, method)"]
Method4["GenerateBinFHEContext(n, N, q, Q, std, baseKS, baseG, baseR, keyDist, method)"]
ParamLookup["Parameter LookupparamsMap[set]"]
DynamicCalc["Dynamic CalculationbaseG, ringDim from logQ"]
CustomParams["Custom ParametersUser-defined struct"]
FullyCustom["Fully CustomAll parameters specified"]
CreateLWE["Create LWECryptoParams(n, ringDim, q, Q, qKS, std, baseKS)"]
CreateRGSW["Create RingGSWCryptoParams(ringDim, Q, q, baseG, baseR, method)"]
CreateBinFHE["Create BinFHECryptoParams"]
InstantiateScheme["Instantiate BinFHEScheme"]
Ready["Context Ready"]

    User --> Method1
    User --> Method2
    User --> Method3
    User --> Method4
    Method1 --> ParamLookup
    Method2 --> DynamicCalc
    Method3 --> CustomParams
    Method4 --> FullyCustom
    ParamLookup --> CreateLWE
    DynamicCalc --> CreateLWE
    CustomParams --> CreateLWE
    FullyCustom --> CreateLWE
    CreateLWE --> CreateRGSW
    CreateRGSW --> CreateBinFHE
    CreateBinFHE --> InstantiateScheme
    InstantiateScheme --> Ready
```

**Sources:** [src/binfhe/lib/binfhecontext.cpp L45-L194](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L45-L194)

### Predefined Parameter Sets

The library provides 43 predefined parameter sets via the `BINFHE_PARAMSET` enum, organized by security level and use case:

| Category | Parameter Sets | Security Level | Notes |
| --- | --- | --- | --- |
| Testing | `TOY` | None | Quick prototyping |
| 128-bit Classical | `STD128`, `STD128_3`, `STD128_4`, `STD128_AP` | 128-bit classical | Base, 3-input, 4-input variants |
| 128-bit Quantum | `STD128Q`, `STD128Q_3`, `STD128Q_4` | 128-bit quantum | Quantum-resistant variants |
| 192-bit Classical | `STD192`, `STD192_3`, `STD192_4` | 192-bit classical | Higher security |
| 192-bit Quantum | `STD192Q`, `STD192Q_3`, `STD192Q_4` | 192-bit quantum | Quantum-resistant |
| 256-bit Classical | `STD256`, `STD256_3`, `STD256_4` | 256-bit classical | Maximum security |
| 256-bit Quantum | `STD256Q`, `STD256Q_3`, `STD256Q_4` | 256-bit quantum | Maximum quantum resistance |
| LMKCDEY variants | `STD128_LMKCDEY`, `STD192_LMKCDEY`, `STD256_LMKCDEY`, etc. | Various | Optimized for LMKCDEY bootstrapping |
| Low Probability Failure | `LPF_STD128`, `LPF_STD128Q`, `LPF_STD128_LMKCDEY`, `LPF_STD128Q_LMKCDEY` | 128-bit | Lower failure probability |

**Sources:** [src/binfhe/include/binfhe-constants.h L49-L96](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhe-constants.h#L49-L96)

 [src/binfhe/lib/binfhecontext.cpp L113-L179](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L113-L179)

### Parameter Structure

Each parameter set defines the following values:

```mermaid
flowchart TD

ParamSet["BINFHE_PARAMSET Entry"]
IntermediatePrime["numberBits(Intermediate Prime)"]
CyclOrder["cyclOrder(Ring Dimension × 2)"]
LatticeParam["latticeParam(LWE dimension n)"]
ModQ["mod (q)(LWE modulus)"]
ModKS["modKS(Key switching modulus)"]
StdDev["stdDev(Noise std deviation)"]
BaseKS["baseKS(Key switching base)"]
GadgetBase["gadgetBase(Bootstrapping gadget base)"]
BaseRK["baseRK(Refreshing key base)"]
NumAutoKeys["numAutoKeys(Automorphism keys)"]
KeyDist["keyDist(Secret key distribution)"]

    ParamSet --> IntermediatePrime
    ParamSet --> CyclOrder
    ParamSet --> LatticeParam
    ParamSet --> ModQ
    ParamSet --> ModKS
    ParamSet --> StdDev
    ParamSet --> BaseKS
    ParamSet --> GadgetBase
    ParamSet --> BaseRK
    ParamSet --> NumAutoKeys
    ParamSet --> KeyDist
```

**Sources:** [src/binfhe/include/binfhecontext.h L52-L74](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L52-L74)

 [src/binfhe/lib/binfhecontext.cpp L113-L159](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L113-L159)

### Example: Simple Context Creation

```
// Method 1: Predefined parameter set (recommended)
auto cc = BinFHEContext();
cc.GenerateBinFHEContext(STD128, GINX);

// Method 2: Custom logQ and ring dimension
cc.GenerateBinFHEContext(STD128, false, 25, 2048, GINX, false);
// Parameters: set, arbFunc, logQ, N, method, timeOptimization
```

**Sources:** [src/binfhe/examples/boolean-multi-input.cpp L43-L45](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-multi-input.cpp#L43-L45)

## Key Generation

The BinFHE system requires multiple keys for different purposes: LWE secret keys, bootstrapping keys, and optionally public keys.

### Key Generation Workflow

```mermaid
flowchart TD

Start["Start Key Generation"]
KeyGen["KeyGen()Generate LWE Secret Key(dimension n, modulus qKS)"]
KeyGenN["KeyGenN() [Optional]Generate Bootstrap Secret Key(dimension N, modulus Q)"]
PubKeyGen["PubKeyGen(sk) [Optional]Generate Public Keyfrom Secret Key"]
BTKeyGen["BTKeyGen(sk)Generate Bootstrapping Keys"]
GenRefresh["Generate Refresh Key(RingGSWACCKey)"]
GenSwitch["Generate Switching Key(LWESwitchingKey)"]
GenPub["Generate Public Key(if PUB_ENCRYPT mode)"]
MapKeys["Store in m_BTKey_map(if timeOptimization)"]
Ready["Keys Ready for Operations"]

    Start --> KeyGen
    KeyGen --> KeyGenN
    KeyGen --> PubKeyGen
    KeyGen --> BTKeyGen
    BTKeyGen --> GenRefresh
    BTKeyGen --> GenSwitch
    BTKeyGen --> GenPub
    GenRefresh --> MapKeys
    GenSwitch --> MapKeys
    GenPub --> MapKeys
    MapKeys --> Ready
```

**Sources:** [src/binfhe/lib/binfhecontext.cpp L196-L307](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L196-L307)

### Key Generation Methods

| Method | Parameters | Returns | Purpose |
| --- | --- | --- | --- |
| `KeyGen()` | None | `LWEPrivateKey` | Generates main LWE secret key with dimension `n` |
| `KeyGenN()` | None | `LWEPrivateKey` | Generates bootstrapping secret key with dimension `N` |
| `KeyGenPair()` | None | `LWEKeyPair` | Generates both public and private keys |
| `PubKeyGen(sk)` | `ConstLWEPrivateKey& sk` | `LWEPublicKey` | Generates public key from secret key |
| `BTKeyGen(sk, mode)` | `ConstLWEPrivateKey& sk`, `KEYGEN_MODE mode` | `void` | Generates bootstrapping keys (stored in context) |
| `KeySwitchGen(sk, skN)` | `ConstLWEPrivateKey& sk`, `ConstLWEPrivateKey& skN` | `LWESwitchingKey` | Generates key switching key from dimension N to n |

**Sources:** [src/binfhe/include/binfhecontext.h L178-L266](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L178-L266)

 [src/binfhe/lib/binfhecontext.cpp L196-L283](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L196-L283)

### Key Distribution Types

Secret keys can be generated with different distributions via the `SecretKeyDist` parameter:

* `UNIFORM_TERNARY`: Uniform ternary distribution {-1, 0, 1}
* `GAUSSIAN`: Gaussian distribution (used in LMKCDEY variants)

**Sources:** [src/binfhe/lib/binfhecontext.cpp L198-L200](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L198-L200)

### Bootstrapping Key Generation Details

The `BTKeyGen()` method is critical for gate evaluation, as it generates keys required for bootstrapping:

```
void BTKeyGen(ConstLWEPrivateKey& sk, KEYGEN_MODE keygenMode = SYM_ENCRYPT);
```

* **SYM_ENCRYPT mode**: Generates refresh key and switching key only
* **PUB_ENCRYPT mode**: Also generates public key for public key encryption

If `m_timeOptimization` is enabled, the method generates multiple bootstrapping keys with different gadget bases and stores them in `m_BTKey_map` for dynamic selection during gate evaluation.

**Sources:** [src/binfhe/lib/binfhecontext.cpp L285-L307](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L285-L307)

## Encryption and Decryption

### Encryption Methods

The BinFHE system supports both symmetric (secret key) and public key encryption:

```mermaid
flowchart TD

subgraph Public_Key_Encryption ["Public Key Encryption"]
end

subgraph Symmetric_Encryption ["Symmetric Encryption"]
end

PK["Public Key pk"]
EncryptPub["Encrypt(pk, m, output, p, mod)"]
PlaintextPub["Plaintext m"]
LWEEncN["LWEEncryptionScheme::EncryptN(params, pk, m, p, mod)"]
CTLarge["LWECiphertext(dimension N, modulus Q)"]
Switch["output ==SMALL_DIM?"]
KS["SwitchCTtoqn(KSkey, ct)Key Switch to (n, q)"]
CTLargeFinal["LWECiphertext(LARGE_DIM)"]
CTSmall["LWECiphertext(dimension n, modulus q)"]
SK["Secret Key sk"]
EncryptSym["Encrypt(sk, m, output, p, mod)"]
PlaintextSym["Plaintext m"]
LWEEnc["LWEEncryptionScheme::Encrypt(params, sk, m, p, mod)"]
CTSym["LWECiphertext(dimension n, modulus q)"]

    PK --> EncryptPub
    PlaintextPub --> EncryptPub
    EncryptPub --> LWEEncN
    LWEEncN --> CTLarge
    CTLarge --> Switch
    Switch --> KS
    Switch --> CTLargeFinal
    KS --> CTSmall
    SK --> EncryptSym
    PlaintextSym --> EncryptSym
    EncryptSym --> LWEEnc
    LWEEnc --> CTSym
```

**Sources:** [src/binfhe/lib/binfhecontext.cpp L220-L252](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L220-L252)

### Encryption Parameters

| Parameter | Type | Default | Description |
| --- | --- | --- | --- |
| `sk` / `pk` | `ConstLWEPrivateKey&` / `ConstLWEPublicKey&` | Required | Secret or public key |
| `m` | `LWEPlaintext` (int64_t) | Required | Plaintext value to encrypt |
| `output` | `BINFHE_OUTPUT` | `SMALL_DIM` | Output ciphertext dimension |
| `p` | `LWEPlaintextModulus` (uint64_t) | 4 | Plaintext modulus |
| `mod` | `NativeInteger` | 0 (uses default) | Ciphertext modulus |

**Output Options:**

* `SMALL_DIM`: Ciphertext with dimension `n` and modulus `q` (default)
* `LARGE_DIM`: Ciphertext with dimension `N` and modulus `Q`

**Sources:** [src/binfhe/include/binfhecontext.h L214-L229](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L214-L229)

### Decryption

```
void Decrypt(ConstLWEPrivateKey& sk, ConstLWECiphertext& ct, 
             LWEPlaintext* result, LWEPlaintextModulus p = 4) const;
```

Decryption recovers the plaintext value from a ciphertext using the secret key. The plaintext modulus `p` must match the value used during encryption.

**Sources:** [src/binfhe/lib/binfhecontext.cpp L266-L274](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L266-L274)

### Key Switching Operation

The `SwitchCTtoqn()` method converts a ciphertext from large dimension/modulus (N, Q) to small dimension/modulus (n, q):

```
LWECiphertext SwitchCTtoqn(ConstLWESwitchingKey& ksk, ConstLWECiphertext& ct) const;
```

This operation is automatically performed when encrypting with a public key and `output = SMALL_DIM`.

**Sources:** [src/binfhe/lib/binfhecontext.cpp L254-L264](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L254-L264)

## Binary Gate Operations

The primary purpose of BinFHE is evaluating Boolean gates on encrypted data. All gate operations internally use bootstrapping to refresh noise and maintain correctness.

### Supported Gates

```mermaid
flowchart TD

subgraph Special_Operations ["Special Operations"]
end

subgraph MultiInput_Gates ["Multi-Input Gates"]
end

subgraph TwoInput_Gates ["Two-Input Gates"]
end

TwoInput["EvalBinGate(gate, ct1, ct2)"]
AND["AND"]
OR["OR"]
NAND["NAND"]
NOR["NOR"]
XOR["XOR / XOR_FAST"]
XNOR["XNOR / XNOR_FAST"]
MultiInput["EvalBinGate(gate, ctvector)"]
AND3["AND3(3 inputs)"]
OR3["OR3(3 inputs)"]
AND4["AND4(4 inputs)"]
OR4["OR4(4 inputs)"]
MAJORITY["MAJORITY(3 inputs)"]
CMUX["CMUX(3 inputs: control, t, f)"]
Bootstrap["Bootstrap(ct)"]
EvalNOT["EvalNOT(ct)"]
EvalConstant["EvalConstant(value)"]

    TwoInput --> AND
    TwoInput --> OR
    TwoInput --> NAND
    TwoInput --> NOR
    TwoInput --> XOR
    TwoInput --> XNOR
    MultiInput --> AND3
    MultiInput --> OR3
    MultiInput --> AND4
    MultiInput --> OR4
    MultiInput --> MAJORITY
    MultiInput --> CMUX
    TwoInput --> Bootstrap
    MultiInput --> Bootstrap
```

**Sources:** [src/binfhe/include/binfhe-constants.h

126](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhe-constants.h#L126-L126)

 [src/binfhe/lib/binfhecontext.cpp L309-L334](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L309-L334)

### Gate Evaluation Methods

#### Two-Input Gates

```
LWECiphertext EvalBinGate(BINGATE gate, ConstLWECiphertext& ct1, 
                          ConstLWECiphertext& ct2, bool extended = false) const;
```

Evaluates a binary gate on two input ciphertexts. Supported gates: `AND`, `OR`, `NAND`, `NOR`, `XOR`, `XNOR`, `XOR_FAST`, `XNOR_FAST`.

The `extended` parameter is reserved for future use.

**Sources:** [src/binfhe/lib/binfhecontext.cpp L309-L317](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L309-L317)

#### Multi-Input Gates

```
LWECiphertext EvalBinGate(BINGATE gate, const std::vector<LWECiphertext>& ctvector,
                          bool extended = false) const;
```

Evaluates gates on multiple input ciphertexts:

* `AND3`, `OR3`: 3-input AND/OR gates
* `AND4`, `OR4`: 4-input AND/OR gates
* `MAJORITY`: 3-input majority gate (outputs 1 if ≥2 inputs are 1)
* `CMUX`: 3-input controlled multiplexer (control, true_value, false_value)

**Plaintext Modulus Requirements:**

* `AND3`, `OR3`, `AND4`, `OR4`: Require plaintext modulus `p ≥ 2 × num_inputs`
* `MAJORITY`, `CMUX`: Work with standard `p = 4`

**Sources:** [src/binfhe/lib/binfhecontext.cpp L319-L322](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L319-L322)

 [src/binfhe/examples/boolean-multi-input.cpp L63-L78](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-multi-input.cpp#L63-L78)

### Special Operations

#### Bootstrap

```
LWECiphertext Bootstrap(ConstLWECiphertext& ct, bool extended = false) const;
```

Performs bootstrapping on a ciphertext without computing any gate, refreshing the noise. This is the core operation called internally by all gate evaluations.

**Sources:** [src/binfhe/lib/binfhecontext.cpp L324-L328](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L324-L328)

#### EvalNOT

```
LWECiphertext EvalNOT(ConstLWECiphertext& ct) const;
```

Evaluates the NOT gate by negating the ciphertext. This operation is **noise-free** and does not require bootstrapping.

**Sources:** [src/binfhe/lib/binfhecontext.cpp L330-L334](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L330-L334)

#### EvalConstant

```
LWECiphertext EvalConstant(bool value) const;
```

Creates a noiseless ciphertext encrypting a constant Boolean value (0 or 1).

**Sources:** [src/binfhe/lib/binfhecontext.cpp L336-L338](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L336-L338)

### Gate Evaluation Example

```
// Create context and generate keys
auto cc = BinFHEContext();
cc.GenerateBinFHEContext(STD128_4, GINX);
auto sk = cc.KeyGen();
cc.BTKeyGen(sk);

// Encrypt bits
auto ct1 = cc.Encrypt(sk, 1, SMALL_DIM, 4);
auto ct2 = cc.Encrypt(sk, 0, SMALL_DIM, 4);

// Evaluate gates
auto ctAND = cc.EvalBinGate(AND, ct1, ct2);
auto ctOR = cc.EvalBinGate(OR, ct1, ct2);
auto ctXOR = cc.EvalBinGate(XOR, ct1, ct2);

// Decrypt results
LWEPlaintext result;
cc.Decrypt(sk, ctAND, &result, 4);  // result = 0 (1 AND 0)
cc.Decrypt(sk, ctOR, &result, 4);   // result = 1 (1 OR 0)
cc.Decrypt(sk, ctXOR, &result, 4);  // result = 1 (1 XOR 0)
```

**Sources:** [src/binfhe/examples/boolean-multi-input.cpp L40-L92](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-multi-input.cpp#L40-L92)

## Advanced Operations

Beyond basic Boolean gates, BinFHE supports several advanced operations for specialized computations.

### Functional Bootstrapping

```mermaid
flowchart TD

CT["LWECiphertext ct(encrypts x)"]
LUT["Look-Up Tablevector<NativeInteger>"]
EvalFunc["EvalFunc(ct, LUT)"]
Bootstrap["Bootstrap with LUT"]
Result["LWECiphertext(encrypts f(x))"]
GenLUT["GenerateLUTviaFunction(f, p)"]
Function["Function f:NativeInteger -> NativeInteger"]

    CT --> EvalFunc
    LUT --> EvalFunc
    EvalFunc --> Bootstrap
    Bootstrap --> Result
    Function --> GenLUT
    GenLUT --> LUT
```

**Sources:** [src/binfhe/lib/binfhecontext.cpp L340-L387](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L340-L387)

#### EvalFunc

```
LWECiphertext EvalFunc(ConstLWECiphertext& ct, 
                       const std::vector<NativeInteger>& LUT) const;
```

Evaluates an arbitrary function on an encrypted value using functional bootstrapping. The function is encoded as a look-up table (LUT).

#### GenerateLUTviaFunction

```
std::vector<NativeInteger> GenerateLUTviaFunction(
    NativeInteger (*f)(NativeInteger m, NativeInteger p), 
    NativeInteger p);
```

Generates a look-up table from a function `f(m, p)` that maps plaintext values modulo `p` to output values.

**Requirements:**

* Plaintext modulus `p` must be a power of 2
* Function output must be in `Z_p`

**Sources:** [src/binfhe/lib/binfhecontext.cpp L372-L387](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L372-L387)

### Specialized Evaluation Operations

| Operation | Signature | Purpose |
| --- | --- | --- |
| `EvalFloor` | `EvalFloor(ct, roundbits)` | Rounds down by `roundbits` bits |
| `EvalSign` | `EvalSign(ct, schemeSwitch)` | Computes sign function over large precisions |
| `EvalDecomp` | `EvalDecomp(ct)` | Decomposes ciphertext into bit representation |

**Sources:** [src/binfhe/include/binfhecontext.h L345-L368](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L345-L368)

 [src/binfhe/lib/binfhecontext.cpp L346-L370](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L346-L370)

#### EvalSign

```
LWECiphertext EvalSign(ConstLWECiphertext& ct, bool schemeSwitch = false);
```

Evaluates the sign function on large-precision ciphertexts. When `schemeSwitch = true`, the output is compatible with scheme switching to CKKS (see [7.3](/pfsongzw/openfhe-development/7.3-scheme-switching)).

Uses the `m_BTKey_map` with multiple bootstrapping keys for time-optimized evaluation.

**Sources:** [src/binfhe/lib/binfhecontext.cpp L359-L364](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L359-L364)

#### EvalDecomp

```
std::vector<LWECiphertext> EvalDecomp(ConstLWECiphertext& ct);
```

Decomposes a ciphertext encrypting a multi-bit value into a vector of ciphertexts, each encrypting a single bit of the binary representation.

**Sources:** [src/binfhe/lib/binfhecontext.cpp L366-L370](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L366-L370)

## Context Serialization

The `BinFHEContext` supports serialization for saving and loading contexts, though keys must be serialized separately.

### Serialization Methods

```
template <class Archive>
void save(Archive& ar, std::uint32_t const version) const;

template <class Archive>
void load(Archive& ar, std::uint32_t const version);
```

When loading a context, the `BinFHEScheme` is automatically reconstructed based on the stored parameters.

### Key Management Methods

| Method | Purpose |
| --- | --- |
| `GetRefreshKey()` | Returns `RingGSWACCKey` for serialization |
| `GetSwitchKey()` | Returns `LWESwitchingKey` for serialization |
| `GetPublicKey()` | Returns `LWEPublicKey` for serialization |
| `GetBTKeyMap()` | Returns map of bootstrapping keys |
| `BTKeyLoad(key)` | Loads bootstrapping key after deserialization |
| `BTKeyMapLoadSingleElement(baseG, key)` | Loads single map element |
| `ClearBTKeys()` | Clears all bootstrapping keys from context |

**Sources:** [src/binfhe/include/binfhecontext.h L141-L295](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L141-L295)

 [src/binfhe/include/binfhecontext.h L410-L430](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L410-L430)

## Usage Patterns and Best Practices

### Basic Workflow

1. **Create Context**: Choose appropriate parameter set for security level
2. **Generate Keys**: Generate secret key, then bootstrapping keys
3. **Encrypt**: Encrypt plaintext bits with secret or public key
4. **Evaluate**: Perform gate operations on encrypted bits
5. **Decrypt**: Recover plaintext results

### Parameter Set Selection

| Use Case | Recommended Parameter Set | Notes |
| --- | --- | --- |
| Testing/Development | `TOY` | No security, fast execution |
| 128-bit classical security | `STD128` | Standard choice for most applications |
| 128-bit quantum security | `STD128Q` | Quantum-resistant |
| Multi-input gates (3 inputs) | `STD128_3`, `STD192_3`, `STD256_3` | Optimized for AND3/OR3 |
| Multi-input gates (4 inputs) | `STD128_4`, `STD192_4`, `STD256_4` | Optimized for AND4/OR4 |
| LMKCDEY bootstrapping | `STD128_LMKCDEY`, etc. | For LMKCDEY method |
| Low failure probability | `LPF_STD128`, `LPF_STD128Q` | Reduced probability of decryption errors |

### Plaintext Modulus Guidelines

* **Standard gates**: Use `p = 4` (default)
* **Multi-input gates** (`AND3`, `OR3`, `AND4`, `OR4`): Use `p ≥ 2 × num_inputs`
* 3-input gates: `p = 6`
* 4-input gates: `p = 8`
* **Functional bootstrapping**: Use `p` as a power of 2 matching function domain

### Performance Considerations

* **Time Optimization**: Enable with `timeOptimization = true` for faster `EvalSign` operations
* **Bootstrapping Method**: `GINX` (default) is recommended; `AP` and `LMKCDEY` are available for specialized use cases
* **Gate Selection**: Use `XOR_FAST` instead of `XOR` when possible for better performance

**Sources:** [src/binfhe/lib/binfhecontext.cpp L55-L105](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/lib/binfhecontext.cpp#L55-L105)

 [src/binfhe/examples/boolean-multi-input.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/examples/boolean-multi-input.cpp)

## Relationship to Other Systems

* **BinFHE Bootstrapping Methods** ([7.2](/pfsongzw/openfhe-development/7.2-binfhe-bootstrapping-methods)): Details on GINX, AP, and LMKCDEY bootstrapping algorithms
* **Scheme Switching** ([7.3](/pfsongzw/openfhe-development/7.3-scheme-switching)): Converting between BinFHE and CKKS for hybrid computations
* **LWE Encryption**: Underlying LWE scheme implementation (separate documentation)
* **RingGSW/RLWE**: Ring-based cryptographic primitives used in bootstrapping

**Sources:** [src/binfhe/include/binfhecontext.h

39](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/binfhe/include/binfhecontext.h#L39-L39)