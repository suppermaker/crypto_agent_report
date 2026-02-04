# GitHub Actions Infrastructure

> **Relevant source files**
> * [.github/workflows/aws_tfhe_fast_tests.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/aws_tfhe_fast_tests.yml)
> * [.github/workflows/aws_tfhe_integer_tests.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/aws_tfhe_integer_tests.yml)
> * [.github/workflows/aws_tfhe_signed_integer_tests.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/aws_tfhe_signed_integer_tests.yml)
> * [.github/workflows/aws_tfhe_tests.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/aws_tfhe_tests.yml)
> * [.github/workflows/aws_tfhe_wasm_tests.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/aws_tfhe_wasm_tests.yml)
> * [.github/workflows/benchmark_wasm_client.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/benchmark_wasm_client.yml)
> * [.github/workflows/benchmark_zk_pke.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/benchmark_zk_pke.yml)
> * [.github/workflows/code_coverage.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/code_coverage.yml)
> * [.github/workflows/csprng_randomness_tests.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/csprng_randomness_tests.yml)
> * [.github/workflows/gpu_fast_h100_tests.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/gpu_fast_h100_tests.yml)
> * [.github/workflows/gpu_fast_tests.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/gpu_fast_tests.yml)
> * [.github/workflows/gpu_full_multi_gpu_tests.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/gpu_full_multi_gpu_tests.yml)
> * [.github/workflows/gpu_signed_integer_classic_tests.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/gpu_signed_integer_classic_tests.yml)
> * [.github/workflows/gpu_signed_integer_h100_tests.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/gpu_signed_integer_h100_tests.yml)
> * [.github/workflows/gpu_signed_integer_tests.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/gpu_signed_integer_tests.yml)
> * [.github/workflows/gpu_unsigned_integer_classic_tests.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/gpu_unsigned_integer_classic_tests.yml)
> * [.github/workflows/gpu_unsigned_integer_h100_tests.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/gpu_unsigned_integer_h100_tests.yml)
> * [.github/workflows/gpu_unsigned_integer_tests.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/gpu_unsigned_integer_tests.yml)
> * [.github/workflows/sync_on_push.yml](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/sync_on_push.yml)

This document covers the comprehensive GitHub Actions CI/CD infrastructure that orchestrates testing, benchmarking, and quality assurance for the tfhe-rs project. This infrastructure manages automated testing across multiple cloud providers, various hardware configurations (CPU, GPU), and different execution environments (native, WASM). For information about release workflows and package distribution, see [Release and Distribution](/zama-ai/tfhe-rs/7.2-release-and-distribution).

## Architecture Overview

The GitHub Actions infrastructure implements a sophisticated multi-tier orchestration system that dynamically provisions cloud resources, executes tests across different hardware configurations, and provides comprehensive feedback mechanisms.

```mermaid
flowchart TD

subgraph Monitoring__Notification ["Monitoring & Notification"]
end

subgraph Test_Execution ["Test Execution"]
end

subgraph Cloud_Infrastructure ["Cloud Infrastructure"]
end

subgraph Orchestration_Layer ["Orchestration Layer"]
end

subgraph Workflow_Triggers ["Workflow Triggers"]
end

PR["Pull Request Events"]
PUSH["Push to main"]
SCHEDULE["Scheduled Runs"]
MANUAL["workflow_dispatch"]
SHOULD_RUN["should-run Job"]
FILE_DETECTION["tj-actions/changed-files"]
CONDITIONAL_LOGIC["Conditional Execution Logic"]
SLAB_ACTION["zama-ai/slab-github-runner"]
AWS_BACKEND["AWS Backend"]
HYPERSTACK_BACKEND["Hyperstack Backend"]
GITHUB_RUNNERS["GitHub Hosted Runners"]
CPU_TESTS["CPU Test Workflows"]
GPU_TESTS["GPU Test Workflows"]
WASM_TESTS["WASM Test Workflows"]
BENCHMARK_TESTS["Benchmark Workflows"]
SLACK_NOTIFY["Slack Notifications"]
COVERAGE_UPLOAD["Coverage Upload"]
ARTIFACT_STORAGE["Artifact Storage"]
```

Sources: [.github/workflows/aws_tfhe_fast_tests.yml

30-160](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/aws_tfhe_fast_tests.yml#L30-L160)

 [.github/workflows/gpu_fast_tests.yml

67-94](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/gpu_fast_tests.yml#L67-L94)

 [.github/workflows/benchmark_wasm_client.yml

59-78](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/benchmark_wasm_client.yml#L59-L78)

## Workflow Categories and Test Matrix

The infrastructure organizes testing into distinct categories, each optimized for specific hardware requirements and test characteristics.

### CPU-Based Workflows

```mermaid
flowchart TD

subgraph Test_Categories ["Test Categories"]
end

subgraph Instance_Profiles ["Instance Profiles"]
end

subgraph AWS_CPU_Workflows ["AWS CPU Workflows"]
end

FAST_CPU["aws_tfhe_fast_tests.yml"]
FULL_CPU["aws_tfhe_tests.yml"]
UINT_CPU["aws_tfhe_integer_tests.yml"]
SINT_CPU["aws_tfhe_signed_integer_tests.yml"]
WASM_CPU["aws_tfhe_wasm_tests.yml"]
CODE_COV["code_coverage.yml"]
CPU_SMALL["cpu-small Profile"]
CPU_BIG["cpu-big Profile"]
CORE_CRYPTO["test_core_crypto"]
BOOLEAN["test_boolean"]
SHORTINT["test_shortint_ci"]
INTEGER["test_integer_ci"]
HIGH_LEVEL["test_high_level_api"]
C_API["test_c_api"]
NODEJS["test_nodejs_wasm_api_ci"]
```

Sources: [.github/workflows/aws_tfhe_fast_tests.yml

152-153](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/aws_tfhe_fast_tests.yml#L152-L153)

 [.github/workflows/aws_tfhe_tests.yml

161-162](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/aws_tfhe_tests.yml#L161-L162)

 [.github/workflows/aws_tfhe_wasm_tests.yml

46-47](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/aws_tfhe_wasm_tests.yml#L46-L47)

### GPU-Based Workflows

```mermaid
flowchart TD

subgraph GPU_Test_Types ["GPU Test Types"]
end

subgraph GPU_Profiles ["GPU Profiles"]
end

subgraph GPU_Test_Matrix ["GPU Test Matrix"]
end

GPU_FAST["gpu_fast_tests.yml"]
GPU_H100_FAST["gpu_fast_h100_tests.yml"]
GPU_MULTI["gpu_full_multi_gpu_tests.yml"]
GPU_UINT["gpu_unsigned_integer_tests.yml"]
GPU_SINT["gpu_signed_integer_tests.yml"]
GPU_UINT_H100["gpu_unsigned_integer_h100_tests.yml"]
GPU_SINT_H100["gpu_signed_integer_h100_tests.yml"]
GPU_UINT_CLASSIC["gpu_unsigned_integer_classic_tests.yml"]
GPU_SINT_CLASSIC["gpu_signed_integer_classic_tests.yml"]
GPU_TEST["gpu-test Profile(RTXA6000)"]
SINGLE_H100["single-h100 Profile(H100)"]
MULTI_GPU["multi-gpu-test Profile(Multiple GPUs)"]
CORE_GPU["test_core_crypto_gpu"]
BACKEND_GPU["test_cuda_backend"]
COMPRESSION_GPU["test_integer_compression_gpu"]
UINT_MULTI_BIT["test_unsigned_integer_multi_bit_gpu_ci"]
SINT_MULTI_BIT["test_signed_integer_multi_bit_gpu_ci"]
```

Sources: [.github/workflows/gpu_fast_tests.yml

85-86](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/gpu_fast_tests.yml#L85-L86)

 [.github/workflows/gpu_fast_h100_tests.yml

93-94](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/gpu_fast_h100_tests.yml#L93-L94)

 [.github/workflows/gpu_full_multi_gpu_tests.yml

87-88](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/gpu_full_multi_gpu_tests.yml#L87-L88)

## Cloud Infrastructure Management

The infrastructure uses a centralized cloud resource management system through the `zama-ai/slab-github-runner` action to provision and manage compute instances across multiple cloud providers.

### Instance Lifecycle Pattern

```mermaid
flowchart TD

subgraph Backend_Selection ["Backend Selection"]
end

subgraph Instance_Management ["Instance Management"]
end

subgraph Standard_Workflow_Pattern ["Standard Workflow Pattern"]
end

TRIGGER["Workflow Trigger"]
SHOULD_RUN_JOB["should-run Job"]
SETUP_INSTANCE["setup-instance Job"]
MAIN_JOB["Main Test Job"]
TEARDOWN["teardown-instance Job"]
SLAB_START["zama-ai/slab-github-runnermode: start"]
SLAB_STOP["zama-ai/slab-github-runnermode: stop"]
FALLBACK["GitHub Runner Fallback"]
AWS_BACKEND["backend: aws"]
HYPERSTACK_BACKEND["backend: hyperstack"]
PROFILE_SELECTION["Profile Selection(cpu-small, cpu-big, gpu-test, etc.)"]
```

Sources: [.github/workflows/aws_tfhe_fast_tests.yml

134-160](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/aws_tfhe_fast_tests.yml#L134-L160)

 [.github/workflows/gpu_fast_tests.yml

67-94](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/gpu_fast_tests.yml#L67-L94)

 [.github/workflows/aws_tfhe_fast_tests.yml

290-305](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/aws_tfhe_fast_tests.yml#L290-L305)

### Profile Configuration Matrix

| Profile | Backend | Hardware | Use Case |
| --- | --- | --- | --- |
| `cpu-small` | AWS | m6i.4xlarge | WASM tests, coverage |
| `cpu-big` | AWS | m6i.32xlarge, hpc7a.96xlarge | CPU-intensive tests |
| `bench` | AWS | hpc7a.96xlarge | Benchmarking |
| `gpu-test` | Hyperstack | RTXA6000 | Standard GPU tests |
| `single-h100` | Hyperstack | H100 | High-performance GPU tests |
| `multi-gpu-test` | Hyperstack | Multiple GPUs | Multi-GPU validation |

Sources: [.github/workflows/aws_tfhe_fast_tests.yml

152-153](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/aws_tfhe_fast_tests.yml#L152-L153)

 [.github/workflows/gpu_fast_tests.yml

85-86](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/gpu_fast_tests.yml#L85-L86)

 [.github/workflows/benchmark_zk_pke.yml

118-119](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/benchmark_zk_pke.yml#L118-L119)

## File Change Detection and Test Optimization

The infrastructure implements sophisticated file change detection to minimize unnecessary test execution and optimize CI/CD performance.

### Change Detection Configuration

```mermaid
flowchart TD

subgraph Test_Triggering_Logic ["Test Triggering Logic"]
end

subgraph File_Change_Categories ["File Change Categories"]
end

DEPENDENCIES["dependencies:tfhe/Cargo.tomltfhe-csprng/tfhe-fft/tfhe-zk-pok/**"]
CORE_CRYPTO["core_crypto:tfhe/src/core_crypto/**"]
BOOLEAN["boolean:tfhe/src/boolean/**"]
SHORTINT["shortint:tfhe/src/shortint/**"]
INTEGER["integer:tfhe/src/integer/**"]
GPU["gpu:backends/tfhe-cuda-backend/tfhe/src/integer/gpu/"]
WASM["wasm:tfhe/js_on_wasm_tests/tfhe/web_wasm_parallel_tests/"]
HIGH_LEVEL["high_level_api:tfhe/src/!tfhe/src/c_api/"]
CHANGED_FILES["tj-actions/changed-files"]
CONDITIONAL_OUTPUTS["Conditional Job Outputs"]
TEST_EXECUTION["Selective Test Execution"]
```

Sources: [.github/workflows/aws_tfhe_fast_tests.yml

69-117](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/aws_tfhe_fast_tests.yml#L69-L117)

 [.github/workflows/gpu_fast_tests.yml

45-66](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/gpu_fast_tests.yml#L45-L66)

### Conditional Execution Patterns

The workflows implement complex conditional logic to determine test execution:

```
# Example from aws_tfhe_fast_tests.yml
integer_test: ${{ env.IS_PULL_REQUEST == 'false' ||
  steps.changed-files.outputs.integer_any_changed ||
  steps.changed-files.outputs.dependencies_any_changed }}
```

This pattern ensures tests run when:

* Not a pull request (scheduled/manual runs)
* Relevant files have changed
* Dependencies have changed

Sources: [.github/workflows/aws_tfhe_fast_tests.yml

48-50](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/aws_tfhe_fast_tests.yml#L48-L50)

 [.github/workflows/aws_tfhe_tests.yml

49-51](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/aws_tfhe_tests.yml#L49-L51)

## Security and Access Control

The infrastructure implements a dual-access pattern to support both internal development and external contributions while maintaining security.

### Access Control Patterns

```mermaid
flowchart TD

subgraph External_Resources ["External Resources"]
end

subgraph Internal_Resources ["Internal Resources"]
end

subgraph Access_Control_Logic ["Access Control Logic"]
end

SECRET_CHECK["SECRETS_AVAILABLE Check"]
INTERNAL_PATH["Internal Development Path"]
EXTERNAL_PATH["External Contribution Path"]
SLAB_RUNNER["zama-ai/slab-github-runner"]
CLOUD_INSTANCES["AWS/Hyperstack Instances"]
SECRET_ACCESS["Full Secret Access"]
GITHUB_RUNNERS["GitHub Hosted Runners"]
LIMITED_ACCESS["Limited Functionality"]
FALLBACK_INSTANCES["Predefined Runner Groups"]
```

Sources: [.github/workflows/aws_tfhe_fast_tests.yml

18-20](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/aws_tfhe_fast_tests.yml#L18-L20)

 [.github/workflows/gpu_fast_tests.yml

18-20](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/gpu_fast_tests.yml#L18-L20)

### Environment Variables and Secrets

| Environment Variable | Purpose | Scope |
| --- | --- | --- |
| `SECRETS_AVAILABLE` | Determines access level | All workflows |
| `SLAB_ACTION_TOKEN` | Cloud instance management | Internal only |
| `JOB_SECRET` | Instance authentication | Internal only |
| `SLACK_WEBHOOK` | Notification system | Internal only |
| `CHECKOUT_TOKEN` | Repository access | All workflows |
| `EXTERNAL_CONTRIBUTION_RUNNER` | Fallback runner specification | External contributions |

Sources: [.github/workflows/aws_tfhe_fast_tests.yml

4-21](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/aws_tfhe_fast_tests.yml#L4-L21)

 [.github/workflows/gpu_fast_tests.yml

4-21](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/gpu_fast_tests.yml#L4-L21)

## Notification and Monitoring System

The infrastructure provides comprehensive monitoring through Slack notifications and artifact management.

### Notification Triggers

```mermaid
flowchart TD

subgraph Delivery ["Delivery"]
end

subgraph Notification_Content ["Notification Content"]
end

subgraph Notification_Conditions ["Notification Conditions"]
end

FAILURE["Job Failure"]
CANCELLATION["Workflow Cancellation(non-PR only)"]
TEARDOWN_FAILURE["Instance Teardown Failure"]
STATUS_INFO["Job Status"]
ACTION_URL["GitHub Action URL"]
PR_LINK["Pull Request Link(if applicable)"]
HARDWARE_INFO["Hardware Configuration"]
SLACK_NOTIFY["rtCamp/action-slack-notify"]
SLACK_WEBHOOK["Slack Webhook"]
CONTINUE_ON_ERROR["continue-on-error: true"]
```

Sources: [.github/workflows/aws_tfhe_fast_tests.yml

282-288](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/aws_tfhe_fast_tests.yml#L282-L288)

 [.github/workflows/gpu_fast_tests.yml

164-169](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/gpu_fast_tests.yml#L164-L169)

 [.github/workflows/code_coverage.yml

115-121](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/code_coverage.yml#L115-L121)

## Benchmark and Coverage Infrastructure

Specialized workflows handle performance benchmarking and code coverage analysis with dedicated infrastructure patterns.

### Benchmark Execution Pattern

```mermaid
flowchart TD

subgraph Results_Processing ["Results Processing"]
end

subgraph Benchmark_Execution ["Benchmark Execution"]
end

subgraph Benchmark_Workflows ["Benchmark Workflows"]
end

WASM_BENCH["benchmark_wasm_client.yml"]
ZK_BENCH["benchmark_zk_pke.yml"]
BROWSER_MATRIX["Browser Matrix(Chrome, Firefox)"]
BENCH_TYPE_MATRIX["Benchmark Type Matrix(latency, throughput)"]
PERFORMANCE_TESTS["Performance Measurement"]
RESULT_PARSING["benchmark_parser.py"]
ARTIFACT_UPLOAD["Upload Artifacts"]
SLAB_INTEGRATION["Send to Slab"]
```

Sources: [.github/workflows/benchmark_wasm_client.yml

85-88](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/benchmark_wasm_client.yml#L85-L88)

 [.github/workflows/benchmark_zk_pke.yml

129-132](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/benchmark_zk_pke.yml#L129-L132)

 [.github/workflows/benchmark_wasm_client.yml

154-163](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/benchmark_wasm_client.yml#L154-L163)

### Coverage Collection Pattern

The code coverage workflow implements a specialized pattern for comprehensive coverage analysis:

```
# From code_coverage.yml
- name: Run coverage for core_crypto
  run: make test_core_crypto_cov AVX512_SUPPORT=ON
- name: Upload tfhe coverage to Codecov
  uses: codecov/codecov-action@18283e04ce6e62d37312384ff67231eb8fd56d24
  with:
    files: shortint/cobertura.xml,boolean/cobertura.xml,core_crypto/cobertura.xml
```

Sources: [.github/workflows/code_coverage.yml

77-99](https://github.com/zama-ai/tfhe-rs/blob/215ded90/.github/workflows/code_coverage.yml#L77-L99)