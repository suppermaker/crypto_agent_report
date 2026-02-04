# LightPHE Facade

> **Relevant source files**
> * [algorithms/lightphe/__init__.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py)
> * [algorithms/lightphe/models/Algorithm.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Algorithm.py)

## Purpose and Scope

The LightPHE Facade is the primary entry point for all encryption operations in the LightPHE framework. It implements the **Facade design pattern** to provide a simplified, unified interface over nine different partially homomorphic encryption cryptosystems. Users interact exclusively with the `LightPHE` class, which handles algorithm selection, key management, and delegates all cryptographic operations to the appropriate cryptosystem implementation.

This document covers the `LightPHE` class structure, initialization, and core operations. For details on the underlying cryptosystem interface, see [Homomorphic Interface](/pfsongzw/1213/3.2-homomorphic-interface). For information about the data structures returned by encryption operations, see [Data Models](/pfsongzw/1213/3.3-data-models). For tensor encryption capabilities, see [Tensor Operations](/pfsongzw/1213/5-tensor-operations).

**Sources:** [algorithms/lightphe/__init__.py L44-L381](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L44-L381)

---

## Class Structure

The `LightPHE` class is defined in [algorithms/lightphe/__init__.py L44-L381](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L44-L381)

 and serves as the main orchestrator for all homomorphic encryption operations.

### Class Attributes and State

```mermaid
classDiagram
    class LightPHE {
        +string algorithm_name
        +int precision
        +string form
        +string curve
        +Homomorphic cs
        +string version
        +init(algorithm_name, keys, key_file, key_size, precision, form, curve)
        +encrypt(plaintext, silent) : Ciphertext|EncryptedTensor
        +decrypt(ciphertext) : int|List
        +regenerate_ciphertext(ciphertext) : Ciphertext
        +export_keys(target_file, public)
        +restore_keys(target_file) : dict
        +create_ciphertext_obj(ciphertext) : Ciphertext
        -__build_cryptosystem(...) : Homomorphic
        -__encrypt_tensors(tensor, silent) : EncryptedTensor
        -__decrypt_tensors(encrypted_tensor) : List
    }
    class Homomorphic {
        «interface»
        +dict keys
        +int plaintext_modulo
        +encrypt(plaintext)
        +decrypt(ciphertext)
        +reencrypt(ciphertext)
        +add(ciphertext1, ciphertext2)
        +multiply(ciphertext1, ciphertext2)
    }
    class Ciphertext {
        +string algorithm_name
        +dict keys
        +value
        +string form
        +string curve
    }
    class EncryptedTensor {
        +List<Fraction> fractions
        +Homomorphic cs
        +int precision
    }
    LightPHE --> Homomorphic : delegates to
    LightPHE --> Ciphertext : creates
    LightPHE --> EncryptedTensor : creates
```

**Key Instance Variables:**

| Variable | Type | Purpose |
| --- | --- | --- |
| `algorithm_name` | `str` | Name of selected algorithm (e.g., "Paillier") |
| `cs` | `Homomorphic` | The instantiated cryptosystem implementation |
| `precision` | `int` | Decimal precision for tensor operations (default: 5) |
| `form` | `Optional[str]` | Elliptic curve form (for EllipticCurve-ElGamal only) |
| `curve` | `Optional[str]` | Specific curve name (for EllipticCurve-ElGamal only) |

**Sources:** [algorithms/lightphe/__init__.py L44-L94](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L44-L94)

---

## Initialization and Cryptosystem Selection

### Constructor Parameters

The `LightPHE` class constructor accepts seven parameters that control cryptosystem selection and configuration:

```mermaid
flowchart TD

INIT["init(...)"]
PARAMS["Parameters:algorithm_name: strkeys: Optional[dict]key_file: Optional[str]key_size: Optional[int]precision: int = 5form: Optional[str]curve: Optional[str]"]
KEY_LOAD["key_fileprovided?"]
RESTORE["restore_keys(key_file)"]
BUILD["__build_cryptosystem(...)"]
CS_ASSIGN["self.cs = cryptosystem"]

    INIT --> PARAMS
    RESTORE --> BUILD
```

**Parameter Details:**

| Parameter | Type | Description |
| --- | --- | --- |
| `algorithm_name` | `str` | Algorithm identifier (see [Algorithm Enum](https://github.com/pfsongzw/1213/blob/c60864e0/Algorithm Enum) <br> ) |
| `keys` | `Optional[dict]` | Pre-existing key pair (bypasses key generation) |
| `key_file` | `Optional[str]` | Path to exported keys (calls `restore_keys()`) |
| `key_size` | `Optional[int]` | Key size in bits (e.g., 2048, 4096) |
| `precision` | `int` | Decimal places for tensor operations (default: 5) |
| `form` | `Optional[str]` | Curve form: 'weierstrass', 'edwards', 'koblitz' |
| `curve` | `Optional[str]` | Specific curve: 'ed25519', 'secp256k1', etc. |

**Sources:** [algorithms/lightphe/__init__.py L47-L93](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L47-L93)

### Cryptosystem Instantiation Process

The `__build_cryptosystem()` private method [algorithms/lightphe/__init__.py L95-L158](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L95-L158)

 implements the algorithm selection logic:

```mermaid
flowchart TD

subgraph Cryptosystem_Instantiation ["Cryptosystem Instantiation"]
end

subgraph Algorithm_Selection ["Algorithm Selection"]
end

INPUT["algorithm_name+ parameters"]
SWITCH["Matchalgorithm_name"]
RSA_INIT["RSA(keys, key_size)"]
ELGAMAL_INIT["ElGamal(keys, key_size)"]
ELGAMAL_EXP["ElGamal(..., exponential=True)"]
EC_ELGAMAL_INIT["EllipticCurveElGamal(keys, key_size, form, curve)"]
PAILLIER_INIT["Paillier(keys, key_size)"]
DAMGARD_INIT["DamgardJurik(keys, key_size)"]
OKAMOTO_INIT["OkamotoUchiyama(keys, key_size)"]
BENALOH_INIT["Benaloh(keys, key_size)"]
NACCACHE_INIT["NaccacheStern(keys, key_size)"]
GOLDWASSER_INIT["GoldwasserMicali(keys, key_size)"]
OUTPUT["Return cryptosysteminstance"]

    INPUT --> SWITCH
```

**Implementation Details:**

The method uses a series of if-elif statements to match the `algorithm_name` parameter against constants from the `Algorithm` enum [algorithms/lightphe/models/Algorithm.py L1-L13](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Algorithm.py#L1-L13)

 Each branch instantiates the corresponding cryptosystem class from [algorithms/lightphe/cryptosystems/](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/)

**Special Cases:**

* **Exponential ElGamal**: Uses the same `ElGamal` class but with `exponential=True` parameter [algorithms/lightphe/__init__.py L138-L139](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L138-L139)
* **EllipticCurve-ElGamal**: Accepts additional `form` and `curve` parameters [algorithms/lightphe/__init__.py L140-L143](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L140-L143)

**Sources:** [algorithms/lightphe/__init__.py L95-L158](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L95-L158)

 [algorithms/lightphe/__init__.py L26-L34](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L26-L34)

---

## Core Encryption Operations

### Single Value Encryption

The `encrypt()` method [algorithms/lightphe/__init__.py L160-L194](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L160-L194)

 handles both single values and tensor encryption:

```mermaid
sequenceDiagram
  participant User
  participant LightPHE
  participant phe_utils
  participant Cryptosystem
  participant Ciphertext

  User->LightPHE: encrypt(plaintext=42)
  LightPHE->phe_utils: Check public_key exists
  phe_utils-->LightPHE: __encrypt_tensors()
  Note over LightPHE: See Tensor Operations
  LightPHE->Cryptosystem: normalize_input(value, modulo)
  Cryptosystem-->LightPHE: normalized_value
  LightPHE->Ciphertext: cs.encrypt(normalized_value)
  Ciphertext-->LightPHE: raw_ciphertext
  LightPHE-->User: Copy keys, remove private_key
```

**Key Steps:**

1. **Validation**: Checks that `self.cs.keys["public_key"]` exists [algorithms/lightphe/__init__.py L171-L172](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L171-L172)
2. **Routing**: If `plaintext` is a `list`, delegates to `__encrypt_tensors()` [algorithms/lightphe/__init__.py L174-L176](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L174-L176)
3. **Normalization**: Calls `phe_utils.normalize_input()` to ensure plaintext is within valid range [algorithms/lightphe/__init__.py L178-L181](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L178-L181)
4. **Delegation**: Calls the cryptosystem's `encrypt()` method [algorithms/lightphe/__init__.py L178-L182](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L178-L182)
5. **Wrapping**: Creates a `Ciphertext` object containing algorithm name, public keys, and encrypted value [algorithms/lightphe/__init__.py L188-L194](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L188-L194)

**Sources:** [algorithms/lightphe/__init__.py L160-L194](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L160-L194)

### Decryption

The `decrypt()` method [algorithms/lightphe/__init__.py L196-L216](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L196-L216)

 reverses the encryption process:

```mermaid
sequenceDiagram
  participant User
  participant LightPHE
  participant Cryptosystem

  User->LightPHE: decrypt(ciphertext_obj)
  LightPHE-->User: Check private_key exists
  LightPHE->Cryptosystem: Check public_key exists
  Cryptosystem-->LightPHE: __decrypt_tensors()
  LightPHE-->User: List[int] | List[float]
```

**Requirements:**

* Both `private_key` and `public_key` must be present in `self.cs.keys` [algorithms/lightphe/__init__.py L206-L210](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L206-L210)
* The method automatically routes to `__decrypt_tensors()` if given an `EncryptedTensor` [algorithms/lightphe/__init__.py L212-L214](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L212-L214)

**Sources:** [algorithms/lightphe/__init__.py L196-L216](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L196-L216)

### Re-encryption for Semantic Security

The `regenerate_ciphertext()` method [algorithms/lightphe/__init__.py L301-L315](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L301-L315)

 generates a different ciphertext for the same plaintext:

```mermaid
flowchart TD

INPUT["Ciphertext(value=c1)"]
CHECK["Verify public_keyexists"]
REENC["cs.reencrypt(c1)"]
WRAP["Create newCiphertext(value=c2)"]
OUTPUT["Return Ciphertext(value=c2)"]
NOTE["c1 ≠ c2but decrypt(c1) = decrypt(c2)"]

    INPUT --> CHECK
    CHECK --> REENC
    REENC --> WRAP
    WRAP --> OUTPUT
    REENC --> NOTE
```

This operation provides **semantic security** by ensuring that the same plaintext encrypted multiple times produces different ciphertexts. For implementation details of re-encryption in specific cryptosystems, see [Re-encryption and Semantic Security](/pfsongzw/1213/7.3-re-encryption-and-semantic-security).

**Sources:** [algorithms/lightphe/__init__.py L301-L315](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L301-L315)

---

## Tensor Encryption Architecture

The facade delegates tensor operations to specialized private methods. This section provides an overview; see [Tensor Operations](/pfsongzw/1213/5-tensor-operations) for complete details.

### Tensor Encryption Flow

```mermaid
flowchart TD

INPUT["encrypt([1.5, 2.7, 3.14])"]
DETECT["Is plaintexta list?"]
TENSOR_METHOD["__encrypt_tensors(tensor, silent)"]
PREPARE["Pre-encrypt:- encrypted_zero- divisor_encrypted"]
PARALLEL["Create multiprocessing.Poolnum_workers = min(len, 2*cpu_count)"]
LOOP["For each element m in tensor"]
WORKER["encrypt_float(m, divisor_encrypted,cs, precision, encrypted_zero)"]
FRACTION["Create Fraction:- dividend (encrypted)- abs_dividend (encrypted)- divisor (encrypted)- sign (+1 or -1)"]
COLLECT["Collect all Fractionswith tqdm progress bar"]
ET_OBJ["Create EncryptedTensor:- fractions- cs (public keys only)- precision"]
OUTPUT["Return EncryptedTensor"]

    INPUT --> DETECT
    DETECT --> INPUT
    PREPARE --> PARALLEL
    PARALLEL --> LOOP
    LOOP --> WORKER
    WORKER --> FRACTION
    FRACTION --> COLLECT
```

**Key Components:**

1. **Pre-computation**: Encrypts reusable values (`0` and `10^precision`) once [algorithms/lightphe/__init__.py L229-L230](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L229-L230)
2. **Parallelization**: Uses `multiprocessing.Pool` with worker count based on CPU cores [algorithms/lightphe/__init__.py L232-L233](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L232-L233)
3. **Float Encoding**: The `encrypt_float()` function [algorithms/lightphe/__init__.py L383-L467](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L383-L467)

 handles conversion of floats to `Fraction` objects
4. **Public Keys Only**: The returned `EncryptedTensor` contains only public keys [algorithms/lightphe/__init__.py L264-L266](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L264-L266)

**Sources:** [algorithms/lightphe/__init__.py L218-L272](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L218-L272)

 [algorithms/lightphe/__init__.py L383-L467](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L383-L467)

---

## Key Management Operations

### Key Export

The `export_keys()` method [algorithms/lightphe/__init__.py L317-L342](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L317-L342)

 serializes keys to a JSON file:

```mermaid
flowchart TD

CALL["export_keys(target_file,public=False)"]
KEYS["Access self.cs.keys"]
CHECK["publicflag?"]
REMOVE["Temporarily removeprivate_key from dict"]
KEEP["Keep all keysincluding private_key"]
WARN["Log warning:'Do not share...'"]
WRITE["Write JSON to file:json.dumps(keys)"]
RESTORE["Restore private_keyto self.cs.keys"]

    CALL --> KEYS
    KEYS --> CHECK
    CHECK --> REMOVE
    CHECK --> KEEP
    KEEP --> WARN
    REMOVE --> WRITE
    WARN --> WRITE
    WRITE --> RESTORE
```

**Important Notes:**

* Setting `public=True` removes the private key before export [algorithms/lightphe/__init__.py L327-L329](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L327-L329)
* The private key is temporarily stored and restored to maintain the instance state [algorithms/lightphe/__init__.py L340-L342](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L340-L342)
* A warning is logged if `public=False` to prevent accidental private key leakage [algorithms/lightphe/__init__.py L332-L335](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L332-L335)

**Sources:** [algorithms/lightphe/__init__.py L317-L342](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L317-L342)

### Key Restoration

The `restore_keys()` method [algorithms/lightphe/__init__.py L344-L367](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L344-L367)

 loads keys from a file:

| Step | Action | Code Reference |
| --- | --- | --- |
| 1 | Read file content | [algorithms/lightphe/__init__.py L352-L353](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L352-L353) |
| 2 | Parse JSON using `eval()` | [algorithms/lightphe/__init__.py <br> 355](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L355-L355) |
| 3 | Validate dictionary structure | [algorithms/lightphe/__init__.py L356-L359](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L356-L359) |
| 4 | Check for required keys | [algorithms/lightphe/__init__.py L361-L366](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L361-L366) |
| 5 | Log success message | [algorithms/lightphe/__init__.py L362-L364](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L362-L364) |

**Security Note**: The implementation uses `eval()` to parse the file content [algorithms/lightphe/__init__.py

355](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L355-L355)

 This allows for Python dict literals but poses security risks if the file source is untrusted.

**Sources:** [algorithms/lightphe/__init__.py L344-L367](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L344-L367)

### Ciphertext Object Creation

The `create_ciphertext_obj()` utility method [algorithms/lightphe/__init__.py L369-L380](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L369-L380)

 wraps raw ciphertexts:

```
# Usage scenario: When receiving raw ciphertexts from external sources
raw_ciphertext = some_external_value
ciphertext_obj = lightphe.create_ciphertext_obj(raw_ciphertext)
```

This is useful when integrating with systems that produce ciphertexts in raw form (int, tuple, or list) without the `Ciphertext` wrapper.

**Sources:** [algorithms/lightphe/__init__.py L369-L380](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L369-L380)

---

## Supported Algorithms

The `Algorithm` class [algorithms/lightphe/models/Algorithm.py L1-L13](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Algorithm.py#L1-L13)

 defines string constants for all supported cryptosystems:

```mermaid
flowchart TD

subgraph XOR_Homomorphism ["XOR Homomorphism"]
end

subgraph Additive_Homomorphism ["Additive Homomorphism"]
end

subgraph Multiplicative_Homomorphism ["Multiplicative Homomorphism"]
end

subgraph Algorithm_Enum_Class ["Algorithm Enum Class"]
end

ALGO["Algorithm"]
RSA["RSA"]
ELGAMAL["ElGamal"]
EXP_ELGAMAL["Exponential-ElGamal"]
EC_ELGAMAL["EllipticCurve-ElGamal"]
PAILLIER["Paillier"]
DAMGARD["Damgard-Jurik"]
OKAMOTO["Okamoto-Uchiyama"]
BENALOH["Benaloh"]
NACCACHE["Naccache-Stern"]
GOLDWASSER["Goldwasser-Micali"]

    ALGO --> RSA
    ALGO --> ELGAMAL
    ALGO --> PAILLIER
    ALGO --> DAMGARD
    ALGO --> OKAMOTO
    ALGO --> BENALOH
    ALGO --> NACCACHE
    ALGO --> GOLDWASSER
```

### Algorithm Constants Table

| Constant | String Value | Homomorphic Property | Implementation |
| --- | --- | --- | --- |
| `Algorithm.RSA` | "RSA" | Multiplicative | [algorithms/lightphe/cryptosystems/RSA.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/RSA.py) |
| `Algorithm.ElGamal` | "ElGamal" | Multiplicative | [algorithms/lightphe/cryptosystems/ElGamal.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py) |
| `Algorithm.ExponentialElGamal` | "Exponential-ElGamal" | Additive | [algorithms/lightphe/cryptosystems/ElGamal.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/ElGamal.py) |
| `Algorithm.EllipticCurveElGamal` | "EllipticCurve-ElGamal" | Additive | [algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/EllipticCurveElGamal.py) |
| `Algorithm.Paillier` | "Paillier" | Additive | [algorithms/lightphe/cryptosystems/Paillier.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Paillier.py) |
| `Algorithm.DamgardJurik` | "Damgard-Jurik" | Additive | [algorithms/lightphe/cryptosystems/DamgardJurik.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/DamgardJurik.py) |
| `Algorithm.OkamotoUchiyama` | "Okamoto-Uchiyama" | Additive | [algorithms/lightphe/cryptosystems/OkamotoUchiyama.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/OkamotoUchiyama.py) |
| `Algorithm.Benaloh` | "Benaloh" | Additive | [algorithms/lightphe/cryptosystems/Benaloh.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/Benaloh.py) |
| `Algorithm.NaccacheStern` | "Naccache-Stern" | Additive | [algorithms/lightphe/cryptosystems/NaccacheStern.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/NaccacheStern.py) |
| `Algorithm.GoldwasserMicali` | "Goldwasser-Micali" | XOR | [algorithms/lightphe/cryptosystems/GoldwasserMicali.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/GoldwasserMicali.py) |

**Usage Examples:**

```
# Using string literals
lightphe = LightPHE(algorithm_name="Paillier")

# Using Algorithm enum (recommended)
from lightphe.models.Algorithm import Algorithm
lightphe = LightPHE(algorithm_name=Algorithm.Paillier)
```

**Sources:** [algorithms/lightphe/models/Algorithm.py L1-L13](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Algorithm.py#L1-L13)

---

## Complete Usage Example

This example demonstrates the typical facade usage pattern, bridging from user code to internal cryptosystem operations:

```mermaid
sequenceDiagram
  participant User
  participant LightPHE
  participant Algorithm
  participant Cryptosystem
  participant Ciphertext

  User->LightPHE: LightPHE(algorithm_name=#quot;Paillier#quot;)
  LightPHE->Algorithm: Validate algorithm name
  Algorithm-->LightPHE: Algorithm.Paillier
  LightPHE->Cryptosystem: Instantiate Paillier(key_size)
  Cryptosystem-->LightPHE: Paillier instance with keys
  LightPHE-->User: LightPHE instance
  User->LightPHE: encrypt(plaintext=100)
  LightPHE->Cryptosystem: cs.encrypt(100)
  Cryptosystem-->LightPHE: raw_ciphertext
  LightPHE->Ciphertext: Wrap with keys and metadata
  Ciphertext-->LightPHE: Ciphertext object
  LightPHE-->User: Ciphertext object
  User->LightPHE: decrypt(ciphertext)
  LightPHE->Cryptosystem: cs.decrypt(ciphertext.value)
  Cryptosystem-->LightPHE: plaintext=100
  LightPHE-->User: 100
  Note over User,Cryptosystem: All homomorphic operations
```

**Implementation Pattern:**

1. **Instantiation**: User creates `LightPHE` with algorithm name [algorithms/lightphe/__init__.py L47-L93](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L47-L93)
2. **Delegation**: Facade delegates to `self.cs` (the cryptosystem instance) [algorithms/lightphe/__init__.py L87-L93](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L87-L93)
3. **Wrapping**: Results are wrapped in `Ciphertext` or `EncryptedTensor` objects [algorithms/lightphe/__init__.py L188-L194](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L188-L194)
4. **Transparency**: User never directly interacts with cryptosystem implementations

**Sources:** [algorithms/lightphe/__init__.py L44-L381](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L44-L381)

---

## Delegation to Cryptosystem Interface

The facade maintains a reference to the instantiated cryptosystem in `self.cs`, which conforms to the `Homomorphic` interface. All cryptographic operations are forwarded to this instance:

| LightPHE Method | Delegates To | Purpose |
| --- | --- | --- |
| `encrypt(plaintext)` | `cs.encrypt(plaintext)` | Encryption operation |
| `decrypt(ciphertext)` | `cs.decrypt(ciphertext.value)` | Decryption operation |
| `regenerate_ciphertext(c)` | `cs.reencrypt(c.value)` | Re-randomization |

The `Homomorphic` interface specification and its implementation details are covered in [Homomorphic Interface](/pfsongzw/1213/3.2-homomorphic-interface).

**Sources:** [algorithms/lightphe/__init__.py L178-L182](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L178-L182)

 [algorithms/lightphe/__init__.py

216](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L216-L216)

 [algorithms/lightphe/__init__.py

312](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L312-L312)

---

## Version Information

The current version is stored as a class attribute `__version__` [algorithms/lightphe/__init__.py

45](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L45-L45)

 and module constant `VERSION` [algorithms/lightphe/__init__.py

41](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L41-L41)

:

```
VERSION = "0.0.16"

class LightPHE:
    __version__ = VERSION
```

**Sources:** [algorithms/lightphe/__init__.py

41](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L41-L41)

 [algorithms/lightphe/__init__.py

45](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L45-L45)