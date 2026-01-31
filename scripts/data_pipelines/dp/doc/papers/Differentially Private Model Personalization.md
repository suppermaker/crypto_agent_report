# Differentially Private Model Personalization

# Prateek Jain

Google Research

prajain@google.com

# Keith Rush

Google Research

krush@google.com

# Adam Smith

Boston University

ads22@bu.edu

# Shuang Song

Google Research

shuangsong@google.com

# Abhradeep Thakurta

Google Research

athakurta@google.com

# Abstract

We study personalization of supervised learning with user-level differential privacy. Consider a setting with many users, each of whom has a training data set drawn from their own distribution  $P_{i}$ . Assuming some shared structure among the problems  $P_{i}$ , can users collectively learn the shared structure—and solve their tasks better than they could individually—while preserving the privacy of their data? We formulate this question using joint, user-level differential privacy—that is, we control what is leaked about each user's entire data set.

We provide algorithms that exploit popular non-private approaches in this domain like the Almost-No-Inner-Loop (ANIL) method, and give strong user-level privacy guarantees for our general approach. When the problems  $P_{i}$  are linear regression problems with each user's regression vector lying in a common, unknown low-dimensional subspace, we show that our efficient algorithms satisfy nearly optimal estimation error guarantees. We also establish a general, information-theoretic upper bound via an exponential mechanism-based algorithm.

# 1 Introduction

Modern machine learning techniques are amazingly successful but come with a range of risks to the privacy of the personal data on which they are trained. Complex models often encode exact personal information in surprising ways—allowing, in extreme cases, the exact recovery of training data from black box use of the model [7, 8]. The emerging architecture of modern learning systems, in which models are trained collaboratively by networks of mobile devices using extremely rich, personal information exacerbates these risks.

The paradigm of model personalization, a special case of multitask learning, has emerged as one way to address both privacy and scalability issues. The idea is to let users train models on their own data—for example, to recognize friends' and family members' faces in photos, or to suggest text completions that match the user's style—based on information that is common to the many other similar learning problems being solved by other users in the system. Even a fairly limited amount of shared information—a useful feature representation or starting set of parameters for optimization, for example—can dramatically reduce the amount of data each user requires. But that shared information can nevertheless be highly discursive.

In this paper, we formulate a model for reasoning rigorously about the loss to privacy incurred by sharing information for model personalization. In our model, there are  $n$  users, each holding a dataset of  $m$  labeled examples. We assume user  $j$ 's data set  $D_{j}$  is drawn i.i.d. from a distribution  $P_{j}$ ; the user's goal is to learn a prediction rule that generalizes well to unseen examples from  $P_{j}$ . Ideally, the user should succeed much better than they could have on their own. We give new algorithms for this setting, analyze their accuracy on specific data distributions, and test our results empirically.

We ask that our algorithms satisfy user-level, joint differential privacy (DP) [28] (called task-level privacy, in the context of multi-task learning [32]). In this setting, each user provides their data set  $D_{j}$  as input to the algorithm and receives output  $A_{j} = A_{j}(D_{1},\dots,D_{n})$ . We require that for every choice of the other data sets  $D_{-j} = (D_{1},\dots,D_{j - 1},D_{j + 1},\dots,D_{n})$  and for every two data sets  $D_{j}$  and  $D_j^\prime$ , the collective view of the other users  $A_{-j}$  be distributed essentially identically regardless of whether user  $j$  inputs  $D_{j}$  or  $D_j^\prime$ . The standard model of differential privacy doesn't directly fit our setting, since the model ultimately trained by user  $j$  will definitely reveal information about user  $j$ 's data set. That said, the algorithms we design can ultimately be viewed as an appropriate composition of modules that satisfy the usual notion of DP (an approach known as the billboard model). For simplicity, we describe our algorithms in a centralized model in which the data are stored in a single location, and the algorithm  $\mathcal{A}$  is run as a single operation. In most cases, we expect  $\mathcal{A}$  to be run as a distributed protocol, using either general tools such as multiparty computation or lightweight, specialized ones such as differentially private aggregation to simulate the shared platform.

Intuitively, strong privacy requirement at user level, while still demanding that users share some common information is significantly challenging. For one, as each user individually has a small amount of data, it has to share information about its model/data to learn a meaningful representation. Furthermore, in practical personalization settings, there is feedback loop between the common or pooled knowledge of all users and the personalized models for each user. That is, starting with reasonable personalized models for each user, leads to a better pooled information, while good pooled information then helps each user learn better personal model. Now, requirement of strong privacy guarantees forces the pooled information quality to degrade up to some extent, which can then lead to poorer personalized model and form a negative feedback loop.

# 1.1 Contributions

We consider two types of algorithms for DP model personalization: inefficient algorithms (based on the exponential mechanism [35]) that establish information-theoretic upper bounds on achievable error, and efficient ones based on popular iterative approaches to non-private personalization [40, 26, 51, 52]. These latter approaches are popular for their convergence speed and low communication overhead. As is often the case, those same features make them attractive starting points for DP algorithms.

Problem Setting: Consider a set of  $n$  users, and suppose each user  $j \in [n]$  holds a data set of  $m$  records  $D_{j} = \{(\mathbf{x}_{ij},y_{ij})\}_{i\in [m]}$  where  $\mathbf{x}_{ij} \in \mathbb{R}^d$ ,  $y_{ij} \in \mathbb{R}$ . The goal is to learn a personalized model  $f_{j}(\cdot) = f(\cdot ;\theta_{j}): \mathbb{R}^{d} \to \mathbb{R}$  for each user  $j$ , where  $\theta_{j}$  is a vector of parameters describing the model.

We aim to learn a shared, low-dimensional representation for the features that allows users to train good predictors individually. For concreteness, we consider a linear embedding specified by a  $d \times k$  matrix  $\mathbf{U}$ , where  $k \ll d$ . We may think of  $\mathbf{U}$  either as providing a  $k$ -dimensional representation of the feature  $\mathbf{x}_{ij}$  (as  $\mathbf{U}^{\top} \mathbf{x}_{ij}$ ) or, alternatively, as a compact way to specify a  $d$ -dimensional regression vector  $\theta_{j} = \mathbf{U} \mathbf{v}_{j}$  where  $\mathbf{v}_{j}$  is vector of length  $k$ . In both cases, user  $j$ 's final predictor has the form

$$
f _ {j} (\mathbf {x} _ {i j}) = f ^ {\prime} (\langle \mathbf {x} _ {i j}, \boldsymbol {U} \mathbf {v} _ {j} \rangle) = f ^ {\prime} (\langle \boldsymbol {U} ^ {\top} \mathbf {x} _ {i j}, \mathbf {v} _ {j} \rangle)
$$

One may view this as a model as a two-layer neural network, where the first layer is shared across all users and the second layer is trained individually. A useful setting to have in mind is one where  $k \ll m \ll d$  so users do not have enough data to find a good solution on their own, but they do have enough data to find the best vector  $\mathbf{v}_j$  once an embedding  $\mathbf{U}$  has been specified. Without loss of generality, we assume  $\mathbf{U} \in \mathbb{R}^{d \times k}$  to be an orthonormal basis and refer to it as embedding matrix. For brevity, we will define the matrix  $\mathbf{V} = [\mathbf{v}_1| \dots | \mathbf{v}_n] \in \mathcal{C} \subseteq \mathbb{R}^{k \times n}$  with  $\mathbf{v}_j$ s as columns.

Measure of Accuracy: Let  $\mathcal{L}_{\mathrm{Pop}}(U;V) = \mathbb{E}_{(i,j)\sim_{u}[m]\times [n],(\mathbf{x}_{ij},y_{ij})\sim P_j}\left[\ell \left(\langle U^\top \mathbf{x}_{ij},\pmb {v}_j\rangle ;y_{ij}\right)\right]$ , where the loss function takes the form  $\ell :\mathbb{R}\times \mathbb{R}\to \mathbb{R}$ . We will focus on excess population risk defined in (1). The privately learned models are denoted by  $(U^{\mathrm{priv}},V^{\mathrm{priv}})$ . The error measures are defined with respect to any fixed choice of parameters  $(U^{*},V^{*})$ .

$$
\operatorname {R i s k} _ {\mathrm {P o p}} \left(\left(\boldsymbol {U} ^ {\text {p r i v}}, \boldsymbol {V} ^ {\text {p r i v}}\right); \left(\boldsymbol {U} ^ {*}, \boldsymbol {V} ^ {*}\right)\right) = \mathcal {L} _ {\mathrm {P o p}} \left(\boldsymbol {U} ^ {\text {p r i v}}, \boldsymbol {V} ^ {\text {p r i v}}\right) - \mathcal {L} _ {\mathrm {P o p}} \left(\boldsymbol {U} ^ {*}, \boldsymbol {V} ^ {*}\right). \tag {1}
$$

Alternating Minimization Framework: We develop an efficient framework based on alternating minimization [46, 29, 23]: starting from an initial embedding map  $U_{0}$ , the algorithm proceeds in

rounds that alternate between users individually selecting the model  $\pmb{v}_j^{(t)}$  that minimizes the error of the predictor  $f'(\langle \cdot, \pmb{U}^{(t)}\pmb{v}_j^{(t)}\rangle)$ , and then running a DP algorithm, for which user  $j$  provides inputs  $D_j, \pmb{v}_j^{(t)}$ , to privately select a new embedding  $\pmb{U}^{(t+1)}$  that minimizes the error of the predictor  $f'(\langle \cdot, \pmb{U}^{(t+1)}\pmb{v}_j^{(t)}\rangle)$ . In both steps, the optimization to be performed is convex when the loss being optimized is convex. This helps us handle the inherent non-convexity in the problem formulation.

Instantiation and Analysis for Linear Regression with Gaussian Data: For the specific case of linear regression with the squared error loss, we show that our framework can be fully instantiated with an efficient algorithm which converges quickly to an optimal solution. For simplicity, we consider the case where the feature vectors and field noise are normally distributed and independent of each user's "true" model  $\theta_{j}^{*}$ , and furthermore that the  $\theta_{j}^{*}$  vectors admit a common low-dimensional representation  $U^{*} \in \mathbb{R}^{d \times k}$ , so that  $\theta_{j}^{*} = U^{*}v_{j}^{*}$ . We show that careful initialization of  $U_{0}$  followed by alternating minimization converges to a near-optimal embedding as long as  $m = \omega(k^2)$  and  $n = \omega\left(\frac{k^{2.5}d^{1.5}}{\varepsilon}\right)$ . Notice that non-privately, one would require  $n = \omega dk$  users to get any reasonable test error. For standard private linear regression in  $dk$  dimensions, current state-of-the-art results (Theorem 3.2, [3]) have a sample complexity similar to what we achieve.

Theorem 1.1 (Special case of Theorem 4.2). Suppose the output for point  $\mathbf{x}_{ij} \sim \mathcal{N}(0,1)^d$  of user  $j$  is given by  $y_{ij} \sim \langle (\boldsymbol{U}^*)^\top \mathbf{x}_{ij}, \boldsymbol{v}_j^* \rangle + \mathcal{N}(0, \sigma_F^2)$  where  $\boldsymbol{U}^* \in \mathbb{R}^{d \times k}$  is an orthonormal matrix that describes the shared representation, and suppose  $\boldsymbol{v}_j^* \sim \mathcal{N}(0,1)^k$ . Let  $\sigma_F \leq \sqrt{k}$  and  $\varepsilon \leq 1$ . Then, assuming the number of users  $n$  is at least  $(kd)^{1.5} / \varepsilon$ , and the number of points per user  $m$  is at least  $k^2$ , with high probability Algorithm 1 learns an embedding matrix  $\boldsymbol{U}^{\mathrm{priv}}$  such that the average test error of a linear regressor learned over points embedded by  $\boldsymbol{U}^{\mathrm{priv}}$  is at most  $\widetilde{O}\left(\frac{d^3k^5}{\varepsilon^2n^2} + \sigma_F^2 \cdot \frac{k}{m}\right)$ .

Our instantiation of the framework in this case has two major components: The initial embedding  $U_{0}$  is derived from users' data by a single noisy averaging step which roughly approximates the  $d \times d$  projector onto the  $k$ -dimensional column space of  $U^{*}$ . The idea is that given two data points  $(\mathbf{x}_{ij}, y_{ij})$  and  $(\mathbf{x}_{(i+1)j}, y_{(i+1)j})$ , the expected value of the rank-one matrix  $y_{ij}y_{(i+1)j}\mathbf{x}_{ij}\mathbf{x}_{(i+1)j}^{\top}$  is (when rescaled) a projector onto the space spanned by the regression vector  $\theta_{j}$ . Adding these rank-one matrices across many data points and users produces a matrix with high overlap with the desired projector  $U^{*}(U^{*})^{\top}$ . This is similar to the approach taken by [13] to design a non-private algorithm for a related, less general setting.

The DP minimization step, which fixes the  $v_{j}$ 's and seeks a near-minimal  $U$ , can be performed using any DP algorithm for convex minimization [9, 4]. In this particular case, one can view this step as solving a linear regression problem in which  $U$  represents a list of  $dk$  real parameters: once  $x$  and  $v$  are fixed,  $\langle U^{\top}x,v\rangle = x^{\top}Uv$  is a linear function of  $U$ .

For the analysis to be tractable, we restrict our attention to linear regression with independent, normally-distributed features. However, the framework we provide is more general, and can be applied to a wider class of models. Developing mathematical tools to analyse the behavior of noisy alternating minimization algorithms in more general settings remains an important open question.

Additionally, we run simulations on synthetic data to demonstrate the effectiveness of our proposed algorithm. Our algorithm reaches a significantly better privacy-utility tradeoff compared to two baselines: i) each user uses their own data, and ii) all users jointly learn a single model under differential privacy.

Information-theoretic Upper Bounds: In addition to developing efficient algorithms for particular settings, we give upper bounds on the achievable error of user-level DP model personalization via inefficient algorithms. Specifically, we consider the natural approach of using the exponential mechanism [35] to select a common structure that provides low prediction error on average across users. For the specific case of a shared linear embedding (a generalization of the linear regression setting above), when the feature vectors are drawn i.i.d. from  $\mathcal{N}(0,1)^d$ , and when the  $\pmb{v}_j^*$ 's are drawn i.i.d. from  $\mathcal{N}(0,1)^k$ , we provide an upper bound showing that  $n = \omega \left( \frac{k^{1.5} d^{1.5}}{\varepsilon} \right)$  users suffice to learn a good model, assuming  $m$  is sufficiently large for users to train the remaining parameters locally

(Theorem 5.2). In comparison to alternating minimization, the sample complexity is better by a factor of  $k$ .

In summary, we initiate a systematic study of differentially private model personalization in the practically important few-shot (or per-user sparse data) learning regime. We propose using users' data to learn a strong common representation/embedding using differential privacy, that can in turn be used to learn sample efficient models for each user. Using a simple but foundational problem setting, we demonstrate rigorously that this technique can indeed learn accurate common representation as well as personalized models, despite users housing only a small number of data points.

# 1.2 Related Work

Personalization Frameworks: Model personalization is a special case of multitask or few-shot learning [10, 25] where the goal is to leverage shared structure amongst multiple tasks to better learn the individual tasks. There are many different frameworks for multi-task learning, each capturing a different kind of shared structure. In the context of model personalization, where tasks correspond to users, two broad approaches stand out.

"Neighboring models". This approach assumes that while each user learns their own model, all or a fraction of the models are close to each other thus can be learned together [18, 25].

"Common representation". This approach, which we adopt in this paper, assumes a low-dimensional shared subspace where all points can be represented and now each user/task can learn a sample efficient model to solve the individual task [47, 38]. A common instantiation is a DNN architecture in which the weights in the last layer are user-specific but other weights are shared. Algorithmically, this second approach is more complex since it entails simultaneously finding an accurate representation of data and models building upon those representations. But several studies [38, 47] have shown it to be significantly more effective than other approaches like neighboring models.

Recent works on this approach (e.g. [44, 47, 22, 40]) follow a similar training strategy to ours—that is, they alternatively update the shared representation using gradient descent and then finetune individual classifiers [38, 30, 47]. In particular, the Almost-No-Inner-Loop (ANIL) method by [38] is most similar to the alternating optimization method that we adopt (see Algorithm 1). Theoretical understanding of these methods generally lag significantly behind their empirical success. However, several interesting recent results explain the effectiveness of these methods on simple tasks [13, 46]. Most of the papers in this domain focus on the linear regression problem with a shared low-dimensional representation that we study [46, 11, 48]. They show that one can provide much better estimates for the shared representation, and overall prediction error, by pooling information than would be possible for individual users acting alone. These existing analyses do not allow for noise in the iterations. In fact, for the general problem, the noise can lead to suboptimal solutions. Thus, a key contribution of our work is to show that in a widely studied setting, alternating minimization converges even when the minimization of  $U$  is noisy.

Privacy: In our setting, the data set is made up of users' individual data sets  $D_{1}, \ldots, D_{n}$ , where each  $D_{j}$  potentially contains many records (labeled training examples). Users interact via a central algorithm, which we assume for simplicity to be implemented correctly and securely (either by a trusted party or using cryptographic techniques like multiparty computation). This algorithm provides output to each of the users. We aim to control what those outputs leak about the users' input data.

That is, presence/absence of user and its entire data should not affect the outputs significantly. This notion is known as user-level or task-level privacy and has been widely studied in the literature [34, 31], albeit mostly without personalization component. The only works we are aware of that look at personalization (or multitask learning more generally) with user-level guarantees are [19] and [24]. Geyer et al. [19] consider the "neighboring models" approach, which cannot work in the setting we study. Jain et al. [24] consider matrix completion, which can be viewed as a version of our setting in which training examples are limited to indicator vectors (items from a known discrete set).

A few studies attempt to provide only record-level privacy – a significantly weaker notion of privacy where presence/absence of only single record should be undetected by the output of the model. While the notion has been studied extensively for the standard non-personalized models [27, 9], for personalized models the literature is somewhat limited [21, 32]. The work of [32] discusses both task- and record-level privacy, but ultimately provides only algorithms that satisfy the weaker guarantee.

As mentioned above, our goal is to provide strong user-level privacy guarantees so such methods do not apply in our case.

# 1.3 Notation

We denote all matrices with bold upper case letters (e.g.,  $\mathbf{A}$ ), and all vectors with bold lower case letters ( $\mathbf{a}$ ). Unless specified explicitly, all vectors are column vectors. We denote the clipping operation on a vector  $\mathbf{a}$  as  $\operatorname{clip}(\mathbf{a};\zeta) = \mathbf{a} \cdot \min \left\{1, \frac{\zeta}{\|\mathbf{a}\|_2}\right\}$ .

# 2 Background on Privacy

**Billboard model:** In this paper, we operate in the billboard model [20] of differential privacy [15, 14, 36]. Consider  $n$  users, and a computing server. The server runs a differentially private algorithm on sensitive information from the users, and broadcasts the output to all the users. Each user  $j \in [n]$  can then use the broadcasted output in a computation that solely relies on her data. The output of this computation is not made available to other users. A block schematic is shown in Figure 1. One important attribute of the billboard model is that it trivially satisfies joint differential privacy [28].

User-level privacy protection: In this work, we provide user-level privacy protection [16]. I.e., from the output of the algorithm available to an adversary, they will not be able to detect the presence/absence of all the data samples belonging to a single user. Correspondingly, in the definition of differential privacy below (Definition 2.1), a "record" consists of all the data samples belonging to a single user. Furthermore, we adhere to the replacement model of privacy, where the protection is with respect to the replacement of a user with another, instead of the presence/absence of a user.

Definition 2.1 (Differential Privacy [15, 14, 36]). A randomized algorithm  $\mathcal{A}$  is  $(\varepsilon, \delta)$ -differentially private if for any pair of data sets  $D$  and  $D'$  that differ in one record (i.e.,  $|D \triangle D'| = 1$ ), and for all  $S$  in the output range of  $\mathcal{A}$ , we have

$$
\Pr [ \mathcal {A} (D) \in S ] \leq e ^ {\varepsilon} \cdot \Pr [ \mathcal {A} (D ^ {\prime}) \in S ] + \delta ,
$$

where probability is over the randomness of  $\mathcal{A}$ . Similarly, an algorithm  $\mathcal{A}$  is  $(\alpha, \rho)$ -Rényi differentially private (RDP) if  $D_{\alpha}(\mathcal{A}(D)||\mathcal{A}(D')) \leq \rho$ , where  $D_{\alpha}$  is the Rényi divergence of order  $\alpha$ .

# 3 Model Personlization via Private Alternating Minimization

In this section, we first provide a generic/meta algorithm for private model personalization (Algorithm 1 (Algorithm  $\mathcal{A}_{\mathrm{Priv - AltMin}}$ )). The main idea is to alternate between two states for  $T$  iterations, i.e., for  $t\in [T]$ , (i) Estimate the best embedding matrix  $\pmb{U}^{(t)}$  based on the current personalized models  $\left[\pmb {v}_1^{(t)},\dots ,\pmb {v}_n^{(t)}\right]$  while preserving user-level  $(\alpha ,\rho)$ -RDP, and (ii) update the personalized modes based on the updated embedding matrix  $\pmb{U}^{(t)}$ . Finally, output  $\pmb{U}^{\mathrm{priv}}\gets \pmb{U}^{(T + 1)}$ , which will be used by each user  $j\in [n]$  to train her final personalized model  $\pmb{v}_j^{\mathrm{priv}}$ . While Algorithm  $\mathcal{A}_{\mathrm{Priv - AltMin}}$  is a fairly natural method for model personalization, to the best of our knowledge, this is the first work that formally studies the privacy/utility trade-offs under user-level privacy. Prior works [40, 37] have used similar ideas in the non-private meta-learning setting. The estimation of the embedding matrix can be implemented by

![](images/cf7df653bbe4bc9c9357599cd3256ec0d5d143d7a937839e68bdac1578916c0f.jpg)  
Figure 1: User-compute interaction in the billboard model. Shaded boxes represent privileged computation.  $\mathbf{U}$  refer to the common embedding function, and  $\mathbf{v}_j$  refers to the model for user  $j \in [n]$ .

any differentially private convex optimization algorithm (e.g., DP-SGD [42, 4, 1]). As discussed in Section 4, for specific case of linear regression, we can perturb the sufficient statistics to obtain differential privacy guarantee, and then optimize over it. A similar idea was used in [41, 39].

We provide a formal description in Algorithm 1. In Section 4, we instantiate it in the context of personalized linear regression. There, we also provide formal excess population risk guarantees under

Algorithm 1  $\mathcal{A}_{\mathrm{Priv - AltMin}}$ : Differentially Private Alternating Minimization Meta-algorithm

Require: Data sets from each user  $j \in [n]$ :  $D_{j} = \{(\mathbf{x}_{ij} \in \mathbb{R}^{d}, y_{ij} \in \mathbb{R}) : i \in [m]\}$  for  $m \mod 4 = 0$ , rank of the projector:  $k$ , privacy parameters:  $(\alpha, \rho)$ , number of iterations:  $T$ , initial rank- $k$  subspace matrix:  $U^{\mathrm{init}}$ , loss function:  $\ell$ .

1: Initialize  $\pmb{U}^{(1)} \gets \pmb{U}^{\mathrm{init}}$ .  
2: Randomly permute the users  $j \in [n]$  via permutation  $\pi \sim_{\mathrm{unif}} [n]$ . Set  $j \gets \pi(j), \forall j \in [n]$ .  
3: for  $t \in [T]$  do  
4:  $\mathcal{S}_t\gets \left[1 + \lceil \frac{(t - 1)n}{T}\rceil ,\lceil \frac{tn}{T}\rceil \right].$  
5: Each user  $j \in [S_t]$  independently solves  $\pmb{v}_j^{(t)} \gets \arg \min_{\| \pmb{v} \|_2 \leq \mathbb{R}^k} \frac{4}{m} \sum_{i \in [m/4]} \ell \left( \langle (\pmb{U}^{(t)})^\top \pmb{x}_{ij}, \pmb{v} \rangle; y_{ij} \right)$ .  
6: Estimate  $\pmb{U}^{(t + 1)} \gets \arg \min_{\pmb{U} \in \mathcal{K}} \frac{4}{m \cdot |\mathcal{S}_t|} \sum_{i \in [m/4 + 1, m/2], j \in \mathcal{S}_t} \ell(\langle \pmb{U}^\top \pmb{x}_{ij}, \pmb{v}_j^{(t)} \rangle; y_{ij})$  under  $(\alpha, \rho)$ -RDP, where  $\mathcal{K}$  is the set of all rank-  $k$  matrices with orthonormal columns in  $\mathbb{R}^{d \times k}$ .  
7: end for  
8:  $\pmb{U}^{\mathrm{priv}}\gets \pmb{U}^{(T + 1)}$

some data generating assumption. Since Line 6 guarantees  $(\alpha, \rho)$ -RDP, and disjoint sets of users are used in each iteration, we can conclude that the whole algorithm guarantees  $(\alpha, \rho)$ -RDP.

# 4 Instantiating Algorithm  $\mathcal{A}_{\mathrm{Priv - AltMin}}$  with Linear Regression

In this section, we instantiate Algorithm  $\mathcal{A}_{\mathrm{Priv - AltMin}}$  (Algorithm 1) in the context of linear regression. While our privacy guarantees hold for any instantiation of the training data, the utility guarantees hold under the following data generating assumption.

Data generation: We instantiate the problem description in Section 1.1 as follows. There is a fixed model  $\pmb{v}_j^* \in \mathbb{R}^k$  for each user  $j \in [n]$ , and a fixed rank- $k$  matrix with orthonormal columns  $\pmb{U}^* \in \mathbb{R}^{d \times k}$  across all users. Let  $\pmb{V}^* := [\pmb{v}_1^*| \cdots| \pmb{v}_n^*]$ . For each feature vector  $\mathbf{x}_{ij} \in \mathbb{R}^d$ , the response  $y_{ij}$  is given by:

$$
y _ {i j} = \left\langle \left(\boldsymbol {U} ^ {*}\right) ^ {\top} \mathbf {x} _ {i j}, \boldsymbol {v} _ {j} ^ {*} \right\rangle + \boldsymbol {z} _ {i j}, \quad \boldsymbol {z} _ {i j} \sim \mathcal {N} \left(0, \sigma_ {\mathrm {F}} ^ {2}\right). \tag {2}
$$

In Theorem 4.2, we provide the privacy and utility guarantee for an instantiation of Algorithm 1 (Algorithm  $\mathcal{A}_{\mathrm{Priv - AltMin}}$ ) where the loss function is  $\ell \left(\langle \boldsymbol{U}^{\top}\mathbf{x}_{ij},\boldsymbol {v}\rangle ;y_{ij}\right) = \left(y_{ij} - \langle \boldsymbol{U}^{\top}\mathbf{x}_{ij},\boldsymbol {v}\rangle\right)^{2}$ . We will adhere to Assumptions 4.1 for the utility analysis.

Assumption 4.1 (Assumptions for Utility Analysis). Let  $\lambda_i > 0$  be the  $i$ -th eigenvalue of  $\frac{1}{n} \left( V^* (V^*)^\top \right)$ , and let  $\mu := \max_{j \in [n]} \left\| v_j^* \right\|_2 / \sqrt{k \lambda_k}$  be the incoherence parameter. Let Noise-to-signal ratio be  $NSR = \frac{\sigma_F}{\sqrt{\lambda_k}}$ . We assume: (i)  $\forall i \in [m], j \in [n], x_{ij} \sim_{\mathrm{iid}} \mathcal{N}(0,1)^d$ , and corresponding  $y_{ij}$  be generated using (2), (ii)  $m = \widetilde{\Omega}((1 + NSR) \cdot k + k^2)$ , (iii)  $n = \widetilde{\Omega} \left( \frac{\lambda_1}{\lambda_k} \cdot \mu^2 dk + \left( \frac{\lambda_1}{\lambda_k} \right)^2 \frac{d}{k^2} \cdot \left( NSR^2 + \mu^2 k \right)^2 + \frac{\lambda_1}{\lambda_k} \cdot \Delta_{(\varepsilon, \delta)} \cdot \left( NSR^2 + \mu^2 k \right) d^{3/2} \right)$ . Here,  $\widetilde{\Omega}(\cdot)$  hides polylog  $(n, m, k)$ .

Theorem 4.2 (Main Result. Bound on Excess Risk). Let  $\mathbf{V}^{priv} = [v_1^{priv}, \dots, v_n^{priv}]$  with

$$
\boldsymbol{v}_{j}^{priv}\gets \operatorname *{arg  min}_{\boldsymbol {v}\in \mathbb{R}^{k}}\frac{2}{m}\sum_{\substack{\frac{m}{2} <  i\leq m}}\left(y_{ij} - \langle (\boldsymbol{U}^{priv})^{\top}\boldsymbol{x}_{ij},\boldsymbol {v}\rangle\right)^{2}.
$$

Let Assumption 4.1 hold. Then, Algorithm  $\mathcal{A}_{\mathrm{Priv - AltMin}}$  with parameters in Lemma 4.4 and  $\Delta_{(\varepsilon ,\delta)}\coloneqq \frac{\sqrt{16\log(1 / \delta)}}{\varepsilon}$  outputs  $U^{priv}$  such that i) it is  $(\varepsilon ,\delta)$ -differentially private, and ii) it has the following excess population risk w.p. at least  $1 - 1 / n^9$  (over the randomness of data generation and the

# Algorithm 2 Instantiating Line 6 of Algorithm 1 (Algorithm  $\mathcal{A}_{\mathrm{Priv - AltTMin}}$

Require: Set of users at time step  $t \in [T]$ :  $S_t$ . Current models:  $\{ \boldsymbol{v}_j^{(t)} : j \in S_t \}$ , data samples:  $\{ (\mathbf{x}_{ij}, y_{ij}) : j \in S_t, i \in [m] \}$ , privacy parameter:  $\Delta_{(\varepsilon, \delta)}$ , clipping threshold for model:  $\eta$ , clipping threshold for response:  $\zeta$ .

1:  $\mathbf{W}_{ij} = \mathrm{clip}\left(\overline{\mathbf{x}_{ij}\mathbf{v}_j^\top};\eta\right)$  and  $\widetilde{y}_{ij} = \mathrm{clip}(y_{ij};\zeta)$  for all  $i\in [m / 4 + 1,m / 2], j\in S_t$ .  
2:  $\mathbf{W}_{\mathrm{priv}} \gets \sum_{j \in \mathcal{S}_t, i \in [m/4 + 1, m/2]} \mathbf{W}_{ij} \mathbf{W}_{ij}^\top + \mathcal{N}_{\mathrm{sym}} \left(0, m^2 \eta^4 \Delta_{(\varepsilon, \delta)}^2 / 4\right)^{dk \times dk}$ , and

$$
\boldsymbol {b} _ {\text {p r i v}} \leftarrow \sum_ {j \in \mathcal {S} _ {t}, i \in [ m / 4 + 1, m / 2 ]} \widetilde {y} _ {i j} \boldsymbol {W} _ {i j} + \mathcal {N} \left(0, m ^ {2} \zeta^ {2} \eta^ {2} \Delta_ {(\varepsilon , \delta)} ^ {2} / 4\right) ^ {d k}
$$

3:  $\vec{Z}^{(t + 1)}\gets \underset {\boldsymbol {u}\in \mathbb{R}^{dk}}{\arg \min}\frac{4}{m\cdot|\mathcal{S}_t|}\left(\boldsymbol{u}^\top \boldsymbol{W}_{\mathrm{priv}}\boldsymbol {u} - 2\boldsymbol{u}^\top \boldsymbol{b}_{\mathrm{priv}}\right)$  
4: return  $\pmb{U}^{(t + 1)}\gets Q$  part of the QR-decomposition of  $\pmb{Z}^{(t + 1)}$

algorithm):

$$
\begin{array}{l} \operatorname {R i s k} _ {P o p} \left(\left(\boldsymbol {U} ^ {p r i v}, \boldsymbol {V} ^ {p r i v}\right); \left(\boldsymbol {U} ^ {*}, \boldsymbol {V} ^ {*}\right)\right) \leq \\ = O \left(\frac {\Delta_ {(\varepsilon , \delta)} \left(\sigma_ {F} ^ {2} + \mu^ {2} k ^ {2} d \lambda_ {k}\right) \left(\mu^ {4} k ^ {3} d ^ {2}\right)}{n ^ {2}} + \frac {\sigma_ {F} ^ {2} \mu^ {4} k ^ {2} d}{n m}\right) \cdot \operatorname {p o l y l o g} (d, n) + \frac {k}{m} \cdot \sigma_ {F} ^ {2}. \\ \end{array}
$$

See supplementary material for the proof.

Remark 1. Let us understand the bound above for a simple setting where the personal model for each user  $\boldsymbol{v}_j^* \sim \mathcal{N}(0,1)^k$ . Assuming large enough  $n$ , this implies that  $\lambda_k \approx 1$  and  $\mu \approx \widetilde{O}(1)$ . Now even when  $V^*$  is known a priori, to obtain a reasonable estimate of  $U^*$ , we need to solve the following linear regression problem while ensuring DP:  $U^{\mathrm{pri}} = \min_U \sum_{ij} (y_{ij} - \langle \mathbf{x}_{ij}(\boldsymbol{v}_j^*)^\top, \boldsymbol{U} \rangle)^2$ . Note that  $\mathbf{x}_{ij}(\boldsymbol{v}_j^*)^\top$  is isotropic. Now, without differential privacy, the information theoretical optimal estimation error is  $\Theta (\sigma_{\mathrm{F}}^2 \cdot \frac{dk}{nm})$ , where  $dk$  is the size of the linear regression problem and  $mn$  is the number of samples. Now, if we were to solve the above regression problem with DP, the best known algorithm [41] will have an additional error of  $\widetilde{O}\left(\left(\kappa \cdot \frac{dk}{n\varepsilon}\right)^2\right)$ , where  $\kappa = \sigma_{\mathrm{F}} + \max_{ij} \| \mathbf{x}_{ij}(\boldsymbol{v}_j^*)^\top \|_F \cdot \| U^* \|_F = \widetilde{O}(\sigma_{\mathrm{F}} + \sqrt{dk^2})$ . Note that the first two terms in Theorem 4.2 indeed match  $O\left(\left(\kappa \cdot \frac{dk}{n\varepsilon}\right)^2 + \sigma_{\mathrm{F}}^2 \cdot \frac{dk}{nm}\right)$  up to an additional factor of  $k$  and up to polylog  $(d,n)$  factors. Finally, the last error term in the above theorem is due to excess risk in estimating  $v^*$  for a given user with  $m$  samples, and is information theoretically optimal.

Remark 2. Under the assumption in Remark 1 and for  $\sigma_{\mathrm{F}} = 0$ , the sample complexity for Theorem 4.2 is  $n = \widetilde{\omega}(k^{2.5}d^{1.5}/\varepsilon + d)$  and  $m = \widetilde{\omega}(k^2)$ . Note that, for  $\varepsilon \to \infty$ , the complexity is  $O(k)$  worse than the information theoretic optimal. Furthermore, the sample complexity suffers from an additional  $\sqrt{d}$  for constant  $\varepsilon$  compared to non-private case. Even for standard linear regression, a similar additional  $\sqrt{d}$  factor is present in the sample complexity bound [41]; we leave further investigation into the optimal sample complexity for future work.

In Section 4.1, we show an instantiation of Algorithm  $\mathcal{A}_{\mathrm{Priv - AltMin}}$  (Algorithm 1) s.t. if the embedding matrix  $(U^{\mathrm{init}})$  is initialized well, then  $U^{\mathrm{priv}}(U^{\mathrm{priv}})^{\top}$  converges in  $\| \cdot \|_F$  to  $U^{*}(U^{*})^{\top}$ . In Section 4.2, we provide an algorithm to obtain a good initialization of the embedding matrix  $(U^{\mathrm{init}})$ . Combining these two results imply Theorem 4.2.

# 4.1 Local Subspace Convergence

In Algorithm 2, we instantiate Line 6 of Algorithm  $\mathcal{A}_{\mathrm{Priv - AltMin}}$ . For any matrix  $A \in \mathbb{R}^{d_1 \times d_2}$ , let  $\vec{A} \in \mathbb{R}^{d_1 d_2}$  be the vectorized representation with columns of  $A$  placed consecutively. Let  $\mathcal{N}_{\mathrm{sym}}(0, \sigma^2)^{d \times d}$  denote a Wigner matrix with entries drawn i.i.d. from  $\mathcal{N}(0, \sigma^2)$ . The privacy guarantee of Algorithm 2 is presented in Lemma 4.3 and the local subspace guarantee in Lemma 4.4.

Lemma 4.3 (Privacy guarantee). If we set  $\Delta_{(\varepsilon, \delta)} = \sqrt{8\log(1 / \delta)} / \varepsilon$ , then instantiation of Algorithm  $\mathcal{A}_{\mathrm{Priv - AltMin}}$  with Algorithm 2 is  $(\varepsilon, \delta)$ -differentially private in the billboard model.

Lemma 4.4 (Local Subspace Convergence). Recall Assumptions 4.1. In Algorithm 2, let model clipping threshold  $\eta = \widetilde{O} (\mu \sqrt{\lambda_kdk})$ , and response clipping threshold  $\zeta = \widetilde{O}\left(\sigma_F + \mu \sqrt{k\lambda_k}\right)$ . Let the number of iterations of Algorithm 1 (Algorithm  $\mathcal{A}_{\mathrm{Priv - AltMin}}$ ) be  $T = \Omega \left(\log \left(\frac{(\lambda_1 / \lambda_k)}{NSR + \Delta_{(\varepsilon,\delta)}}\right)\right)$ . Finally, assume  $\boldsymbol{U}^{init}$  be s.t.  $\| (\mathbb{I} - \boldsymbol{U}^{*}(\boldsymbol{U}^{*})^{\top})\boldsymbol{U}^{init}\|_{F} \leq \frac{\lambda_{k}}{32\lambda_{1}}$ . We have the following for Algorithm 1 (Algorithm  $\mathcal{A}_{\mathrm{Priv - AltMin}}$ ), instantiated with Algorithm 2, w.p. at least  $1 - 1/n^{10}$  (over the randomness of data generation and the algorithm):

$$
\left\| \left(\mathbb {I} - \boldsymbol {U} ^ {*} \left(\boldsymbol {U} ^ {*}\right) ^ {\top}\right) \boldsymbol {U} ^ {p r i v} \right\| _ {F} = \widetilde {O} \left(\frac {\Delta_ {(\varepsilon , \delta)} (N S R + \mu \sqrt {d k ^ {2}}) \mu \sqrt {k ^ {2} d ^ {2}}}{n} + \frac {N S R \cdot \mu \sqrt {k d}}{\sqrt {n m}}\right).
$$

Here, the noise-to-signal-ratio  $NSR = \frac{\sigma_F}{\sqrt{\lambda_k}}$  and privacy parameter  $\Delta_{(\varepsilon, \delta)} = \frac{\sqrt{8 \log(1 / \delta)}}{\varepsilon}$ . In  $\widetilde{O}(\cdot)$ , we hide polylog  $(d, n)$ .

See supplementary material for the proofs. The analysis of Lemma 4.4 roughly follows the analysis of alternating minimization [46], while accounting for the noise introduced due to privacy. At each iteration, we show that the embedding subspace gets closer in the Frobenius norm, and each of the personalized models gets closer in the  $\ell_2$ -norm.

# 4.2 Initialization Algorithm

In Algorithm 3, we describe a private estimator for the estimation of  $\pmb{U}^{*}$ . This estimator eventually gets used in initializing the linear regression instantiation of Algorithm 1. We provide the privacy and subspace closeness guarantees in Lemma 4.5 and 4.6, with proofs in supplementary material.

Algorithm 3  $\mathcal{A}_{\mathrm{Priv - init}}$  : Private Initialization Algorithm for Algorithm  $\mathcal{A}_{\mathrm{Priv - AltMin}}$

Require: Data sets from each user  $j \in [n]$ :  $D_{j} = \{(\mathbf{x}_{ij} \in \mathbb{R}^{d}, y_{ij} \in \mathbb{R}): i \in [m]\}$ , clipping bound for response:  $\zeta$ , noise standard dev. for privacy:  $\Delta_{(\varepsilon, \delta)}$ , and rank of the orthonormal basis:  $k$ .

1:  $\mathbf{W}_{ij} \gets \mathrm{sym}\left(\frac{\mathbf{x}_{(2i)j}\mathbf{x}_{(2i + 1)j}^{\top}}{\|\mathbf{x}_{(2i)j}\|_2\cdot\|\mathbf{x}_{(2i + 1)j}\|_2} \cdot \mathrm{clip}(y_{(2i)j};\zeta) \cdot \mathrm{clip}(y_{(2i + 1)j};\zeta)\right)$  for all  $i \in [m/2]$  and  $j \in [n]$ . Here,  $\mathrm{sym}(\mathbf{W})$  makes a matrix  $\in \mathbb{R}^{d\times d}$  symmetric by replicating the upper triangle.  
2:  $M^{\mathrm{Noisy}}\gets \frac{2}{nm}\left(\sum_{i\in [m / 2],j\in [n]}\pmb{W}_{ij} + \mathcal{N}_{\mathrm{sym}}\left(0,\Delta_{(\varepsilon ,\delta)}^{2}\zeta^{4}m^{2}\right)^{d\times d}\right)$  
3:  $U^{\mathrm{priv}} \gets \mathrm{Top} - k$  eigenvectors of  $M^{\mathrm{Noisy}}$  as columns.

Lemma 4.5 (Privacy guarantee). If we set  $\Delta_{(\varepsilon, \delta)} = \sqrt{8 \log(1 / \delta)} / \varepsilon$ , Algorithm 3 (Algorithm  $\mathcal{A}_{\mathrm{Priv-init}}$ ) is  $(\varepsilon, \delta)$ -differentially private.

Lemma 4.6 (Subspace closeness). Recall Assumptions 4.1. Let the clipping bound for response be  $\zeta = \widetilde{O}(\sigma_F + \mu \sqrt{k\lambda_k})$ . We have the following for Algorithm 3 (Algorithm  $\mathcal{A}_{\mathrm{Priv-init}}$ ) w.p. at least  $1 - 1/n^{10}$ :

$$
\left\| \left(\mathbb {I} - \boldsymbol {U} ^ {*} (\boldsymbol {U} ^ {*}) ^ {\top}\right) \boldsymbol {U} ^ {p r i v} \right\| _ {2} = \widetilde {O} \left(\frac {\Delta_ {(\varepsilon , \delta)} (N S R ^ {2} + \mu^ {2} k) d ^ {3 / 2}}{n} + \frac {(N S R ^ {2} + \mu^ {2} k) \sqrt {d}}{\sqrt {n m}}\right).
$$

Here, privacy parameter  $\Delta_{(\varepsilon ,\delta)} = \frac{\sqrt{8\log(1 / \delta)}}{\varepsilon}$ . In  $\widetilde{O} (\cdot)$ , we hide polylog  $(d,n)$ .

The proof goes via direct analysis of the distance between the estimated subspace from the training examples, and the true subspace. While the convergence guarantee in Lemma 4.6 is unconditional, it is weaker than Lemma 4.4, especially in its dependence on  $k$  and NSR.

Lemma 4.6 implies that under Assumption 4.1,  $\left\| \left(\mathbb{I} - U^{*}\left(U^{*}\right)^{\top}\right)U^{\mathrm{priv}}\right\|_{F} = O\left(\frac{\lambda_{k}}{\lambda_{1}}\right)$ , which is sufficient to satisfy the initialization condition in Lemma 4.4. Hence, if we initialize  $U$  using Algorithm 3 (Algorithm  $\mathcal{A}_{\mathrm{Priv-init}}$ ) with a disjoint set of samples for each user, it immediately follows that the local convergence guarantee in Lemma 4.4 is indeed a global convergence guarantee.

# Algorithm 4  $\mathcal{A}_{\mathrm{Exp}}$ : Joint Differentially Private ERM via Exponential Mechanism

Require: Data sets from each user  $j \in [n]$ :  $D_{j} = \{(\mathbf{x}_{ij} \in \mathbb{R}^{d}, y_{ij} \in \mathbb{R}): i \in [m]\}$  where  $m \mod 2 = 0$ ; model  $\ell_{2}$ -norm constraint  $C$ ; clipping bound on the projected features  $L_{f}$ ; privacy parameter  $\varepsilon$ ; rank of the projection matrix  $k$ ; net width  $\phi$ , loss function  $\ell : \mathbb{R} \times \mathbb{R} \to \mathbb{R}$ ; Lipschitz constant  $\xi$  of w.r.t. its first parameter.

1: Define a score function for any rank-  $k$  matrix with orthonormal columns  $\pmb{U} \in \mathbb{R}^{d \times k}$  as

$$
\operatorname {s c o r e} \left(\boldsymbol {U}\right) = \sum_ {j \in [ n ]} \left(\min  _ {\left\| \boldsymbol {v} _ {j} \right\| _ {2} \leq C} \frac {2}{m} \sum_ {i \in [ m / 2 ]} \ell \left(\langle \operatorname {c l i p} \left(\boldsymbol {U} ^ {\top} \mathbf {x} _ {i j}; L _ {f}\right), \boldsymbol {v} _ {j} \rangle ; y _ {i j}\right)\right).
$$

2: Define a net  $\mathcal{N}^{\phi}$  of  $\| \cdot \|_{F}$ -radius  $\phi$  over matrices with orthonormal columns in  $\mathbb{R}^{d\times k}$ .  
3: Sample  $U^{\mathrm{priv}} \in \mathcal{N}^{\phi}$  with  $\mathbf{Pr}[U^{\mathrm{priv}} = U] \propto \exp\left(-\frac{\varepsilon n}{8L_fC\xi} \cdot \mathrm{score}(U)\right)$ .  
4: Each user  $j \in [n]$  independently estimates  $\pmb{v}_j^{\mathrm{priv}} \gets \arg \min_{\| \pmb{v} \|_2 \leq C} \frac{2}{m} \sum_{i=m/2+1}^{m} \ell \left( \langle (\pmb{U}^{\mathrm{priv}})^{\top} \pmb{x}_{ij}, \pmb{v} \rangle; y_{ij} \right)$ .

# 5 Exponential Mechanism based Model Personalization

In this section, we take a more general approach towards outputting a projector  $U^{\mathrm{priv}}$  that approximately minimizes the excess population risk without worrying about actually estimating the projector onto  $U^{*}$ . Here, as we only care about low-excess risk, as opposed to subspace closeness, we can guarantee better convergence under milder assumptions. Recall the loss function  $\mathcal{L}_{\mathrm{Pop}}(U,V)$  from (1).

We want to optimize  $\min_{\pmb{U}\in \mathcal{K}}\left(\min_{\pmb {V}\in \mathbb{R}^{d\times n},\| \pmb{v}_j\| _2\leq C}\mathcal{L}_{\mathrm{Pop}}(\pmb {U},\pmb {V})\right)$  while ensuring  $\varepsilon$  -DP in the billboard model. (Here  $\kappa \in \mathbb{R}^{d\times k}$  is the set of matrices with orthonormal columns, and  $\pmb{v}_j$  corresponds to the  $j$  -th column of  $\pmb{V}$ .) To that end, we will use the exponential mechanism [35], over an  $\ell_F$  -net of radius  $\phi$  over  $\kappa$ . The algorithm is presented in Algorithm 4 (Algorithm  $\mathcal{A}_{\mathrm{Exp}}$ ).

The privacy analysis of Algorithm  $\mathcal{A}_{\mathrm{Exp}}$  follows from the standard analysis of exponential mechanism, and the utility analysis goes via first proving an excess empirical risk bound, and then appealing to uniform convergence to get to excess population risk bound.

Theorem 5.1 (Privacy guarantee). Algorithm 4 is  $\varepsilon$ -differentially private in the billboard model.

Theorem 5.2 (Utility guarantee). Suppose the loss function  $\ell$  is  $\xi$ -Lipschitz in its first parameter, and  $C$  is the bound on the constraint set. Set the net size  $\phi = 1 / (\varepsilon n)$  and the clipping norm  $L_{f} = 40\sqrt{d}\cdot \log (nm)$  in Algorithm 4. Assuming  $\varepsilon \in (0,1)$  and that the feature vectors are drawn i.i.d. from  $\mathcal{N}(0,1)^d$ , we have (w.p.  $\geq 1 - 1 / \min \{d,n\}^{10}$ ):

$$
\operatorname {R i s k} _ {P o p} \left(\left(\boldsymbol {U} ^ {p r i v}, \boldsymbol {V} ^ {p r i v}\right); \left(\boldsymbol {U} ^ {*}, \boldsymbol {V} ^ {*}\right)\right) = O \left(\xi C \cdot \left(\frac {k \cdot d ^ {1 . 5}}{\varepsilon n} + \frac {\sqrt {k}}{\sqrt {m}}\right)\right) \cdot \operatorname {p o l y l o g} (d, n).
$$

Here,  $\mathbf{U}^*$  and  $\mathbf{V}^*$  are any fixed values of the common embedding matrix (orthonormal, in  $\mathbb{R}^{d\times k}$ ) and matrix of individual regression vectors (in  $\mathbb{R}^{n\times k}$ , with rows of norm at most  $C$ ), respectively.

See supplementary material for the proofs of Theorems 5.1 and 5.2.

Comparison of the utility guarantee to Theorem 4.2: The utility guarantee for Algorithm  $\mathcal{A}_{\mathrm{Exp}}$  (Theorem 5.2) is much more general than that in Theorem 4.2. Unlike Theorem 4.2, it allows arbitrary Lipschitz loss function  $\ell$ , and any distribution over the feature vectors. However, for linear regression with i.i.d. spherical normal feature vectors and setting the diameter of the constraint set  $C = \sqrt{k}$ , one can make Theorems 4.2 and 5.2 comparable. Theorem 4.2 shows an excess population risk  $\widetilde{O}\left(\frac{k^5d^3}{\varepsilon^2n^2} +\frac{k}{m}\right)$  whereas Theorem 5.2 gives  $\widetilde{O}\left(\frac{\sqrt{k^3d^3}}{\varepsilon n} +\sqrt{\frac{k^2}{m}}\right)$ . Theorem 4.2 is tighter in the regime where  $n = \Omega (k^{3.5}d^{1.5} / \varepsilon)$ . This difference is comparable to the so-called fast rates [43]. However, the sample complexity of Theorem 5.2 is better in terms of  $m$  by a factor of  $k^{1.5}$ .

# 6 Numerical Simulation

In this section, we provide numerical simulations to validate our theoretical results. There are three baselines: i) each user solves their problem using their own data without consulting with other

![](images/48e6e7f71c295e4475beed795309bf6039e5353e7c02f899c7d695651f043fa4.jpg)  
Figure 2: MSE vs. per-user  $\varepsilon$  for linear regression.

users (called own data), and ii) a single differentially private global model trained on all users data together (called single model), and iii) non-private variant of alternating minimization, trained up to convergence. Overall, we observe that Algorithm 1 (Algorithm  $\mathcal{A}_{\mathrm{Priv - AltMin}}$ ) outperforms the private baselines by a significant margin.

We consider the linear regression problems on synthetic data and the alternating minimization algorithm 1. We set the number of users  $n = 50,000$ , number of samples per user  $m = 10$ , data dimension  $d = 50$  and rank  $k = 2$ . We sample  $\mathbf{x}$ ,  $\mathbf{U}$  and  $\mathbf{v}$  from Gaussian distributions, and the field noise  $\sigma_{\mathrm{F}}$  of target  $y$  is set to be 0.01. We normalize  $\mathbf{U}$  to unit norm. We run Algorithm 1 with full batch, i.e.,  $T = 1$  and for multiple epochs. The privacy risk will accumulate over epochs, and we use the RDP sequential composition to account for that. We fix the clipping norm to be  $10^{-4}$  and pick the optimal the number of epochs in  $\{1,2,5,10\}$ .

In Figure 2, we fix  $\delta = 10^{-6}$  and plot the population mean squared error (MSE) computed based on the groundtruth model for multiple  $\varepsilon$ . As a reference, the MSE for a purely random model is around 4. In addition to  $(\varepsilon, \delta)$ -differential privacy, we also report the value of Zero-Concentrated Differential Privacy (zCDP) [5], as it better captures the privacy properties, especially for Gaussian mechanism based algorithms. The definition can be found at Appendix A. In particular, privacy parameter  $\varepsilon = \{1, 2, 5, 10\}$  corresponds to 0.009, 0.04, 0.23, 0.90-zCDP, respectively. We observe that at  $\varepsilon \approx 5$ , the population MSE for Algorithm 3 is comparable to the non-private baseline. In contrast, the error for the single model baseline remains very high, even at high values of  $\varepsilon$ .

# 7 Conclusion

In this paper we studied the problem of personalized supervised learning with user-level differential privacy. Through our framework and Algorithm 1, we demonstrated that we can indeed learn accurate shared linear representation of the data, despite a limited number of samples-per-user and while preserving each user's privacy. Our error bounds and sample complexity bounds are nearly optimal in key parameters and are in fact, comparable to the best known bounds available for a much simpler linear regression problem.

This work leads to several interesting questions: (i) In our model, can we provide similar privacy/utility trade-offs for deep networks based embedding functions instead of a linear embedding function, (ii) Can we make a variant of the exponential mechanism algorithm computationally feasible?, and (iii) Empirically validate the privacy/utility trade-offs on real world data sets.

As more and more ML models are personalized for user tastes, ensuring privacy of individuals' data is paramount to a fair, responsible system. We provide a rigorous framework to design such solutions, which hopefully will motivate practitioners and researchers to make privacy as a first class citizen while designing their personalization based ML system.

# Acknowledgements and Funding Disclosure

We would like to thank Brendan McMahan, and Daniel Ramage for various helpful discussions during the course of this project. Adam Smith was supported in part by NSF award CCF-1763786 as well as a Sloan Foundation research award and a Google Faculty Research Award.

# References

[1] Martín Abadi, Andy Chu, Ian J. Goodfellow, H. Brendan McMahan, Ilya Mironov, Kunal Talwar, and Li Zhang. Deep learning with differential privacy. In Proc. of the 2016 ACM SIGSAC Conf. on Computer and Communications Security (CCS'16), pages 308-318, 2016.  
[2] Peter L. Bartlett and Shahar Mendelson. Rademacher and gaussian complexities: Risk bounds and structural results. J. Mach. Learn. Res., 2003.  
[3] Raef Bassily, Vitaly Feldman, Kunal Talwar, and Abhradeep Guha Thakurta. Private stochastic convex optimization with optimal rates. In NeurIPS, pages 11279-11288, 2019.  
[4] Raef Bassily, Adam Smith, and Abhradeep Thakurta. Private empirical risk minimization: Efficient algorithms and tight error bounds. In Proc. of the 2014 IEEE 55th Annual Symp. on Foundations of Computer Science (FOCS), 2014.  
[5] Mark Bun and Thomas Steinke. Concentrated differential privacy: Simplifications, extensions, and lower bounds. In Theory of Cryptography Conference, pages 635-658. Springer, 2016.  
[6] Emmanuel J. Candès and Yaniv Plan. Tight oracle bounds for low-rank matrix recovery from a minimal number of random measurements. CoRR, abs/1001.0339, 2010.  
[7] Nicholas Carlini, Chang Liu, Ülfar Erlingsson, Jernej Kos, and Dawn Song. The secret sharer: Evaluating and testing unintended memorization in neural networks. In 28th USENIX Security Symposium (USENIX Security 19), pages 267-284, 2019.  
[8] Nicholas Carlini, Florian Tramer, Eric Wallace, Matthew Jagielski, Ariel Herbert-Voss, Katherine Lee, Adam Roberts, Tom Brown, Dawn Song, Ulfar Erlingsson, et al. Extracting training data from large language models. arXiv preprint arXiv:2012.07805, 2020.  
[9] Kamalika Chaudhuri, Claire Monteleoni, and Anand D Sarwate. Differentially private empirical risk minimization. Journal of Machine Learning Research, 12(Mar):1069-1109, 2011.  
[10] Yinbo Chen, Xiaolong Wang, Zhuang Liu, Huijuan Xu, and Trevor Darrell. A new meta-baseline for few-shot learning. arXiv preprint arXiv:2003.04390, 2020.  
[11] Liam Collins, Hamed Hassani, Aryan Mokhtari, and Sanjay Shakkottai. Exploiting shared representations for personalized federated learning. arXiv preprint arXiv:2102.07078, 2021.  
[12] Chandler Davis. The rotation of eigenvectors by a perturbation. Journal of Mathematical Analysis and Applications, 6(2):159-173, 1963.  
[13] Simon S Du, Wei Hu, Sham M Kakade, Jason D Lee, and Qi Lei. Few-shot learning via learning the representation, provably. arXiv preprint arXiv:2002.09434, 2020.  
[14] Cynthia Dwork, Krishnamaram Kenthapadi, Frank McSherry, Ilya Mironov, and Moni Naor. Our data, ourselves: Privacy via distributed noise generation. In Advances in Cryptology—EUROCRYPT, pages 486–503, 2006.  
[15] Cynthia Dwork, Frank McSherry, Kobbi Nissim, and Adam Smith. Calibrating noise to sensitivity in private data analysis. In Proc. of the Third Conf. on Theory of Cryptography (TCC), pages 265-284, 2006.  
[16] Cynthia Dwork, Moni Naor, Toniann Pitassi, and Guy N. Rothblum. Differential privacy under continual observation. In STOC, 2010.  
[17] Cynthia Dwork, Kunal Talwar, Abhradeep Thakurta, and Li Zhang. Analyze gauss: optimal bounds for privacy-preserving principal component analysis. In Proceedings of the forty-sixth annual ACM symposium on Theory of computing, pages 11–20, 2014.  
[18] Chelsea Finn, Pieter Abbeel, and Sergey Levine. Model-agnostic meta-learning for fast adaptation of deep networks. arXiv preprint arXiv:1703.03400, 2017.  
[19] Robin C. Geyer, Tassilo Klein, and Moin Nabi. Differentially private federated learning: A client level perspective. CoRR, abs/1712.07557, 2017.

[20] Justin Hsu, Zhiyi Huang, Aaron Roth, Tim Roughgarden, and Zhiwei Steven Wu. Private matchings and allocations. In STOC, 2014.  
[21] Rui Hu, Yuanxiong Guo, Hongning Li, Qingqi Pei, and Yanmin Gong. Personalized federated learning with differential privacy. IEEE Internet Things J., 7(10):9530-9539, 2020.  
[22] Shaoli Huang and Dacheng Tao. All you need is a good representation: A multi-level and classifier-centric representation for few-shot learning. arXiv preprint arXiv:1911.12476, 2019.  
[23] Prateek Jain, Praneeth Netrapalli, and Sujay Sanghavi. Low-rank matrix completion using alternating minimization. In Proceedings of the forty-fifth annual ACM symposium on Theory of computing, pages 665-674, 2013.  
[24] Prateek Jain, Om Dipakbhai Thakkar, and Abhradeep Thakurta. Differentially private matrix completion revisited. In International Conference on Machine Learning, pages 2215-2224. PMLR, 2018.  
[25] Muhammad Abdullah Jamal and Guo-Jun Qi. Task agnostic meta-learning for few-shot learning. In Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition, pages 11719-11727, 2019.  
[26] Yihan Jiang, Jakub Konevcny, Keith Rush, and Sreeram Kannan. Improving federated learning personalization via model agnostic meta learning. CoRR, abs/1909.12488, 2019.  
[27] Shiva Prasad Kasiviswanathan, Homin K. Lee, Kobbi Nissim, Sofya Raskhodnikova, and Adam D. Smith. What can we learn privately? In 49th Annual IEEE Symp. on Foundations of Computer Science (FOCS), pages 531-540, 2008.  
[28] Michael Kearns, Mallesh Pai, Aaron Roth, and Jonathan Ullman. Mechanism design in large games: Incentives and privacy. In Proceedings of the 5th conference on Innovations in theoretical computer science, pages 403-410, 2014.  
[29] Yehuda Koren, Robert Bell, and Chris Volinsky. Matrix factorization techniques for recommender systems. Computer, 42(8):30-37, 2009.  
[30] Kwonjoon Lee, Subhransu Maji, Avinash Ravichandran, and Stefano Soatto. Meta-learning with differentiable convex optimization. In 2019 IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR), pages 10649-10657. IEEE Computer Society, 2019.  
[31] Daniel Levy, Ziteng Sun, Kareem Amin, Satyen Kale, Alex Kulesza, Mehryar Mohri, and Ananda Theertha Suresh. Learning with user-level privacy. CoRR, abs/2102.11845, 2021.  
[32] Jeffrey Li, Mikhail Khodak, Sebastian Caldas, and Ameet Talwalkar. Differentially private meta-learning. In 8th International Conference on Learning Representations, ICLR 2020, Addis Ababa, Ethiopia, April 26-30, 2020. OpenReview.net, 2020.  
[33] Percy Liang. Cs229t/stat231: Statistical learning theory (winter 2016), 2016.  
[34] H. Brendan McMahan, Daniel Ramage, Kunal Talwar, and Li Zhang. Learning differentially private recurrent language models. In 6th International Conference on Learning Representations, ICLR 2018, Vancouver, BC, Canada, April 30 - May 3, 2018, Conference Track Proceedings. OpenReview.net, 2018.  
[35] Frank McSherry and Kunal Talwar. Mechanism design via differential privacy. In 48th Annual IEEE Symposium on Foundations of Computer Science (FOCS'07), pages 94-103, 2007.  
[36] Ilya Mironov. Rényi differential privacy. In 2017 IEEE 30th Computer Security Foundations Symposium (CSF), pages 263-275. IEEE, 2017.  
[37] Seewong Oh, Prateek Jain, and Kiran Thekumparampil. Sample efficient linear meta-learning by alternating minimization. Personal communication, 2021.  
[38] Aniruddh Raghu, Maithra Raghu, Samy Bengio, and Oriol Vinyals. Rapid learning or feature reuse? towards understanding the effectiveness of MAML. arXiv preprint arXiv:1909.09157, 2019.

[39] Or Sheffet. Old techniques in differentially private linear regression. In ALT, 2019.  
[40] Karan Singhal, Hakim Sidahmed, Zachary Garrett, Shanshan Wu, Keith Rush, and Sushant Prakash. Federated reconstruction: Partially local federated learning. CoRR, abs/2102.03448, 2021.  
[41] Adam Smith, Abhradeep Thakurta, and Jalaj Upadhyay. Is interaction necessary for distributed private learning? In 2017 IEEE Symposium on Security and Privacy (SP), pages 58-77. IEEE, 2017.  
[42] Shuang Song, Kamalika Chaudhuri, and Anand D Sarwate. Stochastic gradient descent with differentially private updates. In 2013 IEEE Global Conference on Signal and Information Processing, pages 245-248. IEEE, 2013.  
[43] Karthik Sridharan, Shai Shalev-shwartz, and Nathan Srebro. Fast rates for regularized objectives. In Advances in Neural Information Processing Systems. Curran Associates, Inc., 2009.  
[44] Chen Sun, Abhinav Shrivastava, Saurabh Singh, and Abhinav Gupta. Revisiting unreasonable effectiveness of data in deep learning era. In Proceedings of the IEEE international conference on computer vision, pages 843–852, 2017.  
[45] Terence Tao. Topics in random matrix theory, volume 132. American Mathematical Soc., 2012.  
[46] Kiran Koshy Thekumparampil, Prateek Jain, Praneeth Netrapalli, and Sewoong Oh. Sample efficient linear meta-learning by alternating minimization, 2021.  
[47] Yonglong Tian, Yue Wang, Dilip Krishnan, Joshua B Tenenbaum, and Phillip Isola. Rethinking few-shot image classification: a good embedding is all you need? arXiv preprint arXiv:2003.11539, 2020.  
[48] Nilesh Tripuraneni, Chi Jin, and Michael I Jordan. Provable meta-learning of linear representations. arXiv preprint arXiv:2002.11684, 2020.  
[49] Joel A Tropp. User-friendly tail bounds for sums of random matrices. Foundations of computational mathematics, 2012.  
[50] Joel A Tropp. An introduction to matrix concentration inequalities. arXiv preprint arXiv:1501.01571, 2015.  
[51] Kangkang Wang, Rajiv Mathews, Chloe Kiddon, Hubert Eichner, Françoise Beaufays, and Daniel Ramage. Federated evaluation of on-device personalization. CoRR, abs/1910.10252, 2019.  
[52] Tao Yu, Eugene Bagdasaryan, and Vitaly Shmatikov. Salvaging federated learning by local adaptation. CoRR, abs/2002.04758, 2020.