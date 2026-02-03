# Parallel Processing

> **Relevant source files**
> * [algorithms/lightphe/__init__.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py)
> * [algorithms/lightphe/models/Tensor.py](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py)

This document describes the multiprocessing implementation in LightPHE that enables efficient homomorphic operations on large encrypted tensors. The system uses Python's `multiprocessing` module to parallelize both encryption of tensor elements and summation operations during dot products.

For information about the tensor data structures themselves, see [Fraction Encoding](/pfsongzw/1213/5.1-fraction-encoding). For the homomorphic operations performed on encrypted tensors, see [Homomorphic Linear Algebra](/pfsongzw/1213/5.3-homomorphic-linear-algebra).

## Overview

LightPHE employs parallel processing in two primary scenarios:

1. **Tensor Encryption**: When encrypting lists of values into `EncryptedTensor` objects
2. **Dot Product Summation**: When computing dot products on encrypted tensors with more than 10,000 elements

Both implementations use `multiprocessing.Pool` with worker processes to distribute computational load across available CPU cores. This significantly reduces wall-clock time for operations on large datasets, though individual homomorphic operations remain computationally intensive.

**Sources**: [algorithms/lightphe/__init__.py L1-L468](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L1-L468)

 [algorithms/lightphe/models/Tensor.py L1-L390](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L1-L390)

## Tensor Encryption Parallelization

### Worker Pool Configuration

When encrypting a list into an `EncryptedTensor`, the `LightPHE.__encrypt_tensors` method determines the optimal number of worker processes based on the tensor size and available CPU cores:

```
num_workers = min(len(tensor), 2 * multiprocessing.cpu_count())
```

This formula ensures that:

* Small tensors don't spawn unnecessary processes
* The worker count scales with CPU availability
* A maximum of 2 workers per CPU core prevents oversubscription

**Sources**: [algorithms/lightphe/__init__.py L232-L233](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L232-L233)

### Encryption Workflow

```mermaid
sequenceDiagram
  participant Main
  participant Pool
  participant Worker1
  participant Worker2
  participant WorkerN

  Main->Pool: #quot;Calculate num_workers#quot;
  Main->Pool: #quot;Create Pool(num_workers)#quot;
  Pool->Worker1: #quot;Pre-encrypt divisor and zero#quot;
  Pool->Worker2: #quot;apply_async(encrypt_float, args)#quot;
  Pool->WorkerN: #quot;Assign task#quot;
  Worker1-->Main: #quot;Assign task#quot;
  Worker2-->Main: #quot;Assign task#quot;
  WorkerN-->Main: #quot;encrypt_float(m, divisor_encrypted, cs, ...)#quot;
```

**Diagram: Tensor Encryption Parallelization Flow**

The process follows these steps:

1. **Pre-computation**: The divisor (`10^precision`) and zero are encrypted once before parallelization [algorithms/lightphe/__init__.py L229-L230](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L229-L230)
2. **Task Distribution**: Each tensor element is submitted as an asynchronous task via `pool.apply_async` [algorithms/lightphe/__init__.py L239-L249](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L239-L249)
3. **Worker Execution**: Each worker process runs `encrypt_float` independently [algorithms/lightphe/__init__.py L383-L467](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L383-L467)
4. **Result Collection**: The main process collects results using `f.get(timeout=10)` with a progress bar [algorithms/lightphe/__init__.py L253-L259](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L253-L259)

**Sources**: [algorithms/lightphe/__init__.py L218-L272](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L218-L272)

### Pre-encryption Optimization

Two values are encrypted before parallelization to avoid redundant work:

| Pre-encrypted Value | Purpose | Code Reference |
| --- | --- | --- |
| `encrypted_zero` | Optimizes encryption of zero values (common in sparse tensors) | [algorithms/lightphe/__init__.py <br> 229](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L229-L229) |
| `divisor_encrypted` | Shared encrypted divisor for all fractions (`10^precision`) | [algorithms/lightphe/__init__.py <br> 230](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L230-L230) |

These values are passed to each worker, eliminating the need to encrypt them multiple times across processes.

**Sources**: [algorithms/lightphe/__init__.py L229-L230](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L229-L230)

 [algorithms/lightphe/__init__.py L402-L409](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L402-L409)

## Dot Product Parallelization

### Threshold-Based Activation

The `EncryptedTensor.__matmul__` method uses a threshold to determine when parallelization provides net benefit:

```
if len(encrypted_tensor.fractions) > 10000:
    # parallelize the sum operation
```

For tensors with 10,000 or fewer elements, a serial implementation is used to avoid multiprocessing overhead. Beyond this threshold, the summation is parallelized using a map-reduce pattern.

**Sources**: [algorithms/lightphe/models/Tensor.py L109-L162](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L109-L162)

### Map-Reduce Implementation

```mermaid
flowchart TD

subgraph Reduce_Phase ["Reduce Phase"]
end

subgraph Worker_Processes ["Worker Processes"]
end

subgraph Map_Phase ["Map Phase"]
end

TENSOR["EncryptedTensor.fractions(length > 10,000)"]
CHUNKIFY["chunkify(fractions, num_workers)"]
CHUNK1["Chunk 1"]
CHUNK2["Chunk 2"]
CHUNKN["Chunk N"]
WORKER1["pool.apply_async"]
WORKER2["pool.apply_async"]
WORKERN["pool.apply_async"]
SUM1["sum_fractions_chunk(chunk1, cs)"]
SUM2["sum_fractions_chunk(chunk2, cs)"]
SUMN["sum_fractions_chunk(chunkN, cs)"]
PARTIAL["partial_sums = [result1, result2, ..., resultN]"]
REDUCE["Sequential summation:total_sum = partial_sums[0]for p in partial_sums[1:]: total_sum += p"]
FINAL["Final Ciphertext"]

    TENSOR --> CHUNKIFY
    CHUNKIFY --> CHUNK1
    CHUNKIFY --> CHUNK2
    CHUNKIFY --> CHUNKN
    CHUNK1 --> WORKER1
    CHUNK2 --> WORKER2
    CHUNKN --> WORKERN
    WORKER1 --> SUM1
    WORKER2 --> SUM2
    WORKERN --> SUMN
    SUM1 --> PARTIAL
    SUM2 --> PARTIAL
    SUMN --> PARTIAL
    PARTIAL --> REDUCE
    REDUCE --> FINAL
```

**Diagram: Dot Product Parallelization with Map-Reduce**

The map-reduce implementation consists of:

1. **Map Phase**: `chunkify` splits the fractions list into approximately equal chunks [algorithms/lightphe/models/Tensor.py

115](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L115-L115)
2. **Parallel Processing**: Each chunk is summed independently by `sum_fractions_chunk` [algorithms/lightphe/models/Tensor.py

121](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L121-L121)
3. **Reduce Phase**: Partial sums are combined serially in the main process [algorithms/lightphe/models/Tensor.py L130-L132](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L130-L132)

**Sources**: [algorithms/lightphe/models/Tensor.py L109-L162](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L109-L162)

### Chunking Strategy

The `chunkify` function distributes elements as evenly as possible across workers:

```
def chunkify(lst: list, n: int):
    """Split list into n approximately equal chunks."""
    avg = len(lst) // n
    remainder = len(lst) % n
    chunks = []
    start = 0
    for i in range(n):
        end = start + avg + (1 if i < remainder else 0)
        chunks.append(lst[start:end])
        start = end
    return chunks
```

This ensures balanced workload distribution. If the list length is not evenly divisible by `n`, the remainder is distributed one element at a time to the first `remainder` chunks.

**Example**: For a list of 1003 elements split into 4 chunks:

* Chunks 1-3: 251 elements each
* Chunk 4: 250 elements

**Sources**: [algorithms/lightphe/models/Tensor.py L371-L381](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L371-L381)

## Worker Functions

### encrypt_float

The `encrypt_float` function is the core worker for tensor encryption parallelization:

**Function Signature**:

```
def encrypt_float(
    m: Union[int, float],
    divisor_encrypted: int,
    cs: Homomorphic,
    precision: int,
    encrypted_zero: int,
) -> Fraction
```

**Parameters**:

| Parameter | Type | Purpose |
| --- | --- | --- |
| `m` | `int` or `float` | Value to encrypt |
| `divisor_encrypted` | `int` | Pre-encrypted divisor (`10^precision`) |
| `cs` | `Homomorphic` | Cryptosystem instance |
| `precision` | `int` | Number of decimal places to preserve |
| `encrypted_zero` | `int` | Pre-encrypted value of 0 |

**Return Value**: `Fraction` object containing encrypted dividend, divisor, absolute dividend, and sign.

The function handles three cases:

1. **Zero values**: Returns pre-computed `encrypted_zero` directly [algorithms/lightphe/__init__.py L402-L409](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L402-L409)
2. **Integer values**: Multiplies by `10^precision` and encrypts [algorithms/lightphe/__init__.py L410-L427](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L410-L427)
3. **Float values**: Uses `phe_utils.fractionize` to convert to integer representation [algorithms/lightphe/__init__.py L428-L459](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L428-L459)

**Sources**: [algorithms/lightphe/__init__.py L383-L467](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L383-L467)

### sum_fractions_chunk

The `sum_fractions_chunk` function performs parallel summation for dot products:

**Function Signature**:

```
def sum_fractions_chunk(fractions_chunk: list, cs: Homomorphic)
```

**Implementation**:

```
result = cast_ciphertext(cs=cs, value=fractions_chunk[0].abs_dividend)
for fraction in fractions_chunk[1:]:
    result += cast_ciphertext(cs=cs, value=fraction.abs_dividend)
return result
```

The function:

1. Initializes `result` with the first fraction's `abs_dividend`
2. Iteratively adds remaining fractions using homomorphic addition
3. Returns a `Ciphertext` object containing the partial sum

The `cast_ciphertext` helper wraps raw encrypted values into `Ciphertext` objects to enable operator overloading [algorithms/lightphe/models/Tensor.py L354-L368](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L354-L368)

**Sources**: [algorithms/lightphe/models/Tensor.py L384-L389](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L384-L389)

## Process Isolation and Context

### Context Manager Pattern

Both parallel processing implementations use Python's context manager pattern with `contextlib.closing`:

```
with closing(multiprocessing.Pool(num_workers)) as pool:
    # Task distribution and result collection
```

This ensures that:

* Worker processes are properly terminated after use
* Resources are released even if exceptions occur
* No zombie processes remain after execution

**Sources**: [algorithms/lightphe/__init__.py

235](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L235-L235)

 [algorithms/lightphe/models/Tensor.py

117](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L117-L117)

### Timeout Handling

Result collection includes timeout protection:

```
result = f.get(timeout=10)
```

If a worker process hangs or takes longer than 10 seconds, a `TimeoutError` is raised, preventing indefinite blocking. This timeout applies per worker task, not to the entire operation.

**Sources**: [algorithms/lightphe/__init__.py

258](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L258-L258)

 [algorithms/lightphe/models/Tensor.py

126](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L126-L126)

### Exception Propagation

The `encrypt_float` worker function includes exception handling that logs errors and re-raises them:

```
except Exception as err:
    logger.error(f"Exception while running encrypt_float: {str(err)}")
    logger.error(traceback.format_exc())
    raise err
```

This ensures that worker process failures are visible in the main process with full stack traces for debugging.

**Sources**: [algorithms/lightphe/__init__.py L464-L467](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L464-L467)

## Performance Characteristics

### Worker Count Optimization

| Scenario | Worker Count Formula | Rationale |
| --- | --- | --- |
| Tensor Encryption | `min(len(tensor), 2 * cpu_count())` | Balances parallelism with context switching overhead |
| Dot Product | `min(len(fractions), cpu_count())` | One worker per CPU for CPU-bound cryptographic operations |

The tensor encryption uses `2 * cpu_count()` because encryption involves some I/O and can benefit from slight oversubscription, while dot product summation is purely CPU-bound.

**Sources**: [algorithms/lightphe/__init__.py

232](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L232-L232)

 [algorithms/lightphe/models/Tensor.py L111-L113](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L111-L113)

### Progress Indication

The tensor encryption process displays a progress bar using `tqdm`:

```
for f in tqdm(
    funclist,
    desc="Encrypting tensors",
    disable=silent,
):
    result = f.get(timeout=10)
```

The progress bar can be disabled by setting `silent=True` in the `encrypt` method call. The dot product summation uses `disable=True` by default, suppressing its progress bar [algorithms/lightphe/models/Tensor.py

125](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L125-L125)

**Sources**: [algorithms/lightphe/__init__.py L253-L259](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L253-L259)

### Parallelization Overhead

The system incurs overhead from:

1. **Process Creation**: Spawning worker processes takes time
2. **IPC**: Passing cryptosystem objects and encrypted values between processes
3. **Synchronization**: Collecting results and combining partial sums

For small tensors (< 10,000 elements in dot products), serial execution is faster. The threshold values are empirically determined to balance these tradeoffs.

**Sources**: [algorithms/lightphe/models/Tensor.py

109](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L109-L109)

 [algorithms/lightphe/__init__.py

232](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L232-L232)

## Code Entity Summary

| Entity | Type | Location | Purpose |
| --- | --- | --- | --- |
| `LightPHE.__encrypt_tensors` | Method | [algorithms/lightphe/__init__.py L218-L272](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L218-L272) | Orchestrates parallel tensor encryption |
| `encrypt_float` | Function | [algorithms/lightphe/__init__.py L383-L467](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L383-L467) | Worker function for encrypting individual values |
| `EncryptedTensor.__matmul__` | Method | [algorithms/lightphe/models/Tensor.py L88-L162](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L88-L162) | Implements dot product with optional parallelization |
| `chunkify` | Function | [algorithms/lightphe/models/Tensor.py L371-L381](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L371-L381) | Splits lists into balanced chunks |
| `sum_fractions_chunk` | Function | [algorithms/lightphe/models/Tensor.py L384-L389](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L384-L389) | Worker function for parallel summation |
| `cast_ciphertext` | Function | [algorithms/lightphe/models/Tensor.py L354-L368](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L354-L368) | Wraps encrypted values in Ciphertext objects |

**Sources**: [algorithms/lightphe/__init__.py L1-L468](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/__init__.py#L1-L468)

 [algorithms/lightphe/models/Tensor.py L1-L390](https://github.com/pfsongzw/1213/blob/c60864e0/algorithms/lightphe/models/Tensor.py#L1-L390)