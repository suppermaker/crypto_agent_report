# LightPHE API and Algorithm Support

> **Relevant source files**
> * [algorithms/lightphe/__init__.py](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py)

## Purpose and Scope

This document describes the `LightPHE` class API and its support for multiple partially homomorphic encryption algorithms. It covers algorithm selection, encryption/decryption of single values and tensors, key management, and floating-point number handling through fractionization. For guidance on choosing between LightPHE and other schemes (BFV, CKKS), see [Choosing a Scheme](/pfsongzw/HE/5-choosing-a-scheme). For implementation details of shared utilities, see [LightPHE Commons Utilities](/pfsongzw/HE/4.2-lightphe-commons-utilities).

## Overview

The `LightPHE` class provides a unified facade interface to nine different partially homomorphic encryption algorithms. The class is defined in [algorithms/lightphe/__init__.py L44-L381](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L44-L381)

 and serves as the single entry point for all cryptographic operations regardless of the underlying algorithm selected.

The class handles:

* Algorithm instantiation and configuration
* Single value and tensor (list) encryption/decryption
* Floating-point number support through fractionization
* Key serialization and deserialization
* Ciphertext manipulation

```mermaid
flowchart TD

EncryptFloat["encrypt_float()Parallel encryption worker"]
LightPHE["LightPHE(Facade Class)"]
Init["init()algorithm_name, keys, key_size"]
Encrypt["encrypt()→ Ciphertext or EncryptedTensor"]
Decrypt["decrypt()→ int, List[int], or List[float]"]
ExportKeys["export_keys()target_file, public"]
RestoreKeys["restore_keys()target_file → dict"]
BuildCS["__build_cryptosystem()→ Homomorphic"]
EncryptTensors["__encrypt_tensors()→ EncryptedTensor"]
DecryptTensors["__decrypt_tensors()→ List"]

    LightPHE --> Init
    LightPHE --> Encrypt
    LightPHE --> Decrypt
    LightPHE --> ExportKeys
    LightPHE --> RestoreKeys
    Init --> BuildCS
    Encrypt --> EncryptTensors
    Decrypt --> DecryptTensors
    EncryptTensors --> EncryptFloat
subgraph LightPHE_Class_Structure ["LightPHE Class Structure"]
    LightPHE
end

subgraph Supporting_Functions ["Supporting Functions"]
    EncryptFloat
end

subgraph Internal_Methods ["Internal Methods"]
    BuildCS
    EncryptTensors
    DecryptTensors
end

subgraph Core_Methods ["Core Methods"]
    Init
    Encrypt
    Decrypt
    ExportKeys
    RestoreKeys
end
```

**Sources:** [algorithms/lightphe/__init__.py L44-L381](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L44-L381)

## Supported Algorithms

The `LightPHE` class supports nine partially homomorphic encryption algorithms, each with different properties and homomorphic operation capabilities. Algorithm selection is specified through the `algorithm_name` parameter during initialization.

| Algorithm Name | String Constant | Implementation Class | Homomorphic Properties |
| --- | --- | --- | --- |
| RSA | `Algorithm.RSA` | `RSA` | Multiplicative |
| ElGamal | `Algorithm.ElGamal` | `ElGamal` | Multiplicative |
| Exponential ElGamal | `Algorithm.ExponentialElGamal` | `ElGamal(exponential=True)` | Additive |
| EllipticCurve-ElGamal | `Algorithm.EllipticCurveElGamal` | `EllipticCurveElGamal` | Additive |
| Paillier | `Algorithm.Paillier` | `Paillier` | Additive |
| Damgard-Jurik | `Algorithm.DamgardJurik` | `DamgardJurik` | Additive |
| Okamoto-Uchiyama | `Algorithm.OkamotoUchiyama` | `OkamotoUchiyama` | Additive |
| Benaloh | `Algorithm.Benaloh` | `Benaloh` | Additive |
| Naccache-Stern | `Algorithm.NaccacheStern` | `NaccacheStern` | Additive |
| Goldwasser-Micali | `Algorithm.GoldwasserMicali` | `GoldwasserMicali` | XOR (bit-level) |

**Algorithm Imports:**

* [algorithms/lightphe/__init__.py L26-L34](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L26-L34)  - Cryptosystem imports

```mermaid
flowchart TD

Input["algorithm_name(string)"]
RSANode["Algorithm.RSA→ RSA()"]
ElGamalNode["Algorithm.ElGamal→ ElGamal()"]
ExpElGamalNode["Algorithm.ExponentialElGamal→ ElGamal(exponential=True)"]
ECElGamalNode["Algorithm.EllipticCurveElGamal→ EllipticCurveElGamal()"]
PaillierNode["Algorithm.Paillier→ Paillier()"]
DJNode["Algorithm.DamgardJurik→ DamgardJurik()"]
OUNode["Algorithm.OkamotoUchiyama→ OkamotoUchiyama()"]
BenalohNode["Algorithm.Benaloh→ Benaloh()"]
NSNode["Algorithm.NaccacheStern→ NaccacheStern()"]
GMNode["Algorithm.GoldwasserMicali→ GoldwasserMicali()"]
Output["cs: Homomorphic(cryptosystem instance)"]
subgraph Algorithm_Routing_in___build_cryptosystem ["Algorithm Routing in __build_cryptosystem()"]
    Input
    RSANode
    ElGamalNode
    ExpElGamalNode
    ECElGamalNode
    PaillierNode
    DJNode
    OUNode
    BenalohNode
    NSNode
    GMNode
    Output
    Input --> RSANode
    Input --> ElGamalNode
    Input --> ExpElGamalNode
    Input --> ECElGamalNode
    Input --> PaillierNode
    Input --> DJNode
    Input --> OUNode
    Input --> BenalohNode
    Input --> NSNode
    Input --> GMNode
    RSANode --> Output
    ElGamalNode --> Output
    ExpElGamalNode --> Output
    ECElGamalNode --> Output
    PaillierNode --> Output
    DJNode --> Output
    OUNode --> Output
    BenalohNode --> Output
    NSNode --> Output
    GMNode --> Output
end
```

**Sources:** [algorithms/lightphe/__init__.py L95-L158](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L95-L158)

## Initialization and Configuration

The `LightPHE` class is initialized with algorithm-specific parameters. The constructor signature is defined at [algorithms/lightphe/__init__.py L47-L93](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L47-L93)

### Constructor Parameters

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| `algorithm_name` | `str` | Yes | Algorithm identifier (see table above) |
| `keys` | `Optional[dict]` | No | Pre-generated key pair (for key reuse) |
| `key_file` | `Optional[str]` | No | Path to serialized key file |
| `key_size` | `Optional[int]` | No | Key size in bits (algorithm-dependent) |
| `precision` | `int` | No | Decimal precision for tensor operations (default: 5) |
| `form` | `Optional[str]` | No | Elliptic curve form: 'weierstrass', 'edwards', 'koblitz' (ECC only) |
| `curve` | `Optional[str]` | No | Specific curve name (ECC only, e.g., 'ed25519', 'secp256k1') |

### Initialization Flow

[ERROR_PROCESSING_ELEMENT: PRE]

**Example Configuration:**

For standard usage with automatic key generation:

```
cs = LightPHE(algorithm_name="Paillier", key_size=2048)
```

For EllipticCurve-ElGamal with specific curve:

```
cs = LightPHE(
    algorithm_name="EllipticCurve-ElGamal",
    form="edwards",
    curve="ed25519"
)
```

**Sources:** [algorithms/lightphe/__init__.py L47-L93](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L47-L93)

 [algorithms/lightphe/__init__.py L95-L158](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L95-L158)

 [algorithms/lightphe/__init__.py L344-L367](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L344-L367)

## Encryption and Decryption API

### Single Value Encryption

The `encrypt()` method at [algorithms/lightphe/__init__.py L160-L194](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L160-L194)

 accepts integers, floats, or lists. For single values, it returns a `Ciphertext` object.

**Type Signature:**

```
def encrypt(plaintext: Union[int, float, list], silent: bool = False) 
    -> Union[Ciphertext, EncryptedTensor]
```

**Process for Single Values:**

1. Normalize input using `phe_utils.normalize_input()` with the algorithm's plaintext modulo
2. Call the underlying cryptosystem's `encrypt()` method
3. Wrap result in `Ciphertext` object with algorithm metadata and public keys
4. Strip private key from returned object (security measure)

```mermaid
flowchart TD

Input["plaintext(int or float)"]
CheckPK["Check public_key exists[Line 171-172]"]
Normalize["phe_utils.normalize_input()Apply modulo[Line 179-181]"]
CSEncrypt["self.cs.encrypt()Algorithm-specific encryption[Line 178-182]"]
CopyKeys["Copy keys, remove private_key[Line 184-186]"]
WrapCT["Create Ciphertext objectalgorithm_name, keys, value[Line 188-194]"]
Output["Ciphertext object"]
Error["ValueError"]

    CheckPK -->|Missing| Error
subgraph Single_Value_Encryption_Flow ["Single Value Encryption Flow"]
    Input
    CheckPK
    Normalize
    CSEncrypt
    CopyKeys
    WrapCT
    Output
    Input -->|Valid| CheckPK
    CheckPK -->|Valid| Normalize
    Normalize -->|Valid| CSEncrypt
    CSEncrypt --> CopyKeys
    CopyKeys --> WrapCT
    WrapCT --> Output
end
```

**Sources:** [algorithms/lightphe/__init__.py L160-L194](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L160-L194)

### Single Value Decryption

The `decrypt()` method at [algorithms/lightphe/__init__.py L196-L216](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L196-L216)

 accepts a `Ciphertext` object and returns the plaintext integer.

**Type Signature:**

```
def decrypt(ciphertext: Union[Ciphertext, EncryptedTensor]) 
    -> Union[int, List[int], List[float]]
```

**Process:**

1. Verify both private and public keys exist (required for decryption)
2. Extract ciphertext value from `Ciphertext` object
3. Call underlying cryptosystem's `decrypt()` method
4. Return plaintext integer

**Sources:** [algorithms/lightphe/__init__.py L196-L216](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L196-L216)

### Tensor Encryption

When a list is passed to `encrypt()`, the method delegates to `__encrypt_tensors()` at [algorithms/lightphe/__init__.py L218-L272](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L218-L272)

 This handles encryption of multiple values with floating-point support.

**Tensor Encryption Architecture:**

```mermaid
flowchart TD

InputList["tensor: list(integers or floats)"]
PreCalc["Pre-calculate common valuesencrypted_zero = encrypt(0)divisor_encrypted = encrypt(10^precision)[Line 229-230]"]
Parallel["Create multiprocessing.PoolWorkers = min(len(tensor), 2*cpu_count)[Line 232-236]"]
Loop["For each element m in tensor[Line 238-249]"]
ApplyAsync["pool.apply_async(encrypt_float)Arguments: m, divisor_encrypted, cs, precision[Line 239-249]"]
Wait["Wait for all tasks with tqdm progress[Line 251-262]"]
CreateET["Create EncryptedTensor objectfractions, cs (public only), precision[Line 264-272]"]
OutputET["EncryptedTensor"]
subgraph Tensor_Encryption_Pipeline ["Tensor Encryption Pipeline"]
    InputList
    PreCalc
    Parallel
    Loop
    ApplyAsync
    Wait
    CreateET
    OutputET
    InputList --> PreCalc
    PreCalc --> Parallel
    Parallel --> Loop
    Loop --> ApplyAsync
    ApplyAsync --> Wait
    Wait --> CreateET
    CreateET --> OutputET
end
```

**Key Implementation Details:**

1. **Parallel Processing:** Uses multiprocessing with worker count = `min(len(tensor), 2 * cpu_count())` [Line 232](https://github.com/pfsongzw/HE/blob/114f87de/Line 232)
2. **Pre-calculation Optimization:** Encrypts common values once (zero and divisor) and reuses across all elements
3. **Fraction Representation:** Each encrypted element is stored as a `Fraction` object with separate `dividend`, `divisor`, `abs_dividend`, and `sign` components
4. **Progress Tracking:** Uses `tqdm` for visual progress feedback (can be disabled with `silent=True`)

**Sources:** [algorithms/lightphe/__init__.py L218-L272](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L218-L272)

### Tensor Decryption

The `__decrypt_tensors()` method at [algorithms/lightphe/__init__.py L274-L299](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L274-L299)

 reverses the tensor encryption process.

**Process:**

1. Iterate through each `Fraction` in the encrypted tensor
2. Decrypt `abs_dividend` and `divisor` components separately
3. Reconstruct the plaintext value: `sign * abs_dividend / divisor`
4. Return list of plaintext values (integers or floats)

**Sources:** [algorithms/lightphe/__init__.py L274-L299](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L274-L299)

## Floating-Point Handling via Fractionization

LightPHE handles floating-point numbers by converting them to fixed-point representations using the fractionization approach. This is implemented in the `encrypt_float()` function at [algorithms/lightphe/__init__.py L383-L467](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L383-L467)

### Fractionization Strategy

```mermaid
flowchart TD

FloatInput["m: float"]
CheckType["Check type of m[Line 402-461]"]
ZeroPath["Zero path (optimization)[Line 402-409]"]
IntPath["Integer path[Line 410-427]"]
FloatPath["Float path[Line 428-459]"]
CreateFrac["Create Fraction objectdividend, divisor, abs_dividend, sign[Line 404-459]"]
IntCalc["dividend = m * 10^precisionEncrypt dividend and abs(dividend)"]
FloatCalc["phe_utils.fractionize()Convert to fixed-point[Line 431-447]"]
FloatEncrypt["Encrypt dividend and abs_dividend"]
Output["Fraction(encrypted representation)"]
ZeroReturn["Return pre-encrypted zero"]
subgraph Float_Encryption_Process ["Float Encryption Process"]
    FloatInput
    CheckType
    ZeroPath
    IntPath
    FloatPath
    CreateFrac
    IntCalc
    FloatCalc
    FloatEncrypt
    Output
    ZeroReturn
    FloatInput --> CheckType
    CheckType --> ZeroPath
    CheckType -->|isinstance(m, float)| IntPath
    CheckType -->|isinstance(m, float)| FloatPath
    ZeroPath --> CreateFrac
    IntPath --> IntCalc
    FloatPath -->|isinstance(m, int)| FloatCalc
    IntCalc --> CreateFrac
    FloatCalc --> FloatEncrypt
    FloatEncrypt --> CreateFrac
    CreateFrac --> Output
end
```

### Fraction Components

Each encrypted floating-point number is represented as a `Fraction` object with four components:

| Component | Purpose |
| --- | --- |
| `dividend` | Encrypted numerator (may be negative) |
| `abs_dividend` | Encrypted absolute value of numerator (always positive) |
| `divisor` | Encrypted denominator (always `10^precision`) |
| `sign` | Plaintext sign indicator (+1 or -1) |

This representation allows homomorphic operations on the encrypted numerators while maintaining sign information and fixed decimal precision.

**Precision Parameter:** The `precision` parameter (default: 5) determines the number of decimal places. A precision of 5 means values are scaled by `10^5 = 100,000` before encryption, supporting up to 5 decimal places.

**Special Optimizations:**

* **Zero Detection:** If `m == 0`, uses pre-encrypted zero to avoid redundant encryption [Line 402-409](https://github.com/pfsongzw/HE/blob/114f87de/Line 402-409)
* **Modulo Handling:** Applies modulo for large values to prevent overflow: `m % plaintext_modulo` [Line 432-443](https://github.com/pfsongzw/HE/blob/114f87de/Line 432-443)

**Sources:** [algorithms/lightphe/__init__.py L383-L467](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L383-L467)

## Key Management

The `LightPHE` class provides key serialization and deserialization capabilities for key persistence and distribution.

### Key Export

The `export_keys()` method at [algorithms/lightphe/__init__.py L317-L342](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L317-L342)

 serializes keys to a JSON file.

**Method Signature:**

```
def export_keys(target_file: str, public: bool = False) -> None
```

**Parameters:**

* `target_file`: Destination file path for JSON output
* `public`: If `True`, strips the private key before export (for public distribution)

**Security Considerations:**

* If `public=False`, the exported file contains the private key and should never be shared
* A warning is logged if `public` is not explicitly set to `True` [Line 332-335](https://github.com/pfsongzw/HE/blob/114f87de/Line 332-335)
* Private key is temporarily removed and restored if `public=True` [Line 328-342](https://github.com/pfsongzw/HE/blob/114f87de/Line 328-342)

**Export Format:** Keys are serialized as JSON using Python's `json.dumps()` [Line 338](https://github.com/pfsongzw/HE/blob/114f87de/Line 338)

### Key Restoration

The `restore_keys()` method at [algorithms/lightphe/__init__.py L344-L367](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L344-L367)

 loads keys from a serialized JSON file.

**Method Signature:**

```
def restore_keys(target_file: str) -> dict
```

**Process:**

1. Read JSON file content [Line 352-353](https://github.com/pfsongzw/HE/blob/114f87de/Line 352-353)
2. Parse using `eval()` to reconstruct dictionary [Line 355](https://github.com/pfsongzw/HE/blob/114f87de/Line 355)
3. Validate dictionary structure [Line 356-359](https://github.com/pfsongzw/HE/blob/114f87de/Line 356-359)
4. Check for presence of `private_key` or `public_key` [Line 361-366](https://github.com/pfsongzw/HE/blob/114f87de/Line 361-366)
5. Log appropriate message based on key type found

**Usage Flow:**

[ERROR_PROCESSING_ELEMENT: PRE]

**Alternatively,** keys can be loaded directly during initialization using the `key_file` parameter:

```
cs = LightPHE(algorithm_name="Paillier", key_file="keys.json")
```

This internally calls `restore_keys()` at [algorithms/lightphe/__init__.py L84-L85](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L84-L85)

**Sources:** [algorithms/lightphe/__init__.py L317-L367](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L317-L367)

## Advanced Features

### Ciphertext Regeneration

The `regenerate_ciphertext()` method at [algorithms/lightphe/__init__.py L301-L315](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L301-L315)

 creates a different ciphertext that decrypts to the same plaintext.

**Method Signature:**

```
def regenerate_ciphertext(ciphertext: Ciphertext) -> Ciphertext
```

**Purpose:** This feature is useful for:

* Semantic security enhancement (prevents ciphertext comparison attacks)
* Refreshing ciphertexts to avoid pattern analysis
* Creating independent ciphertexts from the same plaintext

**Process:**

1. Verify public key exists [Line 309-310](https://github.com/pfsongzw/HE/blob/114f87de/Line 309-310)
2. Call underlying cryptosystem's `reencrypt()` method [Line 312](https://github.com/pfsongzw/HE/blob/114f87de/Line 312)
3. Wrap result in new `Ciphertext` object [Line 313-315](https://github.com/pfsongzw/HE/blob/114f87de/Line 313-315)

### Ciphertext Object Creation

The `create_ciphertext_obj()` method at [algorithms/lightphe/__init__.py L369-L380](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L369-L380)

 wraps raw ciphertext values in `Ciphertext` objects.

**Method Signature:**

```
def create_ciphertext_obj(ciphertext: Union[int, tuple, list]) -> Ciphertext
```

**Purpose:** Converts raw encrypted values (integers, tuples, or lists) returned by low-level cryptosystem operations into `Ciphertext` objects that carry keys and algorithm metadata needed for homomorphic operations.

**Sources:** [algorithms/lightphe/__init__.py L301-L380](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L301-L380)

## Implementation Dependencies

The `LightPHE` class relies on several external and internal dependencies:

**External Libraries:**

* `multiprocessing` - Parallel tensor encryption [Line 5](https://github.com/pfsongzw/HE/blob/114f87de/Line 5)
* `tqdm` - Progress bar visualization [Line 11](https://github.com/pfsongzw/HE/blob/114f87de/Line 11)
* `json` - Key serialization [Line 3](https://github.com/pfsongzw/HE/blob/114f87de/Line 3)
* `lightecc` - Elliptic curve cryptography for ECC-ElGamal [Line 12-15](https://github.com/pfsongzw/HE/blob/114f87de/Line 12-15)

**Internal Models:**

* `Homomorphic` - Base interface for cryptosystems [Line 18](https://github.com/pfsongzw/HE/blob/114f87de/Line 18)
* `Ciphertext` - Encrypted value wrapper [Line 19](https://github.com/pfsongzw/HE/blob/114f87de/Line 19)
* `Algorithm` - Algorithm name constants [Line 20](https://github.com/pfsongzw/HE/blob/114f87de/Line 20)
* `Fraction`, `EncryptedTensor` - Tensor encryption support [Line 21](https://github.com/pfsongzw/HE/blob/114f87de/Line 21)

**Utilities:**

* `phe_utils` - Normalization and fractionization [Line 22](https://github.com/pfsongzw/HE/blob/114f87de/Line 22)
* `Logger` - Diagnostic logging [Line 23](https://github.com/pfsongzw/HE/blob/114f87de/Line 23)

**Cryptosystem Implementations:** [Line 26-34](https://github.com/pfsongzw/HE/blob/114f87de/Line 26-34)

* Each algorithm is imported as a separate module class

**Sources:** [algorithms/lightphe/__init__.py L1-L39](https://github.com/pfsongzw/HE/blob/114f87de/algorithms/lightphe/__init__.py#L1-L39)