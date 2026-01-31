# Augmented Shuffle Protocols for Accurate and Robust Frequency Estimation under Differential Privacy

Takao Murakami ISM/AIST

Email: tmura@ism.ac.jp

Yuichi Sei UEC

Email: seiuny@uec.ac.jp

Reo Eriguchi  
AIST

eriguchi-reo@aist.go.jp

Abstract—The shuffle model of DP (Differential Privacy) provides high utility by introducing a shuffler that randomly shuffles noisy data sent from users. However, recent studies show that existing shuffle protocols suffer from the following two major drawbacks. First, they are vulnerable to local data poisoning attacks, which manipulate the statistics about input data by sending crafted data, especially when the privacy budget  $\varepsilon$  is small. Second, the actual value of  $\varepsilon$  is increased by collusion attacks by the data collector and users.

In this paper, we address these two issues by thoroughly exploring the potential of the augmented shuffle model, which allows the shuffler to perform additional operations, such as random sampling and dummy data addition. Specifically, we propose a generalized framework for local-noise-free protocols in which users send (encrypted) input data to the shuffler without adding noise. We show that this generalized protocol provides DP and is robust to the above two attacks if a simpler mechanism that performs the same process on binary input data provides DP. Based on this framework, we propose three concrete protocols providing DP and robustness against the two attacks. Our first protocol generates the number of dummy values for each item from a binomial distribution and provides higher utility than several state-of-the-art existing shuffle protocols. Our second protocol significantly improves the utility of our first protocol by introducing a novel dummy-count distribution: asymmetric two-sided geometric distribution. Our third protocol is a special case of our second protocol and provides pure  $\varepsilon$ -DP. We show the effectiveness of our protocols through theoretical analysis and comprehensive experiments.

# 1. Introduction

DP (Differential Privacy) [1], [2] is well known as the gold standard for private data analysis. It offers strong privacy guarantees when a parameter (privacy budget)  $\varepsilon$  is small. To date, numerous studies have been made on central DP or LDP (Local DP) [3], [4]. Central DP assumes a model in which a single central server has personal data of all users and obfuscates some statistics (e.g., mean, frequency distribution) about the data. The major drawback of this model is that all personal data are held by a single server and, therefore, might be leaked from the server by cyberattacks [5]. LDP addresses this issue by introducing a model

in which users obfuscate their personal data by themselves before sending them to a data collector. Since LDP does not assume any trusted third party, it does not suffer from data leakage issues. However, LDP destroys data utility in many practical scenarios, as a large amount of noise is added to each user's data.

Since Google implemented Prochlo [6], shuffle DP [7], [8], [9], [10], [11], [12], [13], [14], [15], [16], [17], [18], [19], [20], [21], [22], [23], [24], [25] has been extensively studied to bridge the gap between central DP and LDP. Shuffle DP introduces an intermediate server called the shuffler, and works as follows. First, each user adds noise to her input value, typically using an LDP mechanism. Then, she encrypts her noisy value and sends it to the shuffler. The shuffler randomly shuffles the (encrypted) noisy values of all users and sends them to the data collector. Finally, the data collector decrypts them. Although most shuffle protocols only allow shuffling operations on the shuffler side, some shuffle protocols [6], [19], [25] (including Prochlo [6]) allow additional operations, such as random sampling and dummy data addition, to the shuffler. To differentiate between the two, we refer to the former model as a pure shuffle model and the latter as an augmented shuffle model.

Since the shuffling removes the linkage between users and noisy values, it amplifies the privacy guarantees. Specifically, it can significantly reduce the privacy budget  $\varepsilon$  under the assumption that the data collector does not collude with the shuffler. Thus, the shuffle model can significantly improve the utility of LDP at the same value of  $\varepsilon$ .

However, the existing shuffle protocols suffer from two major drawbacks. First, they are vulnerable to local data poisoning attacks [26], which inject some fake users and craft data sent from the fake users to increase the estimated frequencies of some target items (i.e., to promote these items). In particular, Cao et al. [26] show that LDP protocols are less secure against the poisoning attacks when the privacy budget  $\varepsilon$  is smaller. This is called a fundamental security-privacy trade-off [26] - LDP protocols cannot provide high privacy and high robustness against data poisoning simultaneously. This is caused by the fact that genuine users need to add LDP noise to their input values, whereas fake users do not. Since most existing shuffle protocols apply LDP mechanisms on the user side, they also suffer from the fundamental security-privacy trade-off. Some

studies [7], [23] propose multi-message protocols, where each user sends multiple noisy values that do not provide LDP. However, as this paper shows, these protocols are also vulnerable to the poisoning attacks for the same reason - genuine users need to add noise, whereas fake users do not.

Second, the existing shuffle protocols are vulnerable to collusion attacks by the data collector and users (referred to as collusion with users for shorthand). Specifically, Wang et al. [25] point out that the data collector may collude with some users (or compromise some user accounts) to obtain their noisy values. In this case, the privacy budget  $\varepsilon$  increases with increase in the number of colluding users (as formally proved in Section 3.4), as the data collector can reduce the number of shuffled values. This issue is crucial because it is difficult to know the number of colluding users in practice. In other words, it is difficult to know the actual value of  $\varepsilon$  in the existing shuffle model.

Note that these two issues are inevitable in the pure shuffle model. Specifically, the shuffler only performs random shuffling in the pure shuffle model. Thus, users need to add noise to their input values to ensure privacy. Then, this model is vulnerable to the poisoning and collusion attacks, as (i) fake users do not need to add noise, and (ii) the data collector can increase  $\varepsilon$  by obtaining some noisy values.

In this work, we make the first attempt to address the above two issues by thoroughly exploring the potential of the augmented shuffle model. In particular, we propose new protocols in the augmented shuffle model: local-noise-free protocols. In our protocols, users encrypt their input values without adding any noise and send them to the shuffler. The shuffler randomly shuffles the encrypted values of all users and sends them to the data collector, who then decrypts them. Since the random shuffling alone cannot provide DP in this case, we introduce two additional operations on the shuffler side before shuffling: random sampling and dummy data addition. The former randomly selects each encrypted value with some probability, whereas the latter adds encrypted dummy values. The shuffler can easily perform these two operations because they can be done without decrypting data sent from users. Our protocols are robust to both data poisoning and collusion with users, as they do not add any noise on the user side - they add noise on the shuffler side without seeing the input values of users. To our knowledge, we are the first to introduce such protocols (see Section 2 for more details).

We focus on frequency estimation [25], [27], [28], [29], [30], in which the data collector estimates a frequency of input values for each item (i.e., histogram), and propose a generalized framework for local-noise-free protocols. In our framework, the shuffler performs random sampling and dummy data addition, where the number of dummy values for each item follows a pre-determined distribution called a dummy-count distribution. Our key insight is that random sampling and adding dummies, when followed by shuffling, are equivalent to adding discrete noise to each bin of the histogram. We reduce DP of this generalized protocol to that of a simpler mechanism called a binary input mechanism, which performs the same random sampling and dummy

data addition process on binary input data. Specifically, we prove that if the binary input mechanism provides DP, our generalized protocol also provides DP. Moreover, we prove that, in this case, our generalized protocol is robust to both the poisoning and collusion attacks. In particular, we prove that our generalized protocol does not suffer from the security-privacy trade-off (i.e., the robustness to poisoning does not depend on  $\varepsilon$ ) and that the value of  $\varepsilon$  is not increased by collusion with users. We also analyze the estimation error and communication cost of our generalized protocol.

Based on our theoretical analysis, we propose three concrete local-noise-free protocols in our framework. In each of the three cases, the corresponding binary input mechanism provides DP. Thus, all of our three protocols provide DP and are robust to the poisoning and collusion attacks.

Our first protocol, SBin-Shuffle (Sample, Binomial Dummies, and Shuffle), is a simple local-noise-free protocol that uses a binomial distribution as a dummy-count distribution. For this protocol, we present a tighter bound on the number of trials in the binomial distribution than the previous results [31], [32]. Using our bound, we show that SBin-Shuffle achieves a smaller estimation error than state-of-the-art shuffle protocols, including the ones based on the GRR (Generalized Randomized Response) [29], [30], OUE (Optimized Urary Encoding) [30], OLH (Optimized Local Hashing) [30], and RAPPOR [27], and three multi-message protocols in [7], [13], [23]. This means that SBin-Shuffle outperforms all of these seven existing shuffle protocols in terms of both robustness and accuracy.

However, SBin-Shuffle has room for improvement in two aspects. First, the accuracy can still be significantly improved, as shown in this paper. Second, SBin-Shuffle provides only  $(\varepsilon, \delta)$ -DP (i.e., approximate DP) [2] and cannot provide  $\varepsilon$ -DP (i.e., pure DP). Note that all of the existing shuffle protocols explained above have the same issue. That is, how to provide  $\varepsilon$ -DP in the shuffle model remains open.

We address these two issues by introducing two additional protocols. Specifically, our second protocol, SAGeo-Shuffle (Sample, Asymmetric Two-Sided Geometric Dummies, and Shuffle), significantly improves the accuracy of SBin-Shuffle by introducing a novel dummy-count distribution: asymmetric two-sided geometric distribution. To our knowledge, we are the first to introduce this distribution to provide DP. As the sampling probability in random sampling decreases, the left-hand curve in this distribution becomes steeper, reducing the variance of the dummy-count distribution. We show that SAGeo-Shuffle is very promising in terms of accuracy. For example, our experimental results show that SAGeo-Shuffle outperforms SBin-Shuffle (resp. the existing shuffle protocols) by one or two (resp. two to four) orders of magnitude in terms of squared error.

Our third protocol, S1Geo-Shuffle (Sample, One-Sided Geometric Dummies, and Shuffle), is a special case of SAGeo-Shuffle where the sampling probability is  $1 - e^{-\frac{\varepsilon}{2}}$ . In this case, a one-sided geometric distribution is used as a dummy-count distribution. A notable feature of S1Geo-Shuffle is that it provides pure  $\varepsilon$ -DP, offering one solution to the open problem explained above.

Our Contributions. Our contributions are as follows:

- We propose a generalized framework for local-noise-free protocols in the augmented shuffle model. We rigorously analyze the privacy, robustness, estimation error, and communication cost of our generalized protocol. In particular, we prove that if a simpler binary input mechanism provides DP, our generalized protocol also provides DP and, moreover, is robust to both data poisoning and collusion with users.  
- We propose three DP protocols in our framework: SBin-Shuffle, SAGeo-Shuffle, and S1Geo-Shuffle. We prove that SBin-Shuffle provides higher accuracy than seven state-of-the-art shuffle protocols: four single-message protocols based on the GRR, OUE, OLH, and RAPPOR, and three multi-message protocols in [7], [13], [23]. Furthermore, we prove that SAGeo-Shuffle significantly improves the accuracy of SBin-Shuffle and that S1Geo-Shuffle provides pure  $\varepsilon$ -DP.  
- We show the effectiveness of our protocols through comprehensive experiments, which compare our protocols with seven existing protocols explained above and three existing defenses against the poisoning and collusion attacks [25], [26], [33] using four real datasets.

We published our source code on GitHub [34].

# 2. Related Work

Pure/Augmented Shuffle DP. Most existing shuffle protocols assume the pure shuffle model, where the shuffler only shuffles data. For example, privacy amplification bounds in this model are analyzed in [9], [12], [14], [15], [18]. The pure shuffle model is applied to tabular data in [21], [24], [25], federated learning in [11], [17], [19], [22], and graph data in [20]. Multi-message protocols, in which a user sends multiple noisy values to the shuffler, are studied for real summation [10] and frequency estimation [7], [13], [16], [23] in the pure shuffle model. The connection between the pure shuffle model and pan-privacy is studied in [8].

A handful of studies assume the augmented shuffle model, which allows additional operations, such as random sampling and dummy data addition, to the shuffler. For example, Prochlo [6] introduces randomized thresholding, where the shuffler discards reports from users if the number of reports is below a randomized threshold. Girgis et al. [19] introduce a subsampled shuffle protocol in which the shuffler randomly samples users to improve privacy amplification bounds. Wang et al. [25] propose an augmented shuffle protocol that injects uniformly sampled dummy values on the shuffler side as a defense against collusion with users (see "Collusion Attacks" in this section for more details).

All of the above studies on the pure/augmented shuffle model assume that users add noise to their input values. Thus, they are vulnerable to poisoning and collusion attacks, as explained in Section 1. Our local-noise-free protocols address this issue by not requiring users to add noise.

Data Poisoning Attacks. Data poisoning attacks against LDP protocols have been recently studied [26], [35], [36],

[37]. Their results can be applied to most existing shuffle protocols, as they use LDP mechanisms on the user side. For example, targeted and untargeted poisoning attacks for categorical data are proposed in [26] and [36], respectively. Targeted poisoning attacks for key-value data and graph data are studied in [35] and [37], respectively. We focus on targeted attacks for categorical data in the same way as [26].

Cao et al. [26] explore some defenses against poisoning attacks. Among them, a normalization technique, which normalizes a minimum estimate to 0, performs the best when the number of targeted items is one or two. In addition, only the normalization technique is applicable to the GRR. Sun et al. [33] propose LDPRecover, which recovers the frequencies of genuine users by eliminating the impact of fake users. Although they also propose another defense called LDPRecover*, it assumes that the server perfectly knows the set of target items selected by the adversary in advance, which does not hold in practice. A detection method in [38] has the same issue.

In our experiments, we evaluate the normalization technique [26] and LDPRecover [33] as defenses against poisoning attacks. Our results show that their effectiveness is limited, especially when  $\varepsilon$  is small.

Collusion Attacks. Wang et al. [25] point out that the data collector can collude with users to increase  $\varepsilon$  in the shuffle model. They also propose an augmented shuffle protocol, where the shuffler injects dummy values uniformly sampled from the range of LDP mechanisms, as a defense against this collusion attack. However, their protocol is still vulnerable to this collusion, as it adds LDP noise on the user side.

In our experiments, we evaluate the defense in [25] and show that  $\varepsilon$  in their defense is still increased (and  $\varepsilon$  in our protocols is not increased) by collusion with users.

MPC-DP. Finally, we note that our local-noise-free protocols are related to the MPC (Multi-Party Computation)-DP model based on two servers [39]. Specifically, in their MPC-DP protocol, users do not add noise to their input values, and two servers calculate sparse histograms from their encrypted input values by using homomorphic encryption.

Our local-noise-free protocols differ from their MPC-DP protocol in two ways. First, the protocol in [39] requires as many as four rounds of interaction between the two servers and is, therefore, inefficient. In contrast, our protocols need only one round between the shuffler and the data collector. Second, the protocol in [39] assumes that an underlying public-key encryption scheme is homomorphic, i.e., it needs to support computation over encrypted data. It limits the class of encryption schemes that the protocol can be based on. In contrast, our protocols can be based on any public-key encryption scheme (e.g., RSA, ECIES, EC-ElGamal).

# 3. Preliminaries

# 3.1. Notations

Let  $\mathbb{N}$ ,  $\mathbb{Z}$ ,  $\mathbb{Z}_{\geq 0}$ ,  $\mathbb{R}$ ,  $\mathbb{R}_{\geq 0}$  be the sets of natural numbers, integers, non-negative integers, real numbers, and non-negative real numbers, respectively. For  $a \in \mathbb{N}$ , let  $[a] =$

$\{1,2,\ldots ,a\}$  . We denote the expectation and the variance of a random variable  $X$  by  $\mathbb{E}[X]$  and  $\mathbb{V}[X]$  , respectively. We denote the natural logarithm by log throughout the paper.

We focus on frequency estimation as a task of the data collector. Let  $n \in \mathbb{N}$  be the number of users. For  $i \in [n]$ , let  $u_i$  be the  $i$ -th user. Let  $d \in \mathbb{N}$  be the number of items. We express a user's input value as an index of the corresponding item, i.e., natural number from 1 to  $d$ . Let  $x_i \in [d]$  be an input value of user  $u_i$ . For  $i \in [d]$ , let  $f_i \in [0,1]$  be the relative frequency<sup>1</sup> of the  $i$ -th item; i.e.,  $f_i = \frac{1}{n} \sum_{j=1}^{n} \mathbb{1}_{x_j=i}$ , where  $\mathbb{1}_{x_j=i}$  takes 1 if  $x_j = i$  and 0 otherwise. Note that  $\sum_{i=1}^{d} f_i = 1$ . We denote the frequency distribution by  $\mathbf{f} = (f_1, \dots, f_d)$ . Let  $\hat{f}_i \in \mathbb{R}$  be an estimate of  $f_i$ . We denote the estimate of  $\mathbf{f}$  by  $\hat{\mathbf{f}} = (\hat{f}_1, \dots, \hat{f}_d)$ .

# 3.2. DP (Differential Privacy)

Neighboring Databases and DP. In this paper, we use  $(\varepsilon, \delta)$ -DP [2] as a privacy notion. We first introduce the notion of  $\Omega$ -neighboring databases [40]:

Definition 1 ( $\Omega$ -neighboring databases [40]). Let  $\Omega \subsetneq [n]$  be a strict subset of  $[n]$ . We say that two databases  $D = (x_{1}, \dots, x_{n}) \in [d]^{n}$  and  $D' = (x_{1}', \dots, x_{n}') \in [d]^{n}$  are  $\Omega$ -neighboring if they differ on a single entry whose index  $i$  is not in  $\Omega$ ; i.e.,  $x_{i} \neq x_{i}'$  for some  $i \in [n] \setminus \Omega$  and  $x_{j} = x_{j}'$  for any  $j \in [n] \setminus \{i\}$ . We simply say that  $D$  and  $D'$  are neighboring if  $\Omega = \emptyset$ .

The notion of  $\Omega$ -neighboring databases is useful when the adversary colludes with users  $\{u_i | i \in \Omega\}$  and attempts to infer input values of other users. Balcer et al. [8] define robust shuffle DP, which expresses DP guarantees as a function of honest users. However, robust shuffle DP focuses on the pure shuffle model, where the honest users execute LDP mechanisms and the shuffler only shuffles their noisy data. We use the notion of  $\Omega$ -neighboring databases in [40] because it is more flexible and can be applied to both the pure and augmented shuffle models. Using  $\Omega$ -neighboring databases, we formally prove the robustness of the existing protocols and our protocols against the adversary colluding with users (Proposition 1 and Theorem 2, respectively).

We can define  $(\varepsilon, \delta)$ -DP using  $\Omega$ -neighboring databases:

Definition 2  $((\varepsilon, \delta)$ -DP). Let  $\varepsilon \in \mathbb{R}_{\geq 0}$  and  $\delta \in [0,1]$ . A randomized algorithm  $\mathcal{M}$  with domain  $[d]^n$  provides  $(\varepsilon, \delta)$ -DP for  $\Omega$ -neighboring databases if for any  $\Omega$ -neighboring databases  $D, D' \in [d]^n$  and any  $S \subseteq \mathrm{Range}(\mathcal{M})$ ,

$$
\Pr [ \mathcal {M} (D) \in S ] \leq e ^ {\varepsilon} \Pr [ \mathcal {M} \left(D ^ {\prime}\right) \in S ] + \delta . \tag {1}
$$

We simply say that  $\mathcal{M}$  provides  $(\varepsilon, \delta)$ -DP if  $\Omega = \emptyset$ .

The parameter  $\varepsilon$  is called the privacy budget. Both  $\varepsilon$  and  $\delta$  should be small. For example,  $\varepsilon \geq 5$  is considered unsuitable in most use cases [41].  $\delta$  should be much smaller than  $\frac{1}{n}$  to rule out the release-one-at-random mechanism [42].

1. Following [25], [26], we consider relative frequency. We can easily calculate absolute frequency and its estimate by multiplying  $f_{i}$  and  $\tilde{f}_i$ , respectively, by  $n$ .

Note that Definition 2 considers bounded DP [43], where  $D'$  is obtained from  $D$  by changing one record. The existing shuffle protocols cannot provide unbounded DP [43], where  $D'$  is obtained from  $D$  by adding or removing one record, as the shuffler knows the number  $n$  of users. The same applies to our proposed protocols.

LDP. LDP [3] is a special case of DP where  $n = 1$ . In LDP, a user adds local noise to her input value using an obfuscation mechanism:

Definition 3  $((\varepsilon, \delta)$ -LDP). Let  $\varepsilon \in \mathbb{R}_{\geq 0}$ . An obfuscation mechanism  $\mathcal{R}$  with domain  $[d]$  provides  $(\varepsilon, \delta)$ -LDP if for any input values  $x, x' \in [d]$  and any  $S \subseteq \mathrm{Range}(\mathcal{R})$

$$
\Pr [ \mathcal {R} (x) \in S ] \leq e ^ {\varepsilon} \Pr [ \mathcal {R} \left(x ^ {\prime}\right) \in S ] + \delta .
$$

We simply say that  $\mathcal{R}$  provides  $\varepsilon$ -LDP if it provides  $(\varepsilon, 0)$ -LDP.

Examples of obfuscation mechanisms  $\mathcal{R}$  providing LDP include the GRR [29], [30], OUE [30], OLH [30], RAPPOR [27], and the mechanism in [13].

# 3.3. Pure Shuffle DP Model

Assumptions and Privacy Amplification. Below, we explain the pure shuffle protocols. Assume that the data collector has a secret key and publishes the corresponding public key. Each user  $u_{i}$  perturbs her input value  $x_{i}$  using an obfuscation mechanism  $\mathcal{R}$  common to all users. Then, user  $u_{i}$  encrypts the noisy value  $\mathcal{R}(x_{i})$  using the public key and sends it to the shuffler. The shuffler randomly shuffles the noisy values  $\mathcal{R}(x_{1}),\ldots ,\mathcal{R}(x_{n})$  and sends them to the data collector. Finally, the data collector decrypts the shuffled noisy values using the secret key.

Assume that the data collector does not collude with the shuffler and does not have access to any non-shuffled noisy value  $\mathcal{R}(x_i)$ . Then, the data collector cannot link the shuffled noisy values to the users. In addition, the shuffler cannot access the noisy values  $\mathcal{R}(x_i)$ , as she cannot decrypt them. Under this assumption, the shuffled values are protected with  $(\varepsilon, \delta)$ -DP, where  $\varepsilon$  can be expressed as a function of  $n$  and  $\delta$ , i.e.,

$$
\varepsilon = g (n, \delta). \tag {2}
$$

The function  $g$  is monotonically decreasing with respect to  $n$  and  $\delta$ . The definition of  $g$  depends on the protocol. For example, if  $\mathcal{R}$  provides  $\varepsilon_{L}$ -LDP, the following guarantees hold:

Theorem 1 (Privacy amplification by shuffling [15]). Let  $\varepsilon_{L} \in \mathbb{R}_{\geq 0}$ . Let  $D = (x_{1}, \dots, x_{n}) \in [d]^{n}$ . Let  $\mathcal{R} : [d] \to \mathcal{V}$  be an obfuscation mechanism. Let  $\mathcal{M}_S : [d]^n \to \mathcal{V}^n$  be a pure shuffle algorithm that given a dataset  $D$ , outputs shuffled values  $\mathcal{M}_S(D) = (\mathcal{R}(x_{\pi(1)}), \ldots, \mathcal{R}(x_{\pi(n)}))$ , where  $\pi$  is a uniform random permutation over  $[n]$ . If  $\mathcal{R}$  provides  $\varepsilon_{L}$ -LDP, then for any  $\delta \in [0,1]$ ,  $\mathcal{M}_S$  provides  $(\varepsilon, \delta)$ -DP with  $\varepsilon = g(n, \delta)$ , where

$$
g (n, \delta) = \log \left(1 + \frac {e ^ {\varepsilon_ {L}} - 1}{e ^ {\varepsilon_ {L}} + 1} \left(\frac {8 \sqrt {e ^ {\varepsilon_ {L}} \log (4 / \delta)}}{\sqrt {n}} + \frac {8 e ^ {\varepsilon_ {L}}}{n}\right)\right) \tag {3}
$$

$$
i f \varepsilon_ {L} \leq \log \left(\frac {n}{1 6 \log (2 / \delta)}\right) a n d g (n, \delta) = \varepsilon_ {L} o t h e r w i s e.
$$

It follows from (3) that  $\varepsilon \ll \varepsilon_{L}$  for a large value of  $n$ . Feldman et al. [15] also propose a method for numerically computing a tighter upper bound than the closed-form upper bound in Theorem 1. We use the numerical upper bound in our experiments. Moreover, Feldman et al. [15] propose a closed-form upper bound specific to the GRR [29], [30], which is tighter than the general bound in Theorem 1 and the numerical bound. We use this tighter bound for the GRR. We use these bounds because they are tighter than other bounds, such as [9], [12], [14] (and [18] when the mechanism  $\mathcal{R}$  is applied to each input value  $x_{i}$  once).

Note that multi-message protocols [7], [13], [23] can provide privacy guarantees different from Theorem 1 ( $\mathcal{R}$  does not even provide LDP in [7], [23]). Thus, the function  $g$  is different for these protocols. See Appendix D for details.

# 3.4. Data Poisoning and Collusion with Users

Data Poisoning. For data poisoning attacks, we consider the same threat model as [26]. We assume that  $n$  users are genuine and that the adversary injects  $n' \in \mathbb{N}$  fake users. Thus, there are  $n + n'$  users in total after data poisoning. The fake users can send arbitrary messages to the shuffler. This is called a general attack model in [36]. The adversary's goal is to promote some target items (e.g., products of a specific company). To achieve this goal, the adversary attempts to increase the estimated frequencies of the target items.

Formally, let  $\mathcal{T} \subseteq [d]$  be the set of target items. Let  $\hat{f}_i' \in \mathbb{R}$  be an estimate of the relative frequency after data poisoning, and  $\Delta \hat{f}_i = \hat{f}_i' - \hat{f}_i$  be the frequency gain for the  $i$ -th item. Let  $\mathbf{y}' = (y_1', \dots, y_{n'}')$  be messages sent from  $n'$  fake users to the shuffler. Let  $G(\mathbf{y}')$  be the adversary's overall gain given by the sum of the expected frequency gains over all target items, i.e.,  $G(\mathbf{y}') = \sum_{i \in \mathcal{T}} \mathbb{E}[\Delta \hat{f}_i]$ . Note that  $G(\mathbf{y}')$  depends on  $\mathbf{y}'$ , as the estimate  $\hat{f}_i'$  depends on the value of  $\mathbf{y}'$ .

For an attack algorithm, we consider the MGA (Maximal Gain Attack) [26] because it is optimal. The MGA determines  $\mathbf{y}'$  so that it maximizes the overall gain. That is, it solves the following optimization problem:

$$
\max  _ {\mathbf {y} ^ {\prime}} G (\mathbf {y} ^ {\prime}).
$$

We denote the overall gain of the MGA by  $G_{\mathrm{MGA}}$  ( $= \max_{\mathbf{y}'} G(\mathbf{y}')$ ).

Collusion with Users. Section 3.3 assumes that the data collector does not have access to non-shuffled noisy values  $\mathcal{R}(x_i)$ . However, this assumption may not hold in practice, as pointed out in [25]. Specifically, when the data collector colludes with some users (or compromises their user accounts), she may obtain their noisy values  $\mathcal{R}(x_i)$ . For example, assume that the data collector obtains noisy values  $\mathcal{R}(x_i)$  of  $n - 1$  other users (except for the victim). In this case, the data collector can easily link the remaining noisy value to the victim. Thus, no privacy amplification is obtained in this case.

More generally, assume that the data collector obtains shuffled values  $\mathcal{M}_S(D)$  and colludes with users  $\{u_i|i\in \Omega \}$ , where  $\Omega \subsetneq [n]$ . Their noisy values can be expressed as a tuple  $(\mathcal{R}(x_i))_{i\in \Omega}$ . Then, the privacy against the above data collector can be quantified using an algorithm  $\mathcal{M}_S^*$  that, given a dataset  $D$ , outputs  $\mathcal{M}_S^* (D) = (\mathcal{M}_S(D),(\mathcal{R}(x_i))_{i\in \Omega})$ :

Proposition 1. Let  $\Omega \subsetneq [n]$ . Let  $D = (x_{1},\dots ,x_{n})\in [d]^{n}$ . Let  $\mathcal{R}:[d]\to \mathcal{V}$  be an obfuscation mechanism. Let  $\mathcal{M}_S:[d]^n\to \mathcal{V}^n$  be a pure shuffle algorithm (see Theorem 1). Let  $\mathcal{M}_S^*$  be an algorithm that, given a dataset  $D$ , outputs  $\mathcal{M}_S^* (D) = (\mathcal{M}_S(D),(\mathcal{R}(x_i))_{i\in \Omega})$ . If  $\mathcal{M}_S$  provides  $(\varepsilon ,\delta)$ - $DP$  with  $\varepsilon = g(n,\delta)$ , then  $\mathcal{M}_S^*$  provides  $(\varepsilon^{*},\delta)$ - $DP$  for  $\Omega$ -neighboring databases, where

$$
\varepsilon^ {*} = g (n - | \Omega |, \delta). \tag {4}
$$

The proof is given in Appendix B.1. Proposition 1 states that the privacy budget  $\varepsilon$  is increased from (2) to (4) after colluding with  $|\Omega|$  users. For example, when  $n = 6 \times 10^5$ ,  $|\Omega| = 6 \times 10^4$ , and  $\delta = 10^{-12}$ ,  $\varepsilon$  in the pure shuffle protocols can be increased from 1 to 7.2 (see Appendix A for details).

# 3.5. Utility and Communication Cost

Utility. Following [25], [29], [30], we use the expected  $l_{2}$  loss (i.e., squared error) as a utility metric in our theoretical analysis. Specifically, the expected  $l_{2}$  loss of the estimate  $\hat{\mathbf{f}}$  can be expressed as  $\mathbb{E}\left[\sum_{i = 1}^{d}(\hat{f}_{i} - f_{i})^{2}\right]$ , where the expectation is over the randomness of the estimator. By the bias-variance decomposition [44], the expected  $l_{2}$  loss is equal to the sum of the squared bias  $(\mathbb{E}[\hat{f}_i] - f_i)^2$  and the variance  $\sum_{i = 1}^{d}\mathbb{V}[\hat{f}_i]$ . If the estimate  $\hat{\mathbf{f}}$  is unbiased, then the expected  $l_{2}$  loss is equal to the variance.

In our experiments, we use the MSE (Mean Squared Error) as a utility metric. The MSE is the sample mean of the squared error  $\sum_{i=1}^{d} (\hat{f}_i - f_i)^2$  over multiple realization of  $\hat{\mathbf{f}}$ .

Communication Cost. For a communication cost, we evaluate an expected value of the total number  $C_{tot} \in \mathbb{R}_{\geq 0}$  of bits sent from one party to another. Specifically, let  $C_{U-S}, C_{S-D} \in \mathbb{R}_{\geq 0}$  be the expected number of bits sent from users to the shuffler and from the shuffler to the data collector, respectively. Then,  $C_{tot}$  is written as

$$
C _ {t o t} = C _ {U - S} + C _ {S - D} \quad (\text {b i t s}).
$$

For example, if the 2048-bit RSA is used to encrypt each noisy value of size 2048 bits or less in the pure shuffle model, then  $C_{U - S} = C_{S - D} = 2048n$  and  $C_{tot} = 4096n$ .

# 4. Proposed Protocols

In this work, we propose local-noise-free protocols in the augmented shuffle model. We first explain the motivation and overview of our protocols in Section 4.1. Then, we introduce a generalized framework for our local-noise-free

![](images/5908717fd0e8400edb217c965869de4e82f4c91c59df9232055bca47396bc890.jpg)  
Figure 1. Overview of our local-noise-free protocol.

protocols and theoretically analyze our framework in Sections 4.2 and 4.3, respectively. We propose three protocols in our framework in Sections 4.4, 4.5, and 4.6. Finally, we compare our protocols with existing shuffle protocols in Section 4.7. The proofs of all statements in this section are given in Appendices B.2 to B.9.

# 4.1. Motivation and Overview

Motivation. A major drawback of the existing shuffle protocols is that they are vulnerable to local data poisoning attacks in Section 3.4. As explained in Section 1, the existing protocols require users to add noise. Consequently, they are vulnerable to data poisoning, especially when  $\varepsilon$  is small, as fake users do not need to add noise.

Another major drawback of the existing shuffle protocols is that they are vulnerable to collusion attacks by the data collector and users. As shown in Proposition 1, the data collector who obtains noisy values of  $|\Omega|$  users can reduce the number of shuffled values from  $n$  to  $n - |\Omega|$ , thereby increasing the privacy budget  $\varepsilon$ . In practice, it is difficult to know an actual value of  $\varepsilon$ , as it is difficult to know the number  $|\Omega|$  of users colluding with the data collector.

Both of the two issues explained above are inevitable when users add noise to their input data. Thus, one might think that these issues could be addressed by not allowing users to add noise. However, we note that users must add noise to their input data in the pure shuffle model where the shuffler performs only random shuffling. For example, suppose that user  $u_{i}$ 's input value  $x_{i}$  is an outlier (e.g., user  $u_{i}$ 's age is  $x_{i} = 115$ ) and that all input values are randomly shuffled without adding noise. In this case, the data collector can easily link  $x_{i}$  to user  $u_{i}$  (i.e., no privacy amplification), as it is unique. This example shows that each user must add noise to their data when the shuffler performs only shuffling.

Therefore, to address the above two issues, we focus on the augmented shuffle model and propose local-noise-free protocols in this model.

Overview. Below, we explain a high-level overview of our local-noise-free protocol, which is shown in Figure 1. Our protocol does not require each user  $u_{i}$  to perturb her input value  $x_{i}$ . Since random shuffling alone cannot provide privacy amplification in this case, our protocol introduces two additional operations on the shuffler side: random sampling and dummy data addition.

Specifically, our model works as follows. First, the data collector has a secret key and publishes a public key. Each user  $u_{i}$  encrypts her input value  $x_{i}$  using the public key and sends it to the shuffler. Note that user  $u_{i}$  does not add any

noise to  $x_{i}$ . Then, the shuffler performs the following three operations in this order:

- Random Sampling. For each encrypted value, the shuffler randomly selects it with some probability (and discards it with the remaining probability).  
- Dummy Data Addition. The shuffler generates dummy values and encrypts them using the public key. Then, the shuffler adds them to the encrypted input values.  
- Random Shuffling. The shuffler randomly shuffles the encrypted values (not discarded).

After the shuffler sends the shuffled values to the data collector, the data collector decrypts them using the secret key to obtain the shuffled values. Note that random sampling is not strictly necessary to provide DP. We introduce random sampling for two reasons. First, random sampling amplifies privacy; i.e., it reduces  $\varepsilon$  and  $\delta$ . Second, it reduces the communication cost, as shown in our experiments.

Our key insight is that random sampling and adding dummies, followed by shuffling, are equivalent to adding discrete noise to each bin of input data's histogram. Specifically, random sampling reduces the value of each bin in the histogram. Adding dummies increases the value of each bin. Random shuffling makes data sent to the data collector equivalent to their histogram [9]. Thus, these three operations are equivalent to adding discrete noise to each bin of the histogram. We formalize this claim in Section 4.3.

The shuffler can perform these three operations without decrypting input values sent by users. Since the shuffler does not have a secret key, she cannot decrypt the input values. Nonetheless, the shuffler can generate dummy values and encrypt them, as she has the public key.

As with the existing shuffle protocols, our protocols provide DP even if either the data collector or the shuffler is corrupted. Thus, our protocols offer a lower risk of data leakage than central DP.

In the rest of Section 4, we omit the encryption and decryption processes, as they are clear from the context.

# 4.2. Framework for Local-Noise-Free Protocols

Algorithms 1 and 2 show an algorithmic description of our framework for local-noise-free protocols. Our generalized protocol, denoted by  $S_{\mathcal{D},\beta}$ , consists of the augmented shuffler part  $\mathcal{G}_{\mathcal{D},\beta}$  and the analyzer part  $\mathcal{A}_{\mathcal{D},\beta}$ , i.e.,  $S_{\mathcal{D},\beta} = (\mathcal{G}_{\mathcal{D},\beta}, \mathcal{A}_{\mathcal{D},\beta})$ .  $S_{\mathcal{D},\beta}$  has two parameters: a dummy-count distribution  $\mathcal{D}$  and a sampling probability  $\beta \in [0,1]$ . The dummy-count distribution  $\mathcal{D}$  is defined over  $\mathbb{Z}_{\geq 0}$  and has mean  $\mu \in \mathbb{R}_{\geq 0}$  and variance  $\sigma^2 \in \mathbb{R}_{\geq 0}$ . In our framework, the shuffler randomly selects each input value with probability  $\beta$ . Then, for each item, the shuffler samples  $z_i$  from  $\mathcal{D}$  and add  $z_i$  dummy values  $(i \in [d])$ .

Specifically, our framework works as follows. After receiving each user's input value  $x_{i}$  ( $i \in [n]$ ), the shuffler samples each input value with probability  $\beta$  (line 1). For  $i \in [d]$ , let  $z_{i} \in \mathbb{Z}_{\geq 0}$  be a random variable representing the number of dummy values for item  $i$ . For each item, the

Input: Input values  $(x_{1},\dots ,x_{n})\in [d]^{n}$  dummy-count distribution  $\mathcal{D}$  over  $\mathbb{Z}_{\geq 0}$  (mean:  $\mu$  variance:  $\sigma^2$  ), sampling probability  $\beta \in [0,1]$  Output: Shuffled values  $(\tilde{x}_{\pi (1)},\dots ,\tilde{x}_{\pi (\tilde{n}^{*})})$  /Random sampling  $(\tilde{x}_i$  :  $i$  -th sampled value,  $\tilde{n}$  : #sampled values) \*/ 1  $(\tilde{x}_1,\dots ,\tilde{x}_\tilde{n})\gets$  Sample((x1,,x),β); /For each item, sample  $z_{i}$  from D and add  $z_{i}$  dummy values. \*/   
2 foreach  $i\in [d]$  do   
3  $z_{i}\sim \mathcal{D}$  .   
4 foreach  $j\in [z_i]$  do   
5  $\begin{array}{rlr}{|\tilde{x}_{\tilde{n} +(\sum_{k = 1}^{i - 1}z_k) + j}\leftarrow i;}\\ {\mathrm{end}} \end{array}$    
6 end   
8  $\tilde{n}^{*}\gets \tilde{n} +\sum_{i = 1}^{d}z_{i};$  /Shuffle input & dummy values \*/   
9 Sample a random permutation  $\pi$  over  $[\tilde{n}^{*}]$    
10 return  $(\tilde{x}_{\pi (1)},\dots ,\tilde{x}_{\pi (\tilde{n}^{*})})$

Algorithm 1: Augmented shuffler part  $\mathcal{G}_{\mathcal{D},\beta}$  of our generalized local-noise-free protocol  $S_{\mathcal{D},\beta}$ .

Input: Shuffled values  $(\tilde{x}_{\pi(1)}, \dots, \tilde{x}_{\pi(\tilde{n}^*)})$ , dummy-count distribution  $\mathcal{D}$  over  $\mathbb{Z}_{\geq 0}$  (mean:  $\mu$ , variance:  $\sigma^2$ ), sampling probability  $\beta \in [0,1]$ .  
Output: Estimate  $\hat{\mathbf{f}} = (\hat{f}_1, \dots, \hat{f}_d)$ .  
/* Compute an unbiased estimate */  
1  $\tilde{\mathbf{h}} = (\tilde{h}_1, \dots, \tilde{h}_d)$   
← AbsoluteFrequency  $(\tilde{x}_{\pi(1)}, \dots, \tilde{x}_{\pi(\tilde{n}^*)})$ ;  
2 foreach  $i \in [d]$  do  
3 |  $\hat{f}_i \gets \frac{1}{n\beta} (\tilde{h}_i - \mu)$ ;  
4 end  
5 return  $\hat{\mathbf{f}} = (\hat{f}_1, \dots, \hat{f}_d)$

Algorithm 2: Analyzer part  $\mathcal{A}_{\mathcal{D},\beta}$  of our generalized local-noise-free protocol  $\mathcal{S}_{\mathcal{D},\beta}$ .

shuffler generates the number  $z_{i}$  of dummy values from  $\mathcal{D}$  ( $z_{i} \sim \mathcal{D}$ ) and adds  $z_{i}$  dummy values (lines 2-7). The shuffler randomly shuffles all of the input and dummy values (i.e.,  $\tilde{n} + \sum_{i=1}^{d} z_{i}$  values in total, where  $\tilde{n}$  represents the number of input values after sampling) and sends them to the data collector (lines 8-10). Then, the data collector calls the function AbsoluteFrequency, which calculates the absolute frequency  $\tilde{h}_{i} \in \mathbb{Z}_{\geq 0}$  ( $i \in [d]$ ) of the  $i$ -th item from the shuffled values (Algorithm 2, line 1). Let  $\tilde{\mathbf{h}} = (\tilde{h}_{1}, \dots, \tilde{h}_{d})$  be a histogram calculated by the data collector. The data collector calculates the estimate  $\hat{\mathbf{f}} = (\hat{f}_{1}, \dots, \hat{f}_{d})$  from  $\tilde{\mathbf{h}}$  as

$$
\hat {f} _ {i} = \frac {1}{n \beta} \left(\tilde {h} _ {i} - \mu\right) \tag {5}
$$

lines 2-5). As shown later,  $\hat{\mathbf{f}}$  is an unbiased estimate of  $\mathbf{f}$ . Toy Example. To facilitate understanding, we give a toy example of our generalized protocol. Assume that users'

input values are  $(x_{1},x_{2},x_{3},x_{4},x_{5}) = (1,2,1,3,2)$ $(n = 5$ $d = 3$  ) and that a binomial distribution  $B(3,\frac{1}{2})$  with parameters 3 and  $\frac{1}{2}$  is used as a dummy-count distribution  $\mathcal{D}$  . After receiving input values, the shuffler samples each input value with probability  $\beta$  . For example, assume that the sampled values are  $(x_{1},x_{3},x_{4}) = (1,1,3)$  . Then, the shuffler adds  $z_{1},z_{2},z_{3}\sim B(3,\frac{1}{2})$  dummies for items 1, 2, and 3, respectively. For example, assume that  $(z_{1},z_{2},z_{3}) = (2,1,1)$  Finally, the shuffler shuffles input and dummy values. In the above examples, the input values are  $(1,1,3)$  , and the dummies are  $(1,1,2,3)$  . Thus, the shuffled values are, e.g.,  $(3,1,2,1,3,1,1)$  . The shuffler sends them to the data collector. Finally, the data collector calculates a histogram as  $\tilde{\mathbf{h}} = (\tilde{h}_1,\tilde{h}_2,\tilde{h}_3) = (4,1,2)$  and  $\hat{\mathbf{f}}$  by (5), where  $\mu = \frac{3}{2}$

Remark. Our framework performs dummy data addition after random sampling. We could consider a protocol that performs dummy data addition before random sampling. However, the latter "dummy-then-sampling" protocol can be expressed using the former "sampling-then-dummy" protocol. Specifically, let  $\mathcal{D}^{\beta}$  be a dummy-count distribution that generates the number of dummy values by sampling  $z_{i} \sim \mathcal{D}$  dummy values and selecting each dummy value with probability  $\beta$ . Then, the "dummy-then-sampling" protocol with parameters  $\mathcal{D}$  and  $\beta$  is equivalent to the "sampling-then-dummy" protocol with parameters  $\mathcal{D}^{\beta}$  and  $\beta$  in that both of them output the same estimate  $\hat{\mathbf{f}}$ . The "sampling-then-dummy" protocol is more efficient because it does not need to perform random sampling for dummy values. Therefore, we adopt the "sampling-then-dummy" approach.

# 4.3. Theoretical Properties of Our Framework

Below, we analyze the privacy, robustness, utility, and communication cost of our framework.

Privacy and Robustness. In our framework, the dummy-count distribution  $\mathcal{D}$  plays a key role in providing DP. We reduce DP of our generalized local-noise-free protocol  $S_{\mathcal{D},\beta}$  to that of a simpler mechanism with binary input, which we call a binary input mechanism. Specifically, define a binary input mechanism  $\mathcal{M}_{\mathcal{D},\beta}$  with domain  $\{0,1\}$  as follows:

$$
\mathcal {M} _ {\mathcal {D}, \beta} (x) = a x + z, x \in \{0, 1 \},
$$

where  $a \sim \mathrm{Ber}(\beta)$ ,  $z \sim \mathcal{D}$ , and  $\mathrm{Ber}(\beta)$  is the Bernoulli distribution with parameter  $\beta$ . We prove that if the binary input mechanism  $\mathcal{M}_{\mathcal{D},\beta}$  provides DP, then  $\mathcal{S}_{\mathcal{D},\beta}$  also provides DP and is also robust to collusion with users.

We first formally state our key insight that random sampling and adding dummies, followed by shuffling, are equivalent to adding discrete noise to the histogram:

Lemma 1. For  $i \in [d]$ , let  $\mathbf{x}_i \in \{0,1\}^d$  be a binary vector whose entries are 1 only at position  $x_i$ . Let  $a_1, \ldots, a_n \sim \operatorname{Ber}(\beta)$  be independent Bernoulli samples used for sampling  $x_1, \ldots, x_n$ , respectively; i.e., if  $a_i = 1$ , then  $x_i$  is selected by random sampling; otherwise,  $x_i$  is not selected. Let  $\mathbf{z} = (z_1, \ldots, z_d)$ . Then, the histogram  $\tilde{\mathbf{h}}$  (Algorithm 2, line 1) calculated by the data collector is:  $\tilde{\mathbf{h}} = (\sum_{i=1}^{n} a_i \mathbf{x}_i) + \mathbf{z}$ .

Lemma 2. Let  $\mathcal{G}_{\mathcal{D},\beta}^{\prime}$  be an algorithm that, given a dataset  $D$  outputs the histogram  $\tilde{\mathbf{h}}$ . Then, the privacy of  $\mathcal{G}_{\mathcal{D},\beta}$  (Algorithm 1) is equivalent to that of  $\mathcal{G}_{\mathcal{D},\beta}^{\prime}$ ; i.e.,  $\mathcal{G}_{\mathcal{D},\beta}$  provides  $(\varepsilon, \delta)$ -DP if and only if  $\mathcal{G}_{\mathcal{D},\beta}^{\prime}$  provides  $(\varepsilon, \delta)$ -DP.

Lemmas 1 and 2 state that shuffled data sent to the data collector are equivalent to the histogram  $\tilde{\mathbf{h}} = (\sum_{i=1}^{n} a_i \mathbf{x}_i) + \mathbf{z}$ , where discrete noise is added by random sampling and dummy data addition. Based on these lemmas, we prove the privacy and robustness of  $\mathcal{G}_{\mathcal{D},\beta}$  (Algorithm 1):

Theorem 2. Let  $\Omega \subsetneq [n]$ . Let  $\mathcal{G}_{\mathcal{D},\beta}^{*}$  be an algorithm that, given a dataset  $D$ , outputs  $\mathcal{G}_{\mathcal{D},\beta}^{*}(D) = (\mathcal{G}_{\mathcal{D},\beta}(D),(x_{i})_{i\in \Omega})$ . If  $\mathcal{M}_{\mathcal{D},\beta}$  provides  $(\frac{\varepsilon}{2},\frac{\delta}{2})$ -DP, then  $\mathcal{G}_{\mathcal{D},\beta}$  provides  $(\varepsilon ,\delta)$ -DP and  $\mathcal{G}_{\mathcal{D},\beta}^{*}$  provides  $(\varepsilon ,\delta)$ -DP for  $\Omega$ -neighboring databases.

Since the analyzer part  $\mathcal{A}_{\mathcal{D},\beta}$  (Algorithm 2) is post-processing, our entire protocol  $S_{\mathcal{D},\beta}$  also provides  $(\varepsilon, \delta)$ -DP and is robust to collusion with users. By Theorem 2, the privacy budget of  $S_{\mathcal{D},\beta}$  is twice that of  $\mathcal{M}_{\mathcal{D},\beta}$ . This is because  $\mathcal{M}_{\mathcal{D},\beta}$  deals with one-dimensional data. Specifically, neighboring data  $x, x' \in \{0,1\}$  for  $\mathcal{M}_{\mathcal{D},\beta}$  differ by 1 in one dimension. In contrast, neighboring databases  $D, D' \in [d]^n$  for  $S_{\mathcal{D},\beta}$  differ by 1 in two dimensions. Thus, by group privacy, the privacy budget is doubled in  $S_{\mathcal{D},\beta}$ .

Theorem 2 shows that  $\varepsilon$  and  $\delta$  are not increased even when the data collector colludes with other users. This robustness property follows from the fact that  $S_{\mathcal{D},\beta}$  obfuscates input data on the shuffler side rather than the user side.

We also show that  $S_{\mathcal{D},\beta}$  is robust to data poisoning:

Theorem 3. Let  $\lambda = \frac{n'}{n + n'}$  be the fraction of fake users, and  $f_{T} = \sum_{i\in \mathcal{T}}f_{i}$  be the sum of the frequencies over all target items. Then,  $\mathcal{S}_{\mathcal{D},\beta}$  provides the following robustness guarantee:

$$
G _ {M G A} = \lambda \left(1 - f _ {T}\right). \tag {6}
$$

Note that  $G_{\mathrm{MGA}}$  in (6) does not depend on the privacy budget  $\varepsilon$ . In other words,  $S_{\mathcal{D},\beta}$  does not suffer from the fundamental security-privacy trade-off explained in Section 1. This also comes from the fact that  $S_{\mathcal{D},\beta}$  obfuscates input data on the shuffler side rather than the user side. Consequently, the same amount of noise is added to the messages of both genuine and fake users. Thus,  $G_{\mathrm{MGA}}$  in  $S_{\mathcal{D},\beta}$  does not depend on  $\varepsilon$ .

In Section 4.7, we also show that  $G_{\mathrm{MGA}}$  in (6) is always smaller than that of the existing shuffle protocols.

Utility. Next, we analyze the utility of  $S_{D,\beta}$ :

Theorem 4.  $S_{\mathcal{D},\beta}$  outputs an unbiased estimate; i.e., for any  $i \in [d]$ ,  $\mathbb{E}[\hat{f}_i] = f_i$ . In addition,  $S_{\mathcal{D},\beta}$  achieves the following expected  $l_2$  loss:

$$
\mathbb {E} \left[ \sum_ {i = 1} ^ {d} \left(\hat {f} _ {i} - f _ {i}\right) ^ {2} \right] = \frac {1 - \beta}{\beta n} + \frac {\sigma^ {2} d}{\beta^ {2} n ^ {2}}. \tag {7}
$$

Theorem 4 states that the expected  $l_{2}$  loss of  $\mathcal{S}_{\mathcal{D},\beta}$  can be calculated from the sampling probability  $\beta$  and the variance  $\sigma^2$  of the dummy-count distribution  $\mathcal{D}$ . A larger  $\beta$  and a smaller  $\sigma^2$  give a smaller expected  $l_{2}$  loss. Theorem 4 also shows that the utility of our generalized protocol depends

on the choice of  $\mathcal{D}$ . In fact, our SAGeo-Shuffle carefully chooses  $\mathcal{D}$  to provide higher utility than our SBin-Shuffle.

Communication Cost. Finally, we analyze the communication cost of  $S_{\mathcal{D},\beta}$ . Let  $\alpha \in \mathbb{N}$  be the number of bits required to encrypt each input value (e.g.,  $\alpha = 2048$  when the 2048-bit RSA is used). The amount of communication between users and the shuffler is  $n$  ciphertexts, and that between the shuffler and the data collector is  $\tilde{n} + \sum_{i=1}^{d} z_i$  ciphertexts, where  $\tilde{n}$  is the number of input values after sampling. Since  $\mathbb{E}[\tilde{n} + \sum_{i=1}^{d} z_i] = \beta n + \mu d$ , we have  $C_{U-S} = \alpha n$ ,  $C_{S-D} = \alpha (\beta n + \mu d)$ , and

$$
C _ {t o t} = \alpha ((1 + \beta) n + \mu d). \tag {8}
$$

Thus,  $C_{tot}$  can be calculated from the sampling probability  $\beta$  and the mean  $\mu$  of the dummy-count distribution  $\mathcal{D}$ . Smaller  $\beta$  and  $\mu$  give a smaller communication cost. In addition, by (7) and (8), the trade-off between the  $l_2$  loss and communication cost can be controlled by changing  $\beta$ .

# 4.4. SBin-Shuffle (Sample, Binomial Dummies, and Shuffle)

Protocol. A natural way to add differentially private nonnegative discrete noise is to use a binomial mechanism [31], [32]. Our first protocol SBin-Shuffle, denoted by  $S_{\mathrm{Bin},\beta}$  is based on this. Specifically, SBin-Shuffle instantiates a dummy-count distribution  $\mathcal{D}$  with a binomial distribution  $B(M,\frac{1}{2})$  with the number  $M\in \mathbb{N}$  of trials and success probability  $\frac{1}{2}$ . That is, for  $k\in \mathbb{Z}_{\geq 0}$ , the probability mass function at  $z_{i} = k$  is given by

$$
\operatorname * {P r} (z _ {i} = k) = \frac {\binom {M} {k}}{2 ^ {M}}.
$$

Privacy and Robustness. Let  $\mathcal{M}_{\mathrm{Bin},\beta}$  be a binary input mechanism  $\mathcal{M}_{\mathcal{D},\beta}$  instantiated with the binomial distribution  $B(M,\frac{1}{2})$ $(\varepsilon ,\delta)$  -DP of  $\mathcal{M}_{\mathrm{Bin},\beta}$  is immediately derived from the existing analysis of the binomial mechanism [31], [32]. However, the theoretical results in [31], [32] do not provide tight bounds on the number  $M$  of trials to provide  $(\varepsilon ,\delta)$  -DP. Therefore, we prove a tighter bound for  $\mathcal{M}_{\mathrm{Bin},\beta}$ .

Specifically, we prove the following result:

Theorem 5. Let  $\varepsilon_0\in [\log (\frac{2}{M} +1),\infty)$  and  $\eta = \frac{e^{\varepsilon_0} - 1}{e^{\varepsilon_0} + 1} -$ $\frac{2}{M(e^{\varepsilon_0} + 1)}$ .  $\mathcal{M}_{Bin,\beta}$  provides  $(\frac{\varepsilon}{2},\frac{\delta}{2})$  -DP, where

$$
\varepsilon = 2 \log (1 + \beta \left(e ^ {\varepsilon_ {0}} - 1\right)) \tag {9}
$$

$$
\delta = 4 \beta e ^ {- \frac {\eta^ {2} M}{2}}. \tag {10}
$$

It follows from Theorems 2, 3, and 5 that SBin-Shuffle  $S_{\mathrm{Bin},\beta}$  provides  $(\varepsilon ,\delta)$  -DP and is robust to data poisoning and collusion with users. Given the sampling probability  $\beta$  and the required values of  $\varepsilon$  and  $\delta$  , the number  $M$  of trials is uniquely determined by (9) and (10).

In the proof of Theorem 5, we use the multiplicative Chernoff bound for the binomial random variable with success probability  $\frac{1}{2}$  [45], which is tighter than the one for a general binomial random variable. This brings us a tighter bound than the bounds derived from [31], [32].

![](images/1a317b8e6c120f18e7fcbb05e3c774ef5c3456ba9d17084ab9de346db9af1faf.jpg)  
Figure 2. Three bounds on the number  $M$  of trials in SBin-Shuffle  $(\beta = 1)$ . DKMMN08 and ASYKM18 are the bounds in [31] and [32], respectively. We set  $\varepsilon = 1$ ,  $\delta = 10^{-12}$ , and  $d = 10^{2}$  as default values.

Specifically, in Appendix C, we show  $(\varepsilon, \delta)$ -DP of  $S_{\mathrm{Bin},1}$  derived from [31] and [32] in Theorems 7 and 8, respectively. Figure 2 shows the smallest number  $M$  of trials in  $S_{\mathrm{Bin},1}$  required to provide  $(\varepsilon, \delta)$ -DP in each of Theorems 5, 7, and 8 (denoted by Our bound, DKMMN08, and ASYKM18, respectively). We observe that our bound is tighter than the existing bounds in [31], [32] in all cases.

Utility. The binomial distribution  $B(M, \frac{1}{2})$  has variance  $\sigma^2 = \frac{M}{4}$ . Thus, by Theorem 4, SBin-Shuffle achieves the following expected  $l_2$  loss:

$$
\mathbb {E} \left[ \sum_ {i = 1} ^ {d} (\hat {f} _ {i} - f _ {i}) ^ {2} \right] = \frac {1 - \beta}{\beta n} + \frac {M d}{4 \beta^ {2} n ^ {2}}.
$$

When  $\varepsilon$  is small (i.e.,  $e^{\varepsilon} \approx \varepsilon + 1$ ), the expected  $l_{2}$  loss can be approximated, using  $\varepsilon$  and  $\delta$ , as  $\frac{1 - \beta}{\beta n} + \frac{8d\log(4\beta / \delta)}{\varepsilon^{2}n^{2}}$ . In Sections 4.7 and 5, we show that SBin-Shuffle provides higher utility than the existing shuffle protocols.

Communication Cost.  $B(M, \frac{1}{2})$  has mean  $\frac{M}{2}$ . Thus, the total communication cost  $C_{tot}$  of SBin-Shuffle is given by (8), where  $\mu = \frac{M}{2}$ . When  $\varepsilon$  is small,  $C_{tot}$  can be approximated as  $C_{tot} \approx \alpha((1 + \beta)n + \frac{16\beta^2d\log(4\beta/\delta)}{\varepsilon^2})$ .

# 4.5. SAGeo-Shuffle (Sample, Asymmetric Two-Sided Geometric Dummies, and Shuffle)

Protocol. Our second protocol SAGeo-Shuffle, denoted by  $S_{\mathrm{AGeo},\beta}$ , significantly improves the accuracy of SBinShuffle by introducing a novel dummy-count distribution that has not been studied in the DP literature: asymmetric two-sided geometric distribution.

The intuition behind this distribution is as follows. The geometric and binomial distributions are discrete versions of the Laplace and Gaussian distributions, respectively. It is well known that the Laplace mechanism provides higher utility than the Gaussian mechanism for a single statistic, such as a single frequency distribution [46]. Thus, the geometric distribution would provide higher utility than the binomial distribution in our task. Moreover, random sampling has the effect of anonymization and can reduce the scale of the left-side of a distribution. This is the reason that SAGeoShuffle adopts the asymmetric geometric distribution.

Formally, the asymmetric two-sided geometric distribution has parameters  $\nu \in \mathbb{Z}_{\geq 0}$ ,  $q_{l} \in (0,1)$ , and  $q_{r} \in (0,1)$ . We denote this distribution by  $\mathsf{AGeo}(\nu ,q_l,q_r)$ .

![](images/81999bc78411d65dfcb5d43799f514b946c497933b113e4ba9969e1e85f46a4e.jpg)  
Figure 3. The asymmetric two-sided geometric distribution  $\mathsf{AGeo}(\nu, q_l, q_r)$  and its variance  $\sigma^2$  (upper bound in (14)) when  $\varepsilon = 1$  and  $\nu = 10$ .

![](images/4c887243c44680dd52931fa7ae7890805954c6a7056c777ebc9737338dcdc352.jpg)

$\mathsf{AGeo}(\nu ,q_l,q_r)$  has support in  $\mathbb{Z}_{\geq 0}$ , and the probability mass function at  $z_{i} = k$  is given by

$$
\operatorname * {P r} (z _ {i} = k) = \left\{ \begin{array}{l l} \frac {1}{\kappa} q _ {l} ^ {\nu - k} & (\text {i f} k = 0, 1, \ldots , \nu - 1) \\ \frac {1}{\kappa} q _ {r} ^ {k - \nu} & (\text {i f} k = \nu , \nu + 1, \ldots), \end{array} \right.
$$

where  $\kappa$  is a normalizing constant given by

$$
\kappa = \frac {q _ {l} \left(1 - q _ {l} ^ {\nu}\right)}{1 - q _ {l}} + \frac {1}{1 - q _ {r}}.
$$

$\mathsf{AGeo}(\nu ,q_l,q_r)$  is truncated at  $k = 0$  and has a mode at  $k = \nu$  . AGeo  $(\nu ,q_{l},q_{r})$  has mean  $\mu$  , where

$$
\mu = \frac {1}{\kappa} \left(\sum_ {k = 0} ^ {\nu - 1} k q _ {l} ^ {\nu - k} + \frac {q _ {r} + (1 - q _ {r}) \nu}{(1 - q _ {r}) ^ {2}}\right). \tag {11}
$$

The non-truncated asymmetric two-sided geometric distribution with mode zero is studied for data compression in [47]. AGeo  $(\nu, q_{l}, q_{r})$  can be regarded as a shifted and zero-truncated version of the distribution in [47].

SAGeo-Shuffle  $S_{\mathrm{AGEo},\beta}$  samples each input value with probability  $\beta \in [1 - e^{-\varepsilon /2},1]$  and instantiates a dummy-count distribution  $\mathcal{D}$  with AGeo(  $\nu ,q_l,q_r$  ) with

$$
q _ {l} = \frac {e ^ {- \varepsilon / 2} - 1 + \beta}{\beta}, \quad q _ {r} = \frac {\beta}{e ^ {\varepsilon / 2} - 1 + \beta}. \tag {12}
$$

The parameter  $\nu$  is determined so that  $\delta$  in  $(\varepsilon, \delta)$ -DP is smaller than or equal to a required value, as explained later.

Note that we always have  $q_{l} \leq q_{r}$ , where the equality holds if and only if  $\beta = 1$  or  $\varepsilon = 0$ . When  $\beta = 1$ , we have  $q_{l} = q_{r} = \frac{1}{e^{\varepsilon / 2}}$ . In this case,  $\mathsf{AGeo}(\nu, q_{l}, q_{r})$  is equivalent to a symmetric two-sided geometric distribution [48], [49], [50]. As  $\beta$  is reduced from 1 to  $1 - e^{-\varepsilon}$ , the parameters  $q_{l}$  and  $q_{r}$  are reduced from  $\frac{1}{e^{\varepsilon / 2}}$  to  $\frac{e^{-\varepsilon / 2} - 1 + \beta}{\beta}$  and  $\frac{\beta}{e^{\varepsilon / 2} - 1 + \beta}$ , respectively. In particular, the left-hand curve of  $\mathsf{AGeo}(\nu, q_{l}, q_{r})$  becomes steeper, as shown in the left panel of Figure 3. In other words, random sampling has the effect of anonymization and, therefore, reduces the variance of the dummy-count distribution required to provide  $(\varepsilon, \delta)$ -DP, as shown in the right panel of Figure 3.

Random sampling also has the effect of reducing  $\delta$  in DP at the same value of  $\nu$ , as shown later. When  $\beta$  reaches  $1 - e^{-\varepsilon /2}$ ,  $q_{l}$  becomes 0. In this case,  $\mathsf{AGeo}(\nu ,q_l,q_r)$  becomes a one-sided geometric distribution, and  $\delta$  becomes 0. We explain this special case in Section 4.6 in detail.

Privacy and Robustness. Let  $\mathcal{M}_{\mathrm{AGeo},\beta}$  be a binary input mechanism instantiated with AGeo  $(\nu ,q_{l},q_{r})$  .  $\mathcal{M}_{\mathrm{AGeo},\beta}$  provides  $(\varepsilon ,\delta)$  -DP:

Theorem 6. Let  $\varepsilon \in \mathbb{R}_{\geq 0}$ ,  $q_{l} = \frac{e^{-\varepsilon / 2} - 1 + \beta}{\beta}$ , and  $q_{r} = \frac{\beta}{e^{\varepsilon / 2} - 1 + \beta}$ . Then,  $\mathcal{M}_{\text{AGeo},\beta}$  provides  $(\frac{\varepsilon}{2},\frac{\delta}{2})$ -DP, where

$$
\delta = \left\{ \begin{array}{l l} 0 & (i f \beta = 1 - e ^ {- \varepsilon / 2}) \\ \frac {2}{\kappa} q _ {l} ^ {\nu} \left(1 - e ^ {\varepsilon / 2} + \beta e ^ {\varepsilon / 2}\right) & (i f \beta > 1 - e ^ {- \varepsilon / 2}). \end{array} \right. \tag {13}
$$

By Theorems 2, 3, and 6, SAGeo-Shuffle  $S_{\mathrm{AGEo},\beta}$  provides  $(\varepsilon ,\delta)$ -DP and is robust to data poisoning and collusion. Given  $\beta$ ,  $\varepsilon$ , and a required value of  $\delta$ , the parameter  $\nu$  is uniquely determined as a minimum value such that  $\delta$  in (13) is smaller than or equal to the required value.

Utility. Next, we show the variance of  $\mathsf{AGeo}(\nu ,q_l,q_r)$  ..

Proposition 2. Let  $\kappa^{*} = \frac{q_{l}}{1 - q_{l}} +\frac{1}{1 - q_{r}}$  . The variance  $\sigma^2$  of AGeo(v,ql,qr) is upper bounded as follows:

$$
\sigma^ {2} \leq \frac {1}{\kappa^ {*}} \left(\frac {q _ {l} (1 + q _ {l})}{(1 - q _ {l}) ^ {3}} + \frac {q _ {r} (1 + q _ {r})}{(1 - q _ {r}) ^ {3}}\right), \tag {14}
$$

By Theorem 4 and Proposition 2, SAGeo-Shuffle achieves the following expected  $l_{2}$  loss:

$$
\mathbb {E} \left[ \sum_ {i = 1} ^ {d} (\hat {f _ {i}} - f _ {i}) ^ {2} \right] \leq \frac {1 - \beta}{\beta n} + \frac {d}{\kappa^ {*} \beta^ {2} n ^ {2}} \left(\frac {q _ {l} (1 + q _ {l})}{(1 - q _ {l}) ^ {3}} + \frac {q _ {r} (1 + q _ {r})}{(1 - q _ {r}) ^ {3}}\right).
$$

When  $\varepsilon$  is close to 0 (i.e.,  $e^{\varepsilon} \approx \varepsilon + 1$ ), the right-hand side of (14) can be approximated as  $\frac{1 - \beta}{\beta n} + \frac{8d}{\varepsilon^2n^2}$ .

Communication Cost. The total communication cost  $C_{tot}$  of SAGeo-Shuffle is given by (8), where  $\mu$  is given by (11). When  $\varepsilon$  is close to 0 and  $\beta > 1 - e^{-\varepsilon /2}$ ,  $C_{tot}$  can be upper bounded as follows:  $C_{tot} \leq \alpha ((1 + \beta)n + \frac{2\beta d(\log(\varepsilon / 2\delta) + 1)}{\varepsilon})$ .

# 4.6. S1Geo-Shuffle (Sample, One-Sided Geometric Dummies, and Shuffle)

Protocol. Our third protocol S1Geo-Shuffle is a special case of SAGeo-Shuffle where  $\beta = 1 - e^{-\varepsilon /2}$ . By (11), (12), and (13), when we set  $\beta = 1 - e^{-\varepsilon /2}$  in SAGeo-Shuffle, we have  $q_{l} = 0$ ,  $q_{r} = \frac{1}{1 + e^{\varepsilon / 2}}$ ,  $\delta = 0$ ,  $\nu = 0$ , and  $\mu = \frac{q_r}{1 - q_r}$ . In this case, the number  $z_{i}$  of dummy values follows the one-sided geometric distribution with parameter  $q_{r}$ , denoted by  $1\mathbf{Geo}(q_r)$ . In  $1\mathbf{Geo}(q_r)$ , the probability mass function at  $z_{i} = k$  is given by

$$
\Pr (z _ {i} = k) = (1 - q _ {r}) q _ {r} ^ {k} \quad (k = 0, 1, \dots).
$$

Theoretical Properties. Since S1Geo-Shuffle is a special case of SAGeo-Shuffle, it inherits the theoretical properties of SAGeo-Shuffle. Notably, S1Geo-Shuffle provides pure  $\varepsilon$ -DP ( $\delta = 0$ ), as shown in Theorem 6. Note that  $1\mathbf{Geo}(q_r)$  alone cannot provide pure  $\varepsilon$ -DP, as it cannot reduce the absolute frequency for each item. Thanks to random sampling, S1Geo-Shuffle reduces the absolute frequency by 1 with probability  $e^{-\varepsilon/2}(1 - q_r)$ , which brings us pure  $\varepsilon$ -DP.

For the expected  $l_{2}$  loss,  $1\mathbf{Geo}(q_r)$  has variance  $\sigma^2 = \frac{q_r}{(1 - q_r)^2}$ . Thus, by Theorem 4, S1Geo-Shuffle achieves the following expected  $l_{2}$  loss:

$$
\mathbb {E} \left[ \sum_ {i = 1} ^ {d} (\hat {f} _ {i} - f _ {i}) ^ {2} \right] = \frac {1 - \beta}{\beta n} + \frac {q _ {r} d}{(1 - q _ {r}) ^ {2} \beta^ {2} n ^ {2}}.
$$

When  $\varepsilon$  is close to 0 (i.e.,  $e^{\varepsilon} \approx \varepsilon + 1$ ), it can be approximated as  $\frac{2}{\varepsilon n} + \frac{8d}{\varepsilon^2 n^2}$ .

For the communication cost, S1Geo-Shuffle achieves a very small value of  $C_{tot}$ , as  $\beta$  is small. Specifically, since 1Geo(qr) has mean  $\frac{q_r}{1 - q_r}$ , the total communication cost  $C_{tot}$  of S1Geo-Shuffle is given by (8), where  $\mu = \frac{q_r}{1 - q_r}$ . When  $\varepsilon$  is close to 0, it can be approximated as  $C_{tot} \approx \alpha(n + d)$ .

# 4.7. Comparison with Existing Protocols

Finally, we compare our protocols with seven existing shuffle protocols (four single-message protocols and three multi-message protocols). For single-message protocols, we consider the single-message protocols based on the GRR [29], [30], OUE [30], OLH [30], and RAPPOR [27] (denoted by GRR-Shuffle, OUE-Shuffle, OLH-Shuffle, and RAPPOR-Shuffle, respectively). For multi-message protocols, we consider the protocols in [7], [13], [23] (denoted by BC20, CM22, and LWY22, respectively). For LWY22, we use a protocol for a small domain  $(d < \tilde{O}(n))$ , as this paper deals with such domain size. We did not evaluate a single-message protocol based on the Hadamard response [51] and the multi-message protocol in [16], because they are less accurate than OLH-Shuffle and LWY22, respectively, as shown in [23], [25].

For the existing single-message protocols, the expected  $l_{2}$  loss and the overall gain  $G_{\mathrm{MGA}}$  of the LDP mechanisms are shown in [30] and [26], respectively. Based on these results, we calculate the expected  $l_{2}$  loss and  $G_{\mathrm{MGA}}$  of the shuffle versions by using Theorem 1 for the OUE/OLH/RAPPOR and a tighter bound in [15] (Corollary IV.2 in [15]) for the GRR.

For the existing multi-message protocols, each fake user can send much more messages than genuine users. However, such attacks may be easily detected, as genuine users send much fewer messages on average. Thus, we consider an attack that maximizes the overall gain while keeping the expected number of messages unchanged to avoid detection. See Appendix D for details.

Table 1 shows the performance guarantees. Below, we highlight the key findings:

- SBin-Shuffle ( $\beta = 1$ ) achieves the expected  $l_{2}$  loss at least 4 times smaller than the existing protocols.  
- SAGeo-Shuffle ( $\beta = 1$ ) achieves the expected  $l_{2}$  loss at least  $\log \frac{4}{\delta}$  times smaller than SBin-Shuffle ( $\beta = 1$ ).  
- S1Geo-Shuffle achieves pure  $\varepsilon$ -DP ( $\delta = 0$ ). It also achieves the communication cost  $C_{tot}$  smaller than the existing protocols when  $d < n$ .  
- In most existing protocols, the overall gain  $G_{\mathrm{MGA}}$  goes to  $\infty$  as  $\varepsilon$  approaches 0. In contrast,  $G_{\mathrm{MGA}}$  of our protocols does not depend on  $\varepsilon$  and is always smaller than that of all the existing protocols.  
- Our protocols are robust to collusion attacks by the data collector and users (Theorem 2), whereas the existing protocols are not (Proposition 1).

In summary, SAGeo-Shuffle is accurate, S1Geo-Shuffle achieves pure  $\varepsilon$ -DP and is communication-efficient, and all

TABLE 1. PERFORMANCE GUARANTEES OF VARIOUS SHUFFLE PROTOCOLS ( $\lambda (= \frac{n'}{n + n'})$ ): FRACTION OF FAKE USERS,  $f_T (= \sum_{i \in \mathcal{T}} f_i)$ : FREQUENCIES OVER TARGET ITEMS,  $|\mathcal{T}|$ : #TARGET ITEMS,  $\alpha$ : #BITS REQUIRED TO ENCRYPT EACH INPUT VALUE). BC20 AND LWY22 ASSUME THAT  $n \geq \frac{400 \log(4/\delta)}{\varepsilon^2}$  AND  $n \geq \frac{32d \log(2/\delta)}{\varepsilon^2}$ , RESPECTIVELY, AS DESCRIBED IN [7], [23]. THE EXPECTED  $l_2$  LOSS, THE COMMUNICATION COST, AND THE OVERALL GAIN ARE APPROXIMATE VALUES WHEN  $\varepsilon$  IS CLOSE TO 0.  

<table><tr><td></td><td>Privacy</td><td>Expected l2loss</td><td>Communication cost
Ctot (×α)</td><td>Overall gain GMGA</td><td>Robustness to collusion with users</td></tr><tr><td>SBin-Shuffle
(β ∈ [0,1])</td><td>(ε,δ)-DP</td><td>1-β/βn + 8d log 4β/ε2n2</td><td>(1+β)n + 16β2d log 4β/ε2</td><td>λ(1-fT)</td><td>✓ (Theorem 2)</td></tr><tr><td>SAGeo-Shuffle
(β ∈ (1-e-ε/2,1])</td><td>(ε,δ)-DP</td><td>≤ 1-β/βn + 8d/ε2n2</td><td>≤ (1+β)n + 2βd(log ε/2δ+1)/ε</td><td>λ(1-fT)</td><td>✓ (Theorem 2)</td></tr><tr><td>S1Geo-Shuffle</td><td>ε-DP</td><td>2/εn + 8d/ε2n2</td><td>n+d</td><td>λ(1-fT)</td><td>✓ (Theorem 2)</td></tr><tr><td>GRR-Shuffle
([29], [30] + [15])</td><td>(ε,δ)-DP</td><td>32d log 4/δ/ε2n2</td><td>2n</td><td>λ(1-fT) + 4λ(d-|T|)√2(d+1) log 4/δ/εd√n</td><td>× (Proposition 1)</td></tr><tr><td>OUE-Shuffle
([30] + [15])</td><td>(ε,δ)-DP</td><td>64d log 4/δ/ε2n2</td><td>2n</td><td>λ(2|T|-fT) + 8λ|T|√log 4/δ/ε√n</td><td>× (Proposition 1)</td></tr><tr><td>OLH-Shuffle
([30] + [15])</td><td>(ε,δ)-DP</td><td>64d log 4/δ/ε2n2</td><td>2n</td><td>λ(2|T|-fT) + 8λ|T|√log 4/δ/ε√n</td><td>× (Proposition 1)</td></tr><tr><td>RAPPOR-Shuffle
([27] + [15])</td><td>(ε,δ)-DP</td><td>64d log 4/δ/ε2n2</td><td>2n</td><td>λ(|T|-fT) + 8λ|T|√log 4/δ/ε√n</td><td>× (Proposition 1)</td></tr><tr><td>BC20 [7]</td><td>(ε,δ)-DP</td><td>≥ 100d log 4/δ/ε2n2</td><td>≥ 2n(1+d/2)</td><td>λ(1-fT+ 200|T|/ε2n log 4/δ)</td><td>× (Proposition 1)</td></tr><tr><td>CM22 [13]</td><td>(ε,δ)-DP</td><td>≥ 132d log 4/δ/5ε2n2</td><td>≥ 2(n+ 528 log 4/δ)</td><td>≥ λ(|T|-fT)</td><td>× (Proposition 1)</td></tr><tr><td>LWY22 [23]</td><td>(ε,δ)-DP</td><td>32d log 2/δ/ε2n2</td><td>2n(1+ 32d log 2/δ)</td><td>≥ λ(1-fT) + 32λ(d-|T|) log 2/δ/ε2n</td><td>× (Proposition 1)</td></tr></table>

of our protocols are robust to data poisoning and collusion with users. We also show that our experimental results in Section 5 are consistent with Table 1.

# 5. Experimental Evaluation

# 5.1. Experimental Set-up

Datasets. We conducted experiments using the following four datasets with a variety of  $n$  (#users) and  $d$  (#items):

- Census dataset: The 1940 US Census data [52]. Following [25], we sampled  $1\%$  of the users and used urban attributes. There were  $n = 602156$  users and  $d = 915$  different types of attribute values.  
- Foursquare dataset: The Foursquare dataset (global-scale check-in dataset) in [53]. We extracted  $n = 359054$  check-ins in Manhattan, assuming that each check-in is made by a different user. We used  $d = 407$  categories for check-in locations, such as Gym, Coffee Shop, Church, and Hotel.  
- Localization dataset: The dataset for recognizing person activities collected through wearable sensors [54]. It includes  $n = 164860$  records, with each record indicating a specific activity, including walking, falling, and sitting on the ground, amounting to  $d = 11$  different activity types in total.  
- RFID dataset: The dataset for recognizing activities of elderly individuals based on RFID technology [55]. It comprises  $n = 75128$  records, each representing a specific activity, such as sitting or lying on a bed and

moving around. It categorizes activities into  $d = 4$  distinct types.

Protocols. Using the four datasets, we compared our three protocols with the seven state-of-the-art shuffle protocols shown in Table 1. Note that BC20 [7] (resp. LWY22 [23]) assumes that  $n \geq \frac{400\log(4 / \delta)}{\varepsilon^2}$  and  $\varepsilon \in (0,2]$  (resp.  $n \geq \frac{32d\log(2 / \delta)}{\varepsilon^2}$  and  $\varepsilon \in (0,3]$ ). Thus, we evaluated their performance only in this case.

It is shown in [13] that CM22 provides high accuracy when the number  $\xi \in \mathbb{N}$  of dummy values per user is  $\xi = 10$ . However, when  $\varepsilon$  is small (e.g.,  $\varepsilon \leq 0.1$ ), the minimum value  $\xi_{min}$  of  $\xi$  required in the privacy analysis in [13] is larger than 10. Thus, we set  $\xi = \max \{10, \xi_{min}\}$  in CM22. For BC20, CM22, and LWY22, we used the privacy analysis results in [7], [13], [23] and the unbiased estimators in [7], [13], [23]. For the other existing protocols, we used the privacy amplification bound in [15] (as described in Section 3.3) and the unbiased estimator in [30].

Note that the estimates can be negative values. Thus, following [27], [30], we kept only estimates above a significance threshold determined by the Bonferroni correction. Then, we uniformly assigned the remaining probabilities to each estimate below the threshold.

Existing Defenses. We also evaluated three existing defenses against data poisoning and collusion with users. For existing defenses against data poisoning, we evaluated the normalization technique in [26] and LDPRecover [33], as described in Section 2.

For an existing defense against collusion with users, we evaluated the defense in [25]. Note that the number of

dummy values in their defense affects the utility. Specifically, if we add  $an$  ( $a \in \mathbb{R}_{\geq 0}$ ) dummy values in the defense in [25], the expected  $l_{2}$  loss is increased by  $(1 + a)^{2}$  times. To avoid a significant increase in the loss, we set  $a$  to 0.5. In this case, the MSE increases by 2.25 times.

Performance Metrics. We ran each protocol 100 times and evaluated the MSE as the sample mean of the squared error over the 100 runs. For the communication cost, we evaluated  $C_{tot}$ . For data poisoning, we evaluated the average of  $G_{\mathrm{MGA}}$  over the 100 runs. For collusion, we evaluated an actual value of  $\varepsilon$  after the data collector colludes with users. We calculated the actual  $\varepsilon$  in the existing protocols, the defense in [25], and our protocols based on Proposition 1, Corollary 10 in [25], and Theorem 2, respectively.

Note that although Table 1 introduces an approximation that holds when  $\varepsilon$  is close to 0, we evaluated the exact values of the MSE,  $C_{tot}$ , and  $G_{MGA}$  in our experiments.

# 5.2. Experimental Results

Utility. We first evaluated the MSE for each protocol while changing the values of  $\varepsilon$  or  $\delta$ . Figure 4 and 5 show the results (we omit "-Shuffle" from the protocol names). We observe that SBin-Shuffle  $(\beta = 1)$  outperforms all of the existing protocols in all cases. In addition, SAGeo-Shuffle  $(\beta = 1)$  significantly outperforms SBin-Shuffle in all cases, demonstrating high accuracy of SAGeo-Shuffle.

Figure 4 and 5 also show that S1Geo-Shuffle is comparable to the existing protocols and is effective especially when  $\delta$  is small. This is because S1Geo-Shuffle provides pure  $\varepsilon$ -DP. In other words, the MSE of S1Geo-Shuffle is independent of the required value of  $\delta$ . Note that the MSE of SAGeo-Shuffle is also independent of  $\delta$ , as it can decrease the value of  $\delta$  by increasing the mode  $\nu$  of AGeo  $(\nu, q_{l}, q_{r})$ . However, the communication cost  $C_{tot}$  becomes larger in this case, as shown later.

We then examined the original histogram and each protocol's estimate in the Census dataset. Figure 6 shows the results  $(\varepsilon = 1, \delta = 10^{-12})$ . Here, we sorted 915 items in descending order of the original frequency and named them as R1, ..., R915. We report R1-10 (popular items), R100, 200, ..., 900, and R906-915 (unpopular items).

Figure 6 shows that all the existing protocols fail to estimate frequencies for unpopular items. In contrast, our SAGeo-Shuffle successfully estimates frequencies until R913. SAGeo-Shuffle fails to estimate frequencies for R914 and R915; the estimated frequencies are 0 for these items. This is because the original absolute frequencies are too small (only 6 and 2 in R914 and R915, respectively). In other words, they are outliers. We believe that this is a fundamental limitation of DP; it is impossible to provide high privacy and utility for outliers at the same time. We also emphasize that SAGeo-Shuffle provides higher utility than the existing protocols, especially for less popular items.

Communication Cost. We also evaluated the communication cost  $C_{tot}$  of each protocol by changing  $d$ ,  $\varepsilon$ ,  $n$ , and  $\delta$  to various values. Here we set  $d = 100$ ,  $\varepsilon = 1$ ,  $n = 10^4$ , and  $\delta = 10^{-12}$  as default values.

![](images/57f852646e5c2733c558fabf568c6299abf1b14644f0d52d4092d7f27a6e7220.jpg)  
Figure 4. MSE vs.  $\varepsilon$  ( $\delta = 10^{-12}$ ,  $\beta = 1$ ).

![](images/6bee614300e4a5cd9fcbfc843b4660dd2fe371522ea0afee1c004eeb36e09079.jpg)

![](images/24b0bee64c6fc6c8aee4fecc0cd4d8ce1d738d6b5943e9e85932074e44b701ed.jpg)

![](images/b46901a166f8969720cd16dcd1fcaf7fc51840d8becd52b278e6ea8426384c03.jpg)

![](images/cc735b8958cdeaa2b77dc755478411a5cbf6759f335f1a10cead3eb0067ad5cd.jpg)  
Figure 5. MSE vs.  $\delta$  ( $\varepsilon = 1$ ,  $\beta = 1$ ).

![](images/1f6a1e1dd414fd9f5c8efbf70c34a8e7f3942743889a9872465e3e733c0c1057.jpg)

![](images/edfc65829b7ebcb8ac9a57774c28a7fcf52d856b1c84328cfc029a42324054b8.jpg)

![](images/bccdea0ed70ec38ed080008c31f5d6fce1a828ab403f562aa571a47b0f600fd0.jpg)

![](images/84b2ef6ace4ac44fc45261b0a416ef11acfacd184b949e98bff826d9bea91863.jpg)  
Figure 6. Estimated histograms (Census,  $\varepsilon = 1$ ,  $\delta = 10^{-12}$ ,  $\beta = 1$ ).

Figure 7 shows the results. Here, we used the 2048-bit RSA for encryption. If we use ECIES with 256-bit security in the Bouncy Castle library [56], the size of encrypted data is 712 bits. Thus, we can reduce  $C_{tot}$  by 0.35 (= 712/2048) in this case. Figure 7 shows that when  $\varepsilon$  is small,  $C_{tot}$  of SBin-Shuffle is large.  $C_{tot}$  of BC20 and CM22 is also large because they add a lot of dummy values. SAGeo-Shuffle is much more efficient than these protocols and achieves  $C_{tot}$  close to the existing single-message protocols. Figure 7 also shows that S1Geo-Shuffle provides the smallest  $C_{tot}$ .

Changing  $\beta$ . As described in Section 4.3, the trade-off between the  $l_{2}$  loss and  $C_{tot}$  in our protocols can be controlled

![](images/3a886093cae14d53b14c322f5e511ac2f2f332c200d46fdab39687a697147867.jpg)  
Figure 7. Communication cost  $C_{tot}$  (bits). We set  $d = 100$ ,  $\varepsilon = 1$ ,  $n = 10^4$ , and  $\delta = 10^{-12}$  as default values ( $\beta = 1$ , 2048-bit RSA). The GRR, OUE, OLH, and RAPPOR have the same  $C_{tot}$  because the size of their obfuscated data is  $\leq d$  (resp. 2048) bits before (resp. after) encryption.

![](images/4eea0a13197ae39deca3cad8ddafdf56e4e6114491d33de03b60485c73b7ee23.jpg)  
Figure 8.  $\mathrm{MSE} / C_{tot}$  vs.  $\beta$ $(\varepsilon = 1, \delta = 10^{-12}$ , 2048-bit RSA).

by changing  $\beta$ . Therefore, we evaluated the MSE and  $C_{tot}$  in SBin-Shuffle and SAGeo-Shuffle while changing the value of  $\beta$  from  $1 - e^{-\frac{\varepsilon}{2}}$  to 1. Here, we used two large-scale datasets, i.e., the Census and Foursquare datasets.

Figure 8 shows the results. Here, we omit the communication costs of BC20 and CM22, as they are much larger than that of SBin-Shuffle. We observe that when  $\beta \leq 0.8$ , SAGeo-Shuffle provides a smaller  $C_{tot}$  than the existing protocols. In addition, when  $\beta = 0.8$ , SAGeo-Shuffle provides a much smaller MSE than the existing protocols. This means that SAGeo-Shuffle can outperform the existing protocols in terms of both the MSE and  $C_{tot}$ .

Robustness against Data Poisoning. Next, we evaluated the robustness of each protocol against local data poisoning attacks. Specifically, we set  $\delta = 10^{-12}$  and the fraction  $\lambda$  of fake users to 0.1. Then, we evaluated the overall gain  $G_{MGA}$  while changing  $\varepsilon$ . For target items  $\mathcal{T}$ , we set  $|\mathcal{T}| = 10$  (resp. 2) in the Census and Foursquare (resp. Localization and RFID) datasets and randomly selected  $|\mathcal{T}|$  target items from  $d$  items. For the existing protocols, we considered four cases: (i) neither the significance threshold [27] nor defense is used; (ii) only the significance threshold is used; (iii) the significance threshold and normalization technique [26] are used; (iv) the significance threshold and LDPRecover [33] are used. For lack of space, we report the results in the Census dataset for (iii) and (iv). For the existing multi-message

![](images/80d877887c46ad7769399a0b20a849e9a2cf4bb5543d421bdbbd5178ab9cd244.jpg)

![](images/730fc60d3306a8b8a3f7c83dd53e0dd1b8c942fda22e30391f6d9005a1240d0c.jpg)

![](images/ca2ffac63854d5543af4abeafde321dec88eb98f597c3d96833ecee877615cf9.jpg)

![](images/4930956ba02137e1a0c4a5f8f069c98973914449117e8ad4d7f759dda9ede5a9.jpg)  
Figure 9.  $G_{MGA}$  vs.  $\varepsilon$  when neither the significance threshold [27] nor defense is used in the existing protocols  $(\delta = 10^{-12}, \beta = 1, \lambda = 0.1)$ .

![](images/ce35e5e3f0034321f239dc69c177b2134bdbef9690104fc385fda1b112460be9.jpg)

![](images/5e1005ce765682aab3ec9b67e504fbfdc3d9234e7f3baeb99785f67c40aa3121.jpg)  
Figure 10.  $G_{MGA}$  vs.  $\varepsilon$  when only the significance threshold [27] is used in the existing protocols ( $\delta = 10^{-12}$ ,  $\beta = 1$ ,  $\lambda = 0.1$ ).

![](images/d2f23326b8f36330ae62d7daf3d21106ed261a5b35bc13ceef4d9e7a3aa8d5bc.jpg)

![](images/ccd633242cc263a402df217f746628bfef2b9b61f584aed03b44896d37d26af8.jpg)

![](images/e24f468f5608d8126366b41a904ba572f9331b62e8397799d2ec5e56160643a4.jpg)  
Figure 11.  $G_{MGA}$  vs.  $\varepsilon$  when the normalization technique [26] or LDPRecover [33] is used, along with the significance threshold, in the existing protocols (Census,  $\delta = 10^{-12}$ ,  $\beta = 1$ ,  $\lambda = 0.1$ ).

![](images/6fe88c0aaaed68b77553033c551df1b205cacf98ced20dc76a2bcfaa8f2242d0.jpg)

protocols, we used the attack algorithms in Appendix D (we evaluated lower bounds on  $G_{MGA}$  for CM22 and LWY22).

Figures 9 to 11 show the results. Figure 10 shows that the significance threshold greatly reduces the overall gain  $G_{MGA}$ . However, by comparing Figures 10 and 11, we can see that the normalization technique and LDPRecover do not reduce  $G_{MGA}$ ; we also confirmed that they are ineffective in the other datasets. There are two reasons for this. First, both the significance threshold and the normalization technique normalize the estimates. In other words, they are similar techniques. Second, LDPRecover is designed to recover more accurate estimates from heavily poisoned estimates that are not normalized. Thus, its effectiveness is limited when the estimates are normalized. We also confirmed that when the significance threshold is not used, both the significance threshold and LDPRecover greatly reduce  $G_{MGA}$ . However, they still suffer from large values of  $G_{MGA}$ .

![](images/ea53d933619676f0a60eb1a47ede5fd53cbf437fe1a099e59fef357a01458c7a.jpg)  
Figure 12. Actual  $\varepsilon$  vs.  $|\Omega| / n$  (target  $\varepsilon = 0.1$ ,  $\delta = 10^{-12}$ ,  $\beta = 1$ ).

![](images/c022f7e242e1ff2c599d63b779fbe98743d429efd99d34f20da774a42a09dc94.jpg)  
Figure 13. Actual  $\varepsilon$  vs.  $|\Omega| / n$  when the defense in [25] is used in the existing protocols (target  $\varepsilon = 0.1$ ,  $\delta = 10^{-12}$ ,  $\beta = 1$ ).

Figures 9 to 11 also show that  $G_{MGA}$  of the existing protocols increases with decrease in  $\varepsilon$ . In contrast, all of our protocols do not suffer from the increase of  $G_{MGA}$ , which is consistent with our theoretical results in Table 1.

Robustness against Collusion with Users. We also evaluated the robustness against collusion with  $|\Omega|$  users. Specifically, we refer to the privacy budget  $\varepsilon$  when no collusion occurs as a target  $\varepsilon$ . We set the target  $\varepsilon$  to 0.1 (we also varied the target  $\varepsilon$  in Appendix A) and  $\delta = 10^{-12}$ . Then, we varied the ratio  $|\Omega| / n$  of colluding users from 0 to  $1 - \frac{1}{n}$  and evaluated an actual  $\varepsilon$  after the collusion.

Figures 12 and 13 show the results when no defense and the defense in [25] are used in the existing protocols, respectively. The actual  $\varepsilon$  of the existing protocols increases with increase in  $|\Omega| / n$ . Although the defense in [25] greatly reduces the actual  $\varepsilon$ , the actual  $\varepsilon$  is still increased by the collusion attacks (the defense in [25] also increases the MSE by 2.25 times in our experiments). In contrast, all of our protocols always keep the actual  $\varepsilon$  at the target  $\varepsilon (= 0.1)$ , demonstrating the robustness of our protocols.

Run Time. Finally, we measured the run time of the shuffler and the data collector in the Census dataset using a workstation with Intel Xeon W-2295 (3.00 GHz, 18Core) and 128 GB main memory. For encryption schemes, we used the 2048-bit RSA or ECIES with 256-bit security in the Bouncy Castle library [56]. We also measured the run time when no encryption scheme was used.

![](images/3f0c7d4ac009c4fb960a849404935371db082a3a8dda0077196029a7b0a25d78.jpg)  
Figure 14. Run time of the shuffler and the data collector (Census,  $\delta = 10^{-12}$ ,  $\beta = 1$ ).

Figure 14 shows the results. We observe that the processing time for encryption and decryption is dominant. Since our protocols encrypt or decrypt dummy values for each item, the run time is linear in  $d$ . Thus, when  $d$  is very large, the run time can be large<sup>2</sup>. The same applies to the communication cost. Improving the efficiency of our protocols is left for future work.

# 6. Conclusions

We proposed a generalized framework for local-noise-free protocols in the augmented shuffle model and rigorously analyzed its privacy, robustness, utility, and communication cost. Then, we proposed three concrete protocols in our framework. Through theoretical analysis and comprehensive experiments, we showed that none of the existing protocols are sufficiently robust to data poisoning and collusion with users. Then, we showed that our protocols are robust to them. We also showed that SAGeo-Shuffle achieves the highest accuracy and that S1Geo-Shuffle provides pure  $\varepsilon$ -DP and a low communication cost.

# Acknowledgments

This study was supported in part by JSPS KAKENHI 22H00521, 24H00714, 24K20775, JST AIP Acceleration Research JPMJCR22U5, and JST CREST JPMJCR22M1.

# References

[1] C. Dwork, "Differential privacy," in Proc. ICALP'06, 2006, pp. 1-12.  
[2] C. Dwork and A. Roth, The Algorithmic Foundations of Differential Privacy. Now Publishers, 2014.  
[3] S. P. Kasiviswanathan, H. K. Lee, K. Nissim, and S. Raskhodnikova, "What can we learn privately?" in Proc. FOCS'08, 2008, pp. 531-540.  
[4] J. C. Duchi, M. I. Jordan, and M. J. Wainwright, “Local privacy and statistical minimax rates,” in Proc. FOCS'13, 2013, pp. 429–438.  
[5] C. Brooks, “Cybersecurity trends & statistics; more sophisticated and persistent threats so far in 2023,” https://www.forbes.com/sites/chuckbrooks/2023/05/05/cybersecurity-trends--statistics-more-sophisticated-and-persistent-threats-so-far-in-2023/, 2023.  
[6] A. Bittau, U. Erlingsson, P. Maniatis, I. Mironov, A. Raghunathan, D. Lie, M. Rudominer, U. Kode, J. Tinnes, and B. Seefeld, "PROCHLO: Strong privacy for analytics in the crowd," in Proc. SOSP'17, 2017, pp. 441-459.  
2. Moreover, the shuffler needs to wait for responses from all users before shuffling in real systems. This applies to all existing shuffle protocols.

[7] V. Balcer and A. Cheu, “Separating local & shuffled differential privacy via histograms,” in Proc. ITC'20, 2020, pp. 1-14.  
[8] V. Balcer, A. Cheu, M. Joseph, and J. Mao, “Connecting robust shuffle privacy and pan-privacy,” in Proc. SODA'21, 2021, pp. 2384–2403.  
[9] B. Balle, J. Bell, A. Gascon, and K. Nissim, “The privacy blanket of the shuffle model,” in Proc. CRYPTO'19, 2019, pp. 638-667.  
[10] “Private summation in the multi-message shuffle model,” in Proc. CCS'20, 2020, pp. 657-676.  
[11] B. Balle, P. Kairouz, B. McMahan, O. Thakkar, and A. G. Thakurta, "Privacy amplification via random check-ins," in Proc. NeurIPS'20, 2020, pp. 1-12.  
[12] A. Cheu, A. Smith, J. Ullman, D. Zeber, and M. Zhilyaev, “Distributed differential privacy via shuffling,” in Proc. EUROCRYPT'19, 2019, pp. 375–403.  
[13] A. Cheu and M. Zhilyaev, "Differentially private histograms in the shuffle model from fake users," in Proc. S&P'22, 2022, pp. 440-457.  
[14] U. Erlingsson, V. Feldman, I. Mironov, A. Raghunathan, and K. Talwar, “Amplification by shuffling: from local to central differential privacy via anonymity,” in Proc. SODA'19, 2019, pp. 2468–2479.  
[15] V. Feldman, A. McMillan, and K. Talwar, "Hiding among the clones: A simple and nearly optimal analysis of privacy amplification by shuffling," in Proc. FOCS'21, 2021, pp. 954-964.  
[16] B. Ghazi, N. Golowich, R. Kumar, R. Pagh, and A. Velingker, "On the power of multiple anonymous messages: Frequency estimation and selection in the shuffle model of differential privacy," in Proc. EUROCRYPT'21, 2021, pp. 463-488.  
[17] A. Girgis, D. Data, S. Diggavi, P. Kairouz, and A. T. Suresh, "Shuffled model of differential privacy in federated learning," in Proc. AIS-TATS'21, 2021, pp. 2521-2529.  
[18] A. M. Girgis, D. Data, S. Diggavi, A. T. Suresh, and P. Kairouz, “On the rényi differential privacy of the shuffle model,” in Proc. CCS'21, 2021, pp. 2321–2341.  
[19] A. Girgis, D. Data, and S. Diggavi, “Rényi differential privacy of the subsampled shuffle model in distributed learning,” in Proc. NeurIPS'21, 2021, pp. 29 181–29 192.  
[20] J. Imola, T. Murakami, and K. Chaudhuri, "Differentially private triangle and 4-cycle counting in the shuffle model," in Proc. CCS'22, 2022, pp. 1505-1518.  
[21] X. Li, W. Liu, H. Feng, K. Huang, Y. Hu, J. Liu, K. Ren, and Z. Qin, "Privacy enhancement via dummy points in the shuffle model," IEEE Trans. Dependable and Secure Computing (early access), pp. 1-15, 2023.  
[22] R. Liu, Y. Cao, H. Chen, R. Guo, and M. Yoshikawa, “FLAME: Differentially private federated learning in the shuffle model,” in Proc. AAAI'21, 2021, pp. 8688–8696.  
[23] Q. Luo, Y. Wang, and K. Yi, "Frequency estimation in the shuffle model with almost a single message," in Proc. CCS'22, 2022, pp. 2219-2232.  
[24] C. Meehan, A. R. Chowdhury, K. Chaudhuri, and S. Jha, “Privacy implications of shuffling,” in Proc. ICLR'22, 2022, pp. 1-30.  
[25] T. Wang, B. Ding, M. Xu, Z. Huang, C. Hong, J. Zhou, N. Li, and S. Jha, "Improving utility and security of the shuffler-based differential privacy," Proceedings of the VLDB Endowment, vol. 13, no. 13, pp. 3545-3558, 2020.  
[26] X. Cao, J. Jia, and N. Z. Gong, "Data poisoning attacks to local differential privacy protocols," in Proc. USENIX Security'21, 2021, pp. 947-964.  
[27] U. Erlingsson, V. Pihur, and A. Korolova, “RAPPOR: Randomized aggregatable privacy-preserving ordinal response,” in Proc. CCS'14, 2014, pp. 1054–1067.  
[28] G. Fanti, V. Pihur, and U. Erlingsson, "Building a RAPPOR with the unknown: Privacy-preserving learning of associations and data dictionaries," *PoPETs*, vol. 2016, no. 3, pp. 1-21, 2016.

[29] P. Kairouz, K. Bonawitz, and D. Ramage, "Discrete distribution estimation under local privacy," in Proc. ICML'16, 2016, pp. 2436-2444.  
[30] T. Wang, J. Blocki, N. Li, and S. Jha, "Locally differentially private protocols for frequency estimation," in Proc. USENIX Security'17, 2017, pp. 729-745.  
[31] C. Dwork, K. Kenthapadi, F. McSherry, I. Mironov, and M. Naor, “Our data, ourselves: Privacy via distributed noise generation,” in Proc. EUROCRYPT'06, 2008, pp. 486-503.  
[32] N. Agarwal, A. T. Suresh, F. Yu, S. Kumar, and H. B. McManan, "cpSGD: Communication-efficient and differentially-private distributed SGD," in Proc. NeurIPS'18, 2018, pp. 7575-7586.  
[33] X. Sun, Q. Ye, H. Hu, J. Duan, T. Wo, J. Xu, and R. Yang, "LDPRecover: Recovering frequencies from poisoning attacks against local differential privacy," in Proc. ICDE'24, 2024.  
[34] https://github.com/LocalNoiseFreeDP/LocalNoiseFreeDP, 2024.  
[35] Y. Wu, X. Cao, J. Jia, and N. Z. Gong, “Poisoning attacks to local differential privacy protocols for key-value data,” in Proc. USENIX Security'22, 2022, pp. 519-536.  
[36] A. Cheu, A. Smith, and J. Ullman, “Manipulation attacks in local differential privacy,” in Proc. S&P'21, 2021, pp. 883–900.  
[37] J. Imola, A. R. Chowdhury, and K. Chaudhuri, “Robustness of locally differentially private graph analysis against poisoning,” CoRR, vol. abs/2210.14376, 2022.  
[38] K. Huang, G. Ouyang, Q. Ye, H. Hu, B. Zheng, X. Zhao, R. Zhang, and X. Zhou, "LDPGuard: Defenses against data poisoning attacks to local differential privacy protocols," IEEE Trans. Knowledge and Data Engineering (early access), pp. 1-14, 2024.  
[39] J. Bell, A. Gascon, B. Ghazi, R. Kumar, P. Manurangsi, M. Raykova, and P. Schoppmann, "Distributed, private, sparse histograms in the two-server model," in Proc. CCS'22, 2022, pp. 307-321.  
[40] A. Beimel, K. Nissim, and E. Omri, "Distributed private data analysis: Simultaneously solving how and what," in Proc. CRYPTO'08, 2008, pp. 451-468.  
[41] N. Li, M. Lyu, and D. Su, Differential Privacy: From Theory to Practice. Morgan & Claypool Publishers, 2016.  
[42] R. Cummings, D. Desfontaines, D. Evans, R. Geambasu, M. Jagielski, Y. Huang, P. Kairouz, G. Kamath, S. Oh, O. Ohrimenko, N. Papernot, R. Rogers, M. Shen, S. Song, W. Su, A. Terzis, A. Thakurta, S. Vassilitskii, Y.-X. Wang, L. Xiong, S. Yekhanin, D. Yu, H. Zhang, and W. Zhang, "Challenges towards the next frontier in privacy," CoRR, vol. abs/2304.06929, 2023.  
[43] D. Kifer and A. Machanavajhala, “No free lunch in data privacy,” in Proc. SIGMOD'11, 2011, pp. 193–204.  
[44] K. P. Murphy, Machine Learning: A Probabilistic Perspective. The MIT Press, 2012.  
[45] M. Mitzenmacher and E. Upfal, Probability and Computing: Randomization and Probabilistic Techniques in Algorithms and Data Analysis. Cambridge University Press, 2017.  
[46] D. Desfontaines, “The magic of gaussian noise,” https://desfontain.es/blog/gaussian-noise.html, 2020, Ted is writing things.  
[47] J.-J. Ding, W.-Y. Wei, and G.-C. Pan, “Modified golomb coding algorithm for asymmetric two-sided geometric distribution data,” in Proc. EUSIPCO'12, 2012, pp. 1548–1552.  
[48] T.-H. H. Chan, K.-M. Chung, B. M. Maggs, and E. Shi, “Foundations of differentially oblivious algorithms,” in Proc. SODA'19, 2019, pp. 2448–2467.  
[49] L. Qiu, G. Kellaris, N. Mamoulis, K. Nissim, and G. Kollios, "Doquet: Differentially oblivious range and join queries with private data structures," Proceedings of the VLDB Endowment, vol. 16, no. 13, pp. 4160-4173, 2023.

[50] M. Zhou, E. Shi, T.-H. H. Chan, and S. Maimon, “A theory of composition for differential obliviousness,” in Proc. EUROCRYPT'23, 2019, pp. 3-34.  
[51] J. Acharya, Z. Sun, and H. Zhang, "Hadamard response: Estimating distributions privately, efficiently, and with little communication," in Proc. AISTATS'19, 2019, pp. 1120-1129.  
[52] S. Ruggles, S. Flood, M. Sobek, D. Backman, A. Chen, G. Cooper, S. Richards, R. Rogers, and M. Schouweiler, "IPUMS USA: Version 14.0 [dataset]," https://doi.org/10.18128/D010.V14.0, Minneapolis, MN, 2023.  
[53] D. Yang, D. Zhang, and B. Qu, "Participatory cultural mapping based on collective behavior data in location-based social networks," ACM Trans. Intelligent Systems and Technology, vol. 7, no. 3, pp. 1-23, 2016.  
[54] B. Kaluza, V. Mirchevska, E. Dovgan, M. Luštrek, and M. Gams, "An agent-based approach to care in independent living," in Proc. AmI'10, 2010, pp. 177-186.  
[55] R. L. S. Torres, D. C. Ranasinghe, Q. Shi, and A. P. Sample, "Sensor enabled wearable RFID technology for mitigating the risk of falls near beds," in Proc. RFID'13, 2013, pp. 191-198.  
[56] "Bouncy castle - open-source cryptographic APIs," https://www.bouncycastle.org/, 2024.  
[57] S. P. Kasivisiwanathan and A. Smith, “On the ‘semantics’ of differential privacy: A bayesian formulation,” Journal of Privacy and Confidentiality, vol. 6, no. 1, pp. 1–16, 2014.  
[58] N. Li, W. Qardaji, and D. Su, "On sampling, anonymization, and differential privacy or, k-anonymization meets differential privacy," in Proc. ASIACCS'12, 2012, pp. 1-11.

# Appendix A.

# Results of Additional Experiments

Figure 15 shows the relationship between  $G_{MGA}$  and the fraction  $\lambda$  of fake users. The existing protocols suffers from large  $G_{MGA}$  when  $\lambda$  is large. Figure 16 shows the relationship between the actual  $\varepsilon$  and the target  $\varepsilon$ $(|\Omega | / n = 0.1, \delta = 10^{-12})$ . The existing protocols rapidly increase the actual  $\varepsilon$  with increase in  $|\Omega | / n$ . The existing pure shuffle protocols using LDP mechanisms converge to the local privacy budget  $e_L$ . For example, when the target  $\varepsilon$  is 1 in the Census dataset  $(n = 602156)$ , the actual  $\varepsilon$  in these existing protocols is as high as 7.2. In contrast, our protocols always keep the actual  $\varepsilon$  at the same value of the target  $\varepsilon$ .

# Appendix B.

# Proofs of Statements in Sections 3 and 4

# B.1. Proof of Proposition 1

Assume that the data collector obtains  $\mathcal{M}_S^* (D) = (\mathcal{M}_S(D),(\mathcal{R}(x_i))_{i\in \Omega})$ . The tuple of shuffled values  $\mathcal{M}_S(D) = (\mathcal{R}(x_{\pi (1)}),\ldots ,\mathcal{R}(x_{\pi (n)}))$  is equivalent to the histogram of noisy values  $\{\mathcal{R}(x_i)|i\in [n]\}$  [9]. After obtaining  $(\mathcal{R}(x_i))_{i\in \Omega}$ , the data collector can subtract  $\{\mathcal{R}(x_i)|i\in \Omega \}$  from the histogram of  $\{\mathcal{R}(x_i)|i\in [n]\}$  to obtain the histogram of  $\{\mathcal{R}(x_i)|i\notin \Omega \}$ . The data collector cannot obtain more detailed information about  $\{\mathcal{R}(x_i)|i\notin \Omega \}$ , as  $\mathcal{R}(x_{\pi (1)},\dots,\mathcal{R}(x_{\pi (n)})$  are randomly shuffled.

![](images/7b1147f2b14a3509694b3e9d90c742fda4f805091f51fc24dcd8fd7182652279.jpg)

![](images/acaf84912ef2fd7a9266d46fb00ec23368bde6b33c59c6aee2123e6c21bbad67.jpg)  
Figure 15.  $G_{MGA}$  vs.  $\lambda$  when only the significance threshold [27] is used in the existing protocols  $(\varepsilon = 1, \delta = 10^{-12}, \beta = 1)$ .

![](images/9b71756bee32c6090e95b492ffe845540db90751c748f95d6cd44dd246488a87.jpg)

![](images/920dbe7962ef41bf3e3478fd8a117d464edccf5b5964e0065c6252017e2b0c4f.jpg)

![](images/29fea3f1724a39f6e3e8bc3feface7f907f535e0f76f96ad2ef3a791d4541960.jpg)  
Figure 16. Actual  $\varepsilon$  vs. target  $\varepsilon$  ( $|\Omega| / n = 0.1$ ,  $\delta = 10^{-12}$ ,  $\beta = 1$ ).

![](images/82d1a7f535427d3efc545fe2408a81ad90bf61d4f5198f24764cdf28de321893.jpg)

Thus, the information about  $\{\mathcal{R}(x_i)|i\notin \Omega \}$  available to the data collector is equivalent to the histogram of  $\{\mathcal{R}(x_i)|i\notin \Omega \}$ , which is obtained by applying  $\mathcal{M}_S$  to  $n - |\Omega|$  input values  $\{x_{i}|i\notin \Omega \}$ . Thus,  $\mathcal{M}_S^*$  provides  $(\varepsilon^{*},\delta)$ -DP for  $\Omega$ -neighboring databases, where  $\varepsilon^{*} = g(n - |\Omega|,\delta)$ .

# B.2. Proof of Lemma 1

The input data's histogram is expressed as  $\sum_{i=1}^{n} \mathbf{x}_i$ . The random sampling operation changes the histogram from  $\sum_{i=1}^{n} \mathbf{x}_i$  to  $\sum_{i=1}^{n} a_i \mathbf{x}_i$ . The dummy data addition operation adds non-negative discrete noise  $\mathbf{z}$  to the histogram. The shuffling does not change the histogram. Thus, the histogram calculated by the data collector is:  $\mathbf{h} = (\sum_{i=1}^{n} a_i \mathbf{x}_i) + \mathbf{z}$ .

# B.3. Proof of Lemma 2

Since the output data  $(\tilde{x}_{\pi(1)}, \dots, \tilde{x}_{\pi(\tilde{n}^*)})$  of  $\mathcal{G}_{\mathcal{D},\beta}$  (Algorithm 1) are randomly shuffled, they are equivalent to their histogram  $\tilde{\mathbf{h}}$ . This observation is pointed out in [9] and can be explained as follows. The histogram  $\tilde{\mathbf{h}}$  can be obtained from any possible permutation of input and dummy values; e.g.,  $\tilde{\mathbf{h}} = (1,1,2)$  can be obtained from  $(1,2,3,3)$ ,  $(1,3,2,3)$ ,  $(1,3,3,2)$ , ..., or  $(3,3,2,1)$ . Since the permutation is kept secret, the shuffled values do not leak any information other than  $\tilde{\mathbf{h}}$ . Thus, the shuffled input

and dummy values are equivalent to  $\tilde{\mathbf{h}}$ , meaning that the privacy of  $\mathcal{G}_{\mathcal{D},\beta}$  is equivalent to that of  $\mathcal{G}_{\mathcal{D},\beta}^{\prime}$ .

# B.4. Proof of Theorem 2

Let  $\Omega = [n]\backslash \{1\} = \{2,3,\ldots ,n\}$ . It is sufficient to show that  $S_{D,\beta}^{*}$  provides  $(\varepsilon ,\delta)$ -DP for  $\Omega$ -neighboring databases, as it considers the worst-case scenario where the data collector colludes with  $n - 1$  other users. Let  $D = (x_{1},\dots,x_{n})$  and  $D^{\prime} = (x_{1}^{\prime},\dots,x_{n}^{\prime})$  be  $\Omega$ -neighboring databases. That is,  $x_{k} = x_{k}^{\prime}$  for any  $k\in \{2,3,\dots,n\}$  and  $x_{1} = j\neq x_{1}^{\prime} = j^{\prime}$ . Let  $\mathbf{x}_i\in \{0,1\} ^d$  (resp.  $\mathbf{x}_i^\prime \in \{0,1\} ^d$ ) be a binary vector whose entries are 1 only at position  $x_{i}$  (resp.  $x_{i}^{\prime}$ ).

By Lemma 1, the histogram calculated by the data collector is  $\tilde{\mathbf{h}} = \sum_{i=1}^{n} a_i \mathbf{x}_i + \mathbf{z}$  (resp.  $\tilde{\mathbf{h}}' = \sum_{i=1}^{n} a_i \mathbf{x}_i' + \mathbf{z}$ ) if  $D$  (resp.  $D'$ ) is input. By Lemma 2, the output of the augmented shuffler part  $\mathcal{G}_{\mathcal{D},\beta}$  is equivalent to the histogram  $\tilde{\mathbf{h}}$  (or  $\tilde{\mathbf{h}}'$ ). Thus, it is sufficient to show that

$$
\Pr \left[ \left(\tilde {\mathbf {h}}, \left(x _ {i}\right) _ {i \in \Omega}\right) \in S \right] \leq e ^ {\varepsilon} \Pr \left[ \left(\tilde {\mathbf {h}} ^ {\prime}, \left(x _ {i} ^ {\prime}\right) _ {i \in \Omega}\right) \in S \right] + \delta
$$

for any set  $S$  of outcomes. It is important to note that  $D$  and  $D^{\prime}$  are fixed. In other words, the randomness comes from only  $a_1,\ldots ,a_n$  and  $\mathbf{z}$ . Since  $x_{i} = x_{i}^{\prime}$  for all  $i\in \Omega$ , the above is equivalent to showing that

$$
\Pr [ \tilde {\mathbf {h}} \in S ^ {\prime} ] \leq e ^ {\varepsilon} \Pr [ \tilde {\mathbf {h}} ^ {\prime} \in S ^ {\prime} ] + \delta
$$

for any set  $S' \subseteq \mathbb{Z}_{\geq 0}^d$ . Since the distributions of  $\sum_{i \in \Omega} a_i \mathbf{x}_i$  and  $\sum_{i \in \Omega} a_i \mathbf{x}_i'$  are identical, this is equivalent to showing

$$
\Pr \left[ a _ {1} \mathbf {x} _ {1} + \mathbf {z} \in S ^ {\prime} \right] \leq e ^ {\varepsilon} \Pr \left[ a _ {1} \mathbf {x} _ {1} ^ {\prime} + \mathbf {z} \in S ^ {\prime} \right] + \delta \tag {15}
$$

for any set  $S' \subseteq \mathbb{Z}_{\geq 0}^d$ . If  $k \in [d]$  is not  $j$  or  $j'$ , the  $k$ -th entries of both  $a_1\mathbf{x}_1 + \mathbf{z}$  and  $a_1\mathbf{x}_1' + \mathbf{z}$  are  $z_k$  and hence their distributions are identical. Note that the  $j$ -th entry of  $a_1\mathbf{x}_1 + \mathbf{z}$  is  $a_1 + z_j$  and hence follows the same distribution as  $\mathcal{M}_{\mathcal{D},\beta}(1)$ . On the other hand, the  $j$ -th entry of  $a_1\mathbf{x}_1' + \mathbf{z}$  is  $z_j$  and hence follows the same distribution as  $\mathcal{M}_{\mathcal{D},\beta}(0)$ . Similarly, the  $j'$ -th entry of  $a_1\mathbf{x}_1' + \mathbf{z}$  follows the same distribution as  $\mathcal{M}_{\mathcal{D},\beta}(1)$  and the  $j'$ -th entry of  $a_1\mathbf{x}_1 + \mathbf{z}$  follows the same distribution as  $\mathcal{M}_{\mathcal{D},\beta}(0)$ . Therefore, by group privacy [2], the inequality (15) holds.

# B.5. Proof of Theorem 3

Since  $S_{\mathcal{D},\beta}$  does not add any local noise, a message from each fake user takes a value from 1 to  $d$ ; i.e.,  $\mathbf{y}' = (y_1',\dots ,y_{n'})\in [d]^{n'}$ . Let  $f_{i}^{\prime}\in [0,1]$  be the relative frequency after data poisoning; i.e.,  $f_{i}^{\prime} = \frac{1}{n + n^{\prime}} (\sum_{j = 1}^{n}\mathbb{1}_{x_{j} = i} + \sum_{j = 1}^{n^{\prime}}\mathbb{1}_{y_{j}^{\prime} = i})$ .  $S_{\mathcal{D},\beta}$  outputs an unbiased estimate; i.e., for any  $i\in [d]$ , we have  $\mathbb{E}[\hat{f}_i] = f_i$  and  $\mathbb{E}[\hat{f}_i'] = f_i'$ . Thus, the overall gain  $G(\mathbf{y}')$  can be written as follows:

$$
G \left(\mathbf {y} ^ {\prime}\right) = \sum_ {i \in \mathcal {T}} \left(\mathbb {E} \left[ \hat {f} _ {i} ^ {\prime} \right] - \mathbb {E} \left[ \hat {f} _ {i} \right]\right) = \sum_ {i \in \mathcal {T}} \left(f _ {i} ^ {\prime} - f _ {i}\right). \tag {16}
$$

This is maximized when all the fake users send an item in  $\mathcal{T}$ . In this case, we have

$$
\left(n + n ^ {\prime}\right) \left(\sum_ {i \in \mathcal {T}} f _ {i} ^ {\prime}\right) = n \left(\sum_ {i \in \mathcal {T}} f _ {i}\right) + n ^ {\prime}. \tag {17}
$$

By (16) and (17),  $S_{\mathcal{D},\beta}$  provides the following guarantee:

$$
G _ {\mathrm {M G A}} = \frac {n}{n + n ^ {\prime}} \left(\sum_ {i \in \mathcal {T}} f _ {i}\right) + \frac {n ^ {\prime}}{n + n ^ {\prime}} - \sum_ {i \in \mathcal {T}} f _ {i} = \lambda \left(1 - f _ {T}\right).
$$

where  $\lambda = \frac{n'}{n + n'}$  and  $f_{T} = \sum_{i\in T}f_{i}$

# B.6. Proof of Theorem 4

Since  $\hat{f}_i = \frac{1}{n\beta} (\tilde{h}_i - \mu)$ , we have  $\mathbb{E}[\hat{f}_i] = \frac{1}{n\beta} (\mathbb{E}[\tilde{h}_i] - \mu) = \frac{1}{n\beta} (\beta n f_i + \mu - \mu) = f_i$ , which means that  $\hat{f}_i$  is an unbiased estimate of  $f_i$ . Next, we analyze the expected  $l_2$  loss. By the law of total variance, it holds that

$$
\begin{array}{l} \mathbb {V} [ \tilde {h} _ {i} ] = \mathbb {E} [ \mathbb {V} [ \tilde {h} _ {i} | z _ {i} ] ] + \mathbb {V} [ \mathbb {E} [ \tilde {h} _ {i} | z _ {i} ] ] \\ = \mathbb {E} [ n f _ {i} \beta (1 - \beta) ] + \mathbb {V} [ n f _ {i} \beta + z _ {i} ] \\ = n f _ {i} \beta (1 - \beta) + \mathbb {V} [ z _ {i} ] = n f _ {i} \beta (1 - \beta) + \sigma^ {2}. \\ \end{array}
$$

Since  $\hat{f}_i$  is unbiased and  $\mathbb{V}[\hat{f}_i] = \frac{\mathbb{V}[\tilde{h}_i]}{\beta^2n^2}$ , we have

$$
\mathbb {E} \left[ \sum_ {i = 1} ^ {d} \left(\hat {f} _ {i} - f _ {i}\right) ^ {2} \right] = \sum_ {i = 1} ^ {d} \mathbb {V} [ \hat {f} _ {i} ] = \frac {1 - \beta}{\beta n} + \frac {\sigma^ {2} d}{\beta^ {2} n ^ {2}}.
$$

![](images/ee3e287dbd8eb9a827626d0401772f02c0be32ceef18c9baefef1fc848c0d842.jpg)

# B.7. Proof of Theorem 5

Let  $\delta_0 = 2e^{-\frac{\eta^2M}{2}}$ . We first prove that  $\mathcal{M}_{\mathrm{Bin},1}(\beta = 1)$  provides  $(\varepsilon_0,\delta_0)$ -DP. Then, we prove Theorem 5.

$(\varepsilon_0,\delta_0)$  -DP of  $\mathcal{M}_{\mathrm{Bin},1}$  . Let  $x,x^{\prime}\in \{0,1\}$  .Let  $o\in$  Range  $(\mathcal{M}_{\mathrm{Bin},1})$  . We show that the following inequalities hold with probability at least  $1 - \delta_0$  ..

$$
\begin{array}{l} e ^ {- \varepsilon_ {0}} \Pr \left[ \mathcal {M} _ {\text {B i n}, 1} \left(x ^ {\prime}\right) = o \right] \\ \leq \Pr [ \mathcal {M} _ {\mathrm {B i n}, 1} (x) = o ] \leq e ^ {\varepsilon_ {0}} \Pr [ \mathcal {M} _ {\mathrm {B i n}, 1} \left(x ^ {\prime}\right) = o ], \tag {18} \\ \end{array}
$$

which implies that  $\mathcal{M}_{\mathrm{Bin},1}$  provides  $(\varepsilon_0,\delta_0)$ -DP [57].

First, assume that  $x = 1$  and  $x' = 0$ . Let  $z \in [0, M]$  be a value sampled from  $B(M, \frac{1}{2})$  when running  $\mathcal{M}_{\mathrm{Bin},1}(x)$ . Let  $\bar{z} \in [-\frac{M}{2}, \frac{M}{2}]$  be a value such that  $z = \frac{M}{2} + \bar{z}$ . Let  $b(z; M, \frac{1}{2})$  be the probability of  $z$  successes in  $B(M, \frac{1}{2})$ , i.e.,  $b(z; M, \frac{1}{2}) = b(\frac{M}{2} + \bar{z}; M, \frac{1}{2}) = \left( \frac{M}{2} + \bar{z} \right)(\frac{1}{2})^M$ . When  $\bar{z} \leq \frac{M}{2} - 1$ , we have

$$
\frac {\Pr \left[ \mathcal {M} _ {\text {B i n} , 1} (x) = o \right]}{\Pr \left[ \mathcal {M} _ {\text {B i n} , 1} \left(x ^ {\prime}\right) = o \right]} = \frac {b (\frac {M}{2} + \bar {z} ; M , \frac {1}{2})}{b (\frac {M}{2} + \bar {z} + 1 ; M , \frac {1}{2})} = \frac {\frac {M}{2} + \bar {z} + 1}{\frac {M}{2} - \bar {z}}. \tag {19}
$$

Note that  $\frac{\frac{M}{2} + \bar{z} + 1}{\frac{M}{2} - \bar{z}} \leq e^{\varepsilon_0} \Longleftrightarrow \bar{z} \leq \frac{M\eta}{2}$ , where  $\eta = \frac{e^{\varepsilon_0} - 1}{e^{\varepsilon_0} + 1} - \frac{2}{M(e^{\varepsilon_0} + 1)}$ . Thus, the second inequality in (18) does not hold if and only if  $\bar{z} > \frac{M\eta}{2}$ . In addition, since  $\varepsilon_0 \geq \log \left(\frac{2}{M} + 1\right)$ , we have  $\eta = \frac{M(e^{\varepsilon_0} - 1) - 2}{M(e^{\varepsilon_0} + 1)} \geq 0$ . Thus, the probability that  $\bar{z}$  is larger than  $\frac{M\eta}{2}$  can be upper bounded as follows:

$$
\Pr \left(\bar {z} > \frac {M \eta}{2}\right) = \Pr \left(z > \frac {M}{2} (1 + \eta)\right) \leq e ^ {- \frac {\eta^ {2} M}{2}}
$$

(by the multiplicative Chernoff bound for  $B(M,\frac{1}{2})$  [45]).

Similarly, we have  $\frac{\frac{M}{2} + \bar{z} + 1}{\frac{M}{2} - \bar{z}} \geq e^{-\varepsilon_0} \Longleftrightarrow \bar{z} \geq -\frac{M\eta}{2} - 1$ . This means that the first inequality in (18) does not hold.

if and only if  $\bar{z} < -\frac{M\eta}{2} - 1$ . The probability that  $\bar{z}$  is smaller than  $-\frac{M\eta}{2} - 1$  can be upper bounded as follows:  $\operatorname*{Pr}(\bar{z} < -\frac{M\eta}{2} - 1) < \operatorname*{Pr}(\bar{z} < -\frac{M\eta}{2}) = \operatorname*{Pr}(\bar{z} > \frac{M\eta}{2})$  (as  $B(M, \frac{1}{2})$  is symmetric) =  $\operatorname*{Pr}(z > \frac{M}{2}(1 + \eta)) \leq e^{-\frac{\eta^2 M}{2}}$ . Thus, both the inequalities in (18) hold with probability at least  $1 - \delta_0$ , where  $\delta_0 = 2e^{-\frac{\eta^2 M}{2}}$ .

Next, assume that  $x = 0$  and  $x' = 1$ . When  $\bar{z} \geq -\frac{M}{2} + 1$ ,

$$
\frac {\Pr \left[ \mathcal {M} _ {\text {B i n} , 1} (x) = o \right]}{\Pr \left[ \mathcal {M} _ {\text {B i n} , 1} \left(x ^ {\prime}\right) = o \right]} = \frac {b (\frac {M}{2} + \bar {z} ; M , \frac {1}{2})}{b (\frac {M}{2} + \bar {z} - 1 ; M , \frac {1}{2})} = \frac {\frac {M}{2} - \bar {z} + 1}{\frac {M}{2} + \bar {z}}. \tag {20}
$$

(20) is equivalent to (19) when the sign of  $\bar{z}$  is reversed. Since  $B(M, \frac{1}{2})$  is symmetric, (18) holds with probability at least  $1 - \delta_0$ . Thus,  $\mathcal{M}_{\mathrm{Bin},1}$  provides  $(\varepsilon_0, \delta_0)$ -DP.

$(\frac{\varepsilon}{2}, \frac{\delta}{2})$ -DP of  $\mathcal{M}_{\mathrm{Bin},\beta}$ . We use the following lemma:

Lemma 3. Let  $\varepsilon_1\in \mathbb{R}_{\geq 0}$ $\delta_{1}\in [0,1]$  and  $\beta_{1},\beta_{2}\in (0,1]$  If  $\mathcal{M}_{Bin,\beta_1}$  provides  $(\varepsilon_{1},\delta_{1})$  -DP, then  $\mathcal{M}_{Bin,\beta_2}$  provides  $(\varepsilon_{2},\delta_{2})$  -DP, where  $\varepsilon_{2} = \log (1 + \frac{\beta_{2}}{\beta_{1}} (e^{\varepsilon_{1}} - 1))$  and  $\delta_{2} = \frac{\beta_{2}}{\beta_{1}}\delta_{1}$

This is an amplification lemma (Theorem 1 in [58]) applied to the algorithm  $\mathcal{M}_{\mathrm{Bin},\beta}$ . By Lemma 3 with  $\varepsilon_1 = \varepsilon_0$ ,  $\delta_1 = \delta_0$ ,  $\beta_1 = 1$ , and  $\beta_2 = \beta$ ,  $\mathcal{M}_{\mathrm{Bin},\beta}$  provides  $(\frac{\varepsilon}{2},\frac{\delta}{2})$ -DP, where  $\varepsilon = 2\log(1 + \beta(e^{\varepsilon_0} - 1))$  and  $\delta = 2\beta \delta_0$ .

![](images/d76c0d39f89556faee3422c241270c464b649c243fb93286397b6b9106a10285.jpg)

# B.8. Proof of Theorem 6

Let  $\varepsilon_0 = \frac{\varepsilon}{2}$  and  $\delta_0 = \frac{\delta}{2}$ . Let  $o \in \mathrm{Range}(\mathcal{M}_{\mathrm{AGeo},\beta})$ . Assume that  $x = 0$  and  $x' = 1$ . Then, we have

$$
\operatorname * {P r} [ \mathcal {M} _ {\mathsf {A G e o}, \beta} (x) = o ] = \left\{ \begin{array}{l l} \frac {1}{\kappa} q _ {l} ^ {\nu - o} & (\text {i f} o = 0, 1, \ldots , \nu - 1) \\ \frac {1}{\kappa} q _ {r} ^ {o - \nu} & (\text {i f} o = \nu , \nu + 1, \ldots) \end{array} \right.
$$

$$
\begin{array}{l} \Pr \left[ \mathcal {M} _ {\mathrm {A G e o}, \beta} \left(x ^ {\prime}\right) = o \right] \\ = \left\{ \begin{array}{l l} (1 - \beta) \frac {1}{\kappa} q _ {l} ^ {\nu} & (o = 0) \\ (1 - \beta) \frac {1}{\kappa} q _ {l} ^ {\nu - o} + \beta \frac {1}{\kappa} q _ {l} ^ {\nu - o + 1} & (o = 1, 2, \ldots , \nu) \\ (1 - \beta) \frac {1}{\kappa} q _ {r} ^ {o - \nu} + \beta \frac {1}{\kappa} q _ {r} ^ {o - \nu - 1} & (o = \nu , \nu + 1, \ldots). \end{array} \right. \\ \end{array}
$$

Since  $q_{l} = \frac{e^{-\varepsilon_{0}} - 1 + \beta}{\beta}$  and  $q_{r} = \frac{\beta}{e^{\varepsilon_{0}} - 1 + \beta}$ , we have

$$
\frac {\operatorname* {P r} [ \mathcal {M} _ {\mathrm {A G e o} , \beta} (x) = o ]}{\operatorname* {P r} [ \mathcal {M} _ {\mathrm {A G e o} , \beta} (x ^ {\prime}) = o ]} = \left\{ \begin{array}{l l} 1 - \beta & (o = 0) \\ e ^ {- \varepsilon_ {0}} & (o = 1, \ldots , \nu) \\ e ^ {\varepsilon_ {0}} & (o = \nu + 1, \nu + 2, \ldots). \end{array} \right.
$$

If  $\beta = 1 - e^{-\varepsilon_0}$ , then  $1 - \beta = e^{-\varepsilon_0}$ . Thus,  $\frac{\operatorname*{Pr}[\mathcal{M}_{\mathrm{AGeo},\beta}(x) = o]}{\operatorname*{Pr}[\mathcal{M}_{\mathrm{AGeo},\beta}(x') = o]}$  is always  $e^{\varepsilon_0}$  or  $e^{-\varepsilon_0}$  (note that this also holds when  $x = 1$  and  $x' = 0$ ). This means that  $\mathcal{M}_{\mathrm{AGeo},\beta}$  provides  $\varepsilon_0$ -DP ( $\delta_0 = 0$ ). If  $\beta > 1 - e^{-\varepsilon_0}$ , we have the following equations for  $o = 0$ :

$$
\begin{array}{l} \Pr \left[ \mathcal {M} _ {\mathrm {A G e o}, \beta} (x) = 0 \right] - e ^ {\varepsilon_ {0}} \Pr \left[ \mathcal {M} _ {\mathrm {A G e o}, \beta} \left(x ^ {\prime}\right) = 0 \right] \\ = \frac {1}{\kappa} q _ {l} ^ {\nu} - e ^ {\varepsilon_ {0}} (1 - \beta) \frac {1}{\kappa} q _ {l} ^ {\nu} = \frac {1}{\kappa} q _ {l} ^ {\nu} (1 - e ^ {\varepsilon_ {0}} + \beta e ^ {\varepsilon_ {0}}) = \delta_ {0} \\ \end{array}
$$

Thus, we have  $\operatorname*{Pr}[\mathcal{M}_{\mathsf{AGEo},\beta}(x^{\prime}) = 0]\leq \operatorname*{Pr}[\mathcal{M}_{\mathsf{AGEo},\beta}(x) = 0]$  and  $\operatorname*{Pr}[\mathcal{M}_{\mathsf{AGEo},\beta}(x) = 0] = e^{\varepsilon_0}\operatorname*{Pr}[\mathcal{M}_{\mathsf{AGEo},\beta}(x^{\prime}) = 0] + \delta_{0}$ . Similarly, when  $x = 0$  and  $x^{\prime} = 1$ , we have  $\operatorname*{Pr}[\mathcal{M}_{\mathsf{AGEo},\beta}(x) = 0]\leq \operatorname*{Pr}[\mathcal{M}_{\mathsf{AGEo},\beta}(x^{\prime}) = 0]$  and  $\operatorname*{Pr}[\mathcal{M}_{\mathsf{AGEo},\beta}(x^{\prime}) = 0] = e^{\varepsilon_0}\operatorname*{Pr}[\mathcal{M}_{\mathsf{AGEo},\beta}(x) = 0] + \delta_0$ . Since  $\frac{\operatorname*{Pr}[\mathcal{M}_{\mathsf{AGEo},\beta}(x) = o]}{\operatorname*{Pr}[\mathcal{M}_{\mathsf{AGEo},\beta}(x^{\prime}) = o]}$  is always  $e^{\varepsilon_0}$  or  $e^{-\varepsilon_0}$  for  $o\neq 0$ ,  $\mathcal{M}_{\mathsf{AGEo},\beta}$  provides  $(\varepsilon_0,\delta_0)$ -DP.

# B.9. Proof of Proposition 2

Let  $X_{\text{non-ageo}}$  be a random variable with a non-truncated asymmetric geometric distribution that has a mode at 0, i.e.,

$$
\operatorname * {P r} (X _ {\text {n o n - a g e o}} = k) = \left\{ \begin{array}{l l} \frac {1}{\kappa^ {*}} q _ {l} ^ {- k} & (\text {i f} k = 0, - 1, \ldots) \\ \frac {1}{\kappa^ {*}} q _ {r} ^ {k} & (\text {i f} k = 1, 2, \ldots), \end{array} \right.
$$

where  $\kappa^{*} = \frac{q_{l}}{1 - q_{l}} +\frac{1}{1 - q_{r}}$  Note that the variance of  $X_{\mathrm{non - ageo}}$  is reduced by truncating  $X_{\mathrm{non - ageo}}$  to  $[- \nu ,\infty)$  (as the truncation always moves  $X_{\mathrm{non - ageo}}$  toward the mean). Thus, the variance  $\sigma^2$  of AGeo  $(\nu ,q_l,q_r)$  is upper bounded as  $\sigma^2\leq \mathbb{V}[X_{\mathrm{non - ageo}}]$  . In addition,  $\mathbb{V}[X_{\mathrm{non - ageo}}]$  can be upper bounded as  $\mathbb{V}[X_{\mathrm{non - ageo}}]\leq \mathbb{E}[X_{\mathrm{non - ageo}}^2 ] =$ $\frac{1}{(1 - q_l)\kappa^*}\sum_{k = 1}^{\infty}(1 - q_l)q_l^k k^2 + + \frac{1}{(1 - q_r)\kappa^*}\sum_{k = 1}^{\infty}(1 - q_r)q_r^k k^2.$  Notice that  $\sum_{k = 1}^{\infty}(1 - q)q^{k}k^{2}$  is equal to the second moment of the one-sided geometric distribution. Let  $X_{\uparrow \mathrm{geo}}$  be a random variable with the one-sided geometric distribution with parameter  $q\in (0,1)$  . Then, the second moment  $\mathbb{E}[X_{\uparrow \mathrm{geo}}^2 ]$  can be written as  $\mathbb{E}[X_{\uparrow \mathrm{geo}}^2 ] = \mathbb{V}[X_{\uparrow \mathrm{geo}}^2 ]+$ $\mathbb{E}[X_{\uparrow \mathrm{geo}}]^2 = \frac{q}{(1 - q)^2} +\frac{q^2}{(1 - q)^2} = \frac{q(1 + q)}{(1 - q)^2}.$  Thus, we have  $\sigma^2\leq \mathbb{V}[X_{\mathrm{non - ageo}}]\leq \frac{1}{\kappa^*}\left(\frac{q_l(1 + q_l)}{(1 - q_l)^3} +\frac{q_r(1 + q_r)}{(1 - q_r)^3}\right).$

# Appendix C.

# $(\varepsilon, \delta)$ -DP of SBin-Shuffle from [31], [32]

Theorem 7  $((\varepsilon, \delta)$ -DP of  $S_{\mathrm{Bin},1}$  derived from [31]).  $S_{\mathrm{Bin},1}$  provides  $(\varepsilon, \delta)$ -DP, where  $\delta = 4e^{-\frac{\varepsilon^2M}{256}}$ .

Proof. It is proved in [31] that adding noise generated from  $B(M, \frac{1}{2})$  provides  $(\varepsilon_0, \delta_0)$ -unbounded DP, where  $\delta_0 = 2e^{-\frac{\varepsilon_0^2M}{64}}$ . By group privacy [2],  $(\varepsilon_0, \delta_0)$ -unbounded DP implies  $(2\varepsilon_0, 2\delta_0)$ -bounded DP, which shows Theorem 7.

Theorem 8  $((\varepsilon, \delta)$ -DP of  $S_{\mathrm{Bin},1}$  derived from [32]). When  $M \geq 4 \max \{23 \log (10d / \delta), 4\}$ ,  $S_{\mathrm{Bin},1}$  provides  $(\varepsilon, \delta)$ -DP, where  $\varepsilon = \frac{c_1(\delta)}{\sqrt{M}} + \frac{c_2(\delta)}{M}$ ,  $c_1(\delta) = 4 \sqrt{2 \log \frac{1.25}{\delta}}$ , and  $c_2(\delta) = \frac{8}{1 - \delta / 10} \left( \frac{7\sqrt{2}}{4} \sqrt{\log \frac{10}{\delta}} + \frac{1}{3} \right) + \frac{16}{3} \left( \log \frac{1.25}{\delta} + \log \frac{20d}{\delta} \log \frac{10}{\delta} \right)$ .

Proof. Immediately derived from Theorem 1 of [32] with parameters  $p = \frac{1}{2}$  and  $s = 1$  and sensitivity bounds  $\Delta_1 = \Delta_2 = \Delta_\infty = 2$  (as we consider bounded DP).

# Appendix D.

# Existing Multi-Message Shuffle Protocols

# D.1. BC20 [7]

Protocol. In BC20, each user  $u_{i}$  first sends  $x_{i}$  to the shuffler. Then, for each item, user  $u_{i}$  sends one dummy value to the shuffler with probability  $q_{1} \in [\frac{1}{2}, 1)$ .

Function  $g$ . If  $q_{1} = 1 - \frac{200}{\varepsilon^{2}n}\log \frac{4}{\delta}$  and  $\varepsilon \in (0,2]$ , then BC20 provides  $(\varepsilon ,\delta)$ -DP (see Theorem 12 in [7]). Thus,  $\varepsilon$  can be expressed as  $\varepsilon = g(n,\delta)$ , where  $g(n,\delta) = \sqrt{\frac{200\log(4 / \delta)}{(1 - q_1)n}}$ .

Expected  $l_{2}$  Loss. Let  $a_{i,j}$  (resp.  $b_{i,j}$ ) in  $\{0,1\}$  be the number of input (resp. dummy) values of user  $u_{i}$  in the  $j$ -th item. Then, the unbiased estimate  $\hat{f}_{j}$  in [7] is  $\hat{f}_{j} = \frac{1}{n}\sum_{i=1}^{n}(a_{i,j} + b_{i,j}) - q_{1}$ . Since  $q_{1} = 1 - \frac{200}{\varepsilon^{2}n}\log \frac{4}{\delta} \geq \frac{1}{2}$ ,

$$
\mathbb {E} \left[ \sum_ {i = 1} ^ {d} (\hat {f} _ {i} - f _ {i}) ^ {2} \right] = \frac {d n q _ {1} (1 - q _ {1})}{n ^ {2}} \geq \frac {1 0 0 d \log (4 / \delta)}{\varepsilon^ {2} n ^ {2}}.
$$

Communication Cost. Since  $q_{1} \geq \frac{1}{2}$ , we have  $C_{tot} = 2\alpha n(1 + dq_{1}) \geq 2\alpha n(1 + \frac{d}{2})$ .

$G_{\mathbf{MGA}}$ . Assume that each fake user performs the following attack: (i) send one input value for an item randomly selected from target items  $\mathcal{T}$ ; (ii) send a dummy value for each target item in  $\mathcal{T}$ ; (iii) send a dummy value for each non-target item with probability  $q_{1}$ . This attack maximizes the overall gain. Moreover, when  $|\mathcal{T}| \ll d$  or  $n' \ll n$ , the expected number of messages after poisoning is almost the same as that before poisoning, i.e.,  $n(1 + dq_1) + n'(1 + |\mathcal{T}| + (d - |\mathcal{T}|)q_1) \approx (n + n')(1 + dq_1)$ . Thus, this attack can avoid detection based on the number of messages. For  $i \in \mathcal{T}$ , we have

$$
\begin{array}{l} \mathbb {E} [ \hat {f} _ {i} ^ {\prime} ] = \frac {1}{n + n ^ {\prime}} \left(n f _ {i} + n q _ {1} + \frac {n ^ {\prime}}{| \mathcal {T} |} + n ^ {\prime}\right) - q _ {1} \\ = \frac {n}{n + n ^ {\prime}} f _ {i} + \frac {n ^ {\prime}}{n + n ^ {\prime}} \left(\frac {1}{| T |} + 1 - q _ {1}\right). \\ \end{array}
$$

Thus, by using  $\lambda = \frac{n'}{n + n'}$  and  $f_{T} = \sum_{i\in \mathcal{T}}f_{i}$ , we have

$$
G _ {\mathrm {M G A}} = \sum_ {i \in \mathcal {T}} (\mathbb {E} [ \hat {f} _ {i} ^ {\prime} - \hat {f} _ {i} ]) = \lambda (1 - f _ {T} + \frac {2 0 0 | \mathcal {T} |}{\varepsilon^ {2} n} \log \frac {4}{\delta}).
$$

# D.2. CM22 [13]

Protocol. In CM22, each user  $u_{i}$  first maps  $x_{i} \in [d]$  to a vector  $y_{i,1} \in \{0,1\}^{d}$  with a 1 in the  $x_{i}$ -th element and 0's elsewhere. Then, user  $u_{i}$  adds  $\xi \in \mathbb{N}$  dummy values  $y_{i,2}, \ldots, y_{i,\xi+1}$ . Each dummy value is a  $d$ -dim zero vector; i.e.,  $0^{d}$ . User  $u_{i}$  flips each bit of  $y_{i,1}, \ldots, y_{i,\xi+1}$  with probability  $q_{2}$ , where  $q_{2} = \frac{1}{e^{\varepsilon L / 2} + 1} (\leq \frac{1}{2})$  and  $\varepsilon_{L} \in \mathbb{R}_{\geq 0}$ . User  $u_{i}$  sends  $\tilde{y}_{i,1}, \ldots, \tilde{y}_{i,\xi+1}$ , the flipped versions of  $y_{i,1}, \ldots, y_{i,\xi+1}$ , to the shuffler.

Function  $g$ . If  $q_{2}(1 - q_{2}) \geq \frac{33}{5n\xi} \left( \frac{e^{\varepsilon} + 1}{e^{\varepsilon} - 1} \right)^{2} \log \frac{4}{\delta}$ , then CM22 provides  $(\varepsilon, \delta)$ -DP (see Claim III.1 in [13]). Thus,  $\varepsilon$  can be expressed as  $\varepsilon = g(n, \delta)$ , where  $g(n, \delta) = \log \left( 1 + \frac{2}{c_{0} - 1} \right)$  and  $c_{0} = \sqrt{\frac{5n\xi q_{2}(1 - q_{2})}{33\log(4 / \delta)}}$ .

Expected  $l_{2}$  Loss. There are  $n(\xi + 1)$ $d$ -dim vectors in  $\tilde{y}_{1,1}, \ldots, \tilde{y}_{n,\xi + 1}$ . For  $i \in [n(\xi + 1)]$  and  $j \in [d]$ , let  $z_{i,j} \in \{0, 1\}$  be the  $j$ -th element of the  $i$ -th vector. Then, the unbiased estimate  $\hat{f}_j$  in [13] is  $\hat{f}_j = \frac{1}{n(1 - 2q_2)} \left\{ (\sum_{i=1}^{n(\xi + 1)} z_{i,j}) - n(\xi + 1) q_2 \right\}$ . Thus, we have

$$
\mathbb {V} [ \hat {f _ {i}} ] = \frac {1}{n ^ {2} (1 - 2 q _ {2}) ^ {2}} n (\xi + 1) q _ {2} (1 - q _ {2}) = \frac {(\xi + 1) q _ {2} (1 - q _ {2})}{n (1 - 2 q _ {2}) ^ {2}}.
$$

When  $\varepsilon$  is close to 0 (i.e.,  $e^{\varepsilon} \approx \varepsilon + 1$ ), we have  $q_2(1 - q_2) \geq \frac{33}{5n\xi} \left( \frac{e^{\varepsilon} + 1}{e^{\varepsilon} - 1} \right)^2 \log \frac{4}{\delta} \approx \frac{132}{5\varepsilon^2 n\xi} \log \frac{4}{\delta}$ . Thus, we have

$$
\mathbb {E} \left[ \sum_ {i = 1} ^ {d} (\hat {f} _ {i} - f _ {i}) ^ {2} \right] = \frac {d (\xi + 1) q _ {2} (1 - q _ {2})}{n (1 - 2 q _ {2}) ^ {2}} \geq \frac {1 3 2 d \log (4 / \delta)}{5 \varepsilon^ {2} n ^ {2}}.
$$

Communication Cost. When  $\varepsilon$  is close to 0,  $\xi$  can be written as  $\xi \approx \frac{132}{5q_2(1 - q_2)n\varepsilon^2}\log \frac{4}{\delta} \geq \frac{528}{5n\varepsilon^2}\log \frac{4}{\delta}$ . Thus,  $C_{tot} = 2\alpha n(\xi + 1) \geq 2\alpha (n + \frac{528}{5\varepsilon^2}\log \frac{4}{\delta})$ .

$G_{\mathbf{MGA}}$ . Assume that each fake user  $u_{i}$ $(n + 1\leq i\leq n + n^{\prime})$  performs the following attack: (i) send  $\tilde{y}_{i,1}\in \{0,1\} ^d$  such that all elements in  $\mathcal{T}$  are 1's and there are  $dq_{2} - |\mathcal{T}|$  1's in  $[d]\backslash \mathcal{T}$ ; (ii) send  $\tilde{y}_{i,2},\ldots ,\tilde{y}_{i,\xi +1}\in \{0,1\} ^d$  honestly (i.e., flip each bit from 0 with probability  $q_{2}$ ). The expected number of 1's in noisy values  $(= (n + n^{\prime})dq_{2}(\xi +1))$  is the same before and after poisoning. Thus, this attack avoids detection based on the number of 1's or noisy values. The number of messages  $(= (n + n^{\prime})(\xi +1))$  is also the same. For  $j\in \mathcal{T}$ ,

$$
\begin{array}{l} \mathbb {E} [ \hat {f} _ {j} ^ {\prime} ] = \frac {\sum_ {i = 1} ^ {(n + n ^ {\prime}) (\xi + 1)} \mathbb {E} [ z _ {i , j} ] - (n + n ^ {\prime}) (\xi + 1) q _ {2}}{(n + n ^ {\prime}) (1 - 2 q _ {2})} \\ = \frac {n \mathbb {E} [ \hat {f} _ {j} ]}{n + n ^ {\prime}} + \frac {n ^ {\prime} + n ^ {\prime} \xi q _ {2} - n ^ {\prime} (\xi + 1) q _ {2}}{(n + n ^ {\prime}) (1 - 2 q _ {2})} = \frac {n f _ {j}}{n + n ^ {\prime}} + \frac {n ^ {\prime} (1 - q _ {2})}{(n + n ^ {\prime}) (1 - 2 q _ {2})}. \\ \end{array}
$$

Thus, by using  $\lambda = \frac{n'}{n + n'}$  and  $f_{T} = \sum_{i\in \mathcal{T}}f_{i}$ , we have

$$
G _ {\mathrm {M G A}} \geq \frac {\lambda (1 - q _ {2}) | \mathcal {T} |}{1 - 2 q _ {2}} - \lambda f _ {T} \geq \lambda (| \mathcal {T} | - f _ {T}).
$$

The first inequality holds because the above attack may not maximize the overall gain.

# D.3. LWY22 [23]

Protocol. In LWY22, each user  $u_{i}$  first sends  $x_{i}$  to the shuffler. Then, user  $u_{i}$  adds one dummy value randomly selected from  $[d]$  to the shuffler with probability  $q_{3} \in [0,1]$ .

Function  $g$ . If  $q_{3} = \frac{32d\log(2 / \delta)}{\varepsilon^{2}n}$  and  $\varepsilon \in (0,3]$ , then LWY22 provides  $(\varepsilon ,\delta)$ -DP (see Lemma 3.2 in [23]). Thus,  $\varepsilon$  can be expressed as  $\varepsilon = g(n,\delta)$ , where  $g(n,\delta) = \sqrt{\frac{32d\log(2 / \delta)}{q_3n}}$ .

Expected  $l_{2}$  Loss. Let  $a_{i,j}$  (resp.  $b_{i,j}$ ) ∈ {0,1} be the number of input (resp. dummy) values of user  $u_{i}$  in the  $j$ -th item. Then, the unbiased estimate  $\hat{f}_{j}$  in [23] is  $\hat{f}_{j} = \frac{1}{n}\sum_{i=1}^{n}(a_{i,j} + b_{i,j}) - \frac{q_{3}}{d}$ . Since  $q_{3} = \frac{32d\log(2 / \delta)}{\varepsilon^{2}n} \ll d$ ,

$$
\mathbb {E} \left[ \sum_ {i = 1} ^ {d} (\hat {f _ {i}} - f _ {i}) ^ {2} \right] = \frac {d n \frac {q _ {3}}{d} (1 - \frac {q _ {3}}{d})}{n ^ {2}} \approx \frac {3 2 d \log (2 / \delta)}{\varepsilon^ {2} n ^ {2}}.
$$

Communication Cost.  $C_{tot} = 2\alpha n(1 + q_3) = 2\alpha n(1 + \frac{32d\log(2 / \delta)}{\varepsilon^2n}).$

$G_{\mathbf{MGA}}$ . Assume that each fake user performs the following attack: (i) send one input value for an item randomly selected from target items  $\mathcal{T}$ ; (ii) send a dummy value for an item randomly selected from target items  $\mathcal{T}$  with probability  $q_{3}$ . Then, the expected number of messages after poisoning  $(= (n + n')(1 + q_{3}))$  is the same as that before poisoning.

Thus, this attack avoids detection. For  $i\in \mathcal{T}$  , we have

$$
\begin{array}{l} \mathbb {E} [ \hat {f} _ {i} ^ {\prime} ] = \frac {1}{n + n ^ {\prime}} \left(n f _ {i} + \frac {n q _ {3}}{d} + \frac {n ^ {\prime}}{| \mathcal {T} |} + \frac {n ^ {\prime} q _ {3}}{| \mathcal {T} |}\right) - \frac {q _ {3}}{d} \\ = \frac {n}{n + n ^ {\prime}} f _ {i} + \frac {n ^ {\prime}}{n + n ^ {\prime}} \left(\frac {1 + q _ {3}}{| \mathcal {T} |} - \frac {q _ {3}}{d}\right). \\ \end{array}
$$

Thus, by using  $\lambda = \frac{n'}{n + n'}$  and  $f_{T} = \sum_{i\in \mathcal{T}}f_{i}$ , we have

(as the above attack may not maximize the overall gain)

$$
\begin{array}{l} G _ {\mathrm {M G A}} \geq \lambda \sum_ {i \in \mathcal {T}} \left(\frac {1 + q _ {3}}{| \mathcal {T} |} - \frac {q _ {3}}{d} - f _ {i}\right) \\ = \lambda (1 - f _ {T}) + \frac {3 2 \lambda (d - | \mathcal {T} |) \log (2 / \delta)}{\varepsilon^ {2} n}. \\ \end{array}
$$

# Appendix E. Meta-Review

The following meta-review was prepared by the program committee for the 2025 IEEE Symposium on Security and Privacy (S&P) as part of the review process as detailed in the call for papers.

# E.1. Summary

This paper considers an extension of the shuffle model of differential privacy (DP) where the shuffler has two additional abilities: downsampling real records, and generating dummy records (the augmented shuffle model). They propose a general algorithm to compute the relative frequencies of values where no noise is added to individual input records, making the method robust to data poisoning and collusion.

# E.2. Scientific Contributions

- Provides a Valuable Step Forward in an Established Field

# E.3. Reasons for Acceptance

1) This paper provides a valuable step forward in an established field. The shuffle model of DP has seen a lot of interest recently, but existing solutions in the shuffle model have been shown to be vulnerable to data poisoning and to collusion between the data collector and users. This paper introduces an extended shuffle model, where the shuffler is given additional but realistic capabilities. The authors show that, in this extended shuffle model, they are able to design methods that address these shortcomings of shuffle DP, while also improving the utility of the algorithms.

# E.4. Noteworthy Concerns

1) The method introduced in the paper can be hard to scale. The computational complexity scales linearly with the cartesian product of the possible values of all attributes; running the algorithm may be impractical when there are many attributes/attribute values. The method also increases the communication costs to the server in a way that might not be practical in real-world deployments.

2) The utility (i.e., estimated frequencies) depends on the choice of the dummy count distribution  $\mathcal{D}$ ; poor choices of  $\mathcal{D}$  can lead to poor performance in this sense. The authors have provided suggestions as to how this distribution can be chosen.