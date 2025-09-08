# Tutorial System

> **Relevant source files**
> * [tutorials/Tutorial_0_Before_Starting.ipynb](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_0_Before_Starting.ipynb)
> * [tutorials/Tutorial_1_Ring_Tensor.ipynb](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_1_Ring_Tensor.ipynb)

The NssMPClib tutorial system provides a comprehensive learning path from basic concepts to advanced applications. This progressive tutorial suite consists of 8 Jupyter notebooks that guide users through the library's core functionality, from fundamental data structures to privacy-preserving neural network inference.

## Tutorial Overview and Learning Path

The tutorial system is designed as a progressive learning experience, where each tutorial builds upon concepts introduced in previous ones. The tutorials are organized into three main categories:

### Tutorial Progression

Tutorial System Learning Path:

```mermaid
flowchart TD

T0["Tutorial 0<br>Before Starting<br>config.json, aux parameters"]
T1["Tutorial 1<br>Ring Tensor<br>RingTensor class"]
T2["Tutorial 2<br>Arithmetic Secret Sharing<br>ArithmeticSecretSharing"]
T3["Tutorial 3<br>Replicated Secret Sharing<br>ReplicatedSecretSharing"]
T4["Tutorial 4<br>Beaver Triples Generation<br>AssMulTriples, RssMulTriples"]
T5["Tutorial 5<br>Parameter Management<br>aux_parameter module"]
T6["Tutorial 6<br>Function Secret Sharing<br>DPF, DCF, DICF protocols"]
T7["Tutorial 7<br>Neural Network Inference<br>secure_model applications"]

T1 --> T2
T1 --> T3
T2 --> T4
T3 --> T4
T2 --> T7
T3 --> T7

subgraph subGraph2 ["Advanced Topics Layer"]
    T4
    T5
    T6
    T7
    T4 --> T5
    T5 --> T6
    T6 --> T7
end

subgraph subGraph1 ["Secret Sharing Layer"]
    T2
    T3
end

subgraph subGraph0 ["Foundation Layer"]
    T0
    T1
    T0 --> T1
end
```

Sources: [README.md L22-L55](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/README.md#L22-L55)

 [tutorials/Tutorial_0_Before_Starting.ipynb L7-L8](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_0_Before_Starting.ipynb#L7-L8)

 [tutorials/Tutorial_1_Ring_Tensor.ipynb L10-L13](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_1_Ring_Tensor.ipynb#L10-L13)

## Tutorial to Code Entity Mapping

The tutorials are designed to provide hands-on experience with specific code entities in the NssMPClib codebase:

```mermaid
flowchart TD

TUT0["Tutorial_0_Before_Starting.ipynb"]
TUT1["Tutorial_1_Ring_Tensor.ipynb"]
TUT2["Tutorial_2_Arithmetic_SS.ipynb"]
TUT3["Tutorial_3_Replicated_SS.ipynb"]
TUT4["Tutorial_4_Beaver_Triples.ipynb"]
TUT5["Tutorial_5_Parameter.ipynb"]
TUT6["Tutorial_6_Function_SS.ipynb"]
TUT7["Tutorial_7_NN_Inference.ipynb"]
CONFIG["config.json<br>aux_parameter module"]
RINGTENSOR["RingTensor class<br>convert_to_ring()"]
ASS["ArithmeticSecretSharing<br>beaver_mul(), secure_div()"]
RSS["ReplicatedSecretSharing<br>v_mul(), truncate()"]
BEAVER["AssMulTriples<br>RssMulTriples"]
AUXPARAM["Parameter generation<br>DICFKey, GeLUKey"]
FSS["DPF, DCF, DICF<br>function secret sharing"]
NNAPP["SemiHonestCS<br>neural network inference"]

TUT0 --> CONFIG
TUT1 --> RINGTENSOR
TUT2 --> ASS
TUT3 --> RSS
TUT4 --> BEAVER
TUT5 --> AUXPARAM
TUT6 --> FSS
TUT7 --> NNAPP

subgraph subGraph1 ["Core Code Entities"]
    CONFIG
    RINGTENSOR
    ASS
    RSS
    BEAVER
    AUXPARAM
    FSS
    NNAPP
end

subgraph subGraph0 ["Tutorial Files"]
    TUT0
    TUT1
    TUT2
    TUT3
    TUT4
    TUT5
    TUT6
    TUT7
end
```

Sources: [tutorials/Tutorial_0_Before_Starting.ipynb L32-L73](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_0_Before_Starting.ipynb#L32-L73)

 [tutorials/Tutorial_1_Ring_Tensor.ipynb L30-L31](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_1_Ring_Tensor.ipynb#L30-L31)

## Tutorial Prerequisites and Setup

Before starting the tutorial series, ensure you have the following prerequisites:

### System Requirements

* PyTorch version 1.8.0 or higher (2.3.0 recommended)
* Jupyter notebook environment
* Python 3.8 or higher

### Installation Steps

1. Clone and install NssMPClib: ``` git clone https://github.com/XidianNSS/NssMPClib.git cd NssMPClib pip install . ```
2. Install Jupyter notebook support: ``` conda install ipython jupyter ```

### Auxiliary Parameter Generation

Most tutorials require auxiliary parameters. Generate them before starting:

```markdown
# Run this once to generate parameters for all tutorials
python debug/offline_parameter_generation.py
```

Or generate programmatically as shown in Tutorial 0:

```javascript
from NssMPC.crypto.aux_parameter import *
gen_num = 100
AssMulTriples.gen_and_save(gen_num, saved_name='2PCBeaver', num_of_party=2)
RssMulTriples.gen_and_save(gen_num)
```

Sources: [tutorials/Tutorial_0_Before_Starting.ipynb L15-L43](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_0_Before_Starting.ipynb#L15-L43)

 [README.md L10-L21](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/README.md#L10-L21)

## Detailed Tutorial Breakdown

### Foundation Tutorials (0-1)

| Tutorial | Focus | Key Classes/Functions | Learning Objectives |
| --- | --- | --- | --- |
| **Tutorial 0** | Configuration & Setup | `config.json`, `aux_parameter` module | System configuration, parameter generation |
| **Tutorial 1** | RingTensor Basics | `RingTensor.convert_to_ring()`, `convert_to_real_field()` | Core data structure operations |

#### Tutorial 0: Before Starting

Covers essential setup procedures including auxiliary parameter generation and configuration management. Key code entities:

* Parameter generation functions: `AssMulTriples.gen_and_save()`, `DICFKey.gen_and_save()`
* Configuration file: `config.json` in user home directory
* Debug utilities: `get_time()`, `comm_count()`

#### Tutorial 1: Ring Tensor

Introduces the fundamental `RingTensor` class and its operations:

* Data conversion: `RingTensor.convert_to_ring()` and `convert_to_real_field()`
* Arithmetic operations: `+`, `-`, `*`, `@` (matrix multiplication)
* Comparison operations: `<`, `<=`, `>`, `>=`, `==`, `!=`
* Tensor operations: `cat()`, `stack()`, `reshape()`, `unsqueeze()`

Sources: [tutorials/Tutorial_0_Before_Starting.ipynb L15-L174](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_0_Before_Starting.ipynb#L15-L174)

 [tutorials/Tutorial_1_Ring_Tensor.ipynb L11-L451](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_1_Ring_Tensor.ipynb#L11-L451)

### Secret Sharing Tutorials (2-3)

| Tutorial | Focus | Key Classes/Functions | Learning Objectives |
| --- | --- | --- | --- |
| **Tutorial 2** | Arithmetic Secret Sharing | `ArithmeticSecretSharing`, `beaver_mul()`, `secure_div()` | 2-party secure computation |
| **Tutorial 3** | Replicated Secret Sharing | `ReplicatedSecretSharing`, `v_mul()`, `truncate()` | 3-party secure computation |

These tutorials demonstrate the two main secret sharing schemes:

* **ArithmeticSecretSharing**: Semi-honest 2-party protocols using Beaver triples
* **ReplicatedSecretSharing**: Honest majority 3-party protocols with truncation support

### Advanced Tutorials (4-7)

| Tutorial | Focus | Key Classes/Functions | Learning Objectives |
| --- | --- | --- | --- |
| **Tutorial 4** | Beaver Triple Generation | `AssMulTriples`, `RssMulTriples`, homomorphic encryption | Parameter generation using HE |
| **Tutorial 5** | Parameter Management | `aux_parameter` module, parameter providers | Design and implement custom parameters |
| **Tutorial 6** | Function Secret Sharing | `DPF`, `DCF`, `DICF` protocols | Advanced comparison and function evaluation |
| **Tutorial 7** | Neural Network Inference | `SemiHonestCS`, `HonestMajorityParty` | Privacy-preserving neural networks |

#### Tutorial 4: Beaver Triples via Homomorphic Encryption

Demonstrates how to generate multiplication triples using homomorphic encryption, bridging the gap between offline parameter generation and online secure computation.

#### Tutorial 5: Parameter Management

Teaches how to design, implement, and manage auxiliary parameters for custom secure computation protocols.

#### Tutorial 6: Function Secret Sharing

Covers advanced cryptographic primitives for secure function evaluation, including Distributed Point Functions (DPF), Distributed Comparison Functions (DCF), and Distributed Interval Containment Functions (DICF).

#### Tutorial 7: Neural Network Inference

Demonstrates end-to-end privacy-preserving neural network inference using both 2-party and 3-party protocols.

Sources: [README.md L22-L55](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/README.md#L22-L55)

 [tutorials/Tutorial_0_Before_Starting.ipynb L80-L95](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_0_Before_Starting.ipynb#L80-L95)

## Running the Tutorials

### Execution Environment

All tutorials are provided as Jupyter notebooks in the `tutorials/` directory:

* `Tutorial_0_Before_Starting.ipynb`
* `Tutorial_1_Ring_Tensor.ipynb`
* `Tutorial_2_Arithmetic_SS.ipynb`
* `Tutorial_3_Replicated_SS.ipynb`
* `Tutorial_4_Beaver_Triples.ipynb`
* `Tutorial_5_Parameter.ipynb`
* `Tutorial_6_Function_SS.ipynb`
* `Tutorial_7_NN_Inference.ipynb`

### Tutorial Execution Flow

```mermaid
flowchart TD

START["Start Tutorial Series"]
CHECK["Check Prerequisites"]
INSTALL["Install NssMPClib + Jupyter"]
GENPARAMS["Generate Auxiliary Parameters"]
T0["Tutorial 0: Setup & Configuration"]
T1["Tutorial 1: RingTensor Operations"]
BRANCH["Choose Path"]
T2["Tutorial 2: ArithmeticSecretSharing"]
T3["Tutorial 3: ReplicatedSecretSharing"]
T4["Tutorial 4: Beaver Triples"]
T5["Tutorial 5: Parameter Management"]
T6["Tutorial 6: Function Secret Sharing"]
T7["Tutorial 7: Neural Network Inference"]
COMPLETE["Tutorial Series Complete"]

START --> CHECK
CHECK --> INSTALL
INSTALL --> GENPARAMS
GENPARAMS --> T0
T0 --> T1
T1 --> BRANCH
BRANCH --> T2
BRANCH --> T3
T2 --> T4
T3 --> T4
T4 --> T5
T5 --> T6
T6 --> T7
T7 --> COMPLETE
```

### Common Issues and Solutions

| Issue | Cause | Solution |
| --- | --- | --- |
| Parameter not found | Auxiliary parameters not generated | Run `python debug/offline_parameter_generation.py` |
| Import errors | NssMPClib not installed | Run `pip install .` in repository root |
| Notebook won't start | Jupyter not installed | Run `conda install ipython jupyter` |
| CUDA errors | GPU/CUDA configuration | Set device to 'cpu' in tutorial examples |

Sources: [tutorials/Tutorial_0_Before_Starting.ipynb L15-L173](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_0_Before_Starting.ipynb#L15-L173)

 [tutorials/Tutorial_1_Ring_Tensor.ipynb L1-L476](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_1_Ring_Tensor.ipynb#L1-L476)

## Tutorial System Integration

### Mapping Tutorials to Library Components

The tutorial system is designed to provide comprehensive coverage of the NssMPClib architecture:

```mermaid
flowchart TD

SETUP["Tutorials 0-1<br>Setup & Fundamentals"]
SS["Tutorials 2-3<br>Secret Sharing"]
ADV["Tutorials 4-7<br>Advanced Topics"]
INFRA["Infrastructure Layer<br>RingTensor, config"]
CRYPTO["Cryptographic Layer<br>ASS, RSS, FSS"]
APPS["Application Layer<br>Neural Networks"]
UTILS["Debug Utilities<br>get_time(), comm_count()"]
PARAMS["Parameter Generation<br>aux_parameter module"]

SETUP --> INFRA
SETUP --> UTILS
SETUP --> PARAMS
SS --> CRYPTO
ADV --> CRYPTO
ADV --> APPS
ADV --> PARAMS

subgraph subGraph2 ["Debug & Utils"]
    UTILS
    PARAMS
end

subgraph subGraph1 ["Library Components"]
    INFRA
    CRYPTO
    APPS
end

subgraph subGraph0 ["Tutorial Coverage"]
    SETUP
    SS
    ADV
end
```

### Tutorial Learning Outcomes

By completing the tutorial series, users will gain proficiency in:

1. **Core Infrastructure** - Understanding `RingTensor` and configuration management
2. **Secret Sharing Protocols** - Implementing secure computation using ASS and RSS
3. **Parameter Management** - Generating and managing auxiliary parameters efficiently
4. **Advanced Cryptography** - Using FSS protocols for complex secure functions
5. **Practical Applications** - Building privacy-preserving neural network applications

### Next Steps After Tutorials

After completing the tutorial series, users can:

* Explore the `debug/` directory for additional examples
* Implement custom secure computation protocols
* Extend the library with new auxiliary parameter types
* Build production-ready privacy-preserving applications

Sources: [tutorials/Tutorial_0_Before_Starting.ipynb L122-L173](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_0_Before_Starting.ipynb#L122-L173)

 [README.md L22-L82](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/README.md#L22-L82)

## Example Workflow: From Setup to Application

The following diagram illustrates a concrete example of how to progress from setup to implementation of a privacy-preserving neural network inference application:

```mermaid
flowchart TD

Install["Install NssMPClib"]
Config["Configure system"]
GenParams["Generate auxiliary parameters"]
CreateParties["Create party instances<br>(SemiHonestCS/HonestMajorityParty)"]
ShareData["Share input data<br>(RingTensor → secret shares)"]
SecureOps["Perform secure operations<br>(using protocol primitives)"]
ReconstructOutput["Reconstruct output"]
PrepareModel["Convert plaintext model"]
SecureInference["Run secure inference"]
GetResults["Obtain private prediction"]

GenParams --> CreateParties
ReconstructOutput --> PrepareModel

subgraph subGraph2 ["Application Example: Neural Network Inference"]
    PrepareModel
    SecureInference
    GetResults
    PrepareModel --> SecureInference
    SecureInference --> GetResults
end

subgraph subGraph1 ["Implementation Phase"]
    CreateParties
    ShareData
    SecureOps
    ReconstructOutput
    CreateParties --> ShareData
    ShareData --> SecureOps
    SecureOps --> ReconstructOutput
end

subgraph subGraph0 ["Setup Phase"]
    Install
    Config
    GenParams
    Install --> Config
    Config --> GenParams
end
```

Sources: [README.md L66-L80](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/README.md#L66-L80)

 [tutorials/Tutorial_0_Before_Starting.ipynb L15-L173](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_0_Before_Starting.ipynb#L15-L173)

## License and Support

NssMPClib is released under the MIT License. For support, contact the maintainers at [xidiannss@gmail.com](mailto:xidiannss@gmail.com).

Sources: [README.md L92-L98](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/README.md#L92-L98)

 [LICENSE L1-L22](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/LICENSE#L1-L22)

For detailed information on specific components of the library, please refer to the respective wiki pages:

* For core data structures, see [Core Data Structures](/XidianNSS/NssMPClib/2-core-infrastructure)
* For secret sharing schemes, see [Secret Sharing Schemes](/XidianNSS/NssMPClib/3-secret-sharing-schemes)
* For secure computation protocols, see [Secure Computation Protocols](/XidianNSS/NssMPClib/4-core-cryptographic-protocols)
* For application examples, see [Applications](/XidianNSS/NssMPClib/7-applications)