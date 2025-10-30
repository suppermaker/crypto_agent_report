# A Utility-Optimized Framework for Personalized Private Histogram Estimation

Yiwen Nie, Wei Yang, Liusheng Huang, Member, IEEE, Xike Xie, Zhenhua Zhao, and Shaowei Wang

Abstract—Recently, local differential privacy (LDP), as a strong and practical notion, has been applied to deal with privacy issues in data collection. However, existing LDP-based strategies mainly focus on utility optimization at a single privacy level while ignoring various privacy preferences of data providers and multilevel privacy demands for statistics. In this paper, we for the first time propose a framework to optimize the utility of histogram estimation with these two privacy requirements. To clarify the goal of privacy protection, we personalize the traditional definition of LDP. We design two independent approaches to minimize the utility loss: Advanced Combination, which composes multilevel results for utility optimization, and Data Recycle with Personalized Privacy, which enlarges the sample size for an estimation. We demonstrate their effectiveness on privacy and utility, respectively. Moreover, we embed these approaches within a Recycle and Combination Framework and prove that the framework stably achieves the optimal utility by quantifying its error bounds. On real-world datasets, our approaches are experimentally validated and remarkably outperform baseline methods.

Index Terms-Differential privacy, crowdsourcing, histograms

# 1 INTRODUCTION

Crowdsourcing has evolved into an efficient way for understanding user demand. It benefits from widely aggregated user data. However, users may refuse to be engaged in a crowdsourcing tasks due to increasingly severe privacy risk (e.g., state sponsored data breach of Yahoo in 2014 and iCloud photo leakage in the same year). To improve the user engagement, some privacy protections are necessary for users' sensitive information (e.g., location and income). Meanwhile, it should not bring much error to the data analysis.

Local differential privacy (LDP) [1] is a de facto concept to defend user privacy without any reliance on trusted third-parties. It ensures that (i) the data collector never possesses the raw data; (ii) useful statistics can still be derived from privatized data. This notion opens a win-win prospect of the privacy mechanism design such that the individual privacy is preserved and also the utility for statistical analysts is not compromised. Many utility-optimized mechanisms and applications have been proposed with LDP, such as optimal mechanisms for classical estimations under minimax framework [2], succinct histogram estimation with low communication [3] and a practical LDP-based technique RAPPOR [4]. Most of them assume that all users and statistic analysts have identical privacy requirements. However, this assumption is impractical. On account of different careers and culture backgrounds, users' privacy preferences could various for the same information in actual scenarios.

- The authors are with the School of Computer Science and Technology, University of Science and Technology of China, Hefei, Anhui 230000, China. E-mail: {nyw2016, hzq, wangsw}@mail.ustc.edu.cn, {qubit, lshuang, xkxie}@ustc.edu.cn.

Manuscript received 17 May 2017; revised 23 Mar. 2018; accepted 10 May 2018. Date of publication 29 May 2018; date of current version 5 Mar. 2019. (Corresponding author: Wei Yang.)

Recommended for acceptance by G. Chen.  
For information on obtaining reprints of this article, please send e-mail to: reprints@ieee.org, and reference the Digital Object Identifier below. Digital Object Identifier no. 10.1109/TKDE.2018.2841360

For instance, location information is highly sensitive for celebrities, since some irrational fans may stalk them by this data, but it is not that risky for ordinary travelers who even inform others of their coordinates for personal safety.

Besides, based on diverse history backgrounds and industry domains, the credibility of analysts is inequable, resulting in multiple privatization requests for statistic (e.g., the statistic provided to an organization with impeccable privacy policies and good records on data security can be with loose privatization, but for institutes with bad records on data security, the privatization for the provided statistic should be more strict). However, most of current utility-improved works on histogram ignore the multiple privatization requests due to the different credibility of analysts [5] [6], [7], [8]. They commonly output one privatized result of a certain privacy requirement. Li et al. [9] gives a method which can output data of multilevel trust, but it assumes the existence of a trustful collector and has high time and space complexity on the size of data domain.

Motivated by such considerations, in this paper, we study how to optimize the utility of estimated histograms while considering the personalized privacy requirement of users and diverse credentials of analysts. In our solution, the strength of privacy protection is partitioned into several levels and progressively decreases from the top to the bottom. Users protect their data with the protection strength they desire and the collector outputs utility-optimized histograms estimated on user-provided data at multiple privacy levels to analysts of diversified credentials.

Several challenges arise under this multilevel privacy setting. First, since the credibility of analysts varies (i.e., the privacy levels of provided statistics are diverse), how to improve the utility of estimated histograms with the consideration of credibility constraints (i.e., reducing the estimated error while preserving the privacy levels users require) is a challenge. Second, in the setting of multilevel privacy, users could choose the privacy level as they desire; thus data would be dispersed at some levels, making it insufficient for estimations.

To this end, in this paper, we for the first time propose a utility optimization framework, called Recycle and Combination Framework (RCF), for histogram estimation (HE) with personalized multilevel privacy. For the first challenge, we propose a scheme Advanced Combination (AC). It selects multiple estimations from privacy levels which are accorded with the credibility of analysts, and combines them with reasonable weights. By utilizing a least square method, we solve the optimized coefficients for combination, and prove that our scheme reaches the utility loss minimization (w.r.t.  $\ell_2$ -error). Additionally, AC is a problem-independent scheme for utility optimization and suitable for various estimations with resoluble error. To handle the second challenge (i.e., data deficiency caused by personalized privacy), we give a preprocessing strategy, named Data Recycle with Personalized Privacy (DRPP). By novelly integrating the technique of data derivation [10] with LDP, our strategy can replenish data for a privacy level without additional information and its effectiveness on privacy and utility can be theoretically and practically validated. DRPP overcomes two weaknesses of the naive solution which is based on composition theorem [11] (denoted as NE): the uncertainty of utility improvement and the high complexity w.r.t. time and space. Moreover, AC and DRPP are two independent strategies and can be combined together. Therefore, we integrate them within RCF, yielding an enhanced solution for both. The feasibility of RCF is guaranteed by the operating characteristics of AC and DRPP. Through the formalized error bounds, it can be demonstrated that the integration not only mitigates limitations of DRPP and AC, but strengthens their optimization effects. Finally, we confirm the superiority of RCF on utility and some relevant theoretical analyses with comprehensive experiments on real-world datasets.

In summary, the main contributions of this paper are listed as follows:

- Error Minimization through Weighted Combination. To improve the estimation accuracy with credibility constraint, we design a scheme Advanced Combination, which composes estimations from multiple privacy levels. This scheme conforms to the definition of personalized LDP and credibility requirements. With the least square method, AC can find the optimal weights for composition, and can achieve utility loss minimization. In addition, a quantified error of AC is given, which clarifies the relationship between utility and privacy levels.  
- Utility Improvement with Data Derivation. Our design of Data Recycle with Personalized Privacy represents that for the first time the statistic utility is improved by independent sample expansion without extra information and samples. By integrating data derivation techniques with LDP, our strategy can derive different private versions from the one offered by a user (i.e., generate a privatized data of the level different from the level a user chooses). It satisfies personalized LDP, and its derived versions are valid for the corresponding estimations without extra bias. DRPP enlightens a new way to optimize the utility for private estimation problems.  
- Strengthened Scheme with Certifiable Error Bounds. A strategy Recycle and Combination Framework, which integrates AC and DRPP, is proposed. It overcomes the weaknesses of AC and DRPP, and embraces their strengths. In privacy aspect, it can be proved that

TABLE1 Notations  

<table><tr><td>Symbol</td><td>Description</td></tr><tr><td>\(\mathcal{E}\)</td><td>The set of privacy budget</td></tr><tr><td>\(\mathcal{Z}_u\)</td><td>The noisy version set of user u</td></tr><tr><td>N</td><td>The number of user</td></tr><tr><td>τ</td><td>The privacy level</td></tr><tr><td>\(\epsilon^{\tau}\)</td><td>The privacy budget on level τ</td></tr><tr><td>\(G_{\tau}\)</td><td>The set of user-provided \(\epsilon^{\tau}\) versions</td></tr><tr><td>\(\mathbf{X}_u\)</td><td>The true binary vector of user u</td></tr><tr><td>\(\overline{\mathbf{X}}_u[j]\)</td><td>The inverted jth element of \(\mathbf{X}_u\)</td></tr><tr><td>\(\mathbf{Z}_u^{\tau}\)</td><td>The noisy version of u&#x27;s data at privacy level τ</td></tr><tr><td>P</td><td>The histogram estimated on the raw data</td></tr><tr><td>\(\widehat{\mathbf{P}}\)</td><td>The histogram estimated on the privatized data</td></tr></table>

RCF preserves the original effect of privacy protection, satisfying personalized LDP. In utility aspect, we figure out the error of RCF, and compare it with other methods validating its superiority on utility. Moreover, we illustrate that our optimization strategies are problem-independent and can be applied to various private estimations with quantifiable error.

- Multi-dimension Validation. To show the applicability of our approaches, we implement them on real-world datasets of different size. By comparing to original non-optimized estimations, we show that NE is practically useless for improving utility. Through comprehensive simulations and comparisons with other optimization methods, we experimentally verify the effectiveness and limitations of AC and DRPP, and the utility advantages of RCF that it always outperforms each of them. The influence of some parameters (e.g., level gap) on utility is also presented.

# 2 SYSTEM OVERVIEW

In the following context, we use normal letters to denote scalar variables, bold capital letters to denote vectors and  $\mathbf{X}$  [i] to denote the  $i$ th element in vector  $\mathbf{X}$ .  $\mathbb{E}[\cdot]$  and  $\text{Var}[\cdot]$  represent the expectation and variance, respectively. Additionally, we use  $\|\cdot\|_{\ell}$  to denote the  $\ell$ -norm. Table 1 summarizes the notations used in this paper.

# 2.1 Problem Definition

The privacy protection is partitioned into  $m$  levels, denoted as  $\mathcal{E} = \bigcup_{\tau=1}^{m} \{\epsilon^{\tau}\}$ , where  $\epsilon^{\tau}$  represents the privacy budget at level  $\tau$ . The higher the level is (i.e., 1st level is the top,  $m$ th is the bottom), the more strict the privacy protection becomes. The difference between two sequential ranks is  $\Delta_{\epsilon} = \epsilon^{\tau+1} - \epsilon^{\tau} > 0$ . To unify the privacy preference of users and the credibility of analysts, they are both measured on these levels. If an institute is confidential at level  $\tau$ , then the provided histogram should be estimated on the privatized data whose budget is  $\epsilon^{\tau}$  at most. Note that how to decide the credibility is beyond the scope of this paper, therefore we skip it here.

The histogram is defined on a discrete and finite alphabet, denoted by  $\mathcal{T} = \{t_1,t_2,\dots ,t_k\}$ .  $t_i$  represents the  $i$ th value of the attribute  $\mathcal{T}$ . For example, if  $\mathcal{T}$  denotes the politics preference in a selection, then  $t_i$  represents a specific political party. We formally take  $k$  basis vectors  $e_1,e_2,\ldots ,e_k\in \{0,1\} ^k$  to represent items in  $\mathcal{T}$  respectively.

![](images/703b08dc3e9f52bf59f34f28a09a028c86204ee20045e9a4eeb06a0f8f4ad75b.jpg)  
Fig. 1. The private framework for histogram estimation.

There are  $N$  users. Every user has an item in  $\mathcal{T}$ , denoted by  $\mathbf{X}_u = e_j$  ( $u\in [1,N]$  and  $j\in \{1,\dots ,k\}$ ).  $u$  chooses a privacy level  $\tau$ . We assume that the user's choice is related to what  $\mathcal{T}$  represents (e.g., politics preference, health condition), but is independent of its specific value. Then  $u$  sanitizes  $\mathbf{X}_u$  with the privacy budget allocated to level  $\tau$ , and sends  $<  \mathbf{Z}_{u}^{\tau},\tau >$  to the collector, where  $\mathbf{Z}_u^\tau$  is the  $\epsilon^{\tau}$ -private version of  $\mathbf{X}_u$ . The collector estimates the histogram at each privacy level based on the user-provided data  $\{\mathbf{Z}_u^\tau \}_{u = 1}^N$ , and sends the corresponding result to an institute according to its credibility.

Our goal is to optimize the utility of the estimated histogram on each level while achieving the personalized privacy requirement. This optimization problem is considered under honest-but-curious model (also called semi-honest model or passive model), where the collector snoops user's privacy from the data a user provides, and analysts snoop it only by using the estimated results provided by the collector, but they both do not mine user's privacy in malicious way (e.g., attacking user's device or using additional information). The overall procedure of our framework (RCF) is shown in Fig. 1. After gathering the sanitized user data, we make optimization from two aspects, namely, preprocessing samples at each level and postprocessing estimated results.

# 2.2 Privacy Guarantee

Local differential privacy is an extended version of differential privacy (DP) [12], which is proposed for the situation where a user trusts nobody and shares data only if the data is properly sanitized. It requires that the output of a privacy mechanism should be likely the same for any data a user may have.

Definition 1 (Local Differential Privacy [1]). Let  $\mathcal{T} = \{t_1, t_2, \ldots, t_k\}$  be a discrete and finite alphabet. A probability mechanism  $\mathcal{A}$  is said to satisfy  $\epsilon$ -local differential privacy ( $\epsilon$ -LDP), if for any two values  $t, t' \in \mathcal{T}$  and for any output  $\mathcal{Z} \subseteq \text{Range}(\mathcal{A})$ ,

$$
\frac {\Pr [ \mathcal {A} (t) = \mathcal {Z} ]}{\Pr [ \mathcal {A} \left(t ^ {\prime}\right) = \mathcal {Z} ]} \leqslant e ^ {\varepsilon}. \tag {1}
$$

The parameter  $\epsilon$  is the privacy budget. The larger the  $\epsilon$  is, the less the protection strength becomes. This definition formally ensures that there is at most  $e^{\epsilon}$  output distinguishability in probabilities when the input data differs; that is, an adversary cannot distinguish user's raw data just by seeing the perturbed versions.

Essentially, LDP is a definition of personalized privacy only if users can select the protection strength  $(\epsilon)$  according

to their own preferences. Thus, we give the definition of personalized version of LDP (PVLDP) as follow:

Definition 2 ( $\epsilon$ -PVLDP). Let  $\mathcal{T} = \{t_1, t_2, \ldots, t_k\}$  be a discrete and finite alphabet. User  $u$  owns data  $t \in \mathcal{T}$  and has privacy requirement  $\epsilon_u$ . A randomized mechanism  $\mathcal{A}$  satisfies  $\epsilon_u$ -PVLDP for  $u$ , if for any  $t' \in \mathcal{T}$ ,

$$
\frac {P r [ \mathcal {A} (t) = \mathcal {Z} _ {u} ]}{P r [ \mathcal {A} \left(t ^ {\prime}\right) = \mathcal {Z} _ {u} ]} \leqslant e ^ {\epsilon_ {u}}, \tag {2}
$$

where  $\mathcal{Z}_u$  contains all private data belonging to  $u$ .

Different from traditional LDP where the privacy budget is a global constant for all users, the budget is locally determined in PVLDP, which means the initiative of privacy control is actually back to a user.

There are many useful properties of differentially private mechanisms. Moreover, we include two properties of differentially private mechanisms, which will be used in our proofs. One is Composition Theorem, which defines the protection strength for the sequential executions of several independent LDP mechanisms on the same input; the other is Post-processing Theorem, which guarantees the privacy of operations applied on the privatized data.

Theorem 1 (Composition Theorem [11]). Let  $\mathcal{A}_1, \mathcal{A}_2, \ldots, \mathcal{A}_l$  be a series of probability mechanisms and each of them provides  $\epsilon_i$ -LDP. If mechanism  $\mathcal{A}$  applies  $\{\mathcal{A}_i\}_{i=1}^l$  independently to user data  $t$  and outputs a vector where each element is the result of the corresponding mechanism, then  $\mathcal{A}$  is said to satisfy  $(\sum_{i=1}^l \epsilon_i)$ -LDP.

Theorem 2 (Post-processing Theorem [13]). For any method  $\psi$  which works on the output of a  $\epsilon$ -differentially private mechanism  $\mathcal{M}$  without accessing the raw data, the integrated procedure  $\psi \circ \mathcal{M}$  remains  $\epsilon$ -differentially private.

# 2.3 Basic Model

We use the mechanism proposed in [2] for multinomial estimation as the basic data perturbation block to achieve utility-optimized estimation with personalized privacy, which originates from the idea of Randomized Response [14]. The privatization on the user side and the estimation on the collector side are described in Algorithms 1 and 2, respectively.

# Algorithm 1. User Data Perturbation (UDP)

Require: User's tuple  $\mathbf{X}_u$ , privacy parameter  $\epsilon^\tau$ .

Ensure: Sanitized data  $<  \mathbf{Z}_u^\tau ,\tau >$

1: for  $i = 1$  to  $k$  do  
2:

$$
\mathbf {Z} _ {u} ^ {\tau} [ i ] = \left\{ \begin{array}{l l} \mathbf {X} _ {u} [ i ] & \text {w i t h p r o b a b i l i t y} \frac {e ^ {\epsilon^ {\tau} / 2}}{1 + e ^ {\epsilon^ {\tau} / 2}}; \\ \overline {{\mathbf {X}}} _ {u} [ i ] & \text {w i t h p r o b a b i l i t y} \frac {1}{1 + e ^ {\epsilon^ {\tau} / 2}} \end{array} \right. \tag {3}
$$

3: end for  
4: Send  $<  \mathbf{Z}_n^\tau ,\tau >$  to the collector.

The input  $G_{\tau}$  in Algorithm 2 only contains user-provided  $\epsilon^{\tau}$ -private versions without any optimization and  $\sum_{\tau = 1}^{m}|G_{\tau}| = N$ . We regard the histogram estimation made on these primitive groups as the baseline for measuring the effectiveness of optimization strategy, and denote it as PG. Duchi et al. in [2] (Section 5.5.2) have already proven that this privatized method satisfies  $\epsilon^{\tau}$ -LDP. Therefore,  $\epsilon^{\tau}$ -PVLDP also holds for

UDP. In addition, the utility of the corresponding histograms (estimated by HE) are optimal in terms of classical minimax framework.

# Algorithm 2. Histogram Estimation (HE)

Require: Sanitized tuple group  $G_{\tau}, \epsilon^{\tau}$ .

Ensure: The estimated result  $\hat{\mathbf{P}}_{\tau}$

1:

$$
\widehat {\mathbf {P}} _ {\tau} = \frac {1}{n _ {\tau}} \sum_ {h = 1} ^ {n _ {\tau}} \left(\mathbf {Z} _ {h} ^ {\tau} - \frac {1}{e ^ {\epsilon^ {\tau} / 2} + 1}\right) \frac {e ^ {\epsilon^ {\tau} / 2} + 1}{e ^ {\epsilon^ {\tau} / 2} - 1}; \tag {4}
$$

$\triangleright \mathbb{1}$  represents all  $1^{\prime}s$  vector of length  $k$

2: return  $\widehat{\mathbf{P}}_{\tau}$

# 2.4 Utility Metrics

In this paper, we evaluate the performance of a strategy by the bias and the Mean Squared Error of its output. The bias of an estimation is defined on the expectation

$$
\operatorname {B i a s} (\widehat {\mathbf {P}}) = \mathbb {E} [ \widehat {\mathbf {P}} ] - \mathbf {P},
$$

where  $\widehat{\mathbf{P}}$  and  $\mathbf{P}$  represent the histogram estimated on the perturbed data and the one on the raw data, respectively. Notice that in this work, we consider a general form of histograms. The bins of a histogram cover the data domain and have no overlap.

The histogram estimation over the entire data domain can be treated as a vector, where each element of the vector represents the value of its corresponding bin. In that case, without losing any generality, we apply the operator Mean Squared Error (MSE)

$$
M S E (\widehat {\mathbf {P}}) = \mathbb {E} [ | | \widehat {\mathbf {P}} - \mathbf {P} | | _ {2} ^ {2} ],
$$

to measure the overall quality of an estimated histogram and the utility optimization w.r.t.  $\ell_2$ -error is also based on it.

# 3 ADVANCED COMBINATION SCHEME

Data is dispersed into several levels, lowering the accuracy of the estimated results of levels. Hence, for the improvement of accuracy, we design a strategy named Advanced Combination, which utilizes the results from different levels, to assist the estimation on the target level. It optimally combines estimations from different levels, and figures out a utility-optimized histogram w.r.t.  $\ell_2$ -error.

Section 3.1 illustrates the workflow of AC, and Section 3.2 analyses its utility performance.

# 3.1 Scheme Description

Assume that  $\mathcal{P} = (\widehat{\mathbf{P}}_1, \ldots, \widehat{\mathbf{P}}_m)^\top$  is an  $m \times k$  matrix, where  $\widehat{\mathbf{P}}_{\tau}$ $(1 \leqslant \tau \leqslant m)$  is the histogram computed on the primitive group  $G_{\tau}$ . AC linearly combines these estimated results  $\widetilde{\mathbf{P}} = W\mathcal{P}$ , where  $W = (\omega_1, \ldots, \omega_m)$  and  $\sum_{\tau=1}^{m} \omega_{\tau} = 1$ . To optimize the utility of a level in terms of  $\ell_2$ -error with the credibility constraint, AC should minimize the expectation of the residual sum of squares

$$
E [ R S S (\boldsymbol {W}) ] = E \left[ (\mathbf {P} - \boldsymbol {W P}) (\mathbf {P} - \boldsymbol {W P}) ^ {\top} \right], \tag {5}
$$

with the delicately decided coefficients  $W$ . Now the problem is transferred into linear regression model with ordinary least squares. Algorithm 3 shows the detailed optimization procedure of AC.

Level L1 L2 L3 L4 L5 Budget (€) 0.5 1.0 1.5 2.0 2.5

L4  $(\varepsilon^4 = 2.0)$  : Remain:  $\mathrm{e / (e + 1)}\approx 0.731$  Inverse:  $1 / (\mathrm{e} + 1)\approx 0.279$

![](images/bd8e764baa0049ea87666e8bb336bd3a180c354e4e21bfe3f964a0f1a9172bf7.jpg)  
(a) UDP

![](images/0f18351ce34a59c80e7ef34c7c416b764085c818b6b5284cac7a5bf0cb6d5c97.jpg)  
Fig. 2. Running example of AC.  
(b) AC

AC is applied on the collector side and takes the histograms estimated by PG as input. The weights are set to 0 for groups whose privacy budgets are larger than the desired one (i.e., for the levels lower than  $d$ ) (lines 1-2). The weight for the group  $G_{\tau}$  ( $1 \leqslant \tau \leqslant d$ ) is set to

$$
\begin{array}{c} \overline {{1 - \sum_ {j = 1} ^ {k} p _ {j} ^ {2} + k / (e ^ {\epsilon^ {\tau} / 2} + e ^ {- \epsilon^ {\tau} / 2} - 2)}} \\ \hline \sum_ {\tau = 1} ^ {d} \frac {n _ {\tau}}{1 - \sum_ {j = 1} ^ {k} p _ {j} ^ {2} + k / (e ^ {\epsilon^ {\tau} / 2} + e ^ {- \epsilon^ {\tau} / 2} - 2)} \end{array}
$$

(line 6). Fig. 2 shows a running

example to illustrate the procedure of AC. Assume a user  $u$  has a tuple (0010) and selects 4th level. Then she/he flips  $\mathbf{X}_u$  into  $\mathbf{Z}_u$  with the probability in Eq. (3) of  $\epsilon^{\tau} = 2.0$ . The collector aggregates all the privatized data  $\mathbf{Z}_u$ , and uses HE (Algorithm 2) to estimate histogram for each level. At last, the collector combines each level's histogram with the weights computed from Algorithm 3.

# Algorithm 3. Advanced Combination (AC)

Require: Histograms  $\{\widehat{\mathbf{P}}_{\tau}\}_{\tau = 1}^{m}$ , privacy level  $d$ .

Ensure: Estimation  $\mathbf{P}_d$ .

1: for  $\tau = d + 1$  to  $m$  do  
2:  $\omega_{\tau} = 0;$  
3: end for  
4: for  $\tau = 1$  to  $d$  do

$$
5: \quad \omega_ {\tau} = \frac {\frac {n _ {\tau}}{1 - \sum_ {j = 1} ^ {k} p _ {j} ^ {2} + k / (e ^ {\epsilon^ {\tau / 2}} + e ^ {- \epsilon^ {\tau / 2} - 2})}}{\sum_ {\tau = 1} ^ {d} \frac {n _ {\tau}}{1 - \sum_ {j = 1} ^ {k} p _ {j} ^ {2} + k / (e ^ {\epsilon^ {\tau / 2}} + e ^ {- \epsilon^ {\tau / 2} - 2})}};
$$

6: end for  
7:  $\widetilde{\mathbf{P}}_d = \sum_{\tau=1}^{m} \omega_\tau \widehat{\mathbf{P}}_d$  
8: return  $\tilde{\mathbf{P}}_d$

Though the levels higher than  $d$  have less privacy budget than the level  $d$ , leading to less accurate results at the same sample size, generally the sample size of top levels is larger than that of bottom, since users usually prefer higher protection for their privacy when they have choice. Therefore, the result of top levels may have higher utility than that of bottom. Not only that, in Theorem 4, we show that the combined result on a level is always better than the original one estimated by PG w.r.t.  $\ell_2$ -error, provided there are samples on the higher levels.

# 3.2 Theoretical Analysis

In this part, we first illustrate that AC satisfies the credibility constraint, and then prove the utility performance of AC w.r.t.  $\ell_2$ -error.

# 3.2.1 Privacy

All of its computations in AC are applied on the data generated by UDP which satisfies  $\epsilon$ -PVLDP, thus based on Theorem 2, AC achieves  $\epsilon$ -PVLDP. For the credibility constraint, we have a conclusion:

Theorem 3. The output of AC is permitted by a given credibility level  $d$  ( $1 \leqslant d \leqslant m$ ).

Proof. The detailed proof is shown in Appendix A, which can be found on the Computer Society Digital Library at http://doi.ieeecomputersociety.org/10.1109/TKDE.2018.2841360.

# 3.2.2 Utility

To prove the optimality of AC, we first explain that the solution which minimizes Eq. (5) is the one optimizing the utility w.r.t.  $\ell_2$ -error.

Lemma 1.  $\widetilde{\mathbf{P}}_d$  is an unbiased estimation for the true histogram  $\mathbf{P}$

Proof. We refer readers to Appendix B, available in the online supplement, for the proof.  $\square$

Next, we prove the optimality of the coefficients we set in AC for the utility improvement.

Lemma 2. The MSE of the estimated histogram  $\widetilde{\mathbf{P}}_d$  is

$$
M S E \left(\widetilde {\mathbf {P}} _ {d}\right) = \sum_ {\tau = 1} ^ {d} \frac {\omega_ {\tau} ^ {2}}{n _ {\tau}} \left[ \left(1 - \sum_ {j = 1} ^ {k} p _ {j} ^ {2}\right) + \frac {k e ^ {\epsilon^ {\tau} / 2}}{\left(e ^ {\epsilon^ {\tau} / 2} - 1\right) ^ {2}} \right]. \tag {6}
$$

Proof. The proof is presented in Appendix C, available in the online supplement.  $\square$

The expectation of  $RSS(\mathbf{W})$  is the MSE of  $\widetilde{\mathbf{P}}_m$ . With the privacy constraint that  $\omega_{\tau} = 0$  for  $\forall \tau > d$ , finding the optimal histogram at level  $d$  is equivalent to solve

$$
\left\{ \begin{array}{c} \min  \sum_ {\tau = 1} ^ {d} \frac {\omega_ {\tau} ^ {2}}{n _ {\tau}} \left[ B + \frac {k e ^ {\varepsilon^ {\tau} / 2}}{\left(e ^ {\varepsilon^ {\tau} / 2} - 1\right) ^ {2}} \right], \\ \text {s u b j e c t t o} \quad \sum_ {\tau = 1} ^ {d} \omega_ {\tau} = 1 \end{array} \right. \tag {7}
$$

where  $B = 1 - \sum_{j=1}^{k} p_j^2$ . We have the following theorem for this equation.

Theorem 4. Eq. (7) reaches the minimum, if

$$
\omega_ {\tau} = \frac {\overline {{B + k / (e ^ {\epsilon^ {\tau} / 2} + e ^ {- \epsilon^ {\tau} / 2} - 2)}}}{\sum_ {\tau = 1} ^ {d} \frac {n _ {\tau}}{B + k / (e ^ {\epsilon^ {\tau} / 2} + e ^ {- \epsilon^ {\tau} / 2} - 2)}}
$$

and the minimized  $\ell_2$ -error is

$$
M S E (\widetilde {\mathbf {P}} _ {d}) = \left[ \sum_ {\tau = 1} ^ {d} \frac {n _ {\tau}}{B + k / \left(e ^ {\epsilon \tau / 2} + e ^ {- \epsilon \tau / 2} - 2\right)} \right] ^ {- 1}. \tag {8}
$$

Proof. Take  $MSE$  as the function of  $\omega_{\tau}$ , the minimum of  $MSE$  is the extreme point of Eq. (6) at which the 1st partial derivatives about  $\omega_{\tau}$  is zero. By Lagrangian method, Eq. (7) is rewritten as

$$
\mathcal {L} = \sum_ {\tau = 1} ^ {d} \frac {\omega_ {\tau} ^ {2}}{n _ {\tau}} \left[ B + \frac {k e ^ {\epsilon^ {\tau} / 2}}{\left(e ^ {\epsilon^ {\tau} / 2} - 1\right) ^ {2}} \right] + C \left(1 - \sum_ {\tau = 1} ^ {d} \omega_ {\tau}\right),
$$

where  $C$  is a constant greater than zero. The 1st partial derivatives of  $\mathcal{L}$  w.r.t.  $\omega_{\tau}$  is

$$
\frac {\partial \mathcal {L}}{\partial \omega_ {\tau}} = \frac {2 \omega_ {\tau}}{n _ {\tau}} \left(\frac {k e ^ {\epsilon^ {\tau} / 2}}{(e ^ {\epsilon^ {\tau} / 2} - 1) ^ {2}} + B\right) - C.
$$

Let  $\frac{\partial\mathcal{L}}{\partial\omega_{\tau}}$  be zero. Then we have

$$
\omega_ {\tau} = \frac {C n _ {\tau}}{2 \left[ B + k / \left(e ^ {\epsilon \tau / 2} + e ^ {- \epsilon \tau / 2} - 2\right) \right]}.
$$

Through the constrain  $\sum_{\tau = 1}^{d}\omega_{\tau} = 1$  we figure out

$$
C = \frac {2}{\sum_ {\tau = 1} ^ {d} \frac {n _ {\tau}}{B + k / \left(e ^ {\epsilon^ {\tau} / 2} + e ^ {- \epsilon^ {\tau} / 2} - 2\right)}}.
$$

Bringing it back, we have  $\omega_{\tau} = \frac{D_{\tau}}{\sum_{\tau=1}^{d} D_{\tau}}$  and  $MSE(\widetilde{\mathbf{P}}_d) = (\sum_{\tau=1}^{d} D_{\tau})^{-1}$ , where  $D_{\tau} = \frac{n_{\tau}}{B + k / (e^{\epsilon \tau / 2} + e^{-\epsilon \tau / 2} - 2)}$ .

Next, we show that the solution above is optimal for this problem. Assume a set  $\mathcal{B}$  that contains the levels, the sample size of which is larger than zero, but the coefficients of which are zeros (i.e.,  $\mathcal{B} = \{\tau | \omega_{\tau} = 0, G_{\tau} \geqslant 0, 1 \leqslant \tau \leqslant d\}$ ). Similar with previous process, the optimal solution of Eq. (7) on this assumption is  $MSE_{\mathcal{B}}(\widetilde{\mathbf{P}}_d) = (\sum_{\tau \notin \mathcal{B}} D_{\tau})^{-1}$ . Therefore,  $MSE(\widetilde{\mathbf{P}}_d) \leqslant MSE_{\mathcal{B}}(\widetilde{\mathbf{P}}_d)$  always holds and the minimized  $\ell_2$ -error is Eq. (8). The theorem is proved.

With the same analysis procedure, we have the MSE of PG at level  $d$  that

$$
M S E \left(\widetilde {\mathbf {P}} _ {d} ^ {P}\right) = \left[ \frac {n _ {d}}{B + k / \left(e ^ {\epsilon d / 2} + e ^ {- \epsilon d / 2} - 2\right)} \right] ^ {- 1}. \tag {9}
$$

Compare Eqs. (8) and (9), we see that the combined result always has better theoretical utility than the original one, provided the sample size of higher levels is larger than 0. In other words, even if the results of higher levels may not be as accurate as the one of the target level, they still provide some useful information for utility improvement.

# 4 DATA RECYCLE WITH PERSONALIZED PRIVACY

According to the procedure of AC, the accuracy of the existing results is the bottleneck for its optimization effect. As shown in Eq. (9), one way to improve the accuracy of results estimated by PG (i.e., the components served for AC) is to add more samples to that privacy group.

A naive sample expansion scheme is based on composition theorem, randomly splitting privacy budget of the level user chooses to enlarge the average data volume over all levels (marked as NE). The specific algorithm is shown in Appendix D, available in the online supplement. With no doubts, NE achieves  $\epsilon^{\tau}$ -PVLDP. However, it is not a good mechanism in terms of utility, though the average data volume expands, because the volume expansion at some levels costs the volume reduction at others. Our claim is proven in the following context by analysing its theoretical error and experimental performance.

In this section, inspired by the method proposed by Xiao et al. in [10], we propose a strategy Data Recycle with Personalized Privacy, which generates multiple private versions by reusing the one provided by a user. It increases the sample size for a level without harming others, and stably improves the estimation accuracy.

# 4.1 Algorithm Description

DRPP is running at the collector side between the process of data grouping and histogram estimation. We use  $q_{\tau}$  to represent probability  $\frac{e^{\epsilon^{\tau / 2} - 1}}{\epsilon^{\tau / 2 + 1}}$ .

In Algorithm 4, DRPP first adds all user-provided  $\epsilon^{\tau}$ -private versions to the group  $G_{\tau}^{+}$  (line 1). Then, DR is invoked to derive an extra  $\epsilon^{\tau}$ -private version from the version, the provider of which chooses a privacy level lower than  $\tau$  (i.e., her/his privacy requirement is looser than  $e^{\epsilon^{\tau}}$ ) (lines 2-4).  $\mathcal{Z}_u$  preserves all the private versions of  $u$ . It holds that  $|\mathcal{Z}_u| \geqslant 1$  because it at least contains the version provided by  $u$ . After the derivation, the collector calls HE to estimate histogram on the final expanded  $G_{\tau}^{+}$ .

Algorithm 4. Data Recycle with Personalized Privacy (DRPP)  
Require: Group  $G_{\tau}$  , privacy level  $\tau$    
Ensure: Expanded data group  $G_{\tau}^{+}$    
1:  $G_{\tau}^{+} = G_{\tau}$  .  $\triangleright G_{\tau}$  initially consists of  $\epsilon^{\tau}$  -private versions sent by users   
2: for user u whose privacy level  $r > \tau$  do   
3:  $G_{\tau}^{+} = G_{\tau}^{+}\cup \mathrm{DR}(\mathcal{Z}_{u},\tau)$    
4: end for   
5: return  $G_{\tau}^{+}$

Now, we elaborate how to derive an  $\epsilon^{\tau}$ -private version from the existing data. In Algorithm 5, DR searches for the smallest budget used in  $\mathcal{Z}_u$  which is larger than  $\epsilon^{\tau}$  and the one only smaller to that (lines 1-3). Then it computes the version  $\mathbf{Z}_u^\tau$  based on the data privatized with those two budgets. There are 3 possibilities for the result of search.

Case 1: There exactly exists  $\epsilon^{\tau}$ -private version  $\mathbf{Z}_u^\tau$  in  $\mathcal{Z}_u$ . In this case, the supremum and infimum of the budget  $\epsilon^{\tau}$  in the set  $\mathcal{Z}_u$  are equal (line 4). DR returns this version to DRPP (line 5).

Case 2: All privacy budgets used in  $\mathcal{Z}_u$  are larger than  $\epsilon^{\tau}$  which indicates that the subset  $\{\mathbf{Z}_u^i |\mathbf{Z}_u^i\in \mathcal{Z}_u$  and  $i\leqslant \tau \} = \emptyset$  (line 7). In this case, DR derives the  $\epsilon^{\tau}$ -private version only from  $\mathbf{Z}_{sup}$  whose budget is the smallest one in  $\mathcal{Z}_u$ . Each element of  $\mathbf{Z}_u^\tau$  is an independent coin-flipping result following the probability

$$
\mathbf {Z} _ {u} ^ {\tau} [ j ] = \left\{ \begin{array}{l l} \mathbf {Z} _ {s u p} [ j ] & \text {w i t h p r o b a b i l i t y} \frac {q _ {s} + q _ {\tau}}{2 q _ {s}} \\ \overline {{\mathbf {Z}}} _ {s u p} [ j ] & \text {w i t h p r o b a b i l i t y} \frac {q _ {s} - q _ {\tau}}{2 q _ {s}}. \end{array} \right. \tag {10}
$$

Case 3: There exist versions in  $\mathcal{Z}_u$  whose privacy budgets are smaller than  $\epsilon^{\tau}$ . In this case,  $\mathbf{Z}_u^\tau$  is jointly produced by  $\mathbf{Z}_{sup}$  and  $\mathbf{Z}_{inf}$  whose budgets are only superior and inferior to  $\epsilon^{\tau}$ , respectively (lines 12-19). Since both of them are 0-1 vectors, there are two sub-cases we need to further consider.

For the  $j$ th element  $(j\in [1,k])$ , if  $\mathbf{Z}_{sup}[j]$  and  $\mathbf{Z}_{inf}[j]$  are equal,  $j$ th bit of  $\mathbf{Z}_u^\tau$  is generated with the probability

$$
\mathbf {Z} _ {u} ^ {\tau} [ j ] = \left\{ \begin{array}{l l} \mathbf {Z} _ {s u p} [ j ] & \text {w i t h p r o b a b i l i t y} \frac {1 + f _ {1} + g _ {1}}{2} \\ \overline {{\mathbf {Z}}} _ {s u p} [ j ] & \text {w i t h p r o b a b i l i t y} \frac {1 - f _ {1} - g _ {1}}{2}, \end{array} \right. \tag {11}
$$

where  $f_{1} = \frac{q_{\tau}}{q_{s}}$ ,  $g_{1} = \frac{q_{s} - q_{\tau}}{q_{s}} \left(1 - \frac{1 - q_{i} / q_{\tau}}{q_{i} / q_{s} + 1}\right)$  and  $\overline{\mathbf{Z}}_{sup}[j]$  is the inverse of  $\mathbf{Z}_{sup}[j]$ . Otherwise, the corresponding probability is changed to

$$
\mathbf {Z} _ {u} ^ {\tau} [ j ] = \left\{ \begin{array}{l l} \mathbf {Z} _ {s u p} [ j ] & \text {w i t h p r o b a b i l i t y} \frac {1 + f _ {2} - g _ {2}}{2} \\ \mathbf {Z} _ {i n f} [ j ] & \text {w i t h p r o b a b i l i t y} \frac {1 - f _ {2} + g _ {2}}{2}, \end{array} \right. \tag {12}
$$

The derived  $\mathbf{Z}_u^\tau$  in cases 2 and 3 is then inserted into  $\mathcal{Z}_u$  and returned to DRPP (lines 21, 22).

Algorithm 5. Data Recycle (DR)  
Require: Private version set  $\mathcal{Z}_u$ , privacy level  $\tau$ .  
Ensure: Expanded data group  $G_{\tau}^{+}$ .  
1:  $s = \inf \{s|\mathbf{Z}_u^s\in \mathcal{Z}_u\& s\geqslant \tau \}$ ;  
2:  $\mathbf{Z}_{sup} = \mathbf{Z}_u^s$ ;  
3:  $i = \sup \{i|\mathbf{Z}_u^i\in \mathcal{Z}_u\& i\leqslant \tau \}$ ;  
4: if  $s = i$  then  
5: return  $\mathbf{Z}_u^\tau$ ;  
6: end if  
7: if  $i$  does not exist then  
8: for  $j = 1$  to  $k$  do  
9: Compute  $\mathbf{Z}_u^\tau [j]$  by Eq. (10);  
10: end for  
11: else  
12:  $\mathbf{Z}_{inf} = \mathbf{Z}_u^i$ ;  
13: for  $j = 1$  to  $k$  do  
14: if  $\mathbf{Z}_{sup}[j] = \mathbf{Z}_{inf}[j]$  then  
15: Compute  $\mathbf{Z}_u^\tau [j]$  by Eq. (11);  
16: else  
17: Compute  $\mathbf{Z}_u^\tau [j]$  by Eq. (12);  
18: end if  
19: end for  
20: end if  
21: Insert  $\mathbf{Z}_u^\tau$  into  $\mathcal{Z}_u$ ;  
22: return  $\mathbf{Z}_u^\tau$ .

It is noticeable that the set  $\mathcal{Z}_u$  (the privacy level of  $u$  is higher than  $\tau$ ) is only recycled once for deriving new  $\epsilon^{\tau}$ -private version. It is because that reduplicative users are useless for utility improvement and would bring unexpected errors to the estimation without extra information.

Fig. 3 shows how DR works on  $\mathbf{Z}_u$  of Fig. 2a. Deriving the version of L2  $\mathbf{Z}_u^2$  from only L4 is according to the flipping probability shown in Eq. (10) (i.e.,  $\tau = 2$  and  $s = 4$ ). Then  $\mathbf{Z}_u^2$  is inserted into  $\mathcal{Z}_u$  and returned to DRPP. If the version of L3  $\mathbf{Z}_u^3$  is derived next, then  $\mathbf{Z}_u^2$  and user-provided version  $\mathbf{Z}_u^4$  are needed (i.e.,  $\tau = 3$ ,  $s = 4$ ,  $i = 2$ ). For elements whose values are same in  $\mathbf{Z}_u^2$  and  $\mathbf{Z}_u^4$  (i.e., the 1st, 3rd and 4th elements), the flipping probability is computed from Eq. (11). For the different element (i.e., the 2-nd one), the probability is change to Eq. (12).

# 4.2 Theoretical Analysis

As DRPP improves the statistic utility by recycling existing private data, it is supposed to satisfy two constraints. For the availability of an estimated histogram, the derived  $\epsilon^{\tau}$ -private version is required to be probabilistically equivalent with the one generated by  $\mathrm{UDP}(\mathbf{X}_u,\epsilon^\tau)$  on user side. For the personalized privacy, the recycle mechanism in DRPP should not violate privacy requirements proposed by users.

# 4.2.1 Availability

As the estimation (i.e., Eq. (4)) requires, given a raw data  $\mathbf{X}_u$ , the conditional probability of the corresponding derived  $\epsilon^{\tau}$ -private version is supposed to be equal to the one which is used in  $\mathrm{UDP}(\mathbf{X}_u,\epsilon^\tau)$ .

Theorem 5. Given a user  $u$  with privacy requirement  $\epsilon_u$ ,  $\mathbf{Z}_u^\tau$  is the  $\epsilon^{\tau}$ -private version generated by  $DR(\epsilon^{\tau} < \epsilon_{u})$ , then for every bit  $j$  in  $\mathbf{Z}_{u}^{\tau}$ , it satisfies that

![](images/9910363c21b3383c9a6bbe4d68b0f690fa882a8315d5b655913d132248e65927.jpg)  
Fig. 3. Running example of DRPP.

$$
\mathbf {Z} _ {u} ^ {\tau} [ j ] = \left\{ \begin{array}{l l} \mathbf {X} _ {u} [ j ] & \text {w i t h p r o b a b i l i t y} \frac {e ^ {\epsilon^ {\tau} / 2}}{1 + e ^ {\epsilon^ {\tau} / 2}} \\ \overline {{\mathbf {X}}} _ {u} [ j ] & \text {w i t h p r o b a b i l i t y} \frac {1}{1 + e ^ {\epsilon^ {\tau} / 2}}. \end{array} \right. \tag {13}
$$

Proof. Suppose that  $\mathbf{X}_u[j] = v$  ( $j \in [1, k]$  and  $v = 0$  or 1). We sort versions in  $\mathcal{Z}_u$  by the order of generation. The reordered versions are represented by  $\epsilon^{\tau_0}, \epsilon^{\tau_1}, \ldots, \epsilon^{\tau_f}$ , where  $\epsilon^{\tau_{r+1}}$ -private version is generated exactly after  $\epsilon^{\tau_r}$ .  $\epsilon^{\tau_0}$ -private version  $\mathbf{Z}_u$  is provided by  $u$  and  $\epsilon^{\tau_0} = \epsilon_u$ . Without losing any generality, we assume that except  $\epsilon^{\tau_0}$ , the first  $r^* (r^* \geqslant 1)$  versions are generated in case 2, and  $\epsilon^{\tau_{r^{*}+1}}$ -private version is generated in case 3.

At first, we prove this theorem on the first  $r \leqslant r^*$  versions by the induction on  $r$ . According to the conditional probability, we have

$$
\begin{array}{l} P r \left[ \mathbf {Z} _ {u} ^ {\tau} [ j ] = v \right] \\ = \Pr [ \mathbf {Z} _ {u} ^ {\tau} [ j ] = \overline {{\mathbf {Z}}} _ {s u p} [ j ] | \mathbf {Z} _ {s u p} [ j ] = \bar {v} ] \cdot \Pr [ \mathbf {Z} _ {s u p} [ j ] = \bar {v} ] \\ + \Pr \left[ \mathbf {Z} _ {u} ^ {\tau} [ j ] = \mathbf {Z} _ {s u p} [ j ] \mid \mathbf {Z} _ {s u p} [ j ] = v \right] \cdot \Pr \left[ \mathbf {Z} _ {s u p} [ j ] = v \right], \tag {14} \\ \end{array}
$$

where  $\overline{v}$  is the inverse of  $v$ . For  $r = 1$ ,  $\epsilon^{\tau_1}$ -private version is the first one generated by DR in  $\mathcal{Z}_u$  and  $\mathbf{Z}_{sup} = \mathbf{Z}_u$ , so that  $q_{s} = \frac{e^{\epsilon_{u} / 2} - 1}{e^{\epsilon_{u} / 2} + 1}$  and  $Pr[\mathbf{Z}_{sup}[j] = v] = \frac{e^{\epsilon_{u} / 2}}{1 + e^{\epsilon_{u} / 2}}$ . Replacing Eq. (14) with the corresponding probabilities shown in Eq. (10), we infer that

$$
\begin{array}{l} P r [ \mathbf {Z} _ {u} ^ {\tau_ {1}} [ j ] = v ] = \frac {q _ {s} - q _ {\tau_ {1}}}{2 q _ {s}} \cdot \frac {1}{1 + e ^ {\epsilon_ {u} / 2}} + \frac {q _ {s} + q _ {\tau_ {1}}}{2 q _ {s}} \cdot \frac {e ^ {\epsilon_ {u} / 2}}{1 + e ^ {\epsilon_ {u} / 2}} \\ = \frac {1}{2} + \frac {q _ {\tau_ {1}} \left(e ^ {\epsilon_ {u} / 2} - 1\right)}{2 q _ {s} \left(1 + e ^ {\epsilon_ {u} / 2}\right)} \\ = \frac {1}{2} + \frac {q _ {\tau_ {1}}}{2} = \frac {e ^ {\epsilon^ {\tau_ {1}} / 2}}{e ^ {\epsilon^ {\tau_ {1}} / 2} + 1}. \\ \end{array}
$$

Therefore, the theorem is true for  $r = 1$ . Then we assume that the theorem is true for all  $r < r^*$  (i.e.,  $Pr[\mathbf{Z}_u^{\tau_{r^{* - 1}}}[j] = v] = \frac{e^{\epsilon^{\tau_{r^{* - 1}}} / 2}}{e^{\epsilon^{\tau_{r^{* - 1}}} / 2} + 1}$ ). Based on the above proof, this inductive assumption certainly holds. Since all  $\epsilon^{\tau_r}$ -private versions ( $r \leqslant r^*$ ) are generated in case 2, inequality  $\epsilon^{\tau_r} > \epsilon^{\tau_{r + 1}}$  sequentially holds ( $r \leqslant r^* - 1$ ). Thus,  $\mathbf{Z}_{sup} = \mathbf{Z}_u^{\tau_{r* - 1}}$  is correct for  $\mathbf{Z}_u^{\tau_{r*}}$ . Following the inductive assumption and the demonstration on  $r = 1$ , it can be naturally proven that the conditional probability of  $\mathbf{Z}_u^{\tau_{r^*}}[j]$  given  $\mathbf{X}_u[j]$  satisfies Eq. (13). Thus the theorem holds for the first  $r^*$  versions generated in case 2.

Next, we show that  $\epsilon^{\tau_{r^{*} + 1}}$ -private version satisfies the theorem as well.  $\mathbf{Z}_u^{\tau_{r^{*} + 1}}$  is the first version in  $\mathcal{Z}_u$  generated in case 3; namely, the version  $\mathbf{Z}_{sup}$  with budget  $\min_{0\leqslant i\leqslant r^{*}}\{\epsilon^{i}|\epsilon^{i} > \epsilon^{\tau_{r^{*} + 1}}\}$  and the version  $\mathbf{Z}_{inf}$  with budget

$\max_{0 \leqslant i \leqslant r^{*}} \{\epsilon^{i} | \epsilon^{i} < \epsilon^{\tau_{r^{*} + 1}}\}$  both exist. We use  $\mathbf{Z}_{u}^{\tau^{+}}$  to represent  $\mathbf{Z}_{u}^{\tau_{r^{*} + 1}}$  in the following proof. According to the process of DR,  $Pr[\mathbf{Z}_{u}^{\tau^{+}}[j] = v]$  can be expressed as

$$
\begin{array}{l} P r \left[ \mathbf {Z} _ {u} ^ {+} [ j ] = v \right] \\ = \Pr \left[ \mathbf {Z} _ {u} ^ {\tau^ {+}} [ j ] = \mathbf {Z} _ {s u p} [ j ] \mid \mathbf {Z} _ {s u p} [ j ] = v \right] \cdot \Pr \left[ \mathbf {Z} _ {s u p} [ j ] = v \right] \cdot \Pr \left[ \mathbf {Z} _ {i n f} [ j ] = v \right] \\ + \Pr [ \mathbf {Z} _ {u} ^ {\tau^ {+}} [ j ] = \overline {{\mathbf {Z}}} _ {s u p} [ j ] | \mathbf {Z} _ {s u p} [ j ] = \bar {v} ] \cdot \Pr [ \mathbf {Z} _ {s u p} [ j ] = \bar {v} ] \cdot \Pr [ \mathbf {Z} _ {i n f} [ j ] = \bar {v} ] \\ + \Pr [ \mathbf {Z} _ {u} ^ {\tau^ {+}} [ j ] = \mathbf {Z} _ {s u p} [ j ] | \mathbf {Z} _ {s u p} [ j ] = v ] \cdot \Pr [ \mathbf {Z} _ {s u p} [ j ] = v ] \cdot \Pr [ \mathbf {Z} _ {i n f} [ j ] = \bar {v} ] \\ + \Pr \left[ \mathbf {Z} _ {u} ^ {\tau^ {+}} [ j ] = \mathbf {Z} _ {i n f} [ j ] \mid \mathbf {Z} _ {s u p} [ j ] = \bar {v} \right] \cdot \Pr \left[ \mathbf {Z} _ {s u p} [ j ] = \bar {v} \right] \cdot \Pr \left[ \mathbf {Z} _ {i n f} [ j ] = v \right]. \tag {15} \\ \end{array}
$$

Relying on the previous proofs, we have

$$
P r [ \mathbf {Z} _ {s u p} [ j ] = v ] = \frac {1 + q _ {s}}{2} \quad a n d \quad P r [ \mathbf {Z} _ {i n f} [ j ] = v ] = \frac {1 + q _ {i}}{2}.
$$

Bringing these two and the probabilities shown in Eqs. (11) and (12) back to (15), we deduce that

$$
\begin{array}{l} P r \left[ \mathbf {Z} _ {u} ^ {\tau^ {+}} [ j ] = v \right] \\ = \frac {1 + f _ {1} + g _ {1}}{2} \cdot \frac {1 + q _ {s}}{2} \cdot \frac {1 + q _ {i}}{2} + \frac {1 - f _ {1} - g _ {1}}{2} \cdot \frac {1 - q _ {s}}{2} \cdot \frac {1 - q _ {i}}{2} \\ + \frac {1 + f _ {2} - g _ {2}}{2} \cdot \frac {1 + q _ {s}}{2} \cdot \frac {1 - q _ {i}}{2} + \frac {1 - f _ {2} + g _ {2}}{2} \cdot \frac {1 - q _ {s}}{2} \cdot \frac {1 + q _ {i}}{2} \\ = \frac {q _ {s} + q _ {i}}{4} \left(f _ {1} + g _ {1}\right) + \frac {1 + q _ {s} q _ {i}}{4} + \frac {q _ {s} - q _ {i}}{4} \left(f _ {2} - g _ {2}\right) + \frac {1 - q _ {s} q _ {i}}{4} \\ = \frac {q _ {s} + q _ {i}}{4} \cdot \frac {q _ {s} q _ {i} + q _ {\tau^ {+}} ^ {2}}{\left(q _ {s} + q _ {i}\right) q _ {\tau^ {+}}} + \frac {1 + q _ {s} q _ {i}}{4} + \frac {q _ {s} - q _ {i}}{4} \cdot \frac {q _ {\tau^ {+}} ^ {2} - q _ {s} q _ {i}}{\left(q _ {s} - q _ {i}\right) q _ {\tau^ {+}}} + \frac {1 - q _ {s} q _ {i}}{4} \\ = \frac {q _ {\tau^ {+}} ^ {2} + q _ {\tau^ {+}} + q _ {s} q _ {i} q _ {\tau^ {+}} + q _ {s} q _ {i}}{4 q _ {\tau^ {+}}} + \frac {q _ {\tau^ {+}} ^ {2} + q _ {\tau^ {+}} - q _ {s} q _ {i} q _ {\tau^ {+}} - q _ {s} q _ {i}}{4 q _ {\tau^ {+}}} \\ = \frac {1 + q _ {\tau^ {+}}}{2} = \frac {e ^ {\epsilon^ {\tau^ {+}} / 2}}{e ^ {\epsilon^ {\tau^ {+}} / 2} + 1}. \\ \end{array}
$$

Thus, the theorem is true for  $\mathbf{Z}_u^{\tau_{\gamma^{*} + 1}}$

In the same manner, versions which are later than  $r^* + 1$  are singly derived from those on which Eq. (13) holds. Therefore, the theorem can be validated on  $\mathcal{Z}_u$  by the procedures above, and completing the proof.

The theorem validates the availability of DR's outputs for estimations, based on which we analyse the privacy performance of DRPP.

# 4.2.2 Privacy

Xiao et al. have proved that for a dataset sequentially generated from a privatized data without seeing the raw data, its overall privacy protection effect is equal to the protective effect for the data privatized with the largest budget in the set (i.e., Theorem 1 shown in [10]). According to this conclusion and the honest-but-curious model, we have the lemma.

Lemma 3. Given a set  $\mathcal{Z}_u^\prime \subseteq \mathcal{Z}_u$  and  $\mathbf{Z}_u^{max} = \mathbf{Z}_u^{\max \{\tau |\mathbf{Z}_u^\tau \in \mathcal{Z}_u^\prime \}}$  DRPP guarantees that

$$
P r \left[ \mathbf {X} _ {u} \mid \mathcal {Z} _ {u} ^ {\prime} \right] = P r \left[ \mathbf {X} _ {u} \mid \mathbf {Z} _ {u} ^ {\max } \right]. \tag {17}
$$

Compared to the version with the loosest protection in  $\mathcal{Z}_{u'}'$ , no extra confidence can be obtained by aggregating multilevel privatized data. Thus, we have a corollary.

Corollary 1. Given a set  $\mathcal{Z}_u' \subseteq \mathcal{Z}_u$  generated by DRPP and user-provided version  $\mathbf{Z}_u = UDP(\mathbf{X}_u, \epsilon)$ , inequality

$$
\text {a l w a y s h o l d s .} \quad P r \left[ \mathbf {X} _ {u} \mid \mathcal {Z} _ {u} ^ {\prime} \right] \leqslant P r \left[ \mathbf {X} _ {u} \mid \mathbf {Z} _ {u} \right] \tag {18}
$$

TABLE2 Income Survey  

<table><tr><td>Value of εt</td><td>0.2</td><td>0.4</td><td>0.6</td><td>0.8</td><td>1.0</td><td>1.2</td></tr><tr><td>Size of Gt</td><td>5000</td><td>2700</td><td>800</td><td>900</td><td>500</td><td>100</td></tr><tr><td>Size of Gt+</td><td>10000</td><td>5000</td><td>2300</td><td>1500</td><td>600</td><td>100</td></tr></table>

Also built on Lemma 3, we give a theorem.

Theorem 6. DRPP satisfies  $\epsilon$ -PVLDP.

Proof. The specific proof is shown in Appendix E, available in the online supplement.  $\square$

The above conclusions ensure that any collusion among analysts owning multilevel estimated results or between the collector and analysts, yields nothing about the target user more than what she/he is willing to share in her/his provided sanitized data. That is, personalized privacy requirement can be surely guaranteed by DRPP even if there exists collusion.

# 4.2.3 Utility

Due to the privacy constraint, for sample-expansion-based optimization methods, users who have relatively loose privacy requirement are the only sources which can provide effective extra data. The best effective expanded volume of a level  $d$  ( $d \in [1,m]$ ) is  $\sum_{\tau = d}^{m} n_{\tau}$ , indicating that every user with budget larger than  $\epsilon^d$  contributes a useful extra version. DRPP achieves this result, thus the utility of histograms estimated on DRPP is optimized in the aspect of sample expansion and its quantified error is

$$
M S E \left(\widetilde {\mathbf {P}} _ {d} ^ {D}\right) = \left[ \frac {\sum_ {\tau = d} ^ {m} n _ {\tau}}{B + k / \left(e ^ {\epsilon^ {d} / 2} + e ^ {- \epsilon^ {d} / 2} - 2\right)} \right] ^ {- 1}. \tag {19}
$$

Comparing the last two lines in Table 2, the effectiveness of DRPP for utility improvement is intuitively validated that the number of available data at each level in DRPP is no less than that in PG.

# 4.3 Performance Comparison

The symbols  $\widetilde{\mathbf{P}}_d^A$ ,  $\widetilde{\mathbf{P}}_d^D$ ,  $\widetilde{\mathbf{P}}_d^P$  and  $\widetilde{\mathbf{P}}_d^N$  represent the histogram estimated by AC, DRPP, PG, and NE, respectively.

Appendix D, available in the online supplement, shows that the budget is split randomly in NE, which means that relying on the budget division of NE to expand data volume of a privacy level is not a stable choice for improving the utility of histogram estimation. DRPP avoids the uncertainty on volume expansion by deriving new private versions from user-provided one without hurting its utility. Moreover, in NE, the random division has  $\mathrm{O}(\tau^2)$  time complexity; and a user has to provide more than one private version. In DRPP, a user only needs to report a single private version. Thus DRPP has remarkable advantages, compared to NE, on time and space complexity.

For DRPP and AC (the corresponding MSE is shown in Eq. (8)), they both obviously reduce the utility error compared to PG. Their improvement ratios, namely  $\frac{MSE(\widetilde{\mathbf{P}}_d^D)}{MSE(\widetilde{\mathbf{P}}_d^P)}$  and  $\frac{MSE(\widetilde{\mathbf{P}}_d^A)}{MSE(\widetilde{\mathbf{P}}_d^P)}$ , are both located in the range  $[1, N]$ , and the specific values depend on the distribution of privacy choice over the whole population. If all users choose the same level, AC and DRPP are equivalent to PG; but if only one user selects the most rigorous protection, the accuracy at that level would be boosted  $N$  times by applying DRPP.

The utility improvement of DRPP from the bonus of sample expansion decreases with levels. As shown in Table 2, the available data at the top  $(\epsilon = 0.2)$  is enlarged to the whole sample, but nothing changes for the data volume at the bottom  $(\epsilon = 1.2)$ . Based on Eq. (8), it is can be found that AC is useless at the top level and its optimized effect increases with the level.

# 5 RECYCLE COMBINATION FRAMEWORK

In this section, we present a complete scheme Recycle Combination Framework, which integrates AC and DRPP, and demonstrate the superiority of this integration on the utility and overheads.

# 5.1 Procedure Description

As explained in Section 4.3, the opposite trends of AC and DRPP decide they have non-overlapped additional data for utility improvement and are complementary for each other. Besides, they work on different optimization levels (i.e., AC works on existing histograms and DRPP is based on sanitized user data), which ensures that they can be applied sequentially within a framework to obtain an enhanced optimal solution. The above two characteristics lay the foundation for the integrated solution RCF. The detailed workflow is given below.

In RCF, UDP is still used on the user side to generate the privatized data with individual privacy budget. On the collector side, DRPP expands the original data group  $G_{d}$  to  $G_{d}^{+}$  (line 1). Then, the histogram  $\{\widetilde{\mathbf{P}}_{\tau}\}_{\tau = 1}^{d}$  is respectively estimated on the set  $\{G_{\tau}\}_{\tau = 1}^{d - 1} \cup G_{d}^{+}$ , where  $|\{G_{\tau}\}_{\tau = 1}^{d - 1} \cup G_{d}^{+}| = N$  (lines 2-5). AC calculates the final histogram  $\widetilde{\mathbf{P}}_d^{AD}$  by optimally combining these results (line 6).

Since NE plays the same role as DRPP does in the estimation, it can also be combined with AC (denoted as ANE). The specific description is shown in Appendix F, available in the online supplement. We use  $\widetilde{\mathbf{P}}_d^{AN}$  to represent the histogram computed by ANE.

# 5.2 Performance Analysis

In this section, we analyze the performance of RCF by comparing it with other methods (i.e., PG, DRPP, AC and ANE) on privacy, utility and overheads.

# 5.2.1 Privacy

According to Theorems 3 and 6, we know that AC and DRPP both satisfy  $\epsilon$ -PVLDP, and during the procedure of their integration, no extra data and information are used, so that RCF satisfies  $\epsilon$ -PVLDP. Following the same inference, ANE achieves  $\epsilon$ -PVLDP as well.

# 5.2.2 Utility

As shown in Algorithm 6, RCF reduces error based on the data of all users rather than that of the users who choose the desired privacy level. Based on Theorem 4 and Eq. (19), we derive the  $\ell_2$ -error of RCF

$$
\begin{array}{l} M S E \left(\widetilde {\mathbf {P}} _ {d} ^ {R C}\right) = \left\{\sum_ {\tau = 1} ^ {d - 1} n _ {\tau} \left[ B + k / \left(e ^ {\epsilon^ {\tau} / 2} + e ^ {- \epsilon^ {\tau} / 2} - 2\right) \right] ^ {- 1} \right. \\ \left. + \left(\sum_ {\tau = d} ^ {m} n _ {\tau}\right) \left[ B + k / \left(e ^ {\epsilon^ {d} / 2} + e ^ {- \epsilon^ {d} / 2} - 2\right) \right] ^ {- 1} \right\} ^ {- 1}. \tag {20} \\ \end{array}
$$

This quantified error shows that RCF effectively combines the error reductions offered by independent AC and DRPP, and theoretically outperforms either of them. More importantly, it overcomes the failure of two original strategies at top and bottom levels.

# Algorithm 6. Recycle and Combination Framework (RCF)

Require: Groups  $\{G_{\tau}\}_{\tau = 1}^{m}$ , privacy level  $d$ .

Ensure: Estimation  $\widetilde{\mathbf{P}}_d^A$ .

1:  $G_{d}^{+} = \mathrm{DRPP}(G_{d}, d)$ ;  
2:  $\mathbf{P}_d = \mathrm{HE}(G_d^+, \epsilon^d)$ ;  
3: for  $\tau = 1$  to  $d - 1$  do  
4:  $\mathbf{P}_{\tau} = \mathrm{HE}(G_{\tau},\epsilon^{\tau})$  
5: end for  
6:  $\widetilde{\mathbf{P}}_d^{RC} = \mathrm{AC}(\{\widetilde{\mathbf{P}}_\tau \}_{\tau = 1}^d, d)$ ;  
7: return  $\widetilde{\mathbf{F}}_d^{RC}$

RCF versus ANE. ANE combines AC with NE. NE can expand data volume on some levels like DRPP does, but we show that the random partition of budget used in NE sacrifices the utility at lower privacy levels. By quantifying the  $\ell_2$ -error of ANE and making a comparison between RCF and ANE, we prove that ANE is not a good choice for stably and effectively optimizing the utility of histograms.

Theorem 7. The utility of RCF is better than ANE

$$
M S E \left(\widetilde {\mathbf {P}} _ {d} ^ {R C}\right) \leqslant M S E \left(\widetilde {\mathbf {P}} _ {d} ^ {A N}\right). \tag {21}
$$

Proof. Each user-generated private version and derived version is a histogram estimated on a single data, and the  $\ell_2$ -norm error is  $B + k / (e^{\epsilon^{\tau} / 2} + e^{-\epsilon^{\tau} / 2} - 2)$  w.r.t. the corresponding privacy budget  $\epsilon^{\tau}$ . Thus, the dominator in  $MSE(\widetilde{\mathbf{P}}_d^{RC})$  can be regarded as a sum of  $\ell_2$ -norm error of each user data in the set  $\{G_{\tau}\}_{\tau = 1}^{d - 1} \cup G_d^+$ . Then Eq. (20) is rewritten as

$$
\begin{array}{l} M S E \left(\widetilde {\mathbf {P}} _ {d} ^ {R C}\right) = \left\{\sum_ {u \in \mathcal {U} _ {d}} \left[ B + k / \left(e ^ {\epsilon_ {u} / 2} + e ^ {- \epsilon_ {u} / 2} - 2\right) \right] ^ {- 1} \right. \\ \left. + \sum_ {u \notin \mathcal {U} _ {d}} \left[ B + k / \left(e ^ {\epsilon^ {d} / 2} + e ^ {- \epsilon^ {d} / 2} - 2\right) \right] ^ {- 1} \right\} ^ {- 1}, \\ \end{array}
$$

where  $\mathcal{U}_d = \{u|\epsilon_u\leqslant \epsilon^d\}$ $(|\mathcal{U}_d| = \sum_{\tau = 1}^d n_\tau)$  represents a set of users whose privacy requirement are rigorous than  $d$ th level (i.e., the chosen budget  $\epsilon_{u}$  are smaller than  $\epsilon^d$ ).

In NE, user's privacy budget is split into several different parts to provide multiple private versions for one raw data. This process is formalized as  $\epsilon_{u} = \sum_{v=1}^{s} \alpha_{uv}$ , where  $s \geqslant 1$  and  $\alpha_{uv} \in \mathcal{E}$ . To avoid repetitive user data in ANE, for each user, only the private version with budget only inferior to  $\epsilon^{d}$  can be used for an estimation. Then we have

$$
\begin{array}{l} M S E (\widetilde {\mathbf {P}} _ {d} ^ {A N}) = \left[ \sum_ {\tau = 1} ^ {d} \frac {\left| G _ {\tau} ^ {N E} \right|}{B + k / \left(e ^ {\epsilon^ {\tau} / 2} + e ^ {- \epsilon^ {\tau} / 2} - 2\right)} \right] ^ {- 1} \\ = \left\{\sum_ {u \in \mathcal {U} _ {d}} \left[ B + k / \left(e ^ {\beta_ {1} / 2} + e ^ {- \beta_ {1} / 2} - 2\right) \right] ^ {- 1} \right. \\ \left. + \sum_ {u \notin \mathcal {U} _ {d}} \left[ B + k / \left(e ^ {\beta_ {2} / 2} + e ^ {- \beta_ {2} / 2} - 2\right) \right] ^ {- 1} \right\} ^ {- 1}, \\ \end{array}
$$

where  $G_{\tau}^{NE}$  denotes the  $\epsilon^{\tau}$  private version set generated by NE,  $\beta_{1} = \max_{1\leqslant v\leqslant s}\{\alpha_{uv}\}$  and  $\beta_{2} = \max_{1\leqslant v\leqslant s}\{\alpha_{uv}|\alpha_{uv}\leqslant \epsilon^{d}\}$ . Since any part of budget partition is no more than  $\epsilon^d$  for  $\forall u\in \mathcal{U}_d$ , the largest one is what ANE needs. However, some parts may be larger than  $\epsilon^d$  if a user has looser privacy preference ( $\epsilon_{u} = \epsilon^{\tau},\tau >d$ ), thus a constraint is set in  $\beta_{2}$ . When all parts of a budget exceed  $\epsilon^d$ ,  $\beta_{2} = 0$ , namely, this user would not join in this estimation.

It is obvious that  $h = e^{x} + e^{-x} - 2$  is an increasing function, indicating that for  $\forall u \in \mathcal{U}_d$ ,

$$
\begin{array}{l} e ^ {\max  \left\{\alpha_ {w v} \right\} / 2} + e ^ {- \max  \left\{\alpha_ {w v} \right\} / 2} - 2 \leqslant e ^ {\frac {1}{2} \sum_ {v = 1} ^ {s} \alpha_ {w v}} + e ^ {- \frac {1}{2} \sum_ {v = 1} ^ {s} \alpha_ {w v}} - 2 \\ = e ^ {\epsilon_ {u} / 2} + e ^ {- \epsilon_ {u} / 2} - 2. \\ \end{array}
$$

Similarly, for  $\forall u\notin \mathcal{U}_d$

$$
\begin{array}{l} e ^ {\frac {1}{2} \max  _ {1 \leqslant v \leqslant s} \left\{\alpha_ {u v} | \alpha_ {u v} \leqslant \epsilon^ {d} \right\}} + e ^ {- \frac {1}{2} \max  _ {1 \leqslant v \leqslant s} \left\{\alpha_ {u v} | \alpha_ {u v} \leqslant \epsilon^ {d} \right\}} - 2 \\ \leqslant e ^ {\epsilon_ {d} / 2} + e ^ {- \epsilon_ {d} / 2} - 2. \\ \end{array}
$$

In that case, Eq. (21) is validated. Equality appears when the budgets is not split for users whose privacy requirements are no more than  $d$  (i.e.,  $\epsilon_u \leqslant \epsilon^d$ ) and  $\epsilon^d$  is one part of the budget division for users who require protections looser than  $d$  (i.e.,  $\epsilon_u > \epsilon^d$ ).

Because of the randomness of  $\beta_{1}$  and  $\beta_{2}$ , the effectiveness of ANE on utility improvement is uncertain for the original histogram estimated by PG, and greatly depends on the privacy level. Yet, RCF shows a stable effectiveness and always provides a result outperforms PG. Depending on Eq. (20), its error bounds are

$$
\frac {k}{N (e ^ {\epsilon m / 2} + e ^ {- \epsilon m / 2} - 2)} \leqslant M S E (\widetilde {\mathbf {P}} _ {d} ^ {R C}) \leqslant \frac {\frac {k - 1}{k} + \frac {k}{(e ^ {\epsilon^ {1 / 2}} + e ^ {- \epsilon^ {1 / 2}} - 2)}}{N},
$$

where  $\sum_{d=1}^{m} n_d = N$ . The lower bound occurs on the bottom level, when all users choose the largest privacy budget  $(\epsilon^m)$  and have the same data  $(B = 0)$ . The upper bound is reached on the top level, when the distribution of user data over domain is uniform distribution  $(B = \frac{k-1}{k})$ .

According to the error bounds, some assistant information (e.g., sample size and level setting) could be drawn to guide the data aggregation. Here is an example.

Example 1. Assume in an income survey, the privacy protection is divided into 10 levels and the size of attribute domain is 10. The top privacy level (with the smallest budget) is  $\epsilon^1 = 0.2$ , the bottom level (with the loosest budget) is  $\epsilon^{10} = 2$  and the gap between two sequential levels is  $\Delta_{\epsilon} = 0.2$ . A statistician whose credibility is on level 10 requires accuracy  $MSE \leqslant 0.01$ .

(1). Without knowing the distribution of privacy choices, the sample size should be  $N = 90 + \frac{1000}{e^{0.1} + e^{-0.1} - 2} \approx 100$ , 090 at least to ensure the utility.  
(2). With the priori information that the privacy preferences are uniformly distributed over population, the sample size  $N = 2610$  is enough to meet the requirement because  $\{0.1N\sum_{t=1}^{10}[0.9 + 10/(e^{\epsilon^{t}/2} + e^{-\epsilon^{t}/2} - 2)]^{-1}\}^{-1} < 0.01$ .  
(3). With the same priori information, if there is only 2,000 users, the current level setting is impossible to achieve the requirement. Thus, we should adjust level gap or budget range to reach the accuracy.

![](images/5d5edf9e444f7ee44523a9a0a5c704ce4136f165fbeb262496273283858a5f3a.jpg)  
(a) Uniform  $(\Delta = 0.1)$

![](images/ab4b34c639e7355e4d0a0edc1c1257e1d912f0bf760d7e02b397a83b3e2bb71f.jpg)  
Fig. 4. Baseline methods on job dataset.  
(b) Gaussian  $(\Delta = 0.1)$

![](images/3ca2869a65acdcb94bcb41baa4bc3be72a651fe579253455835e5878c9282bcc.jpg)  
(c) Uniform  $(\Delta = 0.5)$

![](images/9b0fd605d88943188dbda3087d2e03f549fc834a8388fb0331d2b5df46ab21cc.jpg)  
(d) Gaussian  $(\Delta = 0.5)$

Remark. The procedure of DRPP works on the samples before the estimation and AC finds the optimal combination weights for the estimated results. Therefore, both of them and RCF are independent of estimation problems and can be readily extended to various personalized private estimation problems with solvable error measurements. Moreover, the credibility constraint is inevitably broken when analysts and the collector collude, but privacy requirements are still preserved, due to the guarantee provided by Corollary 1.

# 5.2.3 Complexity

We take a single user as the basic unit for cost computing.

Time Complexity. As shown in Algorithms 6 and 8, the time costs of RCF and ANE are both  $O(N)$  on the collector side. In RCF, UDP is required to be applied on the user side and its time complexity is  $O(1)$ . In ANE, NE replaces UDP, and its time overhead is  $O(m^{\frac{3}{2}})$  ( $m$  is the number of privacy level) due to the stochastic budget partition used in NE. For PG, the time complexity is  $O(1)$  at both sides.

Communication and Space Complexity. Since  $s$  versions are generated on the user side in NE, the communication cost and space cost (on the collector side) are  $O(s)$  for ANE. For UDP-based strategies PG and RCF, each user only provides one private version, thus their communication overheads are  $O(1)$ . On the collector side, the space cost of PG is  $O(1)$ , as well as RCF, because extra private versions can be timely derived from user-provided data.

# 6 EXPERIMENTS

To show the practical effect of utility optimization, we implement all the strategies mentioned before (i.e., NE, AC, DRPP, ANE and RCF) and three classical strategies (i.e., Laplace [11], Boost [5] and Succinct Histogram Protocol (SHP) [3]) on the real-world datasets and compare their performances.

# 6.1 Experiment Settings

# 6.1.1 Datasets

The first dataset Job is drawn from 2011 Bank Marketing dataset [15] which includes 45211 instances of 12 different values (e.g., "entrepreneur"). Another dataset Citizen is extracted from a census database in IPUMS of USA [16] which has 500,000 instances of 4 feature values (e.g., "Born abroad of American parents").

# 6.1.2 Environment & Parameters

Our experiments are conducted on a PC with 3.3 GHz Intel i5 CPU and 4 GB memory. The privacy is categorized into 10 levels according to the protective strength. The top level

(denoted as L1) is the most rigorous level with the smallest budget that  $\epsilon^1 = \Delta_{\epsilon}$ . We set  $\Delta_{\epsilon} = 0.1$  and  $\Delta_{\epsilon} = 0.5$  as the gap between sequential levels, respectively. We test gaps from 0.01 to 1, and these two are typical and clear to show and compare the effect of different gaps on utility. Moreover, they are common privacy intervals on experiments to show the influence of budget change to DP methods [7], [17], [18]. Uniform and Gaussian distributions are used to simulate the privacy preference distribution over population, because they are generally common distributions in the areas related to human (e.g., student score for Gaussian distribution, and draw lots for uniform distribution). Mean Square Error (MSE) is used to measure the utility loss of strategies.

In the centralized setting, a trustful collector aggregates users' raw data in a database and publishes the privatized query answers of the database. A user data  $\mathbf{X}_u$  in the local setting (which we used in this paper) can be treated as an independent database containing one tuple. Thus, we can run some utility-optimization methods (originally designed for the centralized setting) on each user data independently to simulate how centralized methods perform in the local setting, providing a comprehensive performance comparison. We add three centralized methods in the experiments, which are Laplace (Lap) [11], NoiseFirst (NF) [6] and Boost [5]. Laplace mechanism is the basic mechanism for differential privacy. NF and Boost improve utility based on Laplace. Moreover, an efficient and locally private strategy for histogram estimation (i.e., SHP [3]) is also used for comparison. Due to the space limitation, we refer readers to the corresponding references for strategies' details.

# 6.2 Experimental Results

In this part, the experimental performances are presented by tables, line charts and column charts. We crosswise compare experimental results of estimation strategies, and further study the impact of different parameters (i.e., level settings and privacy choice distribution) on the optimization.

6.2.1 Performance of PG, NE, Laplace, NF, and Boost Commonly, the error decreases with the privacy level (from the top to the bottom) in uniform distribution. Because for a given dataset, the privacy budget is the only factor which influences the utility in this distribution, and it grows with the level, injecting less perturbation to the raw data. The result (i.e., the wavelike decline of MSE over levels) is shown by the green lines in Figs. 4a, 4c, 5a, and 5c and rows in Table 3 (1-6, 13-18).

For NE, blue lines in Figs. 4 and 5 rise with levels and are totally above green ones except for L1 and L2. That is to say, regardless of the distribution of privacy choices and the level gap, on both experimental datasets, NE cannot lower down

![](images/1e704b3f4c2cee94707bf4fac1902622bb68704efcc1f6256de30d0020a694b0.jpg)  
(a) Uniform  $(\Delta = 0.1)$

![](images/059ad6393a1432705fda433ddc2a6954a4a0fd34e9a764114ac88a0b38f97714.jpg)  
Fig. 5. Baseline methods on citizen dataset.  
(b) Gaussian  $(\Delta = 0.1)$

![](images/22123fcc99f0a22f464ed8794635ac61f683c6582c42e9bbeef706afa8c8e258.jpg)  
(c) Uniform  $(\Delta = 0.5)$

![](images/84266bfe0a57d4897ac93fd19e74a599686875defe80e507b4b0799afb6e8a33.jpg)  
(d) Gaussian  $(\Delta = 0.5)$

TABLE 3 Utility Comparison on PG and Laplace  

<table><tr><td>Level</td><td></td><td>L1</td><td>L2</td><td>L3</td><td>L4</td><td>L5</td><td>L6</td><td>L7</td><td>L8</td><td>L9</td><td>L10</td><td></td></tr><tr><td rowspan="12">Citizen</td><td rowspan="3">Uni-0.1</td><td>PG/Lap</td><td>6.8e-2/0.11</td><td>3.4e-3/1.8e-2</td><td>4.3e-3/4.4e-3</td><td>1.0e-3/3.6e-3</td><td>1.0e-3/3.7e-3</td><td>2.5e-4/6.6e-4</td><td>2.1e-4/2.0e-3</td><td>5.5e-5/5.7e-4</td><td>4.1e-5/1.5e-3</td><td>5.8e-5/4.5e-4</td></tr><tr><td>NF</td><td>9.7e-2</td><td>1.4e-2</td><td>2.8e-3</td><td>2.4e-3</td><td>2.4e-3</td><td>5.9e-4</td><td>2.0e-3</td><td>3.7e-4</td><td>1.2e-3</td><td>3.0e-4</td></tr><tr><td>Boost</td><td>2.4e-2</td><td>0.33</td><td>2.0e-2</td><td>2.5e-2</td><td>2.3e-3</td><td>5.7e-3</td><td>2.5e-3</td><td>1.2e-3</td><td>2.0e-3</td><td>5.8e-4</td></tr><tr><td rowspan="3">Uni-0.5</td><td>PG/Lap</td><td>1.7e-3/2.6e-3</td><td>4.4e-4/6.7e-4</td><td>1.1e-4/2.2e-4</td><td>5.6e-5/1.4e-4</td><td>2.3e-5/6.1e-5</td><td>8.5e-6/4.4e-5</td><td>3.8e-6/3.9e-5</td><td>1.8e-6/8.3e-5</td><td>1.2e-6/2.6e-5</td><td>4.0e-7/3.2e-5</td></tr><tr><td>NF</td><td>2.0e-3</td><td>5.1e-4</td><td>1.9e-4</td><td>9.9e-5</td><td>5.7e-5</td><td>3.7e-5</td><td>2.0e-5</td><td>7.0e-5</td><td>1.7e-5</td><td>2.4e-5</td></tr><tr><td>Boost</td><td>9.8e-3</td><td>4.7e-3</td><td>1.1e-3</td><td>7.3e-4</td><td>2.9e-5</td><td>1.4e-4</td><td>3.4e-4</td><td>1.0e-4</td><td>1.6e-4</td><td>4.4e-5</td></tr><tr><td rowspan="3">Gua-0.1</td><td>PG/Lap</td><td>0.66/0.67</td><td>1.1e-2/2.2e-2</td><td>9.2e-3/1.5e-2</td><td>1.3e-3/5.5e-3</td><td>1.3e-4/1.5e-3</td><td>7.0e-5/1.2e-3</td><td>2.4e-4/9.1e-4</td><td>1.3e-4/1.9e-3</td><td>1.3e-4/1.6e-3</td><td>5.4e-5/4.7e-4</td></tr><tr><td>NF</td><td>0.58</td><td>1.4e-2</td><td>1.1e-2</td><td>3.8e-3</td><td>1.1e-3</td><td>1.1e-3</td><td>7.9e-4</td><td>1.3e-3</td><td>1.1e-3</td><td>2.6e-4</td></tr><tr><td>Boost</td><td>0.23</td><td>0.19</td><td>1.7e-2</td><td>1.5e-2</td><td>2.7e-3</td><td>6.5e-3</td><td>6.2e-3</td><td>2.3e-3</td><td>7.5e-3</td><td>2.6e-2</td></tr><tr><td rowspan="3">Gua-0.5</td><td>PG/Lap</td><td>1.7e-3/5.8e-3</td><td>8.1e-4/9.1e-4</td><td>1.2e-4/4.9e-4</td><td>1.6e-5/5.7e-5</td><td>3.3e-6/1.2e-5</td><td>1.07e-5/1.1e-5</td><td>8.0e-6/1.1e-5</td><td>4.4e-6/2.5e-5</td><td>2.5e-6/4.0e-5</td><td>2.9e-6/1.5e-4</td></tr><tr><td>NF</td><td>4.3e-3</td><td>8.2e-4</td><td>3.1e-4</td><td>3.9e-5</td><td>1.0e-5</td><td>9.7e-6</td><td>9.6e-6</td><td>1.4e-5</td><td>2.2e-5</td><td>1.3e-4</td></tr><tr><td>Boost</td><td>3.2e-3</td><td>6.0e-3</td><td>1.8e-3</td><td>7.9e-4</td><td>3.1e-4</td><td>1.5e-4</td><td>1.1e-4</td><td>2.3e-4</td><td>1.8e-4</td><td>3.3e-4</td></tr><tr><td rowspan="12">Job</td><td rowspan="3">Uni-0.1</td><td>PG/Lap</td><td>0.78/2.8</td><td>0.17/0.54</td><td>4.4e-2/0.16</td><td>3.4e-2/0.15</td><td>2.6e-2/7.9e-2</td><td>1.6e-2/5.2e-2</td><td>4.4e-3/4.4e-2</td><td>4.3e-3/2.2e-2</td><td>4.7e-3/4.6e-2</td><td>3.8e-3/2.0e-2</td></tr><tr><td>NF</td><td>1.8</td><td>0.35</td><td>0.12</td><td>0.12</td><td>4.2e-2</td><td>3.8e-2</td><td>3.1e-2</td><td>1.4e-2</td><td>3.5e-2</td><td>1.3e-2</td></tr><tr><td>Boost</td><td>5.1</td><td>2.8</td><td>2.5</td><td>0.70</td><td>0.77</td><td>0.83</td><td>0.54</td><td>0.56</td><td>0.61</td><td>0.52</td></tr><tr><td rowspan="3">Uni-0.5</td><td>PG/Lap</td><td>5.3e-2/9.1e-2</td><td>7.7e-3/2.0e-2</td><td>4.9e-3/8.2e-3</td><td>2.1e-3/3.0e-3</td><td>1.3e-3/2.1e-3</td><td>6.0e-4/3.2e-3</td><td>3.1e-4/3.6e-3</td><td>3.6e-4/1.6e-3</td><td>3.7e-4/1.9e-3</td><td>1.5e-4/4.4e-4</td></tr><tr><td>NF</td><td>8.0e-2</td><td>1.4e-2</td><td>6.2e-3</td><td>2.6e-3</td><td>1.4e-3</td><td>2.4e-3</td><td>2.7e-3</td><td>1.2e-3</td><td>1.2e-3</td><td>3.7e-4</td></tr><tr><td>Boost</td><td>0.56</td><td>0.50</td><td>0.55</td><td>0.47</td><td>0.44</td><td>0.45</td><td>0.48</td><td>0.46</td><td>0.48</td><td>0.44</td></tr><tr><td rowspan="3">Gua-0.1</td><td>PG/Lap</td><td>6.4/10</td><td>0.31/1.1</td><td>0.16/0.29</td><td>5.5e-2/5.7e-2</td><td>1.2e-2/5.4e-2</td><td>4.9e-3/3.9e-2</td><td>3.8e-3/2.7e-2</td><td>5.0e-3/3.1e-2</td><td>4.3e-3/5.0e-2</td><td>4.3e-3/5.3e-2</td></tr><tr><td>NF</td><td>6.3</td><td>0.80</td><td>0.18</td><td>4.1e-2</td><td>3.8e-2</td><td>2.9e-2</td><td>1.8e-2</td><td>2.9e-2</td><td>3.7e-2</td><td>4.3e-2</td></tr><tr><td>Boost</td><td>48</td><td>11</td><td>1.7</td><td>0.71</td><td>0.84</td><td>0.55</td><td>0.58</td><td>0.56</td><td>1.1</td><td>0.84</td></tr><tr><td rowspan="3">Gua-0.5</td><td>PG/Lap</td><td>0.42/0.25</td><td>4.6e-2/5.6e-2</td><td>8.7e-3/9.2e-3</td><td>1.6e-3/6.1e-3</td><td>7.2e-4/2.3e-3</td><td>3.9e-4/1.4e-3</td><td>9.6e-5/9.6e-4</td><td>1.1e-4/8.1e-4</td><td>1.1e-4/4.3e-3</td><td>7.5e-5/4.1e-3</td></tr><tr><td>NF</td><td>0.12</td><td>4.0e-2</td><td>8.1e-3</td><td>3.7e-3</td><td>1.8e-3</td><td>1.2e-3</td><td>6.9e-4</td><td>6.7e-4</td><td>2.9e-3</td><td>3.3e-3</td></tr><tr><td>Boost</td><td>2.9</td><td>0.46</td><td>0.53</td><td>0.46</td><td>0.45</td><td>0.51</td><td>0.48</td><td>0.48</td><td>0.50</td><td>0.44</td></tr></table>

the error as it is supposed to. Conversely, it sharply increases the error and the increment is enlarged progressively with levels. The reason behind this abnormal phenomenon is that when the budget becomes larger, it is more likely to be split into several small parts resulting in large loss of available versions at higher levels. Besides, since the number of extra versions from the random budget partition is uncertain, the utility improvement at L1 and L2 cannot be stably maintained (i.e., Figs. 4b and 5b), though there are no data loss at these levels due to their impartible budgets. The yellow line shows the experimental results of ANE. Because of NE's bad performance, the result of combining AC with NE is still worse than PG. Nevertheless, the efficiency of AC on error reduction is validated since the  $\ell_2$ -error of ANE is dramatically lower than that of NE (the gap between the yellow lines and blue lines in Figs. 4 and 5).

For Laplace, NF and Boost, in Table 3, we can see that their performances are not so good as PG. It may because that they are designed for the statistic of database in the centralized settings, which is usually an aggregated result and large enough for noise injection; but for a single user tuple, their injected noise is too much and covers necessary

details for histogram estimation. Compared to Laplace, NF plays a relatively effective role for improving utility, and Boost improves utility on Citizen dataset but does not do so on Job dataset. The reason is that Boost would increase sensitivity of histogram to meet consistency, leading more added noise, and the size of Job dataset is inadequate to preserve enough data utility under this scale of noise.

In summary, NE has little improvement on data utility at two top levels, and the overall loss it brings in far exceeds its benefits. Compared to PG, Laplace, NF and Boost have no effect on utility improvement in the local setting.

# 6.2.2 Performances of AC, DRPP, and RCF

In this part, under multiple experimental settings, we contrastively analyze the effectiveness of AC, DRPP and RCF on each level through histograms.

Utility versus Datasets. The utility loss of Citizen is always lower than that of Job on each level (Figs. 6 and 7). This difference has nothing to do with the strategies. It is only because that Citizen has more instances and less feature values.

Utility versus Levels. In Figs. 6 and 7, we see that magenta columns are lower than orange columns and higher than

![](images/58c5d14fdd1b1ab88a5e388a9051f71ed98c995cad8d8a30f727199662ac8e77.jpg)  
(a) Level 1

![](images/554c63f6d99708fbcf45880c493b2ff9e054c0e53deadb641edcc75bd35b9a79.jpg)  
(b) Level 2

![](images/5e8720ff372758f5eae2d7eabe135c3f65d9704b7a1ffd634215ee15a2e83c81.jpg)  
(c) Level 3

![](images/eccf9ded1e475091106d4cc584b2a6153f423b5601b56f6135a1f9ac005a5053.jpg)  
(d) Level 4

![](images/17480f0a5ff730074a9d29bcb97279d59d9af6eda3a5bc6a6404c3bae44ce486.jpg)  
(e) Level 5

![](images/0cf9e3be7f9b43e0c20fcbc4ce639357b56f4b9489575f2d1d6e318123c3fad1.jpg)  
(f) Level 6

![](images/ac6c90a1d35df2eed3bd746496aa41cabd1c14556ce3c78777ba3209d627bbbf.jpg)  
(g) Level 7

![](images/1a6761dee81c60ae0f87aa3ae45d599e3f21c0a4b8d7b88718631f5b899131c1.jpg)  
(h) Level 8

![](images/d50ca6dd3e1a09ec8f65558abd0317eb7f440b7776d73056cdaa81e12f3b4d4a.jpg)  
(i) Level 9

![](images/62f7f086a4a7b908f0db6d5b16b5bc67bc38e01a3dfb7549a81e284323589cf5.jpg)  
(j) Level 10

![](images/e323a30c58f6fe1f2a6efd49c7dc5b2b6c66a2480b0b757b47d124e1cfed7418.jpg)  
Fig. 6. DRPP & AC on job dataset  $(\Delta = 0.1$ , Level 1-10).

![](images/ecaae302c41300942eb39d6a51ae1f5705ca8813a6de6f8fdd00bd52c0af446d.jpg)  
(b) Level 2

![](images/463f22b4d0336843ba7e1671447352fbbedb2436fca217c7d489bf1d77a6ebf5.jpg)  
(c) Level 3

![](images/d0085f613382598a5b9a9c69ec4fe9b85fd8ecad3c6c6eba97b85d9f22685400.jpg)  
(d) Level 4

![](images/6dfc6ff5ed903c5a9c44d3649c95147a07f30560b6e9c8e32a61b14d7cf65c67.jpg)  
(e) Level 5

![](images/fa5ede20e5700d2e2aa9aa4ac5c273f9ee2f97f533aad83fafd258a67dbf32c1.jpg)  
(a) Level 1  
(f) Level 6  
Fig. 7. DRPP & AC on citizen dataset ( $\Delta = 0.1$ , Level 1-10).

![](images/2795761e2861a390258beee9d6c9e1a4910bd7ef3553161fd3f15418eee07b9c.jpg)  
(g) Level 7

![](images/bdaab20c72d2c41bf9f4a708e91357c6c33e91fb07015f3db3219c1f6ae1a264.jpg)  
(h) Level 8

![](images/b185dcf7bd107d77f33503785c571b1c718e377548695c6aeb8638ec56a3f154.jpg)  
(i) Level 9

![](images/1c7549f7821a936702a6c0d31c6491aeb8a61d477849c8d1c8487abb9de9e7b4.jpg)  
(j) Level 10

black ones on all levels; that is, SHP plays a role in utility improvement compared to PG, but its effect is not as good as RCF. Blue columns and red columns are shorter than yellow ones on all levels except L1 and L10. It shows that AC and DRPP both play positive roles in the utility improvement. According to the optimization rules of AC, no extra estimated results can be used for optimization on L1, leading to the invalidation of AC. As the level decreases, more results of different levels are joined in the estimation, improving effect of AC on utility enhancement. Thus, the blue and yellow columns are of the same height in Figs. 6a and 7a, and the ratio of the blue column to the yellow column generally declines with the level. This also explains why the performance of SHP is better than AC on the top levels, but is surpassed on the bottom ones. Different from AC, DRPP is well-performed in Figs. 6a and 7a, since all users are able to participate in the estimation at L1. With the decreasing level, less versions which can be exploited for data derivation weaken the efficiency of DRPP. It leads to two experimental results. One is that the ratio of the red column to the yellow column increases with the decreased level and the heights of columns are equal in Figs. 6j and 7j (no extra data is available on L10), the other is

magenta columns are higher than red ones on the top levels and lower than that on the bottom ones. The above experimental results practically confirm our previous theoretical analyses for AC and DRPP, making a reliable basis for integrating these strategies.

It is precisely because of the opposite tendency of AC and DRPP, the integration RCF can preserve favourable performances at L1 and L10 (Figs. 6a, 7a, 6j and 7j). By the results shown in Figs. 6 and 7 that the black column is always the lowest one, our conclusion is practically confirmed that RCF not only overcomes the weaknesses of DRPP and AC, but also embraces their advantages on the utility optimization. Moreover, the best performance of RCF appears on L8 (Figs. 6h and 7h). Even if the extra derived data provided by DPRR is not that much on this level, relatively more budget ensures a relatively considerable utility improvement, and meanwhile, AC performs well on L8, due to the sufficient extra estimated results from other levels. Therefore, the utility peak is located on L8.

Utility versus Distribution. As a result of the opposite trends of AC and DRPP, there would be a crossing point after which AC becomes better. The crossing point appears on L5

![](images/a36ff5a45354bf08af9aa08d536ec35882c5a745534a6d4ea9ff1c97170b8d7b.jpg)  
(a)  $\epsilon = 0.5$

![](images/10808809eb390cbabda909b29ded94a88d3497dbb3435be3850a82f7d7abf8d0.jpg)  
(b)  $\epsilon = 1.0$

![](images/5801e22b9559bd14cb02174f511ffa23ce81fac04542047404deca42a1ab171b.jpg)  
(c)  $\epsilon = 1.5$

![](images/d4af1f6d2f261316cfa445661d90b7ceef243a24ebe58e7d675597c5b29fa361.jpg)  
(d)  $\epsilon = 2.0$

![](images/a7e308ee6fc4c95522878d29436e041f37d68d485d98af6586d0a53f916e0ab3.jpg)  
(e)  $\epsilon = 2.5$

![](images/7b948c0fd497946ba74bd77fc1f968cc9a92fef565f127fa5bd5c9e72ce5ace0.jpg)  
Fig. 8. Performances comparison on citizen dataset (Uniform  $\Delta = 0.1$  versus  $\Delta = 0.5$ ).  
(a)  $\epsilon = 0.5$

![](images/8e686acaac6c487d7c6b091a3fc3ef47c79bb26d0c6de5448c6b1f0dc4ecc47a.jpg)  
(b)  $\epsilon = 1.0$  
Fig. 9. Performances comparison on citizen dataset (Gaussian  $\Delta = 0.1$  versus  $\Delta = 0.5$ ).

![](images/424b834e521699c2332692343b8826b6c4c10c9c064daebd06002fb8ee262f8a.jpg)  
(c)  $\epsilon = 1.5$

![](images/5484f596bde9107e665c7ce87ca5f0e2478eababb7bfd28185e3c49ee60ec71b.jpg)  
(d)  $\epsilon = 2.0$

![](images/cd13c157252411e05089111718e9b431d35341ceeabd20711b6c6f215e2e823f.jpg)  
(e)  $\epsilon = 2.5$

TABLE4 Utility Bounds  

<table><tr><td rowspan="2">Dataset.pdf</td><td colspan="4">Job</td><td colspan="4">Citizen</td></tr><tr><td>Uni-0.1</td><td>Uni-0.5</td><td>Gua-0.1</td><td>Gua-0.5</td><td>Uni-0.1</td><td>Uni-0.5</td><td>Gua-0.1</td><td>Gua-0.5</td></tr><tr><td>PG</td><td>[1.0e-2,0.78]</td><td>[6.0e-4,0.05]</td><td>[1.0e-2,6]</td><td>[4.0e-4,0.4]</td><td>[1.0e-4,7.0e-2]</td><td>[5e-6,1.0e-3]</td><td>[6.0e-4,0.7]</td><td>[6.0e-6,1.0e-3]</td></tr><tr><td>RCF</td><td>[9.0e-4,7.0e-2]</td><td>[2.0e-4,2.0e-3]</td><td>[4.0e-3,6.0e-2]</td><td>[7.0e-5,6.0e-3]</td><td>[2.0e-5,4.0e-3]</td><td>[4.0e-7,1.0e-4]</td><td>[5.0e-5,3.0e-3]</td><td>[2.0e-5, 2.0e-6]</td></tr></table>

(Figs. 6e and 7e) in Gaussian distributions and on L6-L7 (Figs. 6f and 7g) in uniform distributions. Privacy choices are more concentrated on middle levels (e.g., L5-L6) in Gaussian distributions, providing more samples for estimations on those levels. Hence, compared to uniform distribution, the performances of AC on middles are better in Gaussian. However, on the same levels, because the total quantity of data used by DRPP for estimations are similar (both are half of the total sample), DRPP barely has performance difference in these two distributions. Based on the above two reasons and their opposite trends, the crossing points appear earlier in Gaussian than in uniform distributions.

Utility versus Level Gap. We evaluate how the level gap affects the utility by fixing the budget range (i.e., [0.5, 2.5]). There are 10 levels for  $\Delta_{\epsilon} = 0.5$  and 20 levels for  $\Delta_{\epsilon} = 0.1$ .

We see that RCF always performs the best regardless of the level gap. AC performs similar with these two gaps in uniform distribution on the shown levels (Figs. 8b, 8c, 8d, and 8e). This is caused by two reasons. On a desired level, PG performs better on  $\Delta_{\epsilon} = 0.5$  in uniform distribution, since data is more concentrated with less levels. However, AC has more accurate assistance (i.e., estimated results from top levels) when  $\Delta_{\epsilon} = 0.1$ . These two advantages cancel each other out, leading to the experimental results. In Gaussian distribution, the data volume decreases from the middle level to both ends. AC performs better when  $\Delta_{\epsilon} = 0.5$  (Figs. 9a, 9b, and 9d). This result reflects that, for AC, the characteristic of Gaussian distribution provides more support to the advantage of PG on  $\Delta_{\epsilon} = 0.5$ , than to that of the extra assistance on  $\Delta_{\epsilon} = 0.1$ . Moreover, from the ratio of the blue columns of  $\Delta_{\epsilon} = 0.5$  and  $\Delta_{\epsilon} = 0.1$  in Fig. 9,

we can see that the advantage of the extra assistance on  $\Delta_{\epsilon} = 0.1$  gradually works as the level decreases. For DRPP, the lower error is appears with the gap  $\Delta_{\epsilon} = 0.5$  on bottom levels (Figs. 8d, 8e, 9d and 9e), but on top and middle levels, there are no significant difference between these two gaps. As we know, more data are applied to each level when  $\Delta_{\epsilon} = 0.5$ , thus would observably increase the quantity of data which can be recycled for derivation in DRPP on bottom levels. Yet the role of this quantity change is negligible on the error reduction when the available data is sufficient (i.e., on the top and middle levels). In that case, the performance difference of DRPP is inconspicuous on non-bottom levels, and is obvious on bottom levels.

The Utility Improvement. According to the  $\ell_2$ -error range in Table 4, we find that RCF enhances the accuracy by two orders of magnitude compared to the original estimations (PG). This impressive improvement would benefit many private data analyses with quantified errors, such as mean and medium.

# 7 RELATED WORK

Local Differential Privacy. Differential Privacy [12] is a mathematically rigorous concept for privacy protection in the centralized setting, where a trusted collector is responsible for aggregating the raw data and releasing statistics. Based on DP, many methods have been proposed to improve utility for histogram, such as a hierarchical partition method [5], a two-phase decomposition method [6] and a new definition Blowfish privacy [7]. Combined these methods, Kotsogiannis et al. [8] propose an approach, named Pythia, to selects an

optimal DP algorithm for a dataset, according to the feature of dataset (e.g., sample size). Hay et al. [19] give a evaluation framework, called DPBench, to compare DP algorithms with standardized evaluations.

These methods provide many novel thoughts for histogram utility improvement with DP. However, the centralized setting that a trusted collector who collects raw user data does not always exist in reality, and the privacy requirement could be various among users. Therefore, different from these works, we study the utility improvement with DP in the local setting and give a consideration of personalized privacy.

Local differential privacy achieves DP on the user side. The first relevant study dates back to randomized response (RR) proposed by Warner [14]. Based on RR, Duchi et al. [2] design a LDP mechanism for multinomial estimation (i.e., histogram) and prove its optimality on utility in minimax framework. Since this mechanism is a simple and utility-optimal, we adopt it as the basic model in our framework (i.e., PG), on which AC, DRPP and RCF are designed. Moreover, Bassily et al. [3] propose a LDP protocol for succinct histogram estimation (i.e., SHP) and prove its asymptotical optimality. SHP is an utility optimization method for PG, but it has complex computation and is hard to be applied on other estimations. Compared to SHP, our methods perform better and they can be extended to other estimations with quantifies  $\ell_2$ -error.

In practical aspect, Erlingsson et al. [4] propose a framework RAPPOR to collect users' Chrome settings. By exploiting RAPPOR, [20] gives a method for privately mining associated rules. Nguyen et al. [17] build several machine learning models with LDP. Qin et al. [21] design two-phase sampling methods based on RAPPOR and SHP to estimate heavy hitter over set-valued data. These practical works focus on LDP mechanism design for specific problem, and ignore the utility. Different from them, the methods proposed in this paper for utility improvement are more general and have relatively favourable expandability (since AC works on quantified  $\ell_2$ -errors to combine existed results, and DRPP are used to increase sample size).

Personalized Privacy Models. Personalized privacy is evolved from multi-level privacy approaches which are categorized into partition methods [18] and randomization methods [9], [10], [22]. Gedik et al. [23] design a personalized scheme with  $k$ -anonymity to share user's location in location-based service. Yuan et al. [24] achieve multilevel privacy protection in social network on the assumption of attackers' background knowledge. Jorgensen et al. [25] define personalized differential privacy model on the centralized setting and propose a sampling procedure to publish privatized statistics. These proposed methods are based on DP in the centralized setting, relying on the collector to achieve users' personalized privacy. We think only if the privacy control is back to user, the personalization of privacy is essentially meaningful. Thus we apply personalized privacy in the local setting.

Currently, there are only a few work related to personalized privacy with LDP. The method proposed in [26] practices personalized privacy with SHP [3] in spatial data aggregation. Wang et al. [27] design a LDP-based strategy on Bloom Filter to estimate histogram with personalized privacy. These works combine all personalized privatized data and only output one estimated result. Other than them, our work outputs estimated results of multiple personalized

privacy levels, so that results can be differentially provided to analysts according to their credentials.

# 8 CONCLUSION

In this paper, we study the problem of utility optimization for personalized private histogram estimation. We propose a priori strategy DRPP and a posterior strategy AC to optimize the utility at each privacy level respectively. We theoretically analyze their effectiveness and limitations. Based on these analyses, we further utilize the complementarity of DRPP and AC, and integrate these two strategies. We prove that the integration (RCF) successfully avoids the limitation of each of them and combines their advantages on utility improvement. Moreover, we validate our proposals by the comprehensive experiments with real-world datasets.

As a future work direction, we are interested in extending the current static personalized privacy framework to a dynamic scenario where users' data are changed over time.

# ACKNOWLEDGMENTS

This work was supported by the National Natural Science Foundation of China (No. 61572456), the Anhui Province Guidance Funds for Quantum Communication and Quantum Computers, and the Natural Science Foundation of Jiangsu Province of China (No. BK20151241).

# REFERENCES

[1] S. P. Kasiviswanathan, H. K. Lee, K. Nissim, S. Raskhodnikova, and A. Smith, "What can we learn privately?" SIAM J. Comput., vol. 40, no. 3, pp. 793-826, 2011.  
[2] J. C. Duchi, M. I. Jordan, and M. J. Wainwright, "Local privacy, data processing inequalities, and statistical minimax rates," arXiv:1302.3203, 2013.  
[3] R. Bassily and A. Smith, "Local, private, efficient protocols for succinct histograms," in Proc. 47th Annu. ACM Symp. Theory Comput., 2015, pp. 127-135.  
[4] U. Erlingsson, V. Pihur, and A. Korolova, “Rappor: Randomized aggregatable privacy-preserving ordinal response,” in Proc. ACM SIGSAC Conf. Comput. Commun. Security, 2014, pp. 1054–1067.  
[5] M. Hay, V. Rastogi, G. Miklau, and D. Suciu, "Boosting the accuracy of differentially private histograms through consistency," Proc. VLDB Endowment, vol. 3, no. 1-2, pp. 1021-1032, 2010.  
[6] J. Xu, Z. Zhang, X. Xiao, Y. Yang, G. Yu, and M. Winslett, "Differentially private histogram publication," VLDB J., vol. 22, no. 6, pp. 797-822, 2013.  
[7] X. He, A. Machanavajjhala, and B. Ding, "Blowfish privacy: Tuning privacy-utility trade-offs using policies," in Proc. ACM SIGMOD Int. Conf. Manage. Data, 2014, pp. 1447-1458.  
[8] I. Kotsogiannis, A. Machanavajjhala, M. Hay, and G. Miklau, "Pythia: Data dependent differentially private algorithm selection," in Proc. ACM Int. Conf. Manage. Data, 2017, pp. 1323-1337.  
[9] Y. Li, M. Chen, Q. Li, and W. Zhang, "Enabling multilevel trust in privacy preserving data mining," IEEE Trans. Knowl. Data Eng., vol. 24, no. 9, pp. 1598-1612, Sep. 2012.  
[10] X. Xiao, Y. Tao, and M. Chen, "Optimal random perturbation at multiple privacy levels," Proc. VLDB Endowment, vol. 2, no. 1, pp. 814-825, 2009.  
[11] F. D. McSherry, "Privacy integrated queries: An extensible platform for privacy-preserving data analysis," in Proc. ACM SIGMOD Int. Conf. Manage. Data, 2009, pp. 19-30.  
[12] C. Dwork, "Differential privacy: A survey of results," in Proc. Int. Conf. Theory Appl. Models Comput., 2008, pp. 1-19.  
[13] C. Dwork, F. McSherry, K. Nissim, and A. Smith, "Calibrating noise to sensitivity in private data analysis," in Proc. Theory Cryptography Conf., 2006, pp. 265-284.  
[14] S. L. Warner, "Randomized response: A survey technique for eliminating evasive answer bias," J. Amer. Statistical Assoc., vol. 60, no. 309, pp. 63-69, 1965.

[15] S. Moro, P. Cortez, and P. Rita, "A data-driven approach to predict the success of bank telemarketing," Decision Support Syst., vol. 62, pp. 22-31, 2014.  
[16] S. Ruggles, K. Genadek, R. Goeken, J. Grover, and M. Sobek, "Integrated public use microdata series: Version 6.0 [dataset]," Decision Support Syst., 2015. [Online]. Available: http://doi.org/10.18128/D010.V6.0  
[17] T. T. Nguyen, X. Xiao, Y. Yang, S. C. Hui, H. Shin, and J. Shin, "Collecting and analyzing data from smart device users with local differential privacy," arXiv:1606.05053, 2016.  
[18] X. Xiao and Y. Tao, "M-invariance: Towards privacy preserving re-publication of dynamic datasets," in Proc. ACM SIGMOD Int. Conf. Manage. Data, 2007, pp. 689-700.  
[19] M. Hay, A. Machanavajjhala, G. Miklau, Y. Chen, and D. Zhang, "Principled evaluation of differentially private algorithms using dpbench," in Proc. ACM Int. Conf. Manage. Data, 2016, pp. 139-154.  
[20] G. Fanti, V. Pihur, and U. Erlingsson, "Building a rappor with the unknown: Privacy-preserving learning of associations and data dictionaries," Proc. Privacy Enhancing Technol., vol. 2016, no. 3, pp. 41-61, 2016.  
[21] Z. Qin, Y. Yang, T. Yu, I. Khalil, X. Xiao, and K. Ren, "Heavy hitter estimation over set-valued data with local differential privacy," in Proc. ACM SIGSAC Conf. Comput. Commun. Security, 2016, pp. 192-203.  
[22] F. McSherry and K. Talwar, "Mechanism design via differential privacy," in Proc. 48th Annu. IEEE Symp. Foundations Comput. Sci., 2007, pp. 94-103.  
[23] B. Gedik and L. Liu, "Location privacy in mobile systems: A personalized anonymization model," in Proc. IEEE 25th Int. Conf. Distrib. Comput. Syst., 2005, pp. 620-629.  
[24] M. Yuan, L. Chen, and P. S. Yu, "Personalized privacy protection in social networks," Proc. VLDB Endowment, vol. 4, no. 2, pp. 141-150, 2010.  
[25] Z. Jorgensen, T. Yu, and G. Cormode, "Conservative or liberal? personalized differential privacy," in Proc. IEEE 31st Int. Conf. Data Eng., 2015, pp. 1023-1034.  
[26] R. Chen, H. Li, A. Qin, S. P. Kasiviswanathan, and H. Jin, "Private spatial data aggregation in the local setting," in Proc. IEEE 32nd Int. Conf. Data Eng., 2016, pp. 289-300.  
[27] S. Wang, L. Huang, M. Tian, W. Yang, H. Xu, and H. Guo, "Personalized privacy-preserving data aggregation for histogram estimation," in Proc. IEEE Global Commun. Conf., 2015, pp. 1-6.

Yiwen Nie is currently working toward the PhD degree at the University of Science and Technology of China. Her recent research interests include private statistic analysis and spatial-temporal data mining.  
Wei Yang is an associate professor with the University of Science and Technology of China. His research interests include quantum data processing and data mining.  
Liusheng Huang is a professor with the University of Science and Technology of China. His research interests include Internet of Things, cloud computing, and data privacy. He is a member of the IEEE.  
Xike Xie is a professor with the University of Science and Technology of China. His research interests include data indexing and storage, spatial database, and uncertain database.  
Zhenhua Zhao is currently working toward the graduate degree at the University of Science and Technology of China. His research focuses on deep learning and big data processing.  
Shaowei Wang is currently working toward the PhD degree at the University of Science and Technology of China. His research interests include data privacy and machine learning.  
For more information on this or any other computing topic, please visit our Digital Library at www.computer.org/publications/dlib.