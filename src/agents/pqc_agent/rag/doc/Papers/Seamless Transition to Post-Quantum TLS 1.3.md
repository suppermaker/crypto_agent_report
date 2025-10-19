Article

# Seamless Transition to Post-Quantum TLS 1.3: A Hybrid Approach Using Identity-Based Encryption

Thiago Leucz Astrizi  $^*$  and Ricardo Custódio

Graduate Program on Computer Science, Department of Informatics and Statistics, Federal University of Santa Catarina (UFSC), Florianópolis 88040-370, SC, Brazil; ricardo.custodio@ufsc.br

* Correspondence: thiago.leucz.astrizi@posgrad.ufsc.br

Abstract: We propose a novel solution to streamline the migration of existing Transport Layer Security (TLS) protocol implementations to a post-quantum Key Encapsulation Mechanism for Transport Layer Security (KEMTLS). By leveraging Identity-Based Encryption (IBE), our solution minimizes the necessary modifications to the surrounding infrastructure, enabling the reuse of existing keys and certificates. We provide a proof-of-concept implementation and performance analysis, demonstrating the practical feasibility and effectiveness of our proposed approach.

Keywords: hybrid post-quantum cryptography; KEMTLS; network security

# 1. Introduction

Transport Layer Security (TLS) is a widely used cryptographic protocol that ensures secure communication over computer networks. It plays a vital role in protecting web pages and enabling secure machine-to-machine interactions. TLS 1.3, specified in RFC 8446 [1], enables secure message exchange over untrusted networks by establishing a shared secret between communicating parties. Unlike protocols that rely solely on symmetric encryption, TLS combines multiple cryptographic techniques, including the following.

Diffie-Hellman Key Agreement Protocol:

TLS employs the Diffie-Hellman Key Agreement Protocol, allowing the client and server to establish a shared secret without directly transmitting it. By leveraging asymmetric cryptography, both parties can independently compute the shared secret from public components.

TLS uses digital signatures to authenticate the server and, optionally, the client. This authentication process is based on public-key cryptography, which relies on a pair of public and private keys. Certification Authorities (CAs) issue digital certificates to validate the authenticity of the public keys, establishing trust between the communicating parties.

Once established, the shared secret allows TLS to use symmetric encryption for efficient bulk data transfer, ensuring both confidentiality and integrity. This combination of asymmetric and symmetric cryptography provides TLS with a robust and efficient security foundation. A diagram illustrating how TLS 1.3 establishes secure connections is shown in Figure 1.

Cryptographically Relevant Quantum Computers (CRQCs) pose a significant threat to TLS 1.3. With their ability to efficiently execute Shor's algorithm, CRQCs could factor large integers and solve discrete logarithms exponentially faster than classical computers, compromising current public-key cryptographic algorithms [2]. This capability compromises the security of current public-key cryptographic algorithms, including RSA signature (named by authors Rivest, Shamir, and Adleman) and Elliptic Curve Cryptography (ECC). Recognizing this looming threat, the National Institute of Standards and Technology (NIST) initiated a post-quantum cryptography standardization program in 2016 [3] to identify

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/e98d3f7a976d36325ee119a90c507f1a1749eeabb322786eaf7fdffe1088ccf9.jpg)

# check for updates

Citation: Astrizi, T.L.; Custódio, R.  
Seamless Transition to Post-Quantum TLS 1.3: A Hybrid Approach Using Identity-Based Encryption. Sensors 2024, 24, 7300. https://doi.org/10.3390/s24227300

Academic Editor: Maurizio Talamo

Received: 27 August 2024

Revised: 4 November 2024

Accepted: 4 November 2024

Published: 15 November 2024

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/c3a872d422fb38b6e8a34b99f0eac58e5bd25a4de468da155dfa204e13f378e8.jpg)

Copyright: © 2024 by the authors. Licensee MDPI, Basel, Switzerland. This article is an open access article distributed under the terms and conditions of the Creative Commons Attribution (CC BY) license (https://creativecommons.org/licenses/by/4.0/).

algorithms resistant to quantum attacks. By 2022, NIST selected several post-quantum algorithms for further testing and implementation, paving the way for secure communication in the post-quantum era.

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/0708042a3e88a71fea3feae6b09f60afa01de1578e78d6ffd4b9521af439c416.jpg)  
Figure 1. Diagram illustrating the usage of TLS 1.3. The server must first obtain a certificate from a Certificate Authority before initiating the protocol issuing a Certificate Signing Request (CSR) to authenticate itself, presenting the public key to be certificated and proving that it has the corresponding secret key (proof of knowledge). The Transmission Control Protocol (TCP) handshake, typically managed by the operating system, establishes the connection between the client and server. TLS 1.3 then secures the connection, enabling secret sharing between the client and server, which allows encryption of application data.

Adapting TLS 1.3 to resist quantum attacks typically involves replacing the Diffie-Hellman key agreement with a post-quantum Key Encapsulation Mechanism (KEM) and substituting classical signatures with post-quantum alternatives. These modifications often increase message sizes due to the larger post-quantum keys and signatures [4,5]. One solution to address this issue is the Key Encapsulation Mechanism for the Transport Layer Security (KEMTLS) protocol, developed by Peter Schwabe, Douglas Stebila, and Thom Wiggers [6]. KEMTLS leverages post-quantum key encapsulation mechanisms (KEMs) for both key exchange and authentication, which reduces message sizes compared to traditional TLS handshakes and mitigates the performance penalties typically associated with post-quantum cryptography. However, this approach introduces an additional round trip for secret sharing, which may affect latency. When comparing KEMTLS to TLS 1.3 using post-quantum algorithms, KEMTLS generally requires less memory and exhibits slightly better performance timings [7,8].

The transition to post-quantum technology is expected to be gradual, with hybrid approaches that combine classical and post-quantum algorithms to achieve security levels equivalent to the strongest component. This strategy mitigates the risks associated with the early stages of post-quantum algorithms, which require thorough validation. The recent

compromise of SIKE, despite its progress in the NIST standardization process, highlights the need for caution and ongoing evaluation [9,10]. The Open Quantum Safe project strongly recommends the use of hybrid algorithms during the migration process [11], and NIST recognizes hybrid constructions as compatible with its standards [12]. More recently, draft standards proposing the use of hybrid algorithms in TLS have emerged, such as in [13].

The TLS ecosystem extends beyond the protocol itself, encompassing certification authorities (CAs), certificate validation software, revocation status checking, trust in root CAs, and updates to both client and server applications. Transitioning to post-quantum technologies requires significant updates across this entire ecosystem, including changes to CAs, Online Certificate Status Protocol (OCSP) responders, and Certificate Revocation Lists (CRLs). Several factors could impede this transition. CAs must support both classical and post-quantum algorithms to issue and validate certificates during the transition period. Additionally, generating new keys and certificates for millions of TLS servers is a complex and time-consuming process. While large organizations may manage this transition more efficiently, smaller entities and resource-constrained Internet-of-Things (IoT) devices will likely face significant challenges and delays.

To address these challenges, we propose a solution that enables post-quantum security for TLS communications without requiring immediate support for post-quantum algorithms from CAs or servers. Our approach allows systems to adopt post-quantum TLS while retaining existing certificates and keys, thereby streamlining the transition process. Compared to other proposals such as KEMTLS, our solution minimizes the necessary modifications to the ecosystem, enabling broader and faster adoption.

Previous works addressing migration challenges, such as [14], highlight the difficulty of regenerating certificate chains to authenticate post-quantum keys. That paper proposes a gradual migration method where the root certificate can initially remain unchanged, using a hash-based signature to allow different signature algorithms within the same certificate chain. However, this approach still requires users to generate new keys and create updated versions of other certificates in the chain.

# Our Proposal

We develop a hybrid KEMTLS variant that combines post-quantum and classical key encapsulation mechanisms. The classical component leverages the existing public key infrastructure, while the post-quantum component utilizes identity-based encryption (IBE), eliminating the need for post-quantum keys in TLS certificates. This novel combination allows existing certificates to be used for post-quantum communications, preserving current certificate generation and authentication processes. Additionally, current Elliptic Curve Digital Signature Algorithm (ECDSA)-based leaf certificates can be used for both message signing in TLS 1.3 and message encapsulation within our proposed protocol. We demonstrate in a new theorem that using the same key for both ECDSA signatures and a specific Diffie-Hellman-based KEM does not compromise security, following established ECDSA security models.

In identity-based systems, a server's domain name or another identifier serves as its public key, eliminating the need to transmit or certify public keys as they are inherently public. However, secret keys for individual identities are generated by a Private Key Generator (PKG) and securely delivered to the corresponding servers.

Our proposal complements and can be used alongside the migration strategy from [14]. While their strategy addresses the challenge of updating root certificates, our approach tackles the difficulty of regenerating keys and certificate chains, making it suitable for an earlier phase of the migration process. According to the taxonomy in [15], we offer a new hybrid post-quantum key exchange solution, as our method focuses specifically on the key exchange aspect of the TLS protocol, deferring the authentication component to a later stage in the migration.

Given our approach, one might question the necessity of maintaining a traditional Public Key Infrastructure (PKI). While a fully hybrid scheme using IBE for both components is theoretically possible—eliminating the need for certificates and certificate author-

ities—there are practical challenges for general TLS usage. Specifically, agreeing on the PKG during initial communication presents difficulties. Existing IBE-based post-quantum TLS proposals often focus on constrained environments with predetermined PKGs, such as IoT devices (e.g., Scott, 2023 [16] and Ducas, 2014 [17]). Our approach aims for broader applicability by incorporating PKG information within TLS extensions, either through certificates or the protocol itself, while leveraging existing infrastructure for the classical component of the hybrid scheme.

# 1.1. Addressing IBE Challenges in TLS

Our proposal addresses two key challenges of incorporating IBE into TLS.

# Revocation Problem

The problem consists in using a server's domain name as its identity introduces a revocation challenge. Revoking the server's secret key effectively revokes the entire domain, which is impractical. Common solutions include appending timestamps or additional strings to the identity, but these often require additional certification steps. Our solution integrates the classical public key from the certificate into the identity, aligning it with existing revocation mechanisms and making the process more manageable.

# Key Escrow Problem

IBE's reliance on a PKG to generate secret keys for all parties poses a key escrow risk, particularly in a widely deployed protocol like TLS. Our hybrid approach mitigates this by combining IBE with a traditional public key algorithm. By using combiners, we ensure that the security of the scheme is at least as strong as the most robust component. Even if the PKG is compromised, the system is not entirely compromised, as the key encapsulation mechanism remains secure provided the classical public key algorithm remains secure. In the worst-case scenario—where a server key is leaked—the protocol reverts to a classical Diffie-Hellman-based system, maintaining TLS 1.3 security levels but losing post-quantum resistance. This trade-off is acceptable as a transitional solution, enabling a smoother migration to full post-quantum security. As the ecosystem evolves, the IBE component may be replaced by more conventional post-quantum PKI mechanisms.

# 1.2. Overview of Our Contribution

Our main contribution is the development of a method that facilitates the transition to a post-quantum TLS with minimal infrastructure changes, enabling a faster and more seamless migration. This approach leverages a hybrid KEM scheme that integrates existing PKI with IBE. A key innovation of our proposal lies in its capacity to reuse current certificates for the classical portion while delegating post-quantum operations to an IBE mechanism.

This dual-layered approach ensures compatibility with current PKI standards, reducing the complexity of migration steps and eliminating the immediate need for updates from CAs or server infrastructure. By maintaining the use of classical certificates, our solution can automate parts of the migration process, easing the burden on server administrators as detailed in Section 3.4. The comparative simplicity of our proposal is illustrated in Figure 2, which provides a step-by-step diagram showcasing how our approach contrasts with KEMTLS and highlights its reduced complexity.

Our methodology also addresses significant theoretical challenges. To our knowledge, the combination of PKI-based schemes with IBE via combiners, as proposed here, has not been explored previously. This combination allows existing keys to be repurposed without compromising security, a novelty in itself. To substantiate these claims, we include rigorous security models and proofs in the appendices, ensuring that the hybrid approach withstands both classical and quantum threats.

Empirical comparisons and performance analyses are provided in Section 4, where we evaluate our proposal against other post-quantum and hybrid KEMTLS implementations. Despite the larger message sizes, the results demonstrate that our timings remain competitive, validating the approach as a viable step toward a fully quantum-safe TLS.

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/2b333702d3b7583fe11d28a52df3e94817a5bbc6ce485802e1498e8cd457552e.jpg)  
Figure 2. This diagram compares the necessary steps to migrate from TLS 1.3 to a typical KEMTLS or PQ-TLS proposal (the red arrows) with the steps necessary to migrate from TLS 1.3 to our proposal (blue arrows).

# 1.3. Paper Content

This paper is organized as follows:

- Section 2 introduces the notation used throughout the paper and describes the cryptographic algorithms central to our proposal and the KEMTLS protocol. It provides a detailed breakdown of KEMs, IBE, and their integration within the TLS protocol.  
- Section 3 presents our novel integration of post-quantum identity-based encryption algorithms with classical public key algorithms. We develop a security model for the resulting hybrid cryptographic primitive and discuss its practical and theoretical security implications.  
- Section 4 compares the performance of our hybrid KEMTLS protocol with the current TLS 1.3 implementation and other hybrid approaches. Performance metrics are evaluated in both simulated network environments and real-world Internet configurations.  
- Section 5 concludes by summarizing our findings and discussing potential directions for future research in post-quantum cryptography in network security protocols. This section reflects on the broader implications for cybersecurity and the transition to quantum-resistant cryptographic systems.  
- Appendix A contains the full security proof supporting our claims about the hybrid KEMTLS's resilience against classical and quantum cryptographic attacks as outlined in Theorem 1.  
- Appendix B provides the complete security proof of Theorem 2, substantiating our claim that the same elliptic curve keys can be used interchangeably for both our proposed KEM algorithm and ECDSA signatures without compromising security.

# 2. Preliminaries

# 2.1. Notation

We use uppercase letters to represent cryptographic schemes (e.g., KEM for key encapsulation mechanisms and SIG for signature schemes). Each algorithm in these schemes is prefixed by the scheme name for easy identification. For example, KEM.KeyGen and SIG.KeyGen refer to different key generation algorithms, even though they share the same name after the prefix. Algorithms not associated with a specific cryptographic scheme are denoted without a prefix, with the first letter capitalized.

Sets are represented by single uppercase letters, such as  $A$  and  $M$ , while generic set elements are denoted by lowercase names like  $msg$  and  $k$ . The symbol  $\lambda$  is used to denote security parameters in cryptographic schemes.

When describing algorithms or attack games, the symbol  $\leftarrow$  denotes an assignment. We also use  $\leftarrow^{\S}$  to indicate that an element is sampled uniformly at random from the set on the right side of the operator and assigned to the variable on the left. If a returned value is irrelevant and should be discarded, it is assigned to the variable  $-$ .

In attack games, we use  $\mathcal{A}$  to represent an adversary attempting to break the security of a cryptographic scheme. The adversary is modeled as a tuple of algorithms, depending on

the rules of the specific attack game. Subscripts such as  $\mathcal{A}_1$  and  $\mathcal{A}_2$  are used to distinguish between the different algorithms that make up  $\mathcal{A}$  and to differentiate stages of the attack game when  $\mathcal{A}$  is invoked. If  $\mathcal{A}$  is able to query oracles during the game, the oracles are represented as superscripts over  $\mathcal{A}$ .

The notation  $Pr[A]$  denotes the probability of a particular event  $A$  occurring. And  $Adv(\mathcal{A})$  is the probability of a given adversary  $\mathcal{A}$  breaking the security of a specific cryptographic primitive, with subscripts indicating which primitive is being broken and superscripts indicating the security definition.

# 2.2. Key Encapsulation Mechanisms (KEMs)

A Key Encapsulation Mechanism (KEM) is defined by the following algorithms:

Key Generation: KEM.KeyGen(1 $\lambda$ )  $\rightarrow$  (pk,sk): Given the security parameter  $1^{\lambda}$ , this probabilistic polynomially bounded algorithm generates a secret key  $sk$  and a public key  $pk$ .  
- Encapsulation: KEM.Encaps  $(pk) \to (k, c)$ : Given a public key  $pk$ , this probabilistic polynomially bounded algorithm generates a secret  $k \in K$  and a ciphertext  $c \in C$ , where  $K$  is the key space and  $C$  the ciphertext space.  
- Decapsulation: KEM.Decaps(sk, c)  $\rightarrow$  k: Given a secret key sk and a ciphertext  $c \in C$ , this deterministic polynomially bounded algorithm recovers the corresponding secret  $k \in K$ .

The security of a public-key KEM is evaluated through two attack games, referred to as Game 0 and Game 1, detailed below as Algorithms 1 and 2. For any adversary  $\mathcal{A}$ , we let  $W_0$  represent the event where  $\mathcal{A}$  returns one in Attack Game 0 and  $W_1$  represents the event where  $\mathcal{A}$  returns one in Attack Game 1. The advantage of adversary  $\mathcal{A}$  is defined as  $Adv_{KEM}^{IND-CCA}(\mathcal{A}) = |Pr[W_0] - Pr[W_1]|$ . A KEM is considered secure if this advantage is negligible for all adversaries  $\mathcal{A}$ .

Algorithm 1 KEM Attack Game 0  
1:  $(sk, pk) \gets \text{KEM.KeyGen}(1^{\lambda})$   
2:  $(c^{*}, k_{0}) \gets \text{KEM.Encaps}(pk)$   
3:  $b \gets \mathcal{A}^{\text{KEM.Decaps}(sk, \cdot)}(pk, c^{*}, k_{0}) \Rightarrow \text{Run adversary } \mathcal{A}$ , allowing decapsulation queries.  
4:  $\triangleright$  The adversary controls the ciphertext to be decapsulated.  
5:  $\triangleright$  The secret key  $sk$  remains hidden and cannot be accessed.  
6: return  $b$

Algorithm 2 KEM Attack Game 1  
1:  $(sk, pk) \gets \text{KEM.KeyGen}(1^{\lambda})$   
2:  $(c^{*}, -) \gets \text{KEM.Encaps}(pk)$   
3:  $k_{1} \stackrel{\$}{\leftarrow} K$   
4:  $b \gets \mathcal{A}^{\text{KEM.Decaps}(sk, \cdot)}(pk, c^{*}, k_{1})$   
5: return  $b$

# KEM Attack Games

The adversary's objective is to distinguish between two scenarios, and the advantage measures its ability to do so, thereby compromising the KEM's security based on the indistinguishability under chosen-ciphertext attacks (IND-CCA).

In both games, the adversary is allowed to query an oracle for decapsulation using the secret key  $sk$ , but cannot request the decapsulation of the specific ciphertext  $c^*$ .

When KEMs are used for key exchange, users typically generate their key pairs independently of their identity. A certificate signed by a trusted authority and containing both the public key  $pk$  and the identity of its owner is then used to verify that the claimed identity matches the provided public key.

# Diffie-Hellman KEM

A common Key Encapsulation Mechanism (KEM) is the Diffie-Hellman KEM (DHKEM), which operates over a multiplicative group  $G$  with generator  $g$  and order  $q$ , typically derived from an elliptic curve. The security of DHKEM relies on the computational difficulty of the Diffie-Hellman problem: given  $g, g^a$ , and  $g^b$ , we compute  $g^{ab}$ . This KEM uses a hash function  $H: \{0,1\}^* \to K$ , where  $K$  is the secret space, and assumes efficient algorithms exist to verify solutions for the Diffie-Hellman problem.

The secret key is a random exponent  $x$  such that  $0 < x < q$ , and the corresponding public key is  $y = g^x$ . The encapsulation and decapsulation algorithms are provided in Algorithms 3 and 4.

This KEM is described in further detail and has a proposed standardization in Section 3.1 of RFC 9180 [18].

Algorithm 3 DHKEM.Encaps(y)  
1: Input: Public key  $y$   
2: Output: Ciphertext  $c$ , Shared secret  $k$   
3:  $x' \leftarrow \mathbb{Z}_q$   
4:  $y' \leftarrow g^{x'}$   
5:  $s \leftarrow y^{x'}$   
6:  $k \leftarrow \text{Hash}(s \| y' \| y)$   
7:  $c \leftarrow y'$   
8: return  $(c, k)$

Algorithm 4 DHKEM.Decaps(x,c)  
1: Input: Secret key  $x$ , ciphertext  $c$   
2: Output: Shared secret  $k$   
3:  $y' \gets c$   
4:  $s \gets y'^x$   
5: return Hash  $(s \parallel y' \parallel y)$

# 2.3. Identity Based KEMs

An identity-based Key Encapsulation Mechanism (IDKEM) consists of the following algorithms:

Key Generation: IDKEM.KeyGen(1 $\lambda$ )  $\rightarrow$  (mpk, msk): Given the security parameter  $1^{\lambda}$ , this probabilistic polynomially bounded algorithm generates a master public key mpk and a master secret key msk;  
Key Extraction: IDKEM Extract(msk, id)  $\rightarrow$  sk_id: Given the master secret key msk and a string id, this probabilistic polynomially bounded algorithm generates a secret key sk_id associated with identity id;  
- Encapsulation: IDKEM.Encaps(mpk, id)  $\rightarrow$ $(k, c)$ : Given the master public key  $mpk$  and an identity string  $id$ , this probabilistic polynomially bounded algorithm produces a secret  $k$ , and a ciphertext  $c$ ;  
- Decapsulation: IDKEM.Decaps  $(sk_{id}, c) \to k$ : Given a secret key  $sk_{id}$  associated with identity  $id$  and a ciphertext  $c$ , this deterministic polynomially bounded algorithm recovers the secret  $k$ .

The security of an IDKEM is evaluated through attack games similar to those used for traditional KEMs. These games are depicted in IDKEM Attack Games 0 and 1 (Algorithms 5 and 6) as well as in Algorithm 7.

Algorithm 5 IDKEM Attack Game 0  
1:  $(msk,mpk)\gets \mathsf{IDKEM.KeyGen}(1^{\lambda})$    
2:  $(id^{*},st)\gets \mathcal{A}_{1}^{\mathrm{Decaps}(msk,\cdot),\mathrm{IDKEM.Extract}(msk,\cdot)}(mpk)$    
3:  $(c^{*},k_{0})\gets \mathsf{IDKEM.Encaps}(mpk,id^{*})$    
4:  $b\gets \mathcal{A}_2^{\mathrm{Decaps}(msk,\cdot),\mathrm{IDKEM.Extract}(msk,\cdot)}(st,c^*,k_0)$   Queries to Decaps are defined in Algorithm 7.   
5: return  $b$

The adversary's objective is to distinguish between the two scenarios presented in the attack games. The adversary's advantage, denoted as  $Adv_{IDKEM}^{IND-CCA}(\mathcal{A})$ , measures their ability to differentiate between the games. It is defined as  $|\operatorname*{Pr}[W_0] - \operatorname*{Pr}[W_1]|$ , where  $W_0$  and  $W_1$  represent the events where the adversary outputs one in Attack Game 0 and Attack Game 1, respectively. A secure IDKEM ensures that this advantage is negligible for any adversary  $\mathcal{A}$ .

Algorithm 6 IDKEM Attack Game 1  
1: (msk,mpk)  $\leftarrow$  IDKEM.KeyGen(1 $^{\lambda}$ )  
2:  $(id^{*},st)$ $\leftarrow$ $\mathcal{A}_1^{\mathrm{Decaps}(msk,\cdot),\mathrm{IDKEM.Extract}(msk,\cdot)}(mpk)$   
3:  $(c^{*},-)$ $\leftarrow$  IDKEM.Encaps(mpk,id\*)  
4:  $k_{1} \stackrel{\$}{\leftarrow} K$  ▷ Randomly chosen key from key space  $K$   
5:  $b \gets \mathcal{A}_2^{\mathrm{Decaps}(msk,\cdot),\mathrm{IDKEM.Extract}(msk,\cdot)}(st,c^{*},k_{1})$   
6: return  $b$

Algorithm 7 Decapsulation Query for IDKEM Attack Games  
1: Decaps(msk, id, c):  
2:  $sk_{ID} \gets \text{IDKEM Extract}(msk, id)$   
3: return IDKEM.Decaps(sk_id, c)

In the context of identity-based KEM attack games, the adversary can select the identity it wants to target. Initially, the adversary is given the master public key  $(mpk)$  and is allowed to send decapsulation queries to an oracle, as defined in Algorithm 7. Additionally, the adversary can query the oracle for the output of IDKEM.Extract, obtaining the secret key for any identity. After gathering this information, the adversary selects a target identity  $id^{*}$ . The adversary then receives a ciphertext associated with the chosen identity and either the secret encapsulated in the ciphertext or an unrelated secret, chosen uniformly at random. The adversary's goal is to distinguish between these two scenarios. An example of identity-based KEM used in this article is the DLP-IBE proposed in [17] by Ducas, Lyubashevsky, and Prest.

# 2.4. Message Authentication Codes (MACs)

A Message Authentication Code (MAC) ensures the integrity and authenticity of a message. Defined over the sets  $(K,M,T)$ , a MAC consists of the following algorithms:

Key Generation:  $MAC.KeyGen(1^{\lambda}) \to key$ : Given the security parameter  $1^{\lambda}$ , this algorithm generates  $key \in K$ .  
- Signing: MAC Sign(key, msg)  $\rightarrow$  tag: Given inputs key  $\in K$  and msg  $\in M$ , this algorithm generates tag  $\in T$ .  
- Verifying signature: MAC.Verify(key, msg, tag)  $\rightarrow$ $b$ : Given a key  $key \in K$ , a message  $msg \in M$ , and a tag  $tag \in T$ , this algorithm outputs a value  $b$ , indicating either accept or reject.

A tag generated by MAC Sign for a message is always accepted when verified with the same message and key.

For our hybrid construction, we assume that a MAC is secure if no adversary can forge an accepted tag for a chosen message, even when allowed to manipulate half of the bits

of the key  $k$ , query a single signature, and perform a polynomial number of verification queries, manipulating and changing half of the key bits they control. The advantage of an adversary  $A$  is the probability of forging an accepted tag in the attack game illustrated below (Algorithms 8 and 9).

Algorithm 8 MAC Attack Game  
1:  $k\gets \mathrm{MAC.KeyGen}(1^{\lambda})$    
2:  $k_{1}\parallel k_{2}\leftarrow k$    
3:  $(msg^{*},b,k_{b},st)\gets \mathcal{A}_{1}(1^{\lambda})$  ▷First execution of adversary. Its state can be stored in st.   
4: if  $b = 0$  then   
5:  $k^{*}\gets k_{b}\parallel k_{2}$    
6: else   
7:  $k^{*}\gets k_{1}\parallel k_{b}$    
8: end if   
9: tag\*  $\leftarrow$  MAC.Sgn(k\*,msg\*)   
10:  $(msg^{\prime},tag^{\prime})\gets \mathcal{A}_{2}^{\mathrm{Verify}(\cdot ,\cdot)}(st,tag^{*})$  ▷ Now adversary tries to produce a forgery.   
11: return MAC.Verify  $(k^{*},msg^{\prime},tag^{\prime})$

Algorithm 9 Verification Query for MAC Attack Game  
1: Verify  $(k_{b},\text{msg},\text{tag})$    
2: if  $b = 0$  then   
3:  $k^{\prime}\gets k_{b}\parallel k_{2}$    
4: else   
5:  $k^{\prime}\gets k_{1}\parallel k_{b}$    
6: end if   
7: return MAC.Verify  $(k^{\prime},\text{msg},\text{tag})$

In the MAC attack game, the adversary submits a message in a query and selects half of the bits of the MAC key. In response, the adversary receives the computed tag for the queried message. With this information and the ability to verify MAC tags, the adversary's goal is to produce a forgery—a valid tag for a new message. The adversary's advantage is the probability of successfully generating such a valid tag.

# 2.5. Signature Schemes

A signature scheme is defined by the following algorithms, operating over the sets  $(M, S)$  where  $M$  is the set of all possible messages and  $S$  is the set of signatures.

Key Generation: SIG.KeyGen(1 $\lambda$ )  $\rightarrow$  (pk, sk): A probabilistic algorithm that, given a security parameter  $1^{\lambda}$ , generates a cryptographic key pair ( $pk, sk$ ), where  $pk$  is the public key and  $sk$  is the secret key;  
- Signing:  $SIG.Sig(sk, msg) \to sig$ : A probabilistic algorithm that, given a secret key  $sk$  and a message  $msg \in M$ , produces a signature  $sig \in S$ ;  
- Signature Verification: SIG.Verify(pk, msg, sig)  $\rightarrow$ $b$ : A deterministic algorithm that, given a public key  $pk$ , a message  $msg \in M$ , and a signature  $sig \in S$ , returns a binary value  $b$ . If  $b = 1$ , the signature is valid (accept); otherwise, it is invalid (reject).

A signature generated by Sign for a given message is always accepted when verified with the same message and key.

The security of a signature scheme is evaluated under the Unforgeability under Chosen Message Attacks (UF-CMA) model, formalized by Goldwasser et al. [19]. In this model, the adversary's goal is to produce a forged signature. The adversary can adaptively request signatures for any message, but the forged signature must be for a new message, one that has not been previously queried. The adversary's advantage is the probability of successfully returning one in the attack game described below in Algorithms 10 and 11.

Algorithm 10 Signature Attack Game  
1:  $(pk,sk)\gets \mathrm{SIG.KeyGen}(1^{\lambda})$    
2:  $Q\gets \emptyset$    
3:  $(msg^{*},sig^{*})\gets \mathcal{A}^{\mathrm{SigningQuery}(sk,\cdot)}(1^{\lambda},pk)$    
4: if SIG.Verify  $(pk,msg^{*},sig^{*}) =$  accept and  $msg^{*}\notin Q$  then   
5: return 1   
6: else   
7: return 0   
8: end if

Algorithm 11 Signing Query for Signature Attack Game  
1: procedure SIGNINGQUERY(sk, msg):  
2:  $Q \gets Q \cup \{msg\}$   
3: return SIG Sign(sk, msg)  
4: end procedure

A signature scheme is considered secure under the UF-CMA model if, for any adversary  $\mathcal{A}$ , its advantage is always a negligible function of the security parameter  $\lambda$ . This probability is denoted as  $Adv_{SIG}^{UF - CMA}(\mathcal{A})$ .

# ECDSA Signature Scheme

An example of a signature scheme is the ECDSA, which operates over a group  $G$  derived from an elliptic curve. We treat  $G$  as a multiplicative group with order  $q$ , and  $g$  as one of its generators. ECDSA signatures are defined over  $\mathbb{Z}_q^2$ , where  $q$  is the order of the elliptic curve. A hash function  $\text{Hash} : M \to \mathbb{Z}_q$  is used, where  $M$  represents the message space. The signature scheme is described in Algorithms 12 and 13.

Algorithm 12 ECDSA_SIGN(sk, msg) → (r, s)  
1:  $x\gets sk$    
2: repeat   
3:  $k\stackrel {\$}{\leftarrow}\mathbb{Z}_q$    
4:  $y^\prime \gets g^k$    
5: We let  $r$  be the  $x$  coordinate of the point  $y^\prime$  on the elliptic curve  $G$  modulo  $q$    
6:  $s\gets (\mathrm{Hash}(msg) + rx)k^{-1}(\mathrm{mod} q)$    
7: until  $r\neq 0$  and  $s\neq 0$    
8: return  $(r,s)$

Algorithm 13 ECDSA.Verify  $(pk, msg, (r, s)) \to b$  
1:  $y\gets pk$    
2: if  $s = 0$  or  $r = 0$  then   
3: return reject   
4: end if   
5:  $a\gets \mathrm{Hash}(\mathrm{msg})\cdot s^{-1}$  (mod q)   
6:  $b\gets r\cdot s^{-1}$  (mod q)   
7:  $y^\prime \gets g^a\cdot y^b$  (mod q)   
8: if  $y^\prime$  is the point at infinity in G then   
9: return reject   
10: end if   
11: if the  $x$  coordinate of  $y^\prime$  on G modulo  $q$  equals  $r$  then   
12: return accept   
13: else   
14: return reject   
15: end if

# 2.6. Combiners and Hybrid Constructions

KEM combiners provide a method for constructing a new KEM by integrating two or more existing KEMs. The primary security goal of KEM combiners is to ensure that the resulting combined KEM remains secure even if one of the original KEMs is compromised. This robustness is particularly valuable in developing hybrid schemes that combine classical and post-quantum algorithms, thereby enhancing resilience against future vulnerabilities.

Several approaches to KEM combiners have been explored in the literature. Below, we mention two that satisfy the discussed security requirements for KEMs:

- XOR-then-MAC Combiner: In this approach, XOR, the outputs of the combined KEMs are utilized to generate an initial shared secret. The shared secret is then authenticated using a MAC to protect against mix-and-match attacks, where an adversary could combine parts of different ciphertexts to forge valid combinations, thus compromising more naive combiners;  
- Dual-PRF Combiner: In this method, both KEMs are executed to produce a pair of secrets  $(k_{1}, k_{2})$  and a pair of ciphertexts  $(c_{1}, c_{2})$ . The secrets are then combined using a pseudo-random function (PRF) to generate a key  $k$ , which is used to instantiate another PRF. The final secret is produced by running  $PRF(k, (c_{1}, c_{2}))$ .

Both combiners are further analyzed, and their security is proven in [20]. A comprehensive analysis of KEM combiners and their security properties is provided by Giacon et al. [21], which formalizes the security definitions and constructions for these combiners. Their study emphasizes the importance of properly defining and constructing combiners to ensure the desired security guarantees.

In our proposal, we specifically evaluate the performance and security of the XORthen-MAC combiner.

# 2.7. The KEMTLS Protocol

KEMTLS is a proposed protocol designed to establish secure connections using postquantum algorithms, with the potential to replace the current TLS 1.3 standard. At a high level, the protocol operates as follows [6]:

1.  $C \to S: "ClientHello"$

The Client sends a "ClientHello" message containing a newly generated ephemeral public key  $p k_{e}$ , created by running KEM.KeyGen(1 $^{\lambda}$ ).

2.  $S \to C$  : "ServerHello"

The server responds with a "ServerHello" message that includes:

- An encapsulated secret  $(c_{e})$  generated using the KEM encapsulation function with the client's public key  $(pk_{e})$ ;  
- A certificate chain that includes the server's public key  $(pk_S)$ .

3.  $C \to S: "ClientKeyExchange"$

The client replies with a "ClientKeyExchange" message containing  $c_{S}$ , which encapsulates a secret  $k_{S}$  computed by running KEM.Encaps  $(pk_{S})$ .

The final shared secret is derived by combining  $k_{e}$  and  $k_{S}$ . With both secrets known, the client can begin sending encrypted application data alongside the "ClientKeyExchange" message, even before the handshake is fully completed.

4.  $S \to C: "Finished"$

The server sends a "Finished" message to confirm the successful exchange of secrets. At this point, both parties establish the shared secret. Optionally, the server can send encrypted application data along with the "Finished" message.

Although KEMTLS requires two round trips to complete the full handshake—seemingly less efficient than the single round trip of TLS 1.3—this limitation can be mitigated. The client has the option to send application data concurrently with the "ClientKeyExchange" message, reducing overall latency before the handshake is fully completed.

Additionally, if the client already possesses the server's public key, it can include the  $c_{S}$  encapsulation in the initial "ClientHello" message. This allows the server to respond with both the "ServerHello" and the "Finished" message within the second round trip, achieving secret sharing in a single round trip.

While KEMTLS supports additional features such as client authentication, this paper focuses on the core mechanics of the protocol described above. The principles introduced can be extended to incorporate these additional functionalities as needed.

# 3. Our Hybrid KEMTLS Proposal

# 3.1. The Proposed Hybrid KEM Scheme (HKEM)

By combining public key KEMs with IDKEMs, we can leverage the strengths of both cryptographic primitives. Our hybrid scheme integrates a PKI-based KEM with an identity-based IDKEM using KEM combiners, creating a robust and flexible hybrid KEM. The hybrid scheme consists of the following algorithms:

- HKEMMASTERKeyGen(1 $\lambda$ )  $\rightarrow$  (mpk, msk): This algorithm generates the master public key mpk and master secret key msk, similar to IDKEM.KeyGen;  
- HKEM.KeyGen(1 $^{\lambda}$ )  $\rightarrow$  (pk, sk): Each user runs this algorithm locally to generate a public-private key pair (pk, sk), identical to KEM.KeyGen;  
- HKEM.Extract(msk, id)  $\rightarrow$  sk_id: Given the master secret key msk and an identity id, this algorithm generates a secret key sk_id corresponding to the identity, similar to IDKEM.Extract;  
- HKEM.Encaps(mpk, pk, id)  $\rightarrow$ $(k, c)$ : This probabilistic polynomial-time algorithm, given the master public key  $mpk$ , a public key  $pk$ , and an identity string  $id$ , produces a secret  $k$  and a ciphertext  $c$  that encapsulates the secret securely;  
- HKEM.Decaps  $(sk_{id}, sk, c) \to k$ : This deterministic polynomial-time algorithm, given the secret key associated with identity  $sk_{id}$ , another secret key  $sk$ , and a ciphertext  $c$ , recovers the secret  $k$  encapsulated in the ciphertext.

While the first three algorithms mirror those of the standard KEM and IDKEM schemes, the encapsulation and decapsulation algorithms must be specifically defined for the hybrid KEM. Following the XOR-then-MAC construction from [21], we define them in Algorithms 14 and 15.

Algorithm 14 HKEM.Encaps(mpk, pk, id)  
```txt
1:  $(c_{1},k_{1a}\parallel k_{1b})\gets$  KEM.Encaps(pk)   
2:  $(c_{2},k_{2a}\parallel k_{2b})\gets$  IDKEM.Encaps(mpk,id)   
3:  $k_{kem}\gets k_{1a}\oplus k_{2a}$    
4:  $k_{mac}\gets k_{1b}\parallel k_{2b}$    
5:  $c\gets (c_1,c_2)$    
6:  $t\gets \mathrm{MAC}_{k_{mac}}(c)$    
7: return  $((c,t),k_{kem})$
```

Algorithm 15 HKEM.Decaps  $(sk_{id},sk,(c,t))$  
```txt
1:  $(c_{1},c_{2})\gets c$    
2:  $k_{1a}\parallel k_{1b}\leftarrow$  KEM.Decaps  $(sk,c_1)$    
3:  $k_{2a}\parallel k_{2b}\leftarrow$  IDKEM.Decaps  $(skid,c_2)$    
4:  $k_{kem}\leftarrow k_{1a}\oplus k_{2a}$    
5:  $k_{mac}\leftarrow k_{1b}\parallel k_{2b}$    
6: if  $t\neq \mathrm{MAC}_{k_{mac}}(c)$  then   
7: return  $\perp$    
8: else   
9: return  $k_{kem}$    
10: end if
```

If we use a post-quantum identity-based KEM construction like DLP-IBE [17] and combine it with a classical Diffie-Hellman KEM, we can achieve a post-quantum construction without needing to modify existing keys or certificate chains, provided the key in the leaf certificate is compatible with Diffie-Hellman KEM (i.e., it must be an elliptic curve key rather than an RSA key). KEMTLS can then be used to perform the handshake. Our construction, based on HKEM, behaves like a typical hybrid KEMTLS construction, with the following differences:

- No post-quantum key required in the leaf certificate: We do not need to add a post-quantum key to the leaf certificate. In fact, we can continue using the same certificates in use today, provided they are compatible with DHKEM and we assume that classical signatures remain secure. Compared to a typical hybrid KEMTLS, the data sent during the "ServerHello" message will be smaller due to the reduced size of the certificate chain. Based on the public key sizes of the finalists in NIST's Round 3 post-quantum standardization process, this would save approximately 672 to 800 bytes (NIST Security Level 1) or 930 to 1134 bytes (NIST Security Level 3).

- Ciphertext size in the "ClientKeyExchange" message: According to theoretical predictions from [22], the "ClientKeyExchange" message needs to send  $N(2\lceil \log_2q\rceil - l) + mlen + hlen$  bits as ciphertext produced by the post-quantum part of HKEM. In this case,  $N$  is the number of dimensions of the underlying lattice, which must be at least 1024 to ensure 128 bits of security. The variable  $l$  is the compression parameter, which increases the probability of decryption failure only negligibly. According to [17],  $l$  should satisfy  $l \leq \lfloor \log_2q \rfloor - 3$ , where  $q$  is the modulus in the Ring-LWE setting. Suggested values for  $q$  range from 23 bits [22] to 28 bits [23]. The variable  $mlen$  is the size of the internal message encrypted by DLP-IBE, and  $hlen$  is the digest size for the hash used in the Fujisaki-Okamoto transform to achieve IND-CCA security. Both  $mlen$  and  $hlen$  are typically 1280 (for 128-bit security) or 1408 (for 192-bit security). Thus, the ciphertext in our proposal is expected to be between 3488 and 4144 bytes, depending on the parameters suggested in the literature. By comparison, the ciphertext sizes for the NIST finalists range from 699 to 768 bytes (NIST Security Level 1) or 930 to 1088 bytes (NIST Security Level 3). This indicates that, unfortunately, using known realistic parameters, our proposal would produce larger ciphertexts compared to other KEMs being standardized by NIST. The increase in the size of the "ClientKeyExchange" message would outweigh the savings in the "ServerHello" message.

- Providing the PKG information: If the client does not already know which Private Key Generator (PKG) the server uses or its master public key, this information must be provided by the server. The server could send this information either within the leaf certificate or, if the existing certificate chains cannot be modified, as an additional signed message after the certificate chain. The size of the  $mpk$  is  $N(\log_2 q)$  bits, which would add between 2944 and 3584 bytes to the handshake based on current proposals for  $N$  and  $q$ . If the  $mpk$  is sent outside the leaf certificate, an additional ECDSA signature would be required for verification using the key in the leaf certificate.

# 3.2. Security Modelling for the Hybrid Construction

Typically, combiners mix two constructions of the same cryptographic primitive to create a new construction of the same type. Our approach differs: we combine two related but distinct primitives—public-key KEM and identity-based KEM—to create a new primitive that is neither a pure public-key KEM nor an identity-based KEM. Consequently, we require a new security definition for this hybrid primitive.

There are notable differences between the classical security model for PKI-based KEMs (Section 2.2) and identity-based KEMs (Section 2.3). Classical KEM security ensures that no adversary can break the security of a new key. In contrast, identity-based KEM security ensures that no adversary can break the security of any identity chosen by the adversary. The classical model operates in a single-user setting, while the identity-based model involves a multi-user setting. Strong security for public-key cryptography implies

that schemes secure in the single-user setting are also secure in the multi-user setting [24]. If an adversary wants information about different users, they can simulate those users by generating their keys. However, this simulation is not possible in identity-based encryption. Therefore, we must allow the adversary to query oracles to accurately model its real-world capabilities. The same holds for our hybrid scheme, where identity-based KEM security serves as the basis for the hybrid construction.

Our hybrid model introduces several differences compared to traditional identity-based KEMs, which must be reflected in the security model. Each user in our model has an identity as well as a pair of local public and secret keys. Therefore, when modeling the attack game, we must maintain a dictionary to store each pair of keys along with their associated identities. Whenever an adversary queries information related to a specific identity, the associated keys must be generated and stored if they do not already exist.

Since public keys are not confidential, the adversary should be allowed to query the public key for any identity. Furthermore, the model must permit queries to compromise selected identities, reflecting real-world scenarios where an adversary might corrupt or control other users. After a compromise query, the adversary obtains both the local secret key  $sk$  and the identity secret key  $sk_{id}$  for the selected identity.

This model also adapts decapsulation queries, allowing the adversary to specify the identity for which they seek decapsulation information.

The HKEM Attack Game, defined using Algorithms 16-19, illustrates the complete definition of the attack game for our hybrid KEM.

Algorithm 16 HKEM Attack Game  $b$  (where  $b$  is either 0 or 1)  
1: Dict  $\leftarrow$  EmptyDictionary()   
2: (msk,mpk)  $\leftarrow$  HKEMMASTERKeyGen(1)   
3:  $(id^{*},st)\gets \mathcal{A}_{1}^{\mathrm{Decaps}(msk,\cdot),\mathrm{Compromise}(msk,\cdot),\mathrm{PublicKey}(\cdot)}(mpk)$    
4:  $pk^{*}\gets$  PublicKey  $(id^{*})$    
5:  $(c^{*},k_{0})\gets$  HKEM.Encaps(mpk,pk*,id*)   
6:  $k_{1}\gets \mathcal{R}$  ▷Randomly chosen key from key space K   
7:  $b\gets \mathcal{A}_2^{\mathrm{Decaps}(msk,\cdot),\mathrm{Compromise}(msk,\cdot),\mathrm{PublicKey}(\cdot)}(st,c^{*},k_b)$    
8: return b

Algorithm 17 Decapsulation Query for HKEM Attack Game  
1: Decaps(msk, id, c):  
2: if Dict[id] ≠ ∅ then  
3: (pk, sk) ← Dict[id]  
4: else  
5: (pk, sk) ← HKEM.LocalKeyGen(1 $\lambda$ )  
6: Dict[id] ← (pk, sk)  
7: end if  
8: sk_id ← HKEM.Extract(msk, id)  
9: return HKEM.Decaps(sk_id, sk, c)

The adversary's objective is to distinguish between the two scenarios. The adversary's advantage is denoted as  $Adv_{HKEMXtM}^{IND - CCA}(\mathcal{A}) = |\operatorname*{Pr}[W_0] - \operatorname*{Pr}[W_1]|$ , where  $W_0$  is the event in which it returns one in HKEM Attack Game 0, and  $W_1$  is the event in which they return one in HKEM Attack Game 1. The adversary cannot use  $id^*$  in a Compromise Query or  $(id^*, c^*)$  in a Decapsulation Query.

We can now present and prove a theorem, demonstrating that our hybrid construction utilizing the XOR-then-MAC combiner is secure under the security model established above.

Algorithm 18 Compromise Query for HKEM Attack Game  
1: Compromise(msk, id):  
2: if Dict[id] ≠ ∅ then  
3: (pk, sk) ← Dict[id]  
4: else  
5: (pk, sk) ← HKEM.LocalKeyGen(1 $\lambda$ )  
6: Dict[id] ← (pk, sk)  
7: end if  
8: sk_id ← HKEM.Extract(msk, id)  
9: return (sk, sk_id)

Algorithm 19 Public Key Query for HKEM Attack Game  
1: PublicKey(msk, id):  
2: if Dict[id] ≠ ∅ then  
3: (pk, sk) ← Dict[id]  
4: else  
5: (pk, sk) ← HKEM.LocalKeyGen(1<sup>λ</sup>)  
6: Dict[id] ← (pk, sk)  
7: end if  
8: return pk

Theorem 1. We let  $HKEM_{XtM}$  be a hybrid key encapsulation mechanism constructed using the XOR-then-MAC combiner, with a message authentication code MAC, a public-key key encapsulation mechanism KEM, and an identity-based key encapsulation mechanism IDKEM. If, for all adversaries  $A_1, A_2,$  and  $A_3$ , we determine that  $AdvKEM^{IND - CCA}(A_1)$ ,  $AdvIDKEM^{IND - CCA}(A_2)$ , and  $AdvMAC^{OT - sEUF}(A_3)$  are negligible, then for all adversaries  $A_4$ ,  $Adv_{HKEMXtM}^{IND - CCA}(A_4)$  is also negligible.

The proof is provided in Appendix A. We emphasize that our security proof follows the same structure and steps as those in [21], with adaptations made to accommodate our slightly different security definition.

# 3.3. The Full Proposal and General Security Discussion

By integrating our hybrid KEM into the KEMTLS protocol alongside a post-quantum KEM with ephemeral keys generated by the client, we can create a hybrid KEMTLS that does not require including a post-quantum key in the certificate. However, we still need to indicate which Private Key Generators (PKGs) the server supports, either by extending the certificate or modifying the protocol. The server may also provide a list of supported PKGs, allowing the client to choose one it trusts for encapsulation with the hybrid KEM.

If we select a Diffie-Hellman KEM as the classical component of our hybrid construction, the public key in the certificate will be an elliptic curve point, similar to TLS 1.3. Therefore, in the case of a new certificate, the server can generate a Certificate Signing Request (CSR) using that elliptic curve point as the public key and submit it to any existing certificate authority.

CSRs require proof of knowledge, wherein applicants sign the message using the secret key corresponding to the public key being certified, typically with ECDSA. This ensures that the applicant possesses the matching secret key. However, this process poses a risk to our proposal: unlike TLS 1.3, the keys in our construction are part of a KEM, not a signature scheme. Using the same keys for signing messages and later for secret exchange in a KEM may compromise the security of both the signature scheme and the KEM.

While not all combinations of signature schemes and KEMs can securely share keys, we demonstrate that using the same pair of keys for both an ECDSA signature and a DHKEM does not compromise the security of either cryptographic primitive. This analysis is challenging due to the lack of strong security guarantees for ECDSA signatures. Recent findings in [25] suggest that proving the security of ECDSA without relying on idealized models, such as the generic group or random oracle models, is infeasible. Nevertheless, various models in the literature reduce the security of ECDSA to solving the discrete logarithm problem or similar problems.

We model the ECDSA signature as in [26], where only Line 5 of the signing algorithm, as described in Section 2.5, is replaced by an idealized function. Our analysis shows that the security proofs for both ECDSA signatures and Diffie-Hellman KEM do not interfere with each other, even when these primitives share the same key.

We arrive at this conclusion by modeling security using two new SIG-KEM Attack Games: Game 0 and Game 1, described as Algorithms 20 and 21. These combine the Signature Attack Game with the KEM Attack Games, similar to how the two games define IND-CCA security for KEMs. The difference here is that the adversary can now query for signatures, assuming the signature scheme and KEM share the same keys. At the end of the game, the adversary outputs a bit  $b$  and a pair  $(msg*,sig*)$ . We let  $W_{0}$  represent the event where the adversary  $\mathcal{A}$  outputs  $b = 1$  in SIG-KEM Game 0, and  $W_{1}$  the event where it outputs  $b = 1$  in SIG-KEM Game 1. The advantage of a given adversary in the SIG-KEM game is the greater of  $|W_0 - W_1|$  or the probability of producing a valid forgery for a new message using the ECDSA signature in either game.

Algorithm 20 SIG-KEM Attack Game 0  
1:  $(sk, pk) \leftarrow \text{KeyGen}(1^{\lambda})$ $\triangleright$  Key generation shared between KEM and signature.  
2:  $Q \leftarrow \emptyset$ $\triangleright$  Q: set of messages sent to signing queries, initialized empty  
3:  $(c^{*}, k_{0}) \leftarrow \text{KEM.Encaps}(pk)$   
4:  $(b, msg^{*}, sig^{*}) \leftarrow \mathcal{A}^{\text{KEM.Decaps}(sk, \cdot), \text{SigningQuery}(sk, \cdot)}(pk, c^{*}, k_{0})$   
5: if SIG.Verify(pk, msg^{*}, sig^{*}) = accept and msg^{*}  $\notin$  Q then  
6: return (b, 1)  
7: else  
8: return (b, 0)  
9: end if

Algorithm 21 SIG-KEM Attack Game 1  
1:  $(sk, pk) \gets \text{KeyGen}(1^{\lambda})$   
2:  $Q \gets \emptyset$   
3:  $(c^{*}, -) \gets \text{KEM.Encaps}(pk)$   
4:  $k_{1} \stackrel{\$}{\leftarrow} K \quad \triangleright$  Randomly chosen key from key space  $K$   
5:  $(b, msg*, sig*) \gets A^{\text{KEM.Decaps}(sk, \cdot), \text{SigningQuery}(sk, \cdot)}(pk, c^{*}, k_{1})$   
6: if SIG.Verify(pk, msg*, sig*) = accept and msg*∉Q then  
7: return (b, 1)  
8: else  
9: return (b, 0)  
10: end if

Theorem 2. Assuming the computational Diffie-Hellman problem is hard and that we can efficiently verify solutions to the problem, no adversary can achieve a non-negligible advantage in the SIG-KEM Attack Games when we instantiate the signature with ECDSA and the KEM with DHKEM.

The proof is provided in Appendix B. Note that, since our proposal involves the possible sharing of keys between these distinct primitives only in the classical part of the hybrid construction, the Diffie-Hellman assumption is acceptable despite not being post-quantum.

Furthermore, as shown in the proof, information revealed by decapsulation queries does not interfere with the results or probabilities when computing responses for signing queries. Similarly, the signatures produced do not interfere with decapsulation queries, thanks to the use of different random oracles for each query type. The upper bound on the probability of breaking the KEM or the ECDSA signatures when they share the same pair of keys is simply the sum of the probabilities of an adversary breaking either the ECDSA or the KEM.

Additionally, similar proofs can be derived using alternative models for ECDSA security. Some works, such as [27,28], prove the security of ECDSA signatures in the generic group model. A security proof for key sharing between ECDSA signatures and DHKEM could also be made in that model, but it requires defining the gap Diffie-Hellman assumption in the generic model and extending the oracle to allow adversaries to query whether a triple of group elements forms a Diffie-Hellman triple.

Another model of ECDSA signature security is presented in [29], where the security proof assumes that each message is not signed twice (an assumption compatible with TLS). However, this security reduction is based on a weaker and non-standard assumption compared to the computational Diffie-Hellman problem. Using that model, a similar security proof to the one in the appendix could be derived, as that work simulates ECDSA signatures similarly. Adapting that proof, however, requires both the computational Diffie-Hellman assumption and the weaker intractable semi-logarithm assumption discussed in the article.

The security reduction from [29] applies not only to ECDSA and DSA signatures but also to Chinese SM2 [30] and Russian GOST [31] signatures, suggesting that our proposal could provide equivalent security for these signature schemes as well.

# 3.4. Migrating to Post-Quantum TLS

To provide a practical illustration of how our proposal can be used during migration, we compare it with existing proposals like KEMTLS and PQ-TLS. We also discuss some potential use cases in future scenarios.

Migrating existing systems to post-quantum protocols, such as KEMTLS or PQ-TLS, requires updates to the TLS protocol on clients, servers, and CAs. These entities must support the new algorithms. Additionally, certificate authorities must adapt their CSRs, since the current proof of knowledge—where a server proves possession of the secret key associated with the public key—assumes that the certified key belongs to a signature scheme, not a KEM. For post-quantum KEMs, proof of knowledge needs a new interactive protocol or a non-interactive zero-knowledge proof (as proposed for lattice-based KEMs in [32]).

In contrast, our proposal requires only that the client and server update their protocol; certificate authorities do not need to change, and the same protocols can be used. Instead, the protocol includes the presence of a PKG, which acts as the central authority that distributes the secret keys associated with the post-quantum IBE used in our KEM. This distribution must be authenticated.

Additionally, while existing KEMTLS and PQ-TLS proposals require servers to generate new keys and re-certify post-quantum keys, our approach allows the continued use of existing classical keys and certificates.

Figure 3 illustrates the migration process, comparing a KEMTLS protocol migration (left) with our proposal (right). Figure 4 offers more details about how our modified KEMTLS works, stressing the differences with a more typical hybrid version of KEMTLS.

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/88a42feed51a74e4dd1bed72c7fb260c56f7e5b9c44a03e032f179cae73e56ab.jpg)  
Figure 3. Side-by-side comparison between KEMTLS (left) and our proposal (right). Our approach does not require changes in the certificate authority or new post-quantum certificates. If new keys are needed, we can use the same CSRs as in TLS 1.3, whereas typical KEMTLS needs to adapt.

The specific details of the migration process depend on the scenario. Below are some example use cases.

- IoT devices: A manufacturer has devices in the market that use TLS to communicate with a server. Through software and firmware updates, the manufacturer can update all involved components, centralizing the PKG responsibility. Devices can receive the PKG's public key via updates, while the server receives its new secret key for the IBE. Since existing certificates need not be changed, the migration can proceed even if certificates are stored in ROM and cannot be updated;  
- Centralized service: An operating system manufacturer, or a group of manufacturers, offers our protocol as a service that provides automatic post-quantum protection to servers. Server administrators need only subscribe to the service; no new keys need to be generated. Multiple PKGs may exist, but limited in number. The PKG's public key can be identified by an associated number, which is signed with the server's classical key and included in the "ServerHello" message;  
- Decentralized PKGs: If the migration is not centrally managed, multiple independent PKGs may emerge. Clients and servers can migrate via operating system updates or by installing specific applications. Two trust models are possible: (1) the client can trust the server's identification of the PKG via a signed message, allowing the server to certify the PKG for the client; or (2) the PKG must be certified by an authority trusted by both the client and the server. In this latter case, the certificate needs to be extended to include both the server's and the PKG's identification, which negates the advantage of using existing certificates.

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/5d674c3f6f15005b3ab98a80b02c7190c07cc7e74fdc7267d8a45b214cf4d5cb.jpg)  
Figure 4. A more detailed view of our proposal mixing KEMTLS and IBE. The yellow boxes represent the messages sent between the client and server over the network. The gray boxes indicate computations performed locally by both the client and server. The red boxes provide additional comments on key aspects of the protocol and emphasize the differences between this proposal and a typical hybrid construction using KEMTLS.

# 4. Experiments

To evaluate the performance and feasibility of our proposed hybrid KEMTLS, we modified the KEMTLS implementation from [33] to incorporate the hybrid construction detailed in Section 3. For the identity-based post-quantum KEM, we adopted the DLP-IBE scheme from [17] using the implementation provided in [16]. The classical DHKEM implementation was sourced from the Circl library [34]. Additionally, we constructed a hybrid KEM combining Kyber [35] with DHKEM for ephemeral key encapsulation. The combiner logic and the necessary KEMTLS adaptations were implemented in the Go programming language [36].

Our proof-of-concept implementation took the form of a modified version of the Go standard library. This modified library can be linked to any Go program that uses TLS, enabling it to use our proposed hybrid KEMTLS. However, the program must explicitly specify that it wants to use the modified TLS instead of TLS 1.3, and it must also configure the connection with the relevant PKG information. Along with this modification of the TLS protocol, we developed tests and benchmarks integrated into the library's test suite, which were used to perform the performance measurements described below.

Our proposal offers three distinct deployment scenarios based on the level of information exchange between the server and client:

- KEMTLS-IBE-PDK: In environments where the client already possesses the necessary server keys, we use KEMTLS with pre-distributed keys (PDKs) as described in [37]. This scenario applies when the client and server have previously established a connection, or in IoT cases where a device always connects to the same server. This configuration enables a single-round handshake without requiring certificate chains or the IBE master public key (mpk).  
- KEMTLS-IBE: When the IBE  $mpk$  is disseminated via out-of-band channels, we use the standard KEMTLS protocol.  
- KEMTLS-IBE-MPK: For cases where the IBE  $mpk$  must be communicated during the handshake, we introduce an additional signed message following the certificate chain. This message is signed using the P256 key embedded in the leaf certificate via ECDSA.

Our initial experiment aimed to assess the performance impact of transitioning from TLS 1.3 to our proposed solution without altering the underlying TLS infrastructure. To establish a baseline, we constructed a certificate chain comprising a self-signed RSA-4096 root certificate (using SHA-384), an intermediate RSA-2048 certificate (hashed with SHA-256), and a leaf certificate with a 256-bit elliptic curve key (also hashed with SHA-256). This certificate chain configuration mirrors common internet practices, including Google's

web pages, and was used for our experiments. For the KEMTLS-IBE-MPK configuration, which requires sending the PKG mpk during transmission, we sent it as an additional signed message along with the "ServerHello" message, as described in the last use case in Section 3.4.

To compare handshake sizes, we measured the total number of bytes exchanged between the client and server, encompassing all messages. Table 1 presents the results. Note that the total handshake size slightly exceeds the sum of individual message sizes due to the inclusion of the final "Finished" message. The same certificate chain, sized at 2050 bytes, was used for all protocols except KEMTLS-IBE-PDK, as protocols with pre-distributed keys do not require certificates.

Table 1. Handshake message sizes (in bytes).  

<table><tr><td>Protocol</td><td>ClientHello</td><td>ServerHello</td><td>ClientKeyExchange</td><td>Total</td></tr><tr><td>TLS 1.3</td><td>385</td><td>2325</td><td>-</td><td>2746</td></tr><tr><td>KEMTLS-IBE-PDK</td><td>5291</td><td>974</td><td>-</td><td>6301</td></tr><tr><td>KEMTLS-IBE</td><td>1179</td><td>2979</td><td>4109</td><td>8303</td></tr><tr><td>KEMTLS-IBE-MPK</td><td>1179</td><td>6639</td><td>4109</td><td>11,963</td></tr></table>

To evaluate performance under simulated network conditions, we employed Linux Network Emulator (NetEM) [38] on a local machine running Linux 6.8 (Ubuntu 22.04.4, produced by Canonical Ltd., downloaded from official web page) with an Intel i5 3.10 GHz 8-core processor, shipped in a Lenovo Ideapad Notebook 82G0009BR, manufactured by Lenovo Group Limited in Indaiatuba, Brazil. We measured handshake time in milliseconds by timing the complete TLS handshake process. Network simulations imposed a  $1000\mathrm{Mbit/s}$  bandwidth cap and varied packet delays between  $0\mathrm{ms}$  and  $150\mathrm{ms}$ . Table 2 summarizes the results, presenting mean and standard deviation values for handshake times across different protocols and latency settings. Additionally, the table includes measurements from a real-world network scenario for comparison. The setup for the tests in simulated environments is shown in Figure 5.

Directly comparing handshake times between KEMTLS and TLS 1.3 is challenging, as KEMTLS involves an additional round-trip. However, both protocols allow application data to be sent after the first round-trip. To address this, we use the "Time-to-send-app-data" (or "SendApp Time") metric introduced in [8], which measures the delay before the client can send application data. While TLS 1.3 and KEMTLS-IBE-PDK show similar times for both the full handshake and the SendApp Time, KEMTLS-IBE and KEMTLS-IBE-MPK demonstrate significantly shorter SendApp Times, as they allow application data to be sent before the handshake is fully completed.

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/1e8d1270a59e0ac7f753b48ad882aaad12d4fd97501b572078a9f1ac436df43c.jpg)  
Figure 5. Setup for our local tests in a simulated environment. Since our tests were integrated into the Go standard library, both the client and server were Go executables, each running a different test function. By modifying a configuration structure in the source code, we were able to use various protocols over the local TCP connection, including TLS 1.3, KEMTLS, and different variations of our proposed KEMTLS-IBE. To simulate a high-bandwidth channel with different latencies, we invoked the "tc qdisc" command with different parameters before running our tests, configuring the network emulator in the Linux kernel.

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/6e0edb07cb959c7d3d2c3a61725f9b982a7521c46aabf7054a80e18fec23e88c.jpg)  
Figure 6 provides a visual representation of the handshake and SendApp time data using violin plots, illustrating the distribution of these values across different protocols and latency conditions. The first subplot shows the timings when the protocol is run locally, without introducing delays with NetEM. The following four subplots progressively introduce higher delays to simulate greater latencies.

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/5475155ae311ea21892e34ce875ca406825251b38cb9c3c512896cabca25992f.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/821a45450f727d65a6819864c284a27d3f151898a1b0d722581e5e0c65985a07.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/1e397b57dad07082a55e9aa19ac049fcbd2042a7ddfd0a752851e25da1112fec.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/4124e990db4e076870ca50a29ac340cbfd8f19731f3124d4b34a040e34ca1328.jpg)  
Figure 6. Comparison of our proposal with TLS 1.3. All timings are in milliseconds. (a) Running the protocols over a local connection without introducing any artificial latency using NetEM. (b) Introducing a latency of 1 ms with NetEM. (c) Latency of 5 ms introduced with NetEM. (d) Latency of 50 ms. (e) Latency of 150 ms. (f) Measuring timings over a real internet connection.

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/88acf39e6b54c5dd145257ec1a07812a4ea73c586c7c6f857e2e0542d724ac90.jpg)

To conduct a more realistic evaluation, we deployed a client in London, UK and a server in Dallas, USA on virtual machines hosted by different providers, as shown in Figure 7. While the measured latency between these machines ranged from  $40~\mathrm{ms}$  to  $50~\mathrm{ms}$ , we acknowledge that internet connection dynamics may vary. We executed 1000 handshake iterations for each protocol, recording the full handshake time in milliseconds. The results from these real-world tests are included in the final row of Table 2 and the last subplot of Figure 6.

Table 2. Handshake timings in milliseconds.  

<table><tr><td>Delay</td><td colspan="2">TLS 1.3</td><td colspan="2">KEMTLS-IBE-PDK</td><td colspan="4">KEMTLS-IBE</td><td colspan="4">KEMTLS-IBE-MPK</td></tr><tr><td></td><td colspan="2">Handshake Time</td><td colspan="2">Handshake Time</td><td colspan="2">Handshake Time</td><td colspan="2">SendApp Time</td><td colspan="2">Handshake Time</td><td colspan="2">SendApp Time</td></tr><tr><td></td><td>Mean</td><td>St.Dev.</td><td>Mean</td><td>St.Dev.</td><td>Mean</td><td>St.Dev.</td><td>Mean</td><td>St.Dev.</td><td>Mean</td><td>St.Dev.</td><td>Mean</td><td>St.Dev.</td></tr><tr><td>0</td><td>1.32</td><td>0.39</td><td>4.99</td><td>0.23</td><td>4.70</td><td>0.80</td><td>4.25</td><td>0.74</td><td>4.84</td><td>0.81</td><td>4.40</td><td>0.75</td></tr><tr><td>1</td><td>3.36</td><td>0.37</td><td>7.19</td><td>0.29</td><td>9.21</td><td>1.05</td><td>6.68</td><td>0.96</td><td>9.35</td><td>1.08</td><td>6.83</td><td>0.99</td></tr><tr><td>5</td><td>12.10</td><td>0.98</td><td>15.00</td><td>0.24</td><td>27.77</td><td>2.00</td><td>16.87</td><td>1.83</td><td>27.85</td><td>2.07</td><td>17.00</td><td>1.89</td></tr><tr><td>50</td><td>104.08</td><td>1.29</td><td>105.16</td><td>0.28</td><td>212.92</td><td>0.97</td><td>111.47</td><td>0.90</td><td>213.20</td><td>1.01</td><td>111.74</td><td>0.94</td></tr><tr><td>150</td><td>304.53</td><td>1.32</td><td>305.38</td><td>0.26</td><td>614.37</td><td>0.75</td><td>312.63</td><td>0.73</td><td>614.53</td><td>0.57</td><td>312.85</td><td>0.55</td></tr><tr><td>Real</td><td>97.74</td><td>0.84</td><td>99.23</td><td>0.70</td><td>197.28</td><td>1.69</td><td>100.49</td><td>1.30</td><td>197.51</td><td>1.66</td><td>100.70</td><td>1.05</td></tr></table>

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/0da7dfca0ff84c24714f7642714adc69d638b87e66456dbf5efd233c66c00656.jpg)  
Figure 7. Setup for remote experiments over a real network. We used the same client and server configuration as in the simulated environment and ran the same tests. However, the client and server were deployed on different rented machines across different continents. Instead of configuring the Linux network emulator, we connected them over a real internet connection using different TLS protocols.

The data show that using our protocol, clients need to wait between  $2.6\%$  and  $7.1\%$  longer before being able to send application data when connecting to a remote server with latencies typical of an Internet connection ( $\geq 50$  ms). The difference is larger in low-latency environments, likely because the slower algorithms used by IBE have a greater impact in such scenarios. Additionally, the data indicate that in high-bandwidth scenarios, sending or not sending an additional master public key  $(mpk)$  has minimal impact on overall performance.

To further evaluate how our proposal compares with other hybrid KEMTLS constructions, we conducted a second set of tests simulating a future TLS infrastructure that is fully resistant to quantum attacks. In this scenario, secret sharing and authentication are exclusively handled by hybrid KEMTLS schemes, and certificate chains are updated to use hybrid signature algorithms. The leaf certificate may optionally include an IBE master public key (mpk) for KEMTLS-IBE-MPK, as described in the last use case in Section 3.4.

We selected several NIST Level 3 post-quantum KEMs for testing. This security level aligns with the DLP-IBE scheme, which requires a power-of-two value for the lattice dimension parameter  $\mathrm{N}$  [17]. A lattice dimension of 512 offers approximately 80-bit security (below NIST Level 1), while increasing  $\mathrm{N}$  to 1024 yields around 192 bits of security, suitable for NIST Level 3. Although some studies, such as [22], explore modifications for 128-bit security, these changes have minimal impact on ciphertext size and do not affect the master public key length. Therefore, NIST Level 3 is ideal for leveraging this IBE construction.

To comprehensively assess our proposal's performance in a fully post-quantum TLS environment, we conducted a second set of experiments. We combined various post-quantum KEMs with classical DHKEM to create different hybrid KEMTLS configurations. Simulating a future post-quantum ecosystem, we incorporated post-quantum certificate chains using a hybrid signature scheme combining ECDSA and the Dilithium-3 post-quantum signature [39]. These certificate chains consist of a root (omitted during transmission), an intermediate, and a leaf certificate. Table 3 summarizes the cumulative handshake message sizes for these configurations. The experimental methodology follows the approach in [8] for comparative analysis.

Table 3. Handshake size (in bytes) comparing our Hybrid KEMTLS construction with traditional Hybrid KEMTLS protocols. All scenarios utilize a hybrid combination of DHKEM and a post-quantum KEM.  

<table><tr><td>Hybrid Algorithms</td><td>ClientHello</td><td>ServerHello</td><td>ClientKeyExchange</td><td>Total</td></tr><tr><td>DHKEM + Saber</td><td>1379</td><td>11,798</td><td>1225</td><td>14,438</td></tr><tr><td>DHKEM + Kyber</td><td>1571</td><td>11,994</td><td>1225</td><td>14,826</td></tr><tr><td>DHKEM + NTRU HPS</td><td>1317</td><td>11,581</td><td>1067</td><td>14,001</td></tr><tr><td>DHKEM + NTRU-HRSS</td><td>1525</td><td>11,996</td><td>1239</td><td>14,832</td></tr><tr><td>KEMTLS-IBE</td><td>1595</td><td>10,781</td><td>4109</td><td>16,596</td></tr><tr><td>KEMTLS-IBE-MPK</td><td>1595</td><td>14,384</td><td>4109</td><td>20,124</td></tr></table>

Mirroring our previous evaluation, we conducted experiments on a local machine simulating networks with varying latencies and packet loss. Each scenario included 1000 handshake measurements, with mean and standard deviation calculated. Additionally, handshake timings were captured for a client and server connected over the Internet, geographically separated.

Figure 8 presents violin plots comparing our proposal's handshake times with other hybrid KEMTLS algorithms under various latency conditions. Each subplot corresponds to a specific latency setting. The first subplot shows the algorithms running locally without any artificial delay as in the previous tests. The next four subplots represent increasing latencies simulated with NetEm, and the final subplot shows timings for client-server connections over the Internet, with geographically distant locations. Detailed data for all configurations are available in Table 4.

Table 4. Handshake time (in milliseconds) for various hybrid KEMTLS configurations.  

<table><tr><td>Latency</td><td colspan="2">DHKEM + Saber</td><td colspan="2">DHKEM + Kyber</td><td colspan="2">DHKEM + NTRU-HPS</td><td colspan="2">DHKEM + NTRU-HRSS</td><td colspan="2">KEMTLS-IBE</td><td colspan="2">KEMTLS-IBE-MPK</td></tr><tr><td></td><td>Mean</td><td>St.Dev.</td><td>Mean</td><td>St.Dev.</td><td>Mean</td><td>St.Dev.</td><td>Mean</td><td>St.Dev.</td><td>Mean</td><td>St.Dev.</td><td>Mean</td><td>St.Dev.</td></tr><tr><td>0</td><td>24.43</td><td>3.60</td><td>24.39</td><td>3.47</td><td>24.60</td><td>3.65</td><td>24.55</td><td>3.65</td><td>15.47</td><td>2.48</td><td>15.18</td><td>2.45</td></tr><tr><td>1</td><td>29.76</td><td>3.47</td><td>29.68</td><td>3.06</td><td>29.73</td><td>3.47</td><td>29.68</td><td>2.81</td><td>21.46</td><td>3.68</td><td>21.56</td><td>3.50</td></tr><tr><td>5</td><td>46.17</td><td>3.14</td><td>45.72</td><td>2.82</td><td>46.14</td><td>2.96</td><td>45.94</td><td>2.89</td><td>47.70</td><td>4.38</td><td>47.67</td><td>4.25</td></tr><tr><td>50</td><td>227.24</td><td>2.76</td><td>227.24</td><td>3.06</td><td>228.06</td><td>4.39</td><td>227.39</td><td>2.88</td><td>234.61</td><td>3.53</td><td>235.06</td><td>3.39</td></tr><tr><td>150</td><td>627.14</td><td>2.38</td><td>626.96</td><td>2.43</td><td>627.41</td><td>2.65</td><td>627.22</td><td>2.48</td><td>628.82</td><td>5.32</td><td>627.38</td><td>4.34</td></tr><tr><td>Real</td><td>217.99</td><td>2.85</td><td>217.96</td><td>3.11</td><td>219.00</td><td>2.81</td><td>218.38</td><td>3.10</td><td>214.32</td><td>2.58</td><td>309.44</td><td>3.18</td></tr></table>

A surprising outcome was the shorter handshake times for KEMTLS-IBE compared to other hybrid KEMTLS constructions, despite its larger message sizes. However, these performance differences were minimal, smaller even than variations observed in local, latency-free environments. This suggests that while KEMTLS-IBE may incur some network overhead, its computational efficiency compensates, resulting in faster overall handshake times. Simulation data indicate that increased latency could potentially reverse this trend, favoring other hybrid algorithms.

Another notable result is that, while not observed in simulation, KEMTLS-IBE-MPK performed significantly worse in a real network. We speculate that adding the  $mpk$  to the certificate crossed a certain threshold, making the message too large to transfer at comparable speeds.

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/66640a14a20f6084a2bfea9b6fb5d166c384e62065f98cbfe69b9209966de2c0.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/b5bb300a62f81bf6d2e69757130fe30ca1ea7d1aa53627733c770c5283bc34e9.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/e15ae85c942ce8a0b5954d54ee5a66cbf6638e6a157f5bf31dc3d15111a4bc47.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/19dfe95a4262628b54df4107d31516c58aa2e7c668cb9f0e799a3e07c9ef2d2b.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/ac11ed60e1ecaead8cb0c9fd3b31d5217e088cf0c38b7c3a400aec38f08f3c83.jpg)  
Figure 8. Comparison of our proposal with other hybrid algorithms. All timings are in milliseconds. (a) Running the protocols over a local connection without introducing any artificial latency with NetEM. (b) Introducing a latency of 1 ms with NetEM. (c) Latency of 5 ms introduced with NetEM. (d) Latency of 50 ms introduced. (e) Latency of 150 ms. (f) Measuring the timings over a real Internet connection.

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/4c806435ed90b4860c7cf3f0966d371b973b472544defcf4a76449b4bcd18c2e.jpg)

We also evaluated the performance of KEMTLS-IBE-PDK, a variant that uses pre-distributed keys, against other hybrid KEMTLS constructions with pre-distributed keys.

Table 5 compares handshake message sizes for these configurations, while Table 6 and Figure 9 compare the timings. As in the previous graphs, the first subplot represents algorithms running without artificial delays on the same machine, the next four subplots introduce increasingly higher delays using NetEm, and the final subplot shows timings over a real internet connection between distant geographic locations.

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/7adf027e664894189df57474e61444b9abff56adc654f6b21473fef86ed5101c.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/3081f168ed8012d8988839baf87eaf22646a04c551449ae48286b48203e937fc.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/8b27796437a346e945dcc706356fae7845d21bbd164c7e3964df64a9a9167d5c.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/d73b7749ba8d4623aad5f4a890ced3258cdf82a5ecc085a06909d12c23a484af.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/d7d8b235b6f9aca4b1dc5984d962df904d5aecc70816608a3bfe9f4f0df97d6f.jpg)  
Figure 9. Comparison of our proposal with other hybrid algorithms using pre-distributed keys. All timings are in milliseconds. (a) Running the protocols over a local connection without introducing any artificial latency using NetEM. (b) Introducing a latency of 1 ms with NetEM. (c) Latency of 5 ms introduced with NetEM. (d) Latency of 50 ms introduced. (e) Latency of 150 ms. (f) Measuring timings over a real Internet connection.

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/6ded648e-e0d0-45ce-8eb1-fdc1cfe4b0e2/87da7b43bb437628b9782cfc7e58525bf64bac3184d6ece06cbc148275c9c471.jpg)

Table 5. Handshake size (in bytes) comparing our Hybrid KEMTLS construction with traditional Hybrid KEMTLS protocols using pre-distributed keys.  

<table><tr><td>Hybrid Algorithms</td><td>ClientHello</td><td>ServerHello</td><td>Total</td></tr><tr><td>DHKEM + Saber (PDK)</td><td>2601</td><td>1331</td><td>3963</td></tr><tr><td>DHKEM + Kyber (PDK)</td><td>2793</td><td>1326</td><td>4185</td></tr><tr><td>DHKEM + NTRU HPS (PDK)</td><td>2381</td><td>1168</td><td>3585</td></tr><tr><td>DHKEM + NTRU-HRSS (PDK)</td><td>2797</td><td>1376</td><td>4209</td></tr><tr><td>KEMTLS-IBE-PDK</td><td>5707</td><td>1331</td><td>7033</td></tr></table>

Table 6. Handshake time in milliseconds when server keys were pre-distributed.  

<table><tr><td>Latency</td><td colspan="2">Saber (PDK)</td><td colspan="2">Kyber (PDK)</td><td colspan="2">NTRU-HPS (PDK)</td><td colspan="2">NTRU-HRSS (PDK)</td><td colspan="2">KEMTLS-IBE-PDK</td></tr><tr><td></td><td>Mean</td><td>St.Dev.</td><td>Mean</td><td>St.Dev.</td><td>Mean</td><td>St.Dev.</td><td>Mean</td><td>St.Dev.</td><td>Mean</td><td>St.Dev.</td></tr><tr><td>0</td><td>22.55</td><td>3.18</td><td>22.13</td><td>2.91</td><td>22.38</td><td>3.08</td><td>22.60</td><td>3.20</td><td>15.26</td><td>2.47</td></tr><tr><td>1</td><td>25.26</td><td>3.13</td><td>25.67</td><td>3.14</td><td>25.48</td><td>3.09</td><td>25.72</td><td>3.25</td><td>22.66</td><td>4.88</td></tr><tr><td>5</td><td>34.82</td><td>2.92</td><td>35.19</td><td>2.87</td><td>35.20</td><td>2.95</td><td>35.44</td><td>2.94</td><td>40.26</td><td>4.66</td></tr><tr><td>50</td><td>128.64</td><td>4.03</td><td>128.55</td><td>4.21</td><td>128.87</td><td>4.25</td><td>129.37</td><td>4.23</td><td>127.19</td><td>4.79</td></tr><tr><td>150</td><td>326.82</td><td>2.63</td><td>326.40</td><td>2.26</td><td>326.95</td><td>2.35</td><td>327.06</td><td>2.56</td><td>323.71</td><td>1.79</td></tr><tr><td>Real</td><td>121.29</td><td>3.15</td><td>121.14</td><td>2.96</td><td>120.93</td><td>2.86</td><td>121.10</td><td>2.94</td><td>118.27</td><td>2.84</td></tr></table>

Despite the larger message sizes, our proposal demonstrated shorter handshake times under certain simulated and real-world network conditions. This unexpected result is likely due to the minor impact of network latency compared to the computational efficiency of our implementation. In the pre-distributed key scenario, algorithmic optimizations appear to play a more significant role in determining overall performance. Further research is required to evaluate all algorithms under equivalent optimization levels to establish a more definitive comparison.

# 5. Conclusions

This paper presents a hybrid Key Encapsulation Mechanism (KEM) for TLS 1.3, combining classical public key infrastructure (PKI) with identity-based encryption (IBE). Our approach aims to ease the transition to post-quantum cryptography by minimizing disruptions to existing TLS infrastructure and certificate management practices.

# Summary of Contributions

- Hybrid KEMTLS Protocol: We introduce a novel hybrid KEMTLS protocol that integrates traditional public-key cryptography with post-quantum identity-based encryption. This approach enhances security by providing resilience against both classical and quantum adversaries;  
- Practical Implementation: Our implementation demonstrates the feasibility of achieving post-quantum security without requiring immediate modifications to existing TLS infrastructure. By leveraging identity-based encryption, we streamline key management and reduce dependency on certificate authorities;  
- Rigorous Security Analysis: We perform a comprehensive security analysis, demonstrating the hybrid KEMTLS protocol's resistance to various attacks, including chosen-ciphertext attacks. The use of combiners ensures security even in the presence of vulnerabilities in individual components;  
- Performance Evaluation: Through extensive experimentation, we show that our hybrid KEMTLS protocol delivers comparable performance to existing post-quantum solutions while minimizing disruptions to the current TLS ecosystem.

# Implications for TLS Infrastructure

Integrating identity-based encryption into TLS 1.3 offers several practical benefits:

- Minimal Infrastructure Impact: Our hybrid approach requires minimal changes to existing TLS infrastructure. By deriving keys from server identities, we eliminate the need for post-quantum key embedding in certificates, ensuring a smoother transition to post-quantum security;  
- Scalability and Compatibility: The protocol integrates seamlessly with existing PKI systems, enabling organizations to adopt post-quantum security incrementally without overhauling their cryptographic infrastructure;  
- Enhanced Security Posture: By combining classical and post-quantum cryptography, we strengthen the overall security posture, ensuring resilience even if vulnerabilities are found in individual cryptographic components.

# Future Work

Building on this research, several avenues for future work can be explored to further improve the hybrid KEMTLS protocol:

- IBE Scheme Optimization: Investigate techniques to optimize IBE schemes, focusing on reducing computational overhead and ciphertext sizes, and exploring novel constructions to improve protocol performance;  
- Integration of Emerging Post-Quantum Algorithms: Expand the hybrid KEMTLS protocol to support emerging post-quantum algorithms, such as lattice-based and code-based schemes, to create more versatile and resilient solutions;  
- Client Authentication: Extend the protocol to support client authentication using identity-based signatures or other post-quantum signature mechanisms, enabling comprehensive post-quantum security for both parties;  
- Scalability and Deployment Analysis: Conduct in-depth studies to evaluate the protocol's performance and scalability in large-scale environments, including cloud and distributed systems, identifying potential bottlenecks and optimization opportunities;  
- Advanced Security Measures: Explore the integration of multi-factor authentication and hardware-based security components to further enhance the protocol's security;  
- Application Impact Assessment: Evaluate the impact of the protocol on existing TLS-dependent applications and services and develop best practices for smooth adoption;  
- Interoperability with Classical TLS: Design mechanisms to ensure seamless interoperability between the hybrid KEMTLS protocol and traditional TLS systems, facilitating gradual adoption and providing fallback options.

The proposed hybrid KEMTLS protocol represents a significant step toward achieving post-quantum security within the TLS framework. By combining traditional PKI with identity-based encryption, we offer a practical and efficient solution for organizations transitioning to a post-quantum future. Our research addresses current security challenges while laying the groundwork for future advancements in secure communications.

This work demonstrates that post-quantum cryptographic solutions can be integrated into existing systems, facilitating widespread adoption. The hybrid KEMTLS protocol provides a robust and scalable approach to securing digital communications in an evolving threat landscape.

Author Contributions: Conceptualization, T.L.A. and R.C.; methodology, T.L.A. and R.C.; software, T.L.A.; validation, R.C.; formal analysis, T.L.A.; investigation, T.L.A.; resources, T.L.A. and R.C.; data curation, T.L.A.; writing—original draft preparation, T.L.A.; writing—review and editing, R.C.; visualization, T.L.A. and R.C.; supervision, R.C.; project administration, T.L.A. All authors have read and agreed to the published version of the manuscript.

Funding: This study was financed in part by the Fundação de Amparo à Pesquisa e Inovação do Estado de Santa Catarina (Fapesc), granted by CP 48/2021.

Institutional Review Board Statement: Not applicable.

Informed Consent Statement: Not applicable.

Data Availability Statement: Data and source code for our experiments can be obtained in [40].

Acknowledgments: We thank Alexandre Augusto Giron for suggestions about implementation. We also acknowledge the Technology Innovation Institute (TII), Abu Dhabi, for its support.

Conflicts of Interest: The authors declare no conflicts of interest. The funders had no role in the design, conduct, analysis, or interpretation of the study; in the writing of the manuscript; or in the decision to submit the manuscript for publication.

# Appendix A

Proof of Theorem 1. The proof consists of two steps. First, we assume that the classical Key Encapsulation Mechanism (KEM) is stronger than the identity-based KEM (IDKEM). In the second step, we assume the IDKEM is stronger. From these two cases, we conclude that in both scenarios, the security of the hybrid KEM is equivalent to the security of the strongest component. This means that even if one of the primitives is broken, the hybrid construction remains secure due to the strength of the other.

In both steps, the proof follows the standard hybrid argument, commonly used in indistinguishability proofs. We demonstrate that an adversary cannot distinguish between two different scenarios by gradually transforming one scenario into another through a series of intermediate "hybrid" scenarios. We show that an adversary can detect these gradual changes only if they are capable of breaking one of the security assumptions (either of the KEM or IDKEM).

Step 1: Assuming that KEM is safer than IDKEM.

In this step, we assume that the classical KEM is more secure than IDKEM. To prove that the security of our hybrid KEM remains as strong as the KEM in this case, we introduce hybrid games that transition between the two scenarios. We gradually replace real keys with random ones, demonstrating that an adversary cannot distinguish between these scenarios unless they can break the underlying KEM.

Hybrid Game 2 and 3: This game is described below and using Algorithm 17. It lies between hybrid KEM Game 0 and hybrid KEM Game 1. In Game 2, we replace the real key produced by KEM.Encaps with a randomly chosen uniform key while keeping the ciphertext  $c_{1}$  intact. However, the key produced by IDKEM.Encaps remains unchanged. To ensure consistent behavior, the decapsulation query returns the same random value whenever it decapsulates  $c_{1}$ .

Algorithm A1 Hybrid Attack Game 2 and 3  
1:  $id^{*}\gets \emptyset$    
2: Dict  $\leftarrow$  EmptyDictionary()   
3:  $(msk,mpk)\gets HKEM.MasterKeyGen(1^{\lambda})$    
4:  $(id^{*},st)\gets A_{1}^{\text{Decaps}(msk,\cdot),\text{Compromise}(msk,\cdot),\text{PublicKey}(\cdot)}(mpk)$    
5:  $pk^{*}\gets \text{PublicKey}(id^{*})$    
6:  $(c_1,k_{1a}\parallel k_{1b})\gets \text{KEM.Encaps}(pk^{*})$    
7:  $(c_2,k_{2a}\parallel k_{2b})\gets \text{IDKEM.Encaps}(mpk,id^{*})$    
8:  $k_{1a}\parallel k_{1b}\stackrel {\S}{<  }K$  Randomly chosen key from key space K   
9:  $k_{kem}\gets k_{1a}\oplus k_{2a}$    
10:  $k_{mac}\gets k_{1b}\parallel k_{2b}$    
11:  $c\gets (c_1,c_2)$    
12:  $t\gets \mathsf{MAC}_{k_{mac}}(c)$    
13:  $b\gets A_2^{\text{Decaps}(msk,\cdot),\text{Compromise}(msk,\cdot),\text{PublicKey}(\cdot)}(st,(c,t),k_{kem})$    
14: return b

The primary difference between Games 2 and 3 and Hybrid KEM Game 0 for  $HKEM_{XtM}$  lies in the challenge. In Hybrid Game 2, we maintain consistency in the decapsulation query by checking if the ciphertext matches  $c_1$ , and if it does, we return the same random value every time. In Hybrid Game 3, this consistency is not maintained; each decapsulation of  $c_1$  returns a freshly generated random key.

Algorithm A2 Decapsulation Query for Hybrid Attack Games 2 and 3  
1: Decaps(msk, id, c):  
2: if Dict[id] ≠ ∅ then  
3: (pk, sk) ← Dict[id]  
4: else  
5: (pk, sk) ← HKEM.LocalKeyGen(1 $\lambda$ )  
6: Dict[id] ← (pk, sk)  
7: end if  
8: sk_id ← HKEM.Extract(msk, id)  
9: (c'_1, c'_2) ← c  
10: k'_1a || k'_1b ← KEM.Decaps(sk, c'_1)  
11: if c'_1 = c_1 then  
12: k'_1a || k'_1b ← k_1a || k_1b  
13: end if  
14: k_2a || k_2b ← IDKEM.Decaps(sk_id, c'_2)  
15: k_ Kem ← k'_1a ⊕ k_2a  
16: k_mac ← k'_1b || k_2b  
17: if t ≠ MAC_kmac(c) then  
18: return  $\bot$   
19: else  
20: return k_ Kem  
21: end if

Clearly, distinguishing between Hybrid KEM Game 2 and Hybrid KEM Game 0 is as hard as distinguishing between KEM Game 0 and KEM Game 1: if an adversary  $\mathcal{B}$  could distinguish between both of them, it could be used to produce an adversary  $\mathcal{A}_1$  capable of breaking the KEM security as described in Section 2.2. To show this, we build adversary  $\mathcal{A}_1$  as follows:

- Initialization: Adversary  $\mathcal{A}_1$  sets up the environment, initializing counters and variables, and selects one of the identities for the key encapsulation process (Algorithm A3).

Algorithm A3 Initialization for Adversary  $\mathcal{A}_1$  
1: procedure  $\mathcal{A}_1(1^\lambda, pk, c*, k*)$   
2: Dict  $\leftarrow$  EmptyDictionary()  
3:  $k \stackrel{\$}{\leftarrow} \{1, \ldots, p\}$   
4: count  $\leftarrow 0$   
5:  $(mpk, msk) \leftarrow HKEM/masterKeyGen(1^\lambda)$   
6:  $\mathcal{B}(mpk) \triangleright \mathcal{A}_1$  initializes adversary  $\mathcal{B}$  by providing the  $mpk$ .  
7: end procedure

- Decapsulation Query: Whenever  $\mathcal{B}$  asks to decapsulate a ciphertext for a specific identity,  $\mathcal{A}_1$  either performs the decapsulation using the KEM or checks for the secret key to perform decapsulation for IDKEM:

- If no key is found for the queried identity, a new key is generated and stored;  
- If the current query matches the chosen identity  $k$ ,  $\mathcal{A}_1$  performs the decapsulation using its own decapsulation challenge from the KEM.

Details are shown in Algorithm A4.

Algorithm A4 How Adversary  $\mathcal{A}_1$  responds to decapsulation queries.  
1: procedure  $\mathcal{A}_1(msk, id_i, c_i)$   
2:  $(pk_i, sk_i) \gets \text{Dict.get}(id_i)$   
3: if no key was found in Dict then  
4: count  $\leftarrow$  count + 1  
5: if count = k then  
6: Dictstore(id_i, (pk, ∅))  
7:  $k_i \gets \text{Decaps}(c_i[0])$  ▷  $\mathcal{A}_1$  runs its own decapsulation query.  
8: else  
9:  $(pk_i, sk_i) \gets \text{HKEM.KeyGen}(1^{\lambda})$   
10: Dictstore(id_i, (pk_i, sk_i))  
11: end if  
12: end if  
13: Use either msk or the decapsulation of  $c_i$  to compute the IDKEM decapsulation.  
14: Provide a valid response to  $\mathcal{B}$ .  
15: end procedure

- Compromise Query: If  $\mathcal{B}$  asks to compromise an identity,  $\mathcal{A}_1$  reveals the corresponding secret key unless the query matches the target identity  $k$ , in which case  $\mathcal{A}_1$  halts. If the compromised identity is the chosen target,  $\mathcal{A}_1$  halts because it cannot proceed with the game. Details are shown in Algorithm A5.

Algorithm A5 How Adversary  $\mathcal{A}_1$  responds to compromise queries.  
1: procedure  $\mathcal{A}_1(id_i)$   
2: if no key was found in Dict then  
3: count  $\leftarrow$  count + 1  
4: if count = k then  
5:  $\mathcal{A}_1$  cannot succeed and halts.  
6: else  
7:  $(pk_i, sk_i) \gets HKEM.KeyGen(1^{\lambda})$   
8: Dict/store(idi, (pki, ski))  
9: end if  
10: end if  
11: if  $sk_i = \emptyset$  then  
12:  $\mathcal{A}_1$  cannot succeed and halts.  
13: end if  
14:  $sk_{id_i} \gets HKEM.Extract(msk, id_i)$   
15: return  $(sk_i, sk_{id_i})$   
16: end procedure

- Public Key Query: If  $\mathcal{B}$  requests the public key of an identity,  $\mathcal{A}_1$  checks the dictionary and returns the corresponding public key or creates a new one. If the queried identity is the target  $k$ ,  $\mathcal{A}_1$  returns the challenge's public key  $pk$ . Details are shown in Algorithm A6.

Algorithm A6 How Adversary  $\mathcal{A}_1$  responds to public key queries.  
1: procedure  $\mathcal{A}_1(id_i)$   
2:  $(pk_i, sk_i) \gets \text{Dict.get}(id_i)$   
3: if no key was found in Dict then  
4: count  $\leftarrow$  count + 1  
5: if count = k then  
6: Dictstore(id_i, (pk, ∅))  
7: return pk  
8: else  
9:  $(pk_i, sk_i) \gets \text{HKEM.KeyGen}(1^{\lambda})$   
10: Dictstore(id_i, (pk_i, sk_i))  
11: end if  
12: end if  
13: return  $pk_i$   
14: end procedure

- Challenge: When  $\mathcal{B}$  selects the target identity for its attack,  $\mathcal{A}_1$  obtains the identity public key from the dictionary. Then, it submits the challenge ciphertext  $c*$  and encapsulated key  $k*$  to  $\mathcal{B}$ , which can be produced if the recovered public key is the same than the one that  $\mathcal{A}$  received during initialization. Details are shown in Algorithm A7.

Algorithm A7 How Adversary  $\mathcal{A}_1$  responds when  $\mathcal{B}$  chooses which identity it will attack.  
1: procedure  $\mathcal{A}_1(id_i)$   
2:  $(pk_i, sk_i) \gets \text{Dict.get}(id_i)$   
3: if  $pk_i \neq pk$  then  
4:  $\mathcal{A}_1$  cannot succeed and halts.  
5: end if  
6:  $\mathcal{A}_1$  gets the challenge  $(c*, k*)$  from its challenger  
7: return  $(c*, k*)$   
8: end procedure

- Finalization: When adversary  $\mathcal{B}$  finalizes returning some bit  $b$ , adversary  $\mathcal{A}_1$  also finalizes sending this same value  $b$  to its own KEM challenger.

Note that when the adversary  $\mathcal{A}_1$  interacts with KEM Game 0, it produces responses for  $\mathcal{B}$  that are consistent with Hybrid KEM Game 0. Similarly, when  $\mathcal{A}_1$  interacts with KEM Game 1, its responses are consistent with Hybrid KEM Game 2. The adversary  $\mathcal{A}_1$  produces a coherent output without halting only if it correctly guesses the value of  $k$  during initialization; otherwise, it halts during the challenge phase or in response to a decapsulation query. The probability of guessing correctly is  $1/p$ . Assuming this, the probability of  $\mathcal{A}_1$  succeeding is exactly the same as the probability of  $\mathcal{B}$  succeeding. Therefore, if  $W_0$  denotes the event where adversary  $\mathcal{B}$  outputs one in Hybrid KEM Game 0, and  $W_2$  denotes the event in Hybrid KEM Game 2, we have the same probability of success for the corresponding adversary  $\mathcal{A}_1$ :

$$
A d v _ {K E M} ^ {I N D - C C A} \left(\mathcal {A} _ {1}\right) \geq \frac {1}{p} \left| P r \left[ W _ {2} \right] - P r \left[ W _ {0} \right] \right|
$$

This result provides a negligible upper bound for distinguishing between the two games:

$$
| P r [ W _ {2} ] - P r [ W _ {0} ] | \leq p \cdot A d v _ {K E M} ^ {I N D - C C A} (\mathcal {A} _ {1})
$$

Hybrid Game 3: This hybrid game is very similar to Hybrid Game 2. The key difference is that we no longer maintain consistent responses for decapsulation queries when the adversary attempts to decapsulate the value  $c_{1}$ . Instead, if such a query is made, we

return the actual decapsulation result. In other words, we omit Lines 11 and 12 in the Decapsulation procedure described in Algorithm A2. Other than this change, Hybrid Game 3 is defined exactly as Hybrid Game 2.

Notice that in Hybrid Game 3, the only way for the adversary to distinguish a difference in queries compared to Hybrid Game 2 is by making a decapsulation query where the second element matches the one in the challenged ciphertext, while the first element differs. Additionally, the adversary must produce a valid tag that is accepted by the MAC; otherwise, in both Hybrid games, the decapsulation query returns  $\perp$ .

Therefore, if there existed an adversary  $\mathcal{B}$  capable of distinguishing between Hybrid Game 3 and Hybrid Game 2, we could construct an adversary  $\mathcal{A}_2$  that successfully wins the MAC Attack Game (Section 2.4). We build  $\mathcal{A}_2$  as follows:

- Initialization: Adversary  $\mathcal{A}_2$  aims to break the MAC security by controlling the right-most bits of the key, which are generated by IDKEM. These bits cannot be treated as independent, random, and uniform in this game, so it is crucial to control them in the MAC key. The steps are as follows:

1. We use the KEM, IDKEM, and MAC algorithms to initialize adversary  $\mathcal{B}$  with key  $mpk$ , providing valid responses for all queries made by  $\mathcal{B}$ .  $\mathcal{A}_2$  interacts with  $\mathcal{B}$  in the same way as a legitimate challenger would, until  $\mathcal{B}$  issues its challenge by selecting  $id$  as the target identity. We let  $pk$  be the corresponding public key associated with this identity;  
2. We use the IDKEM and KEM algorithms to generate an encapsulation  $c^*$  for the identity  $id$  while also obtaining the secret  $k_2$  produced by IDKEM and the encapsulation  $c_2$ ;  
3. Return  $(id,1,k_2)$

- Finalization:  $\mathcal{A}_2$  continues interacting with  $\mathcal{B}$  to attempt to produce a forgery. It follows the steps below:

1. Sends  $((c*, \text{tag*}), k*)$  as challenge to  $\mathcal{B}$ . Here,  $c_*$  is the encapsulation previously generated for  $id$ ,  $\text{tag*}$  is the tag returned by the challenger, and  $k_*$  is a random and uniformly chosen value;  
2. Continues using the KEM, IDKEM, and MAC algorithms to generate valid and consistent responses for all the queries made by  $\mathcal{B}$ , provided that no decapsulation query involving  $c_{1}$  is sent;  
3. If a decapsulation query involving  $c_{1}$  and a given tag is received, it uses the Verification procedure to check the validity of the tag. If the tag is rejected,  $\bot$  is returned as response. Otherwise,  $A_{2}$  halts and submits the tag as a successful forgery.

As discussed, the probability of  $\mathcal{A}_2$  succeeding is equivalent to the probability of  $\mathcal{B}$  detecting a difference between Hybrid Game 2 and Hybrid Game 3, which corresponds to the probability that it forges a valid tag for the MAC. Therefore, we obtain the following upper bound:

$$
\left| P r \left[ W _ {3} \right] - P r \left[ W _ {2} \right] \right| \leq A d v _ {M A C} ^ {O T - s E U F} \left(\mathcal {A} _ {2}\right)
$$

Finally, there is no difference between Hybrid Game 3 and KEM Game 1. In both games, the true decapsulation result is returned for all queries, without attempting to maintain consistency with the encapsulation from the challenge. In Hybrid Game 3, the secret is computed using a XOR operation between a random, uniform value and some other value  $k_{2a}$  (as in Hybrid Attack Games 2 and 3, line 9). The result of this XOR operation is also a random and uniform value. Therefore, there is no difference between the two games:

$$
\left| P r \left[ W _ {1} \right] - P r \left[ W _ {3} \right] \right| = 0
$$

By combining all these results, we conclude that for any adversary  $\mathcal{A}_4$ , there exist adversaries  $\mathcal{A}_1$  and  $\mathcal{A}_3$  such that

$$
A d v _ {H K E M _ {X t M}} ^ {I N D - C C A} \left(\mathcal {A} _ {4}\right) \leq p \cdot A d v _ {K E M} ^ {I N D - C C A} \left(\mathcal {A} _ {1}\right) + A d v _ {M A C} ^ {O T - s E U F} \left(\mathcal {A} _ {3}\right)
$$

Therefore, if KEM is more secure than IDKEM, we can use this upper bound while ignoring the security of IDKEM.

Step 2: Assuming IDKEM is more secure than KEM.

In the previous step, we demonstrate that it is possible to ignore the security of IDKEM and state the security of HKEM purely in terms of the security of KEM and MAC. Thus, even if IDKEM is completely insecure, this does not necessarily compromise the security of HKEM.

In this step, we show that it is also possible to express the security of HKEM solely in terms of IDKEM and MAC security, ignoring KEM. Therefore, even if KEM is completely insecure, HKEM still remains secure based on the other primitives.

We now introduce the new hybrid games: Game  $2'$  and Game  $3'$ . Since they are very similar to Games 2 and 3, we describe them briefly and explain how they help complete the proof.

Hybrid Game  $2'$ : The primary difference here is that instead of replacing the KEM secret (as in Line 8 of Hybrid Attack Games 2 and 3) with a random, uniform value, we replace IDKEM secret, i.e., " $k_{2a}||k_{2b}\stackrel {\$}{\leftarrow}K''$ . We then show that if an adversary can distinguish between Hybrid Game  $2'$  and Hybrid KEM Game 0, this adversary can be used to construct an adversary  $\mathcal{A}_3$  that breaks the IND-CCA security for IDKEM. The remainder of the proof is analogous, except that adversary  $\mathcal{A}_3$  does not need to guess which identity will be attacked. Since both KEMs are in the multi-user setting,  $\mathcal{A}_3$  can make queries to respond to all of  $\mathcal{B}'$  queries. Adversary  $\mathcal{A}_3$  chooses which identity to attack only after the adversary  $\mathcal{B}$  makes its own choice. This provides us with the following upper bound:

$$
\left| P r \left[ W _ {2} ^ {\prime} \right] - P r \left[ W _ {0} \right] \right| \leq A d v _ {I D K E M} ^ {I N D - C C A} (\mathcal {A} _ {3})
$$

Hybrid Game  $3'$ : Similar to Hybrid Game 3, we modify the Decapsulation query in Hybrid Game  $2'$  to always return the correct decapsulation, without maintaining consistency with the random value that replaced the decapsulation of  $c_2$  in Hybrid Game  $2'$ . As before, distinguishing between Game  $2'$  and Game  $3'$  is possible only if an adversary can forge a valid MAC tag. In this case,  $\mathcal{A}_3$  works as before, but instead controlling the rightmost bits of the MAC key, it controls the leftmost bits which must be consistent with the secret  $k_1$  produced by KEM. This modification does not affect the results; we obtain the same upper bound as before.

By combining both cases, we conclude that for any adversary  $\mathcal{A}_4$ , there exist adversaries  $\mathcal{A}_1, \mathcal{A}_2$  and  $\mathcal{A}_3$  such that

$$
A d v _ {H K E M _ {X t M}} ^ {I N D - C C A} (\mathcal {A} _ {4}) \leq \min  \left\{p \cdot A d v _ {K E M} ^ {I N D - C C A} (\mathcal {A} _ {1}), A d v _ {I D K E M} ^ {I N D - C C A} (\mathcal {A} _ {2}) \right\} + A d v _ {M A C} ^ {O T - s E U F} (\mathcal {A} _ {3})
$$

This upper bound concludes our security proof, demonstrating that under our assumptions, the advantage of any attacker in compromising the security of the scheme is negligible.  $\square$

# Appendix B

Proof of Theorem 2. As discussed in the text, we use a modified KEM Attack Game where the adversary attempts to distinguish between Game 0 and Game 1 or forge an ECDSA signature in either game. This augmented KEM Attack Game allows the adversary to query ECDSA signatures and assumes that the signature and the KEM (a DHKEM) share the same key.

Following the proof in [26], the operation on Line 5 of the ECDSA signature algorithm (Section 2.5) is modeled as a composition of functions  $\psi \circ \Pi \circ \varphi$  that maps a group element to an integer modulo  $q$ . The function  $\varphi$  maps an elliptic curve point to a string encoding

the x-coordinate of the point,  $\Pi$  is a bijective random oracle, and  $\psi$  performs the modulo  $q$  operation, where  $q$  is the elliptic curve group order.

First, we create a Hybrid Attack Game 2 and demonstrate that if an adversary  $\mathcal{B}$  can forge signatures or distinguish between Attack Game 0 and Game 1, then we can solve the computational Diffie-Hellman (CDH) problem using an adversary  $\mathcal{A}$ . Adversary  $\mathcal{A}$  does not precisely simulate Game 0 or Game 1 from the KEM Attack Game, but instead models a new Hybrid Game 2, which is a combination of the two. Adversary  $\mathcal{A}$  operates as follows:

- Initialization: Adversary  $\mathcal{A}$  is initialized with the security parameter  $1^{\lambda}$  and a computational Diffie-Hellman instance  $(G, g, q, y_{a} = g^{a}, y_{b} = g^{b})$ , where its objective is to compute  $g^{ab}$ .

To simulate the bijective random oracle  $\Pi : A \to B$ ,  $\mathcal{A}$  initializes several lists:

-  $\Pi^{\rightarrow}$ : stores tuples  $(a, b)$  with  $a \in A$  and  $b \in B$  for forward queries;  
-  $\Pi^{\leftarrow}$ : stores tuples  $(a, b, \cdot)$  for backward queries;  
- DecapsList: stores values for consistent decapsulation responses;  
- OracleList: stores oracle query responses;  
SignList: stores ECDSA signatures.

Additionally,  $\mathcal{A}$  samples  $Q$  distinct values  $\beta_{1},\ldots ,\beta_{Q}$  from set  $B$  (expected number of queries to the random oracle) and initializes a counter  $t = 0$  to track queries.

Finally,  $\mathcal{A}$  initializes adversary  $\mathcal{B}$ , providing it with randomness  $\rho$ , the security parameter  $1^{\lambda}$ , and the public key  $pk = y_{a}$ .

- Bijective Random Oracle Query: When adversary  $\mathcal{B}$  queries  $\Pi(a_i)$ ,  $\mathcal{A}$  first checks if  $(a_i, b_i) \in \Pi^{\rightarrow}$  or if  $(a_i, b_i, \cdot) \in \Pi^{\leftarrow}$ . If such a tuple exists, it returns  $b_i$ . Otherwise, it increments the counter  $t$ , stores  $(a_i, \beta_t)$  in  $\Pi^{\rightarrow}$ , and responds with  $\beta_t$ ;  
- Backward Bijective Random Oracle Query: When adversary  $\mathcal{B}$  queries  $\Pi^{-1}(b_i)$ ,  $\mathcal{A}$  checks if  $(a_i, b_i)$  exists in either  $\Pi^{\rightarrow}$  or  $\Pi^{\leftarrow}$ . If not, it selects a random  $a_i \in A$ , ensuring  $a_i$  is not already in  $\Pi^{\leftarrow}$  or  $\Pi^{\rightarrow}$ . If  $a_i$  lies within the range of  $\varphi$ ,  $\mathcal{A}$  samples a random  $\alpha \in \mathbb{Z}_q$  and sets  $a_i = \varphi(g^\alpha)$ . It then stores  $(a_i, b_i, \alpha)$  in  $\Pi^{\leftarrow}$  and responds with  $a_i$ .  
- KEM Random Oracle Query: When adversary  $\mathcal{B}$  sends a query requesting the KEM random oracle output for message  $m_{i}$ , we proceed as follows:

1. If  $(m_i, k_i) \in \text{OracleList}, k_i$  is returned as a response;  
2.  $m_{i}$  is attempted to parse as three elliptic curve points from the group  $G$ . If parsing fails, a random value  $k_{i}$  is sampled uniformly from the oracle range, store  $(m_{i}, k_{i})$  in ArrayList and  $k_{i}$  is returned as the response;  
3.  $(y_{1},y_{2},y_{3})$  are allowed to be the three elliptic curve points parsed from  $m_{i}$ . If  $y_{3} \neq y_{a}$  or if  $(y_{1},y_{2},y_{3})$  is not a valid Diffie-Hellman tuple, a random value  $k_{i}$  is sampled uniformly from the oracle range,  $(m_{i},k_{i})$  is stored in ArrayList, and  $k_{i}$  is returned as the response;  
4. If  $(y_{1}, y_{2}, y_{3})$  is a valid Diffie-Hellman tuple and  $y_{3} = y_{a}$ , it is determined whether  $y_{2} = y_{b}$ . If this holds, then  $y_{1} = y^{ab}$ , and a solution is found to the computational Diffie-Hellman problem. If  $y_{2} \neq y_{b}$ , it is checked whether there is a tuple  $(y_{2}, k_{i})$  in DecapsList. If such a tuple exists,  $k_{i}$  is returned as the response. If no response is produced, a random value  $k_{i}$  is sampled uniformly from the oracle range,  $(m_{i}, k_{i})$  is stored in OracleList, and also  $(y_{2}, k_{i})$  is stored in DecapsList to remember that  $k_{i}$  is the correct decapsulation value for  $y_{2}$  when using the public key  $y_{a}$ . Finally,  $k_{i}$  is returned as the response.

- Signing Query: When adversary  $\mathcal{B}$  sends a signing query with message  $msg_{i}$ , adversary  $\mathcal{A}$  can simulate a valid signature, even without knowledge of the secret key, as follows. First, it selects a value  $b_{i}$  uniformly at random from the bijective random oracle range  $B$ . If  $(\cdot ,b_i)\in \Pi^O$  (which occurs with negligible probability),  $\mathcal{A}$  is unable to produce a consistent signature and halts. Otherwise,  $\mathcal{A}$  samples a random value  $s_i\gets \mathbb{Z}_q$  and computes

$$
y ^ {\prime} \leftarrow g ^ {H a s h (m s g) s _ {i} ^ {- 1}} y _ {a} ^ {\varphi (b _ {i}) s _ {i} ^ {- 1}}
$$

Next, it computes  $a_i \gets \phi(y')$  and checks whether either  $a_i$  or  $b_i$  already appears in some tuple in  $\Pi^0$ . If either does,  $\mathcal{A}$  fails to simulate a consistent bijective random oracle and halts. Otherwise, it stores  $(a_i, b_i)$  in  $\Pi^{\leftarrow}$  and returns the signature  $(\varphi(b_i), s_i)$  in response to the query.

If an invalid value is generated when creating the signature (e.g.,  $r_i = \varphi(b_i) = 0$  or  $s_i = 0$ ),  $\mathcal{A}$  can attempt the process again, as in standard signature generation. All messages and signatures generated through this query are stored in the list SignList;

- Challenge: To generate the challenge, adversary  $\mathcal{A}$  constructs the KEM challenge by selecting  $y_{b} = g^{b}$  as the ciphertext  $c$ . The correct secret should be the output of the random oracle for the input  $g^{ab}|g^{b}|g^{a}$ . However, since  $\mathcal{A}$  does not know the value of  $g^{ab}$ , it instead selects a value  $k$  uniformly at random from the oracle range and sends  $(g^{b}, k)$  as the challenge.  
Since the secret  $k$  is chosen randomly and independently of the ciphertext, this behavior is indistinguishable from that of Game 1, where the secret is also chosen at random.  
- Decapsulation Query: When adversary  $\mathcal{B}$  queries the decapsulation of some ciphertext  $c_{i} \neq y_{b}$ , adversary  $\mathcal{A}$  checks if a corresponding tuple  $(c_{i}, k_{i})$  exists in the DecapsList. If such a tuple is found, it returns the value  $k_{i}$  as the response. Otherwise,  $\mathcal{A}$  selects a value  $k$  uniformly at random from the range of the random oracle, stores  $(c_{i}, k_{i})$  in the DecapsList, and returns  $k_{i}$  as the response.  
- Finalization: After all queries are processed, we assume that adversary  $\mathcal{B}$  produces a bit as output, attempting to distinguish whether it was in Game 0 or Game 1, as well as a potential forgery for the ECDSA signature.

As mentioned earlier, the game that adversary  $\mathcal{A}$  simulates is indistinguishable from Game 1 because the secret  $k$  sent during the challenge was chosen uniformly at random and independently of the ciphertext  $c = g^b$ . However, given the nature of the random oracle, the only way to determine that the secret  $k$  is random and not the decapsulation of  $g^b$  is to identify that the oracle output for  $g^{ab} \| g^b \| g^a$  (the real encapsulation of  $g^b$ ) is different from  $k$ . Adversary  $\mathcal{A}$  only discovers this if it queried the oracle with  $g^{ab} \| g^b \| g^a$ . In doing so, it reveals the solution  $g^{ab}$  to the computational Diffie-Hellman (CDH) problem. Thus, even when using the keys to generate signatures, breaking the DH-KEM is as hard as solving the CDH problem.

Now, we suppose a valid forgery  $(msg^{*},(r^{*},s^{*}))$  is produced for the ECDSA signature. From these values, adversary  $\mathcal{A}$  can compute

$$
y ^ {*} \gets g ^ {H a s h (m s g ^ {*}) / s ^ {*}} y _ {a} ^ {r ^ {*} / s ^ {*}}.
$$

We let  $k$  be the discrete logarithm of  $y^*$ . We know from the exponents that

$$
k s ^ {*} = H a s h (m s g ^ {*}) + a r ^ {*},
$$

even without knowledge of the values  $k$  and  $a$ . At this point, it is possible to compute  $a^* \gets \varphi(y^*)$ , and we can assume, without loss of generality, that a pair in  $\Pi^{\rightarrow}$  or  $\Pi^{\leftarrow}$  contains  $a^*$  as the first element. This could occur either because adversary  $\mathcal{A}$  queried it from the bijective random oracle or because this value was produced during a signing query.

Case 1: if  $(a^{*}, b^{*}) \in \Pi^{\rightarrow}$  was produced during a signing query,  $\mathcal{A}$  must have also generated a past signature in the form  $(msg', (r', s'))$  such that

$$
y ^ {\prime} = g ^ {H a s h (m s g ^ {\prime}) / s ^ {\prime}} y _ {a} ^ {r ^ {\prime} / s ^ {\prime}} \quad \text {a n d} \quad y ^ {\prime} = g ^ {\pm k *}.
$$

By searching in SignList, adversary  $\mathcal{A}$  can recover these values. This yields the following equation:

$$
H a s h (m s g ^ {*}) / s ^ {*} + a r ^ {*} / s ^ {*} = \pm (H a s h (m s g ^ {\prime}) / s ^ {\prime - 1} + a r ^ {\prime} / s ^ {\prime}),
$$

from which adversary  $\mathcal{A}$  can compute  $a$  and subsequently derive  $y_{b}^{a} = g^{ab}$ , solving the computational Diffie-Hellman problem.

Case 2: If  $(a^{*}, b^{*}, \alpha) \in \Pi^{\leftarrow}$ , the tuple was produced by a backward bijective random oracle query. In this case, we know the value  $\alpha$  such that  $g^{\pm \alpha} = y^{*}$ . From this, and the definition of  $y^{*}$ , adversary  $\mathcal{B}$  obtains the following equation:

$$
\pm \alpha = H a s h (m s g ^ {*}) / s ^ {*} + a r ^ {*} / s ^ {*},
$$

which allows it to isolate the discrete logarithm  $a$  and solve the computational Diffie-Hellman problem.

Case 3: If  $(a^{*}, b^{*}) \in \Pi^{\rightarrow}$  was produced by a bijective random oracle query, then  $b^{*} = \beta_{j}$  for some  $0 < j \leq Q$ .

In this case, adversary  $\mathcal{A}$  can generate a new sequence of distinct values from  $B:\beta_{j}^{\prime},\beta_{j + 1}^{\prime},\ldots ,\beta_{Q}^{\prime}$ , and run adversary  $\mathcal{B}$  again using fresh lists but the same randomness source  $\rho$  and input as before. The only difference is that when the counter  $t$  increments to some value  $I\geq j$ ,  $\mathcal{A}$  uses the new value  $\beta_i^\prime$  instead of the previous one. By the Forking Lemma, if  $\mathcal{A}$  produces a forgery of this type with non-negligible probability, then with non-negligible probability, two forgeries can be obtained from both executions: one with the value  $\beta_{j}$  in the signature and the other with  $\beta_j^\prime$ . If not,  $\mathcal{A}$  fails and aborts.

We let  $(msg^{**},(r^{**},s^{**}))$  be the second forgery. Combining the signatures from both executions, adversary  $\mathcal{A}$  can derive the following equation:

$$
\pm \left(\operatorname {H a s h} \left(m s g ^ {*}\right) / s ^ {*} + a r ^ {*} / s ^ {*}\right) = \operatorname {H a s h} \left(m s g ^ {* *}\right) / s ^ {* *} + a r ^ {* *} / s ^ {* *},
$$

from which it can compute the discrete logarithm  $a$ , thereby solving the computational Diffie-Hellman problem.

The two additional possibilities not previously discussed are:

1. Adversary  $\mathcal{B}$  produces a forgery by finding a collision in the hash function;  
2. In the final equation, an adversary could produce values such that  $\text{hash}(\text{msg}^{**}) / r^{**} = \text{Hash}(\text{msg}^*) / r^*$ .

In either of these cases, adversary  $\mathcal{A}$  would fail to compute the discrete logarithm. However, these events occur with negligible probability if  $G$  is collision-resistant and has high division entropy resistance, as required for the security of the ECDSA signature scheme (as discussed in [26]).

Thus, except with negligible probability, adversary  $\mathcal{A}$  successfully simulates a bijective random oracle (we omit the calculation of these probabilities since they are identical to those found in the ECDSA proof in [26]). If adversary  $\mathcal{B}$  forges a signature, adversary  $\mathcal{A}$  can compute the solution to the computational Diffie-Hellman problem. Furthermore, adversary  $\mathcal{A}$  can also compute a solution with non-negligible probability if adversary  $\mathcal{B}$  breaks the IND-CCA2 security of the DH-KEM with non-negligible probability.

# References

1. Rescorla, E. The Transport Layer Security (TLS) Protocol Version 1.3; RFC 8446; RFC Editor. 2018. Available online: https://www.rfc-editor.org/rfc/rfc8446.txt (accessed on 11 July 2024).  
2. Shor, P.W. Algorithms for quantum computation: Discrete logarithms and factoring. In Proceedings of the 35th Annual Symposium on Foundations of Computer Science, Santa Fe, NM, USA, 20-22 November 1994; pp. 124-134. [CrossRef]  
3. Alagic, G.; Alperin-Sheriff, J.; Apon, D.; Cooper, D.; Dang, Q.; Kelsey, J.; Liu, Y.K.; Miller, C.; Moody, D.; Peralta, R.; et al. Status report on the second round of the NIST post-quantum cryptography standardization process. US Dep. Commer. NIST 2020, 2, 69.  
4. Paquin, C.; Stebila, D.; Tamvada, G. Benchmarking post-quantum cryptography in TLS. In Proceedings of the Post-Quantum Cryptography: 11th International Conference, PQCrypto 2020, Paris, France, 15–17 April 2020; Proceedings 11; Springer: Berlin/Heidelberg, Germany, 2020; pp. 72–91. [CrossRef]  
5. Sikeridis, D.; Kampanakis, P.; Devetsikiotis, M. Assessing the overhead of post-quantum cryptography in TLS 1.3 and SSH. In Proceedings of the 16th International Conference on Emerging Networking Experiments and Technologies, Barcelona, Spain, 1–4 December 2020; pp. 149–156. [CrossRef]

6. Schwabe, P.; Stebila, D.; Wiggers, T. Post-quantum TLS without handshake signatures. In Proceedings of the 2020 ACM SIGSAC Conference on Computer and Communications Security, New York, NY, USA, 9–13 November 2020; pp. 1461–1480. [CrossRef]  
7. Gonzalez, R.; Wiggers, T. KEMTLS vs. post-quantum TLS: Performance on embedded systems. In Proceedings of the International Conference on Security, Privacy, and Applied Cryptography Engineering, Jaipur, India, 9–12 December 2022; Springer: Berlin/Heidelberg, Germany, 2022; pp. 99–117. [CrossRef]  
8. Giron, A.A.; do Nascimento, J.P.A.; Custódio, R.; Perin, L.P.; Mateu, V. Post-quantum hybrid KEMTLS performance in simulated and real network environments. In Proceedings of the International Conference on Cryptology and Information Security in Latin America, Quito, Ecuador, 3–6 October 2023; Springer: Berlin/Heidelberg, Germany, 2023; pp. 293–312. [CrossRef]  
9. Castryck, W.; Decru, T. An efficient key recovery attack on SIDH. In Proceedings of the Advances in Cryptology—EUROCRYPT 2023, Lyon, France, 23–27 April 2023; Springer: Berlin/Heidelberg, Germany, 2023; pp. 423–447. [CrossRef]  
10. Jao, D.; Azarderakhsh, R.; Campagnam, M.; Costello, C.; De Feo, L.; Hess, B.; Hutchinson, A.; Jalali, A.; Karabina, K.; Koziel, B.; et al. SIKE-Supersingular Isogeny Key Encapsulation. 2021. Available online: https://sike.org/ (accessed on 19 June 2024).  
11. Open Quantum Safe Project. Repository with Liboqs Library. 2024. Available online: https://github.com/open-quantum-safe/ liboqs (accessed on 1 August 2024).  
12. Barker, E.; Chen, L.; Davis, R. Recommendation for key-derivation methods in key-establishment schemes. NIST Spec. Publ. 2018, 800, 56C.  
13. Stebila, D.; Fluhrer, S.; Gueron, S. Hybrid Key Exchange in TLS 1.3. IETF Draft 2020. Available online: https://www.ietf.org/proceedings/105/slides/slides-105-tls-sessa-hybrid-key-exchange-in-tls-13-00.pdf (accessed on 1 August 2024).  
14. Paul, S.; Kuzovkova, Y.; Lahr, N.; Niederhagen, R. Mixed certificate chains for the transition to post-quantum authentication in TLS 1.3. In Proceedings of the 2022 ACM on Asia Conference on Computer and Communications Security, Nagasaki, Japan, 30 May–3 June 2022; pp. 727–740. [CrossRef]  
15. Alnahawi, N.; Müller, J.; Oupický, J.; Wiesmaier, A. A Comprehensive Survey on Post-Quantum TLS. IACR Commun. Cryptol. 2024, 1. [CrossRef]  
16. Scott, M. On TLS for the Internet of Things, in a Post Quantum World. Cryptology ePrint Archive, Paper 2023/095, 2023. Available online: https://eprint.iacr.org/2023/095 (accessed on 1 August 2024).  
17. Ducas, L.; Lyubashevsky, V.; Prest, T. Efficient identity-based encryption over NTRU lattices. In Proceedings of the International Conference on the Theory and Application of Cryptology and Information Security, Kaoshiung, Taiwan, 7-11 December 2014; Springer: Berlin/Heidelberg, Germany, 2014; pp. 22-41. [CrossRef]  
18. Barnes, R.; Bhargavan, K.; Lipp, B.; Wood, C.A. Hybrid Public Key Encryption; RFC 9180; RFC Editor. 2022. Available online: https://www.rfc-editor.org/rfc/rfc9180.txt (accessed on 1 July 2024).  
19. Goldwasser, S.; Micali, S.; Rivest, R.L. A digital signature scheme secure against adaptive chosen-message attacks. SIAM J. Comput. 1988, 17, 281-308. [CrossRef]  
20. Bindel, N.; Brendel, J.; Fischlin, M.; Goncalves, B.; Stebila, D. Hybrid key encapsulation mechanisms and authenticated key exchange. In Proceedings of the Post-Quantum Cryptography: 10th International Conference (PQCrypto 2019), Chongqing, China, 8–10 May 2019; Revised Selected Papers 10; Springer: Berlin/Heidelberg, Germany, 2019; pp. 206–226. [CrossRef]  
21. Giacon, F.; Heuer, F.; Poettering, B. KEM combiners. In Proceedings of the Public-Key Cryptography—PKC 2018: 21st IACR International Conference on Practice and Theory of Public-Key Cryptography, Rio de Janeiro, Brazil, 25–29 March 2018; Proceedings, Part I 21; Springer: Berlin/Heidelberg, Germany, 2018; pp. 190–218. [CrossRef]  
22. Banerjee, U.; Chandrakasan, A.P. Efficient Post-Quantum TLS Handshakes using Identity-Based Key Exchange from Lattices. In Proceedings of the ICC 2020—2020 IEEE International Conference on Communications (ICC), Virtual Event, 7–11 June 2020; pp. 1–6. [CrossRef]  
23. Guneysu, T.; Oder, T. Towards lightweight identity-based encryption for the post-quantum-secure Internet of Things. In Proceedings of the 2017 18th International Symposium on Quality Electronic Design (ISQED), Santa Clara, CA, USA, 14–15 March 2017; pp. 319–324. [CrossRef]  
24. Bellare, M.; Boldyreva, A.; Micali, S. Public-key encryption in a multi-user setting: Security proofs and improvements. In Proceedings of the Advances in Cryptology—EUROCRYPT 2000: International Conference on the Theory and Application of Cryptographic Techniques, Bruges, Belgium, 14–18 May 2000; Proceedings 19; Springer: Berlin/Heidelberg, Germany, 2000; pp. 259–274. [CrossRef]  
25. Hartmann, D.; Kiltz, E. Limits in the provable security of ECDSA signatures. In Proceedings of the Theory of Cryptography Conference, Taipei, Taiwan, 29 November–2 December 2023; Springer: Berlin/Heidelberg, Germany, 2023; pp. 279–309. [CrossRef]  
26. Fersch, M.; Kiltz, E.; Poettering, B. On the provable security of (EC) DSA signatures. In Proceedings of the 2016 ACM SIGSAC Conference on Computer and Communications Security, Vienna, Austria, 24-28 October 2016; pp. 1651-1662. [CrossRef]  
27. Brown, D.R. Generic groups, collision resistance, and ECDSA. Des. Codes Cryptogr. 2005, 35, 119-152. [CrossRef]  
28. Groth, J.; Shoup, V. On the security of ECDSA with additive key derivation and presignatures. In Proceedings of the Annual International Conference on the Theory and Applications of Cryptographic Techniques, Trondheim, Norway, 30 May–3 June 2022; Springer: Berlin/Heidelberg, Germany, 2022; pp. 365–396. [CrossRef]  
29. Fersch, M.; Kiltz, E.; Poettering, B. On the one-per-message unforgeability of (EC) DSA and its variants. In Proceedings of the Theory of Cryptography: 15th International Conference, TCC 2017, Baltimore, MD, USA, 12-15 November 2017; Proceedings, Part II 15; Springer: Berlin/Heidelberg, Germany, 2017; pp. 519-534. [CrossRef]

30. Chen, Z.; Liu, B.; Zheng, Y. The SM2 Cryptographic Algorithm. In Technical Report GM/T 0003-2012; Chinese State Cryptography Administration: Beijing, China, 2013.  
31. Dolmatov, V. (Ed.) GOST 28147-89: Encryption, Decryption, and Message Authentication Code (MAC) Algorithms; RFC 5830; RFC Editor. 2010. Available online: https://www.rfc-editor.org/errata/eid2094 (accessed on 11 July 2024).  
32. Guneysu, T.; Hodges, P.; Land, G.; Ounsworth, M.; Stebila, D.; Zaverucha, G. Proof-of-possession for KEM certificates using verifiable generation. In Proceedings of the 2022 ACM SIGSAC Conference on Computer and Communications Security, Los Angeles, CA, USA, 7-11 November 2022; pp. 1337-1351. [CrossRef]  
33. Celi, S.; Faz-Hernández, A.; Sullivan, N.; Tamvada, G.; Valenta, L.; Wiggers, T.; Westerbaan, B.; Wood, C.A. Implementing and measuring KEMTLS. In Proceedings of the Progress in Cryptology—LATINCRYPT 2021: 7th International Conference on Cryptology and Information Security in Latin America, Bogotá, Colombia, 6–8 October 2021; Proceedings; Springer: Berlin/Heidelberg, Germany, 2021; pp. 88–107. [CrossRef]  
34. Cloudflare. CIRCL: Cloudflare Interoperable Reusable Cryptographic Library. 2024. Available online: https://github.com/cloudflare/circl (accessed on 1 October 2024).  
35. Avanzi, R.; Bos, J.; Ducas, L.; Kiltz, E.; Lepoint, T.; Lyubashevsky, V.; Schanck, J.M.; Schwabe, P.; Seiler, G.; Stehlé, D. CRYSTALS-Kyber algorithm specifications and supporting documentation. NIST PQC Round 2019, 2, 1-43.  
36. The Go Authors. The Go Programming Language. 2024. Available online: https://go.dev/ (accessed on 1 July 2024).  
37. Schwabe, P.; Stebila, D.; Wiggers, T. More efficient post-quantum KEMTLS with pre-distributed public keys. In Proceedings of the Computer Security—ESORICS 2021: 26th European Symposium on Research in Computer Security, Darmstadt, Germany, 4–8 October 2021; Proceedings, Part I 26; Springer: Berlin/Heidelberg, Germany, 2021; pp. 3–22. [CrossRef]  
38. Hemminger, S. Network emulation with NetEm. In Proceedings of the Linux conf au, Canberra, Australia, 18-23 April 2005; Volume 5, p. 8.  
39. Ducas, L.; Kiltz, E.; Lepoint, T.; Lyubashevsky, V.; Schwabe, P.; Seiler, G.; Stehle, D. Crystals-dilithium: A lattice-based digital signature scheme. IACR Trans. Cryptogr. Hardw. Embed. Syst. 2018, 2018, 238-268. [CrossRef]  
40. Astrizi, T.L. Repository with the Tests and Source Code. 2024. Available online: https://github.com/thiagoharry/go-kemtls (accessed on 19 August 2024).

Disclaimer/Publisher's Note: The statements, opinions and data contained in all publications are solely those of the individual author(s) and contributor(s) and not of MDPI and/or the editor(s). MDPI and/or the editor(s) disclaim responsibility for any injury to people or property resulting from any ideas, methods, instructions or products referred to in the content.