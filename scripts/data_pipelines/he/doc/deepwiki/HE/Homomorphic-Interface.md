# Homomorphic Interface

> **Relevant source files**
> * [algorithms/lightphe/cryptosystems/__init__.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/__init__.py)
> * [algorithms/lightphe/models/Homomorphic.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py)

## Purpose and Scope

This document describes the `Homomorphic` abstract base class, which defines the contract that all cryptosystem implementations in LightPHE must follow. This interface enables polymorphism and allows the LightPHE facade to operate on any cryptosystem through a unified API.

For information about how this interface is used by the LightPHE facade, see [LightPHE Facade](/pfsongzw/1213/3.1-lightphe-facade). For details on specific cryptosystem implementations, see [Cryptosystems](/pfsongzw/1213/4-cryptosystems).

**Sources:** [algorithms/lightphe/models/Homomorphic.py L1-L58](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L1-L58)

---

## Abstract Base Class Structure

The `Homomorphic` class is defined as an abstract base class using Python's `ABC` (Abstract Base Class) module. It serves as a template that all cryptosystem implementations must follow.

### Class Hierarchy

```mermaid
classDiagram
    class Homomorphic {
        «abstract»
        +dict keys
        +int plaintext_modulo
        +int ciphertext_modulo
        +generate_keys(key_size, s) : dict
        +generate_random_key() : int
        +encrypt(plaintext, random_key) : int|tuple|list
        +decrypt(ciphertext) : int
        +add(ciphertext1, ciphertext2) : int|tuple|list
        +multiply(ciphertext1, ciphertext2) : int|tuple
        +xor(ciphertext1, ciphertext2) : list
        +multiply_by_contant(ciphertext, constant) : int
        +reencrypt(ciphertext) : int|tuple|list
        +get_algorithm_name() : str
    }
    class RSA {
        +generate_keys()
        +encrypt()
        +decrypt()
        +multiply()
    }
    class Paillier {
        +generate_keys()
        +encrypt()
        +decrypt()
        +add()
        +multiply_by_contant()
        +reencrypt()
    }
    class GoldwasserMicali {
        +generate_keys()
        +encrypt()
        +decrypt()
        +xor()
    }
    class ElGamal {
        +generate_keys()
        +encrypt()
        +decrypt()
        +multiply()
        +add()
    }
    Homomorphic -- RSA : implements
    Homomorphic -- Paillier : implements
    Homomorphic -- GoldwasserMicali : implements
    Homomorphic -- ElGamal : implements
```

**Sources:** [algorithms/lightphe/models/Homomorphic.py L11-L58](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L11-L58)

---

## Required Attributes

All cryptosystem implementations must define three instance attributes:

| Attribute | Type | Purpose |
| --- | --- | --- |
| `keys` | `dict` | Stores public and private key components |
| `plaintext_modulo` | `int` | Maximum value for plaintext integers before modulo operation |
| `ciphertext_modulo` | `int` | Modulus defining the ciphertext space |

These attributes are declared at the class level [algorithms/lightphe/models/Homomorphic.py L12-L14](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L12-L14)

 but must be initialized by each implementation's `__init__` method and `generate_keys` method.

**Sources:** [algorithms/lightphe/models/Homomorphic.py L12-L14](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L12-L14)

---

## Abstract Methods

The interface defines four abstract methods that **must** be implemented by all cryptosystems. Failure to implement any of these will prevent instantiation.

### Method Signatures

```mermaid
flowchart TD

subgraph Purpose ["Purpose"]
end

subgraph Required_Abstract_Methods ["Required Abstract Methods"]
end

GK["generate_keys(key_size: int, s: Optional[int])→ dict"]
GRK["generate_random_key()→ int"]
ENC["encrypt(plaintext: int, random_key: Optional)→ int | tuple | list"]
DEC["decrypt(ciphertext: int | tuple | list)→ int"]
GK_P["Creates public/private key pairReturns dict with key components"]
GRK_P["Generates randomness for encryptionEnsures semantic security"]
ENC_P["Encrypts integer plaintextReturns algorithm-specific ciphertext"]
DEC_P["Decrypts ciphertext to plaintextReturns integer"]

    GK --> GK
    GRK --> GRK
    ENC --> ENC
    DEC --> DEC
```

**Sources:** [algorithms/lightphe/models/Homomorphic.py L16-L32](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L16-L32)

### generate_keys

```
@abstractmethod
def generate_keys(self, key_size: int, s: Optional[int] = None) -> dict:
    pass
```

**Purpose:** Generates a public/private key pair for the cryptosystem.

**Parameters:**

* `key_size` (int): Bit length for key generation, typically 1024, 2048, or 4096
* `s` (Optional[int]): Additional parameter for certain algorithms (e.g., Damgård-Jurik uses this for expansion factor)

**Returns:** Dictionary containing key components. Structure varies by algorithm but typically includes:

* Public key components
* Private key components
* Modulus values

**Sources:** [algorithms/lightphe/models/Homomorphic.py L16-L18](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L16-L18)

---

### generate_random_key

```
@abstractmethod
def generate_random_key(self) -> int:
    pass
```

**Purpose:** Generates a random value used during encryption to ensure semantic security. This randomness means the same plaintext encrypts to different ciphertexts.

**Returns:** Random integer appropriate for the cryptosystem's encryption algorithm.

**Sources:** [algorithms/lightphe/models/Homomorphic.py L20-L22](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L20-L22)

---

### encrypt

```
@abstractmethod
def encrypt(
    self, plaintext: int, random_key: Union[Optional[int], Optional[list]] = None
) -> Union[int, tuple, list]:
    pass
```

**Purpose:** Encrypts an integer plaintext value.

**Parameters:**

* `plaintext` (int): Integer value to encrypt (must be within `plaintext_modulo`)
* `random_key` (Optional[int | list]): Pre-generated randomness. If `None`, the method calls `generate_random_key()` internally

**Returns:** Ciphertext representation, which varies by algorithm:

* `int`: Single integer ciphertext (e.g., RSA, Paillier)
* `tuple`: Multi-component ciphertext (e.g., ElGamal returns `(c1, c2)`)
* `list`: Bit-wise ciphertext (e.g., Goldwasser-Micali encrypts each bit separately)

**Sources:** [algorithms/lightphe/models/Homomorphic.py L24-L28](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L24-L28)

---

### decrypt

```
@abstractmethod
def decrypt(self, ciphertext: Union[int, tuple, list]) -> int:
    pass
```

**Purpose:** Decrypts a ciphertext back to its integer plaintext value.

**Parameters:**

* `ciphertext` (int | tuple | list): Encrypted value in the format returned by `encrypt()`

**Returns:** Integer plaintext value.

**Sources:** [algorithms/lightphe/models/Homomorphic.py L30-L32](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L30-L32)

---

## Optional Homomorphic Operations

The interface provides five optional methods for homomorphic operations. These have **default implementations that raise `ValueError`**, signaling that the operation is not supported. Cryptosystems override these methods based on their specific homomorphic properties.

### Operations by Homomorphic Property

```mermaid
flowchart TD

subgraph XOR_Systems ["XOR Systems"]
end

subgraph Multiplicative_Systems ["Multiplicative Systems"]
end

subgraph Additive_Systems ["Additive Systems"]
end

subgraph Homomorphic_Operations ["Homomorphic Operations"]
end

ADD["add(c1, c2)Additive Homomorphism"]
MUL["multiply(c1, c2)Multiplicative Homomorphism"]
XOR_OP["xor(c1, c2)XOR Homomorphism"]
SCALAR["multiply_by_contant(c, k)Scalar Multiplication"]
REENC["reencrypt(c)Re-encryption"]
PAILLIER["Paillier"]
DAMGARD["Damgård-Jurik"]
OKAMOTO["Okamoto-Uchiyama"]
BENALOH["Benaloh"]
NACCACHE["Naccache-Stern"]
EXP_ELGAMAL["Exponential ElGamal"]
EC_ELGAMAL["EC ElGamal"]
RSA_SYS["RSA"]
REG_ELGAMAL["Regular ElGamal"]
GM["Goldwasser-Micali"]

    ADD --> PAILLIER
    ADD --> DAMGARD
    ADD --> OKAMOTO
    ADD --> BENALOH
    ADD --> NACCACHE
    SCALAR --> PAILLIER
    SCALAR --> DAMGARD
    SCALAR --> OKAMOTO
    SCALAR --> BENALOH
    SCALAR --> NACCACHE
    REENC --> PAILLIER
    REENC --> OKAMOTO
```

**Sources:** [algorithms/lightphe/models/Homomorphic.py L34-L52](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L34-L52)

---

### add

```
def add(
    self, ciphertext1: Union[int, tuple, list], ciphertext2: Union[int, tuple, list]
) -> Union[int, tuple, list]:
    raise ValueError(f"{self.get_algorithm_name()} is not homomorphic with respect to the addition")
```

**Purpose:** Performs homomorphic addition: `decrypt(add(E(a), E(b))) = a + b`

**Default Behavior:** Raises `ValueError` indicating the algorithm doesn't support addition.

**Overridden By:** Additive homomorphic systems (Paillier, Damgård-Jurik, Okamoto-Uchiyama, Benaloh, Naccache-Stern, Exponential ElGamal, EC ElGamal)

**Sources:** [algorithms/lightphe/models/Homomorphic.py L34-L37](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L34-L37)

---

### multiply

```
def multiply(
    self, ciphertext1: Union[int, tuple, list], ciphertext2: Union[int, tuple, list]
) -> Union[int, tuple]:
    raise ValueError(f"{self.get_algorithm_name()} is not homomorphic with respect to the multiplication")
```

**Purpose:** Performs homomorphic multiplication: `decrypt(multiply(E(a), E(b))) = a × b`

**Default Behavior:** Raises `ValueError` indicating the algorithm doesn't support multiplication.

**Overridden By:** Multiplicative homomorphic systems (RSA, Regular ElGamal)

**Sources:** [algorithms/lightphe/models/Homomorphic.py L39-L42](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L39-L42)

---

### xor

```
def xor(self, ciphertext1: list, ciphertext2: list) -> list:
    raise ValueError(f"{self.get_algorithm_name()} is not homomorphic with respect to the exclusive or")
```

**Purpose:** Performs homomorphic XOR: `decrypt(xor(E(a), E(b))) = a ⊕ b`

**Default Behavior:** Raises `ValueError` indicating the algorithm doesn't support XOR.

**Overridden By:** XOR homomorphic systems (Goldwasser-Micali)

**Note:** Ciphertexts are lists because Goldwasser-Micali encrypts each bit separately.

**Sources:** [algorithms/lightphe/models/Homomorphic.py L44-L45](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L44-L45)

---

### multiply_by_contant

```
def multiply_by_contant(self, ciphertext: Union[int, tuple, list], constant: int) -> int:
    raise ValueError(f"{self.get_algorithm_name()} is not supporting multiplying ciphertext by a known constant")
```

**Purpose:** Performs scalar multiplication: `decrypt(multiply_by_contant(E(a), k)) = a × k` where `k` is a known plaintext constant.

**Default Behavior:** Raises `ValueError` indicating the algorithm doesn't support scalar multiplication.

**Overridden By:** Most additive homomorphic systems (Paillier, Damgård-Jurik, Okamoto-Uchiyama, Benaloh, Naccache-Stern)

**Implementation Note:** This operation is more efficient than homomorphic multiplication because one operand is plaintext. For additive systems, it's typically implemented as: `E(a)^k mod n²`

**Note:** The method name contains a typo ("contant" instead of "constant") in the actual codebase [algorithms/lightphe/models/Homomorphic.py

47](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L47-L47)

**Sources:** [algorithms/lightphe/models/Homomorphic.py L47-L48](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L47-L48)

---

### reencrypt

```
def reencrypt(self, ciphertext: Union[int, tuple, list]) -> Union[int, tuple, list]:
    raise ValueError(f"{self.get_algorithm_name()} does not support re-encryption")
```

**Purpose:** Re-encrypts a ciphertext with fresh randomness without decrypting it first. This operation satisfies: `decrypt(reencrypt(E(a))) = a` but `reencrypt(E(a)) ≠ E(a)` (different ciphertext).

**Default Behavior:** Raises `ValueError` indicating the algorithm doesn't support re-encryption.

**Overridden By:** Systems with semantic security support (Paillier, Okamoto-Uchiyama, Exponential ElGamal)

**Use Case:** Maintains semantic security by ensuring ciphertexts change appearance even when the underlying plaintext remains the same. See [Re-encryption and Semantic Security](/pfsongzw/1213/7.3-re-encryption-and-semantic-security) for more details.

**Sources:** [algorithms/lightphe/models/Homomorphic.py L50-L51](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L50-L51)

---

## Utility Method

### get_algorithm_name

```
def get_algorithm_name(self) -> str:
    class_name = self.__class__.__name__
    algorithm_name = getattr(Algorithm, class_name, None)
    assert isinstance(algorithm_name, str), f"Algorithm name for {class_name} is not defined"
    return algorithm_name
```

**Purpose:** Returns the human-readable algorithm name string associated with the implementation class.

**Implementation:** Uses reflection to:

1. Get the class name (e.g., `"Paillier"`)
2. Look up the corresponding attribute in the `Algorithm` enum
3. Assert that a valid string is found
4. Return the algorithm name

**Returns:** String algorithm name (e.g., `"Paillier"`, `"RSA"`, `"ElGamal"`)

**Usage:** Primarily used in error messages to provide context about which algorithm is being used.

**Sources:** [algorithms/lightphe/models/Homomorphic.py L53-L57](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L53-L57)

---

## Type Signatures and Data Flow

The interface uses flexible type signatures to accommodate different cryptosystem designs:

```mermaid
flowchart TD

subgraph Output_Types ["Output Types"]
end

subgraph Homomorphic_Class ["Homomorphic Class"]
end

subgraph Input_Types ["Input Types"]
end

PT["plaintext: int"]
RK["random_key: int | list | None"]
CT_IN["ciphertext: int | tuple | list"]
ENC_M["encrypt()"]
DEC_M["decrypt()"]
ADD_M["add()"]
MUL_M["multiply()"]
CT_OUT["ciphertext: int | tuple | list"]
PT_OUT["plaintext: int"]
CT_RESULT["result: int | tuple | list"]
```

### Ciphertext Type Variations

| Cryptosystem | Ciphertext Type | Example |
| --- | --- | --- |
| RSA | `int` | `12345678` |
| Paillier | `int` | `98765432` |
| ElGamal | `tuple` | `(c1, c2)` where both are integers |
| Exponential ElGamal | `tuple` | `(c1, c2)` |
| EC ElGamal | `tuple` | `(Point, Point)` as tuple |
| Goldwasser-Micali | `list` | `[c0, c1, c2, ...]` where each `ci` is a bit encryption |

**Sources:** [algorithms/lightphe/models/Homomorphic.py L25-L27](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L25-L27)

 [algorithms/lightphe/models/Homomorphic.py

31](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L31-L31)

---

## Implementation Pattern

Cryptosystem implementations follow this pattern:

1. **Inherit from `Homomorphic`:**

```
class MyCryptosystem(Homomorphic):
```
2. **Implement required abstract methods:**

* `generate_keys()`
* `generate_random_key()`
* `encrypt()`
* `decrypt()`
3. **Override optional methods based on homomorphic properties:**

* Additive systems: override `add()` and typically `multiply_by_contant()`
* Multiplicative systems: override `multiply()`
* XOR systems: override `xor()`
* Systems with semantic security: override `reencrypt()`
4. **Initialize required attributes in `__init__`:**

* `self.keys = self.generate_keys(key_size)`
* `self.plaintext_modulo = ...`
* `self.ciphertext_modulo = ...`

**Sources:** [algorithms/lightphe/models/Homomorphic.py L11-L58](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L11-L58)

---

## Error Handling

The interface uses a **fail-fast approach** for unsupported operations. When a cryptosystem doesn't implement an optional method, calling it raises a descriptive `ValueError`:

```
raise ValueError(f"{self.get_algorithm_name()} is not homomorphic with respect to the addition")
```

This design:

* **Prevents silent failures:** Operations that don't make sense for an algorithm fail immediately
* **Provides clear feedback:** Error messages indicate which algorithm and which operation failed
* **Enables interface discovery:** Users can determine supported operations through exception handling or documentation

**Sources:** [algorithms/lightphe/models/Homomorphic.py

37](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L37-L37)

 [algorithms/lightphe/models/Homomorphic.py

42](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L42-L42)

 [algorithms/lightphe/models/Homomorphic.py

45](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L45-L45)

---

## Relationship to Algorithm Enum

The `Homomorphic` interface works in conjunction with the `Algorithm` enum to provide algorithm identification:

```mermaid
flowchart TD

subgraph Name_Resolution ["Name Resolution"]
end

subgraph Homomorphic_Implementations ["Homomorphic Implementations"]
end

subgraph Algorithm_Enum ["Algorithm Enum"]
end

ALGO_ENUM["Algorithm"]
RSA_ATTR["RSA = 'RSA'"]
PAIL_ATTR["Paillier = 'Paillier'"]
OTHERS["...other algorithms"]
RSA_CLASS["class RSA(Homomorphic)"]
PAIL_CLASS["class Paillier(Homomorphic)"]
GET_NAME["get_algorithm_name()"]
```

The `get_algorithm_name()` method uses the class name to retrieve the corresponding string from the `Algorithm` enum. This ensures consistency between class names and algorithm identifiers throughout the codebase.

For more details on the `Algorithm` enum, see [Data Models](/pfsongzw/1213/3.3-data-models).

**Sources:** [algorithms/lightphe/models/Homomorphic.py L53-L57](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L53-L57)