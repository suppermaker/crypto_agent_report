# Geometry of Sensitivity: Twice Sampling and Hybrid Clipping in Differential Privacy with Optimal Gaussian Noise and Application to Deep Learning

Hanshen Xiao

Massachusetts Institute of Technology

Cambridge, MA, USA

hsxiao@mit.edu

Jun Wan

Massachusetts Institute of Technology

Cambridge, MA, USA

junwan@mit.edu

Srinivas Devadas

Massachusetts Institute of Technology

Cambridge, MA, USA

devadas@mit.edu

# ABSTRACT

We study the fundamental problem of the construction of optimal randomization in Differential Privacy (DP). Depending on the clipping strategy or additional properties of the processing function, the corresponding sensitivity set theoretically determines the necessary randomization to produce the required security parameters. Towards the optimal utility-privacy tradeoff, finding the minimal perturbation for properly-selected sensitivity sets stands as a central problem in DP research. In practice,  $l_{2} / l_{1}$ -norm clippings with Gaussian/Laplace noise mechanisms are among the most common setups. However, they also suffer from the curse of dimensionality. For more generic clipping strategies, the understanding of the optimal noise for a high-dimensional sensitivity set remains limited. This raises challenges in mitigating the worst-case dimension dependence in privacy-preserving randomization, especially for deep learning applications.

In this paper, we revisit the geometry of high-dimensional sensitivity sets and present a series of results to characterize the non-asymptotically optimal Gaussian noise for Rényi DP (RDP). Our results are both negative and positive: on one hand, we show the curse of dimensionality is tight for a broad class of sensitivity sets satisfying certain symmetry properties; but if, fortunately, the representation of the sensitivity set is asymmetric on some group of orthogonal bases, we show the optimal noise bounds need not be explicitly dependent on either dimension or rank. We also revisit sampling in the high-dimensional scenario, which is the key for both privacy amplification and computation efficiency in large-scale data processing. We propose a novel method, termed twice sampling, which implements both sample-wise and coordinate-wise sampling, to enable Gaussian noises to fit the sensitivity geometry more closely. With closed-form RDP analysis, we prove twice sampling produces asymptotic improvement of the privacy amplification given an additional  $l_{\infty}$ -norm restriction, especially for small sampling rate. We also provide concrete applications of our results on practical tasks. Through tighter privacy analysis combined with twice sampling, we efficiently train ResNet22 in low sampling rate on CIFAR10, and achieve 69.7% and 81.6% test accuracy with  $(\epsilon = 2, \delta = 10^{-5})$  and  $(\epsilon = 8, \delta = 10^{-5})$  DP guarantee, respectively.

# CCS CONCEPTS

- Security and privacy  $\rightarrow$  Privacy-preserving protocols.

# KEYWORDS

Differential Privacy; Sensitivity Geometry; Renyi DP; Clipping; Twice Sampling; Privacy Amplification; Deep Learning

# ACM Reference Format:

Hanshen Xiao, Jun Wan, and Srinivas Devadas. 2023. Geometry of Sensitivity: Twice Sampling and Hybrid Clipping in Differential Privacy with Optimal Gaussian Noise and Application to Deep Learning. In Proceedings of Proceedings of the 2023 ACM SIGSAC Conference on Computer and Communications Security (CCS '23). ACM, New York, NY, USA, 15 pages. https://doi.org/10.1145/3576915.3623142

# 1 INTRODUCTION

Emerged as the de-facto privacy risk measurement, Differential Privacy (DP) provides a semantic and input-independent worst-case guarantee regarding the hardness to infer the participation of an individual input from any release. At a high level, there are two steps to differentially privatize a data processing protocol  $\mathcal{F}:\mathcal{X}^{*}\to \mathbb{R}^{d}$ .

First, to capture the worst-case influence/effect from an individual to the output of  $\mathcal{F}$ , we need to determine the sensitivity set  $S$  of  $\mathcal{F}$ , where  $S = \{\pm (\mathcal{F}(X) - \mathcal{F}(X \cup x)): X \in \mathcal{X}^*, x \in \mathcal{X}\}$ . Sensitivity set  $S$  includes all the possible changes to the output when we arbitrarily remove an individual datapoint  $x$  With  $S$ , the second step is to randomize  $\mathcal{F}$  such that the distribution divergence between its randomized version  $\mathcal{R}\mathcal{F}$  on two arbitrary adjacent data sets is close enough. Here, adjacent data sets denote a pair of sets that only differ in a single datapoint. Mathematically, this can be described as  $\sup_{X \in \mathcal{X}^*, x \in \mathcal{X}} \rho(\mathbb{P}_{\mathcal{R}\mathcal{F}(X)} \| \mathbb{P}_{\mathcal{R}\mathcal{F}(X \cup x)}) \leq \epsilon(\delta)$ , where  $\rho$  is some divergence metric for two distributions  $\mathbb{P}_{\mathcal{R}\mathcal{F}(X)}$  and  $\mathbb{P}_{\mathcal{R}\mathcal{F}(X \cup x)}$ , and  $\epsilon(\delta)$  is the security parameter.

With different motivations, there are many commonly-used metrics  $\rho$ . For example, when  $\rho$  is selected to be infinity divergence  $\mathcal{D}_{\infty}(\mathbb{P}_a\| \mathbb{P}_b) = \sup_z\{\max \{\pm \log \frac{\mathbb{P}_a(z)}{\mathbb{P}_b(z)}\}\}$ , i.e., the largest log ratio between the probability density functions, the above becomes the well-known  $\epsilon$ -DP definition [13, 14]. Small  $\epsilon$ -DP guarantee suggests that, for arbitrary  $X$  and  $x$ , either Type I or Type II error in a hypothesis testing to infer whether the true input is  $X$  or  $X \cup x$  is large [12, 18]. Similarly, if one selects  $\rho$  to be (symmetrized)  $\alpha$ -Renyi divergence, then it becomes the  $(\alpha, \epsilon)$ -Renyi DP (RDP) [32], which excels in DP composition. When the randomized  $\mathcal{RF}$  is unbiased with respect to  $\mathcal{F}$ , such as zero-mean noise perturbation, producing required security parameters reduces to determining the worst-case divergence between two distributions. The difference

![](images/f35f74fca9127f6fe8bc11ed2d1ec7129bbf9bb88eac51fa03718409d95e7791.jpg)

This work is licensed under a Creative Commons Attribution International 4.0 License.

CCS '23, November 26-30, 2023, Copenhagen, Denmark

© 2023 Copyright held by the owner/author(s).

ACM ISBN 979-8-4007-0050-7/23/11.

https://doi.org/10.1145/3576915.3623142

of their means is captured by S. In particular, we call the elements in S that cause the largest output divergence as the dominating (worst-case) sensitivity.

As the central problem in DP research, how to find or closely approximate the sensitivity set and accordingly select the optimal randomization to produce a tight privacy-utility tradeoff remains largely open, especially for high-dimensional and complicated data processing. The two seemingly simple privatization steps are actually difficult in practice, as summarized below.

Intractable Tight Sensitivity: First, even for simple mean estimation of a dataset, one cannot claim a bounded sensitivity set without assumptions on an individual datapoint. Moreover, even if the processing  $\mathcal{F}$  is bounded or a bounded sensitivity set S is given, the dominating sensitivity is in general NP hard to determine [44]. Therefore, it is in general impossible to perfectly achieve the optimal privacy-utility tradeoff for arbitrary data processing. To this end, an alternative operation to ensure tractable sensitivity is clipping. In most practical applications, instead of characterizing the actual sensitivity set of the target processing function  $\mathcal{F}$ , one could propose some approximated and analyzable sensitivity set S, and then artificially project the output of processing  $\mathcal{F}$  to S. For example,  $l_{2} / l_{1}$ -norm clipping is equivalent to a projection into an  $l_{2} / l_{1}$  norm ball. Though such straightforward clipping based on  $l_{2} / l_{1}$  norm is easy to implement and analyze, its approximation performance and the clipping bias caused are rarely studied for practical high-dimensional tasks.

Inefficient Randomization: Second, even if the sensitivity set is given or can be closely approximated, existing randomization tools could be inefficient. Currently, noise (isotropic Gaussian/Laplace mechanisms) and (sub)sampling (Poisson sampling) are the two most-commonly used approaches to produce DP guarantees. However, as only sufficient conditions, both methods have efficiency problems, which are mainly twofold. One one hand, they may not perfectly capture the geometry and the introduced perturbation could be sub-optimal. On the other hand, to produce a better utility-privacy tradeoff, they may also incur high implementation overhead, for example, requiring a large batch of subsampled data and consequently a high memory requirement for the privatized algorithm, as explained below.

As for independent perturbation, ideally, the injected noise is expected to reflect the geometry of the sensitivity set such that, at a cost of minimal variance, possibly all elements in  $S$  of largest norm could be the dominating sensitivity. Unfortunately, to our knowledge, non-asymptotically optimal noise in terms of minimal variance is only known for  $l_{1}$ -norm sensitivity for  $\epsilon$ -DP [17] $^{1}$ . For asymptotic results, [20] and [9, 35] provide asymptotic lower bounds of necessary perturbation for  $\epsilon$ -DP and  $(\epsilon, \delta)$ -DP, respectively. They consider applications in private linear query, where the sensitivity set is in a form  $S = A\mathcal{B}_1$  or  $S = A\mathcal{B}_2$  for some matrix  $A$  and  $l_{1} / l_{2}$ -ball  $\mathcal{B}_1 / \mathcal{B}_2$ . Thus, in particular for  $l_{2}$  and  $l_{1}$  norm sensitivity, Gaussian and Laplace noises are known to produce asymptotically tight utility-privacy tradeoff for  $\epsilon$ -DP and  $(\epsilon, \delta)$ -DP, respectively. For both cases, a scale of  $\tilde{\Theta}(\sqrt{d} / \epsilon)$  perturbation is required [5, 17] $^{2}$ ,

known as the curse of dimensionality. However, for more generic sensitivity sets or when one has more fine-grained approximation besides simple  $l_{2} / l_{1}$ -norm restrictions, Gaussian/Laplace may fail to capture the privacy gain from those additional constraints, as we will discuss in detail in Section 4. Lack of powerful tools to handle more general sensitivity sets is a primary reason that  $l_{2} / l_{1}$ -norm clipping with Gaussian/Laplace noise becomes the almost default option in practice. Consequently, the curse of dimensionality is unavoidable in current privatization frameworks unless additional assumptions can be made or better randomization is known.

Sampling is another popular randomization to enhance privacy guarantees, but its amplification power sharply drops when a smaller sampling rate is applied in current analysis. With sampling, the chance that an individual gets selected in the processing decreases and thus the security parameter will be scaled by a factor roughly proportional to the sampling rate [4, 33, 49], known as privacy amplification. Sampling also plays an important role in large-scale data processing for implementation efficiency. One classic application is Stochastic Gradient Descent (SGD), the workhorse of optimization and machine learning. Under mild assumptions, SGD could bring asymptotic improvement on gradient computation compared to full batch GD when achieving the same convergence accuracy [6]. However, sampling itself cannot provide meaningful DP guarantees, and thus it has to be accompanied by noise mechanisms. Though processing subsampled data requires less noise, from a signal-to-noise-ratio (SNR) perspective, simultaneously, less data is applied to average out the DP noise. Under existing analysis frameworks, it is shown that the SNR could be worse with smaller sampling rate in many practical applications such as DP-SGD [1, 31]. State-of-the-art works generally select very large sampling rate ( $>0.3$ ) [10] with massive overhead to produce a better utility-privacy tradeoff. Such a conflict between privacy and efficiency remains a challenge.

Therefore, in order to efficiently achieve the optimal or near-optimal utility-privacy tradeoff, three fundamental questions concerning (high-dimensional) sensitivity geometry need to be addressed.

a). What is a proper clipping method to efficiently approximate the sensitivity set of practical high-dimensional data processing? While a sufficiently large  $l_{2} / l_{1}$ -norm ball can encompass arbitrary bounded sensitivity sets, such an isotropic clipping approach can be loose and costly in practice, particularly when the power of processed output is not uniformly distributed across the entire space. Ideally, we aim to develop clipping methods that rely on a few simple yet stable statistics/features, allowing them to be broadly applicable in practical data processing, while accurately capturing the dominant part of the actual sensitivity set.

b). How can we overcome the curse of dimensionality? As larger models are employed, especially in the development of deep learning [36], noise scaling with output dimensionality  $d$  poses a significant challenge for DP applications. Given the impossibility results presented in [5] and [17], where the curse of dimensionality is unavoidable for  $l_{2} / l_{1}$ -norm clipping, a critical question is to identify the form of sensitivity sets for which the noise bound can be independent of  $d$ . Moreover, we need to explore the feasibility of the corresponding clipping methods that facilitate dimensionality-free noise, while being practically applicable.

![](images/ae84c5c3653bc31d152fd75e1c51ee254f6078fae08a247534c30c11b574c1f4.jpg)  
Figure 1: Workflow of Paper Organization

c). How can we design randomization methods that align with sensitivity geometry and have minimal implementation overhead? Ideally, we seek optimal randomization techniques that perturb the processing minimally, while fitting its underlying geometry. Furthermore, to achieve a meaningful privacy-utility tradeoff, we require efficient implementation, which includes simple clipping and noise generation procedures, while allowing for low sampling rates to be used.

# Contributions and Paper Organization

In this paper, we set out to answer the above three questions and tackle the challenges of private high-dimensional processing both in theory and practice. Our contributions and the remaining contents are summarized as follows.

a). In Section 3, we commence with a preliminary empirical study on the statistical features of practical data processing. We illustrate this using examples of biological gene data and gradients of neural networks (ResNet22) on CIFAR10 image samples. In fact, the distributions of practical high-dimensional processing are more intricate than expected, defying simple categorization or description based on sparsity or low rankness. Instead, we observe the existence of a principal subspace wherein the distributions are concentrated, while the power in the residue subspace is also non-negligible. To capture this property, where the power of processed output distribution is not uniform, we propose smooth hybrid clipping, involving multiple subspace embeddings alongside an additional  $l_{\infty}$ -norm restriction. Specifically, we experimentally demonstrate that proper  $l_{\infty}$ -norm clipping causes negligible changes in many complex high-dimensional processing pipelines, and the hybrid clipping can closely approximate the distribution geometry while introducing only small clipping bias.  
b). In Section 4, we delve into the question of when the curse of dimensionality is unavoidable and when it can be circumvented. With a specific focus on the generic Gaussian mechanism within the context of RDP, we introduce novel methods to prove optimality and characterize non-asymptotic optimal noise for a broad class of high-dimensional sensitivity sets. On one hand, we present a negative result, revealing that for a class of symmetric sensitivity sets, the curse of dimensionality is unavoidable, and isotropic Gaussian noise already achieves optimality (Theorem 4.3). These symmetric sets include arbitrary mixtures of  $l_{p}$ -norm balls (Corollary 4.4), where a single  $l_{2}$ -ball is a special case. On the other hand, we characterize the

optimal noise form for generic hybrid clipping, which may allocate different clipping budgets to different subspaces. Remarkably, we show that the scale of the optimal noise can be  $O(1)$ , without explicit dependence on either the dimension or the rank of the release space.

c). In Section 5, we further strengthen privacy amplification from sampling in the low-sampling rate regime, and enforce the randomness of sampling to fit the sensitivity geometry restricted by the  $l_{\infty}$ -norm. We present a more fine-grained algorithmic analysis and introduce twice sampling, a novel method that employs both input-wise and coordinate-wise Poisson sampling to enhance efficiency and privacy simultaneously. We provide rigorous closed-form RDP analysis, demonstrating that with the assistance of the  $l_{\infty}$ -norm restriction, twice sampling achieves asymptotic improvement in privacy amplification (Theorems 5.2-5.4). This advancement alleviates limitations on low sampling rates or small additive noise in standard sample-wise sampling to produce useful amplification in higher-order RDP, as explained in Section 5.3. As a result, this fundamental improvement enables practical high-dimensional processing to attain better utility-privacy tradeoffs with low overhead, utilizing a small set of subsampled data.

We provide simple experimental results on the applications of DP-SGD for training ResNet22 on CIFAR10 and SVHN datasets in Section 6, and show the advantage of hybrid clipping and twice sampling with much sharpened noise bound. Even in these small-scale examples, we improved the noise variance by almost an order of magnitude compared to that of standard DP-SGD (with only  $l_{2}$ -norm clipping and input-wise sampling) under the same setup. Consequently, our results allow running DP-SGD in low sampling rates but with competitive performance as that from state-of-the-art empirical results in [10], which implements nearly full-batch gradient descent after extensive fine-tuning. Our method thus provides a significant efficiency advantage. We discuss related works in Section 7. We conclude and discuss the limitations of hybrid clipping in Section 8. Fig. 1 illustrates the paper organization. Additional discussions on the construction of clipping for practical black-box machine learning can be found in the full version [42].

# 2 PRELIMINARIES

$(\epsilon, \delta)$ -DP and Rényi-DP (RDP): We first formally define the two widely studied and applied DP variants and show their relationship.

Definition 2.1 (Differential Privacy [33]). Given a universe  $\mathcal{X}^*$ , we say that two datasets  $X, X' \subseteq \mathcal{X}^*$  are adjacent, denoted as  $X \sim X'$  if  $X = X' \cup x$  or  $X' = X \cup x$  for some additional datapoint  $x \in \mathcal{X}$ . A randomized algorithm  $\mathcal{M}$  is said to be  $(\epsilon, \delta)$ -differentially-private (DP) if for any pair of adjacent datasets  $X, X'$  and any event set  $O$  in the output domain of  $\mathcal{M}$ , it holds that

$$
\mathbb {P} (\mathcal {M} (X) \in O) \leq e ^ {\epsilon} \cdot \mathbb {P} (\mathcal {M} (X ^ {\prime}) \in O) + \delta .
$$

Definition 2.2 (Rényi Differential Privacy [32]). A randomized algorithm  $\mathcal{M}$  satisfies  $(\alpha, \epsilon(\alpha))$ -Rényi Differential Privacy (RDP),  $\alpha > 1$ , if for any pair of adjacent datasets  $X \sim X'$ ,  $\mathrm{D}_{\alpha}(\mathbb{P}_{\mathcal{M}(X)} \| \mathbb{P}_{\mathcal{M}(X')}) \leq \epsilon(\alpha)$ . Here,  $\mathbb{P}_{\mathcal{M}(X)}$  and  $\mathbb{P}_{\mathcal{M}(X')}$  represent the distributions of  $\mathcal{M}(X)$  and  $\mathcal{M}(X')$ , respectively, and

$$
\mathrm {D} _ {\alpha} (\mathrm {P} \| \mathrm {Q}) = \frac {1}{\alpha - 1} \log \int \mathrm {q} (o) \left(\frac {\mathrm {p} (o)}{\mathrm {q} (o)}\right) ^ {\alpha} d o, \tag {1}
$$

represents  $\alpha$ -Renyi Divergence between two distributions P and Q whose density functions are p and q, respectively.

RDP can be used to elegantly handle the composition of privacy leakage. The conversion from RDP to  $(\epsilon, \delta)$ -DP is characterized in the following lemma.

LEMMA 2.3 (ADVANCED COMPOSITION VIA RDP AND CONVERSION [32]). For any  $\alpha > 1$  and  $\epsilon > 0$ , the class of  $(\alpha, \epsilon(\alpha))$ -RDP mechanisms satisfies  $(\tilde{\epsilon}, \tilde{\delta})$ -differential privacy under  $T$ -fold adaptive composition for any  $\tilde{\epsilon}$  and  $\tilde{\delta}$  such that

$$
\tilde {\epsilon} = T \epsilon (\alpha) - \log (\tilde {\delta}) / (\alpha - 1).
$$

For simplicity, in this paper we focus on RDP with integer  $\alpha$ . To randomize a deterministic algorithm  $\mathcal{F}$  to produce the required security parameters, we need to characterize the sensitivity set and especially the dominating sensitivity element(s).

Definition 2.4 (Sensitivity Set). For a deterministic function  $\mathcal{F}$ , its sensitivity set  $S$  is defined as

$$
S = \{s = \mathcal {F} (X) - \mathcal {F} \left(X ^ {\prime}\right): X \sim X ^ {\prime} \},
$$

for any adjacent datasets  $X$  and  $X^{\prime}$

For a given DP definition and a randomization strategy, the dominating sensitivity is the element in  $S$  that causes the maximal privacy loss. In RDP, if the sensitivity set is an  $l_{2}$ -norm ball of radius  $c_{2}$ , the Gaussian mechanism via adding isotropic noise from  $\mathcal{N}(0, \sigma^{2} \cdot I)$  is known to produce  $(\alpha, \alpha c_{2}^{2} / (2\sigma^{2}))$ -RDP [32]. In the following, we formally define the clipping operator, essentially a projection.

Definition 2.5 (Clipping). For any vector  $\pmb{v}$  and any given set  $S$ , a clipping operator  $\mathcal{CP}$  on  $\pmb{v}$  with respect to  $S$  and a distance metric  $\rho$  is defined as  $\mathcal{CP}(\pmb{v}, S, \rho) = \arg \inf_{s \in S} \rho(\pmb{v}, s)$ .

In this paper, the selection of  $\rho$  is not our main focus, since we basically assume via clipping, the clipped output is within some given set  $S$ . Thus, we will often use  $\mathcal{CP}(\cdot)$  to denote some generic clipping operator. In particular, for the classic  $l_{2}$ -norm clipping with parameter  $c_{2}$ , it can be defined as  $\mathcal{CP}(v, c_{2}) = v \cdot \min \{1, \frac{c_{2}}{\|\pmb{v}\|_{2}}\}$ , i.e., a projection to an  $l_{2}$ -ball  $\mathcal{B}_{2}$  of radius  $c_{2}$  under  $\|\cdot\|_{2}$  metric distance, where we use  $\|\cdot\|_{p}$  to denote the  $l_{p}$ -norm.

DP-SGD and Private Machine Learning: In a supervised machine learning task, we are given a dataset  $\{(x_{i},y_{i}), i = 1,2,\dots ,n\}$ , where  $x_{i}$  and  $y_{i}$  represents feature and label, respectively, and a model  $M(x,w)$  with parameter  $w$  to learn. The objective optimization problem is

$$
\min  _ {w} f (w) = \frac {1}{n} \cdot \sum_ {i = 1} ^ {n} l (M (w, x _ {i}), y _ {i}),
$$

where  $l(\cdot, \cdot)$  is some loss function. DP-SGD can be described as follows. At the  $t$ -th iteration, with previous iterate  $w^{(t-1)}$ , we implement input-wise Poisson sampling with parameter  $q$  to select a batch  $S^{(t)}$  of samples from the entire set. For each sample  $(x_i, y_i)$ , we calculate the per-sample gradient  $\nabla l(\mathcal{N}(w, x_i), y_i)$ . To ensure bounded sensitivity, most existing DP-SGD works usually adopt  $l_2$ -norm clipping and given some stepsize  $\eta$ , a noisy SGD is implemented as

$$
w ^ {(t)} = w ^ {(t - 1)} - \eta \left(\sum_ {\left(x _ {i}, y _ {i}\right) \in S ^ {(t)}} C \mathcal {P} \left(\nabla l \left(\mathcal {N} \left(w, x _ {i}\right), y _ {i}\right)\right) + e ^ {(t)}\right), \tag {2}
$$

where  $e^{(t)}$  is some Gaussian noise. Running for  $T$  iterations with a total privacy budget  $(\epsilon, \delta)$ , one may select  $e^{(t)} \sim \mathcal{N}(0, \sigma^2 \cdot I_d)$  where  $\sigma = O(\sqrt{Td\log(1 / \delta)} / \epsilon)$  by the composition bound [1].

# 3 A WARM-UP: GEOMETRY OF PRACTICAL HIGH-DIMENSIONAL DATA

Before formally presenting our results, we aim to provide more intuition about the geometry of practical high-dimensional data. Two examples are presented: one involving biometric gene data and the other focusing on the gradients of a neural network, which serve as a fundamental component in deep learning. In each example, we divide the entire dataset into two equal parts. One half of the samples is considered public, while the other half is assumed private. It is worth mentioning that this setup is designed to model the scenarios where one has access to public data or possesses prior knowledge about the sensitive data to process. The goal is to construct efficient clipping methods that can accurately represent the processed output distribution. At this stage, we do not consider the privacy implications.

Another critical motivation behind these experiments is to evaluate the performance of classic dimension-reduction clipping methods, such as sparsification [29], [46], [48] (preserving only significant coordinates) or low-rank embedding [45] (projection to a subspace). From a theoretical perspective, these strategies can artificially alleviate the curse of dimensionality, as the scale of noise is now determined by the Hamming weight after sparsification or the rank of embedding. However, their corresponding clipping bias remains largely unclear in practice. In particular, if these approaches fail to capture practical output distributions, one crucial question we have to answer is: what other features can we reliably learn (from public data) to design improved clipping techniques?

# 3.1 Biometric Gene Data

We adopt the Gene Expression Cancer RNA-Seq Dataset from the UCI Machine Learning Repository<sup>3</sup>, which contains 800 samples, each of dimension  $d = 20,531$ . As mentioned above, we evenly split the data into two parts and each sample is normalized to 1 in  $l_{2}$ -norm. For private data, in Fig. 2(a), we plot the absolute value of coordinate-wise coefficient of variation, which is the ratio between the standard deviation and the mean of each coordinate. Higher coefficient of variation suggests greater dispersion. We can see that the individual private sample is of heavy diversity and most coordinates bear large dispersion.

We then compute the average of the magnitude of each coordinate from public samples as a measurement of significance, and sort their indices in a descending order of the significance score. In Fig. 2(b), we consider a sparsification method where we only preserve the first  $\beta \%$  coordinates of largest significance for each private sample. The x-axis represents the quantile  $\beta \%$  and the y-axis records the average of the  $l_{2}$ -norm of the residual component. Here, we define the residual component as the remaining  $(1 - \beta \%)$  less significant coordinates. Still, such approximation error does not drop sharply as  $\beta$  increases, which means that the data distribution does not enjoy a strongly concentrated sparsity.

We then consider implementing more involved Principal Component Analysis (PCA) [2] on the public data. In Fig. 2(c), we consider projecting each private sample to the principal subspace spanned by the eigenvectors of the  $k$  largest eigenvalues from public data. The x-axis represents the  $k$  for  $k = 1,2,\dots ,400$ , given that we only have 400 public samples, and the y-axis records the  $l_{2}$ -norm of the residual component. Compared to Fig. 2(b), low-rank embedding produces a better approximation. However, the residual remains as a non-negligible component. Finally, we record the mean and the variance of the  $l_{2}$ -norm of private samples' projection into the  $k$ -th principal space (spanned by the largest  $k$  eigenvectors), for  $k = 1,2,\dots ,400$ , in Fig. 2(d), and per-sample  $l_{\infty}$ -norm in Fig. 2(e). Interestingly, the  $l_{2}$ -norm of the main components is a much more stable statistic, whose standard deviation is only about 0.015. Moreover, it is noted that the  $l_{\infty}$ -norm is much smaller than the  $l_{2}$ -norm and actually mostly smaller than 0.02. This is not surprising, given our observation in Fig. 2(b). The data is not of strong sparsity and its power is shared by many coordinates.

# 3.2 Stochastic Gradient in Deep Learning

We further study the stochastic gradient of ResNet22 [22] on CIFAR10 [26], a benchmark dataset for an object recognition task in image processing. The number of parameters in ResNet22 is 291, 898 which is also the dimension  $d$  of the gradient. We select 2,000 samples from the CIFAR10 set and similarly split them into the public and private subsets, each of 1,000 samples. We run gradient descent using the private samples and record the private per-sample gradients in the 100th iteration, where the gradient descent has already entered a stable convergence phase. We also evaluate the gradients of the public data at the same iteration. The 2,000 private and public per-sample gradients are clipped to 1 in  $l_{2}$ -norm. We conduct the same experiments as described in Section 3.1 and the results are shown in Fig. 3. In this more complicated and higher-dimensional example, the dispersion of per-sample gradients is even more significant with a larger residue component in both sparsification and low-rank approximation. However, stochastic gradient also shares very similar properties to gene data, where from Fig. 3(d,e), the norm of the principal component is stable with standard deviation of about 0.08 and mostly the per-sample gradient's  $l_{\infty}$ -norm is smaller than 0.1. This suggests that putting an additional  $l_{\infty}$ -norm with parameter  $c_{\infty} \geq 0.1$  on already clipped per-sample gradient in  $l_{2}$ -norm to 1 generally does not cause any change to utility loss.

# 3.3 A Short Summary

In some simpler cases where the data is concentrated, and of strong sparsity or largely distributed in some low-rank space, artificial sparsification or low-rank embedding could significantly mitigate the dimensionality curse even using the current noise mechanism by post-processing projection. Here, we have to stress that the concentration requirement is because, in most applications of DP, we need to clip each individual rather than an aggregation. Thus, even if populationally the data distribution has desired properties, we may still not guarantee good approximation for each individual with a large clipping error [43], and let along the scenario of heavy-tailed data distribution [23, 40]. The two examples presented above are cases where simple sparsification or low-rank embedding lead to large bias. However, such failure also has two very interesting

and meaningful implications that open up a new possibility: we can still learn from the fact that the distribution is neither sparse nor low-rank concentrated, and construct useful clipping!

First, weaker sparsity suggests that the data is more randomly distributed across the entire space. Thus, in general, we may expect a small  $l_{\infty}$ -norm given that the data does not concentrate on few coordinates. Second, though having high variance, the norm of the component of each sample projected in some subspace is an aggregated statistic, which is usually more stable when the rank of the subspace is larger. More importantly, from Fig. 2(c) and Fig. 3(c), though the residue component is in a heavy tail which decays slowly, the scale of data in different subspaces is not uniform or identical. Therefore, with the consideration of both clipping bias and distribution geometry, a more smooth clipping method is to split the whole  $d$ -dimensional space into multiple (relatively large) subspaces/blocks and assign different clipping budgets to each of them. Besides, an additional proper  $l_{\infty}$ -norm clipping can be implemented afterwards, which is mostly free of making changes to the output.

Compared to clipping simply by  $l_{2}$ -norm, the above-mentioned hybrid clipping puts more restriction on the produced sensitivity set. Intuitively, we should expect better utility-privacy tradeoff compared to the case where we only know the worst-case  $l_{2}$ -norm. However, construction of randomization to reflect such sensitivity restriction is non-trivial. The classic Gaussian mechanism injects noise only determined by the worst-case  $l_{2}$ -norm or alternatively one may separately apply the Gaussian mechanism to each subspace and derive an upper bound of privacy loss via composition [45]. Unfortunately, as we will show in Section 4, this strategy could be far from optimal. Moreover, a more complicated restriction like  $l_{\infty}$ -norm cannot be captured in such a manner. We will provide more intuition through examples and Fig. 6 in Section 6. The goal of the remainder of this paper is to study the non-asymptotically optimal Gaussian noise for a wide class of sensitivity sets and accordingly construct proper randomness to fit the high-dimensional geometry we observe here.

# 4 SENSITIVITY GEOMETRY AND OPTIMAL GAUSSIAN NOISE

Before proceeding, we first formally define the problem of optimal Gaussian noise in terms of minimal variance in the context of RDP. Given a deterministic processing function  $\mathcal{F}$  and its corresponding sensitivity set  $S\subset \mathcal{R}^d$  , we set out to determine a  $d$  -dimensional multivariate Gaussian noise  $\pmb {e}\sim \mathcal{N}(\pmb {0},\Sigma_0)$  , where  $\Sigma_0$  is a  $d\times d$  covariance matrix, satisfying

$$
\inf  _ {\Sigma_ {0}} \operatorname {T r} \left(\Sigma_ {0}\right) \text {s . t .} \sup  _ {s \in S} \mathcal {D} _ {\alpha} \left(\mathcal {N} \left(\boldsymbol {0}, \Sigma_ {0}\right) \| \mathcal {N} (s, \Sigma_ {0})\right) \leq \epsilon (\alpha), \tag {3}
$$

for a required  $(\alpha, \epsilon(\alpha))$ -RDP guarantee. Since the covariance matrix  $\Sigma$  must be (semi) positive definite, its singular value decomposition (SVD) can be expressed as  $\Sigma_0 = U\Sigma U^T$  where  $U$  is some unitary matrix formed by its eigenvectors and  $\Sigma = \mathrm{Diag}\left(\sigma_1^2, \sigma_2^2, \dots, \sigma_d^2\right)$  is a diagonal matrix. Thus, the objective we want to minimize is  $\mathbb{E}\|\boldsymbol{e}\|^2 = \mathrm{Tr}(\Sigma_0) = \mathrm{Tr}(\Sigma)$ , the trace of  $\Sigma$ . The second inequality in (3) captures the constraint to produce an  $(\alpha, \epsilon(\alpha))$ -RDP. Recall Definition 2.2,  $(\alpha, \epsilon(\alpha))$ -RDP is equivalent to saying that for arbitrary two adjacent datasets  $X$  and  $X'$ ,  $\mathcal{D}_{\alpha}\left(\mathcal{N}(\mathcal{F}(X), \Sigma_0)\right)\| \mathcal{N}(\mathcal{F}(X'), \Sigma_0)$

![](images/8fa7fa36b557ba785988d90a280287e3167ca38771f1c72b1a219171976cbdbd.jpg)  
(a) Coordinate-wise Coefficient of Variation

![](images/942b61f79caba017851682df86252d03c3c21df4f3ff4a6eed899b1d92c6f0ea.jpg)  
(b) Sparsification

![](images/852db3a481062ca81492f503692b853c1a2ec53d40bb1bbf36f0545eeb656e66.jpg)  
(c) Low-rank Embedding

![](images/db88739d641fa60883014bd78e636f75e9e6aeb4f5e59e97e3d26626dd9dd9bb.jpg)  
(d)  $l_{2}$  Norm of Principal Component

![](images/8397fa4339dcb2c71a060c3c285c986dc6fa85ce0058ca01c355df9f8d6a7ab2.jpg)  
(e)  $l_{\infty}$  Norm

![](images/6251bc38a6993fad65a73cb5632b135d19873d69ed5df42fb643d1aaf0f76ee4.jpg)  
Figure 2: Statistics of High-dimensional Gene Data with Sparsification and Low-rank Approximation

![](images/4581d03a287924f09a6e39aab93d3c8b9dfd4ec05c2131e680d4ac678943692b.jpg)  
(a) Coordinate-wise Coefficient of Variation  
(b) Sparsification

![](images/fe768eb30e758c14f5cc38c895d63f7350bbdd20cf4a179dc2ccff7c5e95230d.jpg)  
(c) Low-rank Embedding

![](images/96d021cf2fba94f69310ec26acb9903d8fceb4fbd4ef0751c14aefd2f013217a.jpg)  
Figure 3: Statistics of Per-sample Gradient of ResNet22 on CIFAR 10 with Sparsification and Low-rank Approximation  
(d)  $l_{2}$  Norm of Principal Component

![](images/6c79b1f24431dfe38efede77437426927ee9e7353a032c8b5b32a91f28c41c07.jpg)  
(e)  $l_{\infty}$  Norm

$\epsilon (\alpha)$  .By the translation invariance of Renyi divergence,

$$
\begin{array}{l} \mathcal {D} _ {\alpha} \left(\mathcal {N} \left(\mathcal {F} (X), \Sigma_ {0}\right) \| \mathcal {N} \left(\mathcal {F} \left(X ^ {\prime}\right), \Sigma_ {0}\right)\right) \\ = \mathcal {D} _ {\alpha} \left(\mathcal {N} \left(\boldsymbol {0}, \Sigma_ {0}\right) \| \mathcal {N} \left(\mathcal {F} \left(X ^ {\prime}\right) - \mathcal {F} (X), \Sigma_ {0}\right)\right), \\ \end{array}
$$

where a uniform shift on the distributions by  $-\mathcal{F}(X)$  does not change the divergence. Thus, the RDP definition can be transformed to the version in (3) via the worst case on the sensitivity set  $S$ . The  $\alpha$ -Renyi divergence between two multivariate Gaussians indeed has a closed form [39] and (3) can be rewritten as

$$
\begin{array}{l} \inf_ {U, \Sigma = \operatorname {D i a g} \{\sigma_ {1} ^ {2}, \dots , \sigma_ {d} ^ {2} \}} \sum_ {l = 1} ^ {d} \sigma_ {l} ^ {2}, \\ \text{s.t.}\sup_{s\in \mathbb{S}}\frac{\alpha}{2}\cdot sU\cdot \Sigma^{-1}\cdot (sU)^{T}\leq \epsilon (\alpha). \\ \end{array}
$$

Therefore, for fixed privacy guarantee  $(\alpha, \epsilon(\alpha))$ , determining the minimal noise is equivalent to finding a unitary transform matrix  $U$  such that the  $\alpha$ -Rényi divergence is minimal conditioned on the noise's variance being 1, i.e.,  $\sum_{l=1}^{d} \sigma_l^2 = 1$ . This can be formally stated as a min-max problem as follows,

$$
\begin{array}{l} \inf  _ {U, \sigma} \mathcal {L} (U, \sigma , \mathrm {S}) = \inf  _ {U, \sigma} \sup  _ {s \in \mathrm {S}} s U \cdot \Sigma^ {- 1} \cdot (s U) ^ {T}, \\ \text {s . t .} \sum_ {l = 1} ^ {d} \sigma_ {l} ^ {2} = 1, \tag {4} \\ \end{array}
$$

where  $\sigma = (\sigma_{1},\dots ,\sigma_{d})$ . In the following, we will use  $\mathcal{L}(U,\sigma,S) = \sup_{s\in S}sU\cdot \Sigma^{-1}\cdot (sU)^T = \sup_{s\in S}sU\cdot \mathrm{Diag}\{\sigma_1^{-2},\dots ,\sigma_d^{-2}\} \cdot (sU)^T$  to represent the target privacy loss function. Below, we will present two sets of results to answer the above min-max problem for a broad class of sensitivity sets, which characterize the optimal noise for most commonly-used clipping methods.

# 4.1 Symmetric Sensitivity Set

We first consider the scenario where the sensitivity set  $S$  satisfies certain symmetry properties, formally defined as follows.

Definition 4.1 (Sign Invariance). A set  $S$  satisfies sign invariance if for any  $(z_1, \dots, z_d) \in \{-1, 1\}^d$  and any  $s = (s_1, \dots, s_d) \in S$ ,  $(z_1 s_1, \dots, z_d s_d)$  is also in  $S$ .

Definition 4.2 (Permutation Invariance). A set  $S$  satisfies permutation invariance if for any permutation  $\pi$  over  $\{1, 2, \dots, d\}$  and any  $s = (s_1, \dots, s_d) \in S$ ,  $(s_{\pi(1)}, \dots, s_{\pi(d)})$  is also in  $S$ .

Definitions 4.1 and 4.2 basically say that for any element  $s \in S$ , when we arbitrarily change the sign of, or permute its coordinates, the resultant element is still within  $S$ . The following theorem shows that if  $S$  satisfies Definitions 4.1 and 4.2, then for any selection of unitary matrix  $U$ , the inf  $\sigma \mathcal{L}(U, \sigma, S)$  is identical, and the isotropic Gaussian is already the optimal.

THEOREM 4.3 (OPTIMAL NOISE FOR SYMMETRIC S). If the sensitivity set  $S$  is invariant to sign and permutation as defined in Definitions 4.1 and 4.2, conditional on  $\sum_{i=1}^{d} \sigma_i^2 = 1$ , the optimal privacy loss is achieved when we select  $\sigma_1 = \sigma_2 = \dots = \sigma_d = 1/\sqrt{d}$  and is independent of the selection of  $U$ .

Theorem 4.3 is a negative result: for symmetric S, the curse of dimensionality is tight. Due to the invariance to  $U$ , we simply select  $U = I_d$  to be the identity matrix, and  $\sigma_1 = \sigma_2 = \dots = \sigma_d$  is identical to  $\sigma_0$ , then

$$
\mathcal {L} (U, \sigma , S) = \sup  _ {s \in S} \frac {\| s \| _ {2} ^ {2}}{\sigma_ {0} ^ {2}},
$$

and thus the minimal variance of noise  $\pmb{e}$  is just  $\sigma_0^2 d$  and  $\sigma_0$  is only determined by the worst-case  $l_{2}$ -norm of the elements in S.

An immediate corollary from Theorem 4.3 is that if we use a mixture of  $m$  kinds of  $l_{p}$ -norm clippings of parameters  $\left((p_1, c_{p_1}), \dots, \right.$

$(p_m, c_{p_m})$ , respectively, and the resultant set  $S$  is in a form

$$
\mathsf {S} = \cap_ {j = 1} ^ {m} \{\boldsymbol {s} \mid \| \boldsymbol {s} \| _ {p _ {j}} \leq c _ {p _ {j}} \},
$$

which is the intersection of  $m$  many  $l_{p_j}$  balls of radius  $c_{p_j}$ , respectively, then it is not hard to verify that such S is also invariant to sign and permutation. Thus, the optimal strategy, formalized by Corollary 4.4, is still to add isotropic noise where the deviation of each coordinate is proportional to the maximal of the largest  $l_2$ -norm in the set.

COROLLARY 4.4 (OPTIMAL NOISE FOR MIXTURE  $l_{p}$ -NORM CLIPPING). If  $S = \cap_{j=1}^{m} \{ s \mid \|s\|_{p_{j}} \leq c_{p_{j}} \}$ , where  $p_{j}$  and  $c_{p_{j}}$  are positive real numbers for  $j = 1,2,\dots,m$ , then the optimal Gaussian noise to achieve arbitrary required  $(\alpha, \epsilon(\alpha))$ -RDP is in an isotropic form  $\mathcal{N}(\mathbf{0}, \sigma_{0} \cdot I_{d})$ , where there exists some constant  $b_{0}$  determined by  $\alpha$  and  $\epsilon(\alpha)$  such that

$$
\sigma_ {0} = b _ {0} \cdot \max  _ {\boldsymbol {s}} \{\| \boldsymbol {s} \| _ {2} \mid \forall j \in \{1, 2, \dots , m \}, \| \boldsymbol {s} \| _ {p _ {j}} \leq c _ {p _ {j}} \}.
$$

Thus, still as a negative result, from Corollary 4.4, Gaussian noise cannot capture the gain from the additional  $l_{\infty}$ -norm restriction (discussed in Section 3), unless it becomes trivial to decrease the global  $l_{2}$ -norm bound of S. In Section 5, we will show how to address this problem and utilize the  $l_{\infty}$ -norm using different methods and randomization.

# 4.2 Hypercube Sensitivity Set

Given the negative results on symmetric S and the observation from Section 3 where, in general, for learnable high-dimensional distribution, the power of S will not be uniform across the entire space, we are motivated to consider the asymmetric case. We consider the following scenario that, on some set of orthogonal unit basis vectors  $\boldsymbol{u}_1, \boldsymbol{u}_2, \dots, \boldsymbol{u}_d$ , where  $\boldsymbol{u}_l \in \mathbb{R}^d$ ,  $\| \boldsymbol{u}_l \|_2 = 1$ , for  $l = 1, 2, \dots, d$ , S is a hypercube in a form

$$
S = \left\{\boldsymbol {s} = \sum_ {l = 1} ^ {d} v _ {l} \boldsymbol {u} _ {l}: v _ {l} \in \left[ - V _ {l}, V _ {l} \right], l = 1, 2, \dots , d \right\}. \tag {5}
$$

In other words, the projection of S along any base  $u_{l}$  is an interval  $[-V_{l}, V_{l}]$  for some non-negative constant  $V_{l}$ , and  $l = 1, 2, \dots, d$ . Interestingly, we will prove in the following theorem that the scale of the optimal noise does not need to be explicitly dependent on either the dimension  $d$  or the rank (the number of non-zero  $V_{l}$ ).

THEOREM 4.5 (OPTIMAL NOISE FOR HYPERCUBE). If  $S$  is a hypercube defined in (5), then the optimal privacy loss is achieved when we select  $U = (\pmb{u}_1, \dots, \pmb{u}_d)$  and select  $\sigma = (\sigma_1, \dots, \sigma_d)$  such that  $\sigma_l = \sqrt{\frac{V_l}{\sum_{j=1}^d V_j}}$ . Or equivalently, to achieve required  $(\alpha, \epsilon(\alpha))$ -RDP, there exists some constant  $b_0$  such that for the optimal noise  $\pmb{e}$ ,  $\sigma_l = b_0 \cdot \sqrt{V_l \cdot \sum_{j=1}^d V_j}$  and  $\mathbb{E}[\| \pmb{e} \|^2] = b_0^2 \cdot (\sum_{l=1}^d V_l)^2$ .

Theorem 4.5 states that if we know  $S$  is a hypercube under some basis, then to produce the optimal Gaussian noise, we should also select the unitary  $U$  formed by the exact basis and add noise of variance  $\sigma_l^2$  along  $\boldsymbol{u}_l$  proportional to  $V_{l}$ . Thus, the optimal noise scale  $\mathbb{E}[\| \boldsymbol {e}\| ]$  is determined by the  $l_{1}$ -norm of the vector  $(V_{1},V_{2},\dots ,V_{l})$ , i.e., the sum of side lengths of the hypercube. If its  $l_{1}$ -norm is constant, then we only need to add constant noise independent of the dimension  $d$  or the rank. This is an elegant example where noise

fits the geometry and we only add the necessary amount to each direction. Simply using an isotropic noise could be far from optimal.

With Theorem 4.5, we can also show the optimal noise for hybrid clipping, where we assign different clipping budgets to  $m$  orthogonal subspaces. Suppose the  $j$ -th subspace is of rank  $r_j$  and  $\sum_{j=1}^{m} r_j = d$ . For a hybrid clipping, we clip the projection of the release in the  $j$ -th subspace to the  $l_2$ -norm of parameter  $c_{2j}$ . Without loss of generality, we transform S back to the representation with the natural one-hot unit bases, and the produced sensitivity set S is in a form

$$
S = \left\{\boldsymbol {s} = \left(\boldsymbol {s} _ {1}, \boldsymbol {s} _ {2}, \dots , \boldsymbol {s} _ {m}\right) \mid \boldsymbol {s} _ {j} \in \mathbb {R} ^ {d _ {j}} \text {a n d} \| \boldsymbol {s} _ {j} \| _ {2} \leq c _ {2 j} \right\}. \tag {6}
$$

Notice that S is invariant to sign, but it is only invariant to permutation in each subspace (segment). We will show in the following theorem that the optimal noise is to still use the original basis and select  $\sigma_j^2\propto c_{2j} / \sqrt{r_j}$  for all bases in the  $j$  -th subspace. The proof is a combination of Theorems 4.3 and 4.5.

THEOREM 4.6. Given a hybrid clipping with a sensitivity set  $S$  described in (6), the optimal noise is to select  $U$  formed by the same basis and the standard deviation  $\sigma_{j}$  is in a form  $\sigma_{j} = \sqrt{\frac{c_{2j}}{\sqrt{r_{j}}\sum_{l=1}^{m}c_{2l}\sqrt{r_{l}}}}$  for all bases in the  $j$ -th subspaces. Or equivalently, to achieve required  $(\alpha, \epsilon(\alpha))$ -RDP, there exists some constant  $b_{0}$  determined by  $\alpha$  and  $\epsilon(\alpha)$  such that the optimal noise  $\mathbf{e}$  is to add isotropic noise in each subspace with  $\sigma_{j} = b_{0} \cdot \sqrt{\frac{c_{2j}\sum_{l=1}^{m}c_{2l}\sqrt{r_{l}}}{\sqrt{r_{j}}}}$  and  $\mathbb{E}[||\mathbf{e}||^{2}] = b_{0}^{2} \cdot \left( \sum_{l=1}^{m}c_{2l}\sqrt{r_{l}} \right)^{2}$ .

Comparing Theorems 4.5 and 4.6, the hybrid clipping indeed captures a more coarse but generic partition of the entire space. In Theorem 4.5, we specify the power (budget) of the sensitivity set (clipping) along the direction of each basis, which, strictly speaking, represents  $d$  rank-1 subspaces. However, in Theorem 4.6, we only consider  $m$  subsapces (basis subsets) and assign a local  $l_{2}$ -norm bound on each. Thus, Theorem 4.5 is a special case of Theorem 4.6 if we fix  $r_j = 1$ . Moreover, it is not surprising that in Theorem 4.6, the optimal noise bound is still in a weighted average form, which is determined by both the local dimension  $r_j$  and the  $l_{2}$ -norm power  $c_{2j}$ .

We can compare Theorem 4.6 with the standard DP analysis by composition. If we apply the standard Gaussian mechanism to each subspace and upper bound the total privacy loss via composition, then the variance of noise required is  $\Theta(m(\sum_{j=1}^{m} c_{2j}^2 r_j))$ . Let  $c_2 = (c_{21}, \dots, c_{2m})$ , when  $r_1 = \dots = r_m = d/m$  identically, the variance bound from composition is  $\Theta(d\|c_2\|_2^2)$ , while Theorem 4.6 improves it to  $\Theta(d\|c_2\|_1^2/m)$ , reducing by a factor of  $\Theta(m\|c_2\|_2^2/\|c_2\|_1^2)$ . In practical applications, such as the examples in Section 3, the dimension of the residual component space could be large. Suppose  $r_1 = \dots = r_{m-1} = r$  for some constant  $r$  and  $r_m = d - (m-1)r$ , and  $c_{21} = \dots = c_{2m}$  for some constant  $c$ . The variance bound from composition is  $\Theta(mdc^2)$ , while the bound from Theorem 4.6 is  $\Theta(c^2(\sqrt{d - (m-1)r} + (m-1)\sqrt{r})^2)$ , which is  $\Theta(dc^2)$  when  $m = o(d)$ . Theorem 4.6 thus reduces the noise variance bound by a factor  $m$ . As a final remark, the results in Theorem 4.6 can be generalized to arbitrary hybrid clipping once the projection of the sensitivity set  $S$  in each subspace satisfies the symmetry property in Definition 4.1 and Definition 4.2. We assume  $l_2$ -norm clipping in Theorem 4.6 for presentation simplicity.

# 5 TWICE SAMPLING

So far, we have solved the first half of the problem where we showed carefully-constructed optimal Gaussian noise can reflect the desired asymmetric high-dimensional geometry where the sensitivity magnitude varies in different subspaces. However, as Corollary 4.4 suggests, in RDP with the pure Gaussian mechanism, the isotropic Gaussian is already optimal for any mixture of  $l_{p}$ -norm clippings, and the noise scale is only determined by the maximal  $l_{2}$ -norm of the elements in the sensitivity set. Thus, we cannot expect tighter privacy analysis to capture additional, non-trivial  $l_{\infty}$ -norm restrictions (without decreasing the worst-case  $l_{2}$ -norm), unless the randomization is not (purely) Gaussian noise. We are then motivated to consider whether it is possible that, provided extra analyzable randomization beyond only Gaussian noise,  $l_{\infty}$ -norm geometry can be properly reflected. In particular, given that the  $l_{\infty}$ -norm is a coordinate-wise property, can independent sampling across coordinates match the  $l_{\infty}$ -norm geometry and improve Gaussian noise? We will answer the above questions affirmatively with a carefully-designed sampling strategy, termed twice sampling, to address both the privacy and efficiency challenges.

# 5.1 Coordinate-Wise Poisson Sampling

Though sampling seems a promising way to introduce fresh randomness, we notice that a straightforward application of standard privacy amplification results still cannot enjoy the gain from the additional  $l_{\infty}$ -norm constraint. Classic amplification results basically state that for any mechanism  $\mathcal{M}$  satisfying  $(\epsilon, \delta)$ -DP or  $(\alpha, \epsilon(\alpha))$ -RDP,  $\mathcal{M}$  on  $q$ -Poisson sampled data satisfies  $O(q\epsilon, q\delta)$ -DP [27] or  $O(\alpha, q^2\alpha(e^{\epsilon(2)} - 1))$ -RDP [49]. As Corollary 4.4 already gives a negative answer to improving the privacy analysis for the Gaussian mechanism before input sampling, we cannot obtain a better privacy bound compared to existing works on input-wise subsampled Gaussian [33, 49]. To this end, instead of sampling on the input data dimension, we consider coordinate-wise sampling to exploit the  $l_{\infty}$  restriction, a per-coordinate property, and formally describe it as Algorithm 1.

At a high level, Algorithm 1 samples independently for each coordinate of a given function  $\mathcal{F}$ 's outputs. We can imagine a matrix  $Y \in \mathbb{R}^{n \times d}$ , where each row corresponds to a clipped processing on an individual datapoint  $\mathcal{CP}(\mathcal{F}(x_i))$ . Standard mean estimation based on input-level sampling basically works as sampling a subset of the rows of and returning its empirical mean [33]. As a comparison, coordinate-wise sampling independently selects elements in each column of the matrix and returns their empirical mean as an estimation. It is not hard to verify that Algorithm 1 produces an unbiased estimation and the variance of estimation error is the same as that of  $q$ -input-wise sampling, since they share exactly the same marginal distribution in each coordinate. A formal statement is given as follows.

PROPOSITION 5.1 (UNBIASEDNESS AND ESTIMATION VARIANCE). For an arbitrary processing function  $\mathcal{F}$  and an input set  $X = \{x_{1}, x_{2}, \dots, x_{n}\}$ , let  $Y = \{y_{i} = \mathcal{CP}(\mathcal{F}(x_{i})), i = 1, 2, \dots, n\}$  and  $\mu = \frac{1}{n} \cdot \sum_{i=1}^{n} y_{i}$ . Suppose  $\mathbf{o}'$  is the aggregation of a subset of  $Y$  generated by  $q$ -input-wise Poisson sampling and  $\mathbf{o}$  is the output of Algorithm 1 with  $q$ -coordinate-wise sampling, then  $\mathbb{E}[\frac{\mathbf{o}}{nq}] = \mathbb{E}[\frac{\mathbf{o}'}{nq}] = \mu$  and  $\mathbb{E}[\| \frac{\mathbf{o}}{nq} - \mu \|^{2}] = \mathbb{E}[\| \frac{\mathbf{o}'}{nq} - \mu \|^{2}]$ .

In the following theorem, we show coordinate-wise sampling does reflect the additional  $l_{\infty}$ -norm restriction.

THEOREM 5.2 (PRIVACY AMPLIFICATION OF COORDINATE-WISE SAMPLING). In Algorithm 1, if we select a mixture of  $l_{\infty}$ -norm clipping and  $l_{p}$ -norm for some  $p \in (0,2]$ , with parameters  $c_{\infty}$  and  $c_{p}$ , respectively, where  $d_0 \cdot c_{\infty}^p = (c_p)^p$  and  $d_0 \leq d$ , then the dominating sensitivity of Algorithm 1 is in a form

$$
(\underbrace {c _ {\infty} , \cdots , c _ {\infty}} _ {d _ {0}}, \underbrace {0 , \cdots , 0} _ {d - d _ {0}}).
$$

Moreover, the  $(\alpha ,\epsilon (\alpha))$  -RDP of Algorithm 1 has a closed form, where

$$
\epsilon (\alpha) = \frac {d _ {0}}{\alpha - 1} \cdot \log \left((1 - q) ^ {\alpha} + \sum_ {v = 1} ^ {\alpha} \binom {\alpha} {v} (1 - q) ^ {\alpha - v} q ^ {v} e ^ {\frac {v (v - 1) c _ {\infty} ^ {2}}{2 \sigma^ {2}}}\right). \tag {7}
$$

REMARK 5.1. By the proof of Theorem 5.2, for general sensitivity set S of a function  $\mathcal{F}(\cdot)$ , if S is a convex set, then under q-coordinatewise Poisson sampling and the Gaussian mechanism, for RDP the dominating sensitivity must be on the boundary of S. In particular, if S is a polytope, then the dominating sensitivity must be within the vertices of S. Thus, in Theorem 5.2,  $d_0 \cdot c_{\infty}^p = (c_p)^p$  is not necessary and can be relaxed to  $d_0 \cdot c_{\infty}^p + (c')^p = (c_p)^p$ , for some  $c' \in (0, c_{\infty})$ . In this case, for RDP, the dominating sensitivity is instead in a form  $(c_{\infty}, \dots, c_{\infty}, c', 0, \dots, 0)$ .

Theorem 5.2 characterizes the form of dominating sensitivity in a sensitivity set  $S = \{s||s||_p\leq c_p,\| s\|_{\infty}\leq c_{\infty}\}$  in Algorithm 1, when we use a mixture of  $l_{p}$ -norm for  $p\in (0,2]$  and  $l_{\infty}$  clipping on the processing function  $\mathcal{F}$ . Roughly speaking, to achieve the worst-case divergence, the adversary will concentrate their sensitivity budget on a few coordinates and maximize the magnitude of each. When  $d_0\to 1$ ,  $c_{\infty}\rightarrow c_p$  and the  $l_{\infty}$  restriction becomes weaker, (7) reduces to the regular input-wise subsampled Gaussian mechanism with sampling rate  $q$  [33]. The dominating sensitivity turns out to be the one-hot vector. In other words, without the  $l_{\infty}$ -norm restriction, the privacy amplification by coordinate-wise sampling is the same as that of input-wise sampling with the same rate  $q$ .

However, given the additional  $l_{\infty}$ -norm restriction, for example, if we select  $p = 2$ , Theorem 5.2 suggests that not all of the elements on the  $l_{2}$ -norm ball sphere in S behave as the dominating sensitivity, which is the key to render a sharpened privacy guarantee. This does not contradict our previous analysis on the pure Gaussian mechanism, since in Algorithm 1 the distribution of each output coordinate is an independent Gaussian mixture rather than pure Gaussian. In the following theorem, we present a formal quantification on the asymptotic improvement of the privacy analysis by coordinate-wise sampling.

THEOREM 5.3 (ASYMPTOTIC PRIVACY IMPROVEMENT THROUGH COORDINATE-WISE SAMPLING). Under the same setup as Theorem 5.2, let  $\tau = (c_p / \sqrt{2}\sigma)^2$ , then for any sampling rate  $q$ , when  $d_0$  is sufficiently large, the  $(\alpha, \epsilon(\alpha))$ -RDP bound (7) of Algorithm 1 converges to  $\epsilon(\alpha) = \alpha q^2\tau$ . As a comparison, when  $d_0 = 1$ , (7) is equivalent to input-wise subsampled Gaussian mechanism with rate  $q$ . In the regime where  $q$  is small such that  $q < 1/(2\alpha e^{\alpha\tau})$ , then  $\epsilon(\alpha) = \Theta\big(\alpha q^2(e^{\tau} - 1)\big)$ ; when  $\alpha(\alpha - 1)\tau \geq 2$  and  $q$  is relatively large such that  $q \geq 1/(e^{(\alpha - 1)\tau/2})$ , then  $\epsilon(\alpha) = \Omega(\alpha\tau)$ .

Theorem 5.3 provides a tight quantification on the improvement through coordinate-wise sampling when we are allowed to assume sufficiently small, but non-trivial,  $l_{\infty}$ -norm restriction. In Theorem 5.3,  $\tau$  is essentially the  $\epsilon(2)$  of the  $(2, \epsilon(2))$ -RDP bound for the pure Gaussian mechanism. Thus, for a standard  $q$  input-wise subsampled Gaussian mechanism, when  $q$  is sufficiently small, though the produced  $\epsilon$  is still  $\Theta(q^2)$ , Algorithm 1 improves the factor from  $\Theta(e^{\tau} - 1)$  to  $\tau$ , which will be helpful given small noise and large  $\tau$ .

Theorem 5.3 also characterizes an important phenomenon for subsampled Gaussians that, when  $\alpha$  is relatively large, the effect of privacy amplification will diminish, where the security parameter  $\epsilon(\alpha)$  is independent of  $q$ . This is also observed in previous works [41, 49]. This means that  $\epsilon(\alpha)$  in RDP with larger  $\alpha$  will not benefit from sampling and we may not use larger  $\alpha$  to obtain tighter composition results in practice. More details can be found in Fig. 4 in Section 5.3. This is also one of the primary reasons why smaller sampling rate produces worse SNR when provided small noise. As a comparison, coordinate-wise sampling can always provide a tight bound  $\epsilon(\alpha) = \alpha q^2 \tau$  to enjoy the  $q^2$  amplification in any setups with assistance of small enough  $l_{\infty}$ -norm restriction. This brings asymptotic improvement on the converted  $(\epsilon, \delta)$  guarantee produced and could significantly narrow the performance gap using smaller sampling rate as shown later in Section 5.3 and Section 6.

Before the end of this section, we have a final remark on the generalization of Algorithm 1, where coordinate-wise sampling with enhanced privacy can be applied to more generic processing beyond aggregation. In general, for an arbitrary function  $\mathcal{F}$  and a dataset  $X$ , for the  $l$ -th coordinate estimation, we may randomly sample a subset  $J_{l}$  from  $X$  and take  $\mathcal{F}(J_l)(l)$  as the output. The results in Proposition 5.1 and Theorem 5.2 also apply to such a scenario if one can ensure the following sensitivity guarantee: for any selection of  $\bar{J} = (J_1,J_2,\dots ,J_d)$  from arbitrary  $X$  and a differing datapoint  $x$ , the  $d$ -dimensional vector  $(\mathcal{F}(J_1)(1) - \mathcal{F}(J_1\cup x)(1),\dots ,\mathcal{F}(J_d) - \mathcal{F}(J_d\cup x))$  is within the intersection between an  $l_{p}$ -norm  $(p\in (0,2])$  and an  $l_{\infty}$ -norm ball.

# Algorithm 1 Private Aggregation with  $q$ -Coordinate-Wise Poisson (i.i.d.) Sampling

1: Input: A processing function  $\mathcal{F}(\cdot): \mathcal{X}^* \to \mathbb{R}^d$ , a sensitive input set  $X = \{x_1, x_2, \dots, x_n\} \in \mathcal{X}^n$  of  $n$  datapoints, Poisson sampling rate  $q$ , clipping operator  $\mathcal{CP}$  and Gaussian noise variance parameter  $\sigma$ .  
2: Apply  $\mathcal{F}$  on each  $x_{i}$  for  $i = 1,2,\dots ,n$  , and apply  $\mathcal{CP}$  on  $\mathcal{F}(x_i)$  suppose  $y_{i} = \mathcal{CP}(\mathcal{F}(x_{i}))$  
3: for  $l = 1,2,\dots,d$  do  
4: Apply independent Poisson sampling with rate  $q$  on index  $[1:n]$  and obtain an index set  $\mathcal{I}_l = \left\{[1_l],[2_l],\dots ,[B_l]\right\}$ , where  $[\cdot ]$  represents some permutation.  
5: Compute the aggregation of the  $l$ -th coordinate of selected indexes  $\sum_{i\in I_l}y_i(l)$ , and independently generate a noise  $e_l\sim \mathcal{N}(0,\sigma^2)$ .  
6:  $o_l = \sum_{i\in \mathcal{I}(l)}y_i(l) + \mathcal{N}(0,\sigma^2).$  
7: end for  
8: Output:  $\pmb{o} = (o_1, o_2, \dots, o_d)$ .

# Algorithm 2  $(q_{1},q_{2})$  -Twice Poisson Sampling

1: Input: A processing function  $\mathcal{F}(\cdot):\mathcal{X}^*\to \mathbb{R}^d$ , sensitive input set  $X = \{x_{1},x_{2},\dots,x_{n}\} \in \mathcal{X}^{n}$  of  $n$  datapoints, Poisson sampling rates  $q_{1}$  and  $q_{2}$ .  
2: Apply Poisson sampling with rate  $q_{1}$  on index  $[1:n]$  and obtain an index set  $\mathcal{I} = \{[1],[2],\dots ,[B]\}$  of size  $B$ . Let  $X_{\mathcal{I}} = \{x_{[1]},\dots ,x_{[B]}\}$ .  
3: Apply Algorithm 1 with coordinate-wise Poisson sampling with parameter  $q_{2}$  on  $\mathcal{F}$  with respect to  $X_{\mathcal{I}}$

# 5.2 Twice Sampling Algorithm

As shown in the previous section, coordinate-wise Poisson sampling could enable the Gaussian mechanism to benefit from an additional  $l_{\infty}$ -norm sensitivity restriction, which is usually free for high-dimensional tasks. However, it could be inefficient since, in general, preprocessing is required to compute  $\mathcal{F}(x_i)$  for each datapoint  $x_i$  before the sampling. Though in some applications, for example, mean estimation on a given dataset or when the computation of each coordinate of  $\mathcal{F}(x_i)$  is independent, such preprocessing is not necessary and Algorithm 1 can still be implemented in  $O(ndq)$  time. However, deep learning is a negative example, where the gradient computation of a neural network requires back-propagation [8]. Before we can evaluate a single coordinate of a gradient, we need to first calculate the gradients of other parameters in later layers in a sequential manner, which requires  $O(nqd^2)$  time without preprocessing. Thus, in general, Algorithm 1 would take  $O(\max\{nqd^2, nd\})$  time, rather than the ideal  $O(ndq)$  complexity if we adopt a standard  $q$ -input-wise sampling. To tackle this efficiency challenge, we propose an alternative method termed twice sampling formally presented in Algorithm 2.

Twice sampling is a neat composition of input-wise sampling and coordinate-wise sampling. Instead of applying Algorithm 1 on the entire data, we will first apply  $q_{1}$ -Poisson sampling on the dataset to generate a subset, of expected size  $nq_{1}$ , as the input to Algorithm 1. Thus, from an efficiency perspective, twice sampling only takes  $O(nq_{1}d)$  time at most as we only need to preprocess the subset of samples generated from the first round  $q_{1}$ -sampling. It is not hard to verify that, for the marginal distribution of each coordinate, each sample will be selected with probability  $q_{1}q_{2}$ . However, we must stress that twice sampling is not equivalent to an independent coordinate-wise sampling with parameter  $q_{1}q_{2}$ , since now different coordinates become correlated; or they are only independent conditional on the selection from the first round input-wise sampling. Thus, the privacy analysis of twice sampling is non-trivial and more complicated compared to that of Algorithm 1. After a careful study on the Rényi divergence between Gaussian mixture models, we derive a closed-form RDP bound of Algorithm 2, summarized as the following theorem.

THEOREM 5.4 (PRIVACY AMPLIFICATION FROM TWICE SAMPLING). If a data processing function  $\mathcal{F}$  is perturbed with the Gaussian mechanism, and under  $q_{2}$ -coordinate-wise Poisson sampling, it satisfies  $(\alpha_0,\epsilon_0(\alpha_0))$  -RDP for  $\alpha_0 = 2,3,\dots$ , then with twice sampling of parameters  $(q_{1},q_{2})$ , it satisfies  $(\alpha ,\epsilon (\alpha))$  -RDP, where  $\epsilon (\alpha)$  is in a form

$$
\epsilon (\alpha) = \frac {\log \left((1 - q _ {1}) ^ {\alpha} + \sum_ {v = 1} ^ {\alpha} \binom {\alpha} {v} (1 - q _ {1}) ^ {\alpha - v} q _ {1} ^ {v} e ^ {(v - 1) \epsilon_ {0} (v)}\right)}{\alpha - 1}. \tag {8}
$$

In Theorem 5.4, the two sampling parameters  $(q_{1}, q_{2})$  both affect the final privacy bound (8) produced, where, on one hand, (8) straightforwardly decreases as the input-wise sampling rate  $q_{1}$  decreases; meanwhile, the coordinate-wise sampling rate  $q_{2}$  also has an implicit influence on (8), captured by  $\epsilon_{0}(v)$ . It is noted that we assume the objective processing function  $\mathcal{F}$  satisfies  $(\alpha_{0}, \epsilon_{0}(\alpha_{0}))$ -RDP with  $q_{2}$ -coordinate-wise sampling only. The  $(\alpha_{0}, \epsilon_{0}(\alpha_{0}))$ -RDP is captured by Theorem 5.2 and, in the same setup, a smaller  $q_{2}$  also leads to a smaller  $\epsilon_{0}(\alpha_{0})$ , and thus smaller  $\epsilon(\alpha)$  in (8).

From Theorem 5.4, there are two steps to calculate concrete RDP parameters of twice sampling. First, via (7) in Theorem 5.2, we can determine the RDP parameters  $(\alpha_0,\epsilon (\alpha_0))$  given different  $\alpha_0$  for a coordinate-wise sampling of rate  $q_{2}$ . Second, plugging those numbers into (8) in Theorem 5.4 will produce the final RDP bound. Comparing Theorem 5.2 with Theorem 5.4, we have several comments. On one hand, twice sampling is a tradeoff between efficiency and privacy. As mentioned before, though marginally the distribution of each coordinate of  $(q_{1},q_{2})$ -twice sampling is equivalent to that of  $q_{1}q_{2}$  coordinate-wise sampling, the privacy enhancement of twice sampling is weaker. In (7), if we select  $q = q_{1}q_{2}$ , we will obtain a smaller  $\epsilon (\alpha)$  bound compared to that in (8). This is not surprising, as in twice sampling we put more restriction on the sampling randomness, where coordinate-wise sampling is only implemented on subsampled data rather than the entire set, and thus less privacy amplification is produced. But it is worthwhile to note that for both cases, Algorithm 1 and Algorithm 2 indeed asymptotically achieve the same amplification. We present a formal statement as follows.

COROLLARY 5.5 (ASYMPTOTIC PRIVACY IMPROVEMENT FROM TWICE SAMPLING). For  $(q_{1}, q_{2})$ -twice sampling Algorithm 2 with a mixture of  $f l_{p}$ -norm  $(p \in (0, 2])$  and  $l_{\infty}$ -norm clipping as described in Theorem 5.3, if  $d_{0}$  is sufficiently large, then Algorithm 2 satisfies  $(\alpha, \epsilon(\alpha))$ -RDP where  $\epsilon(\alpha)$  equals

$$
\frac {\log \left((1 - q _ {1}) ^ {\alpha} + \sum_ {v = 1} ^ {\alpha} \binom {\alpha} {v} (1 - q _ {1}) ^ {\alpha - v} q _ {1} ^ {v} e ^ {v (v - 1) q _ {2} ^ {2} \tau}\right)}{\alpha - 1},
$$

where  $\tau = (c_p / \sqrt{2}\sigma)^2$ . When  $q_{1}$  and  $q_{2}$  are sufficiently small,  $\epsilon (\alpha) = O(\alpha (q_1q_2)^2\tau)$ .

Thus, in general, a smaller  $q_{2}$  selected will narrow down the gap between the privacy guarantee from coordinate-wise sampling with rate  $q = q_{1}q_{2}$  and twice sampling with  $(q_{1},q_{2})$ . As a tradeoff, for a fixed  $q$ , a smaller  $q_{2}$  implies a larger  $q_{1}$  and the time complexity  $O(nq_{1}d)$  of twice sampling increases. Fortunately, as shown below, in practice, the gap is not big where we only need to pay a small overhead for a significant privacy enhancement.

# 5.3 Simulation on Privacy Amplification

In the following, we provide simulations on the privacy guarantees produced by an input-wise sampling with  $q = 0.005$ , coordinate-wise sampling with  $q = 0.005$  and twice sampling  $q = q_{1}q_{2} = 0.005$  for  $q_{2} \in \{1/2, 1/3, 1/4\}$ , combined with the Gaussian mechanism. In Fig. 4, we consider a mixture clipping of  $l_{2}$ -norm with fixed  $c_{2} = 1$  and  $l_{\infty}$ -norm with parameter  $c_{\infty} = 1/\sqrt{d_{0}}$  for  $d_{0}$  varying from \{16, 64, 256\}. In each subfigure of Fig 4, the x-axis is the standard deviation  $\sigma$  of the injected Gaussian noise. The y-axis shows

$\log (\epsilon (\alpha))$ . In Fig. 4 (a-c), we select  $\alpha = 4$  while in Fig. 4 (d-f), where we select  $\alpha = 8$ . We have the following important observation which also supports our theory in Theorems 5.2-5.4.

First, it is noted that there is a critical point: when  $\sigma$  is smaller than some critical point,  $\epsilon (\alpha)$  is close to  $\alpha /(2\sigma^2)$ , the  $\alpha$ -th order of RDP of the pure Gaussian mechanism, independent of  $q$ , as analyzed in Theorem 5.3; when  $\sigma$  is larger than this critical point,  $\epsilon (\alpha)$  quickly converges to  $\Theta (q^2)$ . This is true for any of the sampling methods. But it should be noted that, given larger  $d_0$  and consequently smaller  $c_{\infty}$ , or smaller  $\alpha$ , this critical point will also be smaller. One can compare the lines of the same color in Fig. 4. This matches the results of Theorem 5.3 and when  $d_0\rightarrow \infty$ , the critical point will approach 0, and twice (coordinate-wise) sampling can always enjoy  $\Theta (q^2)$  amplification.

Second, once twice sampling has passed the turning point, the difference between the privacy bound of coordinate-wise sampling and twice sampling is much smaller and also more insensitive to the selection of  $d_0$  and  $q_2$ . Indeed, to produce practical security parameters, the difference is almost negligible when  $d_0 \geq 50$  and  $q_2 \leq 0.5$ . When  $q_2 = 0.5$ , we only need to double the number of subsampled data to preprocess  $2q_1n$  samples in expectation.

To provide more intuition about the improvement, in Fig. 5, we convert the RDP bound under  $T = 10,000$  composition to  $(\epsilon, \delta)$  using Lemma 2.3. We select  $\delta = 10^{-5}$  and the y-axis of Fig. 5 is  $\log(\epsilon)$  rather than  $\epsilon$  to illustrate an asymptotic improvement on the exponent. This captures the scenario where we apply a DP-SGD of sampling rate  $q = 0.005$  for  $T = 10,000$  iterations. From Fig. 5(b), we achieve  $\epsilon = 8$  by applying twice sampling with rates  $(q_1 = 0.01, q_2 = 1/2)$  and  $(q_1 = 0.015, q_2 = 1/3)$ . While under  $q = 0.005$ , input-wise sampling can only provide a nonmeaningful/weak guarantee  $\epsilon = 30.4$  and  $\epsilon = 88.5$ , respectively. In general, such improvement will be more significant as the sampling rate  $q$  gets smaller. In both Algorithm 1 or Algorithm 2, when  $q \to 1$ , the effect of sampling diminishes and the corresponding RDP analysis is closer to the case studied in previous section with the pure Gaussian mechanism, restricted by our negative results on possible improvement. In contrast, when  $q \to 0$ , the corresponding RDP analysis is closer to a sum of divergences between Gaussian mixture models that reflects the coordinate-wise restriction.

# 5.4 Hybrid Clipping and Twice Sampling

In this section, we combine the results in Sections 4.2 and 5.2, and describe a hybrid clipping with twice sampling. For the hybrid clipping side, given a  $d$ -dimensional vector  $\pmb{v} \in \mathbb{R}^d$  and  $d$  orthogonal unit bases in  $m$  subsets, where each subset is a form  $U_j = \{\pmb{u}_{j1}, \dots, \pmb{u}_{jr_j}\}$  for  $j = 1, 2, \dots, r_j$ , and  $\sum_{j=1}^{m} r_j = d$ , we clip the projection of  $\pmb{v}$  in each subspace separately. Suppose that the expression of  $\pmb{v}$  under the selected basis is  $\pmb{v} = \sum_{j=1}^{m} \sum_{l=1}^{r_j} v_{jl} \pmb{u}_{jl}$ . For each  $j \in \{1, 2, \dots, m\}$ , we first apply clipping with parameter  $c_j$  on the projection of  $\pmb{v}$  in the  $j$ -th subspace, i.e.,  $\sum_{l=1}^{r_j} v_{jl} \pmb{u}_{jl}$ . Thus, the clipped  $\pmb{v}$  can then be expressed as  $\tilde{\pmb{v}} = \sum_{j=1}^{m} C\mathcal{P}(\sum_{l=1}^{r_j} v_{jl} \pmb{u}_{jl}, c_j) = \sum_{j=1}^{m} \sum_{l=1}^{r_j} \tilde{v}_{jl} \pmb{u}_{jl}$ . Next, we apply an additional  $l_\infty$ -norm clipping on each coordinate  $\tilde{v}_{jl}$ . By selecting such clipping in Algorithm 2, the only difference compared to regular twice sampling is that we now implement the coordinate-wise sampling with respect to the coordinate in the expression under the given bases  $\pmb{u}_{jl}$  rather than the natural one-hot

![](images/ebe23e63cad4593f068b1f16a34849c3f807cd0f0ebabc941a55d02cd575a724.jpg)

![](images/aa40d1a8fa5cb3d02952e74fb6f6978e5653cf679aefe2e011c8117ce136a895.jpg)

![](images/fc9c08007315991a4a8c2423b4733709051ff97d19e60153bfb751c13c349154.jpg)

![](images/b3e1ed866c414e5eb6654898a2128da14f595a57a4a1072aa925a8634e5171c2.jpg)

![](images/69d9347220abaf87c729428db7c546a46c37f418f483760df3a2c5227136288b.jpg)

![](images/a2ddeb895a6821a2afd363d5abaa045d60e705e7999488ab4ba4c569462de8df.jpg)

![](images/2180276d897f677122b0e55eac80cfb776738b3e1b024078368d96b19ca99073.jpg)  
Figure 4: Comparison between the Logarithm  $\log (\epsilon (\alpha))$  Produced by Input-wise Sampling  $q = 0.005$ , Coordinate-Wise Sampling  $q = 0.005$  and Twice Sampling  $q = q_{1}q_{2} = 0.005$ .  $l_{2}$ -norm clipping threshold  $c_{2} = 1$  
Figure 5: Comparison between the Logarithm  $\log (\epsilon)$  of  $(\epsilon, \delta = 10^{-5})$ -DP Converted by the  $T = 10,000$  Composition RDP Bound Produced by Input-wise Sampling  $q = 0.005$ , Coordinate-wise Sampling  $q = 0.005$  and Twice Sampling  $q = q_{1}q_{2} = 0.005$ ,  $c_{2} = 1$ .

![](images/181759402ecd0084a3d2514ab4264cb526432fd833e5365f5299fcb2bb959ef0.jpg)

![](images/a2215cf27ea5831af49577f622cbc9375f24297f8e2be99746a83f76a8621690.jpg)

bases. However, this does not change the privacy analysis. One may imagine that we apply a uniform transform on the processing data by the unitary matrix determined by  $\{\pmb{u}_{jl}\}$  at the beginning, and it becomes equivalent to conducting the hybrid clipping and twice sampling on the natural bases. We are now able to enjoy the sharpened privacy analysis from both Theorem 4.6 and Theorem 5.4. The remaining problem is to optimize the noise variance. For example, we can take  $l_{2}$ -norm clipping as the building block  $\mathcal{CP}$ . We conclude with the following theorem.

THEOREM 5.6 (NOISE OPTIMIZATION FOR HYBRID CLIPPING AND TWICE SAMPLING). Given  $m$  sets of orthogonal unit bases  $U_j = \{u_{j1}, \dots, u_{jr_j}\}$  where  $\sum_{j=1}^{m} r_j = d$ , we consider a clipping strategy where for any  $v \in \mathbb{R}^d$ , we clip its projection in the  $j$ -th subspace spanned by  $U_j$  in  $l_2$ -norm and  $l_\infty$ -norm with parameters  $c_{2j}$  and  $c_{\infty j}$ , respectively, such that  $c_{2j} = \sqrt{d_{0j}} c_{\infty j}$ , for  $j = 1, 2, \dots, m$ . Here,  $d_{0j} \leq r_j$  are the infinity norm parameters. We inject an isotropic

Gaussian noise  $\mathcal{N}(\mathbf{0},\sigma_j^2\cdot \mathbf{I}_{r_j})$  embedded into the  $j$ -th subspace. Then, the following optimized noise parameter can ensure  $(\alpha ,\epsilon (\alpha))$ -RDP of the  $(q_{1},q_{2})$ -twice sampling with the above clipping strategy,

$$
\sigma = (\sigma_ {1}, \dots , \sigma_ {m}) = \arg \min  _ {\sigma} \sum_ {j = 1} ^ {m} r _ {j} \sigma_ {j} ^ {2}
$$

$$
\begin{array}{l} s. t. \frac {\log \left((1 - q _ {1}) ^ {\alpha} + \sum_ {v = 1} ^ {\alpha} \binom {\alpha} {v} (1 - q _ {1}) ^ {\alpha - l} q _ {1} ^ {v} e ^ {(v - 1) \epsilon_ {0} (v)}\right)}{\alpha - 1} \leq \epsilon (\alpha), \\ \text {w h e r e} \epsilon_ {0} (v) f o r v = 2, 3, \dots , i s i n a f o r m, \end{array} \tag {9}
$$

$$
\sum_ {j = 1} ^ {m} \frac {d _ {0 j}}{v - 1} \log \left((1 - q _ {2}) ^ {v} + \sum_ {l = 1} ^ {v} \binom {v} {l} (1 - q _ {2}) ^ {v - l} q _ {2} ^ {l} e ^ {\frac {l (l - 1) c _ {\infty j} ^ {2}}{2 \sigma_ {j} ^ {2}}}\right).
$$

Theorem 5.6 then allows us to numerically solve (9) and obtain the optimized noise variance under the privacy constraint. We leave a closed-form (approximated) solution to (9) as an open problem.

![](images/214e5ccb8d735986c755ef49a4920cf7302161cbc12ec1fe366d36b015ae8173.jpg)  
(a) Illustration of Clipping

![](images/25cff188f7dec7048dec099588245a626a3d9cf5223a5ec547cf0c41c10a4387.jpg)  
Figure 6: Illustration of the comparison between Hybrid Clipping and Isotropic Clipping and the corresponding optimal Gaussian noise.  
(b) Illustration of Noise

# 6 APPLICATIONS

In this section, we apply our results to privacy-preserving deep learning. As described in Section 2, DP-SGD for  $T$  iterations is essentially a  $T$ -adaptive composition on gradient mean estimation, where one may simply take the processing function  $\mathcal{F}$  as gradient computation and all our results are straightforwardly applicable. We provide results on training ResNet22 on CIFAR10 and SVHN, respectively, where we assume the entire training dataset is private.

We first continue the example in Section 3.2, where we consider the mean estimation of 1,000 per-sample gradients evaluated on CIFAR10 in one iteration. The estimation error is formed by two parts: the clipping error [43] and the DP noise. Under the same setup as that described in Section 3.2, the gradients, represented as  $d = 291$ , 898-dimensional vectors, are produced from a ResNet22 network on 1,000 randomly sampled CIFAR10 datapoints. We select a global  $l_{2}$ -norm clipping threshold  $c_{2} = \sqrt{2.5^{2} + 1^{2}} = 2.69$ , and for the hybrid clipping we consider a principal component of rank  $r_{1} = 1$ , 000 and a residue component of rank  $r_{2} = d - r_{1}$ . Based on the average power of the projection of the gradients in each subspace, we select a local clipping threshold  $c_{21} = 2.5$  and  $c_{22} = 1$  for the two subspaces, respectively.

To provide more intuition, in Fig. 6 (a), we illustrate both the standard isotropic  $l_{2}$ -norm clipping, captured by projection into the blue ball, and the hybrid clipping, captured by projection into the yellow cube. The x-axis and y-axis represent the residue and the principal space, respectively. The grey region represents the support set of gradient distributions (true sensitivity geometry). It is worth noting that both clipping methods enjoy the same global  $l_{2}$ -norm clipping budget, where the difference is that hybrid clipping allocates it differently to different subspaces. Moreover, under such a setup, the hybrid clipping cube is fully contained within the isotropic  $l_{2}$  clipping ball. To measure the utility of clipped gradient mean estimation, we consider  $\cos(\theta) = \frac{\langle v_0, v_c \rangle}{\|v_0\| \|v_c\|}$ , the cosine of the angle  $\theta$  between the raw gradient mean  $v_0$  and the clipped gradient mean  $v_c$ . A cosine similarity  $\cos(\theta)$  closer to 1 implies a more accurate estimation on the true gradient direction. On average,  $\cos(\theta)$  for standard  $l_{2}$ -norm clipping is 0.78 while that for the hybrid clipping is 0.76. The slight difference is because under such a parameter selection, the hybrid clipping cube is a strict subset of the standard  $l_{2}$ -norm ball, which incurs a bit more clipping error.

Now, we consider adding DP noises to the average of clipped gradients, where, for example, we select the scale of DP noises

Table 1: Test Accuracy (and Noise Variance Ratio) (\%) of training ResNet22 on CIFAR10 with/out Twice Sampling under various  $\epsilon$  and fixed  $\delta = 10^{-5}$ .  

<table><tr><td>Twice-sampling Rate \ ε</td><td>2</td><td>2.5</td><td>4</td><td>8</td></tr><tr><td>(q1=0.06, q2=1/3)</td><td>61.1 (86.2)</td><td>65.0 (85.4)</td><td>71.4 (82.2)</td><td>77.5 (70.8)</td></tr><tr><td>(q1=0.04, q2=1/2)</td><td>60.7 (89.4)</td><td>64.8 (88.2)</td><td>71.1 (77.4)</td><td>77.2 (75.1)</td></tr><tr><td>(q1=0.03, q2=1/3)</td><td>59.9 (67.4)</td><td>64.7 (65.9)</td><td>70.8 (53.2)</td><td>76.7 (43.3)</td></tr><tr><td>(q1=0.02, q2=1/2)</td><td>59.3 (72.8)</td><td>64.4 (71.6)</td><td>70.1 (61.0)</td><td>76.4 (53.5)</td></tr><tr><td>Input-wise Sampling Rate \ ε</td><td>2</td><td>2.5</td><td>4</td><td>8</td></tr><tr><td>Baseline Regular DP-SGD q = 0.02</td><td>59.5</td><td>61.5</td><td>67.3</td><td>73.8</td></tr><tr><td>Baseline Regular DP-SGD q = 0.01</td><td>55.4</td><td>60.0</td><td>64.3</td><td>70.2</td></tr></table>

<table><tr><td>Twice-sampling Rate \ €</td><td>2</td><td>2.5</td><td>4</td><td>8</td></tr><tr><td>(q1=0.12, q2=1/3)</td><td>69.7 (24.5)</td><td>72.1 (22.1)</td><td>76.4 (23.1)</td><td>81.6 (21.5)</td></tr><tr><td>(q1=0.08, q2=1/2)</td><td>69.4 (25.4)</td><td>72.1 (22.2)</td><td>76.5 (23.4)</td><td>81.3 (23.5)</td></tr><tr><td>(q1=0.06, q2=1/3)</td><td>68.6 (21.5)</td><td>71.6 (23.8)</td><td>76.1 (18.4)</td><td>80.8 (19.1)</td></tr><tr><td>(q1=0.04, q2=1/2)</td><td>68.3 (23.2)</td><td>71.4 (27.7)</td><td>75.9 (18.7)</td><td>81.1 (19.3)</td></tr><tr><td>(q1=0.03, q2=1/3)</td><td>67.6 (15.8)</td><td>70.3 (17.1)</td><td>74.7 (14.3)</td><td>80.2 (9.58)</td></tr><tr><td>(q1=0.02, q2=1/2)</td><td>67.8 (16.2)</td><td>70.2 (17.3)</td><td>74.8 (14.6)</td><td>79.8 (12.3)</td></tr></table>

Table 2: Test Accuracy (%) of training ResNet22 on CIFAR10 with both Twice Sampling and Hybrid Clipping provided 2,000 Public ImageNet samples under various  $\epsilon$  and fixed  $\delta = 10^{-5}$  (Noise Variance Ratio (\%) between that with both Twice Sampling and Hybrid Clipping and Regular DP-SGD).

to ensure an  $(\epsilon = 8, \delta = 10^{-5})$ -DP guarantee for running DP-SGD for  $T = 5,000$  iterations with an input-wise subsampling rate  $q = 1000 / 50000$ . In Fig. 6 (b), the red point represents a raw gradient before clipping, and the green one represents its clipped version. We illustrate the geometry of the optimal Gaussian noise for both clipping methods. As shown in Corollary 4.4, isotropic noise is already optimal for standard  $l_{2}$ -norm clipping, which is captured by the blue ball in Fig. 6 (b). In contrast, by Theorem 4.6, the optimal noise for asymmetric hybrid clipping allocates varying noise power across different subspaces, depending on the space rank and the clipping budget. The thin brown ellipse captures the optimal anisotropic noise for the above-mentioned hybrid clipping, where the noise we add is much less in the massive residue space. To be specific, by Theorem 4.6, the variance of DP noises required for standard  $l_{2}$ -norm clipping is  $5.5 \times$  larger than that of hybrid clipping. After perturbation, the expectation of  $\cos(\theta)$  of standard clipping is  $2.9 \times$  smaller than that of hybrid clipping. Such improvement translates to improvement in the test accuracy of the model produced as will be shown later in the section.

In the following, we consider the full implementation of DP-SGD. In the first set of experiments, we do not assume any public data and apply twice sampling combined with a mixture of  $l_{2}$ -norm and  $l_{\infty}$ -norm clipping, where we take  $d_0 = 100$ , i.e.,  $c_{\infty} = 0.1 \cdot c_{2}$ . As analyzed in Section 3.2, such additional  $l_{\infty}$ -clipping makes negligible changes to the  $l_{2}$ -norm clipped per-sample gradient. In Table 1, we report the test accuracy and the DP noise variance  $(\mathbb{E}[\| e\|^2])$  ratio between that of  $(q_1, q_2)$ -twice sampling and  $q = q_1q_2$ -input-wise sampling (shown in the brackets). For each selection of  $\epsilon = \{2, 2.5, 4, 8\}$  (each column of Table 1), we set a corresponding  $T = \{1500, 2000, 2500, 5000\}$ , and run for 5 trials and report the median of accuracy. We need to stress that, as the baseline, the performance of standard DP-SGD with only input-wise sampling, as reported in the last two rows of Table 1, has been optimized. For each case, we search for the optimal hyperparameters, including the selections of clipping threshold  $c$  and the number

Table 3: Test Accuracy (and Noise Variance Ratio) (%) of training ResNet22 on SVHN with/out Twice Sampling under various  $\epsilon$  and fixed  $\delta = 10^{-5}$ .  

<table><tr><td>Twice-sampling Rate \ ε</td><td>2</td><td>2.5</td><td>4</td><td>8</td></tr><tr><td>(q1=0.06, q2=1/3)</td><td>79.8 (89.0)</td><td>80.8 (85.4)</td><td>88.0 (82.2)</td><td>89.5 (70.8)</td></tr><tr><td>(q1=0.04, q2=1/2)</td><td>79.6 (89.4)</td><td>80.7 (88.2)</td><td>88.1 (77.4)</td><td>89.3 (75.1)</td></tr><tr><td>(q1=0.03, q2=1/3)</td><td>78.3 (67.4)</td><td>80.3 (65.9)</td><td>87.8 (53.2)</td><td>89.1 (43.3)</td></tr><tr><td>(q1=0.02, q2=1/2)</td><td>78.4 (72.8)</td><td>80.1 (71.6)</td><td>87.5 (61.0)</td><td>88.8 (50.4)</td></tr><tr><td>Input-wise Sampling Rate \ ε</td><td>2</td><td>2.5</td><td>4</td><td>8</td></tr><tr><td>Baseline Regular DP-SGD q = 0.02</td><td>78.4</td><td>79.6</td><td>83.1</td><td>86.3</td></tr><tr><td>Baseline Regular DP-SGD q = 0.01</td><td>73.8</td><td>74.9</td><td>79.5</td><td>82.9</td></tr></table>

Table 4: Test accuracy)  $(\%)$  of training ResNet22 on SVHN with both Twice Sampling and Hybrid Clipping provided 2,000 public ImageNet samples under various  $\epsilon$  and fixed  $\delta = 10^{-5}$  (Noise Variance Ratio between that with both Twice Sampling and Hybrid Clipping and that of Regular DP-SGD).  

<table><tr><td>Twice-sampling Rate \ ε</td><td>2</td><td>2.5</td><td>4</td><td>8</td></tr><tr><td>(q1 = 0.06, q2 = 1/3)</td><td>87.3 (45.5)</td><td>88.3 (41.1)</td><td>89.8 (43.3)</td><td>91.3 (31.2)</td></tr><tr><td>(q1 = 0.04, q2 = 1/2)</td><td>87.2 (46.1)</td><td>88.4 (41.3)</td><td>89.5 (48.6)</td><td>91.2 (38.4)</td></tr><tr><td>(q1 = 0.03, q2 = 1/3)</td><td>86.5 (40.3)</td><td>87.9 (32.4)</td><td>89.7 (26.9)</td><td>91.1 (15.6)</td></tr><tr><td>(q1 = 0.02, q2 = 1/2)</td><td>86.5 (40.7)</td><td>87.7 (37.3)</td><td>89.6 (33.2)</td><td>90.9 (21.5)</td></tr></table>

of iterations  $T$ , such that the standard DP-SGD produces the best accuracy. Then, with exactly the same selection of those hyperparameters, we further incorporate twice sampling in DP-SGD, i.e., an additional  $l_{\infty}$ -norm clipping and a coordinate-wise sampling. We then report the corresponding performance in the first four rows of Table 1. Our goal here is to provide a clear picture on how much improvement is produced by the sharpened noise bound on the model performance.

Consistent with our amplification simulation in Section 5.3, the improvement due to twice sampling is more significant for smaller sampling rate and smaller noise (larger privacy budget). Due to twice-sampling, for medium privacy budget  $\epsilon \geq 4$ , the performance gap among different sampling rates is not appreciable. Given  $\epsilon = 8$  with  $q_{1} = 0.02$ ,  $q_{2} = 1/2$ , where in expectation we calculate the gradients of 1,000 samples in each iteration and randomly select 500 for each coordinate, we achieve  $76.4\%$  accuracy, while via  $q = 0.01$  input-wise sampling, the accuracy is only  $70.2\%$ ; By Theorem 5.4, the improved noise variance is only  $53.5\%$  of that for  $q = 0.01$  input-wise sampling.

To proceed, in the second set of experiments, we assume a small amount of public data of weak similarity to CIFAR10 to enable the subspace approximation. We adopt the same setup as that of [45], where we randomly select 2,000 samples from ImageNet [11], an image pool containing millions of images in thousands of classes, assumed to be public. We then iteratively apply the power method [24, 45] on public data to approximate four principal subspaces of rank  $\{250, 500, 1000, 1500\}$ , respectively, and the subsequent residue component subspace. Details can be found in the appendix of [42]. We then apply hybrid clipping and  $(q_{1}, q_{2})$ -twice sampling together with optimized noise described in Theorem 5.6. (This is described as Algorithm 3 in [42].) In Table 2, we record the test accuracy and the ratio between the noise variance given our improved analysis via Theorem 5.6 and that of a trivial, subsampled Gaussian mechanism of  $q = q_{1}q_{2}$  input-wise sampling (shown in brackets). Still, to have a clear and fair comparison, all the results reported in Table 2 are

under the same hyperparameter selections as those for standard DP-SGD in Table 1. We simply further incorporate hybrid clipping by allocating the same global  $l_{2}$ -norm budget  $c$  to different subspaces, depending on the expected norm of public gradients projected into each subspace. It is noted that with further hybrid clipping, we achieve almost an order of magnitude improvement on the noise variance. For efficiency, we only use public data to approximate four, relatively small, principal components, but one may split the entire space into more subspaces with more fine-grained clipping, and apply Theorem 5.6 to get even tighter noise bounds.

We also implement the two above-described sets of experiments on SVHN datasets, shown in Tables 3 and 4, respectively. The observations are very similar.

We want to mention that, as our main focus is to study and compare the fundamental privacy and efficiency improvement through twice sampling and the optimal noise for hybrid clipping, we do not very carefully fine-tune the neural network architectures. We only implement standard DP-SGD with proper data augmentation in the experiments, though we note that many nice empirical tricks, such as weight standardization and parameter averaging, are recently proposed in [10] to also significantly enhance the performance of DP-SGD in deep learning from an optimization perspective. Using large batchsize (with input-wise sampling  $(q = 0.32)$ ), [10] achieves median  $62.5\%$  and  $80.3\%$  accuracy on CIFAR10 on WideResNet with privacy guarantee  $(\epsilon = 2, \delta = 10^{-5})$  and  $(\epsilon = 8, \delta = 10^{-5})$ , respectively, from our reproduction. With assistance of a small set of public data, we outperform the state-of-the-art with much lower overhead in terms of both memory and computation time: in all the experiments reported on CIFAR10, our effective batchsize is upper bounded by 2,000. We release our code (see footnote 5) to help other researchers, especially from the machine learning community, to further improve our results. Besides, compared to the state-of-the-art results with gradient embedding in a same setup of 2,000 public ImageNet data, [45] only achieves an average  $73.4\%$  accuracy with  $(\epsilon = 8, \delta = 10^{-5})$  on CIFAR10 using ResNet20, due to looser privacy analysis. Our code can be found on GitHub<sup>4</sup>.

# 7 RELATED WORKS

Sensitivity Geometry: Around the same time when Gaussian and Laplace mechanisms were proposed to capture  $l_{2} / l_{1}$ -norm sensitivity, the study on the minimal perturbation for more generic sensitivity has attracted considerable attention. Rooted in the applications of private linear query,  $K$ -norm mechanism is first proposed in [21], which is shown to produce nearly asymptotically tight (ignoring logarithmic terms)  $\epsilon$ -DP utility-privacy tradeoff for a class of convex and symmetric sensitivity sets  $K$ . Recently, further comparison among different selections of  $K$  and the corresponding noise scale required is studied in [3]. Though the  $K$ -norm mechanism generates a geometry-adapted noise such that each element lying on the boundary of  $K$  has dominating sensitivity in  $\epsilon$ -DP, it has two major limitations. First,  $K$ -norm noise is, in general, inefficient to generate, which requires a uniform sampling over a convex set [28]. Second, the  $K$ -norm mechanism is most suitable for pure  $\epsilon$ -DP and it is known that if we switch to the approximate  $(\epsilon, \delta)$ -DP, there could be a  $\Omega(\sqrt{d})$  gap between the optimal error and the  $K$ -norm

perturbation [9, 35]. One main motivation to consider  $(\epsilon, \delta)$ -DP is to enable advanced composition to upper bound the accumulated privacy loss from multiple releases.  $T$ -fold  $(\epsilon_0, \delta_0)$  leakage can be bounded by  $\tilde{O}(\sqrt{T}\epsilon_0, T\delta_0)$  while in pure DP,  $T$ -fold  $\epsilon_0$ -DP leakage can only be bounded as  $T\epsilon_0$ -DP [16]. However, since  $(\epsilon, \delta)$ -DP essentially characterizes a tradeoff function between the two security parameters  $\epsilon$  and  $\delta$ , the corresponding optimal perturbation becomes even harder to construct and analyze. So far, only asymptotic results are known for some special cases, mainly applications in linear query [7, 18, 34] and convex Lipschitz optimization [5], where the sensitivity set is some transformed or variants of  $l_2$  ball.

The underlying challenges for further generalization are mainly twofold. First, to show optimality, compared to many nice tools that have been developed such as hereditary discrepancy [34] and fingerprint code [7] to prove noise lower bounds, analyzable and efficient randomization as the noise upper bound is less known besides the basic Gaussian mechanism. This presents challenges to prove the optimality with matched upper and lower bounds. Second, and the more practical issue is that, to obtain tighter composition bounds, many DP variants with more complex divergence metrics  $\rho$  are developed such as Rényi-DP (RDP) [32]. This further complicates the study on optimal perturbation if we want to simultaneously use those advanced tools. Thus, with a careful balance between both theory and practice, in this paper we stick to RDP and have proposed new tricks to study the optimality of Gaussian noise.

Sampling and Privacy Amplification: The study on DP amplification by Poisson (i.i.d.) sampling dates back to [27]. In general, the classic privacy amplification problem can be described as follows: if a mechanism  $\mathcal{M}$  satisfies certain DP guarantees, then what kind of DP guarantees does the composite mechanism  $\mathcal{M}^S = \mathcal{M} \circ \mathcal{S}$  have, where  $\mathcal{S}$  is some sampling subroutine on input data? For  $(\epsilon, \delta)$ -DP, Balle et al. in [4] provide generic amplification bounds for a class of sampling methods  $\mathcal{S}$ , including Poisson sampling and sampling with/out replacement. As for RDP, amplification for Poisson sampling with the Gaussian mechanism is studied in [33], and Zhu and Wang present more generic algorithm-independent results in [49]. However, those classic amplification results cannot fundamentally address the curse of dimensionality, unless it can be solved for the original processing  $\mathcal{M}$  before the sampling. In this paper, we do not take sampling as a blackbox but instead carefully study the algorithmic randomness, especially when we further implement coordinate-wise sampling. We have proposed a novel twice sampling protocol to force the sampling randomness to fit the desired high-dimensional geometry. Our more involved and closed-form RDP analysis of the proposed twice sampling could also be of independent interest to derive tighter composite sampling privacy amplification.

Dimension Reduction and Private Deep Learning: In theory, sparsity and low rank are two of the most commonly-used assumptions for learnable high-dimensional data. Clearly, when the objective processing does have certain good properties, the curse of dimensionality of DP noise can be broken. For example, given a sparsity assumption, the sparse vector technique [15] is known to only require a scale of noise logarithmically dependent on the

dimension. Research on figuring out conditions when the utility loss could be (nearly) independent of the dimension remains active. One example is private optimization on generalized linear model (GLM) [25], where due to the strong concentration, the scale of subGaussian noise under bounded linear operation is constant. However, there is a large gap between theory and practice. Those good properties do not hold for many complicated processing tasks, and artificial approximation such as sparsification may cause large bias [29, 46, 48].  $l_{2}$ -norm clipping [10] and its variants, such as layer clipping [30] or subspace embedding clipping [45], where the objective is split into several segments and each is  $l_{2}$ -norm clipped with possibly different parameters, are still the most popular options, especially for deep learning. However, as the corollaries of our results in Section 4, those privacy analyses [30, 45] are sub-optimal.

Indeed, our results also indicate that simply projecting isotropic noise to the objective sensitivity set is inadequate to fit the geometry and leads to suboptimal performance in general. Numerous prior works follow this line to construct noise. For example, if the sensitivity set  $S$  is some subspace of  $\mathbb{R}^d$ , one may first select a large enough  $l_2 / l_1$  ball that contains  $S$  and inject a noise following a Gaussian/Laplace mechanism. Then, one projects the noisy output back to  $S$  as a postprocessing, which does not cause additional privacy risk [38],[45],[47]. However, as shown by Theorems 4.5-4.6 in Section 4, the optimal noise bound can be much smaller compared to such post-projected noise.

Moreover, due to the lack of theory to systematically improve the privacy-utility tradeoff, current studies on private deep learning mainly focus on searching for the optimal model and hyperparameters [10, 37]. Our results, focusing on the more fundamental optimal perturbation problem, shed new light on systematically improving DP-SGD by developing more efficient high-dimensional clipping with geometry-reflected randomization.

# 8 CONCLUSION AND LIMITATIONS

In this paper, we study the optimal Gaussian noise for hybrid clipping and propose twice sampling to capture two important geometry properties in practical high-dimensional data processing: asymmetric (non-uniform) distribution and free  $l_{\infty}$ -norm restriction. We have presented more fundamental results to sharpen the privacy analysis with better randomization and advance the understanding of high-dimensional sensitivity geometry. There are several promising directions for further generalization. First, though we prove the optimal Gaussian noise bounds in various setups, it does not mean that a Gaussian is the optimal perturbation for desired sensitivity geometry. A next step could be to generalize our optimality results on a broader class of noise distributions, such as log-normal, Gumbel and Rayleigh [19], which have analyzable Rényi divergences, and explore whether they are more suitable to a certain geometry. As another direction, our results on twice sampling could also be generalized to study more complicated composition of samplings on different dimensions and enforce sampling randomness that reflects different sensitivity geometries.

Limitations: Hybrid clipping in general requires stronger directional information on the processed output distribution, which usually needs assistance from public data in practice. Though in the experiments, we only assume a small amount of weakly-correlated data to help determine the embedding/projection parameters, how

to implement hybrid clipping or an even more efficient clipping method based on only sensitive data is an important question for future work. This may require more extensive studies on practical high-dimensional data distributions and looking for more stable and easily-estimated features.

# 9 ACKNOWLEDGEMENTS

We would like to thank Yuqing Zhu for very helpful discussions. We gratefully acknowledge the support of DSTA Singapore, Cisco Systems, Capital One, and a MathWorks fellowship. We also thank the anonymous reviewers for their constructive feedback.

# REFERENCES

[1] Martin Abadi, Andy Chu, Ian Goodfellow, H Brendan McMahan, Ilya Mironov, Kunal Talwar, and Li Zhang. 2016. Deep learning with differential privacy. In Proceedings of the 2016 ACM SIGSAC conference on computer and communications security. 308-318.  
[2] Hervé Abdi and Lynne J Williams. 2010. Principal component analysis. Wiley interdisciplinary reviews: computational statistics 2, 4 (2010), 433-459.  
[3] Jordan Awan and Aleksandra Slavkovic. 2021. Structure and sensitivity in differential privacy: Comparing k-norm mechanisms. J. Amer. Statist. Assoc. 116, 534 (2021), 935-954.  
[4] Borja Balle, Gilles Barthe, and Marco Gaboardi. 2018. Privacy amplification by subsampling: Tight analyses via couplings and divergences. Advances in Neural Information Processing Systems 31 (2018).  
[5] Raef Bassily, Adam Smith, and Abhradeep Thakurta. 2014. Private empirical risk minimization: Efficient algorithms and tight error bounds. In 2014 IEEE 55th annual symposium on foundations of computer science. IEEE, 464-473.  
[6] Stephen Boyd, Stephen P Boyd, and Lieven Vandenberghe. 2004. Convex optimization. Cambridge university press.  
[7] Mark Bun, Jonathan Ullman, and Salil Vadhan. 2014. Fingerprinting codes and the price of approximate differential privacy. In Proceedings of the forty-sixth annual ACM symposium on Theory of computing. 1-10.  
[8] Mirza Cilimkovic. 2015. Neural networks and back propagation algorithm. Institute of Technology Blanchardstown, Blanchardstown Road North Dublin 15, 1 (2015).  
[9] Anindya De. 2012. Lower bounds in differential privacy. In Theory of Cryptography: 9th Theory of Cryptography Conference, TCC 2012, Taormina, Sicily, Italy, March 19-21, 2012. Proceedings 9. Springer, 321-338.  
[10] Soham De, Leonard Berrada, Jamie Hayes, Samuel L Smith, and Borja Balle. 2022. Unlocking high-accuracy differentially private image classification through scale. arXiv preprint arXiv:2204.13650 (2022).  
[11] Jia Deng, Wei Dong, Richard Socher, Li-Jia Li, Kai Li, and Li Fei-Fei. 2009. Imagenet: A large-scale hierarchical image database. In 2009 IEEE conference on computer vision and pattern recognition. Ieee, 248-255.  
[12] Jinshuo Dong, Aaron Roth, and Weijie J Su. 2022. Gaussian differential privacy. Journal of the Royal Statistical Society Series B: Statistical Methodology 84, 1 (2022), 3-37.  
[13] Cynthia Dwork, Krishnaram Kenthapadi, Frank McSherry, Ilya Mironov, and Moni Naor. 2006. Our data, ourselves: Privacy via distributed noise generation. In Annual International Conference on the Theory and Applications of Cryptographic Techniques. Springer, 486-503.  
[14] Cynthia Dwork, Frank McSherry, Kobbi Nissim, and Adam Smith. 2006. Calibrating noise to sensitivity in private data analysis. In Theory of cryptography conference. Springer, 265-284.  
[15] Cynthia Dwork, Aaron Roth, et al. 2014. The algorithmic foundations of differential privacy. Found. Trends Theor. Comput. Sci. 9, 3-4 (2014), 211-407.  
[16] Cynthia Dwork, Guy N Rothblum, and Salil Vadhan. 2010. Boosting and differential privacy. In 2010 IEEE 51st Annual Symposium on Foundations of Computer Science. IEEE, 51-60.  
[17] Quan Geng and Pramod Viswanath. 2015. The optimal noise-adding mechanism in differential privacy. IEEE Transactions on Information Theory 62, 2 (2015), 925–951.  
[18] Quan Geng and Pramod Viswanath. 2015. Optimal noise adding mechanisms for approximate differential privacy. IEEE Transactions on Information Theory 62, 2 (2015), 952-969.  
[19] Manuel Gil, Fady Alajaji, and Tamas Linder. 2013. Rényi divergence measures for commonly used univariate continuous distributions. Information Sciences 249 (2013), 124-131.  
[20] Moritz Hardt and Kunal Talwar. 2010. On the geometry of differential privacy. In Proceedings of the forty-second ACM symposium on Theory of computing. 705-714.  
[21] Moritz Hardt and Kunal Talwar. 2010. On the geometry of differential privacy. In Proceedings of the forty-second ACM symposium on Theory of computing. 705-714.

[22] Kaiming He, Xiangyu Zhang, Shaoqing Ren, and Jian Sun. 2016. Deep residual learning for image recognition. In Proceedings of the IEEE conference on computer vision and pattern recognition. 770-778.  
[23] Lijie Hu, Shuo Ni, Hanshen Xiao, and Di Wang. 2022. High dimensional differentially private stochastic optimization with heavy-tailed data. In Proceedings of the 41st ACM SIGMOD-SIGACT-SIGAI Symposium on Principles of Database Systems. 227-236.  
[24] Michel Journée, Yurii Nesterov, Peter Richtárik, and Rodolphe Sepulchre. 2010. Generalized power method for sparse principal component analysis. Journal of Machine Learning Research 11, 2 (2010).  
[25] Peter Kairouz, Monica Ribero Diaz, Keith Rush, and Abhradeep Thakurta. 2021. (Nearly) Dimension Independent Private ERM with AdaGrad Rates via Publicly Estimated Subspaces. In Conference on Learning Theory. PMLR, 2717-2746.  
[26] Alex Krizhevsky, Geoffrey Hinton, et al. 2009. Learning multiple layers of features from tiny images. (2009).  
[27] Ninghui Li, Wahbeh Qardaji, and Dong Su. 2012. On sampling, anonymization, and differential privacy or, k-anonymization meets differential privacy. In Proceedings of the 7th ACM Symposium on Information, Computer and Communications Security. 32-33.  
[28] László Lovász and Miklós Simonovits. 1993. Random walks in a convex body and an improved volume algorithm. *Random structures & algorithms* 4, 4 (1993), 359-412.  
[29] Zelun Luo, Daniel J Wu, Ehsan Adeli, and Li Fei-Fei. 2021. Scalable differential privacy with sparse network finetuning. In Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition. 5059-5068.  
[30] H Brendan McMahan, Galen Andrew, Ulfar Erlingsson, Steve Chien, Ilya Mironov, Nicolas Papernot, and Peter Kairouz. 2018. A general approach to adding differential privacy to iterative training procedures. arXiv preprint arXiv:1812.06210 (2018).  
[31] H Brendan McMahan, Daniel Ramage, Kunal Talwar, and Li Zhang. 2018. Learning Differentially Private Recurrent Language Models. In International Conference on Learning Representations.  
[32] Ilya Mironov. 2017. Rényi differential privacy. In 2017 IEEE 30th computer security foundations symposium (CSF). IEEE, 263-275.  
[33] Ilya Mironov, Kunal Talwar, and Li Zhang. 2019. R\`enyi differential privacy of the sampled gaussian mechanism. arXiv preprint arXiv:1908.10530 (2019).  
[34] Shanmugaveluytham Muthukrishnan and Aleksandar Nikolov. 2012. Optimal private halfspace counting via discrepancy. In Proceedings of the forty-fourth annual ACM symposium on Theory of computing. 1285-1292.  
[35] Aleksandar Nikolov, Kunal Talwar, and Li Zhang. 2013. The geometry of differential privacy: the sparse and approximate cases. In Proceedings of the forty-fifth annual ACM symposium on Theory of computing. 351-360.  
[36] OpenAI. 2023. GPT-4 Technical Report. arXiv:2303.08774 [cs.CL]  
[37] Nicolas Papernot, Steve Chien, Shuang Song, Abhradeep Thakurta, and Ulfar Erlingsson. 2020. Making the shoe fit: Architectures, initializations, and tuning for learning with privacy. (2020).  
[38] Shuang Song, Thomas Steinke, Om Thakkar, and Abhradeep Thakurta. 2021. Evading the curse of dimensionality in unconstrained private glms. In International Conference on Artificial Intelligence and Statistics. PMLR, 2638-2646.  
[39] Tim Van Erven and Peter Harremos. 2014. Rényi divergence and Kullback-Leibler divergence. IEEE Transactions on Information Theory 60, 7 (2014), 3797-3820.  
[40] Di Wang, Hanshen Xiao, Srinivas Devadas, and Jinhui Xu. 2020. On differentially private stochastic convex optimization with heavy-tailed data. In International Conference on Machine Learning. PMLR, 10081-10091.  
[41] Yu-Xiang Wang, Borja Balle, and Shiva Prasad Kasiviswanathan. 2019. Subsampled rényi differential privacy and analytical moments accountant. In The 22nd International Conference on Artificial Intelligence and Statistics. PMLR, 1226-1235.  
[42] Hanshen Xiao, Jun Wan, and Srinivas Devadas. 2023. Geometry of Sensitivity: Twice Sampling and Hybrid Clipping in Differential Privacy with Optimal Gaussian Noise and Application to Deep Learning. arXiv preprint arXiv:2309.02672 (2023).  
[43] Hanshen Xiao, Zihang Xiang, Di Wang, and Srinivas Devadas. 2023. A Theory to Instruct Differentially-Private Learning via Clipping Bias Reduction. In 2023 IEEE Symposium on Security and Privacy (SP). IEEE Computer Society, 2170-2189.  
[44] Xiaokui Xiao and Yufei Tao. 2008. Output perturbation with query relaxation. Proceedings of the VLDB Endowment 1, 1 (2008), 857-869.  
[45] Da Yu, Huishuai Zhang, Wei Chen, Jian Yin, and Tie-Yan Liu. 2021. Large scale private learning via low-rank reparametrization. In International Conference on Machine Learning. PMLR, 12208-12218.  
[46] Huanyu Zhang, Ilya Mironov, and Meisam Hejazinia. 2021. Wide network learning with differential privacy. arXiv preprint arXiv:2103.01294 (2021).  
[47] Yingxue Zhou, Steven Wu, and Arindam Banerjee. 2021. Bypassing the Ambient Dimension: Private SGD with Gradient Subspace Identification. In International Conference on Learning Representations.  
[48] Junyi Zhu and Matthew Blaschko. 2021. Differentially Private SGD with Sparse Gradients. arXiv preprint arXiv:2112.00845 (2021).  
[49] Yuqing Zhu and Yu-Xiang Wang. 2019. Poisson subsampled rényi differential privacy. In International Conference on Machine Learning. PMLR, 7634-7642.