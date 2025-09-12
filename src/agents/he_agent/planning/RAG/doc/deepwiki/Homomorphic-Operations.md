# Homomorphic Operations

> **Relevant source files**
> * [dotnet/tests/EvaluatorTests.cs](https://github.com/microsoft/SEAL/blob/7a931d55/dotnet/tests/EvaluatorTests.cs)
> * [native/src/seal/evaluator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.cpp)
> * [native/src/seal/evaluator.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.h)
> * [native/src/seal/util/iterator.h](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/iterator.h)
> * [native/tests/seal/batchencoder.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/batchencoder.cpp)
> * [native/tests/seal/ciphertext.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/ciphertext.cpp)
> * [native/tests/seal/ckks.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/ckks.cpp)
> * [native/tests/seal/encryptionparams.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/encryptionparams.cpp)
> * [native/tests/seal/encryptor.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/encryptor.cpp)
> * [native/tests/seal/evaluator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp)
> * [native/tests/seal/galoiskeys.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/galoiskeys.cpp)
> * [native/tests/seal/keygenerator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/keygenerator.cpp)
> * [native/tests/seal/plaintext.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/plaintext.cpp)
> * [native/tests/seal/publickey.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/publickey.cpp)
> * [native/tests/seal/relinkeys.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/relinkeys.cpp)
> * [native/tests/seal/secretkey.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/secretkey.cpp)
> * [native/tests/seal/util/iterator.cpp](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/util/iterator.cpp)

This page documents the homomorphic operations supported by Microsoft SEAL's `Evaluator` class. These operations enable computation directly on encrypted data without decryption. For information about encoding mechanisms that prepare data for homomorphic operations, see [Encoders](/microsoft/SEAL/3.5-encoders). For information about encryption and key management, see [Encryption and Key Management](/microsoft/SEAL/3.3-encryption-and-key-management).

## Overview

The `Evaluator` class provides a comprehensive set of operations that pass through the encryption layer to the underlying plaintext polynomials. It supports arithmetic operations (addition, multiplication), advanced operations (relinearization, rotation), and scheme-specific optimizations.

```mermaid
flowchart TD

RelinKeys["RelinKeys"]
Evaluator["Evaluator"]
SEALContext["SEALContext"]
Ciphertext1["Ciphertext (input)"]
Ciphertext2["Ciphertext (result)"]
Plaintext["Plaintext"]
GaloisKeys["GaloisKeys"]

    Ciphertext1 --> Evaluator
    Evaluator --> Ciphertext2
    Plaintext --> Evaluator
    RelinKeys --> Evaluator
    GaloisKeys --> Evaluator
subgraph Evaluator_in_SEAL_Architecture ["Evaluator in SEAL Architecture"]
    Evaluator
    SEALContext
    Evaluator --> SEALContext
end

subgraph Keys_Used ["Keys Used"]
    RelinKeys
    GaloisKeys
end

subgraph InputOutput ["Input/Output"]
    Ciphertext1
    Ciphertext2
    Plaintext
end
```

Sources: [native/src/seal/evaluator.h L20-L73](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.h#L20-L73)

 [native/src/seal/evaluator.cpp L121-L129](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.cpp#L121-L129)

## Core Homomorphic Operations

The `Evaluator` class provides a set of fundamental homomorphic operations that serve as building blocks for more complex computations.

### Basic Arithmetic Operations

#### Negation

Negates a ciphertext by negating each polynomial coefficient modulo the coefficient modulus.

```
// Example usage
evaluator.negate_inplace(encrypted); // In-place negation
evaluator.negate(encrypted, destination); // Negates and stores in destination
```

Sources: [native/src/seal/evaluator.cpp L130-L153](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.cpp#L130-L153)

 [native/tests/seal/evaluator.cpp L23-L86](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp#L23-L86)

#### Addition

Adds two ciphertexts by adding the corresponding polynomials modulo the coefficient modulus. Both ciphertexts must have the same encryption parameters, be in the same NTT form, and have the same scale.

```
// Example usage
evaluator.add_inplace(encrypted1, encrypted2); // In-place addition 
evaluator.add(encrypted1, encrypted2, destination); // Adds and stores in destination
evaluator.add_many(encrypteds, destination); // Adds multiple ciphertexts
```

Sources: [native/src/seal/evaluator.cpp L155-L261](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.cpp#L155-L261)

 [native/tests/seal/evaluator.cpp L88-L180](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp#L88-L180)

#### Subtraction

Subtracts one ciphertext from another by subtracting the corresponding polynomials modulo the coefficient modulus. The same restrictions as addition apply.

```
// Example usage
evaluator.sub_inplace(encrypted1, encrypted2); // In-place subtraction
evaluator.sub(encrypted1, encrypted2, destination); // Subtracts and stores in destination
```

Sources: [native/src/seal/evaluator.cpp L263-L350](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.cpp#L263-L350)

 [native/tests/seal/evaluator.cpp L88-L180](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp#L88-L180)

#### Multiplication

Multiplies two ciphertexts, which is one of the most complex operations in homomorphic encryption. The implementation differs based on the encryption scheme (BFV, BGV, or CKKS).

```
// Example usage
evaluator.multiply_inplace(encrypted1, encrypted2); // In-place multiplication
evaluator.multiply(encrypted1, encrypted2, destination); // Multiplies and stores in destination
```

```mermaid
flowchart TD

bfvMultiply["bfv_multiply()"]
start["multiply_inplace()"]
schemeCheck["Check encryption scheme"]
bgvMultiply["bgv_multiply()"]
ckksMultiply["ckks_multiply()"]

    schemeCheck -->|BFV| bfvMultiply
    schemeCheck -->|BGV| bgvMultiply
    schemeCheck -->|CKKS| ckksMultiply
subgraph Homomorphic_Multiplication_Flow ["Homomorphic Multiplication Flow"]
    start
    schemeCheck
    start --> schemeCheck
end

subgraph SchemeSpecific_Implementations ["Scheme-Specific Implementations"]
    bfvMultiply
    bgvMultiply
    ckksMultiply
end
```

Sources: [native/src/seal/evaluator.cpp L352-L708](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.cpp#L352-L708)

 [native/tests/seal/evaluator.cpp L356-L457](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp#L356-L457)

#### Square

Computes the square of a ciphertext, which is optimized compared to multiplying a ciphertext by itself.

```
// Example usage
evaluator.square_inplace(encrypted); // In-place squaring
evaluator.square(encrypted, destination); // Squares and stores in destination
```

Sources: [native/src/seal/evaluator.h L261-L283](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.h#L261-L283)

### Plain Operations

These operations involve both ciphertexts and plaintexts:

#### Plain Addition/Subtraction

Adds or subtracts a plaintext to/from a ciphertext.

```
// Example usage
evaluator.add_plain_inplace(encrypted, plain); // In-place addition with plaintext
evaluator.sub_plain_inplace(encrypted, plain); // In-place subtraction with plaintext
```

Sources: [native/src/seal/evaluator.h L833-L884](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.h#L833-L884)

 [native/tests/seal/evaluator.cpp L520-L561](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp#L520-L561)

#### Plain Multiplication

Multiplies a ciphertext by a plaintext. This is more efficient than multiplying two ciphertexts.

```
// Example usage
evaluator.multiply_plain_inplace(encrypted, plain); // In-place multiplication with plaintext
```

Sources: [native/src/seal/evaluator.h L896-L914](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.h#L896-L914)

## Advanced Homomorphic Operations

### Relinearization

Relinearization is a crucial operation that reduces the size of a ciphertext after multiplication. When two ciphertexts of size K+1 and L+1 are multiplied, the result has size K+L+1. Relinearization can reduce this back to size 2 (minimum size), using relinearization keys.

```
// Example usage
evaluator.relinearize_inplace(encrypted, relin_keys); // In-place relinearization
evaluator.relinearize(encrypted, relin_keys, destination); // Relinearizes and stores in destination
```

```

```

Sources: [native/src/seal/evaluator.h L301-L331](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.h#L301-L331)

 [native/tests/seal/relinkeys.cpp L19-L80](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/relinkeys.cpp#L19-L80)

### Rotation

Rotations enable shifting the encrypted vector elements cyclically. These operations are essential for matrix operations and require Galois keys.

```
// Example usage
evaluator.rotate_vector_inplace(encrypted, steps, galois_keys); // Rotates vector cyclically
evaluator.rotate_rows_inplace(encrypted, steps, galois_keys); // For batched BFV/BGV
evaluator.rotate_columns_inplace(encrypted, galois_keys); // Swaps rows in batched BFV/BGV
```

Sources: [native/src/seal/evaluator.h L1160-L1215](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.h#L1160-L1215)

### Modulus Switching

Modulus switching reduces the coefficient modulus, which is useful for managing noise growth and improving performance.

```
// Example usage
evaluator.mod_switch_to_next_inplace(encrypted); // Switches to next level
evaluator.mod_switch_to_inplace(encrypted, parms_id); // Switches to specific level
```

Sources: [native/src/seal/evaluator.h L348-L415](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.h#L348-L415)

## Scheme-Specific Implementations

SEAL supports three homomorphic encryption schemes: BFV, BGV, and CKKS. Each has specialized implementations for operations.

### BFV Operations

The BFV scheme provides exact integer arithmetic. Its multiplication implementation uses the BEHZ approach with RNS (Residue Number System) optimization.

```mermaid
flowchart TD

behz1["Step 1: Lift to extended base"]
behz2["Step 2: Montgomery reduction"]
behz3["Step 3: Transform to NTT form"]
behz4["Step 4: Dyadic multiplication"]
behz5["Step 5: Transform from NTT form"]
behz6["Step 6: Multiply by plain_modulus"]
behz7["Step 7: Divide by q and floor"]
behz8["Step 8: Shenoy-Kumaresan conversion"]
subgraph BFV_Multiplication_Steps ["BFV Multiplication Steps"]
    behz1
    behz2
    behz3
    behz4
    behz5
    behz6
    behz7
    behz8
    behz1 --> behz2
    behz2 --> behz3
    behz3 --> behz4
    behz4 --> behz5
    behz5 --> behz6
    behz6 --> behz7
    behz7 --> behz8
end
```

Sources: [native/src/seal/evaluator.cpp L395-L567](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.cpp#L395-L567)

### BGV Operations

The BGV scheme is similar to BFV but handles the correction factor during operations, particularly in addition, subtraction, and multiplication.

Sources: [native/src/seal/evaluator.cpp L710-L832](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.cpp#L710-L832)

 [native/tests/seal/evaluator.cpp L182-L246](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp#L182-L246)

### CKKS Operations

The CKKS scheme provides approximate arithmetic on real or complex numbers. It operates in the NTT domain by default and manages scaling automatically.

```mermaid
flowchart TD

ckks1["Check inputs are in NTT form"]
ckks2["Perform dyadic multiplication"]
ckks3["Update scale (multiply input scales)"]
ckks4["Check if scale is within bounds"]
subgraph CKKS_Multiplication_Steps ["CKKS Multiplication Steps"]
    ckks1
    ckks2
    ckks3
    ckks4
    ckks1 --> ckks2
    ckks2 --> ckks3
    ckks3 --> ckks4
end
```

Sources: [native/src/seal/evaluator.cpp L569-L708](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.cpp#L569-L708)

 [native/tests/seal/evaluator.cpp L356-L457](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/evaluator.cpp#L356-L457)

## Iterator System for Polynomial Operations

SEAL uses a custom iterator system to efficiently process polynomial data structures. This system is extensively used in homomorphic operations.

```mermaid
flowchart TD

PolyIter["PolyIter"]
RNSIter["RNSIter"]
CoeffIter["CoeffIter"]
Coeff["uint64_t&"]
SEAL_ITERATE["SEAL_ITERATE macro"]
PolyOps["polynomial operations"]
RNSOps["RNS component operations"]
CoeffOps["coefficient operations"]

    PolyOps -->|uses| PolyIter
    RNSOps -->|uses| RNSIter
    CoeffOps -->|uses| CoeffIter
subgraph Iterator_Usage_in_Operations ["Iterator Usage in Operations"]
    SEAL_ITERATE
    PolyOps
    RNSOps
    CoeffOps
end

subgraph SEAL_Iterator_Hierarchy ["SEAL Iterator Hierarchy"]
    PolyIter
    RNSIter
    CoeffIter
    Coeff
    PolyIter -->|dereference| RNSIter
    RNSIter -->|dereference| CoeffIter
    CoeffIter -->|dereference| Coeff
end
```

Sources: [native/src/seal/util/iterator.h L20-L286](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/util/iterator.h#L20-L286)

 [native/tests/seal/util/iterator.cpp L20-L557](https://github.com/microsoft/SEAL/blob/7a931d55/native/tests/seal/util/iterator.cpp#L20-L557)

## Performance Considerations

### Memory Management

The `Evaluator` uses `MemoryPoolHandle` for dynamic memory allocation during operations, which can significantly impact performance:

```
// Default memory pool is used if not specified
evaluator.multiply_inplace(encrypted1, encrypted2); // Uses default pool
evaluator.multiply_inplace(encrypted1, encrypted2, custom_pool); // Uses custom pool
```

Sources: [native/src/seal/evaluator.h L214-L216](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.h#L214-L216)

### Optimization Techniques

1. **Lazy reduction**: Certain operations postpone modular reductions to minimize their number.
2. **NTT optimizations**: Fast polynomial multiplication using the Number Theoretic Transform.
3. **RNS representation**: Enables working with smaller moduli instead of large integers.
4. **Specialized algorithms**: Like the BEHZ approach for BFV multiplication.

Sources: [native/src/seal/evaluator.cpp L395-L567](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.cpp#L395-L567)

## Summary

The `Evaluator` class provides a comprehensive suite of homomorphic operations that enable computations on encrypted data. These operations are optimized for different encryption schemes (BFV, BGV, CKKS) and use sophisticated mathematical techniques to achieve efficient homomorphic computation.

For simple applications, the basic arithmetic operations (addition, multiplication) are typically sufficient. For more complex applications, advanced operations like relinearization and rotation are essential for managing ciphertext growth and enabling vector/matrix operations.

Sources: [native/src/seal/evaluator.h L20-L73](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.h#L20-L73)

 [native/src/seal/evaluator.cpp L121-L129](https://github.com/microsoft/SEAL/blob/7a931d55/native/src/seal/evaluator.cpp#L121-L129)