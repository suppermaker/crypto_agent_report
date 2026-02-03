# Integer Operations

> **Relevant source files**
> * [tfhe/src/integer/block_decomposition.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/block_decomposition.rs)
> * [tfhe/src/integer/server_key/radix/scalar_add.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix/scalar_add.rs)
> * [tfhe/src/integer/server_key/radix/scalar_sub.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix/scalar_sub.rs)
> * [tfhe/src/integer/server_key/radix/sub.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix/sub.rs)
> * [tfhe/src/integer/server_key/radix/tests.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix/tests.rs)
> * [tfhe/src/integer/server_key/radix_parallel/add.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/add.rs)
> * [tfhe/src/integer/server_key/radix_parallel/neg.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/neg.rs)
> * [tfhe/src/integer/server_key/radix_parallel/scalar_add.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/scalar_add.rs)
> * [tfhe/src/integer/server_key/radix_parallel/scalar_sub.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/scalar_sub.rs)
> * [tfhe/src/integer/server_key/radix_parallel/sub.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/sub.rs)
> * [tfhe/src/integer/server_key/radix_parallel/tests_cases_unsigned.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_cases_unsigned.rs)
> * [tfhe/src/integer/server_key/radix_parallel/tests_signed/test_neg.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_signed/test_neg.rs)
> * [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/test_neg.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/test_neg.rs)

This document covers the server-side homomorphic integer arithmetic operations in tfhe-rs, specifically focusing on radix-based parallel operations for encrypted integers. These operations enable computation on encrypted data without decryption, supporting both signed and unsigned integers with various algorithmic approaches for performance optimization.

For information about high-level integer APIs and client-side operations, see [Integer and Boolean Operations](/zama-ai/tfhe-rs/2.1-integer-and-boolean-operations). For core cryptographic primitives underlying these operations, see [Core Primitives and FFT](/zama-ai/tfhe-rs/3.3-core-primitives-and-fft).

## Operation Categories and Variants

The integer operations in tfhe-rs are organized into several categories based on their safety guarantees and performance characteristics:

```mermaid
flowchart TD

ServerKey["ServerKey"]
OperationTypes["Operation Types"]
Unchecked["unchecked_*"]
Checked["checked_*"]
Smart["smart_*"]
Default["default operations"]
UncheckedDesc["No capacity checkingFastest executionMay overflow"]
CheckedDesc["Validates capacityReturns ResultSafe but slower"]
SmartDesc["Auto carry propagationAdaptive performanceAlways succeeds"]
DefaultDesc["Clean input/outputPredictable performanceAlways safe"]
ArithmeticOps["Arithmetic Operations"]
Add["add operations"]
Sub["sub operations"]
Neg["neg operations"]
ScalarOps["scalar operations"]

    ServerKey --> OperationTypes
    OperationTypes --> Unchecked
    OperationTypes --> Checked
    OperationTypes --> Smart
    OperationTypes --> Default
    Unchecked --> UncheckedDesc
    Checked --> CheckedDesc
    Smart --> SmartDesc
    Default --> DefaultDesc
    ServerKey --> ArithmeticOps
    ArithmeticOps --> Add
    ArithmeticOps --> Sub
    ArithmeticOps --> Neg
    ArithmeticOps --> ScalarOps
```

**Operation Safety Levels:**

| Variant | Capacity Check | Carry Handling | Performance | Use Case |
| --- | --- | --- | --- | --- |
| `unchecked_*` | None | Manual | Fastest | Expert use, known safe inputs |
| `checked_*` | Pre-validation | Manual | Fast | When errors must be handled |
| `smart_*` | Auto-fix | Automatic | Variable | General purpose, adaptive |
| Default | Auto-clean | Automatic | Predictable | Production use, guaranteed clean state |

Sources: [tfhe/src/integer/server_key/radix/sub.rs L8-L325](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix/sub.rs#L8-L325)

 [tfhe/src/integer/server_key/radix_parallel/add.rs L102-L261](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/add.rs#L102-L261)

## Core Data Structures

### RadixCiphertext and Server Operations

```mermaid
flowchart TD

subgraph Block_Representation ["Block Representation"]
end

subgraph Server_Operations ["Server Operations"]
end

subgraph Ciphertext_Types ["Ciphertext Types"]
end

RadixCiphertext["RadixCiphertext(unsigned)"]
SignedRadixCiphertext["SignedRadixCiphertext(signed)"]
BooleanBlock["BooleanBlock(overflow flags)"]
ServerKey["ServerKey"]
IntegerRadixCiphertext["IntegerRadixCiphertext(trait)"]
Blocks["blocks: Vec<Ciphertext>"]
MessageModulus["message_modulus"]
CarryModulus["carry_modulus"]

    RadixCiphertext --> Blocks
    SignedRadixCiphertext --> Blocks
    ServerKey --> IntegerRadixCiphertext
    IntegerRadixCiphertext --> RadixCiphertext
    IntegerRadixCiphertext --> SignedRadixCiphertext
    Blocks --> MessageModulus
    Blocks --> CarryModulus
```

The `RadixCiphertext` represents encrypted integers as a vector of encrypted blocks, where each block contains a portion of the integer's bits. The `ServerKey` provides methods to operate on these ciphertexts homomorphically.

Sources: [tfhe/src/integer/server_key/radix_parallel/add.rs L3-L6](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/add.rs#L3-L6)

 [tfhe/src/integer/ciphertext/IntegerRadixCiphertext.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/ciphertext/IntegerRadixCiphertext.rs)

## Carry Propagation Algorithms

A critical aspect of radix integer operations is carry propagation - the process of handling carries that result from block-wise arithmetic operations.

### Algorithm Selection Strategy

```mermaid
flowchart TD

Input["Arithmetic Operation Input"]
CheckBits["Check bits per block >= 4"]
Sequential["Sequential Algorithm"]
AutoSelect["Automatic Selection"]
Heuristic["Performance Heuristic"]
CheckCost["should_parallel_propagation_be_faster()"]
Factors["Factors:• num_blocks• num_threads• block_modulus• grouping_size"]
Parallel["Parallel Algorithm"]
SeqSteps["• Process blocks sequentially• Carry from block i to i+1• O(n) latency"]
ParSteps["• Group blocks• Parallel within groups• Resolve group carries• Lower latency for large n"]

    Input --> CheckBits
    CheckBits --> Sequential
    CheckBits --> AutoSelect
    AutoSelect --> Heuristic
    Heuristic --> CheckCost
    CheckCost --> Factors
    Factors --> Parallel
    Factors --> Sequential
    Sequential --> SeqSteps
    Parallel --> ParSteps
```

The system automatically selects between sequential and parallel carry propagation based on performance heuristics considering the number of blocks, available threads, and cryptographic parameters.

Sources: [tfhe/src/integer/server_key/radix_parallel/add.rs L44-L100](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/add.rs#L44-L100)

 [tfhe/src/integer/server_key/radix_parallel/add.rs L409-L427](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/add.rs#L409-L427)

### Carry Propagation Implementation

```mermaid
flowchart TD

subgraph Algorithm_Selection ["Algorithm Selection"]
end

subgraph Parallel_Propagation ["Parallel Propagation"]
end

subgraph Sequential_Propagation ["Sequential Propagation"]
end

CarryPropagationAlgorithm["CarryPropagationAlgorithm"]
Sequential["Sequential"]
Parallel["Parallel"]
Automatic["Automatic"]
ParInput["Input Blocks"]
Group["Group into chunks"]
ParProcess["Parallel process groups"]
ResolveCarries["Resolve inter-group carries"]
Cleanup["Clean up results"]
SeqInput["Input Blocks"]
SeqProcess["Process Block i"]
ExtractCarry["Extract Carry"]
NextBlock["Add to Block i+1"]
SeqLoop["Continue to next block"]

    CarryPropagationAlgorithm --> Sequential
    CarryPropagationAlgorithm --> Parallel
    CarryPropagationAlgorithm --> Automatic
    ParInput --> Group
    Group --> ParProcess
    ParProcess --> ResolveCarries
    ResolveCarries --> Cleanup
    SeqInput --> SeqProcess
    SeqProcess --> ExtractCarry
    ExtractCarry --> NextBlock
    NextBlock --> SeqLoop
```

Sources: [tfhe/src/integer/server_key/radix_parallel/add.rs L8-L13](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/add.rs#L8-L13)

 [tfhe/src/integer/server_key/radix_parallel/add.rs L483-L542](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/add.rs#L483-L542)

## Arithmetic Operations Implementation

### Addition Operations

```mermaid
flowchart TD

subgraph Overflow_Detection ["Overflow Detection"]
end

AddInput["Addition Input"]
CheckCarries["Check block carries"]
DirectAdd["Direct Addition"]
PropagateFirst["Propagate carries first"]
UncheckedAdd["unchecked_add_parallelized()"]
CleanAdd["Clean addition"]
CarryProp["Carry Propagation"]
Sequential["advanced_add_assign_sequential"]
Parallel["advanced_add_assign_parallel"]
Result["Result RadixCiphertext"]
OverflowFlag["OutputFlag::Overflow"]
CarryFlag["OutputFlag::Carry"]
NoFlag["OutputFlag::None"]

    AddInput --> CheckCarries
    CheckCarries --> DirectAdd
    CheckCarries --> PropagateFirst
    DirectAdd --> UncheckedAdd
    PropagateFirst --> CleanAdd
    UncheckedAdd --> CarryProp
    CleanAdd --> CarryProp
    CarryProp --> Sequential
    CarryProp --> Parallel
    Sequential --> Result
    Parallel --> Result
    CarryProp --> OverflowFlag
    CarryProp --> CarryFlag
    CarryProp --> NoFlag
```

The addition implementation handles various scenarios including clean and dirty input carries, with support for overflow detection and different carry propagation strategies.

Sources: [tfhe/src/integer/server_key/radix_parallel/add.rs L103-L261](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/add.rs#L103-L261)

 [tfhe/src/integer/server_key/radix_parallel/add.rs L429-L481](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/add.rs#L429-L481)

### Subtraction Operations

```mermaid
flowchart TD

subgraph Overflow_Detection ["Overflow Detection"]
end

subgraph Advanced_Subtraction ["Advanced Subtraction"]
end

subgraph Subtraction_via_Addition ["Subtraction via Addition"]
end

UncheckedSub["unchecked_sub_assign()"]
UncheckedNeg["unchecked_neg()"]
UncheckedAddAssign["unchecked_add_assign()"]
SubInput["Subtraction Input"]
NegateRHS["Negate RHS"]
AddNegated["Add negated value"]
AdvancedSub["advanced_sub_assign_with_borrow"]
BorrowStates["compute_borrow_states()"]
ResolveBorrows["resolve_borrows()"]
SubResult["Subtraction Result"]
BorrowFlag["Borrow flag indicatesunsigned overflow"]
OverflowFlag["Overflow flag forsigned operations"]

    SubInput --> NegateRHS
    NegateRHS --> AddNegated
    AdvancedSub --> BorrowStates
    BorrowStates --> ResolveBorrows
    ResolveBorrows --> SubResult
    AddNegated --> AdvancedSub
    AdvancedSub --> BorrowFlag
    AdvancedSub --> OverflowFlag
    UncheckedSub --> UncheckedNeg
    UncheckedNeg --> UncheckedAddAssign
```

Subtraction is implemented primarily through negation followed by addition, with specialized borrow propagation for performance-critical paths.

Sources: [tfhe/src/integer/server_key/radix/sub.rs L78-L84](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix/sub.rs#L78-L84)

 [tfhe/src/integer/server_key/radix_parallel/sub.rs L339-L490](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/sub.rs#L339-L490)

## Scalar Operations

Operations between encrypted ciphertexts and plaintext scalars require special handling for block decomposition and carry propagation.

### Scalar Block Decomposition

```mermaid
flowchart TD

subgraph Scalar_Operations ["Scalar Operations"]
end

subgraph Decomposition_Options ["Decomposition Options"]
end

Scalar["Scalar Value"]
Decomposer["BlockDecomposer"]
BitsMask["bits_per_block mask"]
Decompose["Decompose into blocks"]
ScalarBlocks["Vector of scalar blocks"]
PadBlocks["Pad to ciphertext length"]
Operation["Apply to ciphertext blocks"]
EarlyStop["with_early_stop_at_zero()"]
PaddingBit["with_padding_bit()"]
BlockCount["with_block_count()"]
ScalarAdd["scalar_add_parallelized()"]
ScalarSub["scalar_sub_parallelized()"]
OverflowingScalar["overflowing_scalar_add()"]

    Scalar --> Decomposer
    Decomposer --> BitsMask
    BitsMask --> Decompose
    Decompose --> ScalarBlocks
    ScalarBlocks --> PadBlocks
    PadBlocks --> Operation
    Decomposer --> EarlyStop
    Decomposer --> PaddingBit
    Decomposer --> BlockCount
    Operation --> ScalarAdd
    Operation --> ScalarSub
    Operation --> OverflowingScalar
```

Sources: [tfhe/src/integer/block_decomposition.rs L147-L246](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/block_decomposition.rs#L147-L246)

 [tfhe/src/integer/server_key/radix_parallel/scalar_add.rs L10-L54](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/scalar_add.rs#L10-L54)

### Scalar Subtraction via Two's Complement

```mermaid
flowchart TD

subgraph Specialized_Scalar_Sub ["Specialized Scalar Sub"]
end

subgraph Twos_Complement_Implementation ["Two's Complement Implementation"]
end

TwosComplement["TwosComplementNegation trait"]
BitwiseNot["!scalar"]
AddOne["+1"]
ScalarSub["scalar_sub(ct, scalar)"]
TwosComp["scalar.twos_complement_negation()"]
ScalarAdd["scalar_add(ct, -scalar)"]
DirectSub["Direct scalar subtractionfor performance"]
BorrowLogic["Borrow propagationinstead of carry"]

    ScalarSub --> TwosComp
    TwosComp --> ScalarAdd
    ScalarAdd --> DirectSub
    DirectSub --> BorrowLogic
    TwosComplement --> BitwiseNot
    BitwiseNot --> AddOne
```

Scalar subtraction converts the operation to addition by negating the scalar using two's complement, though specialized implementations exist for performance.

Sources: [tfhe/src/integer/server_key/radix/scalar_sub.rs L7-L19](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix/scalar_sub.rs#L7-L19)

 [tfhe/src/integer/server_key/radix_parallel/scalar_sub.rs L102-L116](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/scalar_sub.rs#L102-L116)

## Testing and Validation Framework

### Test Execution Architecture

```mermaid
flowchart TD

subgraph Validation ["Validation"]
end

subgraph Test_Executors ["Test Executors"]
end

subgraph Test_Types ["Test Types"]
end

TestFramework["Testing Framework"]
FunctionExecutor["FunctionExecutor trait"]
Setup["setup(cks, sks)"]
Execute["execute(input) -> output"]
UncheckedTests["unchecked_*_test()"]
SmartTests["smart_*_test()"]
DefaultTests["default_*_test()"]
OverflowTests["overflowing_*_test()"]
CpuFunctionExecutor["CpuFunctionExecutor"]
TestCases["tests_cases_unsigned.rs"]
DegreeCheck["Degree validation"]
NoiseCheck["Noise level validation"]
CarryCheck["Clean carry validation"]
CorrectnessCheck["Decryption correctness"]

    TestFramework --> FunctionExecutor
    FunctionExecutor --> Setup
    FunctionExecutor --> Execute
    Setup --> UncheckedTests
    Execute --> SmartTests
    FunctionExecutor --> DefaultTests
    TestCases --> OverflowTests
    UncheckedTests --> DegreeCheck
    SmartTests --> NoiseCheck
    DefaultTests --> CarryCheck
    OverflowTests --> CorrectnessCheck
```

The testing framework uses a trait-based approach to test different operation variants with comprehensive validation of cryptographic properties.

Sources: [tfhe/src/integer/server_key/radix_parallel/tests_cases_unsigned.rs L21-L38](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_cases_unsigned.rs#L21-L38)

 [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/test_neg.rs L47-L116](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/test_neg.rs#L47-L116)

### Key Test Parameters and Validation

```mermaid
flowchart TD

subgraph Test_Coverage ["Test Coverage"]
end

subgraph Validation_Checks ["Validation Checks"]
end

subgraph Test_Parameters ["Test Parameters"]
end

NB_CTXT["NB_CTXT (block count)"]
MessageModulus["message_modulus"]
CarryModulus["carry_modulus"]
TestParams["TestParameters"]
ExpectedDegrees["ExpectedDegrees"]
ExpectedNoise["ExpectedNoiseLevels"]
BlockClean["block_carries_are_empty()"]
MaxDegreeCheck["max_degree validation"]
CornerCases["Corner cases(0, MAX, overflow)"]
RandomTests["Random value tests"]
ParameterSweep["Parameter combinations"]
Determinism["Deterministic execution"]

    TestParams --> ExpectedDegrees
    MessageModulus --> ExpectedNoise
    CarryModulus --> BlockClean
    ExpectedDegrees --> CornerCases
    ExpectedNoise --> RandomTests
    BlockClean --> ParameterSweep
    MaxDegreeCheck --> Determinism
```

Tests validate both functional correctness and cryptographic properties like noise levels and degree bounds across different parameter combinations.

Sources: [tfhe/src/integer/server_key/radix_parallel/tests_cases_unsigned.rs L16-L19](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_cases_unsigned.rs#L16-L19)

 [tfhe/src/integer/server_key/radix/tests.rs L26-L44](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix/tests.rs#L26-L44)