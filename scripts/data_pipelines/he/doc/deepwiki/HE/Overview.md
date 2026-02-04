# Overview

> **Relevant source files**
> * [README.md](https://github.com/pfsongzw/1213/blob/c60864e0/README.md)
> * [algorithms/lightphe/__init__.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py)
> * [algorithms/lightphe/models/Algorithm.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Algorithm.py)
> * [algorithms/lightphe/models/Homomorphic.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py)

This document provides an overview of the LightPHE repository, a Python framework that implements multiple partially homomorphic encryption (PHE) schemes with a unified interface. LightPHE allows users to encrypt data, perform operations on encrypted values, and switch between different cryptographic algorithms with minimal code changes.

For practical usage examples, see [Getting Started](/pfsongzw/1213/2-getting-started). For detailed architectural patterns, see [Core Architecture](/pfsongzw/1213/3-core-architecture). For information about individual cryptosystems and their properties, see [Cryptosystems](/pfsongzw/1213/4-cryptosystems).

## What is Homomorphic Encryption?

Homomorphic encryption enables computations on encrypted data without requiring decryption. The repository implements **partially homomorphic encryption (PHE)** schemes, which support specific operations:

* **Additive homomorphism**: `E(m1) ⊕ E(m2) = E(m1 + m2)`
* **Multiplicative homomorphism**: `E(m1) ⊗ E(m2) = E(m1 × m2)`
* **XOR homomorphism**: `E(m1) ⊗ E(m2) = E(m1 ⊕ m2)`

Where `E()` represents encryption and operations on ciphertexts correspond to operations on plaintexts.

## Repository Purpose

LightPHE provides:

1. **Unified API**: Single interface (`LightPHE` class) for 9 different cryptographic algorithms
2. **Algorithm flexibility**: Select cryptosystems by name at runtime
3. **Tensor operations**: Support for encrypted vectors and matrices with homomorphic operations
4. **Float handling**: Precision-controlled encryption of floating-point numbers
5. **Key management**: Export and import functionality for cryptographic keys

**Sources**: [algorithms/lightphe/__init__.py L44-L93](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L44-L93)

## Repository Structure

```mermaid
flowchart TD

subgraph Repository_Root_1213 ["Repository Root: 1213"]
end

subgraph Standalone_Paillier ["Standalone Paillier"]
end

subgraph LightPHE_Framework ["LightPHE Framework"]
end

subgraph commons ["commons/"]
end

subgraph cryptosystems ["cryptosystems/"]
end

subgraph models ["models/"]
end

PAILLIER_CLI["algorithms/paillier/command_line.pyCLI tools"]
UTILS["phe_utils.pyNormalization functions"]
INIT["algorithms/lightphe/init.pyLightPHE class"]
HOMO["Homomorphic.pyAbstract base class"]
CIPHER["Ciphertext.pyEncrypted value wrapper"]
TENSOR["Tensor.pyEncryptedTensor, Fraction"]
ALGO["Algorithm.pyAlgorithm enum"]
CS_RSA["RSA.py"]
CS_ELGAMAL["ElGamal.py"]
CS_PAILLIER["Paillier.py"]
CS_DAMGARD["DamgardJurik.py"]
CS_OKAMOTO["OkamotoUchiyama.py"]
CS_BENALOH["Benaloh.py"]
CS_NACCACHE["NaccacheStern.py"]
CS_GOLDWASSER["GoldwasserMicali.py"]
CS_EC["EllipticCurveElGamal.py"]
LOGGER["logger.pyDebug logging"]

    INIT --> HOMO
    INIT --> CIPHER
    INIT --> TENSOR
    INIT --> ALGO
    INIT --> UTILS
```

**Module Organization**:

The repository contains two main sections:

1. **LightPHE framework** (`algorithms/lightphe/`): Unified encryption framework
2. **Standalone Paillier** (`algorithms/paillier/`): Command-line tools with JWK key format

The LightPHE framework is organized into:

* **models/**: Core abstractions and data structures
* **cryptosystems/**: 9 cryptographic algorithm implementations
* **commons/**: Shared utilities for input processing and logging

**Sources**: [algorithms/lightphe/__init__.py L1-L41](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L1-L41)

 Repository structure analysis

## Supported Cryptosystems

The framework implements 9 partially homomorphic encryption schemes, each with different homomorphic properties:

| Algorithm | Class Name | Homomorphic Property | Key Use Cases |
| --- | --- | --- | --- |
| RSA | `RSA` | Multiplicative | Digital signatures, secure message exchange |
| ElGamal | `ElGamal` | Multiplicative or Additive | Configurable based on `exponential` flag |
| Elliptic Curve ElGamal | `EllipticCurveElGamal` | Additive | Efficient encryption with smaller keys |
| Paillier | `Paillier` | Additive | Electronic voting, secure computation |
| Damgård-Jurik | `DamgardJurik` | Additive | Generalization of Paillier (s parameter) |
| Okamoto-Uchiyama | `OkamotoUchiyama` | Additive | Supports re-encryption |
| Benaloh | `Benaloh` | Additive | Voting systems (smaller key sizes) |
| Naccache-Stern | `NaccacheStern` | Additive | Generalization of Benaloh |
| Goldwasser-Micali | `GoldwasserMicali` | XOR | Bit-wise encryption |

**Algorithm Selection**: Algorithms are identified by string names defined in the `Algorithm` enum [algorithms/lightphe/models/Algorithm.py L2-L12](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Algorithm.py#L2-L12)

**Sources**: [algorithms/lightphe/models/Algorithm.py L1-L13](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Algorithm.py#L1-L13)

 [algorithms/lightphe/__init__.py L95-L158](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L95-L158)

## Facade Architecture

```mermaid
flowchart TD

subgraph Concrete_Implementations ["Concrete Implementations"]
end

subgraph Abstract_Interface ["Abstract Interface"]
end

subgraph Facade_Layer_LightPHE_Class ["Facade Layer: LightPHE Class"]
end

subgraph User_Code ["User Code"]
end

USER["Application using LightPHE"]
LIGHTPHE["LightPHEalgorithms/lightphe/init.py"]
INIT["init(algorithm_name, keys, key_size)"]
ENCRYPT["encrypt(plaintext) → Ciphertext"]
DECRYPT["decrypt(ciphertext) → int/float"]
REGEN["regenerate_ciphertext(ciphertext)"]
EXPORT["export_keys(target_file, public)"]
RESTORE["restore_keys(target_file)"]
HOMO["Homomorphicmodels/Homomorphic.pyAbstract Base Class"]
HOMO_ENCRYPT["encrypt(plaintext, random_key)"]
HOMO_DECRYPT["decrypt(ciphertext)"]
HOMO_ADD["add(c1, c2)"]
HOMO_MULT["multiply(c1, c2)"]
HOMO_XOR["xor(c1, c2)"]
HOMO_REENC["reencrypt(ciphertext)"]
IMPL_RSA["RSAcryptosystems/RSA.py"]
IMPL_ELGAMAL["ElGamalcryptosystems/ElGamal.py"]
IMPL_PAILLIER["Pailliercryptosystems/Paillier.py"]
IMPL_OTHERS["6 more implementations..."]

    LIGHTPHE --> INIT
    LIGHTPHE --> ENCRYPT
    LIGHTPHE --> DECRYPT
    LIGHTPHE --> REGEN
    LIGHTPHE --> EXPORT
    LIGHTPHE --> RESTORE
    HOMO --> HOMO
    USER --> INIT
    USER --> ENCRYPT
    USER --> DECRYPT
    INIT --> HOMO
    ENCRYPT --> HOMO
    DECRYPT --> HOMO
```

**Pattern**: LightPHE implements the **Facade pattern**, providing a simplified interface over complex cryptographic implementations. The `LightPHE` class [algorithms/lightphe/__init__.py L44-L381](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L44-L381)

 acts as a single entry point, while the `Homomorphic` abstract base class [algorithms/lightphe/models/Homomorphic.py L11-L58](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L11-L58)

 defines the contract that all cryptosystems must implement.

**Key workflow**:

1. User instantiates `LightPHE` with an algorithm name (e.g., `"Paillier"`)
2. `__build_cryptosystem()` [algorithms/lightphe/__init__.py L95-L158](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L95-L158)

 selects and instantiates the appropriate cryptosystem class
3. All subsequent operations are delegated to the selected cryptosystem through the `Homomorphic` interface

**Sources**: [algorithms/lightphe/__init__.py L44-L158](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L44-L158)

 [algorithms/lightphe/models/Homomorphic.py L11-L58](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L11-L58)

## Core Components

### LightPHE Class

The main entry point for the framework [algorithms/lightphe/__init__.py L44-L381](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L44-L381)

**Constructor parameters**:

* `algorithm_name`: String identifier from `Algorithm` enum
* `keys`: Optional pre-generated key dictionary
* `key_file`: Optional path to load keys from file
* `key_size`: Key size in bits (algorithm-dependent defaults)
* `precision`: Decimal precision for float encryption (default: 5)
* `form`: Elliptic curve form (for `EllipticCurve-ElGamal` only)
* `curve`: Elliptic curve specification (for `EllipticCurve-ElGamal` only)

**Key attributes**:

* `cs`: Instance of selected cryptosystem implementing `Homomorphic`
* `algorithm_name`: Selected algorithm identifier
* `precision`: Decimal precision for tensor operations

### Homomorphic Abstract Base Class

Defines the contract for all cryptosystems [algorithms/lightphe/models/Homomorphic.py L11-L58](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L11-L58)

**Required methods**:

* `generate_keys(key_size, s)`: Generate cryptographic key pairs
* `generate_random_key()`: Generate randomness for probabilistic encryption
* `encrypt(plaintext, random_key)`: Encrypt a normalized integer
* `decrypt(ciphertext)`: Decrypt to integer plaintext

**Optional methods** (raise `ValueError` if unsupported):

* `add(ciphertext1, ciphertext2)`: Homomorphic addition
* `multiply(ciphertext1, ciphertext2)`: Homomorphic multiplication
* `xor(ciphertext1, ciphertext2)`: Homomorphic XOR
* `multiply_by_contant(ciphertext, constant)`: Scalar multiplication
* `reencrypt(ciphertext)`: Generate new ciphertext for same plaintext

**Required attributes**:

* `keys`: Dictionary containing `public_key` and optionally `private_key`
* `plaintext_modulo`: Maximum plaintext value (modular arithmetic bound)
* `ciphertext_modulo`: Maximum ciphertext value

### Ciphertext Wrapper

Encapsulates encrypted values with associated metadata [algorithms/lightphe/models/Ciphertext.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Ciphertext.py)

 (referenced in [algorithms/lightphe/__init__.py L188-L194](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L188-L194)

).

**Purpose**: Wraps raw ciphertext values with:

* Algorithm identifier for correct decryption
* Public keys for homomorphic operations
* Curve parameters (for elliptic curve algorithms)

**Supports operator overloading**: `+`, `*`, `^` operators on `Ciphertext` objects automatically delegate to the underlying cryptosystem's homomorphic operations.

### Algorithm Enum

Provides string constants for algorithm selection [algorithms/lightphe/models/Algorithm.py L2-L12](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Algorithm.py#L2-L12)

**Available constants**:

```
Algorithm.RSA                     # "RSA"
Algorithm.ElGamal                 # "ElGamal"
Algorithm.ExponentialElGamal      # "Exponential-ElGamal"
Algorithm.EllipticCurveElGamal    # "EllipticCurve-ElGamal"
Algorithm.Paillier                # "Paillier"
Algorithm.DamgardJurik            # "Damgard-Jurik"
Algorithm.OkamotoUchiyama         # "Okamoto-Uchiyama"
Algorithm.Benaloh                 # "Benaloh"
Algorithm.NaccacheStern           # "Naccache-Stern"
Algorithm.GoldwasserMicali        # "Goldwasser-Micali"
```

**Sources**: [algorithms/lightphe/models/Algorithm.py L1-L13](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Algorithm.py#L1-L13)

## Data Flow Overview

```mermaid
sequenceDiagram
  participant App
  participant LPE
  participant Utils
  participant CS
  participant CT

  App->LPE: #quot;LightPHE(algorithm_name='Paillier')#quot;
  LPE->CS: #quot;__build_cryptosystem()#quot;
  CS-->LPE: #quot;generate_keys()#quot;
  App->LPE: #quot;Paillier instance with keys#quot;
  LPE->Utils: #quot;encrypt(plaintext=42)#quot;
  Utils-->LPE: #quot;normalize_input(42, modulo)#quot;
  LPE->CS: #quot;normalized_value#quot;
  CS-->LPE: #quot;encrypt(normalized_value)#quot;
  LPE->CT: #quot;raw_ciphertext#quot;
  CT-->App: #quot;Ciphertext(algorithm, keys, value)#quot;
  App->LPE: #quot;Ciphertext object#quot;
  LPE->CS: #quot;decrypt(ciphertext)#quot;
  CS-->LPE: #quot;decrypt(ciphertext.value)#quot;
  LPE-->App: #quot;plaintext_int#quot;
```

**Encryption flow** [algorithms/lightphe/__init__.py L160-L194](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L160-L194)

:

1. User calls `encrypt()` with plaintext (int, float, or list)
2. For single values: normalize input via `phe_utils.normalize_input()` [algorithms/lightphe/commons/phe_utils.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/commons/phe_utils.py)
3. Delegate to cryptosystem's `encrypt()` method
4. Wrap result in `Ciphertext` object with public keys

**Decryption flow** [algorithms/lightphe/__init__.py L196-L216](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L196-L216)

:

1. User calls `decrypt()` with `Ciphertext` object
2. Extract raw ciphertext value from wrapper
3. Delegate to cryptosystem's `decrypt()` method
4. Return plaintext integer

**Sources**: [algorithms/lightphe/__init__.py L160-L216](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L160-L216)

## Version and Dependencies

**Current version**: `0.0.16` [algorithms/lightphe/__init__.py

41](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L41-L41)

**Key external dependencies**:

* `tqdm`: Progress bars for tensor encryption
* `lightecc`: Elliptic curve operations for `EllipticCurve-ElGamal`

**Internal dependencies**:

* All cryptosystems depend on `Homomorphic` abstract base class
* `LightPHE` depends on all cryptosystem implementations
* Tensor operations use `multiprocessing` for parallelization

**Sources**: [algorithms/lightphe/__init__.py L1-L34](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L1-L34)

## Related Documentation

For more detailed information about specific subsystems:

* **Usage examples**: See [Getting Started](/pfsongzw/1213/2-getting-started)
* **Architectural patterns**: See [Core Architecture](/pfsongzw/1213/3-core-architecture)
* **Individual cryptosystems**: See [Cryptosystems](/pfsongzw/1213/4-cryptosystems)
* **Encrypted tensor operations**: See [Tensor Operations](/pfsongzw/1213/5-tensor-operations)
* **Standalone Paillier CLI**: See [Standalone Paillier Package](/pfsongzw/1213/6-standalone-paillier-package)
* **Implementation details**: See [Implementation Details](/pfsongzw/1213/7-implementation-details)