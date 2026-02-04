# Constants and Standards

> **Relevant source files**
> * [benchmark/src/fft-ckks-encoding.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/benchmark/src/fft-ckks-encoding.cpp)
> * [src/core/include/lattice/stdlatticeparms.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/stdlatticeparms.h)
> * [src/core/lib/lattice/stdlatticeparms.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/lattice/stdlatticeparms.cpp)
> * [src/core/lib/math/dftransform.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/math/dftransform.cpp)
> * [src/pke/include/constants.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/constants.h)
> * [src/pke/include/scheme/scheme-swch-params.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/scheme-swch-params.h)
> * [src/pke/lib/constants-impl.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/constants-impl.cpp)

This page documents the constants, enumerations, and standardized parameters used throughout the OpenFHE library. These constants provide a structured way to configure cryptographic algorithms, select security parameters, and ensure compliance with industry standards. For information about parameter generation and customization, see [Parameter Generation](/openfheorg/openfhe-development/2.2-parameter-generation).

## Security Parameter Standards

OpenFHE implements security parameters according to standards defined by homomorphicencryption.org. These parameters ensure that cryptographic operations maintain appropriate security levels while balancing performance considerations.

### Security Levels

The library defines security levels for both classical and quantum security models:

```mermaid
flowchart TD

subgraph SecurityLevel_Enum ["SecurityLevel Enum"]
end

HEStd_128_classic["HEStd_128_classic128-bit classical security"]
HEStd_192_classic["HEStd_192_classic192-bit classical security"]
HEStd_256_classic["HEStd_256_classic256-bit classical security"]
HEStd_128_quantum["HEStd_128_quantum128-bit quantum security"]
HEStd_192_quantum["HEStd_192_quantum192-bit quantum security"]
HEStd_256_quantum["HEStd_256_quantum256-bit quantum security"]
HEStd_NotSet["HEStd_NotSetSecurity level not specified"]
```

Sources: [src/core/include/lattice/stdlatticeparms.h L68-L76](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/stdlatticeparms.h#L68-L76)

 [src/core/lib/lattice/stdlatticeparms.cpp L48-L114](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/lattice/stdlatticeparms.cpp#L48-L114)

### Distribution Types

OpenFHE supports different coefficient distribution types for lattice-based cryptography:

```mermaid
flowchart TD

subgraph DistributionType_Enum ["DistributionType Enum"]
end

HEStd_uniform["HEStd_uniformUniform distribution"]
HEStd_error["HEStd_errorError distribution"]
HEStd_ternary["HEStd_ternaryTernary distribution {-1,0,1}"]
```

Sources: [src/core/include/lattice/stdlatticeparms.h L62-L66](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/stdlatticeparms.h#L62-L66)

### Standard Lattice Parameters

OpenFHE implements a comprehensive set of standard lattice parameters as defined by homomorphicencryption.org. These parameters specify the ring dimension and maximum bit-length for ciphertext modulus (`logQ`) based on:

1. Distribution type
2. Security level
3. Ring dimension

The standard parameters are pre-computed and stored in lookup tables for efficient access.

| Distribution Type | Security Level | Ring Dimension | Max logQ |
| --- | --- | --- | --- |
| HEStd_uniform | HEStd_128_classic | 1024 | 29 |
| HEStd_uniform | HEStd_192_classic | 1024 | 21 |
| HEStd_uniform | HEStd_256_classic | 1024 | 16 |
| HEStd_uniform | HEStd_128_classic | 2048 | 56 |
| ... | ... | ... | ... |
| HEStd_ternary | HEStd_256_quantum | 131072 | 1784 |

The full set includes 90+ parameter combinations that have been carefully chosen to meet security requirements.

```mermaid
flowchart TD

subgraph StdLatticeParm_Class ["StdLatticeParm Class"]
end

SLP["StdLatticeParm"]
FindQ["Get maximum logQ forgiven dimensions"]
FindDim["Get minimum ring dimensionfor given logQ"]
User["User Application"]
Tables["Standard Parameter Lookup TablesOrganized by distribution, security level,ring dimension, and logQ"]

    SLP --> FindQ
    SLP --> FindDim
    User --> SLP
    SLP --> Tables
```

Sources: [src/core/include/lattice/stdlatticeparms.h L82-L158](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/stdlatticeparms.h#L82-L158)

 [src/core/lib/lattice/stdlatticeparms.cpp L116-L262](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/lattice/stdlatticeparms.cpp#L116-L262)

## Cryptographic Scheme Features and Techniques

OpenFHE defines various enumerations to configure the features and techniques used in cryptographic schemes.

### Scheme Features

The `PKESchemeFeature` enumeration defines the capabilities that can be enabled in a cryptographic context:

```mermaid
flowchart TD

subgraph PKESchemeFeature ["PKESchemeFeature"]
end

PKE["PKEBasic encryption"]
KEYSWITCH["KEYSWITCHKey switching"]
PRE["PREProxy re-encryption"]
LEVELEDSHE["LEVELEDSHELeveled somewhat homomorphic encryption"]
ADVANCEDSHE["ADVANCEDSHEAdvanced SHE operations"]
MULTIPARTY["MULTIPARTYMultiparty computation"]
FHE["FHEFully homomorphic encryption"]
SCHEMESWITCH["SCHEMESWITCHSwitching between schemes"]
```

Sources: [src/pke/lib/constants-impl.cpp L40-L71](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/constants-impl.cpp#L40-L71)

### Technique Enumerations

OpenFHE defines multiple technique enumerations to configure cryptographic operations:

#### Scaling Techniques

```mermaid
flowchart TD

subgraph ScalingTechnique ["ScalingTechnique"]
end

FIXEDMANUAL["FIXEDMANUAL"]
FIXEDAUTO["FIXEDAUTO"]
FLEXIBLEAUTO["FLEXIBLEAUTO"]
FLEXIBLEAUTOEXT["FLEXIBLEAUTOEXT"]
NORESCALE["NORESCALE"]
```

Sources: [src/pke/lib/constants-impl.cpp L73-L130](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/constants-impl.cpp#L73-L130)

#### Key Switch Techniques

```mermaid
flowchart TD

subgraph KeySwitchTechnique ["KeySwitchTechnique"]
end

BV["BVBrakerski-Vaikuntanathan"]
HYBRID["HYBRIDHybrid key switching"]
```

Sources: [src/pke/lib/constants-impl.cpp L298-L334](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/constants-impl.cpp#L298-L334)

#### Encryption Techniques

```mermaid
flowchart TD

subgraph EncryptionTechnique ["EncryptionTechnique"]
end

STANDARD["STANDARDStandard encryption"]
EXTENDED["EXTENDEDExtended encryption"]
```

Sources: [src/pke/lib/constants-impl.cpp L336-L371](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/constants-impl.cpp#L336-L371)

#### Multiplication Techniques

```mermaid
flowchart TD

subgraph MultiplicationTechnique ["MultiplicationTechnique"]
end

BEHZ["BEHZBajard-Eynard-Hasan-Zucca"]
HPS["HPSHalevi-Polyakov-Shoup"]
HPSPOVERQ["HPSPOVERQHPS with P/Q optimization"]
HPSPOVERQLEVELED["HPSPOVERQLEVELEDLeveled version of HPSPOVERQ"]
```

Sources: [src/pke/lib/constants-impl.cpp L373-L420](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/constants-impl.cpp#L373-L420)

### Additional Mode Enumerations

OpenFHE also defines several mode enumerations for specific operations:

#### Proxy Re-Encryption Modes

```mermaid
flowchart TD

subgraph ProxyReEncryptionMode ["ProxyReEncryptionMode"]
end

NOT_SET["NOT_SET"]
INDCPA["INDCPAIND-CPA secure"]
FIXED_NOISE_HRA["FIXED_NOISE_HRAFixed noise for honest reencryption attacks"]
NOISE_FLOODING_HRA["NOISE_FLOODING_HRANoise flooding for HRA"]
```

Sources: [src/pke/lib/constants-impl.cpp L132-L179](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/constants-impl.cpp#L132-L179)

#### Multiparty Modes

```mermaid
flowchart TD

subgraph MultipartyMode ["MultipartyMode"]
end

INVALID_MULTIPARTY_MODE["INVALID_MULTIPARTY_MODE"]
FIXED_NOISE_MULTIPARTY["FIXED_NOISE_MULTIPARTY"]
NOISE_FLOODING_MULTIPARTY["NOISE_FLOODING_MULTIPARTY"]
```

Sources: [src/pke/lib/constants-impl.cpp L181-L222](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/constants-impl.cpp#L181-L222)

### Plaintext Encodings

The library supports multiple plaintext encoding methods:

```mermaid
flowchart TD

subgraph PlaintextEncodings ["PlaintextEncodings"]
end

COEF_PACKED_ENCODING["COEF_PACKED_ENCODINGCoefficient packing"]
STRING_ENCODING["STRING_ENCODINGString encoding"]
CKKS_PACKED_ENCODING["CKKS_PACKED_ENCODINGCKKS packed encoding"]
INVALID_ENCODING["INVALID_ENCODING"]
```

Sources: [src/pke/lib/constants-impl.cpp L422-L442](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/constants-impl.cpp#L422-L442)

## Parameter Configuration and Usage

OpenFHE uses these constants and enumerations throughout the library to configure cryptographic operations. The following diagram illustrates how these constants are used in parameter selection and scheme configuration:

```mermaid
flowchart TD

subgraph Scheme_Configuration ["Scheme Configuration"]
end

subgraph Parameter_Derivation ["Parameter Derivation"]
end

subgraph Parameter_Selection ["Parameter Selection"]
end

User["User"]
Security["SecurityLevel(HEStd_128_classic, etc.)"]
Distribution["DistributionType(HEStd_uniform, etc.)"]
ModulusSize["Modulus Size(logQ)"]
StdParams["StdLatticeParm"]
RingDim["Optimal Ring Dimension"]
MaxQ["Maximum logQ"]
Features["PKESchemeFeature(FHE, MULTIPARTY, etc.)"]
Techniques["Technique Choices(ScalingTechnique, etc.)"]
CryptoContext["CryptoContext"]

    User --> Security
    User --> Distribution
    User --> ModulusSize
    Security --> StdParams
    Distribution --> StdParams
    ModulusSize --> StdParams
    StdParams --> RingDim
    StdParams --> MaxQ
    User --> Features
    User --> Techniques
    Features --> CryptoContext
    Techniques --> CryptoContext
    RingDim --> CryptoContext
    MaxQ --> CryptoContext
```

### Conversion Functions

The library provides conversion functions to convert between string representations, numeric values, and enumeration constants. These functions are useful for configuration parsers and serialization:

* `convertToSecurityLevel` - Converts string or numeric representation to `SecurityLevel`
* `convertToScalingTechnique` - Converts to `ScalingTechnique`
* `convertToKeySwitchTechnique` - Converts to `KeySwitchTechnique`
* `convertToEncryptionTechnique` - Converts to `EncryptionTechnique`
* `convertToMultiplicationTechnique` - Converts to `MultiplicationTechnique`
* `convertToProxyReEncryptionMode` - Converts to `ProxyReEncryptionMode`
* `convertToMultipartyMode` - Converts to `MultipartyMode`
* `convertToExecutionMode` - Converts to `ExecutionMode`
* `convertToDecryptionNoiseMode` - Converts to `DecryptionNoiseMode`
* `convertToCompressionLevel` - Converts to `COMPRESSION_LEVEL`

Sources: [src/pke/include/constants.h L47-L86](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/constants.h#L47-L86)

 [src/pke/lib/constants-impl.cpp L73-L479](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/constants-impl.cpp#L73-L479)

## Mathematical Constants

OpenFHE uses mathematical constants in various operations, particularly for the Discrete Fourier Transform implementations used in CKKS encoding:

```mermaid
flowchart TD

subgraph DFT_Operations ["DFT Operations"]
end

subgraph Mathematical_Constants ["Mathematical Constants"]
end

PI["M_PIπ constant"]
ROOT_OF_UNITY["rootOfUnityTablePrecomputed roots of unity"]
KSIPOWS["m_ksiPowsPrecomputed powers of ksi(e^(2πi/m))"]
ANGLE["Angle calculations"]
FFT["FFT operations"]
FFTSpecial["FFTSpecial operations"]

    PI --> ANGLE
    KSIPOWS --> FFTSpecial
```

Sources: [src/core/lib/math/dftransform.cpp L47-L48](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/math/dftransform.cpp#L47-L48)

 [src/core/lib/math/dftransform.cpp L62-L69](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/math/dftransform.cpp#L62-L69)

 [src/core/lib/math/dftransform.cpp

92](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/math/dftransform.cpp#L92-L92)

## Standard Compliance

OpenFHE adheres to the standards defined by homomorphicencryption.org, which specifies security parameters for homomorphic encryption. The implementation of the `StdLatticeParm` class and its associated data structures ensures that the library offers compliant parameter sets across various security levels and distribution types.

Sources: [src/core/include/lattice/stdlatticeparms.h L51-L54](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/include/lattice/stdlatticeparms.h#L51-L54)

 [src/core/lib/lattice/stdlatticeparms.cpp L32-L34](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/core/lib/lattice/stdlatticeparms.cpp#L32-L34)