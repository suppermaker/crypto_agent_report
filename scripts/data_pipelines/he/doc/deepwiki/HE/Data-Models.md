# Data Models

> **Relevant source files**
> * [algorithms/lightphe/models/Algorithm.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Algorithm.py)
> * [algorithms/lightphe/models/Ciphertext.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py)
> * [algorithms/lightphe/models/__init__.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/__init__.py)

This page documents the core data structures in LightPHE that represent algorithm identifiers and encrypted values. These models provide the foundation for LightPHE's unified API and enable natural arithmetic operations on encrypted data through operator overloading.

For information about the abstract `Homomorphic` interface that cryptosystems implement, see [3.2](/pfsongzw/1213/3.2-homomorphic-interface). For information about `EncryptedTensor` used for homomorphic linear algebra, see [5](/pfsongzw/1213/5-tensor-operations).

## Overview

LightPHE uses two primary data models:

| Model | Purpose | Location |
| --- | --- | --- |
| `Algorithm` | String constants identifying each supported cryptosystem | [algorithms/lightphe/models/Algorithm.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Algorithm.py) |
| `Ciphertext` | Wrapper around encrypted values enabling operator overloading | [algorithms/lightphe/models/Ciphertext.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py) |

These models decouple user-facing code from underlying cryptosystem implementations, allowing algorithm selection by name and natural arithmetic syntax on encrypted data.

**Sources:** [algorithms/lightphe/models/Algorithm.py L1-L13](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Algorithm.py#L1-L13)

 [algorithms/lightphe/models/Ciphertext.py L1-L139](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L1-L139)

## Algorithm Enum

The `Algorithm` class provides string constants for selecting cryptosystems during LightPHE initialization. It serves as an enumeration of all supported algorithms.

### Algorithm Class Structure

```mermaid
classDiagram
    class Algorithm {
        +String RSA = "RSA"
        +String ElGamal = "ElGamal"
        +String ExponentialElGamal = "Exponential-ElGamal"
        +String EllipticCurveElGamal = "EllipticCurve-ElGamal"
        +String Paillier = "Paillier"
        +String DamgardJurik = "Damgard-Jurik"
        +String OkamotoUchiyama = "Okamoto-Uchiyama"
        +String Benaloh = "Benaloh"
        +String NaccacheStern = "Naccache-Stern"
        +String GoldwasserMicali = "Goldwasser-Micali"
    }
```

### Supported Algorithms

| Constant | String Value | Homomorphic Property |
| --- | --- | --- |
| `Algorithm.RSA` | `"RSA"` | Multiplicative |
| `Algorithm.ElGamal` | `"ElGamal"` | Multiplicative |
| `Algorithm.ExponentialElGamal` | `"Exponential-ElGamal"` | Additive |
| `Algorithm.EllipticCurveElGamal` | `"EllipticCurve-ElGamal"` | Additive |
| `Algorithm.Paillier` | `"Paillier"` | Additive |
| `Algorithm.DamgardJurik` | `"Damgard-Jurik"` | Additive |
| `Algorithm.OkamotoUchiyama` | `"Okamoto-Uchiyama"` | Additive |
| `Algorithm.Benaloh` | `"Benaloh"` | Additive |
| `Algorithm.NaccacheStern` | `"Naccache-Stern"` | Additive |
| `Algorithm.GoldwasserMicali` | `"Goldwasser-Micali"` | XOR |

The `Algorithm` class is used by the LightPHE facade to validate algorithm selection and by `Ciphertext` to instantiate the correct cryptosystem implementation.

**Sources:** [algorithms/lightphe/models/Algorithm.py L2-L12](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Algorithm.py#L2-L12)

## Ciphertext Class

The `Ciphertext` class wraps encrypted values and provides operator overloading for homomorphic operations. It acts as a bridge between user code and cryptosystem implementations, enabling natural arithmetic syntax on encrypted data.

### Ciphertext Structure and Initialization

```mermaid
classDiagram
    class Ciphertext {
        +String algorithm_name
        +Dict keys
        +Union~int, tuple, list~ value
        +Homomorphic cs
        +init(algorithm_name, keys, value, form, curve)
        +str() : String
        +repr() : String
        +add(other) : Ciphertext
        +mul(other) : Ciphertext
        +rmul(constant) : Ciphertext
        +xor(other) : Ciphertext
    }
    class Homomorphic {
        «interface»
        +add(ciphertext1, ciphertext2)
        +multiply(ciphertext1, ciphertext2)
        +multiply_by_contant(ciphertext, constant)
        +xor(ciphertext1, ciphertext2)
    }
    Ciphertext --> Homomorphic : delegates to
```

The `Ciphertext` constructor accepts:

* **`algorithm_name`** (str): Algorithm identifier from the `Algorithm` class
* **`keys`** (dict): Dictionary containing public and/or private keys
* **`value`** (int | tuple | list): The encrypted value representation (format varies by cryptosystem)
* **`form`** (Optional[str]): Elliptic curve form for `EllipticCurveElGamal` (e.g., `"Weierstrass"`, `"Montgomery"`)
* **`curve`** (Optional[str]): Elliptic curve name for `EllipticCurveElGamal` (e.g., `"Ed25519"`, `"secp256k1"`)

**Sources:** [algorithms/lightphe/models/Ciphertext.py L21-L58](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L21-L58)

### Cryptosystem Instantiation Flow

The `Ciphertext.__init__` method instantiates the appropriate cryptosystem implementation based on `algorithm_name`:

```mermaid
flowchart TD

A["Ciphertext.init(algorithm_name, keys, value)"]
B["algorithm_name?"]
C["cs = RSA(keys)"]
D["cs = ElGamal(keys)"]
E["cs = ElGamal(keys, exponential=True)"]
F["cs = EllipticCurveElGamal(keys, form, curve)"]
G["cs = Paillier(keys)"]
H["cs = DamgardJurik(keys)"]
I["cs = OkamotoUchiyama(keys)"]
J["cs = Benaloh(keys)"]
K["cs = NaccacheStern(keys)"]
L["cs = GoldwasserMicali(keys)"]
M["raise ValueError"]
N["self.cs: Homomorphic = cs"]

    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    B --> G
    B --> H
    B --> I
    B --> J
    B --> K
    B --> L
    B --> M
    C --> N
    D --> N
    E --> N
    F --> N
    G --> N
    H --> N
    I --> N
    J --> N
    K --> N
    L --> N
```

This lazy instantiation pattern allows `Ciphertext` to hold encrypted values from any cryptosystem while providing a uniform interface through the `Homomorphic` abstract base class.

**Sources:** [algorithms/lightphe/models/Ciphertext.py L34-L57](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L34-L57)

### Value Field Format

The `value` field stores the encrypted data in a format specific to each cryptosystem:

| Cryptosystem | Value Type | Description |
| --- | --- | --- |
| RSA | `int` | Single encrypted integer modulo n |
| ElGamal (regular) | `tuple[int, int]` | Pair (c1, c2) representing (g^k, m*y^k) |
| ElGamal (exponential) | `tuple[int, int]` | Pair (c1, c2) representing (g^k, g^m*y^k) |
| EllipticCurveElGamal | `tuple[Point, Point]` | Pair of elliptic curve points |
| Paillier | `int` | Encrypted value modulo n² |
| Damgård-Jurik | `int` | Encrypted value modulo n^(s+1) |
| Okamoto-Uchiyama | `tuple[int, int]` | Pair (c, r) where c is the ciphertext |
| Benaloh | `int` | Encrypted value modulo n |
| Naccache-Stern | `int` | Encrypted value modulo σ |
| Goldwasser-Micali | `list[int]` | List of encrypted bits |

**Sources:** [algorithms/lightphe/models/Ciphertext.py L22-L32](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L22-L32)

## Operator Overloading

The `Ciphertext` class implements Python operator overloading to enable natural arithmetic operations on encrypted data. Each operator delegates to the underlying cryptosystem's `Homomorphic` interface.

### Addition Operator (__add__)

```mermaid
sequenceDiagram
  participant User
  participant c1
  participant c2
  participant cs

  User->c1: #quot;c1 + c2#quot;
  c1->cs: #quot;Check public key exists#quot;
  cs-->c1: #quot;cs.add(c1.value, c2.value)#quot;
  c1-->User: #quot;result_value#quot;
```

The `__add__` method performs homomorphic addition by:

1. Validating that a public key exists in `self.keys` [algorithms/lightphe/models/Ciphertext.py L73-L74](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L73-L74)
2. Delegating to `self.cs.add()` with both ciphertext values [algorithms/lightphe/models/Ciphertext.py

76](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L76-L76)
3. Wrapping the result in a new `Ciphertext` object [algorithms/lightphe/models/Ciphertext.py L77-L79](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L77-L79)

**Sources:** [algorithms/lightphe/models/Ciphertext.py L65-L79](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L65-L79)

### Multiplication Operators (__mul__, __rmul__)

The multiplication operator supports two modes:

**Ciphertext-Ciphertext Multiplication (Homomorphic):**

```
result = ciphertext1 * ciphertext2  # Encrypted product
```

**Scalar Multiplication (Known Constant):**

```
result = ciphertext * 5  # or 5 * ciphertext
result = ciphertext * 3.14
```

```mermaid
flowchart TD

A["c1 * other"]
B["isinstance(other, Ciphertext)?"]
C["cs.multiply(c1.value, other.value)"]
D["isinstance(other, int)?"]
E["cs.multiply_by_contant(c1.value, other)"]
F["isinstance(other, float)?"]
G["phe_utils.normalize_input(other, modulo)"]
H["cs.multiply_by_contant(c1.value, normalized)"]
I["raise ValueError"]
J["Return new Ciphertext(result)"]

    A --> B
    B --> C
    B --> D
    D --> E
    D --> F
    F --> G
    G --> H
    F --> I
    C --> J
    E --> J
    H --> J
```

The `__mul__` method handles three cases:

* **Ciphertext multiplication**: Delegates to `cs.multiply()` for homomorphic multiplication [algorithms/lightphe/models/Ciphertext.py L94-L96](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L94-L96)
* **Integer scalar**: Directly calls `cs.multiply_by_contant()` [algorithms/lightphe/models/Ciphertext.py L97-L98](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L97-L98)
* **Float scalar**: Normalizes the float to an integer using `phe_utils.normalize_input()`, then performs scalar multiplication [algorithms/lightphe/models/Ciphertext.py L99-L105](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L99-L105)

The `__rmul__` method enables reverse multiplication (e.g., `5 * ciphertext`) by delegating to `__mul__` [algorithms/lightphe/models/Ciphertext.py L114-L122](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L114-L122)

**Sources:** [algorithms/lightphe/models/Ciphertext.py L81-L122](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L81-L122)

### XOR Operator (__xor__)

The XOR operator is used for Goldwasser-Micali's bit-wise homomorphic encryption:

```
result = ciphertext1 ^ ciphertext2  # Encrypted XOR
```

The `__xor__` method:

1. Validates public key existence [algorithms/lightphe/models/Ciphertext.py L132-L133](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L132-L133)
2. Delegates to `cs.xor()` [algorithms/lightphe/models/Ciphertext.py

135](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L135-L135)
3. Returns a new `Ciphertext` wrapping the result [algorithms/lightphe/models/Ciphertext.py L136-L138](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L136-L138)

**Sources:** [algorithms/lightphe/models/Ciphertext.py L124-L138](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L124-L138)

### Key Requirement Validation

All operator overloads validate that a public key exists before performing operations:

```
if self.cs.keys.get("public_key") is None:
    raise ValueError("You must have public key to perform homomorphic <operation>")
```

This check occurs in:

* `__add__` [algorithms/lightphe/models/Ciphertext.py L73-L74](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L73-L74)
* `__mul__` [algorithms/lightphe/models/Ciphertext.py L89-L92](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L89-L92)
* `__xor__` [algorithms/lightphe/models/Ciphertext.py L132-L133](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L132-L133)

This ensures homomorphic operations cannot be performed without the necessary cryptographic keys.

**Sources:** [algorithms/lightphe/models/Ciphertext.py L73-L133](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L73-L133)

## String Representation

The `Ciphertext` class provides string representations for debugging:

```
def __str__(self) -> str:
    return f"Ciphertext({self.value})"

def __repr__(self) -> str:
    return f"Ciphertext({self.value})"
```

Both methods return the same format, displaying the wrapped encrypted value [algorithms/lightphe/models/Ciphertext.py L59-L63](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L59-L63)

 This allows inspecting ciphertext values in interactive environments or logs without exposing sensitive key material.

**Sources:** [algorithms/lightphe/models/Ciphertext.py L59-L63](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L59-L63)

## Relationship to Other Models

```mermaid
flowchart TD

subgraph Entry_Point ["Entry Point"]
end

subgraph Interfaces ["Interfaces"]
end

subgraph Data_Models ["Data Models"]
end

Algorithm["Algorithm(String Constants)"]
Ciphertext["Ciphertext(Single Value Wrapper)"]
EncryptedTensor["EncryptedTensor(Tensor Operations)"]
Homomorphic["Homomorphic(Abstract Base)"]
LightPHE["LightPHE(Facade)"]

    LightPHE --> Algorithm
    LightPHE --> Ciphertext
    LightPHE --> EncryptedTensor
    Ciphertext --> Homomorphic
    Ciphertext --> Algorithm
    EncryptedTensor --> Ciphertext
```

* **`Algorithm`**: Used by `LightPHE` to validate algorithm selection and by `Ciphertext` to instantiate cryptosystems
* **`Ciphertext`**: Returned by `LightPHE.encrypt()` for single values; enables operator overloading on encrypted data
* **`EncryptedTensor`**: Used for lists/vectors/matrices; internally manages multiple `Ciphertext` objects with additional fraction encoding (see [5](/pfsongzw/1213/5-tensor-operations))
* **`Homomorphic`**: Abstract interface implemented by all cryptosystems; accessed through `Ciphertext.cs` (see [3.2](/pfsongzw/1213/3.2-homomorphic-interface))

**Sources:** [algorithms/lightphe/models/Ciphertext.py L1-L139](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py#L1-L139)

 [algorithms/lightphe/models/Algorithm.py L1-L13](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Algorithm.py#L1-L13)