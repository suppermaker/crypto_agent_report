# Almost Instance-optimal Clipping for Summation Problems in the Shuffle Model of Differential Privacy

Wei Dong

Nanyang Technological University

Singapore, Singapore

wei_dong@ntu.edu.sg

Qiyao Luo

OceanBase, Ant Group

Shanghai, China

luoqiyao.lqy@antgroup.com

Giulia Fanti

Carnegie Mellon University

Pittsburgh, United States

gfanti@andrew.cmu.edu

Elaine Shi

Carnegie Mellon University

Pittsburgh, United States

runting@gmail.com

Ke Yi

Hong Kong University of Science and

Technology

Hong Kong, Hong Kong

yike@cse.ust.hk

# Abstract

Differentially private mechanisms achieving worst-case optimal error bounds (e.g., the classical Laplace mechanism) are well-studied in the literature. However, when typical data are far from the worst case, instance-specific error bounds—which depend on the largest value in the dataset—are more meaningful. For example, consider the sum estimation problem, where each user has an integer  $x_{i}$  from the domain  $\{0,1,\dots ,U\}$  and we wish to estimate  $\sum_{i}x_{i}$ . This has a worst-case optimal error of  $O(U / \varepsilon)$ , while recent work has shown that the clipping mechanism can achieve an instance-optimal error of  $O(\max_i x_i\cdot \log \log U / \varepsilon)$ . Under the shuffle model, known instance-optimal protocols are less communication-efficient. The clipping mechanism also works in the shuffle model, but requires two rounds: Round one finds the clipping threshold, and round two does the clipping and computes the noisy sum of the clipped data. In this paper, we show how these two seemingly sequential steps can be done simultaneously in one round using just  $1 + o(1)$  messages per user, while maintaining the instance-optimal error bound. We also extend our technique to the high-dimensional sum estimation problem and sparse vector aggregation (a.k.a. frequency estimation under user-level differential privacy).

# CCS Concepts

- Security and privacy  $\rightarrow$  Privacy-preserving protocols.

# Keywords

Differential privacy; sum estimation

# ACM Reference Format:

Wei Dong, Qiyao Luo, Giulia Fanti, Elaine Shi, and Ke Yi. 2024. Almost Instance-optimal Clipping for Summation Problems in the Shuffle Model of Differential Privacy. In Proceedings of the 2024 ACM SIGSAC Conference on Computer and Communications Security (CCS '24), October 14-18, 2024, Salt Lake City, UT, USA. ACM, New York, NY, USA, 15 pages. https://doi.org/10.1145/3658644.3690225

![](images/7ce5db27680064ed8ea340f9cd59107079e1e9a2594bd346996751b95f79462f.jpg)

This work is licensed under a Creative Commons Attribution International 4.0 License.

CCS '24, October 14-18, 2024, Salt Lake City, UT, USA

© 2024 Copyright held by the owner/author(s).

ACM ISBN 979-8-4007-0636-3/24/10

https://doi.org/10.1145/3658644.3690225

# 1 Introduction

The shuffle model [10, 12, 20] of differential privacy (DP) is widely studied in the context of DP computation over distributed data. The model has 3 steps: (1) Each client uses a randomizer  $\mathcal{R}(\cdot)$  to privatize their data. (2) A trusted shuffler randomly permutes the inputs from each client and passes them to an untrusted analyzer, which (3) conducts further analysis. Unlike the central model of DP, where a trusted curator has access to all the data, the shuffle model provides stronger privacy protection by removing the dependency on a trusted curator. Unlike the local model, where clients send noisy results to the analyzer directly, the addition of the trusted shuffler allows for a significantly improved privacy-accuracy trade-off. For problems like bit counting, shuffle-DP achieves an error of  $O(1 / \varepsilon)$  with constant probability[23], matching the best error of central-DP, while the smallest error achievable under local-DP is  $O(\sqrt{n} /\varepsilon)$  [11, 13].

The summation problem, a fundamental problem with applications in statistics [9, 27, 33], data analytics [15, 44], and machine learning such as the training of deep learning models [1, 2, 8, 41] and clustering algorithms [42, 43], has been studied in many works under the shuffle model [6, 7, 12, 24-26]. In this problem, each user  $i \in [n] := \{1, \dots, n\}$  holds an integer  $x_i \in \{0, 1, \dots, U\}$  and the goal is to estimate  $\mathrm{Sum}(D) := \sum_{i} x_i$ , where  $D = (x_1, \dots, x_n)$ . All of these works for sum estimation under shuffle-DP focus on achieving an error of  $O(U / \varepsilon)$ . Such an error can be easily achieved under central-DP, where the curator releases the true sum after masking it with a Laplace noise of scale  $U / \varepsilon$ . In the shuffle-DP model, besides error, another criterion that should be considered is the communication cost. The recent shuffle-DP summation protocol of [24] both matches the error of central-DP and achieves optimal communication. More precisely, it achieves an error that is just  $1 + o(1)$  times that of the Laplace mechanism, while each user just sends in expectation  $1 + o(1)$  messages, each of a logarithmic number of bits.

However, in real applications (as well as in [24]),  $U$  must be set independently of the dataset; to account for all possible datasets, it should be conservatively large. For instance, if we only know that the  $x_{i}$ 's are 32-bit integers, then  $U = 2^{32} - 1$ . Then the error

Table 1: Comparison between our results and prior works on sum estimation, high-dimensional sum estimation, and sparse vector aggregation under shuffle model, where we use the absolute error,  $\ell_2$  error, and  $\ell_{\infty}$  error as the error metrics. Each message contains  $O(\log U + \log d + \log n)$  bits. The mechanism without an indicator for the round runs in a single round. Our communication cost for 1-D Sum requires the condition  $n = \omega (\log^2 U)$ .  

<table><tr><td colspan="3">Mechanism</td><td>Error</td><td>Average messages sent by each user</td></tr><tr><td rowspan="5">1-D Sum</td><td rowspan="3">Prior work</td><td>[24]</td><td>O(U/ε)</td><td>1 + o(1)</td></tr><tr><td>[7]</td><td>O(U/ε)</td><td>O(1)</td></tr><tr><td>[27] + [24] + [22]</td><td>O(Max(D) · log3.5 U /√log(1/δ)/ε)</td><td>Round 1: O(log6U · log (1/δ)/ε) Round 2: 1 + o(1)</td></tr><tr><td>Our result</td><td>Theorem 5.1</td><td>O(Max(D) · log log U/ε)</td><td>1 + o(1)</td></tr><tr><td colspan="2">Best result under central model [18]</td><td>O(Max(D) · log log U/ε)</td><td></td></tr><tr><td rowspan="4">d-D Sum</td><td rowspan="2">Prior work</td><td>[27]</td><td>O(Ul2√d log(n) log(1/δ)/ε)</td><td>d + O(d1.5 log1.5(1/δ)/(ε√n))</td></tr><tr><td>[27] + [24] + [22]</td><td>O(Maxl2(D) · (√d log(nd) log(1/δ) + log3.5Ul2·√log(1/δ))/ε)</td><td>Round 1: O(log6Ul2·log(1/δ)/ε) Round 2: d + O(d1.5 log1.5(1/δ)/(ε√n))</td></tr><tr><td>Our result</td><td>Theorem 6.2</td><td>O(Maxl2(D) · log(d log Ul2) ·√d log(nd) log(1/δ)/ε)</td><td>d + O(d1.5 log1.5(1/δ)/(ε√n))</td></tr><tr><td colspan="2">Best result under central model [17]</td><td>O(Maxl2(D) · (√d log(1/δ) + log log Ul2)/ε)</td><td></td></tr><tr><td rowspan="2">Sparse Vector Aggregation</td><td>Our result</td><td>Theorem 7.1</td><td>O(Maxl2(D) · log d log(1/δ)/ε)</td><td>||xi||1 + 1 + O(d1.5 log d log1.5(1/δ)/(εn))</td></tr><tr><td colspan="2">Best result under central model [17]</td><td>O(Maxl2(D) · (√log(1/δ) + log log Ul2)/ε)</td><td></td></tr></table>

of  $O(U / \varepsilon)$  could dwarf the true sum for most datasets. Notice that sometimes some prior knowledge is available, and then a smaller  $U$  could be used. For example, if we know that the  $x_{i}$ 's are people's incomes, then we may set  $U$  as that of the richest person in the world. Such a  $U$  is still too large for most datasets as such a rich person seldom appears in most datasets.

Instance-Awareness. The earlier error bound of  $O(U / \varepsilon)$  can be shown to be optimal, but only in the worst case. When typical input data are much smaller than  $U$ , an instance-specific mechanism (and error bound) can be obtained-i.e., a mechanism whose error depends on the largest element of the dataset. In the example of incomes above, an instance-aware mechanism would achieve an error proportional to the actual maximum income in the dataset. This insight has recently been explored under the central model of DP [4, 15, 21, 27, 36, 39].

A widely used technique for achieving instance-specific error bounds under central-DP is the clipping mechanism [4, 27, 36, 39]. For some  $\tau$ , each  $x_{i}$  is clipped to  $\operatorname{Clip}(x_i,\tau)\coloneqq \min (x_i,\tau)$ . Then we compute the sum of  $\operatorname{Clip}(D,\tau)\coloneqq \big(\operatorname{Clip}(x_i,\tau)\mid i = 1,\ldots ,n\big)$  and add

a Laplace noise of scale  $O(\tau / \varepsilon)$ . Note that the clipping introduces a (negative) bias of magnitude up to  $\operatorname{Max}(D) \cdot |\{i \in [n] \mid x_i > \tau\}|$ , where  $\operatorname{Max}(D) \coloneqq \max_i x_i$ . Thus, one should choose a good clipping threshold  $\tau$  that balances the DP noise and bias. Importantly, this must be done in a DP fashion, and this is where all past investigations on the clipping mechanism have been devoted. In the central model, the best error bound achievable is  $O\big(\operatorname{Max}(D) \cdot \log \log U / \varepsilon\big)$  [18]. For the real summation problem, such an error bound is considered (nearly) instance-optimal, since any DP mechanism has to incur an error of  $\Omega(\operatorname{Max}(D))$  on either  $D$  or  $D - \{\operatorname{Max}(D)\}$  [45]. The factor of  $\log \log U / \varepsilon$  is known as the "optimality ratio". It has been shown that the optimality ratio  $O(\log \log U / \varepsilon)$  is the best possible in the case of  $\delta = 0$  ( $\delta$  is a privacy parameter, see Section 3.1

for more details) [18]. Under the case of  $\delta > 0$ , it is still an open question whether that ratio is optimal or not. Notably, in the literature [5, 15, 27], a polylog optimality ratio is often considered satisfactory enough and is named as "instance-optimal" and so far no known DP mechanism has a better optimality ratio.

As suggested in [27], the clipping mechanism can be easily implemented in the shuffle model as well, but requiring two rounds. The first round finds  $\tau$ . Then we broadcast  $\tau$  to all users. In the second round, we invoke a summation protocol, e.g., the one in [24], on  $\operatorname{Clip}(D, \tau)$ . Two-round protocols are generally undesirable, not only because of the extra latency and coordination overhead, but also because they leak some information to the users ( $\tau$  in this case, which is an approximation of  $\operatorname{Max}(D)$ ). Note that the shuffle model, in its strict definition, only allows one-way messages from users to the analyzer (through the shuffler), so the users should learn nothing from each other. Moreover, the central-DP mechanism for finding the optimal  $\tau$  [18] does not work in the shuffle model. Instead, [27] uses the complicated range-counting protocol of [22]. This results in a sum estimation protocol that runs in two rounds, having an error of  $\tilde{O}(\operatorname{Max}(D) \cdot \log^{3.5} U \sqrt{\log(1 / \delta)})^3$ , and sends  $\tilde{O}\left(\log^6 U \log(1 / \delta) / \varepsilon\right)$  messages per user. Thus, this protocol is of only theoretical interest; indeed, no experimental results are provided in [27].

Problem Statement. Does there exist a practical, single-round protocol for sum estimation under shuffle-DP that simultaneously: (1) matches the optimal central-DP error of  $O(\mathrm{Max}(D)\cdot \log \log U / \varepsilon)$ , and (2) requires  $1 + o(1)$  messages per user?

# 1.1 Our results

We answer this question in the affirmative, by presenting a new single-round shuffle-DP clipping protocol for the sum estimation problem. At the core of our protocol is a technique that finds the optimal  $\tau$  and computes the noisy clipped sum using  $\tau$  at the same time. This appears impossible, as the second step relies on the information obtained from the first. Our idea is to divide the data into a set of disjoint parts and do the estimations for each part independently. This ensures we only pay the privacy and communication cost of one since each element will only be involved in one estimation. Based on these estimations, we can compute the noisy clipped sums for all the clipping thresholds  $\tau = 1,2,4,\dots ,U$ . Meanwhile, we show that these noisy estimations already contain enough information to allow us to decide which  $\tau$  is the best. Besides solving sum aggregation, we show that using this protocol as a building block or deriving a variant of this idea can achieve state-of-the-art privacy-utility-communication tradeoffs for two other important summation problems.

# 1.1.1 Contributions. Our contributions are threefold, summarized in Table 1 and below:

(1) Sum estimation. For the vanilla sum estimation problem<sup>4</sup>, we present a single-round protocol (Section 4 and 5) that achieves

the optimal error of  $O(\mathrm{Max}(D) \cdot \log \log U / \varepsilon)$ , which improves the error rate of  $O(U / \varepsilon)$  from [24] exponentially in  $U$ . More importantly, we have  $1 + o(1)$  messages per client when  $n = \omega (\log^2 U)$  (see Theorem 5.1 for more details), a criterion typically met in most common regimes.

(2) High-dimensional sum estimation. Next, we consider the sum estimation problem in high dimensions, which has been extensively studied in the machine learning literature under central DP [9, 27, 33]. Here, each  $x_{i}$  is a vector with integer coordinates taken from the  $d$ -dimensional ball of radius  $U_{\ell_2}$  centered at the origin, and we wish to estimate  $\mathrm{Sum}(D)$  with small  $\ell_2$  error.

The literature for this problem exhibits similar patterns to the 1D summation problem. Under central-DP, the state-of-the-art mechanism achieves an error proportional to  $\sqrt{d} \cdot \mathrm{Max}_{\ell_2}(D)$ , where  $\mathrm{Max}_{\ell_2}(D) \coloneqq \max_i \|x_i\|_2$  [17]. Generalizing the argument in the 1D case,  $\mathrm{Max}_{\ell_2}(D)$  is an instance-specific lower bound for  $d$ -dimensional sum estimation, and the factor  $\sqrt{d}$  is also optimal [27]. For shuffle-DP, [27] presented a one-round protocol achieving an error proportional to  $\sqrt{d} \cdot U_{\ell_2}$  (i.e., not instance-specific) with  $d + \tilde{O}(d^{1.5} \log^{1.5}(1/\delta) / (\varepsilon \sqrt{n}))$  message complexity. [27] observed that a two-round clipping mechanism can be used to achieve an instance-specific error, but as in the 1D case, this incurs high polylogarithmic factors in both the optimality ratio and the message complexity.

In Section 6, we propose our single-round protocol for high-dimensional summation by treating our 1D summation protocol as a black box: we first do a rotation over the space, and invoke our 1D protocol in each dimension. This approach has the same instance-optimal error as the central-DP up to polylogarithmic factors, and achieves the same message complexity as the existing worst-case error protocol.

(3) Sparse vector aggregation. As the third application of our technique, we study the sparse vector aggregation problem. This problem is the same as the high-dimensional sum estimation problem, except that (1) each  $x_{i}$  is now a binary vector in  $\{0,1\}^{d}$ , (2) the  $x_{i}$ 's are sparse, i.e.,  $\| x_{i}\|_{1} = \| x_{i}\|_{2}^{2}\ll d$ , and (3) we aim at an  $\ell_{\infty}$  error. This problem is also known as the frequency estimation problem under user-level DP, where each user contributes a set of elements from  $[d]$ , and we wish to estimate the frequency of each element. For this problem, people are more interested in the  $\ell_{\infty}$  error since we would like each frequency estimate to be accurate.

Under central-DP, the state-of-the-art algorithm already achieves  $\ell_{\infty}$  error with  $\mathrm{Max}_{\ell_2}(D)$  [17]. Under shuffle-DP, there is no known prior work on this problem. Our high-dimensional sum estimation protocol can solve the problem, but it does not yield a good  $\ell_{\infty}$  error and incurs a message complexity of at least  $d$  per user, even if the user has only a few elements.

In Section 7, we present our one-round sparse vector aggregation protocol. This protocol can be regarded as a variant of our 1D sum protocol, where we divide the data per its sparsity. This has error of  $\operatorname{Max}_{\ell_2}(D)$ , and sends  $\| x_i\| _1 + 1 + O(d^{1.5}\log d\log^{1.5}(1 / \delta) / (\varepsilon n))$  messages for user  $i$ . Note that this  $\ell_{\infty}$  error implies an  $\ell_2$  error that is  $\sqrt{d}$  times larger (but not vice versa), so it also matches the high-dimensional sum estimation protocol in terms of  $\ell_2$  error. Furthermore, it exploits the sparsity of each  $x_{i}$  in the message complexity. It remains an interesting open problem if the extra  $O(d^{1.5}\log d\log^{1.5}(1 / \delta) / (\varepsilon n))$  term can be reduced.

# 2 Related Work

For sum estimation under central-DP, the worst-case optimal error  $O(U / \varepsilon)$  can be easily achieved by the Laplace mechanism. Many papers have studied how to obtain instance-specific error, i.e., an error depending on  $\operatorname{Max}(D)$  [4, 5, 14, 15, 18, 21, 27, 36, 39]. Most of these works rely on the clipping mechanism [4, 5, 14, 15, 18, 27, 36, 39]. Similarly, for the high-dimensional sum aggregation problem, existing approaches have achieved instance-specific error by using the clipping mechanism [9, 17, 27, 33, 34]; such mechanisms also yield an  $\ell_{\infty}$  error of  $\operatorname{Max}_{\ell_2}(D)$  for sparse vector aggregation.

In the shuffle-DP setting, for sum estimation, two settings are used. In the single-message setting, each user sends one message. Here, [6] achieve an error of  $O(Un^{1/6})$  and further show that this is worst-case optimal. In the multi-message setting, where each user is allowed to send multiple messages, most prior works try to achieve the worst-case optimal error while minimizing communication costs. Cheu et al. [12] first achieved an error of  $O(U\sqrt{\log(1/\delta)}/\varepsilon)$  with  $O(\sqrt{n})$  messages sent per user. Then, [26] achieved the same error but reduced the number of messages per user to  $O(\log(n))$ . [25] and [7] further improved the error to  $O(U/\varepsilon)$  with constant messages. Recently, [24] reduced that communication to  $1 + o(1)$  messages per user. We aim to obtain instance-optimal error, while keeping the  $1 + o(1)$  per-client message complexity of [24].

# 3 Preliminaries

We use the following notation:  $\mathbb{Z}$  is the domain of all integers,  $\mathbb{Z}_{\geq 0}$  non-negative integers, and  $\mathbb{Z}_+$  positive integers. Let  $D = (x_{1},x_{2},\ldots ,$ $x_{n})$  , where user  $i$  holds an integer  $x_{i}$  from  $\{0\} \cup [U]$  . For simplicity, we assume that  $U$  is a power of 2. We would like to estimate  $\mathrm{Sum}(D) = \sum_{i}x_{i}$  . For brevity, we often interpret  $D$  as a multiset, and  $D\cap [a,b]$  denotes the multiset of elements of  $D$  that fall into  $[a,b]$  We introduce two auxiliary functions:  $\mathrm{Count}(D)$  is the cardinality of  $D$  (duplicates are counted);  $\mathrm{Max}(D,k)$  is the kth largest value of  $D$  , or more precisely,

$$
\operatorname {M a x} (D, k) := \max  \left\{t: \operatorname {C o u n t} (D \cap [ t, U ]) \geq k \right\}.
$$

# 3.1 Differential Privacy

Definition 1 (Differential privacy). For  $\varepsilon, \delta > 0$ , an algorithm  $\mathcal{M}: \mathcal{X}^n \to \mathcal{Y}$  is  $(\varepsilon, \delta)$ -differentially private (DP) if for any neighboring instances  $D \sim D'$  (i.e.,  $D$  and  $D'$  differ by a single element),  $\mathcal{M}(D)$  and  $\mathcal{M}(D')$  are  $(\varepsilon, \delta)$ -indistinguishable, i.e., for any subset of outputs  $Y \subseteq \mathcal{Y}$ ,

$$
\Pr [ \mathcal {M} (D) \in Y ] \leq e ^ {\varepsilon} \cdot \Pr [ \mathcal {M} (D ^ {\prime}) \in Y ] + \delta .
$$

The privacy parameter  $\varepsilon$  is typically between 0.1 and 10, while  $\delta$  should be much smaller than  $1/n$ .

All DP models can be captured by the definition above by appropriately defining  $\mathcal{M}(D)$ . In central-DP,  $\mathcal{M}(D)$  is just the output of data curator; in local-DP, the local randomizer  $\mathcal{R}:\mathcal{X}\to \mathcal{Z}$  outputs a message in  $\mathcal{Z}$ , and  $\mathcal{M}(D)$  is defined as the vector  $(\mathcal{R}(x_1),\mathcal{R}(x_2),\dots,\mathcal{R}(x_n))$ ; in shuffle-DP,  $\mathcal{R}:\mathcal{X}\rightarrow \mathbb{N}^{\mathcal{Z}}$  outputs a multiset of messages and  $\mathcal{M}(D)$  is the (multiset) union of the  $\mathcal{R}(x_i)$ 's.

DP enjoys the following properties regardless of the specific model:

Lemma 3.1 (Post Processing [19]). If  $\mathcal{M}$  satisfies  $(\varepsilon, \delta)$ -DP and  $\mathcal{M}'$  is any randomized mechanism, then  $\mathcal{M}'(\mathcal{M}(D))$  satisfies  $(\varepsilon, \delta)$ -DP.

Lemma 3.2 (Sequential Composition [19]). If  $\mathcal{M}$  is a (possibly adaptive) composition of differentially private mechanisms  $\mathcal{M}_1, \ldots, \mathcal{M}_k$ , where each  $\mathcal{M}_i$  satisfies  $(\varepsilon, \delta)$ -DP, then  $\mathcal{M}$  satisfies  $(\varepsilon', \delta')$ -DP, where

(1)  $\varepsilon^{\prime} = k\varepsilon$  and  $\delta^{\prime} = k\delta$  [Basic Composition]  
(2)  $\varepsilon' = \varepsilon \sqrt{2k\log\frac{1}{\delta''} + k\varepsilon(e^{\varepsilon} - 1)}$  and  $\delta' = k\delta + \delta''$  for any  $\delta'' > 0$ . [Advanced Composition]

Lemma 3.3 (Parallel Composition [37]). Let  $\mathcal{X}_1, \ldots, \mathcal{X}_k$  each be a subdomain of  $\mathcal{X}$  that are pairwise disjoint, and let each  $\mathcal{M}_i: \mathcal{X}_i^n \to \mathcal{Y}$  be an  $(\varepsilon, \delta)$ -DP mechanism. Then  $\mathcal{M}(D) := (\mathcal{M}_1(D \cap \mathcal{X}_1), \ldots, \mathcal{M}_k(D \cap \mathcal{X}_k))$  also satisfies  $(\varepsilon, \delta)$ -DP.

# 3.2 Sum Estimation in Central-DP

In central-DP, one of the most widely used DP mechanisms is the Laplace mechanism:

Lemma 3.4 (Laplace Mechanism). Given any query  $Q: \{0,1,\ldots ,U\} ^n$ $\rightarrow \mathbb{R}$ , the global sensitivity is defined as  $\mathrm{GS}_Q = \max_{D\sim D'}\left|Q(D) - Q(D')\right|$ . The mechanism  $\mathcal{M}(D) = Q(D) + \mathrm{GS}_Q / \varepsilon \cdot \mathrm{Lap}(1)$  preserves  $(\varepsilon ,0)$ -DP, where  $\mathrm{Lap}(1)$  denotes a random variable drawn from the unit Laplace distribution.

For the sum estimation problem,  $\mathrm{GS}_Q = U$ , which means that the Laplace mechanism yields an error of  $O(U / \varepsilon)$ . As mentioned in Section 1, although such an error bound is already worst-case optimal, it is not very meaningful when typical data are much smaller than  $\mathrm{GS}_Q = U$ .

Clipping mechanism The clipping mechanism has been widely used to achieve an instance-specific error bound depending on  $\operatorname{Max}(D)$ . It first finds a clipping threshold  $\tau$ , and then applies the Laplace mechanism on  $\operatorname{Clip}(D, \tau)$  with  $\mathrm{GS}_Q = \tau$ . The clipping introduces a bias of  $\operatorname{Max}(D) \cdot |\{i \in [n] \mid x_i > \tau\}|$ , so it is important to choose a  $\tau$  that balances the DP noise and bias. In the central model, the best result is [18], which finds a  $\tau$  between  $\operatorname{Max}(D, \log \log U / \varepsilon)$  and  $2 \cdot \operatorname{Max}(D)$ . Plugging this  $\tau$  into the clipping mechanism yields an error of  $O\big(\operatorname{Max}(D) \cdot \log \log U / \varepsilon\big)$ .

# 3.3 Sum Estimation in Shuffle-DP

In shuffle-DP, the state-of-the-art protocol for sum estimation is proposed by Ghazi et al. [24] and achieves an error that is  $1 + o(1)$  times that of the Laplace mechanism and each user sends  $1 + o(1)$  messages in expectation. Both are optimal (in the worst-case sense) up to lower-order terms. We briefly describe their protocol below as it will also be used in our protocols.

Each user  $i$  first sends  $x_{i}$  if it is non-zero. To ensure privacy, users additionally send noises drawn from  $\{-U,\dots ,U\} -\{0\}$  based on an ingeniously designed distribution  $\mathcal{P}$ , such that most noises cancel out while the remaining noises add up to a random variable drawn from the discrete Laplace distribution with scale  $(1 - \lambda)\varepsilon$  for some parameter  $\lambda$ . The cancelled out noises are meant to flood the messages containing the true data  $x_{i}$  so as to ensure  $(\lambda \varepsilon ,\delta)$ -DP. Thus, the entire protocol satisfies  $(\varepsilon ,\delta)$ -DP.

Algorithm 1: Randomizer of BaseSumDP [24].  
Input:  $x_{i},\varepsilon ,\delta ,n,U,\lambda ,\zeta$    
1  $U^{\prime},x_i^{\prime}\gets U,x;$    
2 if  $U > \sqrt{n / \zeta}$  then  $\begin{array}{rl} & {/*\mathrm{Randomized~rounding~of}x_i/*}\\ & {B\leftarrow \left[U / (\sqrt{n / \zeta})\right];}\\ & {U^{\prime}\leftarrow \sqrt{n};}\\ & {p\leftarrow \left[x_i / B\right] - x_i / B;}\\ & {x_i^{\prime}\leftarrow \left\{\left[x_i / B\right]\quad \mathrm{with~probability~}p\right.}\\ & {\left.\left[\left[x_i / B\right] - 1\quad \mathrm{with~probability~}1 - p\right.;\right.} \end{array}$    
6  $S_{i}\gets \{\}$    
8 if  $x_{i}^{\prime}\neq 0$  then  
9 Add  $x_{i}^{\prime}$  into  $S_{i}$    
10 end  
/\* Sample a vector from  $\mathcal{P}*$    
11  $(z^{-U^{\prime}},\dots,z^{-1},z^{1},\dots,z^{U^{\prime}})\sim \mathcal{P}(\varepsilon ,\delta ,n,\lambda ,U^{\prime})$    
12 for  $j\gets -U^{\prime}, - U^{\prime} + 1,\dots , - 1,1,\dots ,U^{\prime} - 1,U^{\prime}$  do  
13 Add  $z_{j}$  copies of  $j$  into  $S_{i}$    
14 end  
15 Send  $S_{i}$

Algorithm 2: Analyzer of BaseSumDP [24].  
Input:  $R = \cup_{i}S_{i}$  with  $S_{i}$  from user  $i,\varepsilon ,\delta ,n,U,\lambda ,\zeta$  1 Sum(D)  $\leftarrow \sum y\in Ry;$  2 if  $U > \sqrt{n}$  then 3 B  $\leftarrow \left[U / (\sqrt{n / \zeta})\right];$  4 Sum(D)  $\leftarrow \widetilde{\mathrm{Sum}} (D)\cdot B;$  5 return Sum(D);

For a large  $U$ , their protocol should be applied after reducing the domain size to  $\sqrt{n / \zeta}$  for some  $\zeta = o(1)$ . More precisely, we first randomly round each  $x_{i}$  to a multiple of  $\frac{U}{\sqrt{n / \zeta}}$ . This introduces an additional error of  $O\left(\sqrt{\zeta} U\right)$ , which is a lower-order term in the error bound. Meanwhile, it reduces the noise messages to  $O\left(\log^{2}n\log (1 / \delta) / (\varepsilon \lambda \sqrt{\zeta n})\right) = o(1)$ . The detailed randomizer and analyzer are given in Algorithm 1 and 2. The analyzer obviously runs in  $O(n)$  time, and they show how to implement the randomizer in time  $O\left(\min (U,\sqrt{n})\right)$ . The following lemma summarizes their protocol:

Lemma 3.5. Given any  $\varepsilon >0$ ,  $\delta >0$ ,  $n$ ,  $U$ , any  $\lambda$  and any  $\zeta$ , BaseSumDP solves the sum estimation problem under shuffle-DP with the following guarantees:

(1) The messages received by the analyzer satisfy  $(\varepsilon, \delta)$ -DP;  
(2) With probability at least  $1 - \beta$ , the error is bounded by  $(\zeta + \frac{1}{\varepsilon(1 - \lambda)}) \cdot U \ln (2 / \beta)$ ;  
(3) In expectation, each user sends

$$
\mathrm {I} (x _ {i} \neq 0) + O \left(\frac {\log^ {2} n \log (1 / \delta)}{\varepsilon \lambda \sqrt {\zeta n}}\right)
$$

messages with each containing  $O\left(\min \left(\log n, \log U\right)\right)$  bits.

Remark: Setting  $\lambda, \zeta = o(1)$  yields an error of  $1 + o(1)$  error and  $1 + o(1)$  messages. In this paper, we will invoke BaseSumDP with  $\lambda = 0.1$  and  $\zeta = \min(0.1, \frac{0.1}{\varepsilon})$ . With this setting, the error bound is  $1.3 \cdot U \ln(2/\beta)/\varepsilon$  and the message complexity is still  $1 + o(1)$ .

Combining the clipping technique with BaseSumDP immediately leads to a two-round protocol in shuffle-DP: In round one, we find  $\tau$ ; in round two, we invoke BaseSumDP on  $\mathrm{Clip}(D,\tau)$ . This approach was suggested in [27]. However, since the optimal central-model  $\tau$ -finding algorithm [18] cannot be used in the shuffle model, [27] instead used the complicated range-counting protocol of [22] to find a  $\tau$  such that

$$
\operatorname {M a x} (D, k) \leq \tau \leq \operatorname {M a x} (D) \tag {1}
$$

for some  $k = \tilde{O}\big(\log^{3.5}U\sqrt{\log(1 / \delta)} /\varepsilon \big)$ . Plugging this  $\tau$  into the clipping mechanism yields an error of  $O(\mathrm{Max}(D)\cdot k)$ . The message complexity of their protocol is  $\tilde{O}\big(\log^6 U\log (1 / \delta) / \varepsilon \big)$ , dominated by the range-counting protocol [22].

# 4 A Straw-man One-Round Protocol

We first present a simple one-round shuffle-DP protocol for the sum estimation problem. Although it does not achieve either the desired error or communication rates from Section 1, it provides a foundation for our final solution.

# 4.1 Domain Compression

Our first observation is it is not necessary to consider all possible  $\tau \in \{0\} \cup [U]$ . Instead, we only need to consider  $\tau \in \{0,1,2,4,\dots ,U\}$ . Specifically, we map the dataset  $D$  to<sup>6</sup>

$$
\overline {{D}} = \left\{\left\lceil \log (x _ {1}) \right\rceil , \left\lceil \log (x _ {2}) \right\rceil , \dots , \left\lceil \log (x _ {n}) \right\rceil \right\}.
$$

Note that this compresses the domain from  $\{0\} \cup [U]$  to  $\{-1,0\} \cup [\log U]$ . After compressing the domain size from  $U + 1$  to  $\log U + 2$ , running the round-one protocol of [27] on  $\overline{D}$  can now find a  $\bar{\tau}$  such that

$$
\operatorname {M a x} (\bar {D}, k) \leq \bar {\tau} \leq \operatorname {M a x} (\bar {D}), \tag {2}
$$

for some  $k = \tilde{O}\big((\log \log U)^{3.5}\sqrt{\log(1 / \delta)} /\varepsilon \big)$

In the second round, we use  $\tau = 2^{\bar{\tau}}$  as the clipping threshold and invoke BaseSumDP on  $D$ . Note that we always have  $\tau \leq 2 \cdot \mathrm{Max}(D)$ . Furthermore,  $D$  contains at most  $k$  elements that are strictly larger than  $\tau$ , so the clipping mechanism yields an error of  $O(\mathrm{Max}(D) \cdot k)$ .

In addition to reducing the error, domain compression also reduces the message complexity of the first round from  $\tilde{O}((\log U)^6 \log(1/\delta)/\epsilon)$  to  $\tilde{O}((\log \log U)^6 \log(1/\delta)/\varepsilon)$ . The message complexity of the second round is the same as that of BaseSumDP, i.e.,  $1 + o(1)$ .

# 4.2 Try All Possible  $\tau$

The domain compression technique narrows down the possible values for  $\tau$  to just  $\log U + 2$ . This allows us to try all possible  $\tau$  simultaneously. We can run  $\log U + 2$  instances of BaseSumDP, each with a different  $\tau = 0,1,2,4,\ldots,U$ . That is, each client  $x_{i}$  runs BaseSumDP  $\log U + 2$  times, each time clipping its data  $x_{i}$  with a different threshold before the randomizer protocol, and the analyzer computes  $\log U + 2$  different sums, one for each threshold.

![](images/a103afd814d2473241c74d9308bb0b15f09c8ab88d4eaa824421942143382e0f.jpg)  
Figure 1: An illustration of our protocol for sum estimation.  $U = 2^{10}$ ,  $\varepsilon = 1$ , and  $\beta = 0.1$ .

All these are done concurrently to the protocol for finding  $\bar{\tau}$ . Finally, the analyzer will return the output of the BaseSumDP instance that has been executed with the correct  $\tau = 2^{\bar{\tau}}$ . However, the  $\log U + 2$  instances of BaseSumDP must split the privacy budget using sequential composition<sup>7</sup>. More precisely, we run each instance with privacy budget  $\varepsilon / (2(\log U + 2))$ , while reserving the other  $\varepsilon / 2$  privacy budget for finding  $\bar{\tau}$ . Thus, the BaseSumDP instance with clipping threshold  $\tau$  must inject a DP noise of scale  $O(\tau \log U / \varepsilon)$ . The clipping still introduces a bias of  $O(\mathrm{Max}(D) \cdot k)$ , so the total error becomes  $\tilde{O}(\mathrm{Max}(D) \cdot (\log U + \sqrt{\log(1 / \delta)}) / \varepsilon)$ .

In terms of the message complexity, these  $O(\log U)$  BaseSumDP instances together send  $O(\log U)$  messages per user, in addition of the  $O((\log \log U)^6\log (1 / \delta) / \varepsilon)$  messages for finding  $\bar{\tau}$ . So the message complexity is now  $O(\log U + \log (1 / \delta) / \varepsilon)$ .

Simple tweaks to this straw-man solution do not give the desired properties. For instance, one may compress the domain to  $\{0,1,c,c^2,\ldots\}$  for some  $c \geq 2$ . This lowers the message complexity to  $O(\log_c U + \log(1/\delta)/\varepsilon)$  and each BaseSumDP instance has a privacy budget of  $\varepsilon/\log_c U$ . But now  $\tau$  may be as large as  $c \cdot \operatorname{Max}(D)$ , so the error increases to  $O(\operatorname{Max}(D) \cdot c \log_c U/\varepsilon)$ . Thus, new ideas are needed to achieve our desiderata in a one-round protocol.

# 5 Our Protocol

In this section, we present our single-round protocol that achieves both optimal error and message complexity.

# 5.1 Domain Partitioning

We see that the  $O(\log U)$  factor blowup in the error of the strawman solution is due to the  $\log U + 2$  BaseSumDP instances splitting the privacy budget using sequential composition. In order to avoid the splitting, our idea is to partition the domain and then use parallel composition. More precisely, we partition the domain into  $\log U + 1$  disjoint sub-domains: [1, 1], [2, 2], [3, 4], [5, 8], ...,  $[U / 2 + 1, U]$ . It is clear that, for any  $D$ , we have

$$
\operatorname {S u m} (D) = \sum_ {j = 0} ^ {\log U} \operatorname {S u m} \left(D \cap \left[ 2 ^ {j - 1} + 1, 2 ^ {j} \right]\right).
$$

Furthermore, for any  $\tau = 1,2,4,\ldots ,U$ , the clipped sum is precisely the sum in the first  $\log \tau +1$  sub-domains:

$$
\operatorname {S u m} \left(\operatorname {C l i p} (D, \tau)\right) = \sum_ {j = 0} ^ {\log \tau} \operatorname {S u m} \left(D \cap [ 2 ^ {j - 1} + 1, 2 ^ {j} ]\right).
$$

Therefore, it suffices to estimate  $\mathrm{Sum}\big(D\cap [2^{j - 1} + 1,2^j ]\big)$  for each  $j\in 0,1,\ldots ,\log U$  . Importantly, since these sub-domains are disjoint, parallel composition can be applied and we can afford a privacy budget of  $\varepsilon$  on each sub-domain. We thus run a BaseSumDP instance on each  $D\cap [2^{j - 1} + 1,2^j ]$  , which returns an estimate

$$
\widetilde {\operatorname {S u m}} \left(D \cap [ 2 ^ {j - 1} + 1, 2 ^ {j} ]\right) :=
$$

$$
\operatorname {S u m} \left(D \cap [ 2 ^ {j - 1} + 1, 2 ^ {j} ]\right) + \operatorname {L a p} (2 ^ {j} / \varepsilon).
$$

Then for any  $\tau = 1,2,4,\dots ,U$  we estimate  $\mathrm{Sum}(\mathrm{Clip}(D,\tau))$  as

$$
\widetilde {\operatorname {S u m}} \left(D \cap [ 1, \tau ]\right) = \sum_ {j = 0} ^ {\log \tau} \widetilde {\operatorname {S u m}} \left(D \cap [ 2 ^ {j - 1} + 1, 2 ^ {j} ]\right).
$$

Importantly, the total noise level in  $\widetilde{\mathrm{Sum}}\big(D\cap [1,\tau ]\big)$  is still bounded by  $O(\tau /\varepsilon)$ , as the noise levels from the sub-domains form a geometric series. This ensures that the DP noise is bounded by  $O(\mathrm{Max}(D) / \varepsilon)$  as long as we choose a  $\tau \leq 2\cdot \mathrm{Max}(D)$ .

Meanwhile, this domain partitioning lowers the total message complexity of all the  $\log U + 1$  BaseSumDP instances to  $1 + o(1)$ . This is because after domain partitioning, each user has a nonzero input only in one sub-domain, and the BaseSumDP protocol sends out  $o(1)$  message when  $x_{i} = 0$ .

# 5.2 Finding  $\tau$  with No Extra Cost

It remains to deal with the impractical  $\tau$ -selection protocol used in [27], which has a message complexity of  $O((\log \log U)^6 \log (1 / \delta) / \varepsilon)$  and finds a  $\tau$  such that

$$
\operatorname {M a x} (D, k) \leq \tau \leq 2 \cdot \operatorname {M a x} (D), \tag {3}
$$

for some  $k = \tilde{O}\big((\log \log U)^{3.5}\sqrt{\log(1 / \delta)} /\varepsilon \big)$ . Recall that the bias introduced by the clipping is  $O(\mathrm{Max}(D)\cdot k)$ .

It turns out that we can find a  $\tau$  that achieves the optimal  $k = O(\log \log U / \varepsilon)$  with no extra cost at all! To illustrate the idea, first consider the non-private setting where we have access to the exact values of  $\mathrm{Sum}\big(D\cap [2^{j - 1} + 1,2^j ]\big)$  for each  $j = 0,1,2,\ldots ,\log U$ . Then it is easy to see that the last  $j$  on which  $\mathrm{Sum}\big(D\cap [2^{j - 1} + 1,2^j ]\big) > 0$

Algorithm 3: Randomizer of SumDP.  
Input:  $x_{i},\varepsilon ,\delta ,\beta ,n,U$    
1 for  $j\gets 0,1,2,\ldots ,\log U$  do  $\begin{array}{rl} & {\star \text{The messages for estimating}\mathrm{Sum}\big(D\cap [2^{j - 1} + 1,2^j ]\big)\\ & {S_i^{[2^{j - 1} + 1,2^j ]}\leftarrow \mathrm{Randomizer}\Big(x_i\cdot \mathbf{I}(x_i\in [2^{j - 1} + 1,2^j ]),\varepsilon ,\delta ,n,2^j\Big)\text{of BaseSumDP}} \end{array}$    
2  $\begin{array}{r l} & S_{i}^{[2^{j - 1} + 1,2^{j}]}\\ & \text{end}\\ & \text{Send}\{S_{i}^{[2^{j - 1} + 1,2^{j}]}\}_{j\in \{0,1,2,\dots,\log U\}}; \end{array}$

Algorithm 4: Analyzer of SumDP.  
Input:  $\left\{R^{[2^{j - 1} + 1,2^j ]} = \cup_iS_i^{[2^{j - 1} + 1,2^j ]}\right\}_{j\in \{0,1,2,\ldots ,\log U\}}$  with  $S_{i}^{[2^{j - 1} + 1,2^{j}]}$  from user  $i,\varepsilon ,\delta ,\beta ,n,U$    
1  $\tau \gets 0$    
2 for  $j\gets 0,1,2,\dots ,\log U$  do   
3  $\begin{array}{rl} & {\widetilde{\mathrm{Sum}} (D\cap [2^{j - 1} + 1,2^j])\gets \sum_{y\in R^{[2^{j - 1} + 1,2^j]}}y;}\\ & {/*Set~\tau = 2^j~for~last~j~passing~the~condition~of~(4)~*/}\\ & {\mathrm{if~}\widetilde{\mathrm{Sum}} (D\cap [2^{j - 1} + 1,2^j]) > 1.3\cdot 2^j\cdot \ln \left(2(\log U + 1) / \beta\right) / \varepsilon \mathrm{then}}\\ & {\mid \tau \gets 2^j;}\\ & {\mathrm{end}} \end{array}$    
4   
5   
6 end   
7 end   
8 Sum(D)  $\leftarrow \sum_{j\in \{0,1,2,\dots ,\log \tau \}}\widetilde{\mathrm{Sum}} (D\cap [2^{j - 1} + 1,2^{j}])$    
9 return Sum(D)

yields a  $\tau = 2^j$  such that  $\operatorname{Max}(D) \leq \tau \leq 2 \cdot \operatorname{Max}(D)$ , i.e., we can achieve (3) with  $k = 1$ . In the private setting, however, due to having access only to the noisy estimates  $\widetilde{\operatorname{Sum}}\big(D \cap [2^{j-1} + 1, 2^j]\big)$ , we may easily overshoot: With probability at least  $1/2$ , the last sub-domain has  $\widetilde{\operatorname{Sum}}\big(D \cap [\tau/2 - 1, \tau]\big) > 0$  (even if it is empty), which would set  $\tau = U$ .

To prevent this overshooting, our idea is to use a higher bar. Instead of finding the last  $j$  on which  $\mathrm{Sum}\big(D\cap [2^{j - 1} + 1,2^j ]\big) > 0$  we change the condition to

$$
\widetilde {\operatorname {S u m}} \left(D \cap [ 2 ^ {j - 1} + 1, 2 ^ {j} ]\right) > 1. 3 \cdot 2 ^ {j} \cdot \ln \left(2 (\log U + 1) / \beta\right) / \varepsilon . \tag {4}
$$

The RHS of (4) follows from the error bound of BaseSumDP (see the remark after Lemma 3.5), where we replace  $U$  with  $2^{j}$  (since the largest value in this sub-domain is  $2^{j}$ ) and replace  $\beta$  with  $\beta / (\log U + 1)$ , so that when this sub-domain is empty, (4) happens with probability at most  $\beta / (\log U + 1)$ . Then by a union bound, with probability at least  $1 - \beta$ , none of the empty sub-domains passes the condition (4). In this case, we are guaranteed to find a  $\tau = 2^{j} \leq 2 \cdot \operatorname{Max}(D)$ , namely, we will not overshoot. Meanwhile, we can also show that we will not undershoot too much, either. More precisely, with probability at least  $1 - \beta$ , there are at most  $O(\log (\log U / \beta) / \varepsilon)$  elements greater than  $2^{j}$ . Therefore, plugging  $\tau = 2^{j}$  into the clipping mechanism yields the optimal central-DP error of  $O(\operatorname{Max}(D) \cdot \log (\log U / \beta) / \varepsilon)$ .

To summarize, our final protocol works as follows. After domain partitioning, each user  $i$  executes an instance of BaseSumDP for every sub-domain  $[2^{j-1} + 1, 2^j]$  with the input  $x_i \cdot \mathbf{I}(x_i \in [2^{j-1} + 1, 2^j])$  and the whole privacy budget  $\varepsilon$ ,  $\delta$ . As all the messages are shuffled together, they need to identify themselves with which BaseSumDP instance they belong to. This just requires extra

$O(\log \log U)$  bits. From the perspective of the analyzer, based on the received messages, we compute  $\widetilde{\mathrm{Sum}}\big(D\cap [2^{j - 1} + 1,2^j ]\big)$  for each  $j\in \{0,1,\ldots ,\log U\}$ . Then,  $\tau$  is set to  $2^{j}$  for the last  $j$  passing condition (4). Finally, we sum up all  $\widetilde{\mathrm{Sum}}\big(D\cap [2^{j - 1} + 1,2^j ]\big)$  for  $j\leq \log \tau$ . The detailed algorithms for the randomizer and analyzer are presented in Algorithm 3 and Algorithm 4. Besides, we give an example to demonstrate the protocol in Figure 1.

Theorem 5.1. Given any  $\varepsilon >0$ ,  $\delta >0$ ,  $n\in \mathbb{Z}_{+}$ , and  $U\in \mathbb{Z}_{+}$ , for any  $D\in [U]^n$ , SumDP achieves the following:

(1) The messages received by the analyzer preserves  $(\varepsilon, \delta)$ -DP;  
(2) With probability at least  $1 - \beta$ , the error is bounded by

$$
O \left(\operatorname {M a x} (D) \cdot \log (\log U / \beta) / \varepsilon\right);
$$

(3) In expectation, each user sends

$$
1 + O \left(\log U \cdot \log^ {2} n \cdot \log (1 / \delta) / (\varepsilon \sqrt {n})\right)
$$

messages with each containing  $O\left(\min \left(\log n, \log U\right)\right)$  bits.

Proof. For privacy, invoking Lemma 3.5, we have that for every  $j \in \{0,1,2,\dots,\log U\}$ ,  $R^{[2^{j-1}+1,2^j]}$  preserves  $(\varepsilon, \delta)$ -DP. Given that each  $x_i$  only has an impact on a single  $R^{[2^{j-1}+1,2^j]}$ , it follows that the collection  $\left\{R^{[2^{j-1}+1,2^j]}\right\}_{j \in \{0,1,2,\dots,\log U\}}$  preserves  $(\varepsilon, \delta)$ -DP.

For utility, Lemma 3.5 ensures that for any  $j \in \{0,1,2,\dots,\log U\}$ , with probability at least  $1 - \frac{\beta}{\log U + 2}$ , we have

$$
\begin{array}{l} \left. \right.\left| \widetilde {\operatorname {S u m}} \left(D \cap [ 2 ^ {j - 1} + 1, 2 ^ {j} ]\right) - \operatorname {S u m} \left(D \cap [ 2 ^ {j - 1} + 1, 2 ^ {j} ]\right)\right| \\ \leq 1. 3 \cdot 2 ^ {j} \cdot \ln (2 (\log U + 2) / \beta) / \varepsilon . \tag {5} \\ \end{array}
$$

Aggregating probabilities across all  $j$  yields that, with probability at least  $1 - \beta$ , (5) holds across all  $j$ .

First, (5) implies  $\tau$  will not surpass  $\left\lceil \log \left(\operatorname {Max}(D)\right)\right\rceil$

$$
\tau \leq \left\lceil \log \left(\operatorname {M a x} (D)\right)\right\rceil .
$$

Combining this with (5), we have

$$
\begin{array}{l} \Big| \sum_ {j = 0} ^ {\log (\tau)} \left(\widetilde {\operatorname {S u m}} \left(D \cap [ 2 ^ {j - 1} + 1, 2 ^ {j} ]\right) - \operatorname {S u m} \left(D \cap [ 2 ^ {j - 1} + 1, 2 ^ {j} ]\right)\right) \Bigg | \\ = O \left(\operatorname {M a x} (D) \cdot \log (\log U / \beta) / \varepsilon\right). \tag {6} \\ \end{array}
$$

Meanwhile, with (5), we also have that all sub-domains over  $\tau$  will not contain too many elements: for any  $j > \log (\tau)$

$$
\operatorname {S u m} \left(D \cap [ 2 ^ {j - 1} + 1, 2 ^ {j} ]\right) \leq 2. 6 \cdot 2 ^ {j} \cdot \ln \left(2 (\log U + 2) / \beta\right) / \varepsilon ,
$$

which sequentially deduces

$$
\begin{array}{l} \sum_ {j = \log \tau + 1} ^ {\log U} \operatorname {S u m} \left(D \cap \left[ 2 ^ {j - 1} + 1, 2 ^ {j} \right]\right) \\ = O \left(\operatorname {M a x} (D) \cdot \log (\log U / \beta) / \varepsilon\right). \tag {7} \\ \end{array}
$$

Finally, (6), and (7) lead to our desired statement for the utility.

The statement for communication directly follows from Lemma 3.5 and the observation that each  $x_{i}$  uniquely corresponds to a single interval  $[2^{j - 1} + 1, 2^j]$ .

Additionally, each randomizer incurs a computational cost of  $O\big(\log U \cdot \min(U, \sqrt{n})\big)$  and each analyzer operates with a running time of  $O(n)$ .

# 6 High-Dimensional Sum Estimation

In this section, we consider the high-dimensional scenario, i.e., each  $x_{i}$  is a  $d$ -dimensional vector in  $\mathbb{Z}^d$  with  $\ell_2$  norm bounded by some given (potentially large)  $U_{\ell_2}$ . Thus,  $D$  can also be thought of as an  $n \times d$  matrix. Let  $\operatorname{Max}_{\ell_2}(D) \coloneqq \max_{x_i \in D} \| x_i \|_2$  be the maximum  $\ell_2$  norm among the elements (columns) of  $D$ . The goal is to estimate  $\operatorname{Sum}(D) = \sum_{i} x_{i}$  with small  $\ell_2$  error. For each  $x_{i} \in \mathbb{Z}^{d}$  and any  $k \in [d]$ , we use  $x_{i}^{k}$  to denote its  $k$ -th coordinate.

In the central model, the standard Gaussian mechanism achieves an error of  $O\left(U_{l_2}\sqrt{d\log(1 / \delta)} /\varepsilon\right)$ , which is worst-case optimal up to logarithmic factors [35]. The best clipping mechanism for this problem [17] achieves an error of

$$
O \left(\operatorname {M a x} _ {\ell_ {2}} (D) \cdot \left(\sqrt {d \log (1 / \delta)} + \log \log \left(U _ {\ell_ {2}}\right)\right) / \varepsilon\right).
$$

In the shuffle model, [27] presented a two-round protocol achieving a (theoretically) similar bound:

$$
\begin{array}{l} \tilde {O} \left(\operatorname {M a x} _ {\ell_ {2}} (D) \cdot \left(\sqrt {d \log (n d) \log (1 / \delta)} \right. \right. \\ \left. + \log^ {3. 5} U _ {\ell_ {2}} \cdot \sqrt {\log (1 / \delta)}\right) / \varepsilon\Biggr). \\ \end{array}
$$

But similar to their 1D protocol, this algorithm is not practical due to the  $\log^{3.5}U_{\ell_2}$  factor and the use of the complicated range-counting shuffle-DP protocol of [22].

In this section, we present a simple and practical one-round shuffle-DP protocol that achieves an error of

$$
O \left(\operatorname {M a x} _ {\ell_ {2}} (D) \cdot \sqrt {d \log (n d) \log (1 / \delta)} \cdot \log \log \left(U _ {\ell_ {2}}\right) / \varepsilon\right).
$$

# 6.1 Random Rotation

As in [27], we first perform a random rotation of the dataset  $D$ , resulting in  $\overline{D} = WD$ . Here,  $W$  denotes a rotation matrix, constructed as per the following lemma:

Lemma 6.1 ([3]). Let  $W = HP$ , where  $H$  is the Hadamard matrix and  $P$  is a diagonal matrix whose diagonal entry is independently and randomly sampled from  $\{-1, +1\}$ . Then, for any  $x \in \mathbb{Z}_{\geq 0}^d$ , and any  $\beta > 0$ , we have

$$
(1) W x \in \mathbb {Z} ^ {d} a n d \| W x \| _ {2} = \sqrt {d} \| x \| _ {2}
$$

(2)

$$
\Pr \left[ \left\| W x \right\| _ {\infty} \geq \| x \| _ {2} \cdot \sqrt {2 \log (4 d / \beta)} \right] \leq \beta .
$$

The first property means, matrix  $W$  performs a rotation while preserving the integer domain, aside from scaling the vector by a factor of  $\sqrt{d}$ . The second property ensures that the random rotation spreads out the norm evenly across all dimensions. After the rotation, [27] clips each coordinate to  $O(U_{\ell_2}\log (nd))$  and invokes BaseSumDP with bounded domain size  $O(U_{\ell_2}\log (nd))$  in each dimension. To guarantee DP, they use advanced composition to allocate each dimension with the privacy budget  $\varepsilon' = \varepsilon / (2\sqrt{d\log(2 / \delta)}), \delta' = \delta / (2d)$ . This approach results in an error of  $\tilde{O}\Big(U_{\ell_2}d\sqrt{\log n\log(1 / \delta)} /\varepsilon \Big)$  for the estimation of  $\mathrm{Sum}(\overline{D})$ . Upon reorienting to the original domain with  $W^{-1}$ , the estimation of  $\mathrm{Sum}(D)$  has error  $\tilde{O}\Big(U_{\ell_2}\sqrt{d\log n\log(1 / \delta)} /\varepsilon \Big)$ . Note that the randomness in  $W$  is only needed for the utility analysis, and does not affect privacy, so it can be derived from public randomness.

# 6.2 Extending SumDP to High Dimensions

To adapt SumDP to high dimensions, one naive approach is to use the advanced composition to divide the privacy budget and apply SumDP to each dimension. This will lead to an error of

$$
\tilde {O} \left(\sqrt {d \log (1 / \delta) \cdot \log \log U _ {\ell_ {2}} \cdot \sum_ {k = 1} ^ {d} \operatorname {M a x} \left(D ^ {(k)}\right)}\right), \tag {8}
$$

where  $\operatorname{Max}(D^{(k)})$  is the maximum value in the  $k$  dimension of  $D$ . Since  $\sqrt{\sum_{k=1}^{d} \operatorname{Max}(D^{(k)}}}$  can be as large as  $\sqrt{d} \cdot \operatorname{Max}_{\ell_2}(D)$ , (8) has a  $\sqrt{d}$  degradation compared with the optimal error.

To achieve our error with a dependency on  $\sqrt{d}$ , we apply a rotation as in Lemma 6.1, and then clip each coordinate to the range  $[-c \cdot U_{\ell_2} \log(nd), c \cdot U_{\ell_2} \log(nd)]$  for some constant  $c$ . One would then apply SumDP in each dimension. However, after the rotation, the resulting domain of  $\overline{D} = HD$  spans both positive and negative integers. Note that SumDP only works on the non-negative integer domain, because its utility guarantee is based on the property that, clipping elements should only make the sum smaller, which is not true if negative numbers are present.

![](images/cff873f1b62728cf888c23c6e8ab3227b3efe1c8185be4079366e8d12833c21f.jpg)  
Figure 2: An illustration of our protocol for high-dimensional sum estimation.  $d = 8$ .

Algorithm 5: Randomizer of HighDimSumDP.  
Input:  $x_{i}\in \mathbb{Z}_{\geq 0}^{d},\varepsilon ,\delta ,\beta ,n,U_{\ell_{2}},W$    
1  $\bar{x}_i\gets Wx_i;$    
2  $\bar{x}_{+,i}\gets (\bar{x}_{+,i}^1,\bar{x}_{+,i}^2,\dots ,\bar{x}_{+,i}^d)$  with  $\bar{x}_{+,i}^{k}\gets \min \left(\bar{x}_{i}^{1}\cdot \mathbf{I}(\bar{x}_{i}^{1} > 0),U_{\ell_{2}}\sqrt{2\log(8nd / \beta)}\right)$  for any  $k\in [d]$    
3  $\bar{x}_{-,i}\gets (\bar{x}_{-,i}^{1},\bar{x}_{-,i}^{2},\dots ,\bar{x}_{-,i}^{d})$  with  $\bar{x}_{-,i}^{k}\gets \min \left(-\bar{x}_{i}^{1}\cdot \mathbf{I}(\bar{x}_{i}^{1} <   0),U_{\ell_{2}}\sqrt{2\log(8nd / \beta)}\right)$  for any  $k\in [d]$    
4  $\varepsilon^{\prime},\delta^{\prime}\gets \varepsilon /(4\sqrt{d\log(2 / \delta)}),\delta /(4d);$    
5 for  $k\gets 1,2,\ldots ,d$  do  
6 Sk+ i Randonizer (x k, e', s', n, p/(2d), U2 log(8nd/β)) of SumDP;  
7 Sk-, i Randonizer (x k, e', s', n, p/(2d), U2 log(8nd/β)) of SumDP;  
8 end  
9 Send  $\{S_{-,i}^{k}\}_{k\in [d]}$  .  $\{S_{+,i}^{k}\}_{k\in [d]};$

Algorithm 6: Analyzer of HighDimSumDP.  
Input:  $\{R_{+}^{k} = \cup_{i}S_{+,i}^{k}\}_{k\in [d]}$  and  $\{R_{-}^{k} = \cup_{i}S_{-,i}^{k}\}_{k\in [d]}$  with  $\{S_{+,i}^{k}\}_{k\in [d]}$  and  $\{S_{-,i}^{k}\}_{k\in [d]}$  from user  $i,\varepsilon ,\delta ,\beta ,n,U_{\ell_2},W$    
1  $\varepsilon^{\prime},\delta^{\prime}\gets \varepsilon /(4\sqrt{d\log(2 / \delta)}),\delta /(4d);$    
2 for  $k\gets 1,2,\ldots ,d$  do   
3  $\begin{array}{r}\widetilde{\mathrm{Sum}}_{+}^{k}(\overline{D})\leftarrow \mathrm{Analyzer}\Big(R_{+}^{k},\varepsilon^{\prime},\delta^{\prime},\beta /(2d),U_{\ell_{2}}\sqrt{2\log(8nd / \beta)}\Big)\mathrm{of~SumDP};\\ \widetilde{\mathrm{Sum}}_{-}^{k}(\overline{D})\leftarrow \mathrm{Analyzer}\Big(R_{-}^{k},\varepsilon^{\prime},\delta^{\prime},\beta /(2d),U_{\ell_{2}}\sqrt{2\log(8nd / \beta)}\Big)\mathrm{of~SumDP}; \end{array}$    
4 end   
6  $\widetilde{\mathrm{Sum}} (\overline{D})\gets \big(\widetilde{\mathrm{Sum}}_{+}^{1}(\overline{D}) - \widetilde{\mathrm{Sum}}_{-}^{1}(\overline{D}),\widetilde{\mathrm{Sum}}_{+}^{2}(\overline{D}) - \widetilde{\mathrm{Sum}}_{-}^{2}(\overline{D}),\dots ,\widetilde{\mathrm{Sum}}_{+}^{d}(\overline{D}) - \widetilde{\mathrm{Sum}}_{-}^{d}(\overline{D})\big);$    
7  $\widetilde{\mathrm{Sum}} (D)\gets W^{-1}\widetilde{\mathrm{Sum}} (\overline{D})$    
8 return  $\widetilde{\mathrm{Sum}} (D)$

A simplistic strategy is to shift the domain from  $[-c\cdot U_{\ell_2}\log (nd),c\cdot$ $U_{\ell_2}\log (nd)]$  to  $[0,2c\cdot U_{\ell_2}\log (nd)]$ , and then apply SumDP. However, this shift escalates the maximum value for each coordinate to  $\geq c\cdot U_{\ell_2}\log (nd)$ , potentially inducing an error proportional to  $U_{\ell_2}$  in the estimation of  $\mathrm{Sum}(\overline{D})$ . To fix this issue, we process the positive and negative domains separately, and then take their difference as the final estimate for  $\mathrm{Sum}(\overline{D})$ . We call this algorithm HighDimSumDP. The detailed algorithms for the randomizer and analyzer are shown in Algorithm 5 and Algorithm 6. We also show an example in Figure 2.

Theorem 6.2. Given any  $\varepsilon >0$ ,  $\delta >0$ ,  $n\in \mathbb{Z}_{+}$ , and  $U\in \mathbb{Z}_{+}$ , for any  $D\in \mathbb{Z}^{n\times d}$  with  $\mathrm{Max}_{\ell_2}(D)\leq U$ , we have

(1) The messages received by the analyzer preserves  $(\varepsilon, \delta)$ -DP;  
(2) With probability at least  $1 - \beta$ , the  $\ell_2$  error is bounded by

$$
\begin{array}{l} O \left(\operatorname {M a x} _ {\ell_ {2}} (D) \cdot \sqrt {d \log (n d / \beta) \log (1 / \delta)} \right. \\ \left. \cdot \log \left(d \log \left(U _ {\ell_ {2}}\right) / \beta\right) / \varepsilon\right); \\ \end{array}
$$

(3) In expectation, each user sends

$$
\begin{array}{l} d + O \left(d ^ {1. 5} \cdot \log \left(U _ {t _ {2}} \log (n d / \beta)\right) \right. \\ \cdot \log^ {1. 5} (d / \delta) \cdot \log^ {2} n / (\varepsilon \sqrt {n})) \\ \end{array}
$$

messages with each message containing  $O\left(\log d + \min \left(\log n, \log (U_{\ell_2})\right)\right)$  bits.

Proof. For privacy, invoking Theorem 5.1, we deduce that each of  $R_{+}^{k}$  and  $R_{-}^{k}$  adheres to  $\left(\frac{\varepsilon}{4\sqrt{d\log(2 / \delta)}},\frac{\delta}{4d}\right)$ -DP. By advanced composition, the collections of  $\{R_{+}^{k}\} k\in [d]$  and  $\{R - ^k\}_{k\in [d]}$  maintain  $(\varepsilon ,\delta)$ -DP.

Regarding utility, Lemma 6.1 guarantees, with probability at least  $1 - \frac{2}{\beta}$ , for every  $i \in [n]$  and  $j \in [d]$ , we have

$$
\left| \bar {x} _ {i} ^ {k} \right| \leq \operatorname {M a x} _ {\ell_ {2}} (D) \cdot \sqrt {2 \log (8 n d / \beta)}, \tag {9}
$$

which further implies

$$
\sum_ {i} \bar {x} _ {i} = \sum_ {i} \bar {x} _ {+, i} - \sum_ {i} \bar {x} _ {-, i}. \tag {10}
$$

Subsequently, Theorem 5.1 coupled with Equation 9 implies that for each  $k \in [d]$ , with probability at least  $1 - \frac{\beta}{2d}$

$$
\begin{array}{l} \left| \widetilde {\operatorname {S u m}} _ {+} ^ {k} (\bar {D}) - \sum_ {i} \bar {x} _ {+, i} ^ {k} \right| = O \left(\operatorname {M a x} _ {\ell_ {2}} (D) \cdot \sqrt {d \log (1 / \delta)} \right. \\ \left. \cdot \sqrt {\log (n d / \beta)} \cdot \log \left(d \log \left(U _ {\ell_ {2}}\right) / \beta\right) / \varepsilon\right) \tag {11} \\ \end{array}
$$

and

$$
\begin{array}{l} \left| \widetilde {\operatorname {S u m}} _ {-} ^ {k} (\bar {D}) - \sum_ {i} \bar {x} _ {-, i} ^ {k} \right| = O \left(\operatorname {M a x} _ {\ell_ {2}} (D) \cdot \sqrt {d \log (1 / \delta)} \right. \\ \left. \cdot \sqrt {\log (n d / \beta)} \cdot \log \left(d \log \left(U _ {\ell_ {2}}\right) / \beta\right) / \varepsilon\right) \tag {12} \\ \end{array}
$$

Combining the probabilities across all  $k \in [d]$ , we have with probability at least  $1 - \frac{\beta}{2}$ , (11) and (12) hold for all dimensions.

By synthesizing (10), (11), and (12), we

$$
\begin{array}{l} \left\| \widetilde {\operatorname {S u m}} (\bar {D}) - \operatorname {S u m} (\bar {D}) \right\| _ {2} \\ = \frac {1}{\sqrt {d}} \cdot \left\| \widetilde {\operatorname {S u m}} (\bar {D}) - \operatorname {S u m} (\bar {D}) \right\| _ {2} \\ = O \left(\operatorname {M a x} _ {\ell_ {2}} (D) \cdot \sqrt {d \log (n d / \beta) \log (1 / \delta)}\right) \\ \left. \cdot \log \left(d \log \left(U _ {\ell_ {2}}\right) / \beta\right) / \varepsilon\right) \\ \end{array}
$$

Finally, our assertion on communication cost derives from (9), Theorem 5.1, along with the observation that for any  $i \in [n]$  and  $k \in [d]$ , either  $\bar{x}_{+,i}^{k}$  or  $\bar{x}_{-,i}^{k}$  is necessarily zero.

# 7 Sparse Vector Aggregation

As the last application of our technique, we study the sparse vector aggregation problem. In this problem, each  $x_{i}$  is a binary vector in  $\{0,1\}^{d}$ . We use  $(\mathrm{Max}_{\ell_2}(D))^2 = \max_i\| x_i\| _1$  to quantify the data's sparsity and are interested in the sparse case where  $(\mathrm{Max}_{\ell_2}(D))^2\ll d$ . We want to estimate  $\mathrm{Sum}(D)$  with an  $\ell_{\infty}$  error  $\mathrm{Max}_{\ell_2}(D) / \varepsilon \cdot$  poly  $\log (d / \delta)$ . Meanwhile, we would like the message complexity of each user  $i$  to depend on  $\| x_{i}\|_{1}$ , i.e., the number of 1's in  $x_{i}$ . Note that the  $\ell_2$  error in Theorem 6.2 can only imply the same  $\ell_{\infty}$  error,

namely, it is  $\sqrt{d}$  times larger than desired. Moreover, it requires  $d$  messages per user.

# 7.1 Clipping on Sparsity

If an upper bound of sparsity  $S \geq \left(\mathrm{Max}_{\ell_2}(D)\right)^2$  is given, we can estimate the count for each coordinate independently with the privacy budget  $\varepsilon' = \varepsilon / (\sqrt{S \log(2/\delta)})$ ,  $\delta' = \delta / (2S)$ . Given that each  $x_i$  at most affects the counting for  $S$  dimensions, with advanced composition, this whole process preserves  $(\varepsilon, \delta)$ -DP. The state-of-the-art protocol for counting under the shuffle-DP model is BaseSumDP without random rounding, where the communication is improved to  $1 + (\log(1/\delta) / (\varepsilon n))$  messages per user. Feeding this into the above protocol for sparse vector aggregation yields an error proportional to  $\sqrt{S}$  and  $\|x_i\|_1 + O(d^{1.5} \log^{1.5}(\varepsilon n))$  messages per user.

In the absence of a good upper bound  $S$ , one could apply the clipping mechanism on sparsity. Specifically, for some  $\tau$ , we only retain the first  $\tau$  non-zero coordinates of each  $x_{i}$  and set the rest to 0. Then we apply the mechanism above with  $S = \tau$ . However, as in the sum estimation problem, the key is to choose a good  $\tau$  that balances the DP noise and bias, and the optimal  $\tau$  should achieve an error proportional to  $\operatorname{Max}_{\ell_2}(D)$ . More importantly, we would like to choose  $\tau$  and compute the noisy counts of all dimensions clipped by  $\tau$  simultaneously in one round.

# 7.2 Sparsity Partitioning

We use the idea of domain partitioning from our sum estimation protocol. But for the sparse vector aggregation problem, we partition the domain of possible sparsity levels  $[d]$  into  $\log d + 1$  disjoint sub-domains:  $[1,1],[2,2],[3,4],\ldots ,[d / 2 + 1,d]$ . Then, we divide the vectors according to their sparsity. More precisely, for each  $j\in \{0,1,2,\dots ,\log d\}$ , let

$$
D [ 2 ^ {j - 1} + 1, 2 ^ {j} ] = \left\{x _ {i} \in D: \| x _ {i} \| _ {1} \in [ 2 ^ {j - 1} + 1, 2 ^ {j} ] \right\}.
$$

Since each vector in  $D[2^{j - 1} + 1,2^j ]$  has the sparsity bounded by  $2^{j}$ , we can use the idea discussed in the last section. For the error, the estimation of  $\mathrm{Sum}\big(D[2^{j - 1} + 1,2^j ]\big)$  has an  $\ell_{\infty}$  error bounded by  $\tilde{O} (\sqrt{2^j})$ . In terms of the communication, since each  $x_{i}$  will only be involved in  $D[2^{j - 1} + 1,2^{j}]$ , each user sends  $\| x_{i}\|_{1} + \tilde{O} (d^{1.5}\log^{1.5}(1 / \delta) / (\varepsilon n))$  messages in expectation.

Next, let us discuss how to use the estimations of  $\mathrm{Sum}(D[2^{j - 1} + 1,2^j ])$  to reconstruct  $\mathrm{Sum}(D)$ . Recall that, in sum estimation, we have the estimations for each value domain, i.e.,  $\mathrm{Sum}(D\cap [2^{j - 1} + 1,2^j ])$  find the last  $[2^{j - 1} + 1,2^j ]$  with a large noisy sum result. This is to guarantee enough elements are located in the domain  $[2^{j - 1} + 1,2^j ]$ . Unfortunately, such an idea cannot be extended to the high-dimensional case directly. The problem is that, even though, there are a large number of vectors with the sparsity in the range of  $[2^{j - 1} + 1,2^j ]$ , i.e.,  $|D[2^{j - 1} + 1,2^j ]|$  is large enough, each coordinate of  $\mathrm{Sum}\big(D[2^{j - 1} + 1,2^j ]\big)$  can still be very small since those vectors can contribute totally different coordinates.

The solution here is that we build an extra counter for the number of vectors with sparsity within each  $[2^{j - 1} + 1,2^j ]$  as a judgment for whether to include  $\mathrm{Sum}\big(D[2^{j - 1} + 1,2^j ]\big)$  in the final result. More precisely, each user first executes  $\log d + 1$  number of instances

Algorithm 7: Randomizer of SparVecSumDP.  
Input:  $x_{i}\in \{0,1\}^{d},\varepsilon ,\delta ,\beta ,n$    
for  $j\gets 0,1,2,\ldots ,\log d$  do   
/\* The messages for counting vectors with sparsity between  $2^{j - 1} + 1$  and  $2^{j}*$ $S_{\mathrm{cnt},i}^{[2^{j - 1} + 1,2^j ]}\leftarrow$  Randomizer  $\mathbf{I}(|x_i|_1\in [2^{j - 1} + 1,2^j ]),\varepsilon /2,\delta /2,n,1)$  of BaseSumDP;   
/\* The messages for sum for vectors with sparsity between  $2^{j - 1} + 1$  and  $2^{j}*$ $\varepsilon^{\prime},\delta^{\prime}\gets \varepsilon /(2\sqrt{2^{j + 1}\log(2 / \delta)}),\delta /(2^{j + 1})$  .   
for  $k\gets 1,2,\dots,d$  do   
 $\begin{array}{r}\big|S_{\mathrm{sum},i}^{[2^{j - 1} + 1,2^j ],k}\gets \mathrm{Randomizer}\big(x_i^k\cdot \mathbf{I}(|x_i|_1\in [2^{j - 1} + 1,2^j ]),\varepsilon ',\delta ',n,1\big)\end{array}$  of BaseSumDP;   
end   
Send  $\{S_{\mathrm{sum},i}^{[2^{j - 1} + 1,2^j ],k}\}_{j\in \{0,1,2,\ldots ,\log d\},k\in [d]}$  and  $\{S_{\mathrm{cnt},i}^{[2^{j - 1} + 1,2^j ]}\}_{j\in \{0,1,2,\ldots ,\log d\}}$

Algorithm 8: Analyzer of SparVecSumDP.  
Input:  $\{R_{\mathrm{sum}}^{[2^{j - 1} + 1,2^j ],k}\}_{j\in \{0,1,2,\ldots ,\log d\},k\in [d]} = \cup_iS_{\mathrm{sum},i}^{[2^{j - 1} + 1,2^j ],k}\}_{j\in \{0,1,2,\ldots ,\log d\},k\in [d]}$  and  $\{R_{\mathrm{cnt}}^{[2^{j - 1} + 1,2^j ]} = \cup_iS_{\mathrm{cnt},i}^{[2^{j - 1} + 1,2^j ]}\}_{j\in \{0,1,2,\ldots ,\log d\}},\varepsilon ,\delta ,\beta ,n$    
1  $\tau \gets 0$    
for  $j\gets 0,1,2,\dots ,\log d$  do   
3  $\widetilde{\text{Count}} (D[2^{j - 1} + 1,2^j])\gets \text{Analyzer}(R_{\mathrm{cnt}}^{[2^{j - 1} + 1,2^j]},\varepsilon /2,\delta /2,n,1)$  of BaseSumDP;   
4  $\varepsilon^{\prime},\delta^{\prime}\gets \varepsilon /(2\sqrt{2^{j + 1}\log(2 / \delta)},\delta /(2^{j + 1})$  .   
5 for  $k\gets 1,2,\ldots ,d$  do   
6  $\begin{array}{r}\widetilde{\mathrm{Sum}}^k (D[2^{j - 1} + 1,2^j])\gets \mathrm{Analyzer}(R_{\mathrm{sum}}^{[2^{j - 1} + 1,2^j],k},\varepsilon ',\delta ',n,1)\end{array}$  of BaseSumDP;   
7 end   
8  $\widetilde{\mathrm{Sum}} (D[2^{j - 1} + 1,2^{j}])\gets (\widetilde{\mathrm{Sum}}^{1}(D[2^{j - 1} + 1,2^{j}]),\widetilde{\mathrm{Sum}}^{2}(D[2^{j - 1} + 1,2^{j}]),\ldots ,\widetilde{\mathrm{Sum}}^{d}(D[2^{j - 1} + 1,2^{j}]));$    
9 if  $\widetilde{\mathrm{Count}} (D[2^{j - 1} + 1,2^j]) > 1.3\cdot \frac{2}{\varepsilon}\cdot \log (2(\log d + 1) / \beta)$  then   
10  $\tau \gets 2^j$    
11 end   
end   
 $\widetilde{\mathrm{Sum}} (D)\gets \sum_{j\in \{0,1,2,\ldots ,\log \tau \}}\widetilde{\mathrm{Sum}} (D[2^{j - 1} + 1,2^j])$

of BaseSumDP, each of which is to estimate the number of vectors with sparsity within  $[2^{j - 1} + 1,2^j ]$  and uses privacy budget  $\varepsilon /2$  and  $\delta /2$ . Then, for each  $j\in \{0,1,2,\ldots ,\log d\}$ , we estimate  $\mathrm{Sum}\big(D[2^{j - 1} + 1,2^j ]\big)$ , where we use one CounDP with the privacy budget  $\varepsilon /(2\sqrt{2^{j + 1}\log(2 / \delta)})$  and  $\delta /(2^{j + 1})$  to do the sum estimation in  $k$ th coordinate. In the view of the analyzer, with the received messages, we can easily get the estimation for  $\mathrm{Count}\big(D[2^{j - 1} + 1,2^j ]\big)$  and  $\mathrm{Sum}\big(D[2^{j - 1} + 1,2^j ]\big)$  for each  $j\in \{0,1,2,\dots ,\log d\}$ . We set  $\tau = 2^{j}$  with the last  $j$  such that  $\mathrm{Count}\big(D[2^{j - 1} + 1,2^j ]\big)$  is large enough. Finally, we sum all estimations for  $\mathrm{Sum}\big(D[2^{j - 1} + 1,2^j ]\big)$  for  $j\leq \log (\tau)$ . The detailed algorithms for the randomizer and analyzer are shown in Algorithms 7 and 8.

Theorem 7.1. Given any  $\varepsilon >0$ ,  $\delta >0$ ,  $n\in \mathbb{Z}_{+}$ , and for any  $D\in \{0,1\}^{n\times d}$ , the SparsVecSumDP achieves the following:

(1) The messages received by the analyzer preserves  $(\varepsilon, \delta)$ -DP;

(2) With probability at least  $1 - \beta$ , for every  $k \in [d]$ , the  $\ell_{\infty}$  error is bounded by

$$
O \left(\left(\operatorname {M a x} _ {\ell_ {2}} (D) \cdot \sqrt {\log (1 / \delta)} + \log \log d\right) \cdot \log (d / \beta) / \varepsilon\right);
$$

(3) In expectation, each user sends  $\| x_i\| _1 + 1 + O\big(d^{1.5}\cdot \log d\cdot \log^{1.5}(1 / \delta) / (\varepsilon n)\big)$  messages with each containing  $O(\log d)$  bits.

Proof. For privacy, invoking Lemma 3.5 ensures that for each  $j \in \{0,1,2,\dots,\log(d)\}$ ,  $R_{\mathrm{cnt}}^{[2^j - 1 + 2^j]}$  preserves  $(\varepsilon / 2, \delta / 2)$ -DP. Additionally, for each  $j \in \{0,1,2,\dots,\log(d)\}$ , by combining Lemma 3.5 with advanced composition and the fact that each  $x_i \in D[2^{j-1} + 1,2^j]$  affects at most  $2^j$  number of  $R_{\mathrm{sum}}^{[2^j - 1 + 2^j],k}$ , we have that,  $\{R_{\mathrm{sum}}^{[2^j - 1 + 2^j],k}\}_{k \in [d]}$  preserves  $(\varepsilon / 2, \delta / 2)$ -DP. Given that each  $x_i$  impacts exactly one  $R_{\mathrm{cnt}}^{[2^j - 1 + 2^j]}$  and one  $\{R_{\mathrm{sum}}^{[2^j - 1 + 2^j],k}\}_{k \in [d]}$ , the overall privacy guarantee is achieved.

Concerning utility, Theorem 3.5 implies that for each  $j \in \{0,1,2,\dots ,\log d\}$ , with probability at least  $1 - \frac{\beta}{2(\log d + 1)}$ , we have

$$
\begin{array}{l} \left| \operatorname {C o u n t} \left(\left[ 2 ^ {j - 1} + 1, 2 ^ {j} \right]\right) - \widetilde {\operatorname {C o u n t}} \left(\left[ 2 ^ {j - 1} + 1, 2 ^ {j} \right]\right) \right| \\ \leq \frac {2}{\varepsilon} \cdot \log (2 (\log d + 1) / \beta), \tag {13} \\ \end{array}
$$

and the difference in sums, also with probability at least  $1 - \frac{\beta}{2(\log d + 1)}$ , is well bounded:

$$
\begin{array}{l} \left. \left| \operatorname {S u m} \left(\left[ 2 ^ {j - 1} + 1, 2 ^ {j} \right]\right) - \widetilde {\operatorname {S u m}} \left(\left[ 2 ^ {j - 1} + 1, 2 ^ {j} \right]\right) \right| _ {\infty} \right. \\ = O \left(\sqrt {2 ^ {j} \log (1 / \delta)} \cdot \log (d / \beta) / \varepsilon\right). \tag {14} \\ \end{array}
$$

Aggregating these probabilities, we ensure both (13) and (14) hold for all  $j$  with probability at least  $1 - \beta$ .

(13) implies that

$$
j \leq \left\lceil \log \left(\operatorname {M a x} _ {\ell_ {2}} (D)\right)\right\rceil . \tag {15}
$$

and

$$
\begin{array}{l} \sum_ {j = \log \tau + 1} ^ {\log (d)} \operatorname {C o u n t} \left(D \left[ 2 ^ {j - 1} + 1, 2 ^ {j} \right]\right) \\ = O \left(\log d \log (\log d / \beta) / \varepsilon\right), \\ \end{array}
$$

which sequentially deduces

$$
\begin{array}{l} \Big|\sum_{j = \log \tau +1}^{\log (d)}\operatorname {Sum}\bigl([2^{j - 1} + 1,2^{j}]\bigr)\Big|_{\infty} \\ = O \left(\log d \log \left(\log d / \beta\right) / \varepsilon\right). \tag {16} \\ \end{array}
$$

Combining (14) and (15), we have

$$
\begin{array}{l} \Big|\sum_{j = 0}^{\log \tau}\Big(\operatorname {Sum}\big([2^{j - 1} + 1,2^{j}] \big) - \widetilde{\operatorname{Sum}}\big([2^{j - 1} + 1,2^{j}] \big)\Big)\Big|_{\infty} \\ = O \left(\operatorname {M a x} _ {\ell_ {2}} (D) \cdot \sqrt {\log (1 / \delta)} \cdot \log (d / \beta) / \varepsilon\right). \tag {17} \\ \end{array}
$$

Finally, combining (16) and (17) leads to our statement for utility.

For communication, recall that each Baseline without random rounding yields  $1 + O(\log (1 / \delta) / (\varepsilon n))$  messages per user in expectation. Combining this with facts that each  $x_{i}$  has  $|x_{i}|_{1}$  number of non-zero coordinates, and there is only one  $[2^{j - 1} + 1,2^j ]$  such that  $|x_i|\in [2^{j - 1} + 1,2^j ]$ , we derive the desired statement. One special note is that each message requires  $O(\log d)$  bits to specify the dimension.

# 8 Practical Optimizations

In this section, we briefly discuss some practical optimizations for our protocols, although they do not affect the asymptotic results.

As mentioned, for sum estimation protocol of [7] attains an error very closely to that of [24]. Meanwhile, [7] send  $O(1)$  messages per user while [24] sends  $1 + o(1)$  messages. Although the former is asymptotically smaller, the  $o(1)$  term, or  $O\big(\log^2 (n)\cdot \log (1 / \delta) / (\varepsilon \sqrt{n})\big)$  to be more precise, is actually not negligible for  $n$  not too large. Since our mechanism uses sum estimation as a black

box, in our implementation we choose either [24] or [7] based on the concrete values of  $n, \varepsilon, \delta$ .

Furthermore, recall that in SumDP, we invoke  $\log (U) + 1$  instances of BaselineSumDP, corresponding to different domain sizes  $1,2,4,\ldots ,U$ . We note that using the protocol of [24] without random rounding yields a message number of  $1 + O(U\log^2 (U)\log (U / \delta) / (n\varepsilon))$ , which may be better than doing a random rounding when the domain size is small. Therefore, for different domain sizes, we adopt different baselines: [24] with or without random rounding or [7]. We again choose the best one based on the concrete values of  $n$ ,  $\varepsilon$ ,  $\delta$ , and domain size.

# 9 Experiments

In addition to the improved asymptotic results, we have also conducted experiments comparing our protocols with the previous algorithms.

Sum estimation: Our SumDP mechanism was evaluated alongside two baselines: GKMPS [24] and BBGN [7]. The two-round protocol from [27] is solely a theoretical result. It not only has a large message number and errors but also has an impractical running time (detailed in Appendix A). We also compared its error to the state-of-the-art central-DP mechanism [18] as a gold standard.

High dimensional sum: For high-dimensional sum estimation, our HighDimSumDP was compared against the one-round protocol HLY proposed in [27]. Similar to sum estimation, the two-round protocol from [27] faced efficiency challenges, as outlined in Appendix A. For this problem, we use the central-DP mechanism in [17] as the gold standard.

Sparse vector aggregation: For sparse vector aggregation, we assessed SparVecSumDP against NaiveVecSumDP, which uses the dimension  $d$  as the upper bound for sparsity. Here, we also use the central-DP mechanism in [17] as the gold standard.

Table 2: Real-world datasets used in sum aggregation  

<table><tr><td>Dataset</td><td>n</td><td>U</td><td>Max(D)</td></tr><tr><td>SF-Sal</td><td>1.49 × 105</td><td>2.5 × 105</td><td>568</td></tr><tr><td>Ont-Sal</td><td>5.75 × 105</td><td>2.5 × 105</td><td>1750</td></tr><tr><td>BR-Sal</td><td>1.09 × 106</td><td>2.5 × 105</td><td>343</td></tr><tr><td>JP-Trad</td><td>1.81 × 105</td><td>2 × 105</td><td>2810</td></tr></table>

# 9.1 Setup

Datasets. We used both synthetic and real-world datasets in the experiments. For sum estimation, the synthetic data was generated from two families of distributions over  $[U]$  with  $n = U = 10^5$ : Zipf distribution  $f(x) \propto (x + a)^{-b}$  with  $a = 1$ ,  $b = 3$  and  $a = 1$ ,  $b = 5$ ; Gauss distribution with  $\mu = 5$ ,  $\sigma = 5$  and  $\mu = 50$ ,  $\sigma = 50$ . Here, we utilize the Gaussian distribution for its symmetry and the Zipf distribution for its asymmetry and both distributions allow for easy generation of datasets with varying skewness through parameter adjustments. The real-world datasets were collected from Kaggle, including San-Francisco-Salary (SF-Sal) [28], Ontario-Salary (Ont-Sal) [32], Brazil-Salary (BR-Sal) [31], and Japan-trade

Table 3: Comparison among sum estimation mechanisms under shuffle-DP ( $\varepsilon = 1$ ). RE denotes the relative error.  

<table><tr><td rowspan="3" colspan="3">Dataset</td><td colspan="4">Simulated Data</td><td colspan="4">Real-world Data</td></tr><tr><td colspan="2">Zipf</td><td colspan="2">Gauss</td><td rowspan="2">SF-Sa</td><td rowspan="2">Ont-Sa</td><td rowspan="2">BR-Sa</td><td rowspan="2">JP-Trad</td></tr><tr><td>a = 1b = 3</td><td>a = 1b = 5</td><td>μ = 5σ = 5</td><td>μ = 50σ = 5</td></tr><tr><td rowspan="4">1-D Sum</td><td colspan="2">SOTA under central-DP RE(%)</td><td>0.53</td><td>0.0247</td><td>0.00921</td><td>0.00737</td><td>0.00936</td><td>0.0028</td><td>0.0452</td><td>0.168</td></tr><tr><td>SumDP (Ours)</td><td>RE(%)#Messages/user</td><td>1.13140</td><td>0.0661140</td><td>0.00351139</td><td>0.00452139</td><td>0.00989143</td><td>0.0075126</td><td>0.0249119</td><td>0.101140</td></tr><tr><td>GKMPS</td><td>RE(%)#Messages/user</td><td>54.514200</td><td>96.314300</td><td>22.514300</td><td>3.1114300</td><td>2.4412200</td><td>0.3727770</td><td>9.265950</td><td>9.0211200</td></tr><tr><td>BBGN</td><td>RE(%)#Messages/user</td><td>539</td><td>76.69</td><td>17.69</td><td>1.439</td><td>1.969</td><td>0.2948</td><td>3.538</td><td>4.469</td></tr></table>

![](images/d5e885cd4bee0e8e7b4b14d208e40cd20e9ad7a1225284f0a19c509bd14805dd.jpg)

![](images/89cde2d6eee6847c17e57640ea9e50209f47d1ffcf84f571e68fa70c7a7a0e38.jpg)  
Figure 3: Error levels and average messages per user for the sum estimation mechanisms under shuffle-DP with different data size  $n$ . CentralDP represents the state-of-the-art algorithm for sum estimation under central-DP.

![](images/65e0a46e439796e7d868b987f3b550d282cb7c96bc9ade71329966ef59600222.jpg)

![](images/eb28ec5d9428e3fce40bae2d52c21ca708854d5597025974d0eace2ed80d45a1.jpg)

![](images/48c515f4577fa3f46ee6008882b31c1e1183d4590653cd043202372a5db8987e.jpg)

![](images/8b4fcd2a2a7ac9def0088ceea9ebc310ae70ebebd014c77dbd2a660afee468e9.jpg)

(JP-Trad) [29]. Here, we use them to perform summing salaries and trading amounts, which are two common data analytical tasks in real life. Given the significant variance in salaries among different groups, achieving instance-specific error in these tasks is crucial. SF-Sal, BR-Sal, and Ont-Sal are salary data from San Francisco, Brazil, and Ontario for the years 2014, 2020, and 2020, respectively, with amounts presented in thousands of US dollars (K USD). For the salary data, we set the domain limit  $U$  to  $2.5 \times 10^{5}$ , which is the world's highest recorded salary [40]. The JP-Trad dataset, capturing Japan's trade statistics from 1988 to 2019, includes 100 million entries. We selected a subset of approximately 200,000 tuples, covering Japan's trade activities with a designated country. We set  $U$  as the maximum value across the entire dataset. This dataset also has the amounts expressed in K USD. The details of these real-world data can be found in Table 2.

For high-dimensional sum estimation, we utilized the MNIST dataset [30], comprising 70,000 digit images, with each represented

by a vector of dimension  $d = 28 \times 28 = 784$ . The  $U_{\ell_2}$  parameter was set to  $2^{20}$ .

The sparse vector aggregation experiments were conducted using the AOL-user-ct-collection (AOL) [38], documenting 500,000 users' clicks on 1,600,000 URLs. We consolidated every 100 webpages into a single dimension, resulting in a dimensionality of  $1.6 \times 10^{4}$ , and selected the first 50,000 users as our testing dataset.

Experimental parameters. All experiments are conducted on a Linux server equipped with a 24-core 48-thread  $2.2\mathrm{GHz}$  Intel Xeon CPU and 256GB memory. We used absolute error,  $\ell_2$  error, and  $\ell_{\infty}$  error metrics for sum estimation, high-dimensional sum, and sparse vector aggregation respectively. We repeated each experiment 50 times, discarding the 10 largest and smallest errors for an averaged result from the remaining 30. The message complexity was quantified by the average number of messages per user, with each message containing  $O(\log (d) + \log (U) + \log (n))$  bits. For the privacy budget, we used  $\varepsilon = 0.2, 1, 5,$  and the default value was set to 1. To protect data privacy,  $\delta$  should be set to a value significantly

smaller than the inverse of the data size. Therefore,  $\delta$  was fixed at  $10^{-12}$  in our experiments. The failure probability  $\beta$  was set at 0.1.

# 9.2 Experimental Results

In this section, we discuss our experimental results for sum aggregation, where we include the experiments to investigate the influence of different data size. The experiments to assess the impacts of domain size and data skewness and the results for high-dimensional sum and sparse vector aggregation are deferred to our full-version paper [16].

Utility and communication. Table 3 shows the errors and the average number of messages per user across various mechanisms for sum estimation under shuffle-DP over both simulated and real-world data. The results indicate a clear superiority of SumDP in terms of utility. SumDP consistently maintains an error below  $2\%$  across all eight tests, further reducing it to below  $0.2\%$  in seven cases. In contrast, GKMPS and BBGN exhibit significantly higher error levels. Our improvement over GKMPS and BBGN can be up to  $3000\times$ . This superiority is particularly evident in the JP-Trad dataset, where SumDP surpasses GKMPS and BBGN by more than  $40\times$  even with a pre-established  $U$  based on strong prior knowledge. This validates our theoretical analysis: SumDP achieves an instance-specific error, unlike GKMPS and BBGN, which target worst-case errors. Furthermore, we observe that SumDP attains error levels similar to the gold standard, and produces even smaller errors in about half of the cases. This is because while the two methods have the same asymptotic error bounds, they are both upper bounds that may not be tight (in constant factors) on all instances. Therefore, the actual error of either mechanism could be smaller than the other.

In terms of communication, neither SumDP nor GKMPS achieves the theoretical ideal of single-message communication per user in all tests. In contrast, BBGN requires fewer messages. This is because even though SumDP and GKMPS theoretically reach  $1 + o(1)$  messages per user, the term  $o(1)$  masks substantial logarithmic factors, leading to significantly higher actual message counts, especially when  $n$  is small. In contrast, BBGN maintains constant messages per user. Later, we will show that as  $n$  increases, both GKMPS and SumDP exhibit a trend towards achieving a single-message communication per user. Additionally, SumDP requires much fewer messages than GKMPS. This is attributed to the optimization described in Section 8, where our mechanism intelligently chooses the more communication-efficient method between GKMPS and BBGN.

Data size. To assess the impact of varying data sizes, we conducted experiments using simulated data generated from a Gaussian distribution with  $\mu = 1$ ,  $\sigma = 1$ , and domain size  $U = 10^{3}$ . The data size varied from  $10^{3}$  to  $10^{9}$ , and we tested with different privacy budgets  $\varepsilon = 0.2, 1, 5$ . The error levels and average messages per user are depicted in Figure 3. Note that in all our figures, both axes are in log-scale and the actual query results are plotted alongside the error levels to provide a benchmark for assessing the utility of the mechanisms. In terms of utility, SumDP consistently has a high utility even with small  $n$  and  $\varepsilon$ , akin to the state-of-the-art central-DP

mechanism. Notably, the error levels for all mechanisms did not exhibit significant changes with varying  $n$ , matching our analytical analyses that the errors in BBGN and GKMPS are dependent on  $U$  while the errors in SumDP and the central-DP mechanism depend on  $\operatorname{Max}(D)$ , all of which are not directly influenced by the data size.

Regarding communication, GKMPS showed a decrease in the average messages per user with larger  $n$  values, while BBGN maintained a constant message complexity. SumDP displayed a unique trend: it maintained its message complexity for smaller  $n$  values, then gradually decreased it as  $n$  increased. This pattern is attributed to SumDP initially leveraging BBGN for smaller datasets and then transitioning to GKMPS for larger datasets. Moreover, as  $n$  increases, both GKMPS and SumDP demonstrate a progression towards single-message communication per user, aligning with our theoretical analysis that both mechanisms achieve  $1 + o(1)$  messages per user.

# 10 Conclusion

In this paper, we study answering sum estimation under the shuffle-DP model, where prior works either only achieve worst-case optimal error or have very a heavy communication cost. We introduce the first protocol that not only has instance-optimal error but also achieves optimal communication efficiency, i.e., requiring only  $1 + o(1)$  messages per user. Furthermore, we successfully extend our technique to address high-dimensional sum estimation and sparse vector aggregation. Finally, we would like to mention two interesting directions for future research. The first is how to extend our domain division technique to private sum estimation in various models, such as the multi-party secure computation model. Besides, since the private summation is the foundation to private protocols for various machine learning models, investigating its potential to enhance utility in these advanced tasks would also be valuable.

# Acknowledgements

This work has been in part supported by a grant from ONR, a grant from the DARPA SIEVE program under a subcontract from SRI, a Packard Fellowship, NTU-NAP start up grant, and contributions from Intel, Bosch, and Cisco. Additionally, this work has been funded by NSF awards under grant numbers 2128519, 2044679, 2338772, and 2148359. Qiyao Luo and Ke Yi have been supported by HKRGC under grants 16205420, 16205422, and 16204223.

# References

[1] ABADI, M., CHU, A., GOODFELLOW, I., McMAHAN, H. B., MIRONOV, I., TALWAR, K., AND ZHANG, L. Deep learning with differential privacy. In Proceedings of the 2016 ACM SIGSAC conference on computer and communications security (2016), pp. 308-318.  
[2] AGARWAL, N., SURESH, A. T., YU, F. X. X., KUMAR, S., AND McMAHAN, B. cpsgd: Communication-efficient and differentially-private distributed sgd. Advances in Neural Information Processing Systems 31 (2018).  
[3] AILON, N., AND CHAZELLE, B. The fast johnson-lindenstrauss transform and approximate nearest neighbors. SIAM Journal on computing 39, 1 (2009), 302-322.  
[4] ANDREW, G., THAKKAR, O., MCMAHAN, B., AND RAMASWAMY, S. Differentially private learning with adaptive clipping. Advances in Neural Information Processing Systems 34 (2021), 17455-17466.  
[5] Asi, H., AND DUCHI, J. C. Instance-optimality in differential privacy via approximate inverse sensitivity mechanisms. Advances in neural information processing systems 33 (2020).  
[6] BALLE, B., BELL, J., GASCON, A., AND NISSIM, K. The privacy blanket of the shuffle model. In Advances in Cryptology-CRYPTO 2019: 39th Annual International

Cryptography Conference, Santa Barbara, CA, USA, August 18-22, 2019, Proceedings, Part II 39 (2019), Springer, pp. 638-667.  
[7] BALLE, B., BELL, J., GASCON, A., AND NISSIM, K. Private summation in the multi-message shuffle model. In Proceedings of the 2020 ACM SIGSAC Conference on Computer and Communications Security (2020), pp. 657-676.  
[8] BASSILY, R., SMITH, A., AND THAKURTA, A. Private empirical risk minimization: Efficient algorithms and tight error bounds. In 2014 IEEE 55th annual symposium on foundations of computer science (2014), IEEE, pp. 464-473.  
[9] BISWAS, S., DONG, Y., KAMATH, G., AND ULLMAN, J. Coinpress: Practical private mean and covariance estimation. Advances in Neural Information Processing Systems 33 (2020).  
[10] BITTAU, A., ERLINGSSON, U., MANIATIS, P., MIRONOV, I., RAGHUNATHAN, A., LIE, D., RUDOMINER, M., KODE, U., TINNES, J., AND SEEFELD, B. Prochlo: Strong privacy for analytics in the crowd. In Proceedings of the 26th symposium on operating systems principles (2017), pp. 441-459.  
[11] BONAWITZ, K., IVANOV, V., KREUTER, B., MARCEDONE, A., McMAHAN, H. B., PATEL, S., RAMAGE, D., SEGAL, A., AND SETH, K. Practical secure aggregation for privacy-preserving machine learning. In proceedings of the 2017 ACM SIGSAC Conference on Computer and Communications Security (2017), pp. 1175-1191.  
[12] CHEU, A., SMITH, A., ULLMAN, J., ZEBER, D., AND ZHILYAEV, M. Distributed differential privacy via shuffling. In Advances in Cryptology-EUROCRYPT 2019: 38th Annual International Conference on the Theory and Applications of Cryptographic Techniques, Darmstadt, Germany, May 19-23, 2019, Proceedings, Part I 38 (2019), Springer, pp. 375-403.  
[13] DAMGARD, I., NIELSEN, J. B., OSTROVSKY, R., AND ROSEN, A. Unconditionally secure computation with reduced interaction. In Advances in Cryptology-EUROCRYPT 2016: 35th Annual International Conference on the Theory and Applications of Cryptographic Techniques, Vienna, Austria, May 8-12, 2016, Proceedings, Part II 35 (2016), Springer, pp. 420-447.  
[14] DICK, T., KULESZA, A., SUN, Z., AND SURESH, A. T. Subset-based instance optimality in private estimation. arXiv preprint arXiv:2303.01262 (2023).  
[15] DONG, W., FANG, J., Yi, K., Tao, Y., AND MACHANAVAJHALA, A. R2t: Instance-optimal truncation for differentially private query evaluation with foreign keys. In Proceedings of the 2022 International Conference on Management of Data (2022), pp. 759-772.  
[16] DONG, W., LUO, Q., FANTI, G., SHI, E., AND YI, K. Almost instance-optimal clipping for summation problems in the shuffle model of differential privacy. arXiv preprint arXiv:2403.10116 (2024).  
[17] DONG, W., SUN, D., AND Yi, K. Better than composition: How to answer multiple relational queries under differential privacy. Proceedings of the ACM on Management of Data 1, 2 (2023), 1-26.  
[18] DONG, W., AND Yi, K. Universal private estimators. In Proceedings of the 42nd ACM SIGMOD-SIGACT-SIGAI Symposium on Principles of Database Systems (2023), pp. 195-206.  
[19] DWORK, C., AND ROTH, A. The algorithmic foundations of differential privacy. Foundations and Trends® in Theoretical Computer Science 9, 3-4 (2014), 211-407.  
[20] ERLINGSSON, U., FELDMAN, V., MIRONOV, I., RAGHUNATHAN, A., TALWAR, K., AND THAKURTA, A. Amplification by shuffling: From local to central differential privacy via anonymity. In Proceedings of the Thirtieth Annual ACM-SIAM Symposium on Discrete Algorithms (2019), SIAM, pp. 2468-2479.  
[21] FANG, J., DONG, W., AND Yi, K. Shifted inverse: A general mechanism for monotonic functions under user differential privacy. In Proceedings of the 2022 ACM SIGSAC Conference on Computer and Communications Security (2022), pp. 1009-1022.  
[22] GHAZI, B., GOLOWICH, N., KUMAR, R., PAGH, R., AND VELINGKER, A. On the power of multiple anonymous messages: Frequency estimation and selection in the shuffle model of differential privacy. In Annual International Conference on the Theory and Applications of Cryptographic Techniques (2021), Springer, pp. 463-488.  
[23] GHAZI, B., KUMAR, R., MANURANGSI, P., AND PAGH, R. Private counting from anonymous messages: Near-optimal accuracy with vanishing communication overhead. In International Conference on Machine Learning (2020), PMLR, pp. 3505-3514.  
[24] GHAZI, B., KUMAR, R., MANURANGSI, P., PAGH, R., AND SINHA, A. Differentially private aggregation in the shuffle model: Almost central accuracy in almost a single message. In International Conference on Machine Learning (2021), PMLR, pp. 3692-3701.  
[25] GHAZI, B., MANURANGSI, P., Pagh, R., AND VELINGKER, A. Private aggregation from fewer anonymous messages. In Advances in Cryptology-EUROCRYPT 2020: 39th Annual International Conference on the Theory and Applications of Cryptographic Techniques, Zagreb, Croatia, May 10-14, 2020, Proceedings, Part II 30 (2020), Springer, pp. 798-827.  
[26] GHAZI, B., PAGH, R., AND VELINGKER, A. Scalable and differentially private distributed aggregation in the shuffled model. arXiv preprint arXiv:1906.08320 (2019).  
[27] HuANG, Z., LIANG, Y., AND Yi, K. Instance-optimal mean estimation under differential privacy. Advances in Neural Information Processing Systems (2021).  
[28] KAGGLE. San francisco city employee salary data. https://www.kaggle.com/

datasets/kaggle/sf-salaries/data, 2014.  
[29] KAGGLE. Japan's 100 million customs trade statistics since 1988. https://www.kaggle.com/datasets/zanjibar/100-million-data-csv, 2020.  
[30] KAGGLE. Mnist - digit recognizer dataset. https://www.kaggle.com/c/digit-recognizer/data, 2020.  
[31] KAGGLE. Monthly salary of public worker in brazil. https://www.kaggle.com/ datasets/gustavomodelli/monthly-salary-of-public-worker-in-brazil, 2020.  
[32] KAGGLE. Ontario public sector salary 2019. https://www.kaggle.com/datasets/rajacsp/ontario, 2020.  
[33] KAMATH, G., LI, J., SINGHAL, V., AND ULLMAN, J. Privately learning high-dimensional distributions. In Conference on Learning Theory (2019), PMLR, pp. 1853-1902.  
[34] KAMATH, G., SINGHAL, V., AND ULLMAN, J. Private mean estimation of heavy-tailed distributions. In Conference on Learning Theory (2020), PMLR, pp. 2204-2235.  
[35] KAMATH, G., AND ULLMAN, J. A primer on private statistics. arXiv preprint arXiv:2005.00010 (2020).  
[36] McMAHAN, H. B., RAMAGE, D., TALWAR, K., AND ZHANG, L. Learning differentially private recurrent language models. arXiv preprint arXiv:1710.06963 (2017).  
[37] McSHERRY, F. D. Privacy integrated queries: an extensible platform for privacy-preserving data analysis. In Proceedings of the 2009 ACM SIGMOD International Conference on Management of data (2009), pp. 19-30.  
[38] PASS, G., CHOWDHURY, A., AND TORGESON, C. A picture of search. In Proceedings of the 1st international conference on Scalable information systems (2006).  
[39] PICHAPATI, V., SURESH, A. T., YU, F. X., REDDI, S. J., AND KUMAR, S. Adaclip: Adaptive clipping for private sgd. arXiv preprint arXiv:1908.07643 (2019).  
[40] SCHAAI, D. Expedia ceo's total compensation pegged at $296 million for 2021. https://skift.com/blog/expedia-ceos-total-compensation-pegged-at-296-million-for-2021, 2022.  
[41] SONG, S., CHAUDHURI, K., AND SARWATE, A. D. Stochastic gradient descent with differentially private updates. In 2013 IEEE global conference on signal and information processing (2013), IEEE, pp. 245-248.  
[42] STEMMER, U. Locally private k-means clustering. The Journal of Machine Learning Research 22, 1 (2021), 7964-7993.  
[43] STEMMER, U., AND KAPLAN, H. Differentially private k-means with constant multiplicative error. Advances in Neural Information Processing Systems 31 (2018).  
[44] Tao, Y., HE, X., MACHANAVAJHALA, A., AND ROY, S. Computing local sensitivities of counting queries with joins. In Proceedings of the 2020 ACM SIGMOD International Conference on Management of Data (2020), pp. 479-494.  
[45] VADHAN, S. The complexity of differential privacy. In Tutorials on the Foundations of Cryptography. Springer, 2017, pp. 347-450.

# A Computational Issue of the Two-round Protocol in [27]

To obtain a good clipping threshold  $\tau$  under the shuffle-DP model, [27] applies the method from [22] to approximate  $\operatorname{Max}(D)$ . In [22], each randomizer has a computation of  $O(n\log^2 U)$ . Additionally, both [27] and [22] only present their theoretical results without any concrete implementation. Our implementation with domain compression still resulted in a long running time, failing to give the results within a couple of days in our experimental settings.