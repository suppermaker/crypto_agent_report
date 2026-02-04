# Performance and Testing

> **Relevant source files**
> * [tfhe/src/integer/gpu/server_key/radix/tests_signed/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/tests_signed/mod.rs)
> * [tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs)
> * [tfhe/src/integer/server_key/radix_parallel/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/mod.rs)
> * [tfhe/src/integer/server_key/radix_parallel/tests_signed/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_signed/mod.rs)
> * [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs)

This document covers the performance measurement and testing infrastructure within tfhe-rs. The system provides comprehensive benchmarking capabilities, automated testing frameworks, and performance validation across CPU and GPU backends. For information about the CI/CD orchestration that executes these tests, see [GitHub Actions Infrastructure](/zama-ai/tfhe-rs/7.1-github-actions-infrastructure). For details about the specific benchmarking system implementation, see [Benchmarking System](/zama-ai/tfhe-rs/6.1-benchmarking-system).

## Testing Framework Architecture

The tfhe-rs testing system is built around a modular executor pattern that enables consistent testing across different backends (CPU, GPU) and operation types (signed, unsigned). The framework provides parameterized testing, performance validation, and comprehensive coverage of homomorphic operations.

### Test Executor Pattern

```mermaid
flowchart TD

subgraph GPU_Testing_Infrastructure ["GPU Testing Infrastructure"]
end

subgraph CPU_Testing_Infrastructure ["CPU Testing Infrastructure"]
end

subgraph Function_Executor_Framework ["Function Executor Framework"]
end

subgraph Test_Parameter_Management ["Test Parameter Management"]
end

TEST_PARAMS["TestParameters"]
NB_TESTS["nb_tests_for_params()"]
NB_SMALLER["nb_tests_smaller_for_params()"]
PARAM_SETS["Parameter Sets"]
FE["FunctionExecutor<Input, Output>"]
CPU_EXEC["CpuFunctionExecutor<F>"]
GPU_EXEC["GpuFunctionExecutor<F>"]
CPU_SETUP["setup()"]
CPU_EXECUTE["execute()"]
SERVER_KEY["ServerKey"]
RADIX_CLIENT["RadixClientKey"]
GPU_SETUP["setup_from_keys()"]
GPU_EXECUTE["execute()"]
CUDA_SERVER["CudaServerKey"]
CUDA_STREAMS["CudaStreams"]
GPU_CONTEXT["GpuContext"]
```

Sources: [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs L528-L619](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs#L528-L619)

 [tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs L57-L83](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs#L57-L83)

### Test Organization Structure

The testing framework organizes tests into hierarchical modules with specialized executors for different operation types:

| Test Category | Module | Executor Type | Key Functions |
| --- | --- | --- | --- |
| CPU Unsigned | `tests_unsigned` | `CpuFunctionExecutor` | Unary, Binary, Ternary, 4-ary operations |
| CPU Signed | `tests_signed` | `CpuFunctionExecutor` | Signed arithmetic, comparison operations |
| GPU Unsigned | `gpu::tests_unsigned` | `GpuFunctionExecutor` | CUDA-accelerated operations |
| GPU Signed | `gpu::tests_signed` | `GpuFunctionExecutor` | CUDA signed operations |

Sources: [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs L1-L37](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs#L1-L37)

 [tfhe/src/integer/server_key/radix_parallel/tests_signed/mod.rs L1-L26](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_signed/mod.rs#L1-L26)

 [tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs L1-L21](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs#L1-L21)

## Performance Validation Systems

### Parameter-Based Test Scaling

The testing system adjusts the number of test iterations based on the computational complexity of the cryptographic parameters:

```mermaid
flowchart TD

subgraph Test_Execution_Control ["Test Execution Control"]
end

subgraph Test_Count_Determination ["Test Count Determination"]
end

subgraph Parameter_Analysis ["Parameter Analysis"]
end

PARAMS["AtomicPatternParameters"]
MSG_MOD["message_modulus()"]
CARRY_MOD["carry_modulus()"]
FULL_MOD["full_modulus = msg * carry"]
BITS_CHECK["bits >= threshold?"]
SMALL_COUNT["5 iterations"]
MED_COUNT["15 iterations"]
LARGE_COUNT["30 iterations"]
TARPAULIN["coverage mode?"]
COVERAGE_COUNT["1 iteration"]
NB_TESTS["nb_tests_for_params()"]
NB_SMALLER["nb_tests_smaller_for_params()"]
EXPENSIVE_OPS["Expensive Operations"]
```

Sources: [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs L64-L106](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs#L64-L106)

### Block Validation Framework

The system provides comprehensive validation of ciphertext block properties to ensure correctness:

```mermaid
flowchart TD

subgraph Validation_Criteria ["Validation Criteria"]
end

subgraph Block_Validation_Functions ["Block Validation Functions"]
end

subgraph Expected_Values_Framework ["Expected Values Framework"]
end

EXPECTED_NOISE["ExpectedNoiseLevels"]
NOISE_EQUAL["panic_if_any_is_not_equal()"]
EXPECTED_DEGREES["ExpectedDegrees"]
DEGREE_GREATER["panic_if_any_is_greater()"]
BLOCK_VAL["Block Validation"]
EXCEEDS_DEGREE["panic_if_any_block_values_exceeds_its_degree()"]
EXCEEDS_MAX["panic_if_any_block_info_exceeds_max_degree_or_noise()"]
NOT_CLEAN["panic_if_any_block_is_not_clean()"]
NOT_CLEAN_TRIVIAL["panic_if_any_block_is_not_clean_or_trivial()"]
DEGREE_CHECK["degree <= block.degree"]
NOISE_CHECK["noise_level == NOMINAL"]
MAX_DEGREE["degree <= message_modulus - 1"]
TRIVIAL_CHECK["block.is_trivial()"]
```

Sources: [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs L282-L504](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs#L282-L504)

## GPU Testing Infrastructure

### CUDA Testing Framework

The GPU testing system provides specialized executors for CUDA operations with comprehensive type system support:

```mermaid
flowchart TD

subgraph CUDA_Type_Conversions ["CUDA Type Conversions"]
end

subgraph GPU_Function_Executors ["GPU Function Executors"]
end

subgraph GPU_Parameter_Sets ["GPU Parameter Sets"]
end

subgraph GPU_Context_Management ["GPU Context Management"]
end

GPU_PARAMS["GPU Test Parameters"]
TUNIFORM["PARAM_MESSAGE_2_CARRY_2_KS_PBS_TUNIFORM_2M128"]
MULTI_BIT_4["TEST_PARAM_GPU_MULTI_BIT_GROUP_4_MESSAGE_2_CARRY_2_KS_PBS_TUNIFORM_2M128"]
MULTI_BIT_3["TEST_PARAM_GPU_MULTI_BIT_GROUP_3_MESSAGE_3_CARRY_3_KS_PBS_GAUSSIAN_2M64"]
GPU_CONTEXT["GpuContext"]
CUDA_STREAMS["CudaStreams"]
CUDA_SERVER_KEY["CudaServerKey"]
MULTI_GPU["new_multi_gpu()"]
GPU_EXEC["GpuFunctionExecutor<F>"]
BINARY_EXEC["Binary Operations"]
UNARY_EXEC["Unary Operations"]
SCALAR_EXEC["Scalar Operations"]
VECTOR_EXEC["Vector Operations"]
CUDA_UNSIGNED["CudaUnsignedRadixCiphertext"]
CUDA_SIGNED["CudaSignedRadixCiphertext"]
CUDA_BOOLEAN["CudaBooleanBlock"]
FROM_RADIX["from_radix_ciphertext()"]
TO_RADIX["to_radix_ciphertext()"]
```

Sources: [tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs L57-L83](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs#L57-L83)

 [tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs L32-L52](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs#L32-L52)

### GPU Operation Type Support

The GPU testing framework supports extensive operation types through specialized `FunctionExecutor` implementations:

| Operation Type | Input Types | Output Types | Key Methods |
| --- | --- | --- | --- |
| Binary Ciphertext | `(&RadixCiphertext, &RadixCiphertext)` | `RadixCiphertext` | `execute()` |
| Binary Assign | `(&mut RadixCiphertext, &RadixCiphertext)` | `()` | `execute()` |
| Scalar Operations | `(&RadixCiphertext, u64)` | `RadixCiphertext` | `execute()` |
| Overflowing Operations | `(&RadixCiphertext, &RadixCiphertext)` | `(RadixCiphertext, BooleanBlock)` | `execute()` |
| Division Operations | `(&RadixCiphertext, &RadixCiphertext)` | `(RadixCiphertext, RadixCiphertext)` | `execute()` |
| Comparison Operations | `(&RadixCiphertext, &RadixCiphertext)` | `BooleanBlock` | `execute()` |

Sources: [tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs L86-L510](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs#L86-L510)

## Test Execution Patterns

### Parameterized Test Creation

The system uses macros to generate parameterized tests across different cryptographic parameter sets:

```mermaid
flowchart TD

subgraph Generated_Test_Functions ["Generated Test Functions"]
end

subgraph Coverage_vs_Full_Testing ["Coverage vs Full Testing"]
end

subgraph Test_Generation_Macros ["Test Generation Macros"]
end

CREATE_PARAM["create_parameterized_test!()"]
CREATE_GPU["create_gpu_parameterized_test!()"]
PARAM_SETS["Parameter Set Lists"]
COVERAGE["coverage parameters"]
NO_COVERAGE["no_coverage parameters"]
TARPAULIN["#[cfg(tarpaulin)]"]
INTEGER_TESTS["integer_full_propagate"]
GPU_TESTS["test_gpu_*"]
SIGNED_TESTS["integer_signed_*"]
UNSIGNED_TESTS["integer_unsigned_*"]

    COVERAGE --> TARPAULIN
```

Sources: [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs L505-L526](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs#L505-L526)

 [tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs L32-L52](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs#L32-L52)

### Test Constants and Configuration

The testing system defines constants to control test execution based on coverage requirements:

| Constant | Coverage Mode | Normal Mode | Purpose |
| --- | --- | --- | --- |
| `NB_CTXT` | 2 | 4 | Number of ciphertext blocks |
| `MAX_VEC_LEN` | 5 | 25 | Maximum vector length for tests |
| `MAX_NB_CTXT` | 8 | 8 | Maximum number of ciphertexts |

Sources: [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs L44-L54](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs#L44-L54)

## Arithmetic Test Helpers

The testing framework provides specialized helper functions for validating arithmetic operations under modular constraints:

```mermaid
flowchart TD

subgraph Modulus_Calculations ["Modulus Calculations"]
end

subgraph Unsigned_Arithmetic_Helpers ["Unsigned Arithmetic Helpers"]
end

subgraph Bit_Manipulation_Helpers ["Bit Manipulation Helpers"]
end

subgraph Signed_Arithmetic_Helpers ["Signed Arithmetic Helpers"]
end

ROTATE_LEFT["rotate_left_helper()"]
BLOCK_ROTATE["block_rotate_*_helper()"]
ROTATE_RIGHT["rotate_right_helper()"]
BLOCK_SHIFT["block_shift_*_helper()"]
SIGNED_ADD["signed_add_under_modulus()"]
SIGNED_DIV["signed_div_under_modulus()"]
SIGNED_SUB["signed_sub_under_modulus()"]
SIGNED_MUL["signed_mul_under_modulus()"]
SIGNED_REM["signed_rem_under_modulus()"]
OVERFLOW_ADD["overflowing_add_under_modulus()"]
OVERFLOW_SUB["overflowing_sub_under_modulus()"]
OVERFLOW_MUL["overflowing_mul_under_modulus()"]
OVERFLOW_SUM["overflowing_sum_slice_under_modulus()"]
UNSIGNED_MOD["unsigned_modulus()"]
UNSIGNED_MOD_128["unsigned_modulus_u128()"]
MODULUS_CALC["block_modulus^num_blocks"]
```

Sources: [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs L225-L278](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs#L225-L278)

 [tfhe/src/integer/server_key/radix_parallel/tests_signed/mod.rs L275-L432](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_signed/mod.rs#L275-L432)