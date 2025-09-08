# Auxiliary Parameter System

> **Relevant source files**
> * [tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb)
> * [tutorials/Tutorial_7_Neural_Network_Inference.ipynb](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_7_Neural_Network_Inference.ipynb)

The Auxiliary Parameter System provides offline parameter generation and management capabilities that enable efficient secure multi-party computation protocols. This system generates cryptographic parameters such as Beaver triples, function secret sharing keys, and MAC verification keys that are consumed during the online phase of MPC protocols. The system supports both trusted third-party generation and collaborative generation using homomorphic encryption.

For information about how these parameters are consumed in cryptographic operations, see [Core Cryptographic Protocols](/XidianNSS/NssMPClib/4-core-cryptographic-protocols). For party management and communication infrastructure, see [Party Management System](/XidianNSS/NssMPClib/5-party-management-system).

## Parameter Types and Generation Methods

The auxiliary parameter system supports several categories of cryptographic parameters, each serving specific purposes in secure computation protocols.

### Parameter Type Overview

```mermaid
flowchart TD

ASS_MUL["AssMulTriples<br>2PC Beaver Triples"]
RSS_MUL["RssMulTriples<br>3PC Beaver Triples"]
BOOL_TRIP["BooleanTriples<br>MSB Beaver Triples"]
DPF_KEYS["DPF Keys<br>Distributed Point Functions"]
DCF_KEYS["DCF Keys<br>Distributed Comparison Functions"]
DICF_KEYS["DICF Keys<br>Distributed Interval Containment"]
MAC_KEYS["MAC Keys<br>Message Authentication"]
TRUNC_PARAMS["Truncation Parameters<br>Fixed-point precision"]
TTP["Trusted Third Party<br>Offline generation"]
HE_GEN["Homomorphic Encryption<br>Collaborative generation"]
PRG_SYNC["PRG Synchronization<br>Seed-based generation"]

ASS_MUL --> TTP
ASS_MUL --> HE_GEN
RSS_MUL --> TTP
RSS_MUL --> PRG_SYNC
BOOL_TRIP --> HE_GEN
DPF_KEYS --> TTP
DCF_KEYS --> TTP
DICF_KEYS --> TTP
MAC_KEYS --> PRG_SYNC
TRUNC_PARAMS --> PRG_SYNC

subgraph subGraph3 ["Generation Methods"]
    TTP
    HE_GEN
    PRG_SYNC
end

subgraph subGraph2 ["Integrity & Precision Parameters"]
    MAC_KEYS
    TRUNC_PARAMS
end

subgraph subGraph1 ["Function Secret Sharing Keys"]
    DPF_KEYS
    DCF_KEYS
    DICF_KEYS
end

subgraph subGraph0 ["Multiplication Parameters"]
    ASS_MUL
    RSS_MUL
    BOOL_TRIP
end
```

Sources: [tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb L7-L32](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb#L7-L32)

 [tutorials/Tutorial_7_Neural_Network_Inference.ipynb L94-L95](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L94-L95)

### Beaver Triple Generation

Beaver triples are fundamental parameters that enable secure multiplication in secret sharing schemes. The system supports different generation methods for different security models.

| Parameter Type | Class | Security Model | Generation Method |
| --- | --- | --- | --- |
| ASS Multiplication Triples | `AssMulTriples` | 2PC Semi-Honest | HE or TTP |
| RSS Multiplication Triples | `RssMulTriples` | 3PC Honest Majority | TTP or PRG |
| Boolean/MSB Triples | `BooleanTriples` | 2PC Semi-Honest | HE |

The `AssMulTriples.gen_and_save()` method generates Beaver triples for arithmetic secret sharing protocols, supporting both homomorphic encryption-based collaborative generation and trusted third-party generation. Similarly, `BooleanTriples.gen_and_save()` generates MSB Beaver triples specifically for secure comparison operations.

Sources: [tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb L113-L128](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb#L113-L128)

 [tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb L149-L163](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb#L149-L163)

## Parameter Generation Workflow

The parameter generation process involves coordination between parties to produce the necessary cryptographic parameters for secure computation protocols.

### Homomorphic Encryption-Based Generation

```mermaid
sequenceDiagram
  participant Client Party
  participant Server Party
  participant HE System

  note over Client Party,Server Party: Setup Phase
  Client Party->>Client Party: "set_multiplication_provider()"
  Server Party->>Server Party: "set_multiplication_provider()"
  Client Party->>Server Party: "Establish connection"
  note over Client Party,Server Party: Parameter Generation
  loop [Beaver Triple Generation]
    Client Party->>HE System: "AssMulTriples.gen_and_save(10, 2, 'HE', client)"
    Server Party->>HE System: "AssMulTriples.gen_and_save(10, 2, 'HE', server)"
    Client Party->>HE System: "BooleanTriples.gen_and_save(10, 2, 'HE', client)"
    Server Party->>HE System: "BooleanTriples.gen_and_save(10, 2, 'HE', server)"
  end
  note over Client Party,Server Party: Parameters stored locally for online phase
```

Sources: [tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb L59-L92](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb#L59-L92)

 [tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb L114-L128](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb#L114-L128)

### Provider Configuration System

The parameter system integrates with party management through provider configuration methods that establish parameter sources for different cryptographic operations.

```mermaid
flowchart TD

PARTY["SemiHonestCS Party"]
SET_MUL["set_multiplication_provider()"]
SET_CMP["set_comparison_provider()"]
SET_NONLIN["set_nonlinear_operation_provider()"]
BEAVER_PROV["Beaver Triple Provider"]
FSS_PROV["FSS Key Provider"]
NONLIN_PROV["Nonlinear Operation Provider"]
MULT_PARAMS["Multiplication Parameters"]
CMP_PARAMS["Comparison Parameters"]
NONLIN_PARAMS["Nonlinear Parameters"]
SECURE_MUL["secure_mul operations"]
SECURE_CMP["secure_ge operations"]
SECURE_NONLIN["secure activation functions"]

SET_MUL --> BEAVER_PROV
SET_CMP --> FSS_PROV
SET_NONLIN --> NONLIN_PROV
BEAVER_PROV --> MULT_PARAMS
FSS_PROV --> CMP_PARAMS
NONLIN_PROV --> NONLIN_PARAMS
MULT_PARAMS --> SECURE_MUL
CMP_PARAMS --> SECURE_CMP
NONLIN_PARAMS --> SECURE_NONLIN

subgraph subGraph3 ["Online Operations"]
    SECURE_MUL
    SECURE_CMP
    SECURE_NONLIN
end

subgraph subGraph2 ["Parameter Storage"]
    MULT_PARAMS
    CMP_PARAMS
    NONLIN_PARAMS
end

subgraph subGraph1 ["Parameter Providers"]
    BEAVER_PROV
    FSS_PROV
    NONLIN_PROV
end

subgraph subGraph0 ["Party Configuration"]
    PARTY
    SET_MUL
    SET_CMP
    SET_NONLIN
    PARTY --> SET_MUL
    PARTY --> SET_CMP
    PARTY --> SET_NONLIN
end
```

Sources: [tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb L65-L78](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb#L65-L78)

 [tutorials/Tutorial_7_Neural_Network_Inference.ipynb L124-L148](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L124-L148)

## Neural Network Parameter Requirements

Neural network inference requires specialized parameter generation to handle matrix operations and activation functions. The system pre-calculates parameter requirements based on model architecture.

### Model-Specific Parameter Generation

The neural network application demonstrates how parameters are generated based on actual computation requirements rather than fixed quantities.

```mermaid
flowchart TD

NET_MODEL["Neural Network Model<br>(AlexNet example)"]
DUMMY_RUN["dummy_model() execution"]
MATRIX_COUNT["Matrix multiplication count"]
ACTIVATION_COUNT["Activation function count"]
COMPARISON_COUNT["Comparison operation count"]
MATRIX_TRIPLES["Matrix Beaver Triples"]
ACTIVATION_PARAMS["Activation Parameters"]
CMP_KEYS["Comparison FSS Keys"]
SECURE_MATMUL["Secure matrix multiplication"]
SECURE_ACTIVATION["Secure activation functions"]
SECURE_COMPARE["Secure comparisons"]

DUMMY_RUN --> MATRIX_COUNT
DUMMY_RUN --> ACTIVATION_COUNT
DUMMY_RUN --> COMPARISON_COUNT
MATRIX_COUNT --> MATRIX_TRIPLES
ACTIVATION_COUNT --> ACTIVATION_PARAMS
COMPARISON_COUNT --> CMP_KEYS
MATRIX_TRIPLES --> SECURE_MATMUL
ACTIVATION_PARAMS --> SECURE_ACTIVATION
CMP_KEYS --> SECURE_COMPARE

subgraph subGraph3 ["Online Inference"]
    SECURE_MATMUL
    SECURE_ACTIVATION
    SECURE_COMPARE
end

subgraph subGraph2 ["Parameter Generation"]
    MATRIX_TRIPLES
    ACTIVATION_PARAMS
    CMP_KEYS
end

subgraph subGraph1 ["Parameter Requirement Calculation"]
    MATRIX_COUNT
    ACTIVATION_COUNT
    COMPARISON_COUNT
end

subgraph subGraph0 ["Model Analysis Phase"]
    NET_MODEL
    DUMMY_RUN
    NET_MODEL --> DUMMY_RUN
end
```

The `dummy_model()` method performs a simulation run to determine the exact parameter requirements for a given neural network architecture, ensuring sufficient parameters are available for the actual secure inference.

Sources: [tutorials/Tutorial_7_Neural_Network_Inference.ipynb L198-L202](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L198-L202)

 [tutorials/Tutorial_7_Neural_Network_Inference.ipynb L217-L218](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_7_Neural_Network_Inference.ipynb#L217-L218)

## Parameter Storage and Management

The auxiliary parameter system provides persistent storage and efficient retrieval mechanisms for generated parameters. Parameters are stored locally on each party and consumed during online computation phases.

### Parameter Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Generation : "type_of_generation='TTP'"
    Generation --> HE_Collaborative : "type_of_generation='HE'"
    Generation --> TTP_Offline : "type_of_generation='TTP'"
    Generation --> PRG_Sync : "RSS protocols"
    HE_Collaborative --> Stored : "type_of_generation='HE'"
    TTP_Offline --> Stored : "type_of_generation='TTP'"
    PRG_Sync --> Stored : "RSS protocols"
    Stored --> Loaded : "Party provider setup"
    Loaded --> Consumed : "Online operations"
    Consumed --> Depleted : "Parameters exhausted"
    Depleted --> Generation : "Reuse remaining parameters"
    Consumed --> Loaded : "Reuse remaining parameters"
```

The `gen_and_save()` methods handle both generation and persistence, while provider configuration methods establish the connection between stored parameters and online operations that consume them.

Sources: [tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb L115-L119](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb#L115-L119)

 [tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb L150-L154](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_4_Generate_Beaver_Triples_by_HE.ipynb#L150-L154)