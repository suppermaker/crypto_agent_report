# Proxy Re-Encryption in BGV

> **Relevant source files**
> * [src/core/include/math/discretegaussiangenerator.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/math/discretegaussiangenerator.h)
> * [src/pke/include/gen-cryptocontext.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/gen-cryptocontext.h)
> * [src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/bfvrns/bfvrns-leveledshe.h)
> * [src/pke/include/scheme/scheme-utils.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-utils.h)
> * [src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-leveledshe.cpp)
> * [src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bfvrns/bfvrns-parametergeneration.cpp)
> * [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp)
> * [src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/ckksrns/ckksrns-parametergeneration.cpp)
> * [src/pke/lib/schemebase/base-pre.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pre.cpp)
> * [src/pke/lib/schemerns/rns-pke.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-pke.cpp)
> * [src/pke/unittest/UnitTestMultihopPRE.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultihopPRE.cpp)

## Purpose and Scope

This document describes the Proxy Re-Encryption (PRE) capability of the BGV scheme in OpenFHE. PRE enables a semi-trusted proxy to transform a ciphertext encrypted under one party's public key into a ciphertext encrypted under another party's public key, without the proxy learning anything about the underlying plaintext. The BGV scheme uniquely supports PRE with multiple security modes including IND-CPA security, fixed noise HRA (Honest Re-encryption Attack) security, and provably secure noise flooding HRA mode.

For general BGV parameter management and scaling techniques, see [BGV Parameter Management](/pfsongzw/openfhe-development/6.1-bgv-parameter-management). For multiparty BGV operations, see [Multiparty Key Generation](/pfsongzw/openfhe-development/11.1-multiparty-key-generation) and [Threshold Decryption](/pfsongzw/openfhe-development/11.2-threshold-decryption).

## PRE Workflow and Security Modes

BGV supports three PRE security modes, each providing different security guarantees and performance characteristics:

**Diagram: PRE Workflow and Security Modes**

```mermaid
flowchart TD

subgraph Party_B ["Party B"]
end

subgraph Proxy_Server ["Proxy Server"]
end

subgraph Reencryption_Key_Generation ["Re-encryption Key Generation"]
end

subgraph Party_A ["Party A"]
end

PlainA["Plaintext m"]
KeyA["KeyPair A(sk_A, pk_A)"]
EncA["Encrypt(pk_A, m)"]
CTA["Ciphertext CT_A"]
ReKeyGen["ReKeyGen(sk_A, pk_B)"]
KeyB["KeyPair B(sk_B, pk_B)"]
RK["Re-encryption Key rk_A→B"]
PreMode["PRE Mode?"]
CPAPRE["IND-CPA SecureReEncrypt(CT_A, rk)"]
FixedPRE["Fixed Noise (20 bits)ReEncrypt(CT_A, rk, pk_A)"]
FloodPRE["Noise Flooding HRAReEncrypt(CT_A, rk, pk_A)"]
CTB1["Ciphertext CT_B"]
CTB2["Ciphertext CT_B"]
CTB3["Ciphertext CT_B"]
ModRed["ModReduce()for multihop"]
CTBReduced["Reduced CT_B"]
DecB["Decrypt(sk_B, CT_B)"]
PlainB["Plaintext m"]

    PlainA --> EncA
    KeyA --> EncA
    EncA --> CTA
    KeyA --> ReKeyGen
    KeyB --> ReKeyGen
    ReKeyGen --> RK
    CTA --> PreMode
    RK --> PreMode
    PreMode --> CPAPRE
    PreMode --> FixedPRE
    PreMode --> FloodPRE
    CPAPRE --> CTB1
    FixedPRE --> CTB2
    FloodPRE --> CTB3
    CTB3 --> ModRed
    ModRed --> CTBReduced
    CTB1 --> DecB
    CTB2 --> DecB
    CTBReduced --> DecB
    KeyB --> DecB
    DecB --> PlainB
```

**Sources:**

* [src/pke/unittest/UnitTestMultihopPRE.cpp L49-L190](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultihopPRE.cpp#L49-L190)
* [src/pke/lib/schemebase/base-pre.cpp L42-L74](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pre.cpp#L42-L74)

### Security Mode Comparison

| Mode | Security Guarantee | Key Switching | Noise Overhead | Multihop Support | Use Case |
| --- | --- | --- | --- | --- | --- |
| `INDCPA` | IND-CPA | BV | Minimal | Limited | High performance, basic security |
| `FIXED_NOISE_HRA` | Fixed 20-bit noise | BV | Moderate (fixed) | Limited | Practical security without proof |
| `NOISE_FLOODING_HRA` | Provable HRA-secure | BV or HYBRID | High (adaptive) | Full | Maximum security with formal guarantees |

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L379-L384](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L379-L384)
* [src/pke/unittest/UnitTestMultihopPRE.cpp L58-L89](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultihopPRE.cpp#L58-L89)

## Parameter Generation for PRE

BGV's PRE parameter generation differs significantly based on the selected security mode. The `NOISE_FLOODING_HRA` mode requires careful computation of flooding parameters and moduli sizing to maintain security across multiple hops.

**Diagram: PRE Parameter Generation Flow**

```mermaid
flowchart TD

Params["CCParams"]
SetMode["Set PREMode"]
INDCPA["INDCPA"]
FIXED["FIXED_NOISE_HRA"]
FLOOD["NOISE_FLOODING_HRA"]
BasicParams["Basic Parameters:• ringDim• digitSize• firstModSize"]
FixedParams["Fixed Noise Parameters:• Larger ringDim (2048)• Moderate digitSize (16)• Larger firstModSize (54)"]
FloodParams["Set Flooding Parameters:• SetPRENumHops(numHops)• SetStatisticalSecurity(40)• SetNumAdversarialQueries(1048576)"]
ParamGen["ParamsGenBGVRNSInternal()"]
CheckMode["PREMode?"]
InitFlood["InitializeFloodingDgg()lines 286-361"]
SkipFlood["Standard Parameter Generation"]
ComputeNoise["Compute Noise Parameters:• B_e = sqrt(alpha) * sigma• Bkey (Gaussian or Ternary)• expansionFactor = 2*sqrt(n)• freshEncryptionNoise"]
KSTech["KeySwitchTechnique?"]
BVNoise["BV Flooding:noise_param = sqrt(12queries) pow(2, stat_sec/2) (2freshNoise + numPrimes(auxBits/r+1)expansion*(pow(2,r)-1)*B_e)"]
HybridNoise["HYBRID Flooding:noise_param = 2freshNoise +numPrimesexpansionB_e/2 +numPrimes(1+expansionMSBkey)/2All multiplied by sqrt(12queries)*pow(2, stat_sec)"]
SetDgg["dggFlooding.SetStd(noise_param)lines 358-360"]
ModuliCalc["FIXEDMANUAL& NOISE_FLOODING_HRA?"]
FloodModuli["Compute Flooding Moduli:firstModSize from floodingBounddcrtBits from floodingBound/freshNoisenumPrimes = numHopslines 401-446"]
StandardModuli["Compute Standard Moduli:computeModuli()lines 482-512"]
FinalParams["Final CryptoParameterswith PRE support"]

    Params --> SetMode
    SetMode --> INDCPA
    SetMode --> FIXED
    SetMode --> FLOOD
    INDCPA --> BasicParams
    FIXED --> FixedParams
    FLOOD --> FloodParams
    BasicParams --> ParamGen
    FixedParams --> ParamGen
    FloodParams --> ParamGen
    ParamGen --> CheckMode
    CheckMode --> InitFlood
    CheckMode --> SkipFlood
    InitFlood --> ComputeNoise
    ComputeNoise --> KSTech
    KSTech --> BVNoise
    KSTech --> HybridNoise
    BVNoise --> SetDgg
    HybridNoise --> SetDgg
    SetDgg --> ModuliCalc
    ModuliCalc --> FloodModuli
    ModuliCalc --> StandardModuli
    FloodModuli --> FinalParams
    StandardModuli --> FinalParams
    SkipFlood --> StandardModuli
```

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L286-L361](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L286-L361)
* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L363-L446](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L363-L446)

### Flooding Parameter Computation

The `InitializeFloodingDgg` function computes the discrete Gaussian generator parameters for noise flooding based on the security requirements:

**Key formulas for NOISE_FLOODING_HRA mode:**

For **BV key switching** (when `digitSize > 0`):

```
noise_param = sqrt(12 * num_queries) * pow(2, stat_sec_half - 1) *
              (2 * freshEncryptionNoise + 
               numPrimes * (auxBits / r + 1) * expansionFactor * (pow(2, r) - 1) * B_e)
```

For **HYBRID key switching** (when `digitSize == 0`):

```
noise_param = 2 * freshEncryptionNoise
            + numPrimes * expansionFactor * B_e / 2.0
            + numPrimes * (1 + expansionFactorMS * Bkey) / 2.0
noise_param *= sqrt(12 * num_queries) * pow(2, stat_sec_half)
```

Where:

* `stat_sec_half` = statistical security bits / 2 (typically 20 for 40-bit statistical security)
* `num_queries` = number of adversarial queries (e.g., 1048576)
* `expansionFactor` = 2 * sqrt(ringDimension)
* `expansionFactorMS` = 4 * sqrt(ringDimension)
* `B_e` = sqrt(alpha) * sigma (error bound)
* `Bkey` = sqrt(thresholdParties) * B_e (Gaussian) or thresholdParties (ternary)

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L296-L361](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L296-L361)

### Moduli Selection for NOISE_FLOODING_HRA

When using `FIXEDMANUAL` scaling with `NOISE_FLOODING_HRA`, special moduli sizing ensures sufficient noise budget for multihop operations:

```
// First modulus size
double floodingBound = alpha * floodingDistributionParameter;
double firstModLowerBound = 2.0 * ptm * floodingBound - ptm;
firstModSize = ceil(log2(firstModLowerBound));

// Individual hop moduli size
double dcrtBitsNoise = floodingBound / freshEncryptionNoise;
dcrtBits = ceil(log2(dcrtBitsNoise));

// Total number of moduli
numPrimes = numHops;
if (firstModSize > 60) {
    firstModSize = 20;
    numPrimes++;  // Use two moduli for first hop
}
```

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L401-L446](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L401-L446)

## Re-encryption Key Generation

The `ReKeyGen` function generates a re-encryption key that allows transformation from ciphertext under `sk_A` to ciphertext under `pk_B`:

**Diagram: ReKeyGen Internal Flow**

```mermaid
flowchart TD

ReKeyGenCall["ReKeyGen(sk_A, pk_B)"]
BaseReKey["PREBase::ReKeyGenlines 42-46"]
GetScheme["Get Scheme fromCryptoContext"]
CallKS["algo->KeySwitchGen(sk_A, pk_B)"]
KSGen["KeySwitchGen Implementation(scheme-specific)"]
CreateEK["Create EvalKeywith switching matrices"]
ReturnKey["Return EvalKey rk_A→B"]
UseReEncrypt["Used in ReEncrypt()"]

    ReKeyGenCall --> BaseReKey
    BaseReKey --> GetScheme
    GetScheme --> CallKS
    CallKS --> KSGen
    KSGen --> CreateEK
    CreateEK --> ReturnKey
    ReturnKey --> UseReEncrypt
```

**Sources:**

* [src/pke/lib/schemebase/base-pre.cpp L42-L46](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pre.cpp#L42-L46)

The re-encryption key is essentially a key switching key that transforms from secret key `sk_A` to secret key `sk_B` (where `sk_B` is encrypted under `pk_B`).

## Re-encryption Operation

The `ReEncrypt` operation transforms a ciphertext from one key to another, optionally adding noise flooding for HRA security:

**Diagram: ReEncrypt Internal Operation**

```mermaid
flowchart TD

ReEncryptCall["ReEncrypt(ciphertext, evalKey, publicKey)"]
Clone["result = ciphertext->Clone()"]
CheckPK["publicKey!= nullptr?"]
AddEncZero["Add Encryption of Zero:ba = EncryptZeroCore(publicKey)cv[0] += ba[0]cv[1] += ba[1]"]
SkipEncZero["Skip Adding Enc(0)"]
CheckMode["PREMode?"]
AddFlooding["Add Noise Flooding:enf = DGG(floodingStd)cv[0] += noise_scale * enflines 63-70"]
SkipFlooding["No Noise Flooding"]
KeySwitch["KeySwitchInPlace(result, evalKey)line 71"]
ReturnCT["Return Re-encrypted Ciphertext"]

    ReEncryptCall --> Clone
    Clone --> CheckPK
    CheckPK --> AddEncZero
    CheckPK --> SkipEncZero
    AddEncZero --> CheckMode
    SkipEncZero --> CheckMode
    CheckMode --> AddFlooding
    CheckMode --> SkipFlooding
    AddFlooding --> KeySwitch
    SkipFlooding --> KeySwitch
    KeySwitch --> ReturnCT
```

**Sources:**

* [src/pke/lib/schemebase/base-pre.cpp L49-L74](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pre.cpp#L49-L74)
* [src/pke/lib/schemerns/rns-pke.cpp L147-L196](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-pke.cpp#L147-L196)

### Noise Flooding Mechanism

When `PREMode` is `FIXED_NOISE_HRA` or `NOISE_FLOODING_HRA`, the re-encryption adds a fresh noise sample from the flooding discrete Gaussian generator:

```
if ((cryptoParams->GetPREMode() == FIXED_NOISE_HRA) || 
    (cryptoParams->GetPREMode() == NOISE_FLOODING_HRA)) {
    // Generate flooding noise
    Element enf(cryptoParams->GetFloodingDiscreteGaussianGenerator(), 
                cryptoParams->GetElementParams(),
                Format::EVALUATION);
    
    auto noise_scale = cryptoParams->GetNoiseScale();
    cv[0] += noise_scale * enf;
}
```

This noise addition ensures that the re-encrypted ciphertext reveals no information about the original secret key to an adversary with access to both ciphertexts.

**Sources:**

* [src/pke/lib/schemebase/base-pre.cpp L63-L70](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pre.cpp#L63-L70)

## Multihop Proxy Re-Encryption

Multihop PRE allows a ciphertext to be re-encrypted multiple times through a chain of proxies, each transforming the ciphertext for a subsequent recipient.

**Diagram: Multihop PRE Process**

```mermaid
flowchart TD

CT0["Ciphertext CT_0encrypted under pk_0"]
Hop1["Hop 1: ReEncrypt"]
RK1["Use rk_0→1 = ReKeyGen(sk_0, pk_1)"]
CT1["CT_1 = ReEncrypt(CT_0, rk_0→1, pk_0)"]
ModRed1["ModReduce(CT_1)Drop one tower"]
CT1Red["Reduced CT_1(for next hop)"]
Hop2["Hop 2: ReEncrypt"]
RK2["Use rk_1→2 = ReKeyGen(sk_1, pk_2)"]
CT2["CT_2 = ReEncrypt(CT_1, rk_1→2, pk_1)"]
ModRed2["ModReduce(CT_2)Drop one tower"]
CT2Red["Reduced CT_2(for next hop)"]
HopN["Hop N: ReEncrypt"]
RKN["Use rk_N-1→N = ReKeyGen(sk_N-1, pk_N)"]
CTN["CT_N = ReEncrypt(CT_N-1, rk_N-1→N, pk_N-1)"]
Final["Final DecryptionDecrypt(sk_N, CT_N)"]

    CT0 --> Hop1
    Hop1 --> RK1
    RK1 --> CT1
    CT1 --> ModRed1
    ModRed1 --> CT1Red
    CT1Red --> Hop2
    Hop2 --> RK2
    RK2 --> CT2
    CT2 --> ModRed2
    ModRed2 --> CT2Red
    CT2Red --> HopN
    HopN --> RKN
    RKN --> CTN
    CTN --> Final
```

**Sources:**

* [src/pke/unittest/UnitTestMultihopPRE.cpp L143-L178](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultihopPRE.cpp#L143-L178)

### ModReduce Between Hops

For `NOISE_FLOODING_HRA` mode, a modulus reduction is required between hops (except before the final decryption) to manage noise growth:

```
for (uint32_t i = 0; i < num_of_hops; ++i) {
    keyPairs.push_back(cc->KeyGen());
    
    auto reencryptionKey = cc->ReKeyGen(keyPairs[i].secretKey, 
                                        keyPairs[i + 1].publicKey);
    
    // Re-encrypt with noise flooding
    reEncryptedCT = cc->ReEncrypt(reEncryptedCTs[i], reencryptionKey, 
                                  keyPairs[i].publicKey);
    
    // Drop one tower (except on last hop)
    if (i < num_of_hops - 1)
        reEncryptedCT = cc->ModReduce(reEncryptedCT);
    
    reEncryptedCTs.push_back(reEncryptedCT);
}
```

This `ModReduce` operation drops one RNS tower to keep the noise manageable for the next hop. The parameter generation ensures that `numPrimes = numHops`, so each hop has one dedicated tower.

**Sources:**

* [src/pke/unittest/UnitTestMultihopPRE.cpp L162-L177](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultihopPRE.cpp#L162-L177)

## Configuration and Usage Example

### Basic PRE Setup (INDCPA)

The simplest PRE configuration provides IND-CPA security:

```
CCParams<CryptoContextBGVRNS> parameters;
parameters.SetPlaintextModulus(2);
parameters.SetRingDim(1024);
parameters.SetDigitSize(9);
parameters.SetPREMode(INDCPA);
parameters.SetKeySwitchTechnique(BV);
parameters.SetFirstModSize(27);
parameters.SetScalingTechnique(FIXEDMANUAL);
parameters.SetMultiplicativeDepth(0);

auto cc = GenCryptoContext(parameters);
cc->Enable(PKE);
cc->Enable(KEYSWITCH);
cc->Enable(LEVELEDSHE);
cc->Enable(PRE);
```

**Sources:**

* [src/pke/unittest/UnitTestMultihopPRE.cpp L58-L105](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultihopPRE.cpp#L58-L105)

### HRA-Secure PRE with Noise Flooding (BV)

For provably HRA-secure PRE with BV key switching:

```
CCParams<CryptoContextBGVRNS> parameters;
parameters.SetPlaintextModulus(2);
parameters.SetRingDim(8192);
parameters.SetDigitSize(10);
parameters.SetPREMode(NOISE_FLOODING_HRA);
parameters.SetKeySwitchTechnique(BV);
parameters.SetPRENumHops(5);  // Support 5 hops
parameters.SetStatisticalSecurity(40);  // 40-bit statistical security
parameters.SetNumAdversarialQueries(1048576);  // 2^20 queries
parameters.SetScalingTechnique(FIXEDMANUAL);
parameters.SetMultiplicativeDepth(0);
parameters.SetSecurityLevel(HEStd_NotSet);

auto cc = GenCryptoContext(parameters);
cc->Enable(PKE);
cc->Enable(KEYSWITCH);
cc->Enable(LEVELEDSHE);
cc->Enable(PRE);
```

**Sources:**

* [src/pke/unittest/UnitTestMultihopPRE.cpp L72-L105](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultihopPRE.cpp#L72-L105)

### HRA-Secure PRE with Noise Flooding (HYBRID)

For provably HRA-secure PRE with HYBRID key switching (no digitSize needed):

```
CCParams<CryptoContextBGVRNS> parameters;
parameters.SetPlaintextModulus(2);
parameters.SetRingDim(8192);
parameters.SetDigitSize(0);  // HYBRID requires digitSize = 0
parameters.SetPREMode(NOISE_FLOODING_HRA);
parameters.SetKeySwitchTechnique(HYBRID);
parameters.SetPRENumHops(5);
parameters.SetStatisticalSecurity(40);
parameters.SetNumAdversarialQueries(1048576);
parameters.SetScalingTechnique(FIXEDMANUAL);
parameters.SetMultiplicativeDepth(0);
parameters.SetSecurityLevel(HEStd_NotSet);

auto cc = GenCryptoContext(parameters);
cc->Enable(PKE);
cc->Enable(KEYSWITCH);
cc->Enable(LEVELEDSHE);
cc->Enable(PRE);
```

**Sources:**

* [src/pke/unittest/UnitTestMultihopPRE.cpp L81-L105](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultihopPRE.cpp#L81-L105)

### Complete Multihop PRE Workflow

```
// Generate initial key pair
auto keyPair0 = cc->KeyGen();

// Encrypt a message
auto plaintext = cc->MakeCoefPackedPlaintext(vectorOfInts);
auto ciphertext0 = cc->Encrypt(keyPair0.publicKey, plaintext);

// Multihop re-encryption
std::vector<KeyPair<DCRTPoly>> keyPairs{keyPair0};
std::vector<Ciphertext<DCRTPoly>> ciphertexts{ciphertext0};

for (uint32_t i = 0; i < numHops; ++i) {
    // Generate next key pair
    keyPairs.push_back(cc->KeyGen());
    
    // Generate re-encryption key
    auto reencryptionKey = cc->ReKeyGen(keyPairs[i].secretKey, 
                                        keyPairs[i + 1].publicKey);
    
    // Re-encrypt
    auto reEncryptedCT = cc->ReEncrypt(ciphertexts[i], reencryptionKey, 
                                       keyPairs[i].publicKey);
    
    // Modulus reduction (except last hop)
    if (i < numHops - 1)
        reEncryptedCT = cc->ModReduce(reEncryptedCT);
    
    ciphertexts.push_back(reEncryptedCT);
}

// Final decryption by last party
Plaintext result;
cc->Decrypt(keyPairs.back().secretKey, ciphertexts.back(), &result);
```

**Sources:**

* [src/pke/unittest/UnitTestMultihopPRE.cpp L111-L189](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultihopPRE.cpp#L111-L189)

## Security Considerations

### Statistical Security Parameter

The `SetStatisticalSecurity(bits)` parameter controls the failure probability:

* **40 bits**: Failure probability ≈ 2^-40 (recommended minimum)
* Higher values provide stronger security but increase noise overhead

The statistical security directly affects the flooding noise parameter through the formula involving `pow(2, stat_sec_half)`.

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L309-L350](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L309-L350)

### Number of Adversarial Queries

The `SetNumAdversarialQueries(count)` parameter models how many re-encrypted ciphertexts an adversary can observe:

* **1,048,576 (2^20)**: Common setting for practical security
* Appears in the formula as `sqrt(12 * num_queries)`
* Higher values increase noise overhead but provide security against stronger adversaries

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp

310](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L310-L310)
* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp

332](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L332-L332)
* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp

350](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L350-L350)

### Key Switching Technique Trade-offs

| Technique | Digit Size | Aux Moduli | Noise Growth | Performance |
| --- | --- | --- | --- | --- |
| **BV** | Must set (e.g., 9-16) | None | Moderate | Fast |
| **HYBRID** | Must be 0 | Required | Lower | Moderate |

For NOISE_FLOODING_HRA:

* **BV**: Requires digit size to control noise; formula depends on `auxBits / r + 1` windows
* **HYBRID**: Uses auxiliary moduli P; generally better noise management but more complex

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L326-L356](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L326-L356)

## Implementation Details

### Noise Flooding Distribution Generator

The flooding discrete Gaussian generator (`FloodingDiscreteGaussianGenerator`) is initialized during parameter generation:

```
auto dggFlooding = cryptoParamsBGVRNS->GetFloodingDiscreteGaussianGenerator();
dggFlooding.SetStd(noise_param);
cryptoParamsRNS->SetFloodingDistributionParameter(noise_param);
```

This generator is then used during re-encryption to sample fresh noise.

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L313-L361](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L313-L361)
* [src/pke/lib/schemebase/base-pre.cpp L65-L67](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pre.cpp#L65-L67)

### Required Parameter Constraints

For `NOISE_FLOODING_HRA` mode in BGV:

1. **Scaling technique must be FIXEDMANUAL**: Other scaling techniques are not compatible with the noise flooding mechanism
2. **PRENumHops determines tower count**: `numPrimes = numHops` (or `numHops + 1` if first modulus exceeds 60 bits)
3. **Threshold support**: The `thresholdNumOfParties` parameter affects `Bkey` computation and flooding noise

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L389-L446](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L389-L446)

### Computing Number of Digits for HYBRID

When using HYBRID key switching with PRE, the number of large digits is computed based on the number of hops:

```
inline uint32_t ComputeNumLargeDigitsPRE(uint32_t numLargeDigits, uint32_t numHops) {
    if (numLargeDigits > 0)
        return numLargeDigits;
    if (numHops > 4)
        return 3;
    if (numHops > 1)
        return 2;
    return 1;
}
```

**Sources:**

* [src/pke/include/scheme/scheme-utils.h L45-L53](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-utils.h#L45-L53)

## Limitations and Constraints

1. **No FHE operations after re-encryption**: The NOISE_FLOODING_HRA mode is optimized for PRE operations only; homomorphic operations on re-encrypted ciphertexts are not currently supported
2. **Modulus size limits**: Individual moduli cannot exceed 60 bits (`DCRT_MODULUS::MAX_SIZE`)
3. **FIXEDMANUAL only**: NOISE_FLOODING_HRA requires FIXEDMANUAL scaling; FIXEDAUTO, FLEXIBLEAUTO, and FLEXIBLEAUTOEXT are not supported
4. **Security level**: Often set to `HEStd_NotSet` for PRE as parameter generation handles security explicitly through flooding parameters

**Sources:**

* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp

401](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L401-L401)
* [src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp L440-L446](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/scheme/bgvrns/bgvrns-parametergeneration.cpp#L440-L446)