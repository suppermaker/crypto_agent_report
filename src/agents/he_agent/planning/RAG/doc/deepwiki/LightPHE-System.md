# LightPHE System

> **Relevant source files**
> * [algorithms/lightphe/__init__.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py)
> * [algorithms/lightphe/commons/__init__.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/commons/__init__.py)

## Purpose and Scope

The LightPHE System provides a unified, high-level interface for working with multiple **partially homomorphic encryption** (PHE) algorithms. It implements a facade pattern that abstracts away algorithm-specific details, allowing users to switch between different encryption schemes while maintaining consistent API calls for encryption, decryption, and key management operations.

This system supports single-value encryption, tensor encryption (lists of numbers), floating-point arithmetic via fractionization, and key serialization. It is designed for scenarios where users need to perform a limited set of homomorphic operations (typically addition or multiplication, but not both) on encrypted data without needing to understand the mathematical intricacies of each algorithm.

For sophisticated homomorphic encryption schemes supporting multiple operations on encrypted data, see [BFV Scheme](/pfsongzw/HE/2-bfv-scheme) and [CKKS Scheme](/pfsongzw/HE/3-ckks-scheme). For detailed API documentation and algorithm-specific information, see [LightPHE API and Algorithm Support](/pfsongzw/HE/4.1-lightphe-api-and-algorithm-support). For shared utilities, see [LightPHE Commons Utilities](/pfsongzw/HE/4.2-lightphe-commons-utilities).

**Sources:** [algorithms/lightphe/__init__.py L1-L468](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L1-L468)

## System Architecture

The LightPHE system follows a **facade design pattern** where the `LightPHE` class provides a single, consistent interface that delegates operations to one of nine underlying cryptosystem implementations. This architecture enables algorithm interchangeability and simplifies the user experience by providing a uniform API regardless of the selected encryption scheme.

### High-Level Component Diagram

```mermaid
flowchart TD

User["User Application"]
LightPHE["LightPHE Class(algorithms/lightphe/init.py)"]
Ciphertext["Ciphertext(lightphe.models.Ciphertext)"]
EncryptedTensor["EncryptedTensor(lightphe.models.Tensor)"]
Fraction["Fraction(lightphe.models.Tensor)"]
RSA["RSA(lightphe.cryptosystems.RSA)"]
Paillier["Paillier(lightphe.cryptosystems.Paillier)"]
ElGamal["ElGamal(lightphe.cryptosystems.ElGamal)"]
DamgardJurik["DamgardJurik(lightphe.cryptosystems.DamgardJurik)"]
OkamotoUchiyama["OkamotoUchiyama(lightphe.cryptosystems.OkamotoUchiyama)"]
Benaloh["Benaloh(lightphe.cryptosystems.Benaloh)"]
NaccacheStern["NaccacheStern(lightphe.cryptosystems.NaccacheStern)"]
GoldwasserMicali["GoldwasserMicali(lightphe.cryptosystems.GoldwasserMicali)"]
EllipticCurveElGamal["EllipticCurveElGamal(lightphe.cryptosystems.EllipticCurveElGamal)"]
Logger["Logger(lightphe.commons.logger)"]
PHEUtils["phe_utils(lightphe.commons.phe_utils)"]
lightecc["lightecc library(Elliptic Curve support)"]
tqdm["tqdm(Progress bars)"]
multiprocessing["multiprocessing(Parallel encryption)"]

    User --> LightPHE
    LightPHE --> RSA
    LightPHE --> Paillier
    LightPHE --> ElGamal
    LightPHE --> DamgardJurik
    LightPHE --> OkamotoUchiyama
    LightPHE --> Benaloh
    LightPHE --> NaccacheStern
    LightPHE --> GoldwasserMicali
    LightPHE --> EllipticCurveElGamal
    LightPHE --> Ciphertext
    LightPHE --> EncryptedTensor
    LightPHE --> Fraction
    LightPHE --> Logger
    LightPHE --> PHEUtils
    LightPHE --> multiprocessing
    LightPHE --> tqdm
    EllipticCurveElGamal --> lightecc
subgraph External_Dependencies ["External Dependencies"]
    lightecc
    tqdm
    multiprocessing
end

subgraph Commons_Layer ["Commons Layer"]
    Logger
    PHEUtils
end

subgraph Cryptosystem_Implementations ["Cryptosystem Implementations"]
    RSA
    Paillier
    ElGamal
    DamgardJurik
    OkamotoUchiyama
    Benaloh
    NaccacheStern
    GoldwasserMicali
    EllipticCurveElGamal
end

subgraph Data_Models ["Data Models"]
    Ciphertext
    EncryptedTensor
    Fraction
end

subgraph Facade_Layer ["Facade Layer"]
    LightPHE
end

subgraph Client_Layer ["Client Layer"]
    User
end
```

**Sources:** [algorithms/lightphe/__init__.py L1-L40](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L1-L40)

 [algorithms/lightphe/__init__.py L44-L158](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L44-L158)

## Supported Algorithms

LightPHE supports nine partially homomorphic encryption algorithms, each with different properties and homomorphic capabilities. The selection is made at initialization time via the `algorithm_name` parameter.

| Algorithm Name | Identifier String | Homomorphic Operations | Key Features |
| --- | --- | --- | --- |
| RSA | `"RSA"` | Multiplication | Classic public-key cryptosystem |
| ElGamal | `"ElGamal"` | Multiplication | Based on discrete logarithm problem |
| Exponential ElGamal | `"Exponential-ElGamal"` | Addition | ElGamal variant supporting additive operations |
| Elliptic Curve ElGamal | `"EllipticCurve-ElGamal"` | Addition | ElGamal on elliptic curves; supports multiple curve forms |
| Paillier | `"Paillier"` | Addition | Probabilistic public-key scheme |
| Damgård-Jurik | `"Damgard-Jurik"` | Addition | Generalization of Paillier |
| Okamoto-Uchiyama | `"Okamoto-Uchiyama"` | Addition | Based on factoring assumption |
| Benaloh | `"Benaloh"` | Addition | Dense probabilistic encryption |
| Naccache-Stern | `"Naccache-Stern"` | Addition | Uses multiple small primes |
| Goldwasser-Micali | `"Goldwasser-Micali"` | XOR | Bit-level encryption |

The algorithm instantiation is handled by the `__build_cryptosystem` method which uses conditional logic to map algorithm names to their corresponding implementation classes.

**Sources:** [algorithms/lightphe/__init__.py L95-L158](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L95-L158)

 [algorithms/lightphe/__init__.py L47-L78](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L47-L78)

## Core Data Models

The LightPHE system uses three primary data models to represent encrypted data and support floating-point operations:

### Ciphertext Model

The `Ciphertext` class wraps encrypted values along with their cryptographic metadata:

* **algorithm_name**: Identifies which algorithm was used for encryption
* **keys**: Contains public key information needed for homomorphic operations
* **value**: The actual encrypted data (format varies by algorithm)
* **form**: Elliptic curve form (for EllipticCurve-ElGamal only)
* **curve**: Specific curve identifier (for EllipticCurve-ElGamal only)

This model enables ciphertexts to be self-contained objects that carry all information needed to perform homomorphic operations without requiring direct access to the cryptosystem instance.

**Sources:** [algorithms/lightphe/__init__.py L188-L194](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L188-L194)

 [algorithms/lightphe/__init__.py L369-L380](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L369-L380)

### EncryptedTensor Model

The `EncryptedTensor` class represents an encrypted list of values:

* **fractions**: List of encrypted `Fraction` objects
* **cs**: A copy of the cryptosystem (without private key)
* **precision**: Decimal precision used during encryption

This model supports vectorized operations on encrypted data and is particularly useful for machine learning applications where entire feature vectors need to be encrypted.

**Sources:** [algorithms/lightphe/__init__.py L268-L272](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L268-L272)

### Fraction Model

The `Fraction` class enables floating-point arithmetic on encrypted data by representing a number as an encrypted fraction:

* **dividend**: Encrypted numerator
* **divisor**: Encrypted denominator (typically 10^precision)
* **abs_dividend**: Encrypted absolute value of numerator
* **sign**: Sign indicator (1 or -1)

This approach allows floating-point values to be encrypted and manipulated homomorphically while preserving decimal precision.

**Sources:** [algorithms/lightphe/__init__.py L404-L459](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L404-L459)

## LightPHE Class Structure

```mermaid
classDiagram
    class LightPHE {
        +String algorithm_name
        +int precision
        +String form
        +String curve
        +Homomorphic cs
        +init(algorithm_name, keys, key_file, key_size, precision, form, curve)
        +encrypt(plaintext, silent) : Union[Ciphertext, EncryptedTensor]
        +decrypt(ciphertext) : Union[int, List]
        +regenerate_ciphertext(ciphertext) : Ciphertext
        +export_keys(target_file, public)
        +restore_keys(target_file) : dict
        +create_ciphertext_obj(ciphertext) : Ciphertext
        -__build_cryptosystem(algorithm_name, keys, key_size, form, curve) : Homomorphic
        -__encrypt_tensors(tensor, silent) : EncryptedTensor
        -__decrypt_tensors(encrypted_tensor) : List
    }
    class Ciphertext {
        +String algorithm_name
        +dict keys
        +value
        +String form
        +String curve
    }
    class EncryptedTensor {
        +List<Fraction> fractions
        +Homomorphic cs
        +int precision
    }
    class Fraction {
        +dividend
        +divisor
        +abs_dividend
        +int sign
    }
    class Homomorphic {
        «interface»
        +dict keys
        +encrypt(plaintext)
        +decrypt(ciphertext)
        +reencrypt(ciphertext)
    }
    LightPHE -- Homomorphic
    LightPHE -- Ciphertext
    LightPHE -- EncryptedTensor
    EncryptedTensor -- Fraction
```

**Sources:** [algorithms/lightphe/__init__.py L44-L380](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L44-L380)

## Single-Value Encryption Flow

The encryption and decryption of individual values follows a straightforward delegation pattern where the `LightPHE` class normalizes input, delegates to the underlying cryptosystem, and wraps the result in a `Ciphertext` object.

```

```

**Sources:** [algorithms/lightphe/__init__.py L160-L216](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L160-L216)

## Tensor Encryption System

The tensor encryption system enables efficient encryption of lists of numbers by leveraging parallel processing. This is particularly important for machine learning applications where feature vectors with hundreds or thousands of dimensions need to be encrypted.

### Tensor Encryption Architecture

```mermaid
flowchart TD

TensorInput["List of int/float values"]
EncryptZero["Encrypt 0(for zero values)"]
EncryptDivisor["Encrypt 10^precision(shared divisor)"]
Pool["multiprocessing.Pool(2 * cpu_count workers)"]
Worker1["encrypt_float(value, divisor, cs, precision)"]
Worker2["encrypt_float(value, divisor, cs, precision)"]
WorkerN["encrypt_float(value, divisor, cs, precision)"]
ProgressBar["tqdm progress bar"]
FractionList["List of Fraction objects"]
EncryptedTensor["EncryptedTensor(fractions, cs, precision)"]
PublicCS["Copy of cryptosystem(private_key removed)"]

    TensorInput --> EncryptZero
    TensorInput --> EncryptDivisor
    EncryptZero --> Pool
    EncryptDivisor --> Pool
    TensorInput --> Pool
    Worker1 --> ProgressBar
    Worker2 --> ProgressBar
    WorkerN --> ProgressBar
    FractionList --> EncryptedTensor
subgraph Output_Packaging ["Output Packaging"]
    EncryptedTensor
    PublicCS
    PublicCS --> EncryptedTensor
end

subgraph Result_Collection ["Result Collection"]
    ProgressBar
    FractionList
    ProgressBar --> FractionList
end

subgraph Parallel_Encryption_Pool ["Parallel Encryption Pool"]
    Pool
    Worker1
    Worker2
    WorkerN
    Pool --> Worker1
    Pool --> Worker2
    Pool --> WorkerN
end

subgraph Precomputation ["Pre-computation"]
    EncryptZero
    EncryptDivisor
end

subgraph Tensor_Input_Processing ["Tensor Input Processing"]
    TensorInput
end
```

### Floating-Point Encryption Logic

The `encrypt_float` function handles conversion of integers and floats into encrypted fractions:

1. **Zero Optimization**: Pre-computed encrypted zero is reused for all zero values (common in sparse data)
2. **Integer Handling**: Multiplies by 10^precision before encryption to maintain consistency with float representation
3. **Float Handling**: Uses `phe_utils.fractionize` to convert floats to integer fractions while respecting modulo constraints
4. **Sign Tracking**: Separately tracks sign and absolute value to support signed arithmetic

**Sources:** [algorithms/lightphe/__init__.py L218-L272](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L218-L272)

 [algorithms/lightphe/__init__.py L383-L467](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L383-L467)

### Tensor Decryption Flow

[ERROR_PROCESSING_ELEMENT: PRE]

**Sources:** [algorithms/lightphe/__init__.py L274-L299](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L274-L299)

## Key Management System

LightPHE provides comprehensive key management capabilities including generation, serialization, and restoration of cryptographic keys.

### Key Lifecycle Operations

| Operation | Method | Description |
| --- | --- | --- |
| Generation | Constructor initialization | Keys generated during cryptosystem instantiation if not provided |
| Storage | `export_keys(target_file, public)` | Serializes keys to JSON file; can exclude private key for public distribution |
| Loading | `restore_keys(target_file)` | Deserializes keys from JSON file |
| Injection | Constructor `keys` parameter | Accepts pre-generated key dictionary |
| Public Extraction | Internal logic in `encrypt()` | Automatically removes private key from `Ciphertext` objects |

### Key Export Mechanism

The `export_keys` method provides safety features to prevent accidental private key leakage:

* **Public Mode**: When `public=True`, removes `private_key` from exported JSON
* **Warning System**: Logs warning if `public=False` to alert users about sensitive data
* **Temporary Removal**: Private key is temporarily removed during export then restored to maintain instance state
* **JSON Format**: Uses standard JSON serialization for cross-platform compatibility

**Sources:** [algorithms/lightphe/__init__.py L317-L367](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L317-L367)

### Key Restoration Process

```mermaid
flowchart TD

Start["restore_keys(target_file)"]
ReadFile["Read JSON file"]
Parse["Parse JSON to dict using eval()"]
ValidateDict["Validate dict structure"]
CheckPrivate["Containsprivate_key?"]
CheckPublic["Containspublic_key?"]
LogPrivate["Log: private-public key pair restored"]
LogPublic["Log: public key restored"]
Error["Raise ValueError:Missing public_key"]
Return["Return keys dict"]

    Start --> ReadFile
    ReadFile --> Parse
    Parse --> ValidateDict
    ValidateDict --> CheckPrivate
    CheckPrivate -->|Yes| LogPrivate
    CheckPrivate -->|No| CheckPublic
    CheckPublic -->|Yes| LogPublic
    CheckPublic -->|No| Error
    LogPrivate --> Return
    LogPublic -->|Yes| Return
```

**Sources:** [algorithms/lightphe/__init__.py L344-L367](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L344-L367)

## Ciphertext Regeneration

The `regenerate_ciphertext` method provides semantic security by generating a different ciphertext that decrypts to the same plaintext. This is useful for scenarios requiring probabilistic encryption where the same plaintext should produce different ciphertexts.

The operation delegates to the underlying cryptosystem's `reencrypt` method, which typically adds fresh randomness to produce a new valid ciphertext for the same message. This capability is essential for preventing ciphertext-based traffic analysis.

**Sources:** [algorithms/lightphe/__init__.py L301-L315](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L301-L315)

## Error Handling and Validation

The LightPHE system implements robust validation to ensure cryptographic operations are performed correctly:

1. **Key Validation**: * Encryption requires `public_key` presence [algorithms/lightphe/__init__.py L171-L172](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L171-L172) * Decryption requires both `private_key` and `public_key` [algorithms/lightphe/__init__.py L206-L210](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L206-L210)
2. **Algorithm Validation**: * Raises `ValueError` for unrecognized algorithm names [algorithms/lightphe/__init__.py L156-L157](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L156-L157)
3. **Type Validation**: * Validates tensor elements are `Fraction` objects during decryption [algorithms/lightphe/__init__.py L286-L287](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L286-L287) * Validates restored keys are dictionary type [algorithms/lightphe/__init__.py L356-L359](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L356-L359)
4. **Exception Propagation**: * The `encrypt_float` function catches and logs exceptions with full traceback before re-raising [algorithms/lightphe/__init__.py L464-L467](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L464-L467)

**Sources:** [algorithms/lightphe/__init__.py L160-L467](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L160-L467)

## System Dependencies

The LightPHE system relies on several external libraries and internal modules:

### External Dependencies

* **tqdm**: Provides progress bars during tensor encryption operations
* **lightecc**: Supplies elliptic curve implementations for EllipticCurve-ElGamal algorithm
* **multiprocessing**: Enables parallel encryption of tensor elements

### Internal Dependencies

* **lightphe.models.Homomorphic**: Interface defining cryptosystem contract
* **lightphe.models.Ciphertext**: Wrapper for encrypted values with metadata
* **lightphe.models.Algorithm**: Algorithm name constants
* **lightphe.models.Tensor**: `Fraction` and `EncryptedTensor` classes
* **lightphe.commons.phe_utils**: Utilities for input normalization and fractionization (see [LightPHE Commons Utilities](/pfsongzw/HE/4.2-lightphe-commons-utilities))
* **lightphe.commons.logger**: Logging infrastructure (see [LightPHE Commons Utilities](/pfsongzw/HE/4.2-lightphe-commons-utilities))

**Sources:** [algorithms/lightphe/__init__.py L1-L40](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L1-L40)