# Quantum-Resistant TLS 1.3: A Hybrid Solution Combining Classical, Quantum and Post-Quantum Cryptography

Carlos Rubio Garcia

Department of Electrical Engineering  
Eindhoven University of Technology  
Eindhoven, The Netherlands  
c.rubio.garcia@tue.nl

Abraham Cano Aguilera

Department of Electrical Engineering  
Eindhoven University of Technology  
Eindhoven, The Netherlands  
a.c.a.canaguilera@tue.nl

Juan Jose Vegas Olmos

Software Architecture  
NVIDIA Corporation  
Yokneam, Israel  
juanj@nvidia.com

Idelfonso Tafur Monroy

Department of Electrical Engineering

Eindhoven University of Technology

Eindhoven, The Netherlands

i.tafur.monroy@tue.nl

Simon Rommel

Department of Electrical Engineering

Eindhoven University of Technology

Eindhoven, The Netherlands

s.rommel@tue.nl

Abstract—Hybrid authenticated key exchange combines cryptography key material from different sources (classical, quantum and post-quantum cryptography) to build protocols that are resilient to catastrophic failures, technology advances and future cryptanalytic attacks. In this work, we propose and implement a triple-hybrid version of the transport layer security network protocol TLS 1.3, combining classical and post-quantum cryptography, and quantum key distribution. We evaluate the performance of this triple-hybrid TLS in an experimental network scenario and our analysis shows that the quantum-resistant feature comes at an increased communication cost of approximately  $68\%$  over the total time of the composite handshakes. In exchange, our solution is an enhancement to the TLS 1.3 protocol by adding quantum-resistant cryptography schemes.

Index Terms—Hybrid authenticated key exchange, classical cryptography, quantum-resistant cryptography, quantum key distribution, post-quantum cryptography, transport layer security.

# I. INTRODUCTION

Quantum-resistant communications have emerged as a response to the threat that quantum computing represents to public key cryptography (PKC) primitives. Shor's algorithm [1] shows that quantum adversaries can efficiently solve hard problems such as factorization or discrete logarithms, which are the base for classical cryptography algorithms such as Rivest-Shamir-Adleman (RSA) and elliptic curve (EC) cryptography. Thus, the assumption that current communication networks are secure is being challenged. In response to this new and upcoming cryptography reality, standards development organizations (SDOs) such as NIST, ETSI, ITU-T, ISO/IEC, IETF and IEEE are already working towards transitioning to the next generation of quantum-resistant cryptographic algorithms, with post-quantum (PQ) cryptography and quantum key distribution (QKD) as the most mature options.

One of the network security protocols that requires the transition to quantum-resistant cryptography is transport layer security (TLS) [2]. TLS is commonly used as the standard client-server protocol for securing communications across the internet, and is actively proposed for securing the control and management planes of emerging software defined networks (SDN) in 6G networks [3]–[5]. Its latest version is TLS 1.3 and it defines the use of RSA and EC digital signature algorithm (DSA) for digital signatures, as well as EC Diffie Hellman (DH) [6] for the authenticated key exchange (AKE). In order to secure TLS for a world with quantum computers, there are already on-going efforts such as PQClean [7] and Open Quantum Safe [8] towards migrating TLS 1.3 to adopt quantum-resistant cryptography.

However, the recent nature of PQ cryptography gives rise to concerns with regards to its maturity and future cryptoanalytic attacks that can potentially break PQ algorithms currently thought to be secure. As an example, in February 2022, Rainbow, one of the third round finalists of the NIST standardization process, was subject to a key recovery attack by Ward et al [9]. Supersingular Isogeny Diffie-Hellman protocol (SIDH) has also been subject to efficient key recovery attacks [10]. The resulting uncertainty, as well as other issues associated with PQ such as the substantially larger message sizes [11], are slowing down the adoption of PQ-based TLS.

To address the aforementioned issues, as well as to enhance quantum-resistant TLS 1.3 as much as possible, we propose the introduction of QKD into TLS 1.3 in parallel to classical and PQ cryptography. Unlike PKC based classical and PQ key negotiation, QKD facilitates the establishment of a shared secret between the transmitter and receiver by exploiting the principles of quantum physics. This is achieved via exchanging quantum signals through an optics-based quantum channel.

Although there are physical constraints (equipment maturity, physical distance between QKD nodes, etc.) that slow down the adoption of QKD on a global scale, QKD does fit specific scenarios that require immediate resilience against "harvest now, decrypt later attacks" in which an adversary can collect encrypted versions of long-lived data today and store them for future decryption with the help of quantum computers. By combining the shared secret generated by QKD with those generated by classical and PQ cryptography, we can achieve a crypto-agile, quantum-resistant TLS protocol that immediately addresses the aforementioned attacks. The proposed solution also provides an enhanced security foundation to TLS in which three different cryptographic schemes (two of which are quantum-resistant) need to be broken before the protocol and communication are compromised. The main contributions of our work are as follows:

- We demonstrate a novel implementation of an OpenSSL based TLS 1.3 protocol in which quantum resilience is achieved by means of combining the PQ open-source library liboqs [12], key material from commercially available QKD equipment and classical cryptographic algorithms.  
- To the best of the authors' knowledge, we are the first to develop the aforementioned solution in a practical scenario, and to study the implications of combining classical and PQ cryptography with QKD into TLS 1.3 in such an environment.  
- Our work provides a ready-to-use quantum-resistant solution against one of the most urgent threats posed by quantum computing – namely “harvest now, decrypt later attacks” – by combining classical and PQ cryptography and QKD.

Section II introduces the necessary background and related work on the topic. Section III presents the proposed architecture for our hybrid quantum resistant TLS 1.3 implementation. Section IV explains the experimental setup in which the experiments have been performed. Section IV-B provides an analysis of the experimental results obtained for each ciphertext presented. Finally, section V is devoted to conclusions.

# II. BACKGROUND AND RELATED WORK

# A. Background

The efforts on developing quantum computers have sparked the need for migrating networks towards implementing quantum-resistant communications. NIST is currently conducting a standardization process for quantum-resistant alternatives to pre-quantum ('classical') cryptography, from which the first selected algorithms were announced in July 2022 [13]. For general public-key encryption, also known as key encapsulation mechanisms (KEM), NIST has recently selected CRYSTALS-Kyber [14] as the preferred method, due to its speed and reduced key sizes in comparison with the other proposed algorithms [13]. In the case of digital signatures, CRYSTALS-Dilithium, FALCON and SPHINCS+

have been proposed for standardization, although CRYSTALS-Dilithium [15] has been selected by NIST as the preferred choice for digital signatures.

Regarding QKD standardization efforts, and motivated by the advantages provided by QKD technology, several SDOs such as ETSI, ITU-T, ISO/IEC, IETF and IEEE are working towards standards for QKD equipment, quantum networks and the relevant security requirements, in an effort to develop the quantum internet (Qinternet) [16]. Cambridge, Madrid and Eindhoven are examples of functional QKD testbeds [17], [18]. Also, governmental projects like OpenQKD [19] and BaSQuaNa [20] support the research on QKD technology on a global scale.

# B. Related work

Since the announcement of the standardization project conducted by NIST, most of the work developed on TLS is focusing on hybrid solutions that only involve PQ as a quantum-resistant alternative. Paquin et al. [21] presented a hybrid classical-PQ solution for securing TLS connections within an emulated network scenario developed via the Linux kernel. The hybrid PQ solution was implemented via liboqs [12]. Their experiments determined that the TLS handshake completion time was mainly dominated by the cost of both classical and PQ PKC. In the same line, Sikeridis et al. [22] assessed the overhead of PQ cryptography on both TLS and the secure shell (SSH) protocols. The experiment concluded that a hybrid PQ TLS handshake combining secp256 ECDH with AVX2-optimized kyber512 for the key exchange has a minimal impact on the handshake duration, with approximately 1 ms of added latency.

Tasopoulos et al. [23] explored the implementation of PQ cryptography in a resource-constrained environment based on the WolfSSL TLS library. In the study, an analysis of the performance of PQ algorithms in terms of execution speed, bandwidth requirements and message size was conducted. The results showed that although performance was improved with certain PQ ciphersuites, bandwidth requirements increased notably due to much larger message sizes.

Regarding implementations that take into account the integration of QKD into TLS, Dowling et al. [24] suggested a mechanism for integrating various cryptographic methods – including classical, PQ cryptography, and QKD – to achieve quantum-secure hybrid key exchanges. This work highlighted the importance of building quantum-resistant protocols that can protect both against catastrophic failures and future cryptoanalytic attacks. Different from what we propose, Dowling et al. performed experiments with simulated QKD equipment, and did not integrate their AKE proposal into a network protocol such as TLS.

Finally, Huang et al. [25] described a theoretical mechanism for integrating classical and PQ cryptography and QKD into a network protocol, thus achieving hybrid 'triple-security'. The study proposed the method to be implemented in solutions such as IPsec or TLS for achieving quantum-resistant communications. However, no results or analysis on the handshake

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/70e941c5-80b0-4226-b6d3-5b158621f05a/082400b8804a5ef641773ab6a247fe38173f1010659889b96acbb9f3972771aa.jpg)  
Fig. 1. Quantum-resistant TLS 1.3: QKD-based enabling architecture

performance or message size, nor any practical implementation of the aforementioned protocols was presented.

# III. QUANTUM-RESISTANT TLS 1.3: INTEGRATION APPROACH FOR COMBINING CLASSICAL, POST-QUANTUM CRYPTOGRAPHY AND QUANTUM KEY DISTRIBUTION

The following section explains the architecture of our proposed quantum-resistant TLS 1.3 implementation, the hardware requirements for enabling the QKD key exchange, and the strategy followed for combining classical, PQ cryptography and QKD.

# A. Infrastructure Requirements and Target Scenarios

Our quantum-resistant TLS 1.3 implementation provides a ready-to-use solution against quantum-based "harvest now, decrypt later attacks". Due to the physical requirements of functional QKD systems (e.g., dedicated equipment, distance between nodes, trusted relays, secret key rate, etc.), our proposed implementation is particularly well-suited for parts of the network where optical infrastructure is available, where maintaining the confidentiality of critical communications channels is the main priority, and where the dedicated infrastructure, shown in Fig. 1, can be located in physically secure environments.

For the software-based part of our implementation (classical and PQ algorithms) we utilize OpenssL and repoqs [12], a well known open source C library for quantum-safe cryptographic algorithms developed by the Open Quantum Safe team [8]. As a C library, repoqs can be installed on a wide range of network equipment, thus facilitating an easy and agile transition/migration/combination with other cryptographic algorithms, whether those proposed by NIST for standardization or, in our case, to integrate with QKD.

# B. Quantum-Resistant TLS 1.3

Our solution integrates QKD in TLS 1.3 [2] via OpenSSL and repoqs. We decided to add QKD on top of those libraries as OpenSSL is one of the most widely used TLS libraries both in industry and academia, thus ensuring plug-and-play integration across already existing infrastructure. Compatibility with PQ

algorithms as well as classical cryptography is provided by integrating our QKD solution into liboqs. Overall, with the characteristics mentioned above, we expect our solution to be suitable for a wide variety of network elements, communications devices or computing machines that would be deployed in current telecommunications infrastructures.

Within our implementation, and since our main focus of study is the AKE, we present a solution whose digital signature and digital signature verification operations are fully based on PQ-based CRYSTALS-Dilithium3, as it achieves more than 128 bits (equivalent to NIST category 3) of security against all known classical and quantum attacks [15]. Regarding the AKE, our solution uses classical ECDHE in combination with PQ-based CRYSTALS-Kyber, as recommended by [26]. We analyze secp521r1 and secp256r1 curves, as well as the recommended variants of the PQ-based algorithms. Finally, we have included QKD key material to complement the aforementioned cryptography techniques.

As described by current standards [27], there are two different ways in which shared secrets generated by several cryptographic assumptions can be combined to achieve hybrid structures: concatenate and cascade approaches. In our case, we follow the concatenation-based approach, as it allows a very agile introduction of new key exchange mechanisms. Our work proposes the concatenation of the three shared secrets into a single byte array, which is latter introduced into the handshake via the key schedule procedure implemented within the TLS 1.3 handshake [2] as it can be seen in Fig. 2.

The key schedule is a cryptographic procedure using HMAC-based extract-and-expand key derivation functions (HKDF) [28]. In this process that happens both at client and server endpoints, HKDF follows an 'extract-then-expand' methodology consisting of two different stages. The 'extract' stage takes the source input key material (IKM) and concentrates the possibly dispersed entropy into a short, cryptographically strong pseudorandom key (PRK). The second stage is known as the 'expand' stage, and it expands the PRK to a byte array of the desired length, commonly known as the output key material (OKM).

Thanks to the nature of our proposed implementation and the architecture of the TLS 1.3 key schedule, the shared secret generated by QKD can be easily concatenated to those generated by classical and PQ cryptography. As a result, a 96 byte array consisting of three different shared secrets is introduced in the TLS key schedule as the IKM. The IKM is used in the HKDF extract to derive a handshake secret whose security is guaranteed by three cryptographic assumptions, each independent of the others.

During the key schedule derivation process, a set of handshake and application traffic secrets keys is generated, from which traffic (encryption) keys can again be derived. These traffic keys can be used by TLS with a quantum-resistant authenticated encryption with associated data (AEAD) symmetric encryption algorithm such as AES-256 Galois-counter mode (AES-256 GCM) or ChaCha20-Poly1305. These symmetric encryption algorithms are con

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/70e941c5-80b0-4226-b6d3-5b158621f05a/09759a8354020f88d6beca17f8c91f146d2235444e8e9480f832d5d9c3e650cf.jpg)  
Fig. 2. Handshake workflow for integrating classical and post-quantum cryptography and QKD into our quantum-resistant TLS 1.3.

sidered quantum-resistant, and can be used for the exchange of encrypted application data between client and server [26].

A well known concern that is usually addressed within QKD implementations is the secret key rate (SKR) limitations. These are imposed by both the distance-SKR trade off existing with current QKD technology and the availability of keys that need to be used for encrypting application data. While some proposed applications suggest the need for renewing QKD keys after encrypting a certain volume of data, TLS 1.3 key schedule suggests the renewal of session keys at the application traffic secrets level. That implies that, independently of the traffic volume that is encrypted, client and server only consume one QKD-based shared secret per TLS session.

In our specific TLS 1.3 implementation and taking into account the current SKR that is obtained with our current QKD equipment (approximately  $2.5\mathrm{kbit / s}$ ), as well as the size of the QKD-based key (256 bits), we can use Eq. (1) to estimate that up to 78 new high-speed TLS user connections (UC) per second can be secured with our current proposal.

$$
\mathrm {U C} = \frac {\text {Q K D S K R (b i t s / s)}}{\text {K e y S i z e (b i t s)}} \tag {1}
$$

# IV. QUANTUM-RESISTANT TLS 1.3 IN THE EINDHOVEN TESTBED

In this section, we describe our experimental setup, including both the hardware and software elements involved. We

also present and discuss the results obtained from our own Eindhoven QKD testbed [18].

# A. Experimental Setup

Our experimental setup involves a point-to-point connection among Ubuntu-based docker containers acting as client and server located on two different servers. Both docker containers are based on Ubuntu 22.04 LTS. Regarding the QKD segment, our testbed integrated two QKD Clavis3 nodes from IDQuantique and two in-house key management servers (KMS) to manage the quantum key material. The key retrieval API has been simulated so that a fast QKD key retrieval of approximately  $10\mathrm{ms}$  can be considered. Finally, all the equipment is connected through a network switch in a restricted network scenario. Communication on both quantum and classical channels happens over individual optical fibers, in a direct link between transmitter and receiver. As mentioned above, the software elements of the implementation rely on the latest quantum-safe OpenSSL implementation provided by the OQS team [8], which uses OpenSSL version 3.2.0, liboqs 0.9.0, and the oqsvendor 0.5.1. The parameter sets for PQ and classical cryptography algorithms tested are shown in table I.

# B. Discussion and Results

While communication cost is an important aspect when developing network security protocols, the main motivation for the presented work is to evaluate a TLS 1.3 implementation

TABLEI TLS 1.3 TIMES (PER HANDSHAKE STEP) WITH DIFFERENT CRYPTOGRAPHIC (QUANTUM-RESISTANT) ALGORITHMS. RESULTS ARE PRESENTED IN MILLSECONDS (MS).  

<table><tr><td>Algorithm</td><td>Client Hello</td><td>ServerHello, ServerCCS, EncryptedExtensions</td><td>Certificate</td><td>ServerVerify, ServerFinished</td><td>ClientCCS, ClientFinished</td><td>Handshake time</td></tr><tr><td>P521-Kyber1024-QKD</td><td>6.48</td><td>32.49</td><td>0.30</td><td>0.03</td><td>22.36</td><td>61.65</td></tr><tr><td>P521-Kyber1024</td><td>6.64</td><td>27.10</td><td>0.24</td><td>0.03</td><td>15.06</td><td>49.07</td></tr><tr><td>P256-Kyber768-QKD</td><td>2.93</td><td>10.28</td><td>0.34</td><td>0.04</td><td>7.53</td><td>21.12</td></tr><tr><td>Kyber1024-QKD</td><td>0.41</td><td>6.36</td><td>0.47</td><td>0.05</td><td>8.26</td><td>15.54</td></tr><tr><td>Kyber768-QKD</td><td>0.39</td><td>6.31</td><td>0.39</td><td>0.03</td><td>7.79</td><td>14.92</td></tr><tr><td>P256-Kyber768</td><td>3.12</td><td>5.02</td><td>0.43</td><td>0.04</td><td>3.90</td><td>12.52</td></tr><tr><td>Kyber1024</td><td>0.44</td><td>1.35</td><td>0.31</td><td>0.05</td><td>1.81</td><td>3.97</td></tr><tr><td>Kyber768</td><td>0.38</td><td>1.25</td><td>0.33</td><td>0.04</td><td>1.54</td><td>3.54</td></tr></table>

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/70e941c5-80b0-4226-b6d3-5b158621f05a/ce49833eb38584fc398a91dc12a4811cbb898d443d2a267e257c7c0135df7a1e.jpg)  
Fig. 3. TLS 1.3 times (per handshake step) with different cryptographic (quantum-resistant) algorithms. Messages in parentheses are encrypted.

where three different cryptographic assumptions are included for achieving enhanced security. In this work, as shown in Fig. 3, we evaluate six different hybrid combinations, three of which include hybrid classical PQ algorithms, while the other three include "triple-security" by also adopting QKD. For benchmarking, we use both Kyber768 and Kyber1024 as control algorithms. Since authentication is not an issue that requires "immediate attention", and since the focus of this paper is on the key exchange, we have chosen to implement Dilithium3 for digital signature and digital signature verification in all the cipher suites tested. As can be seen in both Fig. 3 and table I, there is a significant difference in three different steps of the handshake with respect to the others. Client hello, server hello and client's finished.

Client hello. Before the client hello can be sent from client to server, a key-pair generation needs to take place with both classical and PQ cryptography. Implementations that use classical EC secp521r1 show a noticeable difference with respect to curve secp256r1, and is one of the main reasons why curve secp521r1 is not widely adopted for internet communications. Regarding the PQ part of the handshake, Kyber also needs to perform a key-pair generation operation in which both a public key and secret key are generated. Unlike classical

curves, the performance difference among the different Kyber versions is slightly smaller, while the difference in message sizes exchanged between client and server is noticeably larger. Such issues need to be taken into account because of the possible consequences that larger message sizes might have in congested networks. As a result, implementing the strongest version of the hybrid PQ TLS handshake (secp521r1 + Kyber1024) has an impact of approximately  $112\%$  over the combination of secp256r1 and Kyber768. For implementations integrating QKD on top of classical and PQ cryptography, client hello times are not affected with our current architecture.

Server hello. After the client hello has been processed by the server, we can see the major impact by introducing different cryptographic algorithms. In implementations using classical cryptography, another key-pair generation is necessary mainly because these methods are based on DH key exchange. PQ algorithms also see their performance affected depending on the algorithm chosen, as the time for encapsulating the shared secret increases, as well as the size of the ciphertext that is exchanged from server to client. For those implementations including QKD, we can see a light performance impact. With our current simulated ETSI GS QKD 014 [29] application programming interface (API) that emulates a fast key retrieval process, we see a difference of approximately  $104\%$  with regards to those implementations not using QKD.

Client finished. Finally, the delivery of the client finished messages is highly impacted by the QKD key retrieval process. At this point, both for classical and PQ cryptography, client and server are ready to start the key schedule. The implementations that use QKD, however, require another key retrieval API call before the handshake enters the key derivation phase, having an performance impact of  $92.4\%$  over the overall handshake time.

Our analysis indicates that the introduction of QKD in a triple-hybrid TLS handshake has an impact of approximately 12 ms over a hybrid classical-PQ handshake. Bandwidth requirements also increase slightly, as a key identifier must be transmitted in order to achieve the same QKD-based shared secret. This is a potential challenge currently under study, as PQ-based TLS implementations increase bandwidth requirements noticeably [11]. It must be noted that TLS 1.3 session resumption allows TLS to generate a QKD-based

"resumption master secret" that triggers the next TLS sessions via 0-RTT (zero round-trip resumption). This means that consequent handshakes among the same client and server can potentially avail themselves of triple-hybrid security with no added communication costs.

# V. CONCLUSION

In this work, we introduced a novel, innovative scheme for integrating classical, quantum and post-quantum cryptography into TLS 1.3. We demonstrated and analyzed the implementation of such a protocol in OpenSSL, the most popular TLS library available today.

By integrating QKD, we achieve enhanced security against quantum adversaries, at an added communication cost of approximately  $68\%$  with respect to other PQ-hybrid implementations (e.g., secp256r1 + Kyber768). Moreover, our scheme allows communications to be protected via three different cryptographic assumptions, two of which are resistant against quantum-adversaries.

The crypto-agile nature of our OpenSSL-based quantum-resistant TLS 1.3 implementation addresses some of the biggest challenges of migrating to quantum-resistant communications: it mitigates potential vulnerabilities of PQ cryptography, allows a quick and agile replacement of any of the components involved in the case of a catastrophic failure and guarantees long-term confidentiality by implementing future-proof cryptographic schemes. We envision our solution to be used to guard against quantum-based "harvest now, decrypt later attacks", removing any concerns regarding the maturity and security of PQ cryptography by incorporating QKD and paving the way towards migrating TLS 1.3 to quantum-resistant cryptography.

# ACKNOWLEDGMENTS

This work was supported by the EC H2020 MSCA ITNETN IoTalentum (grant no. 953442), EC Horizon Europe MSCA DN-ID QUARC (grant no. 101073355) and ECSEL JU BRAINE (grant no. 876967) projects and the Dutch Ministry of Economic Affairs and Climate Policy (EZK), as part of the Quantum Delta NL programme.

# REFERENCES

[1] P. W. Shor, “Polynomial-time algorithms for prime factorization and discrete logarithms on a quantum computer,” SIAM Rev., vol. 41, no. 2, pp. 303–332, 1999.  
[2] E. Rescorla, "The transport layer security (TLS) protocol version 1.3," Internet Requests for Comments, Internet Engineering Task Force, Request for Comments, Aug. 2018.  
[3] C. Rubio García, S. Rommel, J. Vegas Olmos, and I. Tafur Monroy, "Enhancing the security of software defined networks via quantum key distribution and post-quantum cryptography," in 20th International Conference on Distributed Computing and Artificial Intelligence (DCAI), ser. Lecture Notes in Networks and Systems, vol. 741, 2023.  
[4] V.-L. Nguyen et al., "Security and privacy for 6g: A survey on prospective technologies and challenges," IEEE Communications Surveys & Tutorials, vol. 23, no. 4, pp. 2384-2428, 2021.  
[5] C. Rubio Garcia et al., "Secure and Agile 6G Networking – Quantum and AI Enabling Technologies," in 2023 23rd International Conference on Transparent Optical Networks (ICTON), 2023, pp. 1-4.  
[6] W. Diffie and M. Hellman, “New directions in cryptography,” IEEE Trans. Inf. Theory., vol. 22, no. 6, pp. 644–654, 1976.

[7] “PQClean,” 2019. [Online]. Available: https://github.com/PQClean/PQClean  
[8] D. Stebila and M. Mosca, "Post-quantum key exchange for the internet and the open quantum safe project," in Selected Areas in Cryptography (SAC), Oct. 2017.  
[9] W. Beullens, “Breaking rainbow takes a weekend on a laptop,” in Advances in Cryptology, 2022, pp. 464–479.  
[10] W. Castryck and T. Decru, "An efficient key recovery attack on SIDH," in Advances in Cryptology (EUROCRYPT), 2023, pp. 423-447.  
[11] P. Kampanakis and T. Lepoint, “Vision paper: Do we need to change some things?” in Security Standardisation Research. SSR 2023. Lecture Notes in Computer Science, vol. 13895, 2023.  
[12] O. Q. Safe, “liboqs: C library for quantum-resistant cryptographic algorithms,” 2023. [Online]. Available: https://github.com/open-quantum-safe/liboqs  
[13] G. Alagic et al., "Status report on the third round of the NIST post-quantum cryptography standardization process," National Institute of Standards and Technology, Tech. Rep. NIST IR 8413, Jul. 2022.  
[14] J. Bos et al., "CRYSTALS - kyber: A CCA-secure module-lattice-based KEM," in 2018 IEEE European Symposium on Security and Privacy (EuroS&P), 2018, pp. 353-367.  
[15] L. Ducas et al., "Crystals-dilithium: A lattice-based digital signature scheme," IACR Trans. Cryptogr. Hardw. Embed. Syst., vol. 2018, no. 1, p. 238-268, Feb. 2018.  
[16] Y. Cao et al., "The evolution of quantum key distribution networks: On the road to the qinternet," IEEE Communications Surveys & Tutorials, vol. 24, no. 2, pp. 839-894, 2022.  
[17] H. Hubel et al., "Deployed QKD networks in europe," in Optical Fiber Communications Conference and Exhibition (OFC), 2023.  
[18] C. Stan et al., "Securing communication with quantum key distribution: Implications and impact on network performance," in Advanced Photonics Congress (SPPCom), 2022, p. SpW2J.2.  
[19] “Openqkd,” 2023. [Online]. Available: https://openqkd.eu/  
[20] M. Mosca and C. Erven, “Basquana,” 2023. [Online]. Available: https://www.qkdnetworkcanadauk.com/  
[21] C. Paquin, D. Stebila, and G. Tamvada, “Benchmarking post-quantum cryptography in tls,” in Post-Quantum Cryptography, J. Ding and J.-P. Tillich, Eds. Cham: Springer International Publishing, 2020, pp. 72–91.  
[22] D. Sikeridis, P. Kampanakis, and M. Devetsikiotis, "Assessing the overhead of post-quantum cryptography in TLS 1.3 and SSH," in Proceedings of the 16th International Conference on Emerging Networking EXperiments and Technologies, 2020, p. 149-156.  
[23] G. Tasopoulos et al., "Performance evaluation of post-quantum tls 1.3 on resource-constrained embedded systems," in Information Security Practice and Experience, C. Su, D. Gritzalis, and V. Piuri, Eds., 2022, pp. 432-451.  
[24] B. Dowling, T. B. Hansen, and K. G. Paterson, "Many a mickle makes a muckle: A framework for provably quantum-secure hybrid key exchange," in Post-Quantum Cryptography: 11th International Conference, PQCrypto 2020, 2020, pp. 483-502.  
[25] L. Huang, K. Feng, and C. Xie, “A practical hybrid quantum-safe cryptographic scheme between data centers,” in Emerging Imaging and Sensing Technologies for Security and Defence V; and Advanced Manufacturing Technologies for Micro-and Nanosystems in Security and Defence III, vol. 11540, 2020, pp. 30–35.  
[26] National Cyber Security Centre (NCSC). (2022) Guidelines for quantum-safe transport-layer encryption.  
[27] D. Stebila, S. Fluhre, and S. Gueron, "Hybrid key exchange in TLS 1.3 draft-ietf-tls-hybrid-design-06," Internet Engineering Task Force, Tech. Rep., Feb. 2023, https://datatracker.ietf.org/doc/draft-ietftls-hybrid-design/.  
[28] H. Krawczyk, "Hmac-based extract-and-expand key derivation function (HKDF)," Internet Requests for Comments, Internet Engineering Task Force, Request for Comments, May 2010.  
[29] ETSI, "Quantum key distribution (QKD); Protocol and data format of REST-based key delivery API," feb 2019.