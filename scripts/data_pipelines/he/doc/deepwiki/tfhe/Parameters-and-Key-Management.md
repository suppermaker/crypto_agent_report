# Parameters and Key Management

> **Relevant source files**
> * [tfhe/examples/utilities/generates_test_keys.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/examples/utilities/generates_test_keys.rs)
> * [tfhe/src/c_api/shortint/parameters.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/c_api/shortint/parameters.rs)
> * [tfhe/src/core_crypto/commons/parameters.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/parameters.rs)
> * [tfhe/src/js_on_wasm_api/shortint.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/js_on_wasm_api/shortint.rs)
> * [tfhe/src/shortint/client_key/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/client_key/mod.rs)
> * [tfhe/src/shortint/engine/client_side.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/engine/client_side.rs)
> * [tfhe/src/shortint/engine/public_side.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/engine/public_side.rs)
> * [tfhe/src/shortint/keycache.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/keycache.rs)
> * [tfhe/src/shortint/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/mod.rs)
> * [tfhe/src/shortint/parameters/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/parameters/mod.rs)
> * [tfhe/src/shortint/prelude.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/prelude.rs)
> * [tfhe/src/shortint/public_key/compressed.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/public_key/compressed.rs)
> * [tfhe/src/shortint/public_key/standard.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/public_key/standard.rs)

This document describes the parameter system and key management infrastructure in TFHE-rs. It covers `ShortintParameterSet`, key generation processes, `ClientKey` and `ServerKey` structures, and the keycache system for efficient key management.

## Overview

TFHE-rs uses a parameter-driven approach to configure cryptographic schemes and generate corresponding keys. The system is built around `ShortintParameterSet` which defines all cryptographic parameters, and a keycache system that efficiently manages key generation and storage.

```mermaid
flowchart TD

subgraph Key_Management ["Key Management"]
end

subgraph Key_Generation ["Key Generation"]
end

subgraph Parameter_Layer ["Parameter Layer"]
end

ParamSet["ShortintParameterSet"]
PBSParams["PBSParameters"]
WopbsParams["WopbsParameters"]
ClientKeyGen["ClientKey::new()"]
ServerKeyGen["ServerKey::new()"]
Engine["ShortintEngine"]
Keycache["Keycache"]
SharedKey["SharedKey"]
FileStorage["FileStorage"]

    ParamSet --> PBSParams
    ParamSet --> WopbsParams
    ParamSet --> ClientKeyGen
    ClientKeyGen --> Engine
    Engine --> ServerKeyGen
    ClientKeyGen --> Keycache
    Keycache --> SharedKey
    Keycache --> FileStorage
```

*Diagram: Parameter and key management system architecture*

Sources: [tfhe/src/shortint/parameters/mod.rs L368-L630](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/parameters/mod.rs#L368-L630)

 [tfhe/src/shortint/keycache.rs L508-L589](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/keycache.rs#L508-L589)

## ShortintParameterSet Structure

`ShortintParameterSet` is the central configuration structure that defines all cryptographic parameters for the shortint scheme. It supports different parameter configurations through an inner enum structure.

```mermaid
classDiagram
    class ShortintParameterSet {
        +inner: ShortintParameterSetInner
        +new_pbs_param_set()
        +new_wopbs_param_set()
        +pbs_parameters()
        +wopbs_parameters()
        +lwe_dimension()
        +glwe_dimension()
        +message_modulus()
        +carry_modulus()
    }
    class ShortintParameterSetInner {
        «enumeration»
        PBSOnly(PBSParameters)
        WopbsOnly(WopbsParameters)
        PBSAndWopbs(PBSParameters, WopbsParameters)
        KS32PBS(KeySwitch32PBSParameters)
    }
    class PBSParameters {
        «enumeration»
        PBS(ClassicPBSParameters)
        MultiBitPBS(MultiBitPBSParameters)
    }
    class ClassicPBSParameters {
        +lwe_dimension: LweDimension
        +glwe_dimension: GlweDimension
        +polynomial_size: PolynomialSize
        +message_modulus: MessageModulus
        +carry_modulus: CarryModulus
        +pbs_base_log: DecompositionBaseLog
        +pbs_level: DecompositionLevelCount
    }
    ShortintParameterSet --> ShortintParameterSetInner
    ShortintParameterSetInner --> PBSParameters
    PBSParameters --> ClassicPBSParameters
```

*Diagram: ShortintParameterSet class hierarchy and structure*

Sources: [tfhe/src/shortint/parameters/mod.rs L344-L630](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/parameters/mod.rs#L344-L630)

 [tfhe/src/shortint/parameters/mod.rs L122-L342](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/parameters/mod.rs#L122-L342)

### Parameter Set Types

The system supports four main parameter configurations:

| Type | Description | Use Case |
| --- | --- | --- |
| `PBSOnly` | Contains only PBS parameters | Standard homomorphic operations |
| `WopbsOnly` | Contains only WoPBS parameters | Lookup table operations only |
| `PBSAndWopbs` | Contains both PBS and WoPBS | Combined operations |
| `KS32PBS` | 32-bit key switching with PBS | Specialized key switching scenarios |

Sources: [tfhe/src/shortint/parameters/mod.rs L347-L366](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/parameters/mod.rs#L347-L366)

## Key Generation from Parameters

Keys are generated from parameter sets through a structured process that creates the necessary cryptographic material for both client and server operations.

```mermaid
sequenceDiagram
  participant App
  participant Params
  participant Engine
  participant CK
  participant SK

  App->Params: Select parameter set
  App->CK: ClientKey::new(params)
  CK->Engine: new_client_key()
  Engine->CK: Generate LWE secret key
  App->SK: Generate GLWE secret key
  SK->Engine: Return ClientKey
  Engine->SK: ServerKey::new(&client_key)
```

*Diagram: Key generation sequence from parameters*

Sources: [tfhe/src/shortint/client_key/mod.rs L85-L91](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/client_key/mod.rs#L85-L91)

 [tfhe/src/shortint/engine/client_side.rs L19-L69](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/engine/client_side.rs#L19-L69)

### ClientKey Structure

`ClientKey` contains atomic pattern information that encapsulates the secret keys and parameter configuration:

```mermaid
classDiagram
    class ClientKey {
        +atomic_pattern: AtomicPatternClientKey
        +new(parameters)
        +encrypt(message)
        +decrypt(ciphertext)
        +parameters()
        +encryption_key()
    }
    class AtomicPatternClientKey {
        «enumeration»
        Standard(StandardAtomicPatternClientKey)
        KeySwitch32(KeySwitch32AtomicPatternClientKey)
    }
    class StandardAtomicPatternClientKey {
        +pbs_secret_key: PBSSecretKey
        +wopbs_secret_key: Option<WopbsSecretKey>
        +parameters: PBSParameters
    }
    ClientKey --> AtomicPatternClientKey
    AtomicPatternClientKey --> StandardAtomicPatternClientKey
```

*Diagram: ClientKey internal structure*

Sources: [tfhe/src/shortint/client_key/mod.rs L32-L71](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/client_key/mod.rs#L32-L71)

 [tfhe/src/shortint/client_key/atomic_pattern.rs L1-L50](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/client_key/atomic_pattern.rs#L1-L50)

## Keycache System

The keycache system provides efficient key management by caching generated keys to disk and memory, avoiding expensive regeneration of identical keys.

```mermaid
classDiagram
    class Keycache {
        +inner: ImplKeyCache
        +get_from_param(param)
        +clear_in_memory_cache()
    }
    class ImplKeyCache {
        +storage: FileStorage
        +get(params)
        +get_with_closure(params, generator)
    }
    class SharedKey {
        +inner: GenericSharedKey
        +client_key()
        +server_key()
    }
    class FileStorage {
        +base_path: String
        +new(path)
    }
    class SharedWopbsKey {
        +inner: GenericSharedKey
        +wopbs: GenericSharedKey
        +client_key()
        +server_key()
        +wopbs_key()
    }
    Keycache --> ImplKeyCache
    ImplKeyCache --> FileStorage
    Keycache --> SharedKey
    Keycache --> SharedWopbsKey
```

*Diagram: Keycache system architecture*

Sources: [tfhe/src/shortint/keycache.rs L508-L589](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/keycache.rs#L508-L589)

 [tfhe/src/shortint/keycache.rs L522-L574](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/keycache.rs#L522-L574)

### Global Cache Instances

The system provides several global cache instances for different key types:

```mermaid
flowchart TD

subgraph Key_Types ["Key Types"]
end

subgraph Storage_Locations ["Storage Locations"]
end

subgraph Global_Caches ["Global Caches"]
end

KEY_CACHE["KEY_CACHE"]
KEY_CACHE_WOPBS["KEY_CACHE_WOPBS"]
KEY_CACHE_KSK["KEY_CACHE_KSK"]
ClientServer["../keys/shortint/client_server"]
Wopbs["../keys/shortint/wopbs_v0"]
Ksk["../keys/shortint/ksk"]
Standard["(ClientKey, ServerKey)"]
WopbsKeys["WopbsKey"]
KeySwitching["KeySwitchingKey"]
```

*Diagram: Global cache instances and their storage locations*

Sources: [tfhe/src/shortint/keycache.rs L508-L520](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/keycache.rs#L508-L520)

 [tfhe/src/shortint/keycache.rs L678-L687](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/keycache.rs#L678-L687)

## Parameter Selection and Usage

Parameters are selected based on security requirements and operational needs. The system provides many predefined parameter sets with different security levels and performance characteristics.

### Common Parameter Sets

| Parameter Set | Message Bits | Carry Bits | Security Level | Performance |
| --- | --- | --- | --- | --- |
| `V1_3_PARAM_MESSAGE_1_CARRY_1_KS_PBS_GAUSSIAN_2M128` | 1 | 1 | High | Moderate |
| `V1_3_PARAM_MESSAGE_2_CARRY_2_KS_PBS_GAUSSIAN_2M128` | 2 | 2 | High | Moderate |
| `V1_3_PARAM_MESSAGE_4_CARRY_4_KS_PBS_GAUSSIAN_2M64` | 4 | 4 | Medium | Fast |
| `PARAM_MESSAGE_2_CARRY_2_KS_PBS_TUNIFORM_2M128` | 2 | 2 | High | Moderate |

Sources: [tfhe/src/shortint/keycache.rs L16-L415](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/keycache.rs#L16-L415)

### Using the Keycache

The keycache system automatically manages key generation and storage:

```
// Using the global keycache
let keys = KEY_CACHE.get_from_param(V1_3_PARAM_MESSAGE_2_CARRY_2_KS_PBS_GAUSSIAN_2M128);
let client_key = keys.client_key();
let server_key = keys.server_key();

// For WoPBS operations
let wopbs_keys = KEY_CACHE_WOPBS.get_from_param((
    V1_3_PARAM_MESSAGE_2_CARRY_2_KS_PBS_GAUSSIAN_2M64,
    LEGACY_WOPBS_PARAM_MESSAGE_2_CARRY_2_KS_PBS
));
```

Sources: [tfhe/src/shortint/keycache.rs L576-L588](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/keycache.rs#L576-L588)

 [tfhe/src/shortint/keycache.rs L629-L649](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/keycache.rs#L629-L649)

### Parameter Conversion

The system supports automatic conversion between compatible parameter types:

```mermaid
flowchart TD

ClassicPBS["ClassicPBSParameters"]
MultiBitPBS["MultiBitPBSParameters"]
PBSParams["PBSParameters"]
APParams["AtomicPatternParameters"]
ParamSet["ShortintParameterSet"]
WopbsParams["WopbsParameters"]

    ClassicPBS --> PBSParams
    MultiBitPBS --> PBSParams
    PBSParams --> APParams
    APParams --> ParamSet
    WopbsParams --> ParamSet
```

*Diagram: Parameter type conversion hierarchy*

Sources: [tfhe/src/shortint/parameters/mod.rs L632-L662](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/parameters/mod.rs#L632-L662)

## Core Parameter Types

The parameter system is built on several fundamental types that define the cryptographic behavior:

### Message and Carry Moduli

```mermaid
classDiagram
    class MessageModulus {
        +value: u64
        +corresponding_max_degree()
    }
    class CarryModulus {
        +value: u64
    }
    class CiphertextModulus {
        +modulus: u64
        +is_native_modulus()
        +is_power_of_two()
        +try_new_power_of_2()
    }
    class MaxNoiseLevel {
        +level: u64
        +new(level)
        +get()
    }
```

*Diagram: Core parameter types for message space configuration*

Sources: [tfhe/src/shortint/parameters/mod.rs L78-L103](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/parameters/mod.rs#L78-L103)

 [tfhe/src/core_crypto/commons/parameters.rs L9-L402](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/parameters.rs#L9-L402)

### Cryptographic Parameters

Key cryptographic parameters define the security and performance characteristics:

| Parameter | Type | Description |
| --- | --- | --- |
| `lwe_dimension` | `LweDimension` | Dimension of LWE secret key |
| `glwe_dimension` | `GlweDimension` | Dimension of GLWE secret key |
| `polynomial_size` | `PolynomialSize` | Size of polynomials in GLWE |
| `pbs_base_log` | `DecompositionBaseLog` | Base logarithm for PBS decomposition |
| `pbs_level` | `DecompositionLevelCount` | Number of decomposition levels |
| `ks_base_log` | `DecompositionBaseLog` | Base logarithm for key switching |
| `ks_level` | `DecompositionLevelCount` | Key switching decomposition levels |

Sources: [tfhe/src/core_crypto/commons/parameters.rs L69-L223](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/commons/parameters.rs#L69-L223)

## Named Parameters and Keycache Integration

The system uses a `NamedParam` trait to provide string identifiers for parameter sets, enabling efficient keycache operations:

```mermaid
flowchart TD

subgraph Key_Generation ["Key Generation"]
end

subgraph Cache_Key_Generation ["Cache Key Generation"]
end

subgraph Parameter_Naming ["Parameter Naming"]
end

NamedParam["NamedParam trait"]
ParamName["Parameter name string"]
ParamSet["ShortintParameterSet"]
CacheKey["Cache key"]
FileStorage["File storage path"]
CachedKeys["Cached keys"]
NewKeys["Generate new keys"]
DiskStorage["Disk storage"]

    ParamSet --> NamedParam
    NamedParam --> ParamName
    ParamName --> CacheKey
    CacheKey --> FileStorage
    FileStorage --> CachedKeys
    FileStorage --> NewKeys
    NewKeys --> DiskStorage
    DiskStorage --> CachedKeys
```

*Diagram: Named parameter system and cache integration*

Sources: [tfhe/src/shortint/keycache.rs L16-L415](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/keycache.rs#L16-L415)

 [tfhe/src/shortint/keycache.rs L417-L451](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/keycache.rs#L417-L451)

### Parameter Validation and Conformance

The system includes parameter validation to ensure compatibility:

```mermaid
classDiagram
    class CiphertextConformanceParams {
        +ct_params: LweCiphertextConformanceParams
        +message_modulus: MessageModulus
        +carry_modulus: CarryModulus
        +degree: Degree
        +noise_level: NoiseLevel
    }
    class CompressedCiphertextConformanceParams {
        +ct_params: GlweCiphertextConformanceParams
        +lwe_per_glwe: LweCiphertextCount
        +message_modulus: MessageModulus
        +carry_modulus: CarryModulus
    }
    class PBSConformanceParams {
        +base_log: DecompositionBaseLog
        +level: DecompositionLevelCount
        +in_lwe_dimension: LweDimension
        +out_glwe_dimension: GlweDimension
    }
```

*Diagram: Parameter conformance validation structures*

Sources: [tfhe/src/shortint/parameters/mod.rs L129-L196](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/parameters/mod.rs#L129-L196)

## Bootstrapping for Noise Management

Homomorphic operations increase noise in ciphertexts. The bootstrapping key enables the server to perform bootstrapping operations that reduce this noise:

```mermaid
flowchart TD

subgraph Programmable_Bootstrapping_PBS ["Programmable Bootstrapping (PBS)"]
end

NoisyCT["Noisy Ciphertext"]
ModSwitch["Modulus Switching"]
BlindRotate["Blind Rotation"]
SampleExtract["Sample Extraction"]
KeySwitch["Key Switching"]
RefreshedCT["Refreshed Ciphertext"]

    NoisyCT --> ModSwitch
    ModSwitch --> BlindRotate
    BlindRotate --> SampleExtract
    SampleExtract --> KeySwitch
    KeySwitch --> RefreshedCT
```

*Diagram: Bootstrapping process for noise reduction*

Sources: [tfhe/src/shortint/server_key/mod.rs L785-L859](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/shortint/server_key/mod.rs#L785-L859)

## Best Practices for Key Management

1. **Keep the ClientKey Secret**: The ClientKey contains sensitive cryptographic material and should never be shared
2. **ServerKey is Public**: The ServerKey can be safely shared with untrusted servers
3. **Parameter Selection**: Choose appropriate parameters based on security requirements and computational needs
4. **Key Generation Cost**: Key generation is computationally expensive, especially for high-security parameters
5. **Key Size Considerations**: ServerKeys can be large, particularly due to the bootstrapping key

## Conclusion

The client and server keys form the foundation of TFHE-rs's homomorphic encryption system. The ClientKey enables secure encryption and decryption, while the ServerKey enables secure computation on encrypted data. Understanding the structure and relationships between these keys is essential for implementing secure and efficient homomorphic encryption applications.