# Parameter Generation

> **Relevant source files**
> * [src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h)
> * [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h)
> * [src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h)
> * [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h)
> * [src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h)
> * [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h)
> * [src/pke/include/schemebase/base-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-cryptoparameters.h)
> * [src/pke/include/schemebase/rlwe-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/rlwe-cryptoparameters.h)

This page documents the parameter generation system in OpenFHE, which is responsible for creating and configuring cryptographic parameters that determine the security, performance, and functionality of homomorphic encryption schemes. Parameter generation is a critical first step in using any encryption scheme within OpenFHE, as it establishes the mathematical foundations upon which all cryptographic operations are built.

For information about CryptoContext, which uses these parameters, see [CryptoContext](/openfheorg/openfhe-development/2.1-cryptocontext). For information about the mathematical foundations underlying these parameters, see [Mathematical Foundations](/openfheorg/openfhe-development/2.3-mathematical-foundations).

## Parameter Hierarchy

OpenFHE implements a hierarchical parameter system that allows for specialization across different encryption schemes while sharing common functionality.

```mermaid
classDiagram
    class CryptoParametersBase {
        +GetPlaintextModulus()
        +GetElementParams()
        +GetEncodingParams()
        +SetPlaintextModulus()
        +SetElementParams()
        +SetEncodingParams()
    }
    class CryptoParametersRLWE {
        +GetDistributionParameter()
        +GetAssuranceMeasure()
        +GetNoiseScale()
        +GetDigitSize()
        +GetSecretKeyDist()
        +GetStdLevel()
        +GetMaxRelinSkDeg()
        +SetDistributionParameter()
        +SetNoiseScale()
        +SetDigitSize()
    }
    class CryptoParametersRNS {
        +GetScalingTechnique()
        +GetKeySwitchTechnique()
        +GetEncryptionTechnique()
        +GetMultiplicationTechnique()
        +PrecomputeCRTTables()
    }
    class CryptoParametersBFVRNS {
        +PrecomputeCRTTables()
        +FindAuxPrimeStep()
    }
    class CryptoParametersBGVRNS {
        +PrecomputeCRTTables()
        +FindAuxPrimeStep()
    }
    class CryptoParametersCKKSRNS {
        +PrecomputeCRTTables()
        +FindAuxPrimeStep()
    }
    CryptoParametersBase -- CryptoParametersRLWE
    CryptoParametersRLWE -- CryptoParametersRNS
    CryptoParametersRNS -- CryptoParametersBFVRNS
    CryptoParametersRNS -- CryptoParametersBGVRNS
    CryptoParametersRNS -- CryptoParametersCKKSRNS
```

Sources: [src/pke/include/schemebase/base-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-cryptoparameters.h)

 [src/pke/include/schemebase/rlwe-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/rlwe-cryptoparameters.h)

 [src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h)

 [src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h)

 [src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h)

### Base Parameters

At the foundation of parameter generation is the `CryptoParametersBase` class, which contains:

* Element parameters (ring dimension, modulus)
* Encoding parameters (plaintext modulus, batch size)

These base parameters are essential for all encryption schemes and provide the fundamental mathematical structures required for homomorphic operations.

Source: [src/pke/include/schemebase/base-cryptoparameters.h L53-L208](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-cryptoparameters.h#L53-L208)

### RLWE Parameters

The `CryptoParametersRLWE` class extends the base parameters with Ring Learning With Error (RLWE) specific settings:

* Distribution parameter (standard deviation for Gaussian distribution)
* Assurance measure (security parameter)
* Noise scale (controls noise growth)
* Digit size (for key switching)
* Secret key distribution (Gaussian or uniform ternary)
* Security level (based on HomomorphicEncryption.org standards)

These parameters are crucial for the security and correctness of RLWE-based schemes.

Source: [src/pke/include/schemebase/rlwe-cryptoparameters.h L56-L543](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/rlwe-cryptoparameters.h#L56-L543)

### Scheme-Specific Parameters

Each encryption scheme (BFV, BGV, CKKS) has its own parameter class that inherits from the RLWE parameters and adds scheme-specific functionality:

* `CryptoParametersBFVRNS`: Parameters for the BFV scheme with RNS optimization
* `CryptoParametersBGVRNS`: Parameters for the BGV scheme with RNS optimization
* `CryptoParametersCKKSRNS`: Parameters for the CKKS scheme with RNS optimization

These classes implement scheme-specific methods like `PrecomputeCRTTables()` that prepare the necessary Chinese Remainder Theorem tables for efficient polynomial operations.

Sources: [src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h)

 [src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h)

 [src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h)

## Parameter Generation Process

The parameter generation process follows a consistent pattern across all encryption schemes in OpenFHE.

```mermaid
flowchart TD

subgraph CryptoContext_Creation ["CryptoContext Creation"]
end

subgraph Parameter_Configuration ["Parameter Configuration"]
end

subgraph Internal_Generation ["Internal Generation"]
end

subgraph User_Interface ["User Interface"]
end

CCParams["CCParams Object"]
BFVGen["genCryptoContextBFVRNSInternal"]
BGVGen["genCryptoContextBGVRNSInternal"]
CKKSGen["genCryptoContextCKKSRNSInternal"]
GenType["Scheme Type"]
EP["EncodingParams"]
SecParam["Security Parameters"]
Technique["Technical Parameters"]
schemeParams["SchemeParams"]
Scheme["Encryption Scheme"]
CC["CryptoContext"]

    CCParams --> GenType
    GenType --> BFVGen
    GenType --> BGVGen
    GenType --> CKKSGen
    BFVGen --> EP
    BFVGen --> SecParam
    BFVGen --> Technique
    BGVGen --> EP
    BGVGen --> SecParam
    BGVGen --> Technique
    CKKSGen --> EP
    CKKSGen --> SecParam
    CKKSGen --> Technique
    EP --> schemeParams
    SecParam --> schemeParams
    Technique --> schemeParams
    schemeParams --> Params
    Params --> Scheme
    Scheme --> CC
```

Sources: [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h)

 [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h)

 [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h)

### User-Defined Parameters (CCParams)

Users initialize parameter generation by creating a `CCParams` object and configuring it with desired settings. This object serves as a high-level interface for specifying:

* Scheme type (BFV, BGV, CKKS)
* Security level
* Ring dimension
* Multiplicative depth
* Batch size
* Key switching technique
* Scaling technique
* Other scheme-specific settings

Example settings that can be configured in CCParams:

| Parameter | Description | Default |
| --- | --- | --- |
| SecurityLevel | Security level (e.g., HEStd_128_classic) | HEStd_NotSet |
| RingDim | Ring dimension (power of 2) | 0 |
| PlaintextModulus | Modulus for plaintext space | 0 |
| MultiplicativeDepth | Maximum circuit depth | 0 |
| ScalingModSize | Bit-length of scaling factor | 0 |
| BatchSize | Number of slots for packed encoding | 0 |
| DigitSize | Digit size for key switching | 0 |
| StandardDeviation | Standard deviation for error distribution | 3.19 |
| SecretKeyDist | Secret key distribution (GAUSSIAN/UNIFORM_TERNARY) | GAUSSIAN |
| MaxRelinSkDeg | Maximum relinearization key degree | 2 |
| KesSwitchTechnique | Key switching method (BV/HYBRID) | BV |
| ScalingTechnique | Scaling method (FIXEDMANUAL/FIXEDAUTO/FLEXIBLEAUTO/...) | FIXEDMANUAL |

### Internal Parameter Generation

Once configured, the CCParams object is passed to an internal generation function specific to the chosen scheme:

* `genCryptoContextBFVRNSInternal` for BFV
* `genCryptoContextBGVRNSInternal` for BGV
* `genCryptoContextCKKSRNSInternal` for CKKS

These functions process the user-defined parameters to create appropriate cryptographic parameters for each scheme. They handle important tasks like:

1. Creating encoding parameters
2. Setting security-related parameters (distribution parameter, assurance measure)
3. Configuring technique-specific parameters (key switching, scaling)
4. Setting scheme-specific parameters (noise scale)

Source: [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h L53-L103](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h#L53-L103)

 [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h L52-L108](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h#L52-L108)

 [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h L54-L139](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h#L54-L139)

### Parameter Initialization

After parameter generation, each scheme calls a specific initialization function:

* `ParamsGenBFVRNS` for BFV
* `ParamsGenBGVRNS` for BGV
* `ParamsGenCKKSRNS` for CKKS

These functions initialize the necessary moduli chains, create Chinese Remainder Theorem tables, and prepare the scheme for cryptographic operations.

## Scheme-Specific Parameter Generation

Each encryption scheme requires different parameter configurations due to their distinct mathematical structures and operational requirements.

### BFV Parameter Generation

BFV (Brakerski/Fan-Vercauteren) is designed for integer arithmetic and uses the following specific parameters:

* Noise scale is always set to 1
* Uses moduli sized according to multiplicative depth requirements
* Parameter generation focuses on optimal selection of CRT moduli for efficient RNS operations

The BFV parameter generation process is implemented in `genCryptoContextBFVRNSInternal` and includes:

1. Setting up encoding parameters with the user-specified plaintext modulus
2. Creating crypto parameters with the specified security settings
3. Setting the noise scale to 1 (specific to BFV)
4. Initializing the scheme with the necessary parameters

Source: [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h L53-L103](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h#L53-L103)

### BGV Parameter Generation

BGV (Brakerski-Gentry-Vaikuntanathan) also handles integer arithmetic but uses a different approach:

* Noise scale is set to the plaintext modulus
* Requires careful selection of modulus chain for leveled homomorphic operations
* Supports both leveled and fully homomorphic operations

The BGV parameter generation process is similar to BFV but has critical differences:

1. Noise scale is set to the plaintext modulus (not 1 as in BFV)
2. The modulus chain is constructed differently to support BGV's specific noise growth patterns
3. Special handling for the number of "large digits" based on multiplicative depth or PRE operations

Source: [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h L52-L108](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h#L52-L108)

### CKKS Parameter Generation

CKKS (Cheon-Kim-Kim-Song) is designed for approximate arithmetic on real numbers:

* Requires special handling for scaling factors
* Supports various scaling techniques (FIXEDMANUAL, FIXEDAUTO, FLEXIBLEAUTO, etc.)
* May need special configuration for noise flooding in certain security modes

The CKKS parameter generation process includes:

1. Setting up encoding parameters with the scaling modulus size
2. Special handling for noise flooding when using NOISE_FLOODING_DECRYPT mode
3. Creating crypto parameters with the appropriate scaling technique
4. Setting the noise scale to 1 (similar to BFV)
5. Initializing the scheme with parameters tailored for approximate arithmetic

Source: [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h L54-L139](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h#L54-L139)

## Parameter Selection Considerations

Choosing appropriate parameters is crucial for balancing security, performance, and functionality in homomorphic encryption.

```mermaid
flowchart TD

subgraph Functionality_Parameters ["Functionality Parameters"]
end

subgraph Performance_Parameters ["Performance Parameters"]
end

subgraph Security_Parameters ["Security Parameters"]
end

SecurityLevel["Security Level"]
RingDim["Ring Dimension"]
DistParam["Distribution Parameter"]
SecKeyDist["Secret Key Distribution"]
DigitSize["Digit Size"]
KeySwitchTech["Key Switching Technique"]
MultTech["Multiplication Technique"]
MultDepth["Multiplicative Depth"]
ScalTech["Scaling Technique"]
BatchSize["Batch Size"]
PtxtMod["Plaintext Modulus"]
Performance["Performance"]
ModuliChain["Moduli Chain Length"]
KeySwitchPerf["Key Switching Efficiency"]
PackingEfficiency["Packing Efficiency"]
MultPerf["Multiplication Performance"]
PrecisionManagement["Precision Management"]
MessageSpace["Message Space"]

    SecurityLevel --> RingDim
    SecurityLevel --> DistParam
    RingDim --> Performance
    RingDim --> MultDepth
    MultDepth --> ModuliChain
    DigitSize --> KeySwitchPerf
    KeySwitchTech --> KeySwitchPerf
    BatchSize --> PackingEfficiency
    MultTech --> MultPerf
    ScalTech --> PrecisionManagement
    PtxtMod --> MessageSpace
```

Sources: [src/pke/include/schemebase/rlwe-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/rlwe-cryptoparameters.h)

 [src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bfvrns/bfvrns-cryptoparameters.h)

 [src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bgvrns/bgvrns-cryptoparameters.h)

 [src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/ckksrns/ckksrns-cryptoparameters.h)

### Security Parameters

The security of OpenFHE schemes is primarily determined by:

1. **Security Level**: Using HomomorphicEncryption.org standard security levels:

* HEStd_128_classic: 128-bit classical security
* HEStd_192_classic: 192-bit classical security
* HEStd_256_classic: 256-bit classical security
* HEStd_128_quantum: 128-bit quantum security
* HEStd_192_quantum: 192-bit quantum security
* HEStd_256_quantum: 256-bit quantum security
2. **Ring Dimension**: Must be a power of 2 and is typically determined by the security level
3. **Distribution Parameter**: Controls the standard deviation of the error distribution
4. **Secret Key Distribution**: Can be GAUSSIAN (default) or UNIFORM_TERNARY

### Performance Parameters

Performance-related parameters include:

1. **Digit Size**: Controls the granularity of key switching operations
2. **Key Switching Technique**:

* BV: Basic key switching (smaller keys, slower operations)
* HYBRID: Hybrid key switching (balance between key size and speed)
3. **Multiplication Technique**:

* HPS: Halevi-Polyakov-Shoup technique
* BEHZ: Bajard-Eynard-Hasan-Zucca technique

### Functionality Parameters

Parameters that affect functionality include:

1. **Multiplicative Depth**: Maximum depth of multiplication operations
2. **Scaling Technique** (particularly important for CKKS):

* FIXEDMANUAL: Fixed scaling factor with manual rescaling
* FIXEDAUTO: Fixed scaling factor with automatic rescaling
* FLEXIBLEAUTO: Flexible scaling factor with automatic rescaling
* FLEXIBLEAUTOEXT: Extended flexible scaling factor with automatic rescaling
3. **Batch Size**: Number of slots for packed encryption
4. **Plaintext Modulus**: Determines the message space for BGV/BFV schemes

## Typical Parameter Generation Workflow

The typical workflow for parameter generation in OpenFHE is:

1. Create a `CCParams` object
2. Configure parameters based on application requirements
3. Call `GenCryptoContext()` with the appropriate scheme type
4. Enable desired features on the resulting `CryptoContext`
5. Generate keys and begin cryptographic operations

Here's a more detailed look at the process:

```mermaid
sequenceDiagram
  participant App
  participant CC
  participant Gen
  participant Params
  participant Scheme

  App->CC: Create CCParams object
  App->CC: Configure parameters
  App->CC: GenCryptoContext()
  CC->Gen: Call scheme-specific internal generator
  Gen->Params: Create appropriate CryptoParameters
  Gen->Scheme: Initialize scheme with parameters
  Scheme->Params: ParamsGenXXXRNS()
  Gen->CC: Return CryptoContext with initialized parameters
  CC->App: Return CryptoContext
  App->CC: Enable features (PKE, KeySwitch, PRE, etc.)
  App->CC: KeyGen()
```

Sources: [src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bfvrns/gen-cryptocontext-bfvrns-internal.h)

 [src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/bgvrns/gen-cryptocontext-bgvrns-internal.h)

 [src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/ckksrns/gen-cryptocontext-ckksrns-internal.h)

## Conclusion

Parameter generation is a critical step in using OpenFHE effectively. The process involves:

1. Understanding the hierarchical structure of parameters (Base → RLWE → Scheme-specific)
2. Selecting appropriate security parameters based on application requirements
3. Configuring performance parameters to optimize execution
4. Setting functionality parameters to enable specific cryptographic operations

The parameter generation system in OpenFHE provides flexibility across different encryption schemes while maintaining a consistent interface through the `CCParams` object. This design allows users to work with homomorphic encryption without needing to understand all the intricate mathematical details of the underlying schemes.