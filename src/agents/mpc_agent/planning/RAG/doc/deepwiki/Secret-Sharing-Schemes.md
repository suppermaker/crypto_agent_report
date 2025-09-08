# Secret Sharing Schemes

> **Relevant source files**
> * [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb)
> * [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb)

This document provides an overview of the secret sharing schemes supported by NssMPClib, including their fundamental properties, relationships, and usage patterns. Secret sharing schemes form the foundation for secure multi-party computation by enabling parties to perform computations on shared data without revealing the underlying values.

For detailed implementation of specific schemes, see [Arithmetic Secret Sharing](/XidianNSS/NssMPClib/3.1-arithmetic-secret-sharing-(ass)), [Replicated Secret Sharing](/XidianNSS/NssMPClib/3.2-replicated-secret-sharing-(rss)), and [Function Secret Sharing](/XidianNSS/NssMPClib/3.3-function-secret-sharing-(fss)). For information about the underlying data structures, see [RingTensor](/XidianNSS/NssMPClib/2.1-ringtensor). For party management and communication protocols, see [Party Management System](/XidianNSS/NssMPClib/5-party-management-system).

## Supported Secret Sharing Schemes

NssMPClib implements three primary categories of secret sharing schemes, each optimized for different security models and computational requirements:

| Scheme | Parties | Security Model | Primary Use Cases |
| --- | --- | --- | --- |
| Arithmetic Secret Sharing (ASS) | 2 | Semi-honest | Client-server applications, neural network inference |
| Replicated Secret Sharing (RSS) | 3 | Honest majority | High-throughput computation, matrix operations |
| Function Secret Sharing (FSS) | 2-3 | Semi-honest/Honest majority | Comparison operations, interval containment |

### Secret Sharing Scheme Architecture

```mermaid
flowchart TD

SSB["SecretSharingBase<br>Abstract base class"]
RT["RingTensor<br>Underlying data structure"]
ASS["ArithmeticSecretSharing<br>2-party semi-honest"]
RSS["ReplicatedSecretSharing<br>3-party honest majority"]
FSS_DPF["DPF<br>Distributed Point Function"]
FSS_DCF["DCF<br>Distributed Comparison Function"]
FSS_DICF["DICF<br>Distributed Interval Containment Function"]
SHC["SemiHonestCS<br>2-party client-server"]
HMP["HonestMajorityParty<br>3-party honest majority"]
P3PC["Party3PC<br>3-party communication"]
ARITH["Arithmetic Operations<br>+, -, *, /, @"]
COMP["Comparison Operations<br><, <=, >, >=, =="]
NONLIN["Non-linear Operations<br>ReLU, sigmoid, etc."]

SSB --> ASS
SSB --> RSS
RT --> ASS
RT --> RSS
ASS --> SHC
RSS --> HMP
ASS --> ARITH
ASS --> COMP
ASS --> NONLIN
RSS --> ARITH
RSS --> COMP
RSS --> NONLIN
FSS_DPF --> COMP
FSS_DCF --> COMP
FSS_DICF --> COMP

subgraph Operations ["Operations"]
    ARITH
    COMP
    NONLIN
end

subgraph subGraph2 ["Party Management"]
    SHC
    HMP
    P3PC
    HMP --> P3PC
end

subgraph subGraph1 ["Concrete Implementations"]
    ASS
    RSS
    FSS_DPF
    FSS_DCF
    FSS_DICF
end

subgraph subGraph0 ["Abstract Layer"]
    SSB
    RT
end
```

Sources: [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L22-L28](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L22-L28)

 [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb L19-L26](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb#L19-L26)

## Common Abstractions and Interfaces

All secret sharing schemes in NssMPClib share common patterns and interfaces, built upon the `RingTensor` data structure and following similar operational paradigms.

### Core Data Flow Pattern

```mermaid
flowchart TD

INPUT["Input Data<br>torch.Tensor"]
CONVERT["convert_to_ring()<br>RingTensor"]
SHARE["share()<br>Secret sharing"]
ADD["Addition<br>x + y"]
MUL["Multiplication<br>x * y"]
CMP["Comparison<br>x < y, x >= y"]
MAT["Matrix Multiplication<br>x @ y"]
RESTORE["restore()<br>Reconstruct secret"]
CONVERT_BACK["convert_to_real_field()<br>torch.Tensor"]
OUTPUT["Output Result"]

INPUT --> CONVERT
CONVERT --> SHARE
SHARE --> ADD
SHARE --> MUL
SHARE --> CMP
SHARE --> MAT
ADD --> RESTORE
MUL --> RESTORE
CMP --> RESTORE
MAT --> RESTORE
RESTORE --> CONVERT_BACK
CONVERT_BACK --> OUTPUT

subgraph subGraph0 ["Shared Computation"]
    ADD
    MUL
    CMP
    MAT
end
```

Sources: [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L136-L144](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L136-L144)

 [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L256-L278](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L256-L278)

 [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb L170-L186](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb#L170-L186)

### Sharing and Reconstruction Interface

All secret sharing schemes implement a consistent interface for sharing and reconstruction:

**Sharing Operations:**

* `share(data, num_parties)` - Split data into secret shares
* Party-specific communication to distribute shares

**Reconstruction Operations:**

* `restore()` - Reconstruct the original value from shares
* `convert_to_real_field()` - Convert back to standard numeric representation

**Computational Operations:**

* Arithmetic: `+`, `-`, `*`, `/`, `@` (matrix multiplication)
* Comparison: `<`, `<=`, `>`, `>=`, `==`
* Non-linear: ReLU, sigmoid, and other activation functions

Sources: [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L140-L150](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L140-L150)

 [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L261-L265](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L261-L265)

## Scheme-Specific Characteristics

### Arithmetic Secret Sharing (2-Party)

**Core Implementation:** `ArithmeticSecretSharing` class
**Party Management:** `SemiHonestCS` (Semi-Honest Client-Server)
**Security Model:** Semi-honest adversaries
**Key Features:**

* Additive secret sharing over finite rings
* Beaver triples for secure multiplication
* FSS-based comparison operations
* Optimized for client-server scenarios

### Replicated Secret Sharing (3-Party)

**Core Implementation:** `ReplicatedSecretSharing` class
**Party Management:** `HonestMajorityParty`
**Security Model:** Honest majority (at most 1 corrupted party)
**Key Features:**

* Each secret split into 3 shares with replication
* More efficient multiplication without external preprocessing
* Built-in truncation for fixed-point arithmetic
* MAC-based integrity verification

### Function Secret Sharing

**Core Implementations:** DPF, DCF, DICF protocols
**Usage:** Auxiliary to ASS and RSS for comparison operations
**Key Features:**

* Distributed Point Functions (DPF) for equality testing
* Distributed Comparison Functions (DCF) for ordering
* Distributed Interval Containment Functions (DICF) for range queries

Sources: [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L22-L25](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L22-L25)

 [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb L20-L23](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb#L20-L23)

## Integration with Party Management

Secret sharing schemes are tightly integrated with the party management system, which handles communication, parameter distribution, and protocol coordination.

### Party-Scheme Relationships

```mermaid
flowchart TD

ASS_CLASS["ArithmeticSecretSharing"]
SHC_PARTY["SemiHonestCS"]
ASS_BEAVER["BeaverTriples<br>Multiplication"]
ASS_FSS["FSS Keys<br>Comparison"]
RSS_CLASS["ReplicatedSecretSharing"]
HM_PARTY["HonestMajorityParty"]
RSS_MAC["MAC Keys<br>Integrity"]
RSS_TRUNC["Truncation Parameters<br>Fixed-point"]
TCP_COMM["TCP Communication<br>send()/receive()"]
PRG_SYNC["PRG Synchronization<br>Shared randomness"]

SHC_PARTY --> TCP_COMM
HM_PARTY --> TCP_COMM
SHC_PARTY --> PRG_SYNC
HM_PARTY --> PRG_SYNC

subgraph subGraph2 ["Communication Layer"]
    TCP_COMM
    PRG_SYNC
end

subgraph subGraph1 ["3-Party Ecosystem"]
    RSS_CLASS
    HM_PARTY
    RSS_MAC
    RSS_TRUNC
    RSS_CLASS --> HM_PARTY
    HM_PARTY --> RSS_MAC
    HM_PARTY --> RSS_TRUNC
end

subgraph subGraph0 ["2-Party Ecosystem"]
    ASS_CLASS
    SHC_PARTY
    ASS_BEAVER
    ASS_FSS
    ASS_CLASS --> SHC_PARTY
    SHC_PARTY --> ASS_BEAVER
    SHC_PARTY --> ASS_FSS
end
```

Sources: [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L62-L90](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L62-L90)

 [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb L81-L114](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb#L81-L114)

## Usage Patterns and Best Practices

### Typical Usage Flow

1. **Party Setup:** Initialize and connect parties with appropriate providers
2. **Data Preparation:** Convert input data to `RingTensor` format
3. **Secret Sharing:** Distribute shares among parties
4. **Secure Computation:** Perform operations on shared data
5. **Result Reconstruction:** Restore and convert final results

### Provider Configuration

Each scheme requires specific auxiliary parameter providers:

**For Arithmetic Secret Sharing:**

* `set_multiplication_provider()` - Beaver triples for multiplication
* `set_comparison_provider()` - FSS keys for comparison operations
* `set_nonlinear_operation_provider()` - Parameters for activation functions

**For Replicated Secret Sharing:**

* `set_comparison_provider()` - MAC keys and comparison parameters
* Built-in support for multiplication and truncation

Sources: [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L64-L77](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L64-L77)

 [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb L87-L103](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb#L87-L103)

The secret sharing schemes provide the cryptographic foundation for all secure computations in NssMPClib, with each scheme optimized for specific security models and computational requirements. The consistent interfaces and integration with the party management system enable seamless development of secure multi-party applications.