# Transparent Proxies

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

This document describes the Transparent Proxy pattern implementation in OpenZeppelin Contracts. Transparent proxies provide an upgradeability mechanism that separates admin functionality from user functionality to avoid selector clashing. For information about other proxy patterns, see [UUPS Proxies](/OpenZeppelin/openzeppelin-contracts/5.2-uups-proxies) or [Beacon Proxies](/OpenZeppelin/openzeppelin-contracts/5.3-beacon-proxies).

## Purpose and Overview

Transparent proxies allow contracts to be upgraded without changing their address by redirecting function calls to a separate implementation contract. This pattern preserves the contract's state and address while enabling logic updates.

The "transparent" part of the name refers to how the proxy handles function calls differently based on who's calling:

1. If the caller is the admin, only upgrade functions are accessible
2. If the caller is anyone else, all calls are forwarded to the implementation

This design prevents "selector clashing" where proxy admin functions might conflict with implementation functions of the same name.

```mermaid
flowchart TD

User["User"]
TransparentProxy["TransparentUpgradeableProxy"]
ImplementationV1["Implementation V1"]
Admin["Admin"]
ProxyAdmin["ProxyAdmin Contract"]
ImplementationV2["Implementation V2"]

subgraph subGraph0 ["Transparent Proxy System"]
    User
    TransparentProxy
    ImplementationV1
    Admin
    ProxyAdmin
    ImplementationV2
    User --> TransparentProxy
    TransparentProxy --> ImplementationV1
    Admin --> ProxyAdmin
    ProxyAdmin --> TransparentProxy
    TransparentProxy --> ImplementationV2
end
```

Sources: [contracts/proxy/transparent/TransparentUpgradeableProxy.sol L22-L61](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/transparent/TransparentUpgradeableProxy.sol#L22-L61)

 [contracts/proxy/README.adoc L19-L20](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc#L19-L20)

 [contracts/proxy/README.adoc L35-L45](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc#L35-L45)

## Architecture

### Components

A transparent proxy system consists of three main components:

1. **TransparentUpgradeableProxy**: The actual proxy contract that delegates calls and stores the current implementation address
2. **ProxyAdmin**: An admin contract that controls the upgrade functionality of the proxy
3. **Implementation Contract**: The contract containing the business logic that the proxy delegates to

```mermaid
classDiagram
    class TransparentUpgradeableProxy {
        -address _admin
        +constructor(address _logic, address initialOwner, bytes _data)
        -_fallback()
        -_proxyAdmin()
        -_dispatchUpgradeToAndCall()
    }
    class ProxyAdmin {
        +constructor(address initialOwner)
        +upgradeAndCall(ITransparentUpgradeableProxy proxy, address implementation, bytes data)
    }
    class ERC1967Proxy {
        +constructor(address implementation, bytes _data)
        #_implementation()
    }
    class Proxy {
        #_delegate(address implementation)
        #_implementation()
        #_fallback()
        +fallback()
        +receive()
    }
    Proxy <|-- ERC1967Proxy : manages
    ERC1967Proxy <|-- TransparentUpgradeableProxy
    ProxyAdmin ..> TransparentUpgradeableProxy
```

Sources: [contracts/proxy/transparent/TransparentUpgradeableProxy.sol L62-L118](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/transparent/TransparentUpgradeableProxy.sol#L62-L118)

 [contracts/proxy/transparent/ProxyAdmin.sol L13-L45](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/transparent/ProxyAdmin.sol#L13-L45)

 [contracts/proxy/ERC1967/ERC1967Proxy.sol L15-L40](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Proxy.sol#L15-L40)

### Call Flow

The transparent proxy pattern handles function calls differently based on who's calling:

```mermaid
flowchart TD

Start["Incoming Call"]
CheckCaller["Is caller the admin?"]
CheckSelector["Is selector upgradeToAndCall?"]
ForwardCall["Forward call to implementation"]
DispatchUpgrade["Process upgrade"]
RevertAccess["Revert: ProxyDeniedAdminAccess"]
End["End"]

Start --> CheckCaller
CheckCaller --> CheckSelector
CheckCaller --> ForwardCall
CheckSelector --> DispatchUpgrade
CheckSelector --> RevertAccess
ForwardCall --> End
DispatchUpgrade --> End
RevertAccess --> End
```

Sources: [contracts/proxy/transparent/TransparentUpgradeableProxy.sol L95-L105](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/transparent/TransparentUpgradeableProxy.sol#L95-L105)

## Implementation Details

### Storage Slots

The proxy uses [ERC-1967](https://eips.ethereum.org/EIPS/eip-1967) storage slots to avoid storage collisions with the implementation contract. These are specific storage locations computed using a standard formula to ensure they don't conflict with regular contract storage.

Three main storage slots are used:

* **Implementation slot**: Stores the address of the current implementation contract
* **Admin slot**: Stores the address of the admin (ProxyAdmin contract)
* **Beacon slot**: Used for beacon proxies (not directly used in transparent proxies)

Sources: [contracts/proxy/ERC1967/ERC1967Utils.sol L20-L22](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Utils.sol#L20-L22)

 [contracts/proxy/ERC1967/ERC1967Utils.sol L82-L84](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Utils.sol#L82-L84)

### Admin Immutability

In the transparent proxy, the admin is set at construction time as an immutable variable. This means:

1. The admin cannot be changed directly
2. The admin is stored in code rather than storage, saving gas
3. The proxy deploys its own `ProxyAdmin` contract during construction

This design choice makes the proxy more efficient but requires using the `ProxyAdmin` contract's own ownership transfer functions to change who controls the proxy.

Sources: [contracts/proxy/transparent/TransparentUpgradeableProxy.sol L63-L67](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/transparent/TransparentUpgradeableProxy.sol#L63-L67)

 [contracts/proxy/transparent/TransparentUpgradeableProxy.sol L79-L83](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/transparent/TransparentUpgradeableProxy.sol#L79-L83)

## Upgrading a Transparent Proxy

To upgrade a transparent proxy, the admin (typically through the `ProxyAdmin` contract) calls the `upgradeToAndCall` function with:

1. The address of the new implementation contract
2. Optionally, initialization data to run in the context of the new implementation

```mermaid
sequenceDiagram
  participant ProxyAdmin
  participant TransparentUpgradeableProxy
  participant NewImplementation

  ProxyAdmin->>ProxyAdmin: upgradeAndCall(proxy, newImpl, data)
  ProxyAdmin->>TransparentUpgradeableProxy: upgradeToAndCall(newImpl, data)
  note over TransparentUpgradeableProxy: Verify caller is admin
  TransparentUpgradeableProxy->>TransparentUpgradeableProxy: _dispatchUpgradeToAndCall()
  TransparentUpgradeableProxy->>TransparentUpgradeableProxy: ERC1967Utils.upgradeToAndCall(newImpl, data)
  note over TransparentUpgradeableProxy: Update implementation storage slot
  loop [If initialization data is
    TransparentUpgradeableProxy->>NewImplementation: delegatecall(data)
  end
  note over TransparentUpgradeableProxy,NewImplementation: Future calls now use new implementation
```

Sources: [contracts/proxy/transparent/ProxyAdmin.sol L38-L44](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/transparent/ProxyAdmin.sol#L38-L44)

 [contracts/proxy/transparent/TransparentUpgradeableProxy.sol L114-L117](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/transparent/TransparentUpgradeableProxy.sol#L114-L117)

 [contracts/proxy/ERC1967/ERC1967Utils.sol L67-L76](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/ERC1967/ERC1967Utils.sol#L67-L76)

## Implementation Contract Considerations

### Initialization vs Construction

Since proxies delegate calls to implementation contracts, the implementation's constructor code is never executed in the proxy's context. Instead, implementations must use initializer functions.

The `Initializable` contract provides modifiers to ensure initialization functions are called only once:

* `initializer`: For the main initialization function
* `reinitializer(version)`: For adding initialization steps during upgrades
* `onlyInitializing`: For functions that should only be called during initialization

Sources: [contracts/proxy/utils/Initializable.sol L6-L55](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/Initializable.sol#L6-L55)

 [contracts/proxy/utils/Initializable.sol L104-L132](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/Initializable.sol#L104-L132)

### Storage Layout

When upgrading implementations, it's crucial to maintain storage compatibility. New versions should:

1. Never remove storage variables
2. Only add new variables at the end
3. Be careful with inheritance changes

Using namespaced storage (ERC-7201) can help mitigate storage collision risks for upgraded contracts.

## Transparent vs UUPS Proxies

| Feature | Transparent Proxy | UUPS Proxy |
| --- | --- | --- |
| Upgrade Logic Location | In the proxy contract | In the implementation contract |
| Gas Deployment Cost | Higher (more logic in proxy) | Lower (minimal proxy) |
| Admin Functionality | Separate admin and user functions | No admin/user separation |
| Upgrade Authorization | Through ProxyAdmin contract | Implemented in each contract (`_authorizeUpgrade`) |
| Removability of Upgrade Logic | Not possible | Can be removed in a future upgrade |
| Storage Usage | Uses ERC-1967 storage slots | Uses ERC-1967 storage slots |

The key tradeoff is between deployment cost and explicit admin/user separation. Transparent proxies provide stronger security guarantees against selector clashing at the cost of more gas during deployment.

Sources: [contracts/proxy/README.adoc L35-L45](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/README.adoc#L35-L45)

## Security Considerations

### Selector Clashing Prevention

The primary security feature of transparent proxies is preventing selector clashing. Without this protection, an attacker could potentially call an implementation function that has the same signature as an admin function, creating confusion or security vulnerabilities.

The transparent proxy specifically checks the caller's address and handles the call differently if it's the admin, preventing this class of attacks.

Sources: [contracts/proxy/transparent/TransparentUpgradeableProxy.sol L25-L34](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/transparent/TransparentUpgradeableProxy.sol#L25-L34)

### Implementation Security

When deploying an implementation behind a transparent proxy:

1. Use `_disableInitializers()` in the constructor to prevent direct initialization of the implementation contract
2. Ensure no unexpected storage layouts between upgrades
3. Thoroughly test upgrades in a test environment before production

```
// Recommended implementation constructor pattern
/// @custom:oz-upgrades-unsafe-allow constructor
constructor() {
    _disableInitializers();
}
```

Sources: [contracts/proxy/utils/Initializable.sol L39-L54](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/Initializable.sol#L39-L54)

 [contracts/proxy/utils/Initializable.sol L192-L203](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/proxy/utils/Initializable.sol#L192-L203)

## Usage Example

A typical deployment flow for a transparent proxy system:

1. Deploy the implementation contract
2. Deploy a TransparentUpgradeableProxy with: * The implementation address * The initial owner of the ProxyAdmin * Initialization data for the implementation

All user interactions should then happen through the proxy address, not the implementation address.

When upgrades are needed:

1. Deploy the new implementation
2. Call `upgradeAndCall` on ProxyAdmin, passing the proxy address, new implementation, and any initialization data

## Conclusion

Transparent proxies provide a secure, well-established pattern for upgradeable contracts. Their key advantage is the clear separation between admin and user functionality, preventing selector clashing attacks. While they have a higher deployment cost than UUPS proxies, they offer robust security properties that are valuable for many applications.

For use cases requiring lower gas costs, see [UUPS Proxies](/OpenZeppelin/openzeppelin-contracts/5.2-uups-proxies). For upgrading multiple proxies at once, see [Beacon Proxies](/OpenZeppelin/openzeppelin-contracts/5.3-beacon-proxies).