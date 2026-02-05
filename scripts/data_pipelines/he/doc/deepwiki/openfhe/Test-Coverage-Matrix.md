# Test Coverage Matrix

> **Relevant source files**
> * [src/pke/unittest/UnitTestENCRYPT.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestENCRYPT.cpp)
> * [src/pke/unittest/UnitTestEvalMult.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestEvalMult.cpp)
> * [src/pke/unittest/UnitTestMultiparty.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultiparty.cpp)
> * [src/pke/unittest/UnitTestPRE.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestPRE.cpp)
> * [src/pke/unittest/UnitTestSHE.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrnsAdvancedSHE.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAdvancedSHE.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp)
> * [src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp)
> * [src/pke/unittest/utckksrns/UnitTestCKKSrnsAutomorphism.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsAutomorphism.cpp)
> * [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp)

## Purpose and Scope

This document describes the test coverage matrix for OpenFHE's cryptographic schemes and operations. The test coverage matrix defines the comprehensive set of parameter combinations that are validated through automated unit tests to ensure correctness across the library's vast parameter space.

For information about the test framework architecture and Google Test integration, see [Test Framework Architecture](/pfsongzw/openfhe-development/15.1-test-framework-architecture).

---

## Test Coverage Dimensions

OpenFHE's test coverage spans multiple orthogonal dimensions to validate behavior across all supported configurations:

| Dimension | Values | Description |
| --- | --- | --- |
| **Schemes** | CKKS-RNS, BFV-RNS, BGV-RNS, BinFHE | Core homomorphic encryption schemes |
| **Operations** | ADD_PACKED, MULT_PACKED, EVALATINDEX, EVALSUM, EVALMERGE, etc. | Homomorphic operations being tested |
| **Key Switching** | BV, HYBRID | Key switching techniques (digit decomposition size) |
| **Scaling Techniques** | FIXEDMANUAL, FIXEDAUTO, FLEXIBLEAUTO, FLEXIBLEAUTOEXT, NORESCALE | Modulus scaling methods |
| **Security Levels** | HEStd_NotSet, HEStd_128_classic, HEStd_192_classic, HEStd_256_classic | Classical and quantum security levels |
| **Secret Key Distributions** | GAUSSIAN, UNIFORM_TERNARY, SPARSE_TERNARY | Secret key sampling distributions |
| **Multiplication Techniques** | HPS, BEHZ, HPSPOVERQ, HPSPOVERQLEVELED | BFV multiplication methods |
| **Encryption Techniques** | STANDARD, EXTENDED | Encryption noise management |
| **PRE Modes** | INDCPA, NOISE_FLOODING_HRA | Proxy re-encryption security modes |

```

```

**Sources:**

* [src/pke/unittest/UnitTestSHE.cpp L48-L62](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L48-L62)
* [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L46-L57](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L46-L57)
* [src/pke/unittest/UnitTestMultiparty.cpp L45-L51](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultiparty.cpp#L45-L51)

---

## SHE Operations Coverage Matrix

The primary test suite [src/pke/unittest/UnitTestSHE.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp)

 validates homomorphic operations across all three PKE schemes with comprehensive parameter combinations:

### Operations Tested

| Test Type | Description | Operations Validated |
| --- | --- | --- |
| `ADD_PACKED` | Homomorphic addition | EvalAdd, EvalAddInPlace, EvalNegate |
| `MULT_COEF_PACKED` | Coefficient multiplication | Coefficient-wise multiplication |
| `MULT_PACKED` | Packed multiplication | EvalMult, EvalMultInPlace, relinearization |
| `EVALATINDEX` | Rotation by index | EvalAtIndex with various indices |
| `EVALMERGE` | Merge rotated ciphertexts | EvalMerge operation |
| `EVALSUM` | Summation across slots | EvalSum, EvalSumRows, EvalSumCols |
| `EVALSQUARE` | Squaring operation | EvalSquare |
| `KS_SINGLE_CRT` | Single-CRT key switching | Key switching with single tower |
| `KS_MOD_REDUCE_DCRT` | DCRT key switching | Key switching with modulus reduction |

### BGV Scheme Coverage

BGV tests span 8 scaling technique combinations × 2 key switching techniques × 2 secret key distributions = **32 test cases per operation type**:

```

```

Example from [src/pke/unittest/UnitTestSHE.cpp L156-L163](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L156-L163)

:

```
{ ADD_PACKED, "01", {BGVRNS_SCHEME, 16, 2, DFLT, BV_DSIZE, BATCH, UNIFORM_TERNARY, 1, 60, HEStd_NotSet, BV, FIXEDMANUAL, ...} },
{ ADD_PACKED, "02", {BGVRNS_SCHEME, 16, 2, DFLT, BV_DSIZE, BATCH, UNIFORM_TERNARY, 1, DFLT, HEStd_NotSet, BV, FIXEDAUTO, ...} },
{ ADD_PACKED, "03", {BGVRNS_SCHEME, 16, 2, DFLT, BV_DSIZE, BATCH, UNIFORM_TERNARY, 1, DFLT, HEStd_NotSet, BV, FLEXIBLEAUTO, ...} },
{ ADD_PACKED, "04", {BGVRNS_SCHEME, 16, 2, DFLT, BV_DSIZE, BATCH, UNIFORM_TERNARY, 1, DFLT, HEStd_NotSet, BV, FLEXIBLEAUTOEXT, ...} },
```

### BFV Scheme Coverage

BFV tests cover 4 multiplication techniques × 2 key switching techniques × 2 encryption techniques × 2 secret key distributions = **32 test cases per operation type**:

| Multiplication Technique | Description |
| --- | --- |
| `HPS` | Hybrid Product in Shoup form |
| `BEHZ` | BEHZ multiplication |
| `HPSPOVERQ` | HPS over Q |
| `HPSPOVERQLEVELED` | HPS over Q with level dropping |

Example test matrix from [src/pke/unittest/UnitTestSHE.cpp L164-L195](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L164-L195)

:

* Tests 09-16: BV key switching, STANDARD encryption (8 combinations)
* Tests 17-24: HYBRID key switching, STANDARD encryption (8 combinations)
* Tests 25-32: BV key switching, EXTENDED encryption (8 combinations)
* Tests 33-40: HYBRID key switching, EXTENDED encryption (8 combinations)

**Sources:**

* [src/pke/unittest/UnitTestSHE.cpp L154-L295](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L154-L295)

---

## Scheme-Specific Test Coverage

### BGV-RNS Test Suite

[src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp)

 provides scheme-specific BGV tests with 10 test types:

| Test Type | Test Count | Description |
| --- | --- | --- |
| `ADD_PACKED_UTBGVRNS` | 10 | Addition with various parameters including large cyclotomic order |
| `MULT_PACKED_UTBGVRNS` | 8 | Multiplication and relinearization |
| `EVALATINDEX_UTBGVRNS` | 8 | Rotation operations |
| `EVALMERGE_UTBGVRNS` | 8 | Merging rotated ciphertexts |
| `RE_ENCRYPTION_UTBGVRNS` | 8 | Proxy re-encryption with INDCPA mode |
| `AUTO_LEVEL_REDUCE_UTBGVRNS` | 8 | Automatic level reduction |
| `COMPRESS_UTBGVRNS` | 8 | Ciphertext compression |
| `EVAL_FAST_ROTATION_UTBGVRNS` | 8 | Fast rotation optimization |
| `METADATA_UTBGVRNS` | 8 | Metadata propagation |
| `CRYPTOPARAMS_VALIDATION_UTBGVRNS` | 3 | Parameter validation edge cases |

**Special Coverage:**

* Large cyclotomic order: Tests with `ringDim = 32768` to verify `ptMod * cyclotomicOrder > 2^32` handling [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L159-L161](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L159-L161)
* PRE modes: Only INDCPA mode tested, as NOISE_FLOODING_HRA requires FIXEDMANUAL scaling [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L198-L201](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L198-L201)

```

```

**Sources:**

* [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L46-L247](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L46-L247)

### CKKS-RNS Test Suite

CKKS serialization tests cover all scaling techniques with both JSON and BINARY formats:

| Test Type | Scaling Techniques | Key Switching | Total Tests |
| --- | --- | --- | --- |
| `CONTEXT_WITH_SERTYPE` | 6 (excludes NATIVEINT=128) | BV, HYBRID | 8 |
| `KEYS_AND_CIPHERTEXTS` | 6 scaling × 2 key switch × 2 dsize values | BV, HYBRID | 16 |
| `NO_CRT_TABLES` | 6 scaling techniques | BV, HYBRID | 8 |

Scaling technique matrix from [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp L122-L131](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp#L122-L131)

:

```
FIXEDMANUAL    + BV
FIXEDAUTO      + BV
FIXEDMANUAL    + HYBRID
FIXEDAUTO      + HYBRID
FLEXIBLEAUTO   + BV      (excluded for NATIVEINT==128)
FLEXIBLEAUTO   + HYBRID  (excluded for NATIVEINT==128)
FLEXIBLEAUTOEXT + BV     (excluded for NATIVEINT==128)
FLEXIBLEAUTOEXT + HYBRID (excluded for NATIVEINT==128)
```

**Sources:**

* [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp L120-L171](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp#L120-L171)

---

## Multiparty Test Coverage

Multiparty tests validate threshold FHE across all three PKE schemes with variations in execution mode:

### Test Dimensions

| Dimension | Values | Count |
| --- | --- | --- |
| Schemes | CKKS, BFV, BGV | 3 |
| Star Mode | false, true | 2 |
| Slots | 0, 16, 32 | 3 |
| Key Switching | BV, HYBRID | 2 |
| Scaling (CKKS only) | FIXEDMANUAL, FIXEDAUTO, FLEXIBLEAUTO, FLEXIBLEAUTOEXT | 4 |

### CKKS Multiparty Coverage

From [src/pke/unittest/UnitTestMultiparty.cpp L118-L154](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultiparty.cpp#L118-L154)

 CKKS has **36 test cases**:

* Tests 01-08: Basic tests (star=false, slots=0) with 4 scaling × 2 key switching = 8
* Tests 09-16: Basic tests (star=false, slots=0) with FLEXIBLE scaling = 8
* Tests 21-28: Slot tests (star variation, slots=16) = 8
* Tests 29-36: Slot tests (star variation, slots=16, FLEXIBLE) = 8
* Tests 41-48: Slot tests (star variation, slots=32) = 8 (similar structure)

```

```

### BFV Multiparty Coverage

BFV has **8 test cases** with variations:

* 4 multiplication techniques (HPS, BEHZ, HPSPOVERQ, HPSPOVERQLEVELED)
* 2 secret key distributions (GAUSSIAN, UNIFORM_TERNARY)

### Test Aborts Coverage

Special test cases validate threshold FHE abort mechanisms with sharing schemes:

* `sharingScheme = "additive"`
* `sharingScheme = "shamir"`

**Sources:**

* [src/pke/unittest/UnitTestMultiparty.cpp L116-L262](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultiparty.cpp#L116-L262)

---

## Encryption/Decryption Test Coverage

[src/pke/unittest/UnitTestENCRYPT.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestENCRYPT.cpp)

 validates basic encryption and decryption with string and coefficient-packed plaintexts:

### Test Types

| Test Type | Schemes | Parameters | Total Tests |
| --- | --- | --- | --- |
| `STRING_TEST` | BGV, BFV | 4 scaling × 2 secret key dist (BGV)4 mult tech × 2 enc tech (BFV) | 16 |
| `COEF_PACKED_TEST` | BGV, BFV | Same as STRING_TEST | 16 |

BGV string tests from [src/pke/unittest/UnitTestENCRYPT.cpp L102-L109](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestENCRYPT.cpp#L102-L109)

:

```
// GAUSSIAN secret key distribution
{ STRING_TEST, "01", {BGVRNS_SCHEME, 256, 2, ..., GAUSSIAN, ..., FIXEDMANUAL, ..., 256, ...} },
{ STRING_TEST, "02", {BGVRNS_SCHEME, 256, 2, ..., GAUSSIAN, ..., FIXEDAUTO, ..., 256, ...} },
{ STRING_TEST, "03", {BGVRNS_SCHEME, 256, 2, ..., GAUSSIAN, ..., FLEXIBLEAUTO, ..., 256, ...} },
{ STRING_TEST, "04", {BGVRNS_SCHEME, 256, 2, ..., GAUSSIAN, ..., FLEXIBLEAUTOEXT, ..., 256, ...} },
// UNIFORM_TERNARY secret key distribution (similar 4 variations)
```

**Sources:**

* [src/pke/unittest/UnitTestENCRYPT.cpp L100-L136](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestENCRYPT.cpp#L100-L136)

---

## Error Handling and Edge Cases

### EvalMult Error Handling

[src/pke/unittest/UnitTestEvalMult.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestEvalMult.cpp)

 validates error handling for multiplication operations with 11 error conditions per scaling technique:

| Error Type | Description |
| --- | --- |
| `SUCCESS` | Successful multiplication and decryption |
| `INVALID_PRIVATE_KEY` | Null private key |
| `INVALID_PUBLIC_KEY` | Null public key |
| `INVALID_PLAINTEXT_ENCRYPT` | Null plaintext |
| `INVALID_CIPHERTEXT_ERROR1` | Null first ciphertext |
| `INVALID_CIPHERTEXT_ERROR2` | Null second ciphertext |
| `INVALID_CIPHERTEXT_ERROR3` | Mismatched ciphertext contexts |
| `INVALID_CIPHERTEXT_DECRYPT` | Null ciphertext for decryption |
| `INVALID_PLAINTEXT_DECRYPT` | Null plaintext pointer |
| `INVALID_PRIVATE_KEY_DECRYPT` | Null secret key for decryption |

Coverage from [src/pke/unittest/UnitTestEvalMult.cpp L129-L149](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestEvalMult.cpp#L129-L149)

:

* FIXEDMANUAL: Tests 01-10 (10 error cases + SUCCESS)
* FIXEDAUTO: Tests 11-20
* FLEXIBLEAUTO: Tests 21-30
* FLEXIBLEAUTOEXT: Tests 31-40

### EvalMultMany Error Handling

Additional tests for `EvalMultMany` with list validation:

* `INVALID_CIPHER_TEXT_LIST_MANY`: Empty or null ciphertext list

### Relinearization Tests

`RELIN_TEST` validates:

* Standard relinearization with `maxRelinSkDeg = 3`
* Successful rounding after relinearization

**Sources:**

* [src/pke/unittest/UnitTestEvalMult.cpp L127-L200](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestEvalMult.cpp#L127-L200)

---

## Serialization Test Coverage

### BGV Serialization

[src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp)

 covers:

| Test Type | Combinations | Total |
| --- | --- | --- |
| `CONTEXT` | 4 scaling × 2 key switching | 8 |
| `KEYS_AND_CIPHERTEXTS` | 4 scaling × 2 key switching × 2 dsize | 16 |

Both JSON and BINARY serialization formats tested via `UnitTestContextWithSertype()` utility.

Key serialization operations validated:

* `CryptoContextImpl::SerializeEvalMultKey()`
* `CryptoContextImpl::SerializeEvalSumKey()`
* `CryptoContextImpl::DeserializeEvalMultKey()`
* `CryptoContextImpl::DeserializeEvalSumKey()`

Test validates:

1. Single key serialization by keyTag
2. Context-specific key serialization
3. All-context key serialization
4. Key count after deserialization

**Sources:**

* [src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp L125-L154](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp#L125-L154)
* [src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp L263-L356](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp#L263-L356)

---

## Proxy Re-Encryption Coverage

[src/pke/unittest/UnitTestPRE.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestPRE.cpp)

 tests BFV proxy re-encryption across all multiplication techniques:

### Coverage Matrix

| Multiplication Technique | Secret Key Distributions | Encryption Techniques | Tests |
| --- | --- | --- | --- |
| HPS | UNIFORM_TERNARY, GAUSSIAN | STANDARD, EXTENDED | 4 |
| BEHZ | UNIFORM_TERNARY, GAUSSIAN | STANDARD, EXTENDED | 4 |
| HPSPOVERQ | UNIFORM_TERNARY, GAUSSIAN | STANDARD, EXTENDED | 4 |
| HPSPOVERQLEVELED | UNIFORM_TERNARY, GAUSSIAN | STANDARD, EXTENDED | 4 |

Total: **16 test cases** from [src/pke/unittest/UnitTestPRE.cpp L101-L120](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestPRE.cpp#L101-L120)

PRE operations tested:

1. `cc->ReKeyGen()` - Generate re-encryption key
2. `cc->ReEncrypt()` - Re-encrypt ciphertext
3. Decrypt with new secret key
4. Validate plaintext matches original

**Sources:**

* [src/pke/unittest/UnitTestPRE.cpp L96-L120](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestPRE.cpp#L96-L120)
* [src/pke/unittest/UnitTestPRE.cpp L169-L177](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestPRE.cpp#L169-L177)

---

## Advanced Operations Coverage

### BGV Automorphism Tests

[src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp)

 uses CSV-based test data with comprehensive error handling:

| Test Type | Error Cases | Description |
| --- | --- | --- |
| `BGVRNS_AUTOMORPHISM` | SUCCESS, INVALID_PRIVATE_KEY, INVALID_PUBLIC_KEY, INVALID_EVAL_KEY, INVALID_INDEX, INVALID_INPUT_DATA | Automorphism with various indices |
| `EVAL_AT_INDX_PACKED_ARRAY` | SUCCESS, CORNER_CASES | Rotation by index |
| `EVAL_SUM_PACKED_ARRAY` | SUCCESS, INVALID_BATCH_SIZE, NO_KEY_GEN_CALL | Summation operations |

Test data structure from [src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp L105-L126](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp#L105-L126)

:

```
struct TEST_CASE_UTBGVRNS_AUTOMORPHISM : public BaseTestCase {
    TEST_CASE_TYPE testCaseType;
    std::string description;
    TEST_CASE_ERROR error;
    std::vector<uint32_t> indexList;  // Indices for rotation tests
};
```

CSV-based test data loaded via `getTestData()` from [src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp L138-L176](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp#L138-L176)

**Sources:**

* [src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp L47-L103](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp#L47-L103)
* [src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp L198-L236](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp#L198-L236)

---

## Test Case Structure

All parameterized tests follow a consistent structure using Google Test's `TestWithParam`:

```

```

### Example Test Structure

From [src/pke/unittest/UnitTestSHE.cpp L113-L143](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L113-L143)

:

```
struct TEST_CASE_UTGENERAL_SHE {
    TEST_CASE_TYPE testCaseType;     // e.g., ADD_PACKED, MULT_PACKED
    std::string description;          // Unique identifier (e.g., "01", "02")
    UnitTestCCParams params;          // Complete parameter set
    
    std::string buildTestName() const {
        std::stringstream ss;
        ss << testCaseType << "_" << description;
        return ss.str();
    }
};
```

### Parameter Specification

Each test case specifies 20+ parameters via `UnitTestCCParams`:

1. `scheme` - CKKS/BFV/BGV
2. `ringDim` - Ring dimension
3. `multDepth` - Multiplicative depth
4. `scalModSize` - Scaling modulus size
5. `digitSize` - BV decomposition size
6. `batchSize` - Batch size
7. `secretKeyDist` - Secret key distribution
8. `maxRelinSkDeg` - Max relinearization degree
9. `firstModSize` - First modulus size
10. `securityLevel` - Security level
11. `ksTech` - Key switching technique
12. `scalTech` - Scaling technique
13. `lDigits` - Number of digits
14. `plaintextModulus` - Plaintext modulus
15. `standardDeviation` - Standard deviation
16. `evalAddCount` - Evaluation addition count
17. `keySwitchCount` - Key switch count
18. `multTech` - Multiplication technique
19. `encryptionTechnique` - Encryption technique
20. `PREMode` - PRE mode

**Sources:**

* [src/pke/unittest/UnitTestSHE.cpp L113-L143](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L113-L143)
* [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L99-L119](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L99-L119)

---

## Coverage Summary

### Total Test Case Counts

| Test Suite | Schemes | Test Cases | Source File |
| --- | --- | --- | --- |
| UnitTestSHE | BGV, BFV | 500+ | [src/pke/unittest/UnitTestSHE.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp) |
| UnitTestBGVrns | BGV | 77 | [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp) |
| UnitTestCKKSrnsSerialize | CKKS | 32 | [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp) |
| UnitTestBGVrnsSerialize | BGV | 24 | [src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp) |
| UnitTestMultiparty | CKKS, BFV, BGV | 50+ | [src/pke/unittest/UnitTestMultiparty.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultiparty.cpp) |
| UnitTestENCRYPT | BGV, BFV | 32 | [src/pke/unittest/UnitTestENCRYPT.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestENCRYPT.cpp) |
| UnitTestEvalMult | CKKS | 50+ | [src/pke/unittest/UnitTestEvalMult.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestEvalMult.cpp) |
| UnitTestBGVrnsAdvancedSHE | BGV | 8 | [src/pke/unittest/utbgvrns/UnitTestBGVrnsAdvancedSHE.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAdvancedSHE.cpp) |
| UnitTestPRE | BFV | 16 | [src/pke/unittest/UnitTestPRE.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestPRE.cpp) |
| UnitTestBGVrnsAutomorphism | BGV | CSV-based | [src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp) |

### Coverage Completeness

```

```

**Sources:**

* All test files listed above