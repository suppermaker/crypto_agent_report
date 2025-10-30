# Probabilistic Matrix Factorization with Personalized Differential Privacy

Shun Zhang, Laixiang Liu, Zhili Chen*, Hong Zhong

School of Computer Science and Technology, Anhui University, Hefei 230601, China

October 22, 2018

# Abstract

Probabilistic matrix factorization (PMF) plays a crucial role in recommendation systems. It requires a large amount of user data (such as user shopping records and movie ratings) to predict personal preferences, and thereby provides users high-quality recommendation services, which expose the risk of leakage of user privacy. Differential privacy, as a provable privacy protection framework, has been applied widely to recommendation systems. It is common that different individuals have different levels of privacy requirements on items. However, traditional differential privacy can only provide a uniform level of privacy protection for all users.

In this paper, we mainly propose a probabilistic matrix factorization recommendation scheme with personalized differential privacy (PDP-PMF). It aims to meet users' privacy requirements specified at the item-level instead of giving the same level of privacy guarantees for all. We then develop a modified sampling mechanism (with bounded differential privacy) for achieving PDP. We also perform a theoretical analysis of the PDP-PMF scheme and demonstrate the privacy of the PDP-PMF scheme. In addition, we implement the probabilistic matrix factorization schemes both with traditional and with personalized differential privacy (DP-PMF, PDP-PMF) and compare them through a series of experiments. The results show that the PDP-PMF scheme performs well on protecting the privacy of each user and its recommendation quality is much better than the DP-PMF scheme.

Key words: Personalized differential privacy; Recommendation system; Probabilistic matrix factorization.

# 1 Introduction

In the last decade, with the rapid development of web-based applications, information has grown explosively. It is impossible for people to extract relevant data by exploring all web content. In order to provide personalized recommendation services, recommendation systems [15] are used widely and promoted rapidly. For building recommendation systems, probabilistic matrix factorization (PMF) is a prevailing method [23] that performs well on large and sparse datasets. This model regards the user preference matrix as a product of two lower-rank user and item matrices and adopts a probabilistic linear setting with Gaussian observation noise. Training such a model amounts to finding the best low-rank approximation to the observed target matrix under a given loss function. During the whole recommendation process, a large amount of user information has to be utilized to train the recommendation algorithm. Such information may include users' privacy (such as shopping records and rating records), and there is a probability of information leakage. Therefore, such a recommendation system is a double-edged sword. It may promote the rapid development of the internet economy and there is a risk of leaking sensitive information.

Differential privacy (DP) [8] is a provable and strict privacy protection framework. Usually, it keeps private information confidential by perturbing the output of the algorithm with noise. So far, the DP method has been widely applied to recommendation algorithms [2, 11]. It is worth noting that the objective perturbation method proposed in [7] is utilized in [13] to achieve (traditional) differential privacy for matrix factorization recommendations. We find that this traditional DP method is also fit for the PMF scheme. Our main idea, for the probabilistic matrix factorization scheme with traditional differential privacy (DP-PMF), is firstly to obtain the user profile matrix through the PMF algorithm without privacy protection and keep it confidential. Then the user profile matrix is input as a constant into the objective (perturbation) function (different from [13]), and the resulting perturbed item profile matrix satisfies  $\epsilon$ -differential privacy ( $\epsilon$ -DP). Finally, the item profile matrix is released. This makes it impossible for an attacker to guess specific user's private rating data based on the recommendation results. Thereby the user's private information is protected.

However, the traditional differential privacy is aimed at providing the same level of privacy protection for all users. This "one size fits all" approach ignores the reality that: users' expectations on privacy protection are not uniform for various items in general [5, 14]. Indeed, users would like to choose freely different levels of privacy protection for their ratings and other data. Unfortunately, the traditional differential privacy method can only provide the highest level (the smallest  $\epsilon$ ) privacy protection for all users in this case, so as to meet the privacy requirements of all users [14]. This generates excessive noise and thus impairs seriously the accuracy of the recommendation results. Afterwards it is impossible to provide users with high-quality recommendation services. To address this problem, person-

alized differential privacy (PDP) was introduced into recommendation systems in [18, 26] where a PDP protection framework was proposed to protect user-based collaborative filtering recommendation algorithms. Further, due to the sparsity of the user-item rating matrix, user-based collaborative filtering algorithms therein may fail to find similar users [19, 24]. Thus in this case the accuracy of recommendation is probably poor. It has been noted that the PMF model can overcome the above problem and get a better accuracy [23].

In this paper, we introduce the concept of personalized differential privacy (PDP) to the task of PMF. The proposed probabilistic matrix factorization recommendation scheme with personalized differential privacy (PDP-PMF) achieves item-level privacy protection. It meets users' requirements for different levels of privacy protection on various items, while achieving a good recommendation quality. The main contributions are as follows:

(1) We consider the scenario that every user may have potentially different privacy requirements for all items and the recommender is trustworthy. The goal here is to ensure that the recommendation scheme designed satisfies personalized differentially private requirements  $\epsilon_{ij}$ . We present a PDP-PMF scheme using a so-called bounded sample mechanism, which guarantees users' privacy requirements and achieves item-level privacy protection as desired.  
(2) We conduct a theoretical analysis of PDP-PMF as well as DP-PMF. Based on the definition of personalized differential privacy that was first presented in [14], we prove that the PDP-PMF scheme meets personalized differential privacy and guarantees the privacy of the whole model.  
(3) We carry out multiple sets of experiments on three real datasets for comparisons of the PDP-PMF scheme with DP-PMF. The experimental results show that PDP-PMF protects the data privacy of each user well and the recommendation quality is much better than that of DP-PMF.

The remainder of this paper is organized as follows. In Section 2, we briefly recall the related work. Section 3 introduces probabilistic matrix factorization technique, (personalized) differential privacy and our setting for the schemes to design. We provide the detailed design of our traditional differentially private recommendation scheme in Section 4. In Section 5, the crucial part of the work will be done, we present the personalized differentially private recommendation scheme. Section 6 demonstrates and analyzes the performance of both traditional and personalized differentially private schemes with experiments on three public datasets. Finally, we conclude this paper in Section 7.

# 2 Related work

Traditional Privacy-preserving Recommendations. In recommendation systems, the traditional ways to protect user privacy data usually include cryptography and obfuscation based approaches. The cryptography based approach is suitable for the protection of recommendation systems composed of mutually distrustful multipartite, and it normally results in significantly high computational costs [3, 6], especially when the amount of historical data is large. On the other hand, the obfuscation based method can improve the computation efficiency effectively, but it can not resist the attack of background knowledge and may weaken the utility of data [4, 21].

Differentially Private Recommendations. Differential privacy proposed by Dwork becomes a hot privacy framework recently, and many papers [8, 22, 25, 27] have been published on differential privacy. Some literatures aimed to utilize differential privacy to protect recommendations, and demonstrated that the differentially private recommendation can solve perfectly some traditional privacy-preserving problems. In particular, McSherry et al. [11] first applied differential privacy to collaborative filtering recommendation algorithms. They perturbed in calculating the average score of the movie, the user's average score, and the process of constructing the covariance matrix. Then these perturbed matrices were published and used in recommendation algorithms. Friedman et al. [2] introduced the differential privacy concept to the matrix factorization recommendation algorithm. They mainly studied four different perturbation schemes in the matrix factorization process: Input Perturbation, Stochastic Gradient Perturbation, Output Perturbation and ALS with Output Perturbation. In contrast, the method of perturbation in matrix factorization proposed by Friedman et al. [2] is similar to the method from McSherry et al. They all use the Laplace noise to perform perturbation, and the results of the perturbation are clamped. However, for such perturbation schemes, the sensitivity of the parameters controlling the amount of noise is too large and has a great influence on the recommendation results. Zhu et al. [28] applied differential privacy to a neighborhood-based collaborative filtering algorithm. They added Laplace noise when calculating project or user similarity and used differential privacy for protection during neighbor selection. Hua et al. [13] proposed the objective function perturbation method. They perturbed the objective function in the process of matrix factorization so that the perturbed item profile matrix satisfies the differential privacy. Then the user profile matrix was published and used for user rating prediction.

Personalized Differentially Private Recommendations. As for the differentially private recommendations mentioned above, users are usually provided with the same level of privacy protection that does not care about users' personal privacy needs. For this, Li et al. [18] and Yang et al. [26] adopted personalized differential privacy in recommendation systems. They studied user-based collaborative filtering recommendation algorithms. Indeed,

the algorithm is improved in [18] to make recommended results more accurate. However, user-based collaborative filtering methods cannot handle the user-item rating matrix with high sparsity, which reduces the accuracy of recommendation. Instead, we adopt the PMF method.

This work is based on perturbation of the objective function proposed by Hua et al. [13], and applies the personalized differentially private sample mechanism proposed by Jorgensen et al. [14]. We make use of the popular probabilistic matrix factorization model to design a personalized differential privacy recommendation scheme PDP-PMF. We mention that the sample mechanism proposed by Jorgensen et al. [14] cannot be directly applied here and some adjustments are made later on. Therefore, in our scheme, users can choose privacy protection levels for different projects accordingly, while the amount of noise is reduced to enhance the accuracy of the recommendation results.

# 3 Preliminaries

In this section, we introduce some notations and initial definitions, and review probabilistic matrix factorization technique, (personalized) differential privacy and the setting upon which our work is based.

# 3.1 Probabilistic matrix factorization

In our setting, there are  $M$  movies in the item set  $\mathcal{I}$  and  $N$  users in the user set  $\mathcal{U}$ . Any user's rating for the movies is an integer in the range  $[1, K]$ , where  $(K$  is a constant and called the upper limit of the score. We denote by  $R = [r_{ij}]_{N\times M}$  the  $N\times M$  preference matrix where the element  $r_{ij}$  represents the user  $\tau_{i}$ 's rating on the movie  $\ell_j$ . In general,  $R$  is a sparse matrix, which means that most users only rate a few movies relatively. The purpose of a recommendation system is to predict the blank ratings in the user-item matrix  $R$  and then provide recommendation services for users.

As a probabilistic extension of the SVD model, probabilistic matrix factorization [23] is a state-of-the-art technique to solve the above problem. In the PMF model, the matrix  $R$  would be given by the product of an  $N \times d$  user coefficient matrix  $U^T$  and a  $d \times M$  item profile matrix  $V$ , where  $U = [u_i]_{i \in [N]}$  and  $V = [v_j]_{j \in [M]}$ . These  $d$ -dimensional column vectors,  $u_i$  and  $v_j$ , represent user-specific and item-specific latent profile vectors, respectively. Then the rating  $r_{ij}$  is approximated by the product  $u_i^T v_j$ . In general, the dimension  $d$  is between 20 and 100.

Following literally [23, Section 2], we add some Gaussian observation noise by defining a conditional distribution over the observed rating and placing zero-mean spherical Gaussian

prriors on all user and item profile vectors. The so-called maximization of the log-posterior over item and user profiles therein is equivalent to the minimization of the sum-of-squared-errors objective function with quadratic regularization terms as follows,

$$
\min _ {U, V} E (U, V) = \frac {1}{2} \sum_ {i = 1} ^ {N} \sum_ {j = 1} ^ {M} I _ {i j} (r _ {i j} - u _ {i} ^ {T} v _ {j}) ^ {2} + \frac {\lambda_ {u}}{2} \sum_ {i = 1} ^ {N} \| u _ {i} \| _ {2} ^ {2} + \frac {\lambda_ {v}}{2} \sum_ {j = i} ^ {M} \| v _ {j} \| _ {2} ^ {2}, \qquad (1)
$$

where  $\lambda_u > 0$  and  $\lambda_v > 0$  are regularization parameters, and  $I_{ij}$  is an indicator function that is  $I_{ij} = 1$  when user  $\tau_i$  rated item  $\ell_j$  and otherwise  $I_{ij} = 0$ . For each vector, we denote by  $\| \cdot \|_2$  its Euclidean norm. As is mentioned in [7, 13], it is reasonable to suppose that each column vector  $u_i$  in  $U$  satisfies  $\| u_i \|_2 \leq 1$ .

We use the stochastic gradient descent (SGD) method [20] to solve (1). The profile matrices  $U$  and  $V$  are iteratively learned by the following rules:

$$
u _ {i} (k) = u _ {i} (k - 1) - \gamma \cdot \nabla_ {u _ {i}} E (U (k - 1), V (k - 1)), \tag {2}
$$

$$
v _ {j} (k) = v _ {j} (k - 1) - \gamma \cdot \nabla_ {v _ {j}} E (U (k - 1), V (k - 1)), \tag {3}
$$

where  $\gamma > 0$  is a learning rate parameter,  $k$  is the number of iterations, and

$$
\nabla_ {u _ {i}} E (U, V) = - \sum_ {j = 1} ^ {M} I _ {i j} \left(r _ {i j} - u _ {i} ^ {T} v _ {j}\right) v _ {j} + \lambda_ {u} u _ {i}, \tag {4}
$$

$$
\nabla_ {v _ {j}} E (U, V) = - \sum_ {i = 1} ^ {N} I _ {i j} \left(r _ {i j} - u _ {i} ^ {T} v _ {j}\right) u _ {i} + \lambda_ {v} v _ {j}. \tag {5}
$$

The initial  $U(0)$  and  $V(0)$  consist of uniformly random norm 1 rows.

# 3.2 Differential privacy

Differential privacy [8-10] is a new privacy framework based on data distortion. By adding controllable noise to the statistical results of the data, DP guarantees that calculation results are not sensitive to any particular record in datasets. In particular, adding, deleting or modifying any record in the dataset would not have significant influence on the results of statistical calculation based on the dataset. Thus, as long as any adversary does not know the sensitive record in the dataset, the protection of the sensitive one can remain.

For applying DP, a crucial choice is the condition under which the datasets,  $D$  and  $D'$ , are considered to be neighboring. In our scheme, the user rating datasets,  $D$  and  $D'$  are neighboring if  $D$  can be obtained from  $D'$  by adding or removing one element. Note

that such a definition is usually adopted in Unbounded  $DP$  [17]. In this paper, however, we mainly denote datasets by matrices with setting all unselected (and blank) ratings to zero. This yields that two neighboring datasets differ only at one record, in which place one (nonzero) rating is selected in a dataset (matrix) and unselected (zero) in the neighboring dataset (matrix). Due to such matrix representations, bounded  $DP$  is applied herein and any replacement between nonzero ratings is not allowed.

Definition 1 (Differential Privacy [8]). A randomized algorithm  $\mathcal{A}$  satisfies  $\epsilon$ -differential privacy, where  $\epsilon \geq 0$ , if and only if for any two neighboring datasets  $D$  and  $D'$ , and for any subset  $O$  of possible outcomes in  $\mathrm{Range}(\mathcal{A})$ ,

$$
\Pr [ \mathcal {A} (D) \in O ] \leq \mathrm {e} ^ {\epsilon} \cdot \Pr [ \mathcal {A} (D ^ {\prime}) \in O ]. \tag {6}
$$

# 3.3 Personalized differential privacy

In this section, we focus on the concept of Personalized Differential Privacy (PDP). In Section 5 we present a new sample mechanism that satisfies the definition.

While in traditional DP the privacy guarantee is controlled by a uniform, global privacy parameter (see Definition 1), PDP deploys a privacy specification, in which each user-item pair in  $\mathcal{U} \times \mathcal{I}$  independently specifies the privacy requirement for their rating data. Formally,

Definition 2 (Privacy Specification [14]). A privacy specification is a mapping  $\mathcal{P}:\mathcal{U}\times \mathcal{I}\to$ $\mathbb{R}_+^{N\times M}$  from user-item pairs to personal privacy preferences, where a smaller value represents a stronger privacy preference. The notation  $\epsilon_{ij}$  indicates the level of privacy specification of the user  $\tau_{i}$  on the item  $\ell_j$ .

In this paper, we use a matrix to describe a specific instance of a privacy specification, e.g.  $\mathcal{P} \coloneqq [\epsilon_{ij}]_{N \times M}$ , where  $\epsilon_{ij} \in \mathbb{R}^+$ . We assume that each user  $\tau_i \in \mathcal{U}$  has an independent level of privacy demand  $\epsilon_{ij}$  for each item  $\ell_j$ , and that the default level of a relatively weak privacy requirement is fixed as  $\epsilon_{\mathrm{def}} = 1.0$ . Indeed we are mainly intended to achieve  $\epsilon_{ij}$ -DP for each valid rating  $r_{ij}$  while the  $\epsilon_{ij}$  for those user-item pairs without valid ratings are meaningless. We are now ready to formalize our personalized privacy definition.

Definition 3 (Personalized Differential Privacy [14]). In the context of a privacy specification  $\mathcal{P}$  and a universe of user-item pairs  $\mathcal{U} \times \mathcal{I}$ , an arbitrary random algorithm  $\mathcal{A}: \mathcal{D} \to \operatorname{Range}(\mathcal{A})$  satisfies  $\mathcal{P}$ -personalized differential privacy ( $\mathcal{P}$ -PDP), if for any two neighboring datasets  $D, D' \subseteq \mathcal{D}$  and all possible output sets  $O \subseteq \operatorname{Range}(\mathcal{A})$ ,

$$
\Pr [ \mathcal {A} (D) \in O ] \leq \mathrm {e} ^ {\epsilon_ {i j}} \cdot \Pr [ \mathcal {A} \left(D ^ {\prime}\right) \in O ], \tag {7}
$$

where  $\epsilon_{ij}$  denotes the level of privacy requirement of user  $\tau_{i}$  for item  $\ell_j$ , also referred to as privacy specification.

# 3.4 Setting

In this paper, we consider a recommendation system associated with two kinds of actors, users and the recommender. The recommender is assumed to be reliable, which means that the recommender does not abuse the user's rating data to gain profit. Different users may have different privacy requirement for various items, which means that users want to protect the rating data by individual privacy specification according to one's own will. As usual, each value of user's ratings is an integer between 1 and  $K$ , and even the value of  $K$  is 5 or 10.

We are intended to design a personalized differentially private PMF scheme to meet each user's personalized privacy requirement and ensure the accuracy of the recommendation. Moreover, we publish only the perturbed item profile matrix  $V$  but not the user profile matrix  $U$  that must be kept confidential. Otherwise, attackers can predict the user  $\tau_{i}$ 's preferences for all items locally by the user profile vector  $u_{i}$  and the published matrix  $V$ .

# 4 DP-PMF scheme

In this section, we design a differentially private recommendation scheme with a uniform privacy level  $\epsilon$ . This scheme then can serve as the basis of our scheme with personalized differential privacy in the next section.

In order to achieve these privacy goals, we apply the objective-perturbation method proposed in [13] to the probabilistic matrix factorization technique, and perturb randomly the objective function instead of the output of the algorithm, to preserve the privacy of users. In our scenario, the perturbation of the objective (1) is as follows:

$$
\min  _ {V} \widetilde {E} (V) = \frac {1}{2} \sum_ {i = 1} ^ {N} \sum_ {j = 1} ^ {M} I _ {i j} \left(r _ {i j} - u _ {i} ^ {T} v _ {j}\right) ^ {2} + \frac {\lambda_ {u}}{2} \sum_ {i = 1} ^ {N} \| u _ {i} \| _ {2} ^ {2} + \frac {\lambda_ {v}}{2} \sum_ {j = 1} ^ {M} \| v _ {j} \| _ {2} ^ {2} + \sum_ {j = 1} ^ {M} \eta_ {j} ^ {T} v _ {j}, \tag {8}
$$

with  $Q = [\eta_j]_{j\in [M]}$  denoting the  $d\times M$  noise matrix for the objective perturbation.

The detailed steps for the differentially private probabilistic matrix factorization scheme are as follows:

Step 1: The recommender runs the original recommendation algorithm to solve the objective function (1) for obtaining the user profile matrix  $U$  and store  $U$  in private.

Step 2: The user profile matrix is regarded as a constant of the perturbation objective function (8) to achieve the item profile matrix  $\overline{V}$ .

In our scenario, the minimal valid rating  $r_{\mathrm{min}}$  is usually a positive integer while those unselected and blank ratings are initially set to zero.

Theorem 4. Suppose the noise vector  $\eta_j \in Q$  in (8) is generated randomly and satisfies the probability density function  $P(\eta_j) \propto e^{-\frac{\epsilon\|\eta_j\|_2}{\Delta}}$  with  $\Delta = r_{\max}$ . Then, the item profile matrix  $V$  derived from solving the objective function (8) satisfies  $\epsilon$ -differential privacy.

The proof can be finished in the same manner as in the proof of Theorem 1 in [13].

Proof. Without loss of generality, we assume that  $D = [r_{ij}]_{N \times M}$  and  $D' = [r_{ij}']_{N \times M}$  are two arbitrary neighboring datasets with only one score data different  $r_{11} \neq r_{11}'$ . Let  $Q = [\eta_j]_{j \in [M]}$  and  $Q' = [\eta_j']_{j \in [M]}$  be the noise matrices trained by (8) using datasets  $D$  and  $D'$ , respectively. Let  $\overline{V} = [\bar{v}_j]_{j \in [M]}$  is the item profile matrix obtained by minimizing (8).

We have,  $\nabla_{v_j}\tilde{E} (D,\bar{v}_j) = \nabla_{v_j}\tilde{E} (D',\bar{v}_j) = 0$  for any  $j\in [M]$ . Then

$$
\eta_ {j} - \sum_ {i = 1} ^ {N} I _ {i j} \left(r _ {i j} - u _ {i} ^ {T} \bar {v} _ {j}\right) u _ {i} = \eta_ {j} ^ {\prime} - \sum_ {i = 1} ^ {N} I _ {i j} \left(r _ {i j} ^ {\prime} - u _ {i} ^ {T} \bar {v} _ {j}\right) u _ {i}. \tag {9}
$$

If  $j \neq 1$ , we have  $r_{ij} = r_{ij}'$  and drive from (9) that

$$
\eta_ {j} = \eta_ {j} ^ {\prime}.
$$

Hence,  $\forall j\neq 1$ $\| \eta_j\| _2 = \| \eta_j^{\prime}\| _2$

If  $j = 1$  and  $I_{11} = 0$ , we have by (9) that

$$
\eta_ {j} = \eta_ {j} ^ {\prime}.
$$

Thus,  $\| \eta_j\| _2 = \| \eta_j'\| _2$  when  $j = 1$  and  $I_{ij} = 0$ .

If  $j = 1$  and  $\tilde{I}_{11} = 1$ , we obtain that

$$
\eta_ {j} - u _ {1} (r _ {1 1} - u _ {1} ^ {T} \bar {v} _ {1}) = \eta_ {j} ^ {\prime} - u _ {1} (r _ {1 1} ^ {\prime} - u _ {1} ^ {T} \bar {v} _ {1}),
$$

$$
\eta_ {j} - \eta_ {j} ^ {\prime} = u _ {1} (r _ {1 1} - r _ {1 1} ^ {\prime}).
$$

Thanks to  $\| u_1\| _2\leq 1$  and  $|r_{11} - r_{11}^{\prime}|\leq \Delta$ , we obtain that  $\| \eta_j - \eta_j^\prime \| _2\leq \Delta$ . Therefore,

$$
\begin{array}{l} \frac {\Pr [ V = \bar {v} _ {j} | D ]}{\Pr [ V = \bar {v} _ {j} | D ^ {\prime} ]} = \frac {\prod_ {j \in [ M ]} P (\eta_ {j})}{\prod_ {j \in [ M ]} P (\eta_ {j} ^ {\prime})} \\ = e ^ {\frac {- \epsilon \sum_ {j = 1} ^ {M} \| \eta_ {j} \| _ {2} + \epsilon \sum_ {j = 1} ^ {M} \| \eta_ {j} ^ {\prime} \| _ {2}}{\Delta}} \\ = e ^ {\frac {- \epsilon (\| \eta_ {1} \| _ {2} - \| \eta_ {1} ^ {\prime} \| _ {2})}{\Delta}} \\ \leq e ^ {\epsilon}. \tag {10} \\ \end{array}
$$

The above inequality is derived from the triangle inequality.

In the general case, two arbitrary neighboring datasets differing at the record  $r_{pq}$  instead of  $r_{11}$ . Just a few trivial replacements are enough to prove the assertion as required.

# 5 PDP-PMF scheme

This section is to propose a probabilistic matrix factorization recommendation scheme with personalized differential privacy. With traditional differential privacy, DP-PMF provides only a uniform level of privacy protection for all users. Our PDP-PMF scheme further improves upon the DP-PMF scheme to satisfy different users' privacy requirements and protect user privacy at the item level.

To accomplish our PDP-PMF scheme, we modify the sample mechanism in [14] to get a sample mechanism with bounded differential privacy. The system carries out all processes on matrices including collection of raw dataset, random sampling, iterations, adding noises and the final release. In contrast to previous literatures, we adopt the concept of bounded DP instead of unbounded DP. While in recent years a few papers [18, 26] on PDP have appeared mainly for user-based collaborative filtering, we introduce PDP into PMF for preserving item-based privacy.

The new sample mechanism consists of two independent steps basically as follows:

Step 1: Sample randomly the original rating data independently with some probability, set the unselected rating data to zero, and output the sampling rating matrix.

Step 2: Apply the traditional (bounded)  $t$ -DP mechanism to protecting users' rating data (output above) privacy.

Definition 5 (Sample Mechanism with Bounded DP). Given a recommendation mechanism  $F$ , a dataset  $D$  and a privacy specification  $\mathcal{P}$ . Let  $RSM(D, \mathcal{P}, t)$  represent the procedure that samples independently each rating  $r_{ij}$  in  $D$  with probability  $\pi(r_{ij}, t)$  defined as

$$
\pi \left(r _ {i j}, t\right) = \left\{ \begin{array}{c l} \frac {e ^ {\epsilon_ {i j}} - 1}{e ^ {t} - 1} & \text {i f} t > \epsilon_ {i j}, \\ 1 & \text {o t h e r w i s e}, \end{array} \right. \tag {11}
$$

where  $\min (\epsilon_{ij})\leq t\leq \max (\epsilon_{ij})$  is a configurable threshold. The Sample mechanism is defined as

$$
S _ {F} (D, \mathcal {P}, t) = D P _ {F} ^ {t} (R S M (D, \mathcal {P}, t)), \tag {12}
$$

where  $DP_F^t$  is an arbitrary recommendation model  $F$  satisfying  $t$ -differential privacy.

The procedure  $DP_F^t$  is essentially treated as a black box that operates on a sampled dataset and produces (perturbed) item profile matrix  $V$ . It could be a procedure satisfying differential privacy by applying a Laplace mechanism, an exponential mechanism, or even a composition of several differentially private mechanisms. For our scheme, we make use of DP-PMF model including objective perturbation. From [14, 18], the threshold parameter  $t$  provides a possible means of balancing various types of error and is usually chosen as:  $t = \max(\epsilon_{ij})$  or  $t = \frac{1}{|\mathcal{R}'|} \sum_{(i,j) \in \mathcal{R}'} \epsilon_{ij}$ , where  $\mathcal{R}'$  represents the training set of user-item pairs with available ratings. We will explore the best threshold parameter by experiments in Sect. 6.

Our personalized differentially private recommendation scheme consists of three stages  $(S_{1}, S_{2}, S_{3})$ , as shown in Figure 1.

![](images/8e9bcdab1a738362d6cc00046464a5e044b1b6c9be5df6885622c2d040b97c83.jpg)  
Figure 1: PDP-PMF recommendation scheme

(1)  $S_{1}$ : Random sampling of raw data. We randomly sample the original dataset  $D$  with a certain probability which is greatly dependent on each user-item based privacy demand  $\epsilon_{ij}$  for each rating record  $r_{ij}$ 's sampling. This stage outputs the dataset matrix  $D_{s}$ , see Algorithm 1, where  $RSM(D,\mathcal{P},t)$  indicates the randomized sampling algorithm.  
(2)  $S_{2}$ : (Traditional) differentially private probabilistic matrix factorization. Inspired by [13], we firstly run the PMF model (1) on dataset  $D_{s}$  output by stage  $S_{1}$  to get the user profile matrix  $U$  and store it secretly. Secondly, we operate the PMF model (8) with traditional  $t$ -DP to get the perturbed item profile matrix  $\overline{V}$ . Detailed steps are described in Algorithm 2 for  $DP_{F}^{t}(D_{s})$ , where  $I_{ij}$  is an indicator function on  $D_{s}$  instead of  $D$ .  
(3)  $S_{3}$ : Recommendation. The system predicts users' ratings for items according to user profile matrix  $U$  and item profile matrix  $\overline{V}$  output by stage  $S_{2}$  and provides recommendation

Algorithm 1  $RSM(D, \mathcal{P}, t)$  
Input: user set  $\mathcal{U}$  item set  $\mathcal{I}$  raw dataset (matrix)  $D$  privacy specification  $\mathcal{P}$ , sampling threshold  $t$   
Output: sampled matrix  $D_{s}$   
1: Set  $D_{s} \gets D$   
2: for each  $i$  from 1 to  $N$  do  
3: for each  $j$  from 1 to  $M$  do  
4: if  $D[i,j] \neq 0$  then  
5: Sample each rating pattern with probability  $\pi(D[i,j], t) = \begin{cases} \frac{e^{\epsilon ij} - 1}{e^{t} - 1} & \text{if } t > \epsilon_{ij}, \\ 1 & \text{otherwise.} \end{cases}$   
6: if  $\pi(D[i,j], t) \neq 1$  then  
7: if  $(\tau_{i}, \ell_{j})$  is not selected then  
8:  $D_{s}[i,j] \gets 0$   
9: end if  
10: end if  
11: end if  
12: end for  
13: end for  
14: return  $D_{s}$

services.

Theorem 6. The recommendation scheme proposed above satisfies  $\mathcal{P}$ -personalized differential privacy.

Proof. Let  $D = [r_{ij}]_{N \times M}$  and  $D' = [r_{ij}']_{N \times M}$  denote two (neighboring) sets of ratings different only at one record,  $r_{pq} \neq 0$  and  $r_{pq}' = 0$ . This means that the dataset  $D'$  results from removing from  $D$  the rating  $r_{pq}$ . We will establish that for any output  $O \in \mathrm{Range}(S_F(D, \mathcal{P}, t))$ ,

$$
e ^ {- \epsilon_ {p q}} \cdot \Pr \left[ S _ {F} \left(D ^ {\prime}, \mathcal {P}, t\right) \in O \right] \leq \Pr \left[ S _ {F} \left(D, \mathcal {P}, t\right) \in O \right] \leq e ^ {\epsilon_ {p q}} \cdot \Pr \left[ S _ {F} \left(D ^ {\prime}, \mathcal {P}, t\right) \in O \right]. \tag {13}
$$

We first prove the right hand of (13). Note that all possible outputs of  $RSM(D, \mathcal{P}, t)$ , see Algorithm 1, can be divided into two parts. One case is that the score  $r_{pq}$  is selected and the other case unselected. Still, we denote the output set by a matrix  $Z = [r_{ij}^{\prime \prime}]_{N \times M}$ . For convenience, the notation  $Z \preceq D'$  means that for any  $1 \leq i \leq N$  and  $1 \leq j \leq M$ , the

# Algorithm 2  $DP_{F}^{t}(D_{s})$

Input: sampled profile set  $D_{s}$ , number of factors  $d$ , learning rate parameter  $\gamma$ , regularization parameters  $\lambda_{u}$  and  $\lambda_{v}$ , number of gradient descent iterations  $k_{1}$  and  $k_{2}$ , sampling threshold  $t$

Output: user profile matrix  $U$ , item profile matrix  $\overline{V}$

1: Initialize random profile matrices  $U$ ,  $V$  and  $\overline{V}$  
2: for  $\alpha$  from 1 to  $k_{1}$  do  
3: for each  $u_{i}$  and  $v_{j}$  do  
4:  $\nabla_{u_i}E\left(U(\alpha -1),V(\alpha -1)\right)\gets$  
5:  $-\sum_{j=1}^{M} I_{ij}\left(D_s[i,j] - u_i^T(\alpha-1)v_j(\alpha-1)\right)v_j(\alpha-1) + \lambda_u u_i(\alpha-1)$  
6:  $\nabla_{v_j}E(U(\alpha -1),V(\alpha -1))\gets$  
7:  $-\sum_{i=1}^{N} I_{ij}\left(D_s[i,j] - u_i^T(\alpha-1)v_j(\alpha-1)\right)u_i(\alpha-1) + \lambda_v v_j(\alpha-1)$  
8: end for  
9: for each  $u_{i}$  and  $v_{j}$  do  
10:  $u_{i}(\alpha)\gets u_{i}(\alpha -1) - \gamma \cdot \nabla_{u_{i}}E(U(\alpha -1),V(\alpha -1))$  
11:  $v_{j}(\alpha)\gets v_{j}(\alpha -1) - \gamma \cdot \nabla_{v_{j}}E(U(\alpha -1),V(\alpha -1))$  
12: end for  
13: end for  
14: Set  $\overline{V} \gets V$  
15: for  $\beta$  from 1 to  $k_{2}$  do  
16: for  $j$  from 1 to  $M$  do  
17: Sample noise vector  $\eta_{j}$  with probability density function  $P(\eta_j)\propto e^{\frac{-t\|\eta_j\|_2}{\Delta}}$  
18:  $\nabla_{\overline{v}_j}E(U,\overline{V} (\beta -1))\gets -\sum_{i = 1}^N I_{ij}\left(D_s[i,j] - u_i^T\bar{v}_j(\beta -1)\right)u_i + \lambda_v\bar{v}_j(\beta -1) + \eta_j$  
19:  $\bar{v}_j(\beta) \gets \bar{v}_j(\beta - 1) - \gamma \cdot \nabla_{\bar{v}_j} E(U, \overline{V}(\beta - 1))$  
20: end for  
21: end for  
22: return  $U$  and  $\overline{V}$

relation,  $r_{ij}^{\prime \prime} = r_{ij}^{\prime}$  or  $r_{ij}^{\prime \prime} = 0$ , holds. We denote by  $Z_{+r_{pq}}$  the dataset matrix differing from  $Z$  at only one (additional) record  $r_{pq} \neq 0$ . Then we rewrite (13) as follows,

$$
\begin{array}{l} \Pr \left[ S _ {F} (D, \mathcal {P}, t) \in O \right] = \sum_ {Z \preceq D ^ {\prime}} \left(\pi \left(r _ {p q}, t\right) \cdot \Pr \left[ R S M \left(D ^ {\prime}, \mathcal {P}, t\right) = Z \right] \cdot \Pr \left[ D P _ {F} ^ {t} \left(Z _ {+ r _ {p q}}\right) \in O \right]\right) \\ + \sum_ {Z \preceq D ^ {\prime}} \left((1 - \pi (r _ {p q}, t)) \cdot \Pr [ R S M (D ^ {\prime}, \mathcal {P}, t) = Z ] \cdot \Pr [ D P _ {F} ^ {t} (Z) \in O ]\right) \\ = \sum_ {Z \prec D ^ {\prime}} \left(\pi \left(r _ {p q}, t\right) \cdot \Pr \left[ R S M \left(D ^ {\prime}, \mathcal {P}, t\right) = Z \right] \cdot \Pr \left[ D P _ {F} ^ {t} \left(Z _ {+ r _ {p q}}\right) \in O \right]\right) \\ + \left(1 - \pi \left(r _ {p q}, t\right)\right) \cdot \Pr \left[ S _ {F} \left(D ^ {\prime}, \mathcal {P}, t\right) \in O \right]. \tag {14} \\ \end{array}
$$

From (12),  $DP_F^t$  satisfies  $t$ -differential privacy. Then we have, further,

$$
\begin{array}{l} \Pr \left[ S _ {F} (D, \mathcal {P}, t) \in O \right] \leq \sum_ {Z \preceq D ^ {\prime}} \left(\pi \left(r _ {p q}, t\right) \cdot \Pr \left[ R S M \left(D ^ {\prime}, \mathcal {P}, t\right) = Z \right] \cdot e ^ {t} \cdot \Pr \left[ D P _ {F} ^ {t} (Z) \in O \right]\right) \\ + \left(1 - \pi \left(r _ {p q}, t\right)\right) \cdot \Pr \left[ S _ {F} \left(D ^ {\prime}, \mathcal {P}, t\right) \in O \right] \\ = e ^ {t} \cdot \pi \left(r _ {p q}, t\right) \cdot \Pr \left[ S _ {F} \left(D ^ {\prime}, \mathcal {P}, t\right) \in O \right] + \left(1 - \pi \left(r _ {p q}, t\right)\right) \cdot \Pr \left[ S _ {F} \left(D ^ {\prime}, \mathcal {P}, t\right) \in O \right] \\ = \left(1 - \pi \left(r _ {p q}, t\right) + e ^ {t} \cdot \pi \left(r _ {p q}, t\right)\right) \cdot \Pr \left[ S _ {F} \left(D ^ {\prime}, \mathcal {P}, t\right) \in O \right]. \tag {15} \\ \end{array}
$$

Now in view of (11) we consider two cases for  $\pi(r_{pq}, t)$  as below.

(a) The case  $t \leq \epsilon_{pq}$ . The rating record  $r_{pq}$  is selected with probability  $\pi(r_{pq}, t) = 1$ . This implies

$$
\begin{array}{l} \Pr \left[ S _ {F} (D, \mathcal {P}, t) \in O \right] \leq \left(1 - \pi \left(r _ {p q}, t\right) + e ^ {t} \cdot \pi \left(r _ {p q}, t\right)\right) \cdot \Pr \left[ S _ {F} \left(D ^ {\prime}, \mathcal {P}, t\right) \in O \right] \\ = e ^ {t} \cdot \Pr \left[ S _ {F} \left(D ^ {\prime}, \mathcal {P}, t\right) \in O \right] \\ \leq e ^ {\epsilon_ {p q}} \cdot \Pr \left[ S _ {F} \left(D ^ {\prime}, \mathcal {P}, t\right) \in O \right]. \\ \end{array}
$$

(b) The case  $t > \epsilon_{pq}$ . The rating record  $r_{pq}$  is selected with probability  $\pi (r_{pq},t) = \frac{e^{\epsilon_{pq}} - 1}{e^t - 1}$ . Then we obtain

$$
1 - \pi (r _ {p q}, t) + e ^ {t} \cdot \pi (r _ {p q}, t) = 1 - \frac {e ^ {\epsilon_ {p q}} - 1}{e ^ {t} - 1} + e ^ {t} \cdot \frac {e ^ {\epsilon_ {p q}} - 1}{e ^ {t} - 1} = e ^ {\epsilon_ {p q}},
$$

as required. This finishes our proof of the right inequality of (13).

The proof of the left inequality of (13) can follow the same line as above with a few modifications. Firstly, using (14) and  $t$ -differential privacy from  $DP_F^t$ , we observe that

$$
\Pr \left[ S _ {F} (D, \mathcal {P}, t) \in O \right] \geq \left(1 - \pi \left(r _ {p q}, t\right) + e ^ {- t} \cdot \pi \left(r _ {p q}, t\right)\right) \cdot \Pr \left[ S _ {F} \left(D ^ {\prime}, \mathcal {P}, t\right) \in O \right]. \tag {16}
$$

Secondly, while the case of  $t \leq \epsilon_{pq}$  is trivial, we mention for the case of  $t > \epsilon_{pq}$  that

$$
\begin{array}{l} 1 - \pi (r _ {p q}, t) + e ^ {- t} \cdot \pi (r _ {p q}, t) = 1 + \frac {e ^ {\epsilon_ {p q}} - 1}{e ^ {t} - 1} \cdot (e ^ {- t} - 1) = 1 - e ^ {- t} \cdot (e ^ {\epsilon_ {p q}} - 1) \\ > 1 - e ^ {- \epsilon_ {p q}} \cdot \left(e ^ {\epsilon_ {p q}} - 1\right) = e ^ {- \epsilon_ {p q}}. \\ \end{array}
$$

Finally, the proof is complete as required.

Remark 7. Theorem 6 is our main theoretic assertion. Indeed, we would like also to consider the general choice of modification (between nonzero ratings) for defining neighboring matrices [12]. That is, two neighboring matrices (sets) of ratings differ only at one (nonzero) record  $(r_{pq} \neq r_{pq}')$ , which allows  $r_{pq}, r_{pq}' \neq 0$ . In this general bounded DP case, Theorem 4 holds still with the sensitivity  $\Delta = r_{\max} - r_{\min}$  instead of  $r_{\max}$ . As for Theorem 6, the recommendation scheme proposed preserves obviously  $\mathcal{P}'$ -personalized differential privacy where  $\mathcal{P}' := [\epsilon_{ij}']_{N \times M}$  and  $\epsilon_{ij}' = 2\epsilon_{ij}$ . It is a pity that we do not achieve  $\epsilon_{ij}' = \epsilon_{ij}$  theoretically.

# 6 Experimental evaluation

In this section, we mainly present an experimental evaluation of our PDP-PMF scheme. In particular, we compare the recommendation quality of PDP-PMF with that of DP-PMF.

# 6.1 Experimental Setup

Experimental comparison. Probabilistic matrix factorization technique has been shown to provide relatively high predictive accuracy [23]. In order to verify the recommendation quality of the proposed PDP-PMF scheme, we carry out a series of experiments to compare it with the DP-PMF scheme. From [16, 19], it is known that the recommended accuracy of PMF is higher than that of user-based collaborative filtering method. For this reason, we do not make comparisons with the differentially private recommendation schemes based on collaborative filtering method from [18, 26].

Selection of Datasets. We evaluate the schemes with three public datasets: MovieLens 100K dataset (ML-100K)<sup>1</sup>, MovieLens 1M dataset (ML-1M)<sup>1</sup> and Netflix dataset<sup>2</sup>. To be

specific, the MovieLens 100K dataset contains 100 thousand ratings of 1,682 movies from 943 users. The MovieLens 1M dataset contains 6,000 users' ratings of 4,000 movies and a total of 1 million records. The third dataset is reduced randomly from the famous Netflix dataset and consists of 1.5 million ratings given by 7,128 users over 16,907 movies. For the above datasets, each rating value is an integer in [1,5].

Evaluation Metrics. We divide the available rating data into the training and testing sets and use tenfold cross validation to train and evaluate the recommendation system. In our experiments, we focus on the prediction accuracy of the recommendations. The root mean square error (RMSE) is defined by  $\mathrm{RMSE} = \sqrt{\sum_{(i,j)\in\mathcal{R}}(\hat{r}_{i,j} - r_{ij})^2 / |\mathcal{R}|}$ , where  $\hat{r}_{ij} = u_i^T\bar{v}_j$  is the predicted user  $\tau_{i}$ 's rating of movie  $\ell_j$ , and  $r_{ij}$  the true rating,  $\mathcal{R}$  represents the testing set of ratings being predicted, and  $|\mathcal{R}|$  denotes the number of test ratings. The cumulative distribution function (CDF) computes the percentage of ratings whose prediction errors, i.e.,  $\{| \hat{r}_{ij} - r_{ij} | : (i,j) \in \mathcal{R} \}$ , are less than or equal to the variable ranging in  $[0, r_{\max}]$ .

Parameter Selection. In the PDP-PMF and DP-PMF schemes, some specific parameters are fixed as follows: learning rate  $\gamma = 50$ , regularization parameters  $\lambda_u = \lambda_v = 0.01$ , The maximum number of iterations  $k_{1} = 50$  and dimension of all the profile matrix  $d = 20$ . In our proposed PDP-PMF scheme, there are two more important parameters, privacy specification  $\mathcal{P}$  and sampling threshold  $t$ .

In fact, some studies in literatures [1, 5] related to psychology have found that users can be divided into different groups based on levels of privacy needs. In the experiment we randomly divided all records for movie ratings into three levels: conservative indicates that the records have high privacy requirements among  $[\epsilon_c, \epsilon_m)$ ; moderate means that the records' privacy concern is at a middle level ranging in  $[\epsilon_m, \epsilon_l)$ ; liberal represents the records with low privacy concern  $\epsilon_l$ . The percentages of the ratings for conservative and moderate security levels are denoted by  $f_c$  and  $f_m$ , respectively. Therefore, the proportion of the low-level privacy requirement level liberal is  $f_l = 1 - f_c - f_m$ .

Based on findings reported in [1] in the context of a user survey regarding privacy attitudes, the default fractions of user-item records in the conservative and moderate groups in our experiment are set to  $f_{c} = 0.54$  and  $f_{m} = 0.37$ , respectively. In addition, the privacy preferences at the conservative and moderate levels are picked uniformly at random from the ranges  $[\epsilon_c,\epsilon_m)$  and  $[\epsilon_m,\epsilon_l)$ , respectively. As usual, we specify the privacy preference of the low-level privacy requirement liberal  $\epsilon_{l} = 1.0$ , the default values of  $\epsilon_{c}$ ,  $\epsilon_{m}$  are  $\epsilon_{c} = 0.1$  and  $\epsilon_{m} = 0.2$ , respectively, and the sampling threshold  $t = \frac{1}{|\mathcal{R}^{\prime}|}\sum_{(i,j)\in \mathcal{R}^{\prime}}\epsilon_{ij}$  (i.e., the average privacy setting). To meet the privacy requirements of all users, the privacy parameter of the DP-PMF scheme is set to the minimum privacy preference, i.e.,  $\epsilon = \epsilon_{c} = 0.1$ , where a smaller value implies greater privacy.

Tables 1-4 list the various parameters used in our experiments. For valuable comparisons,

we mainly consider the ways of changing the privacy specification  $(f_{c}$  or  $\epsilon_{m})$  and the sampling threshold, respectively, as follows.

Table 1: Parameter sets for Fig. 2  

<table><tr><td>Parameter set</td><td>Parameter value</td></tr><tr><td>PDP-PMF</td><td>fm=0.37, fl=1−fc−fm, εc=0.1, εm=0.2, εl=1.0, t=1/|R&#x27;|∑(i,j)∈R&#x27;εij</td></tr><tr><td>DP-PMF</td><td>ε=0.1</td></tr></table>

Table 2: Parameter sets for Fig. 3  

<table><tr><td>Parameter set</td><td colspan="2">Parameter value</td></tr><tr><td>PDP-PMF1</td><td>fc=0.54, fl=0.09</td><td rowspan="3">fm=0.37, εc=0.1, εm=0.2, εl=1.0, t=1/|R&#x27;| ∑(i,j)∈R&#x27; εij</td></tr><tr><td>PDP-PMF2</td><td>fc=0.37, fl=0.26</td></tr><tr><td>PDP-PMF3</td><td>fc=0.20, fl=0.43</td></tr><tr><td>DP-PMF</td><td colspan="2">ε=0.1</td></tr></table>

Table 3: Parameter sets for Fig. 4  

<table><tr><td>Parameter set</td><td colspan="2">Parameter value</td></tr><tr><td>PDP-PMF1</td><td>fc=0.54, fl=0.09</td><td rowspan="3">fm=0.37, εc=0.1, εl=1.0, t=1/|R&#x27;|∑(i,j)∈R&#x27;εij</td></tr><tr><td>PDP-PMF2</td><td>fc=0.37, fl=0.26</td></tr><tr><td>PDP-PMF3</td><td>fc=0.20, fl=0.43</td></tr><tr><td>DP-PMF</td><td colspan="2">ε=0.1</td></tr></table>

# 6.2 Results

Varying the Privacy Specification. We perform this firstly by varying  $f_{c}$  (from 0.1 to 0.6), while keeping the other parameters at their defaults. For each setting of  $f_{c}$  with  $f_{m}$  fixed, the fraction of liberal users is equal to  $1 - f_{c} - f_{m}$ , then decreasing  $f_{c}$  increases the number of liberal users, see Tables 1 and 2. We expect that the PDP-PMF performs even better when the liberal fraction  $f_{l}$  is greater, cf. Figs. 2 and 3.

![](images/75651b7be0eb5d42992fb04b2721c8a6f809d6499860207aba2c068874ea2669.jpg)  
(a) ML-100K

![](images/833b1dddcbfceb9a18b4511199e1f33c97cf4430e436b3450cb9f02a51ebb17f.jpg)  
(b) ML-1M

![](images/7dc68759bc2134af454b373c0838da42c08884855ae2f0f532f52b50e152000b.jpg)  
(c) Netflix  
Figure 2: RMSE of each scheme for prediction task, as  $f_{c}$  is varied.

Table 4: Parameter sets for Fig. 5  

<table><tr><td>Parameter set</td><td colspan="2">Parameter value</td></tr><tr><td>PP-t1</td><td>t=0.6</td><td rowspan="7">fc=0.60, 
fm=0.35, 
fl=0.05, 
εc=0.1, 
εm=0.4, 
εl=1.0</td></tr><tr><td>PP-t2</td><td>t=0.7</td></tr><tr><td>PP-t3</td><td>t=0.8</td></tr><tr><td>PP-t4</td><td>t=1.0</td></tr><tr><td>PET1</td><td>PET1(t) = CDF(1) with t</td></tr><tr><td>PET1h</td><td>PET1h(t) = CDF(1.5) with t</td></tr><tr><td>PET2</td><td>PET2(t) = CDF(2) with t</td></tr></table>

![](images/24c01058fe75bbe0ed2da40637d53afefc47c89b2e2659c001ed21965defe12f.jpg)  
(a) ML-100K

![](images/cca075b8253893c21faf1184503623c6fde767bfc0a640dc49827d53c2d7875e.jpg)  
(b) ML-1M

![](images/6c7ecd9869bc7075fea40ff8086a8baa4d992074aeff087a2a2c76b2e44cd3d6.jpg)  
(c) Netflix  
Figure 3: CDF of prediction errors in each scheme.

![](images/b30fdd1edc14742024330d33ff019da35c7e7ed2d7ff1667e870492b022baa2a.jpg)  
(a) ML-100K

![](images/d4934ffd81b4cc792c35ea14fb4a2c7a86e12312c4c90c1a3a7cbc0fa9f9149e.jpg)  
(b) ML-1M

![](images/2b430ec46930b219824715fc0d923ca6d767293fc994e4f3e6e4676c3bd782bc.jpg)  
(c) Netflix  
Figure 4: RMSE of each scheme for prediction task, as  $\epsilon_{m}$  is varied.

![](images/126655e6243364eb26d7da1d4357bf34483e64f2040f1c0694e68a23ec0d982f.jpg)  
(a) CDF of prediction errors in PDP-PMF

![](images/eb74c3974902ac0e06fb22cce169151afc176eeed06048a6abfefdac3ac0eefa.jpg)  
Figure 5: CDF of prediction errors for ML-100K in PDP-PMF, as  $t$  is varied.  
(b) CDF at three error points, 1.0, 1.5, 2.0

Figure 2 describes RMSEs of two schemes for prediction task with varied  $f_{c}$ . In general, RMSE of PDF-PMF scheme increases approximately linearly with the increasing of fraction of conservative records  $f_{c}$  and is much smaller than that of DP-PMF scheme (staying unchanged). For Figs. 2(b) and 2(c), the RMSEs are always around 1.0.

Figure 3 illustrates CDF of prediction errors for four schemes with different  $f_{c}$ . We observe that higher  $f_{c}$  makes the average privacy preference  $t$  smaller, results in more noises and gives worse prediction. For Figs. 3(b) and 3(c), the curves for the three PDP-PMF schemes extremely overlap each other and their percentages of ratings with prediction errors less than 1 achieve  $70\%$ .

Next, we vary  $\epsilon_{m}$ , which controls the upper (lower) bound on the range of privacy settings generated for the conservative (moderate) user-item records, see Table 3. We expect the error for the PDP-PMF approaches to be smaller with a higher  $\epsilon_{m}$ , cf. Fig. 4.

Figure 4 demonstrates RMSEs of four schemes for prediction task with varied  $\epsilon_{m}$ . Similarly, RMSEs of PDF-PMF schemes decreases approximately linearly with the increasing of moderate privacy setting  $\epsilon_{m}$  and is much smaller than that of DP-PMF scheme (unchanged). For Figs. 4(b) and 4(c), the RMSEs even slightly deceases compared with Fig. 4(a), and they approach some values in trend, respectively, among [0.94, 0.97], and in particular, the RMSEs of PDP-PMF3 are almost flat.

Searching for the best sampling threshold. We vary the sampling threshold  $t$ , which balances various types of error, see Table 4. We would like to find the best sampling threshold and check whether the simply setting  $t = \epsilon_l = 1.0$  offers good results in our setting, cf. Fig. 5.

Figure 5 shows that the sampling threshold has a slight influence on the recommendation quality. Figure 5(b) helps us to find the best choice of sampling threshold  $t \approx 0.70$  for the given setting, and it demonstrates that when  $t > 0.4$  (including the theoretically average privacy preference 0.445), the variations on the percentages of ratings are quite small. In particular, the difference between the percentages of ratings at the approximately maximum point 0.7 and the liberal point 1.0 is around  $2.2\%$  for each of the three curves.

Finally, from the above experiments, we observe that our proposed PDP-PMF scheme outperforms the DP-PMF scheme on the three datasets. Further, due to the larger scale of ratings, the latter two datasets would prevent more noise interference and are much helpful to obtain stable results.

# 7 Conclusions

In this paper, we focus on users' individual privacy preferences for all items and build a personalized differential privacy recommendation scheme, PDP-PMF. The scheme is based on the probabilistic matrix factorization model, uses a modified sample mechanism with bounded DP and meets users' privacy requirements specified at the item level. Naturally, the PDP-PMF scheme would be very suitable for our real life. To the best of our knowledge, we are the first to apply personalized differential privacy to the task of probabilistic matrix factorization.

Moreover, we propose a traditional differential privacy recommendation scheme DP-PMF that provides all users with a uniform level of privacy protection. We confirm in theory that both schemes satisfy (personalized) differential privacy as desired. Through our experiments, the PDP-PMF scheme improves greatly the recommendation quality compared with (traditional) DP-PMF.

# Acknowledgements

S. Zhang is partially supported by the National Natural Science Foundation of China (No. 11301002) and Natural Science Foundation for the Higher Education Institutions of Anhui Province of China (KJ2018A0017). Z. Chen is partially supported by the National Natural Science Foundation of China (No. 61572031). H. Zhong is partially supported by the National Natural Science Foundation of China (No. 61572001).

# References

[1] Alessandro Acquisti and Jens Grossklags. Privacy and rationality in individual decision making. IEEE Security & Privacy. 3, 26-33, 2005.  
[2] Friedman Arik, Shlomo Berkovsky and Mohamed Ali Kaafar. A differential privacy framework for matrix factorization recommender systems. User Modeling and User-Adapted Interaction. 26(5), 425–458, 2016.  
[3] Frederik Armknecht and Thorsten Strufe. An efficient distributed privacy-preserving recommendation system. Ad Hoc NETWORKing Workshop. IEEE. 65-70, 2011.  
[4] Shlomo Berkvosky, Yaniv Eytani, Tsvi Kuflik and Francesco Ricci. Enhancing privacy and preserving accuracy of a distributed collaborative filtering. Conference on Recommender Systems. 9-16, 2007.  
[5] Berendt Bettina, Oliver Günther and Sarah Spiekermann. Privacy in e-commerce: stated preferences vs. actual behavior. Communications of the ACM. 48, 101-106, 2005.  
[6] John Canny. Collaborative filtering with privacy. Security and Privacy, 2002. Proceedings. 2002 IEEE Symposium on. IEEE. 18(1), 45-57, 2002.  
[7] Kamalika Chaudhuri and Claire Monteleoni. Privacy-preserving logistic regression. International Conference on Neural Information Processing Systems. 289–296, 2009.  
[8] Cynthia Dwork. Differential privacy: A survey of results. International Conference on Theory and Applications of Models of Computation. Springer, Berlin, Heidelberg. 1-19, 2008.  
[9] Cynthia Dwork, Frank McSherry, Kobbi Nissim and Adam Smith. Calibrating noise to sensitivity in private data analysis. Theory of Cryptography Conference. Springer, Berlin, Heidelberg. 265-284, 2006.  
[10] Cynthia Dwork and Aaron Roth. The algorithmic foundations of differential privacy. Foundations and Trends in Theoretical Computer Science. 9(3-4), 211-407, 2014.  
[11] McSherry Frank and Ilya Mironov. Differentially private recommender systems: Building privacy into the netflix prize contenders. ACM SIGKDD International Conference on Knowledge Discovery and Data Mining ACM. 627-636, 2009.  
[12] Moritz Hardt, Aaron Roth. Beating randomized response on incoherent matrices. Proceedings of the Forty-fourth Annual ACM Symposium on Theory of Computing, 1255–1268, 2012.  
[13] Jingyu Hua, Chang Xia and Sheng Zhong. Differentially private matrix factorization. *IJCAI.* 1763–1770, 2015.  
[14] Zach Jorgensen, Ting Yu and Graham Cormode. Conservative or liberal? personalized differential privacy. Data Engineering (ICDE), 2015 IEEE 31st International Conference on. IEEE. 1023-1034, 2015.  
[15] Joseph A. Konstan and John Riedl. Recommender systems: from algorithms to user experience. User Modeling and User-Adapted Interaction. 22(1-2), 101-123, 2012.  
[16] Yehuda Koren. Factor in the neighbors: Scalable and accurate collaborative filtering.

ACM Transactions on Knowledge Discovery from Data (TKDD). 4(1), 1, 2010.  
[17] Ninghui Li, Min Lyu, Dong Su and Weining Yang. Differential Privacy: From Theory to Practice. Synthesis Lectures on Information Security Privacy & Trust. 8(4), 1-138, 2016.  
[18] Yongkai Li, Shubo Liu, Jun Wang and Mengjun Liu. A Local-Clustering-Based Personalized Differential Privacy Framework for User-Based Collaborative Filtering. International Conference on Database Systems for Advanced Applications. Springer, Cham. 543-558, 2017.  
[19] Hao Ma, Haixuan Yang, Michael R. Lyu and Irwin King. Sorec: social recommendation using probabilistic matrix factorization. ACM Conference on Information and Knowledge Management. 931-940, 2008.  
[20] Valeria Nikolaenko, Stratis Ioannidis, Udi Weinsberg, et al. Privacy-preserving matrix factorization. Proceedings of the 2013 ACM SIGSAC Conference on Computer & Communications Security, 801-812, 2013.  
[21] Rupa Parameswaran and Douglas M Blough. Privacy Preserving Collaborative Filtering Using Data Obfuscation. IEEE International Conference on Granular Computing. IEEE Computer Society. 380, 2007.  
[22] Kairouz Peter, Sewoong Oh and Pramod Viswanath. The composition theorem for differential privacy. IEEE Transactions on Information Theory 63(6), 4037-4049, 2017.  
[23] Ruslan R. Salakhutdinov and Andriy Mnih. Probabilistic Matrix Factorization. International Conference on Neural Information Processing Systems. 1257-1264, 2008.  
[24] Jun Wang, Arjen P. de Vries and Marcel J.T. Reinders. Unifying user-based and item-based collaborative filtering approaches by similarity fusion. Proc. of, ACM SIGIR Conference on Information Retrieval. 501-508, 2006.  
[25] Xiaokui Xiao, Guozhang Wang and Johannes Gehrke. Differential privacy via wavelet transforms. IEEE Transactions on Knowledge and Data Engineering. 23(8), 1200-1214, 2011.  
[26] Mengmeng Yang, Tianqing Zhu, Yang Xiang and Wanlei Zhou. Personalized Privacy Preserving Collaborative Filtering. International Conference on Green, Pervasive, and Cloud Computing. Springer, Cham. 371-385, 2017.  
[27] Zijian Zhang, Zhan Qin, Liehuang Zhu, Jian Weng and Kui Ren. Cost-friendly differential privacy for smart meters: Exploiting the dual roles of the noise. IEEE Transactions on Smart Grid. 8(2), 619-626, 2017.  
[28] Tianqing Zhu, Yongli Ren, Wanlei Zhou, Jia Rong and Ping Xiong. An effective privacy preserving algorithm for neighborhood-based collaborative filtering. Future Generation Computer Systems. 36, 142-155, 2014.