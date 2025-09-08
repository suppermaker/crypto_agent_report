# Secret Sharing Tutorials

> **Relevant source files**
> * [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb)
> * [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb)

This document provides detailed guidance for the secret sharing tutorials in NssMPClib, specifically Tutorial 2 (Arithmetic Secret Sharing) and Tutorial 3 (Replicated Secret Sharing). These tutorials demonstrate hands-on implementation of the two primary secret sharing schemes supported by the library: 2-party arithmetic secret sharing for semi-honest computation and 3-party replicated secret sharing under the honest majority model.

For information about installation and basic setup, see [Installation and Setup](/XidianNSS/NssMPClib/8.1-installation-and-setup).

## Secret Sharing Tutorial Structure

The two core secret sharing tutorials demonstrate different multi-party computation models and their practical implementation:

**Tutorial Prerequisites and Dependencies**

```mermaid
flowchart TD

T0["Tutorial 0: Before Starting<br>Parameter Generation"]
T1["Tutorial 1: Ring Tensor<br>Data Structures"]
T2["Tutorial 2: Arithmetic Secret Sharing<br>2-Party Semi-Honest"]
T3["Tutorial 3: Replicated Secret Sharing<br>3-Party Honest Majority"]
APPS["Advanced Applications<br>Tutorials 4-7"]

T0 --> T1
T1 --> T2
T1 --> T3
T2 --> APPS
T3 --> APPS
```

Sources: [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L1-L30](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L1-L30)

 [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb L1-L26](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb#L1-L26)

## Tutorial 2: Arithmetic Secret Sharing (2PC)

**Tutorial 2: Arithmetic Secret Sharing** demonstrates secure two-party computation using the semi-honest client-server model. This tutorial implements 2PC protocols where two parties can jointly compute on their private inputs without revealing the actual data.

### Core Components and Setup

**Party Management and Communication**
The tutorial uses `SemiHonestCS` for party management with distinct server and client roles:

```mermaid
flowchart TD

SERVER["SemiHonestCS(type='server')"]
CLIENT["SemiHonestCS(type='client')"]
MUL_PROV["set_multiplication_provider()"]
CMP_PROV["set_comparison_provider()"]
NONLIN_PROV["set_nonlinear_operation_provider()"]
TCP_CONN["TCP Connection<br>127.0.0.1:18000 ↔ 127.0.0.1:19000"]

SERVER --> MUL_PROV
SERVER --> CMP_PROV
SERVER --> NONLIN_PROV
CLIENT --> MUL_PROV
CLIENT --> CMP_PROV
CLIENT --> NONLIN_PROV
SERVER --> TCP_CONN
CLIENT --> TCP_CONN

subgraph Communication ["Communication"]
    TCP_CONN
end

subgraph subGraph1 ["Provider Configuration"]
    MUL_PROV
    CMP_PROV
    NONLIN_PROV
end

subgraph subGraph0 ["Party Setup"]
    SERVER
    CLIENT
end
```

Sources: [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L22-L28](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L22-L28)

 [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L62-L91](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L62-L91)

### Secret Sharing Process

**Data Sharing and Distribution**
The tutorial demonstrates sharing data between parties using `ArithmeticSecretSharing.share()`:

| Step | Server Actions                                              | Client Actions                                                            |
| --- |-------------------------------------------------------------|---------------------------------------------------------------------------|
| 1. Data Creation | `x = RingTensor.convert_to_ring(torch.tensor([[1.0, 2.0], [3.0, 4.0]]))` | `y = RingTensor.convert_to_ring(torch.tensor([[-1.0, 2.0], [4.0, 3.0]]))` |
| 2. Share Generation | `X = ArithmeticSecretSharing.share(x, 2)`                   | `Y = ArithmeticSecretSharing.share(y, 2)`                                 |
| 3. Share Exchange | `server.send(X[1])` to client                               | `client.send(Y[0])` to server                                             |
| 4. Share Reception | `y0 = server.receive()`                                     | `x1 = client.receive()`                                                   |
| 5. ASS Creation | `x0 = X[0]`                                                 | `y1 = Y[1])`                                                              |

Sources: [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L135-L180](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L135-L180)

### Secure Operations

**Arithmetic Operations Available**
The tutorial demonstrates the following secure operations:

```mermaid
flowchart TD

ADD["Addition: shared_x + shared_y"]
SUB["Subtraction: shared_x - shared_y"]
MUL["Multiplication: shared_x * shared_y<br>(uses Beaver triples)"]
MAT["Matrix Multiplication: shared_x @ shared_y<br>(uses MatmulTriples)"]
LT["Less Than: shared_x < shared_y"]
LE["Less Equal: shared_x <= shared_y"]
GT["Greater Than: shared_x > shared_y"]
GE["Greater Equal: shared_x >= shared_y"]
RESTORE["result.restore().convert_to_real_field()"]

ADD --> RESTORE
SUB --> RESTORE
MUL --> RESTORE
MAT --> RESTORE
LT --> RESTORE
LE --> RESTORE
GT --> RESTORE
GE --> RESTORE

subgraph subGraph2 ["Result Restoration"]
    RESTORE
end

subgraph subGraph1 ["Comparison Operations"]
    LT
    LE
    GT
    GE
end

subgraph subGraph0 ["Arithmetic Operations"]
    ADD
    SUB
    MUL
    MAT
end
```

Sources: [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L317-L423](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L317-L423)

 [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L505-L651](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L505-L651)

### Matrix Multiplication with Beaver Triples

Matrix multiplication requires pre-generated `MatmulTriples` for secure computation:

```markdown
# Server generates and shares beaver triples
triples = MatmulTriples.gen(1, x.shape, y.shape)
server.providers[MatmulTriples].param = [triples[0]]
server.send(triples[1])  # Send to client
server.providers[MatmulTriples].load_mat_beaver()
```

Sources: [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L438-L474](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L438-L474)

## Tutorial 3: Replicated Secret Sharing (3PC)

**Tutorial 3: Replicated Secret Sharing** demonstrates secure three-party computation using the honest majority model. This protocol assumes that at least two out of three parties are honest and follow the protocol correctly.

### Party Configuration and Communication

**Three-Party Setup with HonestMajorityParty**

```mermaid
flowchart TD

subGraph1["Communication Topology"]
P0["HonestMajorityParty(id=0)<br>Ports: 7000, 8000"]
P1["HonestMajorityParty(id=1)<br>Ports: 8000, 9000"]
P2["HonestMajorityParty(id=2)<br>Ports: 9000, 7000"]
CMP_SETUP["set_comparison_provider()"]

P0 --> CMP_SETUP
P1 --> CMP_SETUP
P2 --> CMP_SETUP

subgraph subGraph2 ["Provider Setup"]
    CMP_SETUP
end

subgraph subGraph0 ["Party Configuration"]
    P0
    P1
    P2
    P0 --> P2
    P0 --> P1
    P1 --> P2
end
```

Sources: [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb L81-L114](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb#L81-L114)

### Replicated Secret Sharing Process

**Share Generation and Distribution**
The tutorial shows Party 0 creating and distributing shares using `ReplicatedSecretSharing.share()`:

| Operation | Code Example | Description |
| --- | --- | --- |
| Data Preparation | `x = RingTensor.convert_to_ring(torch.tensor([1.1, 1.1, 1.3]))` | Convert PyTorch tensor to RingTensor |
| Share Creation | `shares_X = ReplicatedSecretSharing.share(x)` | Generate 3 shares for replicated SS |
| Share Distribution | `Party0.send(1, shares_X[1])``Party0.send(2, shares_X[2])` | Send shares to other parties |
| Share Reception | `shared_x = Party1.receive(0)` | Receive shares from Party 0 |
| Restoration | `shared_x.restore().convert_to_real_field()` | Reconstruct original value |

Sources: [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb L165-L214](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb#L165-L214)

### RSS vs ASS Comparison

**Key Differences Between Secret Sharing Schemes**

| Aspect | Arithmetic Secret Sharing (ASS) | Replicated Secret Sharing (RSS) |
| --- | --- | --- |
| **Parties** | 2 parties (Client/Server) | 3 parties (P0, P1, P2) |
| **Security Model** | Semi-honest | Honest majority |
| **Share Structure** | Additive shares: `x = x0 + x1` | Replicated shares: each party holds 2 shares |
| **Party Class** | `SemiHonestCS` | `HonestMajorityParty` |
| **Communication** | Point-to-point | Ring topology |
| **Multiplication** | Requires Beaver triples | Can use `v_mul` protocol |
| **Comparison** | Uses FSS/DPF protocols | Uses `v_secure_ge` with MAC verification |

Sources: [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L7-L9](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L7-L9)

 [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb L7-L10](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb#L7-L10)

## Code Entity Mapping

**Secret Sharing Class Hierarchy and Key Functions**

```mermaid
classDiagram
    class RingTensor {
        +Ring arithmetic operations
        +convert_to_ring(tensor)
        +convert_to_real_field()
    }
    class ArithmeticSecretSharing {
        +share(data, num_parties)
        +restore()
        +add(), sub(), mul()
        +lt(), le(), gt(), ge()
        +beaver_mul()
        +secure_div()
    }
    class ReplicatedSecretSharing {
        +share(data)
        +restore()
        +v_mul()
        +v_secure_ge()
        +truncate()
    }
    class SemiHonestCS {
        +set_multiplication_provider()
        +set_comparison_provider()
        +online()
        +send(), receive()
    }
    class HonestMajorityParty {
        +set_comparison_provider()
        +online()
        +send(party_id, data)
        +receive(party_id)
    }
    class MatmulTriples {
        +gen(num, shape1, shape2)
        +load_mat_beaver()
    }
    RingTensor --> ArithmeticSecretSharing : uses
    RingTensor --> ReplicatedSecretSharing : uses
    ArithmeticSecretSharing --> SemiHonestCS : managed by
    ReplicatedSecretSharing --> HonestMajorityParty : managed by
    SemiHonestCS --> MatmulTriples : requires for matmul
```

Sources: [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L22-L28](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L22-L28)

 [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb L19-L26](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb#L19-L26)

## Practical Implementation Patterns

### Multi-Threading Simulation Pattern

Both tutorials use multi-threading to simulate multiple parties in a single process for demonstration purposes. In production deployments, each party would run on separate machines.

**Tutorial 2 Threading Pattern (2PC)**

```python
def server_action():
    with PartyRuntime(server):
        # Server-side operations
        server.send(share_data)
        result = server.receive()

def client_action():  
    with PartyRuntime(client):
        # Client-side operations
        data = client.receive()
        client.send(response)

# Execute both parties concurrently
server_thread = threading.Thread(target=server_action)
client_thread = threading.Thread(target=client_action)
server_thread.start()
client_thread.start()
```

**Tutorial 3 Threading Pattern (3PC)**

```python
def p0_action():
    with PartyRuntime(Party0):
        Party0.send(1, shares_X[1])
        Party0.send(2, shares_X[2])

def p1_action():
    with PartyRuntime(Party1):
        shared_x = Party1.receive(0)

def p2_action():
    with PartyRuntime(Party2):
        shared_x = Party2.receive(0)
```

Sources: [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L151-L179](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L151-L179)

 [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb L165-L214](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb#L165-L214)

### Parameter Requirements

**Auxiliary Parameters by Operation Type**

| Protocol | Operation | Required Parameters | Generation Method |
| --- | --- | --- | --- |
| ASS | Multiplication | Beaver triples | `MatmulTriples.gen()` |
| ASS | Comparison | FSS keys (DPF/DCF) | `set_comparison_provider()` |
| ASS | Matrix multiplication | Matrix Beaver triples | `MatmulTriples` provider |
| RSS | Multiplication | RSS multiplication triples | `v_mul` protocol |
| RSS | Comparison | MAC keys, DICF keys | `set_comparison_provider()` |

Sources: [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L64-L77](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L64-L77)

 [tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb L87-L102](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_3_Replicated_Secret_Sharing.ipynb#L87-L102)

### Error Handling and Debugging

**Common Issues and Solutions**

1. **TCP Connection Failures**: Ensure ports are available and parties are started in correct order
2. **Parameter Insufficiency**: Generate adequate auxiliary parameters before operations
3. **Share Mismatch**: Verify share distribution matches expected party configuration
4. **Type Conversion**: Always use `RingTensor.convert_to_ring()` before secret sharing

**Debug Reference Files**

* ASS debugging: `debug/crypto/primitives/arithmetic_secret_sharing/test_ass_server.py`
* ASS debugging: `debug/crypto/primitives/arithmetic_secret_sharing/test_ass_client.py`

Sources: [tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb L47-L48](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_2_Arithmetic_Secret_Sharing.ipynb#L47-L48)

## Practical Usage Tips

When working with the tutorials, consider these practical tips:

1. **Environment Setup**: Ensure you have PyTorch>=1.8.0 (recommended version 2.3.0) and Jupyter installed. ``` conda install ipython jupyter ```
2. **Auxiliary Parameters**: Run Tutorial 0 first to generate necessary auxiliary parameters.
3. **Multi-Threading Model**: The tutorials use multi-threading to simulate multiple parties in a single process. In real applications, parties would run on separate machines.
4. **Debug Tools**: Use the utility functions from `NssMPC.common.utils` (introduced in Tutorial 0) for timing functions and measuring communication costs: ```javascript from NssMPC.common.utils import get_time, comm_count ```
5. **Real-World Examples**: For examples of real-world applications, refer to the debug directory files that correspond to each tutorial concept.
6. **Parameter Insufficiency**: If you encounter errors related to insufficient auxiliary parameters, generate more as shown in Tutorial 0.

Sources: [tutorials/Tutorial_0_Before_Starting.ipynb L123-L173](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/tutorials/Tutorial_0_Before_Starting.ipynb#L123-L173)

/[README.md L12-L23](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/README.md#L12-L23)

By systematically working through these tutorials, you'll gain a comprehensive understanding of secure multi-party computation using NssMPClib, from foundational concepts to practical applications.