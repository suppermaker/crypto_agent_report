# Runtime and Configuration

> **Relevant source files**
> * [NssMPC/common/random/prg.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/common/random/prg.py)
> * [NssMPC/config/configs.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/config/configs.py)
> * [NssMPC/config/runtime.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/config/runtime.py)
> * [NssMPC/crypto/aux_parameter/mac_keys/__init__.py](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/crypto/aux_parameter/mac_keys/__init__.py)

This document covers the runtime management and configuration systems that provide the foundational infrastructure for NssMPClib operations. This includes thread-safe party context management, global parameter configuration, MAC verification buffers, and module registration systems.

For information about specific party implementations, see [Party Management System](/XidianNSS/NssMPClib/5-party-management-system). For details about pseudo-random number generation, see [Pseudo-Random Number Generation](/XidianNSS/NssMPClib/2.4-pseudo-random-number-generation).

## Runtime Management System

The runtime management system provides thread-safe execution contexts for multi-party computation protocols through the `Runtime` class and supporting utilities.

### Party Runtime Context

The `Runtime` class manages per-thread party contexts using Python's thread-local storage mechanism:

```mermaid
flowchart TD

Runtime["Runtime Class"]
ThreadLocal["threading.local()"]
PartyStack["party_stack[]"]
CurrentParty["current_party"]
Call["call(party)"]
Enter["enter()"]
Exit["exit()"]
Property["party property"]
PartyRuntime["PartyRuntime"]

Property --> CurrentParty
PartyRuntime --> Runtime
Runtime --> Call
Runtime --> Enter
Runtime --> Exit
Runtime --> Property

subgraph subGraph2 ["Global Instance"]
    PartyRuntime
end

subgraph subGraph1 ["Context Management"]
    Call
    Enter
    Exit
    Property
    Call --> Enter
    Enter --> Exit
end

subgraph subGraph0 ["Thread-Safe Runtime"]
    Runtime
    ThreadLocal
    PartyStack
    CurrentParty
    Runtime --> ThreadLocal
    ThreadLocal --> PartyStack
    ThreadLocal --> CurrentParty
end
```

The runtime follows a context manager pattern where parties are set using `with runtime(party):` syntax. The system maintains a stack of party contexts per thread, enabling nested runtime contexts.

**Sources:** [NssMPC/config/runtime.py L8-L48](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/config/runtime.py#L8-L48)

### MAC Buffer System

The `MacBuffer` class provides integrity verification for secret shared values through message authentication codes:

```mermaid
flowchart TD

Add["add(x, mac, key)"]
Check["check()"]
Storage["Internal Storage"]
XList["x[]<br>ReplicatedSecretSharing"]
MacList["mac[]<br>MAC values"]
KeyList["key[]<br>Secret keys"]
Concat["ReplicatedSecretSharing.cat()"]
MacCheck["mac_check()"]
Reset["init()"]

Storage --> XList
Storage --> MacList
Storage --> KeyList
Check --> Concat

subgraph subGraph2 ["Verification Process"]
    Concat
    MacCheck
    Reset
    Concat --> MacCheck
    MacCheck --> Reset
end

subgraph subGraph1 ["Storage Components"]
    XList
    MacList
    KeyList
end

subgraph subGraph0 ["MacBuffer Operations"]
    Add
    Check
    Storage
    Add --> Storage
    Storage --> Check
end
```

The MAC buffer accumulates secret shared values and their corresponding MACs during computation, then performs batch verification to ensure integrity before clearing the buffer.

**Sources:** [NssMPC/config/runtime.py L50-L95](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/config/runtime.py#L50-L95)

### Module Registration System

The `Register` class provides a flexible mechanism for managing module registration and selective inclusion:

```mermaid
flowchart TD

ParameterRegistry["ParameterRegistry"]
Register["Register"]
MacBuffer["MAC_BUFFER"]
ModuleDict["module_dict{}"]
IgnoredSet["ignored_modules set()"]
Name["name string"]
RegisterFunc["register(target)"]
IgnoreDecorator["ignore() decorator"]
ModulesFunc["modules()"]

RegisterFunc --> ModuleDict
IgnoreDecorator --> IgnoredSet
ModulesFunc --> ModuleDict
ModulesFunc --> IgnoredSet

subgraph subGraph1 ["Registration Operations"]
    RegisterFunc
    IgnoreDecorator
    ModulesFunc
end

subgraph subGraph0 ["Register Class"]
    ModuleDict
    IgnoredSet
    Name
end

subgraph subGraph2 ["Global Instances"]
    ParameterRegistry
    Register
    MacBuffer
    ParameterRegistry --> Register
end
```

The registration system allows dynamic module management with the ability to ignore specific modules while maintaining a clean interface for accessing active modules.

**Sources:** [NssMPC/config/runtime.py L97-L158](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/config/runtime.py#L97-L158)

## Configuration System

The configuration system manages global parameters and settings loaded from JSON configuration files and environment variables.

### Global Configuration Parameters

The system loads configuration from a centralized JSON file and provides typed access to key parameters:

| Parameter | Type | Description | Source |
| --- | --- | --- | --- |
| `BIT_LEN` | int | Ring bit length (32/64) | config.json |
| `LAMBDA` | int | Security parameter | config.json |
| `GE_TYPE` | str | Comparison protocol type | config.json |
| `PRG_TYPE` | str | Pseudo-random generator type | config.json |
| `DEVICE` | str | Computation device | Environment/config.json |
| `DEBUG_LEVEL` | int | Debug verbosity (0-2) | config.json |
| `DTYPE` | str | Data type preference | config.json |
| `SCALE_BIT` | int | Fixed-point scaling bits | config.json |

**Sources:** [NssMPC/config/configs.py L19-L42](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/config/configs.py#L19-L42)

### Socket Configuration Management

The system provides structured socket configuration for multi-party protocols:

```mermaid
flowchart TD

P0["Party 0"]
P1["Party 1"]
P2["Party 2"]
ConfigClass["Config Class"]
SocketP0["SOCKET_P0"]
SocketP1["SOCKET_P1"]
SocketP2["SOCKET_P2"]
AddressNext["ADDRESS_NEXT"]
PortNext["PORT_NEXT"]
AddressPrev["ADDRESS_PREVIOUS"]
PortPrev["PORT_PREVIOUS"]

SocketP0 --> AddressNext
SocketP0 --> PortNext
SocketP0 --> AddressPrev
SocketP0 --> PortPrev

subgraph subGraph2 ["Address Resolution"]
    AddressNext
    PortNext
    AddressPrev
    PortPrev
end

subgraph subGraph0 ["Socket Configuration Structure"]
    ConfigClass
    SocketP0
    SocketP1
    SocketP2
    ConfigClass --> SocketP0
    ConfigClass --> SocketP1
    ConfigClass --> SocketP2
end

subgraph subGraph1 ["Connection Mapping"]
    P0
    P1
    P2
    P0 --> P1
    P1 --> P2
    P2 --> P0
end
```

Each party configuration includes bidirectional connection parameters with automatic address resolution for ring topology communication.

**Sources:** [NssMPC/config/configs.py L67-L114](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/config/configs.py#L67-L114)

### Data Type and Scaling Configuration

The configuration system provides comprehensive data type management with automatic scaling:

```mermaid
flowchart TD

BitLen["BIT_LEN"]
DataType["data_type"]
DtypeConfig["DTYPE"]
ScaleBit["SCALE_BIT"]
FloatScale["float_scale = 2^SCALE_BIT"]
IntScale["int_scale = 1"]
Scale["SCALE"]
DtypeMapping["DTYPE_MAPPING{}"]
DtypeScaleMapping["DTYPE_SCALE_MAPPING{}"]

DtypeConfig --> Scale
DataType --> DtypeMapping
Scale --> DtypeMapping
Scale --> DtypeScaleMapping

subgraph subGraph2 ["Type Mappings"]
    DtypeMapping
    DtypeScaleMapping
end

subgraph subGraph1 ["Scaling System"]
    ScaleBit
    FloatScale
    IntScale
    Scale
    ScaleBit --> FloatScale
    IntScale --> Scale
    FloatScale --> Scale
end

subgraph subGraph0 ["Data Type Configuration"]
    BitLen
    DataType
    DtypeConfig
    BitLen --> DataType
    DtypeConfig --> DataType
end
```

The system automatically configures PyTorch data types based on the configured bit length and provides consistent scaling factors for fixed-point arithmetic operations.

**Sources:** [NssMPC/config/configs.py L36-L55](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/config/configs.py#L36-L55)

## Global Runtime State

The configuration system maintains several global state objects that coordinate system-wide operations:

### Runtime Instances

| Global Object | Type | Purpose |
| --- | --- | --- |
| `PartyRuntime` | Runtime | Thread-safe party context manager |
| `MAC_BUFFER` | MacBuffer | Global MAC verification buffer |
| `ParameterRegistry` | Register | Module registration system |

### Configuration Constants

The system derives several computed constants from the base configuration:

```mermaid
flowchart TD

BitLen["BIT_LEN"]
ScaleBit["SCALE_BIT"]
BasePath["base_path"]
RingMax["RING_MAX = 2^BIT_LEN"]
HalfRing["HALF_RING = 2^(BIT_LEN-1)"]
FloatScale["float_scale = 2^SCALE_BIT"]
ParamPath["param_path"]
NnPath["NN_path"]
DataPath["data/"]
AuxParams["aux_parameters/"]
NeuralNets["NN/"]

BitLen --> RingMax
BitLen --> HalfRing
ScaleBit --> FloatScale
BasePath --> ParamPath
BasePath --> NnPath
ParamPath --> DataPath
NnPath --> NeuralNets

subgraph subGraph2 ["Path Structure"]
    DataPath
    AuxParams
    NeuralNets
    DataPath --> AuxParams
end

subgraph subGraph1 ["Derived Constants"]
    RingMax
    HalfRing
    FloatScale
    ParamPath
    NnPath
end

subgraph subGraph0 ["Base Configuration"]
    BitLen
    ScaleBit
    BasePath
end
```

These constants provide consistent system-wide access to ring arithmetic bounds, file system paths, and scaling factors.

**Sources:** [NssMPC/config/configs.py L28-L42](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/config/configs.py#L28-L42)

## Thread Safety and Context Management

The runtime system ensures thread-safe operation across concurrent MPC protocols through careful state isolation:

### Thread-Local Storage Architecture

```mermaid
sequenceDiagram
  participant Application Thread
  participant PartyRuntime
  participant threading.local()
  participant party_stack

  Application Thread->>PartyRuntime: with runtime(party1):
  PartyRuntime->>threading.local(): get _thread_local
  threading.local()->>party_stack: push current_party
  threading.local()->>threading.local(): set current_party = party1
  PartyRuntime->>Application Thread: enter context
  Application Thread->>PartyRuntime: with runtime(party2):
  PartyRuntime->>threading.local(): get _thread_local
  threading.local()->>party_stack: push party1
  threading.local()->>threading.local(): set current_party = party2
  PartyRuntime->>Application Thread: enter nested context
  Application Thread->>PartyRuntime: exit nested context
  PartyRuntime->>threading.local(): get _thread_local
  threading.local()->>party_stack: pop() -> party1
  threading.local()->>threading.local(): set current_party = party1
  Application Thread->>PartyRuntime: exit context
  PartyRuntime->>threading.local(): get _thread_local
  threading.local()->>party_stack: pop() -> None
  threading.local()->>threading.local(): del current_party
```

This architecture enables multiple threads to maintain independent party contexts while supporting nested runtime contexts within each thread.

**Sources:** [NssMPC/config/runtime.py L13-L44](https://github.com/XidianNSS/NssMPClib/blob/b934f1d3/NssMPC/config/runtime.py#L13-L44)