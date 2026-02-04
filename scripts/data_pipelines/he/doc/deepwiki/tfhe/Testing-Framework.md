# Testing Framework

> **Relevant source files**
> * [tfhe/src/integer/gpu/server_key/radix/tests_signed/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/tests_signed/mod.rs)
> * [tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs)
> * [tfhe/src/integer/server_key/radix_parallel/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/mod.rs)
> * [tfhe/src/integer/server_key/radix_parallel/tests_signed/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_signed/mod.rs)
> * [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs)

This document covers the testing framework used throughout the tfhe-rs codebase for validating homomorphic encryption operations across different backends (CPU, GPU) and parameter sets. The framework provides abstractions for parameterized testing, function execution patterns, and validation utilities that ensure correctness across the entire cryptographic stack.

For information about benchmarking and performance measurement, see [Benchmarking System](/zama-ai/tfhe-rs/6.1-benchmarking-system). For details about CI/CD infrastructure that orchestrates these tests, see [GitHub Actions Infrastructure](/zama-ai/tfhe-rs/7.1-github-actions-infrastructure).

## Test Execution Architecture

The testing framework is built around the concept of function executors that abstract the execution of operations across different backends while maintaining consistent test interfaces.

```mermaid
flowchart TD

subgraph Operation_Types ["Operation Types"]
end

subgraph Backend_Setup ["Backend Setup"]
end

subgraph Test_Framework_Core ["Test Framework Core"]
end

subgraph Test_Execution ["Test Execution"]
end

SETUP["setup() MethodInitialize Keys & Backend"]
EXECUTE["execute() MethodRun Operation"]
FE["FunctionExecutor"]
CPU_EXEC["CpuFunctionExecutor"]
GPU_EXEC["GpuFunctionExecutor"]
CPU_SETUP["CPU Setup"]
GPU_SETUP["GPU SetupCudaStreamsCudaServerKey"]
UNARY["Unary Operations(&RadixCiphertext) -> RadixCiphertext"]
BINARY["Binary Operations(&RadixCiphertext, &RadixCiphertext) -> RadixCiphertext"]
SCALAR["Scalar Operations(&RadixCiphertext, u64) -> RadixCiphertext"]
ASSIGN["Assign Operations(&mut RadixCiphertext, &RadixCiphertext) -> ()"]

    SETUP --> EXECUTE
```

**Sources:** [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs L528-L619](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs#L528-L619)

 [tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs L61-L84](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs#L61-L84)

The `FunctionExecutor` trait provides a generic interface for test execution with setup and execute phases. The `CpuFunctionExecutor` wraps CPU operations while `GpuFunctionExecutor` handles GPU operations with CUDA stream management.

## Parameterized Testing System

The framework uses macro-based parameterized testing to validate operations across multiple cryptographic parameter sets, ensuring comprehensive coverage of different security and performance configurations.

```mermaid
flowchart TD

subgraph Test_Configuration ["Test Configuration"]
end

subgraph Generated_Tests ["Generated Tests"]
end

subgraph Parameter_Sets ["Parameter Sets"]
end

subgraph Test_Generation_Macros ["Test Generation Macros"]
end

PARAM_MACRO["create_parameterized_test!"]
GPU_PARAM_MACRO["create_gpu_parameterized_test!"]
COVERAGE_PARAMS["Coverage ParametersCOVERAGE_PARAM_MESSAGE_2_CARRY_2"]
TEST_PARAMS["Test ParametersTEST_PARAM_MESSAGE_3_CARRY_3"]
GPU_PARAMS["GPU ParametersTEST_PARAM_GPU_MULTI_BIT_GROUP_4"]
CPU_TESTS["CPU Test Functionstest_function_param1test_function_param2"]
GPU_TESTS["GPU Test Functionstest_gpu_function_param1test_gpu_function_param2"]
NB_TESTS["nb_tests_for_params()Adaptive Test Count"]
MODULUS["unsigned_modulus()Parameter Validation"]
```

**Sources:** [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs L505-L526](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs#L505-L526)

 [tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs L32-L55](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs#L32-L55)

The macro system automatically generates test functions for each parameter set, with adaptive test counts based on parameter complexity. Coverage parameters use fewer iterations for faster CI execution, while full test parameters provide comprehensive validation.

## Function Executor Implementations

The framework implements multiple `FunctionExecutor` trait specializations to handle different operation signatures and backend requirements.

### CPU Function Executors

```mermaid
flowchart TD

subgraph Execute_Phase ["Execute Phase"]
end

subgraph Setup_Phase ["Setup Phase"]
end

subgraph CpuFunctionExecutor_Implementations ["CpuFunctionExecutor Implementations"]
end

UNARY_CPU["Unary: F: Fn(&ServerKey, I1) -> ONotTuple Constraint"]
BINARY_CPU["Binary: F: Fn(&ServerKey, I1, I2) -> O"]
TERNARY_CPU["Ternary: F: Fn(&ServerKey, I1, I2, I3) -> O"]
QUATERNARY_CPU["4-ary: F: Fn(&ServerKey, I1, I2, I3, I4) -> O"]
KEY_SETUP["Store Arc"]
FUNC_CALL["(self.func)(sks, ...args)"]
```

**Sources:** [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs L561-L619](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs#L561-L619)

### GPU Function Executors

```mermaid
flowchart TD

subgraph GPU_Execution_Flow ["GPU Execution Flow"]
end

subgraph GPU_Setup ["GPU Setup"]
end

subgraph GpuFunctionExecutor_Implementations ["GpuFunctionExecutor Implementations"]
end

GPU_UNARY["Unary GPU Operations"]
GPU_BINARY["Binary GPU Operations"]
GPU_SCALAR["Scalar GPU Operations"]
GPU_ASSIGN["Assign GPU Operations"]
GPU_OVERFLOWING["Overflowing GPU Operations"]
CUDA_STREAMS["CudaStreams::new_multi_gpu()"]
CUDA_SERVER_KEY["CudaServerKey::new()"]
GPU_CONTEXT["GpuContext{streams, sks}"]
TO_GPU["CudaRadixCiphertext::from_radix_ciphertext()"]
GPU_OP["GPU Operation Execution"]
FROM_GPU["to_radix_ciphertext()"]
```

**Sources:** [tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs L75-L116](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs#L75-L116)

 [tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs L150-L176](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs#L150-L176)

The GPU executors handle CUDA stream management and memory transfers between CPU and GPU representations of ciphertexts, providing seamless testing across compute backends.

## Test Parameter Management

The framework provides sophisticated parameter management to optimize test execution time while ensuring adequate coverage.

| Parameter Category | Test Count Strategy | Purpose |
| --- | --- | --- |
| Coverage Parameters | Fixed low count (1) | Fast CI execution with instrumentation |
| Standard Parameters | Adaptive based on modulus | Balanced coverage vs. performance |
| GPU Parameters | Specialized parameter sets | GPU-specific validation |

```mermaid
flowchart TD

subgraph Helper_Functions ["Helper Functions"]
end

subgraph Test_Count_Logic ["Test Count Logic"]
end

subgraph Parameter_Analysis ["Parameter Analysis"]
end

MODULUS_CALC["full_modulus = message_modulus * carry_modulus"]
BITS_CALC["Effective Bits Calculation"]
TARPAULIN_CHECK["cfg!(tarpaulin) Check"]
MODULUS_THRESHOLDS["Modulus Thresholds>= 8 bits: 5 tests>= 6 bits: 15 tests< 6 bits: 30 tests"]
NB_TESTS["nb_tests_for_params()"]
NB_SMALLER["nb_tests_smaller_for_params()"]
UNSIGNED_MOD["unsigned_modulus()"]
UNSIGNED_MOD_128["unsigned_modulus_u128()"]
```

**Sources:** [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs L64-L106](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs#L64-L106)

 [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs L261-L278](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs#L261-L278)

The `nb_tests_for_params` function adapts test iteration counts based on parameter complexity, with higher-security parameters requiring fewer iterations due to longer execution times.

## Validation and Helper Utilities

The framework includes comprehensive validation utilities for ensuring ciphertext correctness and mathematical properties under modular arithmetic.

### Block Validation Functions

```mermaid
flowchart TD

subgraph Validation_Criteria ["Validation Criteria"]
end

subgraph Validation_Functions ["Validation Functions"]
end

subgraph Expected_Values_Framework ["Expected Values Framework"]
end

EXP_NOISE["ExpectedNoiseLevels"]
PANIC_METHODS["panic_if_any_is_not_equal()panic_if_any_is_greater()"]
EXP_DEGREES["ExpectedDegrees"]
DEGREE_CHECK["panic_if_any_block_values_exceeds_its_degree()"]
MAX_CHECK["panic_if_any_block_info_exceeds_max_degree_or_noise()"]
CLEAN_CHECK["panic_if_any_block_is_not_clean()"]
TRIVIAL_CHECK["panic_if_any_block_is_not_clean_or_trivial()"]
DEGREE_VAL["Block value <= block.degree"]
NOISE_VAL["noise_level <= max_noise_level"]
CLEAN_VAL["degree <= message_modulus - 1noise_level == NOMINAL"]
TRIVIAL_VAL["is_trivial() || clean criteria"]
```

**Sources:** [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs L282-L415](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs#L282-L415)

 [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs L417-L504](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs#L417-L504)

### Modular Arithmetic Helpers

The framework provides helper functions for validating operations under different moduli, supporting both unsigned and signed integer testing.

```mermaid
flowchart TD

subgraph Shift_Helpers ["Shift Helpers"]
end

subgraph Rotation_Helpers ["Rotation Helpers"]
end

subgraph Signed_Helpers ["Signed Helpers"]
end

subgraph Unsigned_Helpers ["Unsigned Helpers"]
end

BLOCK_SHIFT_L["block_shift_left_helper()"]
BLOCK_SHIFT_R["block_shift_right_helper()"]
ROTATE_LEFT["rotate_left_helper()"]
BLOCK_ROTATE_L["block_rotate_left_helper()"]
ROTATE_RIGHT["rotate_right_helper()"]
BLOCK_ROTATE_R["block_rotate_right_helper()"]
OVERFLOW_ADD_S["signed_overflowing_add_under_modulus()"]
DIV_REM_FLOOR["signed_div_rem_floor_under_modulus()"]
OVERFLOW_SUB_S["signed_overflowing_sub_under_modulus()"]
ABS_VAL["absolute_value_under_modulus()"]
OVERFLOW_ADD_U["overflowing_add_under_modulus()"]
SUM_SLICE["overflowing_sum_slice_under_modulus()"]
OVERFLOW_SUB_U["overflowing_sub_under_modulus()"]
OVERFLOW_MUL_U["overflowing_mul_under_modulus()"]
```

**Sources:** [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs L225-L266](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs#L225-L266)

 [tfhe/src/integer/server_key/radix_parallel/tests_signed/mod.rs L275-L432](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_signed/mod.rs#L275-L432)

## Cross-Backend Testing Patterns

The framework ensures consistent behavior across CPU and GPU implementations through shared test patterns and validation logic.

### Test Case Inheritance

```mermaid
flowchart TD

subgraph GPU_Implementation ["GPU Implementation"]
end

subgraph CPU_Implementation ["CPU Implementation"]
end

subgraph Shared_Test_Cases ["Shared Test Cases"]
end

CASES_UNSIGNED["tests_cases_unsigned"]
FUNCTION_EXECUTOR["FunctionExecutor Trait"]
VALIDATION_FUNCS["Validation Functions"]
CPU_TESTS["CPU Test Modules"]
CPU_EXECUTOR["CpuFunctionExecutor"]
CPU_SERVER_KEY["ServerKey"]
GPU_TESTS["GPU Test Modules"]
GPU_EXECUTOR["GpuFunctionExecutor"]
CUDA_SERVER_KEY["CudaServerKey"]
CUDA_STREAMS["CudaStreams"]
```

**Sources:** [tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs L27-L29](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs#L27-L29)

 [tfhe/src/integer/gpu/server_key/radix/tests_signed/mod.rs L28-L29](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/tests_signed/mod.rs#L28-L29)

The framework promotes code reuse by having GPU tests import shared test cases and validation logic from the CPU implementation, ensuring consistent test coverage and behavior validation across both compute backends.