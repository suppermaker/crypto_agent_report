# Honest Majority Model

> **Relevant source files**
> * [NssMPC/secure_model/mpc_party/honest_majority.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/honest_majority.py)

The Honest Majority Model implements 3-party secure computation with security against one corrupted party through the `HonestMajorityParty` class. This model uses Replicated Secret Sharing (RSS) and maintains virtual 2-party connections for efficient protocol implementation.

## Overview

The `HonestMajorityParty` class extends `Party3PC` to provide honest majority security guarantees. Each party instance manages two `VirtualParty2PC` connections and multiple parameter providers for different cryptographic operations.

```mermaid
flowchart TD

OSP["OSProvider(VOSKey)"]
HMP["HonestMajorityParty(id)"]
P3PC["Party3PC"]
VP_PREV["virtual_party_with_previous<br>VirtualParty2PC"]
VP_NEXT["virtual_party_with_next<br>VirtualParty2PC"]
PP_B2A["ParamProvider(B2AKey)"]
PP_MAC["ParamProvider(MACKey)"]
PP_MUL["ParamProvider(RssMulTriples)"]
RMBP["RssMatrixBeaverProvider"]
PP_TRUNC["ParamProvider(RssTruncAuxParams)"]

subgraph subGraph1 ["HonestMajorityParty Architecture"]
    HMP
    P3PC
    VP_PREV
    VP_NEXT
    HMP --> P3PC
    HMP --> VP_PREV
    HMP --> VP_NEXT
    HMP --> OSP
    HMP --> PP_B2A
    HMP --> PP_MAC
    HMP --> PP_MUL
    HMP --> RMBP
    HMP --> PP_TRUNC

subgraph subGraph0 ["Provider Types"]
    OSP
    PP_B2A
    PP_MAC
    PP_MUL
    RMBP
    PP_TRUNC
end
end
```

Sources: [NssMPC/secure_model/mpc_party/honest_majority.py L15-L118](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/honest_majority.py#L15-L118)

## Core Implementation

The `HonestMajorityParty` class implements the honest majority protocol through inheritance from `Party3PC` and management of auxiliary parameter providers.

### Class Hierarchy and Dependencies

```mermaid
classDiagram
    class Party3PC {
        +party_id: int
        +virtual_party_with_previous: VirtualParty2PC
        +virtual_party_with_next: VirtualParty2PC
        +providers: dict
        +online()
        +send(party_id, data)
        +receive(party_id)
        +get_param(param_type, num)
    }
    class HonestMajorityParty {
        +init(id: int)
        +load_aux_params()
        +set_oblivious_selection_provider()
        +set_comparison_provider()
        +set_multiplication_provider()
        +set_trunc_provider()
    }
    class OSProvider {
        +param_type
        +saved_name: str
        +param_tag: str
        +load_param()
    }
    class ParamProvider {
        +param_type
        +saved_name: str
        +load_param(saved_name)
    }
    class RssMatrixBeaverProvider {
        +party: HonestMajorityParty
        +param_type: RssMatmulTriples
    }
    Party3PC <|-- HonestMajorityParty : uses
    HonestMajorityParty --> OSProvider : uses
    HonestMajorityParty --> ParamProvider : uses
    HonestMajorityParty --> RssMatrixBeaverProvider
```

### Parameter Type Dependencies

| Provider Method | Parameter Types | Purpose |
| --- | --- | --- |
| `set_oblivious_selection_provider()` | `VOSKey` | Oblivious selection operations |
| `set_comparison_provider()` | `VSigmaKey`, `B2AKey`, `MACKey` | Secure comparison with MAC verification |
| `set_multiplication_provider()` | `RssMulTriples`, `RssMatmulTriples` | Secure multiplication operations |
| `set_trunc_provider()` | `RssTruncAuxParams` | Fixed-point truncation |

Sources: [NssMPC/secure_model/mpc_party/honest_majority.py L15-L27](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/honest_majority.py#L15-L27)

 [NssMPC/secure_model/mpc_party/honest_majority.py L54-L118](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/honest_majority.py#L54-L118)

## Auxiliary Parameter Loading

The `load_aux_params()` method implements parameter loading logic with special handling for different parameter types:

```mermaid
flowchart TD

START["load_aux_params()"]
ITERATE["for name, provider in self.providers.items()"]
CHECK_MATMUL["provider.param_type == RssMatmulTriples?"]
CONTINUE["continue (skip loading)"]
CHECK_SPECIAL["provider.param_type == VOSKey or VSigmaKey?"]
LOAD_SPECIAL["provider.load_param()"]
LOAD_STANDARD["provider.load_param(saved_name=provider.saved_name + '_' + str(self.party_id) + '.pth')"]
VIRTUAL_PREV["self.virtual_party_with_previous.load_aux_params()"]
VIRTUAL_NEXT["self.virtual_party_with_next.load_aux_params()"]
END["Return"]

START --> ITERATE
ITERATE --> CHECK_MATMUL
CHECK_MATMUL --> CONTINUE
CHECK_MATMUL --> CHECK_SPECIAL
CHECK_SPECIAL --> LOAD_SPECIAL
CHECK_SPECIAL --> LOAD_STANDARD
LOAD_SPECIAL --> VIRTUAL_PREV
LOAD_STANDARD --> VIRTUAL_PREV
CONTINUE --> VIRTUAL_PREV
VIRTUAL_PREV --> VIRTUAL_NEXT
VIRTUAL_NEXT --> END
```

The method handles three parameter loading strategies:

| Parameter Type | Loading Strategy | File Naming |
| --- | --- | --- |
| `RssMatmulTriples` | Skip loading (on-demand generation) | N/A |
| `VOSKey`, `VSigmaKey` | Direct `load_param()` call | Provider's saved_name |
| Others | Party-specific file loading | `{saved_name}_{party_id}.pth` |

Sources: [NssMPC/secure_model/mpc_party/honest_majority.py L29-L52](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/honest_majority.py#L29-L52)

## Provider Configuration Methods

The `HonestMajorityParty` class implements four specialized provider configuration methods that set up auxiliary parameters for different cryptographic operations.

### Provider Setup Architecture

```mermaid
flowchart TD

OSP_VOS["OSProvider(VOSKey)"]
HMP["HonestMajorityParty"]
OBS["set_oblivious_selection_provider()"]
COMP["set_comparison_provider()"]
MUL["set_multiplication_provider()"]
TRUNC["set_trunc_provider()"]
VP_PREV["virtual_party_with_previous"]
VP_NEXT["virtual_party_with_next"]
OSP_VSIG["OSProvider(VSigmaKey)"]
PP_B2A["ParamProvider(B2AKey)"]
PP_MAC["ParamProvider(MACKey)"]
PP_MUL["ParamProvider(RssMulTriples)"]
RMBP["RssMatrixBeaverProvider"]
PP_TRUNC["ParamProvider(RssTruncAuxParams)"]

subgraph subGraph2 ["HonestMajorityParty Provider Setup"]
    HMP
    OBS
    COMP
    MUL
    TRUNC
    HMP --> OBS
    HMP --> COMP
    HMP --> MUL
    HMP --> TRUNC
    OBS --> OSP_VOS
    OBS --> VP_PREV
    OBS --> VP_NEXT
    COMP --> OSP_VSIG
    COMP --> PP_B2A
    COMP --> PP_MAC
    MUL --> PP_MUL
    MUL --> RMBP
    MUL --> TRUNC
    TRUNC --> PP_TRUNC

subgraph subGraph1 ["Provider Instances"]
    OSP_VOS
    OSP_VSIG
    PP_B2A
    PP_MAC
    PP_MUL
    RMBP
    PP_TRUNC
end

subgraph subGraph0 ["Virtual Party Providers"]
    VP_PREV
    VP_NEXT
end
end
```

### Method Implementation Details

| Method | Virtual Party Providers | Self Providers | Key Generation Pattern |
| --- | --- | --- | --- |
| `set_oblivious_selection_provider()` | `VOSKey_{(party_id±1)%3}_{0,1}` | `VOSKey_{party_id}_{0,1}` | Oblivious selection keys |
| `set_comparison_provider()` | `VSigmaKey_{(party_id±1)%3}_{0,1}`, `B2AKey` | `VSigmaKey_{party_id}_{0,1}`, `MACKey` | Comparison with MAC |
| `set_multiplication_provider()` | None | `RssMulTriples`, `RssMatrixBeaverProvider` | Multiplication triples |
| `set_trunc_provider()` | None | `RssTruncAuxParams` | Truncation parameters |

Sources: [NssMPC/secure_model/mpc_party/honest_majority.py L54-L118](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/honest_majority.py#L54-L118)

## Provider Registration Implementation

Each provider setup method follows a specific pattern for registering parameters across the party and its virtual parties.

### Oblivious Selection Provider Setup

The `set_oblivious_selection_provider()` method registers `VOSKey` providers with specific naming conventions:

```mermaid
flowchart TD

HMP["HonestMajorityParty(id=i)"]
VP_PREV["virtual_party_with_previous"]
VP_NEXT["virtual_party_with_next"]
SELF["self"]
OSP1["OSProvider(VOSKey, saved_name='VOSKey_{(i+1)%3}_0')"]
OSP2["OSProvider(VOSKey, saved_name='VOSKey_{(i+2)%3}_1')"]
OSP3["OSProvider(VOSKey, saved_name='VOSKey_{i}0', param_tag='VOSKey{i}_0')"]
OSP4["OSProvider(VOSKey, saved_name='VOSKey_{i}1', param_tag='VOSKey{i}_1')"]

subgraph subGraph0 ["set_oblivious_selection_provider() Implementation"]
    HMP
    VP_PREV
    VP_NEXT
    SELF
    OSP1
    OSP2
    OSP3
    OSP4
    HMP --> VP_PREV
    HMP --> VP_NEXT
    HMP --> SELF
    VP_PREV --> OSP1
    VP_NEXT --> OSP2
    SELF --> OSP3
    SELF --> OSP4
end
```

### Comparison Provider Setup

The `set_comparison_provider()` method configures three types of parameters:

1. **VSigmaKey providers** for conditional oblivious selection
2. **B2AKey providers** for boolean-to-arithmetic conversion
3. **MACKey provider** for message authentication

| Virtual Party | VSigmaKey | B2AKey | Purpose |
| --- | --- | --- | --- |
| `virtual_party_with_previous` | `VSigmaKey_{(party_id+1)%3}_0` | `B2AKey` | Previous party interaction |
| `virtual_party_with_next` | `VSigmaKey_{(party_id+2)%3}_1` | `B2AKey` | Next party interaction |
| `self` | `VSigmaKey_{party_id}_{0,1}` | `MACKey` | Local computation and verification |

### Multiplication Provider Configuration

The `set_multiplication_provider()` method implements a two-step setup:

1. Registers `ParamProvider(RssMulTriples)` for scalar multiplication
2. Registers `RssMatrixBeaverProvider(party=self)` for matrix operations
3. Calls `set_trunc_provider()` for truncation support

Sources: [NssMPC/secure_model/mpc_party/honest_majority.py L54-L68](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/honest_majority.py#L54-L68)

 [NssMPC/secure_model/mpc_party/honest_majority.py L70-L100](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/honest_majority.py#L70-L100)

 [NssMPC/secure_model/mpc_party/honest_majority.py L101-L118](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/honest_majority.py#L101-L118)

## Integration with Cryptographic Operations

The `HonestMajorityParty` enables secure computation through its provider system that supplies auxiliary parameters to cryptographic operations.

### Parameter-Operation Mapping

```mermaid
flowchart TD

V_MUL["v_mul()"]
PP_MUL["ParamProvider(RssMulTriples)"]
RMBP["RssMatrixBeaverProvider(RssMatmulTriples)"]
V_MATMUL["v_matmul()"]
OSP_VOS["OSProvider(VOSKey)"]
V_OS["oblivious_selection()"]
OSP_VSIG["OSProvider(VSigmaKey)"]
V_SECURE_GE["v_secure_ge()"]
PP_B2A["ParamProvider(B2AKey)"]
PP_MAC["ParamProvider(MACKey)"]
PP_TRUNC["ParamProvider(RssTruncAuxParams)"]
TRUNCATE["truncate()"]

subgraph subGraph2 ["HonestMajorityParty Parameter Ecosystem"]
    PP_MUL --> V_MUL
    RMBP --> V_MATMUL
    OSP_VOS --> V_OS
    OSP_VSIG --> V_SECURE_GE
    PP_B2A --> V_SECURE_GE
    PP_MAC --> V_SECURE_GE
    PP_TRUNC --> TRUNCATE

subgraph subGraph1 ["Cryptographic Operations"]
    V_MUL
    V_MATMUL
    V_OS
    V_SECURE_GE
    TRUNCATE
end

subgraph Providers ["Providers"]
    PP_MUL
    RMBP
    OSP_VOS
    OSP_VSIG
    PP_B2A
    PP_MAC
    PP_TRUNC
end
end
```

### Initialization Sequence

The typical initialization sequence for a `HonestMajorityParty` involves:

| Step | Method Call | Purpose |
| --- | --- | --- |
| 1 | `HonestMajorityParty(id)` | Create party instance |
| 2 | `set_multiplication_provider()` | Configure multiplication parameters |
| 3 | `set_comparison_provider()` | Configure comparison parameters |
| 4 | `set_oblivious_selection_provider()` | Configure selection parameters |
| 5 | `load_aux_params()` | Load pre-generated parameters |
| 6 | `online()` | Establish network connections |

Sources: [NssMPC/secure_model/mpc_party/honest_majority.py L20-L27](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/honest_majority.py#L20-L27)

 [NssMPC/secure_model/mpc_party/honest_majority.py L101-L118](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/honest_majority.py#L101-L118)

## 8. Auxiliary Parameter Generation

Before using the Honest Majority Model, auxiliary parameters must be generated during the offline phase. These parameters include:

* `RssMulTriples`: For secure multiplication
* `RssMatmulTriples`: For secure matrix multiplication
* `VSigmaKey`: For conditional oblivious selection
* `VOSKey`: For oblivious selection
* `RssTruncAuxParams`: For secure truncation

These parameters can be generated using methods from the `Parameter` class:

```markdown
# Generate multiplication triples
RssMulTriples.gen_and_save(num_of_triples, num_of_party)

# Generate truncation parameters
RssTruncAuxParams.gen_and_save(num_of_params, num_of_party)
```

Sources: [tutorials/Tutorial_5_Parameter.ipynb L1-L138](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_5_Parameter.ipynb#L1-L138)

## 9. Security Guarantees

The Honest Majority Model provides the following security guarantees:

1. **Privacy**: No single party can learn the private inputs of other parties
2. **Correctness**: The computation produces the correct result even if one party deviates from the protocol
3. **Integrity**: A single malicious party cannot corrupt the computation result

These guarantees hold under the assumption that at least two out of the three parties are honest.

## 10. Limitations

1. **Corruption Threshold**: Security guarantees only hold if at most one party is corrupted
2. **Communication Overhead**: More communication required compared to the 2-party semi-honest model
3. **Parameter Generation**: Requires offline phase for generating auxiliary parameters

## 11. Comparison with Semi-Honest Model

| Feature | Honest Majority Model | Semi-Honest Client-Server Model |
| --- | --- | --- |
| Number of parties | 3 | 2 |
| Secret sharing scheme | Replicated Secret Sharing | Arithmetic Secret Sharing |
| Security assumption | At least 2 out of 3 parties are honest | Both parties follow the protocol |
| Corruption tolerance | 1 out of 3 | 0 out of 2 |
| Implementation | `HonestMajorityParty` | `SemiHonestCS` |
| Virtual parties | Yes | No |
| Suitable for | Applications requiring stronger security | Applications with limited parties |

Sources: [NssMPC/secure_model/mpc_party/honest_majority.py L14-L122](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/honest_majority.py#L14-L122)

## 12. Conclusion

The Honest Majority Model in NssMPClib provides a robust framework for secure three-party computation with protection against one corrupted party. By leveraging Replicated Secret Sharing and the virtual party concept, it enables efficient implementation of complex secure computations such as neural network inference while maintaining strong security guarantees.