# Core Architecture

> **Relevant source files**
> * [algorithms/lightphe/__init__.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py)
> * [algorithms/lightphe/models/Homomorphic.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py)

## Purpose and Scope

This document explains the architectural patterns and design decisions that structure the LightPHE framework. It covers the facade pattern, plugin architecture, and how the major components interact to provide a unified interface over multiple cryptosystems.

For detailed documentation of specific components, see:

* [LightPHE Facade](/pfsongzw/1213/3.1-lightphe-facade) - the main user-facing class
* [Homomorphic Interface](/pfsongzw/1213/3.2-homomorphic-interface) - the abstract base class all cryptosystems implement
* [Data Models](/pfsongzw/1213/3.3-data-models) - Ciphertext, Algorithm, and supporting data structures
* [Utility Modules](/pfsongzw/1213/3.4-utility-modules) - Logger and phe_utils

For information about individual cryptosystem implementations, see [Cryptosystems](/pfsongzw/1213/4-cryptosystems).

## Architectural Overview

LightPHE employs a layered architecture that separates user-facing functionality from cryptographic implementations. The architecture consists of five distinct layers:

```mermaid
flowchart TD

subgraph Layer_5_Utilities ["Layer 5: Utilities"]
end

subgraph Layer_4_Data_Models ["Layer 4: Data Models"]
end

subgraph Layer_3_Cryptosystem_Implementations ["Layer 3: Cryptosystem Implementations"]
end

subgraph Layer_2_Abstract_Interface ["Layer 2: Abstract Interface"]
end

subgraph Layer_1_User_Interface ["Layer 1: User Interface"]
end

LIGHTPHE["LightPHE Classalgorithms/lightphe/init.py"]
HOMO["Homomorphic ABCmodels/Homomorphic.py"]
RSA["RSAcryptosystems/RSA.py"]
ELGAMAL["ElGamalcryptosystems/ElGamal.py"]
PAILLIER["Pailliercryptosystems/Paillier.py"]
DAMGARD["DamgardJurikcryptosystems/DamgardJurik.py"]
OKAMOTO["OkamotoUchiyamacryptosystems/OkamotoUchiyama.py"]
BENALOH["Benalohcryptosystems/Benaloh.py"]
NACCACHE["NaccacheSterncryptosystems/NaccacheStern.py"]
GOLDWASSER["GoldwasserMicalicryptosystems/GoldwasserMicali.py"]
EC_ELGAMAL["EllipticCurveElGamalcryptosystems/EllipticCurveElGamal.py"]
CIPHER["Ciphertextmodels/Ciphertext.py"]
ALGO["Algorithmmodels/Algorithm.py"]
TENSOR["EncryptedTensormodels/Tensor.py"]
FRACTION["Fractionmodels/Tensor.py"]
LOGGER["Loggercommons/logger.py"]
UTILS["phe_utilscommons/phe_utils.py"]

    LIGHTPHE --> HOMO
    LIGHTPHE --> CIPHER
    LIGHTPHE --> TENSOR
    LIGHTPHE --> ALGO
    LIGHTPHE --> LOGGER
    LIGHTPHE --> UTILS
    RSA --> HOMO
    ELGAMAL --> HOMO
    PAILLIER --> HOMO
    DAMGARD --> HOMO
    OKAMOTO --> HOMO
    BENALOH --> HOMO
    NACCACHE --> HOMO
    GOLDWASSER --> HOMO
    CIPHER --> HOMO
    TENSOR --> FRACTION
```

**Sources:** [algorithms/lightphe/__init__.py L1-L468](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L1-L468)

 [algorithms/lightphe/models/Homomorphic.py L1-L58](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L1-L58)

## Facade Pattern

The `LightPHE` class implements the Facade pattern, providing a simplified interface that hides the complexity of nine different cryptosystem implementations. Users interact only with the `LightPHE` class, which internally delegates operations to the selected cryptosystem.

### LightPHE Initialization and Delegation

```

```

The `__build_cryptosystem` method serves as a factory that instantiates the appropriate cryptosystem based on the `algorithm_name` parameter:

| Algorithm Name | Class Instantiated | Lines |
| --- | --- | --- |
| `Algorithm.RSA` | `RSA` | [algorithms/lightphe/__init__.py L134-L135](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L134-L135) |
| `Algorithm.ElGamal` | `ElGamal` | [algorithms/lightphe/__init__.py L136-L137](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L136-L137) |
| `Algorithm.ExponentialElGamal` | `ElGamal(exponential=True)` | [algorithms/lightphe/__init__.py L138-L139](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L138-L139) |
| `Algorithm.EllipticCurveElGamal` | `EllipticCurveElGamal` | [algorithms/lightphe/__init__.py L140-L143](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L140-L143) |
| `Algorithm.Paillier` | `Paillier` | [algorithms/lightphe/__init__.py L144-L145](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L144-L145) |
| `Algorithm.DamgardJurik` | `DamgardJurik` | [algorithms/lightphe/__init__.py L146-L147](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L146-L147) |
| `Algorithm.OkamotoUchiyama` | `OkamotoUchiyama` | [algorithms/lightphe/__init__.py L148-L149](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L148-L149) |
| `Algorithm.Benaloh` | `Benaloh` | [algorithms/lightphe/__init__.py L150-L151](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L150-L151) |
| `Algorithm.NaccacheStern` | `NaccacheStern` | [algorithms/lightphe/__init__.py L152-L153](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L152-L153) |
| `Algorithm.GoldwasserMicali` | `GoldwasserMicali` | [algorithms/lightphe/__init__.py L154-L155](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L154-L155) |

**Sources:** [algorithms/lightphe/__init__.py L44-L158](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L44-L158)

### Operation Delegation

All encryption, decryption, and homomorphic operations are delegated from `LightPHE` to the underlying cryptosystem:

```mermaid
flowchart TD

subgraph Cryptosystem_selfcs ["Cryptosystem (self.cs)"]
end

subgraph LightPHE_Methods ["LightPHE Methods"]
end

subgraph User_Operations ["User Operations"]
end

USER_ENC["user callslightphe.encrypt()"]
USER_DEC["user callslightphe.decrypt()"]
USER_REGEN["user callslightphe.regenerate_ciphertext()"]
ENCRYPT["encrypt()init.py:160-194"]
DECRYPT["decrypt()init.py:196-216"]
CS_ENC["self.cs.encrypt()"]
CS_DEC["self.cs.decrypt()"]
CS_REENC["self.cs.reencrypt()"]
```

The `LightPHE` class stores a reference to the cryptosystem instance in `self.cs` ([algorithms/lightphe/__init__.py L87-L93](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L87-L93)

), which is used for all cryptographic operations. This delegation ensures that the user never needs to interact directly with cryptosystem implementations.

**Sources:** [algorithms/lightphe/__init__.py L160-L315](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L160-L315)

## Plugin Architecture

The plugin architecture enables adding new cryptosystems without modifying existing code. All cryptosystems implement the `Homomorphic` abstract base class, ensuring interface consistency.

### Homomorphic Interface Contract

```mermaid
classDiagram
    class Homomorphic {
        «abstract»
        +dict keys
        +int plaintext_modulo
        +int ciphertext_modulo
        +generate_keys(key_size, s) : dict
        +generate_random_key() : int
        +encrypt(plaintext, random_key) : Union[int, tuple, list]
        +decrypt(ciphertext) : int
        +add(ciphertext1, ciphertext2) : Union[int, tuple, list]
        +multiply(ciphertext1, ciphertext2) : Union[int, tuple]
        +xor(ciphertext1, ciphertext2) : list
        +multiply_by_contant(ciphertext, constant) : int
        +reencrypt(ciphertext) : Union[int, tuple, list]
        +get_algorithm_name() : str
    }
    class RSA {
        +multiply(c1, c2)
    }
    class Paillier {
        +add(c1, c2)
        +multiply_by_contant(c, k)
        +reencrypt(c)
    }
    class GoldwasserMicali {
        +xor(c1, c2)
    }
    class ElGamal {
        +multiply(c1, c2)
        +add(c1, c2) : exponential mode
    }
    class DamgardJurik {
    }
    class OkamotoUchiyama {
    }
    class Benaloh {
    }
    class NaccacheStern {
    }
    class EllipticCurveElGamal {
    }
    Homomorphic -- RSA
    Homomorphic -- Paillier
    Homomorphic -- GoldwasserMicali
    Homomorphic -- ElGamal
    Homomorphic -- DamgardJurik
    Homomorphic -- OkamotoUchiyama
    Homomorphic -- Benaloh
    Homomorphic -- NaccacheStern
    Homomorphic -- EllipticCurveElGamal
```

The `Homomorphic` abstract base class defines:

1. **Required Attributes** ([algorithms/lightphe/models/Homomorphic.py L12-L14](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L12-L14)

):

* `keys`: Dictionary containing public/private keys
* `plaintext_modulo`: Maximum plaintext value
* `ciphertext_modulo`: Modulus for ciphertext operations
2. **Abstract Methods** (must be implemented by all cryptosystems):

* `generate_keys(key_size, s)`: Generate key pairs [algorithms/lightphe/models/Homomorphic.py L17-L18](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L17-L18)
* `generate_random_key()`: Generate randomness for encryption [algorithms/lightphe/models/Homomorphic.py L21-L22](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L21-L22)
* `encrypt(plaintext, random_key)`: Encrypt plaintext [algorithms/lightphe/models/Homomorphic.py L24-L28](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L24-L28)
* `decrypt(ciphertext)`: Decrypt ciphertext [algorithms/lightphe/models/Homomorphic.py L31-L32](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L31-L32)
3. **Optional Methods** (default implementations raise `ValueError`):

* `add(ciphertext1, ciphertext2)`: Homomorphic addition [algorithms/lightphe/models/Homomorphic.py L34-L37](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L34-L37)
* `multiply(ciphertext1, ciphertext2)`: Homomorphic multiplication [algorithms/lightphe/models/Homomorphic.py L39-L42](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L39-L42)
* `xor(ciphertext1, ciphertext2)`: Homomorphic XOR [algorithms/lightphe/models/Homomorphic.py L44-L45](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L44-L45)
* `multiply_by_contant(ciphertext, constant)`: Scalar multiplication [algorithms/lightphe/models/Homomorphic.py L47-L48](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L47-L48)
* `reencrypt(ciphertext)`: Re-randomization [algorithms/lightphe/models/Homomorphic.py L50-L51](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L50-L51)

This design allows cryptosystems to implement only the operations they support. For example, RSA implements `multiply()` for multiplicative homomorphism, while Paillier implements `add()` and `multiply_by_contant()` for additive homomorphism.

**Sources:** [algorithms/lightphe/models/Homomorphic.py L1-L58](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L1-L58)

### Adding New Cryptosystems

To add a new cryptosystem to LightPHE:

1. Create a new class in `algorithms/lightphe/cryptosystems/` that inherits from `Homomorphic`
2. Implement all abstract methods
3. Implement optional methods for supported homomorphic operations
4. Add the algorithm name to `Algorithm` enum in [algorithms/lightphe/models/Algorithm.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Algorithm.py)
5. Import the class in [algorithms/lightphe/__init__.py L26-L34](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L26-L34)
6. Add a conditional branch in `__build_cryptosystem()` [algorithms/lightphe/__init__.py L134-L156](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L134-L156)

This plugin architecture requires minimal changes to existing code when adding new cryptosystems.

**Sources:** [algorithms/lightphe/__init__.py L26-L34](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L26-L34)

 [algorithms/lightphe/__init__.py L95-L158](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L95-L158)

 [algorithms/lightphe/models/Homomorphic.py L1-L58](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L1-L58)

## Factory Pattern

The `__build_cryptosystem` method implements the Factory pattern, encapsulating cryptosystem instantiation logic:

```mermaid
flowchart TD

START["__build_cryptosystem calledwith algorithm_name"]
CHECK_RSA["algorithm_name ==Algorithm.RSA?"]
CHECK_ELGAMAL["algorithm_name ==Algorithm.ElGamal?"]
CHECK_EXP_ELGAMAL["algorithm_name ==Algorithm.ExponentialElGamal?"]
CHECK_EC_ELGAMAL["algorithm_name ==Algorithm.EllipticCurveElGamal?"]
CHECK_PAILLIER["algorithm_name ==Algorithm.Paillier?"]
CHECK_DAMGARD["algorithm_name ==Algorithm.DamgardJurik?"]
CHECK_OKAMOTO["algorithm_name ==Algorithm.OkamotoUchiyama?"]
CHECK_BENALOH["algorithm_name ==Algorithm.Benaloh?"]
CHECK_NACCACHE["algorithm_name ==Algorithm.NaccacheStern?"]
CHECK_GOLDWASSER["algorithm_name ==Algorithm.GoldwasserMicali?"]
CREATE_RSA["cs = RSA(keys, key_size)"]
CREATE_ELGAMAL["cs = ElGamal(keys, key_size)"]
CREATE_EXP_ELGAMAL["cs = ElGamal(keys, key_size,exponential=True)"]
CREATE_EC_ELGAMAL["cs = EllipticCurveElGamal(keys,key_size, form, curve)"]
CREATE_PAILLIER["cs = Paillier(keys, key_size)"]
CREATE_DAMGARD["cs = DamgardJurik(keys, key_size)"]
CREATE_OKAMOTO["cs = OkamotoUchiyama(keys, key_size)"]
CREATE_BENALOH["cs = Benaloh(keys, key_size)"]
CREATE_NACCACHE["cs = NaccacheStern(keys, key_size)"]
CREATE_GOLDWASSER["cs = GoldwasserMicali(keys, key_size)"]
ERROR["raise ValueError:unimplemented algorithm"]
RETURN["return cs"]
```

The factory method handles:

* **Algorithm selection** based on string identifiers from the `Algorithm` enum
* **Conditional instantiation** with different parameters (e.g., `exponential=True` for Exponential ElGamal)
* **Key restoration** when `keys` parameter is provided (skips key generation)
* **Error handling** for unrecognized algorithm names [algorithms/lightphe/__init__.py L156-L157](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L156-L157)

**Sources:** [algorithms/lightphe/__init__.py L95-L158](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L95-L158)

## Wrapper Pattern

The `Ciphertext` class wraps raw ciphertext values with metadata required for homomorphic operations:

```mermaid
flowchart TD

subgraph Benefits ["Benefits"]
end

subgraph Ciphertext_Wrapper ["Ciphertext Wrapper"]
end

subgraph Raw_Ciphertext_Values ["Raw Ciphertext Values"]
end

RAW_INT["int(e.g., RSA, Paillier)"]
RAW_TUPLE["tuple(e.g., ElGamal)"]
RAW_LIST["list(e.g., Goldwasser-Micali,EllipticCurve-ElGamal)"]
WRAPPER["Ciphertext Object"]
VALUE["value: Union[int, tuple, list]"]
ALGO["algorithm_name: str"]
KEYS["keys: dict (public keys)"]
FORM["form: Optional[str]"]
CURVE["curve: Optional[str]"]
BENEFIT1["Enables homomorphic operationswithout user managing keys"]
BENEFIT2["Maintains algorithm contextfor heterogeneous operations"]
BENEFIT3["Supports operator overloading(add, mul, xor)"]

    WRAPPER --> VALUE
    WRAPPER --> ALGO
    WRAPPER --> KEYS
    WRAPPER --> FORM
    WRAPPER --> CURVE
    WRAPPER --> BENEFIT1
    WRAPPER --> BENEFIT2
    WRAPPER --> BENEFIT3
```

When `LightPHE.encrypt()` is called, it wraps the raw ciphertext in a `Ciphertext` object:

```
# From algorithms/lightphe/__init__.py:188-194
return Ciphertext(
    algorithm_name=self.algorithm_name,
    keys=public_keys,
    value=ciphertext,
    form=self.form,
    curve=self.curve,
)
```

This wrapper enables:

1. **Homomorphic operations** without passing keys explicitly (see [Data Models](/pfsongzw/1213/3.3-data-models))
2. **Algorithm verification** to prevent operations between incompatible ciphertexts
3. **Operator overloading** for intuitive syntax like `c1 + c2` or `c1 * c2`

**Sources:** [algorithms/lightphe/__init__.py L178-L194](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L178-L194)

## Component Organization

The LightPHE codebase is organized into distinct modules with clear responsibilities:

```mermaid
flowchart TD

subgraph algorithmslightphe ["algorithms/lightphe/"]
end

subgraph commons ["commons/"]
end

subgraph cryptosystems ["cryptosystems/"]
end

subgraph models ["models/"]
end

LOGGER["logger.pyLogging utilities"]
INIT["init.pyLightPHE classMain facade"]
HOMO["Homomorphic.pyAbstract base class"]
CIPHER["Ciphertext.pyWrapper for encrypted values"]
ALGO["Algorithm.pyEnum of algorithm names"]
TENSOR["Tensor.pyFraction, EncryptedTensor"]
UTILS["phe_utils.pyInput normalization,float handling"]
CRYPTO["9 cryptosystemimplementations"]

    INIT --> HOMO
    INIT --> CIPHER
    INIT --> ALGO
    INIT --> TENSOR
    INIT --> LOGGER
    INIT --> UTILS
    INIT --> CRYPTO
    CRYPTO --> HOMO
```

| Directory | Purpose | Key Files |
| --- | --- | --- |
| `algorithms/lightphe/` | Root package | `__init__.py` (LightPHE facade) |
| `models/` | Core abstractions and data structures | `Homomorphic.py`, `Ciphertext.py`, `Algorithm.py`, `Tensor.py` |
| `cryptosystems/` | Cryptosystem implementations | `RSA.py`, `Paillier.py`, `ElGamal.py`, etc. (9 files) |
| `commons/` | Shared utilities | `logger.py`, `phe_utils.py` |

**Sources:** [algorithms/lightphe/__init__.py L1-L468](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L1-L468)

## Key Design Decisions

### Separation of Concerns

The architecture enforces clear separation between:

1. **User Interface** (`LightPHE` class): Handles parameter validation, key management, tensor encryption/decryption
2. **Cryptographic Logic** (cryptosystem implementations): Pure cryptographic operations
3. **Data Structures** (`Ciphertext`, `EncryptedTensor`): Metadata and operation support
4. **Utilities** (`phe_utils`, `Logger`): Cross-cutting concerns

This separation enables:

* Testing cryptosystems independently of the facade
* Reusing utilities across all cryptosystems
* Modifying the user interface without changing cryptographic code

### Interface-Based Design

The `Homomorphic` abstract base class establishes a contract that all cryptosystems must fulfill. This interface-based design provides:

1. **Type Safety**: The `LightPHE.cs` attribute is typed as `Homomorphic` [algorithms/lightphe/__init__.py

87](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L87-L87)

 ensuring it supports required operations
2. **Polymorphism**: `LightPHE` can delegate to any cryptosystem without knowing its concrete type
3. **Extensibility**: New cryptosystems can be added without modifying existing code
4. **Runtime Behavior**: Optional methods raise `ValueError` by default [algorithms/lightphe/models/Homomorphic.py L34-L51](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L34-L51)

 allowing cryptosystems to explicitly opt into operations

### Facade Over Complexity

The facade pattern reduces the learning curve by:

1. **Unified API**: Single `LightPHE` class instead of nine cryptosystem classes
2. **Consistent Parameters**: All cryptosystems accept `keys` and `key_size` parameters
3. **Automatic Key Management**: Keys are stored in the `LightPHE` instance and passed automatically to operations
4. **Wrapped Returns**: Raw ciphertexts are wrapped in `Ciphertext` objects for easier manipulation

This design choice prioritizes ease of use for common cases while still allowing advanced users to access cryptosystem implementations directly if needed.

### Import Organization

Dependencies are carefully organized [algorithms/lightphe/__init__.py L1-L34](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L1-L34)

:

1. **Built-in dependencies** (lines 1-8): Standard library modules
2. **3rd party dependencies** (lines 10-15): External packages like `tqdm`, `lightecc`
3. **Project dependencies** (lines 17-23): Models and utilities
4. **Cryptosystems** (lines 26-34): All nine implementations

This organization:

* Makes dependency boundaries explicit
* Enables tree-shaking and lazy loading in future optimizations
* Clarifies which modules can be imported independently

**Sources:** [algorithms/lightphe/__init__.py L1-L468](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L1-L468)

 [algorithms/lightphe/models/Homomorphic.py L1-L58](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L1-L58)