# Security and Mode Enumerations

> **Relevant source files**
> * [src/core/include/lattice/stdlatticeparms.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h)
> * [src/core/lib/lattice/stdlatticeparms.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/stdlatticeparms.cpp)
> * [src/core/lib/math/dftransform.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/math/dftransform.cpp)
> * [src/pke/include/constants.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h)
> * [src/pke/include/scheme/scheme-swch-params.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/scheme/scheme-swch-params.h)
> * [src/pke/lib/constants-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp)

## Purpose and Scope

This page documents the security-related and operational mode enumerations that control security levels, noise management, and execution behavior throughout OpenFHE. These enumerations configure critical security properties and operational modes for cryptographic operations. For scheme-level and feature enumerations, see [14.1](/pfsongzw/openfhe-development/14.1-scheme-and-feature-enumerations). For technique-specific enumerations (scaling, key switching, multiplication), see [14.2](/pfsongzw/openfhe-development/14.2-technique-enumerations).

---

## SecurityLevel Enumeration

The `SecurityLevel` enum defines standardized security levels based on the Homomorphic Encryption Standard published by homomorphicencryption.org. It distinguishes between **classical** (pre-quantum) and **quantum** adversary models at three bit-security levels: 128, 192, and 256 bits.

### SecurityLevel Values

| Enum Value | Description | Security Model |
| --- | --- | --- |
| `HEStd_128_classic` | 128-bit security against classical attacks | Classical |
| `HEStd_192_classic` | 192-bit security against classical attacks | Classical |
| `HEStd_256_classic` | 256-bit security against classical attacks | Classical |
| `HEStd_128_quantum` | 128-bit security against quantum attacks | Quantum |
| `HEStd_192_quantum` | 192-bit security against quantum attacks | Quantum |
| `HEStd_256_quantum` | 256-bit security against quantum attacks | Quantum |
| `HEStd_NotSet` | Security level not specified (for testing/custom parameters) | None |

The quantum security levels account for attacks using Grover's algorithm and other quantum algorithms, requiring larger ring dimensions and moduli compared to classical security at the same bit-security level.

### StdLatticeParm Lookup System

The `SecurityLevel` enum integrates with the `StdLatticeParm` class to provide standardized parameter sets. The lookup system maps `(DistributionType, SecurityLevel, ringDimension)` tuples to maximum log modulus values, ensuring parameter choices meet the specified security requirements.

```mermaid
flowchart TD

subgraph Lookup_Tables ["Lookup Tables"]
end

User["User Configuration"]
SecLevel["SecurityLevelHEStd_128_classic,HEStd_192_classic, etc."]
Lookup["StdLatticeParm::FindMaxQor FindRingDim"]
DistType["DistributionTypeHEStd_uniform,HEStd_error,HEStd_ternary"]
RingDim["Ring Dimension1024, 2048, 4096, etc."]
MaxQ["Maximum log(Q)Ciphertext Modulus Bound"]
RingDimResult["Required Ring Dimensionfor given log(Q)"]
ParamGen["Parameter GenerationcomputeModuli"]
CryptoParams["CryptoParameterswith security guarantees"]
ByRing["byRing[distType][secLevel]ringDim → maxLogQ"]
ByLogQ["byLogQ[distType][secLevel]logQ → ringDim"]

    User --> SecLevel
    SecLevel --> Lookup
    DistType --> Lookup
    RingDim --> Lookup
    Lookup --> MaxQ
    Lookup --> RingDimResult
    MaxQ --> ParamGen
    RingDimResult --> ParamGen
    ParamGen --> CryptoParams
    Lookup --> ByRing
    Lookup --> ByLogQ
```

The lookup tables are indexed by distribution type (3 values) and security level (6 values), containing parameter sets for ring dimensions from 1024 to 131072. For example, `HEStd_128_classic` with `HEStd_error` distribution and ring dimension 8192 supports a maximum log modulus of 220 bits.

**Sources:** [src/core/include/lattice/stdlatticeparms.h L68-L76](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h#L68-L76)

 [src/core/lib/lattice/stdlatticeparms.cpp L48-L84](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/stdlatticeparms.cpp#L48-L84)

---

## DistributionType Enumeration

The `DistributionType` enum specifies the probability distribution used for secret key generation, which affects security parameter calculations in the `StdLatticeParm` lookup tables.

| Enum Value | Distribution | Security Properties |
| --- | --- | --- |
| `HEStd_uniform` | Uniform distribution over {0, 1} | More conservative parameters; larger noise |
| `HEStd_error` | Discrete Gaussian (error distribution) | Standard choice for most schemes |
| `HEStd_ternary` | Ternary distribution {-1, 0, 1} | Most common in practice; smallest parameters |

The ternary distribution typically allows the smallest ring dimensions and moduli for a given security level, while uniform distribution requires larger parameters. The `HEStd_error` distribution represents sampling from the error distribution used in LWE/RLWE security proofs.

**Sources:** [src/core/include/lattice/stdlatticeparms.h L62-L66](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h#L62-L66)

 [src/core/lib/lattice/stdlatticeparms.cpp L124-L262](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/stdlatticeparms.cpp#L124-L262)

---

## ProxyReEncryptionMode Enumeration

The `ProxyReEncryptionMode` enum controls security and noise management for proxy re-encryption (PRE) operations in the BGV scheme. PRE allows delegated decryption without revealing the original secret key, and these modes determine the security model and noise handling approach.

### ProxyReEncryptionMode Values

| Enum Value | Description | Security Guarantee | Noise Handling |
| --- | --- | --- | --- |
| `NOT_SET` | PRE mode not configured | None | N/A |
| `INDCPA` | IND-CPA secure PRE | Basic CPA security | Fixed noise |
| `FIXED_NOISE_HRA` | HRA-secure with fixed noise | Honest Re-encryption Attack security | Fixed noise budget |
| `NOISE_FLOODING_HRA` | HRA-secure with noise flooding | HRA security via flooding | Noise flooding applied |

### Security Models

* **INDCPA**: Provides indistinguishability under chosen-plaintext attacks. Suitable for semi-honest adversaries.
* **FIXED_NOISE_HRA**: Protects against honest re-encryption attacks where the re-encryption key may be maliciously generated. Uses careful noise management.
* **NOISE_FLOODING_HRA**: Strongest security model. Adds significant noise ("floods") to mask any secret information that might leak during re-encryption operations.

The `NOISE_FLOODING_HRA` mode requires `FIXEDMANUAL` scaling technique in BGV (validated during parameter generation) and significantly increases noise growth, which must be accounted for in depth calculations.

```mermaid
flowchart TD

subgraph ProxyReEncryptionMode_Usage ["ProxyReEncryptionMode Usage"]
end

BGVParams["BGV CCParams"]
SetPREMode["SetPREMode()"]
NoPRE["No PRE enabledStandard operations only"]
INDCPA["IND-CPA SecurityBasic PRE operations"]
FixedHRA["HRA SecurityControlled noise budget"]
FloodHRA["HRA SecurityNoise floodingRequires FIXEDMANUAL"]
Validate["Parameter ValidationChecks scaling technique"]
ReKeyGen["ReKeyGen()Generate re-encryption key"]
ReEncrypt["ReEncrypt()Re-encrypt ciphertext"]

    BGVParams --> SetPREMode
    SetPREMode --> Mode
    Mode --> NoPRE
    Mode --> INDCPA
    Mode --> FixedHRA
    Mode --> FloodHRA
    FloodHRA --> Validate
    Validate --> ReKeyGen
    ReKeyGen --> ReEncrypt
```

**Sources:** [src/pke/lib/constants-impl.cpp L144-L191](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L144-L191)

 [src/pke/include/constants.h L51-L53](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h#L51-L53)

---

## MultipartyMode Enumeration

The `MultipartyMode` enum controls noise flooding behavior during threshold multiparty operations, ensuring security when multiple parties jointly perform cryptographic operations.

### MultipartyMode Values

| Enum Value | Description | Use Case |
| --- | --- | --- |
| `INVALID_MULTIPARTY_MODE` | Mode not set or invalid | Uninitialized state |
| `FIXED_NOISE_MULTIPARTY` | Fixed noise budget | Standard multiparty operations |
| `NOISE_FLOODING_MULTIPARTY` | Noise flooding enabled | Enhanced security for threshold decryption |

### Noise Flooding in Multiparty Operations

Noise flooding in multiparty mode addresses the threat that colluding parties might extract information about individual secret keys from partial decryption shares. The `NOISE_FLOODING_MULTIPARTY` mode adds large random noise to partial decryption results before sharing them, masking any exploitable patterns.

This mode is particularly important in **threshold decryption** operations (`MultipartyDecryptLead`, `MultipartyDecryptMain`, `MultipartyDecryptFusion`) where each party contributes a decryption share. The noise is calibrated to hide the secret key information while still allowing correct final decryption when shares are combined.

**Sources:** [src/pke/lib/constants-impl.cpp L193-L234](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L193-L234)

 [src/pke/include/constants.h L55-L57](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h#L55-L57)

---

## ExecutionMode Enumeration

The `ExecutionMode` enum determines whether cryptographic operations are executed for actual computation or for noise estimation purposes.

| Enum Value | Description | Behavior |
| --- | --- | --- |
| `EXEC_EVALUATION` | Standard evaluation mode | Performs actual cryptographic operations |
| `EXEC_NOISE_ESTIMATION` | Noise estimation mode | Tracks noise growth without full computation |

### Noise Estimation Mode

When `EXEC_NOISE_ESTIMATION` is set, operations track noise growth through the computation without performing the full polynomial arithmetic. This enables:

1. **Noise Budget Analysis**: Determining if a computation can complete within available noise budget
2. **Parameter Selection**: Choosing appropriate depths and moduli for a circuit
3. **Performance Planning**: Estimating when bootstrapping is required

The noise estimation mode is particularly useful during the circuit design phase, allowing developers to validate parameter choices before running expensive computations. It computes noise bounds (Berr, Bkey, Vnorm) for each operation without the computational overhead of full homomorphic evaluation.

**Sources:** [src/pke/lib/constants-impl.cpp L236-L271](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L236-L271)

 [src/pke/include/constants.h L59-L61](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h#L59-L61)

---

## DecryptionNoiseMode Enumeration

The `DecryptionNoiseMode` enum controls whether noise flooding is applied during decryption operations, providing additional security against side-channel attacks.

| Enum Value | Description | Security Impact |
| --- | --- | --- |
| `FIXED_NOISE_DECRYPT` | Standard decryption | No additional noise added |
| `NOISE_FLOODING_DECRYPT` | Noise flooding enabled | Masks decryption patterns |

The `NOISE_FLOODING_DECRYPT` mode adds random noise to the decryption process to prevent timing attacks or other side-channel analysis that might leak information about the secret key or plaintext structure. This is particularly important in settings where:

* Decryption timing might be observable
* Multiple decryptions are performed with the same key
* Protection against cache timing attacks is required

The noise is added in a way that preserves correctness while making the decryption process uniform in timing and computational patterns.

**Sources:** [src/pke/lib/constants-impl.cpp L273-L308](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L273-L308)

 [src/pke/include/constants.h L63-L65](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h#L63-L65)

---

## Conversion Utilities

All security and mode enumerations provide comprehensive conversion utilities for integration with configuration systems, serialization, and user interfaces.

### Available Conversions

```mermaid
flowchart TD

subgraph Error_Handling ["Error Handling"]
end

subgraph String_Representations ["String Representations"]
end

subgraph Conversion_Functions ["Conversion Functions"]
end

subgraph Enum_Type_T ["Enum Type T"]
end

EnumValue["Enum Value(e.g., HEStd_128_classic)"]
ToStr["operator<<(ostream, T)Enum → String"]
FromStr["convertToT(string)String → Enum"]
FromInt["convertToT(uint32_t)Integer → Enum"]
StrOut["String Output'HEStd_128_classic'"]
ValidStr["Valid String/Int"]
Success["Return Enum Value"]
InvalidStr["Invalid String/Int"]
Throw["OPENFHE_THROWException"]

    ValidStr --> Success
    InvalidStr --> Throw
    EnumValue --> ToStr
    ToStr --> StrOut
    StrOut --> FromStr
    FromStr --> EnumValue
    FromInt --> EnumValue
    FromStr --> ValidStr
    FromStr --> InvalidStr
    FromInt --> ValidStr
    FromInt --> InvalidStr
```

### Implementation Pattern

Each enumeration follows a consistent implementation pattern in [src/pke/include/constants.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h)

 and [src/pke/lib/constants-impl.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp)

:

1. **Stream Operator**: `std::ostream& operator<<(std::ostream&, EnumType)` - Converts enum to string for output
2. **String Converter**: `EnumType convertToEnumType(const std::string&)` - Parses string to enum
3. **Integer Converter**: `EnumType convertToEnumType(uint32_t)` - Converts numeric value to enum
4. **Exception Throwing**: All converters throw `OPENFHE_THROW` on invalid input

Example usage:

```
// String to enum
SecurityLevel secLevel = convertToSecurityLevel("HEStd_128_classic");

// Integer to enum (for deserialization)
ProxyReEncryptionMode preMode = convertToProxyReEncryptionMode(2);

// Enum to stream (for logging)
std::cout << "Security level: " << HEStd_192_quantum << std::endl;
// Output: Security level: HEStd_192_quantum
```

**Sources:** [src/pke/include/constants.h L47-L88](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/include/constants.h#L47-L88)

 [src/pke/lib/constants-impl.cpp L40-L531](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L40-L531)

---

## Enumeration Relationships and Usage Patterns

The security and mode enumerations work together to configure different security profiles across various operational contexts in OpenFHE.

```mermaid
flowchart TD

subgraph Security_Properties ["Security Properties"]
end

subgraph Operational_Contexts ["Operational Contexts"]
end

subgraph Security_Validation ["Security Validation"]
end

subgraph Parameter_Configuration ["Parameter Configuration"]
end

CCParams["CCParams Configuration"]
SecLevel["securityLevel:SecurityLevel"]
PREMode["PREMode:ProxyReEncryptionMode"]
MPMode["multipartyMode:MultipartyMode"]
ExecMode["executionMode:ExecutionMode"]
DecMode["decryptionNoiseMode:DecryptionNoiseMode"]
ParamLookup["StdLatticeParm::FindRingDimEnsures security requirements"]
PREValidation["Validate PRE ParametersCheck scaling technique"]
MPValidation["Validate Multiparty SetupCheck noise budgets"]
Context1["Standard OperationsEXEC_EVALUATIONFIXED_NOISE_DECRYPT"]
Context2["Proxy Re-EncryptionNOISE_FLOODING_HRABGV only"]
Context3["Threshold OperationsNOISE_FLOODING_MULTIPARTYMultipartyDecrypt*"]
Context4["Noise EstimationEXEC_NOISE_ESTIMATIONCircuit planning"]
Prop1["Standard IND-CPA"]
Prop2["HRA Security"]
Prop3["Collusion Resistance"]
Prop4["No SecurityEstimation only"]

    CCParams --> SecLevel
    CCParams --> PREMode
    CCParams --> MPMode
    CCParams --> ExecMode
    CCParams --> DecMode
    SecLevel --> ParamLookup
    PREMode --> PREValidation
    MPMode --> MPValidation
    ParamLookup --> Context1
    PREValidation --> Context2
    MPValidation --> Context3
    ExecMode --> Context4
    Context1 --> Prop1
    Context2 --> Prop2
    Context3 --> Prop3
    Context4 --> Prop4
```

### Common Usage Patterns

**Pattern 1: High-Security BGV with PRE**

```
CCParams<CryptoContextBGVRNS> params;
params.SetSecurityLevel(HEStd_256_classic);           // 256-bit classical security
params.SetPREMode(NOISE_FLOODING_HRA);                // HRA security for PRE
params.SetScalingTechnique(FIXEDMANUAL);              // Required for NOISE_FLOODING_HRA
```

**Pattern 2: Threshold Decryption with Flooding**

```
CCParams<CryptoContextCKKSRNS> params;
params.SetSecurityLevel(HEStd_128_quantum);           // 128-bit quantum security
params.SetMultipartyMode(NOISE_FLOODING_MULTIPARTY);  // Protect threshold shares
params.SetDecryptionNoiseMode(NOISE_FLOODING_DECRYPT);// Additional decryption security
```

**Pattern 3: Noise Budget Analysis**

```
CCParams<CryptoContextCKKSRNS> params;
params.SetSecurityLevel(HEStd_192_classic);
params.SetExecutionMode(EXEC_NOISE_ESTIMATION);       // Estimate without computation
// Run circuit to determine if depth is sufficient
```

**Sources:** [src/pke/lib/constants-impl.cpp L40-L531](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/lib/constants-impl.cpp#L40-L531)

 [src/core/lib/lattice/stdlatticeparms.cpp L116-L262](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/stdlatticeparms.cpp#L116-L262)

---

## Security Level Standard Parameter Sets

The `StdLatticeParm` class maintains 90 predefined parameter sets covering all combinations of distribution types, security levels, and common ring dimensions. These sets are initialized once and indexed for efficient lookup.

### Parameter Set Coverage

| Security Level | Ring Dimensions | Distribution Types | Total Parameter Sets |
| --- | --- | --- | --- |
| HEStd_128_classic | 1024 - 32768 | uniform, error, ternary | 18 sets |
| HEStd_192_classic | 1024 - 32768 | uniform, error, ternary | 18 sets |
| HEStd_256_classic | 1024 - 32768 | uniform, error, ternary | 18 sets |
| HEStd_128_quantum | 1024 - 131072 | uniform, error, ternary | 21 sets |
| HEStd_192_quantum | 1024 - 131072 | uniform, error, ternary | 21 sets |
| HEStd_256_quantum | 1024 - 131072 | uniform, error, ternary | 21 sets |

For example, `StdLatticeParm(HEStd_error, 16384, HEStd_128_classic, 440)` defines that with error distribution, ring dimension 16384, and 128-bit classical security, the maximum safe ciphertext modulus is 2^440.

**Sources:** [src/core/lib/lattice/stdlatticeparms.cpp L124-L262](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/lib/lattice/stdlatticeparms.cpp#L124-L262)

 [src/core/include/lattice/stdlatticeparms.h L82-L158](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/core/include/lattice/stdlatticeparms.h#L82-L158)