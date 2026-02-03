# Implementation Details

> **Relevant source files**
> * [algorithms/lightphe/__init__.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py)
> * [algorithms/lightphe/commons/phe_utils.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py)

## Purpose and Scope

This page provides an in-depth examination of implementation patterns and technical mechanisms used throughout the LightPHE system. It covers common strategies for handling inputs, managing precision, and optimizing performance that are shared across all cryptosystem implementations.

For cryptosystem-specific implementations, see [Cryptosystems](/pfsongzw/1213/4-cryptosystems). For abstract interfaces and architectural patterns, see [Core Architecture](/pfsongzw/1213/3-core-architecture). For detailed float encryption strategies, see [Float Encryption Strategy](/pfsongzw/1213/7.1-float-encryption-strategy).

## Input Processing Pipeline

All plaintext values pass through a standardized processing pipeline before encryption. This ensures values are properly normalized and compatible with modular arithmetic constraints of each cryptosystem.

### Type-Based Input Normalization

```mermaid
flowchart TD

Input["Input Value(int, float, or list)"]
TypeCheck["Type Check"]
IntPath["Integer Path"]
IntNorm["normalize_input()value % modulo"]
IntEncrypt["cs.encrypt(plaintext)"]
FloatPath["Float Path"]
FloatFrac["fractionize()→ (dividend, divisor)"]
FloatNorm["normalize_input()dividend * divisor^-1 mod modulo"]
FloatEncrypt["cs.encrypt(plaintext)"]
ListPath["List/Tensor Path"]
ListMulti["__encrypt_tensors()multiprocessing.Pool"]
ListLoop["For each element:encrypt_float()"]
Wrapper["Wrap in Ciphertextor EncryptedTensor"]

    Input --> TypeCheck
    TypeCheck --> IntPath
    TypeCheck --> FloatPath
    TypeCheck --> ListPath
    IntPath --> IntNorm
    IntNorm --> IntEncrypt
    FloatPath --> FloatFrac
    FloatFrac --> FloatNorm
    FloatNorm --> FloatEncrypt
    ListPath --> ListMulti
    ListMulti --> ListLoop
    ListLoop --> FloatFrac
    IntEncrypt --> Wrapper
    FloatEncrypt --> Wrapper
    ListLoop --> Wrapper
```

**Sources:** [algorithms/lightphe/__init__.py L160-L195](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L160-L195)

 [algorithms/lightphe/commons/phe_utils.py L13-L37](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L13-L37)

### Modular Arithmetic Normalization

The `normalize_input()` function in [algorithms/lightphe/commons/phe_utils.py L13-L37](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L13-L37)

 handles multiple input type scenarios:

| Input Type | Modulo Type | Operation | Purpose |
| --- | --- | --- | --- |
| `int` | `int` | `value % modulo` | Standard modular reduction |
| `int` | `str` | `value % int(modulo, 2)` | Binary string modulo (elliptic curves) |
| `float ≥ 0` | `int` | `fractionize()` → `(dividend * divisor^-1) % modulo` | Convert to modular fraction |
| `float < 0` | `int` | Not implemented | Raises `ValueError` |

The function ensures all values fall within the valid range `<FileRef file-url="https://github.com/pfsongzw/1213/blob/c60864e0/0, modulo)` before encryption, preventing arithmetic overflow and maintaining cryptosystem invariants.\n\n**Sources#LNaN-LNaN" NaN  file-path="0, modulo)` before encryption, preventing arithmetic overflow and maintaining cryptosystem invariants.\n\n**Sources">Hii

## Fractionization Strategy

Floating-point values cannot be directly encrypted in modular arithmetic systems. LightPHE converts floats into integer fractions using the `fractionize()` function.

### Decimal to Fraction Conversion

```mermaid
flowchart TD

Float["Float Valuee.g., 3.14159"]
GetContext["getcontext().prec = 50Set decimal precision"]
CalcScale["Precisionspecified?"]
AutoScale["scaling_factor = 10^decimal_placesFrom string length"]
ManualScale["scaling_factor = 10^precisionFixed precision"]
Convert["integer_value = int(Decimal(value) × scaling_factor)"]
ModReduce["integer_value % modulo"]
Adjust["scaling_factorin range?"]
TooLarge["Discard excess:integer_value / 10^excess"]
TooSmall["Increase precision:value *= 10scaling_factor *= 10"]
InRange["Return (integer_value, scaling_factor)"]

    Float --> GetContext
    GetContext --> CalcScale
    CalcScale --> AutoScale
    CalcScale --> ManualScale
    AutoScale --> Convert
    ManualScale --> Convert
    Convert --> ModReduce
    ModReduce --> Adjust
    Adjust --> TooLarge
    Adjust --> TooSmall
    Adjust --> InRange
    TooLarge --> InRange
    TooSmall --> Convert
```

**Sources:** [algorithms/lightphe/commons/phe_utils.py L40-L71](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L40-L71)

The `fractionize()` function at [algorithms/lightphe/commons/phe_utils.py L40-L71](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L40-L71)

 uses Python's `Decimal` class with 50-digit precision to avoid floating-point rounding errors. The algorithm:

1. **Calculate scaling factor**: Either `10^decimal_places` (auto-detected) or `10^precision` (user-specified)
2. **Scale to integer**: `integer_value = Decimal(value) × scaling_factor`
3. **Apply modulo**: Ensure result fits within `modulo`
4. **Adjust if needed**:
* If `scaling_factor > 10^precision`: Discard excess digits
* If `scaling_factor < 10^(precision-1)`: Multiply both numerator and denominator by 10

The function returns a tuple `(dividend, divisor)` representing the fraction `dividend/divisor` that approximates the original float value within the specified precision.

**Sources:** [algorithms/lightphe/commons/phe_utils.py L40-L71](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L40-L71)

## Multiprocessing Architecture

For tensor encryption/decryption operations, LightPHE uses Python's `multiprocessing` module to parallelize work across CPU cores.

### Parallel Tensor Encryption

```mermaid
flowchart TD

subgraph Worker_Processes ["Worker Processes"]
end

subgraph Main_Process ["Main Process"]
end

Tensor["Input Tensor[m1, m2, ..., mn]"]
PreCalc["Pre-calculate:encrypted_zero = cs.encrypt(0)divisor_encrypted = cs.encrypt(10^precision)"]
CreatePool["multiprocessing.Pool(num_workers)num_workers = min(len(tensor), 2*cpu_count())"]
SubmitTasks["For each element:pool.apply_async(encrypt_float, args)"]
CollectResults["Collect results with tqdm progress bar:for f in funclist: result = f.get(timeout=10)"]
BuildTensor["Construct EncryptedTensor object"]
Worker1["Worker 1encrypt_float(m1, ...)"]
Worker2["Worker 2encrypt_float(m2, ...)"]
WorkerN["Worker Nencrypt_float(mn, ...)"]

    Tensor --> PreCalc
    PreCalc --> CreatePool
    CreatePool --> SubmitTasks
    SubmitTasks --> Worker1
    SubmitTasks --> Worker2
    SubmitTasks --> WorkerN
    Worker1 --> CollectResults
    Worker2 --> CollectResults
    WorkerN --> CollectResults
    CollectResults --> BuildTensor
```

**Sources:** [algorithms/lightphe/__init__.py L218-L272](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L218-L272)

The `__encrypt_tensors()` method at [algorithms/lightphe/__init__.py L218-L272](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L218-L272)

 implements this pattern:

1. **Worker pool sizing**: `num_workers = min(len(tensor), 2 * multiprocessing.cpu_count())` at [line 232](https://github.com/pfsongzw/1213/blob/c60864e0/line 232)
2. **Pre-encryption optimization**: `encrypted_zero` and `divisor_encrypted` are computed once and shared across workers at [lines 229-230](https://github.com/pfsongzw/1213/blob/c60864e0/lines 229-230)
3. **Async task submission**: Each element gets an `apply_async()` call to `encrypt_float()` at [lines 239-249](https://github.com/pfsongzw/1213/blob/c60864e0/lines 239-249)
4. **Progress tracking**: `tqdm` provides visual feedback for long operations at [lines 253-259](https://github.com/pfsongzw/1213/blob/c60864e0/lines 253-259)
5. **Timeout protection**: Each result retrieval has a 10-second timeout at [line 258](https://github.com/pfsongzw/1213/blob/c60864e0/line 258)

The `encrypt_float()` function at [algorithms/lightphe/__init__.py L383-L467](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L383-L467)

 is the worker function that handles:

* **Zero optimization**: Returns pre-encrypted zero for `m == 0` values at [lines 402-409](https://github.com/pfsongzw/1213/blob/c60864e0/lines 402-409)
* **Integer handling**: Direct encryption with precision scaling at [lines 410-427](https://github.com/pfsongzw/1213/blob/c60864e0/lines 410-427)
* **Float handling**: Uses `fractionize()` and encrypts the dividend at [lines 428-459](https://github.com/pfsongzw/1213/blob/c60864e0/lines 428-459)
* **Exception handling**: Wraps all operations in try-except with detailed logging at [lines 401-467](https://github.com/pfsongzw/1213/blob/c60864e0/lines 401-467)

**Sources:** [algorithms/lightphe/__init__.py L218-L272](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L218-L272)

 [algorithms/lightphe/__init__.py L383-L467](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L383-L467)

## Ciphertext Wrapping Pattern

All cryptosystem implementations return raw encrypted values (integers, tuples, or elliptic curve points). The LightPHE facade wraps these in `Ciphertext` objects to enable homomorphic operations and maintain context.

### Ciphertext Object Construction

```mermaid
classDiagram
    class LightPHE {
        +cs: Homomorphic
        +algorithm_name: str
        +precision: int
        +form: Optional<str>
        +curve: Optional<str>
        +encrypt(plaintext) : Ciphertext
        +create_ciphertext_obj(ciphertext) : Ciphertext
    }
    class Ciphertext {
        +algorithm_name: str
        +keys: dict
        +value: Union~int,tuple,list~
        +form: Optional<str>
        +curve: Optional<str>
        add(other)
        mul(other)
    }
    class Homomorphic {
        «abstract»
        +keys: dict
        +plaintext_modulo: int
        +encrypt(plaintext) : int
        +decrypt(ciphertext) : int
        +add(c1, c2) : int
        +multiply(c1, c2) : int
    }
    LightPHE --> Homomorphic : delegates to
    LightPHE --> Ciphertext : creates
    Ciphertext --> Homomorphic : stores reference to cs
```

**Sources:** [algorithms/lightphe/__init__.py L160-L194](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L160-L194)

 [algorithms/lightphe/__init__.py L369-L380](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L369-L380)

The wrapping process at [algorithms/lightphe/__init__.py L188-L194](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L188-L194)

:

1. **Extract public keys**: Remove `private_key` from the keys dictionary at [lines 184-186](https://github.com/pfsongzw/1213/blob/c60864e0/lines 184-186)
2. **Create wrapper**: Instantiate `Ciphertext` with algorithm name, public keys, and raw ciphertext value
3. **Include metadata**: For elliptic curve algorithms, include `form` and `curve` parameters at [lines 192-193](https://github.com/pfsongzw/1213/blob/c60864e0/lines 192-193)

This pattern allows users to perform homomorphic operations directly on `Ciphertext` objects without manually managing cryptosystem references or keys.

**Sources:** [algorithms/lightphe/__init__.py L160-L194](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L160-L194)

## Key Serialization Mechanism

LightPHE provides key import/export functionality through JSON serialization, supporting both full key pairs (private + public) and public-only exports.

### Key Export Flow

```mermaid
sequenceDiagram
  participant User
  participant LightPHE
  participant FileSystem

  User->LightPHE: export_keys(target_file, public=False)
  LightPHE->FileSystem: keys = self.cs.keys
  LightPHE-->User: private_key = keys[#quot;private_key#quot;]
  User->LightPHE: del keys[#quot;private_key#quot;]
  LightPHE->FileSystem: logger.warn(#quot;Private key included#quot;)
  FileSystem-->LightPHE: json.dumps(keys) → file
  LightPHE->User: Restore: keys[#quot;private_key#quot;] = private_key
  LightPHE-->User: Keys exported
  Note over User,FileSystem: Import process
```

**Sources:** [algorithms/lightphe/__init__.py L317-L367](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L317-L367)

The implementation at [algorithms/lightphe/__init__.py L317-L367](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L317-L367)

 includes:

**Export (`export_keys`)** at [lines 317-342](https://github.com/pfsongzw/1213/blob/c60864e0/lines 317-342)

:

* Accepts `target_file` path and `public` boolean flag
* If `public=True`, temporarily removes `private_key` from the dictionary at [lines 327-329](https://github.com/pfsongzw/1213/blob/c60864e0/lines 327-329)
* Emits warning if private key is being exported at [lines 331-335](https://github.com/pfsongzw/1213/blob/c60864e0/lines 331-335)
* Uses `json.dumps()` to serialize keys to file at [line 338](https://github.com/pfsongzw/1213/blob/c60864e0/line 338)
* Restores private key to `self.cs.keys` after export at [lines 341-342](https://github.com/pfsongzw/1213/blob/c60864e0/lines 341-342)

**Import (`restore_keys`)** at [lines 344-367](https://github.com/pfsongzw/1213/blob/c60864e0/lines 344-367)

:

* Reads file content as string at [lines 352-353](https://github.com/pfsongzw/1213/blob/c60864e0/lines 352-353)
* Uses `eval()` to parse dictionary (security note: only for trusted files) at [line 355](https://github.com/pfsongzw/1213/blob/c60864e0/line 355)
* Validates structure is a dictionary at [lines 356-359](https://github.com/pfsongzw/1213/blob/c60864e0/lines 356-359)
* Distinguishes between full key pairs and public-only keys at [lines 361-366](https://github.com/pfsongzw/1213/blob/c60864e0/lines 361-366)

**Sources:** [algorithms/lightphe/__init__.py L317-L367](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L317-L367)

## Error Handling Patterns

The system employs consistent error handling strategies across all operations.

### Validation and Exception Flow

```mermaid
flowchart TD

subgraph Tensor_Encryption ["Tensor Encryption"]
end

subgraph Decryption_Operation ["Decryption Operation"]
end

subgraph Encryption_Operation ["Encryption Operation"]
end

T1["try: encrypt_float()"]
T2["logger.error() with traceback"]
T3["Re-raise exception"]
T4["Return Fraction"]
D1["Check: cs.keys['private_key'] exists"]
D2["Raise ValueError:'Must have private key'"]
D3["Check: cs.keys['public_key'] exists"]
D4["Raise ValueError:'Must have public key'"]
D5["Type check: Ciphertext/EncryptedTensor"]
D6["cs.decrypt()"]
E1["Check: cs.keys['public_key'] exists"]
E2["Raise ValueError:'Must have public key'"]
E3["Type check: int/float/list"]
E4["normalize_input() or fractionize()"]
E5["cs.encrypt()"]

    T1 --> T2
    T2 --> T3
    T1 --> T4
    D1 --> D2
    D1 --> D3
    D3 --> D4
    D3 --> D5
    D5 --> D6
    E1 --> E2
    E1 --> E3
    E3 --> E4
    E4 --> E5
```

**Sources:** [algorithms/lightphe/__init__.py L160-L217](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L160-L217)

 [algorithms/lightphe/__init__.py L383-L467](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L383-L467)

Key validation points:

1. **Public key check** at [algorithms/lightphe/__init__.py L171-L172](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L171-L172)

: Required for encryption operations
2. **Private key check** at [algorithms/lightphe/__init__.py L206-L210](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L206-L210)

: Required for decryption operations
3. **Type validation** at [algorithms/lightphe/commons/phe_utils.py L22-L35](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L22-L35)

: Ensures proper input type handling
4. **Worker exception handling** at [algorithms/lightphe/__init__.py L464-L467](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L464-L467)

: Captures and logs errors in multiprocessing workers

The system uses descriptive error messages and includes traceback information for debugging multiprocessing failures.

**Sources:** [algorithms/lightphe/__init__.py L160-L217](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L160-L217)

 [algorithms/lightphe/__init__.py L383-L467](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L383-L467)

 [algorithms/lightphe/commons/phe_utils.py L13-L37](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py#L13-L37)

## Cryptosystem Instantiation Pattern

The `__build_cryptosystem()` method at [algorithms/lightphe/__init__.py L95-L158](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L95-L158)

 implements a factory pattern for cryptosystem selection.

### Algorithm Selection Logic

| Algorithm Name | Class | Constructor Args | Notes |
| --- | --- | --- | --- |
| `"RSA"` | `RSA` | `keys, key_size` | Multiplicative homomorphism |
| `"ElGamal"` | `ElGamal` | `keys, key_size` | Regular (multiplicative) mode |
| `"Exponential-ElGamal"` | `ElGamal` | `keys, key_size, exponential=True` | Exponential (additive) mode |
| `"EllipticCurve-ElGamal"` | `EllipticCurveElGamal` | `keys, key_size, form, curve` | Requires form and curve params |
| `"Paillier"` | `Paillier` | `keys, key_size` | Additive homomorphism |
| `"Damgard-Jurik"` | `DamgardJurik` | `keys, key_size` | Generalizes Paillier |
| `"Okamoto-Uchiyama"` | `OkamotoUchiyama` | `keys, key_size` | Additive with re-encryption |
| `"Benaloh"` | `Benaloh` | `keys, key_size` | Additive, small key sizes |
| `"Naccache-Stern"` | `NaccacheStern` | `keys, key_size` | Generalizes Benaloh |
| `"Goldwasser-Micali"` | `GoldwasserMicali` | `keys, key_size` | XOR homomorphism |

The method uses string matching with `Algorithm` enum constants at [lines 134-156](https://github.com/pfsongzw/1213/blob/c60864e0/lines 134-156)

 and raises `ValueError` for unrecognized algorithms at [line 157](https://github.com/pfsongzw/1213/blob/c60864e0/line 157)

 All cryptosystems receive optional `keys` and `key_size` parameters, with special handling for elliptic curve variants that also require `form` and `curve`.

**Sources:** [algorithms/lightphe/__init__.py L95-L158](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L95-L158)

## Performance Optimizations

Several implementation strategies optimize for common use cases:

### Zero Value Caching

At [algorithms/lightphe/__init__.py L229-L230](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L229-L230)

 the system pre-encrypts zero and the divisor value once:

```
encrypted_zero = self.cs.encrypt(plaintext=0)
divisor_encrypted = self.cs.encrypt(plaintext=10**self.precision)
```

These values are reused for all tensor elements at [algorithms/lightphe/__init__.py L402-L409](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L402-L409)

 avoiding redundant encryption operations for zero values (common in sparse vectors).

### Conditional Absolute Value Encryption

For signed values, the system conditionally encrypts the absolute value at [algorithms/lightphe/__init__.py L414-L420](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L414-L420)

:

```
abs_dividend_encrypted = (
    dividend_encrypted
    if m > 0
    else cs.encrypt(plaintext=(abs(m) % cs.plaintext_modulo) * pow(10, precision))
)
```

This optimization skips redundant encryption when the value is positive, as `abs(m) == m`.

### Deep Copy for Public Cryptosystem

At [algorithms/lightphe/__init__.py L264-L266](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L264-L266)

 the system creates a deep copy of the cryptosystem and removes the private key:

```
public_cs = copy.deepcopy(self.cs)
if public_cs.keys.get("private_key") is not None:
    del public_cs.keys["private_key"]
```

This ensures `EncryptedTensor` objects don't leak private keys while maintaining the ability to perform homomorphic operations.

**Sources:** [algorithms/lightphe/__init__.py L218-L272](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L218-L272)

 [algorithms/lightphe/__init__.py L383-L467](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L383-L467)