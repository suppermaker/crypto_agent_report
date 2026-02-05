# Testing and Validation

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

This document describes OpenFHE's comprehensive testing and validation infrastructure used to ensure correctness of cryptographic operations across the library's vast parameter space. It covers the Google Test-based framework, parameterized test structures, test organization patterns, verification methods, and coverage strategies. For information about specific scheme implementations being tested, see [CKKS Scheme](/pfsongzw/openfhe-development/4-ckks-scheme-approximate-arithmetic), [BFV Scheme](/pfsongzw/openfhe-development/5-bfv-scheme-exact-integer-arithmetic), and [BGV Scheme](/pfsongzw/openfhe-development/6-bgv-scheme-exact-integers-with-pre). For build system integration, see [Build System and Integration](/pfsongzw/openfhe-development/16-build-system-and-integration).

## Test Framework Architecture

OpenFHE employs a sophisticated parameterized testing system built on Google Test that validates correctness across multiple dimensions: schemes (CKKS, BFV, BGV, BinFHE), operations (addition, multiplication, rotation, bootstrapping), techniques (BV/HYBRID key switching, FIXED*/FLEXIBLE* scaling), and security levels (128/192/256 bits, classical/quantum).

### Framework Components

```mermaid
flowchart TD

subgraph Test_Suites ["Test Suites"]
end

subgraph Verification_Infrastructure ["Verification Infrastructure"]
end

subgraph Parameter_Management ["Parameter Management"]
end

subgraph Test_Case_Structures ["Test Case Structures"]
end

subgraph Google_Test_Foundation ["Google Test Foundation"]
end

GTest["gtest/gtest.hGoogle Test Framework"]
TestWithParam["TestWithParam<T>Parameterized Test Base"]
INSTANTIATE["INSTANTIATE_TEST_SUITE_PMacro for Parameter Injection"]
TestCaseType["TEST_CASE_TYPE enumADD_PACKED, MULT_PACKED,EVALATINDEX, EVALSUM, etc."]
TestCaseStruct["TEST_CASE_UT* structs• testCaseType• description• UnitTestCCParams params• error (optional)"]
BuildTestName["buildTestName()Constructs unique test identifier"]
CCParams["UnitTestCCParamsCrypto context parameters"]
GenContext["UnitTestGenerateContext()Creates CryptoContext from params"]
ValidationFunc["validateParametersForCryptocontextParameter validation"]
CheckEquality["checkEquality()Compare expected vs actualwith epsilon tolerance"]
CheckAutomorphism["CheckAutomorphism()Verify rotation patterns"]
EXPECT_TRUE["EXPECT_TRUE/EXPECT_EQGTest assertion macros"]
PKETests["PKE Scheme TestsUTGENERAL_SHEUTBGVRNS, UTCKKSRNS"]
BinFHETests["BinFHE TestsBoolean operations"]
SerializationTests["Serialization TestsContext/Key/Ciphertext"]
MultipartyTests["Multiparty TestsThreshold operations"]
PRETests["PRE TestsProxy re-encryption"]

    GTest --> TestWithParam
    TestWithParam --> TestCaseStruct
    INSTANTIATE --> TestCaseStruct
    TestCaseStruct --> TestCaseType
    TestCaseStruct --> CCParams
    TestCaseStruct --> BuildTestName
    CCParams --> GenContext
    GenContext --> ValidationFunc
    PKETests --> CheckEquality
    BinFHETests --> CheckEquality
    SerializationTests --> CheckEquality
    MultipartyTests --> CheckEquality
    PRETests --> CheckEquality
```

**Test Framework Architecture**: The testing infrastructure layers Google Test's parameterized testing capabilities with custom test case structures (`TEST_CASE_UT*`) that encapsulate test type, description, and crypto parameters. The `UnitTestGenerateContext()` function creates configured `CryptoContext` instances from `UnitTestCCParams`, enabling systematic testing across parameter combinations. Verification uses `checkEquality()` for numerical comparisons and `CheckAutomorphism()` for rotation pattern validation, all integrated with Google Test assertions.

Sources: [src/pke/unittest/UnitTestSHE.cpp L1-L144](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L1-L144)

 [src/pke/unittest/UnitTestUtils.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestUtils.h)

 [src/pke/unittest/UnitTestCCParams.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestCCParams.h)

 [src/pke/unittest/UnitTestCryptoContext.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestCryptoContext.h)

### Test Case Type Enumeration Pattern

Every test file defines a `TEST_CASE_TYPE` enumeration to categorize different test scenarios:

```mermaid
flowchart TD

subgraph UnitTestEvalMultcpp ["UnitTestEvalMult.cpp"]
end

subgraph UnitTestMultipartycpp ["UnitTestMultiparty.cpp"]
end

subgraph UnitTestBGVrnscpp ["UnitTestBGVrns.cpp"]
end

subgraph UnitTestSHEcpp ["UnitTestSHE.cpp"]
end

SHE_TYPES["enum TEST_CASE_TYPEADD_PACKED=0MULT_COEF_PACKEDMULT_PACKEDEVALATINDEXEVALMERGEEVALSUMMETADATAKS_SINGLE_CRTEVALSQUARE"]
BGV_TYPES["enum TEST_CASE_TYPEADD_PACKED_UTBGVRNS=0MULT_PACKED_UTBGVRNSEVALATINDEX_UTBGVRNSEVALMERGE_UTBGVRNSRE_ENCRYPTION_UTBGVRNSAUTO_LEVEL_REDUCE_UTBGVRNSCOMPRESS_UTBGVRNS"]
MP_TYPES["enum TEST_CASE_TYPECKKSRNS_TEST=0BFVRNS_TESTBGVRNS_TESTBFVRNS_TEST_EXTRATEST_ABORTS"]
EM_TYPES["enum TEST_CASE_TYPEEVAL_MULT_ERROR_HANDLING=0EVAL_MULT_MANY_ERROR_HANDLINGRELIN_TEST"]
EM_ERRORS["enum TEST_CASE_ERRORSUCCESS=0INVALID_PRIVATE_KEYINVALID_PUBLIC_KEYINVALID_CIPHERTEXT_ERROR1INVALID_PLAINTEXT_DECRYPT"]
SHE_TESTS["std::vector<TEST_CASE_UTGENERAL_SHE>testCases"]
BGV_TESTS["std::vector<TEST_CASE_UTBGVRNS>testCasesUTBGVRNS"]
MP_TESTS["std::vector<TEST_CASE_UTGENERAL_MULTIPARTY>testCases"]
EM_TESTS["std::vector<TEST_CASE_UTGENERAL_EVALMULT>testCasesUTGENERAL_EVALMULT"]
```

**Test Case Type Pattern**: Each test file defines domain-specific `TEST_CASE_TYPE` enumerations to categorize test scenarios (e.g., `ADD_PACKED`, `MULT_PACKED` for SHE tests; `RE_ENCRYPTION_UTBGVRNS` for BGV-specific tests). These enums index into `std::vector` containers of test case structures, enabling systematic parameterized testing. Error handling tests additionally define `TEST_CASE_ERROR` enums to validate specific failure modes.

Sources: [src/pke/unittest/UnitTestSHE.cpp L48-L62](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L48-L62)

 [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L46-L57](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L46-L57)

 [src/pke/unittest/UnitTestMultiparty.cpp L45-L51](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultiparty.cpp#L45-L51)

 [src/pke/unittest/UnitTestEvalMult.cpp L42-L81](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestEvalMult.cpp#L42-L81)

## Test Case Structure and Parameter Management

### UnitTestCCParams Structure

The `UnitTestCCParams` class encapsulates all parameters needed to configure a `CryptoContext` for testing:

| Parameter | Purpose | Example Values |
| --- | --- | --- |
| `scheme` | Cryptographic scheme | `CKKSRNS_SCHEME`, `BFVRNS_SCHEME`, `BGVRNS_SCHEME` |
| `ringDim` | Ring dimension | `16`, `256`, `512`, `DFLT` (default) |
| `multDepth` | Multiplicative depth | `2`, `3`, `7`, `DFLT` |
| `scalingModSize` | Scaling modulus size in bits | `50`, `60`, `DFLT` |
| `digitSize` | Digit size for key switching | `0`, `4`, `20`, `DFLT` |
| `batchSize` | Batch size for packing | `8`, `16`, `BATCH` (constant) |
| `secKeyDist` | Secret key distribution | `GAUSSIAN`, `UNIFORM_TERNARY`, `DFLT` |
| `maxRelinSkDeg` | Max relinearization degree | `1`, `2`, `3`, `DFLT` |
| `firstModSize` | First modulus size | `60`, `DFLT` |
| `securityLevel` | Security level | `HEStd_128_classic`, `HEStd_NotSet` |
| `ksTech` | Key switching technique | `BV`, `HYBRID`, `DFLT` |
| `scalTech` | Scaling technique | `FIXEDMANUAL`, `FIXEDAUTO`, `FLEXIBLEAUTO`, `FLEXIBLEAUTOEXT` |
| `plaintextModulus` | Plaintext modulus | `64`, `256`, `65537`, `PTM` |
| `multTech` | Multiplication technique | `HPS`, `BEHZ`, `HPSPOVERQ`, `HPSPOVERQLEVELED` |
| `encryptionTechnique` | Encryption technique | `STANDARD`, `EXTENDED` |
| `PREMode` | Proxy re-encryption mode | `INDCPA`, `NOISE_FLOODING_HRA`, `DFLT` |

Sources: [src/pke/unittest/UnitTestCCParams.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestCCParams.h)

 [src/pke/unittest/UnitTestSHE.cpp L146-L152](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L146-L152)

### Test Case Declaration Pattern

Test cases are declared as static vectors with structured initialization:

```

```

**Test Case Declaration**: Test cases are declared as static vectors with aggregate initialization, where each entry specifies the test type, unique description, and complete parameter set. Constants like `BATCH`, `PTM`, and `DFLT` (default marker) enable concise specifications. The `buildTestName()` method constructs unique identifiers by concatenating test type and description (e.g., `"ADD_PACKED_01"`), consumed by a lambda provided to Google Test's parameterized framework.

Sources: [src/pke/unittest/UnitTestSHE.cpp L146-L295](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L146-L295)

 [src/pke/unittest/UnitTestSHE.cpp L135-L139](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L135-L139)

## Test Execution Flow

### Standard Test Pattern

```mermaid
flowchart TD

subgraph Cleanup ["Cleanup"]
end

subgraph Verification ["Verification"]
end

subgraph Operation_Execution ["Operation Execution"]
end

subgraph Data_Preparation ["Data Preparation"]
end

subgraph Key_Generation_Phase ["Key Generation Phase"]
end

subgraph Test_Initialization ["Test Initialization"]
end

TestParam["TestWithParam<TEST_CASE_UT*>::GetParam()"]
SetUp["SetUp()Pre-test initialization"]
GenContext["UnitTestGenerateContext()Creates CryptoContext"]
KeyGen["cc->KeyGen()Generate KeyPair"]
EvalMultKey["cc->EvalMultKeyGen(secretKey)Relinearization keys"]
EvalRotKey["cc->EvalAutomorphismKeyGen(secretKey, indexList)Rotation keys"]
EvalSumKey["cc->EvalSumKeyGen(secretKey)Summation keys"]
KeyCache["Static Key Caches_evalMultKeyMaps_evalAutomorphismKeyMaps_evalSumKeyMap"]
PrepareData["Prepare Test Datastd::vector<int64_t> vectorOfIntsor std::vector<complex<double>> values"]
MakePlaintext["cc->MakePackedPlaintext(vectorOfInts)or cc->MakeCKKSPackedPlaintext(values)"]
Encrypt["cc->Encrypt(publicKey, plaintext)→ Ciphertext"]
EvalOp["Execute Operation• cc->EvalAdd/EvalSub• cc->EvalMult• cc->EvalRotate• cc->EvalSum• cc->Bootstrap"]
Result["Result Ciphertext"]
Decrypt["cc->Decrypt(secretKey, result, &plaintext)"]
SetLength["plaintext->SetLength(expected->GetLength())"]
CheckEq["checkEquality(  plaintext->GetPackedValue(),  expected->GetPackedValue(),  eps, failmsg)"]
Assert["EXPECT_TRUE / EXPECT_EQGoogle Test assertion"]
TearDown["TearDown()CryptoContextFactory::ReleaseAllContexts()"]

    TestParam --> SetUp
    SetUp --> GenContext
    GenContext --> KeyGen
    KeyGen --> EvalMultKey
    KeyGen --> EvalRotKey
    KeyGen --> EvalSumKey
    EvalMultKey --> KeyCache
    EvalRotKey --> KeyCache
    EvalSumKey --> KeyCache
    KeyGen --> PrepareData
    PrepareData --> MakePlaintext
    MakePlaintext --> Encrypt
    Encrypt --> EvalOp
    KeyCache --> EvalOp
    EvalOp --> Result
    Result --> Decrypt
    Decrypt --> SetLength
    SetLength --> CheckEq
    CheckEq --> Assert
    Assert --> TearDown
```

**Standard Test Execution Pattern**: Tests follow a consistent flow: (1) `UnitTestGenerateContext()` creates a configured `CryptoContext`; (2) `KeyGen()` generates keypairs and evaluation keys stored in static caches; (3) Test data is encoded into plaintexts via `MakePackedPlaintext()` or `MakeCKKSPackedPlaintext()` and encrypted; (4) Homomorphic operations are executed using cached evaluation keys; (5) Results are decrypted and verified with `checkEquality()` against expected values using epsilon tolerance for CKKS or exact equality for BGV/BFV; (6) `TearDown()` releases all contexts via `CryptoContextFactory::ReleaseAllContexts()`.

Sources: [src/pke/unittest/UnitTestSHE.cpp L361-L433](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L361-L433)

 [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L277-L332](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L277-L332)

### Test Example: EvalAdd for BGV

The `UnitTest_Add_Packed` function demonstrates the complete test pattern:

```mermaid
flowchart TD

subgraph InPlace_Operation_Test ["In-Place Operation Test"]
end

subgraph Verification ["Verification"]
end

subgraph EvalAdd_Operation ["EvalAdd Operation"]
end

subgraph Data_Preparation ["Data Preparation"]
end

subgraph Context_and_Key_Setup ["Context and Key Setup"]
end

CreateCC["cc = UnitTestGenerateContext(testData.params)BGVRNS_SCHEME, ringDim=16, multDepth=2"]
CreateKP["kp = cc->KeyGen()"]
Vec1["vectorOfInts1 = {0,1,2,3,4,5,6,7}"]
Vec2["vectorOfInts2 = {7,6,5,4,3,2,1,0}"]
Expected["vectorOfIntsAdd = {7,7,7,7,7,7,7,7}"]
PT1["plaintext1 = cc->MakePackedPlaintext(vectorOfInts1)"]
PT2["plaintext2 = cc->MakePackedPlaintext(vectorOfInts2)"]
PTExpected["plaintextAdd = cc->MakePackedPlaintext(vectorOfIntsAdd)"]
CT1["ciphertext1 = cc->Encrypt(kp.publicKey, plaintext1)"]
CT2["ciphertext2 = cc->Encrypt(kp.publicKey, plaintext2)"]
EvalAdd["cResult = cc->EvalAdd(ciphertext1, ciphertext2)"]
Decrypt["cc->Decrypt(kp.secretKey, cResult, &results)"]
SetLen["results->SetLength(plaintextAdd->GetLength())"]
Check["checkEquality(  plaintextAdd->GetPackedValue(),  results->GetPackedValue(),  eps, 'EvalAdd fails')"]
Clone["ciphertext1_clone = ciphertext1->Clone()"]
EvalAddIP["cc->EvalAddInPlace(ciphertext1_clone, ciphertext2)"]
DecryptIP["cc->Decrypt(kp.secretKey, ciphertext1_clone, &resultsIP)"]
CheckIP["checkEquality(..., 'EvalAddInPlace fails')"]

    CreateCC --> CreateKP
    CreateKP --> Vec1
    Vec1 --> Vec2
    Vec2 --> Expected
    Vec1 --> PT1
    Vec2 --> PT2
    Expected --> PTExpected
    PT1 --> CT1
    PT2 --> CT2
    CT1 --> EvalAdd
    CT2 --> EvalAdd
    EvalAdd --> Decrypt
    Decrypt --> SetLen
    SetLen --> Check
    CT1 --> Clone
    Clone --> EvalAddIP
    CT2 --> EvalAddIP
    EvalAddIP --> DecryptIP
    DecryptIP --> CheckIP
```

**EvalAdd Test Pattern**: The `UnitTest_Add_Packed` test creates two ciphertexts from vectors `{0,1,2,3,4,5,6,7}` and `{7,6,5,4,3,2,1,0}`, executes `EvalAdd()` to compute their sum, decrypts the result, and verifies it equals `{7,7,7,7,7,7,7,7}` using `checkEquality()`. The test also validates the in-place variant `EvalAddInPlace()` which modifies the first operand directly, demonstrating both functional and mutation testing patterns.

Sources: [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L277-L332](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L277-L332)

## Test Coverage Matrix

### Multi-Dimensional Coverage

OpenFHE's test suite systematically validates correctness across multiple orthogonal dimensions:

| Dimension | Coverage | Test Files |
| --- | --- | --- |
| **Schemes** | CKKS-RNS, BFV-RNS, BGV-RNS, BinFHE | `UnitTestSHE.cpp`, `UnitTestBGVrns.cpp`, `UnitTestCKKSrns*.cpp` |
| **Operations** | Add, Mult, Rotate, Sum, Bootstrap, Automorphism | `UnitTestSHE.cpp`, `UnitTestEvalMult.cpp` |
| **Key Switching** | BV, HYBRID | All scheme tests with `ksTech` parameter |
| **Scaling** | FIXEDMANUAL, FIXEDAUTO, FLEXIBLEAUTO, FLEXIBLEAUTOEXT, NORESCALE | CKKS/BGV test suites |
| **Multiplication** | HPS, BEHZ, HPSPOVERQ, HPSPOVERQLEVELED | BFV test cases |
| **Encryption** | STANDARD, EXTENDED | BFV test cases |
| **Security** | HEStd_128/192/256_classic/quantum, HEStd_NotSet | Parameter validation tests |
| **Secret Key Dist** | GAUSSIAN, UNIFORM_TERNARY, SPARSE_TERNARY | All scheme tests |
| **PRE Modes** | INDCPA, NOISE_FLOODING_HRA | `UnitTestPRE.cpp`, BGV re-encryption tests |
| **Serialization** | JSON, BINARY | `*Serialize.cpp` test files |
| **Multiparty** | Joint KeyGen, Threshold Decrypt, Interactive Bootstrap | `UnitTestMultiparty.cpp` |

Sources: [src/pke/unittest/UnitTestSHE.cpp L154-L295](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L154-L295)

 [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L149-L247](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L149-L247)

### Scheme-Specific Test Coverage

```mermaid
flowchart TD

subgraph CrossScheme_Tests ["Cross-Scheme Tests"]
end

subgraph BGV_Test_Coverage ["BGV Test Coverage"]
end

subgraph BFV_Test_Coverage ["BFV Test Coverage"]
end

subgraph CKKS_Test_Coverage ["CKKS Test Coverage"]
end

subgraph BinFHE_Test_Coverage ["BinFHE Test Coverage"]
end

BinFHE_Gates["Boolean Gates• AND/OR/XOR• NAND/NOR• Majority"]
BinFHE_Boot["Bootstrap Methods• GINX• AP• LMKCDEY"]
BinFHE_ParamSets["Parameter Sets• TOY to STD256Q• 43 predefined sets"]
CKKS_Basic["Basic Operations• ADD_PACKED• MULT_PACKED• EVAL_FAST_ROTATION"]
CKKS_Advanced["Advanced Operations• EvalSum• EvalPoly• EvalChebyshev"]
CKKS_Boot["Bootstrapping• CoeffsToSlots• SlotsToCoeffs• Full Bootstrap"]
CKKS_Serial["Serialization• Context save/load• Key serialization• Ciphertext persistence"]
CKKS_Scaling["Scaling Techniques• FIXEDMANUAL• FIXEDAUTO• FLEXIBLEAUTO• FLEXIBLEAUTOEXT"]
BFV_Basic["Basic Operations• ADD_PACKED• MULT_COEF_PACKED• MULT_PACKED"]
BFV_Mult["Multiplication Techniques• HPS• BEHZ• HPSPOVERQ• HPSPOVERQLEVELED"]
BFV_Enc["Encryption Techniques• STANDARD• EXTENDED"]
BFV_PRE["Proxy Re-Encryption• ReEncrypt• Multi-hop PRE"]
BGV_Basic["Basic Operations• ADD_PACKED• MULT_PACKED• EVALATINDEX"]
BGV_Advanced["Advanced Operations• EVALMERGE• EVAL_FAST_ROTATION• AUTO_LEVEL_REDUCE"]
BGV_PRE["Proxy Re-Encryption• RE_ENCRYPTION• NOISE_FLOODING_HRA• INDCPA mode"]
BGV_Compress["Compression• COMPRESS test cases"]
BGV_Scaling["Scaling Techniques• FIXEDMANUAL• FIXEDAUTO• FLEXIBLEAUTO• FLEXIBLEAUTOEXT"]
Multiparty["Multiparty Operations• CKKSRNS_TEST• BFVRNS_TEST• BGVRNS_TEST"]
SchemeSwitch["Scheme Switching• CKKS ↔ FHEW• Functional bootstrap"]
```

**Scheme-Specific Coverage**: Each scheme has dedicated test suites covering its unique features. CKKS tests validate all four scaling techniques and bootstrapping capabilities. BFV tests cover four multiplication techniques (HPS, BEHZ, HPSPOVERQ, HPSPOVERQLEVELED) and two encryption modes (STANDARD, EXTENDED). BGV tests uniquely validate proxy re-encryption with NOISE_FLOODING_HRA mode and compression operations. BinFHE tests cover Boolean gates and three bootstrapping methods (GINX, AP, LMKCDEY). Cross-scheme tests validate multiparty operations and scheme switching between CKKS and FHEW.

Sources: [src/pke/unittest/UnitTestSHE.cpp L154-L295](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L154-L295)

 [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L149-L247](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L149-L247)

 [src/pke/unittest/UnitTestMultiparty.cpp L116-L210](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultiparty.cpp#L116-L210)

### Test Case Counts by Category

| Test File | Test Categories | Approximate Test Cases |
| --- | --- | --- |
| `UnitTestSHE.cpp` | ADD_PACKED, MULT_COEF_PACKED, MULT_PACKED, EVALATINDEX, EVALMERGE, EVALSUM, METADATA, KS_SINGLE_CRT, KS_MOD_REDUCE_DCRT, EVALSQUARE | 400+ parameterized tests |
| `UnitTestBGVrns.cpp` | ADD_PACKED, MULT_PACKED, EVALATINDEX, EVALMERGE, RE_ENCRYPTION, AUTO_LEVEL_REDUCE, COMPRESS, EVAL_FAST_ROTATION, METADATA | 80+ parameterized tests |
| `UnitTestCKKSrnsSerialize.cpp` | CONTEXT_WITH_SERTYPE, KEYS_AND_CIPHERTEXTS, NO_CRT_TABLES | 24+ serialization tests |
| `UnitTestBGVrnsSerialize.cpp` | CONTEXT, KEYS_AND_CIPHERTEXTS | 16+ serialization tests |
| `UnitTestMultiparty.cpp` | CKKSRNS_TEST, BFVRNS_TEST, BGVRNS_TEST, TEST_ABORTS | 100+ multiparty tests |
| `UnitTestENCRYPT.cpp` | STRING_TEST, COEF_PACKED_TEST | 32+ encryption tests |
| `UnitTestEvalMult.cpp` | EVAL_MULT_ERROR_HANDLING, EVAL_MULT_MANY_ERROR_HANDLING, RELIN_TEST | 60+ multiplication tests |
| `UnitTestPRE.cpp` | RE_ENCRYPT | 16+ PRE tests |
| `UnitTestBGVrnsAutomorphism.cpp` | BGVRNS_AUTOMORPHISM, EVAL_AT_INDX_PACKED_ARRAY, EVAL_SUM_PACKED_ARRAY | Variable (CSV-driven) |

Sources: [src/pke/unittest/UnitTestSHE.cpp L154-L1000](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L154-L1000)

 [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L149-L247](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L149-L247)

## Verification Methods

### Numerical Comparison with checkEquality

```mermaid
flowchart TD

subgraph Usage_Patterns ["Usage Patterns"]
end

subgraph Comparison_Logic ["Comparison Logic"]
end

subgraph checkEquality_Function_Signature ["checkEquality Function Signature"]
end

FuncSig["template<typename T>void checkEquality(  const std::vector<T>& a,  const std::vector<T>& b,  double epsilon,  const std::string& failmsg)"]
LengthCheck["a.size() ==b.size()?"]
IterateElements["For each index i"]
CalcDiff["diff = |a[i] - b[i]|"]
CompareEps["diff <= epsilon?"]
Success["All elements matchwithin tolerance"]
Fail["EXPECT_TRUE(false)Output failmsg"]
CKKS_Usage["CKKS Testseps = EPSILON (1e-7)checkEquality(  result->GetCKKSPackedValue(),  expected->GetCKKSPackedValue(),  eps, 'CKKS operation fails')"]
BGV_Usage["BGV/BFV Testseps = EPSILON (exact)checkEquality(  result->GetPackedValue(),  expected->GetPackedValue(),  eps, 'BGV operation fails')"]
CoefPacked_Usage["Coefficient PackedcheckEquality(  result->GetCoefPackedValue(),  expected->GetCoefPackedValue(),  eps, 'Coef operation fails')"]

    FuncSig --> LengthCheck
    LengthCheck --> Fail
    LengthCheck --> IterateElements
    IterateElements --> CalcDiff
    CalcDiff --> CompareEps
    CompareEps --> Fail
    CompareEps --> IterateElements
    IterateElements --> Success
```

**checkEquality Verification**: The `checkEquality()` template function compares two vectors element-wise, verifying that absolute differences remain within epsilon tolerance. For CKKS (approximate arithmetic), epsilon is typically `EPSILON` (1e-7) to account for rounding errors. For BGV/BFV (exact arithmetic), epsilon is effectively zero. The function supports three plaintext types: `GetCKKSPackedValue()` for complex CKKS values, `GetPackedValue()` for integer-packed values, and `GetCoefPackedValue()` for coefficient-packed values. Failures trigger `EXPECT_TRUE(false)` with the provided failure message.

Sources: [src/pke/unittest/UnitTestUtils.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestUtils.h)

 [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp

313](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L313-L313)

 [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp L263-L266](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp#L263-L266)

### Automorphism Pattern Verification

```mermaid
flowchart TD

subgraph Usage_in_Rotation_Tests ["Usage in Rotation Tests"]
end

subgraph Verification ["Verification"]
end

subgraph Pattern_Calculation ["Pattern Calculation"]
end

subgraph CheckAutomorphism_Function ["CheckAutomorphism Function"]
end

Input["CheckAutomorphism(  const std::vector<int64_t>& input,  const std::vector<int64_t>& output,  uint32_t index,  uint32_t M)"]
GenGroup["usint gen = GeneratorVal(M)Find generator for cyclotomic order M"]
CalcNewIdx["For each position i:newIdx = (i * index) mod M"]
MapGenerator["Map through generator:computedOutput[i] = input[newIdx]"]
Compare["Compare output ==computedOutput"]
Success["Pattern matches:Rotation correctly applied"]
Fail["Pattern mismatch:EXPECT_EQ fails"]
RotTest["Test: EvalAtIndexindex = 2input = {1,2,3,4,5,6,7,8}"]
Rotate["cResult = cc->EvalAtIndex(  ciphertext, index)"]
Decrypt["cc->Decrypt(secretKey,  cResult, &result)"]
Check["CheckAutomorphism(  input, result->GetPackedValue(),  index, cyclotomicOrder)"]

    Input --> GenGroup
    GenGroup --> CalcNewIdx
    CalcNewIdx --> MapGenerator
    MapGenerator --> Compare
    Compare --> Success
    Compare --> Fail
    RotTest --> Rotate
    Rotate --> Decrypt
    Decrypt --> Check
    Check --> Input
```

**CheckAutomorphism Verification**: The `CheckAutomorphism()` function verifies that rotation operations correctly apply automorphisms by computing the expected output pattern. Given an automorphism index and cyclotomic order M, it calculates the generator, maps each input position i to `(i * index) mod M`, and verifies the output matches this pattern. This validates that `EvalAtIndex()` and `EvalRotate()` operations correctly permute ciphertext slots according to the specified automorphism.

Sources: [src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp L198-L270](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp#L198-L270)

 [src/pke/unittest/UnitTestUtils.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestUtils.h)

### Error Handling Test Pattern

```mermaid
flowchart TD

subgraph Exception_Handling ["Exception Handling"]
end

subgraph Error_Injection ["Error Injection"]
end

subgraph Error_Test_Structure ["Error Test Structure"]
end

TestCaseError["enum TEST_CASE_ERRORSUCCESS = 0INVALID_PRIVATE_KEYINVALID_PUBLIC_KEYINVALID_PLAINTEXT_ENCRYPTINVALID_CIPHERTEXT_ERROR1INVALID_CIPHERTEXT_DECRYPTNO_KEY_GEN_CALL"]
TestData["TEST_CASE_UTGENERAL_EVALMULTtestCaseType: EVAL_MULT_ERROR_HANDLINGparams: UnitTestCCParamserror: TEST_CASE_ERROR"]
SwitchError["switch (testData.error)"]
InjectNull["Case INVALID_PRIVATE_KEY:  secretKey = nullptr"]
InjectInvalid["Case INVALID_CIPHERTEXT_ERROR1:  ciphertext1 = nullptr"]
SkipKeyGen["Case NO_KEY_GEN_CALL:  Skip EvalMultKeyGen()"]
Normal["Case SUCCESS:  Normal execution"]
TryCatch["try {  Execute operation} catch (std::exception& e) {"]
ExpectError["if (error != SUCCESS)  EXPECT_* passes (error caught)else  FAIL (unexpected error)"]
ExpectSuccess["if (error == SUCCESS)  EXPECT_* passes (no error)else  FAIL (expected error missing)"]

    TestCaseError --> TestData
    TestData --> SwitchError
    SwitchError --> InjectNull
    SwitchError --> InjectInvalid
    SwitchError --> SkipKeyGen
    SwitchError --> Normal
    InjectNull --> TryCatch
    InjectInvalid --> TryCatch
    SkipKeyGen --> TryCatch
    Normal --> TryCatch
    TryCatch --> ExpectError
    TryCatch --> ExpectSuccess
```

**Error Handling Tests**: Error handling tests use the `TEST_CASE_ERROR` enum to systematically inject invalid conditions (null keys, invalid ciphertexts, missing key generation) and verify that appropriate exceptions are thrown. Tests execute within `try-catch` blocks and use conditional assertions: when `error != SUCCESS`, the test expects an exception and passes if caught; when `error == SUCCESS`, the test expects normal completion and fails if an exception occurs. This pattern validates both positive functionality and defensive error checking.

Sources: [src/pke/unittest/UnitTestEvalMult.cpp L67-L81](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestEvalMult.cpp#L67-L81)

 [src/pke/unittest/UnitTestEvalMult.cpp L127-L445](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestEvalMult.cpp#L127-L445)

## Serialization Testing

### Serialization Test Coverage

```mermaid
flowchart TD

subgraph Test_Pattern_Evaluation_Keys ["Test Pattern: Evaluation Keys"]
end

subgraph Test_Pattern_Keys_and_Ciphertexts ["Test Pattern: Keys and Ciphertexts"]
end

subgraph Test_Pattern_Context_Serialization ["Test Pattern: Context Serialization"]
end

subgraph Serialized_Objects ["Serialized Objects"]
end

subgraph Serialization_Types ["Serialization Types"]
end

SerType["SerType enum• JSON• BINARY"]
Context["CryptoContext• Parameters• Scheme configuration• Element precompute"]
Keys["Keys• PublicKey• PrivateKey• EvalMultKey• EvalSumKey• EvalAutomorphismKey"]
Ciphertext["Ciphertext• Elements• Metadata• Level/Depth info"]
SerContext["std::stringstream sSerial::Serialize(cc, s, sertype)"]
Release["CryptoContextFactory::ReleaseAllContexts()Clear existing context"]
DeserContext["CryptoContext cc_newSerial::Deserialize(cc_new, s, sertype)"]
VerifyContext["EXPECT_TRUE(cc_new)EXPECT_EQ(contextCount, 1)"]
GenKeys["KeyPair kp = cc->KeyGen()cc->EvalMultKeyGen(kp.secretKey)"]
SerKeys["Serial::Serialize(kp.publicKey, s, sertype)Serial::Serialize(kp.secretKey, s, sertype)"]
DeserKeys["KeyPair kp_newSerial::Deserialize(kp_new.publicKey, s, sertype)Serial::Deserialize(kp_new.secretKey, s, sertype)"]
VerifyKeys["EXPECT_EQ(*kp.publicKey, *kp_new.publicKey)EXPECT_EQ(*kp.secretKey, *kp_new.secretKey)"]
EncryptTest["ct = cc->Encrypt(kp.publicKey, plaintext)"]
SerCT["Serial::Serialize(ct, s, sertype)"]
DeserCT["Ciphertext ct_newSerial::Deserialize(ct_new, s, sertype)"]
VerifyCT["EXPECT_EQ(*ct, *ct_new)Decrypt and verify plaintext"]
SerEvalMult["SerializeEvalMultKey(s, sertype, keyTag)SerializeEvalMultKey(s, sertype, cc)SerializeEvalMultKey(s, sertype)"]
SerEvalSum["SerializeEvalSumKey(s, sertype, keyTag)SerializeEvalSumKey(s, sertype, cc)SerializeEvalSumKey(s, sertype)"]
ClearKeys["ClearEvalMultKeys()ClearEvalSumKeys()ReleaseAllContexts()"]
DeserEvalKeys["DeserializeEvalMultKey(s, sertype)DeserializeEvalSumKey(s, sertype)"]
VerifyEvalKeys["EXPECT_EQ(GetAllEvalMultKeys().size(), expectedCount)EXPECT_EQ(GetContextCount(), expectedCount)"]

    SerType --> Context
    SerType --> Keys
    SerType --> Ciphertext
    Context --> SerContext
    SerContext --> Release
    Release --> DeserContext
    DeserContext --> VerifyContext
    Keys --> GenKeys
    GenKeys --> SerKeys
    SerKeys --> DeserKeys
    DeserKeys --> VerifyKeys
    Ciphertext --> EncryptTest
    EncryptTest --> SerCT
    SerCT --> DeserCT
    DeserCT --> VerifyCT
    GenKeys --> SerEvalMult
    GenKeys --> SerEvalSum
    SerEvalMult --> ClearKeys
    SerEvalSum --> ClearKeys
    ClearKeys --> DeserEvalKeys
    DeserEvalKeys --> VerifyEvalKeys
```

**Serialization Testing**: Serialization tests validate round-trip persistence for both JSON and BINARY formats using `Serial::Serialize()` and `Serial::Deserialize()`. The pattern: (1) Serialize object to `std::stringstream`; (2) Clear all contexts/keys; (3) Deserialize from stream; (4) Verify reconstructed objects equal originals using `EXPECT_EQ(*original, *deserialized)`. Evaluation key tests use three serialization scopes: single key by keyTag, all keys for a context, or all keys across all contexts. Tests verify correct reconstruction by checking key counts (`GetAllEvalMultKeys().size()`) and context counts (`GetContextCount()`).

Sources: [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp L185-L375](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp#L185-L375)

 [src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp L168-L350](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsSerialize.cpp#L168-L350)

### CRT Table Precomputation Control

```mermaid
flowchart TD

subgraph Purpose ["Purpose"]
end

subgraph Test_Pattern_with_CRT_Control ["Test Pattern with CRT Control"]
end

subgraph Precomputation_Control_Functions ["Precomputation Control Functions"]
end

Disable["DisablePrecomputeCRTTablesAfterDeserializaton()Sets SERIALIZE_PRECOMPUTE = false"]
Enable["EnablePrecomputeCRTTablesAfterDeserializaton()Sets SERIALIZE_PRECOMPUTE = true"]
GlobalFlag["globals.hstatic bool SERIALIZE_PRECOMPUTE"]
BeforeTest["Before key generation"]
DisableCall["DisablePrecomputeCRTTablesAfterDeserializaton()"]
KeyGenAndOps["KeyGen()Encrypt()Serialize/Deserialize"]
EndingCleanup["Ending cleanup"]
EnableCall["EnablePrecomputeCRTTablesAfterDeserializaton()"]
TearDown["TearDown()Clear contexts"]
Reason["Rationale: Disable CRT table precomputationduring serialization tests to verifythat deserialized contexts canfunction without precomputed tables"]

    Disable --> GlobalFlag
    Enable --> GlobalFlag
    BeforeTest --> DisableCall
    DisableCall --> KeyGenAndOps
    KeyGenAndOps --> EndingCleanup
    EndingCleanup --> EnableCall
    EnableCall --> TearDown
    DisableCall --> GlobalFlag
    EnableCall --> GlobalFlag
    Reason --> DisableCall
```

**CRT Precomputation Control**: Serialization tests use `DisablePrecomputeCRTTablesAfterDeserializaton()` before key generation to set the global flag `SERIALIZE_PRECOMPUTE = false`, preventing automatic CRT table precomputation after deserialization. This verifies that deserialized contexts function correctly without precomputed optimization tables, validating the completeness of serialized data. Tests call `EnablePrecomputeCRTTablesAfterDeserializaton()` in ending cleanup to restore normal behavior for subsequent tests.

Sources: [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp

217](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp#L217-L217)

 [src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp

358](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utckksrns/UnitTestCKKSrnsSerialize.cpp#L358-L358)

 [src/pke/unittest/UnitTestSer.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSer.h)

## Test Organization and Naming

### Test Class Hierarchy

```mermaid
flowchart TD

subgraph Test_Methods ["Test Methods"]
end

subgraph SetUp_and_TearDown ["SetUp and TearDown"]
end

subgraph OpenFHE_Test_Classes ["OpenFHE Test Classes"]
end

subgraph Google_Test_Base_Classes ["Google Test Base Classes"]
end

TestBase["::testing::TestBase class for all tests"]
TestWithParam["::testing::TestWithParam<T>Parameterized test base"]
UTGENERAL_SHE["UTGENERAL_SHE: TestWithParam<TEST_CASE_UTGENERAL_SHE>"]
UTBGVRNS["UTBGVRNS: TestWithParam<TEST_CASE_UTBGVRNS>"]
UTCKKSRNS_SER["UTCKKSRNS_SER: TestWithParam<TEST_CASE_UTCKKSRNS_SER>"]
UTGENERAL_MP["UTGENERAL_MULTIPARTY: TestWithParam<TEST_CASE_UTGENERAL_MULTIPARTY>"]
SetUp["SetUp() overridePre-test initialization(usually empty)"]
TearDown["TearDown() overridePost-test cleanupCryptoContextFactory::ReleaseAllContexts()PackedEncoding::Destroy()"]
TestMethod1["void UnitTest_Add_Packed(  const TEST_CASE_UTGENERAL_SHE& testData,  const std::string& failmsg = std::string())"]
TestMethod2["void UnitTest_Mult_Packed(  const TEST_CASE_UTGENERAL_SHE& testData,  const std::string& failmsg = std::string())"]
TestMethod3["void UnitTest_EvalSum(  const TEST_CASE_UTGENERAL_SHE& testData,  const std::string& failmsg = std::string())"]

    TestBase --> TestWithParam
    TestWithParam --> UTBGVRNS
```

**Test Class Structure**: OpenFHE test classes inherit from `::testing::TestWithParam<TEST_CASE_*>`, enabling parameterized testing. Each class implements `SetUp()` (typically empty) and `TearDown()` (releases all crypto contexts via `CryptoContextFactory::ReleaseAllContexts()` and may call `PackedEncoding::Destroy()`). Test methods accept a test case structure and optional failure message, execute the test logic, and use Google Test assertions for verification.

Sources: [src/pke/unittest/UnitTestSHE.cpp L345-L360](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L345-L360)

 [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L251-L276](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L251-L276)

### Test Registration with INSTANTIATE_TEST_SUITE_P

```mermaid
flowchart TD

subgraph TEST_P_Macro_Usage ["TEST_P Macro Usage"]
end

subgraph Test_Execution_Mapping ["Test Execution Mapping"]
end

subgraph Test_Registration_Components ["Test Registration Components"]
end

INSTANTIATE["INSTANTIATE_TEST_SUITE_P macro"]
SuiteName["Suite Namee.g., 'UnitTests'"]
ClassName["Test Class Namee.g., UTGENERAL_SHE"]
TestData["Test Data::testing::ValuesIn(testCases)"]
NameGen["Name Generator LambdatestName"]
MacroExpansion["INSTANTIATE_TEST_SUITE_P(  UnitTests,  UTGENERAL_SHE,  ::testing::ValuesIn(testCases),  testName)"]
GenerateTests["For each testCase in testCases:  Generate test instance"]
TestInstance["Test Instance:UnitTests/UTGENERAL_SHE.TEST_P/ADD_PACKED_01"]
TEST_P["TEST_P(UTGENERAL_SHE, UnitTests)"]
GetParam["auto testData = GetParam()"]
SwitchCase["switch (testData.testCaseType)"]
CallMethod["case ADD_PACKED:  UnitTest_Add_Packed(testData, ..)case MULT_PACKED:  UnitTest_Mult_Packed(testData, ...)"]

    INSTANTIATE --> MacroExpansion
    SuiteName --> MacroExpansion
    ClassName --> MacroExpansion
    TestData --> MacroExpansion
    NameGen --> MacroExpansion
    MacroExpansion --> GenerateTests
    GenerateTests --> TestInstance
    GetParam --> SwitchCase
    SwitchCase --> CallMethod
```

**Test Registration**: The `INSTANTIATE_TEST_SUITE_P` macro registers parameterized test suites by specifying: (1) suite name (e.g., "UnitTests"); (2) test class (e.g., `UTGENERAL_SHE`); (3) parameter values via `::testing::ValuesIn(testCases)`; (4) name generator lambda (`testName`). The macro generates one test instance per element in `testCases`, with names like "UnitTests/UTGENERAL_SHE.TEST_P/ADD_PACKED_01". The `TEST_P` macro retrieves parameters via `GetParam()`, switches on test type, and calls the corresponding test method.

Sources: [src/pke/unittest/UnitTestSHE.cpp L1161-L1165](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L1161-L1165)

 [src/pke/unittest/UnitTestSHE.cpp L1167-L1184](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L1167-L1184)

## Specialized Testing Infrastructure

### CSV-Driven Test Data

```mermaid
flowchart TD

subgraph CSV_Format ["CSV Format"]
end

subgraph Test_Case_Construction ["Test Case Construction"]
end

subgraph CSV_Test_Data_Loading ["CSV Test Data Loading"]
end

CSVFile["Test Data CSV FileUnitTestBGVrnsAutomorphism.csv"]
ReadFunc["readDataFile(testDataFileName)Returns vector<vector<string>>"]
ParseFunc["getTestData(FILE)Parses CSV rows into test cases"]
BaseTestCase["BaseTestCase• setCryptoContextParamsOverrides()• getCryptoContextParamOverrides()"]
TestStruct["TEST_CASE_UTBGVRNS_AUTOMORPHISM: BaseTestCase• testCaseType• description• error• indexList"]
Tokenize["tokenize(indexListStr, '|')Parse pipe-delimited indices"]
Format["CSV Columns:1. testCaseType (string)2. description3-N. Parameter overridesN+1. error typeN+2. index list (pipe-delimited)"]

    CSVFile --> ReadFunc
    ReadFunc --> ParseFunc
    ParseFunc --> BaseTestCase
    BaseTestCase --> TestStruct
    Format --> CSVFile
    TestStruct --> Tokenize
```

**CSV-Driven Testing**: Some test suites (e.g., `UnitTestBGVrnsAutomorphism.cpp`) load test data from CSV files using `readDataFile()`. The `getTestData(__FILE__)` function parses CSV rows into test case structures, extracting test type, description, parameter overrides, error conditions, and test-specific data (e.g., pipe-delimited rotation indices "1|2|3|5"). The `BaseTestCase` class provides `setCryptoContextParamsOverrides()` to parse parameter columns. This pattern enables large test matrices to be maintained externally as tabular data.

Sources: [src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp L138-L176](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrnsAutomorphism.cpp#L138-L176)

 [src/pke/unittest/UnitTestReadCSVData.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestReadCSVData.h)

### Metadata Testing

```mermaid
flowchart TD

subgraph Serialization_Test ["Serialization Test"]
end

subgraph Operation_Propagation ["Operation Propagation"]
end

subgraph Metadata_Test_Flow ["Metadata Test Flow"]
end

Setup["Setup test with metadata enabled"]
CreateMeta["std::map<std::string, std::string> metadatametadata['key1'] = 'value1'metadata['key2'] = 'value2'"]
Encrypt["ciphertext = cc->Encrypt(publicKey, plaintext)ciphertext->SetMetadata(metadata)"]
EvalOp["cResult = cc->EvalAdd(ciphertext1, ciphertext2)or cc->EvalMult(...)or cc->EvalRotate(...)"]
CheckProp["Verify metadata propagated:cResult->GetMetadata()"]
Serialize["Serial::Serialize(ciphertext, stream, sertype)"]
Deserialize["Serial::Deserialize(ciphertext_new, stream, sertype)"]
VerifyMeta["EXPECT_EQ(  ciphertext->GetMetadata(),  ciphertext_new->GetMetadata())"]

    Setup --> CreateMeta
    CreateMeta --> Encrypt
    Encrypt --> EvalOp
    EvalOp --> CheckProp
    Encrypt --> Serialize
    Serialize --> Deserialize
    Deserialize --> VerifyMeta
```

**Metadata Testing**: Metadata tests verify that string key-value maps attached to ciphertexts via `SetMetadata()` propagate correctly through homomorphic operations (Add, Mult, Rotate) and survive serialization/deserialization round-trips. Tests create metadata maps, attach them to ciphertexts, perform operations, and verify the result ciphertext contains the expected metadata using `GetMetadata()` and `EXPECT_EQ`.

Sources: [src/pke/unittest/UnitTestMetadataTest.h](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMetadataTest.h)

 [src/pke/unittest/UnitTestSHE.cpp

55](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L55-L55)

## Summary of Testing Infrastructure

The OpenFHE testing framework provides comprehensive validation through:

1. **Google Test Foundation**: Parameterized testing with `TestWithParam<>` enables systematic coverage across parameter combinations
2. **Structured Test Cases**: `TEST_CASE_UT*` structures encapsulate test type, description, parameters, and expected errors
3. **Parameter Management**: `UnitTestCCParams` and `UnitTestGenerateContext()` standardize context creation
4. **Verification Methods**:
* `checkEquality()` for numerical comparisons with epsilon tolerance
* `CheckAutomorphism()` for rotation pattern verification
* Error injection for exception handling validation
5. **Test Coverage**: Multi-dimensional matrix covering schemes × operations × techniques × security levels
6. **Serialization Testing**: Round-trip validation for JSON and BINARY formats with CRT precomputation control
7. **Specialized Testing**: CSV-driven tests, metadata propagation tests, error handling tests

The framework validates correctness across 400+ parameterized test cases in the main SHE suite alone, with additional specialized suites for each scheme, multiparty operations, proxy re-encryption, serialization, and error handling. This systematic approach ensures OpenFHE maintains correctness across its vast cryptographic parameter space.

Sources: [src/pke/unittest/UnitTestSHE.cpp L1-L1200](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestSHE.cpp#L1-L1200)

 [src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp L1-L600](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/utbgvrns/UnitTestBGVrns.cpp#L1-L600)

 [src/pke/unittest/UnitTestMultiparty.cpp L1-L500](https://github.com/pfsongzw/openfhe-development/blob/d8676598/src/pke/unittest/UnitTestMultiparty.cpp#L1-L500)