# Cryptosystems

> **Relevant source files**
> * [algorithms/lightphe/__init__.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py)
> * [algorithms/lightphe/cryptosystems/__init__.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/cryptosystems/__init__.py)
> * [algorithms/lightphe/models/Homomorphic.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py)

This document provides an overview of the nine cryptosystem implementations supported by LightPHE. Each cryptosystem implements the `Homomorphic` abstract interface and provides different homomorphic properties: **multiplicative**, **additive**, or **XOR** operations on encrypted data.

For detailed documentation of individual cryptosystems, see pages [4.1](/pfsongzw/1213/4.1-rsa) through [4.9](/pfsongzw/1213/4.9-goldwasser-micali). For the abstract interface that all cryptosystems implement, see [Homomorphic Interface](/pfsongzw/1213/3.2-homomorphic-interface). For architectural patterns governing cryptosystem integration, see [Core Architecture](/pfsongzw/1213/3-core-architecture).

## Cryptosystem Categories

LightPHE supports three categories of partially homomorphic encryption schemes, distinguished by which algebraic operation they support on encrypted data:

### Multiplicative Homomorphism

Cryptosystems supporting multiplication of encrypted values: `E(m₁) × E(m₂) = E(m₁ × m₂)`

* **RSA** - Classic multiplicative homomorphic encryption
* **ElGamal** (regular mode) - Discrete logarithm based multiplicative encryption

### Additive Homomorphism

Cryptosystems supporting addition of encrypted values: `E(m₁) ⊕ E(m₂) = E(m₁ + m₂)`

* **Exponential ElGamal** - ElGamal variant with additive properties
* **Elliptic Curve ElGamal** - ElGamal on elliptic curves with additive homomorphism
* **Paillier** - Most commonly used additive homomorphic encryption
* **Damgård-Jurik** - Generalization of Paillier (s=1 reduces to Paillier)
* **Okamoto-Uchiyama** - Additive scheme with efficient re-encryption
* **Benaloh** - Additive scheme requiring smaller key sizes
* **Naccache-Stern** - Generalization of Benaloh with configurable security

### XOR Homomorphism

Cryptosystems supporting bitwise XOR of encrypted values: `E(m₁) ⊗ E(m₂) = E(m₁ ⊕ m₂)`

* **Goldwasser-Micali** - Bit-wise encryption with XOR homomorphism

**Sources:** [algorithms/lightphe/__init__.py L26-L34](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L26-L34)

## Cryptosystem Selection Mechanism

The following diagram shows how LightPHE's facade instantiates the appropriate cryptosystem based on the `algorithm_name` parameter:

```mermaid
flowchart TD

subgraph Concrete_Implementations ["Concrete Implementations"]
end

subgraph Algorithm_Enum ["Algorithm Enum"]
end

subgraph Facade_Layer ["Facade Layer"]
end

subgraph Client_Code ["Client Code"]
end

USER["User callsLightPHE(algorithm_name)"]
INIT["init()algorithms/lightphe/init.py:47-93"]
BUILD["__build_cryptosystem()algorithms/lightphe/init.py:95-158"]
ALG_RSA["Algorithm.RSA"]
ALG_ELGAMAL["Algorithm.ElGamal"]
ALG_EXP["Algorithm.ExponentialElGamal"]
ALG_EC["Algorithm.EllipticCurveElGamal"]
ALG_PAILLIER["Algorithm.Paillier"]
ALG_DJ["Algorithm.DamgardJurik"]
ALG_OU["Algorithm.OkamotoUchiyama"]
ALG_BENALOH["Algorithm.Benaloh"]
ALG_NS["Algorithm.NaccacheStern"]
ALG_GM["Algorithm.GoldwasserMicali"]
RSA_CLASS["RSA()cryptosystems/RSA.py"]
ELGAMAL_CLASS["ElGamal()cryptosystems/ElGamal.py"]
EC_CLASS["EllipticCurveElGamal()cryptosystems/EllipticCurveElGamal.py"]
PAILLIER_CLASS["Paillier()cryptosystems/Paillier.py"]
DJ_CLASS["DamgardJurik()cryptosystems/DamgardJurik.py"]
OU_CLASS["OkamotoUchiyama()cryptosystems/OkamotoUchiyama.py"]
BENALOH_CLASS["Benaloh()cryptosystems/Benaloh.py"]
NS_CLASS["NaccacheStern()cryptosystems/NaccacheStern.py"]
GM_CLASS["GoldwasserMicali()cryptosystems/GoldwasserMicali.py"]

    USER --> INIT
    INIT --> BUILD
```

**Sources:** [algorithms/lightphe/__init__.py L95-L158](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L95-L158)

 [algorithms/lightphe/__init__.py L26-L34](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L26-L34)

## Homomorphic Interface Implementation

All cryptosystems implement the `Homomorphic` abstract base class, which defines a uniform interface for encryption operations:

```mermaid
flowchart TD

subgraph XOR_Implementations ["XOR Implementations"]
end

subgraph Additive_Implementations ["Additive Implementations"]
end

subgraph Multiplicative_Implementations ["Multiplicative Implementations"]
end

subgraph Abstract_Base_Class ["Abstract Base Class"]
end

HOMO["Homomorphic (ABC)models/Homomorphic.py:11-58"]
ABSTRACT_METHODS["Abstract Methods:• generate_keys(key_size, s)• generate_random_key()• encrypt(plaintext, random_key)• decrypt(ciphertext)"]
DEFAULT_METHODS["Default Methods (raise ValueError):• add(c1, c2)• multiply(c1, c2)• xor(c1, c2)• multiply_by_contant(c, k)• reencrypt(c)"]
RSA["RSAoverrides: multiply()"]
ELGAMAL["ElGamal (regular)overrides: multiply()"]
EXP_ELGAMAL["ElGamal (exponential=True)overrides: add(), multiply_by_contant()"]
EC_ELGAMAL["EllipticCurveElGamaloverrides: add(), multiply_by_contant()"]
PAILLIER["Paillieroverrides: add(), multiply_by_contant()"]
DAMGARD["DamgardJurikoverrides: add(), multiply_by_contant()"]
OKAMOTO["OkamotoUchiyamaoverrides: add(), multiply_by_contant(), reencrypt()"]
BENALOH["Benalohoverrides: add(), multiply_by_contant()"]
NACCACHE["NaccacheSternoverrides: add(), multiply_by_contant()"]
GOLDWASSER["GoldwasserMicalioverrides: xor()"]

    HOMO --> RSA
    HOMO --> ELGAMAL
    HOMO --> PAILLIER
    HOMO --> DAMGARD
    HOMO --> OKAMOTO
    HOMO --> BENALOH
    HOMO --> NACCACHE
    HOMO --> GOLDWASSER
```

**Sources:** [algorithms/lightphe/models/Homomorphic.py L11-L58](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L11-L58)

### Method Signatures

The `Homomorphic` base class defines the following abstract and default methods:

| Method | Signature | Purpose | Must Override |
| --- | --- | --- | --- |
| `generate_keys` | `(key_size: int, s: Optional[int]) -> dict` | Generate public/private key pair | Yes |
| `generate_random_key` | `() -> int` | Generate randomness for encryption | Yes |
| `encrypt` | `(plaintext: int, random_key: Optional[int]) -> Union[int, tuple, list]` | Encrypt plaintext | Yes |
| `decrypt` | `(ciphertext: Union[int, tuple, list]) -> int` | Decrypt ciphertext | Yes |
| `add` | `(c1, c2) -> Union[int, tuple, list]` | Homomorphic addition | If additive |
| `multiply` | `(c1, c2) -> Union[int, tuple]` | Homomorphic multiplication | If multiplicative |
| `xor` | `(c1: list, c2: list) -> list` | Homomorphic XOR | If XOR-based |
| `multiply_by_contant` | `(c, constant: int) -> int` | Scalar multiplication | If supported |
| `reencrypt` | `(ciphertext) -> Union[int, tuple, list]` | Generate new ciphertext for same plaintext | If supported |

**Sources:** [algorithms/lightphe/models/Homomorphic.py L16-L51](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L16-L51)

## Cryptosystem Comparison Matrix

The following table compares key characteristics of each cryptosystem:

| Cryptosystem | Homomorphic Property | Default Key Size | Ciphertext Structure | Supports Re-encryption |
| --- | --- | --- | --- | --- |
| RSA | Multiplicative | 2048 bits | `int` | No |
| ElGamal (regular) | Multiplicative | 2048 bits | `tuple(int, int)` | No |
| ElGamal (exponential) | Additive | 2048 bits | `tuple(int, int)` | No |
| Elliptic Curve ElGamal | Additive | 256 bits | `tuple(Point, Point)` | No |
| Paillier | Additive | 2048 bits | `int` | No |
| Damgård-Jurik | Additive | 2048 bits | `int` | No |
| Okamoto-Uchiyama | Additive | 2048 bits | `int` | Yes |
| Benaloh | Additive | 512 bits | `int` | No |
| Naccache-Stern | Additive | 2048 bits | `int` | No |
| Goldwasser-Micali | XOR | 2048 bits | `list[int]` | No |

**Sources:** [algorithms/lightphe/__init__.py L95-L158](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L95-L158)

## Instantiation Patterns

### Basic Instantiation

```
# Using default key generation
cs = LightPHE(algorithm_name="Paillier", key_size=2048)
```

### With Pre-existing Keys

```
# Provide keys explicitly
keys = {
    "public_key": ...,
    "private_key": ...
}
cs = LightPHE(algorithm_name="Paillier", keys=keys)
```

### With Key File

```
# Load keys from exported file
cs = LightPHE(algorithm_name="Paillier", key_file="keys.json")
```

### Elliptic Curve Options

```
# Specify curve form and curve name
cs = LightPHE(
    algorithm_name="EllipticCurve-ElGamal",
    form="edwards",  # or "weierstrass", "koblitz"
    curve="ed25519"  # or "secp256k1", "k-409", etc.
)
```

**Sources:** [algorithms/lightphe/__init__.py L47-L93](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L47-L93)

## Homomorphic Operations by Cryptosystem

The following diagram shows which homomorphic operations are supported by each cryptosystem category:

```mermaid
flowchart TD

subgraph XOR_Cryptosystems ["XOR Cryptosystems"]
end

subgraph Additive_Cryptosystems ["Additive Cryptosystems"]
end

subgraph Multiplicative_Cryptosystems ["Multiplicative Cryptosystems"]
end

subgraph Operations_on_Encrypted_Data ["Operations on Encrypted Data"]
end

ADD_OP["Additionc1.add(c2)"]
MUL_OP["Multiplicationc1.multiply(c2)"]
XOR_OP["XORc1.xor(c2)"]
SCALAR_OP["Scalar Multiplicationc.multiply_by_contant(k)"]
MUL_CS["RSA, ElGamal"]
ADD_CS["Exponential ElGamalEC-ElGamalPaillierDamgård-JurikOkamoto-UchiyamaBenalohNaccache-Stern"]
XOR_CS["Goldwasser-Micali"]
```

**Sources:** [algorithms/lightphe/models/Homomorphic.py L34-L48](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L34-L48)

## Cryptosystem Selection Guidelines

### When to Use Multiplicative Schemes

**Use RSA or regular ElGamal when:**

* You need to multiply encrypted values together
* Your application involves products of encrypted factors
* You're implementing secure voting or auction protocols requiring multiplicative homomorphism

**Note:** Multiplicative schemes do NOT support addition of encrypted values.

### When to Use Additive Schemes

**Use Paillier, Damgård-Jurik, or related schemes when:**

* You need to sum encrypted values (most common use case)
* You're implementing machine learning on encrypted data
* You need scalar multiplication (e.g., weighted sums)
* You want to compute statistics (mean, variance) on encrypted data

**Paillier** is the most widely used and well-studied option. Consider **Damgård-Jurik** if you need to tune the security parameter `s` for specific requirements.

### When to Use Elliptic Curve Schemes

**Use Elliptic Curve ElGamal when:**

* You need smaller key sizes (256 bits vs 2048 bits)
* You want faster operations with equivalent security
* Your platform has constrained resources

**Note:** Elliptic Curve ElGamal provides additive homomorphism, not multiplicative.

### When to Use XOR Schemes

**Use Goldwasser-Micali when:**

* You're encrypting individual bits
* You need XOR operations on encrypted data
* You're implementing circuits or Boolean functions on encrypted data

**Note:** Goldwasser-Micali has significant ciphertext expansion (encrypts 1 bit to multiple integers).

### Special Considerations

**Benaloh:** Requires smaller key sizes (512 bits) but requires solving discrete logarithms during decryption, limiting practical message space.

**Naccache-Stern:** Generalizes Benaloh with configurable `prime_set` for tunable security/performance tradeoffs.

**Okamoto-Uchiyama:** Supports re-encryption via the `reencrypt()` method for enhanced semantic security.

**Sources:** [algorithms/lightphe/__init__.py L95-L158](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L95-L158)

 [algorithms/lightphe/models/Homomorphic.py L34-L51](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L34-L51)

## Key Components

All cryptosystem implementations share common structural elements:

```mermaid
flowchart TD

subgraph Cryptosystem_Class_Structure ["Cryptosystem Class Structure"]
end

KEYS["keys: dict• public_key• private_key• algorithm-specific params"]
METHODS["Core Methods• generate_keys()• generate_random_key()• encrypt()• decrypt()"]
MODULO["Modulo Values• plaintext_modulo: int• ciphertext_modulo: int"]
HOMO_OPS["Homomorphic Operations• add() / multiply() / xor()• multiply_by_contant()• reencrypt() (optional)"]

    KEYS --> METHODS
    MODULO --> METHODS
```

### Key Dictionary Structure

Each cryptosystem stores keys in a dictionary with algorithm-specific fields:

```
# Example: Paillier keys
keys = {
    "public_key": {
        "n": ...,    # modulus
        "g": ...     # generator
    },
    "private_key": {
        "lambda": ...,  # λ = lcm(p-1, q-1)
        "mu": ...       # μ = (L(g^λ mod n²))^-1 mod n
    }
}
```

**Sources:** [algorithms/lightphe/models/Homomorphic.py L11-L14](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L11-L14)

## Ciphertext Value Types

Different cryptosystems return different data structures from `encrypt()`:

| Return Type | Used By | Structure |
| --- | --- | --- |
| `int` | RSA, Paillier, Damgård-Jurik, Okamoto-Uchiyama, Benaloh, Naccache-Stern | Single integer ciphertext |
| `tuple[int, int]` | ElGamal (both variants) | `(c1, c2)` pair |
| `tuple[EllipticCurvePoint, EllipticCurvePoint]` | Elliptic Curve ElGamal | `(R, M)` where R, M are curve points |
| `list[int]` | Goldwasser-Micali | List of integers (one per bit) |

The `Ciphertext` wrapper class (see [Data Models](/pfsongzw/1213/3.3-data-models)) abstracts these differences, allowing uniform operations across cryptosystems.

**Sources:** [algorithms/lightphe/models/Homomorphic.py L26-L31](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L26-L31)

## Error Handling

When an unsupported operation is attempted, cryptosystems raise descriptive errors:

```
# From Homomorphic base class
def add(self, ciphertext1, ciphertext2):
    raise ValueError(
        f"{self.get_algorithm_name()} is not homomorphic with respect to the addition"
    )
```

For example, attempting `c1.add(c2)` on RSA ciphertexts will raise:

```
ValueError: RSA is not homomorphic with respect to the addition
```

**Sources:** [algorithms/lightphe/models/Homomorphic.py L34-L45](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Homomorphic.py#L34-L45)

## Relationship to Other Components

The cryptosystems integrate with other LightPHE components as follows:

* **LightPHE Facade** ([3.1](/pfsongzw/1213/3.1-lightphe-facade)): Instantiates and delegates to cryptosystems
* **Ciphertext Wrapper** ([3.3](/pfsongzw/1213/3.3-data-models)): Wraps raw ciphertext values with keys and metadata
* **EncryptedTensor** ([5](/pfsongzw/1213/5-tensor-operations)): Uses cryptosystem operations for tensor arithmetic
* **phe_utils** ([3.4](/pfsongzw/1213/3.4-utility-modules)): Provides input normalization before encryption

**Sources:** [algorithms/lightphe/__init__.py L1-L468](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L1-L468)