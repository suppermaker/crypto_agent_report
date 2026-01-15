# Party Management System

> **Relevant source files**
> * [NssMPC/secure_model/mpc_party/party.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py)
> * [data/AlexNet/Alexnet_MNIST_train.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/data/AlexNet/Alexnet_MNIST_train.py)

## Purpose and Scope

The Party Management System provides the foundational infrastructure for coordinating participants in secure multi-party computation (MPC) protocols. This system handles party identification, communication setup, parameter distribution, and protocol coordination across different MPC schemes supported by NssMPClib.

This document covers the core party management architecture and coordination mechanisms. For detailed information about specific party implementations, see [Party Base Classes](/XidianNSS/NssMPClib/5.1-party-base-classes), [Honest Majority Model](/XidianNSS/NssMPClib/5.2-honest-majority-model), and [Semi-Honest Client-Server Model](/XidianNSS/NssMPClib/5.3-semi-honest-client-server-model). For information about the underlying communication protocols, see [Core Infrastructure](/XidianNSS/NssMPClib/2-core-infrastructure).

## Core Architecture

The party management system is built around a hierarchical class structure that supports both 2-party and 3-party computation scenarios. The system provides abstraction layers that allow different MPC protocols to use consistent party interfaces while maintaining protocol-specific optimizations.

### Party Class Hierarchy

```mermaid
classDiagram
    class PartyBase {
        +int party_id
        +Communicator communicator
        +dict providers
        +dict provider_threads
        +load_aux_params()
        +append_provider(provider)
        +get_param(param_tag, *args)
    }
    class Party3PC {
        +VirtualParty2PC virtual_party_with_next
        +VirtualParty2PC virtual_party_with_previous
        +MT19937_PRG prg_0
        +MT19937_PRG prg_1
        +dict receiving_address_mapping
        +dict sending_address_mapping
        +dict target_address_mapping
        +online()
        +check_all_parties_online()
        +generate_prg_seed()
        +send(target_id, x)
        +receive(target_id)
    }
    class VirtualParty2PC {
        +PartyBase real_party
        +int other_id
        +send(x)
        +receive()
        +load_aux_params()
    }
    class NCommunicator {
        +set_address(address, port)
        +send_to_address(address, data)
        +recv_from_address(address)
        +init_server()
        +connect_to_other(address, socket_address)
    }
    class MCommunicator {
        +set_address(address, port)
        +send_to_address(address, data)
        +recv_from_address(address)
        +init_server()
        +connect_to_other(address, socket_address)
    }
    PartyBase <|-- Party3PC : uses
    PartyBase <|-- VirtualParty2PC : uses
    PartyBase *-- NCommunicator : contains
    PartyBase *-- MCommunicator : delegates to real_party
    Party3PC *-- VirtualParty2PC
    VirtualParty2PC --> PartyBase
```

Sources: [NssMPC/secure_model/mpc_party/party.py L25-L101](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L25-L101)

 [NssMPC/secure_model/mpc_party/party.py L103-L281](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L103-L281)

 [NssMPC/secure_model/mpc_party/party.py L282-L347](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L282-L347)

### Communication Infrastructure

The party system abstracts communication through a configurable communicator interface that supports both single-threaded (`NCommunicator`) and multi-threaded (`MCommunicator`) operation modes.

```mermaid
flowchart TD

CONFIG["SOCKET_TYPE config"]
SOCKET_NUM["SOCKET_NUM config"]
SOCKET_CONFIG["Socket Configuration"]
COMM_SELECT["SOCKET_TYPE == 0?"]
NCOMM["NCommunicator<br>Single-threaded"]
MCOMM["MCommunicator<br>Multi-threaded"]
SEND_MAP["sending_address_mapping<br>{party_id: (address, port)}"]
RECV_MAP["receiving_address_mapping<br>{party_id: (address, port)}"]
TARGET_MAP["target_address_mapping<br>{party_id: (address, port)}"]
INIT_SERVER["init_server()"]
CONNECT["connect_to_other()"]
SEND["send(target_id, data)"]
RECEIVE["receive(target_id)"]

CONFIG --> COMM_SELECT
NCOMM --> SEND_MAP
MCOMM --> SEND_MAP
SOCKET_CONFIG --> SEND_MAP
SOCKET_CONFIG --> RECV_MAP
SOCKET_CONFIG --> TARGET_MAP
SEND_MAP --> INIT_SERVER
RECV_MAP --> INIT_SERVER
TARGET_MAP --> CONNECT
SEND_MAP --> SEND
RECV_MAP --> RECEIVE

subgraph subGraph3 ["Network Operations"]
    INIT_SERVER
    CONNECT
    SEND
    RECEIVE
end

subgraph subGraph2 ["Party3PC Communication Maps"]
    SEND_MAP
    RECV_MAP
    TARGET_MAP
end

subgraph subGraph1 ["Communication Layer"]
    COMM_SELECT
    NCOMM
    MCOMM
    COMM_SELECT --> NCOMM
    COMM_SELECT --> MCOMM
end

subgraph subGraph0 ["Party Configuration"]
    CONFIG
    SOCKET_NUM
    SOCKET_CONFIG
end
```

Sources: [NssMPC/secure_model/mpc_party/party.py L19-L22](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L19-L22)

 [NssMPC/secure_model/mpc_party/party.py L129-L131](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L129-L131)

 [NssMPC/secure_model/mpc_party/party.py L150-L162](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L150-L162)

## Parameter Management System

The party management system coordinates the distribution and access of auxiliary parameters required for MPC protocols. This includes Beaver triples, FSS keys, MAC keys, and other cryptographic material.

### Provider Architecture

```mermaid
flowchart TD

PROVIDERS["providers<br>{param_tag: provider}"]
PROVIDER_THREADS["provider_threads<br>{param_tag: BufferThread}"]
APPEND["append_provider(provider)"]
GET_PARAM["get_param(param_tag, *args)"]
MATMUL["MatmulTriples"]
RSS_MATMUL["RssMatmulTriples"]
VSIGMA["VSigmaKey"]
OTHER["Other Parameter Types"]
BUFFER_THREAD["BufferThread"]
PIPE["Pipe(True)"]
LOCK["Lock()"]
DEBUG_CHECK["DEBUG_LEVEL == 0?"]
LOAD_AUX["load_aux_params()"]
PARAM_FILE["param_saved_name + '_' + party_id + '.pth'"]
SKIP_TYPES["Skip MatmulTriples,<br>VSigmaKey, RssMatmulTriples"]

BUFFER_THREAD --> PROVIDER_THREADS
PROVIDERS --> MATMUL
PROVIDERS --> RSS_MATMUL
PROVIDERS --> VSIGMA
PROVIDERS --> OTHER
PARAM_FILE --> OTHER

subgraph subGraph3 ["Parameter Loading"]
    LOAD_AUX
    PARAM_FILE
    SKIP_TYPES
    LOAD_AUX --> SKIP_TYPES
    LOAD_AUX --> PARAM_FILE
end

subgraph subGraph2 ["Buffer Management"]
    BUFFER_THREAD
    PIPE
    LOCK
    DEBUG_CHECK
    DEBUG_CHECK --> BUFFER_THREAD
    PIPE --> BUFFER_THREAD
    LOCK --> BUFFER_THREAD
end

subgraph subGraph1 ["Parameter Types"]
    MATMUL
    RSS_MATMUL
    VSIGMA
    OTHER
end

subgraph subGraph0 ["PartyBase Parameter System"]
    PROVIDERS
    PROVIDER_THREADS
    APPEND
    GET_PARAM
    APPEND --> PROVIDERS
    GET_PARAM --> PROVIDERS
end
```

Sources: [NssMPC/secure_model/mpc_party/party.py L67-L82](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L67-L82)

 [NssMPC/secure_model/mpc_party/party.py L44-L66](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L44-L66)

 [NssMPC/secure_model/mpc_party/party.py L84-L100](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L84-L100)

## Party Coordination and Lifecycle

The party system manages the complete lifecycle of MPC computations, from initial setup through parameter exchange to final computation coordination.

### 3-Party Coordination Flow

```mermaid
sequenceDiagram
  participant Party 0
  participant Party 1
  participant Party 2

  note over Party 0,Party 2: Initialization Phase
  Party 0->>Party 0: Load SOCKET_P0 config
  Party 1->>Party 1: Load SOCKET_P1 config
  Party 2->>Party 2: Load SOCKET_P2 config
  note over Party 0,Party 2: Communication Setup
  Party 0->>Party 0: set_communicator_address()
  Party 1->>Party 1: set_communicator_address()
  Party 2->>Party 2: set_communicator_address()
  Party 0->>Party 0: init_server()
  Party 1->>Party 1: init_server()
  Party 2->>Party 2: init_server()
  Party 0->>Party 1: connect_to_other()
  Party 0->>Party 2: connect_to_other()
  Party 1->>Party 2: connect_to_other()
  Party 1->>Party 0: connect_to_other()
  Party 2->>Party 0: connect_to_other()
  Party 2->>Party 1: connect_to_other()
  note over Party 0,Party 2: Verification Phase
  Party 0->>Party 0: check_all_parties_online()
  Party 1->>Party 1: check_all_parties_online()
  Party 2->>Party 2: check_all_parties_online()
  note over Party 0,Party 2: PRG Seed Exchange
  Party 0->>Party 2: send(prg_seed_0)
  Party 1->>Party 0: send(prg_seed_0)
  Party 2->>Party 1: send(prg_seed_0)
  Party 0->>Party 0: receive(prg_seed_1 from P1)
  Party 1->>Party 1: receive(prg_seed_1 from P2)
  Party 2->>Party 2: receive(prg_seed_1 from P0)
  note over Party 0,Party 2: Parameter Loading
  Party 0->>Party 0: load_aux_params()
  Party 1->>Party 1: load_aux_params()
  Party 2->>Party 2: load_aux_params()
  note over Party 0,Party 2: Thread Startup
  Party 0->>Party 0: Start provider_threads
  Party 1->>Party 1: Start provider_threads
  Party 2->>Party 2: Start provider_threads
```

Sources: [NssMPC/secure_model/mpc_party/party.py L133-L181](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L133-L181)

 [NssMPC/secure_model/mpc_party/party.py L200-L214](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L200-L214)

### Virtual Party Coordination

The `Party3PC` implementation uses virtual parties to enable pairwise operations within the 3-party context. Each `Party3PC` instance contains two `VirtualParty2PC` instances for communication with the next and previous parties in the ring.

```mermaid
flowchart TD

REAL_PARTY["Party3PC<br>party_id=1"]
VIRT_NEXT["virtual_party_with_next<br>VirtualParty2PC(1, real_party)"]
VIRT_PREV["virtual_party_with_previous<br>VirtualParty2PC(0, real_party)"]
PRG0["prg_0: MT19937_PRG"]
PRG1["prg_1: MT19937_PRG"]
VIRT_SEND["VirtualParty2PC.send(x)<br>real_party.send(other_id, x)"]
VIRT_RECV["VirtualParty2PC.receive()<br>real_party.receive(other_id)"]
OTHER_ID["other_id = (real_party.party_id - party_id - 1) % 3"]
PARTY0["Party 0<br>(party_id - 1) % 3"]
PARTY2["Party 2<br>(party_id + 1) % 3"]

VIRT_NEXT --> OTHER_ID
VIRT_PREV --> OTHER_ID
VIRT_PREV --> PARTY0
VIRT_NEXT --> PARTY2

subgraph subGraph2 ["Communication Targets"]
    PARTY0
    PARTY2
end

subgraph subGraph1 ["Virtual Party Operations"]
    VIRT_SEND
    VIRT_RECV
    OTHER_ID
    OTHER_ID --> VIRT_SEND
    OTHER_ID --> VIRT_RECV
end

subgraph subGraph0 ["Party3PC (party_id=1)"]
    REAL_PARTY
    VIRT_NEXT
    VIRT_PREV
    PRG0
    PRG1
    REAL_PARTY --> VIRT_NEXT
    REAL_PARTY --> VIRT_PREV
    REAL_PARTY --> PRG0
    REAL_PARTY --> PRG1
end
```

Sources: [NssMPC/secure_model/mpc_party/party.py L124-L125](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L124-L125)

 [NssMPC/secure_model/mpc_party/party.py L294-L296](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L294-L296)

 [NssMPC/secure_model/mpc_party/party.py L317-L329](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L317-L329)

 [NssMPC/secure_model/mpc_party/party.py L331-L346](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L331-L346)

## Integration with Secret Sharing

The party management system provides seamless integration with secret sharing schemes by automatically setting party references on received secret sharing objects and managing the communication required for distributed protocols.

| Secret Sharing Scheme | Party Type | Communication Pattern |
| --- | --- | --- |
| Arithmetic Secret Sharing (ASS) | 2-party | Direct peer-to-peer |
| Replicated Secret Sharing (RSS) | 3-party | Ring topology with virtual parties |
| Function Secret Sharing (FSS) | Variable | Depends on function type |

The party system handles automatic party assignment when receiving secret sharing objects:

```mermaid
flowchart TD

RECV["receive(target_id)"]
CHECK["isinstance(ret, SS)?"]
SET_PARTY["ret.party = self"]
RETURN["return ret"]
ASS["ArithmeticSecretSharing"]
RSS["ReplicatedSecretSharing"]

ASS --> CHECK
RSS --> CHECK

subgraph subGraph1 ["Secret Sharing Types"]
    ASS
    RSS
end

subgraph subGraph0 ["Data Reception Flow"]
    RECV
    CHECK
    SET_PARTY
    RETURN
    RECV --> CHECK
    CHECK --> SET_PARTY
    CHECK --> RETURN
    SET_PARTY --> RETURN
end
```

Sources: [NssMPC/secure_model/mpc_party/party.py L255-L260](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L255-L260)

 [NssMPC/secure_model/mpc_party/party.py L341-L346](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L341-L346)