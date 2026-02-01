# $\mathbf{EPS^{2}}$ : Privacy Preserving Set-Valued Data Analysis in the Shuffle Model

Leixia Wang, Qingqing Ye, Member, IEEE, Haibo Hu, Senior Member, IEEE, and Xiaofeng Meng, Member, IEEE

Abstract—Collecting and analyzing users' set-valued data with privacy-preserving is a common scenario in real life. However, the existing solutions in LDP are not efficient enough, where users perturbing their data locally introduces a large amount of noise. The shuffle model, which adds a shuffler in LDP to shuffle all perturbed values, can amplify privacy, then improve utility. Inspired by this, we study the frequency estimation and top- $k$  frequent item estimation of set-valued data in the shuffle model. To solve the challenges of different item quantities of users and further improve the utility, we combine sampling and shuffling together, and propose the Encoding, Padding, Sampling, and Shuffling framework, i.e.,  $\mathrm{EPS}^2$ . Based on this framework, we propose three protocols for frequency estimation in different application scenarios, then assemble them into multi-phase protocols for the top- $k$  frequent item estimation. Theoretically, we identify all three protocols gain dual privacy amplification from sampling and shuffling. And by setting the size of users' set to 1, we can extend this amplified bound to the single-valued frequency estimation scenario, producing a tighter privacy bound than existing works. Finally, we perform experiments on both synthetic and real-world datasets to demonstrate the effectiveness of our protocols.

Index Terms-Differential privacy, frequency estimation, sampling, shuffling.

# I. INTRODUCTION

THE advent of Big Data technologies and deep neural networks nurtures mass collection of data, most of which are from users. To protect users' privacy, local differential privacy (LDP) has been proposed to perturb data on users' side before being collected [1], [2], [3], [4]. Despite its rigorous privacy guarantee, LDP has been criticized of low data utility especially for complex data types [5], [6], [7], [8], [9], [10], [11], [12], [13], [14], which greatly hinders its wide adoption in real-world collection tasks.

Manuscript received 16 August 2022; revised 8 November 2023; accepted 5 December 2023. Date of publication 11 December 2023; date of current version 27 September 2024. This work was supported by the National Natural Science Foundation of China under Grants 62172423, 62072390, 62102334, 92270123 and 62372122, and in part by the Research Grants Council, Hong Kong SAR, China under Grants 15209922, 15208923 and 15210023. Recommended for acceptance by X. Yi. (Corresponding author: Xiaofeng Meng.)

Leixia Wang and Xiaofeng Meng are with the School of Information, Renmin University of China, Beijing 100872, China (e-mail: leixiawang@ruc.edu.cn; xfmeng@ruc.edu.cn).

Qingqing Ye and Haibo Hu are with the Department of Electrical and Electronic Engineering, The Hong Kong Polytechnic University, Hong Kong (e-mail: qqing.ye@polyu.edu.hk; haibo.hu@polyu.edu.hk).

This article has supplementary downloadable material available at https://doi.org/10.1109/TKDE.2023.3341171, provided by the authors.

Digital Object Identifier 10.1109/TKDE.2023.3341171

The Encode, Shuffle, Analyze model [15], a.k.a., the shuffle model, has been recently proposed to improve LDP's utility. The main idea is to fill the gap between LDP (trust nothing) and traditional differential privacy (trust the curator) [16] by introducing a semi-honest shuffler in the LDP framework. The shuffler collects users' perturbed data, shuffles them to achieve anonymity, and transmits them to the analyzer. Thanks to the shuffling operation, this model can amplify privacy guarantee [17], [18], [19], [20] so that users can gain the same level of privacy for less local perturbation.

However, to date, the shuffle model can only support 1D categorical values for frequency estimation [18], [19], [21], [22], [23], [24], [25], [26], [27], [28], [29], [30], [31] and multidimensional numerical values for mean estimation [27], [32], [33], [34]. In this paper, we will investigate on the set-valued data, where each user has a (variable-sized) set of items with various quantities. Such data type has numerous applications in recommendation, data mining, and IoT domain. Frequency estimation and top- $k$  estimation over this data type have been studied in LDP [35], [36], but their utility are low especially when users' sets are sparse against a large universe of items.

There is a key challenge in estimating the frequencies and finding the top- $k$  frequent items in the shuffle model — the size of each user's set is different and can be as large as the domain size  $m$ . Neither perturbing each user's set as a whole with huge domain size  $2^m$  nor perturbing each item in the domain with privacy budget  $\epsilon / m$  leads to good utility. In LDP, this challenge is often addressed by sampling techniques [35], [36], [37], but in the shuffle model such sampling techniques must work together with shuffling, which poses a new challenge to analyze their combined privacy amplification effect.

To address this, we propose an Encoding, Padding, Sampling, and Shuffle framework, namely  $\mathrm{EPS}^2$ . As shown in Fig. 1, each user's item set is first converted to the same size via encoding or padding, and then some items in the set are sampled to perturb and shuffle. Encoding converts users' sets to  $m$ -bit vectors, which is more suitable for sampling under dense cases, i.e., user item sets are large. Padding fills each user's set to a smaller size, so it is more suitable for sampling under sparse cases.

Based on this, we then devise three protocols for frequency estimation in  $\mathrm{EPS}^2$  framework, which combines with different perturbation strategies, bit perturbation (BP), vectoring perturbation (VP), and adaptive perturbation (AP), namely ESS-BP, PSS-VP, and PSS-AP. ESS-BP utilizes the encoding method, samples several bits from encoded vectors, and perturbs the

![](images/9d9e8f706a3448311bb13983568c7698ea17d7f83ece358acd6497e538e3094a.jpg)  
Fig. 1. Encoding, Padding, Sampling and Shuffling Framework (EPS $^2$ ).

TABLEI PROTOCOL SCENARIOS  

<table><tr><td>Protocols</td><td>Accuracy</td><td>Message #</td><td>Application Scenarios</td></tr><tr><td>ESS-BP</td><td>decrease with m</td><td>O(√m)</td><td>small m (g/m ≈ 37%)</td></tr><tr><td>PSS-VP</td><td rowspan="2">decrease with g</td><td>O(m)</td><td>small m (g/m ≈ 37%)</td></tr><tr><td>PSS-AP</td><td>O(1)</td><td>large m</td></tr></table>

- Message #: the encrypted message number per user.  
-  $m$ : the size of item domain;  $g$ : the typical size of users' item sets.

sampled bits with randomized response (RR). PSS employs the padding strategy and samples several non-binary items. PSS-VP encodes these items to  $m$ -bit vectors and perturbs each bit by RR, producing  $m$  encrypted messages per user. However, when  $m$  is enormous, with 128-bits AES, the passed messages of PSS-VP would cost up to several MB bandwidths per user and up to several TB bandwidths of the analyzer. To reduce this burden, PSS-AP adaptively perturbs these items via Generalized Randomized Response (GRR) [38] or Local Hashing (LH) [38].

To analyze the three protocols' performances, we derive their privacy amplification effects, message complexities, and estimation variances, which have been summarized in Table IV. Based on this, Table I shows the application scenarios of these three protocols in terms of the domain size  $m$  and the typical user set size  $g$ . To further estimate top-  $k$  frequent items, we also extend them into multi-phase protocols PAP-ERR and PAP-AP-PUE.

To sum up, our contributions are as follows:

- This is the first work to explore set-valued data analysis in the shuffle model. Using encoding and padding, we present the  $\mathrm{EPS}^2$  framework and propose three protocols, ESS-BP, PSS-VP, and PSS-AP, with optimized variances.  
- We analyze three protocols' privacy amplification effects from sampling and shuffling. Furthermore, by extending the privacy amplification of PSS-AP, we obtain a tighter bound for GRR in the shuffle model than [19], [20] for the single-valued scenario.  
- We analyze the utility and message complexity of the three protocols theoretically, explore their suitable application scenarios and extend them into multi-phase protocols to handle top- $k$  frequent item estimation.  
- We evaluate our protocols with synthetic and real-world datasets, demonstrating their effectiveness for frequency estimation and top- $k$ -frequent item estimation.

# II. RELATED WORK

The Encode, Shuffle, Analyze framework, also known as the shuffle model, was proposed by Bittau et al. [15] in 2017, aiming to balance the privacy and utility of data collection. Then, a series of theoretical works [17], [18], [19], [20], [39] are proposed to analyze the privacy amplification by shuffling.

Up to now, the research on the shuffle model has concentrated on two types of problems. One is the basic data aggregation tasks, like frequency estimation [18], [19], [21], [22], [23], [24], [25], [26], [27] and sum estimation [28], [29], [30], [31]. The other is machine learning tasks [27], [32], [33], [34], [40], which focus on the aggregation of numerical vectors, aiming to improve the model's privacy and utility.

Here, we focus on frequency estimation in the shuffle model. Cheu et al. [18] and Balle et al. [19] analyze the privacy and utility of Randomized Response (RR) and Generalized Randomized Response (GRR) with shuffling, respectively. Ghazi et al. [21] consider Hadamard Response and Count Min structure with RR in this model, which has a low theoretical error bound but huge communication cost. Erlingsson et al. [22] propose attribute and report fragmentation strategies and apply them to the unary Encoding (UE) mechanism, allowing the shuffler to shuffle each dimension independently to improve utility. Wang et al. [23] further explore and analyze the sketch-based mechanism — Local Hashing (LH) mechanism in the shuffle model, which removes the privacy guarantee's dependence on the domain range  $d$ , leading to a stabilized privacy amplification performance. Unlike the above protocols that satisfy both LDP on the client side and DP on the analyzer side, Balcer and Cheu [24] discard the LDP constraint and propose a multi-message protocol to gain the  $d$ -independent privacy guarantee. Each user in this protocol perturbs his value  $x$  to  $x'$  and submits a vector with length  $x'$ , suffering from a colossal communication cost. To compact the communication cost while keeping low estimation error, Cheu et al. [26] utilize fake users to generate several zero vectors to participate in perturbation and shuffling, optimizing the error and communication cost. Furthermore, Balcer et al. [25] consider the malicious users in the shuffle model and analyze the robust privacy of frequency estimation. However, All of these researches only focus on the case that each user has one discrete value. So far, there is no work to study the set-valued data in the shuffle model.

TABLE II NOTATIONS  

<table><tr><td>Symbols</td><td>Description</td></tr><tr><td>[m]</td><td>the domain {1,2,...,m}</td></tr><tr><td>U,ui</td><td>the set of users and the i-th user</td></tr><tr><td>n</td><td>the number of users, n = |U|</td></tr><tr><td>xi</td><td>the record of ui, which is a subset of [m]</td></tr><tr><td>X ≈ X&#x27;</td><td>the neighbor databases on set-valued data with x̂n ≠ x̂n&#x27;</td></tr><tr><td>X-</td><td>the first n - 1 values in X</td></tr><tr><td>B, B-</td><td>B ∈ {0,1}n (or B- ∈ {0,1}n-1) indicating whether user ui, i ≤ n (or i ≤ n - 1) sends the uniform noise</td></tr><tr><td>Y&#x27;</td><td>the shuffled values</td></tr><tr><td>g</td><td>the typical size of users&#x27; item sets and also the padding length in PSS</td></tr><tr><td>γ</td><td>the probability of outputting randoms in perturbation</td></tr><tr><td>ρ, t</td><td>the sampling ratio and the sampling size</td></tr><tr><td>⊥</td><td>the dummy for padding</td></tr><tr><td>fj, fj</td><td>the truthful frequency and the estimated frequency of vj</td></tr></table>

To study this problem, we review LDP's frequency estimation of set-valued data. Qin et al. [35] firstly study this problem and propose the padding and sampling method and an  $\epsilon$ -splitting based two-phase framework to achieve heavy hitter estimation. Wang et al. [36] further prove the privacy amplification of padding and sampling for GRR and propose a user-splitting based three-phase framework to improve its utility. Ye et al. [5], [9] consider this problem with key-value data, which assumes each user has several key-value pairs. They encode the user's keys to a histogram-based vector and perform RR on each vector dimension. To improve the utility, they propose an iteration mechanism. Gu et al. [37] also solve this problem with key-value data by padding and sampling and prove its privacy amplification. All these frequency estimation paradigms provide a foundation for solving this problem in the shuffle model.

# III. PRELIMINARIES AND PROBLEM DEFINITION

In this section, we present preliminaries on (local) differential privacy, the shuffle model, and privacy amplification. The notations are summarized in Table II.

# A. Differential Privacy

Differential privacy (DP) is a rigorous definition of privacy, pledging that any change of one record would affect little on the output distribution. Let  $\mathbf{X} = (x_{1}, x_{2}, \ldots, x_{n}) \in \mathbb{X}^{n}$  and  $\mathbf{X}' = (x_{1}', x_{2}', \ldots, x_{n}') \in \mathbb{X}^{n}$  are two neighboring databases differing on one record, denoting as  $\mathbf{X} \simeq \mathbf{X}'$ . We define DP as follows [16]. To implement such a DP algorithm, we usually need a trusted curator to process all users' data and add noises on the results.

Definition 1 (Differential Privacy): An algorithm  $\mathcal{P}:\mathbb{X}^n\to$ $\mathbb{Z}$  is  $(\epsilon ,\delta)$  -DP, where  $\epsilon ,\delta >0$  , if and only if for any two neighboring databases  $\mathbf{X}\simeq \mathbf{X}'\in \mathbb{X}^n$  and any output  $z\subseteq \mathbb{Z}$

$$
\Pr [ \mathcal {P} (\mathbf {X}) \in z ] \leq e ^ {\epsilon} \Pr [ \mathcal {P} \left(\mathbf {X} ^ {\prime}\right) \in z ] + \delta \tag {1}
$$

# B. Local Differential Privacy

Local differential privacy (LDP) [1] defines neighboring databases on a pair of users' records  $x \sim x' \in \mathbb{X}$  instead of

![](images/d219653e5e7991d6a4de2f3b5fd6f80d2af6054dce3b38217dcc3ed0a01b8e3c.jpg)  
Fig. 2. Shuffle model.

$\mathbf{X} \sim \mathbf{X}'$ , keeping the indistinguishability of each user's record. In this way, each user can perturb his private record locally without relying on any trusted curator. Generally, we consider pure differential privacy with  $\delta = 0$  in LDP.

Definition 2 (Local Differential Privacy): An algorithm  $\mathcal{R}$  ..  $\mathbb{X}\to \mathbb{Y}$  is  $\epsilon_{l}$  -LDP, where  $\epsilon_l > 0$  , if and only if for any pair of input records  $x,x^{\prime}\in \mathbb{X}$  , any output  $y\in \mathbb{Y}$

$$
\Pr [ \mathcal {R} (x) = y ] \leq e ^ {\epsilon_ {l}} \Pr [ \mathcal {R} \left(x ^ {\prime}\right) = y ] \tag {2}
$$

The LDP mechanism will produce  $O(\sqrt{n})$  error than traditional DP mechanism since heavy perturbation needs to be applied to the data of each user. To fill this flaw, we consider the shuffle model.

# C. The Shuffle Model

As shown in Fig. 2, the shuffle model adds a semi-honest shuffler between users and the analyzer, assuming these three parts will not collude with each other. Specifically, users first perturb their data as LDP and send the encrypted version to the shuffler. The shuffler receives all users' encrypted messages, removes their meta-information (like received times, IP address, etc.), and mixes them up in random order. In this process, the shuffler securely shuffles all users' messages but knows nothing about the content of them due to encryption. Finally, the analyzer collects and decrypts all these messages to compute the desirable statistical results. Here, the secure shuffling with encryption can be implemented according to existing protocols [15], [41], [42], [43].

We formalize the protocol in the shuffle model as follows. We regard all users' values as databases  $\mathbf{X}$ , where each user's data corresponds to a record in  $\mathbf{X}$ .

Definition 3 (The Protocol in the Shuffle Model): Given a local randomization step  $\mathcal{R}:\mathbb{X}\to \mathbb{Y}$ , a uniform random shuffling step  $S:\mathbb{Y}^n\to \mathbb{Y}^n$ , an analysis step  $\mathcal{A}:\mathbb{Y}^n\to \mathbb{Z}$ , the protocol in the shuffle model is  $\mathcal{P} = \mathcal{A}\circ \mathcal{S}\circ \mathcal{R}^n:\mathbb{X}^n\to \mathbb{Z}$ . According to the post-processing property, for any input  $\mathbf{X} = (x_{1},x_{2},\ldots ,x_{n})\in \mathbb{X}^{n}$ , the protocol  $\mathcal{P}$  satisfies  $(\epsilon ,\delta)$ -DP if and only if  $\mathbf{Y}' = S(\mathcal{R}(x_1),\mathcal{R}(x_2),\dots,\mathcal{R}(x_n))$  satisfies  $(\epsilon ,\delta)$ -DP.

The key of the shuffle model to balance privacy and utility is shuffling, which brings a positive effect on privacy and saves unnecessary perturbation. This positive effect, known as privacy amplification, is the focus of this paper. Besides privacy and utility, we also pay attention to the communication cost. Since the messages passed in this model are encrypted, we would like to analyze message complexity, which measures the communicated

message number, and can be converted to the communication cost by multiplying the specific size of ciphertext.

Without loss of generality, when analyzing the privacy of protocol in the shuffle model, we assume the only different record in the neighboring database is the  $n$ -th record, as in [1]. With this assumption, we consider the  $n$ -th user, the owner of this record, as the victim whose privacy data is the target for the analyzer and other potential attackers. Importantly, since we apply the same perturbation  $\mathcal{R}$  to each user, the privacy guarantee for the case where the  $n$ -th user's record differs is also applicable to the case of any other user's record.

# D. LDP Mechanisms

In this subsection, we review three typical LDP mechanisms, which can be extended in the shuffle model. Without loss of generality, we assume  $\mathbb{X} = \{1,2,\dots ,d\}$ , and denote it by  $[d]$ . For convenience, we use  $p^*$  and  $q^*$  to denote the probability that any value  $j$  is perturbed to its own support set or another  $j'$ 's support set respectively, where  $j \neq j'$ .

For the binary case, i.e.,  $d = 2$ , the typical mechanism is Randomized Response (RR) [44]. Each user perturbs his private record  $x_{i}$  to  $y_{i}$  locally according to (3) and sends  $y_{i}$  to the analyzer. When  $p = \frac{e^{\epsilon l}}{e^{\epsilon l} + 1}$ ,  $q = \frac{1}{e^{\epsilon l} + 1}$ ,  $\frac{p}{q} = e^{\epsilon l}$ , this mechanism satisfies  $\epsilon_l$ -LDP. After receiving the perturbed values, the analyzer counts the number of  $j \in [d]$  as  $n_j$ , then estimates the frequency  $f_{j}$  via (4), where  $p^{*} = p$  and  $q^{*} = q$ . The estimated  $\hat{f}_j$  is unbiased, and its variance is (5).

$$
\Pr \left[ y _ {i} = \mathcal {R} \left(x _ {i}\right) \right] = \left\{ \begin{array}{l l} p & \text {i f} y _ {i} = x _ {i} \\ q & \text {i f} y _ {i} \neq x _ {i} \end{array} \right. \tag {3}
$$

$$
\hat {f} _ {j} = \frac {n _ {j} - n q ^ {*}}{n \times \left(p ^ {*} - q ^ {*}\right)} \tag {4}
$$

$$
\operatorname {V a r} \left[ \hat {f} _ {j} \right] = \frac {q ^ {*} \left(1 - q ^ {*}\right)}{n \left(p ^ {*} - q ^ {*}\right) ^ {2}} + \frac {f _ {j} \left(1 - p ^ {*} - q ^ {*}\right)}{n \left(p ^ {*} - q ^ {*}\right)} \tag {5}
$$

For the non-binary case, i.e.,  $d > 2$ , the typical mechanism is Generalized Randomized Response (GRR) [38], which is an extension of RR. Each user perturbs his private record according to (3) with  $p = \frac{e^{\epsilon l}}{e^{\epsilon l} + d - 1}$  and  $q = \frac{1}{e^{\epsilon l} + d - 1}$ . The analyzer estimates the frequency  $f_{j}$  with (4) with  $p^{*} = p$  and  $q^{*} = q$ . The estimated  $\hat{f}_{j}$ , still unbiased, has variance (5) with new  $p^{*}$  and  $q^{*}$ . However, this mechanism suffers from significant variance when  $d$  is large.

Local Hashing (LH) [38] as a sketch-based mechanism is proposed to handle the challenge of large  $d$  in GRR. In this mechanism, each user maps his value  $x_{i}\in [d]$  to  $H_{i}(x_{i})\in [d^{\prime}]$  locally and submits  $\langle H_i,y_i\rangle$ , where  $H_{i}$  is a hash function chosen from a hash family  $[n]$  uniformly, and  $y_{i} = GRR(H_{i}(x_{i}))$ . The privacy of LH is  $\epsilon_l$ -LDP if  $p = \frac{e^{\epsilon_l}}{e^{\epsilon_l} + d' - 1}$  and  $q = \frac{1}{e^{\epsilon_l} + d' - 1}$  for GRR. Then, the analyzer collects all users message  $\mathbf{Y}$  and counts the number of  $j\in [d]$  that  $H_{i}(j)$  supports as  $n_j$ . Using  $n_j$ , he estimates the frequency  $\hat{f}_j$  and its variance by (4) and (5), respectively, where  $p^{*} = p = \frac{e^{\epsilon_l}}{e^{\epsilon_l} + d' - 1}$  and  $q^{*} = \frac{1}{d'} p + \frac{d' - 1}{d'} q = \frac{1}{d'}$ . Although this mechanism reduces a large domain  $[d]$  to a relatively small domain  $[d']$  to reduce the perturbation error, the hash mapping causes additional information loss. [38] shows that

when  $d' = \lceil e^{\epsilon_l} + 1 \rceil$ , this mechanism gets the smallest variance in LDP.

# E. Privacy Amplification: From LDP to DP

The key to applying the LDP mechanisms in the shuffle model is privacy amplification, which benefits from the shuffling step. Concretely, it amplifies the privacy guarantee of LDP with a larger  $\epsilon_{l}$  to that of DP with a smaller  $\epsilon < \epsilon_{l}$ . That means, given a target  $\epsilon$ , users can add less noise locally with a relatively larger  $\epsilon_{l}$ , producing lower variance. In this subsection, we review the existing privacy amplification theorems and a critical proof idea — privacy blanket.

Existing Privacy Amplification Theorems: We list them in Table III, and each of them satisfies both  $\epsilon_{l}$ -LDP and  $(\epsilon, \delta)$ -DP. For the basic GRR mechanism, the two best privacy amplification theorems are Theorem 3.1 in [19] and Corollary 4.2 in [20]. The former has a tighter bound for small  $d$ , and Theorem 3 in [23] of LH with shuffling is derived based on it. The latter has a tighter bound for large  $d$  and is the only one whose privacy bound decreases with  $d$ . In the following sections, we extend the privacy blanket concept introduced in Theorem 3.1 of [19] to establish the privacy amplification achieved by our sampling and shuffling protocols for set-valued data. We briefly review the privacy blanket as follows.

Privacy Blanket: To derive the privacy amplification, Balle et al. [19] decompose each user's output distribution into two parts as (6). The first part is the data-dependent part, where  $\mathbb{1}_x$  represents the distribution that always outputs  $x$ ; the second part is the data-independent part, where  $\mathcal{U}(\mathbb{Y})$  represents a uniform distribution on  $\mathbb{Y} = [d]$ , and  $\gamma$  is the probability of outputting randoms. Given  $n$  users, the uniform noises from the first  $n - 1$  users constitute the privacy blanket. Then, the value of the victim, which is  $x_{n}$  or  $x_{n}^{\prime}$  can be masked by this blanket.

$$
\mathcal {R} (x) = (1 - \gamma) \cdot \mathbb {1} _ {x} + \gamma \cdot \mathcal {U} (\mathbb {Y}) \tag {6}
$$

To establish the privacy blanket, Balle et al. [19] assume the analyzer knows three parts of information: 1) the shuffled output  $\mathbf{Y}'$ , 2) the first  $n - 1$  truthful values  $\mathbf{X}^{-}$ , 3) the vector  $\mathbf{B} \in \{0,1\}^n$  which contains all users' choices about whether he sends a uniform noise or a truthful value. The privacy blanket is constructed by excluding the truthful values in  $\mathbf{X}^{-}$  from  $\mathbf{Y}'$ . As such, the privacy of  $\mathcal{P}'(\mathbf{X}) = \mathcal{A}(\mathbf{X}^{-},\mathbf{B},\mathbf{Y}')$  can be established by quantifying the randomness of this privacy blanket. Due to the post-processing invariance of DP, the privacy of the protocol  $\mathcal{P} = \mathcal{A}(\mathbf{Y}')$  is guaranteed.

# IV. EPS<sup>2</sup> OVERVIEW

In this section, we first present our problem definition, followed by an overview of the Encoding, Padding, Sampling, and Shuffle (EPS $^2$ ) framework and the three possible perturbation protocols in this framework.

# A. Problem Definition

We assume there are  $n$  honest users  $\mathcal{U} = \{u_1, u_2, \dots, u_n\}$ , and  $m$  distinct items in a public domain  $\mathcal{V} = \{v_1, v_2, \dots, v_m\}$ . For

TABLE III PRIVACY AMPLIFICATION THEOREMS OF SHUFFLING  

<table><tr><td>Literature</td><td>Randomizera</td><td>Privacy Bounds (ε)</td><td>Conditions</td></tr><tr><td>[17]</td><td>*b</td><td>12εl√ln(1/δ)/n</td><td>0 &lt; εl &lt; 1/2, 0 &lt; δ &lt; 1/100</td></tr><tr><td>[20]</td><td>*</td><td>ln(1 + eεl-1/eεl+1)(8√eεlln(4/δ)/n + 8eεl/n)</td><td>εl ≤ ln(n/16 ln(4/δ))</td></tr><tr><td>[18]</td><td>RR</td><td>√32ln(4/δ)(eεl+1)/n</td><td>√192ln(4/δ)/n &lt; ε &lt; 1</td></tr><tr><td>[19]</td><td>GRR</td><td>√14ln(2/δ)(eεl+d-1)/n-1</td><td>√14dln(2/δ)/n-1 &lt; ε ≤ 1</td></tr><tr><td>[20]</td><td>GRR</td><td>ln(1 + (eεl-1)(8√(d+1)ln(4/δ)/eεl+d-1)dn + 8(d+1)/dn))</td><td>εl ≤ ln(n/16 ln(4/δ))</td></tr><tr><td>[23]</td><td>LH</td><td>√14ln(2/δ)(eεl+d&#x27;-1)/n-1 with d&#x27; = [ε2(n-1)/42 ln(2/δ) + 2/3]</td><td>√14d&#x27;ln(2/δ)/n-1 &lt; ε ≤ 1</td></tr></table>

a Randomizer: based on different LDP randomizers, we can obtain different privacy amplification via shuffling.  
b*: it means the privacy bound suits any randomizer satisfying  $\epsilon_{l}$ -LDP with shuffling.

convenience, we mark these items as  $\{1,2,\dots,m\}$ , denoted by  $[m]$ . As such, each user possesses a subset  $\mathbf{x}_i \subseteq [m]$ . The problem is for the untrusted analyzer to estimate the frequency  $f_j$ ,  $j \in [m]$  of all items under  $(\epsilon, \delta)$ -DP privacy guarantee, with the presence of a semi-honest shuffler. Furthermore, our protocols satisfy  $\epsilon_l$ -LDP  $(\epsilon_l > \epsilon)$  against any third parties that might access the transmitting data.

# B. EPS² Framework

To estimate the frequency of set-valued data in the shuffle model and overcome its challenges of variable-sized sets, we employ either padding and sampling or encoding and sampling steps to transform users' variable-length sets into fixed-length data structures. This allows us to treat each value in the data structure individually with appropriate privacy budget allocation. As such, we introduce the  $\mathrm{EPS}^2$  framework, incorporating various perturbation mechanisms, which gain distinct privacy amplification effects from both sampling and shuffling and are suitable for various use cases.

The specific EPS $^2$  framework is shown in Fig. 1, and its pseudo-code is shown in Algorithm 1. Initially, the analyzer computes the privacy budget  $\epsilon_0$ , which the local perturbation step will use, from its overall privacy budget  $\epsilon$ , and computing the optimal sampling number  $t$ , then delivers them to users. Each user  $u_i$  first encodes or pads his set to a data structure  $\bar{\mathbf{x}}_i$  of the same size as all others. Then he uniformly samples a subset  $\tilde{\mathbf{x}}_i$  to perturb and sends it to the shuffler, who shuffles all items and sends them to the analyzer to estimate frequencies. For clarity, we have underlined the critical steps in Algorithm 1 of this framework, which can vary for different protocols.

The key idea of this framework is sampling, which not only brings a dual privacy amplification effect on top of shuffling, but also avoids excessive privacy budget splitting among set items. The sampling method is accompanied with encoding or padding. The former does not consider the size diversity of users' sets, and encodes each set into an  $m$ -length bit vector, among which  $t$  items are sampled and perturbed. As such, each item in the domain has the same sampling probability and sampling error. However, in practice, most user sets are relatively small (i.e., the set-valued data are sparse), no more than  $g$  and  $g \ll m$ . The latter pads each user's set to a set with at least  $g$  items, and then samples  $t$  items to perturb. The advantage of padding over encoding is

# Algorithm 1: The Framework  $\mathbf{EPS}^2$

$\triangleright$  Analyzer: Domain  $[m]$ , user number  $n$ , central privacy parameters  $\epsilon, \delta$

1 Pre-compute the to-be-used local privacy budget  $\epsilon_0$  and the optimal  $t$ , then distribute them to users;  
$\triangleright$  User: Set-valued data  $\mathbf{x}_i$ , parameters  $\epsilon_0$  and  $t$  
2 Encode or pad  $\mathbf{x}_i$  to the fixed length  $\bar{\mathbf{x}}_i$ ;  
3 Sample a subset  $\tilde{\mathbf{x}}_i\subseteq \overline{\mathbf{x}}_i$  
4 Perturb each item in  $\tilde{\mathbf{x}}_i$  to  $\mathbf{y_i}$  using BP, VP or AP;  
5 Send  $\mathbf{y}_i$  to the shuffler;

$\triangleright$  Shuffler: Perturbed messages  $\mathbf{Y} = \mathbf{y}_1 \cup \mathbf{y}_2 \cup \dots \cup \mathbf{y}_n$

6 Secure shuffle all items in  $\mathbf{Y}$  uniformly to  $\mathbf{Y}'$ , and send it to the analyzer;

$\triangleright$  Analyzer: Shuffled messages  $\mathbf{Y}^{\prime}$  
7 Collect all items and estimate their frequencies.

that the items possessed by users are more likely to be sampled and thus achieving a smaller sampling error. However, this is at the cost of biased estimation results for the items in those user sets with more than  $g$  items.

# C. Three Perturbation Protocols

Depending on whether encoding or padding is used to unify the user set sizes, the  $\mathrm{EPS}^2$  framework supports three perturbation protocols. When each user set is encoded into an  $m$ -bit binary vector, Randomized Response (RR) is adopted to perturb  $t$  1-bit samples from it, which leads to the ESS protocol with Bit Perturbation, ESS-BP. When each user set is padded to a set of at least  $g$  items,  $t$  non-binary items are sampled. These samples can also be encoded into an  $m$ -bit binary vector and perturb each bit with RR, which leads to the PSS protocol with Vectoring Perturbation, PSS-VP. However, compared with ESS-BP, which perturbs  $t$  bits, this protocol needs to perturb  $m$  bits and transfer them to the shuffler, resulting in a heavy communication burden. To reduce this burden, these  $t$  samples can also be perturbed with GRR and LH adaptively, which leads to the PSS protocol with Adaptive Perturbation, PSS-AP.

In what follows, we introduce the three protocols elaborately (in Sections V to VII) and analyze their privacy amplification effect and utility, respectively. Based on this analysis, we optimize each protocol's sampling number  $t$ . In Section VIII, we

Algorithm 2: ESS-BP.  
$\triangleright$  User  $u_{i}$  : Set  $\mathbf{x}_i$  , sampling size  $t$  , privacy budget  $\epsilon_0$    
1 Encode  $\mathbf{x}_i$  to  $\bar{\mathbf{x}}_i\in \{0,1\} ^m$  .   
2 Sample  $I\subseteq \{1,2,\dots ,m\} ,|I| = t$  uniformly;   
3 for  $j\in I$  do   
4  $y = RR(\bar{x}_{ij},\epsilon_0)$  /RR mechanism with  $\epsilon_0$  .   
5 Append tuple  $<  j,y^{\prime}>$  to  $\mathbf{y_i}$  ..   
6 Send  $\mathbf{y_i}$  to the shuffler ;   
 $\triangleright$  Analyzer: Shuffled messages  $\mathbf{Y}'$    
7 for  $j\gets 1$  to m do   
8 Count  $<  j,1 > , <   j,0>$  in  $\mathbf{Y}'$  as  $n_j^{(1)},n_j^{(0)}$  .   
9 Let  $n_j^{(s)} = n_j^{(1)} + n_j^{(0)}$  , calculate the frequency  $\hat{f}_j = \frac{n_j^{(1)}(e^{\epsilon_0} + 1)}{n_j^{(s)}(e^{\epsilon_0} - 1)} -\frac{1}{e^{\epsilon_0} - 1}$  for  $j\in [m]$  .   
10 Clip  $\hat{f}_j$  to [0,1] ;

summarize these protocols' distinct application scenarios and extend them to top- $k$  frequent item estimation.

# V. ESS-BP

In this section, we propose ESS-BP, the Encoding, Sampling, and Shuffling protocol with Bit Perturbation, in Algorithm 2. Since  $|\mathbf{x}_i| \leq m$ , we encode each user's set  $\mathbf{x}_i$  into a bit vector  $\bar{\mathbf{x}}_i$  with length  $m$ , where  $\bar{x}_{ij} = 1$  if  $j \in \mathbf{x}_i$ , and  $\bar{x}_{ij} = 0$  otherwise. After that, we sample  $t$  bits from the vector  $\bar{\mathbf{x}}_i$  and perturb with RR. Because any change of  $\mathbf{x}_i$  will influence at most  $2t$  bits, we assign  $\epsilon / 2t$  for each dimension. Here, the sampling avoids splitting the privacy budget into  $m$  pieces and arises additional privacy amplification.

In ESS-BP, there are two challenging issues. One is analyzing the complicated privacy amplification from sampling and shuffling, and the other is choosing sampling size  $t$ . For the first issue, even though we know the existing privacy amplification theorems of uniform sub-sampling and shuffling, we can not apply them directly. One reason is that our sampling is not uniform for bits in each dimension of aggregated vectors. The other is that the current privacy amplification of shuffling relies on a fixed input size  $n$ , while the number of our sampled bits for each  $j \in [d]$  is a variable.

As follows, we first analyze the privacy amplification for ESS-BP. Then, we analyze the utility of this protocol and discuss the choice of sampling size  $t$ .

# A. Privacy Amplification

We present the privacy amplification of ESS-BP in Theorem 1. Significantly, this theorem shows that when the sample size  $t$  is between 1 and  $2m/3$ , the sampling operation can amplify privacy around  $t/m$  times in addition to the amplified privacy of shuffling. Moreover, unlike the existing theorems shown in Table IV, which only work for  $\epsilon$  in a fixed range, around [0,1], our privacy amplification theorem can apply to arbitrary  $\epsilon$  by

TABLE IV SUMMARY OF PROTOCOLS  

<table><tr><td>Protocols</td><td>Amplified Privacy Bound</td><td>Message Complexitya</td><td>Variance</td></tr><tr><td>ESS-BP</td><td>O(e^εl/2t/n^{1/2}m^{1/2})</td><td>O(√m)</td><td>O(m/εn^2)</td></tr><tr><td>PSS-VP</td><td>O(e^εl/2t^3/2n^{1/2}g)</td><td>m</td><td>O(g/εn^2)</td></tr><tr><td>PSS-AP</td><td>O(e^εl/2t/n^{1/2}·min{√e^εl/m, t/g})</td><td>O(1)</td><td>O(g^2/εn^2)</td></tr></table>

a the message number sent by each user.

tuning the sampling size  $t$ , where the constraint boundaries of  $\epsilon$  vary with sampling size  $t$ .

Theorem 1: Let  $\alpha = 14\ln (4t^2 /m\delta) / (n - 1)$ , for any  $n > 0$ ,  $1\leq t\leq 2m / 3,\epsilon \leq 2t\ln (t(e - 1) / m + 1)$  and  $\delta \leq 0.58t^{2} / m$  ESS-BP satisfies  $(\epsilon ,\delta)$ -DP in central and  $\epsilon_{l}$ -LDP in local, where  $\epsilon_{l} = 2t\epsilon_{0}$  and

$$
\epsilon = 2 t \ln \left(\frac {t}{m} \cdot \frac {e ^ {\epsilon_ {0}} - 1}{e ^ {\epsilon_ {0}} + 1} \cdot \left(e ^ {\tilde {\epsilon}} - 1\right) + 1\right), \tilde {\epsilon} = \sqrt {\frac {m}{t} \left(e ^ {\epsilon_ {0}} + 1\right) \alpha}.
$$

In the following, we outline the proof idea of this theorem and refer to the complete proof in Appendix A, available online. We examine the privacy amplification of ESS-BP by examining the privacy of each dimension of the encoded vectors. This approach is reasonable due to two facts. One is that the analyzer calculates the frequency of each dimension independently. The other is that the uniform shuffling of all tuples  $\langle j, b' \rangle$  with dimensional labels is equivalent to the independently uniform shuffling of all users' bits on each dimension.

To address the challenge posed by varying sampled user numbers on each dimension, we introduce the concept of sampled privacy blanket. In contrast to the traditional privacy blanket, we assume that the analyzer possesses knowledge of the indicator  $\mathbf{B}_S^- \in \{0,1\}^{n - 1}$  rather than the vector  $\mathbf{B}$ , where  $\mathbf{B}_{Si}^{-} = 1$  signifies a user is sampled and submits his truthful value, otherwise  $\mathbf{B}_{Si}^{-} = 0$ . Consequently, the analyzer can derive the sampled privacy blanket by excluding  $\mathbf{X}^{-}$  from  $\mathbf{Y}'$ . The size of this sampled privacy blanket follows a binomial distribution with an expected value of  $(n - 1)\rho \gamma$ , where  $\rho = \binom{m - 1}{t - 1} / \binom{m}{t} = \frac{t}{m}$  represents the sampling ratio on each dimension, and  $\gamma = \frac{2}{e^{\epsilon_0} + 1}$  denotes the probability of reporting a random value in  $\{0,1\}$  according to the RR mechanism. Similar to the approach in [19], we establish the privacy bound for each dimension by assessing the randomness of the sampled privacy blanket. Furthermore, considering at most  $2t$  dimensions that may differ, we derive Theorem 1, wherein a naive  $t$ -wise composition suffices, given that our typical value for  $t$  is relatively small.

Furthermore, we show Corollary 1 as follows, which computes  $\epsilon_0$  used on the user side according to Theorem 1.

Corollary 1: For any  $n > 0$ ,  $1 \leq t \leq 2m/3$ ,  $\epsilon \leq 2t\ln(t(e-1)/m+1)$  and  $\delta \leq 0.58t^2/m$ , let  $\alpha = 14\ln(4t^2/m\delta)/(n-1)$ ,  $\beta = (e^{\epsilon/2t} - 1)m/(e-1)t$ , ESS-BP satisfies  $(\epsilon, \delta)$ -DP providing  $\epsilon_0 = \ln(\max\{\frac{\beta^2t}{2\alpha m} + \frac{\beta t\sqrt{\beta^2 + 8\alpha m/t}}{2\alpha m} + 1, \frac{t\ln^2(m(e^{\epsilon/2t} - 1)/t+1)}{m\alpha} - 1\})$ .

![](images/38f37a54b725472d6abb96e8b4a142f7df45acdf0382838d9c8022ad94a2571c.jpg)  
Fig. 3.  $\operatorname{Var}[\hat{f}_j]$  with respect to  $t$  and  $m$  (We set  $n = 10^6$ ,  $\epsilon = 0.5$  and  $\delta = 10^{-8}$ .)

# B. Utility Analysis

We analyze the utility of ESS in Theorem 2. Due to the space limitation, we show the proof in Appendix A, available online. This theorem shows that our protocol is unbiased for frequency estimation of set-valued data. Note that we use  $\epsilon_0$  instead of  $\epsilon$  for variance, where the expression about  $\epsilon$  can be derived by taking the expression of  $\epsilon_0$  in Corollary 1.

Theorem 2: ESS-BP is an unbiased estimator, i.e.,  $\mathbb{E}[\hat{f}_j] = f_j$ , and the variance of it is  $\mathrm{Var}_{\mathrm{ESS - BP}}[\hat{f}_j] = \frac{(n - 1)tm + m^2}{(e^\epsilon 0 - 1)^2n^2t^2}$ .

# C. The Choice of Sampling Size  $t$

Through analysis, we find that the sampling size  $t$  has two opposite effects on the variance. More samples lead to minor sampling errors but cause excessive  $\epsilon$  splitting and diminish privacy amplification benefits. However, the variance, a transcendental function of  $t$ , is intractable to minimize directly. Alternatively, we plot the variance in Fig. 3 to find the optimal  $t$ . To take advantage of the privacy amplification, we only plot it with  $t$  satisfying  $\epsilon \leq 2t\ln \left(\frac{t}{m} (e - 1) + 1\right)$ . The figure shows that whatever  $m$  is, we get the minimal variance on the smallest  $t$ . Then, we shift our focus to calculate this smallest  $t$ , which is subject to the condition  $\epsilon \leq 2t\ln (t(e - 1) / m + 1)$ . Because  $\epsilon / 2t \leq e^{\frac{\epsilon}{2t}} - 1 \leq t(e - 1) / m$ , we have  $t \geq \sqrt{\epsilon m / (2(e - 1))}$ . So, the approximate optimal choice of  $t$  is  $\lceil \sqrt{\epsilon m / (2(e - 1))} \rceil$ .

# VI. PSS-VP

In this section, we propose PSS-VP. Firstly, we present the Padding, Sampling, and Shuffling (PSS) approach based on  $\mathrm{EPS}^2$ . In many practical scenarios, users' item quantities often follow a long-tailed distribution, with most users having no more than  $g$  items, where  $g \ll m$ . To avoid sampling too many invalid values from the domain  $[d]$ , each user  $u_i \in \mathcal{U}$  with  $|\mathbf{x}_i| < g$  first pads set  $\mathbf{x}_i$  with  $g - |\mathbf{x}_i|$  dummy items. Subsequently, each one randomly samples  $t$  items  $\tilde{\mathbf{x}}_i$  from  $\mathbf{x}_i$  to perturb and shuffle, where  $\tilde{\mathbf{x}}_i \subseteq [d] \cup \{\bot\}$ . Here,  $g$  as a typical size of users' item sets is a critical parameter. A small  $g$  allows users to sample their items with great probabilities, but the items that appeared in  $\mathbf{x}_i$  having more than  $g$  items will be under-estimated. Referring to the padding and sampling [35], [36], [37] in LDP, we usually

Algorithm 3: PSS-VP.  
$\triangleright$  User  $u_{i}$  : Set  $\mathbf{x}_i$  parameters  $m,g,t$  and  $\epsilon_0$    
1 Let  $\Delta = \max \{g,|\mathbf{x}_i|\} -|\mathbf{x}_i|$    
2 Pad  $\Delta$  dummies  $\perp$  to  $\mathbf{x}_i$  and sample  $t$  items  $\tilde{\mathbf{x}}_i$  .   
3 for  $j\in [m]$  do   
4 if  $j\in \tilde{\mathbf{x}}_i$  then   
5  $\begin{array}{rlr}{|} & {y_{ij} = \langle j,RR(1,\epsilon_0)\rangle / / RR\text{with}\epsilon_0;}\\ {\mathrm{else}}\\ {\big{\lfloor}y_{ij} = \langle j,RR(0,\epsilon_0)\rangle ;} \end{array}$    
6   
7   
8 Send  $\mathbf{y}_i$  to the shuffler;   
 $\triangleright$  Analyzer: Shuffled messages  $\mathbf{Y}'$    
9 Count  $\langle j,1\rangle$  as  $n_j$  , calculate the frequency.  $\hat{f}_j = \frac{g}{t}\times \left(\frac{n_j(e^{\epsilon_0} + 1)}{n(e^{\epsilon_0} - 1)} -\frac{1}{e^{\epsilon_0} - 1}\right)$  for  $j\in [m]$    
10 Clip  $\hat{f}_j$  to [0,1].

set  $g$  as the 90-percentile or the average value of users' item quantities.

Our PSS approach has two critical differences with the padding and sampling in LDP [35], [36]. Firstly, we leverage both sampling and shuffling for enhanced privacy amplification, surpassing the privacy gains achievable through sampling alone. Secondly, we allow each user to sample  $t$  items instead of just one, where  $t$  will be optimized later, enhancing utility benefits.

Based on this, we propose PSS with Vector Perturbation (PSS-VP) protocol in Algorithm 3. Here, users encode sampled items into an  $m$ -bit binary vector, setting the  $j$ -th bit to 1 for each  $j \in \tilde{\mathbf{x}}_i$ , filling others as  $0$  s. The sampled dummy  $\bot$  is represented as an all-zero vector, so that does not affect the final result. After encoding, users perturb each bit in vectors by the RR mechanism. Instead of transmitting the whole vectors, users send each perturbed bit along with its dimension label  $j$  separately. Then, the shuffler can thoroughly mix all users' messages and cut the correlation between dimensions, facilitating privacy amplification benefits.

The challenge of PSS-VP is how to analyze its privacy amplification and find the optimal  $t$  to minimize the variance. As for the first challenge, unlike ESS-BP, PSS-VP has a constant  $n$  submitted bits for each dimension  $j$ , enabling the use of existing privacy amplification theorems. However, the sampling is still non-uniform, which is non-trivial to prove the additional privacy amplification of sampling over shuffling. We explore them as follows.

# A. Privacy Amplification

We present the privacy amplification of PSS-VP in Theorem 3, where sampling enhances privacy by a factor of  $t / g$ , in addition to the privacy amplification achieved through shuffling. This privacy amplification theorem is similar to ESS-BP's but with a higher sampling ratio and a greater number of participating users. Besides, comparing to the combination of the general privacy amplification theorem of shuffling [2] and the LDP privacy amplification with sampling [23], which can also introduce dual privacy amplification from shuffling and sampling on each dimension, our amplified privacy bound is always tighter within

the range  $\epsilon \leq 2t\ln (t / g\cdot (e - 1)\cdot (1 - 2\alpha^{\prime}) + 1)$ . Furthermore, the sampling size  $t$  allows us to apply our theorem to arbitrary values of  $\epsilon$ , whose constraint boundaries are related to  $t$ .

Theorem 3: Let  $\alpha' = 14\ln(4t^2/g\delta)/(n-1)$ , for any  $n > 0$ ,  $1 \leq t \leq g$ ,  $\epsilon \leq 2t\ln(t/g \cdot (e-1) \cdot (1 - 2\alpha') + 1)$  and  $\delta \leq 0.58t^2/g$ , PSS-VP satisfies  $(\epsilon, \delta)$ -DP in central and  $\epsilon_l$ -LDP in local, where  $\epsilon_l = 2t\epsilon_0$  and

$$
\epsilon = 2 t \ln \left(\frac {t}{g} \cdot \frac {e ^ {\epsilon_ {0}} - 1}{e ^ {\epsilon} + 1} \cdot (e ^ {\tilde {\epsilon}} - 1) + 1\right), \tilde {\epsilon} = \sqrt {\alpha^ {\prime} (e ^ {\epsilon_ {0}} + 1)}.
$$

We provide an overview of the proof idea for this theorem, with the detailed proof available in Appendix B, available online. Since we fully perturb and shuffle all bits with labels among users, we can independently analyze the privacy of the shuffled bits for each dimension  $j \in [m]$ . Without loss of generality, we consider the  $n$ -th user's values to be distinct in the neighboring database, i.e.,  $\mathbf{x}_n \neq \mathbf{x}_n'$ . For a specific dimension  $j \in [m]$ , if the value  $j$  does not belong to either  $\mathbf{x}_n$  or  $\mathbf{x}_n'$ , or belongs to both  $\mathbf{x}_n$  and  $\mathbf{x}_n'$ , the encoded bit for neighboring databases are identical, no privacy leakage. However, if  $j \in \mathbf{x}_n$  but  $j \notin \mathbf{x}_n'$ , when  $j$  is sampled and the actual value is picked during perturbation, the outputted bits are 1 for  $\mathbf{x}_n$  and 0 for  $\mathbf{x}_n'$ . In this case, the  $n$ -th encoded bits differ, and this privacy can be bounded by  $(\tilde{\epsilon}, \tilde{\delta})$ -DP, as Theorem 3.1 presented in [19]. This situation only arises with a probability of  $\rho \cdot (1 - \gamma) \leq \binom{g-1}{t-1} / \binom{g}{t} \cdot (e^{\epsilon_0} - 1) / (e^{\epsilon_0} + 1) = t/g \cdot (e^{\epsilon_0} - 1) / (e^{\epsilon_0} + 1)$ . By considering the maximum value of the sampling probability, we can amplify  $\tilde{\epsilon}$  approximately  $t/g$  times. Lastly, considering that any change of each user's item set will change at most  $2t$  bits in the encoded vector, we compose the privacy bound for each dimension  $j$  to derive Theorem 3.

To compute  $\epsilon_0$  used in Algorithm 3, we derive Corollary 2.

Corollary 2: For any  $n > 0$ ,  $1 \leq t \leq g$ ,  $\epsilon \leq 2t \ln (t(e - 1) / g + 1)$  and  $\delta \leq 0.58t^2 / g$ , let  $\alpha' = 14 \ln (4t^2 / g\delta) / (n - 1)$  and  $\beta' = (e^{\epsilon / 2t} - 1)g / (e - 1)t$ , ESS-BP satisfies  $(\epsilon, \delta)$ -DP providing

$$
\epsilon_ {0} = \ln (\max \{\frac {\beta^ {\prime 2}}{2 \alpha^ {\prime}} + \frac {\beta^ {\prime} \sqrt {\beta^ {\prime 2} + 8 \alpha^ {\prime}}}{2 \alpha^ {\prime}} + 1, \frac {\ln^ {2} (g (e ^ {\epsilon / 2 t} - 1) / t + 1)}{\alpha^ {\prime}} - 1 \}).
$$

# B. Utility Analysis

We analyze the utility of PSS-VP in Theorem 4 and provide the proof in Appendix B, available online. This protocol introduces additional bias when  $g < \max \{|X_i| | 1 \leq i \leq n\}$ , but exhibits relatively small variance when  $g \ll m$ . For simplicity, we use  $\epsilon_0$  in the variance expression. The expression of the variance of  $\epsilon$  can be derived according to Corollary 2.

Theorem 4: When the padding size  $g \geq \max \{|X_i| | 1 \leq i \leq n\}$ , PSS-VP is unbiased, and the variance is

$$
\mathrm {V a r} _ {\mathrm {P S S - V P}} [ \hat {f} _ {j} ] = \frac {f _ {j}}{n} \cdot \left(\frac {g}{t} - 1\right) + \frac {g ^ {2} e ^ {\epsilon_ {0}}}{n t ^ {2} (e ^ {\epsilon_ {0}} - 1) ^ {2}}.
$$

# C. The Choice of Sampling Size  $t$

In PSS-VP, a large  $t$  leads to a weaker privacy amplification benefit and also a reduced sampling error. Similar to the approach discussed in Section V-C, we determine the optimal  $t$  by exploring its function image, discovering that the variance reaches its minimum when  $t$  approaches its lower bound. Since  $\epsilon / 2t \leq e^{\frac{\epsilon}{2t}} - 1 \leq t(e - 1) / g$ , we get  $t \geq \sqrt{\epsilon g / (2(e - 1))}$ . The approximate optimal  $t$  is  $\lceil \sqrt{\epsilon g / (2(e - 1))} \rceil$ . Additionally, considering that the effective range of  $\epsilon$  in the combined privacy

Algorithm 4: PSS-AP.  
$\triangleright$  Analyzer: Data parameters  $m$  and  $g$  privacy budget  $\epsilon$   
1 Compute the optimal  $t$  numerically;  
2 Set  $\alpha = 14\ln (2t / \delta) / (n - 1)$ ,  $d' = \lfloor (e - e^{\epsilon / t}) / \alpha (e - 1) \rfloor$ ;  
3 if  $m + 1 \leq d'$  or  $\mathrm{Var}_{\mathrm{PSS - GRR}} < \mathrm{Var}_{\mathrm{PSS - LH}}$  then  
4 Set  $\mathcal{R}$  as GRR;  
5 else  
6 Set  $\mathcal{R}$  as LH;  
7 Compute  $\epsilon_0$  and distribute these parameters to users;  
 $\triangleright$  User  $u_i$ : Set  $\mathbf{x}_i$ , parameters  $g, t, \epsilon_0$  and  $\mathcal{R}$   
8 Let  $\Delta = \max \{g, |\mathbf{x}_i|\} - |\mathbf{x}_i|$ ;  
9 Pad  $\Delta$  dummies  $\perp$  to  $\mathbf{x}_i$  and sample  $t$  items  $\tilde{\mathbf{x}}_i$ ;  
10 for  $1 \leq j \leq t$  do  
11  $\underline{y}_{ij} = \mathcal{R}(\tilde{x}_i; \epsilon_0)$  with domain size  $d$  or  $d'$ ;  
12 Send  $\mathbf{y}_i$  to the shuffler;  
 $\triangleright$  Analyzer: Shuffled messages  $\mathbf{Y}'$   
13 Count the number of  $j$  that  $y \in \mathbf{Y}'$  supports as  $n_j$ ;  
14 Calculate  $\hat{f}_j = \frac{g}{t} \times \left( \frac{n_j}{n(p^* - q^*)} - \frac{q^*}{p^* - q^*} \right)$  for  $j \in [m]$ , where  $p^*$  and  $q^*$  of GRR or LH shown in Section 3.4;  
15 Clip  $\hat{f}_j$  to [0, 1];

amplification of shuffling [20] and LDP privacy amplification of sampling [36] is slightly larger than ours, it's also possible to use this combined privacy bound with a smaller  $t$  for some extremely large  $\epsilon$ . This  $t \leq \lceil \sqrt{\epsilon g / (2(e - 1))} \rceil$  can be determined through numerical search. We then compare its best variance with ours to choose a better one.

# VII. PSS-AP

In this section, we present the PSS-AP protocol, which employs either GRR or LH to perturb the sampled data after padding and sampling. Because GRR and LH have different performances across varying domain sizes, we propose the adaptive perturbation strategy, dynamically choosing the perturbation mechanism with minimal estimation variance. In contrast to the ESS-BP and PSS-VP protocols, GRR and LH do not rely on binary encoding but use the data directly. They transmit a constant number of perturbed values, resulting in a constant message complexity.

The detail of PSS-AP is shown in Algorithm 4. In this protocol, we expand the padded domain to  $[m] \cup \{\bot\}$ , denoted as  $[m + 1]$ , where the  $(m + 1)$ -th item refers to  $\bot$ . At the analyzer's end, the focus is solely on estimating the frequency of values within the domain  $[m]$ , while disregarding the  $(m + 1)$ -th item. The padded value  $\bot$  only influences the effectiveness of privacy amplification. By referring to the condition outlined in line 3 of Algorithm 4, we can opt for either GRR or LH as the perturbation method. For convenience, we denote the padded domain size  $m + 1$  as  $d$ .

This protocol's key challenges include analyzing the privacy amplification bound, determining the adaptive condition of choosing GRR or LH and optimizing the sampling size  $t$ . Unlike preceding protocols, PSS-AP does not always achieve dual privacy amplification through sampling and shuffling. PSS

with GRR (referred to as PSS-GRR) can attain this benefit, but PSS with LH (referred to as PSS-LH) solely gains that of shuffling. The main challenges in such privacy analysis arise from the non-uniform sampling across users and the domain's influence on privacy amplification.

In the following text, we delve into the analysis of the privacy and utility aspects of PSS-GRR and PSS-LH, respectively. Based on these analyses, we determine the adaptive condition for assembling PSS-AP and establish the criteria for selecting the appropriate value of  $t$ .

# A. Privacy Amplification

In this subsection, we conduct separate privacy amplification analyses for PSS-GRR and PSS-LH. Additionally, we extend our analysis to the single-valued case, which can be viewed as an enhancement of the privacy blanket.

1) Privacy Amplification of PSS-GRR: PSS-GRR gains dual privacy amplification from shuffling and sampling, which is represented by the minimum value between Theorem 5 and Theorem 6, denoted as  $\epsilon = \min\{\epsilon_D, \epsilon_S\}$ . The derived privacy bound is influenced either by the sampling ratio during sampling or the domain size during shuffling, but not gaining the benefits from both aspects simultaneously. Specifically, from the perspective of sampled privacy blanket, we can establish its privacy amplification as described in Theorem 5. This amplification becomes tighter with an increasing domain size  $d$  but remains independent of sampling. The benefits about  $d$  stem from the amplified factor  $(e^{\epsilon_0} - 1) / (e^{\epsilon_0} + d - 1)$ , representing the probability that a user sends a truthful value rather than a random one. It's worth noting that since  $\epsilon \leq t \ln((e - 1)(1 - \alpha''d) + 1)$ , this theorem only works with the domain size satisfying  $d \leq (e - e^{\epsilon / t}) / \alpha''(e - 1)$ . Alternatively, we can view the sampling and GRR perturbation for each user as a complete LDP mechanism with amplified privacy from sampling, as proven in [36]. Then, from the perspective of hiding among clones [20], we can apply the general privacy amplification bound [20] to this LDP mechanism, as shown in Theorem 6. In this case, PSS-GRR gains privacy amplification of sampling.

Theorem 5: Let  $\alpha'' = 14\ln(2t/\delta)/(n-1)$ , for any  $d > 0$ ,  $n > 0$ ,  $\delta \leq 0.29t$  and  $\epsilon \leq t\ln((e-1)(1-\alpha''d)+1)$ , PSS-GRR satisfies  $(\epsilon_D, \delta)$ -DP in central and  $\epsilon_l$ -LDP in local, where  $\epsilon_l = t\epsilon_0$  and

$$
\epsilon_ {D} = t \ln \left(\frac {e ^ {\epsilon_ {0}} - 1}{e ^ {\epsilon_ {0}} + d - 1} \left(\exp \left(\sqrt {(e ^ {\epsilon_ {0}} + d - 1) \alpha^ {\prime \prime}}\right) - 1\right) + 1\right).
$$

Theorem 6: For any  $\epsilon \leq t\ln (1 + (n - 16\ln (4t / \delta)) / (n + 16\ln (4t / \delta))\cdot (2 + 1 / (2\ln (4t / \delta)))$  and  $\delta >0$ , PSS-GRR satisfies  $(\epsilon_{D},\delta)$ -DP in central and  $\epsilon_l$ -LDP in local, where  $\epsilon_{l} = t\epsilon_{0}$  and

$$
\epsilon_ {S} = t \ln \left(1 + \frac {8 \left(e ^ {\epsilon_ {1}} - 1\right)}{e ^ {\epsilon_ {1}} + 1} \left(\sqrt {\frac {e ^ {\epsilon_ {1}} \ln (4 t / \delta)}{n}} + \frac {e ^ {\epsilon_ {1}}}{n}\right)\right),
$$

$$
\epsilon_ {1} = \ln \left(\frac {t}{g} (e ^ {\epsilon_ {0}} - 1) + 1\right).
$$

We focus our attention on proving Theorem 5, while Theorem 6 is a composition of existing theorems. Here, we offer an intuitive overview of the proof, with detailed derivations available in Appendix C, available online. In the worst case, where the  $n$ -th users' values are entirely different in neighboring databases, i.e.,  $\mathbf{x}_n \neq \mathbf{x}_n'$ , the  $n$ -th user will always sample distinct private values from  $\mathbf{x}_n$  and  $\mathbf{x}_n'$ . Privacy is naturally preserved if these sampled values are not picked again during perturbation; otherwise, privacy can only be guaranteed by the mask created from other users' randomness. Throughout this process, sampling has no influence to the final privacy bound; only the perturbation affects the final result. Consequently, following the proof concept of the sampled privacy blanket, we can complete this proof.

Further, when  $\epsilon$  is given, to compute  $\epsilon_0$  used in GRR perturbation according to Theorem 5, we derive Corollary 3 with proof in Appendix C, available online. Since this corollary only holds when  $\epsilon \leq t\ln ((e - 1)(1 - \alpha^{\prime \prime}d) + 1)$ . For a large  $\epsilon$  beyond this constraint, we use  $\epsilon_0 = \max \{\ln (1 / \alpha^{\prime \prime} - d + 1),\epsilon /t\}$ .

Corollary 3: Let  $\alpha'' = 14\ln(2t/g\delta)/(n-1)$ ,  $\beta'' = (e^{\epsilon/t} - 1)/(e-1)$ , for any  $n > 0$ ,  $\delta \leq 0.29t$  and  $0 < \epsilon \leq t\ln((e-1)(1 - \alpha''d) + 1)$ . PSS-GRR is  $(\epsilon, \delta)$ -DP, if the perturbation step GRR for each sampled value is  $\epsilon_0$ -LDP, where  $\epsilon_0 = \ln(\max\{\frac{\beta''^2}{2\alpha''} + \frac{\beta''^2}{2\alpha''}\sqrt{\beta''^2 + 4\alpha''d}, \frac{\epsilon^2}{\alpha''t^2} - d\}$

2) Privacy Amplification of PSS-LH: The potential loss escalation in GRR with a growing  $d$  and the domain size constraint for privacy amplification in PSS-GRR restricts its applicability in scenarios with significantly large domain sizes. To tackle this challenge, we introduce PSS-LH, where users perturb each sampled value to a smaller output range  $[d']$  ( $d' < d$ ) using the LH mechanism. Similar to PSS-GRR, this protocol maintains a constant communication cost, with each user transmitting  $t$  messages, where each message can pack a perturbed value and a hash seed [45].

However, unlike PSS-GRR, PSS-LH only gains privacy amplification from shuffling but not sampling. Theorem 6 including the privacy amplification from sampling no longer applies to PSS-LH, as LH mechanism with sampling has been proven to offer no privacy amplification in LDP [36]. Our Theorem 6 remains applicable by replacing the domain size  $d$  with a new hashed domain size  $d'$ . Additionally, because the hash seeds are transmitted alongside the perturbed values to the shuffler and analyzer, the hash operation only compresses the perturbation space without introducing additional randomness. Consequently, the hashing operation in PSS-LH cannot achieve additional privacy amplification compared to PSS-GRR [23].

3) Improvement of Privacy Blanket: By setting the user's item set size and the sampling size to  $1(g = t = 1)$ , our privacy amplification extends seamlessly to the single-valued data scenario. Remarkably, our privacy bound (Theorem 5) is tighter than the existing bounds in [19], [20], [23] for both basic GRR and LH mechanisms within the shuffle model, and is progressively tighter as the domain size increases. Notably, under this scenario, our privacy bound showcases a similar enhancement to the findings presented in [39]. However, our approach derives such bound using a novel sampling method that leads to a closed-form result, while [39] can only produce a numerical result.

Our closed-form bound provides a clear advantage, especially in optimizing protocol parameters like the hashed domain  $d'$  in PSS-LH. Unlike numerical bounds that heavily depend on experiments, our approach offers a transparent expression of privacy and errors, streamlining parameter optimization.

# B. Utility Analysis

We analyze the utility of PSS-AP in Theorem 7, presenting the variance when using GRR or LH as perturbation mechanisms, respectively. In general, PSS-AP is biased with small variance. Only when  $g$  is larger than the maximum size of the item set across all users (i.e.,  $g \geq \max \{|X_i| \mid 1 \leq i \leq n\}$ ) can this bias be eliminated. Due to the space limitation, we offer detailed proof in Appendix C, available online. It's important to note that for brevity, we directly employ  $\epsilon_0$  in the variance expression.

Theorem 7: When the padding size  $g \geq \max \{|X_i| | 1 \leq i \leq n\}$ , PSS-AP is unbiased. When GRR is used in the perturbation step,  $\mathrm{Var}[\hat{f}_j]_{\mathrm{PSS - AP}} \approx \frac{g^2(e^{\epsilon_0} + d - 2)}{t^2n(e^{\epsilon_0} - 1)^2}$ ; when LH is used in the perturbation step,  $\mathrm{Var}_{\mathrm{PSS - AP}}[\hat{f}_j] \approx \frac{g^2(e^{\epsilon_0} + d' - 1)^2}{t^2n(e^{\epsilon_0} - 1)^2(d' - 1)}$ .

# C. Adaptive Perturbation (AP) With PSS

In this subsection, we discuss the selection of the hashed domain size  $d'$  within PSS-LH and establish the adaptive condition that assembles PSS-GRR and PSS-LH into PSS-AP to minimize its variance. For convenience, we refer to the abbreviation  $AP$  as the adaptive combination of GRR and LH, a simplified PSS-AP version with  $g = t = 1$ .

1) PSS-LH: Choosing Optimal Hashed Domain Size: Firstly, we determine an appropriate value for  $d'$  to minimize the variance for PSS-LH. Substituting the expression of  $\epsilon_0$  from Corollary 3, we deduce the variance of PSS-LH as outlined in Theorem 4, which is monotonically decreasing with  $d'$ . The detailed proof is available in Appendix C, available online. As such, we should choose  $d'$  as large as possible. Since  $d' \leq \lfloor (e - e^{\epsilon / t}) / \alpha''(e - 1) \rfloor$ , the best choice for  $d'$  is  $\lfloor (e - e^{\epsilon / t}) / \alpha''(e - 1) \rfloor$ .

Corollary 4: When we amplify the privacy of PSS-LH with Theorem 5 with  $d'$  instead of  $d$ , given  $\epsilon$ ,  $C \in [1, e-1]$ ,  $\alpha'' = \frac{14 \ln(2t / \delta)}{n-1}$ ,  $\beta'' = \frac{(e^{\epsilon / t} - 1)}{e-1}$ , the variance of PSS-AP with LH is  $\operatorname{Var}[\hat{f}_x] = \frac{g^2 C^4 \alpha''^2}{t^2 n (e^{\epsilon / t} - 1)^4} \left( \frac{\beta''^4}{2 \alpha''^2 (d' - 1)} + \frac{\beta''^2 d'}{4 \alpha'' (d' - 1)} + \right.$

$\frac{\beta^{\prime \prime 3}\sqrt{\beta^{\prime \prime 2} + 4\alpha^{\prime \prime}d^{\prime}}}{2\alpha^{\prime \prime 2}(d^{\prime} - 1)}$ , which drops monotonously with respect to  $d^{\prime}$ .  
2) PSS-AP: Determining Adaptive Condition: We discuss the adaptive condition of choosing PSS-GRR or PSS-LH under different scenarios.

When  $\epsilon \leq t\ln ((e - 1)(1 - \alpha^{\prime \prime}d) + 1)$ , i.e.,  $d\leq (e - e^{\epsilon /t}) / \alpha ''(e - 1)$ , the variance of PSS-GRR consistently remains lower than that of PSS-LH. As a result, we opt for PSS-GRR. This determination can be verified by comparing the maximum variance of PSS-GRR with the minimum variance of PSS-LH, both of which occur when  $d = d^{\prime} = \lfloor (e - e^{\epsilon /t}) / \alpha^{\prime \prime}(e - 1)\rfloor$  This conclusion is straightforward since PSS-LH introduces additional information loss through hashing in addition to the perturbation error of PSS-GRR.

Otherwise, both PSS-GRR and PSS-LH are alternatives. Considering the complexity of comparing mathematical expressions of their variances directly with given  $t$  and  $\epsilon$  instead of  $\epsilon_0$ , we conduct a numerical comparison of their variances to identify the one with a smaller variance.

# D. The Choice of Sampling Size  $t$

Furthermore, minimizing the variance allows us to select the optimal  $t$ . Because this is an integer optimization problem, we can employ methods such as enumeration or the Monte Carlo method to find  $t$ . Through experimental observation, we discover that  $t \leq 2\lceil \epsilon \rceil$ . This observation could significantly reduce our search space when  $g$  is large.

# VIII. SUMMARY AND EXTENSION

In this section, we summarize our theoretical results of these three protocols in terms of their privacy amplification, message complexity, and their estimation variance. Building on this analysis, we discuss their extension for handling top- $k$  frequent item estimation by assembling them appropriately.

# A. Summary of Protocols

For ease of reference, we exhibit theoretical results for three protocols in Table IV and provide recommendations for their respective application scenarios in Table I. The detailed comparison is discussed below.

Privacy Amplification: As shown in Table IV, ESS-BP, PSS-VP, and PSS-AP all achieve dual privacy amplification through both sampling and shuffling but yield distinct amplified privacy bounds due to their varied sampling strategies. All these amplified privacy bounds are proportional to  $\sqrt{e^{\epsilon_l}}$  and the maximum sampling rate  $\rho$  while inversely proportional to the user number  $\sqrt{n}$ . Particularly, only PSS-AP is inversely proportional to the domain size  $\sqrt{m}$  when  $m$  is sufficiently large, such that  $\sqrt{e^{\epsilon_l} / m}$  significantly smaller than the sampling rate.

Estimation Variance: As shown in Table IV, the variance of the ESS method is proportional to  $\tilde{O}(m)$ , while that of PSS-VP and PSS-AP are proportional to  $\tilde{O}(g)$  and  $\tilde{O}(g^2)$ , respectively. Note that in PSS-AP, we derive this asymptotic boundary from the variance of PSS-LH, which is the one working for the large domain size  $m$  and is always larger than that of PSS-GRR.

Message Complexity: As shown in Table IV, the message complexity of ESS is proportional to  $\sqrt{m}$ , whereas the two PSS methods are extremes. PSS-VP needs to send  $m$  messages per user, while PSS-AP only requires constant-level messages. Since the messages passed in the shuffle model are encrypted, when the domain size  $m$  is large, the cyphertext size and encoding/decoding time of  $m$  messages per user may be unaffordable for both users and the analyzer.

Suitable Scenarios: Taking all three factors into account, as shown in Table I and supported by experimental results, we can make the following observations: From the perspective of estimation accuracy, we believe ESS-BP is suitable for small  $m$  and can bear large  $g$ , and two PSS protocols are more suitable for large  $m$  with relatively small  $g$ . However, from the perspective

of message complexity, PSS-VP with a considerable message complexity is only suitable for small  $m$ , while PSS-AP with relatively large variance can handle this large  $m$  well with limited resources.

# B. Extension to Top-k Frequent Item Estimation

When the domain size  $m$  is super huge, people care more about the frequencies of the most frequent  $k$  items than every item's frequency. In this section, we assemble our protocols into multi-phase protocols as [35], [36] do to estimate the frequency of top-  $k$  frequent items.

Firstly, we review the multi-phase frameworks in [35], [36] in LDP. LDPMiner is a two-phase framework proposed by Qin et al. [35]. In phase I, it estimates each item's frequency and filters the most frequent  $2k$  items as candidates, reducing the domain from  $[m]$  to  $[2k]$ . In phase II, it estimates the top- $k$  frequent items from  $2k$  candidates. Further, SVIM as a three-phase framework proposed by Wang et al. [36] refines LDPMiner. It adds a phase between phases I and II to estimate each user's item quantity  $|\mathbf{x}_i|$  and chooses an appropriate  $g$  to improve the utility of padding and sampling methods in the last phase. Here, LDPMiner splits  $\epsilon$  between two phases, and SVIM splits users among three phases.

Then, we assemble our multi-phase protocols according to the theoretical analysis in Table IV. We use PSS-AP in phase I to filter  $2k$  candidates from the large domain  $[m]$ . Subsequently, we decide to perform two or three phases according to the required  $k$ , which reflects the domain size  $2k$  in the rest phases.

- PAP-EBP: When  $k$  is relatively small, the data prefer to be dense; we perform two-phase protocols. Phase II employs ESS-BP to estimate the top- $k$  items' frequencies.  
- PAP-AP-PVP: When  $k$  is relatively large, the data prefer to be sparse; we perform three-phase protocols. Phase II employs AP to estimate  $g$ , and phase III employs PSS-VP to estimate top- $k$  items with this  $g$ .

To keep enough users in each phase to maintain the privacy amplification, we average  $\epsilon$  to multiple phases. Particularly, when employing PAP-AP-PVP, since AP in phase II is effective only for  $\epsilon \in (0,1)$ , when the total privacy budget  $\epsilon > 3$ , we allocate a privacy budget of 1 to phase II and re-allocate the rest privacy budget  $\epsilon / 3 - 1$  to other phases proportionally.

# IX. EXPERIMENTAL EVALUATION

In this section, we compare three proposed protocols in both synthetic and real-world datasets for set-valued frequency estimation and top- $k$  frequent item estimation.

# A. Setup

We implement all experiments in Python 3.8 on a Linux server with Intel(R) Xeon(R) E5-2603 1.70 GHz CPU and 96 G memory. The experimental configurations are as follows.

# Experiments Design:

For frequency estimation, we compare ESS-BP, PSS-VP, and PSS-AP with the following methods:

-  $ES-BP$ : The ESS-BP protocol without sampling, where the  $\epsilon_0$  used in RR is derived using Corollary 4.2 in [20].

TABLEVDATASETS  

<table><tr><td>Datasets</td><td>n</td><td>m</td><td>g</td><td>Avg.(f)</td><td>Var.(f)</td></tr><tr><td>Uniform</td><td>5 × 105</td><td>800</td><td>20</td><td>1.70 × 10-2</td><td>3.30 × 10-8</td></tr><tr><td>Gaussian</td><td>5 × 105</td><td>800</td><td>20</td><td>1.70 × 10-2</td><td>1.27 × 10-4</td></tr><tr><td>Power law</td><td>5 × 105</td><td>800</td><td>20</td><td>1.70 × 10-2</td><td>3.62 × 10-4</td></tr><tr><td>Accidents [46]</td><td>340,183</td><td>468</td><td>38</td><td>7.22 × 10-2</td><td>3.37 × 10-2</td></tr><tr><td>BMS-POS [46]</td><td>515,596</td><td>1,657</td><td>15</td><td>3.93 × 10-3</td><td>4.08 × 10-4</td></tr><tr><td>Kosarak [36]</td><td>990,002</td><td>41,270</td><td>15</td><td>1.96 × 10-4</td><td>1.98 × 10-5</td></tr></table>

- AdapFO [36]: The state-of-the-art LDP solution for set-value frequency estimation.  
- AdapFO(S): The AdapFO in shuffle model with the general privacy amplification bound in [20].  
- Collision [27]: A method for sparse vector aggregation in the shuffle model. By employing padding (when  $|\mathbf{x}_i| < g$ ) and sampling (when  $|\mathbf{x}_i| > g$ ) for each user, we encode the set-valued data into a  $g$ -sparse numerical vector to process with Collision.

For top-  $k$  frequent item estimation, we compare PAP-EBP and PAP-AP-PVP with the following methods:

- BP-BP: A two-phase protocol in the shuffle model, wherein each phase, we use the ES-BP with  $\epsilon /2$ .  
- SVIM [36]: The state-of-the-art LDP solution for top- $k$ -frequent item estimation.  
-  $SVIM(S)$ : The SVIM in the shuffle model with the general privacy amplification bound in [20].  
- Collision-AP-Collision: A three-phase protocol in the shuffle model, with each phase performing the same task as the PAP-AP-PVP method and distributing the privacy budget among the three phases.

Datasets: We use three synthetic and three real-world datasets in the experiments, whose statistics are shown in Table V. For the synthetic dataset, we assume the number of each users' items follows a truncated normal distribution, while the whole dataset follows a uniform, a Gaussian, and a power-law distribution respectively. By default, we set parameters  $n = 5 \times 10^5$ ,  $m = 800$ , and  $g = 10$ , which is the size of user item set at  $90\%$  percentile.

Parameter Settings: For both synthetic and real-world datasets, the default privacy parameters  $\epsilon = 0.8$  and  $\delta = 10^{-8}$ . For heavy hitter estimation, the default  $k$  is  $1\%$ .

Utility Metrics: We employ two metrics to measure the utility of our protocols. The first is Mean Square Error (MSE), which measures frequency estimation accuracy for general items and top- $k$  frequent items. The second is Normalized Cumulative Rank (NCR), which measures the rank accuracy of the estimated top- $k$  items.

- Mean Square Error (MSE) [36]: Given set  $\mathcal{V}'$ ,  $\mathrm{MSE}(\mathcal{V}') = \frac{1}{|\mathcal{V}'|}\sum_{j\in \mathcal{V}'}(\hat{f}_j - f_j)^2$ . For frequency estimation, the MSE measures all items in the universe  $\mathcal{V} = [d]$ , i.e.,  $\mathcal{V}' = \mathcal{V}$ . For top- $k$  frequent item estimation, the MSE only measures those true top- $k$  items, i.e.,  $\mathcal{V}' = \mathcal{V}_{(\mathrm{top} - k)}$ .  
- Normalized Cumulative Rank (NCR) [36]: To evaluate the rank accuracy of the estimated top- $k$  heavy hitters, we assign each item  $v \in \mathcal{V}_{(k)}$  a score  $s(v) = k + 1 - \pi_v$ , where  $\pi_v \in [k]$  is the truth rank of  $v$ . For others items  $v \notin \mathcal{V}_{(k)}$ ,

![](images/fffcaa1d5ab05f9ead9ea21b63a7b6aaa4c91577ed708d60ac67b75b6dbc8e93.jpg)  
(a) Varying item number  $g$  
(b) Varying domain size  $m$

![](images/4bc7339e40ce5b56d194d031ceec9540196880dbce151893b5b36ecf3e33ec24.jpg)  
Fig.4. MSEs under Gaussian distribution.  
(a) Uniform  
(d) Accidents

![](images/ab9dd8bf78b9ccdd06201a047f1bea9017c345dd9e270b219150c3a682913b72.jpg)  
(b) Gaussian

![](images/608b67bbd05b2cf30cb85b3235f47593b4669c828b934feaa607ae00d3b7f1c1.jpg)  
(c) Power law  
Fig. 5. MSEs with varying  $\epsilon$ .

![](images/2f10155c4e6d87aba9d018d4aaddb308bbdf6249ee1f2601e3af78ce0d4fa02c.jpg)

![](images/fb938943dd8539e65825541c83e899164c8bc6dd8d295ba9d040c3f346477e1f.jpg)  
(e) BMS-POS  
(f) Kosarak

we assign  $s(v) = 0$ . Given an estimated top- $k$  item set  $\hat{\mathcal{V}}$ ,  $\mathrm{NCR}(\hat{\mathcal{V}}) = \frac{\sum_{v\in\hat{\mathcal{V}}} s(v)}{\sum_{v\in\mathcal{V}_{(k)}} s(v)}$ .

# B. Frequency Estimation

In this subsection, we evaluate the frequency estimation results in both synthetic and real-world datasets, with a focus on the impact of different parameters on the performance.

Overall Results: Fig. 4 plots the MSEs with respect to  $g$  or  $m$  on synthetic datasets, whereas Fig. 5 plots the MSEs with respect to  $\epsilon$  on both synthetic and real-world datasets. Overall, our protocols significantly outperform other competitors. ESS-BP excels by 1-2 orders of magnitude when  $g / m$  is large, while PSS-VP and PSS-AP outperform them by up to 1 order of magnitude when  $g / m$  is small. Specifically, we observe that ESS-BP outperforms PSS-AP and other competitors when  $g / m \gtrsim 10\%$ , and further outperforms PSS-VP when  $g / m \gtrsim 37\%$ . When  $g / m$  is significantly small, PSS-VP and PSS-AP exhibit similar utility performance, where PSS-VP slightly outperforms PSS-AP. Our

TABLE VIMESSAGE COMPLEXITY PER USER  

<table><tr><td>Protocols</td><td>Synthetic</td><td>Accidents</td><td>BMS-POS</td><td>Kosarak</td></tr><tr><td>ESS-BP</td><td>14</td><td>11</td><td>20</td><td>99</td></tr><tr><td>PSS-VP</td><td>800</td><td>468</td><td>1,657</td><td>41,270</td></tr><tr><td>PSS-AP</td><td>1</td><td>1</td><td>1</td><td>1</td></tr><tr><td>PAP-EBP</td><td>/</td><td>3</td><td>3</td><td>11</td></tr><tr><td>PAP-AP-PVP</td><td>/</td><td>12</td><td>36</td><td>828</td></tr></table>

advantage stems from our dual privacy amplification from sampling and shuffling, coupled with optimized protocol parameters. PSS-AP, gaining the maximum benefit from shuffling's domain size and sampling's ratio, slightly lags behind PSS-VP, which benefits from both sampling and shuffling. In contrast, AdapFO relies solely on local privacy amplification through sampling, while ES-BP and Collision depend solely on central privacy amplification through shuffling. AdapFO(S), which benefits from privacy amplification from both sources, lags due to its loose privacy bound from a simple combination of these amplifications. As  $\epsilon$  increases, the MSEs of all protocols become more similar and eventually converge to low levels, where the original  $\epsilon$  without privacy amplification is sufficient to yield accurate estimation results.

In terms of message size, as shown in Table VI, ESS-BP and PSS-AP incur a small size, whereas the size of PSS-VP is equal to  $m$ , where we use bold to highlight this large size. Because every message sent by users is encrypted in the shuffle model, such message size of PSS-VP is too large to afford by ordinary users and servers in a large domain. When we encrypt each message by AES to a 128-bits ciphertext, for Kosarack, 41,270 messages consume  $0.63\mathrm{MB}$  bandwidth per user and  $0.63\mathrm{TB}$  bandwidth of the shuffler and the analyzer. Besides, they have to cost expensive computing resources to encrypt and decrypt these messages.

The above results coincide with the application scenarios in Table I. In the following, we analyze the impact of  $g$ ,  $m$ , and  $\epsilon$  on these experimental results.

Impact of Item Number  $g$ : Fig. 4(a) shows that the MSE of ESS-BP is almost steady with  $g$ , while the MSEs of PSS-VP and PSS-AP substantially increase with  $g$ . Consequently, ESS-BP outperforms others when  $g$  is large. When  $g$  values less than  $37\%$  of  $m$ , PSS-VP performs the best, and when  $g$  is under  $10\%$  of  $m$ , both PSS-VP and PSS-AP outperform ESS-BP. In scenarios where  $g$  is relatively large, other protocols like AdapFO, AdapFO(S), Collision, and ES-BP perform poorly, as they are primarily designed for sparse cases.

Impact of Domain Size  $m$ . As shown in Fig. 4(b), ESS-BP's MSE slightly rises with increasing  $m$ , while PSS-VP and PSS-AP's MSEs decrease. As such, ESS-BP outperforms PSS-VP and PSS-AP only in a small domain. It's worth noting that our theoretical analysis exhibits that PSS-VP and PSS-AP's variances are independent of  $m$ , but our experiments reveal a discrepancy. This discrepancy arises from an omitted term in theory related to unknown true frequencies. In practice, keeping  $g$  fixed and increasing  $m$  will produce lower frequencies, leading to a slight decrease in MSE. Furthermore, PSS-AP's MSE decreases a little bit slower than PSS-VP. As  $m$  increases continually,

![](images/893858ae272e92b838c9ae0a22bdf198fc58589f890045e5e14614b512463f3c.jpg)  
Fig. 6. Evaluations of top-  $k$  frequent item estimation.

PSS-AP employs LH as the perturbation mechanism, producing an almost constant variance.

Impact of Privacy Budget  $\epsilon$  and Data Distributions: Regarding the privacy budget in Fig. 5, all protocols exhibit decreasing MSEs as  $\epsilon$  decreases. Privacy amplification has the most significant impact when  $\epsilon$  is small, significantly improving performance to levels similar to when  $\epsilon$  is large. As  $\epsilon$  increases, the impact of privacy amplification diminishes because larger  $\epsilon$  values already reduce estimation noise significantly. This is evident in all protocols, including AdapFO (sampling without shuffling in LDP) and ES-BP (shuffling without sampling), which reach similarly low MSEs when  $\epsilon$  is sufficiently large in most cases. In addition, the similar protocol trends in the figures show that all protocols are not sensitive to data distributions but only the feature  $g$  and  $m$  of the datasets.

# C. Top-k Frequent Item Estimation

In this subsection, we evaluate our multi-phase protocols for top- $k$  frequent item estimation under various  $\epsilon$  and  $k$ .

Overall Results: As shown in Fig. 6, our protocol PAP-EBP outperforms others significantly when  $k$  is small, regardless of MSE and NCR. For large  $k$  values (i.e.,  $k / m > 4\%$  in Kosarak), PAP-AP-PVP provides the most accurate top- $k$  estimates with minimal MSE. These results align with our theoretical analysis: PAP-EBP is superior for small  $k$ , while PAP-AP-PVP excels for larger  $k$ . Additionally, there are two exceptions. When  $\epsilon$  is large (more than 3) in a small domain, BP-BP outperforms our protocols. It is because large  $\epsilon$  alone offers ample privacy

amplification, enhancing accuracy with more samples. In cases of large domain size  $m$  and  $k$ , as seen in the Kosarak dataset with  $k$  reaching 413 when  $k = 1\% m$ , SVIM(S) (when  $\epsilon < 1$ ) and Collision-AP-Collision (when  $0.3 < \epsilon < 1.6$ ) show higher NCR and greater MSE compared to our protocols. This suggests that these methods identify more top items in the correct order but struggle to estimate their values accurately. In contrast, our protocols excel at estimating frequencies accurately. The simultaneous occurrence of high NCR and MSE can be attributed to scenarios with a large domain size  $m$  and a sparse user set. In such cases, certain top- $k$  items may have extremely low frequencies approaching zero. Protocols with insufficient accuracy attempting to estimate these values may perform worse than omitting them from the top items list and approximating their values as 0.

Impact of Parameter  $\epsilon$  and  $k$ . As shown in Fig. 6, all protocols' utility (i.e., low MSE and high NCR) increases with  $\epsilon$ . As for  $k$ , the utility of PAP-EBP decreases with higher  $k$ , while PAP-AP-PVP and other protocols increase with larger  $k$  in most cases. This trend is reasonable as a higher  $k$  results in more candidates for the final phase, leading to sparser data. The ESS-BP protocol in PAP-EBP is better suited for denser data, while other protocols handle sparse data more effectively. However, there are exceptions. Firstly, BP-BP's MSE increases with higher  $k$  in Accidents but decreases in BMS-POS and Kosarak. As  $k$  rises in some range, BP-BP benefits from the increasing number of values per user, but continuous increases in  $k$  can make user data increasingly sparse, resulting in higher MSE in some cases. Secondly, SVIM goes against the tendency with extremely large values of  $k$  ( $k > 4\%$ ) in Kosarak. This is

because the increasing number of infrequent items in Kosarak negatively impacts its performance due to large noises in LDP.

# X. CONCLUSION

This paper proposed the  $\mathrm{EPS}^2$  framework to handle the frequency estimation of the set-valued data. Based on the framework, we developed three protocols, ESS-BP, PSS-VP, and PSS-AP. All three protocols benefit from dual privacy amplification through both sampling and shuffling. However, their distinct sampling strategies and perturbation mechanisms lead to varying privacy amplification bounds and optimized utilities. Theoretically, we analyzed and summarised their different privacy amplifications, variances, message complexities, and application scenarios. According to their characteristics, we assembled them into multi-phase protocols to handle top- $k$  frequent item estimation. Extensive experiments demonstrate the effectiveness of our protocols. In the future, we would like to study more complex problems with realistic assumptions under the shuffling model, such as federated learning tasks and untrusted user assumptions.

# REFERENCES

[1] J. C. Duchi, M. I. Jordan, and M. J. Wainwright, "Local privacy and statistical minimax rates," in Proc. IEEE 54th Annu. Symp. Foundations Comput. Sci., 2013, pp. 429-438.  
[2] U. Erlingsson, V. Pihur, and A. Korolova, “Rappor: Randomized aggregatable privacy-preserving ordinal response,” in Proc. ACM SIGSAC Conf. Comput. Commun. Secur., 2014, pp. 1054–1067.  
[3] G. Cormode, S. Jha, T. Kulkarni, N. Li, D. Srivastava, and T. Wang, "Privacy at scale: Local differential privacy in practice," in Proc. Int. Conf. Manage. Data, 2018, pp. 1655-1658.  
[4] B. Ding, J. Kulkarni, and S. Yekhanin, "Collecting telemetry data privately," in Proc. 31st Int. Conf. Neural Inf. Process. Syst., 2017, pp. 3574-3583.  
[5] Q. Ye, H. Hu, X. Meng, and H. Zheng, "PrivKV: Key-value data collection with local differential privacy," in Proc. IEEE Symp. Secur. Privacy, 2019, pp. 317-331.  
[6] Q. Ye, H. Hu, M. H. Au, X. Meng, and X. Xiao, "Towards locally differentially private generic graph metric estimation," in Proc. IEEE 36th Int. Conf. Data Eng., 2020, pp. 1922-1925.  
[7] Q. Ye, H. Hu, M. Au, X. Meng, and X. Xiao, “LF-GDPR: Graph metric estimation with local differential privacy,” IEEE Trans. Knowl. Data Eng., vol. 34, no. 10, pp. 4905–4920, Oct. 2022.  
[8] Q. Ye, H. Hu, N. Li, X. Meng, H. Zheng, and H. Yan, "Beyond value perturbation: Local differential privacy in the temporal setting," in Proc. IEEE Conf. Comput. Commun., 2021, pp. 1-10.  
[9] Q. Ye et al., "PrivKVM*: Revisiting key-value statistics estimation with local differential privacy," IEEE Trans. Dependable Secure Comput., vol. 20, no. 1, pp. 17-35, Jan./Feb. 2022.  
[10] R. Du, Q. Ye, Y. Fu, and H. Hu, "Collecting high-dimensional and correlation-constrained data with local differential privacy," in Proc. 18th Annu. IEEE Int. Conf. Sens. Commun. Netw., 2021, pp. 1-9.  
[11] J. Duan, Q. Ye, and H. Hu, "Utility analysis and enhancement of LDP mechanisms in high-dimensional space," 2022, arXiv:2201.07469.  
[12] Y. Zhao et al., "Local differential privacy-based federated learning for Internet of Things," IEEE Internet Things J., vol. 8, no. 11, pp. 8836-8853, Jun. 2021.  
[13] N. Wang et al., "Collecting and analyzing multidimensional data with local differential privacy," in Proc. IEEE 35th Int. Conf. Data Eng., 2019, pp. 638-649.  
[14] Y. Zhao et al., "A blockchain-based approach for saving and tracking differential-privacy cost," IEEE Internet Things J., vol. 8, no. 11, pp. 8865-8882, Jun. 2021.  
[15] A. Bittau et al., "Prochlo: Strong privacy for analytics in the crowd," in Proc. 26th Symp. Operating Syst. Princ., 2017, pp. 441-459.  
[16] C. Dwork et al., “The algorithmic foundations of differential privacy,” Found. Trends Theor. Comput. Sci., vol. 9, no. 3/4, pp. 11–64, 2014.

[17] U. Erlingsson, V. Feldman, I. Mironov, A. Raghunathan, K. Talwar, and A. Thakurta, “Amplification by shuffling: From local to central differential privacy via anonymity,” in Proc. 30th Annu. ACM-SIAM Symp. Discrete Algorithms, 2019, pp. 2468-2479.  
[18] A. Cheu, A. Smith, J. Ullman, D. Zeber, and M. Zhilyaev, “Distributed differential privacy via shuffling,” in Proc. Annu. Int. Conf. Theory Appl. Cryptographic Techn., 2019, pp. 375–403.  
[19] B. Balle, J. Bell, A. Gascon, and K. Nissim, “The privacy blanket of the shuffle model,” in Proc. Annu. Int. Cryptol. Conf., 2019, pp. 638–667.  
[20] V. Feldman, A. McMillan, and K. Talwar, "Hiding among the clones: A simple and nearly optimal analysis of privacy amplification by shuffling," in Proc. IEEE 62nd Annu. Symp. Foundations Comput. Sci., 2022, pp. 954-964.  
[21] B. Ghazi, N. Golowich, R. Kumar, R. Pagh, and A. Velingker, "On the power of multiple anonymous messages: Frequency estimation and selection in the shuffle model of differential privacy," in Proc. Annu. Int. Conf. Theory Appl. Cryptographic Techn., 2021, pp. 463-488.  
[22] U. Erlingsson et al., "Encode, shuffle, analyze privacy revisited: Formalizations and empirical evaluation," 2020, arXiv: 2001.03618.  
[23] T. Wang et al., "Improving utility and security of the shuffler-based differential privacy," in Proc. VLDB Endowment, vol. 13, no. 13, pp. 3545-3558, 2020.  
[24] V. Balcer and A. Cheu, "Separating local & shuffled differential privacy via histograms," in Proc. 1st Inf.- Theor. Cryptogr. Conf., 2020, pp. 1:1-1:14. [Online]. Available: https://d-nb.info/1212249526/34  
[25] V. Balcer, A. Cheu, M. Joseph, and J. Mao, “Connecting robust shuffle privacy and pan-privacy,” in Proc. ACM-SIAM Symp. Discrete Algorithms, 2021, pp. 2384–2403.  
[26] A. Cheu and M. Zhilyaev, "Differentially private histograms in the shuffle model from fake users," 2021, arXiv:2104.02739.  
[27] S. Wang, J. Li, Y. Qian, J. Du, W. Lin, and W. Yang, "Hiding numerical vectors in local private and shuffled messages," in Proc. Int. Joint Conf. Artif. Intell., 2021, pp. 3706-3712.  
[28] B. Balle, J. Bell, A. Gascon, and K. Nissim, "Private summation in the multi-message shuffle model," in Proc. ACM SIGSAC Conf. Comput. Commun. Secur., 2020, pp. 657-676.  
[29] B. Ghazi, P. Manurangsi, R. Pagh, and A. Velingker, "Private aggregation from fewer anonymous messages," in Proc. Annu. Int. Conf. Theory Appl. Cryptographic Techn., 2020, pp. 798-827.  
[30] B. Ghazi, R. Kumar, P. Manurangsi, R. Pagh, and A. Sinha, "Differentially private aggregation in the shuffle model: Almost central accuracy in almost a single message," in Proc. Int. Conf. Mach. Learn., 2021, pp. 3692-3701.  
[31] B. Ghazi, N. Golowich, R. Kumar, P. Manurangsi, R. Pagh, and A. Velingker, "Pure differentially private summation from anonymous messages," in Proc. 1st Conf. Inf.-Theoretic Cryptogr., 2020, pp. 15:1-15:23. [Online]. Available: https://d-nb.info/1212249526/34  
[32] R. Liu, Y. Cao, H. Chen, R. Guo, and M. Yoshikawa, "Flame: Differentially private federated learning in the shuffle model," in Proc. AAAI Conf. Artif. Intell., 2020, pp. 8688-8696.  
[33] A. M. Girgis, D. Data, S. Diggavi, P. Kairouz, and A. T. Suresh, "Shuffled model of federated learning: Privacy, accuracy and communication trade-offs," IEEE J. Sel. Areas Inf. Theory, vol. 2, no. 1, pp. 464-478, Mar. 2021.  
[34] M. Scott, G. Cormode, and C. Maple, “Aggregation and transformation of vector-valued messages in the shuffle model of differential privacy,” IEEE Trans. Inf. Forensics Security, vol. 17, pp. 612–627, 2022.  
[35] Z. Qin, Y. Yang, T. Yu, I. Khalil, X. Xiao, and K. Ren, "Heavy hitter estimation over set-valued data with local differential privacy," in Proc. ACM SIGSAC Conf. Comput. Commun. Secur., 2016, pp. 192-203.  
[36] T. Wang, N. Li, and S. Jha, "Locally differentially private frequent itemset mining," in Proc. IEEE Symp. Secur. Privacy, 2018, pp. 127-143.  
[37] X. Gu, M. Li, Y. Cheng, L. Xiong, and Y. Cao, "Pckv: Locally differentially private correlated key-value data collection with optimized utility," in Proc. 29th USENIX Secur. Symp., 2020, pp. 967-984.  
[38] T. Wang, J. Blocki, N. Li, and S. Jha, "Locally differentially private protocols for frequency estimation," in Proc. 26th USENIX Secur. Symp., 2017, pp. 729-745.  
[39] A. Koskela, M. A. Heikkila, and A. Honkela, "Tight accounting in the shuffle model of differential privacy," in Proc. Int. Conf. Neural Inf. Process. Syst. Workshop Privacy Mach. Learn., 2021. [Online]. Available: https://neurips.cc/virtual/2021/32513  
[40] A. Cheu, M. Joseph, J. Mao, and B. Peng, "Shuffle private stochastic convex optimization," 2021, arXiv:2106.09805.  
[41] S. Laur, J. Willemson, and B. Zhang, “Round-efficient oblivious database manipulation,” in Proc. Int. Conf. Inf. Secur., 2011, pp. 262-277.

[42] P. Maniatis, I. Mironov, and K. Talwar, “Oblivious stash shuffle,” 2017, arXiv: 1709.07553.  
[43] T. Hackenjos, F. Hahn, and F. Kerschbaum, "SAGMA: Secure aggregation grouped by multiple attributes," in Proc. ACM SIGMOD Int. Conf. Manage. Data, 2020, pp. 587-601.  
[44] S. L. Warner, "Randomized response: A survey technique for eliminating evasive answer bias," J. Amer. Stat. Assoc., vol. 60, no. 309, pp. 63-69, 1965.  
[45] N. Cui, X. Yang, B. Wang, J. Li, and G. Wang, "SVkNN: Efficient secure and verifiable k-nearest neighbor query on the cloud platform," in Proc. IEEE 36th Int. Conf. Data Eng., 2020, pp. 253-264.  
[46] P. Fournier-Viger et al., "The SPMF open-source data mining library version 2," in Proc. Joint Eur. Conf. Mach. Learn. Knowl. Discov. Databases, 2016, pp. 36-40.

![](images/1ddc1d72ea03e5c138c4965c1c311e09f72602a4c1a22af8fd6a10b8de60113d.jpg)

Haibo Hu (Senior Member, IEEE) is a professor with the Department of Electrical and Electronic Engineering, Hong Kong Polytechnic University and the programme leader of BSc (Hons) in Information Security. His research interests include cybersecurity, data privacy, Internet of Things, and adversarial machine learning. He has published more than 110 research papers in refereed journals, international conferences, and book chapters. As Principal investigator, he has received more than 20 million HK dollars of external research grants from Hong Kong and mainland China.

He is an associate editor of ACM Transactions on Privacy and Security (TOPS). He is the recipient of a number of titles and awards, including IEEE MDM 2019 Best Paper Award, WAIM Distinguished Young Lecturer, ICDE 2020 Outstanding Reviewer, VLDB 2018 Distinguished Reviewer, ACM-HK Best PhD Paper, Microsoft Imagine Cup, and GS1 Internet of Things Award. He is a senior member of ACM and CCF, and a certified Cisco CCNA Security Trainer.

![](images/8f2f2a07da60f163b5f565dfec9d0f5782ebabac6eeda02e963ad75b1f9d63e0.jpg)

Leixia Wang received the master's degree from the School of Computer Science and Engineering, Northeastern University, China, in 2019. She is currently working toward the PhD degree with the School of Information, Renmin University of China. Her research interests include data privacy and security.

![](images/a04a8c4001891859b01efabc6486aabb44c40348a9a76bb579a134316594580a.jpg)

Qingqing Ye (Member, IEEE) received the PhD degree from the Renmin University of China in 2020. She is an Assistant Professor with the Department of Electrical and Electronic Engineering, Hong Kong Polytechnic University. She is the recipient of several prestigious awards, including Highly Cited Paper Award, National Scholarship, and IEEE S&P Travel Award. Her research interests include data privacy and security, and adversarial machine learning.

![](images/583ea9b3a155afcb9769dbbcfea3ad1327a9703890b9e85ca904203ff66e2304.jpg)

Xiaofeng Meng (Member, IEEE) is a professor in the School of Information at Renmin University of China. He is a CCF Fellow. He has published over 300 papers and ten books. His research interests include databases, scientific data management, privacy protection, and social computing.