# Party Base Classes

> **Relevant source files**
> * [NssMPC/secure_model/mpc_party/party.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py)
> * [data/AlexNet/Alexnet_MNIST_train.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/data/AlexNet/Alexnet_MNIST_train.py)

This document covers the foundational party classes and communication infrastructure that enable secure multi-party computation in NssMPClib. The party system provides the core abstraction for participants in MPC protocols, handling communication, parameter management, and coordination between parties.

For specific party implementations and protocol details, see [Honest Majority Model](/XidianNSS/NssMPClib/5.2-honest-majority-model) and [Semi-Honest Client-Server Model](/XidianNSS/NssMPClib/5.3-semi-honest-client-server-model). For the parameter generation and management system used by parties, see [Parameter Management](/XidianNSS/NssMPClib/6.2-parameter-management).

## Party Base Architecture

The party system follows a hierarchical design with abstract base classes providing common functionality and concrete implementations for specific protocol types.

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
        +close()
    }
    class VirtualParty2PC {
        +PartyBase real_party
        +int other_id
        +send(x)
        +receive()
        +load_aux_params()
    }
    class Communicator {
        «interface»
        +send_to_address(address, data)
        +recv_from_address(address)
        +set_address(ip, port)
        +init_server()
        +connect_to_other(address)
        +close()
    }
    class NCommunicator {
        +send_to_address(address, data)
        +recv_from_address(address)
        +set_max_connections(num)
        +connected_num()
    }
    class MCommunicator {
        +send_to_address(address, data)
        +recv_from_address(address)
        +set_max_connections(num)
        +connected_num()
    }
    PartyBase <|-- Party3PC : "contains 2"
    PartyBase <|-- VirtualParty2PC : "delegates to"
    PartyBase --> Communicator
    Communicator <|.. NCommunicator
    Communicator <|.. MCommunicator
    Party3PC --> VirtualParty2PC
    VirtualParty2PC --> Party3PC
```

Sources: [NssMPC/secure_model/mpc_party/party.py L25-L347](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L25-L347)

## PartyBase Abstract Class

`PartyBase` serves as the foundation for all party implementations, providing common functionality for communication, parameter management, and provider coordination.

### Core Attributes

| Attribute | Type | Purpose |
| --- | --- | --- |
| `party_id` | `int` | Unique identifier for each party instance |
| `communicator` | `Communicator` | Handles network communication between parties |
| `providers` | `dict` | Maps parameter tags to their providers |
| `provider_threads` | `dict` | Maps parameter tags to their buffer threads |

### Parameter Management

The `PartyBase` class implements a provider-based parameter management system where different types of cryptographic parameters are handled by specialized providers:

```mermaid
flowchart TD

PartyBase["PartyBase"]
append_provider["append_provider(provider)"]
providers["providers[param_tag] = provider"]
BufferThread["BufferThread creation"]
get_param["get_param(param_tag, *args)"]
provider_lookup["providers[param_tag]"]
get_parameters["provider.get_parameters(*args)"]
load_aux_params["load_aux_params()"]
iterate_providers["Iterate through providers"]
special_check["Special parameter type?"]
skip["Skip loading"]
load_file["Load param file"]
set_party["Set param.party = self"]

PartyBase --> append_provider
append_provider --> providers
append_provider --> BufferThread
PartyBase --> get_param
get_param --> provider_lookup
provider_lookup --> get_parameters
PartyBase --> load_aux_params
load_aux_params --> iterate_providers
iterate_providers --> special_check
special_check --> skip
special_check --> load_file
load_file --> set_party
```

The system excludes certain parameter types from file loading: `MatmulTriples`, `VSigmaKey`, and `RssMatmulTriples` are handled specially, while other parameters are loaded from files with naming convention `{provider.saved_name}_{party_id}.pth`.

Sources: [NssMPC/secure_model/mpc_party/party.py L44-L100](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L44-L100)

## Communication Infrastructure

The party system abstracts network communication through the `Communicator` interface, with two implementations available based on configuration:

### Communicator Selection

```mermaid
flowchart TD

SOCKET_TYPE["SOCKET_TYPE config"]
NCommunicator["NCommunicator<br>(Normal communication)"]
MCommunicator["MCommunicator<br>(Multi-thread communication)"]
PartyBase["PartyBase"]

SOCKET_TYPE --> NCommunicator
SOCKET_TYPE --> MCommunicator
NCommunicator --> PartyBase
MCommunicator --> PartyBase
```

The communicator handles:

* **Address Management**: Setting local IP and port for listening
* **Connection Establishment**: Connecting to other parties
* **Data Transmission**: Sending and receiving serialized data
* **Connection Monitoring**: Tracking active connections

### Message Handling

When parties receive messages, the system automatically handles secret sharing objects by setting their `party` attribute to maintain proper context:

```markdown
# From party.py:255-260
if isinstance(ret, (ArithmeticSecretSharing, ReplicatedSecretSharing)):
    ret.party = self
```

Sources: [NssMPC/secure_model/mpc_party/party.py L19-L22](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L19-L22)

 [NssMPC/secure_model/mpc_party/party.py L255-L260](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L255-L260)

## Virtual Party System

The `VirtualParty2PC` class enables 3-party protocols to perform 2-party subprotocols by creating virtual parties that delegate communication to the real party.

### Virtual Party Architecture

```mermaid
flowchart TD

P0["Party3PC id=0"]
VP0_1["VirtualParty2PC id=1"]
VP0_2["VirtualParty2PC id=0"]
P1["Party3PC id=1"]
VP1_1["VirtualParty2PC id=1"]
VP1_2["VirtualParty2PC id=0"]
P2["Party3PC id=2"]
VP2_1["VirtualParty2PC id=1"]
VP2_2["VirtualParty2PC id=0"]

VP0_1 --> P1
VP0_2 --> P2
VP1_1 --> P2
VP1_2 --> P0
VP2_1 --> P0
VP2_2 --> P1

subgraph subGraph2 ["Party 2"]
    P2
    VP2_1
    VP2_2
    P2 --> VP2_1
    P2 --> VP2_2
end

subgraph subGraph1 ["Party 1"]
    P1
    VP1_1
    VP1_2
    P1 --> VP1_1
    P1 --> VP1_2
end

subgraph subGraph0 ["Party 0"]
    P0
    VP0_1
    VP0_2
    P0 --> VP0_1
    P0 --> VP0_2
end
```

### Virtual Party Delegation

Each `VirtualParty2PC` calculates its communication target using:

```markdown
# From party.py:296
self.other_id = (real_party.party_id - party_id - 1) % 3
```

This ensures proper routing of 2-party communications within the 3-party network topology.

### Parameter Loading for Virtual Parties

Virtual parties use a specialized parameter naming scheme to avoid conflicts:

```css
# From party.py:311-312
kid = (self.real_party.party_id + 1 + self.party_id) % 3
param_saved_name = f'{provider.saved_name}_{kid}_{self.party_id}.pth'
```

Special cases like `VOSKey` and `VSigmaKey` use `param_saved_name = None` to indicate they don't require file loading.

Sources: [NssMPC/secure_model/mpc_party/party.py L282-L347](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L282-L347)

## Party Lifecycle Management

The party system implements a structured lifecycle for initialization, communication setup, and resource cleanup:

### Initialization and Setup Flow

```mermaid
sequenceDiagram
  participant Application
  participant Party3PC
  participant Communicator
  participant Other Parties

  Application->>Party3PC: __init__(party_id)
  Party3PC->>Party3PC: Create virtual parties
  Party3PC->>Communicator: Initialize communicator
  Application->>Party3PC: online()
  Party3PC->>Party3PC: Load socket configuration
  Party3PC->>Party3PC: Set address mappings
  Party3PC->>Communicator: set_max_connections(2)
  Party3PC->>Communicator: init_server()
  Party3PC->>Communicator: connect_to_other() [×2]
  Party3PC->>Party3PC: check_all_parties_online()
  Party3PC->>Other Parties: Exchange PRG seeds
  Party3PC->>Party3PC: load_aux_params()
  Party3PC->>Party3PC: Start provider threads
```

### Address Mapping System

The `Party3PC` class maintains three types of address mappings for communication coordination:

| Mapping Type | Purpose |
| --- | --- |
| `sending_address_mapping` | Local addresses for outgoing connections |
| `receiving_address_mapping` | Local addresses for incoming connections |
| `target_address_mapping` | Remote addresses of other parties |

The mappings use modular arithmetic to establish ring topology:

* Next party: `(party_id + 1) % 3`
* Previous party: `(party_id - 1) % 3`

### Resource Cleanup

The `close()` method handles proper shutdown by closing network connections and signaling process status, though it uses `os.kill(os.getpid(), 0)` which only checks process existence rather than terminating it.

Sources: [NssMPC/secure_model/mpc_party/party.py L133-L182](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L133-L182)

 [NssMPC/secure_model/mpc_party/party.py L262-L279](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/secure_model/mpc_party/party.py#L262-L279)