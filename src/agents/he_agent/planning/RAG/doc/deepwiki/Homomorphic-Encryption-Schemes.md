# Homomorphic Encryption Schemes

> **Relevant source files**
> * [dotnet/examples/1_BFV_Basics.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/1_BFV_Basics.cs)
> * [dotnet/examples/2_Encoders.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/2_Encoders.cs)
> * [dotnet/examples/3_Levels.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/3_Levels.cs)
> * [native/examples/1_bfv_basics.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp)
> * [native/examples/2_encoders.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp)
> * [native/examples/3_levels.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/3_levels.cpp)
> * [native/examples/examples.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/examples.h)
> * [native/src/seal/batchencoder.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/batchencoder.cpp)
> * [native/src/seal/batchencoder.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/batchencoder.h)
> * [native/src/seal/ckks.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ckks.cpp)
> * [native/src/seal/ckks.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ckks.h)

This page documents the homomorphic encryption schemes supported by the Microsoft SEAL library. It explains the characteristics, use cases, and technical foundations of each scheme, helping developers choose the appropriate scheme for their specific needs and understand how they work within the SEAL framework.

For information about setting encryption parameters, see [Encryption Parameters and Context](/microsoft/SEAL/3.1-encryption-parameters-and-context). For details on specific operations supported by these schemes, see [Homomorphic Operations](/microsoft/SEAL/3.4-homomorphic-operations).

## Overview of Homomorphic Encryption

Homomorphic Encryption (HE) allows computations to be performed directly on encrypted data without requiring decryption first. The results of these computations remain encrypted and can only be decrypted by the owner of the secret key. This enables secure outsourced computation and privacy-preserving data analysis.

Microsoft SEAL supports three homomorphic encryption schemes:

1. **BFV** (Brakerski/Fan-Vercauteren): For exact integer arithmetic
2. **BGV** (Brakerski-Gentry-Vaikuntanathan): For exact integer arithmetic
3. **CKKS** (Cheon-Kim-Kim-Song): For approximate arithmetic on real/complex numbers

```mermaid
flowchart TD

HE["Homomorphic Encryption Schemes"]
BFV["BFV Scheme"]
BGV["BGV Scheme"]
CKKS["CKKS Scheme"]
BFV_Features[""]
BGV_Features[""]
CKKS_Features[""]

    HE --> BFV
    HE --> BGV
    HE --> CKKS
    BFV --> BFV
    BGV --> BGV
    CKKS --> CKKS
```

Sources: [native/examples/1_bfv_basics.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp)

 [native/examples/2_encoders.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp)

 [native/src/seal/ckks.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ckks.h)

## Scheme Selection Guide

Each encryption scheme is designed for different computational needs:

| Scheme | Data Type | Computation Type | Use Cases | Encoder |
| --- | --- | --- | --- | --- |
| BFV | Integers | Exact | Integer arithmetic, logical operations, comparisons | BatchEncoder |
| BGV | Integers | Exact | Similar to BFV, with different noise growth characteristics | BatchEncoder |
| CKKS | Real/Complex numbers | Approximate | Scientific computing, machine learning, statistics | CKKSEncoder |

When selecting a scheme, consider:

* **Data type requirements**: Use BFV/BGV for exact integer arithmetic, CKKS for real/complex numbers
* **Precision needs**: BFV/BGV provide exact results (modulo plain_modulus), while CKKS provides approximate results with configurable precision
* **Performance**: Different schemes have different performance characteristics and parameter requirements

Sources: [native/examples/1_bfv_basics.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp)

 [native/examples/2_encoders.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp)

 [dotnet/examples/2_Encoders.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/2_Encoders.cs)

## Scheme Details and Components

```mermaid
flowchart TD

BFV_C["BFV Scheme"]
BFV_P[""]
BGV_C["BGV Scheme"]
BGV_P[""]
CKKS_C["CKKS Scheme"]
CKKS_P[""]
BE["BatchEncoder"]
BE_F[""]
CE["CKKSEncoder"]
CE_F[""]
subgraph Encoders ["Encoders"]
    BE
    BE_F
    CE
    CE_F
    BE --> BE
    CE --> CE
end

subgraph Scheme_Core_Components ["Scheme Core Components"]
    BFV_C
    BFV_P
    BGV_C
    BGV_P
    CKKS_C
    CKKS_P
end
```

Sources: [native/examples/1_bfv_basics.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp)

 [native/examples/2_encoders.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp)

 [native/src/seal/batchencoder.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/batchencoder.h)

 [native/src/seal/ckks.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ckks.h)

## BFV Scheme

The BFV scheme supports exact integer arithmetic on encrypted data.

### Key Characteristics

* Performs computations modulo the plaintext modulus (`plain_modulus`)
* Works with integers
* Consumes "noise budget" with each operation (especially multiplications)
* Supports batch encoding for SIMD-like parallel operations

### Parameters

* `poly_modulus_degree`: Degree of the polynomial modulus (must be a power of 2)
* `coeff_modulus`: Product of prime moduli that determines the ciphertext space
* `plain_modulus`: Modulus for plaintext data (determines arithmetic behavior)

### Noise Budget

Operations on BFV ciphertexts consume a noise budget:

* Fresh ciphertexts have a noise budget of approximately log₂(coeff_modulus/plain_modulus) bits
* Multiplications consume approximately log₂(plain_modulus) bits
* Additions consume negligible budget
* When the noise budget reaches zero, decryption fails

### Example Usage

Here's how to set up BFV parameters:

```
EncryptionParameters parms(scheme_type::bfv);
size_t poly_modulus_degree = 4096;
parms.set_poly_modulus_degree(poly_modulus_degree);
parms.set_coeff_modulus(CoeffModulus::BFVDefault(poly_modulus_degree));
parms.set_plain_modulus(1024);
```

Sources: [native/examples/1_bfv_basics.cpp L42-L120](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp#L42-L120)

 [dotnet/examples/1_BFV_Basics.cs L44-L121](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/1_BFV_Basics.cs#L44-L121)

## BGV Scheme

The BGV scheme is similar to BFV but with different noise management characteristics.

### Key Characteristics

* Performs exact integer arithmetic like BFV
* Uses the same parameter structure as BFV
* Uses the same BatchEncoder as BFV for SIMD operations
* Different internal noise growth behavior than BFV

### Parameters

* Uses the same parameter set as BFV: `poly_modulus_degree`, `coeff_modulus`, and `plain_modulus`
* Configuration and set up are nearly identical to BFV

### Switching Between BFV and BGV

In many cases, changing from BFV to BGV requires only changing the scheme type:

```
// For BFV
EncryptionParameters parms(scheme_type::bfv);

// For BGV
EncryptionParameters parms(scheme_type::bgv);
```

Sources: [native/examples/2_encoders.cpp L46-L49](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L46-L49)

 [dotnet/examples/2_Encoders.cs L51-L54](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/2_Encoders.cs#L51-L54)

## CKKS Scheme

The CKKS scheme enables approximate arithmetic on real and complex numbers.

### Key Characteristics

* Designed for real and complex number arithmetic
* Provides approximate results with configurable precision
* Uses a scale parameter instead of a plaintext modulus
* Operations affect both precision and scale

### Parameters

* `poly_modulus_degree`: Same as in BFV (must be a power of 2)
* `coeff_modulus`: Product of primes that affects scale range and precision
* No `plain_modulus` parameter (a key difference from BFV/BGV)
* `scale`: A floating-point value that controls encoding precision

### Scale Management

* The scale parameter acts as a form of fixed-point representation
* Multiplication causes scales to multiply (e.g., if inputs have scale 2³⁰, the result has scale 2⁶⁰)
* Scale management is critical for deep computations (see [Levels](/microsoft/SEAL/6.1-cmake-configuration) for more details)

### Example Usage

Here's how to set up CKKS parameters:

```
EncryptionParameters parms(scheme_type::ckks);
size_t poly_modulus_degree = 8192;
parms.set_poly_modulus_degree(poly_modulus_degree);
parms.set_coeff_modulus(CoeffModulus::Create(
    poly_modulus_degree, { 40, 40, 40, 40, 40 }));
```

Sources: [native/examples/2_encoders.cpp L224-L228](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L224-L228)

 [dotnet/examples/2_Encoders.cs L226-L231](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/2_Encoders.cs#L226-L231)

 [native/src/seal/ckks.h L85-L104](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ckks.h#L85-L104)

## Encoders for Homomorphic Encryption Schemes

Encoders transform data into plaintext polynomials that can be encrypted and computed upon. The encoding method depends on the encryption scheme.

```mermaid
flowchart TD

BatchEncoder["BatchEncoder class(batchencoder.h)"]
BF_Enc[""]
CKKSEncoder["CKKSEncoder class(ckks.h)"]
CKKS_Enc["CKKS encoding"]
BE_Methods["Methods:- encode()- decode()- slot_count()"]
CKKS_Methods["Methods:- encode()- decode()- slot_count()"]
BE_Data["Data format:2×(N/2) matrix of integers modulo plain_modulus"]
CKKS_Data["Data format:Vector of N/2 real or complex numbers"]
subgraph Code_Entity_Mapping ["Code Entity Mapping"]
    BatchEncoder
    BF_Enc
    CKKSEncoder
    CKKS_Enc
    BE_Methods
    CKKS_Methods
    BE_Data
    CKKS_Data
end
```

Sources: [native/src/seal/batchencoder.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/batchencoder.h)

 [native/src/seal/ckks.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ckks.h)

 [native/examples/2_encoders.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp)

### BatchEncoder (For BFV and BGV)

The BatchEncoder enables SIMD-like operations by viewing plaintexts as 2×(N/2) matrices.

Key properties:

* Works with both BFV and BGV schemes
* Encodes integers modulo the plaintext modulus
* Number of "slots" equals the polynomial modulus degree (N)
* Arranged as a 2×(N/2) matrix for efficient vector operations

Requirements:

* The plaintext modulus must be a prime number congruent to 1 modulo 2N
* The function `PlainModulus::Batching(poly_modulus_degree, bit_size)` helps find suitable primes

Example usage:

```
// Create a BatchEncoder
BatchEncoder batch_encoder(context);

// Create a vector of values
vector<uint64_t> pod_matrix(slot_count, 0ULL);
// Fill the vector...

// Encode into a plaintext
Plaintext plain_matrix;
batch_encoder.encode(pod_matrix, plain_matrix);
```

Sources: [native/examples/2_encoders.cpp L85-L136](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L85-L136)

 [dotnet/examples/2_Encoders.cs L89-L136](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/2_Encoders.cs#L89-L136)

 [native/src/seal/batchencoder.h L16-L50](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/batchencoder.h#L16-L50)

### CKKSEncoder (For CKKS)

The CKKSEncoder transforms vectors of real or complex numbers into plaintext polynomials.

Key properties:

* Works only with the CKKS scheme
* Encodes real or complex numbers (approximate representation)
* Number of "slots" is N/2 (half the polynomial modulus degree)
* Uses a scale parameter to control precision

Example usage:

```
// Create a CKKSEncoder
CKKSEncoder encoder(context);

// Create array of values
vector<double> input{ 0.0, 1.1, 2.2, 3.3 };

// Encode with a scale parameter
double scale = pow(2.0, 30);
Plaintext plain;
encoder.encode(input, scale, plain);
```

Sources: [native/examples/2_encoders.cpp L262-L307](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L262-L307)

 [dotnet/examples/2_Encoders.cs L263-L308](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/2_Encoders.cs#L263-L308)

 [native/src/seal/ckks.h L84-L105](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/ckks.h#L84-L105)

## Modulus Switching and Levels

All three encryption schemes in SEAL support the concept of "levels" through modulus switching.

```mermaid
flowchart TD

L4["Level 4 (Key Level)"]
L3["Level 3 (Data Level)"]
L2["Level 2"]
L1["Level 1"]
L0["Level 0"]
CM4["coeff_modulus: {50, 30, 30, 50, 50}"]
CM3["coeff_modulus: {50, 30, 30, 50}"]
CM2["coeff_modulus: {50, 30, 30}"]
CM1["coeff_modulus: {50, 30}"]
CM0["coeff_modulus: {50}"]
subgraph Modulus_Switching_Chain_Example ["Modulus Switching Chain Example"]
    L4
    L3
    L2
    L1
    L0
    CM4
    CM3
    CM2
    CM1
    CM0
    L4 -->|mod_switch_to_next()| L3
    L3 -->|mod_switch_to_next()| L2
    L2 -->|mod_switch_to_next()| L1
    L1 -->|mod_switch_to_next()| L0
    L4 --> CM4
    L3 -->|mod_switch_to_next()| CM3
    L2 -->|mod_switch_to_next()| CM2
    L1 -->|mod_switch_to_next()| CM1
    L0 -->|mod_switch_to_next()| CM0
end
```

Key points:

* Each level corresponds to a different subset of the coefficient modulus primes
* Moving down the chain removes primes from the coefficient modulus
* Keys are created at the highest level (key level)
* Ciphertexts typically start at the highest data level (one below key level)
* Modulus switching can reduce ciphertext size and improve performance
* In BFV/BGV, modulus switching can be done without affecting noise budget
* In CKKS, modulus switching is essential for scale management

Sources: [native/examples/3_levels.cpp L16-L44](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/3_levels.cpp#L16-L44)

 [dotnet/examples/3_Levels.cs L16-L46](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/3_Levels.cs#L16-L46)

 [native/examples/3_levels.cpp L84-L85](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/3_levels.cpp#L84-L85)

## Benefits and Limitations of Each Scheme

### BFV

* **Benefits**: Exact integer arithmetic, straightforward parameter selection, well-understood noise behavior
* **Limitations**: Limited to integer operations, requires careful management of plaintext modulus size

### BGV

* **Benefits**: Exact integer arithmetic, similar to BFV but with different noise growth characteristics
* **Limitations**: Same as BFV, limited to integer operations

### CKKS

* **Benefits**: Supports real and complex numbers, enables scientific computing applications
* **Limitations**: Approximate results (not exact), requires careful scale management, more complex to use correctly

Sources: [native/examples/2_encoders.cpp L194-L204](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L194-L204)

 [dotnet/examples/2_Encoders.cs L196-L205](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/examples/2_Encoders.cs#L196-L205)

 [native/examples/2_encoders.cpp L340-L346](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L340-L346)

## Scheme Selection and Parameter Considerations

When designing a homomorphic encryption application, consider:

1. **Data type requirements**: * For integers with exact results: Use BFV or BGV * For real/complex numbers with approximate results: Use CKKS
2. **Computational depth**: * More sequential multiplications require larger parameters * BFV/BGV: Higher plaintext modulus consumes more noise budget * CKKS: Deeper computations require more levels in the modulus switching chain
3. **Performance vs. security tradeoffs**: * Larger polynomial modulus degree increases security and computational capacity but reduces performance * Careful selection of coefficient modulus affects noise budget and security
4. **Batch processing needs**: * Both schemes support batching for parallel operations * BFV/BGV: Up to N slots (where N is polynomial modulus degree) * CKKS: Up to N/2 slots

Sources: [native/examples/1_bfv_basics.cpp L25-L41](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/1_bfv_basics.cpp#L25-L41)

 [native/examples/2_encoders.cpp L10-L29](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L10-L29)

 [native/examples/2_encoders.cpp L210-L223](https://github.com/microsoft/SEAL/blob/7a931d55/native/examples/2_encoders.cpp#L210-L223)