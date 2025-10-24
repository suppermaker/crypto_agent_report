# Overview

> **Relevant source files**
> * [.gitignore](https://github.com/pfsongzw/HE/blob/114f87de/.gitignore)
> * [README.md](https://github.com/pfsongzw/HE/blob/114f87de/README.md)

## Purpose and Scope

This document provides a high-level introduction to the HE (Homomorphic Encryption) library, a Python-based collection of homomorphic encryption algorithms. The library provides three independent subsystems for performing computations on encrypted data:

* **BFV Scheme**: Exact integer arithmetic with homomorphic operations
* **CKKS Scheme**: Approximate arithmetic on real and complex numbers
* **LightPHE System**: Unified interface to nine partially homomorphic encryption algorithms

This overview covers the library's architecture, component organization, capabilities, and how the three subsystems relate to each other. For detailed information about each subsystem, see [BFV Scheme](/pfsongzw/HE/2-bfv-scheme), [CKKS Scheme](/pfsongzw/HE/3-ckks-scheme), and [LightPHE System](/pfsongzw/HE/4-lightphe-system). For guidance on selecting the appropriate scheme for your use case, see [Choosing a Scheme](/pfsongzw/HE/5-choosing-a-scheme).

**Sources:** [README.md L1-L3](https://github.com/pfsongzw/HE/blob/114f87de/README.md#L1-L3)

---

## Library Architecture

The HE library is organized as three independent subsystems with no cross-dependencies. Each subsystem provides a complete implementation of one or more homomorphic encryption schemes, with its own demo files, core implementation, and supporting utilities.

```mermaid
flowchart TD

BFV_demo["BFV_demo.py"]
BFV_py["BFV.py(BFV class)"]
BFV_math["poly.py, ntt.pyhelper.pygenerate_prime.py"]
CKKS_demo["precision_example.py"]
CKKS_py["scheme.py(CKKSScheme class)"]
CKKS_math["arithmetic.py/arithmetic64.pydistributions.py/distributions64.py"]
LightPHE_init["init.py(LightPHE class)"]
LightPHE_algos["RSA, Paillier, ElGamalEllipticCurve, DamgardJurikOkamotoUchiyama, BenalohNaccacheStern, GoldwasserMicali"]
LightPHE_commons["logger.pyphe_utils.py"]
User["External Applications"]
subgraph HE_Repository ["HE Repository"]
end

subgraph LightPHE_SubsystemMultiAlgorithm_Facade ["LightPHE SubsystemMulti-Algorithm Facade"]
    LightPHE_init
    LightPHE_algos
    LightPHE_commons
end

subgraph CKKS_SubsystemApproximate_RealComplex_HE ["CKKS SubsystemApproximate Real/Complex HE"]
    CKKS_demo
    CKKS_py
    CKKS_math
end

subgraph BFV_SubsystemExact_Integer_HE ["BFV SubsystemExact Integer HE"]
    BFV_demo
    BFV_py
    BFV_math
end
```

**Subsystem Independence**: The three subsystems share no code and can be used independently. Each provides entry points through demo files (`BFV_demo.py`, `precision_example.py`, and the `LightPHE` class initialization respectively) that demonstrate typical usage patterns.

**Sources:** [README.md L1-L3](https://github.com/pfsongzw/HE/blob/114f87de/README.md#L1-L3)

---

## System Capabilities Comparison

The three subsystems support different types of homomorphic operations and are suited for different use cases:

| Feature | BFV | CKKS | LightPHE |
| --- | --- | --- | --- |
| **Primary Data Type** | Integers | Real/Complex numbers | Integers |
| **Arithmetic Type** | Exact | Approximate | Exact (limited) |
| **Addition** | ✓ Unlimited | ✓ Unlimited | ✓ Unlimited |
| **Multiplication** | ✓ With relinearization | ✓ With rescaling | Algorithm-dependent |
| **Core Implementation** | `BFV` class | `CKKSScheme` class | `LightPHE` class |
| **Number of Algorithms** | 1 (BFV scheme) | 1 (CKKS scheme) | 9 algorithms |
| **Tensor Support** | No | No | ✓ List encryption |
| **Floating Point** | No | ✓ Native | ✓ Via fractionization |
| **Key Management** | sk, pk, rlk | sk, pk | sk, pk (per algorithm) |
| **Primary Use Case** | Exact integer computation | Scientific/ML on encrypted data | Algorithm comparison/selection |

**Sources:** Based on high-level architecture diagrams

---

## Core Components

### BFV Subsystem Components

The BFV implementation centers around the `BFV` class and supporting mathematical primitives:

```mermaid
flowchart TD

BFV_class["BFV class(BFV.py)"]
Poly_class["Poly class(poly.py)"]
ntt_module["NTT/INTT functions(ntt.py)"]
helper_module["ParamGen, GetProperPrimeFindPrimitiveRoot(helper.py)"]
prime_module["GetLargePrimeMillerRabinTest(generate_prime.py)"]
```

**Key Classes and Functions:**

* `BFV` class: Implements `SecretKeyGen()`, `PublicKeyGen()`, `EvalKeyGenV1()`, `Encryption()`, `Decryption()`, `HomomorphicMultiplication()`, `RelinearizationV1()`
* `Poly` class: Manages polynomial representations with methods for arithmetic and NTT transforms
* `ParamGen()`: Generates cryptographic parameters (modulus, roots of unity)
* `NTT()` / `INTT()`: Number theoretic transforms for O(n log n) polynomial multiplication

**Sources:** [BFV.py](https://github.com/pfsongzw/HE/blob/114f87de/BFV.py)

 [poly.py](https://github.com/pfsongzw/HE/blob/114f87de/poly.py)

 [ntt.py](https://github.com/pfsongzw/HE/blob/114f87de/ntt.py)

 [helper.py](https://github.com/pfsongzw/HE/blob/114f87de/helper.py)

 [generate_prime.py](https://github.com/pfsongzw/HE/blob/114f87de/generate_prime.py)

### CKKS Subsystem Components

The CKKS implementation provides the `CKKSScheme` class with dual-precision arithmetic backends:

```mermaid
flowchart TD

CKKSScheme["CKKSScheme class(scheme.py)"]
arith_mp["arithmetic.py(mpmath-based)"]
arith_64["arithmetic64.py(numpy-based)"]
dist_mp["distributions.py(arbitrary precision)"]
dist_64["distributions64.py(64-bit optimized)"]
flag["arithmetic64 flag"]
subgraph Distribution_Sampling ["Distribution Sampling"]
    dist_mp
    dist_64
end

subgraph Arithmetic_Backends ["Arithmetic Backends"]
    arith_mp
    arith_64
end
```

**Key Classes and Functions:**

* `CKKSScheme` class: Implements `encode()`, `decode()`, `encrypt()`, `decrypt()`, `add()`, `mult()`, `rescale()`, `mod_switch()`
* Arithmetic modules: Provide polynomial operations, modular arithmetic, and complex number handling
* Distribution modules: Implement sampling for cryptographic parameters (ring elements, Gaussian noise, ternary distributions)

**Sources:** [scheme.py](https://github.com/pfsongzw/HE/blob/114f87de/scheme.py)

 [arithmetic.py](https://github.com/pfsongzw/HE/blob/114f87de/arithmetic.py)

 [arithmetic64.py](https://github.com/pfsongzw/HE/blob/114f87de/arithmetic64.py)

 [distributions.py](https://github.com/pfsongzw/HE/blob/114f87de/distributions.py)

 [distributions64.py](https://github.com/pfsongzw/HE/blob/114f87de/distributions64.py)

### LightPHE Subsystem Components

The LightPHE system provides a unified API through the `LightPHE` class that routes operations to algorithm-specific implementations:

```mermaid
flowchart TD

LightPHE_class["LightPHE class(init.py)"]
rsa["RSA.py"]
paillier["Paillier.py"]
elgamal["ElGamal.pyExponential_ElGamal.py"]
ec["EllipticCurve_ElGamal.py"]
dj["Damgard_Jurik.py"]
ou["Okamoto_Uchiyama.py"]
benaloh["Benaloh.py"]
ns["Naccache_Stern.py"]
gm["Goldwasser_Micali.py"]
logger["logger.py"]
utils["phe_utils.py"]
subgraph Common_Utilities ["Common Utilities"]
    logger
    utils
end

subgraph Algorithm_Implementations ["Algorithm Implementations"]
    rsa
    paillier
    elgamal
    ec
    dj
    ou
    benaloh
    ns
    gm
end
```

**Key Classes and Functions:**

* `LightPHE` class: Implements `encrypt()`, `decrypt()`, `encrypt_tensor()`, `decrypt_tensor()`, `export_keys()`, `restore_keys()`
* Algorithm modules: Each provides algorithm-specific key generation, encryption, and decryption
* `logger.py`: Provides logging configuration via `Logger` class
* `phe_utils.py`: Implements `normalize_input()` and `fractionize()` for floating-point support

**Sources:** [lightphe/__init__.py](https://github.com/pfsongzw/HE/blob/114f87de/lightphe/__init__.py)

 [lightphe/commons/logger.py](https://github.com/pfsongzw/HE/blob/114f87de/lightphe/commons/logger.py)

 [lightphe/commons/phe_utils.py](https://github.com/pfsongzw/HE/blob/114f87de/lightphe/commons/phe_utils.py)

---

## External Dependencies

The library relies on scientific Python packages for numerical operations:

| Package | Used By | Purpose |
| --- | --- | --- |
| `numpy` | BFV, CKKS, LightPHE | Array operations, efficient numerical computation |
| `mpmath` | CKKS | Arbitrary-precision arithmetic (when `arithmetic64=False`) |
| `random` | BFV, CKKS, LightPHE | Random number generation for cryptographic parameters |
| `json` | LightPHE | Key serialization and deserialization |

**Dependency Isolation**: The three subsystems have no interdependencies. Each can be used independently, requiring only its specific external dependencies.

**Sources:** Based on cross-system module dependencies diagram

---

## Entry Points and Usage

Each subsystem provides different entry points for users:

### BFV Entry Point

File: `BFV_demo.py`

Demonstrates the complete BFV workflow including parameter generation, key generation, integer encoding, encryption, homomorphic operations (addition, multiplication with relinearization), and decryption.

### CKKS Entry Point

File: `precision_example.py`

Demonstrates CKKS encoding of real numbers, encryption, homomorphic operations with precision management, rescaling, and decryption with precision analysis.

### LightPHE Entry Point

The `LightPHE` class itself serves as the entry point:

```
# Example instantiation (not actual code)
from lightphe import LightPHE
he = LightPHE(algorithm_name="Paillier")
```

For detailed usage examples and workflows, see [BFV Usage and Examples](/pfsongzw/HE/2.2-bfv-usage-and-examples), [CKKS Usage and Examples](/pfsongzw/HE/3.2-ckks-usage-and-examples), and [LightPHE API and Algorithm Support](/pfsongzw/HE/4.1-lightphe-api-and-algorithm-support).

**Sources:** [BFV_demo.py](https://github.com/pfsongzw/HE/blob/114f87de/BFV_demo.py)

 [precision_example.py](https://github.com/pfsongzw/HE/blob/114f87de/precision_example.py)

---

## Repository Structure

The repository is organized with each subsystem in its own directory or file group:

```
HE/
├── README.md                    # Library documentation
├── BFV.py                       # BFV core implementation
├── BFV_demo.py                  # BFV example usage
├── poly.py                      # Polynomial arithmetic
├── ntt.py                       # Number theoretic transform
├── helper.py                    # BFV parameter utilities
├── generate_prime.py            # Prime generation
├── scheme.py                    # CKKS core implementation
├── precision_example.py         # CKKS example usage
├── arithmetic.py                # CKKS arbitrary-precision arithmetic
├── arithmetic64.py              # CKKS 64-bit optimized arithmetic
├── distributions.py             # CKKS arbitrary-precision sampling
├── distributions64.py           # CKKS 64-bit optimized sampling
└── lightphe/                    # LightPHE subsystem
    ├── __init__.py              # LightPHE class
    ├── cryptosystems/           # Algorithm implementations
    └── commons/                 # Shared utilities
```

**Sources:** [README.md L1-L3](https://github.com/pfsongzw/HE/blob/114f87de/README.md#L1-L3)

 [.gitignore

1-208](https://github.com/pfsongzw/HE/blob/114f87de/.gitignore#L1-L208)

---

## Related Pages

* [BFV Scheme](/pfsongzw/HE/2-bfv-scheme): Complete documentation of the BFV implementation
* [CKKS Scheme](/pfsongzw/HE/3-ckks-scheme): Complete documentation of the CKKS implementation
* [LightPHE System](/pfsongzw/HE/4-lightphe-system): Complete documentation of the multi-algorithm facade
* [Choosing a Scheme](/pfsongzw/HE/5-choosing-a-scheme): Guidance on selecting the appropriate scheme for your application