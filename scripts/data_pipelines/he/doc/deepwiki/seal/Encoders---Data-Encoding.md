# Encoders - Data Encoding

> **Relevant source files**
> * [native/examples/1_bfv_basics.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/1_bfv_basics.cpp)
> * [native/examples/2_encoders.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp)
> * [native/examples/3_levels.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/3_levels.cpp)
> * [native/examples/examples.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.cpp)
> * [native/examples/examples.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/examples.h)
> * [native/src/seal/batchencoder.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.cpp)
> * [native/src/seal/batchencoder.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.h)
> * [native/src/seal/ciphertext.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.cpp)
> * [native/src/seal/ciphertext.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ciphertext.h)
> * [native/src/seal/ckks.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckks.cpp)
> * [native/src/seal/ckks.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckks.h)
> * [native/src/seal/encryptionparams.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.cpp)
> * [native/src/seal/encryptionparams.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/encryptionparams.h)
> * [native/src/seal/kswitchkeys.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/kswitchkeys.h)
> * [native/src/seal/plaintext.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/plaintext.h)
> * [native/src/seal/publickey.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/publickey.h)
> * [native/src/seal/secretkey.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/secretkey.h)
> * [native/src/seal/serialization.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.cpp)
> * [native/src/seal/serialization.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/serialization.h)
> * [native/src/seal/util/streambuf.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/util/streambuf.h)

## Purpose and Scope

This document describes the encoder classes in Microsoft SEAL, which convert user-provided data (integers, real numbers, or complex numbers) into plaintext polynomials suitable for encryption. Encoders enable SIMD (Single Instruction, Multiple Data) parallelism by packing multiple values into a single plaintext polynomial, allowing homomorphic operations to be performed on all values simultaneously.

This page covers the public-facing API of encoder classes. For information about encryption parameters that must be configured before using encoders, see [Encryption Parameters and SEALContext](/pfsongzw/SEAL/3.1-encryption-parameters-and-sealcontext). For information about how encoded plaintexts are encrypted and operated on, see [Encryptor and Decryptor](/pfsongzw/SEAL/4.1-encryptor-and-decryptor) and [Evaluator - Homomorphic Operations](/pfsongzw/SEAL/4.3-evaluator-homomorphic-operations).

**Key Classes Documented:**

* `BatchEncoder`: Encodes integer vectors for BFV and BGV schemes
* `CKKSEncoder`: Encodes real/complex number vectors for CKKS scheme

Sources: [native/src/seal/batchencoder.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.h)

 [native/src/seal/ckks.h](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckks.h)

 [native/examples/2_encoders.cpp](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp)

## Encoding Workflow

The encoding process transforms user data into plaintext polynomials through scheme-specific transformations. The diagram below shows the complete workflow from user data to encrypted ciphertext:

```mermaid
flowchart TD

subgraph Ciphertext ["Ciphertext"]
end

subgraph Encryption_Layer ["Encryption Layer"]
end

subgraph Plaintext_Representation ["Plaintext Representation"]
end

subgraph Encoder_Layer ["Encoder Layer"]
end

subgraph User_Data ["User Data"]
end

INT["Integer Vector(uint64_t or int64_t)"]
REAL["Real/Complex Vector(double or complex<double>)"]
BATCH["BatchEncoder::encode()BFV/BGV schemesslots_ = poly_modulus_degree"]
CKKS["CKKSEncoder::encode()CKKS schemeslots_ = poly_modulus_degree/2"]
PT["Plaintextpolynomial coefficientsparms_id, scale"]
ENC["Encryptor::encrypt()"]
CT["Ciphertextencrypted polynomial(s)"]

    INT --> BATCH
    REAL --> CKKS
    BATCH --> PT
    CKKS --> PT
    PT --> ENC
    ENC --> CT
```

**Encoding Direction:**

* **encode()**: User data → Plaintext polynomial
* **decode()**: Plaintext polynomial → User data (after decryption)

Sources: [native/src/seal/batchencoder.h L16-L51](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.h#L16-L51)

 [native/src/seal/ckks.h L84-L105](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckks.h#L84-L105)

 [native/examples/2_encoders.cpp L30-L204](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L30-L204)

## BatchEncoder (BFV and BGV Schemes)

### Overview

`BatchEncoder` enables SIMD-style batching for the BFV and BGV schemes by representing plaintext polynomials as 2-by-(N/2) matrices of integers modulo the plaintext modulus. This allows homomorphic operations to be performed element-wise on all matrix entries simultaneously.

**Requirements:**

* Scheme must be `scheme_type::bfv` or `scheme_type::bgv`
* Plaintext modulus must be a prime congruent to 1 modulo 2N (where N is `poly_modulus_degree`)
* Can be created using `PlainModulus::Batching(poly_modulus_degree, bit_size)`

Sources: [native/src/seal/batchencoder.h L16-L51](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.h#L16-L51)

 [native/src/seal/batchencoder.cpp L17-L48](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.cpp#L17-L48)

### Slot Layout and Matrix Representation

```mermaid
flowchart TD

subgraph Plaintext_Polynomial ["Plaintext Polynomial"]
end

subgraph BatchEncoder_Internals ["BatchEncoder Internals"]
end

subgraph Flattened_Vector_Input ["Flattened Vector Input"]
end

subgraph Conceptual_Matrix_View ["Conceptual Matrix View"]
end

MAT["2-by-(N/2) MatrixRow 0: slots[0] to slots[N/2-1]Row 1: slots[N/2] to slots[N-1]"]
VEC["vector<uint64_t> values_matrixsize: up to N slotsvalues[0...N/2-1]: first rowvalues[N/2...N-1]: second row"]
MAP["matrix_reps_index_map_maps matrix positionsto polynomial coefficients"]
ROOTS["roots_of_unity_primitive 2N-th rootsof unity mod plain_modulus"]
POLY["Plaintext::data()coefficients[0...N-1]in NTT domainparms_id = parms_id_zero"]

    VEC --> MAP
    MAP --> POLY
    ROOTS --> POLY
    MAT --> VEC
```

**Slot Count:** `slot_count() = poly_modulus_degree` (N slots total)

**Matrix Layout:**

* First N/2 elements of input vector → First row of matrix
* Last N/2 elements of input vector → Second row of matrix

Sources: [native/src/seal/batchencoder.h L16-L51](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.h#L16-L51)

 [native/src/seal/batchencoder.cpp L64-L88](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.cpp#L64-L88)

 [native/examples/2_encoders.cpp L95-L118](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L95-L118)

### BatchEncoder API Methods

| Method | Parameters | Description |
| --- | --- | --- |
| `BatchEncoder(context)` | `const SEALContext &context` | Constructs encoder; validates batching is enabled |
| `encode(values, destination)` | `const vector<uint64_t> &values``Plaintext &destination` | Encodes unsigned integer vector |
| `encode(values, destination)` | `const vector<int64_t> &values``Plaintext &destination` | Encodes signed integer vector (converted to modular form) |
| `encode(values, destination)` | `gsl::span<const uint64_t> values``Plaintext &destination` | Encodes from span (if SEAL_USE_MSGSL defined) |
| `decode(plain, destination)` | `const Plaintext &plain``vector<uint64_t> &destination` | Decodes to unsigned integer vector |
| `decode(plain, destination)` | `const Plaintext &plain``vector<int64_t> &destination` | Decodes to signed integer vector |
| `slot_count()` | none | Returns number of slots (N) |

**Key Properties:**

* Input vector size must be ≤ `slot_count()`
* Values must be < `plain_modulus` for unsigned encoding
* Values must be in range [-plain_modulus/2, plain_modulus/2] for signed encoding
* Unused slots are zero-filled

Sources: [native/src/seal/batchencoder.h L54-L166](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.h#L54-L166)

 [native/src/seal/batchencoder.cpp L110-L193](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.cpp#L110-L193)

### Internal Transformation

The encoding process involves these steps:

```mermaid
flowchart TD

INPUT["Input Vectorvalues_matrix"]
REORDER["Reorder usingmatrix_reps_index_map_"]
INVNTT["Inverse NTTinverse_ntt_negacyclic_harvey()"]
OUTPUT["Plaintext polynomialcoefficients"]

    INPUT --> REORDER
    REORDER --> INVNTT
    INVNTT --> OUTPUT
```

**Transformation Details:**

1. Map matrix positions to polynomial coefficients using `matrix_reps_index_map_` ([batchencoder.cpp L64-L88](https://github.com/pfsongzw/SEAL/blob/c9c807c3/batchencoder.cpp#L64-L88)

)
2. Apply inverse negacyclic NTT transform using `plain_ntt_tables` ([batchencoder.cpp

148](https://github.com/pfsongzw/SEAL/blob/c9c807c3/batchencoder.cpp#L148-L148)

)
3. Result is polynomial in coefficient form (not NTT form)

Sources: [native/src/seal/batchencoder.cpp L110-L149](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.cpp#L110-L149)

 [native/src/seal/batchencoder.cpp L64-L88](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.cpp#L64-L88)

## CKKSEncoder (CKKS Scheme)

### Overview

`CKKSEncoder` encodes real or complex number vectors into plaintext polynomials for the CKKS scheme, which supports approximate arithmetic on encrypted floating-point data. The encoder uses N/2 slots for complex values (or treats real values as complex with zero imaginary parts).

**Requirements:**

* Scheme must be `scheme_type::ckks`
* Plaintext modulus is not used (should be 0)
* Scale parameter must be provided during encoding

Sources: [native/src/seal/ckks.h L84-L106](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckks.h#L84-L106)

 [native/src/seal/ckks.cpp L13-L73](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckks.cpp#L13-L73)

### Slot Layout for CKKS

```mermaid
flowchart TD

subgraph Plaintext_Result ["Plaintext Result"]
end

subgraph Encoding_Process ["Encoding Process"]
end

subgraph Slot_Capacity ["Slot Capacity"]
end

subgraph Input_Data_Types ["Input Data Types"]
end

REAL["vector<double>real numbers"]
COMPLEX["vector<complex<double>>complex numbers"]
SINGLE["single double orcomplex<double> value"]
SLOTS["N/2 complex slotswhere N = poly_modulus_degree"]
FFT["Inverse FFT (DFT)complex to polynomial"]
SCALE["Multiply by scalescale / (2*N)"]
ROUND["Round to integersper coeff_modulus prime"]
PTCKKS["Plaintext in NTT formparms_id setscale stored"]

    REAL --> SLOTS
    COMPLEX --> SLOTS
    SINGLE --> SLOTS
    SLOTS --> FFT
    FFT --> SCALE
    SCALE --> ROUND
    ROUND --> PTCKKS
```

**Slot Count:** `slot_count() = poly_modulus_degree / 2` (N/2 complex slots)

**Scale Parameter:**

* Determines encoding precision
* Typical values: 2^30 to 2^60
* Must be positive and fit within `total_coeff_modulus_bit_count`
* Scale is stored in `Plaintext::scale()` field

Sources: [native/src/seal/ckks.h L106-L442](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckks.h#L106-L442)

 [native/src/seal/ckks.cpp L75-L214](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckks.cpp#L75-L214)

### CKKSEncoder API Methods

| Method | Parameters | Description |
| --- | --- | --- |
| `CKKSEncoder(context)` | `const SEALContext &context` | Constructs encoder for CKKS scheme |
| `encode(values, parms_id, scale, destination, pool)` | `const vector<T> &values``parms_id_type parms_id``double scale``Plaintext &destination``MemoryPoolHandle pool` | Encodes vector at specific level |
| `encode(values, scale, destination, pool)` | `const vector<T> &values``double scale``Plaintext &destination``MemoryPoolHandle pool` | Encodes vector at top level |
| `encode(value, parms_id, scale, destination, pool)` | `double value``parms_id_type parms_id``double scale``Plaintext &destination``MemoryPoolHandle pool` | Encodes single real value (fills all slots) |
| `encode(value, parms_id, scale, destination, pool)` | `complex<double> value``parms_id_type parms_id``double scale``Plaintext &destination``MemoryPoolHandle pool` | Encodes single complex value |
| `encode(value, parms_id, destination)` | `int64_t value``parms_id_type parms_id``Plaintext &destination` | Encodes integer without scaling |
| `decode(plain, destination, pool)` | `const Plaintext &plain``vector<T> &destination``MemoryPoolHandle pool` | Decodes to vector (resizes to N/2) |
| `slot_count()` | none | Returns number of slots (N/2) |

**Template Parameter T:** Must be `double` or `std::complex<double>`

**Key Properties:**

* Input vector size must be ≤ `slot_count()`
* Unused slots are zero-filled
* Scale must be positive and not too large
* Result plaintext is in NTT form with `parms_id` set

Sources: [native/src/seal/ckks.h L112-L441](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckks.h#L112-L441)

 [native/examples/2_encoders.cpp L206-L300](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L206-L300)

### CKKS Encoding Transformation

```mermaid
flowchart TD

VALUES["Input: values[0...k]k ≤ N/2"]
CONJ["Create conjugate pairsconj_values[0...2N-1]using matrix_reps_index_map_"]
IFFT["Inverse FFTfft_handler_.transform_from_rev()with scale factor: scale/(2*N)"]
DECOMP["Decompose to RNSper coeff_modulus primeusing Barrett reduction"]
PLAINTEXT["Plaintext in NTT formcoeff_modulus_size polynomials"]

    VALUES --> CONJ
    CONJ --> IFFT
    IFFT --> DECOMP
    DECOMP --> PLAINTEXT
```

**Encoding Steps:**

1. Map complex values to conjugate pairs using `matrix_reps_index_map_` ([ckks.cpp L75-L214](https://github.com/pfsongzw/SEAL/blob/c9c807c3/ckks.cpp#L75-L214)

 line 497-499)
2. Apply inverse FFT with scaling factor ([ckks.cpp

502](https://github.com/pfsongzw/SEAL/blob/c9c807c3/ckks.cpp#L502-L502)

)
3. Round to integers and decompose per modulus prime using Barrett reduction ([ckks.cpp L529-L580](https://github.com/pfsongzw/SEAL/blob/c9c807c3/ckks.cpp#L529-L580)

)
4. Set `parms_id` and `scale` in destination plaintext

**Decoding Steps:**

1. Compose from RNS representation
2. Apply forward FFT
3. Extract complex values from conjugate pairs

Sources: [native/src/seal/ckks.h L443-L642](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckks.h#L443-L642)

 [native/src/seal/ckks.cpp L75-L214](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckks.cpp#L75-L214)

## Encoder Construction and Validation

### Construction Requirements

Both encoder classes require a valid `SEALContext` during construction:

```mermaid
flowchart TD

PARAMS["EncryptionParametersscheme, poly_modulus_degree,coeff_modulus, plain_modulus"]
CTX["SEALContextvalidates parameters"]
QUAL["ContextData::qualifiers()parameters_set = trueusing_batching flag"]
BATCH["BatchEncoder constructorchecks qualifiers.using_batching"]
CKKS["CKKSEncoder constructorchecks scheme == ckks"]

    PARAMS --> CTX
    CTX --> QUAL
    QUAL --> BATCH
    QUAL --> CKKS
```

**BatchEncoder Construction:**

* Validates `parameters_set()` is true ([batchencoder.cpp L20-L23](https://github.com/pfsongzw/SEAL/blob/c9c807c3/batchencoder.cpp#L20-L23)

)
* Validates scheme is `bfv` or `bgv` ([batchencoder.cpp L26-L29](https://github.com/pfsongzw/SEAL/blob/c9c807c3/batchencoder.cpp#L26-L29)

)
* Validates `qualifiers().using_batching` is true ([batchencoder.cpp L30-L33](https://github.com/pfsongzw/SEAL/blob/c9c807c3/batchencoder.cpp#L30-L33)

)
* Initializes `roots_of_unity_` from `plain_ntt_tables` ([batchencoder.cpp L50-L62](https://github.com/pfsongzw/SEAL/blob/c9c807c3/batchencoder.cpp#L50-L62)

)
* Populates `matrix_reps_index_map_` ([batchencoder.cpp L64-L88](https://github.com/pfsongzw/SEAL/blob/c9c807c3/batchencoder.cpp#L64-L88)

)

**CKKSEncoder Construction:**

* Validates `parameters_set()` is true ([ckks.cpp L16-L19](https://github.com/pfsongzw/SEAL/blob/c9c807c3/ckks.cpp#L16-L19)

)
* Validates scheme is `ckks` ([ckks.cpp L22-L25](https://github.com/pfsongzw/SEAL/blob/c9c807c3/ckks.cpp#L22-L25)

)
* Sets `slots_ = poly_modulus_degree / 2` ([ckks.cpp

28](https://github.com/pfsongzw/SEAL/blob/c9c807c3/ckks.cpp#L28-L28)

)
* Initializes `matrix_reps_index_map_` ([ckks.cpp L31-L50](https://github.com/pfsongzw/SEAL/blob/c9c807c3/ckks.cpp#L31-L50)

)
* Computes `root_powers_` and `inv_root_powers_` ([ckks.cpp L53-L69](https://github.com/pfsongzw/SEAL/blob/c9c807c3/ckks.cpp#L53-L69)

)

Sources: [native/src/seal/batchencoder.cpp L17-L48](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.cpp#L17-L48)

 [native/src/seal/ckks.cpp L13-L73](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckks.cpp#L13-L73)

## Technical Implementation Details

### Matrix Representation Index Mapping

Both encoders use `matrix_reps_index_map_` to map between logical slot positions and polynomial coefficient indices. This mapping is based on primitive roots of unity and bit-reversal permutations:

**BatchEncoder Mapping:**

* Generator: g = 3
* Maps matrix positions to bit-reversed polynomial indices
* Formula: `matrix_reps_index_map_[i] = reverse_bits((g^i mod 2N - 1) / 2, log2(N))`

**CKKSEncoder Mapping:**

* Similar generator-based mapping for complex roots of unity
* Maps N/2 complex slots to polynomial coefficients

Sources: [native/src/seal/batchencoder.cpp L64-L88](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.cpp#L64-L88)

 [native/src/seal/ckks.cpp L31-L50](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckks.cpp#L31-L50)

### NTT Form and Plaintext Storage

**BatchEncoder Output:**

* Plaintext is **NOT** in NTT form after encoding
* `parms_id` is set to `parms_id_zero`
* Encryptor will transform to NTT form during encryption

**CKKSEncoder Output:**

* Plaintext **IS** in NTT form after encoding
* `parms_id` is set to the specified encryption parameters
* `scale` field stores the encoding scale
* Ready for encryption without further transformation

Sources: [native/src/seal/batchencoder.cpp L132-L133](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.cpp#L132-L133)

 [native/src/seal/ckks.cpp L212-L213](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckks.cpp#L212-L213)

### Encoding Validation

Both encoders perform validation during encode operations:

| Validation | BatchEncoder | CKKSEncoder |
| --- | --- | --- |
| Vector size ≤ slot count | ✓ ([batchencoder.cpp L116-L119](https://github.com/pfsongzw/SEAL/blob/c9c807c3/batchencoder.cpp#L116-L119) <br> ) | ✓ ([ckks.h L462-L465](https://github.com/pfsongzw/SEAL/blob/c9c807c3/ckks.h#L462-L465) <br> ) |
| Values within modulus range | ✓ (debug mode) ([batchencoder.cpp L121-L129](https://github.com/pfsongzw/SEAL/blob/c9c807c3/batchencoder.cpp#L121-L129) <br> ) | N/A (approximate) |
| Scale positive and valid | N/A | ✓ ([ckks.h L484-L487](https://github.com/pfsongzw/SEAL/blob/c9c807c3/ckks.h#L484-L487) <br> ) |
| Encoded values fit in modulus | N/A | ✓ ([ckks.h L512-L516](https://github.com/pfsongzw/SEAL/blob/c9c807c3/ckks.h#L512-L516) <br> ) |
| parms_id valid | N/A | ✓ ([ckks.h L453-L457](https://github.com/pfsongzw/SEAL/blob/c9c807c3/ckks.h#L453-L457) <br> ) |
| Memory pool initialized | N/A | ✓ ([ckks.h L466-L469](https://github.com/pfsongzw/SEAL/blob/c9c807c3/ckks.h#L466-L469) <br> ) |

Sources: [native/src/seal/batchencoder.cpp L110-L149](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.cpp#L110-L149)

 [native/src/seal/ckks.h L448-L517](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckks.h#L448-L517)

## Memory Management

Both encoder classes use memory pools for temporary allocations:

**BatchEncoder:**

* Uses default memory pool for `roots_of_unity_` and `matrix_reps_index_map_`
* Member: `MemoryPoolHandle pool_ = MemoryManager::GetPool()`

**CKKSEncoder:**

* Uses default memory pool for various internal arrays
* Member: `MemoryPoolHandle pool_ = MemoryManager::GetPool()`
* User can provide custom pool to encode/decode methods

Sources: [native/src/seal/batchencoder.h L168-L186](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.h#L168-L186)

 [native/src/seal/ckks.h L643-L664](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckks.h#L643-L664)

## Usage Examples

### BatchEncoder Example

```
// Setup
EncryptionParameters parms(scheme_type::bfv);
parms.set_poly_modulus_degree(8192);
parms.set_coeff_modulus(CoeffModulus::BFVDefault(8192));
parms.set_plain_modulus(PlainModulus::Batching(8192, 20));
SEALContext context(parms);
BatchEncoder encoder(context);

// Encode matrix (2 rows × 4096 columns)
vector<uint64_t> matrix(encoder.slot_count(), 0ULL);
matrix[0] = 1; matrix[1] = 2; matrix[2] = 3;  // First row
matrix[4096] = 4; matrix[4097] = 5;            // Second row

Plaintext plain;
encoder.encode(matrix, plain);

// Decode
vector<uint64_t> result;
encoder.decode(plain, result);
```

Sources: [native/examples/2_encoders.cpp L30-L136](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L30-L136)

### CKKSEncoder Example

```
// Setup
EncryptionParameters parms(scheme_type::ckks);
parms.set_poly_modulus_degree(8192);
parms.set_coeff_modulus(CoeffModulus::Create(8192, {60, 40, 40, 60}));
SEALContext context(parms);
CKKSEncoder encoder(context);

// Encode real vector (4096 slots)
vector<double> values = {1.1, 2.2, 3.3, 4.4};
double scale = pow(2.0, 40);

Plaintext plain;
encoder.encode(values, scale, plain);

// Decode
vector<double> result;
encoder.decode(plain, result);  // result.size() == 4096
```

Sources: [native/examples/2_encoders.cpp L206-L300](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L206-L300)

## Relationship to Other Components

```mermaid
flowchart TD

subgraph Ciphertext ["Ciphertext"]
end

subgraph EncryptionEvaluation ["Encryption/Evaluation"]
end

subgraph Plaintext ["Plaintext"]
end

subgraph Encoder_Layer ["Encoder Layer"]
end

USER["User Dataintegers, reals, complex"]
BE["BatchEncoder"]
CE["CKKSEncoder"]
PT["Plaintextdata(), parms_id(),scale()"]
ENC["Encryptor::encrypt()"]
EVAL["Evaluator operations"]
DEC["Decryptor::decrypt()"]
CT["Ciphertext"]
CTX["SEALContextvalidates parameters"]
PARAMS["EncryptionParametersplain_modulus for batching"]

    PARAMS --> CTX
    CTX --> BE
    CTX --> CE
    CTX --> ENC
    USER --> BE
    USER --> CE
    BE --> PT
    CE --> PT
    PT --> ENC
    ENC --> CT
    CT --> EVAL
    EVAL --> CT
    CT --> DEC
    DEC --> PT
    PT --> BE
    PT --> CE
    BE --> USER
    CE --> USER
```

**Integration Points:**

* Encoders consume `SEALContext` for validation and NTT tables
* Encoders produce `Plaintext` objects for encryption
* `Encryptor` accepts encoded plaintexts
* `Decryptor` produces plaintexts for decoding
* `Evaluator` operates on ciphertexts (encoded data remains opaque)

Sources: [native/src/seal/batchencoder.h L1-L186](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/batchencoder.h#L1-L186)

 [native/src/seal/ckks.h L1-L664](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/src/seal/ckks.h#L1-L664)

 [native/examples/2_encoders.cpp L1-L444](https://github.com/pfsongzw/SEAL/blob/c9c807c3/native/examples/2_encoders.cpp#L1-L444)