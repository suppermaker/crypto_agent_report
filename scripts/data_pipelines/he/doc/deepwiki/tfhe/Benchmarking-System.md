# Benchmarking System

> **Relevant source files**
> * [tfhe/src/core_crypto/gpu/algorithms/lwe_packing_keyswitch.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/gpu/algorithms/lwe_packing_keyswitch.rs)
> * [tfhe/src/core_crypto/gpu/algorithms/test/lwe_packing_keyswitch.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/core_crypto/gpu/algorithms/test/lwe_packing_keyswitch.rs)
> * [tfhe/src/integer/gpu/server_key/radix/tests_signed/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/tests_signed/mod.rs)
> * [tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs)
> * [tfhe/src/integer/oprf.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/oprf.rs)
> * [tfhe/src/integer/server_key/radix_parallel/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/mod.rs)
> * [tfhe/src/integer/server_key/radix_parallel/tests_signed/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_signed/mod.rs)
> * [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs)

This page documents the benchmarking infrastructure used throughout TFHE-rs for performance measurement and validation. The benchmarking system provides a unified framework for testing operations across CPU and GPU backends, different parameter sets, and various data types. It supports both micro-benchmarks for individual operations and comprehensive test suites for validating correctness and performance.

## FunctionExecutor Framework

The core of the benchmarking system is the `FunctionExecutor` trait, which provides a unified interface for executing operations across different backends and data types.

```mermaid
classDiagram
    class FunctionExecutor {
        «trait»
        +setup(cks: &RadixClientKey, sks: Arc<ServerKey>)
        +execute(input: I) : -> O
    }
    class CpuFunctionExecutor {
        +sks: Option<Arc<ServerKey>>
        +func: F
        +new(func: F) : -> Self
    }
    class GpuFunctionExecutor {
        +context: Option<GpuContext>
        +func: F
        +new(func: F) : -> Self
        +setup_from_keys(cks: &RadixClientKey, sks: &Arc<ServerKey>)
    }
    class GpuContext {
        +streams: CudaStreams
        +sks: CudaServerKey
    }
    class CudaStreams {
    }
    class CudaServerKey {
    }
    FunctionExecutor -- CpuFunctionExecutor
    FunctionExecutor -- GpuFunctionExecutor
    GpuFunctionExecutor --> GpuContext
    GpuContext --> CudaStreams
    GpuContext --> CudaServerKey
```

The `FunctionExecutor` trait abstracts the execution of operations, allowing the same test logic to work with both CPU and GPU implementations. The framework supports various input/output patterns including unary, binary, ternary, and 4-ary operations.

Sources:

* [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs L528-L620](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs#L528-L620)
* [tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs L61-L84](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs#L61-L84)

## CPU Function Executor

The `CpuFunctionExecutor` wraps CPU-based server key operations and provides implementations for different operation arities:

```mermaid
flowchart TD

subgraph Output_Types ["Output Types"]
end

subgraph Input_Types ["Input Types"]
end

subgraph CpuFunctionExecutor_Implementation_Patterns ["CpuFunctionExecutor Implementation Patterns"]
end

UnaryOps["Unary OperationsF: Fn(&ServerKey, I1) -> O"]
BinaryOps["Binary OperationsF: Fn(&ServerKey, I1, I2) -> O"]
TernaryOps["Ternary OperationsF: Fn(&ServerKey, I1, I2, I3) -> O"]
QuaternaryOps["4-ary OperationsF: Fn(&ServerKey, I1, I2, I3, I4) -> O"]
RefCiphertext["&RadixCiphertext"]
MutRefCiphertext["&mut RadixCiphertext"]
TupleInputs["(I1, I2, ..., IN)"]
VecInputs["&Vec"]
SingleOutput["RadixCiphertext"]
TupleOutput["(RadixCiphertext, BooleanBlock)"]
VoidOutput["() (for assign operations)"]
OptionalOutput["Option"]

    UnaryOps --> RefCiphertext
    BinaryOps --> TupleInputs
    TernaryOps --> TupleInputs
    QuaternaryOps --> TupleInputs
    UnaryOps --> SingleOutput
    BinaryOps --> TupleOutput
    TernaryOps --> VoidOutput
    QuaternaryOps --> OptionalOutput
```

The CPU executor supports various operation patterns including operations that return single values, tuples with overflow flags, assign operations that modify inputs in-place, and operations on collections.

Sources:

* [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs L561-L620](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs#L561-L620)
* [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs L531-L560](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs#L531-L560)

## Benchmark Categories

## GPU Function Executor

The `GpuFunctionExecutor` handles GPU-based operations through CUDA, managing GPU contexts, streams, and memory transfers:

```mermaid
flowchart TD

subgraph GPU_Operation_Flow ["GPU Operation Flow"]
end

subgraph GPU_Context_Management ["GPU Context Management"]
end

subgraph Supported_GPU_Operations ["Supported GPU Operations"]
end

UnaryGPU["Unary: &CudaUnsignedRadixCiphertext -> CudaUnsignedRadixCiphertext"]
BinaryGPU["Binary: (&CudaUnsignedRadixCiphertext, &CudaUnsignedRadixCiphertext) -> CudaUnsignedRadixCiphertext"]
ScalarGPU["Scalar: (&CudaUnsignedRadixCiphertext, u64) -> CudaUnsignedRadixCiphertext"]
OverflowGPU["Overflow: -> (CudaUnsignedRadixCiphertext, CudaBooleanBlock)"]
GpuContext["GpuContext"]
CudaStreams["CudaStreams"]
CudaServerKey["CudaServerKey"]
CPUInput["CPU Ciphertext Input"]
GPUTransfer["GPU TransferCudaUnsignedRadixCiphertext::from_radix_ciphertext"]
GPUCompute["GPU Computationfunc(&context.sks, &d_ctxt, &context.streams)"]
CPUTransfer["CPU Transfergpu_result.to_radix_ciphertext(&context.streams)"]
CPUOutput["CPU Ciphertext Output"]

    GpuContext --> CudaStreams
    GpuContext --> CudaServerKey
    CPUInput --> GPUTransfer
    GPUTransfer --> GPUCompute
    GPUCompute --> CPUTransfer
    CPUTransfer --> CPUOutput
    GpuContext --> GPUCompute
```

The GPU executor handles automatic memory transfers between CPU and GPU, manages CUDA streams for parallel execution, and supports the same operation patterns as the CPU executor but with GPU-specific data types.

Sources:

* [tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs L57-L84](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs#L57-L84)
* [tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs L86-L116](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs#L86-L116)
* [tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs L208-L233](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/gpu/server_key/radix/tests_unsigned/mod.rs#L208-L233)

## Parameter Management and Test Generation

The benchmarking system uses parameterized testing to evaluate operations across different cryptographic parameter sets:

```mermaid
flowchart TD

subgraph Test_Case_Creation ["Test Case Creation"]
end

subgraph Test_Count_Management ["Test Count Management"]
end

subgraph Parameter_Generation ["Parameter Generation"]
end

TestParameters["TestParameters"]
AtomicPatternParameters["AtomicPatternParameters"]
MessageModulus["message_modulus: MessageModulus"]
CarryModulus["carry_modulus: CarryModulus"]
nbTestsForParams["nb_tests_for_params(params)"]
FullModulus["full_modulus = message_modulus * carry_modulus"]
TestCount["Test iterations based on modulus size"]
CreateParameterizedTest["create_parameterized_test! macro"]
Coverage["Coverage parameters (tarpaulin)"]
NoCoverage["Non-coverage parameters"]

    TestParameters --> AtomicPatternParameters
    AtomicPatternParameters --> MessageModulus
    AtomicPatternParameters --> CarryModulus
    nbTestsForParams --> FullModulus
    FullModulus --> TestCount
    CreateParameterizedTest --> Coverage
    CreateParameterizedTest --> NoCoverage
    TestParameters --> nbTestsForParams
    TestCount --> CreateParameterizedTest
```

The system dynamically adjusts test iteration counts based on parameter complexity, with larger moduli requiring fewer iterations to balance test time while maintaining coverage.

| Modulus Size | Test Iterations (non-coverage) | Test Iterations (coverage) |
| --- | --- | --- |
| >= 8 bits (4_4) | 5 | 1 |
| >= 6 bits (3_3) | 15 | 1 |
| < 6 bits | 30 | 1 |

Sources:

* [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs L56-L84](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs#L56-L84)
* [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs L505-L526](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs#L505-L526)

## Test Validation and Helper Functions

The benchmarking system includes comprehensive validation functions to ensure correctness of operations:

```mermaid
flowchart TD

subgraph Rotation_and_Shift_Helpers ["Rotation and Shift Helpers"]
end

subgraph Expected_Values_Management ["Expected Values Management"]
end

subgraph Arithmetic_Helper_Functions ["Arithmetic Helper Functions"]
end

subgraph Block_Validation_Functions ["Block Validation Functions"]
end

RotateLeftHelper["rotate_left_helper"]
RotateRightHelper["rotate_right_helper"]
BlockRotateHelper["block_rotate_left_helper / block_rotate_right_helper"]
BlockShiftHelper["block_shift_left_helper / block_shift_right_helper"]
ExpectedNoiseLevels["ExpectedNoiseLevels"]
SetWith["set_with(iter)"]
ExpectedDegrees["ExpectedDegrees"]
PanicIfNotEqual["panic_if_any_is_not_equal"]
OverflowingAddMod["overflowing_add_under_modulus"]
OverflowingSubMod["overflowing_sub_under_modulus"]
OverflowingMulMod["overflowing_mul_under_modulus"]
UnsignedModulus["unsigned_modulus / unsigned_modulus_u128"]
PanicIfExceedsDegree["panic_if_any_block_values_exceeds_its_degree"]
PanicIfExceedsMax["panic_if_any_block_info_exceeds_max_degree_or_noise"]
PanicIfNotClean["panic_if_any_block_is_not_clean"]
PanicIfNotCleanOrTrivial["panic_if_any_block_is_not_clean_or_trivial"]

    ExpectedNoiseLevels --> SetWith
    ExpectedDegrees --> SetWith
    ExpectedNoiseLevels --> PanicIfNotEqual
    ExpectedDegrees --> PanicIfNotEqual
```

These validation functions ensure that ciphertext blocks maintain proper degrees, noise levels, and mathematical properties throughout operations.

Sources:

* [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs L282-L415](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs#L282-L415)
* [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs L225-L266](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs#L225-L266)
* [tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs L417-L504](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/src/integer/server_key/radix_parallel/tests_unsigned/mod.rs#L417-L504)

## Running Benchmarks

Benchmarks can be run locally using the provided Makefile targets or directly with Cargo:

| Target | Description | Command |
| --- | --- | --- |
| PBS | Run PBS benchmarks | `make bench_pbs` |
| KS | Run KS benchmarks | `make bench_ks` |
| PBS128 | Run 128-bit PBS benchmarks | `make bench_pbs128` |
| KS+PBS | Run KS+PBS benchmarks | `make bench_ks_pbs` |
| GPU PBS | Run PBS benchmarks on GPU | `make bench_pbs_gpu` |
| GPU KS | Run KS benchmarks on GPU | `make bench_ks_gpu` |

When running benchmarks, several environment variables can be used to customize behavior:

| Variable | Description | Values |
| --- | --- | --- |
| `__TFHE_RS_BENCH_TYPE` | Benchmark type | `latency` or `throughput` |
| `__TFHE_RS_PARAMS_SET` | Parameter set | `default` or `all` |
| `__TFHE_RS_PARAM_TYPE` | Parameter type | `multi_bit` or not set |
| `__TFHE_RS_FAST_BENCH` | Use limited bit sizes | `true` or `false` |

Sources:

* [tfhe/benches/utilities.rs L587-L611](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/benches/utilities.rs#L587-L611)
* [tfhe/benches/utilities.rs L539-L585](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/benches/utilities.rs#L539-L585)
* [.github/workflows/benchmark_gpu_common.yml

255-263](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/benchmark_gpu_common.yml#L255-L263)

## Benchmark Results Output

Benchmark results are output in JSON format with detailed information about the operation, parameters, and performance metrics. The output includes:

* Operation name and type
* Cryptographic parameters used
* Bit size and decomposition basis
* Execution type (sequential or parallel)
* Performance measurements (time, throughput)

These results can be analyzed using the Criterion framework's built-in reporting tools or processed by external tools for visualization and comparison.

Sources:

* [tfhe/benches/utilities.rs L429-L538](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/benches/utilities.rs#L429-L538)
* [tfhe/benches/core_crypto/pbs_bench.rs L380-L389](https://github.com/zama-ai/tfhe-rs/blob/215ded90/tfhe/benches/core_crypto/pbs_bench.rs#L380-L389)

## Conclusion

The Core Crypto Benchmarks provide essential performance metrics for the fundamental cryptographic operations in TFHE-rs. By systematically measuring both latency and throughput across different parameter sets and hardware configurations, these benchmarks help identify performance bottlenecks, guide optimization efforts, and track performance improvements over time.