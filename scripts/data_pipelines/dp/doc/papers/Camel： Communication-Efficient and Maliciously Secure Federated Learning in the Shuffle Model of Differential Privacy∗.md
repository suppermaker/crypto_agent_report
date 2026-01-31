# Camel: Communication-Efficient and Maliciously Secure Federated Learning in the Shuffle Model of Differential Privacy*

Shuangqing Xu  
Harbin Institute of Technology, Shenzhen  
Shenzhen, China

Yifeng Zheng†  
Harbin Institute of Technology, Shenzhen  
Shenzhen, China

Zhongyun Hua†  
Harbin Institute of Technology, Shenzhen  
Shenzhen, China

# Abstract

Federated learning (FL) has rapidly become a compelling paradigm that enables multiple clients to jointly train a model by sharing only gradient updates for aggregation, without revealing their local private data. In order to protect the gradient updates which could also be privacy-sensitive, there has been a line of work studying local differential privacy (LDP) mechanisms to provide a formal privacy guarantee. With LDP mechanisms, clients locally perturb their gradient updates before sharing them out for aggregation. However, such approaches are known for greatly degrading the model utility, due to heavy noise addition. To enable a better privacy-utility trade-off, a recently emerging trend is to apply the shuffle model of DP in FL, which relies on an intermediate shuffling operation on the perturbed gradient updates to achieve privacy amplification. Following this trend, in this paper, we present Camel, a new communication-efficient and maliciously secure FL framework in the shuffle model of DP. Camel first departs from existing works by ambitiously supporting integrity check for the shuffle computation, achieving security against malicious adversary. Specifically, Camel builds on the trending cryptographic primitive of secret-shared shuffle, with custom techniques we develop for optimizing system-wide communication efficiency, and for lightweight integrity checks to harden the security of server-side computation. In addition, we also derive a significantly tighter bound on the privacy loss through analyzing the Renyi differential privacy (RDP) of the overall FL process. Extensive experiments demonstrate that Camel achieves better privacy-utility trade-offs than the state-of-the-art work, with promising performance.

# CCS Concepts

- Security and privacy  $\rightarrow$  Privacy-preserving protocols.

# Keywords

federated learning, differential privacy, secret sharing

# 1 Introduction

Federated learning (FL) has recently emerged as an appealing paradigm [36] that allows clients to jointly train a model by sharing gradient updates instead of their local data. However, recent works have shown that the shared gradient updates can still leak private information about clients' training datasets [54]. To mitigate this issue, differential privacy (DP) [17] has been widely incorporated within FL to provide a formal privacy guarantee.

Initially, DP is studied in the centralized context where a trusted server centrally collects raw training data from clients [1, 27, 50]. In contrast, the notion of local differential privacy (LDP) [29] is more appropriate for distributed learning [12, 48]. In the LDP setting, each client locally adds sufficient noise to its gradient update, and then sends the noisy gradient update to the untrusted server. Although LDP mechanisms offer more appealing privacy properties, they usually come with a significant sacrifice in model utility compared to centralized DP mechanisms [28].

Recently, there has emerged a new trend of applying the shuffle model [5, 19] of DP in distributed learning [18, 23, 24, 32] to enable a significantly better privacy-utility trade-off. In the shuffle model of DP, each client locally perturbs its message, and then sends it to a shuffler, which sits between the clients and the server. The shuffler, which is assumed not to collude with the server, randomly shuffles the noisy messages from clients and then forwards them to the server. In this way, the server in the shuffle model of DP cannot associate messages with clients. Such anonymity amplifies privacy in that less local noise is required for achieving the same privacy guarantee as LDP, thereby enabling a better privacy-utility trade-off. While previous works [18, 23, 24, 32] offer potential solutions for applying the shuffle model of DP in FL, they suffer from three key limitations as described below.

Firstly, all these works assume a shuffler that honestly shuffles the perturbed gradients from clients and forwards them to the server for model update. They do not support verifiability for the shuffle computation and thus would fail to provide integrity (as well as privacy) guarantees in the presence of a malicious shuffler that tampers with the shuffle computation. Secondly, for accounting for the overall privacy loss of repeated interactions in the training process, most existing works only characterize the approximate DP of each training iteration and utilize the advanced composition theorem [17] to quantify the privacy leakage of multiple iterations, which is known to be loose compared to the analytical results using Rényi differential privacy (RDP) [38]. Thirdly, most existing works only rely on the privacy amplification effect from shuffling, overlooking the integration with another strategy—subsampling—that can also benefit privacy amplification [3].

In light of the above, we present Camel, a new communication-efficient and maliciously secure FL framework in the shuffle model of DP. To achieve strong privacy amplification, Camel leverages the synergy of the strategies of both shuffling and subsampling. Regarding achieving privacy amplification by shuffling, Camel is designed to securely and efficiently realize the shuffle of (noisy) gradients from the clients, with robustness against malicious adversary.

Our starting point is to leverage a state-of-the-art secret-shared shuffle protocol [20] in the three-server honest-majority setting,

which outperforms conventional mixnet-based verifiable shuffle approaches [14, 49]. However, simply utilizing this protocol to shuffle (noisy) gradients in Camel still does not promise high efficiency, due to the communication bottleneck resulting from directly secret-sharing and (securely) shuffling the large-sized gradient vectors in FL. To tackle this efficiency challenge, our key insight is to delicately build on the widely used LDP mechanism in [16] for local gradient perturbation and losslessly compress a noisy high-dimensional gradient vector into a random seed and a sign bit. With our proposed mechanism for producing compressed noisy gradients at clients, Camel can have the secret-shared shuffle efficiently applied for small-sized random seeds and sign bits, rather than for high-dimensional noisy gradient vectors. This notably reduces both client-server and inter-server communication costs.

We then consider how to achieve security against a malicious server in Camel. It is noted that the protocol in [20] involves a verification mechanism to detect the misbehavior of a malicious server during the shuffle computation. However, we observe that it is vulnerable to the online selective failure attack as shown recently in [45]. This prevents us from directly using the verification mechanism in [20] to achieve malicious security for the shuffle computation. Additionally, it is worth noting that in Camel the servers not only need to perform the (secure) shuffle, but also to perform several post-shuffle operations, including sampling, decompression, and aggregation of (noisy) gradients. The integrity of these operations should also be ensured. Therefore, to achieve malicious security for the overall server-side computation in Camel, we devise a series of lightweight integrity checks for the secret-shared shuffle computation as well as the post-shuffle operations.

With the strategies of shuffling and subsampling adequately instantiated in Camel, we compose privacy amplification by shuffling theorem [5] and privacy amplification by subsampling theorem [3] to analyze the coupled privacy amplification and then obtain a tighter bound on the privacy loss on each FL iteration. By tightly composing all FL iterations using RDP and analyzing the RDP of the overall FL process, we derive a tighter bound on the total privacy loss compared to existing approximate DP bounds [18, 24].

We implement the protocols of Camel and empirically evaluate Camel's utility and efficiency on two widely-used real-world datasets (MNIST [30] and FMNIST [52]). The results demonstrate the significant performance advantage of our proposed noisy gradient compression mechanism over the baseline without compression. For example, for a single FL iteration on the FMNIST dataset, Camel reduces the system-wide communication cost (including client-server and inter-server communication) by  $20,029 \times$  and achieves an improvement of  $1,607 \times$  in server-side overall runtime. Compared to the state-of-the-art [24], Camel achieves better privacy-utility trade-offs. For example, as tested over the MNIST dataset, Camel achieves an accuracy of  $84.83\%$  while the work [24] attains  $78.69\%$  accuracy under the same budget of  $\varepsilon = 10$ .

We highlight our main contributions below:

- We present Camel, a new communication-efficient and maliciously secure FL framework in the shuffle model of DP, which delicately bridges the advancements in secure multi-party computation (MPC) and shuffle model of DP.

- We leverage the trending cryptographic primitive of secret-shared shuffle and introduce techniques for compressing gradients perturbed under LDP to optimize system-wide communication efficiency, and for lightweight integrity checks to harden the security of server-side computation.  
- We derive a significantly tighter bound on the privacy loss by analyzing the RDP of the overall FL process compared to existing approximate DP bounds.  
- We formally analyze the privacy, communication, convergence, and security of Camel. We implement and empirically evaluate Camel's utility and efficiency on two widely-used real-world datasets. The results demonstrate that Camel achieves better privacy-utility trade-offs than the state-of-the-art work, with promising performance.

The rest of this paper is organized as follows. Section 2 discusses the related work. Section 3 introduces some preliminaries. Section 4 gives the problem statement. Section 5 presents the detailed design of Camel. Section 6 provides the privacy (analytical bound), communication, and convergence analysis, followed by the experimental evaluation in Section 7. Section 8 discusses other new concepts and possible extensions. Section 9 concludes the whole paper.

# 2 Related Work

As a rigorous measure of information disclosure, differential privacy (DP) has been studied extensively for private learning in the centralized setting [1, 27, 50]. For example, Abadi et al. propose DP-SGD [1] to train models via differentially private stochastic gradient descent (SGD) with provably limited information leakage. Abadi et al. [1] also propose and use a stronger accounting method called moments accountant to obtain much tighter estimates of the privacy loss. However, this line of work assumes that the raw training data of clients is collected by a trusted server, a condition that is challenging to satisfy in real-world applications given the growing awareness of data privacy and increasingly strict data regulations.

On the other hand, there has been growing interests in applying LDP mechanisms in FL [12, 37, 48]. In the LDP framework, the gradients are locally perturbed by the clients with sufficient noise before they are collected by an untrusted server, but it is known for yielding low model utility [28]. For example, the work of Truex et al. [48] requires an overly large LDP-level privacy budget  $\varepsilon_0 = \alpha \cdot 2c \cdot 10^{\rho}$  with parameters  $\alpha = 1, c = 1, \rho = 10$  to achieve satisfactory utility performance [46].

Different from these works that solely rely on LDP mechanisms to protect individual gradients, Camel is designed to work under the recently emerging shuffle model of DP [5, 19]. In contrast to the LDP setting, the shuffle model of DP introduces a shuffler sitting between clients and the aggregation server to shuffle the perturbed messages from clients, achieving the privacy amplification effect. It has recently garnered substantial attention and been increasingly adopted in distributed learning [18, 23, 24, 32], due to its significantly better privacy-utility trade-off over LDP. In [18], Erlingsson et al. use the privacy amplification by shuffling theorem from [5] to amplify privacy per training iteration. They also apply the advanced composition theorem [17] to analyze the approximate DP of the overall training process. However, the advanced composition theorem is known to be loose for composition [1, 38]. Besides, although

Erlingsson et al. [18] propose to reduce communication cost by compressing the perturbed gradients at clients, they consider a setting where each client only has one data point, which is rarely seen in practice [24]. Compared to [18], the works [24, 32] consider a more practical setting where each client holds multiple data points. Among them, the work of Liu et al. [32] lets clients locally perturb the gradients and then directly forward the full-precision gradients to the shuffler, which is not communication-efficient. Besides, the work of [32] also naively utilizes the advanced composition theorem to characterize the approximate DP of the training process.

The state-of-the-art work that is most related to ours is [24], which proposes a communication-efficient noisy gradient compression mechanism by firstly perturbing a gradient using Duchi et al.'s LDP mechanism [16] and then compressing the perturbed gradient using the non-private compression mechanism from [35]. However, the compression method used in [24] is not lossless and introduces errors after compression. Besides, although the work of [24] composes privacy amplification by shuffling with privacy amplification by subsampling to amplify the privacy at each FL iteration, it simply characterizes the approximate DP of the proposed FL process. The follow-up work in [23] analyzes the RDP of the whole training process and derives a significantly tighter bound compared to approximate DP (using advanced composition theorem). However, the work in [23] is limited to and analyzed for a specialized scenario where each client only has one data point, which allows for straightforward uniform sampling of gradients and the direct use of existing subsampling amplification results. In contrast, our work considers practically each client holding multiple data points, requiring a more sophisticated sampling process and a different privacy analysis, i.e., we cannot directly use existing amplification results as in the work [23]. We also notice that the recent work of [25] analyzes the RDP of the shuffle model. However, it only considers privacy amplification by shuffling in deriving the RDP bound, without incorporating privacy amplification by subsampling. Besides, similar to [23], the work of [25] considers each client only holding one data point.

In addition, we note that all existing works on applying the shuffle model of DP in distributed learning assume a shuffler that honestly executes the shuffle. So they would fail to provide integrity and privacy guarantees in case that the shuffling computation is not correctly conducted. Camel largely departs from existing works [18, 23, 24, 32] in that it (1) eliminates the reliance on an honest shuffler and provides malicious security leveraging advancements in MPC, where the integrity of server-side computation can be efficiently checked, (2) is communication-efficient and supports the more practical FL setting that each client holds multiple data points, and (3) composes privacy amplification by shuffling with privacy amplification by subsampling to achieve a stronger amplification effect at each FL iteration, and analyzes the RDP of the overall FL process to derive a tighter bound through RDP composition.

We note that there is an orthogonal line of work [2, 28] that combines the secure aggregation technique [8] and DP to train differentially private models in FL. This line of work relies on the use of secure aggregation to support summation of individual perturbed gradient updates of clients, enabling the server to only learn the aggregated noisy gradient updates. In particular, this kind of

approach allows small local noise to be added at a volume insufficient for a meaningful LDP guarantee. However, when aggregated, the noise is sufficient to ensure a meaningful DP guarantee. As the secure aggregation technique does not allow extra operations on the masked noisy individual gradient updates (i.e., they can only be simply added up to produce an aggregated result), it hinders system-wide communication efficiency optimization for FL (e.g., through gradient compression as in Camel, which requires decompression before aggregation). This poses a barrier to simultaneously balancing privacy, utility, and efficiency for FL. Different from this orthogonal line of work, Camel follows the emerging shuffle model of DP, and shows how communication efficiency can be substantially optimized via customized gradient compression techniques for FL in this new setting. We demonstrate in Section 7.4 the prominent advantage of Camel in communication efficiency compared to the approach combining secure aggregation and DP. In addition, we note that the trending shuffle model of DP under which Camel operates can also provide support for flexibly enforcing custom aggregation rules to cater for different needs, as compared to the approach combining secure aggregation and DP (which does not allow computation before aggregation). For example, Byzantine-robust aggregation rules [34] may require custom computation on the individual gradient updates so as to combat adversarial attacks on the training process. And this is hard to be implemented with FL adopting the approach combining secure aggregation and DP.

# 3 Preliminaries

# 3.1 Notations

We denote by  $[n]$  the set  $\{1, \dots, n\}$  for  $n \in \mathbb{N}$ .  $s \stackrel{\$}{\leftarrow} \mathbb{Z}_p$  denotes that  $s$  is uniformly randomly sampled from a finite field  $\mathbb{Z}_p$ . || denotes string concatenation, and for a string  $s$ , we use  $s[i, j]$  to represent the substring of  $s$  spanning from the  $i$ -th bit to the  $j$ -th bit. We use boldface letters such as  $\pmb{v}$  to represent vectors.  $\| \pmb{v} \|_2$  represents the  $\ell_2$ -norm of  $\pmb{v}$ . For a vector  $\pmb{v} = (v_{1}, \dots, v_{N})$  and a permutation  $\pi: \mathbb{Z}_N \to \mathbb{Z}_N$ , we denote  $\pi(v)$  as the permuted vector  $(v_{\pi(1)}, \dots, v_{\pi(N)})$ .

# 3.2 Differential Privacy

This section gives essential definitions and properties related to differential privacy (DP). In central differential privacy (CDP), a trusted server collects users' raw data and applies a private mechanism. Define two datasets  $\mathcal{D} = \{d_1, \ldots, d_n\}$  and  $\mathcal{D}' = \{d_1', \ldots, d_n'\}$  (each comprises  $n$  data points from  $\mathcal{X}$ ) as neighboring datasets if they differ in one data point, i.e., there exists an  $i \in [n]$  such that  $d_i \neq d_i'$  and for every  $j \in [n], j \neq i$ , we have  $d_j = d_j'$ . Then, CDP is defined as follows.

Definition 1. (Central Differential Privacy -  $(\varepsilon, \delta)$ -DP [17]). A randomized mechanism  $\mathcal{M} \colon \mathcal{X}^n \to \mathcal{Y}$  satisfies  $(\varepsilon, \delta)$ -DP if for any two neighboring datasets  $\mathcal{D}, \mathcal{D}' \in \mathcal{X}^n$  and for any subset of outputs  $S \subseteq \mathcal{Y}$  it holds that

$$
\Pr [ \mathcal {M} (\mathcal {D}) \in \mathcal {S} ] \leqslant e ^ {\varepsilon} \Pr [ \mathcal {M} (\mathcal {D} ^ {\prime}) \in \mathcal {S} ] + \delta .
$$

In comparison, local differential privacy (LDP) does not rely on a trusted server, as raw data is locally perturbed before collection. The formal definition of LDP with privacy level  $\varepsilon_0$  follows.

Definition 2. (Local Differential Privacy -  $\varepsilon_0$ -LDP [29]). A mechanism  $\mathcal{R}: \mathcal{X} \to \mathcal{Y}$  satisfies  $\varepsilon_0$ -LDP if for any two inputs  $d, d' \in \mathcal{X}$  and any subset of outputs  $S \subseteq \mathcal{Y}$ , we have

$$
\Pr \left[ \mathcal {R} (d) \in S \right] \leqslant e ^ {\varepsilon_ {0}} \Pr \left[ \mathcal {R} \left(d ^ {\prime}\right) \in S \right].
$$

To tightly track the privacy loss when composing multiple private mechanisms, we also introduce the notion of Rényi differential privacy (RDP) [38] as a generalization of differential privacy.

Definition 3. (Rényi Differential Privacy -  $(\lambda, \varepsilon(\lambda))$ -RDP [25, 38]). A randomized mechanism  $\mathcal{M} \colon \mathcal{X}^n \to \mathcal{Y}$  satisfies  $(\lambda, \varepsilon(\lambda))$ -RDP if for any two neighboring datasets  $\mathcal{D}, \mathcal{D}' \in \mathcal{X}^n$ , we have

$$
D _ {\lambda} \left(\mathcal {M} (\mathcal {D}) \| \mathcal {M} \left(\mathcal {D} ^ {\prime}\right)\right) \leqslant \varepsilon (\lambda),
$$

where  $D_{\lambda}(P\| Q)$  is the  $\lambda$ -Rényi divergence between two probability distributions  $P$  and  $Q$  and is given by

$$
D _ {\lambda} (P \| Q) \triangleq \frac {1}{\lambda - 1} \log \left(\mathbb {E} _ {x \sim Q} \left[ \left(\frac {P (x)}{Q (x)}\right) ^ {\lambda} \right]\right).
$$

The main advantage of RDP compared to other DP notions lies in its composition property, which is highlighted as follows.

Lemma 1. (Adaptive Composition of RDP [38]). Let  $\mathcal{M}_1: \mathcal{D} \to \mathcal{R}_1$  be a mechanism satisfying  $(\lambda, \varepsilon_1(\lambda))$ -RDP and  $\mathcal{M}_2: \mathcal{D} \times \mathcal{R}_1 \to \mathcal{R}_2$  be a mechanism satisfying  $(\lambda, \varepsilon_2(\lambda))$ -RDP. Define their combination  $\mathcal{M}_{1,2}: \mathcal{D} \to \mathcal{R}_2$  by  $\mathcal{M}_{1,2}(\mathcal{D}) = \mathcal{M}_2(\mathcal{D}, \mathcal{M}_1(\mathcal{D}))$ . Then  $\mathcal{M}_{1,2}$  satisfies  $(\lambda, \varepsilon_1(\lambda) + \varepsilon_2(\lambda))$ -RDP.

Although our primary goal is to analyze the RDP of FL in the shuffle model, we also care about the more meaningful notion of  $(\varepsilon, \delta)$ -DP. To convert  $(\lambda, \varepsilon(\lambda))$ -RDP to  $(\varepsilon, \delta)$ -DP, we can use the state-of-the-art conversion lemma as follows.

Lemma 2. (From RDP to DP [4, 11]). If a randomized mechanism  $\mathcal{M}$  is  $(\lambda, \varepsilon(\lambda))$ -RDP, then the mechanism is also  $(\varepsilon, \delta)$ -DP, where  $\varepsilon$  is defined as below for a given  $\delta \in (0,1)$ :

$$
\varepsilon = \min  _ {\lambda} \left(\varepsilon (\lambda) + \frac {\log (1 / \delta) + (\lambda - 1) \log (1 - 1 / \lambda) - \log (\lambda)}{\lambda - 1}\right).
$$

# 3.3 Additive Secret Sharing

Given a private value  $x \in \mathbb{Z}_p$ , the 2-out-of-2 additive secret sharing (ASS) [39] splits it into two secret shares  $\langle x \rangle_1$  and  $\langle x \rangle_2 \in \mathbb{Z}_p$  such that  $x = \langle x \rangle_1 + \langle x \rangle_2 \mod p$ . The secret shares are held by two parties  $\mathcal{P}_1$  and  $\mathcal{P}_2$ , respectively. Such a sharing of  $x$  is denoted as  $\llbracket x \rrbracket$ . Note that secure computation with such secret shares works in  $\mathbb{Z}_p$ . For ease of presentation, we will omit the modulo operation in the subsequent description of secret sharing-based operations.

The basic operations related to additive secret sharing are as follows. (1) Reconstruction. To reconstruct  $(\operatorname{Rec}(\cdot))$  a sharing  $[x]$ ,  $\mathcal{P}_1$  sends  $\langle x\rangle_1$  to  $\mathcal{P}_2$ , and  $\mathcal{P}_2$  sends  $\langle x\rangle_2$  to  $\mathcal{P}_1$ . Both  $\mathcal{P}_1$  and  $\mathcal{P}_2$  compute and obtain  $x = \langle x\rangle_1 + \langle x\rangle_2$ . (2) Addition/subtraction. Addition/subtraction of secret-shared values can be completed by party  $\mathcal{P}_i$  non-interactively for  $i\in \{1,2\}$ : To securely compute  $[z] = [x\pm y]$ , each party  $\mathcal{P}_i$  locally computes  $\langle z\rangle_i = \langle x\rangle_i\pm \langle y\rangle_i$ . (3) Multiplication. Multiplication of two secret-shared values is computed using Beaver triples [7]. A Beaver triple is a multiplication triple  $(a,b,c)$  secret-shared among  $\mathcal{P}_1$  and  $\mathcal{P}_2$ , where  $a,b$  are uniformly random values in  $\mathbb{Z}_p$  and  $c = ab$ . In practice, we can let Beaver triples be generated in advance by a third party [42] and

![](images/cf9f4d4943beb62fe127bc628b96799b817a679adb74257c36898ff24bd3f763.jpg)  
Figure 1: The system model of Camel.

distributed to  $\mathcal{P}_1$  and  $\mathcal{P}_2$ . To multiply two secret-shared values  $[x]$  and  $[y]$ , each party  $\mathcal{P}_i$  first locally computes  $\langle e\rangle_i = \langle x\rangle_i - \langle a\rangle_i$  and  $\langle f\rangle_i = \langle y\rangle_i - \langle b\rangle_i$  for  $i\in \{1,2\}$ . Then both parties reconstruct  $e$  and  $f$ . Finally, each party  $\mathcal{P}_i$  proceeds to compute  $\langle x\cdot y\rangle_i = (i - 1)\cdot e\cdot f + f\cdot \langle a\rangle_i + e\cdot \langle b\rangle_i + \langle c\rangle_i$  for  $i\in \{1,2\}$ .

# 4 Problem Statement

# 4.1 System Model

Fig. 1 illustrates Camel's system model. Camel's design leverages an emerging distributed trust setting where three servers deployed in separate trust domains, each denoted by  $S_{i}$  for  $i \in \{1,2,3\}$ , collaboratively provide the FL service for the clients holding local datasets. The adoption of such setting has also appeared recently in works on FL [21, 41, 47] as well as in other secure systems and applications [15, 20, 45]. For simplicity of presentation, we will denote the three servers  $S_{1}, S_{2}$ , and  $S_{3}$  collectively as  $S_{\{1,2,3\}}$ .

From a high-level point of view, each training iteration of Camel starts with each client locally computing the gradient for each local data point. Next, each client needs to adequately perturb its gradients under LDP before forwarding them to the servers. Considering that the large sizes of gradients can lead to a communication bottleneck for FL, we introduce a noisy gradient compression mechanism run by the clients locally to compress the noisy gradients. The compressed noisy gradients are then sent to the servers, which collaboratively perform a tailored secure shuffle on the received gradients to achieve privacy amplification by shuffling. It is important to note that it is the compressed gradients that get securely shuffled in Camel. Finally, these gradients are decompressed and integrated into the global model.

# 4.2 Threat Model and Security Guarantees

Camel is focused on providing privacy protection for the clients, and we consider the threats primarily from the servers. Like prior works under the three-server setting [20, 40], we assume a noncolluding and honest-majority threat model. That is, we assume that each of  $S_{\{1,2,3\}}$  may individually try to deduce private information during the protocol execution, and at most one of the three servers will maliciously deviate from the protocol specification.

In Camel, the individual gradients are locally perturbed by the clients satisfying  $\varepsilon_0$ -LDP. The servers can only view the shuffled noisy gradients and cannot learn which client sends which gradient. That is, no server could learn the permutation used for shuffling the compressed noisy gradients. Moreover, the integrity of the

computation regarding the shuffle, sampling, decompression, and aggregation can be checked. Specifically, if there exists a malicious server attempting to tamper with the integrity of the related computation, Camel will detect the malicious behavior and output abort.

# 5 The Design of Camel

# 5.1 Overview

Camel is aimed at enabling communication-efficient and private FL services in the shuffle model of DP, with security against a maliciously acting server. We note that when the shuffle operation is adequately instantiated, Camel can enjoy the benefit of privacy amplification provided by shuffling. In the meantime, we observe that the sampling of gradients can also be beneficial to privacy amplification [3, 23, 24]. Hence, Camel also integrates the strategy of gradient sampling so as to achieve stronger privacy amplification. Inspired by [24], Camel conducts gradient sampling at both the client-side and the server-side.

Next, we consider how to have an efficient and secure realization of the core shuffle computation with robustness against a malicious server in Camel. At first glance, it seems that traditional mixnet-based methods [14, 49] could be used, where a set of servers take turns to perform a verifiable shuffle of data. However, such approaches are expensive due to the computation of a verifiable shuffle at each server [20], making it not a promising choice for building Camel efficiently. We observe that a recent trend for secure shuffle with better efficiency is to build on lightweight secret sharing techniques and have a set of servers collaboratively and securely shuffle secret-shared data [13, 20, 45].

Our starting point is to leverage a state-of-the-art secret-shared shuffle protocol in the three-server setting from [20]. This protocol allows three servers to jointly perform a shuffle of secret-shared data so that no server learns anything about the permutation used to shuffle data. However, simply adopting this protocol in Camel to shuffle the gradients (perturbed under a LDP mechanism) from the clients would still suffer from inefficiency. This is because the servers would need to routinely exchange information whose size depends on the gradients' sizes to perform the secret-shared shuffle. Since gradients are typically high-dimensional vectors in FL, directly secret-sharing (noisy) gradients for the shuffle would incur high performance overhead.

To overcome this efficiency challenge, our key insight is to have the servers perform a secret-shared shuffle of compressed noisy gradients, rather than raw noisy gradients. This requires the development of solution that can simultaneously perturb (as per LDP) and compress the clients' gradients, so that the compressed noisy gradients can be suitably used in the secure shuffle computation. To meet this requirement, our key idea is to delicately build on the widely-popular LDP mechanism of [16]—referred to as DJW18 in this paper—for local gradient perturbation and losslessly compress a noisy high-dimensional gradient vector from this LDP mechanism using simply a random seed and a sign bit. As per our custom design, each client can just secret-share compressed noisy gradients and the servers work over them to perform the secure shuffle. By reducing the secret-shared shuffle of high-dimensional noisy gradient vectors to compressed noisy gradients simply consisting of

small-sized random seeds and sign bits, we manage to substantially diminish both client-server and inter-server communication costs.

On the security side, we note that the protocol in [20] provides a verification mechanism to harden the security in the presence of a malicious server. Specifically, it appends MACs to the data to be shuffled, and adds a series of integrity checks performed by the servers during the shuffle computation. A malicious server trying to tamper with the shuffling process will be detected. However, as shown by the recent work in [45], the verification mechanism in [20] is vulnerable to online selective failure attacks, which result in a non-random shuffle in the view of a malicious server. Simply following the verification mechanism of [20] thus would make the privacy amplification by shuffling theorem problematic for use in Camel. Therefore, we follow the general idea of MAC-based verification in [20], but instead develop a new series of lightweight integrity checks so as to ensure the security of the shuffle computation in the presence of a malicious server, with the online selective failure attacks taken into account. Additionally, it is noted that in Camel the servers need to perform not only the secret-shared shuffle, but also a set of post-shuffle operations including sampling, decompression, and aggregation of (noisy) gradients. We also show to perform integrity checks for these operations, and thus deliver a complete solution for maliciously secure computation at the server-side.

In what follows, we first design a noisy gradient compression mechanism (Section 5.2) in which clients locally perturb and losslessly compress gradients under LDP. Based on this mechanism, we introduce a basic construction (Section 5.3) for communication-efficient and private FL in the shuffle model of DP. Our basic construction involves the secure shuffling and sampling of gradients to achieve composed privacy amplification effects, with semi-honest servers assumed. We then show how to extend the basic construction to provide malicious security when at least two servers are honest and arrive at Camel.

# 5.2 Noisy Gradient Compression under LDP

We first introduce how to perturb and losslessly compress a gradient via our proposed NoisyGradCmpr mechanism, which inputs a gradient (treated as a  $d$ -dimensional vector) and LDP level  $\varepsilon_0$ , and outputs a compressed vector that satisfies  $\varepsilon_0$ -LDP. As will be shown in our complete protocol of FL (Section 5.3 and 5.4), NoisyGradCmpr can be integrated into the training process to perturb and compress each gradient at the client, thus facilitating communication-efficient federated model training.

At a high level, NoisyGradCmpr builds upon the widely adopted LDP mechanism DJW18 [16], yet introduces a novel approach by employing a PRG to losslessly compress the output perturbed vector. In DJW18, simply put, a perturbed vector is generated by creating a random vector  $\pmb{v}$  and calculating a sign bit  $sgn$  based on  $\pmb{v}$  and the input vector  $\pmb{x}$ . The perturbed vector is output as  $sgn\cdot v$ ; for more details, refer to [16, 18, 24]. Our key observation is that generating  $\pmb{v}$  from a random seed and only transmitting the compressed noisy vector (comprising a random seed and a sign bit) to servers could significantly reduce the client-server communication cost [18]. Moreover, servers could perform a secret-shared shuffle on the compressed noisy gradients, further reducing the inter-server communication cost associated with secret sharing.

Algorithm 1 Perturbing and Compressing A Vector under LDP (NoisyGradCmpr)  
Input: LDP level \(\varepsilon_0\) , a vector \(\pmb{x}\) clipped to \(\ell_{2}\) -norm bound \(L\)   
Output: A compressed vector \(\pmb{r}\) that satisfies \(\varepsilon_0\) -LDP.   
1: Compute \(\overline{\boldsymbol{x}}\gets \left\{ \begin{array}{ll}L\cdot \frac{\boldsymbol{x}}{\|\boldsymbol{x}\|_2} & \text{with probability}\frac{1}{2} +\frac{\|\boldsymbol{x}\|_2}{2L},\\ -L\cdot \frac{\boldsymbol{x}}{\|\boldsymbol{x}\|_2} & \text{otherwise}. \end{array} \right.\)   
2: Sample \(U\sim\) Bernoulli( \(\frac{e^{\varepsilon_0}}{e^{\varepsilon_0} + 1})\) . \(\triangleright U = 1\) with probability \(\frac{e^{\varepsilon_0}}{e^{\varepsilon_0} + 1}\) otherwise \(U = 0\)   
3: s \\( Zp.   
4: \(\hat{s}\gets \mathrm{PRG}(s)\) . Use the seed s and a PRG to generated a sequence of de bits.   
5: Expand s into a d-dimensional vector v, where each dimension is sequentially represented using e bits from \(\hat{s}\) ..   
\(\pmb {v}\gets \left[ \begin{array}{c}\mathsf{Encode}(\hat{s}[1,e])\\ \mathsf{Encode}(\hat{s}[e + 1,2e])\\ \vdots \\ \mathsf{Encode}(\hat{s} [(d - 1)\cdot e + 1,de]) \end{array} \right]\)   
6: if \(\langle v,x\rangle < 0\) then   
7: \(\pmb {v}\gets -\pmb{v}\)   
8: end if   
9: sgn \(\leftarrow 2U - 1\) . Calculate the sign of the perturbed vector   
10: r← sgn||s. Concatenate the sign and seed

Algorithm 1 outlines how to locally perturb a vector and utilizes a PRG to compress the perturbed vector. Algorithm 2 describes the decompression of a noisy vector, coupled with Algorithm 1.

Apart from the substantial reduction in communication cost achieved by our proposed method, our proposed NoisyGradCmpr also possesses the following properties.

Lemma 3. Our NoisyGradCmpr presented in Algorithm 1, when used in couple with NoisyGradDcmp presented in Algorithm 2, achieves lossless compression, is unbiased, guarantees  $\varepsilon_0$ -LDP, and ensures that the decompressed vector has bounded variance. Specifically, for every  $x \in \mathcal{B}_2^d(L)$ , where  $\mathcal{B}_2^d(L) = \left\{ x \in \mathbb{R}^d : \|x\|_2 \leqslant L \right\}$  denotes the  $\ell_2$ -norm ball of radius  $L$ , we have  $\mathbb{E}[R(x)] = x$  and

$$
\mathbb {E} \| R (\boldsymbol {x}) - \boldsymbol {x} \| _ {2} ^ {2} \leqslant L ^ {2} d \left(\frac {3 \sqrt {\pi}}{4} \frac {e ^ {\varepsilon_ {0}} + 1}{e ^ {\varepsilon_ {0}} - 1}\right) ^ {2},
$$

where  $R(\cdot) = \text{NoisyGradDcmp}(\text{NoisyGradCmpr}(\cdot))$ .

We provide the proof of Lemma 3 in Appendix A. Note that Lemma 3 indicates that our mechanism NoisyGradCmpr provides a gradient with  $\varepsilon_0$ -LDP guarantee. Later in this paper, we will show that the (compressed) noisy gradients will be shuffled and sampled, and the  $\varepsilon_0$ -LDP guarantee can be amplified through composing privacy amplification by shuffling and privacy amplification by subsampling. This results in a tighter bound on privacy loss for each iteration (see Section 6 for a more detailed analysis).

Algorithm 2 Decompressing A Compressed Noisy Vector (NoisyGradDcmp)  
Input: A vector  $\pmb{r}$  compressed by NoisyGradCmpr with LDP level  $\varepsilon_0, \ell_2$ -norm bound  $L$ .  
Output: A decompressed vector  $\pmb{x} \in \mathbb{R}^d$  that satisfies  $\varepsilon_0$ -LDP.  
1:  $(sgn, s) \gets r$ .  
2:  $\hat{s} \gets \mathrm{PRG}(s)$ .  
3:  $\pmb{v} \xleftarrow{\text{expand}} \hat{s}$ .  
4:  $\overline{v} \gets \frac{v}{\|v\|_2}$ .  
5:  $M \gets L\frac{\sqrt{\pi}}{2} \frac{d\Gamma\left(\frac{d-1}{2}+1\right)}{\Gamma\left(\frac{d}{2}+1\right)} \frac{e^{\varepsilon_0+1}}{e^{\varepsilon_0-1}}$ .  
6:  $\pmb{x} \gets sgn \cdot M \cdot \overline{v}$ .

# 5.3 Communication-Efficient FL in the Shuffle Model of DP with Semi-Honest Security

In this section, we introduce our basic construction for federated model training in the shuffle model of DP, which considers a semihonest adversary setting. Algorithm 3 presents our basic construction, which bridges our proposed noisy gradient compression scheme NoisyGradCmpr and the secret-shared shuffle protocol. We will show how to extend our basic construction for achieving malicious security later in Section 5.4.

At the beginning, a global model  $\theta_0$  is required to be initialized on the server side. Since our basic construction considers semi-honest servers, the initialization can be done by any server. For simplicity, we assign the initialization of  $\theta_0$  to  $S_{1}$ . Thus  $S_{1}$  initializes and broadcasts  $\theta_0$  to each client  $C_i$  for  $i\in [n]$ . Recall from Section 5.1, the client-side sampling of gradients, together with server-side gradient sampling, enables an additional privacy amplification effect (via subsampling [3]) apart from privacy amplification by shuffling. To achieve such additional privacy amplification, inspired by the sampling strategy from [24], we let  $C_i$  uniformly sample a subset  $\mathcal{U}_i$  of  $s$  data points and compute gradients for the sampled data points at the beginning of each training iteration. The server-side gradient sampling will be shown later in this section.

Next, each client  $C_i$  clips the gradient  $\nabla_{\theta_t} \ell(\theta_t, x_{ij})$  for each data point  $j \in \mathcal{U}_i$  using clipping parameter  $L$  to bound the  $\ell_2$ -norm of the gradient. Here,  $\ell(\theta_t, \cdot)$  is a loss function. Then  $C_i$  applies our proposed noisy gradient compression mechanism NoisyGradCmpr to perturb and compress each (sampled) gradient. At the end of the local process,  $C_i$  obtains a set of  $s$  compressed noisy gradients, each comprising a random seed and a sign bit, satisfying  $\varepsilon_0$ -LDP.

After that,  $C_i$  splits the compressed noisy gradients into two shares and distributes them among  $S_{\{1,2\}}$ . Thus,  $S_{\{1,2\}}$  hold a length-  $N$  vector  $[[x]] = [[\{\pmb{r}_{1j}^t\}_{j \in \mathcal{U}_1}, \{\pmb{r}_{2j}^t\}_{j \in \mathcal{U}_2}, \dots, \{\pmb{r}_{nj}^t\}_{j \in \mathcal{U}_n})]]$ , comprising  $ns$  secret-shared compressed noisy gradients ( $N = ns$ ). Then  $S_{\{1,2,3\}}$  collaboratively shuffle  $[[x]]$ , which enables a privacy amplification effect by shuffling [5].

We adapt the secret-shared shuffle protocol [20] in Camel to instantiate the secure shuffle computation (denoted as SecShuffle) as follows. To securely shuffle  $\llbracket x\rrbracket$ ,  $S_{3}$  needs to interact with  $S_{\{1,2\}}$  to generate the correlations required for performing a secret-shared shuffle in advance. Specifically,  $S_{1}$  chooses a random seed and expands it to obtain  $\pi_1, a_2', b_2$ , where  $\pi_1: \mathbb{Z}_N \to \mathbb{Z}_N$  is a random

permutation and  $\pmb{a}_2^{\prime},\pmb{b}_2$  are length-  $N$  random vectors. Next,  $S_{1}$  sends the seed to  $S_{3}$ , which then expands it to recover the same values. Similarly,  $S_{2}$  chooses a random seed, expands it to obtain  $\pi_2,\pmb {a}_1$ , and sends this seed to  $S_{3}$ . We can significantly reduce communication costs by transmitting only the relevant seeds to  $S_{3}$ . Note that since  $S_{3}$  learns the permutations  $\pi_1,\pi_2$  used by  $S_{\{1,2\}}$  we follow [20] to additionally have  $S_{\{1,2\}}$  pre-share a permutation  $\pi_{12}$  and apply it to  $[[x]]$  to get a locally permuted vector  $[[\hat{x}]]$ . Upon expanding the received seeds to retrieve the values,  $S_{3}$  calculates a vector  $\Delta = \pi_2(\pi_1(\pmb {a}_1) + \pmb {a}_2^{\prime}) - \pmb {b}_2$  and sends it to  $S_{2}$ . This completes the offline phase of the secret-shared shuffle.

The online phase of the secret-shared shuffle proceeds as follows: Firstly,  $S_{2}$  masks its input share  $\langle \hat{x} \rangle_{2}$  using  $a_{1}$  and sends  $z_{2} \gets \langle \hat{x} \rangle_{2} - a_{1}$  to  $S_{1}$ . Secondly,  $S_{1}$  sets its output to be  $\langle y \rangle_{1} \gets b_{2}$  and sends  $z_{1} \gets \pi_{1}(z_{2} + \langle \hat{x} \rangle_{1}) - a_{2}'$  to  $S_{2}$ . Finally,  $S_{2}$  sets its output to be  $\langle y \rangle_{2} \gets \pi_{2}(z_{1}) + \Delta$ .

The correctness of the secret-shared shuffle is as follows:

$$
\begin{array}{l} \langle \boldsymbol {y} \rangle_ {1} + \langle \boldsymbol {y} \rangle_ {2} = \pi_ {2} (\boldsymbol {z} _ {1}) + \Delta_ {2} + \boldsymbol {b} _ {2} \\ = \pi_ {2} \left(\pi_ {1} \left(z _ {2} + \langle \hat {x} \rangle_ {1}\right) - a _ {2} ^ {\prime}\right) + \pi_ {2} \left(\pi_ {1} \left(a _ {1}\right) + a _ {2} ^ {\prime}\right) \\ = \pi_ {2} \left(\pi_ {1} \left(\langle \hat {\boldsymbol {x}} \rangle_ {2} - \boldsymbol {a} _ {1} + \langle \hat {\boldsymbol {x}} \rangle_ {1}\right) + \pi_ {2} \left(\pi_ {1} (\boldsymbol {a} _ {1})\right)\right) \\ = \pi_ {2} \left(\pi_ {1} (\hat {\mathbf {x}})\right) \\ = \pi_ {2} \left(\pi_ {1} \left(\pi_ {1 2} (\boldsymbol {x})\right)\right). \\ \end{array}
$$

Here, no single server could view all three permutations  $\pi_1, \pi_2, \pi_{12}$ . Specifically,  $S_1$  has  $\pi_1, \pi_{12}$ ,  $S_2$  has  $\pi_2, \pi_{12}$ , and  $S_3$  has  $\pi_1, \pi_2$ .

To achieve additional privacy amplification via subsampling, sampling of shuffled (compressed noisy) gradients after the secure shuffle is conducted once again at the server side. Inspired by the sampling strategy in [24], we set  $B = ks$  ( $k \in [n]$ ) for analyzing the privacy amplification effect. Such sampling can be securely achieved by  $S_{\{1,2\}}$ , which reconstruct the first  $B$  elements out of the  $N$  (shuffled) compressed noisy gradients by disclosing each other the corresponding secret shares. These  $B$  compressed noisy gradients can be regarded as uniformly sampled from the initial set of  $N$  secret-shared compressed noisy gradients, given that the permutations used in the secret-shared shuffle are uniformly random.

After secure sampling, these compressed noisy gradients are required to be decompressed, and then integrated to update the global model  $\theta_{t}$  at the  $t$ -th iteration. Given that we are operating under the assumption of a semi-honest adversary setting in our basic construction, the computations involving gradient decompression, aggregation, and global model update (line 18 - 21) can be assigned to either  $S_{1}$  or  $S_{2}$ . Since we have already let  $S_{1}$  initialize the global model at the beginning, we can assign these computations to  $S_{1}$ .

# 5.4 Achieving Malicious Security

In our basic construction described in Section 5.3, we have assumed a semi-honest adversary setting. To offer an integrity guarantee against the malicious adversary defined in Section 4.2, we need to have integrity checks for the following operations: (1) shuffle, (2) sampling, (3) decompression, and (4) aggregation of the noisy gradients. Specifically, if a malicious server attempts to deviate from the protocol during these operations, the honest servers will detect this misbehavior and output abort. We present how Camel guarantees integrity in the presence of a malicious server as follows.

Algorithm 3 Our Basic Construction for Communication-Efficient Secure FL in the Shuffle Model of DP  
Input: Each client  $C_i$  holds a local dataset  $\mathcal{D}_i$  for  $i\in [n]$    
Output:  $S_{1}$  and each client  $C_i$  obtain a global model  $\theta$  that satisfies  $(\varepsilon ,\delta)$  -DP for  $i\in [n]$    
1:  $S_{1}$  initializes:  $\theta_0\in G$    
2: for  $t\in [T]$  do   
3: // Client local process:   
4: for each client  $C_i$  do   
5:  $C_i$  chooses uniformly at random a set  $\mathcal{U}_i$  of s data points.   
6: for data point  $j\in \mathcal{U}_i$  do   
7:  $\mathbf{g}_{ij}^{t}\gets \nabla_{\theta_{t}}\ell (\theta_{t},x_{ij})$    
8:  $\tilde{\mathbf{g}}_{ij}^{t}\gets \mathbf{g}_{ij}^{t} / \max \left\{1,\frac{\|\mathbf{g}_{ij}^{t}\|_{2}}{L}\right\}$    
9:  $r_{ij}^{t}\gets \mathrm{NoisyGradCmpr}(\tilde{\mathbf{g}}_{ij}^{t}).\quad \triangleright \mathrm{Noisy gradient compression under LDP.}$    
10: end for   
11:  $C_i$  splits compressed gradients  $\{\pmb {r}_i^t\}_{j\in \mathcal{U}_i}$  into two shares and distributes them among  $S_{1}$  and  $S_{2}$    
12: end for   
13: // Server-side computation:   
14:  $[\underline{x} ]\ll \ll \left(\left\{\pmb {r}_{1j}^{t}\right\}_{j\in \mathcal{U}_{1}},\left\{\pmb {r}_{2j}^{t}\right\}_{j\in \mathcal{U}_{2}},\dots ,\left\{\pmb {r}_{nj}^{t}\right\}_{j\in \mathcal{U}_{n}}\right)]$    
15:  $[\pi (\pmb {x})]\ll \mathrm{SecShuffle}([x])$  .  $\triangleright$  Secret-shared shuffle of  $N = ns$  compressed noisy gradients.   
16:  $\{\pmb {r}_i\}_{i\in [B]}\stackrel {\mathrm{sample}}{\longleftrightarrow}\mathrm{Rec}([\pi (\pmb {x})])$  .  $\triangleright$  Reconstruct and sample the first  $B = ks$  shuffled compressed gradients.   
17: for  $i\in [B]$  do   
18:  $\mathbf{g}_i\gets \mathrm{NoisyGradDcmp}(\boldsymbol {r}_i)$  .  $\triangleright$  Decompression.   
19: end for   
20:  $\overline{\mathbf{g}}^t\gets \frac{\sum_{i = 1}^B\mathbf{g}_i}{B}$    
21:  $\theta_{t + 1}\gets \prod_{G}\left(\theta_{t} - \eta_{t}\overline{\mathbf{g}}^{t}\right)$    
22: end for

At a high level, regarding verifying the correctness of a secret-shared shuffle, we follow [20] to adopt the (post-shuffle) blind MAC verification scheme. In particular, we have each (compressed noisy) gradient locally MACed with a key before the secret-shared shuffle. The MAC and the key are then (securely) shuffled together with this gradient. After shuffling, the shuffled MACs could be blindly verified in a batch in the secret sharing domain.

However, we also notice that the recent work [45] highlights the vulnerability of solely relying on a post-shuffle blind MAC verification: the attacks proposed in [45], if successful, leak information about the underlying permutations in [20]. This results in the shuffle not random in a malicious server's view, making the privacy amplification by shuffling theorem not applicable in our considered shuffle model of DP, as it necessitates random shuffling of the data [5] (see Section 5.4.1 for a more detailed discussion of the attack). In contrast to [45], which attempts to reduce leakage by naively repeating the secret-shared shuffle, we propose a novel defense mechanism to defend against the attacks identified in [45].

$S_{1}$  holds  $\pi_1,a'_2,b_2;S_2$  holds  $\pi_2,a_1;S_3$  holds  $\pi_1,\pi_2,a'_2,b_2,a_1,\Delta$ . After  $S_{2}$  sends  $z_{2} \gets \langle \hat{x} \rangle_{2} - a_{1}$  to  $S_{1}, S_{\{1,3\}}$  conduct:

(1)  $S_{1}$  locally computes  $\hat{x} -a_{1}$  , where  $\hat{x} -a_1\gets z_2 + \langle \hat{x}\rangle_1$  
(2)  $S_{1}$  splits  $\hat{x} - a_{1}$  into two shares and discloses one share to  $S_{3}$ .  
(3)  $S_{3}$  splits  $a_1$  into two shares and discloses one share to  $S_{1}$ .  
(4)  $S_{\{1,3\}}$  calculate  $\llbracket \hat{x}\rrbracket$  by summing  $\llbracket \hat{x} -a_1\rrbracket$  and  $\llbracket a_1\rangle$  
(5)  $S_{\{1,3\}}$  calculate  $f$  following Eq. 2 and outputs abort if  $f \neq 0$ .

# Figure 2: The integrity check for  $z_{2}$  sent from  $S_{2}$ .

Our approach involves integrating integrity checks into the online phase of the secret-shared shuffle, as will be shown in Section 5.4.1.

In addition to checking the integrity of the secret-shared shuffle, we propose additional checks (Section 5.4.2) to ensure the integrity of (post-shuffle) sampling, decompression, and aggregation results using lightweight cryptographic techniques such as hashing.

5.4.1 Maliciously Secure Secret-Shared Shuffle. In this section, we first present how to use blind MAC verification to check the integrity of a secret-shared shuffle. Then we review the attacks (from [45]) on this verification mechanism, and finally give our defense mechanism against the attacks.

Achieving Malicious Security Using Blind MAC Verification. Our starting point is to follow the general strategy of [20], leveraging the blind MAC verification scheme to blindly check whether the secret-shared shuffle is performed correctly. The blind MAC verification scheme in [20] employs Carter-Wegman MAC [51], which is defined as follows: for a compressed noisy gradient  $r$  (padded to fixed length  $l$ ), the MAC of this gradient is computed as

$$
t \leftarrow \sum_ {j = 1} ^ {l} \boldsymbol {k} [ j ] \cdot \boldsymbol {r} [ j ], \tag {1}
$$

where  $\pmb{k} \in \mathbb{Z}_p^l$  is a random key and  $\pmb{k}[j]$  denotes the  $j$ -th element of  $\pmb{k}$ . Integrating Carter-Wegman MAC, our shuffle protocol can be divided into three steps: (1) client local processing, (2) secret-shared shuffle, and (3) post-shuffle blind MAC check.

At the local process, each client  $C_i$  follows Eq. 1 to compute MAC  $t_{ij}$  for each (compressed noisy) gradient  $r_{ij}$  using the MAC key  $k_{ij}$  for  $i \in [n], j \in \mathcal{U}_i$ . Recall that  $\mathcal{U}_i$  is the subset containing  $s$  sampled data points. Here,  $k_{ij}$  is formed by  $C_i$  sampling two MAC key seeds  $\mathfrak{m}_{ij,1}, \mathfrak{m}_{ij,2} \in \mathbb{Z}_p$  and computing

$$
\boldsymbol {k} _ {i j} = \left(\boldsymbol {k} _ {i j} [ 1 ], \dots , \boldsymbol {k} _ {i j} [ l ]\right) \leftarrow \mathrm {G} \left(\mathrm {m} _ {i j, 1}\right) + \mathrm {G} \left(\mathrm {m} _ {i j, 2}\right),
$$

where  $\mathrm{G} \colon \mathbb{Z}_p \to \mathbb{Z}_p^l$  is a PRG. In this way, the MAC key  $\pmb{k}_i$  is split into two secret shares  $(\langle t_{ij} \rangle_1, \langle r_{ij} \rangle_1, \mathfrak{m}_{ij,1})$  and  $(\langle t_{ij} \rangle_2, \langle r_{ij} \rangle_2, \mathfrak{m}_{ij,2})$ , which are then sent to  $S_1$  and  $S_2$ , respectively. Upon receiving the shares,  $S_1$  locally runs  $\langle k_{ij} \rangle_1 \gets \mathrm{G}(\mathfrak{m}_{ij,1})$  and  $S_2$  locally runs  $\langle k_{ij} \rangle_2 \gets \mathrm{G}(\mathfrak{m}_{ij,2})$ . Finally,  $S_{\{1,2\}}$  hold secret-shared elements  $[[x_{ij}]] = ([t_{ij}], [[r_{ij}]], [[k_{ij}]])$  of size-(2l+1) for  $i \in [n]$ ,  $j \in \mathcal{U}_i$  and a length-  $N$  vector  $[[\pmb{x}]] = ([x_{11}], \dots, [x_{1s}], \dots, [x_{n1}], \dots, [x_{ns}])$ .

At the second step,  $S_{\{1,2,3\}}$  only need to follow the same secret-shared shuffle process to shuffle  $[[x]]$  as described in Section 5.3. If a malicious server tampers with any information in this process, misbehavior will be detected by blind MAC verification in the third step after shuffling. The blind MAC verification is performed by

$S_{1}$  holds  $\pi_1,a'_2,b_2;S_2$  holds  $\pi_2,a_1;S_3$  holds  $\pi_1,\pi_2,a'_2,b_2,a_1,\Delta$ . After  $S_{1}$  sends  $z_{1}\gets \pi_{1}(\hat{x} -a_{1}) - a_{2}^{\prime}$  to  $S_{2},S_{\{2,3\}}$  conduct:

(1)  $S_{2}$  locally computes  $\pi_2(z_1)$ .  
(2)  $S_{2}$  splits  $\pi_2(z_1)$  into two shares and discloses one share to  $S_{3}$ .  
(3)  $S_{3}$  splits  $\pi_2(\pi_1(a_1) + a_2')$  into two shares and discloses one share to  $S_{2}$ .  
(4)  $S_{\{2,3\}}$  calculate  $\llbracket \pi_2(\pi_1(\hat{x}))\rrbracket$  by summing  $\llbracket \pi_2(z_1)\rrbracket$  and

$$
\llbracket \pi_ {2} \left(\pi_ {1} \left(a _ {1}\right) + a _ {2} ^ {\prime}\right) \rrbracket .
$$

(5)  $S_{\{2,3\}}$  calculate  $f$  following Eq. 2 and outputs abort if  $f \neq 0$ .

# Figure 3: The integrity check for  $z_{1}$  sent from  $S_{1}$ .

$\mathcal{S}_{\{1,2,3\}}$  firstly calculating the secret-shared MAC

$$
\sum_ {i = 1} ^ {n} \sum_ {j = 1} ^ {s} \left(\sum_ {k = 1} ^ {l} \llbracket \boldsymbol {k} _ {i j} [ k ] \rrbracket \llbracket \boldsymbol {r} _ {i j} [ k ] \rrbracket\right).
$$

The secret-shared multiplication is computed using Beaver triples provided by  $S_3$ . Then the verification can be finished by computing and reconstructing

$$
f = \operatorname {R e c} \left[ \llbracket w \rrbracket \left(\sum_ {i = 1} ^ {n} \sum_ {j = 1} ^ {s} \llbracket t _ {i j} \rrbracket - \sum_ {i = 1} ^ {n} \sum_ {j = 1} ^ {s} \left(\sum_ {k = 1} ^ {l} \llbracket k _ {i j} [ k ] \rrbracket \llbracket r _ {i j} [ k ] \rrbracket\right)\right) \right], \tag {2}
$$

where  $\llbracket w\rrbracket$  is a random secret-share of a random  $w\in \mathbb{Z}_p$ , obtained by servers sampling random shares. If there does not exist a malicious server, the secret-shared MAC calculated using  $\llbracket r_{ij}\rrbracket$  and  $\llbracket k_{ij}\rrbracket$  should match the initial MAC  $t_{ij}$  generated at the client's local process. Therefore, if the verification outputs  $f = 0$ , the correctness of the shuffle can be ensured. Otherwise, the honest servers output abort and stop. In this way, all the MACs are blindly verified by the servers together as one batch in the secret sharing domain.

Note that  $S_{1}$  or  $S_{2}$ , if malicious, could lie about its share of  $f$  to force  $f = 0$ . For example,  $S_{1}$  could sets  $\langle f \rangle_{1} \gets -\langle f \rangle_{2}$  if he first receives the share  $\langle f \rangle_{2}$  sent by  $S_{2}$  for reconstructing  $[f]$ . To detect this misbehavior, we initiate a process where servers  $S_{\{1,2\}}$  exchange hashes of their shares of  $f$  before disclosing the actual shares. The exchanged hashes prevent any attempt by a malicious server to tamper with its shares in order to forge MACs.

Online Selective Failure Attacks [45]. Although the (post-shuffle) blind MAC verification provides an effective solution to detect misbehavior by a malicious server, recent work [45] has shown that checking all the MACs in a batch still allows potential privacy leakage. Specifically, in the secure shuffling process,  $S_{1}$  and  $S_{2}$  could launch the online selective failure attacks. We first present how  $S_{2}$  launches an attack: before sending  $z_{2} \gets \langle \hat{x} \rangle_{2} - a_{1}$  to  $S_{1}$ ,  $S_{2}$  locally samples a vector  $u$  the same structure as  $x$ , with only one non-zero entry at position  $q$  and other entries being 0.  $S_{2}$  then sends  $z_{2} \gets \langle \hat{x} \rangle_{2} - a_{1} + u$  to  $S_{1}$ , instead of sending  $z_{2} \gets \langle \hat{x} \rangle_{2} - a_{1}$ . Before the post-shuffle blind MAC verification process,  $S_{2}$  randomly guesses a position  $p$  as the permuted position of  $q$  after the secret-shared shuffle. Then  $S_{2}$  shifts the non-zero entry of  $u$  from position  $q$  to  $p$  to create a new vector  $v$ , and then sets the output of secret-shared shuffle to be  $\langle y \rangle_{1} \gets b_{2} - v$ , instead of  $\langle y \rangle_{1} \gets b_{2}$ . If  $S_{2}$  makes a correct guess (with a probability of  $1 / N$ ), the added error  $u$  will be canceled by  $v$  before the post-shuffle verification. Therefore, the integrity check will still output  $f = 0$ , and the misbehavior will

be left undetected. Similarly,  $S_{1}$  could launch the same attack when sending  $z_{1} \gets \pi_{1}(z_{2} + \langle \hat{x} \rangle_{1}) - a_{2}'$  to  $S_{2}$ .

Adding Integrity Checks During Secure Shuffling Process. In practice, it is hard to directly verify the legitimacy of  $z_{1}, z_{2}$ . The work [45] that first proposes the online selective failure attack repeatedly performs secret-shared shuffle for  $K$  times to reduce the success probability of a selective failure attack from  $1/N$  to  $1/N^{K}$ . However, this straightforward leakage reduction method significantly increases both communication and computation costs of a secure shuffle for  $K$  times in our setting, while still being susceptible to selective failure attacks with a probability of  $1/N^{K}$ .

In contrast, we propose a novel verification mechanism to check the legitimacy of  $z_{1}, z_{2}$  during the secure shuffling process. Our proposed verification mechanism effectively protects the integrity against selective failure attacks, at the expense of only two additional blind MAC verifications and four rounds of data transmission.

Our verification mechanism is proposed through an in-depth examination of the secure shuffling process. In case of  $S_{2}$  being malicious in the aforementioned attack, we need to verify the legitimacy of  $z_{2}$  sent by  $S_{2}$ . After  $S_{2}$  sends  $z_{2} \gets \langle \hat{x} \rangle_{2} - a_{1}$  to  $S_{1}$ , we let  $S_{\{1,3\}}$  follow the procedure given in Fig. 2 to check whether  $z_{2}$  is tampered with. Suppose that  $S_{2}$  has added an error at position  $q$  before sending  $z_{2}$ . As illustrated in Fig. 2, we can exclude the malicious  $S_{2}$  in the verification process and only let the honest servers  $S_{\{1,3\}}$  conduct blind MAC verification based on  $[[\hat{x}]]$ . This prevents  $S_{2}$  from canceling out the added error, leading to a failed integrity check. Such integrity check for  $z_{2}$  only requires a blind MAC verification and two rounds of communication. Note that in the verification process,  $S_{1}$  has no access to  $a_{1}$  and  $S_{3}$  has no access to  $\hat{x} - a_{1}$ . This guarantees the confidentiality of  $\hat{x}$  as neither  $S_{\{1,3\}}$  can deduce  $\hat{x}$  based on their individual knowledge. In case of  $S_{1}$  being malicious, we can apply a similar strategy to verify the legitimacy of  $z_{1}$  from  $S_{1}$ , as illustrated in Fig. 3.

We present the complete maliciously secure secret-shared shuffle protocol, integrated with our proposed defense mechanism, in Algorithm 4 in Appendix B.

5.4.2 Maliciously Secure Gradient Sampling, Decompression and Aggregation. Recall that in our basic construction, the post-shuffle computations involving gradient sampling, decompression, and aggregation (line 16-21) can be assigned to either  $S_{1}$  or  $S_{2}$ . However, ensuring the correctness of these operations becomes more challenging for achieving malicious security: (1) a malicious server could tamper with its share before reconstructing secret-shared compressed noisy gradients, and (2) a malicious server could tamper with the reconstructed compressed noisy gradients (line 16), incorrectly decompress gradients (line 18), or output an incorrect aggregation result (line 21).

To detect the aforementioned misbehavior, Camel verifies the integrity of sampling, decompression, and aggregation results by  $S_{\{1,2\}}$  collaboratively. Given that  $S_{\{1,2\}}$  hold shares of shuffled compressed noisy gradients, a malicious server cannot drop or add fake gradients without detection. Thus, checking the integrity of gradient sampling results is facilitated: We only need to ensure that  $S_{\{1,2\}}$  transmit the correct shares required for reconstructing the first  $B$  shuffled compressed noisy gradients. The verification

can be achieved by checking the MAC of each gradient, as follows. Firstly, let  $S_{\{1,2\}}$  reconstruct the first  $B$  shuffled compressed noisy gradients (along with the MACs and MAC keys):  $S_{\{1,2\}}$  get  $\{x_i = (t_i,r_i,k_i)\}_{i\in [B]}$ . Similar to reconstructing  $[[f]]$  in Section 5.4.1,  $S_{\{1,2\}}$  first locally compute the hashes of the first  $B$  shuffled compressed noisy gradients' shares before disclosing the actual shares. Then,  $S_{\{1,2\}}$  exchange hashes and check whether the hashes match. If no inconsistencies are detected,  $S_{\{1,2\}}$  check each MAC following Eq. 1 and output abort if any verification fails.

Then we can check the integrity of decompression results and aggregation results together: Let  $S_{\{1,2\}}$  locally decompress the sampled compressed noisy gradients  $\{\pmb{r}_i\}_{i \in [B]}$  to get  $\{\mathbf{g}_i\}_{i \in [B]}$ . Subsequently,  $S_{\{1,2\}}$  locally compute  $\overline{\mathbf{g}}^t \gets \frac{\sum_{i=1}^{B} \mathbf{g}_i}{B}$  and update the global model following  $\theta_{t+1} \gets \prod_{\mathcal{G}} (\theta_t - \eta_t \overline{\mathbf{g}}^t)$ . After that,  $S_{\{1,2\}}$  hash their locally computed  $\theta_{t+1}$  and send each other the hash. If the hashes do not match, the protocol outputs abort.

The complete protocol of the maliciously secure construction of Camel is given in Algorithm 5 in Appendix B. We formally prove its security in Appendix C.

# 6 Theoretical Analysis of Privacy, Communication, and Convergence

In this section, we analyze the privacy guarantee of Camel by first composing privacy amplification by subsampling with privacy amplification by shuffling at each iteration and then analyzing the RDP of the overall FL process. We also provide analysis in terms of the communication cost and model convergence of Camel. Theorem 4 gives the main analytical results.

Theorem 4. For sampling rate  $\gamma = \frac{B}{M}$ , where  $B = ks$  and  $M = nr$ , if we run Camel over  $T$  iterations, then we have:

- Privacy: Camel satisfies  $(\varepsilon, \delta)$ -DP, where  $\varepsilon$  is defined as below for  $\varepsilon_0 = O(1)$  and  $\delta \in (0, 1)$ :

$$
\varepsilon = \min  _ {\lambda} \left(T \varepsilon (\lambda) + \log (1 - 1 / \lambda) + \frac {\log (1 / \delta) - \log (\lambda)}{\lambda - 1}\right).
$$

Here  $\varepsilon (\lambda)$  is the RDP guarantee of each iteration that composes shuffling and subsampling:  $\varepsilon (\lambda) = \frac{\lambda\log^2(1 + \gamma(e^{\tilde{\varepsilon}} - 1))}{2}$ , where  $\tilde{\varepsilon} = O\left(\min \left\{\varepsilon_0,1\right\} e^{\varepsilon_0}\sqrt{\frac{\log(1 / \tilde{\delta})}{\gamma M}}\right)$  and  $\tilde{\delta}\in (0,1)$ .

- Communication: The complexity of client-server communication and inter-server communication in Camel is  $O(N)$  for processing  $N$  compressed gradients of  $s + 1$  bits each, where  $s$  denotes the length of a random seed.  
- Convergence: Define the (distributed) empirical risk minimization (ERM) problem: arg  $\min_{\theta \in \mathcal{G}}\left(F(\theta)\coloneqq \frac{1}{n}\sum_{i = 1}^{n}F_{i}(\theta)\right)$ , where  $\mathcal{G}\subset \mathbb{R}^d$  is a convex set and  $F_{i}(\theta) = \frac{1}{r}\sum_{j = 1}^{r}\ell (\theta ,x_{ij})$  is the local loss function at  $C_i$  for  $i\in [n]$ . Assume a convex and L-Lipschitz continuous function  $\ell :\mathcal{G}\times \mathcal{D}\to \mathbb{R}$  defined over  $\mathcal{G}$  with diameter  $D$ . By letting  $\theta^{*} = \arg \min_{\theta \in \mathcal{G}}F(\theta)$  denote the optimal solution of the distributed ERM problem and  $\eta_t = \frac{D}{G\sqrt{t}}$ , where  $G = L\sqrt{1 + \frac{14d}{\gamma M}(\frac{e^{\varepsilon_0} + 1}{e^{\varepsilon_0} - 1})^2}$ , for any

Table 1: Model Architecture for MNIST.  

<table><tr><td>Layer</td><td>Parameters</td></tr><tr><td>Convolution</td><td>16 filters of 8 × 8, Stride 2</td></tr><tr><td>Max-Pooling</td><td>2 × 2</td></tr><tr><td>Convolution</td><td>32 filters of 4 × 4, Stride 2</td></tr><tr><td>Max-Pooling</td><td>2 × 2</td></tr><tr><td>Fully connected</td><td>32 units</td></tr><tr><td>Softmax</td><td>10 units</td></tr></table>

$T > 1$ , the following holds:

$$
\mathbb {E} \left[ F \left(\theta_ {T}\right) \right] - F \left(\theta^ {*}\right) \leqslant O \left(\frac {L D \log (T)}{\sqrt {T}} \sqrt {\frac {1 4 d}{\gamma M}} \left(\frac {e ^ {\varepsilon_ {0}} + 1}{e ^ {\varepsilon_ {0}} - 1}\right)\right).
$$

We provide the proof for Theorem 4 in Appendix D.

# 7 Experimental Results

Implementation. We implement a prototype system of Camel in Python and Go. Our code is open-source<sup>1</sup>. Specifically, we use Opacus<sup>2</sup> with Pytorch to implement the differentially private model training protocol, while the server-side maliciously secure secret-shared shuffle protocol is implemented in Go. For the finite field arithmetic associated with secret-shared shuffle, we follow [20] to use the Goff library in [9]. We employ SHA256 for instantiating our hash function and AES in CTR mode for PRG. All experiments are conducted on a workstation equipped with an Intel Xeon CPU boasting 64 cores running at 2.20GHz, 3 NVIDIA RTX A6000 GPUs, 256G RAM, and running Ubuntu 20.04.6 LTS. The client-server and inter-server communication is emulated by the loopback filesystem, where the delay of both communication is set to 40 ms, and the bandwidth is set to 100 Mbps to simulate a practical WAN setting.

Datasets and Model Architectures. We introduce two widely-used datasets and their corresponding model architectures involved in our experiments as follows:

- MNIST[30]: MNIST contains images of 0-9 handwritten digits, which comprises a training set of  $M = 60,000$  examples and a test set of 10,000 examples. We employ the same network as described in prior works [18, 24], outlined in Table 1, with a total parameter count of  $d = 9594$ .  
- FMNIST[52]: FMNIST contains 60,000 training and 10,000 testing examples of Zalando's article images. Each is a  $28x28$  grayscale image labeled among 10 classes. We utilize the widely-used "2NN" network architecture, as adopted in prior work [36]. This architecture consists of two hidden layers, with each layer comprising 200 units and employing ReLU activations, leading to a total of  $d = 199,210$  parameters.

The training data points are randomly shuffled and evenly distributed across  $n$  clients.

Baselines. We compare the privacy amplification effect of our proposed Camel with the work of [18] (denoted as Approx+Shuffling) that only considers privacy amplification by shuffling and the state-of-the-art work [24] (denoted as Approx+Shuffling+Sampling) on the shuffle model of DP in FL that considers composing amplification by

Table 2: Privacy/utility trade-offs of Camel on the MNIST dataset and the FMNIST dataset. Here we vary the number of iterations  $T$  to investigate the test accuracy (Acc) in  $\%$  and the overall approximate DP  $\varepsilon$  (converted from RDP).  

<table><tr><td rowspan="2">Dataset</td><td rowspan="2">ε0</td><td rowspan="2">B</td><td colspan="2">T = 500</td><td colspan="2">T = 1000</td><td colspan="2">T = 2000</td></tr><tr><td>Acc</td><td>ε</td><td>Acc</td><td>ε</td><td>Acc</td><td>ε</td></tr><tr><td rowspan="3">MNIST</td><td rowspan="3">1.9</td><td>3200</td><td>81.16%</td><td>5.84</td><td>84.42%</td><td>9.56</td><td>85.19%</td><td>15.92</td></tr><tr><td>6400</td><td>83.31%</td><td>7.03</td><td>87.62%</td><td>11.40</td><td>89.51%</td><td>18.83</td></tr><tr><td>12800</td><td>83.66%</td><td>9.25</td><td>88.74%</td><td>15.05</td><td>91.25%</td><td>24.97</td></tr><tr><td rowspan="3">FMNIST</td><td rowspan="3">2.0</td><td>3200</td><td>64.01%</td><td>7.23</td><td>72.76%</td><td>12.02</td><td>76.44%</td><td>20.41</td></tr><tr><td>6400</td><td>63.72%</td><td>8.36</td><td>72.57%</td><td>13.69</td><td>76.45%</td><td>22.88</td></tr><tr><td>12800</td><td>63.91%</td><td>10.80</td><td>70.12%</td><td>17.71</td><td>75.9%</td><td>29.68</td></tr></table>

shuffling with subsampling. We compare Camel with the aforementioned two baselines to demonstrate that Camel can achieve a significantly better privacy-utility trade-off. We also include a centralized DP-SGD method [1] as a baseline. It is noted that the non-private accuracy baselines using our predefined model architectures are  $99\%$  and  $89\%$  on MNIST and FMNIST datasets, respectively [18]. Furthermore, to illustrate the substantial communication-efficiency optimization achieved by Camel, we also construct a baseline, denoted as Camel-vec, which directly secret-sharing the noisy gradients and securely shuffles them without compression.

Parameters. For both the MNIST dataset and the FMNIST dataset, we fix the learning rate as 0.1,  $\ell_2$ -norm bound  $L = 0.5$ , and momentum as 0.5. In all our experiments, unless otherwise specified, we fix the number of clients  $n = 100$  and  $\delta = 10^{-5}$ , smaller than  $1 / M$ . We vary  $N$  to change the number of shuffled gradients and vary  $B$  to change the number of shuffled and sampled gradients. The optimal privacy parameter  $\lambda$  in Theorem 4 is obtained following the autodp library<sup>3</sup>. We consider individual parameters in a gradient as 32 bits and a 128-bit prime  $p$ .

# 7.1 Numerical Results of Privacy Amplification

In this section we provide the numerical results of privacy amplification by comparing the bounds of Camel with the approximate DP bounds from closely related works [18, 24]. Specifically, the work of [18] only uses privacy amplification by shuffling, without considering privacy amplification by subsampling. The work of [24] composes amplification by shuffling with amplification by subsampling to achieve tighter bounds. In Fig. 4, we vary the LDP level  $\varepsilon_0$ , number of (shuffled) messages  $N$ , subsampling rate  $\gamma$ , and number of iterations  $T$ , and plot the bounds on approximate  $(\varepsilon, \delta)$ -DP of different methods for fixed  $\delta = 10^{-5}$ . We can observe that the work of [24] has already improved the work of [18] by deriving tighter bounds, and the improvement is significantly impacted by the sampling rate  $\gamma$ . Notably, when  $\gamma = 1$ , the bound of [24] is identical to the bound of [18]. We can also find that the bounds derived in [24] are always looser than the bounds derived in our work by analyzing RDP. In other words, our work provides the tightest bound in all cases. This demonstrates the advantages of analyzing the RDP of multiple iterations.

![](images/9367339d7758fcb2431cd5390347bd57ef28a834d9fb2c8a708086c8c97fe54c.jpg)  
(a)

![](images/13f573aea4ae8b037e747a32a7339cba7aa337d99f5e79772655a25e05041351.jpg)  
(b)

![](images/c2e7db7840d551855a628246c6f01ecdfb0b09af6cd68e8a01d5b9a80cd9b01c.jpg)  
Figure 4: Comparison of different bounds on the Approximate  $(\varepsilon, \delta)$ -DP with fixed  $\delta = 10^{-5}$ : (1) Approximate DP obtained from our derived bound in Theorem 4 (converted from RDP to  $(\varepsilon, \delta)$ -DP) (red); (2) Approximate DP obtained from the bound given in [24] (cyan); and (3) Approximate DP obtained from the bound given in [18] (magenta).  
(c)

![](images/02241527b6b9991354e538811670684a938525278b6700ca6d557fd4d5d8f789.jpg)  
(d)

Table 3: Training cost of Camel on the MNIST dataset and the FMNIST dataset per iteration.  

<table><tr><td rowspan="2">Method</td><td rowspan="2">N</td><td rowspan="2">Dataset</td><td rowspan="2">Offline Comm. Cost (MB)</td><td rowspan="2">Per-Client Comp. Cost (s)</td><td colspan="3">Online Training Cost</td></tr><tr><td>Server-Side Comp. Cost (s)</td><td>Online Comm. Cost (MB)</td><td>Server-Side Overall Runtime (s)</td></tr><tr><td rowspan="2">Camel</td><td rowspan="2">400</td><td>MNIST</td><td>0.031</td><td>0.040</td><td>0.019</td><td>0.213</td><td>0.796</td></tr><tr><td>FMNIST</td><td>0.031</td><td>0.049</td><td>0.112</td><td>0.213</td><td>0.889</td></tr><tr><td rowspan="2">Camel-vec</td><td rowspan="2">400</td><td>MNIST</td><td>29.279</td><td>0.066</td><td>2.501</td><td>205.096</td><td>19.669</td></tr><tr><td>FMNIST</td><td>607.965</td><td>0.489</td><td>34.963</td><td>4258.795</td><td>376.427</td></tr><tr><td rowspan="2">Camel</td><td rowspan="2">800</td><td>MNIST</td><td>0.061</td><td>0.043</td><td>0.037</td><td>0.427</td><td>0.831</td></tr><tr><td>FMNIST</td><td>0.061</td><td>0.073</td><td>0.184</td><td>0.427</td><td>0.978</td></tr><tr><td rowspan="2">Camel-vec</td><td rowspan="2">800</td><td>MNIST</td><td>58.557</td><td>0.115</td><td>4.319</td><td>410.046</td><td>37.882</td></tr><tr><td>FMNIST</td><td>1215.930</td><td>0.778</td><td>64.953</td><td>8514.551</td><td>746.877</td></tr><tr><td rowspan="2">Camel</td><td rowspan="2">1600</td><td>MNIST</td><td>0.122</td><td>0.041</td><td>0.065</td><td>0.854</td><td>0.893</td></tr><tr><td>FMNIST</td><td>0.122</td><td>0.127</td><td>0.466</td><td>0.854</td><td>1.294</td></tr><tr><td rowspan="2">Camel-vec</td><td rowspan="2">1600</td><td>MNIST</td><td>117.114</td><td>0.143</td><td>8.032</td><td>819.946</td><td>74.388</td></tr><tr><td>FMNIST</td><td>2431.860</td><td>1.300</td><td>120.713</td><td>17026.062</td><td>1483.558</td></tr><tr><td rowspan="2">Camel</td><td rowspan="2">3200</td><td>MNIST</td><td>0.244</td><td>0.073</td><td>0.171</td><td>1.709</td><td>1.068</td></tr><tr><td>FMNIST</td><td>0.244</td><td>0.234</td><td>0.947</td><td>1.709</td><td>1.844</td></tr><tr><td rowspan="2">Camel-vec</td><td rowspan="2">3200</td><td>MNIST</td><td>234.229</td><td>0.276</td><td>15.383</td><td>1639.746</td><td>147.323</td></tr><tr><td>FMNIST</td><td>4863.721</td><td>2.808</td><td>239.109</td><td>34049.084</td><td>2963.796</td></tr></table>

![](images/ddc74c22d781f5ebb743eccf29d6742d9c2a111a7d97caa2194f950209e2a717.jpg)  
(a)  
Figure 5: Utility performance of Camel, by fixing  $\varepsilon_0 = 1.9$  for the MNIST dataset,  $\varepsilon_0 = 2.0$  for the FMNIST dataset, and varying  $T \in [2000]$  and  $B \in \{3200, 6400, 12800\}$ .

![](images/44964218e9af282732fe27e3b467fea42376faf20cca562ab5f091b5b152a3f8.jpg)  
(b)

# 7.2 Utility

In this section, we first evaluate the utility performance of our proposed Camel, and further investigate its privacy-utility trade-offs by varying different parameters and comparing it with baselines. For all experiments in this section, we set  $\varepsilon_0 = 1.9$  for the MNIST dataset and  $\varepsilon_0 = 2.0$  for the FMNIST dataset. Firstly, we vary  $T \in [2000]$  and  $B \in \{3200, 6400, 12800\}$  to plot the test accuracy in  $\%$ . From Fig. 5 we can observe that (1) despite the locally injected noise, Camel finally converges on all datasets, and that (2) the number of shuffled and sampled gradients  $B$  impacts the model utility. Besides, we also care about the privacy-utility trade-offs of

Camel. In Table 2, we present the results of model accuracy and the corresponding approximate DP  $\varepsilon$  on MNIST and FMNIST datasets by varying  $T \in \{500, 1000, 2000\}$  and  $B \in \{3200, 6400, 12800\}$ . Note that changing  $B$  results in different values of  $\gamma$  and privacy-utility trade-offs. It is also evident that a larger  $B$  gives better model utility on the MNIST dataset but is not necessary for the FMNIST dataset. Therefore, it is important to select  $B$  to give the optimal privacy-utility trade-offs. We can further observe that with a relatively small budget  $\varepsilon = 15.05$ , Camel achieves an accuracy of  $88.74\%$  on the MNIST dataset. Generally, Camel gives satisfactory model utility under reasonable privacy budgets.

Furthermore, we compare Camel with two baselines to show that Camel achieves a significantly better privacy-utility trade-off than prior related work on FL in the shuffle model of DP. We also include the privacy-utility trade-off of the centralized DP-SGD baseline by fixing the learning rate as 0.1, clipping bound as 0.5, batch size as 500, noise multiplier as 1.3 for both datasets, and varying the approximate DP  $\varepsilon$ . Fig. 6 shows our evaluation results on the MNIST dataset and FMNIST dataset, where the results of shuffle-model-based methods are obtained by fixing the LDP level  $\varepsilon_0$  for each FL iteration and varying the overall approximate DP  $\varepsilon$ . It can be observed that given the same  $\varepsilon$ , Camel yields the best model utility in all cases compared to previous methods in the shuffle model of DP [18, 24]. This is because our work derives tighter bounds on  $\varepsilon$

![](images/c1b1a216f5b9fc565edbc5abddbbeaf9518d58d338b749f7fbb67abbdcf3fd2d.jpg)  
(a)

![](images/e1b46e3b3fce9164a11c120966879efc20af3869ed1a221c73bc44dcecb1f84b.jpg)

![](images/6c01c8e0170eb074d166b24d40c59a9ab52036d7883e39a83473a4d372bf654c.jpg)

![](images/3ea89e5be6bb0e30f9a85d2ab087d4fe6e86e4afc075d2b1fb713670c8f09cfc.jpg)  
(b)

![](images/024587c0eafba3c05efb1cdbf0e0762d4ea25618dd311d52bcf277db9c3e4a77.jpg)  
(c)  
(e)

![](images/906f0d10bf98df755b8cbed5f534298f219bf6a74a45b22cf97860d1f04f18bd.jpg)  
(d)  
(f)

![](images/54da816a812c3d0e8924d83c5d78714026e0d9d5d38c889a13840c89a32f8592.jpg)  
Figure 6: Privacy/utility trade-offs in comparison with existing methods on MNIST and FMNIST datasets. For shuffle-model-based methods,  $\varepsilon_0$  is set as 1.9 and 2.0 for the MNIST dataset and the FMNIST dataset, respectively. In Fig. 6 (a) and (b), we fix the number of shuffled and sampled gradients  $B$  as 12800 and vary the (overall) approximate DP  $\varepsilon$  to test the utility of Camel and the methods from [18, 24]. In Fig. 6 (c) and (d),  $B$  is fixed as 6400. In Fig. 6 (e) and (f),  $B$  is set as 3200 for evaluation. For Fig. 6 (a)-(f), we also run the centralized DP-SGD method with the default parameters.  
(a)  
Figure 7: Comparison of communication cost per shuffle: (a) communication cost by varying the number of noisy gradients (to shuffle)  $N \in \{400,800,1600,3200\}$  and fixing  $d = 10^5$ , and (b) communication cost by varying  $d \in \{10^3,10^4,10^5,10^6\}$  and fixing  $N = 400$ .

![](images/12dde1734a6e4f1940857954c46382283a7b665ba42cc20cb817a83228b1faea.jpg)  
(b)

over [18, 24], as evidenced in Section 7.1, thereby yielding the improved privacy-utility trade-off results. It is important to note that although the centralized DP-SGD baseline [1] can yield the same

![](images/9c92297d4c3ca65ec6c78f9e5b4dd7c4bee16807829ae2ed97e4765745020fcc.jpg)  
Figure 8: Comparison of server-side overall runtime per shuffle: (a) runtime by varying the number of noisy gradients (to shuffle)  $N \in \{400, 800, 1600, 3200\}$  and fixing  $d = 10^5$ , and (b) runtime by varying  $d \in \{10^3, 10^4, 10^5, 10^6\}$  and fixing  $N = 400$ .  
(a)

![](images/e26d17e339092a9e2b835e3ba9b45d26635389ccc10a89ee43b7fc087f2ed612.jpg)  
(b)

accuracy with smaller  $\varepsilon$ , it needs access to raw training datasets for centralized processing and does not protect client privacy during the training process.

# 7.3 Efficiency

We start with comparing the training cost of Camel with the baseline Camel-vec which does not consider gradient compression on the MNIST dataset and the FMNIST dataset. Table 3 presents the evaluation results, where the offline communication costs include the data transmission of necessary materials required for secure shuffling. The online communication costs is system-wide, which include both client-server and inter-server data transmission throughout a training iteration. The computation cost per client includes the time for computing, perturbing, compressing, and MACing gradients. The server-side computation cost includes the overall computation time for performing maliciously secure secret-shared shuffle and gradient subsampling, decompression, and aggregation. The server-side overall runtime per iteration includes server-side computation time, network latency, and data transmission time. From Table 3 we can get the following observations. Firstly, compared to Camel-vec, Camel significantly reduces both offline and online communication costs. Specifically, Camel reduces online communication costs by  $965 \times$  and  $20,029 \times$  over Camel-vec on the MNIST dataset and the FMNIST datasets for  $N = 3200$ , respectively. This demonstrates the effectiveness of our noisy gradient compression mechanism in cutting both client-server and interserver communication costs. Secondly, the training cost of Camel per iteration is also thousands of times lower than Camel-vec, for example,  $1,607 \times$  lower on the FMNIST dataset when  $N = 3200$ . Notably, the communication cost dominates the training cost because our secure shuffling protocol is based on secret sharing. Furthermore, it is noticeable that the server-side computation cost in Camel are lower than those in Camel-vec. This is attributed to the fact that in Camel, the noisy gradients intended for shuffling are compressed prior to secure shuffling. The compression not only saves communication costs, but also results in reduced computation costs compared to the direct manipulation of high-dimensional vectors in Camel-vec.

To further investigate the impact of the number of noisy gradients (to shuffle)  $N$  and the gradient vector dimension  $d$  on training efficiency, we vary  $N$  and  $d$  to evaluate communication costs (including both client-server and inter-server data transmission) and server-side runtime of performing a secret-shared shuffle (including

Table 4: Training cost comparison of Camel and KLS21 [28] on the MNIST dataset and the FMNIST dataset per iteration.  

<table><tr><td>Method</td><td>Dataset</td><td>Per-Client 
Comp. Cost (s)</td><td>Server-Side 
Comp. Cost (s)</td><td>Per-Client 
Comm. Cost (KB)</td><td>Server-Side 
Overall Runtime (s)</td></tr><tr><td rowspan="2">Camel</td><td>MNIST</td><td>0.040</td><td>0.019</td><td>0.250</td><td>0.796</td></tr><tr><td>FMNIST</td><td>0.049</td><td>0.112</td><td>0.250</td><td>0.889</td></tr><tr><td rowspan="2">KLS21 [28]</td><td>MNIST</td><td>0.185</td><td>0.060</td><td>55.30</td><td>0.220</td></tr><tr><td>FMNIST</td><td>0.572</td><td>0.554</td><td>795.6</td><td>0.776</td></tr></table>

![](images/5f9a6be3e6cbceb30bf8a19c6a89f786ad7d0eb18333fd80eb348a4877e33551.jpg)  
(a)

![](images/3721ea798329ac0fa450641bdf140220c47e3f1f19128b37e5685ec1076a9619.jpg)  
(b)

![](images/6982040a2417a649e356b2e0866c7bc21e10412f9a9bd6ea8cf3c3029ed35eb0.jpg)  
Figure 9: Training cost comparison of Camel and KLS21 [28] per iteration by varying  $d \in \{10^4, 10^5, 10^6, 10^7\}$  and fixing  $K = N = 400$ ,  $n = 100$ : (a) overall client-server communication cost comparison, and (b) per-client computation cost comparison, and (c) server-side overall runtime (including server-side computation time, network latency, and data transmission time) comparison.  
(c)

computation time, network latency, and data transmission time). Fig. 7 (a) and Fig. 8 (a) present the evaluation results by varying  $N \in \{400, 800, 1600, 3200\}$  and fixing  $d = 10^5$ , from which we can observe that both Camel and Camel-vec experience increases in communication costs and runtime with  $N$ , but the former exhibits significantly lower costs compared to the latter. Moreover, from Fig. 7 (b) and Fig. 8 (b), where we vary  $d \in \{10^3, 10^4, 10^5, 10^6\}$  and fix  $N = 400$ , it becomes evident that  $d$  has a substantial impact on Camel-vec's communication costs and runtime while exerting minimal influence on Camel. This is because in Camel, noisy gradients are compressed into fixed-length messages, each consisting of a 128-bit seed and a 1-bit sign in our experiment.

# 7.4 Efficiency Comparison with Approach Combining Secure Aggregation and DP

We now compare Camel with the orthogonal secure-aggregation-based approach, which could also provide the output model with DP guarantee. Recall that secure aggregation would restrict the use of gradient compression (as employed in Camel) for communication efficiency optimization because decompression is required before aggregation. Therefore, we focus on demonstrating the advantage of Camel in client-side efficiency. Specifically, we compare Camel (with malicious security) with the work of [28] (denoted as KLS21)<sup>4</sup> that considers a semi-honest server. For a fair comparison on the MNIST and FMNIST datasets, we use the same experimental setup as in Camel. Specifically, we adopt the same model architecture, set each gradient parameter to 32 bits, fix the number of clients at  $n = 100$ , and use a batch size of  $K = 400$  gradients per iteration (for Camel, we set the number of gradients to shuffle as  $N = K$ ). Since our Camel employs the mini-batch SGD algorithm as the underlying learning algorithm, which is also commonly seen in other FL works [23, 24, 33], we implement KLS21 with the same learning algorithm,

![](images/c7f8ba61d4c345a3525f0c023ee7fe09d36c415c761d155a5754b666400ff876.jpg)  
(a)  
Figure 10: Training cost comparison of Camel and KLS21 [28] per iteration by varying  $n \in \{50, 100, 200, 500\}$  and fixing  $N / n = K / n = 10, d = 10^6$ : (a) overall client-server communication cost comparison, and (b) per-client computation cost comparison, and (c) server-side overall runtime (including server-side computation time, network latency, and data transmission time) comparison.

![](images/f638d92073f2feb234103c6ec8f0343eb1ac07028a932f9408688e18a80f7f93.jpg)  
(b)

![](images/0a3b49e2121e431319e16b70b8a8141940d4ec145488b179ee23f3a74d328481.jpg)  
(c)

instead of the inherently different FedAvg algorithm [36] originally considered in KLS21. For this reason, KLS21 cannot be directly included for a privacy-utility comparison with Camel. However, it is still meaningful to investigate and compare the communication and computation efficiency of KLS21 and Camel. For efficiency comparison, we use the widely popular protocol<sup>5</sup> by Bonawitz et al. [8] to connect the clients and the server in KLS21. Under such setting, each client in KLS21 would compute and clip  $K / n$  gradients, locally aggregate these gradients, process the aggregated gradient (discretize it and perturb it with discrete Gaussian noise), and then send it to the server for secure aggregation.

Table 4 presents the training costs of Camel and KLS21 on MNIST and FMNIST datasets at each iteration. The per-client computation time includes the time required for computing and processing gradients. The server-side overall runtime consists of server-side computation time, network latency, and data transmission time. For a fair comparison, we assume that in both Camel and KLS21 all clients are synchronized, and the data transmission time involves only the time required to transmit a single client's data to the server. We observe that the per-client computation cost, the per-client communication cost, and the server-side computation cost are significantly lower than those of the baseline KLS21. This is attributed to the complex pairwise masking strategy in secure aggregation [8].

In contrast, due to the application of gradient compression, each client in Camel only needs to send compressed gradients (each with a fixed size regardless of  $d$ ) to the server, resulting in a smaller and unchanged per-client communication cost when transitioning from the MNIST dataset to the FMNIST dataset. It is also noted that the server-side overall runtime of Camel is comparable to that of KLS21. Notably, the gap between KLS21 and Camel decreases when shifting from the MNIST dataset to the FMNIST dataset. This is because Camel's server-side overall runtime is largely impacted by

the network latency (0.76 seconds of network latency out of 0.796 seconds of server-side overall runtime on MNIST dataset). Although network latency has little impact on the server-side overall runtime of KLS21, it is greatly influenced by the gradient vector dimension  $d$ . This indicates a turning point where, as  $d$  increases, the server-side overall runtime of Camel becomes lower than that of KLS21.

To identify this turning point and further investigate system efficiency concerning  $d$ , we conduct experiments on a synthetic dataset by varying  $d$  and fixing  $K = N = 400$ ,  $n = 100$ . We evaluate the overall client-server communication cost (Fig. 9 (a)), per-client computation cost (Fig. 9 (b)), and server-side overall runtime (Fig. 9 (c)) of Camel and KLS21. Here, the per-client computation time consists of the time required for processing the gradients. From Fig. 9, we observe that the overall client-server communication cost and per-client computation cost of Camel are always lower than those of KLS21. Notably, the client-server communication cost for KLS21 increases linearly with  $d$ , while it remains stable for Camel. When  $d \geqslant 10^6$ , the server-side computation cost for KLS21 surpasses that of Camel. This suggests a turning point for  $d$  between  $10^5$  and  $10^6$ , where Camel starts to demonstrate better server-side overall runtime performance than KLS21. This indicates that Camel is well-suited for handling large-scale models.

We also note that the communication and computation efficiency of secure-aggregation-based methods are significantly impacted by the number of clients  $n$  [8]. Therefore, we conduct experiments on a synthetic dataset by varying  $n \in \{50, 100, 200, 500\}$  and fix  $N / n = K / n = 10, d = 10^6$  (i.e., we consider each client locally process 10 gradients regardless of  $n$ ). We evaluate the overall client-server communication cost (Fig. 10 (a)), per-client computation cost (Fig. 10 (b)), and server-side overall runtime (Fig. 10 (c)) of Camel and KLS21. From Fig. 10 we can observe a similar trend as in Fig. 9, i.e., the overall client-server communication cost and per-client computation cost of Camel are always lower than those of KLS21. Notably, the per-client computation cost for processing gradients of Camel is very small, at around 0.03 seconds. It is also observed that when  $n$  is small, the server-side overall runtime of Camel and KLS21 is comparable, while Camel is better than KLS21 with the increase of  $n$ . This indicates that Camel is better suited for the more practical scenario where a large number of clients are involved.

# 8 Discussion

# Comparison with existing maliciously secure FL frameworks.

While other maliciously secure FL frameworks exist, most of them (like ELSA [41]) do not provide DP guarantees with good utility. Prior works [2, 28] that rely on secure aggregation and provide DP guarantees could be extended to defend against a malicious server by using an extended version of the underlying secure aggregation technique that supports verifiability (e.g., [26]). However, recall that the use of secure aggregation hinders system-wide communication efficiency optimization for FL (e.g., through gradient compression as in Camel, which requires decompression before aggregation). Also, as indicated by the experimental results in Section 7.4, our system Camel, even with malicious security, has already achieved a significant advantage in client-side efficiency over the secure aggregation approach-based work [28] that considers an honest-but-curious adversary. Such efficiency advantage will be further amplified when compared to the aforementioned extended

approaches that use a verifiable version of the secure aggregation with increased costs.

Multi-message shuffle model of DP for FL. In this paper, we have followed most existing works [23, 24, 32] to apply the single-message shuffle model of DP in FL. We also notice that there is a recent trend of applying the multi-message shuffle model of DP [6, 22] to get better privacy-utility trade-offs over the single-message shuffle model of DP. However, multi-message shuffling has rarely been applied in FL so far. Existing multi-message shuffling works like [6, 22] focus on the general problem of private summation and do not specifically target FL where communication efficiency is essential (besides privacy and utility) and cannot be overlooked. To our best knowledge, there is no known practical application of multi-message shuffling in FL without sacrificing communication efficiency compared to single-message shuffling.

Extending design beyond the three-server model. Recall that Camel is designed and built in the three-server distributed trust setting. We note that it is possible to extend Camel to a  $k$ -server setting ( $k > 3$ ). The current three-server secret-shared shuffle protocol essentially applies in a secure manner a composition of permutations separately held by two servers. Thus, to extend to more servers, a direction is to use a pairwise processing strategy, where each server holding a permutation interacts with all other servers to get the permutation securely applied and this process repeats until all permutations have been applied. With such strategy as a basis, how to properly adapt the integrity checks should be further explored.

# 9 Conclusion

This paper presents Camel, a new communication-efficient and maliciously secure FL framework in the shuffle model of DP. Camel first departs from prior works by ambitiously supporting integrity check for the shuffle computation, achieving security against malicious adversary. In particular, Camel's design leverages an emerging distributed trust setting and a trending cryptographic primitive of secret-shared shuffle, with custom techniques developed to improve system-wide communication efficiency and harden the security of server-side computation. Furthermore, through analyzing the RDP of the overall FL process, we also derive a tighter bound compared to existing approximate DP bounds. We conduct extensive experiments over two real-world datasets to demonstrate Camel's better privacy-utility trade-off and promising performance.

# Acknowledgments

We sincerely thank the shepherd and the anonymous reviewers for their constructive and invaluable feedback. This work was supported in part by the Guangdong Basic and Applied Basic Research Foundation under Grant 2023A1515010714 and Grant 2024A1515012299, by the National Natural Science Foundation of China under Grant 62071142, and by the Shenzhen Science and Technology Program under Grant JCYJ20220531095416037 and Grant JCYJ20230807094411024.

# References

[1] Martin Abadi, Andy Chu, Ian Goodfellow, H Brendan McMahan, Ilya Mironov, Kunal Talwar, and Li Zhang. 2016. Deep learning with differential privacy. In Proc. of ACM CCS.

[2] Naman Agarwal, Peter Kairouz, and Ziyu Liu. 2021. The Skellam Mechanism for Differentially Private Federated Learning. In Proc. of NeurIPS.  
[3] Borja Balle, Gilles Barthe, and Marco Gaboardi. 2018. Privacy Amplification by Subsampling: Tight Analyses via Couplings and Divergences. In Proc. of NeurIPS.  
[4] Borja Balle, Gilles Barthe, Marco Gaboardi, Justin Hsu, and Tetsuya Sato. 2020. Hypothesis Testing Interpretations and Renyi Differential Privacy. In Proc. of AISTATS.  
[5] Borja Balle, James Bell, Adrià Gasón, and Kobbi Nissim. 2019. The Privacy Blanket of the Shuffle Model. In Proc. of CRYPTO.  
[6] Borja Balle, James Bell, Adrià Gasón, and Kobbi Nissim. 2020. Private Summation in the Multi-Message Shuffle Model. In Proc. of ACM CCS.  
[7] Donald Beaver. 1991. Efficient Multiparty Protocols Using Circuit Randomization. In Proc. of CRYPTO.  
[8] Kallista A. Bonawitz, Vladimir Ivanov, Ben Kreuter, Antonio Marcedone, H. Brendan McMahan, Sarvar Patel, Daniel Ramage, Aaron Segal, and Karn Seth. 2017. Practical Secure Aggregation for Privacy-Preserving Machine Learning. In Proc. of ACM CCS.  
[9] Gautam Botrel, Thomas Piellard, Youssef El Housni, Arya Tabaie, Gus Gutoski, and Ivo Kubjas. 2023. ConsenSys/gnark-crypto: v0.11.2.  
[10] Mark Bun and Thomas Steinke. 2016. Concentrated Differential Privacy: Simplifications, Extensions, and Lower Bounds. In Proc. of TCC.  
[11] Clément L. Canonne, Gautam Kamath, and Thomas Steinke. 2020. The Discrete Gaussian for Differential Privacy. In Proc. of NeurIPS.  
[12] Mahawaga Arachchige Pathum Chamikara, Dongxi Liu, Seyit Camtepe, Surya Nepal, Marthie Grobler, Peter Bertók, and Ibrahim Khalil. 2022. Local Differential Privacy for Federated Learning. In Proc. of ESORICS.  
[13] Melissa Chase, Esha Ghosh, and Oxana Poburinnaya. 2020. Secret-Shared Shuffle. In Proc. of ASIACRPT.  
[14] David Chaum. 1981. Untraceable Electronic Mail, Return Addresses, and Digital Pseudonyms. Commun. ACM 24, 2 (1981), 84-88.  
[15] Emma Dauterman, Mayank Rathee, Raluca Ada Popa, and Ion Stoica. 2022. Waldo: A Private Time-Series Database from Function Secret Sharing. In Proc. of IEEE S&P.  
[16] John C Duchi, Michael I Jordan, and Martin J Wainwright. 2018. Minimax optimal procedures for locally private estimation. J. Amer. Statist. Assoc. 113, 521 (2018), 182-201.  
[17] Cynthia Dwork and Aaron Roth. 2014. The Algorithmic Foundations of Differential Privacy. Found. Trends Theor. Comput. Sci. 9, 3-4 (2014), 211-407.  
[18] Ülfar Erlingsson, Vitaly Feldman, Ilya Mironov, Ananth Raghunathan, Shuang Song, Kunal Talwar, and Abhradeep Thakurta. 2020. Encode, Shuffle, Analyze Privacy Revisited: Formalizations and Empirical Evaluation. CoRR abs/2001.03618 (2020).  
[19] Ülfar Erlingsdon, Vitaly Feldman, Ilya Mironov, Ananth Raghunathan, Kunal Talwar, and Abhradeep Thakurta. 2019. Amplification by Shuffling: From Local to Central Differential Privacy via Anonymity. In Proc. of SODA.  
[20] Saba Eskandarian and Dan Boneh. 2022. Clarion: Anonymous Communication from Multiparty Shuffling Protocols. In Proc. of NDSS.  
[21] Till Gehlhar, Felix Marx, Thomas Schneider, Ajith Suresh, Tobias Wehrle, and Hossein Yalame. 2023. SafeFL: MPC-friendly Framework for Private and Robust Federated Learning. In Proc. of IEEE S&P Workshops (SPW).  
[22] Badih Ghazi, Noah Golowich, Ravi Kumar, Rasmus Pagh, and Ameya Velingker. 2021. On the Power of Multiple Anonymous Messages: Frequency Estimation and Selection in the Shuffle Model of Differential Privacy. In Proc. of EUROCRYPT.  
[23] Antonious M. Girgis, Deepesh Data, and Suhas N. Diggavi. 2021. Renyi Differential Privacy of The Subsampled Shuffle Model in Distributed Learning. In Proc. of NeurlIPS.  
[24] Antonious M. Girgis, Deepesh Data, Suhas N. Diggavi, Peter Kairouz, and Ananda Theertha Suresh. 2021. Shuffled Model of Differential Privacy in Federated Learning. In Proc. of AISTATS.  
[25] Antonious M. Girgis, Deepesh Data, Suhas N. Diggavi, Ananda Theertha Suresh, and Peter Kairouz. 2021. On the Renyi Differential Privacy of the Shuffle Model. In Proc. of ACM CCS.  
[26] Changhee Hahn, Hodong Kim, Minjae Kim, and Junbeom Hur. 2023. VerSA: Verifiable Secure Aggregation for Cross-Device Federated Learning. IEEE Trans. Dependable Secur. Comput. 20, 1 (2023), 36–52.  
[27] Roger Iyengar, Joseph P Near, Dawn Song, Om Thakkar, Abhradeep Thakurta, and Lun Wang. 2019. Towards practical differentially private convex optimization. In Proc. of IEEE S&P.  
[28] Peter Kairouz, Ziyu Liu, and Thomas Steinke. 2021. The Distributed Discrete Gaussian Mechanism for Federated Learning with Secure Aggregation. In Proc. of ICML.  
[29] Shiva Prasad Kasiviswanathan, Homin K. Lee, Kobbi Nissim, Sofya Raskhodnikova, and Adam D. Smith. 2011. What Can We Learn Privately? SIAM J. Comput. 40, 3 (2011), 793-826.  
[30] Yann LeCun, Léon Bottou, Yoshua Bengio, and Patrick Haffner. 1998. Gradient-based learning applied to document recognition. Proc. IEEE 86, 11 (1998), 2278-2324.

[31] Yehuda Lindell. 2017. How to Simulate It - A Tutorial on the Simulation Proof Technique. (2017), 277-346.  
[32] Ruixuan Liu, Yang Cao, Hong Chen, Ruoyang Guo, and Masatoshi Yoshikawa. 2021. Flame: Differentially private federated learning in the shuffle model. In Proc. of AAAI.  
[33] Ruixuan Liu, Yang Cao, Masatoshi Yoshikawa, and Hong Chen. 2020. Fedsel: Federated sgd under local differential privacy with top-k dimension selection. In Proc. of DASFAA.  
[34] Yuchen Liu, Chen Chen, Lingjuan Lyu, Fangzhao Wu, Sai Wu, and Gang Chen. 2023. Byzantine-Robust Learning on Heterogeneous Data via Gradient Splitting. In Proc. of ICML.  
[35] Prathamesh Mayekar and Himanshu Tyagi. 2020. Limits on gradient compression for stochastic optimization. In Proc. of IEEE ISIT.  
[36] Brendan McMahan, Eider Moore, Daniel Ramage, Seth Hampson, and Blaise Agüera y Arcas. 2017. Communication-Efficient Learning of Deep Networks from Decentralized Data. In Proc. of AISTATS.  
[37] Yinbin Miao, Rongpeng Xie, Xinghua Li, Ximeng Liu, Zhuo Ma, and Robert H Deng. 2022. Compressed federated learning based on adaptive local differential privacy. In Proc. of ACM ACSAC.  
[38] Ilya Mironov. 2017. Rényi Differential Privacy. In Proc. of IEEE CSF.  
[39] Payman Mohassel and Yupeng Zhang. 2017. SecureML: A System for Scalable Privacy-Preserving Machine Learning. In Proc. of IEEE S&P.  
[40] Dimitris Mouris, Pratik Sarkar, and Nektarios Georgios Tsoutsos. 2024. PLASMA: Private, Lightweight Aggregated Statistics against Malicious Adversaries. Proc. Priv. Enhancing Technol. 2024, 3 (2024), 1-19.  
[41] Mayank Rathee, Conghao Shen, Sameer Wagh, and Raluca Ada Popa. 2023. ELSA: Secure Aggregation for Federated Learning with Malicious Actors. In Proc. of IEEE S&P.  
[42] M. Sadegh Riazi, Christian Weinert, Oleksandr Tkachenko, Ebrahim M. Songhori, Thomas Schneider, and Farinaz Koushanfar. 2018. Chameleon: A Hybrid Secure Computation Framework for Machine Learning Applications. In Proc. of ACM AsiaCCS.  
[43] Shai Shalev-Shwartz. 2012. Online Learning and Online Convex Optimization. Found. Trends Mach. Learn. 4, 2 (2012), 107-194.  
[44] Ohad Shamir and Tong Zhang. 2013. Stochastic Gradient Descent for Non-smooth Optimization: Convergence Results and Optimal Averaging Schemes. In Proc. of ICML.  
[45] Xiangfu Song, Dong Yin, Jianli Bai, Changyu Dong, and Ee-Chien Chang. 2024. Secret-Shared Shuffle with Malicious Security. In Proc. of NDSS.  
[46] Lichao Sun, Jianwei Qian, and Xun Chen. 2021. LDP-FL: Practical Private Aggregation in Federated Learning with Local Differential Privacy. In Proc. of IJCAI.  
[47] Jinling Tang, Haixia Xu, Mingsheng Wang, Tao Tang, Chunying Peng, and Huimei Liao. 2024. A Flexible and Scalable Malicious Secure Aggregation Protocol for Federated Learning. IEEE Trans. Inf. Forensics Secur. (2024).  
[48] Stacey Truex, Ling Liu, Ka Ho Chow, Mehmet Emre Gursoy, and Wenqi Wei. 2020. LDP-Fed: federated learning with local differential privacy. In Proc. of ACM EdgeSys.  
[49] Jelle van den Hooff, David Lazar, Matei Zaharia, and Nickolai Zeldovich. 2015. Vuvuzela: scalable private messaging resistant to traffic analysis. In Proc. of SOSP.  
[50] Di Wang, Changyou Chen, and Jinhui Xu. 2019. Differentially private empirical risk minimization with non-convex loss functions. In Proc. of ICML.  
[51] Mark N. Wegman and Larry Carter. 1981. New Hash Functions and Their Use in Authentication and Set Equality. J. Comput. Syst. Sci. 22, 3 (1981), 265-279.  
[52] Han Xiao, Kashif Rasul, and Roland Vollgraf. 2017. Fashion-MNIST: a Novel Image Dataset for Benchmarking Machine Learning Algorithms. CoRR abs/1708.07747 (2017).  
[53] Shuangqing Xu, Yifeng Zheng, and Zhongyun Hua. 2024. Camel: Communication-Efficient and Maliciously Secure Federated Learning in the Shuffle Model of Differential Privacy. In Proc. of ACM CCS.  
[54] Ligeng Zhu, Zhijian Liu, and Song Han. 2019. Deep Leakage from Gradients. In Proc. of NeurIPS.

# A Proof of Lemma 3

Proof. Firstly, we prove that our proposed mechanism NoisyGrad-Cmpr compresses gradients without incurring additional utility loss compared to DJW18 (denoted as  $\mathsf{M}(\cdot)$ ). Recall in NoisyGrad-Cmpr (Algorithm 1), a  $d$ -dimensional random vector  $\pmb{\upsilon}$  is generated at the client-side using a random seed  $s$  and a PRG. Given that the server shares the same PRG and receives seed from the client, it can reproduce the same vector  $\pmb{\upsilon}$ . Therefore, employing a PRG for gradient compression is lossless, i.e., we have  $\mathbb{E}[\mathsf{R}(\pmb{x})] = \mathbb{E}[\mathsf{M}(\pmb{x})]$  and  $\mathbb{E}\| \mathsf{R}(\pmb{x}) - \mathsf{M}(\pmb{x})\|_2^2 = 0$ . Due to the lossless compression property, we only need to prove that the LDP perturbation mechanism

applied in Algorithm 1 and 2 is unbiased, guarantees  $\varepsilon_0$ -LDP, and has bounded variance. Note that it has been shown that  $\mathsf{M}(\cdot)$  is an  $\varepsilon_0$ -LDP mechanism [16]. Since our proposed NoisyGradCmpr and NoisyGradDcmp only use seed and a PRG to replace the randomly generated vector  $\pmb{\nu}$  in  $\mathsf{M}(\cdot)$ , our mechanism maintains the same unbiased property with  $\mathsf{M}(\cdot)$ , where  $\mathbb{E}[\mathsf{M}(\pmb{x})] = \pmb{x}$ . Therefore, the variance of our mechanism is bounded as follows:

$$
\begin{array}{l} \mathbb {E} \| R (\boldsymbol {x}) - \boldsymbol {x} \| _ {2} ^ {2} \\ = \mathbb {E} \| R (\boldsymbol {x}) - M (\boldsymbol {x}) + M (\boldsymbol {x}) - \boldsymbol {x} \| _ {2} ^ {2} \\ \stackrel {\text {(a)}} {=} \mathbb {E} \| R (\boldsymbol {x}) - M (\boldsymbol {x}) \| _ {2} ^ {2} + \mathbb {E} \| M (\boldsymbol {x}) - \boldsymbol {x} \| _ {2} ^ {2} \\ \stackrel {(b)} {=} \mathbb {E} \| M (x) - x \| _ {2} ^ {2} \\ \stackrel {(c)} {\leqslant} \left(L \frac {3 \sqrt {\pi} \sqrt {d}}{4} \frac {e ^ {\varepsilon_ {0}} + 1}{e ^ {\varepsilon_ {0}} - 1}\right) ^ {2}, \\ \end{array}
$$

where step (a) utilizes the property that  $\mathbb{E}[\mathsf{R}(\pmb {x})] = \mathbb{E}[\mathsf{M}(\pmb {x})]$  and  $\mathcal{M}$  is unbiased, implying that the cross-multiplication term is zero [24]. Step (b) follows because  $\mathbb{E}\| \mathsf{R}(\pmb {x}) - \mathsf{M}(\pmb {x})\| _2^2 = 0$  . Step (c) utilizes the property that  $\mathbb{E}\| \mathsf{M}(\pmb {x}) - \pmb {x}\| _2^2\leqslant \mathbb{E}\| \mathsf{M}(\pmb {x})\| _2^2\leqslant \left(L\frac{3\sqrt{\pi}\sqrt{d}}{4}\frac{e^{\varepsilon_0} + 1}{e^{\varepsilon_0} - 1}\right)^2$  [16].

# B The Complete Protocols of Our Maliciously Secure Secret-shared Shuffle and Camel

The complete protocol of our proposed maliciously secure secret-shared shuffle (denoted as VeriShuffle), integrated with our proposed defense mechanism, is presented in Algorithm 4. The complete protocol of Camel is then given in Algorithm 5.

# C Security Proof

In this section, we provide analysis for Camel under the threat model defined in Section 4.2. Recall that Camel consists of two stages: local process and server process. The local process is finished by each client without interaction with other clients and the servers. Therefore, we only need to provide security analysis for the server process, which comprises the secret-shared shuffle process and postshuffle server-side training process, including gradient subsampling, decompression, aggregation (line 15 - 28). Specifically, we consider a scenario where a probabilistic polynomial time (PPT) adversary  $\mathcal{A}$  statically corrupts at most one of the three servers, allowing the corrupted server, under the control of  $\mathcal{A}$ , to behave maliciously. Below we follow the simulation-based paradigm [31] to prove the security of our (maliciously secure) secret-shared shuffle protocol, and then prove the security of the server-side post-shuffle training process. We first follow [20] to define the ideal functionality of a maliciously secret-shared shuffle.

Definition 4. (Secret-shared shuffle ideal functionality  $\mathcal{F}_{\text{shuffle}}$ ). The functionality of  $\mathcal{F}_{\text{shuffle}}$  also interacts with three servers; at most, one server is controlled by the malicious adversary, and the rest servers are honest. In each round:

Input.  $\mathcal{F}_{\text{shuffle}}$  receives  $N$  gradients from clients.

Computation.  $\mathcal{F}_{shuffle}$  initiates an empty table  $\mathcal{T}$  and fills  $\mathcal{T}$  with the received  $N$  gradients. Then  $\mathcal{F}_{shuffle}$  shuffles  $\mathcal{T}$  by sampling a uniformly random permutation  $\pi : \mathbb{Z}_N \to \mathbb{Z}_N$  and applies it to  $\mathcal{T}$ ,

resulting  $\mathcal{T}'\gets \pi (\mathcal{T})$  . Next,  $\mathcal{F}_{shuffle}$  sends  $\mathcal{T}'$  to the adversary, who can respond with continue or abort. Before responding with continue, the adversary may choose to modify any message  $\mathcal{T}_{\pi (i)}^{\prime}$

Output. Let  $\mathcal{T}''$  denote the resulting table with any modifications made by the adversary.  $\mathcal{F}_{\text{shuffle}}$  outputs  $\mathcal{T}''$  if the adversary sends continue.

We now prove the security of our secret-shared shuffle protocol against a malicious adversary. Prior to simulating servers  $S_{\{1,2,3\}}$ , we first presume that the secret-shared multiplication achieves an ideal functionality denoted as  $\mathcal{F}_{\mathrm{mult}}$ , whose messages can be simulated by the simulator  $S_{\mathrm{mult}}$ . This functionality accepts as inputs shares of two values and yields shares of their product. Moreover, in our proof, we will model hash functions as random oracles when servers exchange hashes of their messages before disclosing them to each other.

Theorem 5. (Maliciously secure secret-shared shuffle). Assuming that PRG is a random oracle and that the secret-shared multiplication achieves  $\mathcal{F}_{\text{mult}}$ , the secret-shared shuffle protocol (Algorithm 4) achieves the functionality (Definition. 4) in the presence of a malicious adversary.

Proof. We first describe the simulation for the servers  $S_{\{1,2\}}$  and then move on to the server  $S_3$ .

Simulator for  $S_{1}$ : We divide the adversary's view into different parts and simulate each of them accordingly. Specifically, we first provide simulators for shuffling and then for the checks associated with shuffling, including our proposed integrity checks during shuffling and post-shuffle blind MAC verification.

Shuffling. In the secure shuffling process, the only information  $S_{1}$  receives is  $z_{2} \gets \langle \hat{x} \rangle_{2} - a_{1}$ . Since  $z_{2}$  is generated at  $S_{2}$  by masking  $\langle \hat{x} \rangle_{2}$  with the uniformly random  $a_{1}, z_{2}$  is uniformly random in  $S_{1}$ 's view. The rest of the messages are identical to the information sent by  $S_{1}$  in the real protocol.

Integrity check for  $z_{2}$  sent from  $S_{2}$ . During the shuffling phase, we provide an integrity check for  $z_{2}$  immediately after  $S_{2}$  sends it to  $S_{1}$ , as illustrated in Fig. 2 and Algorithm 4. Step (1) is a local computation. Step (2) is trivial to simulate since  $S_{1}$  receives nothing in this step. Step (3) is also trivial to simulate because the secret shares are randomly generated at  $S_{3}$  and thus are uniformly random in  $S_{1}$ 's view. Step (4) is trivial to simulate because it only requires the basic addition operation in the secret sharing domain. In Step (5), the simulator provides the adversary with random strings to simulate Beaver triples and utilizes simulator  $S_{\mathrm{mult}}$  for simulating Beaver multiplications on shares. Finally, when hashing and reconstructing the verification tag  $f$ , the simulator uses the negation of the adversary's share if the adversary executes the MAC operation honestly. Otherwise, the simulation samples a random value from  $\mathbb{Z}_p$ . If the adversary deviates from the protocol in any case, the simulation sends an abort signal to the ideal functionality, resulting in the output of  $\bot$ . Moreover, if the adversary is detected for sending a message whose hash does not match the hash it previously sent, the simulation sends an abort signal to the ideal functionality, also leading to the output of  $\bot$ .

Integrity check for  $z_{1}$  sent from  $S_{1}$ . During the shuffling phase, an integrity check for  $z_{1}$  is also provided after  $S_{1}$  sends it to  $S_{2}$ , as

Algorithm 4 The Complete Protocol of Our Proposed Maliciously Secure Secret-Shared Shuffle (VeriShuffle)  
Input: A length-  $N$  vector  $\llbracket x\rrbracket$  secret-shared among  $S_{1}$  and  $S_{2}$    
Output: A randomly permuted vector  $\llbracket \pi_2(\pi_1(\pi_{12}(x)))\rrbracket$  secret-shared among  $S_{1}$  and  $S_{2}$    
1. // Offine phase of the secret-shared shuffle:   
2.  $S_{\{1,2,3\}}$  exchange and expand seeds such that  $S_{1}$  holds  $\pi_1,\pi_{12},a'_2,b_2;S_2$  holds  $\pi_2,\pi_{12},a_1;S_3$  holds  $\pi_1,\pi_2,a'_2,b_2,a_1.$    
3.  $S_{3}$  calculates  $\Delta = \pi_{2}(\pi_{1}(a_{1}) + a_{2}^{\prime}) - b_{2}$  and sends  $\Delta$  to  $S_{2}$    
4.  $S_{\{1,2\}}$  locally apply  $\pi_{12}$  on  $[x]$  to obtain  $[\hat{x} ]$  where  $\hat{x} = \pi_{12}(x)$    
5. // Online phase of the secret-shared shuffle:   
6. // Step (1) for secret-shared shuffle:   
7.  $S_{2}$  masks its input share  $\langle \hat{x}\rangle_{2}$  using  $a_1$  and sends  $z_{2}\gets \langle \hat{x}\rangle_{2} - a_{1}$  to  $S_{1}$    
8. // Integrity check for  $z_{2}$  sent from  $S_{2}$    
9.  $S_{1}$  locally computes  $\hat{x} -a_1$  ,where  $\hat{x} -a_1 = z_2 + \langle \hat{x}\rangle_1$    
10.  $S_{1}$  splits  $\hat{x} -a_1$  into two shares and discloses one share to  $S_{3}$    
11.  $S_{3}$  splits  $a_1$  into two shares and discloses one share to  $S_{1}$    
12.  $S_{\{1,3\}}$  calculate  $[\hat{x} ]$  by summing  $[\hat{x} -a_1]$  and  $[\pmb {a}_1]$    
13.  $S_{\{1,3\}}$  calculate the verification tag  $f$  following Eq. 2 and outputs abort if  $f\neq 0$    
14. // Step (2) for secret-shared shuffle:   
15.  $S_{1}$  sets its output to be  $\langle y\rangle_1\leftarrow b_2$  and sends  $z_{1}\gets \pi_{1}(z_{2} + \langle \hat{x}\rangle_{1}) - a^{\prime}_{2}$  to  $S_{2}$    
16. // Integrity check for  $z_{1}$  sent from  $S_{1}$    
17.  $S_{2}$  locally computes  $\pi_2(z_1)$    
18.  $S_{2}$  splits  $\pi_2(z_1)$  into two shares and discloses one share to  $S_{3}$    
19.  $S_{3}$  splits  $\pi_2(\pi_1(a_1) + a'_2)$  into two shares and discloses one share to  $S_{2}$    
20.  $S_{\{2,3\}}$  calculate  $[\pi_2(\pi_1(\hat{x}))]$  by computing  $[\pi_2(z_1)] + [\pi_2(\pi_1(a_1) + a'_2)]$    
21.  $S_{\{2,3\}}$  calculate the verification tag  $f$  following Eq. 2 and outputs abort if  $f\neq 0$    
22. // Step (3) for secret-shared shuffle:   
23.  $S_{2}$  sets its output to be  $\langle y\rangle_2\gets \pi_2(z_1) + \Delta .$    
24. // Post-shuffle integrity check:   
25.  $S_{\{1,2\}}$  calculate the verification tag  $f$  using  $[\pi_2(\pi_1(\pi_{12}(x))))]$  following Eq. 2 and outputs abort if  $f\neq 0$

illustrated in Fig. 3 and Algorithm 4. Here, Steps (1) - (5) are trivial to simulate because  $S_{1}$  is excluded from the integrity check and receives nothing in these steps.

Post-shuffle blind MAC verification. After the shuffling phase, the simulator checks the table  $\mathcal{T}'$  received from the ideal functionality, identifying the locations where the messages generated by the adversary have been placed. The simulator provides the adversary with random strings to simulate Beaver triples, employs simulator  $S_{\mathrm{mult}}$  to simulate Beaver multiplications for honest shares, and exactly adheres to the protocol for shares of adversary-controlled messages. When hashing and reconstructing the verification tag  $f$ , the simulator uses the negation of the adversary's share if the adversary executes the MAC operation honestly. Otherwise, the simulation samples a random value from  $\mathbb{Z}_p$ . In any case, where the adversary deviates from the protocol, the simulation sends abort to the ideal functionality, leading to the output of  $\perp$ . Furthermore, if the adversary is detected for sending a message whose hash does not match the hash it previously sent, the simulation sends abort to the ideal functionality, leading to the output of  $\perp$ .

Simulator for  $S_{2}$ : Shuffling. To simulate  $S_{2}$ , the simulation must simulate the message  $z_{1}$  sent by  $S_{1}$ . The simulation can solve for the value  $z_{1} = \pi_{2}^{-1}\left(\langle \hat{\mathbf{y}}\rangle_{2} - \Delta\right)$  given  $S_{2}$ 's input  $\pi_{2}, \Delta$  and output  $\langle \hat{\mathbf{y}}\rangle_{2} \gets \pi_{2}(z_{1}) + \Delta$ . The rest of the simulation follows the protocol honestly using  $S_{2}$ 's inputs. This simulation is distributed identically to the view of  $S_{2}$  in the real protocol because all the inputs, outputs

and messages are exactly equal to the values that would be sent and received in the real protocol.

Integrity check for  $z_{2}$  sent from  $S_{2}$ . The simulation for  $S_{2}$  regarding this check is similar with the aforementioned simulation for  $S_{1}$ , because  $S_{2}$  is excluded from the integrity check and receives nothing in these steps.

Integrity check for  $z_{1}$  sent from  $S_{1}$ . The simulation for  $S_{2}$  regarding this check also follows the aforementioned simulation for  $S_{1}$ . In Steps (1) and (2),  $S_{2}$  receives nothing. In Step (3), the secret shares are randomly generated at  $S_{3}$  and thus are uniformly random in  $S_{2}$ 's view. In Step (4),  $S_{2}$  receives nothing because it only requires the basic addition operation in the secret sharing domain. The simulation of Step (5) is trivial because the simulator provides the adversary with random strings and utilizes simulator  $S_{\mathrm{mult}}$  for simulating Beaver multiplications on shares. The simulation for hashing and reconstructing the verification tag is similar to the simulation of  $S_{1}$  in integrity check for  $z_{2}$  sent from  $S_{2}$ . Therefore, the simulator for  $S_{2}$  is trivial to construct.

Post-shuffle blind MAC verification. The simulation for  $S_{2}$  trivially follows the aforementioned simulation for  $S_{1}$  because  $S_{\{1,2\}}$  are interchangeable in this process.

Simulator for  $S_{3}$ : Regarding the simulation of shuffling and postshuffle blind MAC verification process, the view of  $S_{3}$  only consists of the random seeds it receives from  $S_{\{1,2\}}$ , the messages it sends to  $S_{\{1,2\}}$ , and the output of the protocol. The random seeds are

Algorithm 5 The Complete Protocol for Our Proposed Communication-Efficient and Maliciously Secure FL in the Shuffle Model of DP (Camel)  
Input: Each client  $C_i$  holds local dataset  $\mathcal{D}_i$  for  $i\in [n]$    
Output:  $S_{1},S_{2}$  and each client  $C_i$  obtain a global model  $\theta$  that satisfies  $(\varepsilon ,\delta)$  -DP for  $i\in [n]$    
1:  $S_{1},S_{2}$  initialize:  $\theta_0\in G$    
2: for  $t\in [T]$  do   
3: // Clients:   
4: for each client  $C_i$  do   
5:  $C_i$  chooses uniformly at random a set  $\mathcal{U}_i$  of  $s$  data points.   
6: for data point  $j\in \mathcal{U}_i$  do   
7:  $\mathbf{g}_{ij}^{t}\gets \nabla_{\theta_{t}}F(\theta_{t},x_{ij})$    
8:  $\tilde{\mathbf{g}}_{ij}^{t}\gets \mathbf{g}_{ij}^{t} / \max \left\{1,\frac{\|\mathbf{g}_{ij}^{t}\|_{2}}{L}\right\}$    
9:  $r_{ij}^{t}\gets \mathrm{NoisyGradCmpr}(\tilde{\mathbf{g}}_{ij}^{t})$  ▷ LDP with compression.   
10: end for   
11:  $C_i$  splits compressed gradients  $\{\pmb {r}_i^t\}_{j\in \mathcal{U}_i}$  into two shares among  $S_{1}$  and  $S_{2}$    
12: end for   
13: // Server-side computation:   
14:  $[\pi (\{r_j\}_{j\in [N]})]\gets \mathrm{VeriShuffle}([r_j\}_{j\in [N]])]$  ▷ Maliciously secure secret-shared shuffle of  $N = ns$  compressed gradients.   
15: // Integrity check of secret shares:   
16:  $S_{1}$  hashes  $\langle \{\pmb {r}_i\}_{i\in [B]}\rangle_1$  to get  $h_1$  and  $S_{2}$  hashes  $\langle \{\pmb {r}_i\}_{i\in [B]}\rangle_2$  to get  $h_2$    
17:  $S_{\{1,2\}}$  exchange hashes  $h_1,h_2$    
18:  $S_{1}$  discloses  $\langle \{\pmb {r}_i\}_{i\in [B]}\rangle_1$  to  $S_{2}$ , and  $S_{2}$  discloses  $\langle \{\pmb {r}_i\}_{i\in [B]}\rangle_2$  to  $S_{1}$    
19:  $S_{1}$  hashes  $\langle \{\pmb {r}_i\}_{i\in [B]}\rangle_2$  to get  $h_2'$  and  $S_{2}$  hashes  $\langle \{\pmb {r}_i\}_{i\in [B]}\rangle_1$  to get  $h_1'$    
20:  $S_{\{1,2\}}$  check if  $h_1' = h_1$  and  $h_2' = h_2$ , and output abort if the hashes do not meet.   
21: // MAC check of reconstructed compressed noisy gradients:   
22:  $S_{\{1,2\}}$  compute and check if  $t = r\cdot k$  for each compressed noisy gradient, and output abort if any verification fails.   
23: // Integrity check of decompression and aggregation results:   
24:  $S_{\{1,2\}}$  decompress the compressed noisy gradients and get  $\{\mathbf{g}_i\}_{i\in [B]}$    
25:  $S_{\{1,2\}}$  aggregate the decompressed noisy gradients and get  $\overline{\mathbf{g}}^t\gets \frac{\sum_{i = 1}^B\mathbf{g}_i}{B}$    
26:  $S_{\{1,2\}}$  update the global model  $\theta_{t + 1}\gets \prod_G(\theta_t - \eta_t\overline{\mathbf{g}}^t)$    
27:  $S_{1}$  hashes  $\theta_{t + 1}$  to get  $h_1$  and  $S_{2}$  hashes  $\theta_{t + 1}$  to get  $h_2$    
28:  $S_{\{1,2\}}$  exchange the hashes  $h_1,h_2$  and output abort if the hashes do not meet, else  $S_{\{1,2\}}$  broadcast  $\theta_{t + 1}$  to the clients.   
29: end for

simulated by random strings. For an adversary adhering strictly to the protocol, the simulator refrains from sending abort to the ideal functionality, maintains the table  $\mathcal{T}'$  unchanged when provided with the opportunity, and obtains the output  $\mathcal{T}''$  from the ideal functionality. For an adversary incorrectly sending a malformed shuffle correlation or malformed Beaver triple for the blind MAC verification, the simulation responds with abort to the ideal functionality, resulting in the output  $\perp$ . Regarding the simulation of integrity check for  $z_{2}$  sent from  $S_{2}$  and the integrity check for  $z_{1}$  sent from  $S_{1}$ , the secret shares are randomly generated at  $S_{\{1,2\}}$  and thus are uniformly random in  $S_{3}$ 's view at Step (3) of both checks. At Step (4),  $S_{3}$  receives nothing. At Step (5), the simulation for calculating the verification tag and outputting it is similar to the simulation  $S_{\{1,2\}}$  because  $S_{3}$  is interchangeable with the other server at this step.

Then we demonstrate that the servers  $S_{\{1,2\}}$  can detect occurrences of deviation behavior following a maliciously secure secret-shared shuffle, particularly during the subsampling, decompression, and aggregation processes. Recall that in our maliciously secure Camel,  $S_3$  stays offline after the secure shuffling process at each round, therefore we do not need to consider the behavior of  $S_3$  in the following analysis.

Theorem 6. After the secret-shared shuffle, during the subsequent subsampling, decompression, and aggregation operations (collaboratively conducted by  $S_{\{1,2\}}$ ), a malicious server can be detected by the other honest server during the verification process.

Proof. Recalling from Section 4.2, we operate within a three-server honest-majority setting, indicating that, at most, one server may be malicious in our scenario. Before reconstructing the first  $B$  shuffled gradients, we let  $S_{\{1,2\}}$  exchange hashes of their shares of the first  $B$  shuffled gradients. Therefore, if a server detects that the share it receives does not match the hash, the misbehavior of

another server will be detected, and the protocol will abort. Next, to detect if a malicious server tamper with secret shares,  $S_{\{1,2\}}$  both check each (compressed) gradient  $r_i$ 's MAC by verifying if  $\sum_{j=1}^{\ell} k_i[j] \cdot r_i[j] - t_i$  equals zero. If the verification succeeds, it ensures the security of the subsampling process.

The integrity check for gradient decompression and aggregation is more facilitated because we only need to check the consistency of the output model at  $S_{\{1,2\}}$ . The reason we can check in this way lies in that  $S_{\{1,2\}}$ , if both honest, will get the same decompressed gradients  $\{\mathbf{g}_i\}_{i \in [B]}$  due to the security of PRG, and resulting in the same output model  $\theta_{t+1}$ . Therefore, if the hashes do not match, the protocol outputs abort. The hashes possess high entropy, ensuring that a malicious server incorrectly performing gradient decomposition and aggregation gains no information from the hash of the other server.

![](images/d510703ea47cffe7ee1407eecb3fd1d09a14eee9523399d855f50da3d09faa13.jpg)

# D Proof of Theorem 4

D.0.1 Proof of Privacy. Since Camel consists of a sequence of  $T$  adaptive mechanisms  $\mathcal{M}_1, \dots, \mathcal{M}_T$ , to analyze the total privacy guarantee, we first focus on the RDP of each  $\mathcal{M}_t$ , where  $t \in [T]$ .

Lemma 7. For subsampling rate  $\gamma = \frac{B}{M}$  and NoisyGradCmpr that satisfies  $\varepsilon_0$ -LDP, where  $\varepsilon_0 \leqslant \frac{1}{2} \log (\gamma M / \log (1 / \tilde{\delta}))$  and  $\tilde{\delta} \in (0,1)$ . For a single iteration  $t \in [T]$ , the mechanism that composes shuffling and subsampling is  $(\lambda, \frac{\lambda \log^2(1 + \gamma(\varepsilon - 1))}{2})$ -RDP, where  $\tilde{\varepsilon} = O\left(\min \{\varepsilon_0, 1\} e^{\varepsilon_0} \sqrt{\log(1 / \tilde{\delta}) / \gamma M}\right)$ .

Proof. To analyze the RDP of a single iteration, we first analyze the DP of an iteration and then follow [19] to get RDP using the fact from [10]. From the privacy amplification by shuffling result [5], the shuffling mechanism enables  $(\tilde{\varepsilon},\tilde{\delta})$  -DP for  $\tilde{\delta}\in (0,1)$  and  $\varepsilon_0\leqslant \frac{1}{2}\log (\gamma M / \log (1 / \tilde{\delta}))$ , we have

$$
\tilde {\varepsilon} = \mathcal {O} \left(\min  \left\{\varepsilon_ {0}, 1 \right\} e ^ {\varepsilon_ {0}} \sqrt {\log (1 / \tilde {\delta}) / \gamma M}\right). \tag {3}
$$

From the privacy amplification by subsampling result [3], for a mechanism  $\mathcal{M}$  satisfying  $(\varepsilon, \delta)$ -DP, composing the subsampled mechanism with  $\mathcal{M}$  enables  $(\varepsilon', \delta')$ -DP with  $\varepsilon' = \log(1 + \gamma(e^{\varepsilon} - 1))$  and  $\delta' = \gamma \delta$ . Following the results from [24], we utilize privacy amplification by shuffling, and then compose the amplified results with privacy amplification by subsampling. In this way, the mechanism that composes shuffling and subsampling is  $(\log(1 + \gamma(e^{\tilde{\varepsilon}} - 1)), \gamma \tilde{\delta})$ -DP, where  $\tilde{\varepsilon}$  follows Eq. 3, subsampling rate  $\gamma = \frac{ks}{nr}$ ,  $\varepsilon_0 \leqslant \frac{1}{2} \log(\gamma M / \log(1 / \tilde{\delta}))$  and  $\tilde{\delta} \in (0, 1)$ .

Next, we follow [19] to get RDP using the fact from [10] and get the RDP of each iteration, i.e.,  $(\lambda ,\frac{\lambda\log^2(1 + \gamma(e^{\bar{\epsilon}} - 1))}{2})$  -RDP.

Based on the result of Lemma 7, we can obtain the RDP of  $T$  iterations by using Lemma 1. Next, using Lemma 2, we can convert RDP to DP and finally arrive at Theorem 4.

D.0.2 Proof of Communication. The naive LDP mechanism DJW18 [16] requires  $de$  bits to represent a  $d$ -dimensional vector  $\pmb{v}$ , where  $\pmb{e}$  denotes the number of bits to represent a dimension. This mechanism, if directly adopted for the secret-shared shuffle of  $N$  noisy

gradients, incurs a communication complexity of  $O(Nd)$  of both client-server communication and inter-server communication. The client-server communication cost is  $O(Nd)$  because  $N$  gradients are secret-shared among the servers. The inter-server communication cost is also  $O(Nd)$ . This is because the communication cost of the secret-shared shuffle protocol we adopt from [20] is  $O(Nl)$ , where the message length  $l$  is associated with  $de$  in the naive DJW18 mechanism.

In our proposed NoisyGradCmpr mechanism, we reduce this communication cost by using PRGs to losslessly compress the perturbed gradient vectors. The idea is as follows. Since the output perturbed vector in the naive DJW18 is generated using a sign bit  $sgn$  and a  $d$ -dimensional random vector  $v$ , we can use PRG to compress  $v$  by inputting a random seed  $s$  to PRG. Therefore, we only need to transmit fixed-length compressed vector, comprising a sign bit  $sgn$  and a random seed  $s$ . With the same PRG to recover  $v$ , servers could obtain the same output perturbed vector as DJW18. In this way, our compression method significantly reduces the client-server and inter-server communication complexity from  $O(Nd)$  to  $O(N)$ .

D.0.3 Proof of Convergence. At iteration  $t \in [T]$  of Camel, the  $ks$  received compressed and perturbed gradients are averaged as  $\overline{\mathbf{g}}^t \gets \frac{\sum_{i=1}^{B} \mathbf{g}_i}{B}$ , and the global model is updated as  $\theta_{t+1} \gets \prod_{\mathcal{G}} (\theta_t - \eta_t \overline{\mathbf{g}}^t)$ . Since our proposed noisy gradient compression mechanism NoisyGradCmpr, used in couple with the decompression mechanism NoisyGradDcmp, is unbiased, the average gradient  $\overline{\mathbf{g}}^t$  is also unbiased, i.e., we have  $\mathbb{E}[\overline{\mathbf{g}}^t] = \nabla_{\theta_t} F(\theta_t)$ . Now we demonstrate that the second moment of the  $\overline{\mathbf{g}}^t$  is bounded:

$$
\mathbb {E} \left\| \overline {{\mathbf {g}}} ^ {t} \right\| _ {2} ^ {2} = \left\| \mathbb {E} \left[ \overline {{\mathbf {g}}} ^ {t} \right] \right\| _ {2} ^ {2} + \mathbb {E} \left\| \overline {{\mathbf {g}}} ^ {t} - \mathbb {E} \left[ \overline {{\mathbf {g}}} ^ {t} \right] \right\| _ {2} ^ {2}
$$

$$
\stackrel {(a)} {\leqslant} L ^ {2} + \mathbb {E} \left\| \overline {{\mathbf {g}}} ^ {t} - \mathbb {E} \left[ \overline {{\mathbf {g}}} ^ {t} \right] \right\| _ {2} ^ {2}
$$

$$
\stackrel {(b)} {\leqslant} L ^ {2} + \frac {1 4 L ^ {2} d}{k s} \left(\frac {e ^ {\varepsilon_ {0}} + 1}{e ^ {\varepsilon_ {0}} - 1}\right) ^ {2} \tag {4}
$$

$$
\stackrel {(c)} {=} L ^ {2} + \frac {1 4 L ^ {2} d}{\gamma M} \left(\frac {e ^ {\varepsilon_ {0}} + 1}{e ^ {\varepsilon_ {0}} - 1}\right) ^ {2},
$$

Step (a) follows from the fact that  $\ell(\theta, \pmb{x}) \leqslant L$  [43], which implies  $\left\| \nabla_{\theta_t} F(\theta_t) \right\| \leqslant L$ . Step (b) follows from [24, Corollary 1]. Step (c) uses  $\gamma = \frac{ks}{M}$ . For simplicity, by letting  $G = L \sqrt{1 + \frac{14d}{\gamma M} \left( \frac{e^{\varepsilon_0} + 1}{e^{\varepsilon_0} - 1} \right)^2}$ , we have  $\mathbb{E} \left\| \overline{\mathbf{g}}^t \right\|_2^2 \leqslant G^2$ .

Then the standard bound on the convergence of SGD for convex functions from [44] could be used, which is given as follows:

Lemma 8. Let  $F(\theta)$  be a convex function, and the set  $\mathcal{G}$  has diameter  $D$ . Consider a SGD algorithm  $\theta_{t + 1} \gets \prod_{\mathcal{G}} (\theta_t - \eta_t \mathbf{g}^t)$ , where  $\mathbf{g}^t$  satisfies  $\mathbb{E}[\mathbf{g}^t] = \nabla_{\theta_t} F(\theta_t)$  and  $\mathbb{E} \| \mathbf{g}^t \|_2^2 \leqslant G^2$ . By setting  $\theta^* = \arg \min_{\theta \in \mathcal{G}} F(\theta)$  and  $\eta_t = \frac{D}{G \sqrt{t}}$ , we get:

$$
\begin{array}{l} \mathbb {E} \left[ F \left(\theta_ {t}\right) \right] - F \left(\theta^ {*}\right) \leqslant 2 D G \frac {2 + \log (T)}{\sqrt {T}} \\ = O \left(D G \frac {\log (T)}{\sqrt {T}}\right). \\ \end{array}
$$

Since Camel satisfies the assumptions of Lemma 8, the result of  $\mathbb{E}\left\| \mathbf{g}^t\right\| _2^2\leqslant G^2$  in Eq. 4 could be used to guarantee that the output

$\theta_{T}$  of Camel satisfies:

$$
\begin{array}{l} \mathbb {E} \left[ F \left(\theta_ {t}\right) \right] - F \left(\theta^ {*}\right) \leqslant \\ O \left(D L \left(1 + \sqrt {\frac {1 4 d}{\gamma M}} \left(\frac {e ^ {\varepsilon_ {0}} + 1}{e ^ {\varepsilon_ {0}} - 1}\right)\right) \frac {\log (T)}{\sqrt {T}}\right), \\ \end{array}
$$

where we follow [24] to use the inequality  $\sqrt{1 + \frac{14d}{\gamma M} \left( \frac{e^{\varepsilon_0} + 1}{e^{\varepsilon_0} - 1} \right)^2} \leqslant (1 + \sqrt{\frac{14d}{\gamma M} \left( \frac{e^{\varepsilon_0} + 1}{e^{\varepsilon_0} - 1} \right)})$ .

This completes the proof of the third part of Theorem 4.