# Gossip Communication and Discovery

> **Relevant source files**
> * [gossip/comm/ack_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/comm/ack_test.go)
> * [gossip/comm/comm.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/comm/comm.go)
> * [gossip/comm/comm_impl.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/comm/comm_impl.go)
> * [gossip/comm/comm_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/comm/comm_test.go)
> * [gossip/comm/conn.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/comm/conn.go)
> * [gossip/comm/metrics_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/comm/metrics_test.go)
> * [gossip/comm/mock/mock_comm.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/comm/mock/mock_comm.go)
> * [gossip/comm/msg.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/comm/msg.go)
> * [gossip/discovery/discovery.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/discovery/discovery.go)
> * [gossip/discovery/discovery_impl.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/discovery/discovery_impl.go)
> * [gossip/discovery/discovery_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/discovery/discovery_test.go)
> * [gossip/gossip/certstore.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/certstore.go)
> * [gossip/gossip/certstore_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/certstore_test.go)
> * [gossip/gossip/channel/channel.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/channel/channel.go)
> * [gossip/gossip/channel/channel_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/channel/channel_test.go)
> * [gossip/gossip/chanstate.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/chanstate.go)
> * [gossip/gossip/gossip.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/gossip.go)
> * [gossip/gossip/gossip_impl.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/gossip_impl.go)
> * [gossip/gossip/gossip_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/gossip_test.go)
> * [gossip/gossip/msgstore/msgs.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/msgstore/msgs.go)
> * [gossip/gossip/msgstore/msgs_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/msgstore/msgs_test.go)
> * [gossip/gossip/orgs_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/orgs_test.go)
> * [gossip/gossip/pull/pullstore.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/pull/pullstore.go)
> * [gossip/gossip/pull/pullstore_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/pull/pullstore_test.go)
> * [gossip/service/eventer.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/service/eventer.go)
> * [gossip/service/eventer_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/service/eventer_test.go)
> * [gossip/service/join_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/service/join_test.go)
> * [gossip/state/mocks/gossip.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/state/mocks/gossip.go)
> * [gossip/util/misc.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/util/misc.go)
> * [gossip/util/misc_test.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/util/misc_test.go)

## Purpose and Scope

This document describes the **Gossip Communication and Discovery** subsystem in Hyperledger Fabric. It covers the mechanisms by which peer nodes discover each other, maintain membership information, detect failures, and disseminate messages (including blocks and state information) across the network. The focus is on the peer-to-peer communication layer, membership discovery, and identity management.

* For details on how blocks and state are synchronized using gossip, see [2.6.2].
* For an overview of the entire gossip protocol, see [2.6].
* For information about the peer node's internal architecture, see [2.1].

---

## Overview

The Gossip Communication and Discovery subsystem enables Fabric peers to:

* Discover other peers in the network and maintain an up-to-date membership view.
* Exchange and validate peer identity information.
* Detect and handle peer failures.
* Disseminate messages (blocks, state info, private data) efficiently and securely.

This is achieved through a combination of periodic "alive" messages, membership requests/responses, and a secure communication layer.

---

## High-Level Architecture

### Diagram: Gossip Communication and Discovery - System Overview

```

```

**Legend:**

* `"gossip/gossip/Node"`: Main gossip instance per peer.
* `"gossip/comm/Comm"`: Communication layer for peer-to-peer messaging.
* `"gossip/discovery/Discovery"`: Membership and discovery logic.
* `"gossip/gossip/certStore"`: Manages peer identities and certificates.
* `"gossip/gossip/channelState"`: Tracks per-channel gossip state.

**Sources:**
[gossip/gossip/gossip_impl.go L42-L69](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/gossip_impl.go#L42-L69)

 [gossip/comm/comm_impl.go L105-L129](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/comm/comm_impl.go#L105-L129)

 [gossip/discovery/discovery_impl.go L46-L78](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/discovery/discovery_impl.go#L46-L78)

 [gossip/gossip/certstore.go L7-L21](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/certstore.go#L7-L21)

 [gossip/gossip/chanstate.go L24-L29](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/chanstate.go#L24-L29)

---

## Core Components and Code Entities

| Component | Code Entity / File | Description |
| --- | --- | --- |
| Gossip Node | `Node` (`gossip/gossip/gossip_impl.go`) | Main entry point for gossip on a peer. Manages communication, discovery, etc. |
| Communication | `Comm` (`gossip/comm/comm_impl.go`) | Handles gRPC connections, message sending/receiving, and connection management. |
| Discovery | `gossipDiscoveryImpl` (`gossip/discovery/discovery_impl.go`) | Maintains membership, handles alive messages, and failure detection. |
| Certificate Store | `certStore` (`gossip/gossip/certstore.go`) | Manages peer identity mapping and certificate validation. |
| Channel State | `channelState` (`gossip/gossip/chanstate.go`) | Tracks per-channel gossip state and membership. |

**Sources:**
[gossip/gossip/gossip_impl.go L42-L69](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/gossip_impl.go#L42-L69)

 [gossip/comm/comm_impl.go L105-L129](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/comm/comm_impl.go#L105-L129)

 [gossip/discovery/discovery_impl.go L46-L78](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/discovery/discovery_impl.go#L46-L78)

 [gossip/gossip/certstore.go L7-L21](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/certstore.go#L7-L21)

 [gossip/gossip/chanstate.go L24-L29](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/chanstate.go#L24-L29)

---

## Peer Discovery and Membership Management

### Mechanisms

* **Alive Messages:** Each peer periodically sends "alive" messages to announce its presence. These messages include the peer's identity and metadata.
* **Membership Requests/Responses:** Peers can request membership information from others and respond with their current view of the network.
* **Failure Detection:** Peers track the last time they received an alive message from each known peer. If a peer is silent for too long, it is marked as dead.
* **Identity Management:** Each peer maintains a mapping of PKI-IDs to peer identities, and validates signatures on received messages.

### Diagram: Discovery Message Flow and Code Entities

```mermaid
sequenceDiagram
  participant Node (gossip/gossip/gossip_impl.go)
  participant Comm (gossip/comm/comm_impl.go)
  participant Discovery (gossip/discovery/discovery_impl.go)
  participant certStore (gossip/gossip/certstore.go)
  participant Remote Peer

  Node (gossip/gossip/gossip_impl.go)->>Discovery (gossip/discovery/discovery_impl.go): InitiateSync()
  Discovery (gossip/discovery/discovery_impl.go)->>Comm (gossip/comm/comm_impl.go): SendToPeer(MembershipRequest)
  Comm (gossip/comm/comm_impl.go)->>Remote Peer: gRPC Send (MembershipRequest)
  Remote Peer-->>Comm (gossip/comm/comm_impl.go): gRPC Receive (MembershipResponse)
  Comm (gossip/comm/comm_impl.go)-->>Discovery (gossip/discovery/discovery_impl.go): Deliver MembershipResponse
  Discovery (gossip/discovery/discovery_impl.go)->>certStore (gossip/gossip/certstore.go): ValidateAliveMsg()
  certStore (gossip/gossip/certstore.go)-->>Discovery (gossip/discovery/discovery_impl.go): Validation Result
  Discovery (gossip/discovery/discovery_impl.go)->>Node (gossip/gossip/gossip_impl.go): Update Membership View
```

**Sources:**
[gossip/gossip/gossip_impl.go L301-L308](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/gossip_impl.go#L301-L308)

 [gossip/discovery/discovery_impl.go L228-L276](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/discovery/discovery_impl.go#L228-L276)

 [gossip/discovery/discovery_impl.go L303-L411](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/discovery/discovery_impl.go#L303-L411)

 [gossip/gossip/certstore.go L7-L21](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/certstore.go#L7-L21)

---

## Communication Layer

### Secure Peer-to-Peer Messaging

* **gRPC-based:** All peer-to-peer communication is performed over gRPC.
* **Connection Management:** The `Comm` component manages connections, including authentication and TLS.
* **Message Routing:** Messages are routed to the appropriate handler based on type (e.g., alive, membership, data).
* **Failure Handling:** Dead or unresponsive peers are detected and connections are closed.

#### Key Functions

* `NewCommInstance` creates a new communication instance and binds it to a gRPC server. [gossip/comm/comm_impl.go L57-L95](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/comm/comm_impl.go#L57-L95)
* `Send` and `SendWithAck` send messages to remote peers, optionally waiting for acknowledgments. [gossip/comm/comm_impl.go L215-L248](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/comm/comm_impl.go#L215-L248)  [gossip/comm/comm_impl.go L503-L558](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/comm/comm_impl.go#L503-L558)
* `Accept` returns a channel for receiving messages matching a predicate. [gossip/comm/comm_impl.go L320-L356](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/comm/comm_impl.go#L320-L356)

#### Connection Authentication

* Each connection is authenticated using a handshake that exchanges identities and verifies signatures. [gossip/comm/comm_impl.go L408-L501](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/comm/comm_impl.go#L408-L501)

---

## Message Dissemination and Filtering

### Message Types

* **Alive Messages:** Announce peer liveness and identity.
* **Membership Requests/Responses:** Exchange membership views.
* **Data Messages:** Carry blocks, state info, or private data.
* **Leadership/StateInfo:** Used for leader election and state synchronization.

### Routing and Filtering

* Messages are filtered and routed based on: * Channel membership * Organization membership * Message type and tag * Security policies
* The `gossipBatch` function in `Node` determines which peers receive which messages, using routing filters and channel state. [gossip/gossip/gossip_impl.go L460-L541](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/gossip_impl.go#L460-L541)

---

## Failure Detection and Recovery

* **Timeouts:** If a peer does not receive an alive message from another peer within `AliveExpirationTimeout`, it marks that peer as dead.
* **Reconnection:** Periodically, the discovery component attempts to reconnect to dead peers.
* **Identity Switch:** If a peer's identity changes (e.g., certificate rotation), the system purges the old identity and updates mappings.

**Key Code Entities:**

* `periodicalCheckAlive` and `expireDeadMembers` in `gossipDiscoveryImpl` [gossip/discovery/discovery_impl.go L693-L738](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/discovery/discovery_impl.go#L693-L738)
* `PresumedDead` and `IdentitySwitch` channels in `Comm` [gossip/comm/comm_impl.go L358-L364](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/comm/comm_impl.go#L358-L364)

---

## Identity and Certificate Management

* **Identity Mapping:** The `certStore` maintains a mapping from PKI-IDs to peer identities.
* **Validation:** All received messages are validated for correct signatures and identity.
* **Revocation:** If an identity is revoked or expired, it is purged from the system and communication is ceased.

**Key Code Entities:**

* `identity.Mapper` and `certStore` [gossip/gossip/certstore.go L7-L21](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/certstore.go#L7-L21)  [gossip/gossip/gossip_impl.go L98-L117](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/gossip_impl.go#L98-L117)

---

## Example: Membership View Table

| Peer PKI-ID | Endpoint | Status | Last Seen | Organization |
| --- | --- | --- | --- | --- |
| `pkiid-1` | `10.0.0.1:7051` | Alive | 2024-06-01 12:00 | Org1 |
| `pkiid-2` | `10.0.0.2:7051` | Dead | 2024-06-01 11:55 | Org2 |
| `pkiid-3` | `10.0.0.3:7051` | Alive | 2024-06-01 12:00 | Org1 |

This table is maintained in-memory by the `gossipDiscoveryImpl` and updated as alive messages and membership responses are processed.

**Sources:**
[gossip/discovery/discovery_impl.go L46-L78](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/discovery/discovery_impl.go#L46-L78)

 [gossip/discovery/discovery_impl.go L554-L563](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/discovery/discovery_impl.go#L554-L563)

---

## Summary of Key Interactions

| Action | Initiator | Code Path(s) |
| --- | --- | --- |
| Send Alive Message | Discovery | `periodicalSendAlive` [gossip/discovery/discovery_impl.go L755-L775](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/discovery/discovery_impl.go#L755-L775) |
| Receive Membership Request | Discovery | `handleMsgFromComm` [gossip/discovery/discovery_impl.go L317-L411](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/discovery/discovery_impl.go#L317-L411) |
| Validate Peer Identity | CertStore | `ValidateAliveMsg` [gossip/gossip/certstore.go L7-L21](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/certstore.go#L7-L21) |
| Mark Peer as Dead | Discovery | `expireDeadMembers` [gossip/discovery/discovery_impl.go L706-L738](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/discovery/discovery_impl.go#L706-L738) |
| Remove Revoked Identity | CertStore/Node | `idMapper` callback [gossip/gossip/gossip_impl.go L98-L117](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/gossip_impl.go#L98-L117) |

---

## Additional Diagrams

### Diagram: Code Entity Relationships for Gossip Discovery

```mermaid
classDiagram
    class Node {
        +Comm comm
        +Discovery disc
        +certStore certStore
        +JoinChan()
        +LeaveChan()
        +Peers()
    }
    class Comm {
        +Send()
        +Accept()
        +PresumedDead()
        +IdentitySwitch()
    }
    class Discovery {
        +InitiateSync()
        +Connect()
        +HandleMessages()
        +expireDeadMembers()
    }
    class certStore {
        +ValidateAliveMsg()
        +Remove()
    }
    Node --> Comm
    Node --> Discovery
    Node --> certStore
    Discovery --> Comm
    certStore --> Discovery
```

**Sources:**
[gossip/gossip/gossip_impl.go L42-L69](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/gossip_impl.go#L42-L69)

 [gossip/comm/comm_impl.go L105-L129](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/comm/comm_impl.go#L105-L129)

 [gossip/discovery/discovery_impl.go L46-L78](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/discovery/discovery_impl.go#L46-L78)

 [gossip/gossip/certstore.go L7-L21](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/certstore.go#L7-L21)

---

## References

* [gossip/gossip/gossip_impl.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/gossip_impl.go)
* [gossip/comm/comm_impl.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/comm/comm_impl.go)
* [gossip/discovery/discovery_impl.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/discovery/discovery_impl.go)
* [gossip/gossip/certstore.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/certstore.go)
* [gossip/gossip/chanstate.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/chanstate.go)
* [gossip/gossip/channel/channel.go](https://github.com/hyperledger/fabric/blob/57e45d2e/gossip/gossip/channel/channel.go)

---

This document provides a technical overview of the Gossip Communication and Discovery subsystem, focusing on the code structure, message flows, and failure handling. For further details on state synchronization and block delivery, see [2.6.2]. For the broader context of the gossip protocol, see [2.6].