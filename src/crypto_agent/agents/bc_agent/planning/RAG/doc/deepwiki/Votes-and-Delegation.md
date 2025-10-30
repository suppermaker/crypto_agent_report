# Votes and Delegation

> **Relevant source files**
> * [contracts/governance/Governor.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol)
> * [contracts/governance/IGovernor.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/IGovernor.sol)
> * [contracts/governance/README.adoc](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/README.adoc)
> * [contracts/governance/extensions/GovernorCountingSimple.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/extensions/GovernorCountingSimple.sol)
> * [contracts/governance/extensions/GovernorStorage.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/extensions/GovernorStorage.sol)
> * [contracts/governance/utils/Votes.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/utils/Votes.sol)
> * [contracts/token/ERC20/extensions/ERC20Votes.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/extensions/ERC20Votes.sol)
> * [contracts/utils/structs/Checkpoints.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/Checkpoints.sol)
> * [scripts/generate/templates/Checkpoints.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/scripts/generate/templates/Checkpoints.js)
> * [test/governance/Governor.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/governance/Governor.test.js)
> * [test/governance/extensions/GovernorERC721.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/governance/extensions/GovernorERC721.test.js)
> * [test/governance/extensions/GovernorPreventLateQuorum.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/governance/extensions/GovernorPreventLateQuorum.test.js)
> * [test/governance/extensions/GovernorStorage.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/governance/extensions/GovernorStorage.test.js)
> * [test/governance/extensions/GovernorTimelockCompound.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/governance/extensions/GovernorTimelockCompound.test.js)
> * [test/governance/extensions/GovernorTimelockControl.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/governance/extensions/GovernorTimelockControl.test.js)
> * [test/governance/extensions/GovernorVotesQuorumFraction.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/governance/extensions/GovernorVotesQuorumFraction.test.js)
> * [test/governance/extensions/GovernorWithParams.test.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/governance/extensions/GovernorWithParams.test.js)
> * [test/helpers/governance.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/helpers/governance.js)
> * [test/utils/introspection/SupportsInterface.behavior.js](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/test/utils/introspection/SupportsInterface.behavior.js)

This page documents the voting power tracking and delegation system used in OpenZeppelin's governance framework. This system enables token holders to delegate their voting rights to other addresses and allows applications to track voting power at specific points in time. For information about the broader governance system, see [Governance](/OpenZeppelin/openzeppelin-contracts/4-governance).

## Core Concepts

The OpenZeppelin voting system is designed around a few key concepts:

* **Voting Units**: A measure of voting power (typically corresponds to token balances)
* **Delegation**: The ability to assign voting power to a different address
* **Checkpoints**: Historical records of voting power at different points in time
* **Vote Counting**: Using the delegated voting power in governance decisions

### Voting System Architecture

```mermaid
flowchart TD

ERC20["ERC20"]
ERC721["ERC721"]
ERC1155["ERC1155"]
Votes["Votes<br>(abstract)"]
ERC20Votes["ERC20Votes"]
ERC721Votes["ERC721Votes"]
VotesExtended["VotesExtended"]
Governor["Governor"]
GovernorVotes["GovernorVotes"]
GovernorCountingSimple["GovernorCountingSimple"]
Checkpoints["Checkpoints<br>Library"]

ERC20 --> ERC20Votes
ERC721 --> ERC721Votes
Checkpoints --> Votes
ERC20Votes --> GovernorVotes
ERC721Votes --> GovernorVotes

subgraph Storage ["Storage"]
    Checkpoints
end

subgraph subGraph2 ["Governance System"]
    Governor
    GovernorVotes
    GovernorCountingSimple
    GovernorVotes --> Governor
    GovernorCountingSimple --> Governor
end

subgraph subGraph1 ["Voting Extensions"]
    Votes
    ERC20Votes
    ERC721Votes
    VotesExtended
    Votes --> ERC20Votes
    Votes --> ERC721Votes
    Votes --> VotesExtended
end

subgraph subGraph0 ["Token Contracts"]
    ERC20
    ERC721
    ERC1155
end
```

Sources: [contracts/governance/utils/Votes.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/utils/Votes.sol)

 [contracts/token/ERC20/extensions/ERC20Votes.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/extensions/ERC20Votes.sol)

 [contracts/utils/structs/Checkpoints.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/Checkpoints.sol)

 [contracts/governance/Governor.sol](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol)

## The Votes Contract

The `Votes` abstract contract is the core component that implements vote tracking and delegation. It is designed to be extended by token contracts to provide voting capabilities.

Key features:

* Vote delegation (direct and signature-based)
* Historical vote tracking
* Vote power querying (current and historical)

### Delegation Flow

```mermaid
sequenceDiagram
  participant TokenHolder
  participant TokenContract
  participant Delegate

  TokenHolder->>TokenContract: delegate(delegatee)
  note over TokenContract: Records delegation
  TokenContract->>TokenContract: _moveDelegateVotes(oldDelegate, newDelegate, votingUnits)
  TokenContract-->>Delegate: Receives voting power
  TokenContract-->>TokenHolder: Emits DelegateChanged and DelegateVotesChanged events
```

Sources: [contracts/governance/utils/Votes.sol L135-L162](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/utils/Votes.sol#L135-L162)

 [contracts/governance/utils/Votes.sol L169-L175](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/utils/Votes.sol#L169-L175)

### Core Functions

* `delegate(address delegatee)`: Delegates votes from the sender to `delegatee`
* `delegateBySig(...)`: Delegates votes using a signature (EIP-712 compatible)
* `getVotes(address account)`: Returns the current voting power of an account
* `getPastVotes(address account, uint256 timepoint)`: Returns voting power at a specific point in time
* `getPastTotalSupply(uint256 timepoint)`: Returns the total supply of votes at a specific point in time

Sources: [contracts/governance/utils/Votes.sol L86-L116](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/utils/Votes.sol#L86-L116)

 [contracts/governance/utils/Votes.sol L135-L162](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/utils/Votes.sol#L135-L162)

## Checkpoints

The voting system uses the `Checkpoints` library to efficiently store and lookup historical voting data. Checkpoints record changes to voting power over time, enabling querying of voting power at any past point in time.

### Checkpoint Structure

```mermaid
classDiagram
    class Trace208 {
        Checkpoint208[] _checkpoints
    }
    class Checkpoint208 {
        uint48 _key
        uint208 _value
    }
    Trace208 --> Checkpoint208 : contains
```

Sources: [contracts/utils/structs/Checkpoints.sol L225-L232](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/Checkpoints.sol#L225-L232)

### Checkpoint Operations

1. **Push**: Adds a new checkpoint when voting power changes
2. **Lookup**: Queries voting power at a specific timepoint * `upperLookup`: Finds the most recent value at or before the given timepoint * `lowerLookup`: Finds the oldest value at or after the given timepoint * `upperLookupRecent`: Optimized for recent lookups * `latest`: Gets the most recent value

Sources: [contracts/utils/structs/Checkpoints.sol L242-L295](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/utils/structs/Checkpoints.sol#L242-L295)

## Token Integration: ERC20Votes

`ERC20Votes` extends the standard ERC20 token with voting capabilities. It inherits from both `ERC20` and `Votes`.

Key aspects:

* Automatically tracks token transfers and updates voting power
* Default behavior requires users to delegate to themselves to activate their voting power
* Supports a maximum supply of 2^208-1 to prevent overflow in vote tracking

```mermaid
classDiagram
    class ERC20 {
        +balanceOf(account)
        +transfer(to, value)
        +transferFrom(from, to, value)
        #_update(from, to, value)
    }
    class Votes {
        +delegate(delegatee)
        +delegateBySig(delegatee, nonce, expiry, v, r, s)
        +getVotes(account)
        +getPastVotes(account, timepoint)
        #_transferVotingUnits(from, to, amount)
    }
    class ERC20Votes {
        #_update(from, to, value)
        #_getVotingUnits(account)
        +numCheckpoints(account)
        +checkpoints(account, pos)
    }
    ERC20 <|-- ERC20Votes
    Votes <|-- ERC20Votes
```

Sources: [contracts/token/ERC20/extensions/ERC20Votes.sol L23-L82](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/extensions/ERC20Votes.sol#L23-L82)

### Vote Transfers in ERC20Votes

When tokens are transferred, the voting power is also transferred through the `_update` function, which calls `_transferVotingUnits` to update the checkpoints for both the sender and receiver:

```mermaid
flowchart TD

A["ERC20._update(from, to, value)"]
B["ERC20Votes._update(from, to, value)"]
C["super._update(from, to, value)"]
D["_transferVotingUnits(from, to, value)"]
E["Votes._transferVotingUnits"]
F["Update checkpoints for sender and receiver"]

A --> B
B --> C
B --> D
D --> E
E --> F
```

Sources: [contracts/token/ERC20/extensions/ERC20Votes.sol L48-L58](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/extensions/ERC20Votes.sol#L48-L58)

 [contracts/governance/utils/Votes.sol L181-L189](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/utils/Votes.sol#L181-L189)

## Integration with Governor

The Governor contracts rely on the voting system to determine voting power for governance proposals. The `GovernorVotes` extension connects a Governor contract to a token implementing the `Votes` interface.

Key interactions:

1. Governor queries `getVotes` to determine voting weight when casting votes
2. Governor uses `getPastVotes` to get voting power at the proposal snapshot time
3. Vote counts are used to determine quorum and proposal outcome

```mermaid
sequenceDiagram
  participant Voter
  participant Governor
  participant Token

  note over Voter,Token: Proposal Creation and Voting Process
  Voter->>Governor: propose(...)
  Governor->>Governor: Store proposal and snapshot time
  Voter->>Governor: castVote(proposalId, support)
  Governor->>Token: getVotes(voter, proposalSnapshot)
  Token-->>Governor: Returns voter's voting power
  Governor->>Governor: Count vote with appropriate weight
  Governor-->>Voter: Emit VoteCast event
```

Sources: [contracts/governance/Governor.sol L524-L537](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L524-L537)

 [contracts/governance/Governor.sol L636-L672](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/Governor.sol#L636-L672)

## Delegation Methods

There are two primary methods to delegate voting power:

### Direct Delegation

A token holder can call `delegate` directly to assign their voting power to another address (or to themselves).

```
// Delegate to another address
await token.delegate(delegateeAddress);

// Self-delegation to activate voting power
await token.delegate(myAddress);
```

Sources: [contracts/governance/utils/Votes.sol L135-L138](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/utils/Votes.sol#L135-L138)

### Signature-Based Delegation

Delegation can also be performed using an EIP-712 signature, allowing for gasless delegation:

```javascript
// Offchain signature creation
const domain = { /* EIP-712 domain */ };
const types = {
  Delegation: [
    { name: 'delegatee', type: 'address' },
    { name: 'nonce', type: 'uint256' },
    { name: 'expiry', type: 'uint256' }
  ]
};
const value = {
  delegatee: delegateeAddress,
  nonce: await token.nonces(voterAddress),
  expiry: deadline
};
const signature = await signer._signTypedData(domain, types, value);

// Onchain execution (by anyone)
await token.delegateBySig(
  delegateeAddress,
  nonce,
  expiry,
  v, r, s // signature components
);
```

Sources: [contracts/governance/utils/Votes.sol L143-L162](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/utils/Votes.sol#L143-L162)

## Important Notes

1. **Activation Requirement**: By default, token balance does not automatically count as voting power. Users must explicitly delegate to themselves or another address to activate their voting power.
2. **Vote Transfer**: When tokens are transferred, the voting power automatically moves with them through the `_transferVotingUnits` internal function.
3. **Historical Lookup**: The checkpoint system allows looking up voting power at any point in the past, which is essential for preventing double-voting and flash loan attacks.
4. **Clock Mode**: The voting system uses a clock (block number by default) for tracking time, which can be overridden to use timestamps instead.
5. **Supply Limits**: `ERC20Votes` has a maximum supply limit of 2^208-1 to prevent overflow in vote tracking.

Sources: [contracts/governance/utils/Votes.sol L57-L72](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/utils/Votes.sol#L57-L72)

 [contracts/token/ERC20/extensions/ERC20Votes.sol L39-L41](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/extensions/ERC20Votes.sol#L39-L41)

## Use Cases

The voting and delegation system provides several key capabilities for governance systems:

1. **Decentralized Governance**: Token holders can participate in on-chain governance decisions.
2. **Vote Delegation**: Users can delegate voting power to trusted representatives.
3. **Vote Tracking**: The system tracks voting power over time, ensuring fair representation.
4. **Fork Resistance**: Historical voting power tracking prevents attacks using flash loans or post-proposal token transfers.

When implementing a governance token using this system, it's recommended to:

* Encourage users to self-delegate to activate their voting power
* Consider vote delegation UI to make the process user-friendly
* Be mindful of the supply limits when using with large-supply tokens

Sources: [contracts/governance/utils/Votes.sol L14-L31](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/governance/utils/Votes.sol#L14-L31)

 [contracts/token/ERC20/extensions/ERC20Votes.sol L10-L22](https://github.com/OpenZeppelin/openzeppelin-contracts/blob/21c8312b/contracts/token/ERC20/extensions/ERC20Votes.sol#L10-L22)