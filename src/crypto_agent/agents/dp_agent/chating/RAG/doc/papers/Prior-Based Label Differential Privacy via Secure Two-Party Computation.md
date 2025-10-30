# Prior-Based Label Differential Privacy via Secure Two-Party Computation

Amit Agarwal*

University of Illinois

Urbana-Champaign

Champaign, USA

amitagar108@gmail.com

Stanislav Peceny*

Georgia Institute of Technology

Atlanta, USA

StanislavPeceny@gmail.com

Mariana Raykova

Google

New York, USA

marianar@google.com

Phillipp Schoppmann

Google

New York, USA

schoppmann@google.com

Karn Seth

Google

New York, USA

karn@google.com

# Abstract

Differential privacy (DP) is a fundamental technique used in machine learning (ML) training for protecting the privacy of sensitive individual user data. In the past few years, a new approach for combining prior-based Local Differential Privacy (LDP) mechanisms with a relaxed DP criterion, known as Label DP, has shown great promise in increasing the utility of the final trained model without compromising on the DP privacy budget. In this work, we identify a crucial privacy gap in the current implementations of these prior-based LDP mechanisms, namely the leakage of sensitive priors. We address the challenge of implementing such LDP mechanisms without leaking any information about the priors while preserving the efficiency and accuracy of the current insecure implementations. To that end, we design simple and efficient secure two-party computation (2PC) protocols for addressing this challenge, implement them, and perform end-to-end testing on standard datasets such as MNIST, CIFAR-10. Our empirical results indicate that the added security benefit essentially comes almost for "free" in the sense that the gap between the current insecure implementations and our proposed secure version, in terms of runtime overhead and accuracy degradation, is minimal. E.g., for CIFAR-10, with strong DP privacy parameter, the additional runtime due to 2PC is  $\approx 3.9\%$  over WAN with  $0.4\%$  decrease in accuracy over an insecure (non-2PC) approach.

# CCS Concepts

- Security and privacy  $\rightarrow$  Cryptography.

# Keywords

Privacy-Preserving Deep Learning, Label Differential Privacy

# ACM Reference Format:

Amit Agarwal, Stanislav Peceny, Mariana Raykova, Phillip Schoppmann, and Karn Seth. 2025. Prior-Based Label Differential Privacy via Secure

*Part of this work was done while the author was an intern at Google (New York, NY).

![](images/51301679ff32d7f1166e23705fd66445ddd6a36113746afa0738d62574ec808b.jpg)

This work is licensed under a Creative Commons Attribution 4.0 International License.

ASIA CCS '25, Hanoi, Vietnam

© 2025 Copyright held by the owner/author(s).

ACM ISBN 979-8-4007-1410-8/25/08

https://doi.org/10.1145/3708821.3736203

Two-Party Computation. In ACM Asia Conference on Computer and Communications Security (ASIA CCS '25), August 25–29, 2025, Hanoi, Vietnam. ACM, New York, NY, USA, 17 pages. https://doi.org/10.1145/3708821.3736203

# 1 Introduction

Training machine learning (ML) models on user population data is a core capability leveraged in applications that aim to understand user behavior and preferences to be able to make meaningful predictions about them [2, 7, 11, 12, 35, 36]. The challenge in these scenarios lies in the sensitivity of the input data for training, which belongs to many users. Differential Privacy (DP) [29] is a privacy definition, which formalizes the idea that the output of a computation that processes a dataset should not leak information about individual records in that dataset. It has often been used as a privacy measure for the output from ML training on private user data.

There are generally two avenues towards achieving DP for ML training. One of them relies on the notion of local Differential Privacy (LDP), where each user applies a DP mechanism to its individual contribution and the rest of the training is done as a postprocessing on a differentially private data release. The second approach relies on centralized mechanisms that need as input the original users' data and the computation process itself adds the appropriate randomization to achieve DP output. While the former approach presents a clean privacy argument, LDP mechanisms achieve less utility for the same privacy budget.

In the case of the centralized mechanisms, utility is maximized, but one needs to address the challenges on how to protect the input data while the final DP output is computed. Cryptographic techniques for secure computation (two-party 2PC or multi-party MPC) [8, 37, 67] provide a solution for this question and they have been applied in different contexts with different architectures. In the setting of a single server and many clients, federated learning techniques [7, 11, 12], which leverage the MPC functionality for secure aggregation [12], have been a popular solution. Different approaches rely on several non-colluding servers to execute secure computation protocols for training on the secret-shared data of the clients [4, 42, 57, 62-64]. The latter removes the need for interaction with the users from single-server solutions but adds the non-collusion assumption. Moreover, the efficiency of secure computation for general ML training with even a small number of parties remains a challenge.

Label DP. A recent line of work [16, 33, 35, 36, 53, 60] considers a new notion of Differential Privacy called label DP, where the training features are assumed to be known in the clear by the training party (server), and the goal is to only protect the labels (held by clients). A label DP trained model provides privacy only with respect to the party with the features and it needs to be the only recipient of the output model. This applies to scenarios where a service provider is trying to compute a model over its user data. It has first-party context with its users when the features are generated, but the labels are generated in a different third-party context. This is the case in many application scenarios: in user cross-site activities such as online advertising, where features become available at impression time (when a user views an ad) and labels become available during conversion (e.g., when a user buys the advertised product); in recommendation systems where user preferences choices are available to the service providers, but ratings need to be protected; and in medical analyses where patient demographics and general information are available while the test for a particular disease is sensitive. The Private Advertising Technology Working Group (PATWG) at W3C has set forward to solve the question for machine learning training in the setting where the features are known to one party who will receive the model, and thus only the labels need to be protected [56]. We emphasize that in all the aforementioned application scenarios, Label DP is not a weaker privacy notion compared to standard DP.

The local Differential Privacy (LDP) approach can be applied to the setting of label DP by having all users use the Randomized Response (RR) mechanism [65] to release their labels to the party who knows the features and can then train a label DP model. However, this still suffers from the utility disadvantages of LDP. Ghazi et al. [35, 36] introduced new techniques for Randomized Response that leverage the prior knowledge about the data, e.g., the distribution of label values. In particular, this solution changes the distribution from which random labels are sampled when the real values are not reported, to be consistent with the prior rather than be uniformly random. I.e., the mechanism is biased by the prior. Ghazi et al. [35] show that the accuracy gain of models trained using prior-based Randomized Response over non-prior-based Randomized Response can be as high as  $\approx 8\%$  for moderate DP privacy parameter regimes and tends to increase even further when higher DP is desired.

Need for protecting the privacy of prior. The prior-dependent Randomized Response techniques have been adopted in recent papers [35, 36] to improve the quality of the trained model for classification and regression tasks. These works compute the priors used for the biased Randomized Response algorithm executed by the clients in different ways. Some of the techniques precompute the priors directly on the input label data with aggregate computation, e.g., histograms estimation. Other techniques update the prior throughout the training using both the feature and the label information. Priors that are computed on the sensitive user data, need to provide DP properties.

These existing solutions enforce the training party (holding the features and prior) to leak the sensitive priors to the users/clients in order to enable them to compute their contributions using the biased Randomized Response algorithm. In most application scenarios, the user population is an open set where any party can pose as a user

in the system and participate in the model training protocol. In fact, adversaries can often control<sup>1</sup> a fraction of the users in the system. From this perspective, users should not be trusted to receive any sensitive information about other users as well as the party computing the model. And in the solution using classical local DP mechanisms, the users indeed do not receive any information. While the label DP property of the priors provides a level of protection for the labels of individual users, the approach of giving the priors to the clients effectively increases the information leaked to any arbitrary party compared with pure Local DP setting. This holds even if the features are public because the priors can be an arbitrary function of (DP randomized) labels of all the clients. While clients may be comfortable revealing a randomized version of their label to a server, they may be less comfortable if data derived from that label, such as the prior, is shared with all other clients.

Furthermore, while the label DP priors protect individual labels, they do not protect user population level information, which could potentially be sensitive information for the model owner in the case of proprietary models. For example, the prior could be statistics about the users of a certain service, which the service owner may not want to reveal to its competitors. There are also settings where the features are not public information, but are information that the party building the model knows about the users of its service. In these cases, priors that are computed using the features as well, do not guarantee Differential Privacy for the individual user features. We note that the post-processing property of Label DP only guarantees privacy for the labels but not the features.

As a concrete example, the model owner could be an ad tech organization holding the features of a proprietary ads dataset (akin to Criteo dataset [27]) about users and then derives prior based on this proprietary information. In this case, the priors amount to the model's prediction on that client's features. Since the model is only Label-DP, it may not protect the other features used during training. Thus, revealing this prior to a specific user may leak information about other users' features, which are sensitive. Furthermore, for a sensitive model, releasing such prior information to the clients can also leak information about the proprietary dataset and model to competitors, potentially allowing them to gain advantage. This is known as "Model extraction attack" [38, 51, 61], where priors may reveal proprietary model parameters or decision boundaries, enabling competitors to reverse engineer the model.

# 1.1 Our Contributions and Techniques

In this work, we show that revealing the priors to the users is not necessary to use the label DP solutions that rely on prior-based Randomized Response mechanisms. We present a novel solution that leverages secure two-party computation (2PC) between the client and the server that train the ML model. This enables the server to obtain the client's label value, computed with Randomized Response with prior [35] mechanism, without the client learning any information about the prior and without the server learning anything more about the real label of the client than the output of

the prior-based Randomized Response mechanism. This approach is illustrated in Figure 1.

![](images/4c35ccc970fdbd4af62445421314c403d58238b2d0ea38ad9a7e2d95001ed0a2.jpg)  
Figure 1: Securely randomizing the private label  $y_{i}$  (held by client  $i$ ) using private prior  $\vec{p}$  (held by the server) via an ideal functionality  $\mathcal{F}_{\mathrm{RRwithPrior}}$ , for which we provide secure 2PC protocol. The functionality outputs the perturbed label  $\widetilde{y}_i$  to the server. After invoking the functionality between each client and the server, the server obtains a list  $\{\tilde{y}_i\}_{i\in [n]}$  of perturbed labels, which can be used for higher-level applications such as model training.

At the core of our techniques is a novel protocol for joint sampling from a non-uniform distribution, where the distribution parameters are known by only one of the two parties (the server holding priors) and should remain secret to the other (the client). To that end, we take a two-fold approach. First, we algorithmically simplify the non-uniform sampling process in prior-based RR mechanisms by representing the underlying distribution as a composition of uniform sampling and a biased bit (Bernoulli) sampling. We do this because it seems non-trivial to construct an efficient secure protocol for directly emulating the non-uniform sampling procedure (and we are unaware of any prior work that provides such a protocol). Our representation results in a distribution that is identical to the original distribution while making the sampling procedure more amenable to secure computation. Second, we design modular and efficient sub-protocols to securely sample from these simpler distributions and compose them. All of our protocols make black-box use of Oblivious Transfer (OT) functionality, which is known to be necessary and sufficient for any non-trivial secure computation in the two-party setting [47], and admits a practically efficient realization using IKNP OT extension [43].

One of the main challenges in designing a secure protocol for sampling from these simpler distributions, even after algorithmic simplification, is that the parameter of the distribution is known only to one of the parties. One particularly interesting case is where one of the parties, i.e. the server, holds a private subset  $\mathcal{Y}_{T^*} \subseteq \mathcal{Y}$ ,

where  $\mathcal{Y}$  is the public label set and  $T^{*} = |\mathcal{Y}_{T^{*}}|$ . Both parties, i.e. the client and the server, want to securely sample a random element  $y$  from  $\mathcal{Y}_{T^{*}}$  while keeping the sampled output  $y$  in secret-shared form and also protecting the input privacy of the set  $\mathcal{Y}_{T^{*}}$  along with its size  $T^{*}$ . We show how to achieve this task efficiently using two sequential calls to OT, where the parties exchange their roles in the OT protocol.

We implement our protocol for RR with prior and use it to train standard ML datasets such as MNIST and CIFAR-10. Our protocol does not impose significant communication overhead or latency for the clients. E.g., for training, the CIFAR-10 dataset with the privacy budget  $\epsilon = 1$  (our most expensive experiment), the runtime cost added due to 2PC over plaintext is  $\approx 1.3$  minutes, which amounts to  $\approx 3.9\%$  overhead. This is a small fraction of the total  $33.49\mathrm{min}$  training cost. In total, we communicate 415MB and use 9 rounds. At the same time, our technique does not noticeably degrade the accuracy of the resulting model. Specifically, we observe up to  $0.7\%$  difference, which can be reduced with higher fixed-point precision in exchange for a modest increase in the runtime and communication costs (or by using a better model). We also separately benchmark our RR with prior protocol without the training procedure. To compute RR with prior with 10 fractional bits and a label set of size 10, we require 1.55KB of communication and a runtime of 2.39ms on LAN and 321.25ms on WAN.

# 2 Related Work

Differentially private secure ML training. DP has been applied to ML training to achieve privacy for the final outputs. DP-SGD [2] presented a method to train differentially private models using stochastic gradient descent. However, this work assumes a trusted party that can execute the DP mechanism.

There are different approaches that avoid the need for a trusted party. E.g., they directly use local DP mechanisms such as Randomized Response [65] and other variants [3, 34-36]. Many of them require the clients to have additional knowledge such as priors. Another intermediate approach has been the shuffle DP model, which assumes there is a shuffler that shuffles all LDP contributions, before sending them to the analyzer, who builds models [10, 19, 32].

A different technique is federated learning [7, 11, 12], where the training protocol is an interactive process between the server and the clients. In each iteration, the clients compute a gradient update with respect to the current model they receive. The server then obtains a differentially private aggregate of the gradient updates across clients. Federated learning solutions that avoid placing trust into the server use a secure aggregation protocol [12] that prevents the server from seeing anything but the aggregated gradient (where the clients themselves insert the DP noise).

There are also works that explore running the model training in secure computation across a small number of non-colluding parties [4, 42, 57, 62-64] (some works refer to this as vertical federated learning). A recent paper [68] aims to apply the label DP notion in the setting of distributed MPC training. Such solutions provide less efficiency since they need to execute large functionalities in MPC. Additionally, jointly sampling noise from the correct DP distribution is also a complex functionality and few papers do this in a fully distributed setting.

We note that none of these prior works address the question of secure evaluation of prior-based RR mechanism to enable Label DP functionality. We are the first work to do so by addressing the unique challenges related to securely and efficiently noising the labels in this setting.

Secure noise generation for DP. Starting from the work of Dwork et al. [28], many followup works [9, 18, 24, 31, 45, 59, 66] explore the problem of securely sampling noise across two or more parties for various DP-relevant distributions. We note that in all of these works, the parameter of the noise distribution is public, while in our setting, the parameter is private for one of the parties. One exception is the work of Choi et al. [20], which studies noise sampling from private distributions. However, the focus of [20] is to construct protocols where the communication cost is sublinear in the description size of the distribution and their protocols require Fully Homomorphic Encryption (FHE) to achieve this task. In contrast, all of our protocols require Oblivious Transfer (OT), which is computationally much more efficient than FHE.[2]

# 3 Preliminaries

# 3.1 Notation

In the context of a classification task, we will use  $\mathcal{X}$  and  $\mathcal{Y}$  to denote the set of possible features and labels, respectively. We will use  $T$  to denote the size of  $\mathcal{Y}$  and assume without loss of generality that  $\mathcal{Y} = \{0,\dots ,T - 1\}$ . For a given scale (also called fixed-point precision)  $f\in \mathbb{N}$ , we use  $x_{\mathrm{fix}}\in [0,2^{f})$  to denote the fixed-point representation of a fractional real-valued  $x\in [0,1)$  where  $x_{\mathrm{fix}} = \left\lfloor x\cdot 2^{f}\right\rfloor$

# 3.2 Secure Two-Party Computation (2PC)

Security model. In 2PC, each party has a private input and they are interested in computing a function on their joint inputs in a way that both parties only learn the final output without learning any extra information about the other party's input. Our protocol constructions, for different functions of interest, are in this two-party setting and provide semi-honest security [37] (also known as passive security). I.e., the parties are assumed to follow the prescribed protocol, but can glean extra information passively from the protocol transcript. We denote the two parties by  $\mathsf{P}_0$  and  $\mathsf{P}_1$ . The security in such a model is formally captured by the standard real/ideal paradigm whereby the view of an adversary in the real-world, which corrupts one of the parties (either  $\mathsf{P}_0$  or  $\mathsf{P}_1$ ), can be efficiently simulated in the ideal world where parties interact with a trusted third party (also called the ideal functionality). This third party takes the inputs of all parties and outputs the function evaluated on the joint set of all inputs. A detailed description of the security model is in Appendix A.

Rationale behind the security model. The aforementioned model fits well in our specific Label DP application where the two parties are the server and the client, with a prior and a label as their private inputs, respectively. The function of interest is a Randomized Response with prior mechanism. Moreover, in practical settings,

the server (e.g. Amazon, Google, Meta, etc.) will be obligated by an authority (e.g. government) to follow the protocol instructions, but not collect sensitive client information. Our modeling choice is not merely theoretical; it has been deployed in practice e.g. for collecting user-statistics for browser telemetry [1] and measuring advertising conversions [63]. These systems assume one or more semi-honest servers to ensure client privacy.<sup>3</sup>

In a real-world setting involving multiple clients (each having a private label) and a single server (having a private prior), each client would execute a separate 2PC session with the server. In such a setting, our security model ensures that even if all the clients collude and choose their labels arbitrarily, they will not learn any information about the priors (which is private information to the server). This follows by the Universal Composability (UC) guarantee [17] of the 2PC protocol as described in Appendix A, Remark A.1.

Offline-online 2PC. A 2PC protocol  $\Pi$  may sometimes be divided into an offline preprocessing phase  $\Pi_{\text{offline}}$  that is independent of parties' inputs, and an online phase  $\Pi_{\text{online}}$  that depends on parties' inputs [13, 44]. The security model still remains the same. This form of offline-online split is mainly aimed towards efficiency as the parties can perform the offline part anytime before the inputs arrive and then store the pre-processed information for future use in the online part. We separately benchmark the offline/online cost of our proposed protocols in addition to presenting the total cost.

Secret sharing. We use  $\llbracket x\rrbracket^{\mathcal{R}}$  to denote an additive sharing of  $x$  in ring  $\mathcal{R}$ . We drop the superscript  $\mathcal{R}$  when it is clear from context. Our default choice of  $\mathcal{R}$  in this work is  $\mathbb{Z}_T$  where  $T$  denotes the number of classification labels. We write  $\llbracket x\rrbracket = (\llbracket x\rrbracket_0,\llbracket x\rrbracket_1)$  to denote that  $\mathrm{P_0}$  and  $\mathrm{P_1}$  get shares  $\llbracket x\rrbracket_0$  and  $\llbracket x\rrbracket_1$  respectively, such that  $\llbracket x\rrbracket_0 + \llbracket x\rrbracket_1 = x$  in  $\mathcal{R}$ . An additive sharing is random if  $\llbracket x\rrbracket_0$  and  $\llbracket x\rrbracket_1$  are uniformly distributed in  $\mathcal{R}$  subject to  $\llbracket x\rrbracket_0 + \llbracket x\rrbracket_1 = x$ . Analogously, we use  $\langle b\rangle$  to denote a random XOR-sharing of a bit  $b\in \{0,1\}$ , consisting of bits  $\langle b\rangle_0$  and  $\langle b\rangle_1$  such that  $\langle b\rangle_0\oplus \langle b\rangle_1 = b$ .

Oblivious Transfer functionality. We use  $\mathcal{F}_{\mathrm{OT}}^{(N),\mathbb{G}}$  to denote an ideal 1-out-of-  $N$  chosen Oblivious Transfer (OT) functionality [15, 55] w.r.t. group  $\mathbb{G}$ . The sender's input to this functionality are  $N$  elements,  $s_0,\ldots ,s_{N - 1}$ , where each  $s_i\in \mathbb{G}$ , whereas the receiver's input is a choice index  $c\in [0,N - 1]$ . The receiver receives the element  $s_c$  from the functionality, whereas the sender has no output. Our usual choice of  $\mathbb{G}$  in this work will be the additive group of  $\mathbb{Z}_T$  or  $\mathbb{Z}_2$ . Using the optimized OT extension in [5], we can generate 1-out-of-2 Random OT (ROT) correlations (where the inputs of sender and receiver are uniformly random) using a single round at an amortized cost of  $\lambda$  bits of communication from the sender to the receiver and no communication in the other direction. One can non-interactively convert log  $N$  instances of 1-out-of-2 ROT correlations into a single instance 1-out-of-  $N$  ROT correlation using [55]. An instance of 1-out-of-  $N$  ROT correlation can then be used to perform 1-out-of-  $N$  chosen OT  $\mathcal{F}_{\mathrm{OT}}^{(N),\mathbb{G}}$  (where the inputs of sender and receiver are arbitrary) using just 2 rounds - first round from

the receiver to sender having  $\log N$  bits and second round from the sender to receiver having  $N\log |\mathbb{G}|$  bits.4

# 3.3 (Standard) Differential Privacy (DP) and Label Differential Privacy (Label DP)

At a high-level, Differential Privacy (DP) [30] ensures that the output of a randomized algorithm is nearly indistinguishable whether or not any single individual's data is included in the input dataset. Formally, an algorithm  $\mathcal{A}$  satisfies  $\epsilon$ -DP<sup>5</sup> if for all neighboring datasets  $D$  and  $D'$  (which differ by at most one element) and for any subset of outputs  $S$ :

$$
\Pr \left[ \mathcal {A} (D) \in S \right] \leq e ^ {\epsilon} \Pr \left[ \mathcal {A} \left(D ^ {\prime}\right) \in S \right]
$$

Label Differential Privacy (Label DP) [35, 36] is a relaxation of the standard DP, tailored towards ML tasks, where the privacy guarantee is only required w.r.t dataset labels whereas the dataset features are considered non-sensitive. The formal definition of  $\epsilon$ -label DP is exactly same as  $\epsilon$ -DP defined above with a slight modification to the notion of neighbouring datasets: Datasets  $D$  and  $D'$  are neighbors if they differ by at most one label. We refer the readers to Appendix B for a more detailed definition.

# 3.4 Prior-Based Randomized Response

3.4.1 Randomized Response with Prior. Ghazi et al. [35] recently proposed a variant of the Randomized Response (RR) mechanism, termed Randomized Response with Prior (RRWithPrior). In vanilla RR, the private input  $y \in \mathcal{Y}$  is randomized by either retaining the same input  $y$  with some fixed probability  $q$  or replacing with a uniformly random input from  $\mathcal{Y}$  with probability  $1 - q$ . In contrast, RRWithPrior, as the name suggests, uses a prior probability distribution  $\vec{p} = (p_1, \dots, p_T)$  to randomize the private input  $y$  in a way that maximizes the signal-to-noise ratio while maintaining  $(\epsilon, \delta)$ -DP guarantee w.r.t.  $y$ . Note that there is no DP requirement w.r.t. the prior  $\vec{p}$ .

In Algorithm 1, we describe the randomizer that is proposed in [35]. At a high-level, the algorithm finds a reduced set  $\mathcal{Y}_{T^*}$  consisting of  $T^*$  labels and then performs vanilla RR on  $\mathcal{Y}_{T^*}$  if  $y \in \mathcal{Y}_{T^*}$ . If  $y \notin \mathcal{Y}_{T^*}$ , it simply returns a uniformly random label from  $\mathcal{Y}_{T^*}$ . Ghazi et al. [35] prove that this approach satisfies  $\epsilon$ -DP guarantee and also maximizes the objective function capturing the signal-to-noise ratio.

THEOREM 3.1 ([35]). For all  $T \in \mathbb{N}, \vec{p} \in \mathbb{R}^T, \epsilon \in \mathbb{R}_{\geq 0}, \text{RRWithPrior (Algorithm 1)}$  is  $\epsilon$ -DP (Definition B.2).

Ghazi et al. [35] also show that in the Label DP setting, training a model using labels perturbed via RRWithPrior algorithm achieves a much better accuracy compared to performing the same training using labels perturbed via vanilla RR mechanism for any fixed privacy budget  $\epsilon$ .

# Algorithm 1: RRWithPrior

Parameters: Number of labels  $T$ , Label set  $\mathcal{Y} = \{0, \dots, T - 1\}$ , privacy parameter  $\epsilon \in \mathbb{R}_{\geq 0}$ , prior probability vector  $\vec{p} = (p_1, \dots, p_T)$  where each  $p_i \in \mathbb{R}$ .

Inputs: Label  $y \in \mathcal{Y}$ .

Output: A perturbed label  $\widetilde{y} \in \mathcal{Y}$ .

1 Compute  $T^{*} = \operatorname{argmax}_{t\in [T]}\left(\frac{e^{\epsilon}}{e^{\epsilon} + t - 1}\cdot \left(\sum_{i\in \mathcal{Y}_t}p_i\right)\right)$ , where  $\mathcal{Y}_t$  is the set of  $t$  labels with maximum  $p_i$  values.  
2 Let  $\mathcal{Y}_{T^*}$  be the set of  $T^{*}$  labels with maximum  $p_i$  values.  
3 if  $y\in \mathcal{Y}_{T^*}$  then  
4 Define a random variable  $Y_{1}$  with values in  $\mathcal{Y}$  and let  $\mathcal{D}_1$  be the induced probability distribution s.t.  
5

$$
\Pr \bigl [ Y _ {1} = y ^ {\prime} \bigr ] = \left\{ \begin{array}{l l} \frac {e ^ {\epsilon}}{e ^ {\epsilon} + T ^ {*} - 1} & ; y ^ {\prime} = y \\ \frac {1}{e ^ {\epsilon} + T ^ {*} - 1} & ; y ^ {\prime} \in \mathcal {Y} _ {T ^ {*}} \setminus \{y \} \\ 0 & ; y ^ {\prime} \in \mathcal {Y} \setminus \mathcal {Y} _ {T ^ {*}} \end{array} \right.
$$

6 Sample  $\widetilde{y}\gets \mathcal{D}_1$  
7 else  
8 Define a random variable  $Y_{2}$  with values in  $\mathcal{V}$  and let  $\mathcal{D}_2$  be the induced probability distribution s.t.

$$
\Pr \bigl [ Y _ {2} = y ^ {\prime} \bigr ] = \left\{ \begin{array}{l l} \frac {1}{T ^ {*}} & ; y ^ {\prime} \in \mathcal {Y} _ {T ^ {*}} \\ 0 & ; y ^ {\prime} \in \mathcal {Y} \setminus \mathcal {Y} _ {T ^ {*}} \end{array} \right.
$$

9 Sample  $\widetilde{y}\gets \mathcal{D}_2$  
10 return  $\widetilde{y}$

3.4.2 Prior computation and model training. For computing the prior distribution and model training, Ghazi et al. [35] describe a general domain-agnostic training framework that bootstraps from a uniform prior, and progressively updates the priors via iterative training. In Algorithm 2, we describe this approach, known as Label Privacy Multi-Stage Training (LP-MST), which makes a black-box use of RRWithPrior as a subroutine. Note that Line 6 in Algorithm 2 is the part where priors are computed as prediction probabilities of the intermediate trained model. In our experiments, we focus on this general approach for computing the priors and performing model training. The authors show that if RRWithPrior satisfies  $\epsilon$ -DP guarantee, then LP-MST will satisfy  $\epsilon$ -label DP guarantee which is captured by Theorem 3.2. $^{6}$

THEOREM 3.2 ([35]). Let  $\epsilon \in \mathbb{R}_{\geq 0}$ . If RRWithPrior (Algorithm 1) is  $\epsilon$ -DP (Definition B.2), then for all feature sets  $X, T \in \mathbb{N}, I \in \mathbb{N}$  and for all training algorithms  $\mathcal{A}$ , LP-MST (Algorithm 2) is  $\epsilon$ -LabelDP (Definition B.4).

At a high-level, this holds because each private label  $y_{i}$  is queried only once in Line 7 of Algorithm 2 (highlighted in blue) via the  $\epsilon$ -DP mechanism RRWithPrior.

# 4 Securely Computing RR with Prior

Note that classical RR, described in the beginning of Section 3.4, admits a straightforward secure protocol wherein the client locally perturbs its private label  $y$  and sends the perturbed label  $\widetilde{y}$  to the

Algorithm 2: Label Privacy Multi-Stage Training (LP-MST)  
Parameters: Feature set  $\mathcal{X}$  , number of labels  $T$  , label set  $\mathcal{Y} = \{0,\dots ,T - 1\}$  , privacy parameter  $\epsilon \in \mathbb{R}_{\geq 0}$  , number of iterations  $I$  training algorithm  $\mathcal{A}$  Inputs: Dataset  $S = \{(x_{1},y_{1}),\ldots ,(x_{n},y_{n})\}$  where  $(x_{j},y_{j})\in X\times Y$  for all  $j\in [n]$  Output: A trained model  $M$  Arbitrarily partition  $S$  into  $S^{(1)},\ldots ,S^{(I)}$    
2 Let  $M^{(0)}$  be the trivial model that always assigns equal probability to each class.   
3 for  $i = 1$  to  $I$  .. Let  $\widetilde{S}^{(i)} = \phi$    
for  $(x_j,y_j)\in S^{(i)}$  .. Let  $\vec{p} = (p_1,\dots ,p_T)$  be the probabilities predicted by  $M^{(i - 1)}$  on  $x_{j}$  Let  $\widetilde{y_j}\coloneqq \mathrm{RRWithPrior}_{T,\mathcal{Y},\epsilon ,\vec{p}}(y_j)$  Add  $(x_{j},\widetilde{y_{j}})$  to  $\widetilde{S}^{(i)}$    
9 Let  $M^{(i)}$  be the model resulting from training on  $\widetilde{S}^{(1)},\ldots ,\widetilde{S}^{(i)}$  using  $\mathcal{A}$    
10 return  $M^{(I)}$

server<sup>7</sup>. However, the same protocol cannot be used to securely compute prior-based RR mechanisms. Specifically, let us focus on the RRWithPrior mechanism described in Section 3.4. In this case, there are two private inputs, namely the label  $y$  (privately held by the client) and the prior vector  $\vec{p}$  (privately held by the server). Therefore, the protocol needs to operate jointly on the private input held by both parties while ensuring that the client learns nothing about  $\vec{p}$  and the server learns nothing about  $y$  except  $\widetilde{y}$ .

Problem formulation. We observe that securely training a neural network in a Label DP setting using LP-MST (Algorithm 2) boils down to securely computing the randomizer RRWithPrior (Algorithm 1). This is because once the private labels are randomly perturbed using RRWithPrior, the perturbed labels can be released in clear to the party holding the features which it can then use for performing training using LP-MST. In this section, we will design an approach to securely execute the RRWithPrior randomizer in a client-server setting. We will denote the server as  $\mathsf{P}_0$  and the client as  $\mathsf{P}_1$ . The setting is as follows:  $\mathsf{P}_0$  privately holds a prior vector  $\vec{p} \in \mathbb{R}^T$  whereas  $\mathsf{P}_1$  privately holds a label  $y \in \mathcal{Y}$ . They would like to execute Algorithm 1 securely in 2PC so that  $\mathsf{P}_0$  learns the output  $\widetilde{y}$  (i.e. perturbed label) in the clear. Note that in practice, many clients may each independently run RRWithPrior with the server. The protocol is agnostic to how clients interact with the system; clients can join at any time and run the protocol.

In terms of security, we require the following guarantees:

- For a semi-honest  $\mathrm{P_0}$ , the view is simulatable given only the perturbed label  $\widetilde{y}$  and prior vector  $\vec{p}$ .  
- For a semi-honest  $\mathrm{P}_1$ , the view is simulatable given only the label  $y$ .

To capture the privacy requirements more formally, we need to define an ideal functionality which precisely captures the task RRWithPrior (Algorithm 1) that we wish to securely compute. Before doing that, we will simplify the non-uniform sampling step in RRWithPrior (Algorithm 1) so that it is amenable to secure computation without modifying the underlying distribution.

Simplifying the non-uniform sampling. In Algorithm 3, we describe an equivalent and simplified way of performing the nonuniform sampling that happens in RRWithPrior (Steps 3-10 in Algorithm 1). At a high-level, this simplification represents the nonuniform distribution induced on  $\widetilde{y}$  in Algorithm 1 as a composition of uniform distribution and a biased bit (Bernoulli) distribution. Looking ahead, this simplified sampling procedure will enable a simplified design of the 2PC protocol via modular subprotocols.

Algorithm 3: Simplified sampling in RRWithPrior  
1 Sample  $b_{1}\gets$  Bernoulli(q), where  $q = \frac{e^{\epsilon} - 1}{e^{\epsilon} + T^{*} - 1}$    
2 Compute  $b_{2}\coloneqq 1\{y\in \mathcal{Y}_{T^{*}}\}$    
3 Sample  $z\gets \mathcal{Y}_{T^{*}}$    
4 If  $b_{1}\wedge b_{2} = 1$  , set  $\widetilde{y}\coloneqq y$  . Else set  $\widetilde{y}\coloneqq z$    
5 return  $\widetilde{y}$

We now briefly explain why the Steps 1-5 of Algorithm 3 are equivalent to Steps 3-10 of Algorithm 1. Suppose  $y \in \mathcal{Y}_{T^*}$ . In this case,  $b_{2} = 1$  and the output  $\widetilde{y}$  is  $y$  with probability  $q + (1 - q)\frac{1}{T^*} = \frac{e^{\epsilon}}{e^{\epsilon} + T^* - 1}$ , an element of  $y' \in \mathcal{Y}_{T^*} \setminus \{y\}$  each with probability  $(1 - q)\frac{1}{T^*} = \frac{1}{e^{\epsilon} + T^* - 1}$ , an element of  $y' \in \mathcal{Y} \setminus \mathcal{Y}_{T^*}$  each with probability 0. This distribution matches the distribution  $\mathcal{D}_1$  in Algorithm 1. Now let's consider the case where  $y \notin \mathcal{Y}_{T^*}$ . In this case,  $b_{2} = 0$  and the output  $\widetilde{y}$  is simply  $z$  which is a uniformly random element from  $\mathcal{Y}_{T^*}$ . Hence, this distribution matches the distribution  $\mathcal{D}_2$  in Algorithm 1.

Defining the ideal functionality. Now we define an ideal functionality  $\mathcal{F}_{\mathrm{RRwithPrior}}$  in Figure 2 which captures RRWithPrior (Algorithm 1) where we replace Steps 3-10 of Algorithm 1 with Steps 1-5 of Algorithm 3 for simplification. The security of a protocol  $\Pi_{\mathrm{RRwithPrior}}$  realizing  $\mathcal{F}_{\mathrm{RRwithPrior}}$  is captured via the standard simulation based security notion which is described in Appendix A.

We remark two important differences between  $\mathcal{F}_{\mathrm{RRwithPrior}}$  (Figure 2) and RRWithPrior (Algorithm 1). First,  $\mathcal{F}_{\mathrm{RRwithPrior}}$  treats the prior vector  $\vec{p}$  as an input of party  $\mathrm{P_0}$  instead of public parameter. This, as explained earlier, is necessary to capture the privacy requirements of the prior  $\vec{p}$  w.r.t.  $\mathrm{P_0}$ . Second,  $\mathcal{F}_{\mathrm{RRwithPrior}}$  introduces an additional parameter  $f$  which captures the fixed point precision to be used for representing the bias value  $q$ . This is needed because the secure protocol  $\Pi_{\mathrm{RRwithPrior}}$  realizing this functionality will be limited to performing computations in a finite fixed-point domain. We note that this restriction to fixed-point domain does not lead to leakage-based attacks [54] and has minimal effect on the  $\epsilon$  as explained in Section 5.

Protocol construction. We first note that Steps 3-5 in  $\mathcal{F}_{\mathrm{RRwithPrior}}$  can be computed locally by  $\mathrm{P_0}$  to derive the set  $\mathcal{Y}_{T^*}$  and  $q_{\mathrm{fix}}$  since it only depends on the prior vector  $\vec{p}$ . The main challenge lies in computing Steps 6 - 10. Note that securely computing these steps

Public Parameters: Number of classes  $T$ , label set  $\mathcal{Y} = \{0, \dots, T - 1\}$ , privacy parameter  $\epsilon \in \mathbb{R}_{\geq 0}$ , fixed point precision  $f \in \mathbb{N}$ .

(1) Get a prior vector  $\vec{p} = \{p_i\}_{i\in [T]}$  as input from  $\mathrm{P_0}$  where  $p_i\in \mathbb{R},p_i\in [0,1]$  and  $\sum_{i\in [T]}p_i = 1$  
(2) Get a label  $y \in \mathcal{Y}$  as input from  $\mathrm{P}_1$ .  
(3) Compute  $T^{*} = \operatorname{argmax}_{t\in [T]}\left(\frac{e^{\epsilon}}{e^{\epsilon} + t - 1}\cdot \left(\sum_{i\in \mathcal{Y}_t}p_i\right)\right)$ , where  $\mathcal{Y}_t$  is the set of  $t$  labels with maximum  $p_i$  values.  
(4) Fix  $\mathcal{Y}_{T^*}$  to be the set of  $T^{*}$  labels with maximum  $p_i$  values.  
(5) Set  $q_{\mathrm{fix}} = \left\lfloor \frac{e^{\epsilon} - 1}{e^{\epsilon} + T^{*} - 1} \cdot 2^{f} \right\rfloor$ .  
(6) Sample  $b_{1} \gets \text{Bernoulli}(q_{\text{fix}} / 2^{f})$ .  
(7) Compute  $b_{2} \coloneqq 1\{y \in \mathcal{Y}_{T^{*}}\}$ .  
(8) Sample  $z \gets \mathcal{Y}_{T^*}$ .  
(9) If  $b_{1} \wedge b_{2} = 1$ , set  $\widetilde{y} \coloneqq y$ . Else set  $\widetilde{y} \coloneqq z$ .  
(10) Send  $\widetilde{y}$  to  $\mathrm{P_0}$

Figure 2: Ideal functionality  $\mathcal{F}_{\text{RRwithPrior}}$  for RRWithPrior

requires the  $\mathsf{P}_0$ 's set  $\mathcal{Y}_{T^*}$ , along with its size  $T^*$ , to be kept private (in addition to the keeping  $\mathsf{P}_1$ 's label  $y$  private).

To design  $\Pi_{\mathbb{R}\mathbb{R}\mathbb{w}\mathbb{t}\mathbb{P}\mathbb{r}\mathbb{r}\mathbb{I}_{\mathbb{R}}}$ , a protocol that securely realizes the functionality  $\mathcal{F}_{\mathbb{R}\mathbb{R}\mathbb{w}\mathbb{t}\mathbb{P}\mathbb{r}\mathbb{I}_{\mathbb{R}}}$ , we will take a modular approach and design subprotocols for individually computing each step, from Steps 6 - 10, securely. These subprotocols will take either private or secret-shared input and then output the result in a secret-shared form to both parties. Table 1 shows the mapping between the above steps and their corresponding subprotocol names. Since Step 10 has a trivial protocol where both parties do a public reconstruction of  $\widetilde{y}$  (from Step 9) towards  $\mathrm{P_0}$ , we do not explicitly introduce a protocol for it.

Table 1: Mapping between  ${\mathcal{F}}_{\mathrm{{RRwithPrior}}}$  steps and corresponding sub-protocols implementing them. These sub-protocols would be combined to derive the final protocol  ${\Pi }_{\mathrm{{RRwithPrior}}}$  .  

<table><tr><td>Steps in \( \mathcal{F}_{\text{RRwithPrior}} \)</td><td>Subprotocols</td></tr><tr><td>6</td><td>\( \Pi_{\text{biasBit}} \)</td></tr><tr><td>7</td><td>\( \Pi_{\text{membership}} \)</td></tr><tr><td>8</td><td>\( \Pi_{\text{rand}} \)</td></tr><tr><td>9</td><td>\( \Pi_{\text{mux}}^{(4)} \)</td></tr></table>

# 4.1 Subprotocols

In this section, we describe the construction of subprotocols from Table 1. To formally prove the security of our subprotocols, we define functionalities  $\mathcal{F}_{*}$  in Appendix C corresponding to each of the subprotocols  $\Pi_{*}$  where  $*\in$  {rand, membership, sample-bias-bit, mux}. We then show that  $\Pi_{*}$  securely realizes the functionality  $\mathcal{F}_{*}$  w.r.t a semi-honest adversary corrupting one of the parties.

4.1.1 Secure sampling from a private set. In this protocol, we have a public set  $\mathcal{Y}_T = \{0,\dots ,T - 1\}$  and  $\mathrm{P_0}$  has a private set  $\mathcal{Y}_{T^*}\subseteq \mathcal{Y}_T$  of size  $T^{*}$  (which is also private). Both parties would like to securely sample (an arithmetic sharing of) a uniformly random element  $y\in \mathcal{Y}_{T^*}$ .

Protocol. We describe a protocol  $\Pi_{\mathrm{rand}}$  for realizing this task in Figure 3. This protocol proceeds in two stages. At a high-level, parties first generate a sharing of random value  $v \in [0, T^* - 1]$  and then, in the second stage, simply retrieve the sharing of  $v^{\mathrm{th}}$  element in  $\mathsf{P}_0$ 's private set  $\mathcal{Y}_{T^*}$ . We now explain each stage in detail.

Public input: Set  $\mathcal{Y} = \{0,\dots ,T - 1\}$  and arithmetic sharing domain  $\mathbb{Z}_T$  where  $T\in \mathbb{N}$

Private input:  $\mathsf{P}_0$  holds  $\mathcal{Y}_{T^*} \subseteq \mathcal{Y}$  where  $T^* = |\mathcal{Y}_{T^*}|$ .

Output:  $\llbracket r\rrbracket$  where  $r\gets \mathcal{Y}_{T^*}$

(1)  $\mathsf{P}_1$  samples  $z\gets \mathbb{Z}_T$  and sets  $[\boldsymbol {v}]\boldsymbol {1}\coloneqq z$  
(2)  $\mathsf{P}_0$  and  $\mathsf{P}_1$  invoke a  $\mathcal{F}_{\mathrm{OT}}^{(T),\mathbb{Z}_T}$ :  
-  $\mathrm{P_1}$  acts as the OT sender and sets the  $i^{\text{th}}$  string (0-indexed) as  $s_i - z$  (mod  $T$ ), where  $s_i \gets [0, i]$ .  
-  $\mathrm{P_0}$  acts as the OT receiver using  $T^{*} - 1$  as the choice index.  
-  $\mathrm{P_0}$  retrieves  $s_{T^* -1} - z$ , denoted as  $[\mathbb{[}v\mathbb{]}_0$  
(3)  $\mathsf{P}_0$  computes  $\mathcal{Y}_{T^*} \coloneqq \pi(\mathcal{Y}_{T^*})$ , where  $\pi$  is a random permutation.  
(4)  $\mathrm{P_0}$  samples  $z^{\prime}\gets \mathbb{Z}_T$  
(5)  $\mathsf{P}_0$  and  $\mathsf{P}_1$  invoke a  $\mathcal{F}_{\mathrm{OT}}^{(T),\mathbb{Z}_T}$ :  
-  $\mathrm{P_0}$  acts as the OT sender and sets the  $i^{\mathrm{th}}$  OT string (0-indexed)  $u_{i} = d_{i} - z^{\prime}$  (mod  $T$ ), where  $d_{i} \coloneqq ([[v]]_{0} + i$  (mod  $T))^{\mathrm{th}}$  label in  $\widetilde{\mathcal{Y}}_{T^{*}}$ . If  $[v]_{0} + i$  (mod  $T)\notin \{0,\dots ,T^{*} - 1\}$ , then set  $u_{i} = 0$ .  
-  $\mathrm{P}_1$  acts as the OT receiver with the choice index  $[v]_1$ .  
-  $\mathbb{P}_1$  retrieves  $u_{[[v]]}$ .  
(6)  $\mathrm{P_0}$  outputs  $z^{\prime}$ .  
(7)  $\mathrm{P_1}$  outputs  $u_{[[v]]_1}$ .

Figure 3: Protocol  $\Pi_{\mathrm{rand}}$  for secure sampling from private set.

In the first stage,  $\mathsf{P}_1$  samples a random mask  $z$  and then both parties invoke  $\mathcal{F}_{\mathrm{OT}}^{(T),\mathbb{Z}_T}$  where  $\mathsf{P}_1$  acts as the OT sender and sets the  $i^{\mathrm{th}}$  sender string to be a fresh random value in  $[0,i]$  masked by  $z$ .  $\mathsf{P}_0$  acts as the OT receiver using  $T^{*} - 1$  as the choice index and ends up retrieving a value  $[\bar{v} ]_0$ . Interpreting  $\mathsf{P}_1$  's private mask  $z$  as a share  $[\bar{v} ]_{1}$ , it is clear that  $([[v]]_0,[[v]]_1)$  form a random sharing of a random value  $v\in [0,T^{*} - 1]$ .

In the second stage, both parties again invoke  $\mathcal{F}_{\mathrm{OT}}^{(T)_1,\mathbb{Z}_T}$  but this time with the sender and receiver roles reversed. The aim of this OT is to retrieve a sharing of the  $v^{\mathrm{th}}$  element from  $\mathrm{P_0}$ 's private set  $\mathcal{Y}_{T^*}$ . This can be done by having  $\mathrm{P_0}$ , acting as the OT sender, set up the OT sender strings in a way so that whenever  $\mathrm{P_1}$ , acting as the OT receiver, uses  $[v]_{1}$  as its choice index, then  $\mathrm{P_1}$  retrieves a sharing of the  $v^{\mathrm{th}}$  element from  $\mathcal{Y}_{T^*}$ .  $\mathrm{P_0}$  can set-up the OT strings in this desired fashion as it knows its own share of  $v$ , which is  $[v]_{0}$ , and can simply iterate over all possible values of  $[v]_{1}$  (there are  $T$  such possible values which is equal to the number of OT strings).

The protocol as described so far is not actually secure. The reason is that the value  $v$  is in the view of  $P_1$  as it was the one who sampled it. As a concrete attack, suppose that all the OT sender strings in the first OT happen to be a masking of 0 (which can happen with some

non-negligible probability). Then,  $\mathsf{P}_1$  knows that irrespective of what choice index  $\mathsf{P}_0$  uses, both will end up with a sharing of  $v = 0$  at the end of stage one. This knowledge of  $v$  implies that  $\mathsf{P}_1$  knows exactly which element of  $\mathsf{P}_0$ 's private set  $\mathcal{Y}_{T^*}$  will it retrieve (in a shared form) in the second stage. This is a leakage which we do not expect in an ideal setting (see Figure 8, Appendix C.2). To mitigate this leakage,  $\mathsf{P}_0$  locally shuffles the set  $\mathcal{Y}_{T^*}$  before starting the second stage. At a high-level, this shuffling breaks the correlation between  $v$  and the index of element retrieved from  $\mathcal{Y}_{T^*}$ .

Security and Efficiency. To formally prove security of  $\Pi_{\mathrm{rand}}$ , we define an ideal functionality  $\mathcal{F}_{\mathrm{rand}}$  (Figure 8, Appendix C.2) and show that  $\Pi_{\mathrm{rand}}$  securely realizes  $\mathcal{F}_{\mathrm{rand}}$  in the  $\mathcal{F}_{\mathrm{OT}}^{(T)_1,\mathbb{Z}_T}$  hybrid model (Theorem C.2, Appendix C.2). In terms of efficiency, the protocol simply performs two calls to the OT functionality  $\mathcal{F}_{\mathrm{OT}}^{(T)_1,\mathbb{Z}_T}$  which incurs 1 round and  $2\lambda \log T$  bits of communication in the offline phase. In the online phase, we have 4 rounds (since the two OTs need to be executed sequentially) and  $2(T + 1)\log T$  bits of communication (across both parties).

4.1.2 Secure bit sampling with private bias. In this protocol,  $\mathrm{P_0}$  holds a private bias value  $q_{\mathrm{fix}}$  represented in fixed-point format with a public precision  $f$ . Both parties would like to securely sample (a boolean sharing of) a biased bit  $b$  from the distribution Bernoulli  $\left(\frac{q_{\mathrm{fix}}}{2f}\right)$ .

Protocol. We describe a protocol for realizing this task in Figure 4.

Public input: Fixed point precision  $f \in \mathbb{N}$ .

Private input:  $\mathrm{P_0}$  holds a value  $q_{\mathrm{fix}} \in [0, 2^f)$ .

Output:  $\langle b\rangle$  where  $b\gets$  Bernoulli  $\left(\frac{q_{\mathrm{fix}}}{2^T}\right)$

(1)  $\mathrm{P_0}$  samples  $z\gets \{0,1\}$  
(2)  $\mathrm{P_0}$  samples a set  $S\subseteq [0,2^f)$  s.t.  $|S| = q_{\mathrm{fix}}$  
(3)  $\mathrm{P_1}$  samples  $r\gets [0,2^f)$  
(4)  $\mathrm{P_0}$  and  $\mathrm{P_1}$  invoke  $\mathcal{F}_{\mathrm{OT}}^{(2^f)_1),\mathbb{Z}_2}$

-  $\mathrm{P_0}$  acts as the sender. For all  $i\in [0,2^f)$ ,  $\mathrm{P_0}$  sets  $i^{\mathrm{th}}$  sender bit  $s_i = 1\oplus z$  if  $i\in S$  and  $0\oplus z$  otherwise.  
-  $\mathrm{P}_1$  acts as the receiver using  $r$  as the choice index.  
-  $\mathsf{P}_1$  retrieves  $s_r$ .  
(5)  $P_0$  outputs  $z$ .  
(6)  $\mathrm{P_1}$  outputs  $s_r$

Figure 4: Protocol  $\Pi_{\mathrm{biasBit}}$  for secure bit sampling with private bias.

The idea behind this protocol is simple: Both parties invoke  $\mathcal{F}_{\mathrm{OT}}^{(2f),\mathbb{Z}_2}$  where  $\mathsf{P}_0$  acts as the OT sender and sets a random subset of  $q_{\mathrm{fix}} / 2^f$  fraction of the sender strings to be 1 and the rest to be 0. Then,  $\mathsf{P}_1$  acts as the OT receiver and simply retrieves a random OT sender string. This will result in  $\mathsf{P}_1$  retrieving a bit  $b$  from Bernoulli  $(\frac{q_{\mathrm{fix}}}{2^f})$ . To have the output bit  $b$  in a secret-shared form

across both parties, instead of being available in clear to  $\mathsf{P}_1$ ,  $\mathsf{P}_0$  can simply mask all the OT sender strings using a random mask bit  $z$  and then interpreting  $z$  as its share of bit  $b$  whereas  $\mathsf{P}_1$  interprets the OT retrieved bit as its share of bit  $b$ .

Security and Efficiency. To formally prove the security of  $\Pi_{\mathrm{biasBit}}$  we define an ideal functionality  $\mathcal{F}_{\mathrm{biasBit}}$  (Figure 9 in Appendix C.3) and then show that  $\Pi_{\mathrm{biasBit}}$  securely realizes  $\mathcal{F}_{\mathrm{biasBit}}$  in the  $\mathcal{F}_{\mathrm{OT}}^{(2^f)_1},\mathbb{Z}_2$  hybrid model (Theorem C.3 in Appendix C.3).

In terms of efficiency, the protocol simply performs a single call to the OT functionality  $\mathcal{F}_{\mathrm{OT}}^{(2^f),\mathbb{Z}_2}$  which incurs 1 round and  $\lambda f$  bits of communication in the offline phase and 2 rounds and  $2^f +f$  bits of communication (across both parties) in the online phase.

4.1.3 Secure membership test. In this protocol, we have a public set  $\mathcal{Y} = \{0,\dots ,T - 1\}$ ,  $\mathrm{P_0}$  has a private set  $\mathcal{Y}_{T^*}\subseteq \mathcal{Y}_T$  of size  $T^{*}$ ,  $\mathrm{P_1}$  has a private element  $y\in \mathcal{Y}$ . Both parties would like to securely compute (a boolean sharing of) a bit  $b$  indicating whether  $y\in \mathcal{Y}_{T^*}$ . Protocol. We describe a protocol for realizing this task in Figure 5.

Public input: Set  $\mathcal{Y} = \{0,\dots ,T - 1\}$  , where  $T\in \mathbb{N}$

$\overline{\text{Private inputs:}}$ $\mathsf{P}_0$  holds  $\mathcal{Y}_{T^*} \subseteq \mathcal{Y}$  where  $T^* = |\mathcal{Y}_{T^*}|$  and  $\mathsf{P}_1$  holds  $y \in \mathcal{Y}$ .

Output:  $\langle b\rangle$  where  $b\coloneqq 1\{y\in \mathcal{Y}_{T^*}\}$

(1)  $\mathsf{P}_0$  samples  $z\gets \{0,1\}$  
(2)  $\mathsf{P}_0$  and  $\mathsf{P}_1$  invoke a  $\mathcal{F}_{\mathrm{OT}}^{(T),\mathbb{Z}_2}$ :  
-  $\mathrm{P_0}$  acts as the OT sender and sets the  $i^{\mathrm{th}}$  OT bit  $s_i = 1\{i\in Y_{T^*}\} \oplus z$  
-  $\mathrm{P}_1$  acts as the OT receiver with the choice index  $y$ .  
-  $\mathrm{P}_1$  retrieves  $s_{y}$  
(3)  $\mathrm{P_0}$  outputs  $z$  
(4)  $\mathrm{P_1}$  outputs  $s_{y}$

Figure 5: Protocol  $\Pi_{\mathrm{membership}}$  for secure membership test.

The idea behind the protocol is simple:  $\mathsf{P}_0$  and  $\mathsf{P}_1$  invoke a  $\mathcal{F}_{\mathrm{OT}}^{(T)}$ , where  $\mathsf{P}_0$  acts as a sender and sets the  $i^{\text{th}}$  OT sender string to be 1 iff  $i \in \mathcal{Y}_{T^*}$ . Then  $\mathsf{P}_1$  simply acts as the OT receiver using  $y$  as its choice index. It is easy to see that the output of  $\mathsf{P}_1$  will be 1 iff  $y \in \mathcal{Y}_{T^*}$ . In order to have the result of membership test be in a secret-shared form (instead of revealing it in clear to  $\mathsf{P}_1$ ),  $\mathsf{P}_0$  can simply mask its OT sender strings using a random bit  $z$  and output  $z$  as its share of the result. The OT receiver output of the  $\mathsf{P}_1$  together with the output of  $\mathsf{P}_0$  (which is  $z$ ) will then constitute a boolean sharing of the membership test result.

Security and Efficiency. To formally prove the security of  $\Pi_{\mathrm{membership}}$ , we define an ideal functionality  $\mathcal{F}_{\mathrm{membership}}$  (Figure 7 in Appendix C.1) and then show that  $\Pi_{\mathrm{membership}}$  securely realizes  $\mathcal{F}_{\mathrm{membership}}$  in the  $\mathcal{F}_{\mathrm{OT}}^{(T)_1,\mathbb{Z}_2}$  hybrid model (Theorem C.1 in Appendix C.1). In terms of efficiency, the protocol performs a single call to the OT functionality  $\mathcal{F}_{\mathrm{OT}}^{(T)_1,\mathbb{Z}_2}$  which incurs 1 round and  $\lambda \log T$  bits of communication in the offline phase and 2 rounds and  $T + \log T$  bits of communication (across both parties) in the online phase.

4.1.4 4-choose-1 secure multiplexer. In this protocol, both parties hold an arithmetic sharing of four values,  $(x^{0,0}, x^{0,1}, x^{1,0}, x^{1,1})$ , over  $\mathbb{Z}_T$  and a boolean sharing of two choice bits  $(c, d)$ . They would like to securely compute an (fresh) arithmetic sharing of  $x^{c,d}$ .

Protocol. We describe a protocol  $\Pi_{\mathrm{max}}^{(1)}$  for realizing this task using  $\mathcal{F}_{\mathrm{OT}}^{(4),\mathbb{Z}_T}$  in the full version, which follows from [58].

Security and Efficiency. To formally prove the security of  $\Pi_{\mathrm{max}}^{(4)}$ , we define an ideal functionality  $\mathcal{F}_{\mathrm{max}}^{(4)}$  (Figure 10, Appendix C.4) and then state that  $\Pi_{\mathrm{max}}^{(4)}$  securely realizes  $\mathcal{F}_{\mathrm{max}}^{(4)}$  in the  $\mathcal{F}_{\mathrm{OT}}^{(4)}, \mathbb{Z}_T$  hybrid model (Theorem C.4 in Appendix C.4). In terms of efficiency, the protocol performs two calls to the OT functionality  $\mathcal{F}_{\mathrm{OT}}^{(4)}, \mathbb{Z}_T$  which incurs 1 round and  $4\lambda$  bits of communication in the offline phase and 2 rounds (since the two OTs can be executed in parallel) and  $2(4\log T + 2)$  bits of communication (across both parties) in the online phase.

# 4.2 Overall Protocol

We will now describe the overall protocol  $\Pi_{\mathsf{RRwithPrior}}$  for realizing  $\mathcal{F}_{\mathsf{RRwithPrior}}$ . To do so, we will assume that parties have access to functionalities  $\mathcal{F}_*$  corresponding to the subprotocols  $\Pi_*$  where  $^*\in \{\mathrm{rand},\mathrm{membership},\mathrm{biasBit},\mathrm{mux}\}$ . These functionalities are described in Appendix C.

Protocol. Figure 6 describes our protocol  $\Pi_{\mathsf{RRwithPrior}}$  for securely realizing the  $\mathcal{F}_{\mathsf{RRwithPrior}}$  functionality introduced earlier. It is a simple combination of the modular sub-protocols as we described earlier in Table 1 followed by a final reconstruction of the perturbed label  $\widetilde{y}$  in the last step towards  $\mathsf{P}_0$ . The correctness of the overall protocol follows directly from the correctness of the underlying sub-protocols.

Security and Efficiency. To formally prove the security of  $\Pi_{\mathsf{RRwithPrior}}$ , we show (Theorem C.5 in Appendix C.5) that  $\Pi_{\mathsf{RRwithPrior}}$  (Figure 6) securely realizes  $\mathcal{F}_{\mathsf{RRwithPrior}}$  (Figure 2) in the  $\mathcal{F}_{\mathsf{membership}}, \mathcal{F}_{\mathsf{biasBit}}$ .

$\mathcal{F}_{\mathrm{max}}^{(4)}, \mathcal{F}_{\mathrm{rand}}$  hybrid model, with respect to passive corruption. The efficiency of  $\Pi_{\mathrm{RRwithPrior}}$  will be governed by the efficiency of the underlying sub-protocols namely  $\Pi_{\mathrm{membership}}, \Pi_{\mathrm{biasBit}}, \Pi_{\mathrm{max}}^{(4)}, \Pi_{\mathrm{rand}}$ . As each of these sub-protocols is invoked exactly once in  $\Pi_{\mathrm{RRwithPrior}}$ , the communication cost is simply the sum of the communication cost of each sub-protocol. Therefore, the offline and online communication cost of  $\Pi_{\mathrm{RRwithPrior}}$  comes out to be  $\lambda (3 \log T + f + 4)$  and  $\log T (2T + 11) + T + 2^f + f + 4$  bits respectively. In terms of rounds, the offline phase requires a single round as all the sub-protocols just require a single offline round for OT extension which can be performed in parallel.

For online rounds, we note that the sub-protocols for  $\mathcal{F}' = \{\mathcal{F}_{\mathrm{biasBit}}, \mathcal{F}_{\mathrm{membership}}, \mathcal{F}_{\mathrm{rand}}\}$  can be invoked in parallel as their inputs and outputs do not have any inter-dependency. However, the sub-protocol for  $\mathcal{F}_{\mathrm{max}}^{(4)}$  can only be invoked after the sub-protocols for  $\mathcal{F}'$  are completed because the output of  $\mathcal{F}'$  is fed as input to  $\mathcal{F}_{\mathrm{max}}^{(4)}$ . This means that the total online rounds for  $\Pi_{\mathrm{RRwithPrior}}$  will be 5 as we need maximum 3 online rounds for the sub-protocols

Public inputs: Number of classes  $T$ , label set  $\mathcal{Y} = \{0, \dots, T - 1\}$ , privacy parameter  $\epsilon \in \mathbb{R}_{\geq 0}$ , fixed point precision  $f \in \mathbb{N}$ , arithmetic sharing domain  $\mathbb{Z}_T$ .

Private inputs:  $\mathsf{P}_0$  holds a prior vector  $\vec{p} = \{p_i\}_{i\in [T]}$  where  $p_i\in \mathbb{R},p_i\in [0,1]$  and  $\sum_{i\in [T]}p_i = 1$  .  $\mathsf{P}_1$  holds a label  $y\in \mathcal{V}$  Output:  $\mathsf{P}_0$  outputs a perturbed label  $\widetilde{y}\in \mathcal{Y}$

(1)  $\mathsf{P}_0$  computes  $T^{*} = \arg \max_{t\in [T]}\left(\frac{e^{\epsilon}}{e^{\epsilon} + t - 1}\cdot \left(\sum_{i\in \mathcal{Y}_t}p_i\right)\right),$  where  $\mathcal{V}_t$  is the set of  $t$  labels with maximum  $p_i$  values.  
(2)  $\mathbb{P}_0$  sets  $\mathcal{Y}_{T^*}$  to be the set of  $T^{*}$  labels with maximum  $p_i$  values.  
(3)  $\mathrm{P_0}$  computes  $q_{\mathrm{fix}} = \left|\frac{e^{\epsilon} - 1}{e^{\epsilon} + f^{\epsilon} - 1}\cdot 2^{f}\right|$  
(4)  $\mathsf{P}_0$  and  $\mathsf{P}_1$  invoke  $\mathcal{F}_{\mathrm{biasBit}}^{\mathrm{c}}$ , where  $\tilde{\mathsf{P}}_0$  inputs  $q_{\mathrm{fix}}$ , and they receive shares  $[b_1]_0$  and  $[b_1]_1$  respectively.  
(5)  $\mathsf{P}_0$  and  $\mathbb{P}_1$  invoke  $\mathcal{F}_{\mathrm{membership}}$ , where  $\mathbb{P}_0$  inputs  $\mathcal{Y}_{T^*}$  and  $\mathbb{P}_1$  inputs  $y$ , and they receive shares  $[b_2]_0$  and  $[b_2]_1$  respectively.  
(6)  $\mathrm{P_0}$  and  $\mathrm{P_1}$  invoke  $\mathcal{F}_{\mathrm{rand}}$  , where  $\mathrm{P_0}$  inputs  $\mathcal{Y}_{T^*}$  , and they receive shares  $[z]]_0$  and  $[z]_{1}$  respectively.  
(7)  $\mathsf{P}_0$  and  $\mathsf{P}_1$  set  $\llbracket y\rrbracket_0 = 0\in \mathbb{Z}_T$  and  $\llbracket y\rrbracket_1 = y\in \mathbb{Z}_T$  respectively, where  $\llbracket y\rrbracket = (\llbracket y\rrbracket_0,\llbracket y\rrbracket_1)$  denotes a default sharing of the value  $y$  over  $\mathbb{Z}_T$  held by  $\mathsf{P}_1$  
(8)  $\mathrm{P_0}$  and  $\mathrm{P_1}$  invoke  $\mathcal{F}_{\mathrm{max}}^{(1)}$  using selection shares  $([[b_{1}]], [[b_{2}]])$  and value shares  $([[z]], [[z]], [[z]], [[y]])$ . They finally receive a sharing of  $[\widetilde{y}]$ , where  $\widetilde{y} = y$  if  $b_{1} \wedge b_{2} = 1$ , and  $z$  otherwise.  
(9)  $\mathrm{P_1}$  sends  $[\overline{y} ]_{1}$  to  $\mathbb{P}_0$  .  $\mathrm{P_0}$  then reconstructs  $\widetilde{y} := [\widetilde{y} ]_{0} + [\widetilde{y} ]_{1}$  (mod  $T$  ) and outputs it.

Figure 6: Protocol  $\Pi_{\text{RRwithPrior}}$  for securely computing RRWithPrior.

for  $\mathcal{F}'$  and 2 online rounds for the sub-protocol for  $\mathcal{F}_{\mathrm{mux}}^{(1)}$ . As an optimization, we note that this can be reduced to 4 rounds instead by parallelizing the third round of  $\Pi_{\mathrm{rand}}$  with the first round of  $\Pi_{\mathrm{mux}}^{(4)}$ . This is possible because the first round of  $\Pi_{\mathrm{mux}}^{(4)}$  is only dependent on the output of sub-protocols  $\Pi_{\mathrm{biasBit}}$ ,  $\Pi_{\mathrm{interval}}$ , both of which are completed by the second round. As a summary, we present the analytical costs of all our protocols in Table 2.

THEOREM 4.1 (SECURE RRWithPrior). Let  $T$  be the number of possible labels,  $f$  be a fixed point parameter and  $\lambda$  be a security parameter. There exists a protocol  $\Pi_{\mathsf{RRwithPrior}}$  (Fig.6) securely realizes  $\mathcal{F}_{\mathsf{RRwithPrior}}$  (Fig.2) in the  $\mathcal{F}_{\mathsf{OT}}$  hybrid model against semi-honest adversaries using  $\approx 2T\log T + 2^f$  bits of online communication and 4 online rounds. Using OT-extension to instantiate  $\mathcal{F}_{\mathsf{OT}}$ , we have  $\approx \lambda (3\log T + f)$  bits of offline communication and a single offline round.<sup>9</sup>

Proof. We refer the readers to Section 4.2 for efficiency analysis. For security, we take the following approach. First, we define functionalities  $\mathcal{F}_*$  in Appendix C corresponding to each of the subprotocols  $\Pi_*$  where  $^* \in \{\text{rand}, \text{membership}, \text{sample-bias-bit}, \text{mux}\}$  and show that  $\Pi_*$  securely realizes the functionality  $\mathcal{F}_*$  in the

Table 2: Analytical costs of  ${\Pi }_{\mathrm{{RR}}\text{withPrior }}$  sub-protocols. The blue highlighted numbers indicate concrete costs for  $T = {10},\lambda  = {128}$  and  $f = {10}$  . All protocols require a single offline round (due to OT extension). The costs presented here do not include the cost of "base OTs" as it is amortized away over large number of OT instances. The logarithm function log is w.r.t base 2.  

<table><tr><td>Protocol/Costs</td><td colspan="2">Online communication (bits)</td><td>Online rounds</td><td colspan="2">Offline communication (bits)</td></tr><tr><td>Πmembership</td><td colspan="2">T + log T 14</td><td>2</td><td colspan="2">λ log T 512</td></tr><tr><td>Πrand</td><td colspan="2">2(T + 1) log T 88</td><td>3</td><td colspan="2">2λ log T 1024</td></tr><tr><td>ΠbiasBit</td><td colspan="2">2f + f 1034</td><td>2</td><td colspan="2">λf 1280</td></tr><tr><td>Π(4)i max</td><td colspan="2">8 log T + 4 36</td><td>2</td><td colspan="2">4λ 512</td></tr><tr><td>ΠRRwithPrior</td><td colspan="2">log T(2T + 11) + T + 2f + f + 4 1172</td><td>4</td><td colspan="2">λ(3 log T + f + 4) 3328</td></tr></table>

$\mathcal{F}_{\mathrm{OT}}$  hybrid model. We then show (Theorem C.5, Appendix C) that  $\Pi_{\mathrm{RRwithPrior}}$  (Figure 6) securely realizes  $\mathcal{F}_{\mathrm{RRwithPrior}}$  (Figure 2) in the  $\mathcal{F}_{\mathrm{membership}}, \mathcal{F}_{\mathrm{biasBit}}, \mathcal{F}_{\mathrm{mux}}^{(1)}, \mathcal{F}_{\mathrm{rand}}$  hybrid model. By invoking the UC composability theorem [17], it follows that  $\Pi_{\mathrm{RRwithPrior}}$  securely realizes  $\mathcal{F}_{\mathrm{RRwithPrior}}$  in the  $\mathcal{F}_{\mathrm{OT}}$  hybrid model if the calls to  $\mathcal{F}_*$  are replaced by calls to  $\Pi_*$  for  $^* \in \{\mathrm{rand}, \mathrm{membership}, \mathrm{sample-bias-bit}, \mathrm{mux}\}$ .

Note that RRWithPrior mechanism is aimed towards adding Label DP guarantee for model training on classification tasks. Ghazi et al.[36] recently proposed a variant called Randomized Response on Bins (RROnBins) which handles regression tasks. While the focus of this work is specifically on RRWithPrior, our techniques can also be extended to securely compute RROnBins. Due to space limitation, we refer the readers to the full version for details.

# 5 Experimental Evaluation

Implementation Details. We implement our system in  $\mathrm{C}++$  and Python 3. Our system implements the proposed secure protocol  $\Pi_{\mathbb{R}\mathbb{R}\mathbb{w}\mathbb{t}\mathbb{P}\mathbb{r}}$  (Figure 6) and applies it to train neural networks with LabelIDP using LP-MST (Algorithm 2).  $C++$  coordinates the whole computation and executes the 2PC protocols. At each LP-MST iteration, the  $C++$  engine makes two invocations to Python scripts that use the Keras [21] interface for neural networks with TensorFlow [14] backend: (1) forward propagation to compute the priors (Line 6 in Algorithm 2), and (2) model training on the randomized labels (Line 9 in Algorithm 2). We embed Python in  $C++$  using  $C++$  's default application programmer's interface to Python (see the Python.h header). This architecture enables us to use Python's convenient libraries for deep learning and linear algebra, including Keras and TensorFlow, and support any (Keras-implemented) model. We note some interesting aspects of our implementation:

- We store the neural network architecture, the model weights, and the training configuration (e.g. loss function, optimizer, etc.) in HDF5 file format. Keras' API provides functions to load from and save to this format. Note that this approach is highly modular as it allows us to easily switch to a completely different neural network without having to modify code.  
- In our codebase, we include an efficient implementation of IKNP OT extension [43], including the state-of-the-art optimizations [5, 41]. We precompute a large number of random 1-out-of-2 OTs in the offline phase, and convert them into 1-out-of- $N$  random OTs in a straightforward way via  $\log N$  1-out-of-2 random OTs. In the online phase, we then construct 1-out-of- $N$  chosen OTs from the precomputed 1-out-of- $N$  random OTs with Beaver's classic trick [6].

- Our system includes server/client code with network communication implemented using gRPC's asynchronous APIs.  
- Our implementation has end-to-end tests written in the GoogleTest library [40].  
- Finally, we use the Bazel build system [39].

Datasets. We run our experiments on 2 datasets. MNIST [25] consists of  $28 \times 28$  image inputs (i.e. 784 features) and 10 classes. The training set contains 60,000 examples; the testing set contains 10,000. CIFAR-10 [48] consists of  $32 \times 32$  image inputs with 3 channels (i.e. 3072 features) and 10 classes. The training set contains 50,000 examples; the testing set contains 10,000.

Network Architecture and Training Configuration. For MNIST, we use a simple convolutional neural network (CNN) that starts with two convolutional layers, each followed by max-pooling to reduce the spatial dimensions of the feature maps. After flattening the output, we use a dropout layer to reduce overfitting, and apply a dense softmax layer to predict one of the 10 digit classes. We compile the model using categorical cross-entropy loss and the Adam optimizer. We train the model over 15 epochs and a batch size of 128. We reserve 6,000 images (10% of the official 60,000-image training split) as a validation set, used solely to monitor generalization: validation loss and accuracy are logged after each epoch but never influence gradients, early stopping, or hyperparameter tuning. For CIFAR-10, we implement a ResNet-18 V2 architecture with data augmentation and a custom learning rate scheduler. We start with convolutional layers, followed by ResNet blocks that downsample the spatial dimensions while increasing filter counts, and we conclude with global average pooling and a softmax output for classification. To improve generalization, we apply data augmentation techniques such as random horizontal flips and width/height shifts. We train the model using the SGD optimizer with a momentum of 0.9 and an initial learning rate of 0.4, which decays over time through a custom learning rate schedule. The learning rate ramps up during the first 30 epochs before decaying in later stages. We train the model for 35 epochs with a batch size of 512. For all experiments, we use 2 LP-MST iterations and split the dataset equally between these iterations.

Experimental setup. We run our MNIST experiments on two Ubuntu 20.04 LTS compute-optimized c2-standard-8 Google Cloud instances with 32 GB RAM and Intel Xeon CPU at 3.1 GHz clock rate. For CIFAR-10, the machine that runs the deep learning training and prior computation is replaced with an Ubuntu 20.04 LTS g2-standard-32 Google Cloud instance with a single NVIDIA L4 GPU, 128GB RAM, and Intel Xeon CPU at 2.2GHz clock rate. In the LAN

Table 3: We benchmark LP-MST for different  $\epsilon$  (DP privacy budget) and  $f$  (fixed-point precision). We fix the number of LP-MST iterations to 2. We compare test dataset accuracy of LP-MST with  $\Pi_{\text{RRwithPrior}}$  against LP-MST with plaintext RRWithPrior (in parentheses). We present runtime (LAN and WAN) and communication for the offline phase, online phase, and total (offline + online). In all executions, offline phase uses one round of interaction, while the online phase requires 8. All wall-clock times represent the maximum of the client and server; all communication costs represent the sum of the client and server. "2PC Only" represents the running time overhead of only  $\Pi_{\text{RRwithPrior}}$ ; "Full Training" represents the total runtime of LP-MST including  $\Pi_{\text{RRwithPrior}}$ .  

<table><tr><td></td><td colspan="3">MNIST (15 Keras epochs)</td><td colspan="3">CIFAR-10 (35 Keras epochs)</td></tr><tr><td rowspan="3">Fixed-point precision fAccuracy</td><td colspan="6">ε = 1</td></tr><tr><td colspan="3">1293.8% (93.7%)</td><td colspan="3">1352.6 % (53.0%)</td></tr><tr><td>Offline</td><td>Online</td><td>Total</td><td>Offline</td><td>Online</td><td>Total</td></tr><tr><td>Communication</td><td>25.69 MB</td><td>237.00 MB</td><td>262.69 MB</td><td>22.18 MB</td><td>392.82 MB</td><td>415.00 MB</td></tr><tr><td>LAN{2PC Only}</td><td>19.12 sec</td><td>15.32 sec</td><td>34.44 sec</td><td>32.63 sec</td><td>30.06 sec</td><td>62.69 sec</td></tr><tr><td>Full Training</td><td>-</td><td>-</td><td>3.67 min</td><td>-</td><td>-</td><td>33.27 min</td></tr><tr><td>WAN{2PC Only}</td><td>19.70 sec</td><td>19.24 sec</td><td>38.94 sec</td><td>33.42 sec</td><td>42.36 sec</td><td>75.78 sec</td></tr><tr><td>Full Training</td><td>-</td><td>-</td><td>3.75 min</td><td>-</td><td>-</td><td>33.49 min</td></tr><tr><td rowspan="3">Fixed-point precision fAccuracy</td><td colspan="6">ε = 3</td></tr><tr><td colspan="3">1098.5% (98.6%)</td><td colspan="3">1288.1% (88.7%)</td></tr><tr><td>Offline</td><td>Online</td><td>Total</td><td>Offline</td><td>Online</td><td>Total</td></tr><tr><td>Communication</td><td>23.86 MB</td><td>61.22 MB</td><td>85.08 MB</td><td>21.42 MB</td><td>197.50 MB</td><td>218.92 MB</td></tr><tr><td>LAN{2PC Only}</td><td>4.15 sec</td><td>4.76 sec</td><td>8.91 sec</td><td>16.09 sec</td><td>14.69 sec</td><td>30.78 sec</td></tr><tr><td>Full Training</td><td>-</td><td>-</td><td>3.25 min</td><td>-</td><td>-</td><td>32.74 min</td></tr><tr><td>WAN{2PC Only}</td><td>4.82 sec</td><td>6.64 sec</td><td>11.46 sec</td><td>16.82 sec</td><td>19.24 sec</td><td>36.06 sec</td></tr><tr><td>Full Training</td><td>-</td><td>-</td><td>3.29 min</td><td>-</td><td>-</td><td>32.83 min</td></tr><tr><td rowspan="3">Fixed-point precision fAccuracy</td><td colspan="6">ε = 8</td></tr><tr><td colspan="3">899.1% (99.1%)</td><td colspan="3">1092.8% (93.5%)</td></tr><tr><td>Offline</td><td>Online</td><td>Total</td><td>Offline</td><td>Online</td><td>Total</td></tr><tr><td>Communication</td><td>22.03 MB</td><td>17.26 MB</td><td>39.29 MB</td><td>19.89 MB</td><td>51.02 MB</td><td>70.91 MB</td></tr><tr><td>LAN{2PC Only}</td><td>1.18 sec</td><td>2.24 sec</td><td>3.42 sec</td><td>3.67 sec</td><td>4.62 sec</td><td>8.29 sec</td></tr><tr><td>Full Training</td><td>-</td><td>-</td><td>3.16 min</td><td>-</td><td>-</td><td>32.37 min</td></tr><tr><td>WAN{2PC Only}</td><td>1.77 sec</td><td>3.72 sec</td><td>5.49 sec</td><td>4.49 sec</td><td>7.02 sec</td><td>11.51 sec</td></tr><tr><td>Full Training</td><td>-</td><td>-</td><td>3.19 min</td><td>-</td><td>-</td><td>32.42 min</td></tr></table>

setting, we deploy both instances in the us-central1 region, with 0.12ms mean network latency and  $\approx 1.9\mathrm{GB / s}$  bandwidth. In the WAN setting, we deploy one instance in us-central1 and the other in us-west1. The mean network latency is  $31.30\mathrm{ms}$  and the bandwidth  $\approx 93\mathrm{MB / s}$ . The client and the server execute their computation simultaneously in each round. They proceed to the next round once both parties have completed the computation and transferred the messages to one another. As LP-MST is a randomized algorithm (due to RRWithPrior and Keras model training), we take mean averages over 10 runs for more consistent results.

Goal of our evaluation. [35] already demonstrates that RRWithPrior provides more accurate results than vanilla RR (and other approaches) while maintaining the same level of privacy. We do not repeat

their experiments. The goal of our evaluation is to show that RRWithPrior, when replaced with our proposed secure version  $\Pi_{\text{RRwithPrior}}$ , does not introduce significant runtime overhead or accuracy loss in the context of LP-MST training. In other words, given a fixed model architecture, using  $\Pi_{\text{RRwithPrior}}$  to randomize the labels (rather than randomizing them in cleartext using RRWithPrior) does not significantly reduce the overall training accuracy or increase the running time of LP-MST. Hence, we do not try to find the most performant network architecture and training parameters (which is purely an ML task). We also note that the running time and communication cost of our  $\Pi_{\text{RRwithPrior}}$  is independent of the model as  $\Pi_{\text{RRwithPrior}}$  is only used to randomize each label in the dataset exactly once.

Table 4: This table shows the concrete cost of a single execution of our  $\Pi_{\text{RRwithPrior}}$  protocol for different values of the fixed-point precision  $(f)$ . We also show the improvement and degradation factor, w.r.t. a baseline approach, indicated by green and red numbers respectively within parentheses. The baseline approach refers to a protocol execution using the semi-honest version of  $\text{SPDZ}_{2^k}$  protocol implemented in the MP-SPDZ [46]. The communication cost is across both parties (client and server) combined. The offline cost is amortized over 1000 executions.  

<table><tr><td colspan="2">Fixed-point precision (f)</td><td>8</td><td>10</td><td>15</td><td>20</td></tr><tr><td rowspan="3">Communication (KB)</td><td>Offline</td><td>0.43 (218.2×)</td><td>0.46 (211.5×)</td><td>0.54 (193.3×)</td><td>0.62 (179.9×)</td></tr><tr><td>Online</td><td>0.34 (5.2×)</td><td>1.09 (1.7×)</td><td>32.09 (16×)</td><td>1024.09 (468.2×)</td></tr><tr><td>Total</td><td>0.77 (124.5×)</td><td>1.55 (64.4×)</td><td>32.63 (3.3×)</td><td>1024.71 (9×)</td></tr><tr><td rowspan="3">Rounds</td><td>Offline</td><td>2 (14×)</td><td>2 (14×)</td><td>2 (14×)</td><td>2 (14×)</td></tr><tr><td>Online</td><td>4 (11.8×)</td><td>4 (11.8×)</td><td>4 (12.3×)</td><td>4 (12.3×)</td></tr><tr><td>Total</td><td>6 (12.5×)</td><td>6 (12.5×)</td><td>6 (12.8×)</td><td>6 (12.8×)</td></tr><tr><td rowspan="3">LAN runtime (ms)</td><td>Offline</td><td>0.12 (8×)</td><td>0.18 (5.6×)</td><td>2.78 (2.4×)</td><td>102.28 (79.3×)</td></tr><tr><td>Online</td><td>2.11 (2.9×)</td><td>2.21 (1.7×)</td><td>4.54 (1.4×)</td><td>88.80 (14.5×)</td></tr><tr><td>Total</td><td>2.23 (3.2×)</td><td>2.39 (2×)</td><td>7.32 (1×)</td><td>191.08 (25.8×)</td></tr><tr><td rowspan="3">WAN runtime (ms)</td><td>Offline</td><td>0.50 (118.3×)</td><td>0.59 (108.2×)</td><td>3.17 (23.2×)</td><td>102.33 (1.3×)</td></tr><tr><td>Online</td><td>315.08 (3.4×)</td><td>320.66 (3.3×)</td><td>365.97 (3×)</td><td>661.62 (1.7×)</td></tr><tr><td>Total</td><td>315.58 (3.6×)</td><td>321.25 (3.5×)</td><td>369.14 (3.2×)</td><td>763.95 (1.6×)</td></tr></table>

LP-MST accuracy experiments. We now show that  $\Pi_{\text{RRwithPrior}}$  does not significantly degrade the accuracy of LP-MST w.r.t. plaintext RRWithPrior. Table 3 shows that for all experiments the accuracy differs by at most  $1\%$ . Note that a larger number of fractional bits  $f$  can decrease this difference at the expense of increasing the runtime and communication cost (as we will discuss next).

LP-MST runtime and communication experiments. As shown in the '2PC Only' rows of Table 2, the cost of  $\Pi_{\text{RRwithPrior}}$  during full training in our most computationally intensive CIFAR-10 experiment is less than 1.3 minutes, whereas the total training time exceeds 30 minutes. Our 2PC requires 2 rounds of interaction to preprocess OTs in the offline phase and 4 rounds per online iteration, which is consistent with our analytical estimates in Table 2.

Microbenchmarking  $\Pi_{\text{RRwithPrior}}$ . In Table 4, we show the concrete cost of a single execution of the  $\Pi_{\text{RRwithPrior}}$  protocol for different values of fixed-point precision  $(f)$ . Although this work is the first to address the question of efficiently computing RRWithPrior using 2PC, we can compare our protocol against a baseline approach using generic 2PC techniques known in the literature. To that end, we establish a tight baseline by executing the RRWithPrior computation, as described in Algorithm 1 (i.e. without our simplification in Sec 4), via semi-honest version of the popular and highly performant SPDZ protocol [22, 23] over  $\mathbb{Z}_{2^k}$  ring as implemented (by the name "semi2k") in the widely used MP-SPDZ library [46]. We use a standard 64 bit ring along with the local share conversion optimization as suggested by the MP-SPDZ compiler. We use this implementation to benchmark the concrete cost of the baseline approach on the same experimental setup as our approach and highlight the improvement/degradation factor of our approach (w.r.t. baseline) in Table 4.

We note that as  $f$  increases, the online communication cost of our approach increases, thus reducing our improvement factor w.r.t the baseline approach. However, as indicated by the accuracy values in Table 3, values of  $f \in [8,15]$  suffice to get good accuracy (compared to the insecure plaintext approach). For these values of  $f$ , our approach offers  $3.3 \times -124.5 \times$  improvement in total communication cost,  $\approx 12.5 \times$  improvement in total rounds,  $1 \times -3.2 \times$

improvement in total LAN runtime and  $3.2 \times -3.6 \times$  improvement in total WAN runtime.

Scalability of our experiments. Note that the ML training happens outside 2PC on the server side on the noisy labels received from each client. The only part executed inside 2PC is the prior-based RR mechanism, which securely computes and releases the noisy labels to the server. Beyond this one-shot 2PC interaction between each client and the server, the remaining computation on the server side is identical to the traditional ML training on plaintext (but DP perturbed) labels. This leads to the following conclusions: i) Each client's communication/computation cost is independent of the total number of clients in the system. However, the server's communication/computation cost across all clients scales linearly with the number of clients as expected. ii) Since the number of clients is identical to the training set size (as each client is holding a single label $^{10}$ ), the cost dependency on the training set size is identical to the cost dependency on the number of clients. iii) The size/complexity of the ML model does not affect the 2PC communication/computation cost of the server. It only affects the running time and memory consumption of the "non-2PC" part, which is ML training, in the same way that the model size would affect the time/memory cost of vanilla ML training.

To illustrate the scalability of  $\Pi_{\mathsf{RRwithPrior}}$  we perform a batch of  $10^{6}$  executions of  $\Pi_{\mathsf{RRwithPrior}}$  protocol. This corresponds to  $10^{6}$  clients, each holding a single label, interacting with the server to randomize their labels securely. For  $f = 10, T = 10$ , this requires 366 MB (resp. 288 MB) of communication in the offline (resp. online) phases. In terms of runtime, we get 20 s (resp. 37 s) on LAN in the offline (resp. online) phases and 26 s (resp. 44 s) on WAN in the offline (resp. online) phases.

# Acknowledgments

We thank Lawrence Roy for helpful discussions.

# References

[1] 2023. Privacy-preserving metrics for Firefox. https://divviup.org/blog/divvi-up-in-firefox/.  
[2] Martin Abadi, Andy Chu, Ian Goodfellow, H Brendan McMahan, Ilya Mironov, Kunal Talwar, and Li Zhang. 2016. Deep learning with differential privacy. In Proceedings of the 2016 ACM SIGSAC conference on computer and communications security. 308-318.  
[3] Jayadev Acharya, Kallista Bonawitz, Peter Kairouz, Daniel Ramage, and Ziteng Sun. 2020. Context Aware Local Differential Privacy. In Proceedings of the 37th International Conference on Machine Learning.  
[4] Nitin Agrawal, Ali Shahin Shamsabadi, Matt J. Kusner, and Adrià Gasón. [n.d.]. QUOTIENT: Two-Party Secure Neural Network Training and Prediction. In Proceedings of the 2019 ACM SIGSAC Conference on Computer and Communications Security, CCS 2019, London, UK, November 11-15, 2019, Lorenzo Cavallaro, Johannes Kinder, XiaoFeng Wang, and Jonathan Katz (Eds.).  
[5] Gilad Asharov, Yehuda Lindell, Thomas Schneider, and Michael Zohner. 2013. More efficient oblivious transfer and extensions for faster secure computation. In Proceedings of the 2013 ACM SIGSAC conference on Computer & communications security. 535-548.  
[6] Donald Beaver. 1995. Precomputing Oblivious Transfer. In CRYPTO'95 (LNCS, Vol. 963), Don Coppersmith (Ed.). Springer, Heidelberg, 97-109. doi:10.1007/3-540-44750-4 8  
[7] James Henry Bell, Kallista A. Bonawitz, Adrià Gascon, Tancrede Lepoint, and Mariana Raykova. 2020. Secure Single-Server Aggregation with (Poly)Logarithmic Overhead. In CCS. ACM, 1253–1269.  
[8] Michael Ben-Or, Shafi Goldwasser, and Avi Wigerson. 1988. Completeness Theorems for Non-Cryptographic Fault-Tolerant Distributed Computation (Extended Abstract). In 20th ACM STOC. ACM Press, 1-10. doi:10.1145/62212.62213  
[9] Ari Biswas and Graham Cormode. 2023. Interactive proofs for differentially private counting. In Proceedings of the 2023 ACM SIGSAC Conference on Computer and Communications Security. 1919-1933.  
[10] Andrea Bittau, Ülfar Erlingsson, Petros Maniatis, Ilya Mironov, Ananth Raghunathan, David Lie, Mitch Rudominer, Ushasree Kode, Julien Tinnes, and Bernhard Seefeld. 2017. Prochlo: Strong Privacy for Analytics in the Crowd. In Proceedings of the 26th Symposium on Operating Systems Principles, Shanghai, China, October 28-31, 2017.  
[11] Kallista A. Bonawitz, Hubert Eichner, Wolfgang Grieskamp, Dzmitry Huba, Alex Ingerman, Vladimir Ivanov, Chloe Kiddon, Jakub Konečny, Stefano Mazzocchi, Brendan McMahan, Timon Van Overveldt, David Petrou, Daniel Ramage, and Jason Roselander. 2019. Towards Federated Learning at Scale: System Design. In MLSys. mlsys.org.  
[12] Kallista A. Bonawitz, Vladimir Ivanov, Ben Kreuter, Antonio Marcedone, H. Brendan McMahan, Sarvar Patel, Daniel Ramage, Aaron Segal, and Karn Seth. 2017. Practical Secure Aggregation for Privacy-Preserving Machine Learning. In CCS. ACM, 1175-1191.  
[13] Elette Boyle, Niv Gilboa, and Yuval Ishai. 2019. Secure computation with preprocessing via function secret sharing. In Theory of Cryptography: 17th International Conference, TCC 2019, Nuremberg, Germany, December 1-5, 2019, Proceedings, Part I 17. Springer, 341-371.  
[14] Google Brain. 2015. TensorFlow: Large-Scale Machine Learning on Heterogeneous Systems. https://www.tensordflow.org/.  
[15] Gilles Brassard, Claude Crépeau, and Jean-Marc Robert. 1986. All-or-nothing disclosure of secrets. In Conference on the Theory and Application of Cryptographic Techniques. Springer, 234-238.  
[16] Robert Istvan Busa-Fekete, Andres Munoz Medina, Umar Syed, and Sergei Vassilitskii. 2023. Label differential privacy and private training data release. In International Conference on Machine Learning. PMLR, 3233-3251.  
[17] Ran Canetti. 2001. Universally composable security: A new paradigm for cryptographic protocols. In Proceedings 42nd IEEE Symposium on Foundations of Computer Science. IEEE, 136-145.  
[18] Jeffrey Champion, Abhi Shelat, and Jonathan Ullman. 2019. Securely sampling biased coins with applications to differential privacy. In Proceedings of the 2019 ACM SIGSAC Conference on Computer and Communications Security. 603-614.  
[19] Albert Cheu, Adam D. Smith, Jonathan Ullman, David Zeber, and Maxim Zhilyaev. 2019. Distributed Differential Privacy via Shuffling. In EUROCRYPT 2019, Part I (LNCS, Vol. 11476), Yuval Ishai and Vincent Rijmen (Eds.). Springer, Heidelberg, 375-403. doi:10.1007/978-3-030-17653-2_13  
[20] Seung Geol Choi, Dana Dachman-Soled, S Dov Gordon, Linsheng Liu, and Arkady Yerukhimovich. 2022. Secure sampling with sublinear communication. In Theory of Cryptography Conference. Springer, 348-377.  
[21] François Chollet et al. 2015. Keras. https://keras.io.  
[22] Ronald Cramer, Ivan Damgård, Daniel Escudero, Peter Scholl, and Chaoping Xing. 2018. SPDZ2k: Efficient MPC mod  $2^k$  for Dishonest Majority. In Annual International Cryptology Conference. Springer. 769-798.  
[23] Ivan Damgård, Valerio Castro, Nigel Smart, and Sarah Zakarias. 2012. Multiparty Computation from Somewhat Homomorphic Encryption. In Advances in Cryptology - CRYPTO 2012, Reihaneh Safavi-Naini and Ran Canetti (Eds.). Springer

Berlin Heidelberg, Berlin, Heidelberg, 643-662.  
[24] Sankha Das, Sayak Ray Chowdhury, Nishanth Chandran, Divya Gupta, Satya Lokam, and Rahul Sharma. 2024. Communication Efficient Secure and Private Multi-Party Deep Learning. Cryptology ePrint Archive (2024).  
[25] Li Deng. 2012. The mnist database of handwritten digit images for machine learning research. IEEE Signal Processing Magazine 29, 6 (2012), 141-142.  
[26] Giovanni Di Crescenzo, Tal Malkin, and Rafail Ostrovsky. 2000. Single database private information retrieval implies oblivious transfer. In Advances in Cryptology—EUROCRYPT 2000: International Conference on the Theory and Application of Cryptographic Techniques Bruges, Belgium, May 14–18, 2000 Proceedings 19, Springer, 122–138.  
[27] Diemert Eustache, Betlei Artem, Christophe Renaudin, and Amini Massih-Reza. 2018. A Large Scale Benchmark for Uplift Modeling. In Proceedings of the AdKDD and TargetAd Workshop, KDD, London, United Kingdom, August, 20, 2018. ACM.  
[28] Cynthia Dwork, Krishnaram Kenthapadi, Frank McSherry, Ilya Mironov, and Moni Naor. 2006. Our data, ourselves: Privacy via distributed noise generation. In Advances in Cryptology-EUROCRYPT 2006: 24th Annual International Conference on the Theory and Applications of Cryptographic Techniques, St. Petersburg, Russia, May 28-June 1, 2006. Proceedings 25. Springer, 486-503.  
[29] Cynthia Dwork, Frank McSherry, Kobbi Nissim, and Adam Smith. 2006. Calibrating Noise to Sensitivity in Private Data Analysis. In TCC 2006 (LNCS, Vol. 3876), Shai Halevi and Tal Rabin (Eds.). Springer, Heidelberg, 265-284. doi:10.1007/11681878_14  
[30] Cynthia Dwork, Frank McSherry, Kobbi Nissim, and Adam Smith. 2006. Calibrating noise to sensitivity in private data analysis. In Theory of Cryptography: Third Theory of Cryptography Conference, TCC 2006, New York, NY, USA, March 4-7, 2006. Proceedings 3. Springer, 265-284.  
[31] Reo Eriguchi, Atsunori Ichikawa, Noboru Kunihiro, and Koji Nuida. 2022. Efficient noise generation protocols for differentially private multiparty computation. IEEE Transactions on Dependable and Secure Computing 20, 6 (2022), 4486-4501.  
[32] Ülfar Erlingsson, Vitaly Feldman, Ilya Mironov, Ananth Raghunathan, Kunal Talwar, and Abhradeep Thakurta. 2019. Amplification by Shuffling: From Local to Central Differential Privacy via Anonymity. In Proceedings of the Thirtieth Annual ACM-SIAM Symposium on Discrete Algorithms (SODA '19).  
[33] Hossein Esfandiari, Vahab Mirrokni, Umar Syed, and Sergei Vassilvitskii. 2022. Label differential privacy via clustering. In International Conference on Artificial Intelligence and Statistics. PMLR, 7055-7075.  
[34] Mani Malek Esmaeili, Ilya Mironov, Karthik Prasad, Igor Shilov, and Florian Tramér. 2021. Antipodes of Label Differential Privacy: PATE and ALIBI. In Advances in Neural Information Processing Systems 34: Annual Conference on Neural Information Processing Systems 2021, NeurIPS 2021, December 6-14, 2021, virtual, Marc'Aurelio Ranzato, Alina Beygelzimer, Yann N. Dauphin, Percy Liang, and Jennifer Wortman Vaughan (Eds.).  
[35] Badih Ghazi, Noah Golowich, Ravi Kumar, Pasin Manurangsi, and Chiyuan Zhang. 2021. Deep learning with label differential privacy. Advances in neural information processing systems 34 (2021), 27131-27145.  
[36] Badih Ghazi, Pritsih Kamath, Ravi Kumar, Ethan Leeman, Pasin Manurangsi, Avinash Varadarajan, and Chiyuan Zhang. 2022. Regression with Label Differential Privacy. arXiv preprint arXiv:2212.06074 (2022).  
[37] Oded Goldreich. 2009. Foundations of Cryptography: Volume 2, Basic Applications. Cambridge University Press.  
[38] Xueluan Gong, Qian Wang, Yanjiao Chen, Wang Yang, and Xinchang Jiang. 2021. Model extraction attacks and defenses on cloud-based machine learning models. IEEE Communications Magazine 58, 12 (2021), 83-89.  
[39] Google. 2022. Bazel. https://bazel.build/.  
[40] Google. 2023. GoogleTest - Google Testing and Mocking Framework. https://github.com/google/googletest.  
[41] Chun Guo, Jonathan Katz, Xiao Wang, and Yu Yu. 2020. Efficient and secure multiparty computation from fixed-key block ciphers. In 2020 IEEE Symposium on Security and Privacy (SP). IEEE, 825-841.  
[42] Gauri Gupta, Krithika Ramesh, Anwesh Bhattacharya, Divya Gupta, Rahul Sharma, Nishanth Chandran, and Rijurekha Sen. 2023. End-to-end Privacy Preserving Training and Inference for Air Pollution Forecasting with Data from Rival Fleets. In Privacy Enhancing technologies Symposium (PETS) 2023.  
[43] Yuval Ishai, Joe Kilian, Kobbi Nissim, and Erez Petrank. 2003. Extending oblivious transfers efficiently. In Annual International Cryptology Conference. Springer, 145-161.  
[44] Yuval Ishai, Eyal Kushilevitz, Sigurd Meldgaard, Claudio Orlandi, and Anat Paskin-Cherniavsky. 2013. On the power of correlated randomness in secure computation. In Theory of Cryptography: 10th Theory of Cryptography Conference, TCC 2013, Tokyo, Japan, March 3-6, 2013. Proceedings. Springer, 600-620.  
[45] Hannah Keller, Helen Möllering, Thomas Schneider, Oleksandr Tkachenko, and Liang Zhao. 2024. Secure Noise Sampling for DP in MPC with Finite Precision. In Proceedings of the 19th International Conference on Availability, Reliability and Security. 1-12.  
[46] Marcel Keller. 2020. MP-SPDZ: A versatile framework for multi-party computation. In Proceedings of the 2020 ACM SIGSAC conference on computer and

communications security. 1575-1590.  
[47] Joe Kilian. 1988. Founding cryptography on oblivious transfer. In Proceedings of the twentieth annual ACM symposium on Theory of computing. 20-31.  
[48] Alex Krizhevsky. 2009. CIFAR-10 (Canadian Institute for Advanced Research). (2009). http://www.cs.toronto.edu/~kriz/cifar.html  
[49] Eyal Kushilevitz, Yehuda Lindell, and Tal Rabin. 2006. Information-theoretically secure protocols and security under composition. In Proceedings of the thirty-eighth annual ACM Symposium on Theory of Computing, 109-118.  
[50] Eyal Kushlevitz and Rafail Ostrovsky. 1997. Replication is not needed: Single database, computationally-private information retrieval. In Proceedings 38th annual symposium on foundations of computer science. IEEE, 364-373.  
[51] Jiacheng Liang, Ren Pang, Changjiang Li, and Ting Wang. 2024. Model extraction attacks revisited. In Proceedings of the 19th ACM Asia Conference on Computer and Communications Security. 1231-1245.  
[52] Yehuda Lindell. 2017. How to simulate it-a tutorial on the simulation proof technique. Tutorials on the Foundations of Cryptography: Dedicated to Oded Goldreich (2017), 277-346.  
[53] Mani Malek Esmaeili, Ilya Mironov, Karthik Prasad, Igor Shilov, and Florian Tramer. 2021. Antipodes of label differential privacy: Pate and alibi. Advances in Neural Information Processing Systems 34 (2021), 6934-6945.  
[54] Ilya Mironov. 2012. On significance of the least significant bits for differential privacy. In Proceedings of the 2012 ACM conference on Computer and communications security. 650-661.  
[55] Moni Naor and Benny Pinkas. 1999. Oblivious transfer and polynomial evaluation. In Proceedings of the thirty-first annual ACM symposium on Theory of computing, 245-254.  
[56] PATCG. 2023. Private Conversion Optimisation. https://github.com/patcg/meetings/issues/117.  
[57] Deevashwar Rathee, Anwesh Bhattacharya, Divya Gupta, Rahul Sharma, and Dawn Song. 2023. Secure Floating-Point Training. In *Usenix Security Symposium* 2023.  
[58] Deevashwar Rathee, Mayank Rathee, Nishant Kumar, Nishanth Chandran, Divya Gupta, Aseem Rastogi, and Rahul Sharma. 2020. CypTFlow: Practical 2-Party Secure Inference. In ACM CCS 2020, Jay Ligatti, Xinming Ou, Jonathan Katz, and Giovanni Vigna (Eds.). ACM Press, 325-342. doi:10.1145/3372297.3417274  
[59] César Sabater, Florian Hahn, Andreas Peter, and Jan Ramon. 2023. Private sampling with identifiable cheaters. Proceedings on Privacy Enhancing Technologies 2023, 2 (2023).  
[60] XU Shirong, Chendi Wang, Will Wei Sun, and Guang Cheng. 2023. Binary classification under local label differential privacy using randomized response mechanisms. Transactions on Machine Learning Research (2023).  
[61] Tatsuya Takemura, Naoto Yanai, and Toru Fujiwara. 2020. Model extraction attacks on recurrent neural networks. Journal of Information Processing 28 (2020), 1010-1024.  
[62] Kunal Talwar, Shan Wang, Audra McMillan, Vojta Jina, Vitaly Feldman, Bailey Basile, Aine Cahill, Yi Sheng Chan, Mike Chatzidakis, Junye Chen, Oliver Chick, Mona Chitnis, Suman Ganta, Yusuf Goren, Filip Granqvist, Kristine Guo, Frederic Jacobs, Omid Javidbakht, Albert Liu, Richard Low, Dan Mascenik, Steve Myers, David Park, Wonhee Park, Gianni Parsa, Tommy Pauly, Christian Priebe, Rehan Rishi, Guy Rothblum, Michael Scaria, Linmao Song, Congzheng Song, Karl Tarbe, Sebastian Vogt, Luke Winstrom, and Shundong Zhou. 2023. Sampleable Anonymous Aggregation for Private Federated Data Analysis. arXiv:2307.15017 [cs:CR]  
[63] Erik Taubeneck, Ben Savage, and Martin Thomson. 2022. Interoperable Private Attribution (IPA). https://docs.google.com/document/d/1KpdSKD8-Rn0bWPTu4UtK54ks0yv2j22pA5SrAD9av4s.  
[64] Sameer Wagh, Divya Gupta, and Nishanth Chandran. 2019. SecureNN: 3-Party Secure Computation for Neural Network Training. Proc. Priv. Enhancing Technol. 2019, 3 (2019), 26-49.  
[65] Stanley L Warner. 1965. Randomized response: A survey technique for eliminating evasive answer bias. J. Amer. Statist. Assoc. 60, 309 (1965), 63-69.  
[66] Genqiang Wu, Yeping He, Jingzheng Wu, and Xianyao Xia. 2016. Inherit differential privacy in distributed setting: Multiparty randomized function computation. In 2016 IEEE Trustcom/BigDataSE/ISPA. IEEE, 921-928.  
[67] Andrew Chi-Chih Yao. 1986. How to Generate and Exchange Secrets (Extended Abstract). In 27th FOCS. IEEE Computer Society Press, 162-167. doi:10.1109/SFCS.1986.25  
[68] Sen Yuan, Milan Shen, Ilya Mironov, and Anderson Nascimento. 2021. Label private deep learning training based on secure multiparty computation and differential privacy. In NeurIPS 2021 Workshop Privacy in Machine Learning.

# A Semi-Honest Secure Two-Party Computation

The following description of semi-honest two-party computation is standard in the literature and is taken from [52].

Semi-honest adversary. The model that we consider in this work is that of two-party computation in the presence of static semi-honest adversaries. Such an adversary controls one of the parties (statically, and so at the onset of the computation) and follows the protocol specification exactly. However, it may try to learn more information than allowed by looking at the transcript of messages that it received and its internal state. A protocol that is secure in the presence of semi-honest adversaries guarantees that there is no inadvertent leakage of information. Semi-honest secure protocols are often designed as the first step towards achieving the stronger notions of malicious security.

Two-party computation (2PC). A two-party protocol problem is cast by specifying a possibly random process that maps pairs of inputs to pairs of outputs (one for each party). We refer to such a process as a functionality and denote it  $f: \{0,1\}^* \times \{0,1\}^* \to \{0,1\}^* \times \{0,1\}^*$ , where  $f = (f_1, f_2)$ . That is, for every pair of inputs  $x, y \in \{0,1\}^*$ , the output-pair is a random variable  $(f_1(x,y), f_2(x,y))$  ranging over pairs of strings. The first party (with input  $x$ ) wishes to obtain  $f_1(x,y)$  and the second party (with input  $y$ ) wishes to obtain  $f_2(x,y)$ .

Privacy by simulation. As expected, we wish to formalize the idea that a protocol is secure if whatever can be computed by a party participating in the protocol can be computed based on its input and output only. This is formalized according to the simulation paradigm by requiring the existence of a simulator who generates the view of a party in the execution. However, since the parties here have input and output, the simulator must be given a party's input and output in order to generate the view. Thus, security here is formalized by saying that a party's view in a protocol execution be simulatable given its input and output. This formulation implies that the parties learn nothing from the protocol execution beyond what they can derive from their input and prescribed output.

One important point to note is that since the parties are semihonest, it is guaranteed that they use the actual inputs written on their input tapes. This is important since it means that the output is well-defined, and not dependent on the adversary. Specifically, for inputs  $x, y$ , the output is defined to be  $f(x, y)$ , and so the simulator can be given this value.

# Definition of security. We begin with the following notation:

- Let  $f = (f_{1}, f_{2})$  be a probabilistic polynomial-time functionality and let  $\pi$  be a two-party protocol for computing  $f$ . (Throughout, whenever we consider a functionality, we always assume that it is polynomially-time computable.)  
- The view of the  $i^{\text{th}}$  party ( $i \in \{1,2\}$ ) during an execution of  $\pi$  on  $(x,y)$  and security parameter  $\lambda$  is denoted by  $\text{view}_i^\pi(x,y,\lambda)$  and equals  $(w,r_i; m_1^i, \ldots, m_t^i)$ , where  $w \in \{x,y\}$  (its input depending on the value of  $i$ ),  $r_i$  equals the contents of the  $i^{\text{th}}$  party's internal random tape, and  $m_j^i$  represents the  $j^{\text{th}}$  message that it received.  
- The output of the  $i^{\text{th}}$  party during an execution of  $\pi$  on  $(x, y)$  and security parameter  $\lambda$  is denoted by  $\text{output}_i^\pi(x, y, \lambda)$  and can be computed from its own view of the execution. We denote the joint output of both parties by  $\text{output}^\pi(x, y, \lambda) = (\text{output}_1^\pi(x, y, \lambda), \text{output}_2^\pi(x, y, \lambda))$ .

Definition A.1 (Standalone security). Let  $f = (f_{1}, f_{2})$  be a functionality. We say that a protocol  $\pi$  securely computes  $f$  in the presence of static semi-honest adversaries in the standalone model if there exist probabilistic polynomial-time algorithms  $S_{1}$  and  $S_{2}$  such that

$$
\left\{\left(\mathcal {S} _ {1} \left(1 ^ {\lambda}, x, f _ {1} (x, y)\right), f (x, y)\right) \right\} _ {x, y, \lambda}
$$

$$
\begin{array}{c} c \\ \equiv \end{array}
$$

$$
\left. \left\{\left(\operatorname {v i e w} _ {1} ^ {\pi} (x, y, \lambda), \operatorname {o u t p u t} ^ {\pi} (x, y, \lambda)\right) \right\} _ {x, y, \lambda} \right.
$$

, and

$$
\left. \left\{\left(S _ {2} \left(1 ^ {\lambda}, x, f _ {2} (x, y)\right), f (x, y)\right) \right\} _ {x, y, \lambda} \right.
$$

$$
\begin{array}{c} c \\ \equiv \end{array}
$$

$$
\left. \left\{\left(\operatorname {v i e w} _ {2} ^ {\pi} (x, y, \lambda), \operatorname {o u t p u t} ^ {\pi} (x, y, \lambda)\right) \right\} _ {x, y, \lambda} \right.
$$

where  $x, y \in \{0,1\}^*$  such that  $|x| = |y|$ ,  $\lambda \in \mathbb{N}$ , and  $\stackrel{c}{=}$  denotes computational indistinguishability of the ensembles for all large enough values of  $\lambda$ .

REMARK A.1. We note that our protocols are: i) perfectly secure in the standalone model (i.e. in a model where the protocol is executed only once), ii) have straight-line black-box simulators, i.e., only assume oracle access to the corrupt party and do not rewind. Kushilevitz et al. [49] then implies security under general concurrent composition, which is equivalent to Universal Composable (UC) security [17].

REMARK A.2. We will sometimes prove that a protocol  $\pi$  UC securely realizes a functionality  $\mathcal{F}$  in the  $\mathcal{G}$  hybrid model. This means that the functionality  $\mathcal{G}$  is available to the parties in the real-world. If  $\phi$  is a protocol which UC securely realizes  $\mathcal{G}$ , then it follows by the UC composability theorem [17] that  $\pi$  UC securely realizes  $\mathcal{F}$  in a world where calls to  $\mathcal{G}$  are replaced by calls to  $\phi$ .

# B Differential Privacy and Label Differential Privacy

# B.1 Differential Privacy

Differential Privacy (DP) provides security guarantees, which are orthogonal to the security guarantees provided by secure computation. At a high level, secure computation guarantees that the computation process (i.e. transforming the encrypted/secret-shared input  $x$  to the output  $f(x)$ ) leaks no additional information besides  $f(x)$ . On the other hand, DP guarantees that the output  $f(x)$  itself leaks no "sensitive" information about  $x$ . This is formalized in Definition B.2.

Definition B.1 (Dataset and Adjacency relationship for standard  $DP$ ). Let  $\mathcal{X}$  denote the universe of items. A dataset  $D$  is simply an ordered subset of  $\mathcal{X}$ . We sometimes parse a size  $n$  dataset  $D$  as  $\{x_1, \ldots, x_n\}$ . We say that two datasets  $D$  and  $D'$  are adjacent if their size is same i.e.  $|D| = |D'| = n$  and they are identical except for a difference in a single item at some arbitrary index i.e. there exists a unique  $i^* \in [n]$  s.t.  $x_{i^*} \in D$ ,  $x_{i^*}' \in D'$  and  $x_{i^*} \neq x_{i^*}'$ .

Definition B.2 (Differential Privacy [30]). Let  $\epsilon, \delta \in \mathbb{R}_{\geq 0}$ . A randomized algorithm  $\mathcal{A}$  taking as input a dataset is said to be  $(\epsilon, \delta)$ -differentially private  $((\epsilon, \delta)$ -DP) if for any two adjacent datasets  $D$

and  $D^{\prime}$  (Definition B.1), and for any subset  $S$  of outputs of  $\mathcal{A}$ , it is the case that  $\operatorname*{Pr}[\mathcal{A}(D)\in S]\leq e^{\epsilon}\cdot \operatorname*{Pr}[\mathcal{A}(D^{\prime})\in S] + \delta$ . If  $\delta = 0$ , then  $\mathcal{A}$  is said to be  $\epsilon$ -differentially private ( $\epsilon$ -DP).

# B.2 Label Differential Privacy

Label Differential Privacy (Label DP) is a relaxation of the standard DP, tailored towards some machine learning tasks, where the privacy guarantee is only required w.r.t dataset labels whereas the dataset features are considered non-sensitive. To formalize this, we need to define the notion of a dataset and an adjacency relationship between datasets.

Definition B.3 (Dataset and Adjacency relationship for Label  $DP$ ). Let  $\mathcal{X}$  and  $\mathcal{Y}$  denote the feature and label set respectively. A dataset  $D$  is simply an ordered subset of  $\mathcal{X} \times \mathcal{Y}$ . We sometimes parse a size  $n$  dataset  $D$  as  $\{(x_1, y_1), \ldots, (x_n, y_n)\}$ . We say that two datasets  $D$  and  $D'$  are adjacent if their size is same i.e.  $|D| = |D'| = n$  and they are identical except for a difference in a single label at some arbitrary index i.e. there exists a unique  $i^* \in [n]$  s.t.  $(x_{i^*}, y_{i^*}) \in D$ ,  $(x_{i^*}, y_{i^*}') \in D'$  and  $y_{i^*} \neq y_{i^*}'$ .

Now that we defined the notion of a dataset and adjacency relationship, the Label DP notion is captured in Definition B.4.

Definition B.4 (Label Differential Privacy [35]). Let  $\epsilon, \delta \in \mathbb{R}_{\geq 0}$ . A randomized algorithm  $\mathcal{A}$  taking as input a dataset is said to be  $(\epsilon, \delta)$ -label differentially private  $((\epsilon, \delta)$ -label DP) if for any two adjacent training datasets  $D$  and  $D'$  (Definition B.3), and for any subset  $S$  of outputs of  $\mathcal{A}$ , it is the case that  $\operatorname*{Pr}[\mathcal{A}(D) \in S] \leq e^{\epsilon} \cdot \operatorname*{Pr}[\mathcal{A}(D') \in S] + \delta$ . If  $\delta = 0$ , then  $\mathcal{A}$  is said to be simply  $\epsilon$ -label differentially private ( $\epsilon$ -LabelDP).

# C Functionalities and Security Proofs

We now describe the functionalities underlying the protocols that we present in this work. Then we state and prove theorems stating that our protocols securely realize these functionalities in the UC model. For ease of exposition, we suppress the usage of session-ids in our functionality descriptions. Also, we will use  $S$  to denote the simulator (aka ideal-world adversary) in the functionalities.

# C.1 Secure Membership Test

In Figure 7, we describe the ideal functionality for the secure membership test described in Section 4.1.

Public Parameters: Set  $\mathcal{Y} = \{0,\dots ,T - 1\}$  , where  $T\in \mathbb{N}$

(1) Get  $\mathcal{Y}_{T^*} \subseteq \mathcal{Y}$  as input from  $\mathrm{P}_0$  where  $T^* = |\mathcal{Y}_{T^*}|$ .  
(2) Get  $y\in \mathcal{Y}$  as input from  $\mathrm{P_1}$  
(3) Compute a bit  $b\coloneqq 1\{y\in \mathcal{Y}_{T^*}\}$  
(4) If  $\mathsf{P}_0$  is corrupt, get a bit  $\llbracket b\rrbracket_0$  from  $\mathsf{P}_0$ . Else sample  $\llbracket b\rrbracket_0 \gets \{0,1\}$  and send it to  $\mathsf{P}_0$  
(5) Set  $[b]_1 \coloneqq b \oplus [b]_0$ . Send  $[b]_1$  to  $\mathsf{P}_1$

Figure 7: Functionality  $\mathcal{F}_{\mathrm{membership}}$  for secure membership test.

THEOREM C.1.  $\Pi_{\mathrm{membership}}$  (Figure 5) securely realizes  $\mathcal{F}_{\mathrm{membership}}$  (Figure 7) in the  $\mathcal{F}_{\mathrm{OT}}^{(T),\mathbb{Z}_2}$ -hybrid model, with respect to a semi-honest adversary.

Proof. We first describe the simulator  $S$  for corrupt  $P_0$ . In this case,  $S$  simply sends corrupt  $P_0$ 's input  $\mathcal{Y}_{T^*}$  as input to  $\mathcal{F}_{\text{membership}}$ . Additionally, it internally executes  $\mathcal{F}_{\text{OT}}^{(T)_1, \mathbb{Z}_2}$  and receives the sender messages from corrupt  $P_0$ . Finally, it sends the output  $z$  of corrupt  $P_0$  to  $\mathcal{F}_{\text{membership}}$  as the value  $[b]_0$ . This simulated distribution is identical to the real world distribution.

We now describe the simulator  $S$  for corrupt  $\mathsf{P}_1$ . In this case,  $S$  first sends corrupt  $\mathsf{P}_1$ 's input  $y$  as input to  $\mathcal{F}_{\mathrm{membership}}$ . On receiving an output  $[b]_{1}$  from  $\mathcal{F}_{\mathrm{membership}}$ ,  $S$  internally executes  $\mathcal{F}_{\mathrm{OT}}^{(T),\mathbb{Z}_2}$  and receives  $\mathsf{P}_1$  s input  $y$  and responds with the value  $[b]_{1}$ . This simulated distribution is identical to the real world distribution.

# C.2 Secure Sampling from a Private Set

In Figure 8, we describe the ideal functionality for the secure membership test described in Section 4.1.

THEOREM C.2.  $\Pi_{\mathrm{rand}}$  (Figure 3) securely realizes  $\mathcal{F}_{\mathrm{rand}}$  (Figure 8) in the  $\mathcal{F}_{\mathrm{OT}}^{(T),\mathbb{Z}_T}$ -hybrid model, with respect to passive corruption.

Public parameters: Set  $\mathcal{Y} = \{0,\dots ,T - 1\}$  and arithmetic sharing domain  $\mathbb{Z}_T$  , where  $T\in \mathbb{N}$

(1) Get  $\mathcal{Y}_{T^*} \subseteq \mathcal{Y}_T$  as input from  $\mathrm{P_0}$ .  
(2) Sample  $y \gets y_{T^*}$ .  
(3) If  $\mathsf{P}_0$  is corrupt, get  $\llbracket y\rrbracket_0\in \mathbb{Z}_T$  from  $\mathsf{P}_0$ . Else sample  $\llbracket y\rrbracket_0\gets \mathbb{Z}_T$  and send it to  $\mathsf{P}_0$ .  
(4) Set  $\llbracket y\rrbracket_1\coloneqq y - \llbracket y\rrbracket_0$  (mod  $T$  ). Send  $\llbracket y\rrbracket_1$  to  $\mathrm{P}_1$

Figure 8: Functionality  $\mathcal{F}_{\mathrm{rand}}$  for secure sampling from a private set.

We first show a simulator for corrupt  $P_0$ .

$S_0$

(1) Send  $\mathcal{Y}_{T^*}$  to  $\mathcal{F}_{\mathrm{rand}}$  
(2) Invoke  $\Pi_{\mathrm{rand}}$  with  $\mathsf{P}_0$  where  $\mathsf{P}_1$  is simulated as per the protocol description (with null input as  $\mathsf{P}_1$  does not have any input in the protocol). Let  $z^{\prime}\in \mathbb{Z}_{T}$  be the output of  $\mathsf{P}_0$  
(3) Send  $z'$  to  $\mathcal{F}_{\mathrm{rand}}$ .

This simulated distribution is identical to the real world distribution. We now show a simulator for corrupt  $\mathrm{P_1}$ .

$S_{1}$

(1)Receive a share  $[y]_{1}$  from  $\mathcal{F}_{\mathrm{rand}}$  
(2) Internally execute  $\mathcal{F}_{\mathrm{OT}}^{(T),\mathbb{Z}_T}$  and receive OT sender strings from  $\mathsf{P}_1$  
(3) Internally execute  $\mathcal{F}_{\mathrm{OT}}^{(T),\mathbb{Z}_T}$  and receive OT receiver choice index from  $\mathsf{P_1}$ . Send  $[y]_{1}$  to  $\mathsf{P_1}$ .

We now define a series of hybrid experiments, with changes from one hybrid to another highlighted in blue.

- Hyb0. Real world

-  $\mathrm{Hyb}_1$ : Same as  $\mathrm{Hyb}_0$  except the following change: In the second OT interaction, set the sender strings in the following way.  $\forall i \neq [[v]]_1, u_i := 0$ . For  $i = [[v]]_1, u_i := d_i - z'$  (mod  $N$ ) where  $d_i := ([v]]_0 + i \pmod{T})^{\mathrm{th}}$  label.  
- Hyb2: Same as Hyb1 except the following change: In the second OT interaction, set the sender strings in the following way.  $\forall i \neq [[v]]_1, u_i := 0$ . For  $i = [[v]]_1, u_i := d_i - z'$  (mod  $N$ ) where  $d_i \gets y_{T^*}$ .  
-  $\mathrm{Hyb}_3$ : Same as  $\mathrm{Hyb}_2$  except the following change. Get  $[y]_1$  from  $\mathcal{F}_{\mathrm{rand}}$ . In the second OT interaction, set the sender strings in the following way.  $\forall i \neq [v]_1, u_i := 0$ . For  $i = [v]_1, u_i := [y]_1$ .  
-  $\mathrm{Hyb}_4$ : Same as  $\mathrm{Hyb}_3$  except the following change: In the first OT interaction, use 0 as the choice index.

We note that the last hybrid  $\mathrm{Hyb}_4$  is trivially identical to the simulated distribution. We will now show that each pair of consecutive hybrids have an identical distribution.

-  $\mathrm{Hyb}_0 \equiv \mathrm{Hyb}_1$ : These hybrids are perfectly indistinguishable as the joint distribution of OT receiver output  $u_{[[v]]_1}$  from the second OT and output  $z'$  of honest  $P_0$  is identical between  $\mathrm{Hyb}_1$  and  $\mathrm{Hyb}_0$ . In both cases,  $(u_{[[v]]_1}, z')$  form a random arithmetic sharing of  $d_{[[v]]_1}$ , where  $v = s_{T^* - 1}$  and  $d_{[[v]]_1}$  is the  $v^{\text{th}}$  element in  $\widetilde{\mathcal{Y}}_{T^*}$ .  
-  $\mathrm{Hyb}_1 \equiv \mathrm{Hyb}_2$ : These hybrids are perfectly indistinguishable as the joint distribution of OT receiver output  $u_{[[v]]_1}$  from the second OT and output  $z'$  of honest  $P_0$  is identical between  $\mathrm{Hyb}_2$  and  $\mathrm{Hyb}_1$ . In  $\mathrm{Hyb}_1$ ,  $(u_{[[v]]_1}, z')$  form a random arithmetic sharing of  $d_{[[v]]_1}$ , where  $v = s_{T^* - 1}$  and  $d_{[[v]]_1}$  is the  $v^{\text{th}}$  element in  $\widetilde{\mathcal{Y}}_{T^*}$ . In  $\mathrm{Hyb}_2$ ,  $(u_{[[v]]_1}, z')$  form a random arithmetic sharing of  $d_{[[v]]_1}$ , where  $d_{[[v]]_1}$  is a random element from  $\mathcal{Y}_{T^*}$ . Note that this indistinguishability hold crucially due to the fact that  $\widetilde{\mathcal{Y}}_{T^*}$  is a randomly permuted version of  $\mathcal{Y}_{T^*}$ .  
-  $\mathrm{Hyb}_2 \equiv \mathrm{Hyb}_3$ : These hybrids are perfectly indistinguishable as the joint distribution of OT receiver output  $u_{[[v]]_1}$  from the second OT and output of honest  $P_0$  (which is  $z'$  in  $\mathrm{Hyb}_2$  and  $[y]_0$  in  $\mathrm{Hyb}_3$ ) is identical between  $\mathrm{Hyb}_3$  and  $\mathrm{Hyb}_2$ . In  $\mathrm{Hyb}_2$ ,  $(u_{[[v]]_1}, z')$  form a random arithmetic sharing of  $d_{[[v]]_1}$ , where  $d_{[[v]]_1}$  is a random element from  $\mathcal{Y}_{T^*}$ . In  $\mathrm{Hyb}_3$ ,  $(u_{[[v]]_1} = [y]_1, [y]_0)$  form a random arithmetic sharing of  $y$ , where  $y$  is a random element from  $\mathcal{Y}_{T^*}$  sampled by  $\mathcal{F}_{\mathrm{rand}}$ .  
-  $\mathrm{Hyb}_3 \equiv \mathrm{Hyb}_4$ : These hybrids are perfectly indistinguishable as the joint distribution of the view of corrupt  $P_1$  and the output of honest parties  $P_0$  is unmodified.

# C.3 Secure Bit Sampling with Private Bias

In Figure 9, we describe the ideal functionality for the secure biased bit sampling with private bias described in Section 4.1.

THEOREM C.3.  $\Pi_{\mathrm{biasBit}}$  securely realizes  $\mathcal{F}_{\mathrm{biasBit}}$  in the  $\mathcal{F}_{\mathrm{OT}}^{(2^f),\mathbb{Z}_2}$  - hybrid model, with respect to passive corruption.

Proof. We first describe the simulator  $S$  for corrupt  $P_0$ . In this case,  $S$  sends  $P_0$ 's input  $q_{\mathrm{fix}}$  to  $\mathcal{F}_{\mathrm{biasBit}}$ . Then, it internally executes

Public parameter: Fixed point precision  $f \in \mathbb{N}$ .

(1) Get  $q_{\mathrm{fix}} \in [0, 2^f)$  as input from  $\mathbb{P}_0$ .  
(2) Sample  $b\gets$  Bernoulli  $\left(\frac{q_{\mathrm{fix}}}{2f}\right)$  
(3) If  $\mathsf{P}_0$  is corrupt, get  $\llbracket b\rrbracket_0$  from  $\mathsf{P}_0$ . Else sample  $\llbracket b\rrbracket_0 \gets \{0,1\}$  and send it to  $\mathsf{P}_0$  
(4) Set  $\llbracket b\rrbracket_1\coloneqq b\oplus \llbracket b\rrbracket_0$  . Send  $\llbracket b\rrbracket_{1}$  to  $\mathsf{P}_1$

# Figure 9: Functionality  $\mathcal{F}_{\mathrm{biasBit}}$  for secure biased bit sampling with private bias.

$\mathcal{F}_{\mathrm{OT}}^{(2^f)}, \mathbb{Z}_2$  and receives the sender messages from corrupt  $\mathrm{P_0}$ . Finally, it sends the output  $z$  of corrupt  $\mathrm{P_0}$  to  $\mathcal{F}_{\mathrm{biasBit}}$  as the value  $[b]_0$ . This simulated distribution is identical to the real world distribution.

We now describe the simulator for corrupt  $\mathsf{P}_1$ . In this case,  $S$  first receives  $[b]_1$  from  $\mathcal{F}_{\mathrm{biasBit}}$ . Then  $S$  internally executes  $\mathcal{F}_{\mathrm{OT}}^{(2^f)}, \mathbb{Z}_2$  where it receives corrupt  $\mathsf{P}_1$ 's choice index  $r \in [0, 2^f)$  and responds with the value  $[b]_1$ . This simulated distribution is identical to the real world distribution.

# C.4 Secure Multiplexer

In Figure 10, we describe the ideal functionality for 4-choose-1 secure multiplexer introduced in Section 4.1.4. In the full version, we describe the corresponding protocol  $\Pi_{\mathrm{max}}^{(4)}$  by making two (parallel) calls to  $\mathcal{F}_{\mathrm{OT}}^{(4)},\mathbb{Z}_T$  which follows from existing works [58].

THEOREM C.4. There exists a protocol  $\Pi_{\mathrm{max}}^{(1)}$  which securely realizes  $\mathcal{F}_{\mathrm{max}}^{(1)}$  in the  $\mathcal{F}_{\mathrm{OT}}^{(1)}, \mathbb{Z}_T$ -hybrid model, with respect to passive corruption.

Public parameter: Arithmetic sharing domain  $\mathbb{Z}_T$ , where  $T \in \mathbb{N}$ .

(1) Get  $\llbracket x^{0,0}\rrbracket_0,\llbracket x^{0,1}\rrbracket_0,\llbracket x^{1,0}\rrbracket_0,\llbracket x^{1,1}\rrbracket_0,\langle c\rangle_0,\langle d\rangle_0$  from  $\mathrm{P}_0$  
(2) Get  $\llbracket x^{0,0}\rrbracket_1,\llbracket x^{0,1}\rrbracket_1,\llbracket x^{1,0}\rrbracket_1,\llbracket x^{1,1}\rrbracket_1,\langle c\rangle_1,\langle d\rangle_1$  from  $\mathsf{P}_1$  
(3) For all  $i,j\in \{0,1\} \times \{0,1\}$ , reconstruct  
$x^{i,j} \coloneqq [[x^{i,j}]_0 + [[x^{i,j}]_1 \pmod{T}]$  
(4) Compute  $c\coloneqq \langle c\rangle_0\oplus \langle c\rangle_1$  and  $d\coloneqq \langle d\rangle_0\oplus \langle d\rangle_1$  
(5) Set  $y \coloneqq x^{c,d}$ .  
(6) Sample  $\llbracket y\rrbracket_0\gets \mathbb{Z}_T$  
(7) Set  $\llbracket y\rrbracket_1\coloneqq y - \llbracket y\rrbracket_0$  (mod  $\mathbb{Z}_T$  
(8) Send  $\llbracket y\rrbracket_0$  to  $\mathsf{P}_0$  and  $\llbracket y\rrbracket_1$  to  $\mathsf{P}_1$

Figure 10: Functionality  $\mathcal{F}_{\mathrm{max}}^{(4)}$  for 4-choose-1 secure multiplexer.

# C.5 Secure RRWithPrior

The security of  $\Pi_{\mathsf{RRwithPrior}}$  is formally captured using the following theorem.

THEOREM C.5.  $\Pi_{\mathsf{RRwithPrior}}$  (Figure 6) securely realizes  $\mathcal{F}_{\mathsf{RRwithPrior}}$  (Figure 2) in the  $\mathcal{F}_{\mathrm{membership}}$ ,  $\mathcal{F}_{\mathrm{biasBit}}$ ,  $\mathcal{F}_{\mathrm{max}}^{(4)}$ ,  $\mathcal{F}_{\mathrm{rand}}$  hybrid model, with respect to passive corruption.

Proof. We first describe the simulator  $S$  for corrupt  $\mathsf{P}_0$ . Note that since the honest  $\mathsf{P}_1$  does not have any output, we just need to ensure that the view of corrupted  $\mathsf{P}_0$  in the simulated distribution is indistinguishable from its view in the real protocol.  $S$  starts by sending  $\mathsf{P}_0$ 's input  $\vec{p}$  to  $\mathcal{F}_{\mathrm{RRwithPrior}}$  and receives  $\widetilde{y}$  from  $\mathcal{F}_{\mathrm{RRwithPrior}}$ . It then internally executes  $\mathcal{F}_{\mathrm{biasBit}}, \mathcal{F}_{\mathrm{membership}}, \mathcal{F}_{\mathrm{rand}}$  where it receives  $(q_{\mathrm{fix}}, [[b_1]]_0)$ ,  $(\mathcal{Y}_{T^*}, [[b_2]]_0)$ ,  $(\mathcal{Y}_{T^*}, [[z]]_0)$  respectively from  $\mathsf{P}_0$ . It then internally executes  $\mathcal{F}_{\mathrm{max}}^{(4)}$  where it receives selection  $([[b_1]]_0, [[b_2]]_0)$  and value shares  $([[z]]_0, [[z]]_0, [[z]]_0, [[y]]_0)$  from  $\mathsf{P}_0$ . Finally, it sends  $[\widetilde{y}][_1] := \widetilde{y} - [\widetilde{y}][_0] \pmod{T}$  to  $\mathsf{P}_0$ . This simulated view is identical to the real world distribution.

We now describe the simulator  $S$  for corrupt  $\mathsf{P}_1$ .  $S$  sends  $\mathsf{P}_1$ 's input  $y$  to  $\mathcal{F}_{\text{RRwithPrior}}$ . Then it internally executes  $\mathcal{F}_{\text{biasBit}}$  and  $\mathcal{F}_{\text{rand}}$  where it receives nothing from  $\mathsf{P}_1$  and sends random  $[b_1]$  and  $[z]$  respectively to  $\mathsf{P}_1$ .  $S$  internally executes  $\mathcal{F}_{\text{membership}}$  where it receives  $y$  as input from  $\mathsf{P}_1$  and sends a random  $[b_2]$  to  $\mathsf{P}_1$ .  $S$  internally executes  $\mathcal{F}_{\text{max}}^{(4)}$  where it receives selection  $([b_1]_1, [b_2]_1)$  and value shares  $([z]_1, [z]_1, [z]_1, [y]_1)$  from  $\mathsf{P}_1$ . Finally, it receives  $[y]_1$  from  $\mathsf{P}_1$ . This simulated view is identical to the real world distribution.