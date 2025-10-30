# Proxy Patterns

> **Relevant source files**
> * [contracts/finance/README.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/finance/README.adoc)
> * [contracts/mocks/InitializableMock.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/InitializableMock.sol)
> * [contracts/mocks/MultipleInheritanceInitializableMocks.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/MultipleInheritanceInitializableMocks.sol)
> * [contracts/mocks/RegressionImplementation.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/RegressionImplementation.sol)
> * [contracts/mocks/SingleInheritanceInitializableMocks.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/SingleInheritanceInitializableMocks.sol)
> * [contracts/mocks/proxy/UUPSUpgradeableMock.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/mocks/proxy/UUPSUpgradeableMock.sol)
> * [contracts/proxy/ERC1967/ERC1967Proxy.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Proxy.sol)
> * [contracts/proxy/ERC1967/ERC1967Utils.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Utils.sol)
> * [contracts/proxy/README.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc)
> * [contracts/proxy/beacon/BeaconProxy.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/beacon/BeaconProxy.sol)
> * [contracts/proxy/transparent/ProxyAdmin.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/transparent/ProxyAdmin.sol)
> * [contracts/proxy/transparent/TransparentUpgradeableProxy.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/transparent/TransparentUpgradeableProxy.sol)
> * [contracts/proxy/utils/Initializable.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/Initializable.sol)
> * [contracts/proxy/utils/UUPSUpgradeable.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/UUPSUpgradeable.sol)
> * [docs/modules/ROOT/pages/upgradeable.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/docs/modules/ROOT/pages/upgradeable.adoc)
> * [test/proxy/utils/Initializable.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/proxy/utils/Initializable.test.js)

This page documents the proxy patterns implemented in the OpenZeppelin Contracts library. Proxy patterns enable smart contract upgradeability by separating storage concerns from logic implementation, allowing contracts to be replaced without losing state.

For information about how to use these patterns with the OpenZeppelin Upgrades Plugins, see [Installation and Usage](/OpenZeppelin/openzeppelin-contracts/1.1-installation-and-usage).

## Introduction to Proxy Patterns

Proxy patterns enable upgradeability in smart contracts by separating the contract's storage from its logic. This separation is achieved using the concept of **delegatecall**, where the proxy contract forwards calls to an implementation contract while maintaining its own storage context.

```mermaid
flowchart TD

User1["User"]
Proxy1["Proxy"]
Implementation1["Implementation"]
User["User"]
Proxy["Proxy Contract<br>(Stores State)"]
Implementation["Implementation Contract<br>(Contains Logic)"]

User --> Proxy
Proxy --> Implementation

subgraph subGraph0 ["User Interaction"]
    User1
    Proxy1
    Implementation1
    User1 --> Proxy1
    Proxy1 --> Implementation1
    Implementation1 --> Proxy1
end
```

Sources: [contracts/proxy/README.adoc L1-L10](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc#L1-L10)

 [contracts/proxy/ERC1967/ERC1967Proxy.sol L1-L40](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Proxy.sol#L1-L40)

OpenZeppelin provides multiple proxy pattern implementations, each with different characteristics suited to specific use cases:

```mermaid
classDiagram
    note for UUPSUpgradeable "Implementation contract mixin"
    note for Initializable "Used by implementation contracts"
    class Proxy {
        «abstract»
        #_delegate(implementation)
        #_implementation()
        #_fallback()
        +fallback()
        +receive()
    }
    class ERC1967Proxy {
        +constructor(implementation, data)
        #_implementation()
    }
    class TransparentUpgradeableProxy {
        +constructor(implementation, admin, data)
        #_fallback()
    }
    class BeaconProxy {
        +constructor(beacon, data)
        #_implementation()
    }
    class UUPSUpgradeable {
        +upgradeToAndCall(newImplementation, data)
        #_authorizeUpgrade(newImplementation)
    }
    class Initializable {
        +initializer()
        +reinitializer(version)
        +onlyInitializing()
    }
    Proxy <|-- ERC1967Proxy
    ERC1967Proxy <|-- TransparentUpgradeableProxy
    Proxy <|-- BeaconProxy
```

Sources: [contracts/proxy/README.adoc L9-L34](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc#L9-L34)

## Core Components

### ERC-1967 Storage Pattern

Proxies need to store the implementation address in a way that avoids storage collisions with the implementation contract. OpenZeppelin proxies use the [ERC-1967](https://eips.ethereum.org/EIPS/eip-1967) standard to define specific storage slots for proxy-related data.

```mermaid
flowchart TD

Implementation["IMPLEMENTATION_SLOT<br>0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc"]
Admin["ADMIN_SLOT<br>0xb53127684a568b3173ae13b9f8a6016e243e63b6e8ee1178d6a717850b5d6103"]
Beacon["BEACON_SLOT<br>0xa3f0ad74e5423aebfd80d3ef4346578335a9a72aeaee59ff6cb3582b35133d50"]

subgraph subGraph0 ["ERC1967Utils Storage Slots"]
    Implementation
    Admin
    Beacon
end
```

Sources: [contracts/proxy/ERC1967/ERC1967Utils.sol L15-L22](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Utils.sol#L15-L22)

 [contracts/proxy/ERC1967/ERC1967Utils.sol L82-L83](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Utils.sol#L82-L83)

 [contracts/proxy/ERC1967/ERC1967Utils.sol L120-L121](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Utils.sol#L120-L121)

The `ERC1967Utils` library provides functionality to read and write to these storage slots:

* `getImplementation()`: Gets the current implementation address
* `upgradeToAndCall()`: Updates the implementation and optionally calls an initializer
* `getAdmin()`: Gets the admin address
* `changeAdmin()`: Changes the admin address
* `getBeacon()`: Gets the beacon address
* `upgradeBeaconToAndCall()`: Updates the beacon and optionally calls an initializer

Sources: [contracts/proxy/ERC1967/ERC1967Utils.sol L46-L176](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Utils.sol#L46-L176)

## Upgradeability Patterns

OpenZeppelin provides three main upgradeability patterns:

```mermaid
flowchart TD

Transparent["Transparent Proxy Pattern"]
UUPS["UUPS Pattern"]
Beacon["Beacon Pattern"]
ProxyAdmin["ProxyAdmin"]
UUPSImplementation["Implementation Contract"]
UpgradeableBeacon["UpgradeableBeacon"]

Transparent --> ProxyAdmin
UUPS --> UUPSImplementation
Beacon --> UpgradeableBeacon

subgraph subGraph0 ["Proxy Patterns"]
    Transparent
    UUPS
    Beacon
end
```

Sources: [contracts/proxy/README.adoc L16-L34](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc#L16-L34)

### Transparent Proxy Pattern

The Transparent Proxy Pattern resolves the "selector clashing" problem by separating admin functionality from user functionality:

1. If a user calls the proxy, the call is always forwarded to the implementation
2. If the admin calls the proxy, it can access admin functions but cannot call implementation functions

```mermaid
sequenceDiagram
  participant User
  participant Admin
  participant TransparentUpgradeableProxy
  participant Implementation

  User->>TransparentUpgradeableProxy: call someFunction()
  note over TransparentUpgradeableProxy: msg.sender != admin
  TransparentUpgradeableProxy->>Implementation: delegatecall(someFunction())
  Implementation-->>TransparentUpgradeableProxy: return result
  TransparentUpgradeableProxy-->>User: return result
  Admin->>TransparentUpgradeableProxy: call upgradeToAndCall()
  note over TransparentUpgradeableProxy: msg.sender == admin
  TransparentUpgradeableProxy->>TransparentUpgradeableProxy: Handle upgrade
  TransparentUpgradeableProxy-->>Admin: return success
  Admin->>TransparentUpgradeableProxy: call someFunction()
  note over TransparentUpgradeableProxy: msg.sender == admin
  TransparentUpgradeableProxy-->>Admin: revert ProxyDeniedAdminAccess
```

Sources: [contracts/proxy/transparent/TransparentUpgradeableProxy.sol L22-L56](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/transparent/TransparentUpgradeableProxy.sol#L22-L56)

 [contracts/proxy/transparent/TransparentUpgradeableProxy.sol L95-L105](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/transparent/TransparentUpgradeableProxy.sol#L95-L105)

The `TransparentUpgradeableProxy` works with a `ProxyAdmin` contract that serves as the administrative interface. It has an immutable admin address set during construction, improving security and gas efficiency.

Sources: [contracts/proxy/transparent/ProxyAdmin.sol L9-L45](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/transparent/ProxyAdmin.sol#L9-L45)

 [contracts/proxy/transparent/TransparentUpgradeableProxy.sol L63-L90](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/transparent/TransparentUpgradeableProxy.sol#L63-L90)

### UUPS Pattern (Universal Upgradeable Proxy Standard)

In the UUPS pattern, the upgrade functionality is implemented in the implementation contract itself rather than the proxy:

```mermaid
sequenceDiagram
  participant User
  participant ERC1967Proxy
  participant UUPSUpgradeable Implementation
  participant NewImplementation

  User->>UUPSUpgradeable Implementation: upgradeToAndCall(newImplementation, data)
  note over UUPSUpgradeable Implementation: Executes via delegatecall
  UUPSUpgradeable Implementation->>UUPSUpgradeable Implementation: _authorizeUpgrade(newImplementation)
  note over UUPSUpgradeable Implementation: Implementation-specific
  UUPSUpgradeable Implementation->>UUPSUpgradeable Implementation: _upgradeToAndCallUUPS(newImplementation, data)
  UUPSUpgradeable Implementation->>NewImplementation: Check proxiableUUID()
  note over UUPSUpgradeable Implementation: Ensures new implementation
  UUPSUpgradeable Implementation->>ERC1967Proxy: Update implementation slot
```

Sources: [contracts/proxy/utils/UUPSUpgradeable.sol L9-L18](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/UUPSUpgradeable.sol#L9-L18)

 [contracts/proxy/utils/UUPSUpgradeable.sol L86-L89](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/UUPSUpgradeable.sol#L86-L89)

 [contracts/proxy/utils/UUPSUpgradeable.sol L135-L145](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/UUPSUpgradeable.sol#L135-L145)

To implement a UUPS upgradeable contract, you:

1. Inherit from `UUPSUpgradeable`
2. Override the `_authorizeUpgrade` function with your access control mechanism

The UUPS pattern includes a security mechanism that prevents upgrading to a non-UUPS compliant implementation, which would permanently lock the contract.

Sources: [contracts/proxy/utils/UUPSUpgradeable.sol L124-L125](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/UUPSUpgradeable.sol#L124-L125)

 [contracts/proxy/README.adoc L46-L51](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc#L46-L51)

### Comparison: Transparent vs. UUPS

| Feature | Transparent Proxy | UUPS Proxy |
| --- | --- | --- |
| Upgrade logic location | In the proxy contract | In the implementation contract |
| Deployment cost | Higher (includes admin logic) | Lower (minimal proxy) |
| Security | Admin/user functions separation | Must implement authorization in `_authorizeUpgrade` |
| Flexibility | Cannot remove upgrade capability | Can potentially disable upgrades |
| Implementation | `TransparentUpgradeableProxy` + `ProxyAdmin` | `ERC1967Proxy` + `UUPSUpgradeable` implementation |

Sources: [contracts/proxy/README.adoc L35-L51](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc#L35-L51)

## Beacon Proxy Pattern

The Beacon Proxy Pattern enables upgrading multiple proxy instances in a single transaction by changing a central beacon contract:

```mermaid
flowchart TD

Admin["Admin"]
Beacon["UpgradeableBeacon"]
Implementation["Implementation"]
BeaconProxy1["BeaconProxy"]
BeaconProxy2["BeaconProxy"]
BeaconProxy3["BeaconProxy"]
User1["User"]
User2["User"]
User3["User"]

Admin --> Beacon
Beacon --> Implementation
BeaconProxy1 --> Beacon
BeaconProxy2 --> Beacon
BeaconProxy3 --> Beacon
User1 --> BeaconProxy1
User2 --> BeaconProxy2
User3 --> BeaconProxy3
```

Sources: [contracts/proxy/beacon/BeaconProxy.sol L11-L22](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/beacon/BeaconProxy.sol#L11-L22)

 [contracts/proxy/README.adoc L24-L30](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc#L24-L30)

In this pattern:

1. A central `UpgradeableBeacon` contract stores the implementation address
2. Multiple `BeaconProxy` instances point to this beacon
3. When the implementation in the beacon is updated, all proxies automatically use the new implementation

This is particularly useful for systems that need to deploy many proxy instances of the same contract, such as in factory patterns.

Sources: [contracts/proxy/beacon/BeaconProxy.sol L23-L57](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/beacon/BeaconProxy.sol#L23-L57)

## Clones (Minimal Proxies)

For cases where upgradeability is not needed but efficient deployment of many identical contracts is required, OpenZeppelin provides the `Clones` library:

```mermaid
flowchart TD

Factory["Factory Contract"]
MiniProxy1["Minimal Proxy 1"]
MiniProxy2["Minimal Proxy 2"]
MiniProxy3["Minimal Proxy 3"]
Implementation["Implementation Contract"]

Factory --> MiniProxy1
Factory --> MiniProxy2
Factory --> MiniProxy3
MiniProxy1 --> Implementation
MiniProxy2 --> Implementation
MiniProxy3 --> Implementation
```

Sources: [contracts/proxy/README.adoc L31-L33](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc#L31-L33)

Clones implement [EIP-1167](https://eips.ethereum.org/EIPS/eip-1167) minimal proxies, which provide an extremely gas-efficient way to deploy many instances of the same contract. Unlike the other proxy patterns, clones are not upgradeable.

## Initialization in Proxied Contracts

Since proxied contracts cannot use constructors (as the constructor is only run when the implementation is deployed, not when the proxy is set up), they use initializer functions instead:

```mermaid
sequenceDiagram
  participant ProxyFactory
  participant Proxy
  participant Implementation

  ProxyFactory->>Proxy: deploy(implementation, initData)
  Proxy->>Implementation: delegatecall(initData)
  note over Implementation: Run initialization logic
  Implementation->>Implementation: Set initialization flag
```

Sources: [contracts/proxy/utils/Initializable.sol L6-L55](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/Initializable.sol#L6-L55)

The `Initializable` contract provides modifiers to ensure initializers are only called once:

* `initializer`: Ensures a function can only be called once, during initialization
* `reinitializer(version)`: Allows controlled reinitialization for upgrades
* `onlyInitializing`: Restricts functions to only be callable during initialization

```

```

Sources: [contracts/proxy/utils/Initializable.sol L104-L132](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/Initializable.sol#L104-L132)

 [contracts/proxy/utils/Initializable.sol L152-L164](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/Initializable.sol#L152-L164)

 [contracts/proxy/utils/Initializable.sol L170-L173](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/Initializable.sol#L170-L173)

The `Initializable` contract also supports multiple versions of initializers, allowing controlled reinitialization during upgrades.

Sources: [contracts/proxy/utils/Initializable.sol L134-L151](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/Initializable.sol#L134-L151)

## Security Considerations

When using proxy patterns, consider these important security concerns:

1. **Storage Collisions**: Use ERC-1967 slots to avoid storage collisions between proxy and implementation contracts.
2. **Implementation Immutability**: For beacon and UUPS proxies, ensure the implementation cannot be changed by untrusted parties.
3. **Initialization**: Always initialize proxied contracts and consider using `_disableInitializers()` in the constructor of implementation contracts. ``` /// @custom:oz-upgrades-unsafe-allow constructor constructor() {     _disableInitializers(); } ```
4. **UUPS Security**: In UUPS proxies, always verify that the upgrade authorization is properly implemented to prevent unauthorized upgrades.
5. **Transparent Proxy Admin**: Use a dedicated account or contract for the admin role in transparent proxies to avoid accidental privilege escalation.

Sources: [contracts/proxy/utils/Initializable.sol L39-L54](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/Initializable.sol#L39-L54)

 [contracts/proxy/README.adoc L22-L23](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc#L22-L23)

 [contracts/proxy/utils/UUPSUpgradeable.sol L44-L63](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/UUPSUpgradeable.sol#L44-L63)

## Choosing the Right Pattern

| Pattern | When to Use |
| --- | --- |
| **Transparent Proxy** | When you need clear separation between admin and user functionality |
| **UUPS** | When you want more gas-efficient deployments and possibly the ability to remove upgradeability |
| **Beacon Proxy** | When you need to deploy many proxies that should all be upgraded together |
| **Clones** | When you need many instances of the same contract but don't need upgradeability |

Sources: [contracts/proxy/README.adoc L35-L41](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc#L35-L41)

For most upgradeability needs, the UUPS pattern is now recommended over Transparent Proxies due to its lower deployment cost and greater flexibility.

Sources: [contracts/proxy/README.adoc L35-L41](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc#L35-L41)