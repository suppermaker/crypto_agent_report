# Quick Start Tutorial

> **Relevant source files**
> * [native/examples/1_bfv_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp)
> * [native/examples/2_encoders.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp)
> * [native/examples/3_levels.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp)
> * [native/examples/examples.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp)
> * [native/examples/examples.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.h)
> * [native/src/seal/context.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.cpp)
> * [native/src/seal/context.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h)
> * [native/src/seal/decryptor.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp)
> * [native/src/seal/decryptor.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.h)
> * [native/src/seal/encryptor.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.cpp)
> * [native/src/seal/encryptor.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.h)
> * [native/src/seal/keygenerator.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp)
> * [native/src/seal/keygenerator.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.h)
> * [native/src/seal/util/rlwe.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.cpp)
> * [native/src/seal/util/rlwe.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/rlwe.h)
> * [native/src/seal/util/scalingvariant.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/scalingvariant.cpp)
> * [native/src/seal/util/scalingvariant.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/scalingvariant.h)

## Purpose and Scope

This tutorial provides a hands-on walkthrough of the basic Microsoft SEAL workflow using the BFV encryption scheme. You will learn how to set encryption parameters, generate keys, encrypt data, perform homomorphic computations, and decrypt results. The tutorial focuses on a minimal working example to get you started quickly.

For detailed explanations of encryption parameters and SEALContext validation, see [Encryption Parameters and SEALContext](/pfsongzw/SEAL/3.1-encryption-parameters-and-sealcontext). For scheme comparisons and advanced usage, see [Homomorphic Encryption Schemes](/pfsongzw/SEAL/3.2-homomorphic-encryption-schemes). For information on building and installing SEAL, see [Building and Installing SEAL](/pfsongzw/SEAL/2.1-building-and-installing-seal).

## Basic Workflow Overview

The following diagram illustrates the complete workflow for performing encrypted computation with Microsoft SEAL:

```mermaid
flowchart TD

Step1["Step 1: Configure EncryptionParametersSet scheme, poly_modulus_degree,coeff_modulus, plain_modulus"]
Step2["Step 2: Create SEALContextValidates parameters and buildsmodulus switching chain"]
Step3["Step 3: Generate KeysKeyGenerator → SecretKey, PublicKey,RelinKeys, GaloisKeys"]
Step4["Step 4: Create Helper ObjectsEncryptor, Evaluator, Decryptor"]
Step5["Step 5: Encode DataCreate Plaintext from raw data"]
Step6["Step 6: EncryptEncryptor.encrypt() → Ciphertext"]
Step7["Step 7: Compute on Encrypted DataEvaluator.add(), multiply(), square(),relinearize()"]
Step8["Step 8: Decrypt ResultDecryptor.decrypt() → Plaintext"]
Step9["Step 9: Decode ResultExtract raw data from Plaintext"]

    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Step7
    Step7 --> Step8
    Step8 --> Step9
```

Sources: [native/examples/1_bfv_basics.cpp L43-L249](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L43-L249)

## Step 1: Configure Encryption Parameters

Create an `EncryptionParameters` object for the BFV scheme and set three critical parameters:

```mermaid
flowchart TD

EP["EncryptionParametersscheme_type::bfv"]
P1["poly_modulus_degreePower of 2: 4096, 8192, etc.Larger = more computation capability"]
P2["coeff_modulusProduct of prime numbersLarger = more noise budget"]
P3["plain_modulusPlaintext space sizeMust be coprime to coeff_modulus"]

    EP --> P1
    EP --> P2
    EP --> P3
```

**Code Example Pattern:**

```
EncryptionParameters parms(scheme_type::bfv);
parms.set_poly_modulus_degree(4096);
parms.set_coeff_modulus(CoeffModulus::BFVDefault(4096));
parms.set_plain_modulus(1024);
```

Key constraints:

* `poly_modulus_degree` must be a power of 2 (typically 4096-32768)
* Total `coeff_modulus` bit length must not exceed `CoeffModulus::MaxBitCount(poly_modulus_degree)`
* For 4096, maximum is 109 bits; for 8192, maximum is 218 bits
* `plain_modulus` determines plaintext data range and noise consumption

Sources: [native/examples/1_bfv_basics.cpp L43-L120](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L43-L120)

 [native/src/seal/context.cpp L135-L254](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.cpp#L135-L254)

## Step 2: Create SEALContext

The `SEALContext` validates parameters and performs precomputations:

```mermaid
flowchart TD

EP["EncryptionParameters"]
SC["SEALContext"]
Valid["Parameters Valid?"]
Chain["Modulus Switching ChainLevel 4 (key level)Level 3 (first data level)Level 2Level 1Level 0"]
Precomp["Precomputations:- NTT tables- RNS tools- Galois tools"]
Error["Throws exception orsets parameter_error flag"]

    EP --> SC
    SC --> Valid
    Valid --> Chain
    Valid --> Precomp
    Valid --> Error
```

**Code Example Pattern:**

```
SEALContext context(parms);
if (!context.parameters_set()) {
    cout << "Error: " << context.parameter_error_message() << endl;
}
```

The context automatically creates a chain of parameter sets with decreasing coefficient modulus sizes, enabling efficient modulus switching during computation.

Sources: [native/examples/1_bfv_basics.cpp L127-L140](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L127-L140)

 [native/src/seal/context.cpp L455-L523](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.cpp#L455-L523)

## Step 3: Generate Cryptographic Keys

Use `KeyGenerator` to create keys required for encryption and homomorphic operations:

```mermaid
flowchart TD

KG["KeyGenerator(context)"]
SK["SecretKeyPrivate decryption keyTernary polynomial"]
PK["PublicKeyFor encryption2-component ciphertext"]
RK["RelinKeysFor relinearizationReduces ciphertext size"]
GK["GaloisKeysFor rotationsOptional, not needed initially"]

    KG --> SK
    KG --> PK
    KG --> RK
    KG --> GK
```

**Code Example Pattern:**

```
KeyGenerator keygen(context);
SecretKey secret_key = keygen.secret_key();

PublicKey public_key;
keygen.create_public_key(public_key);

RelinKeys relin_keys;
keygen.create_relin_keys(relin_keys);
```

The secret key is automatically generated as a ternary polynomial (coefficients in {-1, 0, 1}). The public key is derived by encrypting zero with the secret key.

Sources: [native/examples/1_bfv_basics.cpp L162-L166](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L162-L166)

 [native/examples/1_bfv_basics.cpp L354-L356](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L354-L356)

 [native/src/seal/keygenerator.cpp L21-L91](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.cpp#L21-L91)

## Step 4: Create Helper Objects

Create `Encryptor`, `Evaluator`, and `Decryptor` instances:

```mermaid
flowchart TD

CTX["SEALContext"]
PK["PublicKey"]
SK["SecretKey"]
ENC["Encryptorcontext + public_key"]
EVAL["Evaluatorcontext only"]
DEC["Decryptorcontext + secret_key"]

    CTX --> ENC
    CTX --> EVAL
    CTX --> DEC
    PK --> ENC
    SK --> DEC
```

**Code Example Pattern:**

```
Encryptor encryptor(context, public_key);
Evaluator evaluator(context);
Decryptor decryptor(context, secret_key);
```

Note that `Evaluator` only needs the context - it performs operations on encrypted data without access to any keys.

Sources: [native/examples/1_bfv_basics.cpp L173-L187](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L173-L187)

 [native/src/seal/encryptor.cpp L20-L86](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.cpp#L20-L86)

 [native/src/seal/decryptor.cpp L54-L76](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp#L54-L76)

## Step 5: Encode and Encrypt Data

Transform raw data into a `Plaintext` and then encrypt it into a `Ciphertext`:

```mermaid
flowchart TD

Raw["Raw Datauint64_t x = 6"]
PT["PlaintextPolynomial representationHex string: '6'"]
CT["Ciphertext2-polynomial ciphertextsize = 2"]

    Raw --> PT
    PT --> CT
```

**Code Example Pattern:**

```
// Create plaintext from integer value
uint64_t x = 6;
Plaintext x_plain(uint64_to_hex_string(x));

// Encrypt the plaintext
Ciphertext x_encrypted;
encryptor.encrypt(x_plain, x_encrypted);

// Fresh ciphertext has size 2
cout << "Size: " << x_encrypted.size() << endl;  // Outputs: 2
cout << "Noise budget: " << decryptor.invariant_noise_budget(x_encrypted) 
     << " bits" << endl;
```

A freshly encrypted ciphertext always has size 2 (two polynomials) and contains maximum noise budget determined by the parameters.

Sources: [native/examples/1_bfv_basics.cpp L212-L241](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L212-L241)

 [native/src/seal/encryptor.cpp L176-L317](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.cpp#L176-L317)

## Step 6: Perform Homomorphic Operations

The `Evaluator` class provides methods for computing on encrypted data:

### Basic Operations

| Operation | Method | Noise Cost | Size Change |
| --- | --- | --- | --- |
| Addition | `add()`, `add_plain()` | ~1-2 bits | None |
| Subtraction | `sub()`, `sub_plain()` | ~1-2 bits | None |
| Multiplication | `multiply()`, `multiply_plain()` | ~log₂(plain_modulus) bits | 2 → 3 |
| Squaring | `square()` | ~log₂(plain_modulus) bits | 2 → 3 |
| Relinearization | `relinearize()` | Moderate | 3 → 2 |

**Example: Computing (x² + 1):**

```
// Compute x²
Ciphertext x_squared;
evaluator.square(x_encrypted, x_squared);
cout << "Size after squaring: " << x_squared.size() << endl;  // Size = 3

// Add plaintext constant
Plaintext plain_one("1");
evaluator.add_plain_inplace(x_squared, plain_one);

// Decrypt and verify
Plaintext result;
decryptor.decrypt(x_squared, result);
```

Sources: [native/examples/1_bfv_basics.cpp L270-L295](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L270-L295)

### Multiplication and Size Growth

Multiplication increases ciphertext size from 2 to 3 polynomials:

```mermaid
flowchart TD

CT1["Ciphertext 1size = 2"]
CT2["Ciphertext 2size = 2"]
Result["Resultsize = 3High noise consumption"]
Relin["After relinearize()size = 2Restored to normal size"]
Multiply["Evaluator.multiply()"]
Relinearize["Evaluator.relinearize()Uses RelinKeys"]

    CT1 --> Multiply
    CT2 --> Multiply
    Multiply --> Result
    Result --> Relinearize
    Relinearize --> Relin
```

**Code Example Pattern:**

```
// Multiply two ciphertexts
Ciphertext result;
evaluator.multiply(ct1, ct2, result);
cout << "Size: " << result.size() << endl;  // Size = 3

// Relinearize to reduce size back to 2
evaluator.relinearize_inplace(result, relin_keys);
cout << "Size: " << result.size() << endl;  // Size = 2
```

**Why relinearize?** Size-3 ciphertexts consume much more noise budget in subsequent operations and are computationally expensive. Always relinearize after multiplication.

Sources: [native/examples/1_bfv_basics.cpp L329-L380](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L329-L380)

## Step 7: Decrypt and Verify

Decrypt the result and extract the plaintext value:

```
Plaintext decrypted_result;
decryptor.decrypt(encrypted_result, decrypted_result);
cout << "Result: 0x" << decrypted_result.to_string() << endl;
```

Decryption requires:

* The ciphertext must have non-zero noise budget
* The ciphertext must be in the correct NTT form (non-NTT for BFV)
* The secret key must match the one used for key generation

Sources: [native/examples/1_bfv_basics.cpp L247-L250](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L247-L250)

 [native/src/seal/decryptor.cpp L78-L152](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp#L78-L152)

## Understanding Noise Budget

The noise budget is critical for correct decryption:

```mermaid
flowchart TD

Fresh["Fresh Ciphertext~54 bits noise budget"]
Add["After Addition~53 bits-1 bit"]
Mult1["After Multiplication~40 bits-14 bits"]
Mult2["After Another Multiplication~20 bits-20 bits"]
Zero["Noise Budget = 0Decryption FAILS"]

    Fresh --> Add
    Add --> Mult1
    Mult1 --> Mult2
    Mult2 --> Zero
```

**Checking Noise Budget:**

```
int budget = decryptor.invariant_noise_budget(encrypted);
cout << "Noise budget: " << budget << " bits" << endl;

if (budget == 0) {
    cout << "WARNING: Cannot decrypt correctly!" << endl;
}
```

**Key Points:**

* Fresh ciphertext noise budget depends on parameters (typically 40-60 bits)
* Addition costs ~1-2 bits
* Multiplication costs ~log₂(plain_modulus) + overhead
* When budget reaches 0, decryption produces garbage
* Use larger `coeff_modulus` for more initial noise budget
* Use modulus switching to manage noise (see [Noise Budget and Modulus Switching](/pfsongzw/SEAL/3.3-noise-budget-and-modulus-switching))

Sources: [native/examples/1_bfv_basics.cpp L238-L241](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L238-L241)

 [native/examples/1_bfv_basics.cpp L285-L286](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L285-L286)

 [native/src/seal/decryptor.cpp L383-L460](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.cpp#L383-L460)

## Complete Example: Computing 4(x² + 1)(x + 1)²

This example demonstrates a realistic computation with proper noise management:

```mermaid
flowchart TD

X["Input: x = 6"]
X2["Compute x²square() + relinearize()"]
X2P1["Add 1: x² + 1add_plain()"]
XP1["Compute x + 1add_plain()"]
XP1S["Square: (x + 1)²square() + relinearize()"]
Mult4["Multiply by 4multiply_plain()"]
Final["Final multiplymultiply() + relinearize()"]
Result["Result: 4(x² + 1)(x + 1)²= 2116 when x = 6"]

    X --> X2
    X2 --> X2P1
    X --> XP1
    XP1 --> XP1S
    X2P1 --> Mult4
    Mult4 --> Final
    XP1S --> Final
    Final --> Result
```

**Optimized Implementation:**

```
// Step 1: Compute (x² + 1)
Ciphertext x_squared;
evaluator.square(x_encrypted, x_squared);
evaluator.relinearize_inplace(x_squared, relin_keys);

Plaintext plain_one("1");
Ciphertext x_sq_plus_one;
evaluator.add_plain(x_squared, plain_one, x_sq_plus_one);

// Step 2: Compute (x + 1)²
Ciphertext x_plus_one_sq;
evaluator.add_plain(x_encrypted, plain_one, x_plus_one_sq);
evaluator.square_inplace(x_plus_one_sq);
evaluator.relinearize_inplace(x_plus_one_sq, relin_keys);

// Step 3: Multiply by 4
Plaintext plain_four("4");
evaluator.multiply_plain_inplace(x_sq_plus_one, plain_four);

// Step 4: Final multiplication
Ciphertext result;
evaluator.multiply(x_sq_plus_one, x_plus_one_sq, result);
evaluator.relinearize_inplace(result, relin_keys);

// Verify noise budget is non-zero
cout << "Noise budget: " 
     << decryptor.invariant_noise_budget(result) << " bits" << endl;

// Decrypt
Plaintext plain_result;
decryptor.decrypt(result, plain_result);
```

**Why this order?**

* Minimizes multiplicative depth to 2
* Relinearizes after each multiplication to keep ciphertext size small
* Multiplies by plaintext constant (cheap) before ciphertext multiplication (expensive)

Sources: [native/examples/1_bfv_basics.cpp L361-L410](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L361-L410)

## Key API Classes Summary

| Class | Purpose | Constructor Requirements |
| --- | --- | --- |
| `EncryptionParameters` | Configure scheme and parameters | Scheme type |
| `SEALContext` | Validate parameters and precompute | `EncryptionParameters` |
| `KeyGenerator` | Generate cryptographic keys | `SEALContext` |
| `Encryptor` | Encrypt plaintexts | `SEALContext`, `PublicKey` or `SecretKey` |
| `Evaluator` | Perform homomorphic operations | `SEALContext` |
| `Decryptor` | Decrypt ciphertexts | `SEALContext`, `SecretKey` |
| `Plaintext` | Unencrypted polynomial data | Optional: hex string or integer |
| `Ciphertext` | Encrypted data | Created by `Encryptor` |

Sources: [native/src/seal/context.h L250-L623](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/context.h#L250-L623)

 [native/src/seal/keygenerator.h L30-L379](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/keygenerator.h#L30-L379)

 [native/src/seal/encryptor.h L47-L393](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptor.h#L47-L393)

 [native/src/seal/decryptor.h L50-L135](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/decryptor.h#L50-L135)

## Common Patterns and Best Practices

### Pattern 1: In-place vs. Output Operations

```
// Output version (creates new object)
evaluator.square(input, output);

// In-place version (modifies input)
evaluator.square_inplace(input);
```

Both patterns are available for most operations. Use in-place to save memory allocation.

### Pattern 2: Always Relinearize After Multiplication

```
// WRONG - size keeps growing
evaluator.multiply_inplace(ct1, ct2);  // size: 2 → 3
evaluator.multiply_inplace(ct1, ct3);  // size: 3 → 5
evaluator.multiply_inplace(ct1, ct4);  // size: 5 → 9

// CORRECT - maintain size 2
evaluator.multiply_inplace(ct1, ct2);     // size: 2 → 3
evaluator.relinearize_inplace(ct1, relin_keys);  // size: 3 → 2
evaluator.multiply_inplace(ct1, ct3);     // size: 2 → 3
evaluator.relinearize_inplace(ct1, relin_keys);  // size: 3 → 2
```

### Pattern 3: Check Parameters Before Long Computation

```
SEALContext context(parms);
if (!context.parameters_set()) {
    cerr << "Invalid parameters: " 
         << context.parameter_error_message() << endl;
    return;
}
```

### Pattern 4: Monitor Noise Budget

```
auto budget = decryptor.invariant_noise_budget(encrypted);
if (budget < 10) {
    cerr << "WARNING: Low noise budget - consider modulus switching" 
         << endl;
}
```

Sources: [native/examples/1_bfv_basics.cpp L273-L410](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L273-L410)

## Next Steps

After mastering this basic workflow, explore:

* **[Encoders - Data Encoding](/pfsongzw/SEAL/4.4-encoders-data-encoding)**: Learn about `BatchEncoder` for SIMD-style parallel operations on vectors of integers
* **[Evaluator - Homomorphic Operations](/pfsongzw/SEAL/4.3-evaluator-homomorphic-operations)**: Explore advanced operations like rotation and modulus switching
* **[Noise Budget and Modulus Switching](/pfsongzw/SEAL/3.3-noise-budget-and-modulus-switching)**: Understand how to manage noise for deeper computations
* **[CKKS scheme](/pfsongzw/SEAL/3.2-homomorphic-encryption-schemes)**: Learn about approximate arithmetic on real/complex numbers

The complete working example is available at [native/examples/1_bfv_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp)

Sources: [native/examples/examples.cpp L10-L105](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp#L10-L105)

 [native/examples/1_bfv_basics.cpp L1-L686](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp#L1-L686)