# Hybrid Key Encapsulation Mechanisms and Authenticated Key Exchange

Nina Bindel

Jacqueline Brendel

Marc Fischlin

Brian Goncalves<sup>2</sup>

Douglas Stebila

<sup>1</sup> Technische Universität Darmstadt, Darmstadt, Germany

$^{2}$  Ryerson University, Toronto, Ontario, Canada

<sup>3</sup>University of Waterloo, Waterloo, Ontario, Canada

nbindel@cdc.informatik.tu-darmstadt.de, {jacqueline.brendel,marc.fischlin}@cryptoplexity.de,

bgoncalves@ryerson.ca, dstebila@uwaterloo.ca,

# Abstract

Concerns about the impact of quantum computers on currently deployed public key cryptography have instigated research into not only quantum-resistant cryptographic primitives but also how to transition applications from classical to quantum-resistant solutions. One approach to mitigate the risk of quantum attacks and to preserve common security guarantees are hybrid schemes, which combine classically secure and quantum-resistant schemes. Various academic and industry experiments and draft standards related to the Transport Layer Security (TLS) protocol already use some form of hybrid key exchange; however sound theoretical approaches to substantiate the design and security of such hybrid key exchange protocols are missing so far.

We initiate the modeling of hybrid authenticated key exchange protocols. We consider security against adversaries with varying levels of quantum power over time, such as adversaries who may become quantum in the future or are quantum in the present. We reach our goal using a three-step approach: First, we introduce security notions for key encapsulation mechanisms (KEMs) that enable a fine-grained distinction between different quantum scenarios. Second, we propose several combiners for constructing hybrid KEMs that correspond closely to recently proposed Internet-Drafts for hybrid key exchange in TLS 1.3. Finally, we present a provably sound design for hybrid key exchange using KEMs as building blocks.

# Contents

# 1 Introduction 3

# 2 Key Encapsulation Mechanisms and Their Security 5

2.1 Security of KEMs Against Partially or Fully Quantum Adversaries 6

2.1.1 IND-CPA security against quantum adversaries. 6  
2.1.2 IND-CCA security against partially or fully quantum adversaries. 6

2.2 Relations Between Security Notions 8  
2.3 The Fujisaki-Okamoto Transform 10

# 3 Practical Combiners for Hybrid Key Encapsulation 10

3.1 XtM: XOR-then-MAC Combiner 11

3.1.1 The XOR-then-MAC combiner. 11  
3.1.2 Security of MACs. 12  
3.1.3 Security of the XOR-then-MAC combiner. 12  
3.1.4 Resistance against full quantum attacks. 15

3.2 dualPRF: Dual-PRF Combiner 16  
3.2.1 Security of the dual-PRF combiner. 16  
3.3 N: Nested Dual-PRF Combiner 19  
3.3.1 Security of the nested dual-PRF combiner. 19

# 4Authenticated Key Exchange from Hybrid KEMs 20

4.1 Security Model 20

4.1.1 Parties and sessions. 20  
4.1.2 Adversary model. 21

4.2 Security Definitions 21

4.2.1 Implications between two-stage BR notions. 23  
4.2.2 Separations between two-stage BR notions. 23

4.3 Compilers for Hybrid Authenticated Key Exchange 24  
4.3.1 Security Analysis. 25

# 5 Conclusion 28

# A Introduction to Quantum Computing 34

# B Two-Stage Security Definitions 34

B.1 One-Way Security of KEMs Against Partially or Fully-Quantum Adversaries. 34  
B.2 PRF Security in the Two-Stage Model. 35

# 1 Introduction

Research into cryptographic algorithms that could resist attacks by quantum computers is a significant field of current research. Even after new algorithms have been agreed upon, history shows that transitioning applications and protocols to use new algorithms can be a long and difficult process. Backwards compatibility has to be maintained without introducing the risk of downgrade attacks, and the adoption rate of new versions is very slow. An additional obstacle for the post-quantum transition is the uncertainty about the hardness of post-quantum assumptions due to their relative novelty. Parameter choices for post-quantum schemes are not yet reliable<sup>1</sup> and evolving cryptanalysis may yet show them to be vulnerable even against classical attacks. So we find ourselves in a predicament: on the one hand, the demand to protect today's communication from the potential threat posed by quantum computers and the expected lengthy time frame to complete widespread deployment of new algorithms, call for beginning the transition sooner rather than later; on the other hand we are not sufficiently confident in the concrete security of post-quantum schemes for immediate deployment.

Hybrid schemes and robust combiners. So-called hybrid schemes offer a solution for the dilemma: they combine two or more algorithms of the same kind such that the combined scheme is secure as long as one of the two components remains secure. The study of such schemes in the symmetric setting dates back to work by Even and Goldreich [EG85]. In the public key setting, work by Zhang et al. [ZHSI04] and Dodis and Katz [DK05] examined the security of using multiple IND-CCA-secure public key encryption schemes. Harnik et al.  $\mathrm{[HKN^{+}05]}$  defined the term robust combiner to formalize such combinations, and the case of combiners for oblivious transfer, with a sketch of a combiner for key agreement. Combiners for other primitives have since followed, including Bindel et al. [BHMS17] on hybrid digital signatures. Most relevant to our setting of key exchange and KEMs is the work by Giacon et al. [GHP18] which considers various KEM combiners. While this work on KEM combiners is an important first step towards constructing hybrid KEMs, their solutions focus solely on classical adversaries. Since the advent of quantum computing and thus the introduction of more powerful adversaries is an important motivation for investigating hybrid key exchange (and thus, implicitly, also KEM combiners), quantum security analyses of hybrid schemes is not to be neglected; in particular because most of the constructions of [GHP18] use idealized assumptions such as random oracles that might not immediately transfer to the quantum setting  $\mathrm{[BDF^{+}11]}$ . Moreover, the (quantum) security of hybrid authenticated key exchange remains unresolved in [GHP18]. An alternative recent approach to model security of protocols in which a component fails is the breakdown-resilience model of Brendel, Fischlin, and Gunther [BFG19]. Drucker and Gueron [DG19] have proposed a hybrid scheme for continuous key agreement that may be applicable to secure messaging applications.

The interest in hybrid key exchange has however foremost been driven by industry players. Already in 2016, Google temporarily tested a hybrid key exchange cipher suite named CECPQ1 which combined elliptic curve Diffie-Hellman (ECDH) and the Ring-Learning-with-Errors-based key exchange scheme NewHope [ADPS16] in the TLS stack on an experimental build of their Chrome browser [Bra16, Lan16]. Recently, Adam Langley announced the follow-up project CECPQ2 on his blog *Imperial Violet* [Lan18]. Experiments with this modification to TLS 1.3 have not only been run in Google's Chrome browser but also at Cloudflare [Kwi19, KSL+19]. Microsoft Research [CEL+16], Amazon [CC19], Mozilla [KK18], and Cloudflare [dV17] have gotten involved in developing further hybrid key exchange schemes, with a focus on supersingular isogeny-based schemes. Furthermore, along general outlines on how to transition to post-quantum secure cryptography (cf., e.g., [ETS15, Hof19]), Crockett, Paquin, and Stebila [CPS19] have put forward a survey on case studies for post-quantum and hybrid integration in TLS and SSH. Stebila, Fluhrer,

and Gueron [SFG19] gave a detailed report on the expected challenges when incorporating hybrid modes in TLS 1.3, specifically. Several "Internet-Drafts" for concrete hybrid modes in TLS [SS17, WFZGM17, KK18] and IKE  $\left[\mathrm{TTB}^{+}19\right]$  have already been submitted to the Internet Engineering Task Force (IETF).

Quantum security. Designing quantum-resistant cryptographic schemes requires not only quantum-hard mathematical assumptions, but also appropriate security definitions and proofs. Boneh et al.  $\mathrm{[BDF^{+}11]}$  initiated the study of security of classical public key primitives in the quantum random oracle model, where the locally quantum adversary can access the random oracle in superposition. A line of subsequent work by Boneh, Zhandry, and others [Zha12, BZ13b, BZ13a] extends security definitions of various cryptographic primitives to the case of fully quantum adversaries, i.e., where the adversary's interaction with any other oracles (e.g., the decryption oracle for indistinguishability under chosen-ciphertext-attacks of public key encryption, the signing oracle for unforgeability of digital signatures) can also be in superposition. Bindel et al. [BHMS17] give a hierarchy of intermediate security notions, where the adversary may be classical during some portions of the security experiment, and quantum in others, to capture the transition from fully classical to fully quantum security.

Our Contributions. We observe that, despite the strong interest by industry in hybrid key exchange, there has been little academic investigation of the design and security of such schemes. Since early prototypes often become de facto standards, it is important to develop solid theoretical foundations for hybrid key exchange and KEMs at an early stage, especially considering the presence of quantum adversaries. Our work bridges the gap for quantum-resistant hybrid KEMs and extends the foundations to treat hybrid authenticated key exchange protocols: We give new security models both for KEMs and authenticated key exchange protocols that account for adversaries with different levels of quantum capabilities in the security experiment. Furthermore, we examine several combiners for KEMs and prove their robustness. These include a new combiner, called XOR-then-MAC combiner, which is based on minimal assumptions and is—to the best of our knowledge—the first KEM combiner construction which is provably secure against fully quantum adversaries. We also discuss a nested dual PRF combiner closely related to the key schedule used in TLS 1.3 [Res18]. We then proceed to show how hybrid KEMs can be used to construct hybrid authenticated key exchange protocols. In more detail our contributions are as follows.

Hierarchy of KEM security definitions. We define a family of new security notions for KEMs. Following the approach of Bindel et al. [BHMS17] for signature schemes, we adapt the security experiment for indistinguishability under chosen-ciphertext attack (IND-CCA) to distinguish between classical and quantum adversarial capabilities at several key points: the adversary's local computational power during interaction with the decapsulation oracle; whether or not an adversary can make decapsulation queries in superposition; and the adversary's local computational power later, after it can no longer interact with the decapsulation oracle. We represent the three choices as  $X$ ,  $y$ , and  $Z$  respectively, and abbreviate a combination as  $X^y Z$ -ind-cca. This leads to four different levels: fully classical adversaries (denoted  $X^y Z = C^c C$ ); "future-quantum" ( $C^c Q$ ), where the adversary is classical today but gains quantum power later; "post-quantum" ( $Q^c Q$ ) where the locally quantum adversary still interacts classically with the decapsulation oracle; and "fully quantum" ( $Q^q Q$ ), where all computation and interaction can be quantum. As summarized in Figure 1, we show that these different security notions form a strict hierarchy. Unless stated otherwise, the following constructions in the paper focus on providing security against  $Q^c Q$  adversaries, excluding the fully-quantum scenario. This "restriction" is natural as hybrid solutions are intended to secure the transition to the post-quantum setting.

KEM combiners. We present three KEM combiners and show their robustness for  $\mathsf{C}^{\mathsf{c}}\mathsf{C}$ ,  $\mathsf{C}^{\mathsf{c}}\mathsf{Q}$ , and  $\mathsf{Q}^{\mathsf{c}}\mathsf{Q}$  adversaries; all these proofs are in the standard model and do not rely on classical or quantum random oracles.

![](images/af5a7c7258453aba833956e79cd2205c79d98bef68c1741e3e049fc48e3a4290.jpg)  
Figure 1: Implications  $(\rightarrow)$  and separations  $(\nrightarrow)$  between indistinguishability-based security notions for KEMs wrt. two-stage adversaries.

- XtM: The XOR-then-MAC combiner XtM computes the session key  $k$  of the resulting hybrid KEM as the left half of  $k_{1} \oplus k_{2}$ , where  $k_{1}$  and  $k_{2}$  are the session keys of the two input KEMs. Additionally, the XtM combiner augments the ciphertexts with a MAC tag  $\mathsf{MAC}_{K_{\mathrm{mac}}} (c_{1} \| c_{2})$ , where  $K_{\mathrm{mac}}$  is built from the right halves of  $k_{1}$  and  $k_{2}$ , and  $c_{1}$  and  $c_{2}$  are the ciphertexts of the two input KEMs. XtM uses the lowest number of cryptographic assumptions, as it relies solely on the security of one of the two combined KEMs and the (one-time) existential unforgeability of the MAC scheme; such a MAC can be built unconditionally and efficiently using universal hash functions. We also discuss that the XtM combiner achieves full quantum resistance ( $\mathsf{Q}^{\mathsf{q}}\mathsf{Q}$ ) if one of the input KEMs has this property and if the MAC is  $\mathsf{Q}^{\mathsf{c}}\mathsf{Q}$  secure, where the MAC can again be built unconditionally. To the best of our knowledge this is the first security proof for a KEM combiner in this setting.  
- dualPRF: The dual PRF combiner computes  $k$  as PRF(dPRF( $k_1, k_2$ ),  $c_1 \parallel c_2$ ). In a dual PRF, the partial functions dPRF( $k_1, \cdot$ ) and dPRF( $\cdot, k_2$ ) are both assumed to be PRFs (and thus indistinguishable from random functions).

This combiner is motivated by the key derivation function used in TLS 1.3 [Res18], which acts both as an extractor (like HKDF's extraction algorithm) and as a pseudorandom function (like HMAC in HKDF), and models how Whyte et al.'s hybrid TLS 1.3 proposal derives the combined session key [WFZGM17] by concatenating both session keys prior to key derivation.

- The nested combiner  $\mathsf{N}$  computes  $k$  as  $\mathsf{PRF}(\mathsf{dPRF}(F(k_1), k_2), c_1 \| c_2)$ . It is motivated by Schanck and Stebila's hybrid TLS 1.3 proposal which derives the combined session key by feeding each component into an extended TLS 1.3 key schedule [SS17].

Hybrid key exchange. Our third contribution is to show how to build hybrid authenticated key exchange from hybrid KEMs. Our construction relies on Krawczyk's SigMA-compiler [Kra03] using signatures and MACs to authenticate and lift the protocol to one that is secure against active adversaries. The intriguing question here is which security properties the involved primitives need to have in order to achieve resistance against the different levels of adversarial quantum power. Intuitively, the "weakest primitive" determines the overall security of the compiled protocol. However, as we will show in Section 4, this intuition is not entirely correct for partially quantum adversaries.

# 2 Key Encapsulation Mechanisms and Their Security

In this section, we adjust the basic definitions for key encapsulation mechanisms and their indistinguishability-based security notions to the partially and fully quantum adversary setting. Furthermore we establish the relations between these different notions of security.

A key encapsulation mechanism is a triple of algorithms  $\mathcal{K} = (\text{KeyGen}, \text{Encaps}, \text{Decaps})$  and a corresponding key space  $K$ .

1. The probabilistic key generation algorithm KeyGen() returns a public/secret-key pair  $(pk, sk)$ .

2. The probabilistic encapsulation algorithm Encaps  $(pk)$  takes as input a public key  $pk$  and outputs a ciphertext  $c$  as well as a key  $k\in K$ .  
3. The deterministic decapsulation algorithm  $\mathsf{Decaps}(sk, c)$  takes as input a secret key  $sk$  and a ciphertext  $c$  and returns a key  $k \in K$  or  $\bot$ , denoting failure.

A KEM  $\mathcal{K}$  is  $\epsilon$ -correct if for all  $(sk, pk) \gets \text{KeyGen}()$  and  $(c, k) \gets \text{Encaps}(pk)$ , it holds that

$$
\Pr [ \text {D e c a p s} (s k, c) \neq k ] \leq \epsilon .
$$

We say it is correct if  $\epsilon = 0$ . The security of KEMs is defined in terms of the indistinguishability of the session key against chosen plaintext (IND-CPA) and chosen-ciphertext (IND-CCA) adversaries. In the traditional IND-CPA experiment of KEMs, the challenger  $\mathcal{C}$  generates keys  $(sk, pk) \gets \text{KeyGen}$ , computes  $(c^*, \kappa_0^*) \gets \text{Encaps}(pk)$ , and samples  $\kappa_1^*$  uniformly at random from the key space  $K$  and a random bit  $b$ . The adversary  $\mathcal{A}$  is given  $c^*$ ,  $\kappa_b^*$ , and  $pk$ , and is asked to output a bit  $b'$ , indicating whether it believes it received the key corresponding to  $c^*$  or a random value. The adversary wins if it outputs the correct bit  $b'$ , i.e., if  $b' = b$ . In the traditional IND-CCA experiment the adversary  $\mathcal{A}$  additionally has access to a decapsulation oracle, which returns the decapsulation of any ciphertext not equal to the challenge ciphertext  $c^*$ .

# 2.1 Security of KEMs Against Partially or Fully Quantum Adversaries

We adapt the traditional definitions of IND-CPA and IND-CCA security of KEMs for quantum adversaries. We give a brief introduction to the quantum computation knowledge used in this paper in the appendix in Section A.

# 2.1.1 IND-CPA security against quantum adversaries.

In the standard model, the IND-CPA adversary  $\mathcal{A}$  is simply treated as a quantum algorithm. For IND-CPA in the random oracle model, one can choose whether the adversary should have classical or quantum access to the random oracle  $[\mathrm{BDF}^{+}11]$  or not. While both options lead to valid definitions, giving the adversary quantum access to the random oracle is clearly the stronger option; moreover, it seems sensible to allow the adversary quantum access to the random oracle since the random oracle is meant to capture idealized public hash functions that can be implemented by an adversary in practice. Depending on the adversary's power this implementation can be classical or quantum.

In Figure 2, we give a unified definition of classical and quantum IND-CPA, denoted  $Z$ -ind-cpa, where  $Z$  is either  $C$  (for classical) or  $Q$  (for quantum). We define the corresponding advantage  $\mathsf{Adv}_{\mathcal{K}}^{Z \cdot \mathsf{ind} \cdot \mathsf{cpa}}(\mathcal{A}) = \left| \operatorname*{Pr}\left[\mathsf{Expt}_{\mathcal{K}}^{Z \cdot \mathsf{ind} \cdot \mathsf{cpa}}(\mathcal{A}) \Rightarrow 1\right] - \frac{1}{2} \right|$ .

For consistency with the IND-CCA case, where we need to distinguish the cases when the adversary has quantum power and how it interacts with the decapsulation oracle, we occasionally also use the notation  $X^y Z$ -ind-cpa instead of  $Z$ -ind-cpa in the IND-CPA case. In such cases we sometimes refer to both as  $X^y Z$ -ind-atk with  $\mathsf{atk} \in \{\mathsf{cpa}, \mathsf{cca}\}$ . We stress, however, that  $X$  and  $y$  in the cpa case are irrelevant, and are there solely for notational uniformity.

# 2.1.2 IND-CCA security against partially or fully quantum adversaries.

Previous works on security of KEMs against quantum adversaries, such as that of Hofheinz, Hövelmanns, and Kiltz [HHK17], consider a quantum adversary that has local quantum power and can query the random oracle in superposition. Bindel et al. [BHMS17] consider partially quantum adversaries to model the security of signature schemes against quantum adversaries. We consider this approach in the context of IND-CCA security of KEMs to enable more distinctions when modeling chosen-ciphertext attacks for KEMs. In particular, our model allows to distinguish between adversaries with evolving quantum capabilities

<table><tr><td colspan="2">ExptZ-ind-cpaK(A):</td><td colspan="2">OcH(x):</td></tr><tr><td>1</td><td>H←$ H_K</td><td>1</td><td>qH← qH+1</td></tr><tr><td>2</td><td>qH← 0</td><td>2</td><td>Return H(x)</td></tr><tr><td>3</td><td>(sk, pk)← KeyGen()</td><td colspan="2">OQH(Σx,t,zψx,t,z|x,t,z):</td></tr><tr><td>4</td><td>(c*, κ0*)← Encaps(pk)</td><td>1</td><td>qH← qH+1</td></tr><tr><td>5</td><td>κ1*←$ K</td><td>2</td><td>Return state Σx,t,zψx,t,z|x,t ⊕ H(x),z)</td></tr><tr><td>6</td><td>b←$ {0,1}</td><td></td><td></td></tr><tr><td>7</td><td>b&#x27;← AQZ(H)(pk, c*, κb*)</td><td></td><td></td></tr><tr><td>8</td><td>return [[b = b&#x27;]]</td><td></td><td></td></tr></table>

Figure 2: Security experiment for indistinguishability of a KEM  $\mathcal{K}$  under chosen-plaintext attack against a classical  $(Z = \mathbb{C})$  or quantum  $(Z = \mathbb{Q})$  adversary  $\mathcal{A}$  in the classical or quantum random oracle model.

over time. For example, one may believe that no adversary today has a sufficiently powerful quantum computer to break any cryptographic assumption, and that it may still be some decades before a full-fledged quantum computer is built. In that scenario, one would want to protect today's communications against attacks in which the (currently classical) attacker records encrypted communications today and, once a quantum computer is available, attempts to extract the encryption keys from the corresponding collected key exchange transcripts. Alternatively, one might not feel comfortable excluding the possibility that powerful quantum computers exist already today or in the nearer future. In this case, stronger security guarantees are needed to protect the communications, as a locally quantum adversary may already interfere with the deployed protocols and could for example break classical signatures used for authentication. To capture these cases for hybrid signatures,Bindel et al. [BHMS17] introduced a two-stage security notion for unforgeability of signature schemes; we transfer this notion to KEMs.

For IND-CCA security of KEMs, we consider four ways in which the adversary could act quantumly: (i) the adversary could locally be running a classical or quantum computer during the stage in which the adversary can interact with the decapsulation oracle; (ii) the adversary's interaction with the decapsulation oracle could be classical or quantum; (iii) the adversary could locally be running a classical or quantum computer after the interaction with the decapsulation oracle has finished; and (iv) the adversary's interaction with the random oracle (if any) could be classical or quantum. As we did above for IND-CPA security, we define the adversary's interaction with the random oracle to be quantum whenever the adversary is quantum, eliminating this fourth option. To model this, we consider a two-stage adversary  $\mathcal{A} = (\mathcal{A}_1,\mathcal{A}_2)$ , in which  $\mathcal{A}_1$  has access to the decapsulation oracle, then terminates and passes a state to the second-stage adversary  $\mathcal{A}_2$ , which does not have access to the decapsulation oracle. Let  $X,Z\in \{\mathsf{C},\mathsf{Q}\}$  and  $\mathsf{y}\in \{\mathsf{c},\mathsf{q}\}$ . We will use the terminology "XyZ adversary" to denote that  $\mathcal{A}_1$  is either classical ( $X = \mathbb{C}$ ) or quantum ( $X = \mathbb{Q}$ ), that  $\mathcal{A}_1$ 's access to its decapsulation oracle is either classical ( $\mathsf{y} = \mathsf{c}$ ) or quantum ( $\mathsf{y} = \mathsf{q}$ ), and that  $\mathcal{A}_2$  is either classical ( $Z = \mathbb{C}$ ) or quantum ( $Z = \mathbb{Q}$ ). In the random oracle model, the adversary can query the random oracle in superposition, if it is quantum; this is independent of  $\mathsf{y}$  but depends on  $X$  and  $Z$ . Not all combinations of classical and quantum adversaries in the two-stage setting are meaningful in a real-world context. We consider the following configurations of two-stageXyZ adversaries to be relevant:

-  $C^c C$  security corresponds to the scenario with a purely classical adversary with classical access to all oracles. This corresponds to the traditional IND-CCA security notion.  
-  $C^c Q$  security refers to a scenario with a currently classical but potentially future quantum adversary. In particular, that means that the adversary is classical as long as the adversary has access to the decapsulation oracle; eventually the adversary gains local quantum computing power, but by this time the adversary relinquishes access to the decapsulation.  
-  $\mathbf{Q}^{\mathrm{c}}\mathbf{Q}$  security corresponds to the scenario with an adversary that always has local quantum computing power, but interacts with the active system (in the first stage) only using classical queries. This kind

$\begin{array}{rl}\mathbf{Expt}_{\mathcal{K}}^{\mathsf{XyZ - ind - cca}}(\mathcal{A}): & \mathsf{Decaps}^{\perp}(sk,c,c^{*}):\\ 1 H\leftarrow \mathbb{S}\mathcal{H}_{\mathcal{K}} & 1\quad \text{if} c = c^{*}\colon \text{return}\perp \\ 2 q_{D}\leftarrow 0,q_{H}\leftarrow 0 & 2\quad \text{else: return Decaps} (sk,c)\\ (sk,pk)\leftarrow \mathsf{KeyGen}() & \mathcal{O}_D^c (c):\\ (c^*,\kappa_0^*)\leftarrow \mathsf{Encaps}(pk)\\ \kappa_1^*\leftarrow \mathbb{S}K & 1\quad q_D\leftarrow q_D + 1\\ b\leftarrow \mathbb{S}\{0,1\} & 2\quad \text{return Decaps}^\perp (sk,c,c^*)\\ st\leftarrow \mathcal{A}_1^{\mathcal{O}_H^{x}(\cdot),\mathcal{O}_D^{y}(\cdot)}(pk,c^*,\kappa_b^*) & \mathcal{O}_D^q (\sum_{c,t,z}\psi_{c,t,z}|c,t,z)):\\ 1 & q_D\leftarrow q_D + 1\\ b'\leftarrow \mathcal{A}_2^{\mathcal{O}_H^{z}(\cdot)}(st) & 2\quad \text{return}\sum_{c,t,z}\psi_{c,t,z}\big|c,t\oplus \mathsf{Decaps}^\perp (sk,c,c^*),z\rangle \end{array}$    
9 return [b=b']

Figure 3: Security experiment for indistinguishability of a KEM  $\mathcal{K}$  under chosen-ciphertext attack against a two-stage  $\mathsf{X}^{\mathsf{y}}\mathsf{Z}$  adversary  $\mathcal{A} = (\mathcal{A}_1,\mathcal{A}_2)$  in the classical or quantum random oracle model.  $\mathcal{O}_H^{\mathbf{c}}$  and  $\mathcal{O}_H^{\mathbf{q}}$  are as in Figure 2.

of setting is for example considered in [HHK17] and is commonly referred to as the post-quantum setting.

-  $\mathbf{Q}^{\mathfrak{q}}\mathbf{Q}$  security corresponds to a scenario with a fully quantum adversary with quantum access to all oracles in the first stage.2

It is notation-wise convenient to define an order for the notions, with  $\mathsf{Q} \geq \mathsf{C}$  and  $\mathfrak{q} \geq \mathfrak{c}$ , consequently implying a partial order  $X^{\mathsf{y}}Z \geq U^{\mathsf{v}}W$  if  $X \geq U$ ,  $y \geq v$ , and  $Z \geq W$ , i.e.,  $Q^{\mathsf{q}}Q \geq Q^{\mathsf{c}}Q \geq C^{\mathsf{c}}Q \geq C^{\mathsf{c}}C$ . Let  $\max S$  (resp.,  $\min S$ ) denote the set of maximal (resp., minimal) elements of  $S$  according to this partial order. Since we usually have a total order on  $S$ , i.e.,  $S \subseteq \{C^{\mathsf{c}}C, C^{\mathsf{c}}Q, Q^{\mathsf{c}}Q, Q^{\mathsf{q}}Q\}$ , we often simply speak of the maximal element. For example, it holds that  $C^{\mathsf{c}}Q = \max \{C^{\mathsf{c}}C, C^{\mathsf{c}}Q\}$ .

Figure 3 shows the security experiment for indistinguishability of keys in a key encapsulation mechanism  $\mathcal{K} = (\text{KeyGen}, \text{Encaps}, \text{Decaps})$  under chosen-ciphertext attacks for a two-stage  $\mathsf{X^yZ}$  adversary  $\mathcal{A} = (\mathcal{A}_1, \mathcal{A}_2)$  in the classical or quantum random oracle model; the standard model notion can be obtained by omitting the hash oracles. For every notion  $\mathsf{X^yZ}$ -ind-cca, we define the corresponding advantage to be  $\text{Adv}_{\mathcal{K}}^{\mathsf{X^yZ}\text{-ind - cca}}(\mathcal{A}) = \left|\operatorname*{Pr}\left[\text{Expt}_{\mathcal{K}}^{\mathsf{X^yZ}\text{-ind - cca}}(\mathcal{A}) \Rightarrow 1\right] - \frac{1}{2}\right|$ .

# 2.2 Relations Between Security Notions

Similarly to [BHMS17], and as described in Figure 1, the various indistinguishability notions for KEMs are related to each other through a series of implications and separations as we show in this section.

Proposition 1 (Implications). Let  $\mathcal{K}$  be a key encapsulation mechanism. If  $\mathcal{K}$  is  $Q^q Q$ -ind-cca secure, then  $\mathcal{K}$  is also  $Q^c Q$ -ind-cca secure. If  $\mathcal{K}$  is  $Q^c Q$ -ind-cca secure, then  $\mathcal{K}$  is also  $C^c Q$ -ind-cca secure. If  $\mathcal{K}$  is  $C^c Q$ -ind-cca secure, then  $\mathcal{K}$  is also  $C^c C$ -ind-cca secure and  $Q$ -ind-cpa secure. If  $\mathcal{K}$  is  $Q$ -ind-cpa secure or  $C^c C$ -ind-cca secure, then  $\mathcal{K}$  is also  $C$ -ind-cpa secure.

Proof. The proof is straightforward since every classical adversary can be seen as a quantum adversary that forgoes its additional quantum power. Furthermore a  $Q^c Q$ -ind-cca adversary can be seen as a  $Q^q Q$ -ind-cca adversary that does not use superposition queries to the oracle. It thus holds that  $\mathsf{Adv}_{\mathcal{K}}^{Q^q Q\text{-ind - cca}}(\mathcal{A}) \geq \mathsf{Adv}_{\mathcal{K}}^{Q^c Q\text{-ind - cca}}(\mathcal{A}) \geq \mathsf{Adv}_{\mathcal{K}}^{C^c Q\text{-ind - cca}}(\mathcal{A})$  and  $Q$ -ind-cpa  $\geq C$ -ind-cpa. Moreover, it trivially holds that  $C^c C$ -ind-cca  $\geq C$ -ind-cpa.

In the following we show that these implications are in fact strict by showing separations between the different notions. We start with Proposition 2 which states essentially that there exist KEMs that are classically secure  $(\mathsf{C}^{\mathsf{c}}\mathsf{C})$ , but that become insecure once adversaries gain quantum power at a later point in time  $(\mathsf{C}^{\mathsf{c}}\mathsf{Q})$ .

Proposition 2 ( $C^cC$ -ind-cca  $\Rightarrow$  Q-ind-cpa,  $C^cQ$ -ind-cca). In the classical random oracle model, assuming RSA is a one-way function (for classical algorithms), there exists a  $C^cC$ -ind-cca secure KEM in the random oracle model that is neither Q-ind-cpa secure nor  $C^cQ$ -ind-cca secure.

Proposition 2 follows immediately from the fact that the KEM based on RSA-OAEP is  $C^cC$ -ind-cca secure in the random oracle model [BR95]. However, a  $C^cQ$  adversary with local access to quantum computing power in the second stage can run Shor's algorithm to factor the RSA modulus and recover the decapsulation key to win the  $Q$ -ind-cpa or  $C^cQ$ -ind-cca experiments.

Next, we show that there exist KEMs that are secure as long as only classical adversaries interact with the decapsulation oracle  $(\mathsf{C}^{\mathsf{c}}\mathsf{Q})$  but that become insecure in the post-quantum setting  $(\mathsf{Q}^{\mathsf{c}}\mathsf{Q})$ .

Proposition 3 ( $C^c Q$ -ind-cca  $\Rightarrow Q^c Q$ -ind-cca). Let  $\mathcal{K}$  be an  $C^c Q$ -ind-cca secure KEM and  $\mathcal{K}_{\mathcal{BD}}$  be a  $C$ -ind-cpa secure KEM for which there is an efficient quantum algorithm that recovers the session key (i.e., it is not Q-ow-cpa). Then there exists a key encapsulation mechanism  $\mathcal{K}'$  that is  $C^c Q$ -ind-cca secure but not  $Q^c Q$ -ind-cca secure.

Proof. In the following, we construct the separating KEM  $\mathcal{K}' = (\text{KeyGen}', \text{Encaps}', \text{Decaps}')$ , which is  $\mathsf{C}^{\mathsf{c}}\mathsf{Q}$ -ind-cca secure, but not  $\mathsf{Q}^{\mathsf{c}}\mathsf{Q}$ -ind-cca secure. The idea is to include a backdoor which is only available if the first-stage adversary has access to local quantum computing power. The KEM  $\mathcal{K}'$  is defined as described in Figure 4, where  $\mathcal{K}_{\mathcal{BD}} = (\text{KeyGen}_{\mathcal{BD}}, \text{Encaps}_{\mathcal{BD}}, \text{Decaps}_{\mathcal{BD}})$  is a C-ow-cpa secure KEM which can be broken with local quantum power. An example is again the RSA-OAEP based KEM.

```latex
KeyGen':   
1  $(pk,sk)\gets$  KeyGen()   
2  $(pk_{\mathcal{BD}},sk_{\mathcal{BD}})\gets$  KeyGenB(D)   
3  $(c_{\mathcal{BD}},k_{\mathcal{BD}})\gets$  EncapsBD  $(pk_{\mathcal{BD}})$    
4 return  $(pk^{\prime},sk^{\prime}) = ((pk,pk_{\mathcal{BD}},c_{\mathcal{BD}}),(sk,k_{\mathcal{BD}}))$
```

```javascript
Encaps'(pk,pkBD,cBD): 1  $(c,k)\gets$  Encaps  $(pk)$  2 return  $(c,k)$  Decaps'(sk,  $k_{\mathcal{BD}},c$  . If  $c = k_{\mathcal{BD}}$  then return sk 2 Else return Decaps  $(sk,c)$
```

Figure 4: Description of separating KEM  $\mathcal{K}'$  which is  $\mathbb{C}^{\mathrm{c}}\mathbb{Q}$ -ind-cca secure, but not  $\mathbb{Q}^{\mathrm{c}}\mathbb{Q}$ -ind-cca secure

We start by showing that  $\mathcal{K}'$  is  $\mathsf{C}^{\mathsf{c}}\mathsf{Q}$ -ind-cca secure. Assume it is not, i.e., there exists an efficient  $\mathsf{C}^{\mathsf{c}}\mathsf{Q}$  adversary  $\mathcal{A}$  that can break the IND-CCA security of  $\mathcal{K}'$ . Then there exist an adversary  $\mathcal{B}$  that can break the  $\mathsf{C}^{\mathsf{c}}\mathsf{Q}$ -ind-cca security of  $\mathcal{K}$ . The adversary  $\mathcal{B}$  receives its challenge, say,  $(pk, c^{*}, \kappa_{b}^{*})$ . It runs Steps 2-3 of KeyGen' by itself, and sends  $((pk, pk_{\mathcal{BD}}, c_{\mathcal{BD}}), c^{*}, \kappa_{b}^{*})$  as input to  $\mathcal{A}$ . Whenever  $\mathcal{A}$  (in its first stage) queries the decapsulation oracle  $\mathcal{O}_{D'}(\cdot)$  on some ciphertext  $c \neq k_{\mathcal{BD}}$ , algorithm  $\mathcal{B}$  forwards the query to its own decapsulation oracle  $\mathcal{O}_D(\cdot)$ . If the adversary queries the oracle on  $k_{\mathcal{B}}$ , then  $\mathcal{B}$  returns  $\perp$ . Since the KEM  $\mathcal{K}_{\mathcal{BD}}$  is ow-cpa and we are still in the first phase, any query of  $\mathcal{A}$  about  $k_{\mathcal{BD}}$  would immediately refute the one-wayness via a black-box reduction. Hence,  $\mathcal{B}$ 's simulation is correct, except if  $\mathcal{A}$  breaks one-wayness of  $\mathcal{K}_{\mathcal{BD}}$ .

Next we show that  $\mathcal{K}'$  is not  $Q^c Q$ -ind-cca secure. The first-stage adversary has access to local quantum computing power. With this it can break the classically secure KEM  $\mathcal{K}_{\mathcal{BD}}$  to obtain  $k_{\mathcal{BD}}$  from  $c_{\mathcal{BD}}$  attached to the public key. By construction of  $\mathcal{K}'$ , the decapsulation oracle queried on  $k_{\mathcal{BD}}$  returns the secret key  $sk$  of  $\mathcal{K}$ , allowing it to recover the encapsulated key.

We now show that post-quantum secure KEMs  $(\mathsf{Q}^{\mathsf{c}}\mathsf{Q})$  are not necessarily secure in the fully quantum setting where the adversary has quantum access to the decapsulation oracle  $(\mathsf{Q}^{\mathsf{q}}\mathsf{Q})$ .

Proposition 4 ( $Q^c Q$ -ind-cca  $\Rightarrow$ $Q^q Q$ -ind-cca). Let  $\lambda$  be the security parameter. Assume that there exists a quantum secure family of pseudorandom permutations. Furthermore, assume there exists a  $Q^c Q$ -ind-cca secure KEM  $\mathcal{K}$  whose ciphertexts are at least  $3\lambda$  bits long. Then there exists a KEM  $\mathcal{K}'$  that is  $Q^c Q$ -ind-cca secure but not  $Q^q Q$ -ind-cca secure.

Finally we note that IND-CPA security in the quantum setting is not necessarily enough to show classical IND-CCA security:

Proposition 5 (Q-ind-cpa  $\Rightarrow$ $C^c C$ -ind-cca). Assume there exists a Q-ind-cpa secure KEM  $\kappa$ . Then there exists a KEM  $\kappa'$  that is Q-ind-cpa secure but not  $C^c C$ -ind-cca secure.

Proof. Let  $\mathcal{K} = (\text{KeyGen}, \text{Encaps}, \text{Decaps})$  be a Q-ind-cpa secure KEM, then we can construct a KEM  $\mathcal{K}'$  that is Q-ind-cpa but not  $C^c C$ -ind-cca secure. The KEM  $\mathcal{K}' = (\text{KeyGen}', \text{Encaps}', \text{Decaps}')$  is defined as described in Figure 5.

<table><tr><td>KeyGen&#x27;():</td><td>Encaps&#x27;(pk):</td><td>Decaps&#x27;(sk, c):</td></tr><tr><td>1 (pk, sk) ← KeyGen()</td><td>1 (c, k) ← Encaps(pk)</td><td>1 If c = pk return sk</td></tr><tr><td>2 return (pk, sk)</td><td>2 return (c, k)</td><td>2 Else return k ← Decaps(sk, c)</td></tr></table>

Figure 5: Description of KEM  $\kappa^{\prime}$

Clearly  $\kappa'$  is not  $C^c C$ -ind-cca secure since it is broken as soon as the public key is asked as a ciphertext to the decapsulation oracle of  $\kappa'$ . However, as long as no queries are allowed to the decapsulation oracle, an adversary cannot distinguish  $\kappa$  and  $\kappa'$ . Hence,  $\kappa'$  is Q-ind-cpa secure.

# 2.3 The Fujisaki-Okamoto Transform

The Fujisaki-Okamoto (FO) transform [FO99, FO13, Den03] constructs an IND-CCA secure PKE or KEM from an IND-CPA secure (or one-way-CPA secure) PKE in the random oracle model; analogues that are secure in the quantum random oracle model have been given by Targhi and Unruh [TU16] and in a modular framework by Hofheinz, Hövelmanns, and Kiltz [HHK17]. These results can also be applied in our two-stage adversary setting. The FO transform converts a C-ow-cpa secure PKE into a  $C^c$  C-ind-cca secure PKE (or KEM), in the (classical) random oracle model. The transforms presented in [TU16, HHK17] convert a Q-ow-cpa secure PKE into a  $Q^c$  Q-ind-cca secure PKE or KEM. It remains an open question how to transform a Q-ind-cpa secure KEM into a  $Q^q$  Q-ind-cca secure KEM. We give the formal definition of Z-ow-cpa in the supplementary material in Section B.

# 3 Practical Combiners for Hybrid Key Encapsulation

In this section, we discuss the use of robust combiners to construct hybrid key encapsulation mechanisms. We propose three combiners motivated by practical applications of hybrid KEMs. The first combiner, the XOR-then-MAC combiner XtM, uses a simple exclusive-or of the two keys  $k_{1}, k_{2}$  of the KEMs but adds a message authentication over the ciphertexts (with a key derived from the encapsulated the keys). Hence, this solution relies solely on the additional assumption of a secure one-time message authentication code which, in turn, can be instantiated unconditionally. The second combiner, dualPRF, relies on the existence of dual pseudorandom functions [BCK96, Bel06, BL15] which provide security if either the key material or the label carries entropy. The HKDF key derivation function is, for example, based on this

EncapsXtM(pk1, pk2): DecapsXtM((sk1, sk2), ((c1, c2), τ)):  
1 (c1, kkem,1 || kmac,1) ← Encaps1(pk1) 1 k'kem,1 || k'mac,1 ← Decaps1(sk1, c1),  
2 (c2, kkem,2 || kmac,2) ← Encaps2(pk2) 2 k'kem,2 || k'mac,2 ← Decaps2(sk2, c2)  
3 kkem ← kkem,1 ⊕ kkem,2 3 k'kem ← k'kem,1 ⊕ k'kem,2  
4 kmac ← (kmac,1, kmac,2) 4 k'mac ← (k'mac,1, k'mac,2)  
5 c ← (c1, c2) 5 if MVf_{k'mac}((c1, c2), τ) = 0: return ⊥  
6 τ ← MAC_{kmac}(c) 6 else: return k'kem

Figure 6: KEM constructed by the XOR-then-MAC combiner  $\mathsf{XtM}[\mathcal{K}_1,\mathcal{K}_2,\mathcal{M}]$  with MAC  $\mathcal{M} = (\mathsf{MKG},\mathsf{MAC},\mathsf{MVf})$ .

dual principle. The third combiner,  $\mathsf{N}$ , is a nested variant of the dual-PRF combiner inspired by the key derivation procedure in TLS 1.3 and the proposal how to augment it for hybrid schemes in [SS17].

Throughout we let  $\mathcal{K}_1 = (\text{KeyGen}_1, \text{Encaps}_1, \text{Decaps}_1)$  and  $\mathcal{K}_2 = (\text{KeyGen}_2, \text{Encaps}_2, \text{Decaps}_2)$  be two KEMs. We write  $\mathcal{C}[\mathcal{K}_1, \mathcal{K}_2] = (\text{KeyGen}_\mathcal{C}, \text{Encaps}_\mathcal{C}, \text{Decaps}_\mathcal{C})$  for the hybrid KEM constructed by one of the three proposals  $\mathcal{C} \in \{\text{XtM}, \text{dualPRF}, \mathsf{N}\}$ . In all our schemes,  $\text{KeyGen}_\mathcal{C}$  simply returns the concatenation of the two public keys  $(pk \gets (pk_1, pk_2))$  and the two secret keys  $(sk \gets (sk_1, sk_2))$ .

In the following, we focus on proving security against at most post-quantum  $\mathsf{Q}^{\mathsf{c}}\mathsf{Q}$  adversaries, i.e., adversaries with classical access to the decapsulation oracle only, omitting  $\mathsf{Q}^{\mathsf{q}}\mathsf{Q}$ -ind-cca security. This is due to the fact that hybrid KEMs and key exchange solutions are designed to secure the transitional phase until quantum computers become first available. The eventually following widespread deployment of quantum computers and cryptography, and thus security against  $\mathsf{Q}^{\mathsf{q}}\mathsf{Q}$  adversaries, is outside the scope of the post-quantum setting.

# 3.1 XtM: XOR-then-MAC Combiner

Giacon et al. [GHP18] demonstrate that the plain XOR-combiner, which concatenates the ciphertexts and XORs the individual keys, preserves ind-cpa security. They show that, in general, it does not preserve ind-cca security, e.g., the combiner may become insecure if one of the KEMs is insecure. We note that it is easy to see that this is even true if both KEMs are ind-cca secure: Given a challenge ciphertext  $(c_1^*, c_2^*)$  the adversary can make two decapsulation requests for  $(c_1^*, c_2)$  and  $(c_1, c_2^*)$  with fresh ciphertexts  $c_1 \neq c_1^*$ ,  $c_2 \neq c_2^*$  for which it knows the encapsulated keys. This allows the adversary to easily recover the challenge key from the answers.

# 3.1.1 The XOR-then-MAC combiner.

Our approach is to prevent the adversary from mix-and-match attacks by computing a message authentication code over the ciphertexts and attaching it to the encapsulation. For this we require a strongly robust MAC combiner which takes two keys  $k_{\mathrm{mac},1}$ ,  $k_{\mathrm{mac},2}$  as input and provides one-time unforgeability, even if one of the keys is chosen adversarially. We discuss the construction of such MACs later. The combined KEM key is derived as an exclusive or of the leading parts of the two encapsulated keys,  $k_{\mathrm{kem}} \gets k_{\mathrm{kem},1} \oplus k_{\mathrm{kem},2}$ , and the MAC key  $k_{\mathrm{mac}} = (k_{\mathrm{mac},1}, k_{\mathrm{mac},2})$  consisting of the remaining parts of both encapsulated keys. If necessary, the encapsulated keys can be stretched pseudorandomly by the underlying encapsulation schemes first to achieve the desired output length. We depict the resulting hybrid KEM in Figure 6.

Using the XOR-then-MAC combiner in protocols. It may seem that it would be preferable to protect against mix-and-match attacks as above by protecting the derived key directly (by making key derivation depend on both keys and both ciphertexts), as opposed to the approach in the XOR-then-MAC

$\begin{array}{rl}\mathbf{Expt}_{\mathcal{M}}^{XYZ-OT-sEUF}(\mathcal{A}):&\mathcal{O}_V^c(m,\tau,k_b'):\\1&q_V\leftarrow 0\\2&k=(k_1,k_2)\leftarrow\mathsf{MKG}()\\3&(m^*,b,k_b^*st)\leftarrow\mathcal{A}_1()\\4&\text{if }b=1\text{ then }k^*\leftarrow(k_1^*,k_2)\text{ else }k^*\leftarrow(k_1,k_2^*)\\5&\tau^*\leftarrow\mathsf{MAC}_{k^*}(m^*)\\6&st\leftarrow\mathcal{A}_1^{\mathcal{O}_V^{y(\cdot)}}(\tau^*)\\7&(m',\tau',k_b')\leftarrow\mathcal{A}_2(st)\\8&\text{if }b=1\text{ then }k'\leftarrow(k_1',k_2)\text{ else }k'\leftarrow(k_1,k_2')\\9&\text{if }[\mathsf{MVf}_{k'}(m',\tau')=1]\\&\wedge[(m',\tau')\neq(m^*,\tau^*)]:\\10&\text{return }1\\11&\text{else: return }0\end{array}$ $\begin{array}{l}\mathcal{O}_V^q (\sum_{m,\tau ,b,k_b',t,z}\psi_{m,\tau ,t,z}|m,\tau ,t,z)):\\1&q_V\leftarrow q_V+1\\2&\text{if }b=1\text{ then }k'\leftarrow(k_1',k_2)\text{ else }k'\leftarrow(k_1,k_2')\\3&\text{return }\sum_{m,\tau ,b,k_b',t,z}\psi_{m,\tau ,t,z}|m,\tau ,b,k_b',t\oplus \mathsf{MVf}_{k'}(m,\tau),z\rangle\end{array}$

Figure 7: Security experiment for one-time strong existential unforgeability (with multiple verifications) of a two-key MAC  $\mathcal{M} = (\mathsf{MKG},\mathsf{MAC},\mathsf{MVf})$  against an  $\mathsf{X^yZ}$  adversary  $\mathcal{A} = (\mathcal{A}_1,\mathcal{A}_2)$ .

combiner, which appends a MAC to the ciphertext to protect the ciphertext from modification. However, in many practical protocols, the parties often compute a MAC over the transcript to provide integrity and authenticity; an example of this can be found in the Finished message in the Transport Layer Security (TLS) protocol. The key for the MAC is usually derived from the session key, and the transcript includes the data for establishing the key, such as the KEM ciphertexts. In these cases, it may be possible to apply the XOR-then-MAC approach without needing to add an extra MAC over the ciphertext, instead relying on the one already present.

# 3.1.2 Security of MACs.

It suffices to use one-time MACs with multiple verification queries. This means that the adversary can initially choose a message, receives the MAC, and can then make multiple verification attempts for other messages. We require strong unforgeability, meaning the adversary wins if it creates any new valid message-tag pair, even for the same initial message. We use a two-stage version of the definition with an  $X^{\mathsf{y}}Z$  adversary who is of type  $\mathsf{X}$  while it has  $\mathsf{y}$  access to the verification oracle and receives the challenge ciphertext. The adversary is of type  $Z$  after it no longer has access to the verification oracle. As explained earlier, the meaningful notions are  $X^{\mathsf{y}}Z\in \{\mathsf{C}^{\mathsf{c}}\mathsf{C},\mathsf{C}^{\mathsf{c}}\mathsf{Q},\mathsf{Q}^{\mathsf{c}}\mathsf{Q},\mathsf{Q}^{\mathsf{q}}\mathsf{Q}\}$ .

Formally, a MAC is a tuple of algorithms  $\mathcal{M} = (\mathsf{MKG},\mathsf{MAC},\mathsf{MVf})$  for key generation, MAC tag generation, and tag verification. To capture the strong combiner property of MACs, where the adversary  $\mathcal{A}$  tries to win for a key  $k_{\mathrm{mac}} = (k_{\mathrm{mac},1},k_{\mathrm{mac},2})$  where either  $k_{\mathrm{mac},1}$  or  $k_{\mathrm{mac},2}$  is chosen by  $\mathcal{A}$ , we allow  $\mathcal{A}$  to specify one of the two keys for computing the challenge and for each verification query and in the forgery attempt. The security experiment for XyZ-OT-sEUF security of such two-key MACs is given in Figure 7

We discuss possible instantiations for the MAC later, but already note that such MACs can be built without relying on cryptographic assumptions.

# 3.1.3 Security of the XOR-then-MAC combiner.

We can now show that the XOR-then-MAC combiner is a robust KEM combiner, in the sense that the resulting KEM is as secure as the strongest of the two input KEMs (assuming the MAC is also equally secure). In particular, we show in Theorem 1 that  $\mathsf{XtM}[\mathcal{K}_1,\mathcal{K}_2,\mathcal{M}]$  is IND-CCA secure in the post-quantum setting  $(\mathsf{Q}^{\mathrm{c}}\mathsf{Q})$  if the MAC  $\mathcal{M}$  and at least one of the two KEMs is post-quantum IND-CCA secure. In fact, the security offered by the MAC is only required in case of IND-CCA attacks, yielding an even better

bound for the IND-CPA case.

Theorem 1 (XOR-then-MAC is robust). Let  $\mathcal{K}_1$  be a  $\mathsf{X}^{\mathsf{c}}\mathsf{Z}$ -ind-atk secure KEM,  $\mathcal{K}_2$  a  $\mathsf{U}^{\mathsf{c}}\mathsf{W}$ -ind-atk secure KEM, and  $\mathcal{M}$  is an  $\mathsf{R}^{\mathsf{c}}\mathsf{T}$ -OT-sEUF secure MAC, where  $\mathsf{R}^{\mathsf{c}}\mathsf{T} = \max \{\mathsf{X}^{\mathsf{c}}\mathsf{Z}, \mathsf{U}^{\mathsf{c}}\mathsf{W}\}$ . Then  $\mathsf{XtM}[\mathcal{K}_1, \mathcal{K}_2, \mathcal{M}]$  as defined in Figure 6 is also  $\mathsf{R}^{\mathsf{c}}\mathsf{T}$ -ind-atk secure. More precisely, for any efficient adversary  $\mathcal{A}$  of type  $\mathsf{R}^{\mathsf{c}}\mathsf{T}$  against the combined KEM  $\mathcal{K}' = \mathsf{XtM}[\mathcal{K}_1, \mathcal{K}_2, \mathcal{M}]$ , there exist efficient adversaries  $\mathcal{B}_1, \mathcal{B}_2$ , and  $\mathcal{B}_3$  such that

$$
\mathsf {A d v} _ {\mathtt {X t M} [ \mathcal {K} _ {1}, \mathcal {K} _ {2}, \mathcal {M} ]} ^ {\mathtt {R} ^ {c} \mathtt {T - i n d - a t k}} (\mathcal {A}) \leq 2 \cdot \min  \{\mathsf {A d v} _ {\mathcal {K} _ {1}} ^ {\mathtt {R} ^ {c} \mathtt {T - i n d - a t k}} (\mathcal {B} _ {1}), \mathsf {A d v} _ {\mathcal {K} _ {2}} ^ {\mathtt {R} ^ {c} \mathtt {T - i n d - a t k}} (\mathcal {B} _ {2}) \} + \mathsf {A d v} _ {\mathcal {M}} ^ {\mathtt {R} ^ {c} \mathtt {T - O T - s E U F}} (\mathcal {B} _ {3}).
$$

Moreover, the run times of  $\mathcal{B}_1$ ,  $\mathcal{B}_2$ , and  $\mathcal{B}_3$  are approximately the same as that of  $\mathcal{A}$ , and  $\mathcal{B}_3$  makes at most as many verification queries as  $\mathcal{A}$  makes decapsulation queries.

Proof. Assume there exists an adversary  $\mathcal{A}$  that breaks the  $\mathsf{R}^{\mathsf{c}}\mathsf{T}$ -ind-atk security of  $\mathsf{XtM}[\mathcal{K}_1,\mathcal{K}_2,\mathcal{M}]$ . We show that this yields an adversary that then breaks either the  $\mathsf{R}^{\mathsf{c}}\mathsf{T}$ -ind-atk security of  $\mathcal{K}_1$  or of  $\mathcal{K}_2$ , or the  $\mathsf{R}^{\mathsf{c}}\mathsf{T}$ -OT-sEUF security of  $\mathcal{M}$ . Because of symmetry it suffices to consider the case of  $\mathcal{K}_1$ . The following proof holds analogously for  $\mathcal{K}_2$  being  $\mathsf{R}^{\mathsf{c}}\mathsf{T}$ -ind-atk secure. We also focus on the ind-cca case here; the ind-cpa case follows easily from this.

We prove the theorem by applying the common technique of game hopping, bounding the adversary's advantage introduced with each game hop until the adversary cannot win beyond the guessing probability.

Game 0. This is the original  $\mathsf{R}^{\mathsf{c}}\mathsf{T}$ -ind-atk game against  $\mathsf{XtM}[\mathcal{K}_1,\mathcal{K}_2,\mathcal{M}]$ .

Game 1. We now replace the key  $k_{\mathrm{kem},1}^{*} \| k_{\mathrm{mac},1}^{*}$  of  $\mathcal{K}_1$  returned with the challenge ciphertext part  $c_1^*$  with a uniformly random and independent value  $r_{\mathrm{kem},1}^{*} \| r_{\mathrm{mac},1}^{*}$  from the same keyspace  $K$ . This means that we first create  $(c_1^*, k_{\mathrm{kem},1}^{*} \| k_{\mathrm{mac},1}^{*})$  and then use  $(c_1^*, r_{\mathrm{kem},1}^{*} \| r_{\mathrm{mac},1}^{*})$  immediately from then on. This is done consistently in the challenge value for deriving the challenge key portion and the MAC, as well as in all decapsulation requests involving the ciphertext portion  $c_1^*$ . More precisely, we replace the step "  $k_{\mathrm{kem},1} \| k_{\mathrm{mac},1} \gets {}_{\mathbb{S}} \text{Decaps}_1(sk_1, c_1)$ " in the decapsulation procedure with the step "if  $c_1 = c_1^*$  then  $k_{\mathrm{kem},1} \| k_{\mathrm{mac},1} \gets r_{\mathrm{kem},1}^{*} \| r_{\mathrm{mac},1}^{*}$  else  $k_{\mathrm{kem},1} \| k_{\mathrm{mac},1} \gets \text{Decaps}_1(sk_1, c_1)$ ".

We show that if  $\mathcal{A}$  can efficiently distinguish Game 1 from Game 0, then there exists an adversary  $\mathcal{B}_1$  against the  $\mathsf{R}^{\mathsf{c}}\mathsf{T}$ -ind-atk security of  $\mathcal{K}_1$ . Algorithm  $\mathcal{B}_1$  receives as input a public key  $pk_1$  and a challenge ciphertext  $c_1^*$  of  $\mathcal{K}_1$ , as well as the challenge key  $k_{\mathrm{kem},1}^* \| k_{\mathrm{mac},1}^*$ . This challenge key is either the actual key or random. Algorithm  $\mathcal{B}_1$  simulates the environment for  $\mathcal{A}$  as follows. First,  $\mathcal{B}_1$  generates the key pair  $(pk_2, sk_2)$  for  $\mathcal{K}_2$  and sets  $pk \gets (pk_1, pk_2)$ . Furthermore,  $\mathcal{B}_1$  chooses the second challenge ciphertext portion  $c_2^*$  and key share  $k_{\mathrm{kem},2}^* \| k_{\mathrm{mac},2}^*$  itself. It computes  $k_{\mathrm{kem}}^* \gets k_1^* \oplus k_{\mathrm{kem},2}^*$  and  $k_{\mathrm{mac}}^* \gets (k_{\mathrm{mac},1}^*, k_{\mathrm{mac},2}^*)$  and assembles the challenge ciphertext  $(c_1^*, c_2^*, \tau^*)$  where  $\tau^* \gets \mathsf{MAC}_{k_{\mathrm{mac}}^*}((c_1^*, c_2^*))$ .  $\mathcal{B}_1$  then runs  $\mathcal{A}$  on input  $(pk, (c_1^*, c_2^*, \tau^*), k_{\mathrm{kem}}^*)$ .

If  $\mathcal{A}$  is an active adversary, mounting an ind-cca attack, decapsulation queries for ciphertexts  $c = (c_{1}, c_{2})$  with  $c_{1} \neq c_{1}^{*}$  and some MAC tag  $\tau$  are answered as follows:  $c_{1}$  is decapsulated using  $\mathcal{B}_{1}$ 's decapsulation oracle for  $\mathcal{K}_{1}$ ,  $c_{2}$  is decapsulated using  $sk_{2}$ , and the response  $k_{\mathrm{ke}}$  is then computed as the appropriately truncated XOR of these decapsulation after verifying the MAC tag. If  $c = (c_{1}^{*}, c_{2})$  then  $\mathcal{B}_{1}$  uses  $k_{\mathrm{ke}, 1}^{*} \| k_{\mathrm{mac}, 1}^{*}$  as the decapsulation of  $c_{1}^{*}$ , and then continues as in the previous case. For passive ind-cpa adversaries  $\mathcal{A}$ , algorithm  $\mathcal{B}_{1}$  does not need to provide any simulation of decapsulation queries. At some point, the distinguisher  $\mathcal{A}$  terminates and outputs a guess bit  $b'$ . Adversary  $\mathcal{B}_{1}$  outputs the same bit  $b'$ .

Clearly,  $\mathcal{B}_1$  perfectly simulates the environments for  $\mathcal{A}$  corresponding to Game 0 if the challenge key  $k_{\mathrm{ke},1}^{*} \| k_{\mathrm{mac},1}^{*}$  is the actual key, and perfectly simulates Game 1 if  $k_{\mathrm{ke},1}^{*} \| k_{\mathrm{mac},1}^{*}$  is random. Furthermore,  $\mathcal{B}_1$  is of the same type as  $\mathcal{A}$ . Hence we have

$$
\mathsf {A d v} _ {\mathsf {X t M} [ \mathcal {K} _ {1}, \mathcal {K} _ {2}, \mathcal {M} ]} ^ {G _ {0}} (\mathcal {A}) \leq \mathsf {A d v} _ {\mathsf {X t M} [ \mathcal {K} _ {1}, \mathcal {K} _ {2}, \mathcal {M} ]} ^ {G _ {1}} (\mathcal {A}) + 2 \cdot \mathsf {A d v} _ {\mathcal {K} _ {1}} ^ {\mathsf {P c T - i n d - a t k}} (\mathcal {B} _ {1}),
$$

where the factor 2 is owned to the transition from the prediction-based  $\mathsf{R}^{\mathsf{c}}\mathsf{T}$  -ind-atak attack with a random challenge bit  $b$  to an indistinguishability-based comparison between fixed games here.

Game 2. In a syntactical change we replace the now random value  $r_{\mathrm{kem},1}^{*}$  by  $r_{\mathrm{kem},1}^{*} \oplus k_{\mathrm{kem},2}^{*}$  where  $k_{\mathrm{kem},2}^{*}$  is the encapsulated key in  $\mathcal{K}_2$  in the challenge ciphertext. This is done consistently in the challenge value and MAC, as well as in all decapsulation requests involving the ciphertext portion  $c_1^*$ . We leave  $r_{\mathrm{mac},1}^{*}$  unaltered. Effectively, the modification means that the encapsulated key in the challenge ciphertext is now  $r_{\mathrm{kem},1}^{*} = (r_{\mathrm{kem},1}^{*} \oplus k_{\mathrm{kem},2}^{*}) \oplus k_{\mathrm{kem},2}^{*}$ . Since  $r_{\mathrm{kem},1}^{*}$  and  $k_{\mathrm{kem},2}^{*}$  are independent, the distributions of  $r_{\mathrm{kem},1}^{*}$  and  $r_{\mathrm{kem},1}^{*} \oplus k_{\mathrm{kem},2}^{*}$  are identical, so the adversary's advantage does not change:

$$
\mathsf {A d v} _ {\mathsf {X t M} [ \mathcal {K} _ {1}, \mathcal {K} _ {2}, \mathcal {M} ]} ^ {G _ {1}} (\mathcal {A}) = \mathsf {A d v} _ {\mathsf {X t M} [ \mathcal {K} _ {1}, \mathcal {K} _ {2}, \mathcal {M} ]} ^ {G _ {2}} (\mathcal {A}).
$$

In Game 2 the adversary now receives a random value as the challenge key and the MAC is also computed over a random key part  $r_{\mathsf{mac},1}^*$ , independently of the challenge bit  $b$ . To complete the argument we only need to show that the adversary in an ind-cca attack does not gain any advantage via the decapsulation oracle (in which  $r_{\mathsf{kem},1}^* \oplus k_{\mathsf{kem},2}^*$  from the challenge key is used for inputs of the form  $(c_1^*, *, *)$ ). We next argue that the difference is negligible, though, because in the actual attack this can only happen if the adversary forges a MAC.

Game 3. In this game we change the decapsulation oracle in that we let it immediately reject with output  $\bot$  if it is queried on a ciphertext of the form  $(c_1^*, *, *)$  for the challenge ciphertext  $c_1^*$ .

An adversary is only able to notice the difference between Games 2 and 3 if it queries about a fresh ciphertext  $(c_1^*, c_2, \tau) \neq (c_1^*, c_2^*, \tau^*)$  with  $c_2$  being a  $\mathcal{K}_2$  ciphertext of the adversary's choice, and  $\tau$  being a valid MAC tag. If  $\tau$  is not a valid MAC tag or the adversary queries exactly the challenge ciphertext, then our decapsulation oracle would also return  $\perp$ .

We show that if an adversary  $\mathcal{A}$  distinguishes between the games, we can build an adversary  $\mathcal{B}_3$  against the MAC. Adversary  $\mathcal{B}_3$  runs  $\mathcal{A}$  according to Game 2, choosing all components  $(sk_1, pk_1)$  and  $(sk_2, pk_2)$  and  $c_1^*, c_2^*$  of  $\mathcal{K}_1$  and  $\mathcal{K}_2$  itself. To create the challenge ciphertext, adversary  $\mathcal{B}_3$  makes its one-time MAC request with message  $(c_1^*, c_2^*)$  and receives  $\tau^*$ . It runs  $\mathcal{A}$  on  $(c_1^*, c_2^*, \tau^*)$  and a random string  $k_{\mathrm{kem}}^*$ . For an ind-cca attack, if  $\mathcal{A}$  makes a decapsulation query about  $(c_1, c_2, \tau)$  for  $c_1 \neq c_1^*$ , then  $\mathcal{B}_3$  uses knowledge of its decapsulation keys to compute the answer. For  $c_1 = c_1^*$  adversary  $\mathcal{B}_3$  calls its verification oracle with  $(c_1, c_2, \tau, 2, k_{\mathrm{kem},2})$ , where  $k_{\mathrm{kem},2} \| k_{\mathrm{mac},2} \gets \text{Decaps}_1(sk_2, c_2)$ , and returns  $\perp$  to  $\mathcal{A}$  to continue the simulation.

For the analysis note that Game 2 uses as the challenge key either an independent random string  $r_1^*$  (if  $b = 0$ ) or a random key (if  $b = 1$ ). In both cases, the KEM part of the key is a uniform key independent of bit  $b$  — as is  $\mathcal{B}_3$ 's choice  $k_{\mathrm{kem}}^*$  — and the MAC key part is also independent and uniform. The latter holds in  $\mathcal{B}_3$ 's simulation as well, since the OT-sEUF game chooses a random MAC key. In other words, the simulation is perfect up to the step where, potentially,  $\mathcal{A}$  makes a query for a fresh ciphertext with a valid MAC which would yield a reply different from  $\bot$ . But then  $\mathcal{B}_3$  would find a forgery against the MAC in one of its multiple verification attempts. Since  $\mathcal{B}_3$  is of the same type  $\mathsf{R}^{\mathsf{c}}\mathsf{T}$  as  $\mathcal{A}$ , it holds that

$$
\operatorname {A d v} _ {\mathsf {X t M} [ \mathcal {K} _ {1}, \mathcal {K} _ {2}, \mathcal {M} ]} ^ {G _ {2}} (\mathcal {A}) \leq \operatorname {A d v} _ {\mathsf {X t M} [ \mathcal {K} _ {1}, \mathcal {K} _ {2}, \mathcal {M} ]} ^ {G _ {3}} (\mathcal {A}) + \operatorname {A d v} _ {\mathcal {M}} ^ {\mathsf {R} ^ {\mathrm {c}} \mathsf {T} - \mathsf {O T} - \mathsf {s E U F}} (\mathcal {B} _ {3}).
$$

The claim now follows, noting that in the final game the secret bit  $b$  is perfectly hidden from  $\mathcal{A}$ . The challenge key is an independent string in either case  $b = 0$  or  $b = 1$ , and the decapsulation queries are now also independent of the bit  $b$ , since the change in the oracle's answers only depends on the public value  $c_1^*$ . Hence,  $\mathcal{A}$ 's output is independent of the secret bit, and thus  $\mathsf{Adv}_{\mathsf{XtM}[\mathcal{K}_1,\mathcal{K}_2,\mathcal{M}]}^{G_3}(\mathcal{A}) \leq 0$ .

Instantiating the MAC. We use a strong form of combiner for MACs where the adversary can choose one of the two MAC keys. It is easy to build secure MAC combiners of this type by concatenating two

MACs, each computed under one of the keys. For specific constructions various improvements may apply. For instance, for deterministic MACs in which verification is performed via re-computation, one may aggregate the two MACs via exclusive-or [KL08] to reduce the communication overhead.

MACs satisfying the  $\mathsf{Q}^{\mathsf{c}}\mathsf{Q}\text{-OT - sEUF}$  notion can be constructed based on the Carter-Wegman paradigm using universal hash functions [WC81], without relying on cryptographic assumptions. Our construction of course uses that the input, consisting of the ciphertexts holding the keys, is larger than the keys, such that we need to extend the domain of the universal hash function.

For a pairwise-independent hash function with bound  $\epsilon$ , it is clear that an adversary cannot win with a single verification query after seeing one MAC, except with probability at most  $\epsilon$ . Since verification is deterministic and consists of re-computing the tag, it follows that the adversary cannot win with probability more than  $q\epsilon$  with  $q$  verification queries [BGM04].

The Carter-Wegman paradigm allows for another potential improvement. Suppose one uses hashing of the form  $am + b$  over some finite field  $\mathbf{F}$  with addition + and multiplication  $\cdot$ , where  $m$  is the message and  $k_{\mathrm{mac}} = (a, b)$  is the MAC key. Then, instead of computing one MAC for each key part  $k_{\mathrm{mac},1}$  and  $k_{\mathrm{mac},2}$ , one can compute a single MAC over the key  $k_{\mathrm{mac}} = k_{\mathrm{mac},1} + k_{\mathrm{mac},2} = (a_1 + a_2, b_1 + b_2)$ . This combiner provides strong unforgeability as required above, since for known keys  $k_{\mathrm{mac},2} = (a_2, b_2)$  and  $k_{\mathrm{mac},2}' = (a_2', b_2')$  one can transform a MAC for message  $m$  under unknown key  $k_{\mathrm{mac},1} + k_{\mathrm{mac},2}$  into one for  $k_{\mathrm{mac},1} + k_{\mathrm{mac},2}'$ , simply by adding  $(a_2' - a_2) \cdot m + (b_2' - b_2)$  to the tag. By symmetry this holds analogously for known keys  $k_{\mathrm{mac},1}$  and  $k_{\mathrm{mac},1}'$ .

Alternatively to Carter-Wegman MACs, one could use HMAC for instantiating the MAC directly, or rely on the HKDF paradigm of using HMAC as an extractor. Namely, one applies the extraction step of HKDF, HKDF.Ext, with the ciphertexts acting as the salt and the MAC key as the keying material. This approach is based on the idea that HMAC is a good extractor. We discuss such issues in more detail later, when looking at the TLS-like combiner.

# 3.1.4 Resistance against full quantum attacks.

We have shown that the combiner  $\mathsf{XtM}[\mathcal{K}_1,\mathcal{K}_2,\mathcal{M}]$  inherits security of the underlying KEMs if the MAC is secure, for classical queries to the decapsulation oracle (which is the setting we also consider for key exchange). We outline here that the result can be easily extended to fully quantum adversaries with superposition queries to the decapsulation oracle. This only assumes that one of the individual KEMs achieves this level of security. Interestingly, the MAC  $\mathcal{M}$  only needs to be  $Q^c Q$ -OT-sEUF secure for a single classical verification query. The reason is that the MAC in the challenge is still computed classically, and in the security reduction we will measure a potential forgery in a decapsulation superposition query and output this classical MAC.

The approach for showing security is very similar to the proof in the post-quantum case. The only difference lies in the final game hop, where we cannot simply read off a potential MAC forgery from a decapsulation query of the form  $(c_1^*, *, *)$  for the value  $c_1^*$  in the challenge, because the query is in superposition. But we can adapt the "measure-and-modify" technique of Boneh et al.  $\mathrm{[BDF^{+}11]}$  for proving the quantum-resistance of Bellare-Rogaway style encryptions. In our case, if the amplitudes of entries  $(c_1^*, c_2, \tau)$  with a valid MAC and fresh  $(c_2, \tau) \neq (c_2^*, \tau^*)$  in the quantum decapsulation queries would be non-negligible, then we could measure for a randomly chosen query among the polynomial many decapsulation queries to get a (classical) MAC forgery with non-negligible probability. This would contradict the  $\mathsf{Q}^{\mathsf{c}}\mathsf{Q}\text{-OT - sEUF}$  security of  $\mathcal{M}$ . If, on the other hand, the query probability of such forgeries is negligible, then we can change the function Decaps $^{\perp}$  into Decaps $^{\perp\perp}$  which now also outputs  $\perp$  for any query of the form  $(c_1^*, *, *)$ . Following the line of reasoning as in  $\mathrm{[BDF^{+}11]}$ , based on the results of Bennett et al. [BBBV97], this cannot change the adversary's output behavior significantly. Again, since we can instantiate the MAC for classical queries information-theoretically, we get a secure KEM combiner in the

fully quantum case, without requiring an extra assumption beyond full quantum resistance of one of the KEMs.

# 3.2 dualPRF: Dual-PRF Combiner

Our second combiner is based on dual PRFs [BCK96, Bel06, BL15]. The definitions of (dual) PRF security can be found in Appendix B.2. Informally, a dual PRF  $\mathsf{dPRF}(k,x)$  is a PRF when either the key material  $k$  is random (i.e.,  $\mathsf{dPRF}(k,\cdot)$  is a PRF), or alternatively when the input  $x$  is random (i.e.,  $\mathsf{dPRF}(\cdot,x)$  is a PRF). HMAC has been shown to be a secure MAC under the assumption it is a dual PRF, and Bellare and Lysyanskaya [BL15] have given a generic validation of the dual PRF assumption for HMAC and therefore HKDF.

To construct a hybrid KEM from a dual PRF, the naive approach of directly using a dual PRF to compute the session key of the combined KEM as  $\mathsf{dPRF}(k_1,k_2)$  is not sufficient. If, say,  $\mathcal{K}_1$  is secure and  $\mathcal{K}_2$  is completely broken, then an adversary might be able to transform the challenge ciphertext  $(c_{1}^{*},c_{2}^{*})$  into  $(c_1^*,c_2)$ , where  $c_{2}\neq c_{2}^{*}$  but encapsulates the same key  $k_{2}$  as  $c_{2}^{*}$ . With a single decapsulation query the adversary would be able to recover the key  $\mathsf{dPRF}(k_1,k_2)$  and distinguish it from random. Our approach, shown in Figure 8, is to apply another pseudorandom function with the output of the dual PRF as the PRF key and the ciphertexts as the input label:  $\mathsf{PRF}(\mathsf{dPRF}(k_1,k_2),(c_1,c_2))$ .

Our dualPRF combiner is inspired by the key derivation in TLS 1.3 [Res18] and models Whyte et al.'s proposal for supporting hybrid key exchange in TLS 1.3 [WFZGM17]. In TLS 1.3, HKDF's extract function is applied to the raw ECDH shared secret; the result is then fed through HKDF's expand function with the (hashed) transcript as (part of) the label. In Whyte et al.'s hybrid proposal, the session keys from multiple KEMs are concatenated as a single shared secret input to HKDF extract. The dualPRF combiner models this by taking dPRF as HKDF extract and PRF as HKDF expand.

# 3.2.1 Security of the dual-PRF combiner.

We can now show that the dual-PRF combiner is a robust KEM combiner, in the sense that the resulting KEM has the security of the strongest of the two input KEMs (assuming the PRF and dual PRF are also sufficiently secure). In particular, we show that dualPRF $\left[\mathcal{K}_1,\mathcal{K}_2,d\mathrm{PRF},\mathrm{PRF}\right]$  is IND-CCA secure in the post-quantum setting  $(Q^{\mathrm{c}}Q)$  if dPRF is a post-quantum secure dual PRF, PRF is a post-quantum secure PRF, and at least one of the two KEMs is post-quantum IND-CCA secure.

Theorem 2 (Dual-PRF is robust). Let  $\mathcal{K}_1$  be an  $X^{\mathrm{c}}Z$ -ind-atk secure KEM,  $\mathcal{K}_2$  be a  $U^{\mathrm{c}}W$ -ind-atk secure KEM, and  $\mathsf{R}^{\mathrm{c}}\mathsf{T} = \max \{X^{\mathrm{c}}Z, U^{\mathrm{c}}W\}$ . Moreover, let dPRF:  $K_1 \times K_2 \to K'$  be a  $\mathsf{R}^{\mathrm{c}}\mathsf{T}$  secure dual PRF, and PRF:  $K' \times \{0,1\}^* \to K_{\mathrm{dualPRF}}$  be an  $\mathsf{R}^{\mathrm{c}}\mathsf{T}$  secure PRF. Then dualPRF[ $\mathcal{K}_1, \mathcal{K}_2$ , dPRF, PRF] as defined in Figure 8 is  $\mathsf{R}^{\mathrm{c}}\mathsf{T}$ -ind-atk secure.

More precisely, for any ind-atak adversary  $\mathcal{A}$  of type  $\mathsf{R}^{\mathsf{c}}\mathsf{T}$  against the combiner dualPRF  $[\mathcal{K}_1,\mathcal{K}_2,\mathsf{dPRF},\mathsf{PRF}]$ , we derive efficient adversaries  $\mathcal{B}_1$ ,  $\mathcal{B}_2$ ,  $\mathcal{B}_3$ , and  $\mathcal{B}_4$  such that

$$
\begin{array}{l} \operatorname {A d v} _ {\text {d u a l P R F} \left[ \mathcal {K} _ {1}, \mathcal {K} _ {2}, \mathrm {d P R F}, \operatorname {P R F} \right]} ^ {\mathrm {R} ^ {c} \mathrm {T} - \text {i n d - a t k}} (\mathcal {A}) \leq 2 \cdot \left(\min  \left\{\operatorname {A d v} _ {\mathcal {K} _ {1}} ^ {\mathrm {R} ^ {c} \mathrm {T} - \text {i n d - a t k}} \left(\mathcal {B} _ {1}\right), \operatorname {A d v} _ {\mathcal {K} _ {2}} ^ {\mathrm {R} ^ {c} \mathrm {T} - \text {i n d - a t k}} \left(\mathcal {B} _ {2}\right) \right\} \right. \\ \left. + \operatorname {A d v} _ {\mathrm {d P R F}} ^ {\mathrm {R} ^ {c} \mathrm {T} - \mathrm {d p r f} - \sec} (\mathcal {B} _ {3}) + \operatorname {A d v} _ {\mathrm {P R F}} ^ {\mathrm {R} ^ {c} \mathrm {T} - \mathrm {p r f} - \sec} (\mathcal {B} _ {4})\right). \\ \end{array}
$$

The theorem relies on two-stage security notions for PRFs and dual PRFs, which are the natural adaptation of PRF and dual-PRF security: a two-stage  $X^y Z$  adversary for PRF is classical or quantum (X) while it has access to the PRF oracle (which it accesses classically or in superposition depending on  $y$ ). After this, in the second stage, it runs classically or quantumly (Z) without oracle access, before outputting a guess as to whether its oracle was real or random. We give the formal definitions of two-stage security notions for PRFs and dual PRFs in the supplementary material in Section B.

```txt
EncapsdualPRF  $(pk_{1},pk_{2})$  ..   
1  $(c_{1},k_{1})\leftarrow Encaps_{1}(pk_{1})$    
2  $(c_{2},k_{2})\leftarrow Encaps_{2}(pk_{2})$    
3  $c\gets (c_1,c_2)$    
4  $k_{d}\gets \mathsf{dPRF}(k_{1},k_{2})$    
5  $k\gets \mathsf{PRF}(k_d,c)$    
6 return  $(c,k)$    
DecapsdualPRF  $(sk_{1},sk_{2},c_{1},c_{2})$  ..   
1  $k_1^{\prime}\gets Decaps_1(sk_1,c_1)$    
2  $k_2^{\prime}\gets Decaps_2(sk_2,c_2)$    
3  $k_d^\prime \leftarrow \mathsf{dPRF}(k_1^\prime ,k_2^\prime)$    
4 return PRF  $(k_d^\prime ,(c_1,c_2))$
```

![](images/02ba1c3d79d20d3949cd066e728b5a925250968357aa3140cb4d44f4fe0b66be.jpg)  
Figure 8: KEM constructed by the dual PRF combiner dualPRF  $\left[\mathcal{K}_1,\mathcal{K}_2,\mathrm{dPRF},\mathrm{PRF}\right]$  
Figure 9: Excerpt from altered TLS 1.3 key schedule as proposed in [WFZGM17] to incorporate an additional secret  $k_{2}$ , effectively enabling a hybrid mode.

Proof. As before, we prove the theorem by considering a sequence of game hops. We focus on the case that  $\mathcal{K}_1$  is secure, and mention the necessary modification in the proof for  $\mathcal{K}_2$  being secure as we progress through the games.

Game 0. The original  $\mathsf{R}^{\mathsf{c}}\mathsf{T}$  -ind-atak game for dualPRF[K, K, dPRF, PRF].

Game 1. We replace the value  $k_1^*$  computed in the challenge ciphertext by a uniformly random value  $r_1^*$  of equal length and compute the final key in the challenge value as  $\mathsf{PRF}(\mathsf{dPRF}(r_1^*,k_2^*),(c_1^*,c_2^*))$ ; note that for  $b = 1$  this value is eventually replaced with a random value. Decapsulation requests  $(c_{1},c_{2})$  are also answered by using  $r_1^*$  instead of  $k_{1}^{*}$  in case  $c_{1}^{*} = c_{1}$ . That is, instead of computing  $k_{1}\gets \mathsf{Decaps}_{1}(sk_{1},c_{1})$  we compute "if  $c_{1} = c_{1}^{*}$  then  $k_{1}\gets r_{1}^{*}$  else  $k_{1}\gets \mathsf{Decaps}_{1}(sk_{1},c_{1})$ ".

An adversary distinguishing Game 0 from Game 1 would immediately yield an efficient adversary  $\mathcal{B}_1$  against the indistinguishability of  $\mathcal{K}_1$ . Adversary  $\mathcal{B}_1$  receives as input  $pk_1$  and a challenge  $(c_1^*, k_1^*)$ , and simulates the environment for  $\mathcal{A}$  as follows: First,  $\mathcal{B}_1$  generates the key pair  $(pk_2, sk_2)$  for  $\mathcal{K}_2$  and sets  $pk \gets (pk_1, pk_2)$ . Furthermore,  $\mathcal{B}_1$  generates the second challenge ciphertext portion  $c_2^*$  and key share  $k_2^*$  itself. It assembles the challenge ciphertext as  $(c_1^*, c_2^*)$  and computes  $k^* = \mathsf{PRF}(\mathsf{dPRF}(k_1^*, k_2^*), (c_1^*, c_2^*))$ . Adversary  $\mathcal{B}_1$  then runs  $\mathcal{A}$  on input  $(pk, (c_1^*, c_2^*), k^*)$ .

If  $\mathcal{A}$  is an active adversary in the ind-cca case, decapsulation queries for ciphertexts  $c = (c_{1}, c_{2})$  with  $c_{1} \neq c_{1}^{*}$  are answered by relaying  $c_{1}$  to the corresponding decapsulation oracle for  $\mathcal{K}_{1}$  and decapsulating  $c_{2}$  with the help of  $sk_{2}$ . The final response is computed according to the protocol description. If  $c = (c_{1}^{*}, c_{2})$  then  $\mathcal{B}_{1}$  simply substitutes the evaluation and response of  $\mathcal{K}_{1}$ 's decapsulation oracle with  $k_{1}^{*}$  and computes

the answer accordingly. For passive adversaries  $\mathcal{A}$  in an ind-cpa attack, algorithm  $\mathcal{B}_1$  does not need to provide any simulation of decapsulation queries. At some point, the distinguisher  $\mathcal{A}$  terminates and outputs a guess bit  $b'$ . Adversary  $\mathcal{B}_1$  outputs the same bit  $b'$ .

For the analysis note that the difference between the two games lies exactly in the distinction between the actual key  $k_1^*$  and a random value. Hence, we have

$$
\mathsf {A d v} _ {\mathrm {d u a l P R F} [ \mathcal {K} _ {1}, \mathcal {K} _ {2}, \mathrm {d P R F}, \mathrm {P R F} ]} ^ {G _ {0}} (\mathcal {A}) \leq \mathsf {A d v} _ {\mathrm {d u a l P R F} [ \mathcal {K} _ {1}, \mathcal {K} _ {2}, \mathrm {d P R F}, \mathrm {P R F} ]} ^ {G _ {1}} + 2 \cdot \mathsf {A d v} _ {\mathcal {K} _ {1}} ^ {\mathsf {X c Z - i n d - a t k}} (\mathcal {B} _ {1}).
$$

For  $\mathcal{K}_2$  being secure the proof applies analogously, yielding an adversary  $\mathcal{B}_2$ .

Game 2. Next, we replace the value  $\mathsf{dPRF}(r_1^*, k_2^*)$  by a uniformly random value  $r^*$  in the computation of the challenge ciphertext. We make the following additional modification to the current decapsulation procedure: We use  $r^*$  in decapsulation requests (instead of  $\mathsf{dPRF}(r_1^*, k_2^*)$ ) for any request of the form  $(c_1^*, c_2)$  for which  $\mathsf{Decaps}_2(sk_2, c_2) = k_2^*$ . (Note that we still use  $r_1^*$  and  $\mathsf{dPRF}(r_1^*, k_2)$  for queries of the form  $c_1 = c_1^*$  but  $k_2 = \mathsf{Decaps}_2(sk_2, c_2) \neq k_2^*$ .)

Distinguishing Game 1 from Game 2 would immediately yield an efficient adversary  $\mathcal{B}_3$  against the PRF-security of dPRF.

Algorithm  $\mathcal{B}_3$  creates keys  $(pk_1, sk_1)$ ,  $(pk_2, sk_2)$ , as well as  $c_1^*, c_2^*$  (with encapsulated keys  $k_1^*, k_2^*$ ). It then queries its PRF oracle about  $k_2^*$  to receive a value  $r^*$ . It starts a simulation of  $\mathcal{A}$  on input  $(pk, (c_1^*, c_2^*), \mathsf{PRF}(r^*, (c_1^*, c_2^*))$ . Each decapsulation query for  $(c_1, c_2)$  with  $c_1 \neq c_1^*$  is answered with the help of  $sk_1, sk_2$ . Each query with  $c_1 = c_1^*$  is answered by decapsulating  $k_2$  from  $c_2$  with  $sk_2$ . If now  $k_2 = k_2^*$  then we use  $r^*$  to compute the final answer, else we query the pseudorandom function oracle about  $k_2$  and use the reply to complete the computation. Note that this is admissible since  $k_2$  is different from the input  $k_2^*$  in  $\mathcal{B}_3$ 's first query. Output the final answer of adversary  $\mathcal{A}$ .

If  $\mathcal{B}_3$  receives a pseudorandom value  $r^*$  then we perfectly simulate Game 1. If, on the other hand,  $r^*$  is random, then we perfectly simulate Game 2. Thus we have:

$$
\operatorname {A d v} _ {\text {d u a l P R F} \left[ \mathcal {K} _ {1}, \mathcal {K} _ {2}, \text {d P R F}, \text {P R F} \right]} ^ {G _ {1}} (\mathcal {A}) \leq \operatorname {A d v} _ {\text {d u a l P R F} \left[ \mathcal {K} _ {1}, \mathcal {K} _ {2}, \text {d P R F}, \text {P R F} \right]} ^ {G _ {2}} (\mathcal {A}) + 2 \cdot \operatorname {A d v} _ {\text {d P R F}} ^ {\text {R c T - d p r f - s e c}} (\mathcal {B} _ {3}).
$$

For  $\kappa_{2}$  being secure the same line of reasoning applies, because dPRF is a dual PRF, such that dPRF  $(\cdot ,r_2^*)$  is also pseudorandom.

Game 3. Finally, we replace the value  $\mathsf{PRF}(r^*, (c_1^*, c_2^*))$  by a uniformly random value  $R^*$  in the computation of the challenge ciphertext. The decapsulation procedure remains unchanged.

We show security by a reduction to the security of the PRF. Algorithm  $\mathcal{B}_4$  again creates keys  $(pk_1, sk_1)$ ,  $(pk_2, sk_2)$  and the challenge ciphertext  $(c_1^*, c_2^*)$ . It queries the PRF oracle about  $(c_1^*, c_2^*)$  to obtain a value  $R^*$  and runs  $\mathcal{A}$  on  $(pk, (c_1^*, c_2^*), R^*)$ . Each decapsulation query  $(c_1, c_2)$  is answered as follows: If  $c_1 \neq c_1^*$  we answer with the help of the decapsulation keys  $sk_1, sk_2$ , computing the same reply as the original decapsulation oracle. In case  $c_1 = c_1^*$  (and consequently  $c_2 \neq c_2^*$ ) and where  $k_2 = k_2^*$  we call the external oracle about  $(c_1^*, c_2)$  to derive the answer. For  $c_1 = c_1^*$  but  $k_2 \neq k_2^*$  we use  $\mathrm{dPRF}(r_1^*, k_2)$  to compute the answer.

We again have that if  $\mathcal{B}_4$  receives a pseudorandom value  $R^*$  then we perfectly simulate Game 2. If  $R^*$  is random, then we perfectly simulate Game 3. Hence,

$$
\operatorname {A d v} _ {\text {d u a l P R F} \left[ \mathcal {K} _ {1}, \mathcal {K} _ {2}, \text {d P R F , P R F} \right]} ^ {G _ {2}} (\mathcal {A}) \leq \operatorname {A d v} _ {\text {d u a l P R F} \left[ \mathcal {K} _ {1}, \mathcal {K} _ {2}, \text {d P R F , P R F} \right]} ^ {G _ {3}} (\mathcal {A}) + 2 \cdot \operatorname {A d v} _ {\text {P R F}} ^ {\text {R c T - p r f - s e c}} (\mathcal {B} _ {4}).
$$

The analogous applies when  $\kappa_{2}$  is secure.

In the final game neither the challenge ciphertext nor the decapsulation oracle carries any information about the secret challenge bit  $b$ . That is, the oracle does not depend on  $R^*$  in case  $b = 0$ , so this case is indistinguishable from the  $b = 1$  case. We thus arrive at the final bound:  $\mathsf{Adv}_{\mathtt{dualPRF}[\mathcal{K}_1,\mathcal{K}_2,\mathtt{dPRF},\mathtt{PRF}]}^{G_3}(\mathcal{A}) = 0$ . This concludes the proof that dualPRF  $[\mathcal{K}_1,\mathcal{K}_2,\mathtt{dPRF},\mathtt{PRF}]$  is a hybrid KEM with  $\mathsf{R}^{\mathsf{c}}\mathsf{T}$ -ind-atk security.

# 3.3 N: Nested Dual-PRF Combiner

We augment the dualPRF combiner in the previous section by an extra preprocessing step for the key  $k_{1}$ :  $k_{e} \gets \mathsf{Ext}(0, k_{1})$ , where  $\mathsf{Ext}$  is another PRF. This is the nested dual-PRF combiner  $\mathsf{N}$  shown in Figure 10. Our nested dual-PRF combiner  $\mathsf{N}$  models Schanck and Stebila's proposal for hybrid key exchange in TLS 1.3 [SS17]. In their proposal, as depicted in Figure 11, one stage of the TLS 1.3 key schedule is applied for each of the constituent KEMs in the hybrid KEM construction: each stage in the key schedule applies the HKDF extract function with one input being the output from the previous stage of the key schedule and the other input being the shared secret from this stage's KEM. Finally, HKDF expand incorporates the (hash of the) transcript, including all ciphertexts. Modeling the extraction function  $\mathsf{Ext}$  as a PRF, our nested combiner  $\mathsf{N}$  captures this scenario.

EncapsN  $(pk_{1},pk_{2})$  ..

1  $(c_{1},k_{1})\gets Encaps_{1}(pk_{1})$  
2  $(c_{2},k_{2})\gets Encaps_{2}(pk_{2})$  
3  $c = (c_{1},c_{2})$  
4  $k_{e} = \mathsf{Ext}(0,k_{1})$  
5  $k_{d} = \mathrm{dPRF}(k_{e},k_{2})$  
6  $k = \mathsf{PRF}(k_d,c)$  
7 return  $(c,k)$

DecapsN  $(sk_{1},sk_{2},c_{1},c_{2})$

1  $k_1^{\prime}\gets \mathsf{Decaps}_1(sk_1,c_1)$  
2  $k_2^{\prime}\gets \mathsf{Decaps}_2(sk_2,c_2)$  
3  $k_{e}^{\prime} = \mathsf{Ext}(0,k_{1})$  
4  $k_{d}^{\prime} = \mathrm{dPRF}(k_{e}^{\prime},k_{2})$  
5 return  $\mathsf{PRF}(k_d', (c_1, c_2))$

![](images/e40ffa39650308ed4749333b3eebe4175685b346589010ffaddc2e91f9cedf0e.jpg)  
Figure 11: Excerpt from altered TLS 1.3 key schedule as proposed in [SS17] to incorporate an additional secret  $k_{2}$ , effectively enabling a hybrid mode.  
Figure 10: KEM constructed by the nested dual-PRF combiner  $\mathsf{N}[\mathcal{K}_1,\mathcal{K}_2,\mathsf{dPRF},\mathsf{PRF},\mathsf{Ext}]$ .

# 3.3.1 Security of the nested dual-PRF combiner.

We can show that the nested dual-PRF combiner  $\mathsf{N}$  is a robust KEM combiner, in the sense that the resulting KEM has the security of the strongest of the two input KEMs (assuming the PRFs are sufficiently secure). Informally, the theorem shows that  $\mathsf{N}[\mathcal{K}_1,\mathcal{K}_2,\mathsf{dPRF},\mathsf{PRF},\mathsf{Ext}]$  is IND-CCA secure in the post-quantum setting if dPRF is a post-quantum secure dual PRF, PRF and Ext are post-quantum secure PRFs, and at

least one of the two KEMs is post-quantum IND-CCA secure.

Theorem 3 (Nested dual-PRF is robust). Let  $\mathcal{K}_1$  be an  $\mathsf{X}^{\mathsf{c}}\mathsf{Z}$ -ind-atk secure KEM,  $\mathcal{K}_2$  be a  $\mathsf{U}^{\mathsf{c}}\mathsf{W}$ -ind-atk secure KEM, dPRF:  $K' \times K_2 \to K''$  be a  $\mathsf{R}^{\mathsf{c}}\mathsf{T} = \max \{\mathsf{X}^{\mathsf{c}}\mathsf{Z}, \mathsf{U}^{\mathsf{c}}\mathsf{W}\}$  secure dual PRF, PRF:  $K'' \times \{0,1\}^{*} \to K_{\mathsf{N}}$  be an  $\mathsf{R}^{\mathsf{c}}\mathsf{T}$  secure PRF, and  $\mathsf{Ext} : \{0,1\}^{*} \times K_1 \to K'$  be an  $\mathsf{R}^{\mathsf{c}}\mathsf{T}$  secure PRF. Then the combiner  $\mathsf{N}[\mathcal{K}_1, \mathcal{K}_2, \mathsf{dPRF}, \mathsf{PRF}, \mathsf{Ext}]$  as defined in Figure 8 is  $\mathsf{R}^{\mathsf{c}}\mathsf{T}$ -ind-atk secure.

More precisely, for any ind-atk adversary  $\mathcal{A}$  of type  $\mathsf{R}^{\mathsf{c}}\mathsf{T}$  against the combined KEM N[K1,K2,dPRF,PRF,Ext], we derive efficient adversaries  $\mathcal{B}_1,\mathcal{B}_2,\mathcal{B}_3,\mathcal{B}_4$  , and  $\mathcal{B}_5$  such that

$$
\begin{array}{l} \operatorname {A d v} _ {\mathsf {N} \left[ \mathcal {K} _ {1}, \mathcal {K} _ {2}, \mathrm {d P R F}, \mathsf {P R F}, \text {E x t} \right]} ^ {\mathsf {R} ^ {c} \mathsf {T} - \text {i n d - a t k}} (\mathcal {A}) \leq 2 \cdot \left(\min  \left\{\operatorname {A d v} _ {\mathcal {K} _ {1}} ^ {\mathsf {R} ^ {c} \mathsf {T} - \text {i n d - a t k}} (\mathcal {B} _ {1}), \operatorname {A d v} _ {\mathcal {K} _ {2}} ^ {\mathsf {R} ^ {c} \mathsf {T} - \text {i n d - a t k}} (\mathcal {B} _ {2}) \right\} \right. \\ + \operatorname {A d v} _ {\text {d P R F}} ^ {\mathrm {R} ^ {c} \mathrm {T} - \text {d p r f} - \sec} (\mathcal {B} _ {3}) + \operatorname {A d v} _ {\text {P R F}} ^ {\mathrm {R} ^ {c} \mathrm {T} - \text {p r f} - \sec} (\mathcal {B} _ {4}) + \operatorname {A d v} _ {\text {E x t}} ^ {\mathrm {R} ^ {c} \mathrm {T} - \text {p r f} - \sec} (\mathcal {B} _ {5})) \\ \end{array}
$$

The proof follows easily from the proof of the dualPRF combiner. Only here we make one more intermediate step in which we use the pseudorandomness of  $\operatorname{Ext}$  to argue that the output of  $\operatorname{Ext}(0, k_1)$  is pseudorandom.

# 4 Authenticated Key Exchange from Hybrid KEMs

We now turn towards the question of how to achieve hybrid authenticated key exchange from hybrid KEMs. There exists a vast body of literature on compilers for authenticated key exchange [BCK98, KY07, BCNP08, JKSS12,  $\mathrm{LSY^{+}14}$ , dSGSW17]. In the following we consider secure AKE protocols from key encapsulation mechanisms combined with SigMA-style authentication [Kra03]. As for KEMs, we consider a two-stage adversary and adjust the commonly used model for authenticated key exchange by Bellare and Rogaway [BR94] to this setting.

# 4.1 Security Model

We begin by establishing the security definition for authenticated key exchange against active attackers, starting from the model of Bellare and Rogaway [BR94].

# 4.1.1 Parties and sessions.

Let  $\mathsf{KE}$  be a key exchange protocol. We denote the set of all participants in the protocol by  $\mathcal{U}$ . Each participant  $U\in \mathcal{U}$  is associated with a long-term key pair  $(pk_U,sk_U)$ , created in advance; we assume every participant receives an authentic copy of every other party's public key through some trusted out-of-band mechanism. In a single run of the protocol (referred to as a session),  $U$  may act as either initiator or responder. Any participant  $U$  may execute multiple sessions in parallel or sequentially.

We denote by  $\pi_{U,V}^{j}$  the  $j$ th session of user  $U \in \mathcal{U}$  (called the session owner) with intended communication partner  $V$ . Associated to each session are the following per-session variables; we often write  $\pi_{U,V}^{j}$ . var to refer to the variable var of session  $\pi_{U,V}^{j}$ .

- role  $\in$  {initiator, responder} is the role of the session owner in this session.  
-  $\mathsf{st}_{\mathrm{exec}} \in \{\text{running, accepted, rejected}\}$  reflects the current status of execution. The initial value at session creation is running.  
-  $\operatorname{sid} \in  {\left\{  0,1\right\}  }^{ * } \cup  \{ \bot \}$  denotes the session identifier. The initial value is  $\bot$  .  
-  $\mathsf{st}_{\mathsf{key}} \in \{\mathsf{fresh}, \mathsf{revealed}\}$  indicates the status of the session key  $\mathsf{K}$ . The initial value is fresh.  
-  $\mathsf{K} \in \mathcal{D} \cup \{\bot\}$  denotes the established session key. The initial value is  $\bot$ .  
- tested  $\in$  {true,false} marks whether the session key  $K$  has been tested or not. The initial value is false.

To identify related sessions which might compute the same session key, we rely on the notion of partnering using session identifiers. Two sessions  $\pi_{S,T}^{i}$  and  $\pi_{U,V}^{j}$  are said to be partnered if  $\pi_{S,T}^{i}.\mathsf{sid} = \pi_{U,V}^{j}.\mathsf{sid} \neq \bot$ . We assume that if the adversary has not interfered, sessions in a protocol run between two honest participants are partnered.

# 4.1.2 Adversary model.

The adversary interacts with honest parties running AKE protocol instances via oracle queries, which ultimately allow the adversary to fully control all network communications (injecting messages and scheduling if and when message delivery occurs) and compromise certain secret values; the goal of the adversary is to distinguish the session key of an uncompromised session of its choice from random.

We model the adversary as a two-stage potentially quantum adversary with varying levels of quantum capabilities. As in Section 3, we only consider adversaries that interact with parties using classical oracle queries, omitting  $\mathbf{Q}^{\mathfrak{q}}\mathbf{Q}$  adversaries.

The following queries model the adversary's control over normal operations by honest parties:

NewSession(U,V,role): Creates a new session  $\pi_{U,V}^{j}$  for  $U$  (with  $j$  being the next unused counter value for sessions between  $U$  and intended communication partner  $V\in \mathcal{U}\cup \{\star \}$ ) and sets  $\pi_{U,V}^{j}$ .role  $\leftarrow$  role.

Send  $(\pi_{U,V}^{j},m)$ : Sends the message  $m$  to the session  $\pi_{U,V}^{j}$ . If no session  $\pi_{U,V}^{j}$  exists or does not have  $\pi_{U,V}^{j}.st_{exec} = running$ , return  $\bot$ . Otherwise, the party  $U$  executes the next step of the key agreement protocol based on its local state, updates the execution status  $\pi_{U,V}^{j}.st_{exec}$ , and returns any outgoing messages. If  $st_{exec}$  changes to accepted and the intended partner  $V$  has previously been corrupted, we mark the session key as revealed:  $\pi_{U,V}^{j}.st_{key} \gets$  revealed.

The next queries model the adversary's ability to compromise secret values:

Reveal  $(\pi_{U,V}^{j})$ : If  $\pi_{U,V}^{j}.st_{\text{exec}} = \text{accepted}$ , Reveal  $(\pi_{U,V}^{j})$  returns the session key  $\pi_{U,V}^{j}.\mathsf{K}$  and marks the session key as revealed:  $\pi_{U,V}^{j}.st_{key} \gets \text{revealed}$ . Otherwise, it returns  $\perp$ .

Corrupt  $(U)$ : Returns the long-term secret key  $sk_U$  of  $U$ . Set  $\pi_{V,W}^{j}\mathsf{st}_{\mathrm{key}}\gets$  revealed in all sessions where  $V = U$  or  $W = U$ . (If the security definition is meant to capture forward secrecy, this last operation is omitted.)

The final query is used to define the indistinguishability property of session keys:

Test  $(\pi_{U,V}^{j})$ : At the start of the experiment, a test bit  $b_{\mathrm{test}}$  is chosen uniformly and random and fixed through the experiment. If  $\pi_{U,V}^{j}. \mathsf{st}_{\mathrm{exec}} \neq \mathrm{accepted}$ , the query returns  $\bot$ . Otherwise, it sets  $\pi_{U,V}^{j}$ . tested  $\leftarrow$  true and proceeds as follows. If  $b_{\mathrm{test}} = 0$ , a key  $\mathsf{K}^* \gets \mathbb{S} \mathcal{D}$  is sampled uniformly at random from the session key distribution  $\mathcal{D}$ . If  $b_{\mathrm{test}} = 1$ ,  $\mathsf{K}^*$  is set to the real session key  $\pi_{U,V}^{j} \cdot \mathsf{K}$ . Return  $\mathsf{K}^*$ . The Test query may be asked only once.

# 4.2 Security Definitions

We provide the specific security experiment and definition for AKE security, following the approach of Brzuska et al. [BFWW11, Brz13] and divide Bellare-Rogaway-style AKE security into the sub-notions of BR-Match security and BR key secrecy.

Definition 1 (Two-Stage BR-Match Security). Let  $\lambda$  be the security parameter. Furthermore let KE be an authenticated key exchange protocol and  $\mathcal{A} = (\mathcal{A}_1, \mathcal{A}_2)$  be a two-stage  $\mathsf{X}^{\mathsf{c}}\mathsf{Z}$  QPT adversary interacting with KE via the queries defined in Section 4.1.2 in the following game  $G_{\mathrm{KE}}^{\mathrm{BR}-\mathrm{Match}}(\mathcal{A})$ :

Setup. The challenger generates long-term public/private-key pairs with certificates for each participant  $U \in \mathcal{U}$ .

Query Phase 1. The adversary  $\mathcal{A}_1$  receives the generated public keys and has access to the queries NewSession, Send, Reveal, Corrupt, and Test.

Stage Change. The adversary  $\mathcal{A}_1$  passes some state  $st$  to the second stage adversary  $\mathcal{A}_1$  and terminates.

Query Phase 2.  $\mathcal{A}_2$  may now perform local computations on state st and only has access to queries Reveal and Corrupt.

Stop. At some point, the adversary  $\mathcal{A}_2$  stops with no output.

We say that  $\mathcal{A}$  wins the game, denoted by  $G_{\mathrm{KE}}^{\mathrm{BR-Match}}(\mathcal{A}) = 1$ , if at least one of the following conditions holds:

1. There exist two distinct sessions  $\pi$  and  $\pi'$  with  $\pi.\mathrm{sid} = \pi'.\mathrm{sid} \neq \bot$ , and  $\pi.\mathrm{st}_{\mathrm{exec}}, \pi'.\mathrm{st}_{\mathrm{exec}} \neq \text{rejected}$ , but  $\pi.\mathsf{K} \neq \pi'.\mathsf{K}$ . (Different session keys in partnered sessions.)  
2. There exist two sessions  $\pi \coloneqq \pi_{U,V}^{k}$  and  $\pi^{\prime}\coloneqq \pi_{V^{\prime},U^{\prime}}^{k^{\prime}}$  such that  $\pi .\mathrm{sid} = \pi^{\prime}.\mathrm{sid}\neq \bot$  ,  $\pi$  .role  $=$  initiator, and  $\pi^\prime$  .role  $=$  responder, but  $U\neq U^{\prime}$  or  $V\neq V^{\prime}$  . (Different intended partners.)  
3. There exist at least three sessions  $\pi$ ,  $\pi'$ , and  $\pi''$  such that  $\pi$ ,  $\pi'$ ,  $\pi''$  are pairwise distinct, but  $\pi.\mathrm{sid} = \pi'.\mathrm{sid}' = \pi''.\mathrm{sid} \neq \bot$ . (More than two sessions share the same session identifier.)

We say KE is two-stage BR-Match secure if for all QPT  $X^c Z$  adversaries  $\mathcal{A}$  the advantage function

$$
\operatorname {A d v} _ {\mathrm {K E}} ^ {\mathrm {B R - M a t c h}} (\mathcal {A}) = \Pr \left[ G _ {\mathrm {K E}} ^ {\mathrm {B R - M a t c h}} (\mathcal {A}) = 1 \right]
$$

is negligible in the security parameter  $\lambda$ .

Definition 2 (Two-Stage BR Key Secrecy). Let  $\mathsf{KE}$  be a key exchange protocol with key distribution  $\mathcal{D}$  and let  $\mathcal{A} = (\mathcal{A}_1, \mathcal{A}_2)$  be a two-stage  $\mathsf{X^cZ}$  adversary interacting with  $\mathsf{KE}$  via the queries defined in Section 4.1 within the following security experiment  $\mathrm{Expt}_{\mathsf{KE},\mathcal{D}}^{\mathsf{X^cZ - BR}}(\mathcal{A})$ :

Setup. The challenger generates long-term public/private-key pairs for each participant  $U \in \mathcal{U}$ , chooses the test bit  $b_{\mathrm{test}} \gets \{\mathbf{0}, 1\}$  at random, and sets lost  $\leftarrow$  false.

Query Phase 1. Adversary  $\mathcal{A}_1$  receives the generated public keys and may (classically) query NewSession, Send, Reveal, Corrupt, and Test.

Stage Change. At some point,  $\mathcal{A}_1$  terminates and outputs some state  $st$  to be passed to the second stage adversary  $\mathcal{A}_2$ .

Query Phase 2.  $\mathcal{A}_2$  may now perform local computations on state st, but may query only Reveal and Corrupt.

Guess. At some point,  $\mathcal{A}_2$  terminates and outputs a guess bit  $b_{\mathrm{guess}}$ .

Finalize. The challenger sets lost  $\leftarrow$  true if there exist two (not necessarily distinct) sessions  $\pi$ ,  $\pi'$  such that  $\pi.\mathrm{sid} = \pi'.\mathrm{sid}$ ,  $\pi.\mathrm{st}_{\mathrm{key}} = \mathrm{revealed}$ , and  $\pi'.\mathrm{tested} = \mathrm{true}$ . (That is, the adversary has tested and revealed the key in a single session or in two partnered sessions.) If lost  $\equiv$  true, the challenger outputs a random bit; otherwise the challenger outputs  $\llbracket b_{\mathrm{guess}} = b_{\mathrm{test}}\rrbracket$ . Note that forward secrecy, if being modelled, is incorporated into the Corrupt query and need not be stated in the Finalize step.

We say that  $\mathcal{A}$  wins the game if  $b_{\mathrm{guess}} = b_{\mathrm{test}}$  and  $\mathrm{lost} = \mathrm{false}$ . We say KE provides  $\mathsf{X}^{\mathsf{c}}\mathsf{Z}$ -BR key secrecy (with/without forward secrecy) if for all QPT  $\mathsf{X}^{\mathsf{c}}\mathsf{Z}$  adversaries  $\mathcal{A}$  the advantage function

$$
\operatorname {A d v} _ {\mathrm {K E}, \mathcal {D}} ^ {\mathrm {X} ^ {\mathrm {c}} \mathrm {Z} - \mathrm {B R}} (\mathcal {A}) = \left| \Pr \left[ \operatorname {E x p t} _ {\mathrm {K E}, \mathcal {D}} ^ {\mathrm {X} ^ {\mathrm {c}} \mathrm {Z} - \mathrm {B R}} (\mathcal {A}) \Rightarrow 1 \right] - \frac {1}{2} \right|
$$

is negligible in the security parameter.

Definition 3 (Two-Stage BR Security). We call a key exchange protocol KE  $X^c Z$ -BR secure (with/without forward secrecy) if KE provides BR-Match security (Def. 1) and  $X^c Z$ -BR key secrecy (with/without forward secrecy)(Def. 2).

# 4.2.1 Implications between two-stage BR notions.

Similarly to the two-stage security notions of indistinguishability for KEMs, the following implications hold for two-stage BR security.

Theorem 4 ( $Q^c Q$ -BR  $\Rightarrow$ $C^c Q$ -BR  $\Rightarrow$ $C^c C$ -BR). Let KE be an authenticated key exchange protocol. If KE is  $Q^c Q$ -BR secure, then KE is also  $C^c Q$ -BR secure. If KE is  $C^c Q$ -BR secure then it also is  $C^c C$ -BR secure.

Proof. We show both implications separately and focus on the case of BR key secrecy. A similar argument shows the implications for two-stage BR-Match security and establishes the final result.

-  $Q^c Q$ -BR key secrecy  $\Rightarrow C^c Q$ -BR key secrecy: This holds trivially since the adversary in the  $C^c Q$ -BR key secrecy experiment is a restricted version of the  $Q^c Q$ -BR adversary with only classical access in the first stage and the oracles for NewSession, Send, and Test removed in the second stage.  
-  $C^c Q$ -BR key secrecy  $\Rightarrow C^c C$ -BR key secrecy: Assume otherwise, i.e., there exist a scheme  $KE'$  that achieves key secrecy in the  $C^c Q$ -BR sense, but for which there exists an efficient  $C^c C$ -BR adversary  $\mathcal{A}$ . An adversary  $\mathcal{B}$  can use  $\mathcal{A}$  to break the  $C^c Q$ -BR key secrecy of  $KE'$ :  $\mathcal{B}$  forwards all queries made by  $\mathcal{A}$  to its own oracles and responds with their answers. It does not perform a stage change and thus simulates the environment for  $\mathcal{A}$  faithfully since it has the same oracles available as  $\mathcal{A}$ . Once  $\mathcal{A}$  outputs a guess bit  $b_{\mathrm{guess}}$ ,  $\mathcal{B}$  performs a stage change and outputs the same bit. The winning probability of  $\mathcal{B}$  is the same as that of  $\mathcal{A}$ , contradicting the assumption.

# 4.2.2 Separations between two-stage BR notions.

We give separations based on the compiler  $\mathcal{C}_{\mathrm{SigMA}}$  that we will prove secure in the next section. The full proofs of the security are very much like the proof given in that section for the generic construction, thus we only give a proof sketch here, highlighting the relevant points.

Theorem 5 ( $C^c C - BR \Rightarrow C^c Q - BR \Rightarrow Q^c Q - BR$ ). There exists an authenticated key exchange protocol  $KE'$  that is  $C^c C - BR$  secure but not  $C^c Q - BR$  secure. Furthermore, there exists an authenticated key exchange protocol  $KE''$  that is  $C^c Q - BR$  secure but not  $Q^c Q - BR$  secure.

Figure 12: Diffie-Hellman KEM  $\mathcal{K} = (\text{KeyGen}, \text{Encaps}, \text{Decaps})$ .  

<table><tr><td colspan="2">KeyGen():</td><td colspan="2">Encaps(pk):</td><td colspan="2">Decaps(sk, c):</td></tr><tr><td>1</td><td>x ←$ Zq</td><td>1</td><td>y ←$ Zq</td><td>1</td><td>K&#x27; ← csk</td></tr><tr><td>2</td><td>pk ← gx</td><td>2</td><td>c ← gy</td><td>2</td><td>return K&#x27;</td></tr><tr><td>3</td><td>sk ← x</td><td>3</td><td>K ← pky</td><td></td><td></td></tr><tr><td>4</td><td>return (pk, sk)</td><td>4</td><td>return (c, K)</td><td></td><td></td></tr></table>

Proof Sketch. We show both separations separately and focus on the case of BR key secrecy.

$\overline{\mathsf{C}^{\mathsf{c}}\mathsf{C}\text{-}\mathsf{BR}}$  key secrecy  $\Rightarrow \mathsf{C}^{\mathsf{c}}\mathsf{Q}$  -BR key secrecy. Consider the Diffie-Hellman KEM depicted in Figure 12. It is well known that  $\mathsf{KE}' = \mathcal{C}_{\mathrm{SigMA}}[\mathcal{K},\mathrm{Sig},\mathrm{MAC},\mathrm{KDF}]$  with DH key agreement  $\kappa$  and secure signatures and MACs is a classically BR-secure protocol. However, a  $\mathsf{C}^{\mathsf{c}}\mathsf{Q}$  -BR adversary can extract the secret key  $K = g^{xy}$  from the transcript by using its local quantum power to break the discrete logarithm of, e.g., either  $pk = g^{x}$  or  $c = g^{y}$ , hence trivially breaking key secrecy.

$\mathsf{C}^{\mathsf{c}}\mathsf{Q}$  -BR key secrecy  $\Rightarrow$  QcQ-BR key secrecy. Let  $\kappa =$  (KeyGen, Encaps, Decaps) be a Q-ind-cpa-secure KEM, let Sig be an  $C^{\mathrm{c}}C$  -unforgettable signature scheme, MAC be a  $C^{\mathrm{c}}C$  -unforgettable message authentication scheme and KDF be a  $C^{\mathrm{c}}Q$  -secure key derivation function modeled as a PRF.

Theorem 6 establishes that the compiler  $\mathsf{KE}'' = \mathcal{C}_{\mathrm{SigMA}}[\mathcal{K},\mathrm{Sig},\mathrm{MAC},\mathrm{KDF}]$  achieves  $\mathsf{C}^{\mathsf{c}}\mathsf{Q}$ -BR security, and in particular key secrecy. However we see that the compiler  $\mathcal{C}_{\mathrm{SigMA}}$  does not achieve  $\mathsf{Q}^{\mathsf{c}}\mathsf{Q}$ -BR key secrecy. A locally quantum adversary  $\mathcal{A}_1$  in the first stage can for example forge signatures in Game 3 of the proof, thus, in the end, no longer guaranteeing the correct identification of the associated session. This enables the adversary to ask a Reveal query on this session and hence trivially break key secrecy.

# 4.3 Compilers for Hybrid Authenticated Key Exchange

![](images/8496607e1b605af8a6b6be591113b2c912d81fa5686e73f46bdea2ecb7421cb0.jpg)  
Figure 13: Compiled protocol  $\mathcal{C}_{\mathrm{SigMA}}$  - AKE from signatures and MACs

In the following we present a compiler for authenticated key exchange in the two-stage adversary setting. The compiled protocol, denoted by  $\mathcal{C}_{\mathrm{SigMA}}$ , combines a passively secure key encapsulation mechanisms

(KEMs) with SigMA-style authentication [Kra03]. Figure 13 shows the compiled protocol between Alice and Bob. It takes as input an IND-CPA-secure KEM  $\mathcal{K}$ , a signature scheme  $\mathcal{S}$ , a message authentication scheme  $\mathcal{M}$  —both existentially unforgeable under chosen-message attack— and a KDF-secure key derivation function KDF, where security is considered with respect to two-stage adversaries. To obtain hybrid authenticated key exchange, the KEM  $\mathcal{K}$  may then be instantiated with any hybrid KEM.

# 4.3.1 Security Analysis.

We now show that the compiled protocol  $\mathcal{C}_{\mathrm{SigMA}}$  achieves two-stage BR security (cf. Definition 3). In the theorem below we assume that the key encapsulation mechanism  $\kappa$  is either classically secure or quantum resistant against passive adversaries, i.e., R-ind-cpa = C-ind-cpa or R-ind-cpa = Q-ind-cpa and that the remaining primitives achieve either  $C^c C$ ,  $C^c Q$ , or  $Q^c Q$  security.

One would generally assume that the "weakest primitive" determines the overall security of the compiled protocol. However, it turns out this intuition is not quite correct. Naturally, in case either the unauthenticated key agreement  $\mathcal{K}$  or the key derivation function KDF are only classically secure, we cannot expect more than classical  $\mathsf{C}^{\mathsf{c}}\mathsf{C}$ -BR security of the compiled protocol. Similarly, full post-quantum  $\mathsf{Q}^{\mathsf{c}}\mathsf{Q}$ -BR security can only be achieved if all components of the protocol provide this level of security. Interestingly though, for the compiled protocol to guarantee security against future-quantum adversaries ( $\mathsf{C}^{\mathsf{c}}\mathsf{Q}$ -BR security) it suffices for the signature and MAC scheme to be classically secure when combined with Q-ind-cpa-secure key encapsulation and at least  $\mathsf{C}^{\mathsf{c}}\mathsf{Q}$ -secure key derivation. This is due to the fact that, in the proof of the main theorem, Theorem 6, the signatures and message authentication codes of  $\pi^{*}$  and  $\pi_{\mathrm{a}}^{*}$  must be received while the first stage adversary, which is classical, is present. As soon as the stage change occurs, the adversary loses the power to interfere with still ongoing sessions and message transmissions via the then withdrawn Send oracle.

Theorem 6. Let  $\mathcal{K}$  be an R-ind-cpa key encapsulation mechanism,  $S$  be an  $\mathsf{S}^{\mathsf{c}}\mathsf{T}$ -unforgettable signature scheme,  $\mathcal{M}$  be a  $\mathsf{U}^{\mathsf{c}}\mathsf{V}$ -unforgettable message authentication scheme, and KDF be a  $\mathsf{W}^{\mathsf{c}}\mathsf{X}$ -secure key derivation function. Then the compiled protocol  $\mathcal{C}_{\mathrm{SigMA}}$  is  $\mathsf{Y}^{\mathsf{c}}\mathsf{Z}$ -BR secure with forward secrecy, where

-  $\mathsf{Y}^{\mathsf{c}}\mathsf{Z} = \mathsf{C}^{\mathsf{c}}\mathsf{C}$ , if either the key encapsulation mechanism  $\mathcal{K}$  or the key derivation function KDF are only classically secure, i.e., if either  $\mathsf{R} = \mathsf{C}$  or  $\mathsf{W}^{\mathsf{c}}\mathsf{X} = \mathsf{C}^{\mathsf{c}}\mathsf{C}$ .  
-  $\mathsf{Y}^{\mathsf{c}}\mathsf{Z} = \mathsf{Q}^{\mathsf{c}}\mathsf{Q}$ , if all components are resistant against fully quantum adversaries, i.e.,  $\mathsf{S}^{\mathsf{c}}\mathsf{T} = \mathsf{U}^{\mathsf{c}}\mathsf{V} = \mathsf{W}^{\mathsf{c}}\mathsf{X} = \mathsf{Q}^{\mathsf{c}}\mathsf{Q}$  (and  $\mathsf{R} = \mathsf{Q}$ ).  
-  $\mathsf{Y}^{\mathsf{c}}\mathsf{Z} = \mathsf{C}^{\mathsf{c}}\mathsf{Q}$ , if the employed signature and MAC scheme are at most future-quantum secure, i.e., if  $S^{\mathsf{c}}T, U^{\mathsf{c}}V \in \{C^{\mathsf{c}}C, C^{\mathsf{c}}Q\}$  (and  $R = Q$ ,  $W^{\mathsf{c}}X \geq C^{\mathsf{c}}Q$ ).

More precisely, for any efficient two-stage  $Y^{\mathsf{c}}Z$  adversary  $\mathcal{A}$  there exist efficient adversaries  $\mathcal{B}_1, \mathcal{B}_2, \ldots, \mathcal{B}_4$  such that

$$
\begin{array}{l} \operatorname {A d v} _ {\mathcal {C} _ {\text {S i g M A}}, \mathcal {D}} ^ {\mathrm {Y} ^ {\mathrm {c}} \mathrm {Z} - \mathrm {B R}} (\mathcal {A}) \leq n _ {s} ^ {2} \cdot 2 ^ {- | n o n c e |} + n _ {s} \cdot \left(n _ {u} \cdot \operatorname {A d v} _ {\mathcal {S}} ^ {\mathrm {S} ^ {\mathrm {c}} \mathrm {T} - \text {e u f c m a}} (\mathcal {B} _ {1}) \right. \\ + n _ {s} \cdot \left(2 \cdot \mathrm {A d v} _ {\mathcal {K}} ^ {\mathrm {R - i n d - c p a}} (\mathcal {B} _ {2}) + 2 \cdot \mathrm {A d v} _ {\mathcal {K D F}} ^ {\mathrm {W} ^ {\mathrm {c}} \mathrm {X - k d f - s e c}} (\mathcal {B} _ {3}) + \mathrm {A d v} _ {\mathcal {M}} ^ {\mathrm {U} ^ {\mathrm {c}} \mathrm {V - e u f c m a}} (\mathcal {B} _ {4})\right)\left. \right), \\ \end{array}
$$

where  $n_s$  denotes the maximum number of sessions,  $|n_{\text{nonce}}|$  the length of the nonces, and  $n_u$  the maximum number of participants.

To prove Theorem 6, we need to show the required properties, BR-Match security and  $\Upsilon^c\mathsf{Z}$ -BR key secrecy, separately.

Proof Match Security. Let  $t$  be the transcript of the key encapsulation mechanism  $\mathcal{K}$  between parties  $A$  and  $B$ . Recall that the session identifier  $\mathrm{sid}$  is set to be  $\mathrm{sid} = (t, r_A, r_B, A, B)$  which consists of public

information only. We show that  $\mathcal{A}$  cannot achieve any of the three winning conditions defined in Def. 1 with non-negligible probability:

Ad (1) Partnered sessions agree on the session identifier sid, which fixes the transcript  $t$  and hence also the input value  $k$  to the key derivation function. Consequently, partnered sessions derive the same session keys.  
Ad (2) The session identifiers contain the partner identities, thus agreement on the session identifiers implies agreement on the partner identity, excluding the possibility of different intended partners.  
Ad (3) For more than two honest sessions to share a session identifier, a third honest session must share a colliding transcript  $t$  with the initial two sessions and must have a collision in either of the (randomly chosen) nonces  $r_A$  or  $r_B$  (depending on whether the third session is initiator or responder). It is easy to see that this occurs only with negligible probability.

![](images/e339ebbaf8ae2d651df0c15aca81803746b0da8aa758c786492c1f43e712725d.jpg)

Proof of Key Secrecy. For the proof we apply the common technique of game hopping. In each game hop we bound the respective difference in the adversary's advantages until the adversary cannot win anymore.

Game 0. The original two-stage B-R key secrecy game  $\mathrm{Expt}_{\mathcal{C}_{\mathrm{SigMA}},\mathcal{D}}^{\Upsilon^{\mathrm{c}}\mathsf{Z} - \mathsf{BR}}(\mathcal{A})$

Game 1. We start by aborting the game if two sessions of honest parties generate the same nonce  $r_A$  or  $r_B$ . Let  $n_s$  denote the maximum number of sessions and |nonce| the length of the nonces. Since there are  $n_s$  possible pairs of randomly sessions, the probability of an abort for this reason is upper-bounded by  $n_s^2 \cdot 2^{-|nonce|}$ . Hence we have

$$
\mathsf {A d v} _ {\mathcal {C} _ {\mathrm {S i g M A}}} ^ {G _ {0}} (\mathcal {A}) \leq n _ {s} ^ {2} \cdot 2 ^ {- | n o n c e |} + \mathsf {A d v} _ {\mathcal {C} _ {\mathrm {S i g M A}}} ^ {G _ {1}} (\mathcal {A}).
$$

Game 2. For simplicity of the argument it is beneficial to restrict the adversary to a single Test query.

This can be done via a standard hybrid argument, guessing the tested session in the beginning, and using the Reveal queries resp. random keys to answer other Test queries. Since session partnering can be checked publicly, we can also answer consistently in such simulated Test queries. Note also that the adversary always has access to the Reveal oracle in the second stage, even if the other queries are prohibited. This strategy reduces the adversary  $\mathcal{A}$ 's advantage by a factor of at most  $\frac{1}{n_s}$ :

$$
\mathsf {A d v} _ {\mathcal {C} _ {\mathrm {S i g M A}}} ^ {G _ {1}} (\mathcal {A}) \leq n _ {s} \cdot \mathsf {A d v} _ {\mathcal {C} _ {\mathrm {S i g M A}}} ^ {G _ {2}} (\mathcal {A}).
$$

From now on, the test session is known in advance and we denote it by  $\pi^{*}$ . Notice that, in order for the adversary to win,  $\pi^{*}$  has received all incoming messages and must have accepted before the stage change of  $\mathcal{A}$  occurred.

Game 3. We abort the game if the test session  $\pi^{*}$  run by party  $U\in \{A,B\}$  receives a signature  $\sigma_{V}$  on ("b"||t||rA||rB) that verifies correctly but has not been signed by some honest party  $V$  at this point. Note that this signature must have been received prior to any stage change of the adversary since the second stage of the adversary does not have access to Test. Furthermore, recall that the concerned participants, and thus their long-term secrets, may not be corrupted before the tested session has accepted. In case of a corruption of one of the involved parties after acceptance, forward secrecy is achieved since this does not interfere with the honest generation of the signature  $\sigma_{V}$  received by session  $\pi^{*}$  in this game hop.

The probability of an abort happening for this reason can be upper-bounded by the success probability of a reduction  $\mathcal{B}_1$  against the  $S^c T$ -eufcma security of the signature scheme  $\mathcal{S}$ . The reduction  $\mathcal{B}_1$  obtains some public key  $pk^*$  as its challenge and proceeds by guessing the party  $V$  under whose identity the forgery

received by  $\pi^{*}$  is issued.  $\mathcal{B}_1$  generates all key exchange parameters as specified, except for setting  $pk_V = pk^*$ . The signing operations by  $V$  are performed by relaying the queries to the signature oracle, any other action can be carried out by  $\mathcal{B}_1$  itself. If at some point the tested session  $\pi^{*}$  accepts a signature for a previously unsigned message, then  $\mathcal{B}_1$  outputs this message-signature pair as a forgery.

Since the correctly validated signature has not been created by an honest party before, party  $V$  cannot have signed (" $\mathsf{b}$ "||t|| $r_A$ || $r_B$ ) in the past. At most it could have signed (" $\mathsf{b}'$ "||t|| $r_A$ || $r_B$ ) for  $\mathsf{b}' = 1 - \mathsf{b}$ . With probability  $\frac{1}{n_u}$ , where  $n_u$  is the total number of users, our reduction correctly anticipates the party  $V$ , and thus

$$
\mathsf {A d v} _ {\mathcal {C} _ {\mathrm {S i g M A}}} ^ {G _ {2}} (\mathcal {A}) \leq \mathsf {A d v} _ {\mathcal {C} _ {\mathrm {S i g M A}}} ^ {G _ {3}} (\mathcal {A}) + n _ {u} \cdot \mathsf {A d v} _ {\mathcal {S}} ^ {\mathsf {S c T - e u f c m a}} (\mathcal {B} _ {1}).
$$

Game 4. Next, we guess the honest session  $\pi_{\mathbf{a}}^{*}$  of party  $V$  that has issued the valid signature  $\sigma_V$  obtained by  $\pi^{*}$  in Game 3 and abort if our guess was wrong. Due to the previous game hop such a session must exist. Furthermore it is unique since there is no collision among the nonces due to Game 1. Note that the session  $\pi_{\mathbf{a}}^{*}$  is not necessarily partnered with the test session  $\pi^{*}$ , since it need not have accepted yet. We therefore refer to this session as associated.

This game hop reduces the adversary's advantage by a factor of at most  $\frac{1}{n_s}$ . Thus, we have

$$
\mathsf {A d v} _ {\mathcal {C} _ {\text {S i g M A}}} ^ {G _ {3}} (\mathcal {A}) \leq n _ {s} \cdot \mathsf {A d v} _ {\mathcal {C} _ {\text {S i g M A}}} ^ {G _ {4}} (\mathcal {A}).
$$

Game 5. We now replace the decapsulated value  $k$  in both the test session and its associated session by a uniformly random value  $\tilde{k}$  of the same length, after the KEM phase and before the parties compute the MAC key. Both parties use the key  $\tilde{k}$  instead for the subsequent computations.

If  $\mathcal{A}$  were able to distinguish Game 4 and Game 5, then this implies an efficient adversary  $\mathcal{B}_2$  against the R-ind-cpa security of  $\mathcal{K}$ . The reduction  $\mathcal{B}_2$  simulates the environment for  $\mathcal{A}$  as follows:

- Initially,  $\mathcal{B}_2$  receives as a challenge a public key  $epk^*$  and a corresponding challenge ciphertext  $c^*$  along with the challenge key  $k^*$ .  
- In order to initialize  $\mathcal{A}$ , the reduction  $\mathcal{B}_2$  generates all key exchange parameters as specified.  
-  $\mathcal{B}_2$  can initiate any new sessions that  $\mathcal{A}$  establishes via NewSession and can answers all Corrupt queries with the appropriate long-term secret key.  
-  $\mathcal{B}_2$  further simulates all Send queries. For Send queries on  $\pi^*$  and  $\pi_{\mathbf{a}}^{*}$ , the adversary  $\mathcal{B}_2$  uses  $(epk^*, c^*)$  as transcript  $t$  for the key encapsulation, creates signatures with the correct signing key of the parties, and computes tags with  $K_{\mathrm{mac}} \gets \mathrm{KDF}(k^*, \text{"MAC"}) || t$ .  
- For all but the predicted sessions  $\pi^{*}$  and  $\pi_{\mathbf{a}}^{*}$ , algorithm  $\mathcal{B}_2$  simulates any Reveal query straightforwardly by itself. For the session  $\pi_{\mathbf{a}}^{*}$ , if it has already accepted, algorithm  $\mathcal{B}_2$  derives the session key by using  $k^{*}$  as the allegedly decapsulated key from the KEM phase. Note that, at this point, we have not yet shown that the associated session  $\pi_{\mathbf{a}}^{*}$  is partnered with the test session, such that the adversary could Reveal that session without violating freshness.  
- Once  $\mathcal{A}$  queries Test on  $\pi^{*}$ ,  $\mathcal{B}_2$  simulates the Test oracle by providing  $\mathsf{K}^* = \mathsf{KDF}(k^*,\mathsf{"KE"}||(t,r_U,r_V,U,V))$  to  $\mathcal{A}$ , where  $U,V$  are the respective owners of  $\pi^{*}$  and  $\pi_{\mathbf{a}}^{*}$ , and  $r_U,r_V$  are the nonces exchanged in the authentication. Note that depending on the nature of  $k^{*}$  this then corresponds to either Game 4 or Game 5.

Once  $\mathcal{A}$  has output some  $b_{\mathrm{guess}}$ , then  $\mathcal{B}_2$  outputs the same  $b_{\mathrm{guess}}$  and thus it is easy to see that if  $\mathcal{A}$  can win its game with non-negligible probability, so can  $\mathcal{B}_2$ . Hence,

$$
\mathsf {A d v} _ {\mathcal {C} _ {\mathrm {S i g M A}}} ^ {G _ {4}} (\mathcal {A}) \leq \mathsf {A d v} _ {\mathcal {C} _ {\mathrm {S i g M A}}} ^ {G _ {5}} (\mathcal {A}) + 2 \cdot \mathsf {A d v} _ {\mathcal {K}} ^ {\mathrm {R - i n d - c p a}} (\mathcal {B} _ {2}).
$$

Game 6. We now replace the session key  $\mathsf{K} = K_{\mathsf{app}}$  and the MAC key  $K_{\mathsf{mac}}$  by uniformly random values  $\widetilde{K_{\mathsf{app}}}$  and  $\widetilde{K_{\mathsf{mac}}}$  in the test session  $\pi^{*}$  as well as the associated session  $\pi_{\mathsf{a}}^{*}$ . An adversary  $\mathcal{A}$  that can efficiently distinguish Game 5 from Game 6 would immediately yield an efficient successful adversary  $\mathcal{B}_3$  against the security of KDF:

$$
\operatorname {A d v} _ {\mathcal {C} _ {\text {S i g M A}}} ^ {G _ {5}} (\mathcal {A}) \leq \operatorname {A d v} _ {\mathcal {C} _ {\text {S i g M A}}} ^ {G _ {6}} (\mathcal {A}) + 2 \cdot \operatorname {A d v} _ {\text {K D F}} ^ {\text {W c X - k d f - s e c}} (\mathcal {B} _ {3}).
$$

Game 7. Next, we abort the game if the associated session  $\pi_{\mathsf{a}}^{*}$  accepts with a different session identifier than the test session, i.e., if  $\pi_{\mathsf{a}}^{*}.\mathrm{sid}\neq \pi^{*}.\mathrm{sid}\neq \bot$ . Since, at this point, all entries in the session identifier are set except for the partner identity, this can only happen if the adversary can cause  $\pi_{\mathsf{a}}^{*}$  to accept a signature  $\sigma_W$  and MAC  $\tau_W$  for some identity  $W\neq U$ . The adversary may indeed sign under an identifier of a previously corrupted party  $W$ . However, to succeed  $\mathcal{A}$  still needs to forge the corresponding tag  $\tau_W$ . This tag depends on the MAC key which is derived from the secret value  $k$  shared between parties  $U$  and  $V$ . Similar to Game 3, the probability of an abort happening in this game can be upper-bounded by the success probability of an adversary  $\mathcal{B}_4$  against the  $\mathsf{U}^{\mathsf{cV}}$ -eufcma-unforgeability of the MAC scheme  $\mathcal{M}$ . Hence, we have

$$
\operatorname {A d v} _ {\mathcal {C} _ {\text {S i g M A}}} ^ {G _ {6}} (\mathcal {A}) \leq \operatorname {A d v} _ {\mathcal {C} _ {\text {S i g M A}}} ^ {G _ {7}} (\mathcal {A}) + \operatorname {A d v} _ {\mathcal {M}} ^ {\cup^ {c} V - \text {e u f c m a}} (\mathcal {B} _ {4}).
$$

To conclude the proof, observe that the adversary expects the challenge value  $\mathsf{K}^*$  to be a uniformly random string for  $b_{\mathrm{test}} = 0$  or to be the output of the key derivation function applied to the output of the key encapsulation mechanism  $\kappa$ . These two cases cannot be distinguished by  $\mathcal{A}$  since both keys are drawn independently and uniformly at random from the key space. Hence, the adversary cannot gain any information about the test bit  $b_{\mathrm{test}}$  and can do no better than to guess. We thus arrive at the final bound:

$$
\mathsf {A d v} _ {\mathcal {C} _ {\mathrm {S i g M A}}} ^ {G _ {7}} (\mathcal {A}) \leq 0.
$$

# 5 Conclusion

Hybrid key exchange designs are widely considered as a suitable transitional solution to post-quantum secure key exchange, offering both quantum-resistance as well as preserving today's security guarantees. Despite the profound recent interest in these schemes, the foundational theory behind hybrid key exchange in general, and hybrid key encapsulation mechanisms in particular, is insufficient to establish meaningful security results. Furthermore, no concrete construction for full-fledged hybrid AKE protocols have been proposed so far.

In this work we extended the theory of hybrid KEMs and hybrid AKE by providing security notions that consider adversaries with varying levels of quantum power, thus capturing the adversarial settings that motivate the introduction of hybrid designs.

We examined several combiners for KEMs and prove their robustness in the standard model. We introduced a new combiner, the XOR-then-MAC combiner, which is based on minimal assumptions and constitutes the first hybrid KEM construction which is provably secure against fully quantum adversaries. We further discussed practice-inspired KEM combiners based on dual-PRFs which are closely related to the key schedule used in TLS 1.3.

Finally, we showed how to build post-quantum secure hybrid authenticated key exchange protocols from hybrid key encapsulation mechanisms. We consider it as an interesting open problem to leave the realm of the post-quantum setting and extend the treatment further to fully quantum adversaries.

# References

[ACD+18] Martin R. Albrecht, Benjamin R. Curtis, Amit Deo, Alex Davidson, Rachel Player, Eamonn W. Postlethwaite, Fernando Virdia, and Thomas Wunderer. Estimate all the {lwe, ntru} schemes! In Dario Catalano and Roberto De Prisco, editors, Security and Cryptography for Networks, pages 351-367, Cham, 2018. Springer International Publishing.  
[ADPS16] Erdem Alkim, Léo Ducas, Thomas Pöppelmann, and Peter Schwabe. Post-quantum Key Exchange—A New Hope. In 25th USENIX Security Symposium (USENIX Security 16), pages 327–343, Austin, TX, 2016. USENIX Association.  
[AGM18] Gorjan Alagic, Tommaso Gagliardoni, and Christian Majenz. Unforgettable quantum encryption. In Jesper Buus Nielsen and Vincent Rijmen, editors, EUROCRYPT 2018, Part III, volume 10822 of LNCS, pages 489-519. Springer, Heidelberg, April / May 2018.  
[BBBV97] Charles H. Bennett, Ethan Bernstein, Gilles Brassard, and Umesh V. Vazirani. Strengths and weaknesses of quantum computing. SIAM J. Comput., 26(5):1510-1523, 1997.  
[BCK96] Mihir Bellare, Ran Canetti, and Hugo Krawczyk. Keying hash functions for message authentication. In Neal Koblitz, editor, CRYPTO'96, volume 1109 of LNCS, pages 1-15. Springer, Heidelberg, August 1996.  
[BCK98] Mihir Bellare, Ran Canetti, and Hugo Krawczyk. A modular approach to the design and analysis of authentication and key exchange protocols (extended abstract). In 30th ACM STOC, pages 419-428. ACM Press, May 1998.  
[BCNP08] Colin Boyd, Yvonne Cliff, Juan Gonzalez Nieto, and Kenneth G. Paterson. Efficient one-round key exchange in the standard model. In Yi Mu, Willy Susilo, and Jennifer Seberry, editors, ACISP 08, volume 5107 of LNCS, pages 69-83. Springer, Heidelberg, July 2008.  
[BDF+11] Dan Boneh, Özgür Dagdelen, Marc Fischlin, Anja Lehmann, Christian Schaffner, and Mark Zhandry. Random oracles in a quantum world. In Dong Hoon Lee and Xiaoyun Wang, editors, ASIACRPTY 2011, volume 7073 of LNCS, pages 41-69. Springer, Heidelberg, December 2011.  
[Bel06] Mihir Bellare. New proofs for NMAC and HMAC: Security without collision-resistance. In Cynthia Dwork, editor, CRYPTO 2006, volume 4117 of LNCS, pages 602-619. Springer, Heidelberg, August 2006.  
[BFG19] Jacqueline Brendel, Marc Fischlin, and Felix Günther. Breakdown Resilience of Key Exchange Protocols: NewHope, TLS 1.3, and Hybrids. In Kazue Sako, Steve Schneider, and Peter Y. A. Ryan, editors, Computer Security - ESORICS 2019, pages 521-541, Cham, 2019. Springer International Publishing.  
[BFWW11] Christina Brzuska, Marc Fischlin, Bogdan Warinschi, and Stephen C. Williams. Composability of Bellare-Rogaway key exchange protocols. In Yan Chen, George Danezis, and Vitaly Shmatikov, editors, ACM CCS 11, pages 51-62. ACM Press, October 2011.  
[BGM04] Mihir Bellare, Oded Goldreich, and Anton Mityagin. The power of verification queries in message authentication and authenticated encryption. Cryptology ePrint Archive, Report 2004/309, 2004. http://eprint.iacr.org/2004/309.

[NBHMS17] Nina Bindel, Udyani Herath, Matthew McKague, and Douglas Stebila. Transitioning to a Quantum-Resistant Public Key Infrastructure. In Tanja Lange and Tsuyoshi Takagi, editors, Post-Quantum Cryptography: 8th International Workshop, PQCrypto 2017, Utrecht, The Netherlands Proceedings, pages 384–405, Cham, 2017. Springer International Publishing.  
[BL15] Mihir Bellare and Anna Lysyanskaya. Symmetric and dual PRFs from standard assumptions: A generic validation of an HMAC assumption. Cryptology ePrint Archive, Report 2015/1198, 2015. http://eprint.iacr.org/2015/1198.  
[BR94] Mihir Bellare and Phillip Rogaway. Entity authentication and key distribution. In Douglas R. Stinson, editor, CRYPTO'93, volume 773 of LNCS, pages 232-249. Springer, Heidelberg, August 1994.  
[BR95] Mihir Bellare and Phillip Rogaway. Optimal asymmetric encryption. In Alfredo De Santis, editor, EUROCRYPT'94, volume 950 of LNCS, pages 92-111. Springer, Heidelberg, May 1995.  
[Bra16] Matt Braithwaite. Google Security Blog: Experimenting with post-quantum cryptography, July 2016. https://security.googleblog.com/2016/07/experimenting-with-post-quantum.html.  
[Brz13] Christina Brzuska. On the Foundations of Key Exchange. PhD thesis, Technische Universität Darmstadt, Darmstadt, Germany, 2013. http://tuprints.ulb.tu-darmstadt.de/3414/.  
[BZ13a] Dan Boneh and Mark Zhandry. Quantum-secure message authentication codes. In Thomas Johansson and Phong Q. Nguyen, editors, EUROCRYPT 2013, volume 7881 of LNCS, pages 592–608. Springer, Heidelberg, May 2013.  
[BZ13b] Dan Boneh and Mark Zhandry. Secure signatures and chosen ciphertext security in a quantum computing world. In Ran Canetti and Juan A. Garay, editors, CRYPTO 2013, Part II, volume 8043 of LNCS, pages 361-379. Springer, Heidelberg, August 2013.  
[CC19] Matt Campagna and Eric Crockett. BIKE and SIKE Hybrid Key Exchange Cipher Suites for Transport Layer Security (TLS) draft-campagna-tls-bike-sike-hybrid-01. https://tools.ietf.org/html/draft-campagna-tls-bike-sike-hybrid-01, May 2019.  
[CEL+16] Craig Costello, Karen Easterbrook, Brian LaMacchia, Patrick Longa, and Michael Naehrig. SIDH Library, April 2016. Peace-of-mind hybrid key exchange mode https://www.microsoft.com/en-us/research/project/sidh-library/.  
[CP19] Eric Crockett, Christian Paquin, and Douglas Stebila. Prototyping post-quantum and hybrid key exchange and authentication in tls and ssh. Cryptology ePrint Archive, Report 2019/858 and in NIST 2nd Post-Quantum Cryptography Standardization Conference 2019, August 2019, Santa Barbara, 2019. https://eprint.iacr.org/2019/858.  
[Den03] Alexander W. Dent. A Designer's Guide to KEMs. In Kenneth G. Paterson, editor, Cryptography and Coding, 9th IMA International Conference, Cirencester, UK, December 16-18, 2003, Proceedings, volume 2898 of Lecture Notes in Computer Science, pages 133-151. Springer, 2003.  
[DG19] Nir Drucker and Shay Gueron. Continuous key agreement with reduced bandwidth. In Shlomi Dolev, Danny Hendler, Sachin Lodha, and Moti Yung, editors, Cyber Security Cryptography and Machine Learning, pages 33-46, Cham, 2019. Springer International Publishing.

[DK05] Yevgeniy Dodis and Jonathan Katz. Chosen-ciphertext security of multiple encryption. In Joe Kilian, editor, TCC 2005, volume 3378 of LNCS, pages 188-209. Springer, Heidelberg, February 2005.  
[dSGSW17] Cyprien de Saint Guilhem, Nigel P. Smart, and Bogdan Warinschi. Generic Forward-Secure Key Agreement Without Signatures. In Information Security - 20th International Conference, ISC 2017, Ho Chi Minh City, Vietnam, November 22-24, 2017, Proceedings, pages 114-133. Springer International Publishing, 2017.  
[dV17] Henry de Valence. SIDH in Go for quantum-resistant TLS 1.3, September 2017. https://blog.cloudflare.com/sidh-go/.  
[EG85] S. Even and Oded Goldreich. On the power of cascade ciphers. ACM Trans. Comput. Syst., 3(2):108-116, 1985.  
[ETS15] Quantum safe cryptography and security. Technical Report 8, https://www.etsi.org/images/files/ETSIWhitePapers/QuantumSafeWhites paper.pdf, June 2015.  
[FO99] Eiichiro Fujisaki and Tatsuaki Okamoto. Secure integration of asymmetric and symmetric encryption schemes. In Michael J. Wiener, editor, CRYPTO'99, volume 1666 of LNCS, pages 537-554. Springer, Heidelberg, August 1999.  
[FO13] Eiichiro Fujisaki and Tatsuaki Okamoto. Secure integration of asymmetric and symmetric encryption schemes. Journal of Cryptology, 26(1):80-101, January 2013.  
[GHP18] Federico Giacon, Felix Heuer, and Bertram Poettering. KEM combiners. In Michel Abdalla and Ricardo Dahab, editors, PKC 2018, Part I, volume 10769 of LNCS, pages 190-218. Springer, Heidelberg, March 2018.  
[HHK17] Dennis Hofheinz, Kathrin Hövelmanns, and Eike Kiltz. A modular analysis of the Fujisaki-Okamoto transformation. In Yael Kalai and Leonid Reyzin, editors, TCC 2017, Part I, volume 10677 of LNCS, pages 341–371. Springer, Heidelberg, November 2017.  
$\left[\mathrm{HKN}^{+}05\right]$  Danny Harnik, Joe Kilian, Moni Naor, Omer Reingold, and Alon Rosen. On robust combiners for oblivious transfer and other primitives. In Ronald Cramer, editor, EUROCRYPT 2005, volume 3494 of LNCS, pages 96-113. Springer, Heidelberg, May 2005.  
[Hof19] Paul Hoffman. The Transition from Classical to Post-Quantum Cryptography draft-hoffman-c2pq-05. https://tools.ietf.org/html/draft-hoffman-c2pq-05, May 2019.  
[TJKSS12] Tibor Jager, Florian Kohlar, Sven Schäge, and Jörg Schwenk. On the security of TLS-DHE in the standard model. In Reihaneh Safavi-Naini and Ran Canetti, editors, CRYPTO 2012, volume 7417 of LNCS, pages 273-293. Springer, Heidelberg, August 2012.  
[KK18] Frankziskus Kiefer and Krzysztof Kwiatkowski. Hybrid ECDHE-SIDH Key Exchange for TLS draft-kiefer-tls-ecdhe-sidh-00. https://tools.ietf.org/html/draft-kiefer-tls-ecdhe-sidh-00, Nov 2018.  
[KL08] Jonathan Katz and Andrew Y. Lindell. Aggregate message authentication codes. In Tal Malkin, editor, CT-RSA 2008, volume 4964 of LNCS, pages 155-169. Springer, Heidelberg, April 2008.

[Kra03] Hugo Krawczyk. SIGMA: The "SIGn-and-MAc" approach to authenticated Diffie-Hellman and its use in the IKE protocols. In Dan Boneh, editor, CRYPTO 2003, volume 2729 of LNCS, pages 400-425. Springer, Heidelberg, August 2003.  
[KSL+19] Krzysztof Kwiatkowski, Nick Sullivan, Adam Langley, Dave Levin, and Alan Mislove. Towards Post-Quantum Cryptography in TLS. in NIST 2nd Post-Quantum Cryptography Standardization Conference 2019, August 2019, Santa Barbara, available at https://csrc.nist.gov/CSRC/media/Events/Second-PQC-Standardization-Conference/documents/accepted-papers/kwiatkowski-measuring-tls.pdf, August 2019.  
[Kwi19] Krzysztof Kwiatkowski. Towards Post-Quantum Cryptography in TLS. The Cloudflare Blog, https://blog.cloudflare.com/towards-post-quantum-cryptography-in-tls/, June 2019.  
[KY07] Jonathan Katz and Moti Yung. Scalable protocols for authenticated group key exchange. Journal of Cryptology, 20(1):85-113, January 2007.  
[Lan16] Adam Langley. Intent to Implement and Ship: CECPQ1 for TLS, July 2016. Google group https://groups.google.com/a/chromium.org/forum/#!topic/security-dev/DS9pp2U0SAc.  
[ Lan18] Adam Langley. CECPQ2. Imperial Violet, Blog, https://www.imperialviolet.org/2018/ 12/12/cecpq2.html, December 2018. Accessed: 2019-09-13.  
[LSY+14] Yong Li, Sven Schäge, Zheng Yang, Christoph Bader, and Jörg Schwenk. New modular compilers for authenticated key exchange. In Ioana Boureau, Philippe Owesarski, and Serge Vaudenay, editors, ACNS 14, volume 8479 of LNCS, pages 1-18. Springer, Heidelberg, June 2014.  
[Nat15] National Institute of Standards and Technology (NIST). Post-quantum cryptography: Nist's plan for the future. https://csrc.nist.gov/projects/post-quantum-cryptography, Aug 19, 2015.  
[NC00] Michael A. Nielsen and Isaac L. Chuang. Quantum Computation and Quantum Information. Cambridge University Press, 2000.  
[Res18] Eric Rescorla. The Transport Layer Security (TLS) Protocol Version 1.3. RFC 8446, August 2018.  
[5FG19] Douglas Stebila, Scott Fluhrer, and Shay Gueron. Design issues for hybrid key exchange in TLS 1.3 draft-stebila-tls-hybrid-design-01. https://tools.ietf.org/html/draft-stebila-tls-hybrid-design-01, Jul 2019.  
[SS17] Jan Schank and Douglas Stebila. A Transport Layer Security (TLS) Extension For Establishing An Additional Shared Secret draft-schanck-tls-additional-keyshare-00. https://tools.ietf.org/html/draft-schanck-tls-additional-keyshare-00, apr 2017.  
[TTB+19] CJ Tjhai, Martin Tomlinson, Graham Bartlett, Scott Fluhrer, Daniel Van Geest, Oscar Garcia-Morchon, and Valery Smyslov. Framework to Integrate Post-quantum Key Exchanges into Internet Key Exchange Protocol Version 2 (IKEv2) draft-tjhai-ipsecme-hybrid-xske-ikev2-04. https://tools.ietf.org/html/draft-tjhai-ipsecme-hybrid-xske-ikev2-04, jul 2019.

[TU16] Ehsan Ebrahimi Targhi and Dominique Unruh. Post-quantum security of the Fujisaki-Okamoto and OAEP transforms. In Martin Hirt and Adam D. Smith, editors,  $TCC$  2016-B, Part II, volume 9986 of LNCS, pages 192-216. Springer, Heidelberg, October / November 2016.  
[WC81] Mark N. Wegman and Larry Carter. New hash functions and their use in authentication and set equality. J. Comput. Syst. Sci., 22(3):265-279, 1981.  
[WFZGM17] William Whyte, Scott Fluhrer, Zhenfei Zhang, and Oscar Garcia-Morchon. Quantum-Safe Hybrid (QSH) Key Exchange for Transport Layer Security (TLS) version 1.3 draft-whyte-qsh-tls13-06. https://tools.ietf.org/html/draft-whyte-qsh-tls13-06, Oct 2017.  
[Zha12] Mark Zhandry. How to construct quantum random functions. In 53rd FOCS, pages 679-687. IEEE Computer Society Press, October 2012.  
[ZHSI04] Rui Zhang, Goichiro Hanaoka, Junji Shikata, and Hideki Imai. On the security of multiple encryption or CCA-security+CCA-security=CCA-security? In Feng Bao, Robert Deng, and Jianying Zhou, editors, PKC 2004, volume 2947 of LNCS, pages 360-374. Springer, Heidelberg, March 2004.

# Supplementary Material

# A Introduction to Quantum Computing

In the following we give a brief introduction of quantum computation knowledge used in this paper. A standard text for a more complete explanation is for example given by Nielsen and Chuang [NC00].

Let  $\mathcal{H}$  be a complex Hilbert space with inner product  $\langle y|x\rangle$  with vectors  $|x\rangle, |y\rangle \in \mathcal{H}$ . A quantum state is an element in  $\mathcal{H}$  of norm 1. Let  $\{|x\rangle\}_x$  be a basis for  $\mathcal{H}$ , then we can represent any quantum state  $|y\rangle$  as  $|y\rangle = \sum_{x} \psi_x |x\rangle$  where  $\psi_x$  are complex numbers such that  $|y\rangle$  has norm 1. Operations on elements of  $\mathcal{H}$ , i.e., quantum operations, are represented by unitary transformations  $\mathbf{U}$ . Hence, quantum operations (prior to measurement) are reversible. This impacts the quantization of classical operations, such as for classical or quantum decapsulation oracles, as follows.

Let  $A$  be a classical algorithm with input  $x \in \{0,1\}^a$  and output  $y \in \{0,1\}^b$ . Moreover, let  $\{0,1\}^a \times \{0,1\}^b \to \{0,1\}^a \times \{0,1\}^b : (x,t) \mapsto (x,t \oplus A(x))$  be a classical reversible mapping. The corresponding unitary transformation  $\mathbf{A}$  acting linearly on quantum states is given by  $\mathbf{A} : \sum_{x,t} \psi_{x,t} |x,t\rangle \mapsto \sum_{x,t} \psi_{x,t} |x,t \oplus A(x)\rangle$ . We may add a workspace register to the input and the output registers to allow for more generality. Thus, the quantized classical algorithm is given as  $\mathbf{A} : \sum_{x,t,z} \psi_{x,t,z} |x,t,z\rangle \mapsto \sum_{x,t,z} \psi_{x,t,z} |x,t \oplus A(x),z\rangle$ .

# B Two-Stage Security Definitions

In this section we adapt traditional security definitions to our two-stage model.

# B.1 One-Way Security of KEMs Against Partially or Fully-Quantum Adversaries.

First we define unified security experiments for one-way security against partially or fully quantum adversaries since some of our results, e.g., Proposition 3 relies on this notion. During the one-way security experiment of KEMs, the adversary's task is to fully recover the session key, not just distinguish it from random as in the indistinguishability notions of Section 2. We can similarly consider classical and quantum adversaries for this security goal, in both the chosen-plaintext and chosen-ciphertext scenarios. Figure 14 shows the corresponding security experiments for one-way chosen-plaintext (Z-ow-cpa) and one-way chosen-ciphertext (XyZ-ow-cca) attacks.

<table><tr><td colspan="2">\( \operatorname{Expt}_{\mathcal{K}}^{Z\text{-}\mathrm{ow-cpa}}(\mathcal{A}) \):</td><td colspan="2">\( \operatorname{Expt}_{\mathcal{K}}^{X^y Z\text{-}\mathrm{ow-cca}}(\mathcal{A}) \):</td></tr><tr><td>1</td><td>H←$ H_K</td><td></td><td>1 H←$ H_K</td></tr><tr><td>2</td><td>q_H←0</td><td></td><td>2 q_D←0, q_H←0</td></tr><tr><td>3</td><td>(sk,pk)← KeyGen()</td><td></td><td>3 (sk,pk)← KeyGen()</td></tr><tr><td>4</td><td>(c*,κ*)← Encaps(pk)</td><td></td><td>4 (c*,κ*)← Encaps(pk)</td></tr><tr><td>5</td><td>κ&#x27;← A^X_H(·)(pk,c*)</td><td></td><td>5 st← A^O_H(·), O^y_D(·)(pk,c*)</td></tr><tr><td>6</td><td>return [[κ* = κ&#x27;]]</td><td></td><td>6 κ&#x27;← A^O_H(·)(st)</td></tr><tr><td></td><td></td><td>7 return [[κ* = κ&#x27;]]</td><td></td></tr></table>

Figure 14: Security experiment for one-way security of a KEM  $\mathcal{K}$  under chosen-plaintext attacks against a classical  $(\mathsf{Z} = \mathsf{C})$  or quantum  $(\mathsf{Z} = \mathsf{Q})$  adversary  $\mathcal{A}$  (left), and under chosen-ciphertext attack against a two-stage  $\mathsf{X}^{\mathsf{y}}\mathsf{Z}$  adversary  $\mathcal{A} = (\mathcal{A}_1,\mathcal{A}_2)$  (right), in the classical or quantum random oracle model. Oracles  $\mathcal{O}_H^{\mathsf{C}}(\cdot),\mathcal{O}_H^{\mathsf{Q}}(\cdot),\mathcal{O}_D^{\mathsf{c}}(\cdot)$ , and  $\mathcal{O}_D^{\mathfrak{q}}(\cdot)$  as in Figures 2 and 3.

# B.2 PRF Security in the Two-Stage Model.

Two of our combiners, namely the dual-PRF combiner dualPRF in Section 3.2 and the nested dual-PRF combiner  $\mathsf{N}$  in Section 3.3 are based on the security of pseudorandom functions and dual pseudorandom functions defined as in Definitions 4 and 5, respectively.

Definition 4 (Two-Stage PRF Security). Let  $\lambda$  be the security parameter and let  $F: \mathsf{Keys} \times \mathsf{In} \to \mathsf{Out}$  be a pseudorandom function. Define  $\mathsf{Func}[\mathsf{In}, \mathsf{Out}]$  to be the set of all functions  $f: \mathsf{In} \to \mathsf{Out}$ . Furthermore, let  $\mathcal{A} = (\mathcal{A}_1, \mathcal{A}_2)$  be a two-stage QPT  $\mathsf{X}^{\mathsf{y}}\mathsf{Z}$  adversary interacting with  $F$  in the Game  $\mathrm{Expt}_{F}^{\mathsf{prf - sec}}(\cdot)$  given in Figure 15.  $\mathcal{A}$  wins the game if  $\mathrm{Expt}_{F}^{\mathsf{prf - sec}}(\mathcal{A}) = 1$ .

We say that  $F$  is a  $\mathsf{X}^{\mathsf{y}}\mathsf{Z}$ -secure pseudorandom function (prf-sec) if for all QPT  $\mathsf{X}^{\mathsf{y}}\mathsf{Z}$  adversaries  $\mathcal{A}$  the advantage function

$$
\mathsf {A d v} _ {F} ^ {\mathsf {p r f - s e c}} (\mathcal {A}) = \operatorname * {P r} \left[ \mathrm {E x p t} _ {F} ^ {\mathsf {p r f - s e c}} (\mathcal {A}) = 1 \right]
$$

is negligible in the security parameter  $\lambda$ .

$\mathrm{Expt}_F^{\mathrm{prf - sec}}(\mathcal{A})$  Classical  $\mathcal{O}_F^y (x)$  1  $k\gets \S$  Keys F 1 if  $b = 1$  return  $f(x)$  2  $b\gets \S$  {0,1} 2 else return  $F(k,x)$  3  $f\gets \S$  Func[In,Out] 4  $st\gets \mathcal{A}_1^{O_F^y (\cdot)}()$  5  $b^{\prime}\gets A_{2}(st)$  6 return  $[b = b^{\prime}]$  Quantum  $\mathcal{O}_F^y (\sum_{x,t,z}\psi_{x,t,z}|x,t,z\rangle)$  : 1 Return state  $\sum_{x,t,z}\psi_{x,t,z}|x,t\oplus \mathcal{O}_F^y (x),z\rangle$

Figure 15: PRF security definition for a two-stage adversary  $\mathcal{A} = (\mathcal{A}_1, \mathcal{A}_2)$ ; if  $y = c$  then  $\mathcal{A}_1$  has classical access to the oracle  $\mathcal{O}_F^y(\cdot)$ , otherwise quantum access.

Definition 5 (Two-Stage Dual PRF Security). Let  $\lambda$  be the security parameter and let  $F: Keys \times \mathsf{In} \to \mathsf{Out}$  be a pseudorandom function. Furthermore, define  $F^{\mathsf{swap}}: \mathsf{In} \times Keys \to \mathsf{Out}$ . We say that  $F$  is a dual PRF if both  $F$  and  $F^{\mathsf{swap}}$  are pseudorandom functions.

We say that  $F$  is a  $X^y Z$ -secure dual pseudorandom function (dprf-sec) if for all QPT  $X^y Z$  adversaries  $\mathcal{A}$  the advantage function

$$
\mathsf {A d v} _ {F} ^ {\mathsf {d p r f - s e c}} (\mathcal {A}) = \max  \{\mathsf {A d v} _ {F} ^ {\mathsf {p r f - s e c}} (\mathcal {A}), \mathsf {A d v} _ {F ^ {\text {s w a p}}} ^ {\mathsf {p r f - s e c}} (\mathcal {A}) \}
$$

is negligible in the security parameter  $\lambda$ .