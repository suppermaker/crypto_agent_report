# Scheme Switching

> **Relevant source files**
> * [src/pke/examples/SCHEME_SWITCHING_CAPABILITY.md](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/SCHEME_SWITCHING_CAPABILITY.md)
> * [src/pke/examples/advanced-real-numbers-128.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/advanced-real-numbers-128.cpp)
> * [src/pke/examples/advanced-real-numbers.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/advanced-real-numbers.cpp)
> * [src/pke/examples/scheme-switching-serial.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/scheme-switching-serial.cpp)
> * [src/pke/examples/scheme-switching.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/scheme-switching.cpp)
> * [src/pke/extras/scheme-switching-timing.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/extras/scheme-switching-timing.cpp)
> * [src/pke/include/scheme/ckksrns/ckksrns-schemeswitching.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/ckksrns/ckksrns-schemeswitching.h)
> * [src/pke/include/schemebase/base-fhe.h](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-fhe.h)
> * [src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp)
> * [src/pke/unittest/utckksrns/UnitTestSchemeSwitch.cpp](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/unittest/utckksrns/UnitTestSchemeSwitch.cpp)

## Purpose and Scope

Scheme Switching in OpenFHE enables the conversion of ciphertexts between different homomorphic encryption schemes, specifically between CKKS (for real number arithmetic) and FHEW/TFHE (for binary/integer operations). This capability allows developers to leverage the strengths of each scheme: CKKS for efficient approximate arithmetic on real numbers and FHEW for exact computation on integers and efficient boolean operations. By combining these schemes, complex operations that would be difficult to implement in a single scheme can be performed efficiently.

This page covers the implementation, usage patterns, and limitations of the scheme switching capability in OpenFHE. For information about the individual encryption schemes themselves, see [BGV Scheme](/openfheorg/openfhe-development/3.1-bgv-scheme), [BFV Scheme](/openfheorg/openfhe-development/3.2-bfv-scheme), [CKKS Scheme](/openfheorg/openfhe-development/3.3-ckks-scheme), and [Binary FHE](/openfheorg/openfhe-development/3.4-binary-fhe).

## Overview of Scheme Switching

Scheme switching allows operations to be performed in the most suitable encryption scheme. For example, comparison operations are more efficient in FHEW, while arithmetic on real numbers is more efficient in CKKS.

```mermaid
flowchart TD

subgraph FHEW_Scheme_BinaryInteger ["FHEW Scheme (Binary/Integer)"]
end

subgraph CKKS_Scheme_Real_Numbers ["CKKS Scheme (Real Numbers)"]
end

CKKS_Ciphertext["CKKS Ciphertext"]
CKKS_Operations["CKKS Operations:- Approximate arithmetic- Vector operations- Matrix operations"]
FHEW_Ciphertext["FHEW Ciphertext"]
FHEW_Operations["FHEW Operations:- Boolean gates- Comparisons- Floor function- Lookup tables"]
```

**Diagram: Scheme Switching Between CKKS and FHEW**

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp L32-L34](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp#L32-L34)

 [src/pke/include/schemebase/base-fhe.h L139-L175](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/schemebase/base-fhe.h#L139-L175)

## Scheme Switching Components

The scheme switching functionality is implemented primarily in the `SWITCHCKKSRNS` class, which extends the `FHERNS` class. It provides methods for converting between CKKS and FHEW ciphertexts and for performing operations that require both schemes.

```mermaid
classDiagram
    class FHERNS {
        +virtual methods for FHE operations
    }
    class SWITCHCKKSRNS {
        -BinFHEContext m_ccLWE
        -NativeInteger m_modulus_LWE
        -NativeInteger m_modulus_CKKS_initial
        -NativeInteger m_modulus_CKKS_from
        -uint32_t m_numSlotsCKKS
        -uint32_t m_numCtxts
        -uint32_t m_dim1CF
        -uint32_t m_dim1FC
        -uint32_t m_LCF
        -uint32_t m_LFC
        +EvalCKKStoFHEWSetup()
        +EvalCKKStoFHEWKeyGen()
        +EvalCKKStoFHEWPrecompute()
        +EvalCKKStoFHEW()
        +EvalFHEWtoCKKSSetup()
        +EvalFHEWtoCKKSKeyGen()
        +EvalFHEWtoCKKS()
        +EvalSchemeSwitchingSetup()
        +EvalSchemeSwitchingKeyGen()
        +EvalCompareSchemeSwitching()
        +EvalMinSchemeSwitching()
        +EvalMaxSchemeSwitching()
    }
    FHERNS -- SWITCHCKKSRNS
```

**Diagram: Scheme Switching Class Architecture**

Sources: [src/pke/include/scheme/ckksrns/ckksrns-schemeswitching.h L54-L285](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/ckksrns/ckksrns-schemeswitching.h#L54-L285)

## Conversion Processes

### CKKS to FHEW Conversion

The process of converting a CKKS ciphertext to FHEW ciphertexts involves the following steps:

1. **Setup**: Initialize both CKKS and FHEW contexts and generate necessary keys.
2. **Precomputation**: Prepare the decoding matrix and scale to ensure correct conversion.
3. **Conversion**: Transform the CKKS ciphertext into multiple FHEW ciphertexts, each encrypting a slot from the CKKS ciphertext.

```mermaid
sequenceDiagram
  participant User
  participant CKKS
  participant FHEW
  participant SwitchEngine

  User->CKKS: Create context & keys
  User->SwitchEngine: EvalCKKStoFHEWSetup(params)
  SwitchEngine->FHEW: Generate FHEW context
  SwitchEngine-->User: Return FHEW private key
  User->SwitchEngine: EvalCKKStoFHEWKeyGen(keyPair, lwesk)
  User->SwitchEngine: Generate switching keys
  User->SwitchEngine: EvalCKKStoFHEWPrecompute(scale)
  SwitchEngine-->User: Precompute decoding matrices
```

**Diagram: CKKS to FHEW Conversion Process**

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp L148-L302](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp#L148-L302)

 [src/pke/examples/scheme-switching.cpp L67-L229](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/scheme-switching.cpp#L67-L229)

### FHEW to CKKS Conversion

The process of converting FHEW ciphertexts to a CKKS ciphertext involves:

1. **Setup**: Initialize both CKKS and FHEW contexts and generate necessary keys.
2. **Key Generation**: Generate keys for homomorphic evaluation of the FHEW decryption.
3. **Conversion**: Homomorphically evaluate the FHEW decryption within CKKS, pack the results into CKKS slots.

```mermaid
sequenceDiagram
  participant User
  participant CKKS
  participant FHEW
  participant SwitchEngine

  User->CKKS: Create context & keys
  User->FHEW: Create context & keys
  User->SwitchEngine: EvalFHEWtoCKKSSetup(ccCKKS, ccLWE, numSlots, logQ)
  User->SwitchEngine: Initialize switching parameters
  User->SwitchEngine: EvalFHEWtoCKKSKeyGen(keyPair, lwesk, params)
  SwitchEngine-->User: Generate rotations keys
```

**Diagram: FHEW to CKKS Conversion Process**

Sources: [src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp L739-L750](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/lib/scheme/ckksrns/ckksrns-schemeswitching.cpp#L739-L750)

 [src/pke/examples/scheme-switching.cpp L231-L382](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/scheme-switching.cpp#L231-L382)

## Advanced Operations Using Scheme Switching

Using the basic conversion operations, OpenFHE implements several higher-level functions that leverage the strengths of both schemes:

### Comparison via Scheme Switching

Compares two CKKS ciphertexts by:

1. Computing their difference in CKKS
2. Converting to FHEW
3. Evaluating the sign function in FHEW
4. Converting back to CKKS

```mermaid
flowchart TD

CKKS_A["CKKS Ciphertext A"]
Difference["Compute A-B (CKKS)"]
CKKS_B["CKKS Ciphertext B"]
ToFHEW["Convert to FHEW"]
Sign["Evaluate Sign (FHEW)"]
ToCKKS["Convert to CKKS"]
Result["Result: A>B or A"]

    Difference --> ToFHEW
    ToFHEW --> Sign
    Sign --> ToCKKS
    ToCKKS --> Result
```

**Diagram: Comparison via Scheme Switching**

Sources: [src/pke/examples/scheme-switching.cpp L384-L497](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/scheme-switching.cpp#L384-L497)

### Min/Max and Argmin/Argmax

Computes the minimum/maximum value and its position (argmin/argmax) in a vector encrypted in a CKKS ciphertext through an iterative binary tree approach:

```mermaid
flowchart TD

Input["CKKS vector [a,b,c,d]"]
Split["Split into pairs [a,b] and [c,d]"]
Diff1["Compute differences a-b, c-d (CKKS)"]
ConvertFHEW1["Convert to FHEW"]
Sign1["Evaluate signs (FHEW)"]
ConvertCKKS1["Convert back to CKKS"]
Select1["Select smaller elements via multiplication (CKKS)"]
NewVec["New vector [min(a,b), min(c,d)]"]
Diff2["Compute difference min(a,b)-min(c,d) (CKKS)"]
ConvertFHEW2["Convert to FHEW"]
Sign2["Evaluate sign (FHEW)"]
ConvertCKKS2["Convert back to CKKS"]
Select2["Select minimum and its position (CKKS)"]
Result["Result: min value and argmin"]

    Input --> Split
    Split --> Diff1
    Diff1 --> ConvertFHEW1
    ConvertFHEW1 --> Sign1
    Sign1 --> ConvertCKKS1
    ConvertCKKS1 --> Select1
    Select1 --> NewVec
    NewVec --> Diff2
    Diff2 --> ConvertFHEW2
    ConvertFHEW2 --> Sign2
    Sign2 --> ConvertCKKS2
    ConvertCKKS2 --> Select2
    Select2 --> Result
```

**Diagram: Min/Argmin Computation via Scheme Switching**

Sources: [src/pke/examples/scheme-switching.cpp L498-L644](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/scheme-switching.cpp#L498-L644)

## Setup and Usage

### Parameter Configuration

The following table summarizes important parameters for scheme switching:

| Parameter | Description | Typical Values |
| --- | --- | --- |
| `ringDim` | Ring dimension for CKKS | 4096, 8192, 16384 |
| `multDepth` | Multiplicative depth for CKKS | 3 (CKKS→FHEW) + 9 (FHEW→CKKS) + additional levels for operations |
| `scaleModSize` | Bit-size of scaling factor modulus | 50-60 bits |
| `logQ_ccLWE` | Bit-size of FHEW ciphertext modulus | 23-28 bits |
| `slots` | Number of slots in CKKS ciphertext | Varies, typically ≤ ringDim/2 |
| `numValues` | Number of values to convert | Varies, typically ≤ slots |

Sources: [src/pke/examples/scheme-switching.cpp L75-L99](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/scheme-switching.cpp#L75-L99)

 [src/pke/examples/scheme-switching.cpp L222-L250](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/scheme-switching.cpp#L222-L250)

### Usage Steps

To use scheme switching capabilities, follow these steps:

1. **Create CKKS context and keys**:

```
CCParams<CryptoContextCKKSRNS> parameters;
parameters.SetMultiplicativeDepth(multDepth);
parameters.SetScalingModSize(scaleModSize);
parameters.SetRingDim(ringDim);
parameters.SetBatchSize(slots);
CryptoContext<DCRTPoly> cc = GenCryptoContext(parameters);
cc->Enable(PKE);
cc->Enable(KEYSWITCH);
cc->Enable(LEVELEDSHE);
cc->Enable(SCHEMESWITCH);
auto keys = cc->KeyGen();
```
2. **Setup for scheme switching**:

```
SchSwchParams params;
params.SetSecurityLevelCKKS(sl);
params.SetSecurityLevelFHEW(slBin);
params.SetCtxtModSizeFHEWLargePrec(logQ_ccLWE);
params.SetNumSlotsCKKS(slots);
params.SetNumValues(numValues);
auto privateKeyFHEW = cc->EvalSchemeSwitchingSetup(params);
auto ccLWE = cc->GetBinCCForSchemeSwitch();
cc->EvalSchemeSwitchingKeyGen(keys, privateKeyFHEW);
```
3. **Precomputation for CKKS to FHEW conversion**:

```
auto pLWE = modulus_LWE / (2 * beta);  // Large precision
double scaleCF = 1.0 / pLWE;
cc->EvalCKKStoFHEWPrecompute(scaleCF);
```
4. **Conversion from CKKS to FHEW**:

```
std::vector<double> x = {0.0, 1.0, 2.0, 3.0};
Plaintext ptxt = cc->MakeCKKSPackedPlaintext(x);
auto c = cc->Encrypt(keys.publicKey, ptxt);
auto cTemp = cc->EvalCKKStoFHEW(c, numValues);
```
5. **Performing operations in FHEW**:

```
// Example: Floor operation
std::vector<LWECiphertext> cFloor(cTemp.size());
for (uint32_t i = 0; i < cTemp.size(); i++) {
    cFloor[i] = ccLWE->EvalFloor(cTemp[i], bits);
}
```
6. **Conversion back to CKKS**:

```
auto cResult = cc->EvalFHEWtoCKKS(cFloor, numValues, slots, pLWE/(1<<bits), 0, pLWE/(1<<bits));
Plaintext result;
cc->Decrypt(keys.secretKey, cResult, &result);
```

Sources: [src/pke/examples/scheme-switching.cpp L383-L497](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/scheme-switching.cpp#L383-L497)

## Advanced Use Cases

### Floor Function via Scheme Switching

The floor function is implemented by converting CKKS ciphertexts to FHEW, applying the `EvalFloor` operation in FHEW, and then converting back to CKKS.

Sources: [src/pke/examples/scheme-switching.cpp L384-L497](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/scheme-switching.cpp#L384-L497)

### Polynomial Evaluation via Scheme Switching

Complex polynomials can be evaluated by switching from FHEW to CKKS, performing polynomial evaluation in CKKS, and optionally switching back to FHEW.

Sources: [src/pke/examples/scheme-switching.cpp L499-L644](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/scheme-switching.cpp#L499-L644)

### Min/Max Finding via Scheme Switching

Finding minimum/maximum values and their positions in a vector requires multiple scheme switches in a binary tree pattern, alternating between comparing values in FHEW and selecting elements in CKKS.

Sources: [src/pke/examples/scheme-switching.cpp L645-L772](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/scheme-switching.cpp#L645-L772)

## Serialization Support

OpenFHE provides serialization capabilities for scheme switching contexts and keys:

```mermaid
flowchart TD

subgraph Serializable_Components ["Serializable Components"]
end

cryptoContext["CryptoContext"]
publicKey["Public Key"]
switchingKeys["Switching Keys"]
ciphertexts["Ciphertexts"]
binfheContext["BinFHE Context"]
bootstrappingKeys["Bootstrapping Keys"]
schemeSwitch["SchemeSwitch Data"]
serializedData["Serialized Data"]

    schemeSwitch --> serializedData
    serializedData --> schemeSwitch
```

**Diagram: Serialization Support for Scheme Switching**

Sources: [src/pke/examples/scheme-switching-serial.cpp L209-L257](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/scheme-switching-serial.cpp#L209-L257)

 [src/pke/include/scheme/ckksrns/ckksrns-schemeswitching.h L143-L185](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/include/scheme/ckksrns/ckksrns-schemeswitching.h#L143-L185)

## Limitations and Considerations

The current implementation of scheme switching has several limitations:

1. **Supported Schemes**: Scheme switching is currently supported only between CKKS and FHEW/TFHE.
2. **Slot Limitations**: When switching from CKKS to FHEW, only the first consecutive slots in the CKKS ciphertext are supported.
3. **Function Evaluation**: Switching to CKKS after arbitrary function evaluation in FHEW is not fully supported. Only functions with binary outputs or small outputs with respect to the FHEW plaintext space work reliably.
4. **Vector Size Constraints**: Computing min/max via scheme switching is only implemented for vectors of size that are powers of two.
5. **Memory Usage**: Large memory consumption for operations with a large number of slots due to the linear transform required in the switching and the creation of keys with maximum levels.
6. **Secret Key Distribution**: Only GINX with uniform ternary secrets is currently supported for scheme switching.
7. **Precision**: When switching from CKKS to FHEW, the CKKS values are rounded to integers, which may lead to precision loss.

Sources: [src/pke/examples/SCHEME_SWITCHING_CAPABILITY.md L132-L139](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/examples/SCHEME_SWITCHING_CAPABILITY.md#L132-L139)

## Performance Considerations

Scheme switching operations are computationally intensive. The performance depends on:

1. **Ring Dimension**: Higher dimensions increase security but reduce performance.
2. **Number of Slots**: More slots require more computation during conversions.
3. **Ciphertext Modulus Size**: Larger moduli provide more precision but reduce performance.
4. **Operation Complexity**: Complex operations requiring multiple switches have higher overhead.

For optimal performance, consider:

* Using the minimum required security parameters
* Processing only the necessary number of slots
* Minimizing the number of switches between schemes
* Grouping operations within each scheme to reduce conversions

Sources: [src/pke/extras/scheme-switching-timing.cpp L70-L205](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/extras/scheme-switching-timing.cpp#L70-L205)

 [src/pke/extras/scheme-switching-timing.cpp L207-L302](https://github.com/openfheorg/openfhe-development/blob/6bcca756/src/pke/extras/scheme-switching-timing.cpp#L207-L302)