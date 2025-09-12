# Encryption Parameters and Context

> **Relevant source files**
> * [dotnet/tests/EncryptionParameterQualifiersTests.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/tests/EncryptionParameterQualifiersTests.cs)
> * [dotnet/tests/SEALContextTests.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/tests/SEALContextTests.cs)
> * [native/src/seal/context.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/context.cpp)
> * [native/src/seal/context.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/context.h)
> * [native/tests/seal/context.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/context.cpp)

The Encryption Parameters and Context system is the foundational component of Microsoft SEAL that handles parameter selection, validation, and setup for homomorphic encryption operations. This system provides the necessary infrastructure to ensure that encryption parameters are valid, secure, and optimized for the intended cryptographic operations.

## 1. Overview

The system consists of two main components: `EncryptionParameters` and `SEALContext`. The `EncryptionParameters` class is a lightweight container that holds the basic parameters required for homomorphic encryption, while `SEALContext` is a heavyweight class that performs validation, pre-computation, and setup based on these parameters.

```mermaid
flowchart TD

A["EncryptionParameters"]
B["SEALContext"]
C["EncryptionParameterQualifiers"]
D["ContextData"]
subgraph Parameter_Setup_and_Validation_Flow ["Parameter Setup and Validation Flow"]
    A
    B
    C
    D
    A -->|creates chain of| B
    B -->|validates| C
    B -->|creates chain of| D
end
```

Sources: [native/src/seal/context.h L246-L249](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/context.h#L246-L249)

 [native/src/seal/context.h L212-L218](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/context.h#L212-L218)

## 2. Encryption Parameters

The `EncryptionParameters` class stores the essential parameters required for homomorphic encryption. These parameters determine the security level, performance characteristics, and functionality of the cryptosystem.

### 2.1 Key Components

```mermaid
flowchart TD

A["EncryptionParameters"]
B["scheme_type"]
C["poly_modulus_degree"]
D["coeff_modulus"]
E["plain_modulus"]
F["random_generator"]
B1["BFV"]
B2["BGV"]
B3["CKKS"]
subgraph EncryptionParameters_Components ["EncryptionParameters Components"]
    A
    B
    C
    D
    E
    F
    B1
    B2
    B3
    A -->|options| B
    A --> C
    A -->|options| D
    A -->|options| E
    A --> F
    B -->|options| B1
    B -->|options| B2
    B -->|options| B3
end
```

* **scheme_type**: Determines the homomorphic encryption scheme (BFV, BGV, or CKKS)
* **poly_modulus_degree**: Degree of the polynomial modulus (must be a power of 2)
* **coeff_modulus**: Array of prime moduli defining the coefficient modulus
* **plain_modulus**: Modulus for plaintext operations (used in BFV/BGV, set to 0 for CKKS)
* **random_generator**: Random number generator for cryptographic operations

Sources: [native/src/seal/context.h L17-L26](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/context.h#L17-L26)

### 2.2 Scheme-Specific Requirements

Different encryption schemes have varying parameter requirements:

| Scheme | plain_modulus | coeff_modulus | Key Features |
| --- | --- | --- | --- |
| BFV | Required | Required | Exact integer arithmetic |
| BGV | Required | Required | Exact integer arithmetic |
| CKKS | Must be 0 | Required | Approximate real/complex arithmetic |

Sources: [native/src/seal/context.cpp L253-L375](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/context.cpp#L253-L375)

## 3. SEALContext

The `SEALContext` class is responsible for validating encryption parameters, generating pre-computed values, and creating a chain of `ContextData` objects that represent different levels of the modulus switching chain.

```mermaid
classDiagram
    class SEALContext {
        -context_data_map_ : unordered_mapUnsupported markdown: del>
        -key_parms_id_ : parms_id_type
        -first_parms_id_ : parms_id_type
        -last_parms_id_ : parms_id_type
        -sec_level_ : sec_level_type
        -using_keyswitching_ : bool
        +SEALContext(parms, expand_mod_chain, sec_level)
        +get_context_data(parms_id) : : shared_ptr<ContextData>
        +key_context_data() : : shared_ptr<ContextData>
        +first_context_data() : : shared_ptr<ContextData>
        +last_context_data() : : shared_ptr<ContextData>
        +using_keyswitching() : : bool
    }
    class ContextData {
        -parms_ : EncryptionParameters
        -qualifiers_ : EncryptionParameterQualifiers
        -chain_index_ : size_t
        -rns_tool_ : RNSTool
        -galois_tool_ : GaloisTool
        -small_ntt_tables_ : NTTTables
        -plain_ntt_tables_ : NTTTables
        +parms() : : EncryptionParameters
        +qualifiers() : : EncryptionParameterQualifiers
        +chain_index() : : size_t
        +prev_context_data() : : shared_ptr<ContextData>
        +next_context_data() : : shared_ptr<ContextData>
    }
    class EncryptionParameterQualifiers {
        -parameter_error : error_type
        -using_fft : bool
        -using_ntt : bool
        -using_batching : bool
        -using_fast_plain_lift : bool
        -using_descending_modulus_chain : bool
        -sec_level : sec_level_type
        +parameters_set() : : bool
        +parameter_error_name() : : const char
        +parameter_error_message() : : const char
    }
    ContextData *-- SEALContext : contains
    EncryptionParameterQualifiers *-- ContextData : has
```

Sources: [native/src/seal/context.h L250-L679](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/context.h#L250-L679)

### 3.1 Context Creation

When a `SEALContext` is created, it performs the following steps:

1. Validates the input `EncryptionParameters`
2. Sets up the key parameter context
3. Creates the modulus switching chain (if requested)
4. Sets up the chain indices

```mermaid
flowchart TD

A["SEALContext Constructor"]
B["Validate Parameters"]
C["Parameters Valid?"]
D["Create Key Context"]
E["Set Error in Qualifiers"]
F["expand_mod_chain?"]
G["Create Modulus Chain"]
H["Set first_parms_id = key_parms_id"]
I["Set Chain Indices"]

    A --> B
    B --> C
    C -->|Yes| D
    C -->|No| E
    D -->|Yes| F
    F -->|Yes| G
    F -->|No| H
    G -->|Yes| I
    H -->|No| I
```

Sources: [native/src/seal/context.cpp L455-L523](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/context.cpp#L455-L523)

### 3.2 Parameter Validation

The `SEALContext::validate` method performs extensive validation of encryption parameters:

1. Checks scheme type (must be BFV, BGV, or CKKS)
2. Validates coefficient modulus size and bit count
3. Verifies polynomial modulus degree is a power of 2
4. Checks security level according to HomomorphicEncryption.org standard
5. Creates RNS tools and NTT tables
6. Performs scheme-specific validations: * For BFV/BGV: Validates plain modulus and its relationship to coefficient modulus * For CKKS: Ensures plain modulus is zero

Sources: [native/src/seal/context.cpp L135-L420](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/context.cpp#L135-L420)

## 4. ContextData

The `ContextData` class stores pre-computed values and context information for a specific set of encryption parameters. Each `ContextData` object corresponds to a specific level in the modulus switching chain.

### 4.1 Structure and Pre-computed Values

The `ContextData` class contains:

* Original encryption parameters (`parms_`)
* Parameter qualifiers (`qualifiers_`)
* Pre-computed RNS tools (`rns_tool_`)
* NTT tables (`small_ntt_tables_`, `plain_ntt_tables_`)
* Galois tools (`galois_tool_`)
* Various pre-computed constants for encryption/decryption operations

Sources: [native/src/seal/context.h L256-L480](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/context.h#L256-L480)

### 4.2 Modulus Switching Chain

The modulus switching chain is a doubly-linked list of `ContextData` objects, where each object corresponds to a different level of precision in the homomorphic encryption system.

```mermaid
flowchart TD

A["Key Context Data"]
B["First Context Data"]
C["..."]
D["Last Context Data"]
subgraph Modulus_Switching_Chain ["Modulus Switching Chain"]
    A
    B
    C
    D
    A -->|next_context_data| B
    B -->|next_context_data| C
    C -->|next_context_data| D
    D -->|prev_context_data| C
    C -->|prev_context_data| B
    B -->|prev_context_data| A
end
```

The chain is created by removing the last prime from the coefficient modulus at each step:

```
key_context: (q₁, q₂, q₃, q₄, q₅)
first_context: (q₁, q₂, q₃, q₄)
next_context: (q₁, q₂, q₃)
last_context: (q₁, q₂)
```

Sources: [native/src/seal/context.cpp L422-L453](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/context.cpp#L422-L453)

 [native/src/seal/context.h L235-L246](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/context.h#L235-L246)

## 5. Encryption Parameter Qualifiers

The `EncryptionParameterQualifiers` class provides information about the properties and capabilities of a set of encryption parameters.

### 5.1 Qualifier Types

The qualifiers include:

| Qualifier | Description |
| --- | --- |
| `parameters_set` | Whether parameters are valid and set |
| `using_fft` | Whether FFT can be used for polynomial multiplication |
| `using_ntt` | Whether NTT can be used for polynomial multiplication |
| `using_batching` | Whether batching is supported (SIMD operations) |
| `using_fast_plain_lift` | Whether the fast plain lift optimization can be used |
| `using_descending_modulus_chain` | Whether coefficient moduli are in decreasing order |
| `sec_level` | The security level according to HomomorphicEncryption.org standard |

Sources: [native/src/seal/context.h L28-L209](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/context.h#L28-L209)

### 5.2 Parameter Validation Errors

During parameter validation, any errors are recorded in the `parameter_error` field of `EncryptionParameterQualifiers`. Possible error types include:

```mermaid
flowchart TD

A["error_type"]
B["none"]
C["success"]
D["invalid_scheme"]
E["invalid_coeff_modulus_size"]
F["invalid_coeff_modulus_bit_count"]
G["invalid_coeff_modulus_no_ntt"]
H["invalid_poly_modulus_degree"]
I["invalid_poly_modulus_degree_non_power_of_two"]
J["invalid_parameters_too_large"]
K["invalid_parameters_insecure"]
L["failed_creating_rns_base"]
M["invalid_plain_modulus_bit_count"]
N["invalid_plain_modulus_coprimality"]
O["invalid_plain_modulus_too_large"]
P["invalid_plain_modulus_nonzero"]
Q["failed_creating_rns_tool"]
subgraph Parameter_Error_Types ["Parameter Error Types"]
    A
    B
    C
    D
    E
    F
    G
    H
    I
    J
    K
    L
    M
    N
    O
    P
    Q
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    A --> J
    A --> K
    A --> L
    A --> M
    A --> N
    A --> O
    A --> P
    A --> Q
end
```

The system provides human-readable error names and messages for each error type through the `parameter_error_name()` and `parameter_error_message()` methods.

Sources: [native/src/seal/context.cpp L21-L133](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/context.cpp#L21-L133)

 [native/src/seal/context.h L34-L114](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/context.h#L34-L114)

## 6. Usage Guidelines

### 6.1 Creating a Valid Context

To create a valid `SEALContext`, follow these steps:

1. Create an `EncryptionParameters` object with the desired scheme type
2. Set the polynomial modulus degree (must be a power of 2)
3. Set the coefficient modulus (use `CoeffModulus::BFVDefault`, `CoeffModulus::Create`, etc.)
4. Set the plain modulus for BFV/BGV schemes (leave at default 0 for CKKS)
5. Optionally set a random number generator
6. Create a `SEALContext` with the parameters, specifying whether to expand the modulus chain and the desired security level

```
// Example (pseudocode):
EncryptionParameters parms(scheme_type::bfv);
parms.set_poly_modulus_degree(4096);
parms.set_coeff_modulus(CoeffModulus::BFVDefault(4096));
parms.set_plain_modulus(PlainModulus::Batching(4096, 20));
SEALContext context(parms, true, sec_level_type::tc128);
```

Sources: [native/tests/seal/context.cpp L59-L743](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/context.cpp#L59-L743)

 [dotnet/tests/SEALContextTests.cs L58-L178](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/tests/SEALContextTests.cs#L58-L178)

### 6.2 Security Considerations

The system enforces security standards according to the HomomorphicEncryption.org standard. The security level is determined by:

* Polynomial modulus degree
* Total bit length of the coefficient modulus

If the parameters do not meet the required security level, the `parameter_error` will be set to `invalid_parameters_insecure` and `sec_level` will be set to `sec_level_type::none`.

Sources: [native/src/seal/context.cpp L207-L221](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/context.cpp#L207-L221)

## 7. Relationship with Other Components

The Encryption Parameters and Context system serves as a foundation for other components in Microsoft SEAL:

```mermaid
flowchart TD

A["EncryptionParameters"]
B["SEALContext"]
C1["KeyGenerator"]
C2["Encryptor"]
C3["Decryptor"]
C4["Evaluator"]
C5["BatchEncoder/CKKSEncoder"]
D1["SecretKey"]
D2["PublicKey"]
D3["RelinKeys"]
D4["GaloisKeys"]
E["Ciphertext"]
F["Plaintext"]
G1["Addition"]
G2["Multiplication"]
G3["Rotation"]
G4["Relinearization"]
subgraph SEAL_Component_Relationships ["SEAL Component Relationships"]
    A
    B
    C1
    C2
    C3
    C4
    C5
    D1
    D2
    D3
    D4
    E
    F
    G1
    G2
    G3
    G4
    A --> B
    B --> C1
    B --> C2
    B --> C3
    B --> C4
    B --> C5
    C1 --> D1
    C1 --> D2
    C1 --> D3
    C1 --> D4
    C2 --> E
    C3 --> F
    C4 --> G1
    C4 --> G2
    C4 --> G3
    C4 --> G4
end
```

* **KeyGenerator**: Uses the context to generate cryptographic keys
* **Encryptor/Decryptor**: Uses the context for encryption and decryption operations
* **Evaluator**: Uses the context for homomorphic operations
* **Encoders**: Use the context for encoding/decoding data

For more information about these components, see [Core Components](/microsoft/SEAL/3-core-components), [Encryption and Key Management](/microsoft/SEAL/3.3-encryption-and-key-management), [Homomorphic Operations](/microsoft/SEAL/3.4-homomorphic-operations), and [Encoders](/microsoft/SEAL/3.5-encoders).

Sources: [native/src/seal/context.h L221-L249](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/context.h#L221-L249)