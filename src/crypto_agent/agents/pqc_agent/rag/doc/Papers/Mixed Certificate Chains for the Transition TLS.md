# Mixed Certificate Chains for the Transition to Post-Quantum Authentication in TLS 1.3

Sebastian Paul

Robert Bosch GmbH

Renningen, Germany

sebastian.paul2@de.bosch.com

Norman Lahr

Fraunhofer SIT

Darmstadt, Germany

norman@lahr.email

# ABSTRACT

Large-scale quantum computers will be able to efficiently solve the underlying mathematical problems of widely deployed public key cryptosystems in the near future. This threat has sparked increased interest in the field of Post-Quantum Cryptography (PQC) and standardization bodies like NIST, IETF, and ETSI are in the process of standardizing PQC schemes as a new generation of cryptography. This raises the question of how to ensure a fast, reliable, and secure transition to upcoming PQC standards in today's highly interconnected world.

In this work, we propose and investigate a migration strategy towards post-quantum (PQ) authentication for the network protocol Transport Layer Security (TLS). Our strategy is based on the concept of "mixed certificate chains" that use different signature algorithms within the same certificate chain. In order to demonstrate the feasibility of our migration strategy, we combine the well-studied and trusted hash-based signature schemes  $\mathrm{SPHINCS}^+$  and XMSS with elliptic curve cryptography first and subsequently with lattice-based PQC signature schemes (CRYSTALS-Dilithium and Falcon). Furthermore, we combine authentication based on mixed certificate chains with the lattice-based key encapsulation mechanism (KEM) CRYSTALS-Kyber as representative for PQC KEMs to evaluate a fully post-quantum and mutually authenticated TLS 1.3 handshake.

Our results show that mixed certificate chains containing hash-based signature schemes only at the root certificate authority level lead to feasible connection establishment times despite the increase in communication size. By analyzing code size and peak memory usage of our client and server programs we further demonstrate the suitability of our migration strategy even for embedded devices.

Permission to make digital or hard copies of all or part of this work for personal or classroom use is granted without fee provided that copies are not made or distributed for profit or commercial advantage and that copies bear this notice and the full citation on the first page. Copyrights for components of this work owned by others than the author(s) must be honored. Abstracting with credit is permitted. To copy otherwise, or republish, to post on servers or to redistribute to lists, requires prior specific permission and/or a fee. Request permissions from permissions@acm.org.

ASIA CCS '22, May 30-June 3, 2022, Nagasaki, Japan

© 2022 Copyright held by the owner/author(s). Publication rights licensed to ACM.

ACM ISBN 978-1-4503-9140-5/22/05...$15.00

https://doi.org/10.1145/3488932.3497755

Yulia Kuzovkova

Robert Bosch GmbH

Renningen, Germany

ukuzovkova@gmail.com

Ruben Niederhagen

University of Southern Denmark

Odense, Denmark

ruben@polycephaly.org

# CCS CONCEPTS

- Security and privacy  $\rightarrow$  Security protocols;  $\cdot$  Networks  $\rightarrow$  Session protocols;  $\cdot$  Theory of computation  $\rightarrow$  Cryptographic primitives; Cryptographic protocols.

# KEYWORDS

Transport Layer Security, Post-Quantum Cryptography, Authentication, Public Key Infrastructure, Embedded Systems.

# ACM Reference Format:

Sebastian Paul, Yulia Kuzovkova, Norman Lahr, and Ruben Niederhagen. 2022. Mixed Certificate Chains for the Transition to Post-Quantum Authentication in TLS 1.3. In Proceedings of the 2022 ACM Asia Conference on Computer and Communications Security (ASIA CCS '22), May 30-June 3, 2022, Nagasaki, Japan. ACM, New York, NY, USA, 14 pages. https://doi.org/10.1145/3488932.3497755

# 1 INTRODUCTION

With recent landmark achievements in the realm of quantumcomputing research, the advent of powerful, large-scale quantum computers seems inevitable [4, 53]. Because of the existence of Shor's algorithm - a polynomial time quantum algorithm solving integer factorization and discrete logarithms - most currently used public key cryptography (denoted as "conventional cryptography" in the following) will be broken once sufficiently large universal quantum computers are built. This looming threat has sparked an increased interest in the field of Post-Quantum Cryptography (PQC), leading to numerous standardization efforts [15, 25, 41].

Compared to current public key cryptosystems, PQC primitives generally incur a higher cost in some metric: computational cost, storage requirements, or network bandwidth. Consequently, the impact of these novel schemes needs to be carefully evaluated when integrated into protocols and applications. Since key-exchange messages of conventionally established sessions can be recorded, an adversary may later be able to break into such sessions once a powerful quantum computer is available. Hence, it is considered critical to protect the confidentiality of application data against such attack scenarios. As a result, most existing migration strategies focus on confidentiality by fostering hybrid key exchange (KEX) in protocols [13, 16, 33, 51]. In these hybrid schemes, conventional key agreement, e.g., ECDHE, is combined with a post-quantum (PQ) key encapsulation mechanism (KEM) to eventually protect against "harvest now, decrypt later" attacks.

As adversaries cannot retroactively impersonate entities in communication sessions, i. e., break authentication properties, the migration towards post-quantum authentication has attracted less attention so far. Nevertheless, the migration to post-quantum authentication still needs to be completed before large-scale quantum computers exist. Since authentication is typically based on long-term public keys in form of certificates involving trusted third parties, i. e., certificate authorities (CAs), a transition towards post-quantum authentication is generally considered complex and time-consuming. In this transition, the network protocol Transport Layer Security (TLS) will play a very important role since it is widely regarded as the "gold standard" for building secure, networked applications. Thus, fast adoption of upcoming PQC standards requires (a) schemes that are fully trusted in the security community (e. g., long track record of no attacks), (b) a clear understanding of the performance impact of PQC, and (c) viable migration plans for applications and protocols that cover confidentiality as well as authentication.

Contributions. In this work, we propose and investigate a migration strategy towards post-quantum authentication for TLS 1.3 - the most recent version of the TLS standard [46]. Our approach is based on the concept of "mixed certificate chains", where we combine well-studied and trusted hash-based signature schemes (SPHINCS+ or XMSS) at the root CA level with either conventional elliptic curve cryptography (ECC) or lattice-based PQC signature schemes (CRYSTALS-Dilithium or Falcon) at the subsequent certificate levels, i. e., intermediate certificate authorities (ICAs) and end entities (EEs). To demonstrate the feasibility of our migration strategy, we perform several experiments under realistic network conditions. The main contributions of our work are summarized as follows:

- Our two-step migration strategy based on mixed certificate chains presents a novel solution for the transition to upcoming PQC standards and post-quantum authentication.  
- We propose nine mixed certificate chains as part of our migration strategy as well as six control certificate chains and assess their impact on the TLS 1.3 handshake in combination with the lattice-based KEM CRYSTALS-Kyber. $^{1}$  
- We conduct our experiments under realistic network conditions: Our setup consists of two client devices with different computing and storage capabilities; our three cloud-based servers are set up with increasing client-server distances.  
- Since use cases like company networks or Internet of Things (IoT) applications increasingly require client authentication, we focus on mutual authentication for TLS in our experiments, which has not been investigated in previous studies.  
- We demonstrate the feasibility of our proposed migration strategy even for embedded devices by reporting the following performance measurements: (i) connection establishment times, (ii) communication size, (iii) code size, and (iv) peak memory usage.

Outline. In Section 2, we introduce the reader to PQC in general and motivate our selection of PQC schemes for signatures as well as key establishment. Section 3 highlights related work. In Section 4, we

describe the migration strategy based on mixed certificate chains and the integration of PQC into the TLS 1.3 handshake. We present and evaluate our results in Section 5. Section 6 concludes our work.

# 2 POST-QUANTUM CRYPTOGRAPHY

The goal of PQC is to provide cryptographic primitives that are able to withstand attacks using the computing power of quantum computers. While the mathematical problems of integer factorization and computing a discrete logarithm are the foundation of many of today's cryptographic schemes, they can be efficiently solved by a general quantum computer. However, there remain alternative mathematical problems where also a quantum computer does not efficiently provide a solution. Such problems, hence, are suitable candidates to construct PQC schemes.

It is important to note that while PQC schemes defend against quantum computers, they themselves do not require quantum technologies for their practical use—as opposed to, e.g., Quantum Key Distribution. For example, “classical” computing devices are capable of computing or verifying a PQC signature.

PQC schemes are categorized into families based on their underlying hard mathematical problem: There are the families of lattice-based, code-based, hash-based, isogeny-based, and multivariate schemes. The underlying mathematical constructions result in very different properties of the cryptographic schemes in regard to efficiency, computing time, and memory consumption as well as message, key, and signature sizes, etc.

Lattice-based schemes are usually very efficient and have "medium" key, ciphertext, and signature sizes - larger than the sizes of the currently deployed RSA and elliptic curve (EC) cryptosystems but smaller or more balanced than most other PQC families. Some code-based and multivariate schemes have very large public keys; hash-based schemes, on the other hand, have very small public keys but large signature sizes. Today, there is a vast selection of schemes in each of the PQC families. This often allows to find a PQC scheme that is suitable for a specific application. However, PQC generally incurs a higher cost in some metric (computational cost, storage, or network bandwidth) compared to conventional schemes currently in use. This often is a challenge in particular for embedded devices that provide a restricted amount of resources.

# 2.1 PQC Standardization

Since December 2016, there has been an ongoing (as of 2021) standardization effort by the National Institute of Standards and Technology (NIST) for PQC schemes. The standardization process is conducted in form of an open "competition": The international research community is invited to submit, vet, and improve submissions from all major PQC families. In the initial first round, almost 80 PQC schemes had been submitted. This field has been narrowed down by NIST to only 15 schemes in the ongoing third round: The "Round 3 Finalists" are for digital signature algorithms (DSAs) CRYSTALS-Dilithium [7], Falcon [26] (both lattice-based), and Rainbow [23] (multivariate) as well as for public key encryption and key establishment Classic McEliece [1] (code-based), CRYSTALS-Kyber [6], NTRU [20], and Saber [9] (all lattice-based). The "Alternate Candidates" are for digital signature algorithms GeMSS [17] (multivariate), Picnic [19] (symmetric), and SPHINCS+ [5] (hash-based) as

well as for public key encryption and key establishment BIKE [3], HQC [39] (both code-based), FrodoKEM [2], NTRU Prime [10] (both lattice-based), and SIKE [31] (isogeny-based). As the above list shows, 7 out of the 15 remaining candidates belong to the family of lattice-based PQC with balanced performance profiles. Nevertheless, it is likely that NIST will standardize several of these candidates from different PQC families to provide schemes with different properties in regards to resource utilization and efficiency.

In addition to the NIST standardization efforts, the Internet Engineering Task Force (IETF) already published two Requests for Comments (RFCs) for PQC signatures: XMSS [30] and LMS [37]. Both of these schemes are also recommended by NIST to be used in particular applications such as firmware signatures [22]. As the security of hash-based signature schemes only depends on security assumptions of the underlying hash functions, they are well trusted and offer strong security guarantees even against attacks aided by quantum computers.

Since their one-time signature keys must not be reused, XMSS and LMS are stateful hash-based signature schemes. The construction of  $\mathrm{SPHINCS}^+$  eliminates the need for maintaining a state and thus it is a stateless signature scheme. Despite their strong security proofs, their adoption in everyday applications appears to be challenging mostly due to larger signatures and slow signing times.

# 2.2 Selection of Key Establishment and Signature Schemes

For the study in this work, we selected several PQC signature schemes for the evaluation of mixed certificate chains and one representative PQC key encapsulation mechanism for a complete post-quantum TLS handshake. Note that we only selected one KEM for key establishment since we are focusing on the migration towards post-quantum authentication in TLS. In turn, this reduces the dimensions of scheme combinations and allows for a clear evaluation of our migration strategy.

For the signature schemes in the certificate chain, we selected hash-based schemes, which have large signatures but small public keys, and lattice-based schemes, which have moderate key and signature sizes. Hash-based signature schemes are very robust and well trusted. Due to their small public key size and fast verification times, they can easily be used in addition to conventional signature schemes, e.g., at the root CA level even in small embedded devices. More specifically, we selected the hash-based scheme  $\mathrm{SPHINCS}^+$  from the NIST standardization process and XMSS as representative of the IETF PQC-RFCs and the two lattice-based signature schemes CRYSTALS-Dilithium and Falcon. We did not select signature schemes from other PQC families because of recent cryptanalytic progress on multivariate schemes, i.e., GeMSS and Rainbow [11], as well as Picnic [24], a post-quantum signature scheme based on symmetric cryptography and zero-knowledge proofs.

To achieve a complete PQC-based TLS 1.3 handshake we selected CRYSTALS-Kyber for key establishment - a finalist in NIST's standardization process. As a representative of lattice-based KEMs, it offers some of the smallest key sizes and can be implemented very efficiently [32]. Besides that, CRYSTALS-Kyber has already proven to be a suitable candidate for the integration into TLS in several other works [14, 44, 49]. It is also part of the PQC-CRYSTALS suite

and thus closely related to CRYSTALS-Dilithium. Consequently, it is a natural pairing for CRYSTALS-Dilithium and also fits well to the other signature schemes. Henceforth, we omit the CRYSTALS-prefix and refer to both schemes as Kyber and Dilithium. An overview of all selected schemes including key, signature, and ciphertext sizes as well as benchmark results on our experimental platforms is given in Table 2 in Section 5.1.

# 3 RELATED WORK

Since NIST started its PQC standardization process, there have been many initiatives for testing and benchmarking the proposed schemes. The  $\mathrm{SUPERCOP^2}$  toolkit integrates and benchmarks the schemes for x86-64 CPU architectures and the subprojects of the mupq-project<sup>3</sup> for various embedded platforms, such as ARM Cortex-M4 (pqm4) [32] or the more efficient Cortex-Ax processors (pqax).

The studies on integrating PQC into TLS started with the integration of lattice-based key exchange in TLS 1.2 [12] and were extended by multivariate signature schemes in [18]. The authors of [42] developed an experimental framework for the TLS 1.3 handshake which is able to emulate network connections with real conditions. Therewith, they studied the impact of connection latency, packet loss rate, and packet fragmentation on various post-quantum signature schemes and (hybrid) key exchange. The work presented in [49] further evaluates the integration of PQC under real network conditions. These works complement the previous public industry experiments by Google [13, 34] and the follow-up collaboration between Google and Cloudflare [33, 35]. While these were highly realistic experiments, they only focused on hybrid key exchange.

Considering the evaluation of post-quantum TLS on embedded systems, [14] integrated and evaluated  $\mathrm{SPHINCS^{+}}$  and Kyber on four different platforms in the TLS 1.2 handshake using the mbed TLS library, from the high performance class of ARM Cortex-A53 down to Cortex-M0+. The authors of [43] provided integrations of PQC into the industrial protocol OPC UA, which performs its TLS-like handshake using X.509 certificates for mutual authentication.

The combination of different signature schemes in the same certificate chain has been evaluated in two previous works. The authors of [48] introduced a novel post-quantum TLS variant relying on key encapsulation mechanisms for authentication - KEMTLS. They compared their handshake variant against size optimized certificate chains and KEMs resulting in combinations of multivariate, hash-based, and lattice-based signature schemes in addition to isogeny-based key establishment. The authors of [50] found that a combination of Dilithium at end entities and Falcon at CA levels outperforms the respective PQC control certificate chains in TLS 1.3 handshakes, but they did not consider post-quantum key establishment in their performance study. As NIST already declared it will only standardize one lattice-based signature scheme, we do not consider combinations of Dilithium and Falcon in our work [40].

In this work, however, we assess mixed certificate chains as part of a migration strategy towards post-quantum authentication by combining hash-based schemes at the root CA level with conventional cryptography or lattice-based schemes at subsequent levels. Furthermore, we consider two client platforms in our experiments

(x86-64 CPU and Cortex-A53) as well as client authentication in TLS 1.3, which has not been investigated in previous studies. As opposed to the existing works that combine PQC signature schemes across different certificate chain levels, we do not necessarily aim for performance improvements in terms of connection establishment time. Instead, our main goal is to explore the feasibility of our migration strategy by also taking implementation cost (code size and memory usage) into account and by evaluating the overall impact on the TLS 1.3 handshake protocol under realistic network conditions.

# 4 TOWARDS POST-QUANTUM AUTHENTICATION IN TLS 1.3

In this section, we describe our approach for the transition to post-quantum authentication in TLS 1.3 which is based on mixed certificate chains. In order to assess our proposed strategy, we also introduce the selected combinations of signature schemes.

Besides that, we briefly explain the integration of PQC into the handshake of TLS 1.3 and the corresponding integration into the cryptographic library wolfSSL.

# 4.1 Migration Strategy Based on Mixed Certificate Chains

Digital certificates play a key role in today's public key infrastructures (PKIs). They contain a public key alongside additional information related to the owner (subject) who possesses the corresponding secret key. In essence, a digital certificate ties the owner's identity to its public key via the signature of a certificate authority. X.509 certificates are the most common standard for digital certificates. They are primarily used for digital authentication in protocols like TLS, SSH, and IKEv2.

In a typical hierarchical PKI for TLS connections a trusted root CA holds a self-signed root certificate and issues certificates to ICAs. In turn, the task of ICAs is to sign other ICA or EE certificates ultimately creating a chain of trust. Validating EE certificates requires that (a) the root CA certificate is trusted and securely stored on the respective entities and that (b) all signatures in the certificate chain are verified using the public key of the issuer's certificate (see Fig. 1). In this chain of trust, the self signed root certificate serves as the main trust anchor. As a consequence, root CAs typically operate offline in high-security environments in order to protect their secret signing key. While the distribution of root CA certificates is straightforward in desktop environments, e.g., via regular software updates, it is considered a major challenge in IoT applications since IoT devices often lack appropriate software/firmware update mechanisms despite their long life spans [21, 27].

Moreover, root CA certificates typically have long validity periods, often between 10-25 years [28]. As a result, root CAs will already have to consider a transition to PQC in case their certificates expire in the near future. ICA and EE certificates, on the other hand, have much shorter validity periods (between 1-10 years) [28]. Besides that, they can be renewed via standardized mechanisms. For instance, EEs in WebPKIs, i.e., TLS servers, can automatically renew their certificates via the Automated Certificate Management Environment (ACME) [8].

Therefore, we expect the following two aspects to prevent a fast and seamless transition to post-quantum authentication in TLS:

(1) Despite the fact that root CAs need to initiate the transition to PQC in the near future, most PQC signature schemes have not received the same level of scrutiny as currently deployed public key cryptography. However, as the main trust anchor in a PKI, root CAs require fully-trusted and well-established signature schemes.

(2) Not all components of a PKI need a transition to PQC simultaneously. As authentication cannot be broken retroactively, there is no need for end entities to deploy PQC for authentication right away. In addition, certificates at higher levels, i.e., ICA or EE, can be exchanged more easily.

Out of all proposed PQC signature schemes, hash-based schemes are arguably considered most mature for real-world deployment, because (a) most of their underlying constructions, e.g., Merkle trees, have been studied for decades, (b) their security relies only on minimal assumptions, i.e., (second-)preimage resistance, and (c) stateful hash-based schemes are already specified in IETF RFCs and also recommended by NIST. As a consequence, hash-based schemes already fulfill the requirements for signature schemes at the root CA level. However, because of their slow signing times and large signature sizes it is a challenge to deploy them at other levels of a PKI especially in embedded IoT devices [14]. In addition, stateful hash-based schemes require careful state synchronization to prevent any leakage of secret key material. But since root CAs operate in high-security environments, we assume they are capable of effectively applying state management techniques, such as introduced in [38]. Stateless hash-based signature schemes, on the other hand, mitigate the drawback of state synchronization, at the cost of bigger signature sizes (see Table 2).

In order to ease the transition to post-quantum authentication in TLS, we propose the following two-step migration strategy, in which hash-based signature schemes play a key role. In the first step, we combine hash-based schemes at the root level with conventional signature schemes, e.g., ECDSA, at the subsequent levels of a hierarchical PKI. In this step, ICAs and EEs will only be required to implement the verify operation of the respective hash-based scheme. Note that we consider this only as intermediate step towards complete post-quantum authentication. As quantum computers capable of breaking currently deployed public key cryptography will not become available within the next few years, we do not require authentication to resist such attacks during this first step.

In the second step of our migration strategy, we combine hash-based schemes with lattice-based signature schemes to provide full post-quantum authentication. We consider this a valid strategy for the following three reasons:

(1) Due to the long life span of the root CA certificates deployed in the first step, a complex and time-consuming redistribution of root certificates can be avoided.

(2) More PQC signature schemes will have reached the same level of maturity as hash-based schemes by then. At the time of writing, lattice-based schemes are arguably considered most suitable for general purposes, but in case of any cryptanalytic breakthroughs alternatives will exist.

(3) Since hash-based schemes offer comparatively fast verification times, we expect to see only a negligible performance impact when combined with either conventional cryptography in the first step or lattice-based schemes in the second step of our migration strategy.

Nevertheless, in the second step, ICAs and EEs need to fully implement the respective lattice-based signature scheme in addition to the verification of hash-based signatures. As a consequence, we do not only consider TLS metrics such as handshake duration and communication size in our evaluation but also the impact of our migration strategy on code size and memory.

# 4.2 Signature Scheme Combinations

As motivated in Section 2, we selected the two hash-based signature schemes XMSS (stateful; short: XMS) and SPHINCS $^{+}$  (stateless; short:  $SP$ ), the two lattice-based schemes Dilithium (short: Dil) and Falcon (short: Fal), as well as the conventional scheme ECDSA (short: EDS) for the evaluation of our migration strategy. Moreover, we consider both performance variants of the SPHINCS $^{+}$  signature framework: its speed-optimized instantiation (short:  $Spf$ , 'f' for fast) and its size-optimized instantiation (short: SPs, 's' for small).

Since our focus is on the evaluation of post-quantum signature schemes in TLS, we are considering only two key establishment schemes, ECDHE (short:  $EDH$ ) as conventional scheme and Kyber (short:  $Kyb$ ) as representative for lattice-based post-quantum KEMs.

We chose the parameter sets of the evaluated PQC schemes to target NIST security level 1 with two exceptions: the specification of Dilithium does not offer a NIST level 1 set, instead we work with its parameter set that corresponds to security level 2; XMSS has no official NIST security level since it is not part of the NIST PQC process. For the conventional ECC schemes ECDSA and ECDHE, we are using the curve SECP256R1.

For our experiments, we considered a certificate chain length of three, which is the predominant case in current deployments of TLS (about  $40.0\%$  [49]. Since we also target client authentication, server and client are both equipped with their own device certificate and the respective certificate chain. Although mutual authentication is not commonly used in WebPKIs, several use cases for it exist outside of it, e.g., company networks and IoT applications [44]. In fact, many industry-specific protocols that rely on security features of TLS even advocate the use of mutual authentication, such as MQTT [36] and OPC UA [45].

Following our selection of signature schemes and aforementioned prerequisites, we derive two groups for our evaluation:

(1) Control: This group contains six 'regular' certificate chains containing only a single signature scheme. As a reference, we compare our migration strategy against a fully conventional certificate chain within a fully conventional TLS handshake. In order to assess the feasibility of our approach, we compare mixed certificate chains against PQC-based certificate chains that contain either only a single hash-based or a single lattice-based signature scheme.  
(2) Mixed Certificate Chain: This group presents our two-step migration strategy and contains nine combinations of signature schemes within certificate chains. We selected the three hash-based schemes (XMS, SPf, SPs) as signature schemes at the

Table 1: Evaluated scheme combinations within TLS 1.3.  

<table><tr><td></td><td colspan="3">Signature Scheme</td><td></td><td></td></tr><tr><td></td><td>Root CA</td><td>Interm. CA</td><td>End Entity</td><td>KEX</td><td>Notation4</td></tr><tr><td rowspan="6">Control</td><td>ECDSA</td><td>ECDSA</td><td>ECDSA</td><td>ECDHE</td><td>EDS-EDH</td></tr><tr><td>Dilithium</td><td>Dilithium</td><td>Dilithium</td><td>Kyber</td><td>Dil-Kyb</td></tr><tr><td>Falcon</td><td>Falcon</td><td>Falcon</td><td>Kyber</td><td>Fal-Kyb</td></tr><tr><td>XMSS</td><td>XMSS</td><td>XMSS</td><td>Kyber</td><td>XMS-Kyb</td></tr><tr><td>SPHINCS+-f</td><td>SPHINCS+-f</td><td>SPHINCS+-f</td><td>Kyber</td><td>SPf-Kyb</td></tr><tr><td>SPHINCS+-s</td><td>SPHINCS+-s</td><td>SPHINCS+-s</td><td>Kyber</td><td>SPs-Kyb</td></tr><tr><td rowspan="9">Mixed Certificate Chain</td><td>XMSS</td><td>ECDSA</td><td>ECDSA</td><td>Kyber</td><td>XMS+EDS-Kyb</td></tr><tr><td>XMSS</td><td>Dilithium</td><td>Dilithium</td><td>Kyber</td><td>XMS+Dil-Kyb</td></tr><tr><td>XMSS</td><td>Falcon</td><td>Falcon</td><td>Kyber</td><td>XMS+Fal-Kyb</td></tr><tr><td>SPHINCS+-f</td><td>ECDSA</td><td>ECDSA</td><td>Kyber</td><td>SPf+EDS-Kyb</td></tr><tr><td>SPHINCS+-f</td><td>Dilithium</td><td>Dilithium</td><td>Kyber</td><td>SPf+Dil-Kyb</td></tr><tr><td>SPHINCS+-f</td><td>Falcon</td><td>Falcon</td><td>Kyber</td><td>SPf+Fal-Kyb</td></tr><tr><td>SPHINCS+-s</td><td>ECDSA</td><td>ECDSA</td><td>Kyber</td><td>SPs+EDS-Kyb</td></tr><tr><td>SPHINCS+-s</td><td>Dilithium</td><td>Dilithium</td><td>Kyber</td><td>SPs+Dil-Kyb</td></tr><tr><td>SPHINCS+-s</td><td>Falcon</td><td>Falcon</td><td>Kyber</td><td>SPs+Fal-Kyb</td></tr></table>

4 We denote our control certificate chains as  $DSA_{Root\& ICA\& EE} - KEX$  and our mixed certificate chains as  $DSA_{Root} + DSA_{ICA\& EE} - KEX$ .

root CA level. In accordance with our two-step process, we combine XMSS and the two SPHINCS $^{+}$  instantiations with the conventional signature scheme ECDSA representing our first transitional migration step. To complete the migration to full post-quantum authentication, we subsequently combine the selected hash-based schemes with lattice-based PQC schemes (Dilithium and Falcon).

The complete list of all 15 combinations (including their abbreviated notation) is given in Table 1. We present the measurement results of these combinations in Section 5.

# 4.3 Post-Quantum TLS 1.3 Handshake

The goal of TLS is to establish an encrypted communication channel between two endpoints. Its most recent version - TLS 1.3 - was introduced in 2018 as RFC 8446 [46]. Within global TLS connections, TLS 1.3 still plays a minor role with a share of approximately only  $5.4\%$  [29]. But considering current adoption rates [47], we expect it will be the pre-dominant version by the time PQC has become state-of-the-art. As a result, we focus on TLS 1.3 in our work.

Compared to its predecessor, TLS 1.3 offers major security as well as performance improvements in its handshake protocol [46]. Legacy symmetric cryptography is no longer supported and it even mandates the use of authenticated encryption. Besides that, encryption of all handshake messages after the ServerHello message has been added. A new concept of cipher suites has also been introduced, separating authentication and key exchange mechanisms from the symmetric mechanisms protecting the established secure tunnel. Furthermore, its modular design has been improved, which facilitates the integration of new cryptographic schemes. This makes it easier to integrate PQC into the handshake of TLS 1.3, as highlighted in previous works [42, 49, 50].

Fig. 1 shows the resulting TLS 1.3 handshake after the integration of PQC. Regarding key exchange, a post-quantum KEM first

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/246e5475-1ecf-404b-8b08-1c4f65121f5c/2175556081403a36838c6c991205cc09fdc01dfd7a89f4d87e761784fa78b771.jpg)  
Figure 1: Post-quantum TLS 1.3 handshake illustrating the concept of mixed certificate chains.

needs to be transformed into an ephemeral KEX scheme as follows. The client creates an ephemeral key pair using the KEM's key generation function. Within the ClientHello message it advertises the selected KEM as part of the supported_groups extension alongside the generated KEM public key as part of the key_share extension. Having received the ClientHello message, the server performs the KEM's encapsulation operation resulting in a shared secret and the ciphertext. The server then sends the ciphertext back to the client within the key_share extension of the ServerHello message. As we require mutual authentication in our experiments, the server requests client authentication by sending a CertificateRequest message. Besides that, the server transmits its X.509 certificate chain (excluding the root CA certificate) as part of the Certificate message as well as a post-quantum signature over the handshake transcripts<sup>5</sup> within the CertificateVerify message. The client subsequently performs the KEM's decapsulation operation now sharing a secret with the server. The client authenticates the server's identity by verifying the signature and the received certificate chain, performing a total of three PQC verify operations for a chain length of three. In response to the server's CertificateRequest message, the client also sends a signature over the handshake transcript (CertificateVerify) alongside its own certificate chain (excluding the root CA certificate) within the Certificate message. By verifying the signature over

the handshake transcript and the entire certificate chain, the server authenticates the client, which completes the TLS 1.3 handshake.

# 4.4 Integration of PQC into wolfSSL

Existing integrations of PQC into TLS 1.3 libraries are aimed at desktop/server environments [33, 48, 52]. Work that targets embedded systems, on the other hand, only supports TLS 1.2 [14]. Therefore, we selected the open-source TLS library wolfSSL (v4.7.0) for our integrations of PQC because it is suitable for embedded systems and supports TLS 1.3.

WolfSSL consists of the cryptography engine wolfCrypt, which is responsible for all cryptography operations and services. As a result, the integration of PQC into wolfSSL requires: (a) to extend the wolfCrypt engine with PQC and (b) to make them accessible to wolfSSL's implementation of the TLS 1.3 handshake. We used the most recent reference implementations of the four selected NIST PQC schemes<sup>6</sup> and the latest reference implementation of XMSS<sup>7</sup>. Note that we did not make use of any architecture-specific optimizations (AVX2 and assembly) in our experiments.

Enabling PQC in the TLS handshake required to make the integrated schemes and newly defined Object Identifiers (OIDs) available in the respective modules of wolfSSL. To handle the larger key and signature size of the integrated PQC signature schemes, internal buffer sizes needed to be increased, such as MAX_X509_SIZE and

MAX_CERT_VERIFY_SIZE. Currently, wolfSSL does not support fragmentation of the CertificateVerify message for signatures larger than the maximum single record size of  $2^{14}$  B (16 kB). Therefore, we implemented a fragmentation mechanism for messages containing a signature larger than the single record size, primarily relevant for the speed-optimized variant of  $\mathrm{SPHINCS}^+$  (see Table 2).

# 5 MEASUREMENTS AND EVALUATION

We consider two types of client devices in our experiments: (i) Notebook equipped with an Intel Core i5-6300U quad-core processor running at 2.4 GHz and 8 GB of RAM; (ii) Raspberry Pi 3 Model B equipped with an ARM Cortex-A53 quad-core processor running at 1.2 GHz and 1 GB of RAM (denoted Embedded in the following). The first represents a typical client device in, e.g., company networks, whereas the latter represents an embedded client in typical IoT settings. Both devices are connected via their Ethernet interface to the local access point.

Our servers are set up as remote Azure virtual machines (Standard D2as_v4) at three different locations (West Europe, East US, East Australia). They are equipped with two virtual CPUs based on an AMD EPYC7452 processor running at 2.35 GHz and 8 GB of RAM. The remote servers are located at increasing distances to our local clients based in West Europe, as the following round-trip-time (RTT) statistics show:

- Client  $\rightarrow$  West Europe: 26.1 ms (mean RTT; hop count: 15).  
- Client  $\rightarrow$  East US:  $105\mathrm{ms}$  (mean RTT; hop count: 19).  
- Client  $\rightarrow$  East Australia: 258 ms (mean RTT; hop count: 21).

Client and Server Programs. Our two clients and three servers implement a mutually authenticated TLS 1.3 handshake using the full 1-RTT mode without pre-shared key resumption; the selected cipher suite is TLS_AES_256_GCM_SHA384. Library and programs are compiled using gcc's O3 flag. Note that we do not consider caching of intermediate certificates, as well as extensions commonly found in WebPKI settings (SCT, OCSP, CRL, SAN), since a few extra byte of certificate data do not fundamentally change handshake performance [49, 50].

Measured Parameters and Objectives. In order to evaluate the feasibility of mixed certificate chains as migration strategy for TLS 1.3 towards PQC, we conduct several time-related as well as cost-related measurements. We introduce three measurement points in our client and server programs as outlined in Fig. 1. With time to first byte (TTFB) we measure the latency a client experiences from initiating the TLS handshake to receiving the first byte of encrypted application data (excluding the initial TCP handshake). In order to assess the individual cryptographic load client and server experience during the TLS handshake, we also measure client and server connect time by observing the time when the handshake is initiated from their point of view up until sending their respective Finished message. Apart from these time-related measurements we also investigate the impact mixed certificate chains have on the following cost metrics: communication size, resulting code size of the PQC-enabled wolfSSL library, and peak memory usage of client and server programs for each of our test cases.

Table 2: Overview of evaluated cryptographic schemes including performance benchmarks on target platforms (time rounded to three significant figures).  

<table><tr><td rowspan="2">Algorithm (Parameter)</td><td rowspan="2">NIST Level</td><td rowspan="2" colspan="2">Sizes (byte)</td><td colspan="3">Performance (ms)</td></tr><tr><td>Embed.</td><td>Notebook</td><td>Server</td></tr><tr><td colspan="7">Key Encapsulation Schemes</td></tr><tr><td rowspan="2">ECDHE (SECP256R1)</td><td rowspan="2">×</td><td>sk:</td><td>32</td><td>gen:</td><td>1.52</td><td>0.0920</td></tr><tr><td>pk:</td><td>65</td><td>agmt:</td><td>4.40</td><td>0.255</td></tr><tr><td rowspan="3">Kyber [6] (Kyber512)</td><td rowspan="3">1</td><td>sk:</td><td>1632</td><td>gen:</td><td>0.572</td><td>0.0380</td></tr><tr><td>pk:</td><td>800</td><td>enc:</td><td>0.772</td><td>0.0440</td></tr><tr><td>ct:</td><td>768</td><td>dec:</td><td>0.772</td><td>0.0490</td></tr><tr><td colspan="7">Signature Schemes</td></tr><tr><td rowspan="3">ECDSA (SECP256R1)</td><td rowspan="3">×</td><td>sk:</td><td>32</td><td>gen:</td><td>1.52</td><td>0.0920</td></tr><tr><td>pk:</td><td>65</td><td>sign:</td><td>1.94</td><td>0.116</td></tr><tr><td>sig:</td><td>73</td><td>vfy:</td><td>4.85</td><td>0.285</td></tr><tr><td rowspan="3">Dilithium [7] (Dilithium-2)</td><td rowspan="3">2</td><td>sk:</td><td>2544</td><td>gen:</td><td>2.04</td><td>0.107</td></tr><tr><td>pk:</td><td>1312</td><td>sign:</td><td>11.9</td><td>0.414</td></tr><tr><td>sig:</td><td>2420</td><td>vfy:</td><td>2.21</td><td>0.121</td></tr><tr><td rowspan="3">Falcon [26] (Falcon-512)</td><td rowspan="3">1</td><td>sk:</td><td>1281</td><td>gen:</td><td>158</td><td>20.1</td></tr><tr><td>pk:</td><td>897</td><td>sign:</td><td>35.7</td><td>5.90</td></tr><tr><td>sig:</td><td>666</td><td>vfy:</td><td>0.435</td><td>0.0420</td></tr><tr><td rowspan="3">SPHINCS+ [5] (SHA-256-128s -simple)</td><td rowspan="3">1</td><td>sk:</td><td>64</td><td>gen:</td><td>473</td><td>114</td></tr><tr><td>pk:</td><td>32</td><td>sign:</td><td>3540</td><td>866</td></tr><tr><td>sig:</td><td>7856</td><td>vfy:</td><td>3.53</td><td>0.876</td></tr><tr><td rowspan="3">SPHINCS+ [5] (SHA-256-128f -simple)</td><td rowspan="3">1</td><td>sk:</td><td>64</td><td>gen:</td><td>7.33</td><td>1.75</td></tr><tr><td>pk:</td><td>32</td><td>sign:</td><td>183</td><td>43.3</td></tr><tr><td>sig:</td><td>17,088</td><td>vfy:</td><td>10.2</td><td>2.46</td></tr><tr><td rowspan="3">XMSS [30] (XMSS-SHA2 -10-256)</td><td rowspan="3">-9</td><td>sk:</td><td>36</td><td>gen:</td><td>11,300</td><td>2190</td></tr><tr><td>pk:</td><td>64</td><td>sign:</td><td>50.1</td><td>9.70</td></tr><tr><td>sig:</td><td>2500</td><td>vfy:</td><td>6.49</td><td>1.20</td></tr></table>

Notation: secret key (sk), public key (pk), ciphertext (ct), signature (sig), key generation (gen), key agreement (agmt), encapsulation (enc), decapsulation (dec), sign (sign), verify (vfy).  
9 Since XMSS is not part of NIST's PQC standardization process, it does not have an official NIST security level.

In our measurements, the conventional use case EDS-EDH serves as baseline for the comparison between mixed certificate chains and other evaluated control certificate chains. Note that with our time-related measurements we do not expect to see performance improvements compared to the conventional and PQC-based control use cases, instead we aim to assess the feasibility of our approach as practical migration strategy towards enabling post-quantum authentication for TLS.

# 5.1 Standalone Performance of Evaluated Cryptographic Primitives

At first, we evaluated standalone performance characteristics for the signature and key establishment algorithms used in this work. We modified wolfCrypt's internal benchmark tool to integrate the newly added PQC schemes. Table 2 shows the averaged benchmark results on the three experimental platforms. In addition, we report the size characteristics of all evaluated schemes: key size and ciphertext/signature size. Note that for the ECC schemes (ECDHE and

ECDSA), we enabled wolfSSL's optimized implementation based on its multi-precision math library.

Key Establishment Schemes. All three functions of the post-quantum KEM Kyber (key generation, encapsulation, and decapsulation) outperform ECDHE on every platform. In fact, ECDHE's key agreement is slower by at least a factor of five. As a result, Kyber's comparatively small public key and ciphertext sizes ( $\leq 1\mathrm{kB}$ ) and fast performance make it a promising PQC scheme.

Signature Schemes. As expected, the two lattice-based signature schemes Dilithium and Falcon perform better than their three hash-based counterparts on all platforms. In all evaluated hash-based schemes, the signing operation is very expensive. For example, a single signing operation takes about  $3.5\mathrm{s}$  using the size-optimized  $\mathrm{SPHINCS^{+}}$  (SPs) instantiation on the embedded target compared to only  $1.9\mathrm{ms}$  with ECDSA. Considering verification, all hash-based schemes are within an acceptable range, whereas Dilithium and Falcon even outperform ECDSA.

Besides that, we observe that ECDSA has faster signing operations than verification as opposed to the two lattice-based schemes, where verification is considerably faster than signing. Since verification is required more often in a typical TLS handshake, we expect to see a feasible performance in case client or server make use of a lattice-based signature scheme.

Nevertheless, this benchmark shows that PQC signature schemes will generally affect the performance of TLS handshakes more than PQC key establishment (in case of fast lattice-based KEMs). Note that in signature schemes, key generation is required only in case a new long-term signing key pair needs to be generated.

# 5.2 Connection Establishment Times

For each of the two client devices (Notebook and Embedded) and each of the 15 certificate chain test cases (9 mixed and 6 control certificate chains), we perform 1000 TLS 1.3 handshakes with each of the three remote servers. In addition, we perform the same experiment in a local network, where the embedded device acts as client and the notebook as server. This local experiment allows us to better analyze the impact of the actual cryptographic operations without hardly any network latency (mean RTT: 0.919 ms). In the following, we focus our analysis on median TTFB since it includes all operations related to server as well as client authentication.

Local Server. Fig. 2 shows the results of our local experiment. The control combinations  $EDS-EDH$  and  $Dil-Kyb$  show the best performance with median TTFB at  $29.7\mathrm{ms}$  for the former and  $30.0\mathrm{ms}$  for the latter. Nevertheless, combining hash-based signature schemes with ECDSA - as part of the first step in our migration strategy - shows very promising results. Compared to the conventional control case  $EDS-EDH$  the increase in median TTFB remains feasible, especially in the following two combinations:  $SPs+EDS-Kyb$  (+4.64 ms) and  $XMS+EDS-Kyb$  (+5.57 ms).

Considering the final step of our strategy, we observe a similar small increase in median TTFB. In that case, the fastest two PQC-only mixed certificate chains are:  $XMS + Dil - Kyb$  with an increase of  $+4.69 \mathrm{~ms}$  and  $SPs + Dil - Kyb$  with an increase of  $+4.41 \mathrm{~ms}$ , which is also the smallest increase of all evaluated mixed certificate chains in this setting.

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/246e5475-1ecf-404b-8b08-1c4f65121f5c/241237b18448c2fb77cd6f80e43650d429979812d6614096c13b1c4a5222b4e2.jpg)  
Figure 2: Time measurements in the local setting (median times in ms; error bars for 25th and 75th percentile): Embedded  $\rightarrow$  Notebook.

Furthermore, our approach of using  $\mathrm{SPHINCS^{+}}$  only at the root CA level gives a significant improvement compared to certificate chains from the control group that use  $\mathrm{SPHINCS^{+}}$  across the entire chain. In fact, we observe an average decrease in TTFB of  $79.9\%$  in case of  $SPf$ -Kyb and  $99.0\%$  in case of  $SPs$ -Kyb. The slow handshake times in the pure  $\mathrm{SPHINCS^{+}}$  settings are largely due to the slow signing operation of the two particular  $\mathrm{SPHINCS^{+}}$  signature schemes (see Table 2), especially in case of  $SPs$ -Kyb where we experienced a median TTFB of  $4.48\mathrm{s}$ .

Remote Servers. Next, we analyze our mixed certificate chains under realistic network conditions where our two client devices connect to the aforementioned remote servers over a public network. Fig. 3 shows the six handshake related time measurements of this experiment. Despite the increase in message sizes due to larger certificates, signatures, and ciphertexts we see a success rate of  $100\%$  in all performed handshake experiments. Note that we do not report measurements for the following three hash-based control combinations: SPf-Kyb, SPs-Kyb, and XMS-Kyb. As we showed in the local network setting  $\mathrm{SPHINCS^{+}}$ -only certificate chains are impractical for most applications, because of their slow handshake times. In case of a certificate chain purely based on XMSS, we do not trust embedded clients and load-balanced server farms to securely manage the state of XMSS private keys.

Before we assess the individual impact of our two-step migration strategy, we look at the general feasibility of the evaluated mixed certificate chains for TLS 1.3. We observe a feasible increase in median TTFB across all nine evaluated mixed certificate chains compared to the ECC-based control handshake (EDS-EDH). For connections to the server located in West Europe, this increase is  $+12.4\%$  (Notebook) and  $+14.4\%$  (Embedded). The same holds true for connections to the server in East US:  $+2.77\%$  (Notebook) and  $+3.66\%$  (Embedded). As expected, the increase becomes even less significant when connecting to the server located in East Australia:  $+1.52\%$  (Notebook) and  $+1.06\%$  (Embedded). This demonstrates that the impact of individual cryptographic operations on all reported connection establishment times decreases with longer client-server distances due to the higher round-trip times. As a consequence, we focus the subsequent evaluation of time-related

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/246e5475-1ecf-404b-8b08-1c4f65121f5c/3b6fc91de768a74c98802dba718c0436d9100f98c393113b2b97e1e662629d24.jpg)  
(a) Notebook (West Europe)  $\rightarrow$  Server (West Europe).

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/246e5475-1ecf-404b-8b08-1c4f65121f5c/337e8a8421c78359f1304906deee94072b0b4e9e2b110d275d029b4472fdcc63.jpg)  
(b) Embedded (West Europe)  $\rightarrow$  Server (West Europe).

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/246e5475-1ecf-404b-8b08-1c4f65121f5c/ea2a0b850df1c33346d4326264fe4a51baa986f9f1e11d480c1b5008368a302d.jpg)  
(c) Notebook (West Europe)  $\rightarrow$  Server (East US).

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/246e5475-1ecf-404b-8b08-1c4f65121f5c/ec4c9611951b5e1b2fe45dac7c41fe5910ba452d3a9560c9a6df8327f5b5bbcd.jpg)  
(d) Embedded (West Europe)  $\rightarrow$  Server (East US).

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/246e5475-1ecf-404b-8b08-1c4f65121f5c/19c55b03935af54d6d9d24e6bbebe2b7837c011af83a2ee24983ecb007d0197d.jpg)  
(e) Notebook (West Europe)  $\rightarrow$  Server (East Australia).

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/246e5475-1ecf-404b-8b08-1c4f65121f5c/53656aa6ac3067fda91b8cc23b22c6ef65e15bbae46a04371c8ced1cf082ed2f.jpg)  
Figure 3: Time measurements under realistic network conditions at increasing client-server distances (median times in ms; error bars for 25th and 75th percentile).  
(f) Embedded (West Europe)  $\rightarrow$  Server (East Australia).

handshake measurements when connecting to servers located in West Europe (Figs. 3a and 3b) and East US (Figs. 3c and 3d).

In case the notebook connects to the server located in West Europe (Fig. 3a), we observe the smallest increase in median TTFB compared to  $EDS-EDH$  with mixed certificate chains using ECDSA at ICA and EE level—the first step of our proposed strategy. Because of their comparatively small certificate chain sizes (see Table 5 in Appendix A), fast conventional signing operation for handshake signatures, and balanced verify operations, the combinations  $SPs+EDS-Kyb (+5.09\mathrm{ms})$  and  $XMS+EDS-Kyb (+5.27\mathrm{ms})$  seem promising transitional candidates, as in the local setting. Regarding the final step towards complete post-quantum security, the combination  $XMS+Dil-Kyb$  shows the fastest TTFB with an increase of

+7.99 ms. For both migration steps, we observe the same behavior when connecting to the server in East US (Fig. 3c).

We find similar results in case the embedded device acts as the client. Again, the mixed certificate chains of the first migration step (hash-based schemes combined with ECDSA) show a feasible median TTFB compared to the conventional control combination  $EDS$ - $EDH$  when connecting to the server based in West Europe (Fig. 3b):  $XMS + EDS - Kyb$ $(+12.9\mathrm{ms})$  and  $SPs + EDS - Kyb$ $(+15.7\mathrm{ms})$ .

In the final step of our strategy, the combination  $XMS + Dil - Kyb$  even outperforms EDS-EDH ( $-5.39\mathrm{ms}$ ). We attribute this behavior to scheme dependent computational fluctuations, especially in case of Dilithium [32], as well as higher traffic load caused by larger message sizes as indicated by the error bars in Fig. 3. These findings are also replicated for the server based in East US (Fig. 3d).

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/246e5475-1ecf-404b-8b08-1c4f65121f5c/6deadd6fe74d7b96ec8e264879cd2dad74745f1a81dc2021512b44483708a2c9.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/246e5475-1ecf-404b-8b08-1c4f65121f5c/36519ffa9fb4fee715cb7d4d1e7fd0698ca93b6b155e5b89b9e330419c90b015.jpg)  
Figure 4: Total handshake size vs. time to first byte of evaluated scheme combinations (KEX omitted for readability).

# 5.3 Communication Size

Fig. 4 shows the size of all messages that client and server exchange during their handshake (total handshake size) in contrast to median TTFB. In all evaluated test cases, we observe an increase in communication size as a result of the significant increase in certificate chain size (see Table 5 in Appendix A) and, to a lesser degree, as a result of larger signatures and key exchange material (see Table 2).

In addition to its promising TTFB, the scheme combination  $XMS + EDS - Kyb$  of our first migration step leads to the smallest total handshake size (10.1 kB) among all investigated mixed certificate chains. On the other hand, our three combinations containing the SPHINCS+ variant  $Spf$  at the root CA level show the highest total handshake sizes with a minimum of 39.4 kB ( $Spf + EDS - Kyb$ ) up to 54.2 kB ( $Spf + Dil - Kyb$ ).

Regarding the mixed certificate chains that present our final migration step, the combination  $XMS + Fal - Kyb$  has the lowest total

Table 3: Total code size of wolfSSL library for evaluated scheme combinations (reported in kB; rounded to three significant figures).  

<table><tr><td rowspan="2">Algorithm Combination</td><td colspan="3">Embedded</td><td colspan="3">Notebook</td></tr><tr><td>Code Size (kB)</td><td>Overhead (kB)</td><td>Δ (%)</td><td>Code Size (kB)</td><td>Overhead (kB)</td><td>Δ (%)</td></tr><tr><td>EDS-EDH</td><td>393</td><td>—</td><td>—</td><td>377</td><td>—</td><td>—</td></tr><tr><td>Dil-Kyb</td><td>633</td><td>240</td><td>+61.2</td><td>484</td><td>107</td><td>+28.5</td></tr><tr><td>Fal-Kyb</td><td>727</td><td>334</td><td>+85.1</td><td>569</td><td>192</td><td>+51.0</td></tr><tr><td>XMS(+EDS)-Kyb</td><td>602</td><td>209</td><td>+53.2</td><td>448</td><td>71.5</td><td>+19.0</td></tr><tr><td>XMS+Dil-Kyb</td><td>649</td><td>257</td><td>+65.3</td><td>503</td><td>126</td><td>+33.5</td></tr><tr><td>XMS+Fal-Kyb</td><td>743</td><td>350</td><td>+89.2</td><td>588</td><td>211</td><td>+56.0</td></tr><tr><td>SPf(+EDS)-Kyb</td><td>607</td><td>215</td><td>+54.6</td><td>457</td><td>79.7</td><td>+21.2</td></tr><tr><td>SPf+Dil-Kyb</td><td>655</td><td>262</td><td>+66.8</td><td>511</td><td>134</td><td>+35.7</td></tr><tr><td>SPf+Fal-Kyb</td><td>748</td><td>356</td><td>+90.6</td><td>596</td><td>219</td><td>+58.2</td></tr><tr><td>SPs(+EDS)-Kyb</td><td>607</td><td>214</td><td>+54.6</td><td>456</td><td>79.4</td><td>+21.1</td></tr><tr><td>SPs+Dil-Kyb</td><td>654</td><td>262</td><td>+66.7</td><td>511</td><td>134</td><td>+35.5</td></tr><tr><td>SPs+Fal-Kyb</td><td>748</td><td>355</td><td>+90.6</td><td>596</td><td>219</td><td>+58.1</td></tr></table>

handshake size with  $16.1\mathrm{kB}$ . The combination  $XMS + Dil - Kyb$ , however, has a slightly larger total handshake size of  $24.8\mathrm{kB}$ , which is virtually the same as the purely Dilithium-based combination  $Dil - Kyb$  ( $24.7\mathrm{kB}$ ), but compared to  $XMS + Fal - Kyb$  it has shown a more promising median TTFB in our time-related measurements.

# 5.4 Code Size

We compiled wolfSSL as static library for each of our test cases and linked it with the corresponding client or server programs. To allow for a fair comparison of the libraries' code size we only enabled the cryptographic operations relevant for the respective test case.

In Table 3, we report the code size of the wolfSSL library for each of our client devices and all 15 scheme combinations. Note that ECC, i.e., ECDSA and ECDHE, is mandatory when building wolfSSL as TLS 1.3 client or server; therefore, its functionality is included in all of the libraries. Nevertheless, we limit the impact of ECC on the resulting code size by only enabling the required elliptic curve SECP256R1. Other configuration options that we require in all library builds are the relevant symmetric ciphers, hash functions, and TLS 1.3 functionality including X.509 certificate handling; we disable all other non-relevant options. As we built the library optimized for speed (-O3) rather than size, we observe larger code sizes than that of typical embedded libraries ( $\leq 100\mathrm{kB}$ ) [14]. We report total code size consisting of data, bss, and text sections. Due to the different platforms of our client devices (Cortex-A53 vs. Core i5) the code size of our libraries varies. However, we are more interested in the relative impact our mixed certificate chains have on final code size rather than absolute size. Besides that, most of the code size will end up in static flash memory, which is typically not a limiting factor even in embedded systems.

On both client platforms, the integration of hash-based signature schemes and Kyber leads to the smallest overhead in code size, which automatically enables combinations of the initial migration step; with XMSS having the lowest impact:  $53.2\%$  (Embedded) and

Table 4: Peak memory usage of client program on our embedded platform for evaluated scheme combinations (reported in kB; rounded to three significant figures).  

<table><tr><td rowspan="2" colspan="2">Algorithm Combination</td><td colspan="4">Client: Embedded</td></tr><tr><td>heap</td><td>stack</td><td>total</td><td>Δ (%)</td></tr><tr><td rowspan="6">Control</td><td>EDS-EDH</td><td>107</td><td>62.8</td><td>170</td><td>-</td></tr><tr><td>Dil-Kyb</td><td>128</td><td>111</td><td>240</td><td>+41.2</td></tr><tr><td>Fal-Kyb</td><td>119</td><td>102</td><td>221</td><td>+30.2</td></tr><tr><td>XMS-Kyb</td><td>122</td><td>63.5</td><td>186</td><td>+9.49</td></tr><tr><td>SPf-Kyb</td><td>167</td><td>61.3</td><td>228</td><td>+34.4</td></tr><tr><td>SPs-Kyb</td><td>129</td><td>61.9</td><td>191</td><td>+12.4</td></tr><tr><td rowspan="9">Mixed Certificate Chain</td><td>XMS+EDS-Kyb</td><td>115</td><td>63.3</td><td>178</td><td>+5.19</td></tr><tr><td>XMS+Dil-Kyb</td><td>129</td><td>111</td><td>240</td><td>+41.4</td></tr><tr><td>XMS+Fal-Kyb</td><td>119</td><td>102</td><td>221</td><td>+30.2</td></tr><tr><td>SPf+EDS-Kyb</td><td>131</td><td>68.3</td><td>199</td><td>+17.2</td></tr><tr><td>SPf+Dil-Kyb</td><td>142</td><td>111</td><td>253</td><td>+49.0</td></tr><tr><td>SPf+Fal-Kyb</td><td>135</td><td>102</td><td>236</td><td>+39.3</td></tr><tr><td>SPs+EDS-Kyb</td><td>119</td><td>63.3</td><td>182</td><td>+7.43</td></tr><tr><td>SPs+Dil-Kyb</td><td>133</td><td>111</td><td>244</td><td>+43.7</td></tr><tr><td>SPs+Fal-Kyb</td><td>126</td><td>102</td><td>227</td><td>+34.0</td></tr></table>

$19.0\%$  (Notebook). As signing operations of hash-based schemes are not required on client and server side in our approach, the resulting code size can be decreased further by only implementing the corresponding verification operation. As Kyber and Dilithium use wolfSSL's implementation of SHA3, combining hash-based signature schemes with Dilithium for a post-quantum secure TLS handshake leads to acceptable overhead. In case of the embedded device, code size increases in average by another  $12.1\%$  and in case of the notebook by another  $14.5\%$ . Due to Falcon's larger overall code size its impact is higher when combined with hash-based schemes from the first migration step, with an average additional increase of  $36.0\%$  (Embedded) and  $37.0\%$  (Notebook).

As servers are typically equipped with sufficient amount of memory, we enable all cryptographic algorithms relevant for our test cases in the server's library — resulting in a total code size of  $798\mathrm{~kB}$ .

# 5.5 Peak Memory Usage

We use Valgrind's massif tool<sup>10</sup> to measure peak heap and stack usage of our client and server programs for each mixed certificate chain and control group setting. Heap usage is mostly affected by dynamic memory allocations related to buffers for sending messages. Due to larger certificate chain sizes sent in the Certificate message as well as larger signatures sent in the CertificateVerify message, we see an increase in peak heap usage across all test cases on all platforms. Other notable allocations are related to loading the private key of the corresponding signature scheme, the DER-decoded certificate chain, the cryptographic material related to the ephemeral key exchange scheme, and other smaller wolfSSL context buffers. As a result, combinations of hash-based signature schemes

and ECDSA, which are a part of our first migration step, show the smallest increase in peak heap usage benefiting from small public keys and signatures of ECDSA. Regarding our second migration step, the combination of hash-based schemes and Dilithium leads to the highest increase in heap usage because of Dilithium's larger keys and signature sizes with an average increase of  $39.9\%$  across all platforms compared to the control combination EDS-EDH.

Note that peak stack usage is not influenced by the size of the cryptographic material. Instead, it depends largely on the implementation of the underlying hard mathematical problem. In our analysis, we observe the highest peak stack usage when Dilithium is used in the TLS 1.3 handshake. Nevertheless, we expect future implementations of standardized PQC schemes to offer size-optimized implementations potentially reducing their stack usage.

However, as heap and stack both reside on RAM, it is very important to achieve an overall low memory consumption for both since this is typically a scarce resource - especially on embedded systems. Table 4 shows the results of our memory analysis for the embedded client. Peak memory usage of all our 15 test cases is below  $256\mathrm{kB}$  and hence within acceptable range of typical embedded systems. For our memory analysis of the client program on the notebook and server program see Table 6 in Appendix A.

# 5.6 Migration Strategy

We show that our proposed migration strategy based on mixed certificates is feasible in TLS 1.3. The combination of hash-based signature schemes, especially XMSS, with conventional ECDSA as the first step in our migration strategy gives promising results. On both evaluated client platforms XMS+EDS-Kyb shows fast connection establishment times, lowest overhead in communication and code size, as well as lowest memory usage of all evaluated mixed certificate chains. In case state management is not desired at the root CA level,  $SPs + EDS - Kyb$  is another well-balanced alternative, with similar results in time to first byte, code size, and memory usage but larger communication overhead.

Considering the final step in our migration strategy, we observe that the scheme combination  $XMS + Dil - Kyb$  is feasible for both client devices - even outperforming the control combination  $EDS - EDH$  on the embedded device regarding TTFB. It also comes with acceptable overhead in code size; however, its impact on RAM is significant due to the high peak stack usage of Dilithium's reference implementation. Nevertheless, we expect that future implementations of Dilithium will offer stack optimized implementations. Alternatively, the combination  $XMS + Fal - Kyb$  leads to slightly higher connection establishment times but they are still tolerable for short-lived TLS connections. Yet, it offers a smaller communication size and a lower peak memory usage compared to  $XMS + Dil - Kyb$ .

While other scheme combinations can be used in our migration strategy, we see a combination of hash- and lattice-based schemes favorable for the following two reasons:

(1) Hash-based schemes at the root CA level already offer conservative security against current as well as future quantumcomputer attacks. They have been analyzed for decades and are based only on minimal security assumptions. Furthermore, stateful hash-based schemes are the first PQC schemes to be specified in form of an IETF RFC.

(2) While lattice-based schemes are still fairly new and thus less tested, they have arguably attracted the most attention in academia over the last few years. Their balanced performance characteristics make them promising candidates for standardization.

# 6 CONCLUSION

In this paper, we presented a novel two-step migration strategy towards upcoming standards of PQC signature schemes based on the concept of mixed certificate chains. In a first intermediate step, we combined trusted hash-based signature schemes at the root CA level with the conventional scheme ECDSA to prepare for a seamless transition to PQC-based authentication in TLS. The final migration step aims for complete post-quantum security, where we evaluated the combination of hash-based signature schemes at the root CA level with lattice-based schemes at the ICA and EE level alongside the post-quantum KEM Kyber. In fact, using hash-based signature schemes only at the root CA level allows us to alleviate most of their drawbacks: slow signing performance, large signatures, and state management in case of XMSS.

Considering the first step of our proposed strategy, the combination  $XMS + EDS - Kyb$  showed promising results on both our client devices (Notebook and Embedded) with feasible connection establishment times, lowest overhead in communication and code size, as well as lowest memory usage of all evaluated mixed certificate chains. Moreover, XMSS is already specified in an IETF RFC and recommended by NIST as well as other standardization bodies.

The PQC-only combination  $XMS + Dil - Kyb$  displayed promising results as part of the final migration step. The measured time to first byte is feasible for both client platforms and has acceptable overhead in code size. Its impact on RAM, however, is significantly higher compared to other evaluated scheme combinations.

Furthermore, the reported results complement existing experimental studies [48-50]: We evaluated the impact of PQC signature schemes and PQC key establishment on the TLS 1.3 handshake by working with current round three reference implementations and by assessing mutual authentication under real network conditions.

While we focused on the network protocol TLS 1.3 in this work, it is of interest to investigate the impact of our proposed migration steps on other protocols, such as SSH or IKEv2/IPsec, in future work. We hope our practical results facilitate research into the concept of mixed certificate chains and ease the migration towards the next generation of cryptography.

# ACKNOWLEDGMENTS

Partially funded by the German Federal Ministry of Education and Research (BMBF) under the project "FLOQ" (ID 16KIS1074). In addition, we gratefully acknowledge support by the German Federal Ministry of Education and Research and the Hessian Ministry of Higher Education, Research, Science and the Arts within their joint support of the National Research Center for Applied Cybersecurity ATHENE. We also thank Efstathia Katsigianni, Evangelos Karatsiolis, Johannes Roth, and Enrico Thomae for their helpful discussions and Shaker Aljallad for his implementation contributions.

# REFERENCES

[1] Martin R. Albrecht, Daniel J. Bernstein, Tung Chuo, Carlos Cid, Jan Gilcher, Tanja Lange, Varun Maram, Ingo von Maurich, Rafael Miscozki, Ruben Niederhagen, Kenneth G. Paterson, Edoardo Persichetti, Christiane Peters, Peter Schwabe, Nicolas Sendrier, Jakub Szefer, Cen Jung Tjhai, Martin Tomlinson, and Wen Wang. 2020. Classic McEliece: conservative code-based cryptography. NIST PQC standardization: Round 3.  
[2] Erdem Alkim, Joppe W. Bos, Léo Ducas, Patrick Longa, Ilya Mironov, Michael Naehrig, Valeria Nikolaenko, Chris Peikert, Ananth Raghunathan, and Douglas Stebila. 2020. FrodoKEM: Learning With Errors Key Encapsulation. NIST PQC standardization: Round 3.  
[3] Nicolas Aragon, Paulo S. L. M. Barreto, Slim Betteaib, Loic Bidoux, Olivier Blazy, Jean-Christophe Deneuville, Philippe Gaborit, Santosh Ghosh, Shay Gueron, Tim Guneysu, Carlos Aguilar Melchor, Rafael Misoczki, Edoardo Persichetti, Nicolas Sendrier, Jean-Pierre Tillich, Valentin Vasseur, and Gilles Zémor. 2020. BIKE: Bit Flipping Key Encapsulation. NIST PQC standardization: Round 3.  
[4] Frank Arute et al. 2019. Quantum supremacy using a programmable superconducting processor. Nature 574, 7779 (2019), 505-510.  
[5] Jean-Philippe Aumasson, Daniel J. Bernstein, Ward Beullens, Christoph Dobraunig, Maria Eichlseder, Scott Fluhrer, Stefan-Lukas Gazdag, Andreas Hülsing, Panos Kampanakis, Stefan Köbl, Tanja Lange, Martin M. Lauridsen, Florian Mendel, Ruben Niederhagen, Christian Rechberger, Joost Rijneveld, Peter Schwabe, and Bas Westerbaan. 2020. SPHINCS<sup>+</sup>: Submission to the NIST postquantum project. NIST PQC standardization: Round 3.  
[6] Roberto Avanzi, Joppe Bos, Léo Ducas, Eike Kiltz, Tancrede Lepoint, Vadim Lyubashevsky, John M. Schank, Peter Schwabe, Gregor Seiler, and Damien Stehlé. 2020. CRYSTALS-Kyber. NIST PQC standardization: Round 3.  
[7] Shi Bai, Léo Ducas, Eike Kiltz, Tancrede Lepoint, Vadim Lyubashevsky, Peter Schwabe, Gregor Seiler, and Damien Stehlé. 2020. CRYSTALS-Dilithium. NIST PQC standardization: Round 3.  
[8] Richard Barnes, Jacob Hoffman-Andrews, Daniel McCarney, and James Kasten. 2019. Automatic Certificate Management Environment (ACME). RFC 8555.  
[9] Andrea Basso, Jose Maria Bermudo Mera, Jan-Pieter D'Anvers, Angshuman Karmakar, Sujoy Sinha Roy, Michiel Van Beirendonck, and Frederik Vercauteren. 2020. Saber: Mod-LWR based KEM. NIST PQC standardization: Round 3.  
[10] Daniel J. Bernstein, Billy Bob Brumley, Ming-Shing Chen, Chitchanok Chuengsatsup, Tanja Lange, Adrian Marotzke, Bo-Yuan Peng, Nicola Tuveri, Christine van Vredendaal, and Bo-Yin Yang. 2020. NTRU Prime. NIST PQC standardization: Round 3.  
[11] Ward Beullens. 2021. Improved Cryptanalysis of UOV and Rainbow. In Advances in Cryptology - EUROCRYPT 2021, Anne Canteaut and François-Xavier Standaert (Eds.). Springer, Cham, 348-373.  
[12] Joppe W. Bos, Craig Costello, Michael Naehrig, and Douglas Stebila. 2015. Post-Quantum Key Exchange for the TLS Protocol from the Ring Learning with Errors Problem. In 2015 IEEE Symposium on Security and Privacy. IEEE, 553–570.  
[13] Matt Braithwaite. 2016. Experimenting with Post-Quantum Cryptography. https://security.googleblog.com/2016/07/experimenting-with-post-quantum.html  
[14] Kevin Bürstinghaus-Steinbach, Christoph Krauß, Ruben Niederhagen, and Michael Schneider. 2020. Post-Quantum TLS on Embedded Systems: Integrating and Evaluating Kyber and SPHINCS+ with Mbed TLS. In Asia Conference on Computer and Communications Security (ASIA CCS '20). ACM, 841–852.  
[15] BSI. 2020. Migration zu Post-Quanten-Kryptografie. https://www.bsi.bund.de/SharedDocs/Downloads/DE/BSI/Krypto/Post-Quanten-Kryptografie Handlungsempfehlungen des BSI; available only in German.  
[16] Matt Campagna and Eric Crockett. 2021. Hybrid Post-Quantum Key Encapsulation Methods (PQ KEM) for Transport Layer Security 1.2 (TLS). Internet-Draft draft campagna-tls-bike-sike-hybrid-06. IETF. https://datatracker.ietf.org/doc/html/ draft-campagna-tls-bike-sike-hybrid-06 Work in progress.  
[17] Antoine Casanova, Jean-Charles Faugère, Gilles Macario-Rat, Jacques Patarin, Ludovic Perret, and Jocelyn Ryckeghem. 2020. GeMSS: A Great Multivariate Short Signature. NIST PQC standardization: Round 3.  
[18] Yun-An Chang, Ming-Shing Chen, Jong-Shian Wu, and Bo-Yin Yang. 2014. Postquantum SSL/TLS for Embedded Systems. In Service-Oriented Computing and Applications. IEEE, 266-270.  
[19] Melissa Chase, David Derler, Steven Goldfeder, Daniel Kales, Jonathan Katz, Vladimir Kolesnikov, Claudio Orlandi, Sebastian Ramacher, Christian Rechberger, Daniel Slamanig, Xiao Wang, and Greg Zaverucha. 2020. The Picnic Signature Algorithm. NIST PQC standardization: Round 3.  
[20] Cong Chen, Oussama Danba, Jeffrey Hoffstein, Andreas Hülsing, Joost Rijneveld, John M. Schank, Tsunekazu Saito, Peter Schwabe, William Whyte, Keita Xagawa, Takashi Yamakawa, and Zhenfei Zhang. 2020. NTRU. NIST PQC standardization: Round 3.  
[21] Veronica Combs. 2020. Expiring security certificates may start shutting down IoT devices. https://www.techrepublic.com/article/expiring-security-certificates-may-start-shutting-down-iot-devices/  
[22] David A. Cooper, Daniel C. Apon, Quynh H. Dang, Michael S. Davidson, Morris J. Dworkin, and Carl A. Miller. 2020. Recommendation for Stateful Hash-Based

Signature Schemes: NIST Special Publication 800-208. NIST.  
[23] Jintai Ding, Ming-Shing Chen, Matthias Kannwischer, Jacques Patarin, Albrecht Petzoldt, Dieter Schmidt, and Bo-Yin Yang. 2020. Rainbow. NIST PQC standardization: Round 3.  
[24] Itai Dinur. 2021. Cryptanalytic Applications of the Polynomial Method for Solving Multivariate Equation Systems over GF(2). In Advances in Cryptology - EUROCRYPT 2021, Anne Canteaut and François-Xavier Standaert (Eds.). Springer, Cham, 374-403.  
[25] ETSI. 2020. Quantum-Safe Cryptography (QSC). https://www.etsi.org/technologies/quantum-safe-cryptography  
[26] Pierre-Alain Fouque, Jeffrey Hoffstein, Paul Kirchner, Vadim Lyubashevsky, Thomas Pornin, Thomas Prest, Thomas Ricosset, Gregor Seiler, William Whyte, and Zhenfei Zhang. 2020. Falcon: Fast-Fourier Lattice-based compact signatures over NTRU. NIST PQC standardization: Round 3.  
[27] Oscar Garcia-Morchon, Sandeep Kumar, and Mohit Sethi. 2019. Internet of Things (IoT) Security: State of the Art and Challenges. RFC 8576.  
[28] Scott Helme. 2020. The Impending Doom of Expiring Root CAs and Legacy Clients. https://scotthelme.co.uk/impending-doom-root-ca-expiring-legacy-clients/  
[29] Ralph Holz, Johanna Amann, Abbas Razaghpanah, and Narseo Vallina-Rodriguez. 2019. The Era of TLS 1.3: Measuring Deployment and Use with Active and Passive Methods. CoRR abs/1907.12762 (2019).  
[30] Andreas Hülsing, Denis Butin, Stefan-Lukas Gazdag, Joost Rijneveld, and Aziz Mohaisen. 2018. XMSS: Extended Merkle Signature Scheme. RFC 8391.  
[31] David Jao, Reza Azarderakhsh, Matthew Campagna, Craig Costello, Luca De Feo, Basil Hess, Aaron Hutchinson, Amir Jalali, Koray Karabina, Brian Koziel, Brian LaMacchia, Patrick Longa, Michael Naehrig, Geovandro Pereira, Joost Renes, Vladimir Soukharev, and David Urbanik. 2020. Supersingular Isogeny Key Encapsulation. NIST PQC standardization: Round 3.  
[32] Matthias J. Kannwischer, Joost Rijnneveld, Peter Schwabe, and Ko Stoffelen. 2019. qpm4: Testing and Benchmarking NIST PQC on ARM Cortex-M4. Cryptology ePrint Archive, Report 2019/844.  
[33] Kris Kwiatkowski and Luke Valenta. 2019. The TLS Post-Quantum Experiment. https://blog.cloudflare.com/the-tls-post-quantum-experiment/  
[34] Adam Langley. 2018. Post-quantum confidentiality for TLS. https://www.imperialviolet.org/2018/04/11/pqconfths.html  
[35] Adam Langley. 2019. Real-world measurements of structured-lattices and supersingular isogenies in TLS. https://www.imperialviolet.org/2019/10/30/pqsivssl.html  
[36] Federico Maggi, Rainer Vosseler, and Davide Quarte. 2018. The Fragility of Industrial IoT's Data Backbone: Security and Privacy Issues in MQTT and CoAP Protocols. https://documents.trendmicro.com/assets/white_papers/wp-the-fragility-of-industrial-IoTs-data-backbone.pdf  
[37] David McGrew, Michael Curcio, and Scott Fluhrer. 2019. Leighton-Micali Hash-Based Signatures. RFC 8554.  
[38] David McGrew, Panos Kampanakis, Scott Fluhrer, Stefan-Lukas Gazdag, Denis Butin, and Johannes Buchmann. 2016. State Management for Hash-Based Signatures. In Security Standardisation Research, Lidong Chen, David McGrew, and Chris Mitchell (Eds.). Springer, 244-260.  
[39] Carlos Aguilar Melchor, Nicolas Aragon, Slim Bettaieb, Loic Bidoux, Olivier Blazy, Jurjen Bos, Jean-Christophe Deneuville, Arnaud Dion, Philippe Gaborit, Jérôme Lacan, Edoardo Persichetti, Jean-Marc Robert, Pascal Véron, and Gilles Zémor. 2020. Hamming Quasi-Cyclic (HQC). NIST PQC standardization: Round 3.  
[40] Dustin Moody, Gorjan Alagic, Daniel C. Apon, David A. Cooper, Quynh H. Dang, John M. Kelsey, Yi-Kai Liu, Carl A. Miller, Rene C. Peralta, Ray A. Perlner, Angela Y. Robinson, Daniel C. Smith-Tone, and Jacob Alperin-Sheriff. 2020. Status Report on the Second Round of the NIST Post-Quantum Cryptography Standardization Process.  
[41] NIST. 2016. Submission Requirements and Evaluation Criteria for the Post-Quantum Cryptography Standardization Process. https://csrc.nist.gov/CSRC/media/Projects/Post-Quantum-Cryptography/documents/call-for-proposals-final-dec-2016.pdf  
[42] Christian Paquin, Douglas Stebila, and Goutam Tamvada. 2020. Benchmarking Post-quantum Cryptography in TLS. In Post-Quantum Cryptography, Jintai Ding and Jean-Pierre Tillich (Eds.). Springer, 72–91.  
[43] Sebastian Paul and Patrik Scheible. 2020. Towards Post-Quantum Security for Cyber-Physical Systems: Integrating PQC into Industrial M2M Communication. In *ESORICS* 2020, Liquen Chen, Ninghui Li, Kaitai Liang, and Steve Schneider (Eds.). Springer, 295-316.  
[44] Sebastian Paul, Felix Schick, and Jan Seedorf. 2021. TPM-Based Post-Quantum Cryptography: A Case Study on Quantum-Resistant and Mutually Authenticated TLS for IoT Environments. In The 16th International Conference on Availability, Reliability and Security (ARES 2021). ACM.  
[45] Uwe Pohlmann and Axel Sikora. 2018. Practical security recommendations for building OPC UA applications. https://opccconnect.opcfoundation.org/2018/06/practical-security-guidelines-for-building-opc-UA-applications/  
[46] Eric Rescorla. 2018. The Transport Layer Security (TLS) Protocol Version 1.3. RFC 8446.

[47] Joseph A. Salowey, Sean Turner, and Christopher A. Wood. 2019. TLS 1.3: One Year Later. https://www.ietf.org/blog/tls13-adoption  
[48] Peter Schwabe, Douglas Stebila, and Thom Wiggers. 2020. Post-Quantum TLS Without Handshake Signatures. In Computer and Communications Security (CCS '20), Jay Ligatti, Xinming Ou, Jonathan Katz, and Giovanni Vigna (Eds.). ACM, 1461–1480.  
[49] Dimitrios Sikeridis, Panos Kampanakis, and Michael Devetsikiotis. 2020. Assessing the Overhead of Post-Quantum Cryptography in TLS 1.3 and SSH. In Emerging Networking Experiments and Technologies (CoNEXT '20). ACM, 149–156.  
[50] Dimitrios Sikeridis, Panos Kampanakis, and Michael Devetsikiotis. 2020. Post-Quantum Authentication in TLS 1.3: A Performance Study. In NDSS 2020. The Internet Society.  
[51] Douglas Stebila, Scott Fluhrer, and Shay Gueron. 2021. Hybrid key exchange in TLS I.3. Internet-Draft draft-ietf-tls-hybrid-design-02. IETF. https://datatracker. ietf.org/doc/html/draft-ietf-tls-hybrid-design-02 Work in progress.  
[52] Douglas Stebila and Michele Mosca. 2017. Post-quantum Key Exchange for the Internet and the Open Quantum Safe Project. In SAC 2016, Roberto Avanzi and Howard Heys (Eds.). Springer, 14-37.  
[53] Han-Sen Zhong et al. 2020. Quantum computational advantage using photons. Science 370, 6523 (2020), 1460-1463.

# A APPENDIX

Table 5: Certificate sizes of evaluated scheme combinations (reported in kB; rounded to three significant figures).  

<table><tr><td rowspan="2" colspan="2">Algorithm Combination</td><td colspan="3">Certificate Size</td><td colspan="2">Chain Size (excl. root)</td></tr><tr><td>Root CA</td><td>ICA</td><td>EE</td><td>kB</td><td>Δ (%)</td></tr><tr><td rowspan="6">Control</td><td>EDS-EDH</td><td>0.775</td><td>0.803</td><td>0.764</td><td>1.57</td><td>-</td></tr><tr><td>Dil-Kyb</td><td>5.59</td><td>5.62</td><td>5.58</td><td>11.2</td><td>+615</td></tr><tr><td>Fal-Kyb</td><td>2.71</td><td>2.74</td><td>2.69</td><td>5.43</td><td>+246</td></tr><tr><td>XMS-Kyb</td><td>4.04</td><td>4.07</td><td>4.03</td><td>8.10</td><td>+417</td></tr><tr><td>SPf-Kyb</td><td>23.3</td><td>23.3</td><td>23.3</td><td>46.6</td><td>+2870</td></tr><tr><td>SPs-Kyb</td><td>11.1</td><td>11.1</td><td>11.1</td><td>22.2</td><td>+1320</td></tr><tr><td rowspan="9">Mixed Certificate Chain</td><td>XMS+EDS-Kyb</td><td>4.04</td><td>4.09</td><td>0.760</td><td>4.85</td><td>+209</td></tr><tr><td>XMS+Dil-Kyb</td><td>4.04</td><td>5.72</td><td>5.58</td><td>11.3</td><td>+621</td></tr><tr><td>XMS+Fal-Kyb</td><td>4.04</td><td>5.17</td><td>2.68</td><td>7.87</td><td>+402</td></tr><tr><td>SPf+EDS-Kyb</td><td>23.3</td><td>23.4</td><td>0.764</td><td>24.1</td><td>+1440</td></tr><tr><td>SPf+Dil-Kyb</td><td>23.3</td><td>25.0</td><td>5.58</td><td>30.6</td><td>+1850</td></tr><tr><td>SPf+Fal-Kyb</td><td>23.3</td><td>24.5</td><td>2.70</td><td>27.2</td><td>+1630</td></tr><tr><td>SPs+EDS-Kyb</td><td>11.1</td><td>11.2</td><td>0.760</td><td>11.9</td><td>+662</td></tr><tr><td>SPs+Dil-Kyb</td><td>11.1</td><td>12.8</td><td>5.58</td><td>18.4</td><td>+1070</td></tr><tr><td>SPs+Fal-Kyb</td><td>11.1</td><td>12.3</td><td>2.70</td><td>15.0</td><td>+855</td></tr></table>

Table 6: Peak memory usage of client and server programs for the evaluated scheme combinations (reported in kB; rounded to three significant figures).  

<table><tr><td rowspan="2" colspan="2">Algorithm Combination</td><td colspan="4">Client: Embedded</td><td colspan="4">Client: Notebook</td><td colspan="4">Server</td></tr><tr><td>heap</td><td>stack</td><td>total</td><td>Δ (%)</td><td>heap</td><td>stack</td><td>total</td><td>Δ (%)</td><td>heap</td><td>stack</td><td>total</td><td>Δ (%)</td></tr><tr><td rowspan="6">Control</td><td>EDS-EDH</td><td>107</td><td>62.8</td><td>170</td><td>-</td><td>111</td><td>70.1</td><td>181</td><td>-</td><td>110</td><td>69.0</td><td>179</td><td>-</td></tr><tr><td>Dil-Kyb</td><td>128</td><td>111</td><td>240</td><td>+41.2</td><td>137</td><td>111</td><td>248</td><td>+37.4</td><td>128</td><td>111</td><td>238</td><td>+33.3</td></tr><tr><td>Fal-Kyb</td><td>119</td><td>102</td><td>221</td><td>+30.2</td><td>125</td><td>103</td><td>227</td><td>+25.9</td><td>119</td><td>103</td><td>221</td><td>+24.0</td></tr><tr><td>XMS-Kyb</td><td>122</td><td>63.5</td><td>186</td><td>+9.49</td><td>124</td><td>64.1</td><td>188</td><td>+3.88</td><td>120</td><td>64.0</td><td>184</td><td>+2.86</td></tr><tr><td>SPf-Kyb</td><td>167</td><td>61.3</td><td>228</td><td>+34.4</td><td>168</td><td>61.8</td><td>230</td><td>+27.2</td><td>167</td><td>61.4</td><td>228</td><td>+27.8</td></tr><tr><td>SPs-Kyb</td><td>129</td><td>61.9</td><td>191</td><td>+12.4</td><td>130</td><td>61.9</td><td>192</td><td>+6.26</td><td>129</td><td>61.6</td><td>190</td><td>+6.61</td></tr><tr><td rowspan="9">Mixed Certificate Chain</td><td>XMS+EDS-Kyb</td><td>115</td><td>63.3</td><td>178</td><td>+5.19</td><td>119</td><td>70.2</td><td>189</td><td>+4.71</td><td>117</td><td>69.9</td><td>186</td><td>+3.86</td></tr><tr><td>XMS+Dil-Kyb</td><td>129</td><td>111</td><td>240</td><td>+41.4</td><td>134</td><td>111</td><td>245</td><td>+35.5</td><td>126</td><td>111</td><td>237</td><td>+32.7</td></tr><tr><td>XMS+Fal-Kyb</td><td>119</td><td>102</td><td>221</td><td>+30.2</td><td>125</td><td>102</td><td>227</td><td>+25.9</td><td>120</td><td>103</td><td>222</td><td>+24.5</td></tr><tr><td>SPf+EDS-Kyb</td><td>131</td><td>68.3</td><td>199</td><td>+17.2</td><td>132</td><td>70.0</td><td>202</td><td>+11.7</td><td>131</td><td>69.2</td><td>200</td><td>+11.9</td></tr><tr><td>SPf+Dil-Kyb</td><td>142</td><td>111</td><td>253</td><td>+49.0</td><td>147</td><td>111</td><td>258</td><td>+42.6</td><td>141</td><td>111</td><td>252</td><td>+40.8</td></tr><tr><td>SPf+Fal-Kyb</td><td>135</td><td>102</td><td>236</td><td>+39.3</td><td>138</td><td>103</td><td>241</td><td>+33.3</td><td>134</td><td>102</td><td>236</td><td>+32.3</td></tr><tr><td>SPs+EDS-Kyb</td><td>119</td><td>63.3</td><td>182</td><td>+7.43</td><td>123</td><td>70.2</td><td>193</td><td>+6.87</td><td>122</td><td>69.2</td><td>191</td><td>+6.89</td></tr><tr><td>SPs+Dil-Kyb</td><td>133</td><td>111</td><td>244</td><td>+43.7</td><td>138</td><td>110</td><td>249</td><td>+37.7</td><td>132</td><td>111</td><td>242</td><td>+35.6</td></tr><tr><td>SPs+Fal-Kyb</td><td>126</td><td>102</td><td>227</td><td>+34.0</td><td>129</td><td>102</td><td>231</td><td>+28.1</td><td>125</td><td>103</td><td>228</td><td>+27.4</td></tr></table>