# Parameter Management

> **Relevant source files**
> * [tutorials/Tutorial_0_Before_Starting.ipynb](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_0_Before_Starting.ipynb)
> * [tutorials/Tutorial_1_Ring_Tensor.ipynb](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_1_Ring_Tensor.ipynb)

## Introduction

Parameter Management in NssMPClib refers to the system that handles how auxiliary parameters are organized, loaded, and used within secure computation protocols. This page explains the parameter management architecture, provider system, and how parties access and utilize these parameters during protocol execution. For information about how parameters are initially generated, see [Parameter Generation](/XidianNSS/NssMPClib/6.1-parameter-generation).

Auxiliary parameters are pre-computed values essential for efficient secure computation, which are typically generated during an offline phase before the main protocol execution begins.

Sources: [tutorials/Tutorial_0_Before_Starting.ipynb L15-L21](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_0_Before_Starting.ipynb#L15-L21)

## Parameter Management Architecture

Parameter management in NssMPClib follows a provider-based architecture where each party maintains a collection of parameter providers that handle different types of auxiliary parameters. This architecture enables clean separation between parameter generation and usage, allowing protocols to request parameters without concern for their origin.

```mermaid
flowchart TD

Party["Party (Base Class)"]
Providers["Parameter Providers Collection"]
Provider1["ParamProvider"]
Provider2["OSProvider"]
Provider3["RssMatrixBeaverProvider"]
Param1["Auxiliary Parameters<br>(RssMulTriples, B2AKey, etc.)"]
Param2["Selection Parameters<br>(VOSKey, VSigmaKey)"]
Param3["Matrix Beaver Triples"]
Protocol["Secure Protocol"]
RequestParam["Request Parameters"]
UseParam["Use Parameters in Computation"]

RequestParam --> Providers
Param1 --> UseParam
Param2 --> UseParam
Param3 --> UseParam

subgraph subGraph1 ["Protocol Execution"]
    Protocol
    RequestParam
    UseParam
    Protocol --> RequestParam
end

subgraph subGraph0 ["Parameter Management System"]
    Party
    Providers
    Provider1
    Provider2
    Provider3
    Param1
    Param2
    Param3
    Party --> Providers
    Providers --> Provider1
    Providers --> Provider2
    Providers --> Provider3
    Provider1 --> Param1
    Provider2 --> Param2
    Provider3 --> Param3
end
```

Sources: [NssMPC/secure_model/mpc_party/honest_majority.py L29-L56](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/honest_majority.py#L29-L56)

## Parameter Loading Process

When a party is initialized, it configures various parameter providers and then loads auxiliary parameters before protocol execution. The parameter loading process follows a specific flow to ensure all required parameters are available.

```mermaid
sequenceDiagram
  participant Party
  participant Parameter Provider
  participant Parameter Storage
  participant Virtual Party

  Party->>Party: Initialize
  Party->>Party: Set up providers
  loop [Special parameter types
    Party->>Parameter Provider: Request load_param()
    Parameter Provider->>Parameter Storage: Load special parameter
    Parameter Provider->>Parameter Storage: Load param with party ID
    Parameter Provider->>Parameter Provider: Set party reference if needed
  end
  Party->>Virtual Party: load_aux_params() recursively
```

The loading process handles special cases for certain parameter types and ensures parameters are correctly associated with the party that will use them.

Sources: [NssMPC/secure_model/mpc_party/honest_majority.py L29-L56](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/honest_majority.py#L29-L56)

## Parameter Providers

NssMPClib implements several specialized parameter providers to handle different types of auxiliary parameters:

| Provider Type | Purpose | Parameter Types Handled |
| --- | --- | --- |
| `ParamProvider` | Basic provider for standard parameters | `RssMulTriples`, `B2AKey`, `MACKey`, `RssTruncAuxParams` |
| `OSProvider` | Provider for oblivious selection parameters | `VOSKey`, `VSigmaKey` |
| `RssMatrixBeaverProvider` | Provider for matrix multiplication parameters | Matrix Beaver Triples |

Each provider is responsible for loading, storing, and providing access to its specific parameter types when requested by protocol operations.

Sources: [NssMPC/secure_model/mpc_party/honest_majority.py L10-L12](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/honest_majority.py#L10-L12)

 [NssMPC/secure_model/mpc_party/honest_majority.py L58-L121](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/honest_majority.py#L58-L121)

## Parameter Configuration in Parties

Different party implementations configure their parameter providers according to the protocols they need to support. For example, the `HonestMajorityParty` class sets up specialized providers for multiplication, comparison, and oblivious selection operations.

```mermaid
flowchart TD

Party["HonestMajorityParty"]
SetMul["set_multiplication_provider()"]
SetCmp["set_comparison_provider()"]
SetOS["set_oblivious_selection_provider()"]
MulProvider["ParamProvider(RssMulTriples)"]
MatrixProvider["RssMatrixBeaverProvider"]
SetTrunc["set_trunc_provider()"]
TruncProvider["ParamProvider(RssTruncAuxParams)"]
SigmaProviders["VSigmaKey Providers"]
B2AProviders["B2AKey Providers"]
MACProvider["ParamProvider(MACKey)"]
OSProviders["VOSKey Providers"]

subgraph subGraph0 ["HonestMajorityParty Parameter Setup"]
    Party
    SetMul
    SetCmp
    SetOS
    MulProvider
    MatrixProvider
    SetTrunc
    TruncProvider
    SigmaProviders
    B2AProviders
    MACProvider
    OSProviders
    Party --> SetMul
    Party --> SetCmp
    Party --> SetOS
    SetMul --> MulProvider
    SetMul --> MatrixProvider
    SetMul --> SetTrunc
    SetTrunc --> TruncProvider
    SetCmp --> SigmaProviders
    SetCmp --> B2AProviders
    SetCmp --> MACProvider
    SetOS --> OSProviders
end
```

The `HonestMajorityParty` configures parameter providers not only for itself but also for its virtual parties that handle pairwise interactions with other real parties.

Sources: [NssMPC/secure_model/mpc_party/honest_majority.py L58-L121](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/honest_majority.py#L58-L121)

## Parameter Types and Their Usage

The parameter management system handles various types of auxiliary parameters, each serving a specific purpose in secure computation protocols:

| Parameter Type | Purpose | Protocol Usage |
| --- | --- | --- |
| Beaver Triples | Used for secure multiplication | Beaver multiplication protocol |
| VSigmaKey, VOSKey | Function Secret Sharing keys for selections | Comparison and selection operations |
| B2AKey | Boolean to Arithmetic conversion | Converting between sharing types |
| MACKey | Message Authentication Codes | Verifying computation integrity |
| RssTruncAuxParams | Truncation parameters | Secure fixed-point arithmetic |

Parameters are organized by type and party ID to ensure the correct parameter is used in each context.

Sources: [tutorials/Tutorial_0_Before_Starting.ipynb L80-L95](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_0_Before_Starting.ipynb#L80-L95)

## Parameter Storage and Naming Conventions

Auxiliary parameters are stored as files in a specific directory structure following a consistent naming pattern. For parameter types that are party-specific, the file name includes the party ID to ensure each party loads the correct parameters.

```mermaid
flowchart TD

BaseDir["Data Directory"]
Common["Common Parameters"]
PartySpecific["Party-Specific Parameters"]
Beaver["Beaver Triples"]
FSS["FSS Keys"]
LUT["Look-Up Table Keys"]
Party0["Party 0 Parameters"]
Party1["Party 1 Parameters"]
Party2["Party 2 Parameters"]
VOSKey0["VOSKey_0_*.pth"]
VSigmaKey0["VSigmaKey_0_*.pth"]
B2AKey0["B2AKey_0.pth"]

subgraph subGraph0 ["Parameter Storage System"]
    BaseDir
    Common
    PartySpecific
    Beaver
    FSS
    LUT
    Party0
    Party1
    Party2
    VOSKey0
    VSigmaKey0
    B2AKey0
    BaseDir --> Common
    BaseDir --> PartySpecific
    Common --> Beaver
    Common --> FSS
    Common --> LUT
    PartySpecific --> Party0
    PartySpecific --> Party1
    PartySpecific --> Party2
    Party0 --> VOSKey0
    Party0 --> VSigmaKey0
    Party0 --> B2AKey0
end
```

The naming convention `paramType_partyId_suffix.pth` helps organize parameters and ensure they are loaded by the correct party during initialization.

Sources: [NssMPC/secure_model/mpc_party/honest_majority.py L51-L52](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/honest_majority.py#L51-L52)

 [tutorials/Tutorial_0_Before_Starting.ipynb L63-L73](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_0_Before_Starting.ipynb#L63-L73)

## Parameter Consumption and Management

As protocols execute, they consume auxiliary parameters from their providers. The parameter management system must ensure that:

1. Sufficient parameters are available for the computation
2. Parameters are not reused (which would compromise security)
3. New parameters are generated as needed

When parameters are exhausted, the system can either fail with an error or trigger the generation of additional parameters depending on configuration.

Sources: [tutorials/Tutorial_0_Before_Starting.ipynb L170-L173](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_0_Before_Starting.ipynb#L170-L173)

## Integration with Virtual Parties

In the 3-party honest majority setting, each real party interacts with the other two parties through "virtual parties." These virtual parties also need access to auxiliary parameters, which are managed through the parent party's parameter management system.

```mermaid
flowchart TD

RealParty["HonestMajorityParty(id=0)"]
RealProviders["Party 0 Providers"]
VirtualParty1["Virtual Party with Party 1"]
VirtualParty2["Virtual Party with Party 2"]
VirtualProviders1["Virtual Party 0-1 Providers"]
VirtualProviders2["Virtual Party 0-2 Providers"]
RealParams["Party 0 Parameters"]
VirtualParams1["Parameters for 0-1 interaction"]
VirtualParams2["Parameters for 0-2 interaction"]

subgraph subGraph0 ["Real vs. Virtual Party Parameter Management"]
    RealParty
    RealProviders
    VirtualParty1
    VirtualParty2
    VirtualProviders1
    VirtualProviders2
    RealParams
    VirtualParams1
    VirtualParams2
    RealParty --> RealProviders
    RealParty --> VirtualParty1
    RealParty --> VirtualParty2
    VirtualParty1 --> VirtualProviders1
    VirtualParty2 --> VirtualProviders2
    RealProviders --> RealParams
    VirtualProviders1 --> VirtualParams1
    VirtualProviders2 --> VirtualParams2
end
```

When a real party loads its parameters, it also triggers parameter loading in its virtual parties, ensuring that all necessary parameters are available for protocol execution.

Sources: [NssMPC/secure_model/mpc_party/honest_majority.py L55-L56](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/honest_majority.py#L55-L56)

 [NssMPC/secure_model/mpc_party/honest_majority.py L65-L72](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/honest_majority.py#L65-L72)

## Conclusion

The parameter management system in NssMPClib provides a flexible and extensible architecture for handling auxiliary parameters in secure computation protocols. By organizing parameters into specialized providers and clearly defining the loading and usage processes, the system enables efficient protocol execution while maintaining the separation between offline preparation and online computation.