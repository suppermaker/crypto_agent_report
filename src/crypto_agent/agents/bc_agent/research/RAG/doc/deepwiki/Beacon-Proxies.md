# Beacon Proxies

> **Relevant source files**
> * [contracts/mocks/proxy/UUPSUpgradeableMock.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/proxy/UUPSUpgradeableMock.sol)
> * [contracts/proxy/ERC1967/ERC1967Proxy.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Proxy.sol)
> * [contracts/proxy/ERC1967/ERC1967Utils.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Utils.sol)
> * [contracts/proxy/README.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc)
> * [contracts/proxy/beacon/BeaconProxy.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/beacon/BeaconProxy.sol)
> * [contracts/proxy/transparent/ProxyAdmin.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/transparent/ProxyAdmin.sol)
> * [contracts/proxy/transparent/TransparentUpgradeableProxy.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/transparent/TransparentUpgradeableProxy.sol)
> * [contracts/proxy/utils/UUPSUpgradeable.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/UUPSUpgradeable.sol)
> * [docs/modules/ROOT/pages/upgradeable.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/upgradeable.adoc)

## Overview

Beacon Proxies are a specialized type of proxy pattern in the OpenZeppelin Contracts library that allows for simultaneous upgrades of multiple proxy instances by changing a single central implementation reference. This pattern is particularly useful when you need to deploy many instances of the same contract that should always share the same implementation.

For information about other proxy patterns like Transparent Proxies or UUPS Proxies, see [Transparent Proxies](/OpenZeppelin/openzeppelin-contracts/5.1-transparent-proxies) and [UUPS Proxies](/OpenZeppelin/openzeppelin-contracts/5.2-uups-proxies).

Sources: [contracts/proxy/README.adoc L24-L29](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc#L24-L29)

## Architecture

Beacon Proxies operate on a different principle compared to other proxy patterns. Instead of storing the implementation address directly in the proxy contract's storage (as in ERC-1967 proxies), Beacon Proxies delegate this responsibility to a separate contract called a "beacon". This beacon contract acts as a central registry that stores the current implementation address and provides it to all proxy instances pointing to it.

### Beacon Proxy Pattern Diagram

```mermaid
flowchart TD

User["User"]
BP1["BeaconProxy 1"]
BP2["BeaconProxy 2"]
BP3["BeaconProxy 3"]
UB["UpgradeableBeacon"]
Impl["Implementation Contract"]
Admin["Admin"]
NewImpl["New Implementation"]

User --> BP1
User --> BP2
User --> BP3
Admin --> UB
UB --> NewImpl

subgraph subGraph1 ["Proxy System"]
    BP1
    BP2
    BP3
    UB
    Impl
    BP1 --> UB
    BP2 --> UB
    BP3 --> UB
    UB --> BP1
    UB --> BP2
    UB --> BP3
    BP1 --> Impl
    BP2 --> Impl
    BP3 --> Impl
end

subgraph subGraph0 ["Client Interaction"]
    User
end
```

Sources: [contracts/proxy/README.adoc L24-L29](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc#L24-L29)

 [contracts/proxy/beacon/BeaconProxy.sol L11-L22](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/beacon/BeaconProxy.sol#L11-L22)

## Key Components

The Beacon Proxy pattern consists of three main components:

1. **BeaconProxy**: The actual proxy contract that users interact with
2. **UpgradeableBeacon**: A central registry that holds the implementation address
3. **IBeacon**: An interface that defines how proxies retrieve the implementation from the beacon

### Component Relationship Diagram

```mermaid
classDiagram
    class Proxy {
        «abstract»
        +_fallback()
        +_delegate(address)
        #_implementation() : abstract
    }
    class IBeacon {
        «interface»
        +implementation() returns(address)
    }
    class BeaconProxy {
        -address _beacon immutable
        +constructor(address beacon, bytes data)
        #_implementation() returns(address)
        #_getBeacon() returns(address)
    }
    class UpgradeableBeacon {
        +constructor(address implementation)
        +implementation() returns(address)
        +upgradeTo(address newImplementation)
    }
    class ERC1967Utils {
        +BEACON_SLOT bytes32
        +getBeacon() returns(address)
        +upgradeBeaconToAndCall(address, bytes)
    }
    Proxy <|-- BeaconProxy : uses
    IBeacon <|.. UpgradeableBeacon : uses during construction
    BeaconProxy ..> IBeacon : uses
    BeaconProxy ..> ERC1967Utils
    UpgradeableBeacon ..> ERC1967Utils
```

Sources: [contracts/proxy/beacon/BeaconProxy.sol L23-L56](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/beacon/BeaconProxy.sol#L23-L56)

 [contracts/proxy/ERC1967/ERC1967Utils.sol L116-L166](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Utils.sol#L116-L166)

## Implementation Details

### BeaconProxy Contract

The `BeaconProxy` contract follows these principles:

1. Stores the beacon address in an immutable variable to save gas on SLOAD operations during delegation
2. Also stores the beacon address in ERC-1967's beacon storage slot for compatibility
3. Retrieves the current implementation address from the beacon when needed
4. Cannot change its beacon once deployed, ensuring security but requiring a new proxy to be deployed if beacon changes are needed

Key points from the implementation:

* The beacon address is set during construction and cannot be changed
* The `_implementation()` function retrieves the implementation address from the beacon using `IBeacon(_getBeacon()).implementation()`
* The constructor calls `ERC1967Utils.upgradeBeaconToAndCall()` to set the initial beacon and perform any initialization

Sources: [contracts/proxy/beacon/BeaconProxy.sol L23-L56](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/beacon/BeaconProxy.sol#L23-L56)

### Storage Management

Beacon Proxies manage their storage locations following the ERC-1967 standard to avoid storage collisions with implementation contracts:

| Storage Slot | Purpose | Calculated As |
| --- | --- | --- |
| `BEACON_SLOT` | Stores the beacon address | `keccak256("eip1967.proxy.beacon") - 1` |

However, since the beacon address is stored as an immutable variable in BeaconProxy, the actual storage slot is primarily used for compatibility and external queries.

Sources: [contracts/proxy/ERC1967/ERC1967Utils.sol L116-L128](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Utils.sol#L116-L128)

### Operation Workflow

1. **Deployment**: When a BeaconProxy is deployed, it is initialized with a beacon address and optional initialization data
2. **Delegation**: When a function call is made to the proxy: * The proxy retrieves the current implementation address from the beacon * The proxy forwards the call to the implementation using `delegatecall`
3. **Upgrading**: When an upgrade is needed: * The upgrade operation is sent to the beacon (not to individual proxies) * The beacon updates its implementation address * All proxies automatically use the new implementation on their next call

Sources: [contracts/proxy/beacon/BeaconProxy.sol L39-L49](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/beacon/BeaconProxy.sol#L39-L49)

 [contracts/proxy/README.adoc L29](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc#L29-L29)

## Advantages and Use Cases

Beacon Proxies offer several advantages that make them suitable for specific use cases:

1. **Efficient Mass Upgrades**: All proxies pointing to the same beacon are upgraded simultaneously with a single transaction
2. **Gas Efficiency**: Using an immutable variable for the beacon address reduces gas costs for each call
3. **Simplified Management**: Managing upgrades through a single beacon contract simplifies the upgrade process

Common use cases:

* Deploying multiple instances of the same contract class (e.g., token vaults, staking contracts)
* Systems where all instances of a contract should always use the same implementation
* Applications where gas efficiency and simplicity of upgrades are priorities

Sources: [contracts/proxy/README.adoc L24-L29](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc#L24-L29)

## Limitations

Despite their advantages, Beacon Proxies have some limitations to consider:

1. **Immutable Beacon**: The beacon address cannot be changed after deployment, requiring a new proxy to be deployed if the beacon needs to change
2. **All-or-Nothing Upgrades**: All proxies pointing to the same beacon are upgraded together, with no option for individual upgrades
3. **Trust Assumptions**: As noted in the code comments, you must either control the beacon or trust it not to upgrade maliciously

Sources: [contracts/proxy/beacon/BeaconProxy.sol L17-L19](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/beacon/BeaconProxy.sol#L17-L19)

## Comparison with Other Proxy Patterns

| Feature | Beacon Proxy | Transparent Proxy | UUPS Proxy |
| --- | --- | --- | --- |
| **Implementation Storage** | In a separate beacon contract | In the proxy's storage | In the proxy's storage |
| **Upgrade Mechanism** | Via the beacon contract | Via the proxy admin | Via the implementation contract |
| **Mass Upgrade Support** | Yes, all proxies at once | No, one at a time | No, one at a time |
| **Admin/Upgrade Logic Location** | In the beacon contract | In the proxy contract | In the implementation contract |
| **Gas Cost per Call** | Lower (immutable beacon) | Higher (admin checks) | Lower (no admin checks) |

Sources: [contracts/proxy/README.adoc L17-L29](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc#L17-L29)

 [contracts/proxy/README.adoc L35-L51](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc#L35-L51)

## Usage Examples

### Basic Setup

To set up a beacon proxy system:

1. Deploy an implementation contract
2. Deploy an UpgradeableBeacon pointing to the implementation
3. Deploy BeaconProxy instances that point to the beacon
4. When upgrading, only update the UpgradeableBeacon

### Upgrading Process

When an upgrade is needed:

1. Deploy the new implementation contract
2. Call `upgradeTo(address newImplementation)` on the UpgradeableBeacon
3. All proxies pointing to this beacon will now use the new implementation

Sources: [contracts/proxy/beacon/BeaconProxy.sol L39-L42](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/beacon/BeaconProxy.sol#L39-L42)

## Security Considerations

When using Beacon Proxies, consider these security implications:

1. **Beacon Control**: The entity controlling the beacon has authority to change the implementation for all proxies
2. **Implementation Verification**: The beacon verifies that the implementation is a contract (has code), but does not check its functionality
3. **Storage Consistency**: Implementation upgrades must maintain storage compatibility to avoid data corruption
4. **Immutability Trade-offs**: The immutable beacon design provides gas efficiency but limits flexibility

Sources: [contracts/proxy/beacon/BeaconProxy.sol L17-L19](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/beacon/BeaconProxy.sol#L17-L19)

 [contracts/proxy/ERC1967/ERC1967Utils.sol L133-L143](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Utils.sol#L133-L143)

## Conclusion

Beacon Proxies provide an efficient solution for managing multiple upgradeable contract instances that should share the same implementation. By centralizing the upgrade mechanism in a beacon contract, they simplify management and reduce gas costs for mass upgrades. While they have limitations, they fill an important niche in the proxy pattern ecosystem alongside Transparent and UUPS proxies.

When deciding whether to use Beacon Proxies, consider whether your use case requires simultaneous upgrades of multiple contract instances and whether the trade-offs in flexibility are acceptable for your application's requirements.