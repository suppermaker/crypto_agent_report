# Binary FHE

> **Relevant source files**
> * [benchmark/src/binfhe-paramsets.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/benchmark/src/binfhe-paramsets.cpp)
> * [src/binfhe/examples/boolean-multi-input.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/examples/boolean-multi-input.cpp)
> * [src/binfhe/include/binfhe-constants.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/binfhe-constants.h)
> * [src/binfhe/include/binfhecontext.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/binfhecontext.h)
> * [src/binfhe/include/rgsw-acckey.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/rgsw-acckey.h)
> * [src/binfhe/include/rgsw-cryptoparameters.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/rgsw-cryptoparameters.h)
> * [src/binfhe/include/rgsw-evalkey.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/rgsw-evalkey.h)
> * [src/binfhe/lib/binfhe-constants-impl.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhe-constants-impl.cpp)
> * [src/binfhe/lib/binfhecontext.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp)
> * [src/binfhe/unittest/UnitTestFHEWSerial.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/unittest/UnitTestFHEWSerial.cpp)

Binary FHE (also known as Boolean FHE) provides fully homomorphic encryption capabilities for boolean operations on encrypted bits. It implements the FHEW/TFHE cryptographic scheme which is optimized for evaluating boolean circuits and lookup tables on encrypted data. For homomorphic encryption with approximate number arithmetic, see [CKKS Scheme](/openfheorg/openfhe-development/3.3-ckks-scheme). For integer arithmetic, see [BGV Scheme](/openfheorg/openfhe-development/3.1-bgv-scheme) or [BFV Scheme](/openfheorg/openfhe-development/3.2-bfv-scheme).

## Overview

The Binary FHE module enables secure computation of arbitrary boolean functions on encrypted data. It supports various binary gates (AND, OR, XOR, etc.), multi-input operations, and arbitrary function evaluation through lookup tables. The implementation is based on a combination of Learning With Errors (LWE) cryptosystem and Ring GSW (Gentry-Sahai-Waters) scheme, with different bootstrapping techniques for efficiency.

```mermaid
flowchart TD

subgraph Binary_FHE_Architecture ["Binary FHE Architecture"]
end

BinFHEContext["BinFHEContext"]
Parameters["Cryptographic Parameters"]
Keys["Key Generation"]
Operations["Homomorphic Operations"]
RingGSWParams["RingGSW Parameters"]
LWEParams["LWE Parameters"]
PrivateKey["LWE PrivateKey"]
PublicKey["LWE PublicKey (optional)"]
BTKeys["Bootstrapping Keys"]
Encrypt["Encrypt/Decrypt"]
BinGate["Binary Gates"]
Bootstrap["Bootstrapping"]
FuncEval["Function Evaluation"]
BasicGates["Basic Gates:- AND, OR- NAND, NOR- XOR, XNOR"]
MultiInput["Multi-Input Gates:- AND3, OR3- AND4, OR4- MAJORITY"]

    BinFHEContext --> Parameters
    BinFHEContext --> Keys
    BinFHEContext --> Operations
    Parameters --> RingGSWParams
    Parameters --> LWEParams
    Keys --> PrivateKey
    Keys --> PublicKey
    Keys --> BTKeys
    Operations --> Encrypt
    Operations --> BinGate
    Operations --> Bootstrap
    Operations --> FuncEval
    BinGate --> BasicGates
    BinGate --> MultiInput
```

Sources: [src/binfhe/include/binfhecontext.h L76-L465](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/binfhecontext.h#L76-L465)

 [src/binfhe/include/binfhe-constants.h L45-L136](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/binfhe-constants.h#L45-L136)

 [src/binfhe/lib/binfhecontext.cpp L32-L382](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L32-L382)

## Setting Up the Binary FHE Context

The `BinFHEContext` class serves as the primary interface for all Binary FHE operations. It must be initialized with cryptographic parameters before use.

### Parameter Sets

OpenFHE provides predefined parameter sets with different security levels:

| Parameter Set | Security Level | Notes | Failure Probability |
| --- | --- | --- | --- |
| TOY | Minimal (testing only) | No security guarantees | 2^(-360) |
| MEDIUM | 108 bits (classical) | 100 bits (quantum) | 2^(-70) |
| STD128 | >128 bits (classical) | Standard security | 2^(-40) |
| STD192 | >192 bits (classical) | Higher security | 2^(-40) |
| STD256 | >256 bits (classical) | Highest security | 2^(-80) |
| STD128Q | >128 bits (quantum) | Quantum-resistant | 2^(-40) |
| STD192Q | >192 bits (quantum) | Higher quantum-resistant | 2^(-80) |
| STD256Q | >256 bits (quantum) | Highest quantum-resistant | 2^(-60) |

Specialized variants exist for multi-input operations (e.g., STD128_3, STD128_4) and for specific bootstrapping methods (e.g., STD128_LMKCDEY).

Sources: [src/binfhe/include/binfhe-constants.h L48-L96](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/binfhe-constants.h#L48-L96)

 [src/binfhe/lib/binfhe-constants-impl.cpp L38-L177](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhe-constants-impl.cpp#L38-L177)

### Bootstrapping Methods

The library supports three bootstrapping techniques:

| Method | Description | Characteristics |
| --- | --- | --- |
| AP | Ducas-Micciancio variant | Original FHEW method |
| GINX | Chillotti-Gama-Georgieva-Izabachene variant | Default method (TFHE-based) |
| LMKCDEY | Lee-Micciancio-Kim-Choi-Deryabin-Eom-Yoo variant | Newer method with optimizations |

Sources: [src/binfhe/include/binfhe-constants.h L115-L120](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/binfhe-constants.h#L115-L120)

 [src/binfhe/lib/binfhe-constants-impl.cpp L200-L216](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhe-constants-impl.cpp#L200-L216)

### Initialization

```mermaid
sequenceDiagram
  participant App
  participant BinFHE
  participant Params
  participant Keys

  App->BinFHE: GenerateBinFHEContext(paramSet, method)
  BinFHE->Params: Create LWE parameters
  BinFHE->Params: Create RingGSW parameters
  App->BinFHE: KeyGen()
  BinFHE-->App: secretKey
  App->BinFHE: BTKeyGen(secretKey)
  BinFHE->Keys: Generate bootstrapping keys
  Note over BinFHE,Keys: Ready for encryption and evaluation
```

Sources: [src/binfhe/lib/binfhecontext.cpp L104-L173](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L104-L173)

 [src/binfhe/lib/binfhecontext.cpp L190-L202](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L190-L202)

 [src/binfhe/lib/binfhecontext.cpp L279-L301](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L279-L301)

## Core Operations

### Key Generation

The Binary FHE module supports both symmetric key encryption (default) and public key encryption modes:

1. **Secret Key Generation**:

```
auto sk = cc.KeyGen();  // For the main LWE scheme
```
2. **Public Key Generation** (optional):

```
auto keyPair = cc.KeyGenPair();  // Returns {secretKey, publicKey}
// or
auto pk = cc.PubKeyGen(sk);  // Generate public key from secret key
```
3. **Bootstrapping Key Generation**:

```
cc.BTKeyGen(sk);  // Generate bootstrapping keys (required for gate evaluation)
```

Sources: [src/binfhe/lib/binfhecontext.cpp L190-L202](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L190-L202)

 [src/binfhe/lib/binfhecontext.cpp L204-L212](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L204-L212)

 [src/binfhe/lib/binfhecontext.cpp L279-L301](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L279-L301)

### Encryption and Decryption

#### Encryption

Binary FHE supports encryption using either a secret key or a public key:

1. **Secret Key Encryption**:

```
auto ct = cc.Encrypt(sk, plaintext, SMALL_DIM, 4);
```
2. **Public Key Encryption**:

```
auto ct = cc.Encrypt(pk, plaintext, SMALL_DIM, 4);
```

The `plaintext` is typically 0 or 1 for binary operations. The third parameter (`SMALL_DIM` or `LARGE_DIM`) controls the ciphertext dimension, and the fourth parameter specifies the plaintext modulus.

#### Decryption

```
LWEPlaintext result;
cc.Decrypt(sk, ciphertext, &result, 4);
```

Sources: [src/binfhe/lib/binfhecontext.cpp L214-L246](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L214-L246)

 [src/binfhe/lib/binfhecontext.cpp L260-L268](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L260-L268)

### Homomorphic Operations

#### Binary Gates

Binary FHE supports various binary gates for operating on encrypted bits:

```mermaid
flowchart TD

subgraph Bootstrapping ["Bootstrapping"]
end

subgraph Binary_Gates ["Binary Gates"]
end

Bootstrap["Bootstrap Operation"]
LUT["Lookup Table"]
AND["AND Gate"]
OR["OR Gate"]
NAND["NAND Gate"]
NOR["NOR Gate"]
XOR["XOR Gate"]
XNOR["XNOR Gate"]
ct1["Encrypted Bit 1"]
ct2["Encrypted Bit 2"]
result["Encrypted Result"]
```

Evaluating a binary gate:

```
auto resultCt = cc.EvalBinGate(AND, ct1, ct2);
```

Supported gates include: `AND`, `OR`, `NAND`, `NOR`, `XOR`, `XNOR`, `AND3`, `OR3`, `AND4`, `OR4`, `MAJORITY`, and `CMUX` (multiplexer).

Sources: [src/binfhe/include/binfhe-constants.h

126](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/binfhe-constants.h#L126-L126)

 [src/binfhe/lib/binfhecontext.cpp L303-L315](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L303-L315)

 [src/binfhe/lib/binfhecontext.cpp L316-L327](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L316-L327)

#### Multi-Input Gates

For gates with more than two inputs, a vector of ciphertexts is provided:

```
std::vector<LWECiphertext> inputs = {ct1, ct2, ct3};
auto resultCt = cc.EvalBinGate(AND3, inputs);
```

For three or four input gates, the plaintext modulus needs to be adjusted accordingly (e.g., 6 for 3 inputs, 8 for 4 inputs).

Sources: [src/binfhe/examples/boolean-multi-input.cpp L62-L180](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/examples/boolean-multi-input.cpp#L62-L180)

 [src/binfhe/lib/binfhecontext.cpp L313-L315](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L313-L315)

#### Function Evaluation

Binary FHE allows evaluation of arbitrary functions through lookup tables:

```
// Generate lookup table for a function f
std::vector<NativeInteger> lut = cc.GenerateLUTviaFunction(f, p);
// Evaluate function on encrypted input
auto resultCt = cc.EvalFunc(ct, lut);
```

This enables complex operations beyond simple gates, such as comparing numbers or performing arithmetic on small integers.

Sources: [src/binfhe/lib/binfhecontext.cpp L333-L337](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L333-L337)

 [src/binfhe/lib/binfhecontext.cpp L365-L380](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L365-L380)

#### Bootstrapping

Bootstrapping is a crucial operation in FHE that refreshes ciphertexts, reducing noise and enabling unlimited computation:

```
auto refreshedCt = cc.Bootstrap(ct);
```

Different bootstrapping methods (AP, GINX, LMKCDEY) offer trade-offs between efficiency and security.

Sources: [src/binfhe/lib/binfhecontext.cpp L317-L321](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L317-L321)

## Implementation Architecture

The Binary FHE implementation consists of several key components working together:

```mermaid
classDiagram
    class BinFHEContext {
        +GenerateBinFHEContext()
        +KeyGen()
        +BTKeyGen()
        +Encrypt()
        +Decrypt()
        +EvalBinGate()
        +Bootstrap()
        +EvalFunc()
    }
    class BinFHECryptoParams {
        -LWECryptoParams
        -RingGSWCryptoParams
    }
    class LWEEncryptionScheme {
        +KeyGen()
        +Encrypt()
        +Decrypt()
        +SwitchCTtoqn()
    }
    class BinFHEScheme {
        +KeyGen()
        +EvalBinGate()
        +Bootstrap()
        +EvalFunc()
        +EvalNOT()
    }
    class RingGSWCryptoParams {
        +GetQ()
        +Getq()
        +GetN()
        +GetBaseG()
        +GetMethod()
    }
    BinFHEContext --> BinFHECryptoParams : uses
    BinFHEContext --> LWEEncryptionScheme : m_LWEscheme
    BinFHEContext --> BinFHEScheme : m_binfhescheme
    BinFHECryptoParams --> RingGSWCryptoParams : contains
```

Sources: [src/binfhe/include/binfhecontext.h L80-L465](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/binfhecontext.h#L80-L465)

 [src/binfhe/include/rgsw-cryptoparameters.h L59-L291](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/rgsw-cryptoparameters.h#L59-L291)

### Parameter Configuration

The `RingGSWCryptoParams` class manages parameters for the bootstrapping process:

```mermaid
flowchart TD

subgraph RingGSWCryptoParams ["RingGSWCryptoParams"]
end

N["Ring Dimension (N)"]
Q["RingGSW Modulus (Q)"]
q["LWE Modulus (q)"]
baseG["Gadget Base (baseG)"]
baseR["Refresh Base (baseR)"]
method["Bootstrapping Method"]
keyDist["Key Distribution"]
Security["Security Level"]
Performance["Performance"]
FailProb["Failure Probability"]
```

Sources: [src/binfhe/include/rgsw-cryptoparameters.h L77-L97](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/rgsw-cryptoparameters.h#L77-L97)

 [src/binfhe/include/rgsw-cryptoparameters.h L233-L289](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/rgsw-cryptoparameters.h#L233-L289)

### Key Components

The bootstrapping keys used in Binary FHE include:

1. **RingGSWACCKey**: Refresh key used for bootstrapping
2. **LWESwitchingKey**: Used to switch between different LWE parameters
3. **RingGSWEvalKey**: Used for evaluation of RingGSW ciphertexts

These keys are stored in a structured way to facilitate efficient bootstrapping operations.

Sources: [src/binfhe/include/rgsw-acckey.h L56-L164](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/rgsw-acckey.h#L56-L164)

 [src/binfhe/include/rgsw-evalkey.h L55-L156](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/include/rgsw-evalkey.h#L55-L156)

## Example Workflow

A typical workflow for using Binary FHE involves:

1. **Setup**: Initialize context with appropriate parameters
2. **Key Generation**: Generate secret keys and bootstrapping keys
3. **Encryption**: Encrypt binary inputs
4. **Evaluation**: Perform homomorphic operations on encrypted data
5. **Decryption**: Decrypt the result

Example for binary gate evaluation:

```
// Initialize context
auto cc = BinFHEContext();
cc.GenerateBinFHEContext(STD128, GINX);

// Generate keys
auto sk = cc.KeyGen();
cc.BTKeyGen(sk);

// Encrypt binary inputs
auto ct1 = cc.Encrypt(sk, 1);
auto ct2 = cc.Encrypt(sk, 0);

// Evaluate AND gate
auto ctResult = cc.EvalBinGate(AND, ct1, ct2);

// Decrypt result
LWEPlaintext result;
cc.Decrypt(sk, ctResult, &result);
// result should be 0 (1 AND 0 = 0)
```

Sources: [src/binfhe/examples/boolean-multi-input.cpp L40-L181](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/examples/boolean-multi-input.cpp#L40-L181)

## Advanced Applications

### Multi-Input Operations

```
// Encrypt inputs (for 3-input gates, use plaintext modulus 6)
auto ct1 = cc.Encrypt(sk, 1, SMALL_DIM, 6);
auto ct2 = cc.Encrypt(sk, 1, SMALL_DIM, 6);
auto ct3 = cc.Encrypt(sk, 0, SMALL_DIM, 6);

// Create vector of inputs
std::vector<LWECiphertext> ctVector = {ct1, ct2, ct3};

// Evaluate 3-input gate
auto ctResult = cc.EvalBinGate(AND3, ctVector);
// Result should be 0 (1 AND 1 AND 0 = 0)
```

Sources: [src/binfhe/examples/boolean-multi-input.cpp L62-L92](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/examples/boolean-multi-input.cpp#L62-L92)

 [src/binfhe/benchmark/src/binfhe-paramsets.cpp L74-L84](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/benchmark/src/binfhe-paramsets.cpp#L74-L84)

### Function Evaluation via Lookup Tables

The Binary FHE module supports arbitrary function evaluation through lookup tables, enabling operations beyond simple gates:

```
// Define function f(x, p) where x is input and p is modulus
auto f = [](NativeInteger x, NativeInteger p) -> NativeInteger {
    // Example: Return x^2 mod p
    return (x * x) % p;
};

// Generate lookup table
auto lut = cc.GenerateLUTviaFunction(f, 4);

// Evaluate function on encrypted input
auto result = cc.EvalFunc(ct, lut);
```

Sources: [src/binfhe/lib/binfhecontext.cpp L333-L337](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L333-L337)

 [src/binfhe/lib/binfhecontext.cpp L365-L380](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/lib/binfhecontext.cpp#L365-L380)

## Performance Considerations

Different parameter sets and bootstrapping methods offer trade-offs between security, performance, and failure probability. For performance-critical applications, consider:

1. **Parameter Selection**: Smaller parameters like STD128 are faster but offer less security than STD256
2. **Bootstrapping Method**: GINX (default) typically offers good performance, while LMKCDEY may be more efficient for certain operations
3. **Multi-Input Optimization**: Use dedicated multi-input gates (AND3, OR3, etc.) rather than cascading binary gates
4. **Ciphertext Size**: Using SMALL_DIM vs LARGE_DIM affects both performance and memory usage

Sources: [src/binfhe/benchmark/src/binfhe-paramsets.cpp L39-L146](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/benchmark/src/binfhe-paramsets.cpp#L39-L146)

## Serialization

Binary FHE supports serialization of contexts and keys for persistence:

```
// Serialize context
Serial::Serialize(cc, outputStream, SerType::BINARY);

// Deserialize context
BinFHEContext newCC;
Serial::Deserialize(newCC, inputStream, SerType::BINARY);

// Serialize keys
Serial::Serialize(sk, outputStream, SerType::BINARY);
Serial::Serialize(cc.GetRefreshKey(), outputStream, SerType::BINARY);
Serial::Serialize(cc.GetSwitchKey(), outputStream, SerType::BINARY);
```

Sources: [src/binfhe/unittest/UnitTestFHEWSerial.cpp L44-L143](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/binfhe/unittest/UnitTestFHEWSerial.cpp#L44-L143)

## Conclusion

The Binary FHE module in OpenFHE provides efficient homomorphic encryption for boolean operations. It offers various security levels, supports multiple bootstrapping methods, and enables complex operations through function evaluation and multi-input gates. This makes it suitable for applications requiring secure computation on binary data, from simple logic gates to arbitrary boolean functions.