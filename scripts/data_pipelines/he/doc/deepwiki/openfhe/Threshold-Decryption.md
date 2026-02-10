# Threshold Decryption

> **Relevant source files**
> * [src/core/include/lattice/constants-lattice.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/constants-lattice.h)
> * [src/core/lib/lattice/constants-lattice-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/constants-lattice-impl.cpp)
> * [src/pke/include/README.md](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/README.md)
> * [src/pke/lib/keyswitch/keyswitch-bv.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-bv.cpp)
> * [src/pke/lib/keyswitch/keyswitch-hybrid.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/keyswitch/keyswitch-hybrid.cpp)
> * [src/pke/lib/schemebase/base-multiparty.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp)
> * [src/pke/lib/schemebase/base-pke.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-pke.cpp)
> * [src/pke/lib/schemerns/rns-multiparty.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp)

## Purpose and Scope

This page documents the **threshold decryption** protocol in OpenFHE, which enables multiple parties to collaboratively decrypt a ciphertext without any single party learning the secret key or intermediate decryption results. The protocol ensures that decryption requires participation from multiple parties, providing security guarantees even if a subset of parties is compromised.

For multiparty key generation procedures, see [Multiparty Key Generation](/pfsongzw/openfhe-development/11.1-multiparty-key-generation). For interactive bootstrapping in the multiparty setting, see [Interactive Bootstrapping](/pfsongzw/openfhe-development/11.3-interactive-bootstrapping). For detailed security analysis of noise flooding techniques, see [Noise Flooding Modes](/pfsongzw/openfhe-development/12.2-noise-flooding-modes).

## Overview of Threshold Decryption Protocol

Threshold decryption in OpenFHE follows a **three-phase protocol** where parties collaboratively compute partial decryptions that are then combined to recover the plaintext. The protocol is designed to prevent information leakage about individual secret key shares by adding carefully calibrated noise during the decryption process.

The three phases are:

1. **Lead Phase**: The first party (lead party) computes an initial partial decryption that includes the ciphertext's first element and their secret key contribution.
2. **Main Phase**: All other parties compute their partial decryptions using only the ciphertext's second element and their secret key shares.
3. **Fusion Phase**: A designated party aggregates all partial decryptions to recover the plaintext.

**Key Security Mechanism**: Each party adds noise during their partial decryption to mask their secret key contribution. This noise flooding ensures that even if an adversary observes all partial decryptions, they cannot recover individual secret keys or gain information beyond the final plaintext.

## Three-Phase Threshold Decryption Protocol

### Phase 1: Lead Party Decryption

The lead party initiates the threshold decryption by computing:

```
b_lead = c_0 + s_lead * c_1 + noiseScale * e_lead
```

where:

* `c_0, c_1` are the ciphertext elements
* `s_lead` is the lead party's secret key share
* `e_lead` is Gaussian noise added for security
* `noiseScale` determines the noise magnitude

```mermaid
flowchart TD

Input["Ciphertext(c_0, c_1)"]
LeadKey["Lead PartyPrivate Keys_lead"]
Compute["MultipartyDecryptLeadbase-multiparty.cpp:224-245"]
GenNoise["Generate Noise e_leadDggType(NoiseFlooding::MP_SD)"]
CalcB["b_lead = c_0 + s_lead * c_1+ ns * e_lead"]
PartialCT["Partial Ciphertext(b_lead)"]

    Input --> Compute
    LeadKey --> Compute
    Compute --> GenNoise
    GenNoise --> CalcB
    CalcB --> PartialCT
```

**Sources**: [src/pke/lib/schemebase/base-multiparty.cpp L224-L245](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L224-L245)

### Phase 2: Main Party Decryptions

Each remaining party computes their contribution using only the second ciphertext element:

```
b_i = s_i * c_1 + noiseScale * e_i
```

This ensures that only the lead party includes `c_0` in their computation, avoiding double-counting during fusion.

```mermaid
flowchart TD

Input["Ciphertext(c_0, c_1)"]
PartyKey["Party iPrivate Keys_i"]
Extract["Extract c_1"]
Compute["MultipartyDecryptMainbase-multiparty.cpp:248-268"]
GenNoise["Generate Noise e_iDggType(NoiseFlooding::MP_SD)"]
CalcB["b_i = s_i * c_1+ ns * e_i"]
PartialCT["Partial Ciphertext(b_i)"]

    Input --> Extract
    Extract --> Compute
    PartyKey --> Compute
    Compute --> GenNoise
    GenNoise --> CalcB
    CalcB --> PartialCT
```

**Sources**: [src/pke/lib/schemebase/base-multiparty.cpp L248-L268](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L248-L268)

### Phase 3: Fusion and Final Decryption

The fusion party aggregates all partial decryptions:

```
b_final = b_lead + b_1 + b_2 + ... + b_n
        = c_0 + (s_lead + s_1 + ... + s_n) * c_1 + combined_noise
        = c_0 + s_joint * c_1 + combined_noise
```

The result is then converted to coefficient form and decoded to extract the plaintext.

```mermaid
flowchart TD

Lead["b_lead from Lead Party"]
Main1["b_1 from Party 1"]
Main2["b_2 from Party 2"]
MainN["b_n from Party n"]
Fusion["MultipartyDecryptFusionbase-multiparty.cpp:271-288"]
Sum["b_final = b_lead + b_1 + ... + b_n"]
ToCoeff["Convert toCOEFFICIENT format"]
Extract["Extract NativePolyplaintext"]
Result["DecryptResult"]

    Lead --> Fusion
    Main1 --> Fusion
    Main2 --> Fusion
    MainN --> Fusion
    Fusion --> Sum
    Sum --> ToCoeff
    ToCoeff --> Extract
    Extract --> Result
```

**Sources**: [src/pke/lib/schemebase/base-multiparty.cpp L271-L288](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L271-L288)

## Noise Flooding Mechanisms

### Standard Noise Flooding (MP_SD)

By default, threshold decryption uses the standard deviation `NoiseFlooding::MP_SD` for Gaussian noise generation. This provides a baseline level of security suitable for most threshold FHE applications.

```
DggType dgg(NoiseFlooding::MP_SD);
Element e(dgg, elementParams, Format::EVALUATION);
```

### NOISE_FLOODING_MULTIPARTY Mode

For enhanced security, the `NOISE_FLOODING_MULTIPARTY` mode generates significantly larger noise using a uniform distribution over a specially constructed RNS basis. This mode requires at least 3 RNS limbs (moduli) in the ciphertext.

| Mode | Noise Distribution | Security Level | Requirements |
| --- | --- | --- | --- |
| `MP_SD` (default) | Discrete Gaussian with σ = `NoiseFlooding::MP_SD` | Standard | Any number of RNS limbs |
| `NOISE_FLOODING_MULTIPARTY` | Uniform over Q/q₀ | Enhanced | At least 3 RNS limbs |
| `NOISE_FLOODING_DECRYPT` | Large discrete Gaussian | Enhanced | `EXEC_EVALUATION` mode |

**Sources**: [src/pke/lib/schemerns/rns-multiparty.cpp L61-L101](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L61-L101)

 [src/pke/lib/schemerns/rns-multiparty.cpp L127-L162](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L127-L162)

### Noise Flooding Implementation Details

The `NOISE_FLOODING_MULTIPARTY` mode implements the following steps:

1. **Extract all moduli except q₀**: Creates a parameter set from limbs q₁, q₂, ..., q_{L-1}
2. **Generate uniform noise**: Uses `DugType` to generate uniformly random noise over this reduced modulus
3. **Expand to full basis**: Uses `ExpandCRTBasisReverseOrder` to extend the noise back to the full RNS basis including q₀
4. **Add scaled noise**: Multiplies by noise scale and adds to the partial decryption

```mermaid
flowchart TD

Params["Ciphertext Parameters(q_0, q_1, ..., q_L)"]
Check["sizeQl >= 3?"]
Error["Throw Error:Need at least 3 limbs"]
Extract["Create paramsAllButFirst(q_1, q_2, ..., q_L)"]
GenNoise["Generate Uniform NoiseDugType over paramsAllButFirst"]
Expand["ExpandCRTBasisReverseOrderAdd q_0 component"]
Scale["Multiply by noiseScale"]
Add["Add to s * c_1"]
Result["Partial Decryptionwith Noise Flooding"]

    Params --> Check
    Check --> Error
    Check --> Extract
    Extract --> GenNoise
    GenNoise --> Expand
    Expand --> Scale
    Scale --> Add
    Add --> Result
```

**Sources**: [src/pke/lib/schemerns/rns-multiparty.cpp L61-L101](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L61-L101)

 [src/pke/lib/schemerns/rns-multiparty.cpp L127-L162](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L127-L162)

## Complete Threshold Decryption Workflow

The following diagram shows the complete end-to-end workflow for threshold decryption with all parties:

```mermaid
sequenceDiagram
  participant Orchestrator
  participant LeadParty
  participant Party2
  participant PartyN
  participant FusionParty

  Note over Orchestrator: Start Threshold Decryption
  Orchestrator->LeadParty: Send Ciphertext (c_0, c_1)
  LeadParty->Orchestrator: MultipartyDecryptLead
  Orchestrator->Party2: b_lead = c_0 + s_lead*c_1 + noise
  Party2->Orchestrator: Return b_lead
  Orchestrator->PartyN: Send Ciphertext (c_0, c_1)
  PartyN->Orchestrator: MultipartyDecryptMain
  Orchestrator->FusionParty: b_2 = s_2*c_1 + noise
  FusionParty->Orchestrator: Return b_2
```

**Sources**: [src/pke/lib/schemebase/base-multiparty.cpp L224-L288](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L224-L288)

## Implementation Classes and Functions

### Core Classes

| Class | File | Purpose |
| --- | --- | --- |
| `MultipartyBase<Element>` | [src/pke/lib/schemebase/base-multiparty.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp) | Base class implementing threshold decryption protocol |
| `MultipartyRNS` | [src/pke/lib/schemerns/rns-multiparty.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp) | RNS-specific implementation with noise flooding optimizations |
| `CryptoParametersRLWE<Element>` | Referenced throughout | Provides noise scale, discrete Gaussian generators, and multiparty mode settings |

**Sources**: [src/pke/lib/schemebase/base-multiparty.cpp L52-L288](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L52-L288)

 [src/pke/lib/schemerns/rns-multiparty.cpp L45-L170](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L45-L170)

### Key Functions

#### MultipartyDecryptLead

**Signature**: `Ciphertext<Element> MultipartyDecryptLead(ConstCiphertext<Element> ciphertext, const PrivateKey<Element> privateKey)`

**Implementation**:

* **Base implementation**: [src/pke/lib/schemebase/base-multiparty.cpp L224-L245](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L224-L245)
* **RNS implementation**: [src/pke/lib/schemerns/rns-multiparty.cpp L45-L109](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L45-L109)

**Behavior**:

1. Extracts secret key element `s` from `privateKey`
2. Drops RNS towers if ciphertext has fewer levels than key
3. Generates noise `e` based on multiparty mode:
* Standard: `DggType(NoiseFlooding::MP_SD)`
* `NOISE_FLOODING_MULTIPARTY`: Uniform over reduced basis with reverse CRT expansion
* `NOISE_FLOODING_DECRYPT`: Large Gaussian from flooding generator
4. Computes `b = c_0 + s * c_1 + noiseScale * e`
5. Returns new ciphertext containing only `b`

#### MultipartyDecryptMain

**Signature**: `Ciphertext<Element> MultipartyDecryptMain(ConstCiphertext<Element> ciphertext, const PrivateKey<Element> privateKey)`

**Implementation**:

* **Base implementation**: [src/pke/lib/schemebase/base-multiparty.cpp L248-L268](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L248-L268)
* **RNS implementation**: [src/pke/lib/schemerns/rns-multiparty.cpp L111-L170](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L111-L170)

**Behavior**:

1. Extracts secret key element `s` from `privateKey`
2. Drops RNS towers to match ciphertext level
3. Generates noise `e` using same strategy as `MultipartyDecryptLead`
4. Computes `b = s * c_1 + noiseScale * e` (note: **no c_0 term**)
5. Returns new ciphertext containing only `b`

#### MultipartyDecryptFusion

**Signature**: `DecryptResult MultipartyDecryptFusion(const std::vector<Ciphertext<Element>>& ciphertextVec, NativePoly* plaintext)`

**Implementation**: [src/pke/lib/schemebase/base-multiparty.cpp L271-L288](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L271-L288)

**Behavior**:

1. Sums the first element of all partial ciphertexts: `b = b_0 + b_1 + ... + b_n`
2. Converts result to `COEFFICIENT` format
3. Extracts `NativePoly` representation
4. Writes to output parameter `plaintext`
5. Returns `DecryptResult` with plaintext length

**Sources**: [src/pke/lib/schemebase/base-multiparty.cpp L224-L288](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L224-L288)

 [src/pke/lib/schemerns/rns-multiparty.cpp L45-L170](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L45-L170)

## RNS Tower Management

During threshold decryption, secret keys and ciphertexts may have different numbers of RNS limbs due to modulus switching operations. The implementation handles this by dropping towers from the secret key:

```
auto s(privateKey->GetPrivateElement());
size_t sizeQ = s.GetParams()->GetParams().size();
size_t sizeQl = cv[0].GetParams()->GetParams().size();
size_t diffQl = sizeQ - sizeQl;
s.DropLastElements(diffQl);
```

This ensures that the secret key and ciphertext operate in compatible RNS bases during multiplication.

**Sources**: [src/pke/lib/schemerns/rns-multiparty.cpp L52-L59](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L52-L59)

 [src/pke/lib/schemerns/rns-multiparty.cpp L118-L124](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L118-L124)

## Security Considerations

### Noise Flooding Parameters

The noise standard deviation must be chosen to satisfy:

```
σ_flood ≥ 2^λ · σ_key · ||s||
```

where:

* `λ` is the statistical security parameter
* `σ_key` is the secret key noise standard deviation
* `||s||` is the norm of the secret key

OpenFHE provides `NoiseFlooding::MP_SD` as a default value that satisfies standard security requirements.

### Information Theoretic Security

When `NOISE_FLOODING_MULTIPARTY` mode is enabled with sufficient noise magnitude, the protocol achieves **information-theoretic security**: an adversary observing all partial decryptions learns nothing about individual secret key shares beyond what can be inferred from the final plaintext.

### Practical Trade-offs

| Configuration | Security | Noise Growth | Performance |
| --- | --- | --- | --- |
| Standard `MP_SD` | Computational | Moderate | Fast |
| `NOISE_FLOODING_MULTIPARTY` | Information-theoretic | High | Slower (requires ≥3 limbs) |
| `NOISE_FLOODING_DECRYPT` | Enhanced computational | High | Moderate |

**Sources**: [src/pke/lib/schemerns/rns-multiparty.cpp L61-L101](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L61-L101)

 [src/pke/lib/schemerns/rns-multiparty.cpp L127-L162](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L127-L162)

## Code Entity Mapping

```mermaid
flowchart TD

subgraph Parameters ["Parameters"]
end

subgraph Noise_Generators ["Noise Generators"]
end

subgraph Decryption_Functions ["Decryption Functions"]
end

subgraph RNS_Implementation ["RNS Implementation"]
end

subgraph Base_Classes ["Base Classes"]
end

subgraph Supporting_Functions ["Supporting Functions"]
end

PolynomialRound["PolynomialRound()rns-multiparty.cpp:241"]
ExtendBasis["ExtendBasis()rns-multiparty.cpp:296"]
MultipartyBase["MultipartyBase<Element>base-multiparty.cpp:52"]
MultipartyRNS["MultipartyRNSrns-multiparty.cpp:44"]
Lead["MultipartyDecryptLead()base: line 224RNS: line 45"]
Main["MultipartyDecryptMain()base: line 248RNS: line 111"]
Fusion["MultipartyDecryptFusion()base: line 271"]
DggType["DggTypeDiscrete Gaussian Generator"]
DugType["DugTypeDiscrete Uniform Generator"]
NoiseFlooding["NoiseFlooding::MP_SDStandard deviation constant"]
CryptoParamsRLWE["CryptoParametersRLWEGetNoiseScale()GetDiscreteGaussianGenerator()GetMultipartyMode()"]

    MultipartyBase --> Lead
    MultipartyBase --> Main
    MultipartyBase --> Fusion
    MultipartyRNS --> Lead
    MultipartyRNS --> Main
    Lead --> DggType
    Lead --> DugType
    Lead --> NoiseFlooding
    Main --> DggType
    Main --> DugType
    Main --> NoiseFlooding
    Lead --> CryptoParamsRLWE
    Main --> CryptoParamsRLWE
    Fusion --> CryptoParamsRLWE
    PolynomialRound --> ExtendBasis
```

**Sources**: [src/pke/lib/schemebase/base-multiparty.cpp L52-L288](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L52-L288)

 [src/pke/lib/schemerns/rns-multiparty.cpp L1-L509](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemerns/rns-multiparty.cpp#L1-L509)

## Usage Example Pattern

```
// Assume parties have already generated joint keys using MultipartyKeyGen

// Phase 1: Lead party decryption
auto partialCt0 = cryptoContext->MultipartyDecryptLead(ciphertext, privateKey0);

// Phase 2: Main parties decryption
auto partialCt1 = cryptoContext->MultipartyDecryptMain(ciphertext, privateKey1);
auto partialCt2 = cryptoContext->MultipartyDecryptMain(ciphertext, privateKey2);

// Phase 3: Fusion (at a designated party or orchestrator)
std::vector<Ciphertext<DCRTPoly>> partialCiphertextVec = {
    partialCt0, partialCt1, partialCt2
};
Plaintext plaintextDecrypted;
cryptoContext->MultipartyDecryptFusion(partialCiphertextVec, &plaintextDecrypted);
```

**Note**: The actual API is accessed through `CryptoContext` methods that delegate to the scheme-specific implementations.

**Sources**: [src/pke/lib/schemebase/base-multiparty.cpp L224-L288](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L224-L288)

## Relation to Other Multiparty Operations

Threshold decryption is part of the broader multiparty FHE framework:

* **Key Generation** ([#11.1](/pfsongzw/openfhe-development/11.1-multiparty-key-generation)): Parties use `MultipartyKeyGen` to create joint public keys and individual secret key shares
* **Evaluation Key Generation**: Parties use `MultiKeySwitchGen`, `MultiEvalAutomorphismKeyGen`, etc. to create joint evaluation keys
* **Threshold Decryption** (this page): Parties collaboratively decrypt using their secret key shares
* **Interactive Bootstrapping** ([#11.3](/pfsongzw/openfhe-development/11.3-interactive-bootstrapping)): Extended protocol for bootstrapping with `IntBootDecrypt`, `IntBootEncrypt`, and `IntBootAdd`

All these operations maintain the security property that no single party can perform the operation alone or learn another party's secret key share.

**Sources**: [src/pke/lib/schemebase/base-multiparty.cpp L1-L421](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/schemebase/base-multiparty.cpp#L1-L421)