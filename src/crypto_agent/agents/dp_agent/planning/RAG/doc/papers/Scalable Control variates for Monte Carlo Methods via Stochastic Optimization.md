# Scalable Control variates for Monte Carlo Methods via Stochastic Optimization

Shijing Si $^{1}$ , Chris. J. Oates $^{2}$ , Andrew B. Duncan $^{3}$ , Lawrence Carin $^{1}$ , and François-Xavier Briol $^{4}$

$^{1}$  Duke University  
2 Newcastle University  
3 Imperial College London  
<sup>4</sup> University College London

Abstract. Control variates are a well-established tool to reduce the variance of Monte Carlo estimators. However, for large-scale problems including high-dimensional and large-sample settings, their advantages can be outweighed by a substantial computational cost. This paper considers control variates based on Stein operators, presenting a framework that encompasses and generalizes existing approaches that use polynomials, kernels and neural networks. A learning strategy based on minimising a variational objective through stochastic optimization is proposed, leading to scalable and effective control variates. Novel theoretical results are presented to provide insight into the variance reduction that can be achieved, and an empirical assessment, including applications to Bayesian inference, is provided in support.

Keywords: Control variates, Monte Carlo, Variance reduction, Stochastic gradient descent

# 1 Introduction

This paper focuses on the approximation of the integral of an arbitrary function  $f: \mathbb{R}^d \to \mathbb{R}$  with respect to a distribution  $\varPi$ , denoted  $\varPi[f] := \int f \, \mathrm{d}\varPi$ . It will be assumed that  $\varPi$  admits a smooth and everywhere positive Lebesgue density  $\pi$  such that the gradient of  $\log \pi$  can be pointwise evaluated. This situation is typical in Bayesian statistics, where  $\varPi$  represents a posterior distribution and, to circumvent this intractability, Markov chain Monte Carlo (MCMC) methods are used. Nevertheless, the ergodic average of MCMC output converges at a slow rate proportional to  $n^{-1/2}$  and, for finite chain length  $n$ , there can be considerable stochasticity associated with the MCMC output.

A control variate (CV) is a variance reduction technique for Monte Carlo (MC) methods, including MCMC. Given a test function  $f$ , the general approach is to identify another function,  $g$ , such that the variance of the estimator with  $f$  replaced by  $f - g$  is smaller than that of the original estimator, and such that  $\Pi [g] = 0$ , so the value of the integral is unchanged. Such a  $g$  is called a CV. CVs are widely-used in statistics and machine learning, including for the simulation

of Markov processes (Newton, 1994; Henderson and Glynn, 2002), stochastic optimization (Wang et al., 2013), stochastic gradient MCMC (Baker et al., 2019), reinforcement learning (Greensmith et al., 2004; Grathwohl et al., 2018; Liu et al., 2018), variational inference (Paisley et al., 2012; Ranganath et al., 2014, 2016) and Bayesian evidence evaluation (Oates et al., 2016).

Given a test function  $f$ , the problem of selecting an appropriate CV is nontrivial and a variety of approaches have been proposed. Our discussion focuses only on the setting where  $\pi$  is provided only up to an unknown normalization constant; i.e., the setting where MCMC is typically used. The most widely-used approach to selection of a CV is based on  $g = \nabla \log \pi$  and simple (e.g., linear) transformations thereof (Assaraf and Caffarel, 1999; Mira et al., 2013; Friel et al., 2014; Papamarkou et al., 2014); note that under weak tail conditions on  $\pi$ , the CV property  $\Pi [g] = 0$  is assured. Recently several authors have proposed the use of more complicated or even non-parametric transformations, such as based on high order polynomials (South et al., 2019), kernels (Oates et al., 2017, 2019; Barp et al., 2018) and neural networks (NNs) (Grathwohl et al., 2018; Liu et al., 2018; Wan et al., 2019). These new approaches have been shown empirically - and theoretically, in the case of kernels (Barp et al., 2018; Oates et al., 2019)- to provide substantial reduction in variance for MCMC.

These recent developments are closely related to Stein's method (Stein, 1972; Chen et al., 2010; Ross, 2011; Anastasiou et al., 2021), a tool used in probability theory to quantify how well one distribution  $\Pi'$  approximates another distribution  $\Pi$ . Recall that, given a collection of functions  $g$  for which  $\Pi[g] = 0$  is satisfied, Stein's method uses  $\sup_g \Pi'[g]$  as a means of quantifying the difference between  $\Pi$  and  $\Pi'$ . As a byproduct, researchers in this field have constructed a large range of functions  $g$  that can be used as CVs. Although Stein's method has recently been applied to a variety of problems including MCMC convergence assessment (Gorham and Mackey, 2015, 2017; Gorham et al., 2019), goodness-of-fit testing (Chwialkowski et al., 2016; Liu et al., 2016; Yang et al., 2018), variational inference (Ranganath et al., 2014, 2016), estimators for models with intractable likelihoods (Barp et al., 2019; Liu et al., 2019) and the approximation of complex posterior distributions (Liu et al., 2016; Liu and Wang, 2016; Liu and Lee, 2017; Chen et al., 2018, 2019; Riabiz et al., 2020), a unified account of how Stein's method can be exploited for the construction of CVs, encompassing existing polynomial, kernel and NN transformations, has yet to appear.

The organization and contributions of this paper are as follows. The literature on polynomial, kernel, and NN CVs is reviewed in Section 2. An efficient learning strategy for CVs based on stochastic optimization is proposed in Section 3. A theoretical analysis is provided in Section 4, which provides general sufficient conditions for variance reduction to be achieved. Finally, an empirical assessment is provided in Section 5 and covers a range of synthetic test problems, as well as problems arising in the Bayesian inferential context.

# 2 Background

In what follows, it is assumed that an approximate sample  $\{x_i\}_{i=1}^n \subset \mathbb{R}^d$  from  $\varPi$  have been obtained and our goal is to construct an estimator for  $\varPi[f]$  of the form  $\frac{1}{n-m}\sum_{i=m+1}^{n}f(x_i)-g(x_i)$  where  $g$  is a CV learned using a subset of size  $m \leq n$  from the  $\{x_i\}_{i=1}^n$ .

Several approaches have been proposed. One approach is to use a Taylor expansion of the test function  $f$  (Paisley et al., 2012; Wang et al., 2013), or perhaps a polynomial approximation to  $f$  learned from regression (Leluc et al., 2019). Unfortunately, this will only be a feasible approach when integrating against simple probability distributions  $\varPi$  for which polynomials can be exactly integrated, such as a Gaussian. CVs may also be directly available through problem-specific knowledge (e.g., for certain Markov processes; Newton, 1994; Henderson and Glynn, 2002), but this is rarely the case in general. Alternatively, CVs can sometimes be built using known properties of the method used for obtaining samples; see Andradóttir et al. (1993); Hammer and Tjelmeland (2008); Dellaportas and Kontoyiannis (2012); Brosse et al. (2018); Belomestny et al. (2020, 2019) for CVs that are developed with a particular MCMC method in mind. See also Hickernell et al. (2005) for CVs specialized to quasi-Monte Carlo (QMC). An obvious drawback to the methods above is that they impose strong restrictions on the methods that one may use to obtain the  $\{x_{i}\}_{i = 1}^{m}$ .

An arguably more general framework, and our focus in this paper, is to first curate a rich set  $\mathcal{G}$  of candidate CVs, and then to employ a learning procedure to approximately select an optimal CV  $g\in \mathcal{G}$ . This should be done according to a suitable optimality criterion based on  $f$  and the given set  $\{x_{i}\}_{i = 1}^{m}$ . The methodological challenges are therefore twofold; first, we must construct  $\mathcal{G}$  and second, we must provide a procedure to select a suitable CV from this set. The construction of a candidate set  $\mathcal{G}$  has been approached by several authors using a variety of regression-based techniques:

Motivated by physical considerations, Assaraf and Caffarel (1999) proposed to use  $g = H u$ , based on the Schrödinger-type Hamiltonian  $H = -0.5\varDelta + 0.5(\sqrt{\pi})^{-1}\varDelta\sqrt{\pi}$ , where  $\varDelta$  is the Laplacian and  $u$  is a polynomial of fixed degree. See also Mira et al. (2013); Friel et al. (2014); Papamarkou et al. (2014).  
- An approach called control functionals (CFs) was proposed in Oates et al. (2017), where the set  $\mathcal{G}$  consisted of functions of the form  $g = \nabla \cdot u + u \cdot \nabla \log \pi$ , where  $\nabla \cdot$  denotes the divergence operator,  $\nabla$  denotes the gradient operator and  $u: \mathbb{R}^d \to \mathbb{R}^d$  is constrained to belong to a suitable Hilbert space of vector fields on  $\mathbb{R}^d$ . See also Barp et al. (2018); Oates et al. (2019); South et al. (2020) for the connection with Stein's method.  
- In more recent work, Wan et al. (2019) extended the CF approach to the case where a NN is used to provide a parametric family of candidates for the vector field  $u$ . The set of all such functions  $g$  generated using a fixed architecture of NN is taken as  $\mathcal{G}$ . See also Tucker et al. (2017); Liu et al. (2018).

Thus, several related options are available for constructing a suitable candidate set  $\mathcal{G}$ . However, where existing literature diverges markedly is in the procedure used to select a suitable CV from this set:

- For approaches based on polynomials, Assaraf and Caffarel (1999) proposed to select polynomial coefficients  $\theta$  in order to minimize the sum-of-squares error  $\sum_{i=1}^{m}(f(x_i) - g_\theta(x_i))^2$ . Here  $g_\theta$  is used to emphasize the dependence on coefficients  $\theta$  of the polynomial. For even moderate degree polynomials, the combinatorial explosion in the number of coefficients as  $d$  grows necessitates regularized estimation of  $\theta$ ; suitable regularizers are evaluated in Portier and Segers (2019); South et al. (2019).  
- For the CF approaches, regularized estimation is essential since the Hilbert space is infinite dimensional. Here, Oates et al. (2017) proposed to select  $g$  as a minimal norm element of the Hilbert space for which the interpolation equations  $f(x_{i}) = c + g(x_{i})$  are satisfied for all  $i = 1,\dots ,m$  and some  $c\in \mathbb{R}$ . A major drawback of this approach is the  $O(m^3)$  computational cost.  
- The approach based on NN also exploited a sum-of-squares error, but in Wan et al. (2019) the authors proposed to include an additional regularizer term  $\lambda \sum_{i=1}^{m} g_{\theta}(x_i)^2$ , for some pre-specified constant  $\lambda$ , to avoid over-fitting of the NN. Optimization over  $\theta$ , the parameters of the NN that enter into  $g_{\theta}$ , was performed using stochastic gradient descent.

It is therefore apparent that, in existing literature, the construction of the candidate set  $\mathcal{G}$  is intimately tied to the approach used to select a suitable element from it. This makes it difficult to draw meaningful conclusions about which CVs are most suitable for a given task; from a theoretical perspective, existing analyses make assumptions that are mutually incompatible and, from a practical perspective, the different techniques and software involved in implementing existing methods precludes a straightforward empirical comparison. Our attention therefore turns next to the construction of a general framework that can be used to learn a wide range of CVs, including polynomial, kernel and NN, under a single set of theoretical assumptions and algorithmic parameters, enabling a systematic assessment of CV methods to be performed.

# 3 Methods

Here we present a general framework for the construction of CVs: In Section 3.1 the construction of a candidate set  $\mathcal{G}$  is achieved using Stein operators, which unifies the CVs proposed in existing contributions such as Assaraf and Caffarel (1999); Oates et al. (2017); Wan et al. (2019) and covers simultaneously the case of polynomials, kernels and NNs. Then, in Section 3.2, we present an approach to selection of a suitable element  $g\in \mathcal{G}$ , based on a variational formulation and performing stochastic optimization on an appropriate objective functional.

# 3.1 Classes of Control variates  $\mathcal{G}$

The construction of non-trivial functions  $g: \mathbb{R}^d \to \mathbb{R}$  with the property  $\varPi[g]=0$  is not straightforward in the setting where MCMC would be used, since for

general  $f$  the integral  $\varPi[f]$  cannot be exactly computed. Stein's method (Stein, 1972) offers a solution to this problem in the case where the gradient of  $\log \pi$  can be evaluated pointwise, which we describe next. A Stein characterization of a distribution  $\varPi$  consists of a pair  $(\mathcal{U},\mathcal{L})$ , where  $\mathcal{U}$  is a set of functions whose domain is  $\mathbb{R}^d$  and  $\mathcal{L}$  is an operator, such that  $\varPi'[\mathcal{L}u]=0\forall u\in\mathcal{U}$  if and only if the distributions  $\varPi'$  and  $\varPi$  are equal. In this case  $\mathcal{U}$  is called a Stein class and  $\mathcal{L}$  is called a Stein operator<sup>5</sup>. Clearly, if one can identify a Stein characterization for  $\varPi$ , then one could take  $\mathcal{G}=\mathcal{L}\mathcal{U}=\{\mathcal{L}u:u\in\mathcal{U}\}$  as a set of candidates CVs.

The literature on Stein's method provides general approaches to identify a Stein characterization (Chen et al., 2010; Ross, 2011). In the generator approach,  $\mathcal{L}$  is taken to be the infinitesimal generator of a Markov process which is ergodic with respect to  $\varPi$  (Barbour, 1988). For example, if  $\mathcal{L}$  is the infinitesimal generator of an overdamped Langevin diffusion then one obtains the Langevin Stein operator, which acts on vector fields  $u$  on  $\mathbb{R}^d$  as  $\mathcal{L}_{\mathrm{L}}u = \nabla \log \pi \cdot u + \nabla \cdot u$ . This recovers the operator used in the control functional (CF) approach of Oates et al. (2017), as well as the operator used in the NN approach of Wan et al. (2019). Alternatively, we could construct an operator that acts on scalar-valued functions by replacing the vector field  $u$  with the potential  $\nabla u$  in the previous operator, leading to the scalar-valued Langevin (SL) Stein operator  $\mathcal{L}_{\mathrm{SL}}u = \Delta u + \nabla u \cdot \nabla \log \pi$ . This recovers the operator used with polynomials in Assaraf and Caffarel (1999); Mira et al. (2013). Trivially, a scalar multiple of a Stein operator is a Stein operator, and one may combine Stein characterizations  $(\mathcal{U}_i,\mathcal{L}_i)$  linearly as  $\mathcal{L}u = \mathcal{L}_1u_1 + \mathcal{L}_2u_2$ ,  $u\in \mathcal{U}_1\times \mathcal{U}_2$ , so that considerable flexibility can be achieved. We will see in Section 5 that this can lead to scalable and flexible classes of CVs.

# 3.2 Selection of a Control Variate  $g \in \mathcal{G}$

Once a set  $\mathcal{G}$  of candidate CVs has been constructed, we must consider how to select a suitable element  $g\in \mathcal{G}$  (or equivalently  $u\in \mathcal{U}$ ) that leads to improved performance of the MC estimator when  $f$  is replaced by  $f - g$ . In general this will depend on the specific details of the MC method; for example, in MCMC one would select  $g$  to minimize asymptotic variance (Dellaportas and Kontoyiannis, 2012; Belomestny et al., 2020), while in QMC one would minimize the Hardy-Krause variation (Hickernell et al., 2005). The situation simplifies considerably when  $\mathcal{G}$  contains an element  $g^{*}$  such that  $f - g^{*}$  is constant. This optimal function  $g^{*} = \mathcal{L}u^{*}$ , if it exists, is given by the solution of Stein's equation:  $\mathcal{L}u^{*}(x) = f(x) - \Pi [f]$ . This paper proposes to directly approximate a solution of this equation (a linear partial differential equation) by casting it in a variational form and solving over a subset  $\mathcal{V}\subseteq \mathcal{U}$ . The variational characterization that we use is that  $J(u^{*}) = 0$ , where

$$
J (u) := \left\| f - \mathcal {L} u - \Pi [ f ] \right\| _ {L ^ {2} (\Pi)} ^ {2} = \operatorname {V a r} _ {\Pi} [ f - \mathcal {L} u ],
$$

with  $L^2(\varPi)$  being the space of square-integrable functions with respect to  $\varPi$ . In the spirit of empirical risk minimization, we propose to minimize an empirical approximation of this functional, computed based on samples  $(x_i)_{i=1}^m$  that are drawn either exactly or approximately from  $\varPi$ . There are two natural approximations that could be considered. The first is based on the variance representation

$$
J (u) = \operatorname {V a r} _ {\Pi} [ f - \mathcal {L} u ] \approx J _ {m} ^ {\mathrm {V}} (u) \tag {1}
$$

$$
J _ {m} ^ {\mathrm {V}} (u) := \frac {2}{m (m - 1)} \sum_ {i > j} (f (x _ {i}) - \mathcal {L} u (x _ {i}) - f (x _ {j}) + \mathcal {L} u (x _ {j})) ^ {2},
$$

providing an approximation of  $J$  at cost  $O(m^2)$ , used in Belomestny et al. (2018). The second is based on the least-squares representation

$$
J (u) = \min  _ {c \in \mathbb {R}} \| f - \mathcal {L} u - c \| _ {L ^ {2} (\Pi)} ^ {2} \approx \min  _ {c \in \mathbb {R}} J _ {m} ^ {\mathrm {L S}} (c, u), \tag {2}
$$

$$
J _ {m} ^ {\mathrm {L S}} (c, u) := \frac {1}{m} \sum_ {i = 1} ^ {m} \left(f \left(x _ {i}\right) - \mathcal {L} u \left(x _ {i}\right) - c\right) ^ {2},
$$

providing an approximation of  $J$  at cost  $O(m)$ , used in Assaraf and Caffarel (1999); Mira et al. (2013); Oates et al. (2017, 2019). These approximations will be unbiased when the  $x_{i}$  are independent draws from  $\varPi$ , but this will not necessarily hold for the MCMC case. To approximately solve this variational formulation we consider a parametric subset  $\mathcal{V} \subseteq \mathcal{U}$ , where elements of  $\mathcal{V}$  can be written as  $v_{\theta}$  for some parameter  $\theta \in \mathbb{R}^p$ . Depending on the specific nature of the functions  $g_{\theta}$ , it can occur that the optimization problem is under-constrained, e.g., when  $p > m$ . Therefore, following Oates et al. (2017); South et al. (2019); Wan et al. (2019), we also allow for the possibility of additional regularization at the level of  $\theta$ . Thus we aim to minimize objectives of the form  $\tilde{J}_m^{\mathrm{V}}(\theta) + \lambda_m\Omega(\theta)$  and  $\tilde{J}_m^{\mathrm{LS}}(c,\theta) + \lambda_m\Omega(\theta)$  over  $c \in \mathbb{R}$  and  $\theta \in \mathbb{R}^p$ , where  $\tilde{J}_m^{\mathrm{V}}(\theta) := J_m^{\mathrm{V}}(v_\theta)$ ,  $\tilde{J}_m^{\mathrm{V}}(c,\theta) := J_m^{\mathrm{V}}(c,v_\theta)$ ,  $\lambda_m > 0$  and  $\Omega(\theta)$  is a regularization term to be specified. To reduce notational overhead, for the least-squares case we let  $\theta_0 := c$  and simply write  $\tilde{J}_m^{\mathrm{LS}}(\theta)$  where  $\theta \in \mathbb{R}^{p+1}$ .

To perform the minimization, we propose to use stochastic gradient descent (SGD). Thus, to minimize a functional  $F(\theta)$ , we iterate through  $\theta^{(t + 1)} = \theta^{(t)} - \alpha_t\widehat{\nabla F} (\theta^{(t)})$ , where the learning rate  $\alpha_{t}$  decreases as  $t\to \infty$  and  $\widehat{\nabla F}$  is an unbiased approximation to  $\nabla F$ . In our experiments,  $\widehat{\nabla F}$  is constructed using a randomly chosen subset from  $(x_{i})_{i = 1}^{m}$ , with this subset being re-sampled at each step of SGD (i.e., mini-batch SGD) (Polyak and Juditsky, 1992; Zhang, 2004).

This framework is compatible with any parametric function class and has the potential to provide significant speed-ups, relative to existing methods, due to the efficiency of SGD. For example, taking  $\mathcal{V}$  to be the polynomials of degree at most  $k$  in each variable recovers the same class as Assaraf and Caffarel (1999); Mira et al. (2013); Papamarkou et al. (2014); South et al. (2019), but with a parameter optimization strategy based on SGD as opposed to exact least squares. This problem is hence closely related to the ADALINE algorithm of Widrow and Hoff (1960) with basis functions which integrate to zero.

For SGD with  $t$  iterations and mini-batches of size  $b$ , our computational cost will be of order  $\mathcal{O}(d^k bt)$ , whereas exact least squares must solve a linear system of size  $O(d^{k})$ , leading to a cost of  $\mathcal{O}(d^{3k} + md^{k})$ . Similarly, taking  $\mathcal{V}$  to be a

![](images/a8e70afb5f9cd7e51cc0efe45f53a69b2fbc45e6553b21c310040f206798dbd6.jpg)  
Fig.1: Scalable Control variates in High Dimensions. Here we consider the toy problem of integrating  $f(x) = x_{1} + \dots +x_{d}$  against  $\mathcal{N}(0,I_{d\times d})$ . The total sample size is  $n = 1000$  and  $m = 500$  of these were used as the training set. Here 20 realizations (blue dashed lines) are shown and blue dots represent the mean absolute error. The red lines represent the performance and computational cost of solving the corresponding linear system exactly, our benchmark. Similarly, the green lines represent the MC estimator with no CV used.

![](images/4c2e2d2c880da5c56194b2948394b838dbe36eb4aeebdeeb78cd5a389f433f63.jpg)

![](images/5edf28781bd5b61cf3934084bd6219d91d655784f2aeee17d445e424827cb398.jpg)

![](images/d57584b9a7407e9d1deca70d405331d336618c478beef7d7a632ec5bd8576bcb.jpg)

linear space spanned by  $m$  translates of a kernel recovers the CF method of Oates et al. (2017). SGD has computational cost of  $\mathcal{O}(mdbt)$ , whereas CFs require  $\mathcal{O}(m^3 + m^2 d)$  due to the need to invert an  $m$ -dimensional matrix. Significant reduction in computational cost can also be obtained for ensembles: a combination of polynomial and kernel basis functions, as considered in South et al. (2020), would cost  $\mathcal{O}((md + d^k)bt)$  compared to the  $\mathcal{O}(m^3 + d^{3k} + m^2 + md^k)$  cost when the linear system is exactly solved. Furthermore, any hyper-parameters, such as kernel parameters, can be incorporated into the minimization procedure with SGD, so that nested computational loops are avoided.

Some of these speed-ups are illustrated on a toy example in Figure 1. Even for this moderately-sized problem, the use of SGD provides significant speed-ups. Additional experiments with values of  $m = 5000$  in Appendix D.1 show that larger speed-ups can be obtained for large scale problems.

# 4 Theoretical Assessment

In this section we present our novel theoretical results for CVs trained using SGD. All proofs are contained in Appendix A.

The first question is whether it is possible to obtain zero-variance CVs, i.e. can we find a  $u \in \mathcal{U}$  such that  $J(u) = \operatorname{Var}_{\Pi}[f - \mathcal{L}u] = 0$ . The answer is "yes" under regularity conditions on  $\Pi$  and  $\mathcal{L}$ , and whenever  $\mathcal{V}$  is large enough. In particular, a fixed parametric class may not be large enough, but we can consider a nested sequence of sets  $\mathcal{V}_1 \subseteq \mathcal{V}_2 \subseteq \ldots$  such that  $\cup_{p \in \mathbb{N}} \mathcal{V}_p$  is dense in  $\mathcal{U}$ . For example,  $\mathcal{V}_p$  could be polynomials of degree  $p$ , or NNs with  $p$  hidden units.

Proposition 1. Let  $\mathcal{U}$  be a normed space and  $\mathcal{L}:\mathcal{U}\to L^2 (\varPi)$  be a bounded linear operator. Consider a sequence of nested sets  $\mathcal{V}_1\subseteq \mathcal{V}_2\subseteq \ldots$  such that

$\cup_{p \in \mathbb{N}} \mathcal{V}_p$  is dense in  $\mathcal{U}$ . If  $\exists u \in \mathcal{U}$  that solves the Stein equation  $\mathcal{L}u = f - \Pi[f]$ , then  $\lim_{p \to \infty} \inf_{v \in \mathcal{V}_p} J(v) = 0$ .

Of course, the existence of a solution to the Stein equation needs to be verified. This point has not yet, to the best of our knowledge, been addressed in the literature on CVs. Our next result below provides regularity conditions for the existence of a solution when using  $\mathcal{L}_{\mathrm{SL}}$ , the Stein operator used in our experiments. Denote the Sobolev space  $W^{k,p}(\varPi)$  of functions whose weak derivatives of order  $k$  are in  $L^p (\varPi)$  and the Sobolev space  $W_{\mathrm{loc}}^{k,p}$  of functions whose  $p$ -th power weak derivatives of order  $k$  are locally integrable; these are formally defined in Appendix A.1. For a vector-valued function  $h:\mathbb{R}^d\to \mathbb{R}^p$  we let  $\| h\|_{L^p (\varPi)}:= (\sum_{i = 1}^d\| h_i\|_{L^p (\varPi)}^2)^{1 / 2}$ .

Proposition 2. Consider the vector space  $\mathcal{U} = W^{2,2}(\varPi)\cap W^{1,4}(\varPi)$  equipped with norm  $\| u\|_{\mathcal{U}}\coloneqq \max (\| u\|_{W^{1,4}(\varPi)},\| u\|_{W^{2,2}(\varPi)})$  . Then  $\mathcal{L}_{\mathrm{SL}}:\mathcal{U}\to L^2 (\varPi)$  is a bounded linear operator with  $\| \mathcal{L}_{\mathrm{SL}}\|_{\mathcal{U}\to L^2 (\varPi)}\leq 2(\| \nabla \log \pi \|_{L^4 (\varPi)}^2 +1)^{\frac{1}{2}}$

Furthermore, suppose that

(i)  $\int \| x\| _2^K\mathrm{d}\Pi (x) <   \infty$  for some  $K > 8$  
(ii)  $(\nabla \log \pi)(x)\cdot (x / \| x\| _2)\leq -r\| x\| _2^\alpha$  for some  $\alpha > - 1$ $r > 0$  , and all  $\| x\| _2 > M$  for some  $M > 0$  
(iii)  $|f(x)| \leq C_1 + C_2 \| x \|_2^\beta$  for some  $C_1, C_2 \geq 1$  and  $\beta < K / 4 - 2$ .

Then,  $\exists u\in \mathcal{U}$  that solves the Stein equation  $\mathcal{L}_{\mathrm{SL}}u = f - \Pi [f]$ .

The fact that the space  $\mathcal{U}$  in Proposition 2 is separable ensures that suitable approximating sets  $\nu_{p}$  can be constructed. For example, if  $\{u_i\}_{i=1}^{\infty}$  is a spanning set for  $\mathcal{U}$  then we may set  $\nu_{p} = \operatorname{span}(u_1, \ldots, u_p)$ , in which case  $\cup_{p \in \mathbb{N}} \nu_{p}$  is dense in  $\mathcal{U}$  so the result of Proposition 2 holds.

Notice that a solution to the Stein equation will not be unique, since one can introduce an additive constant. This motivates, in practice, the use of an additional regularizer  $\varOmega(\theta)$  to ensure uniqueness of the minimum of  $\theta \mapsto J(v_{\theta})$

In Appendix C of the Electronic Supplement we also recall a standard convergence result for SGD in settings where the objective is convex, focusing on the case where  $\mathcal{G}$  is a finite dimensional linear space. This result is thus applicable to polynomials and kernels, but not NN-based CVs.

# 5 Empirical Assessment

Here we assess our method on both synthetic problems and on problems arising in a Bayesian statistical context. Our aim is twofold; (i) to assess whether our learning procedure provides a speed-up compared to existing approaches, and (ii) to gain insight into which class of CV may be most appropriate for a given context. The Stein operator  $\mathcal{L}_{\mathrm{SL}}$  was used for all experiments. For the polynomial and kernel CVs, the regularizer  $\varOmega(\theta)=\|\theta\|_2^2$  was used, while for NN CVs the regularizer  $\varOmega(\theta)=\sum_{i=1}^{m}g_{\theta}(x_i)^2$  was used, following Wan et al. (2019). The regularization strength parameter  $\lambda$  was tuned by cross-validation.

Table 1: Mean absolute error (based on 20 repetitions) for polynomial-based  $CV$ , kernel-based  $CV$  and an ensemble of these, for the Genz benchmark (Genz, 1984). We took  $n = 1000$ ,  $m = 500$  and  $d = 1$ . The training time presented is for 25 epochs, averaged over repetitions for all integrands.  

<table><tr><td>Integrand f</td><td>MC</td><td>Poly.</td><td>CV</td><td>Ker.</td><td>CV</td><td>Poly.+Ker.</td><td>CV</td></tr><tr><td>Continuous</td><td>2.77e-03</td><td>3.21e-03</td><td></td><td>3.28e-04</td><td></td><td>1.85e-04</td><td></td></tr><tr><td>Corner Peak</td><td>5.76e-03</td><td>1.07e-03</td><td></td><td>9.27e-06</td><td></td><td>6.05e-06</td><td></td></tr><tr><td>Discontinuous</td><td>2.04e-02</td><td>1.32e-02</td><td></td><td>3.91e-03</td><td></td><td>2.65e-03</td><td></td></tr><tr><td>Gaussian Peak</td><td>1.47e-03</td><td>1.40e-03</td><td></td><td>1.24e-05</td><td></td><td>1.05e-05</td><td></td></tr><tr><td>Oscillatory</td><td>4.17e-03</td><td>1.06e-03</td><td></td><td>4.63e-06</td><td></td><td>3.90e-06</td><td></td></tr><tr><td>Product Peak</td><td>1.37e-03</td><td>1.32e-03</td><td></td><td>2.12e-05</td><td></td><td>2.52e-06</td><td></td></tr><tr><td>Time (sec.)</td><td>7.10e-02</td><td>4.30e+00</td><td></td><td>2.60e+00</td><td></td><td>5.70e+00</td><td></td></tr></table>

For some datasets, we employed two ensemble CVs: a sum of kernel and a polynomial (i.e., kernel + polynomial); and a sum including two kernels with different hyperparameters and a polynomial (i.e., multiple kernels + polynomial). Implementation details and further experiments are provided in Appendix D of the Electronic Supplement.

Genz Test Functions: The Genz functions are a standard benchmark used to evaluate a numerical integration method (Genz, 1984). These functions  $f$  exhibit discontinuities and sharp peaks, but nevertheless they can be exactly integrated. The purpose of this first experiment is simply to assess whether any variance reduction can be achieved using our general framework in challenging and pathological situations.<sup>6</sup> Results are shown in Table 1 for polynomial-based and kernel-based CVs, as well as an ensemble of both. The CVs are trained using SGD on the least-squares objective functional with batch size  $b = 8$  for 25 epochs. For each  $f$ , the mean absolute error (MAE) of polynomial CVs is always the largest while the linear combination of kernel and polynomial consistently performs the best. This is likely due to the increased flexibility of the CV. In all cases a substantial reduction in MAE was achieved, compared to MC. Full details and an extensive range of additional experiments are provided in Appendix D.2 of the Electronic Supplement.

Integrating Gaussian Processes: To automatically generate test problems, we modelled  $f$  as a Gaussian process (GP) and sampled  $(\varPi[f],f(x_1),\ldots ,f(x_n))$  from its Gaussian marginal; here the GP was centred and a squared-exponential covariance function was used, and the distribution  $\varPi$  was taken to be an  $L$ -component Gaussian mixture model. In this way infinitely many problem instances can be generated, of a similar nature to those arising in computer experiments

![](images/00bbb306505093f24cdff77625581cf9432f287df47cb7af2da742e77d5a714a.jpg)  
Fig.2: Integrating Gaussian Processes. Left and centre-left: The mean absolute error (based on 20 repetitions) of the CV estimators as a function of the training set size  $m$  and dimension  $d$ . Centre-right and right: Compute times for polynomial and kernel CVs as a function of  $m$  and  $d$ .

![](images/e8d392a98ecb9823e09263138456009ac96b8750e5653317391a4480e59b6c56.jpg)

![](images/9e7cba387b7bbf7e7165ba9ec7c42dc04bd4d49557df63e947f6a34ccf2a86ca.jpg)

(Kennedy and Hagan, 2001) and Bayesian numerical methods (O'Hagan, 1991; Briol et al., 2019). We compared CVs based on polynomials, kernels, and NNs (three-layer ResNet with ReLU activation with 50 neurons per layer).

Results are presented in Fig. 2, with implementational details in Appendix D.3 of the Electronic Supplement. The left-most panel presents the performance of each CV for minimising either  $\tilde{J}_m^{\mathrm{V}}$  or  $\tilde{J}_m^{\mathrm{LS}}$  in  $d = 1$ . Polynomials are not flexible enough for such complex integrands, but kernels and NNs can achieve substantial reduction in error. However, we found that the "effective" time requires to implement a NN, including initialization of SGD and selecting an appropriate learning rate, meant that NN were not time-competitive with the other methods considered. The center-left panel studies the impact of  $d$  on the performance of each method. The performance of polynomial and kernel CVs degrades rapidly with  $d$ , but this is not the case for NNs. In both panels,  $\tilde{J}_m^{\mathrm{LS}}$  leads to improved results compared to  $\tilde{J}_m^{\mathrm{V}}$ . The centre-right and right panels report computational times of linear system and mini-batch SGD as  $d$  and  $m$  grows. These two panels verify that mini-batch SGD has linear time complexity as  $n$  or  $d$  is increased, whilst exact solution of linear systems leads to exponential computational costs for polynomial and kernel CVs.

Parameter Inference for Ordinary Differential Equations: Here we consider the problem of inference for parameters  $\alpha, \beta, \gamma, \delta$  of the Lotka-Volterra equations  $\dot{x} = \alpha x - \beta xy$ ,  $\dot{y} = \delta xy - \gamma y$ , a popular ecological model for competing populations (Lotka, 1925; Volterra, 1926). Our experimental set up is identical to that used in Riabiz et al. (2020). Our task is to compute posterior means of these dynamic parameters based on datasets of size  $n$  arising as a subsample from Metropolis-adjusted Langevin algorithm output (Roberts and Tweedie, 1996); the full MCMC output provided the ground truth. Half of the sample was used to train CVs  $(m = \frac{n}{2})$  and a batch size of  $b = 8$  was used over 25 epochs in SGD based on the least-squares objective functional.

![](images/59d5397bb83ebd92237db8c95e113b9b1f8c4ec3875f1805afcc39543f718ecb.jpg)  
Fig.3: Parameter Inference for Ordinary Differential Equations. Each panel except the rightmost presents the mean absolute error (based on 20 repetitions) for approximation of posterior expectations of model parameters using MCMC output. The rightmost panel presents the computing time of training these CVs. Here "MC" represents the benchmark where no CV is used.

Fig. 3 displays the performance of different CVs under sizes of training dataset. In each case the standard MC estimate is outperformed, with ensemble of multiple kernels with a polynomial or the NN performing uniformly best. Due to the computational cost of training NNs as shown in the rightmost panel, we found the ensemble to be preferable. The ensemble also leads to a convex objective which is easier to minimize.

High-dimensional Bayesian Logistic Regression In this final example, we consider Bayesian logistic regression. We experimented on two different datasets: the Sonar data and the Madelon data. The Sonar dataset has dimension  $d = 61$ , which is lower than the  $d = 500$  of the Madelon dataset. Results were similar for both experiments, and the Sonar data is therefore relegated to Appendix D.6 of the Electronic Supplement.

The Madelon data is an artificial dataset, which was part of the NIPS/NeurIPS 2003 feature selection challenge (Guyon, 2003; Dua and Graff, 2017). This is a two-class classification problem with 500 continuous input variables. We denote by  $\beta$  the weight vector that includes all parameters to infer in the Bayesian logistic regression. MCMC was used to sample from the posterior of  $\beta$  with the Python interface to Stan (Carpenter et al., 2016). Our task is to approximate the posterior probability that an unlabeled data point  $z$  corresponds to label 1, rather than 0, based on a subset of size  $m$  from the MCMC output. Thus  $f(\beta) = (1 + \exp(-z^\top \beta))^{-1}$ . The entire chain was used to establish "ground truth" for the value of this integral.

In these experiments,  $J_{m}^{\mathrm{LS}}$  was used with  $m = n$  and batch sizes of  $b = 8$  over 25 epochs of SGD. Fig. 4 compares the performance of different CV methods. The two ensemble CVs and the NNs perform significantly better than other CVs. When  $m < 1000$ , the NNs and the CV with multiple kernels and a polynomial have similar performance, better than others. When  $m \geq 1000$ , the ensemble CV surpasses NNs. One possible explanation is that for all values of  $m$  we

![](images/1b42212cc430c5dc2579d9930ef6824a7618af040202988551baf5d0e923ad16.jpg)  
Fig. 4: Madelon Dataset. The mean absolute error (left) and compute times (right), as a function of the size  $m$  of the training set; based on 20 repetitions.

used the same multi-layer perceptron (MLP) with 6 layers and 20 nodes in each of them. Therefore, the NNs size (capacity) remains the same while the training data size  $m$  increases. Further growing the depth of NN could lead to an improved performance. Furthermore, the results for polynomials and kernels demonstrate that our general framework based on SGD can achieve comparable MAE with exactly solving the linear systems, but with a fraction of the associated computational overhead. The compute time of NN in Fig. 4 does not capture the time required to manually calibrate SGD, so that the "effective" compute time is much higher than reported.

# 6 Conclusion

This paper outlined a general framework for developing CVs using Stein operators and SGD. It was demonstrated that (i) the proposed training scheme leads to speed-ups compared to existing CV methods; (ii) novel CV methods (e.g., ensemble methods) can be easily developed; (iii) theoretical analysis can be performed in quite a general setting that simultaneously encompasses multiple CV methods. Further research could explore the use of other Stein classes and operators. In terms of Stein classes, one could consider the use of wavelets, which are known for their good performance for multi-scale function approximation, or other NN architectures which could provide further gains in high dimensions. Stein operators are not unique and one could explore parameterized operators (Ley and Swan, 2016) and include these parameters in the optimization scheme. Finally, one could construct novel CVs on other spaces, such as general smooth manifolds or countable spaces (Barp et al., 2018).

Acknowledgements The authors would like to thank Charline Le Lan for helpful discussions, and Wilson Chen, Marina Riabiz and Leah South for sharing MCMC samples from the model of atmospheric pollutants, the predator-prey

model and the logistic regression model respectively. CJO, ABD, FXB were also supported by the Lloyd's Register Foundation Programme on Data-Centric Engineering and the Alan Turing Institute under the EPSRC grant [EP/N510129/1]. FXB was supported by an Amazon Research Award on "Transfer Learning for Numerical Integration in Expensive Machine Learning Systems".

# A Proofs of Theoretical Results

# A.1 Some Elements from Functional Analysis

Let  $X$  and  $Y$  be two normed real vector spaces. A function  $f: X \to Y$  is called Lipschitz continuous if there exists a constant  $L$  such that,  $\forall x, x' \in X: \| f(x) - f(x') \|_Y \leq L \| x - x' \|_X$ . The smallest such  $L \geq 0$  is called the Lipschitz constant of  $f$ . The norm of a bounded linear operator  $\mathcal{L}: X \to Y$  is given by:  $\| \mathcal{L} \|_{X \to Y} := \inf \{ c \geq 0 : \| \mathcal{L}x \| \leq c \| y \| \forall x \in X \}$ . For  $1 \leq p < \infty$  we denote

$$
\begin{array}{l} L ^ {p} (\Pi) := \left\{f: \mathbb {R} ^ {d} \to \mathbb {R} \text {m e a s u r a b l e} \left| \| f \| _ {L ^ {p} (\Pi)} := \left(\int_ {\mathbb {R} ^ {d}} | f (x) | ^ {p} \Pi (\mathrm {d} x)\right) ^ {\frac {1}{p}} <   \infty \right. \right\}. \\ L _ {\mathrm {l o c}} ^ {p} := \left\{f: \mathbb {R} ^ {d} \to \mathbb {R} \text {m e a s u r a b l e} \Big | \left(\int_ {K} | f (x) | ^ {p} \mathrm {d} x\right) ^ {\frac {1}{p}} <   \infty , \forall \text {c o m p a c t} K \subset \mathbb {R} ^ {d} \right\}. \\ \end{array}
$$

As usual,  $L^p(\varPi)$  can be interpreted as a normed space via identification of functions that agree  $\varPi$ -almost everywhere on  $\mathbb{R}^d$ . Using this definition, we can now also define weighted Sobolev spaces of integer smoothness:

$$
\begin{array}{l} W ^ {k, p} (\Pi) := \left\{f \in L ^ {p} (\Pi) \Big | D ^ {\alpha} f \in L ^ {p} (\Pi) \forall | \alpha | \leq k \right\} \\ W _ {\mathrm {l o c}} ^ {k, p} := \left\{f \in L _ {\mathrm {l o c}} ^ {p} \Big | D ^ {\alpha} f \in L _ {\mathrm {l o c}} ^ {p} \forall | \alpha | \leq k \right\} \\ \end{array}
$$

In this definition,  $\alpha = (\alpha_{1},\ldots ,\alpha_{d})\in \mathbb{N}_{0}^{d}$  is a multi-index and  $D^{\alpha}$  denotes the weak derivative of order  $\alpha$ , i.e.  $D^{\alpha}f\coloneqq \partial^{|\alpha |}f / \partial x_1^{\alpha_1}\dots \partial x_d^{\alpha_d}$ . Recall that  $W^{k,p}(\varPi)$  can be interpreted as a normed space with norm  $\| u\|_{W^{k,p}(\varPi)}:=$ $(\sum_{i = 0}^{k}\sum_{\alpha :|\alpha | = i}\int |D^{\alpha}u(x)|^{p}\mathrm{d}\varPi (x))^{\frac{1}{p}}$ , again via identification of functions whose derivatives up to order  $|\alpha |\leq k$  agree  $\varPi$ -almost everywhere on  $\mathbb{R}^d$ .

# A.2 Proof of Proposition 1

Proof. Let  $u \in \mathcal{U}$  solve the Stein equation  $\mathcal{L}u = f - \Pi[f]$ . Since  $\mathcal{L}$  is a bounded linear operator between normed spaces,

$$
J (v) = \| f - \Pi [ f ] - \mathcal {L} v \| _ {L ^ {2} (\varPi)} ^ {2} = \| \mathcal {L} u - \mathcal {L} v \| _ {L ^ {2} (\varPi)} ^ {2} \leq \| \mathcal {L} \| _ {\mathcal {U} \to L ^ {2} (\varPi)} ^ {2} \| u - v \| _ {\mathcal {U}} ^ {2}
$$

where  $\| \mathcal{L}\|_{\mathcal{U}\to \mathcal{L}^2 (\varPi)} < \infty$ . Fix  $\epsilon >0$ . Since  $u\in \mathcal{U}$  and  $\cup_{p\in \mathbb{N}}\mathcal{V}_p$  is dense in  $\mathcal{U}$ , there exists  $v\in \cup_{p\in \mathbb{N}}\mathcal{V}_p$  such that  $\| u - v\|_{\mathcal{U}} < \epsilon$ . In particular, there exists  $q\in \mathbb{N}$  such that  $v\in \mathcal{V}_q$ . Moreover, since  $\mathcal{V}_q\subseteq \mathcal{V}_p$  for all  $q\leq p$ , the function  $p\mapsto \inf_{v\in \mathcal{V}_p}J(v)$  is non-increasing. Thus

$$
0 \leq \lim _ {p \to \infty} \inf _ {v \in \mathcal {V} _ {p}} J (v) \leq \inf _ {v \in \mathcal {V} _ {q}} J (v) \leq \| \mathcal {L} \| _ {\mathcal {U} \to L ^ {2} (\varPi)} ^ {2} \inf _ {v \in \mathcal {V} _ {q}} \| u - v \| _ {\mathcal {U}} ^ {2} \leq \| \mathcal {L} \| _ {\mathcal {U} \to L ^ {2} (\varPi)} ^ {2} \epsilon^ {2}.
$$

Since  $\epsilon > 0$  was arbitrary, the right hand side can be made arbitrarily small.

# A.3 Proof of Proposition 2

Proof. First we will show that  $\mathcal{L}_{\mathrm{SL}}$  is a bounded linear operator from  $\mathcal{U} = W^{2,2}(\varPi)\cap W^{1,4}(\varPi)$  to  $L^2 (\varPi)$ . To this end:

$$
\begin{array}{l} \left\| \mathcal {L} _ {\mathrm {S L}} u - \mathcal {L} _ {\mathrm {S L}} v \right\| _ {L ^ {2} (\Pi)} ^ {2} = \left\| \nabla \log \pi \cdot \nabla (u - v) + \nabla \cdot \nabla (u - v) \right\| _ {L ^ {2} (\Pi)} ^ {2} (3) \\ \leq 2 \left[ \| \nabla \log \pi \cdot \nabla (u - v) \| _ {L ^ {2} (\varPi)} ^ {2} + \| \nabla \cdot \nabla (u - v) \| _ {L ^ {2} (\varPi)} ^ {2} \right] (4) \\ \leq 2 \left[ \| \nabla \log \pi \| _ {L ^ {4} (\Pi)} ^ {2} \| \nabla (u - v) \| _ {L ^ {4} (\Pi)} ^ {2} + \| u - v \| _ {W ^ {2, 2} (\Pi)} ^ {2} \right] (5) \\ \leq 2 \left(\| \nabla \log \pi \| _ {L ^ {4} (\varPi)} ^ {2} + 1\right) \left(\| u - v \| _ {W ^ {1, 4} (\varPi)} ^ {2} + \| u - v \| _ {W ^ {2, 2} (\varPi)} ^ {2}\right), (6) \\ \leq 4 \left(\| \nabla \log \pi \| _ {L ^ {4} (\varPi)} ^ {2} + 1\right) \max  \left(\| u - v \| _ {W ^ {1, 4} (\varPi)}, \| u - v \| _ {W ^ {2, 2} (\varPi)}\right) ^ {2} \\ \end{array}
$$

Equation (3) follows by definition of the Stein operator, Eq. 4 follows from the fact that  $(a + b)^2 \leq 2(a^2 + b^2)$ . Equation (5) follows from the vector-valued Hölder inequality together with the definition of  $\| \cdot \|_{W^{2,2}(\varPi)}$ . Equation (6) follows from the definition of  $\| \cdot \|_{W^{1,4}(\varPi)}$ . Thus  $\mathcal{L}_{\mathrm{SL}}$  is a bounded linear operator as claimed, and moreover  $\| \mathcal{L}_{\mathrm{SL}} \|_{\mathcal{U} \to L^2(\varPi)} \leq 2 (\| \nabla \log \pi \|_{L^4(\varPi)}^2 + 1)^{\frac{1}{2}}$ .

The second task is to establish that there exists a solution to the Stein equation  $\mathcal{L}_{\mathrm{SL}}u = f - \varPi [f]$ . For this we leverage Pardoux and Vertennikov (2001, Theorem 1) which states that, if conditions (ii), (iii) hold, there exists a solution  $u$  to the Stein equation which is continuous and belongs to  $W_{\mathrm{loc}}^{2,q}$  for all  $q > 1$ . Moreover,  $\forall m > \beta + 2$  there exists  $C_m$  such that  $|u(x)| + |\nabla u(x)| \leq C_m(1 + |x|^m)$  for all  $x \in \mathbb{R}^d$ . By assumption (i) it follows that  $u \in W^{1,4}(\varPi)$ . Moreover, since  $\pi$  was assumed to be smooth (recall, this was assumed at the outset in Section 1), standard regularity results imply that  $u$  is smooth and so, is a classical solution. We can therefore write

$$
\left| \Delta u (x) \right| \leq | f (x) | + \left| \Pi (f) \right| + \left| \nabla \log \pi (x) \cdot \nabla u (x) \right|, \quad x \in \mathbb {R} ^ {d},
$$

so that  $\| \varDelta u\|_{L^2 (\varPi)}\leq 2\| f\|_{L^2 (\varPi)} + \| \nabla \log \pi \|_{L^4 (\varPi)}\| u\|_{W^{1,4}(\varPi)} < \infty$ . It follows that  $u\in W^{2,2}(\varPi)\cap W^{1,4}(\varPi)$ , as claimed.

# Bibliography

Anastasiou, A., Barp, A., Briol, F.-X., Ebner, B., Gaunt, R. E., Ghaderinezhad, F., Gorham, J., Gretton, A., Ley, C., Liu, Q., Mackey, L., Oates, C. J., Reinert, G., and Swan, Y. (2021). Stein's method meets statistics: A review of some recent developments. arXiv:2105.03481.  
Andradóttir, S., Heyman, D. P., and Ott, T. J. (1993). Variance reduction through smoothing and control variates for Markov chain simulations. ACM Transactions on Modeling and Computer Simulation, 3(3):167-189.  
Assaraf, R. and Caffarel, M. (1999). Zero-variance principle for Monte Carlo algorithms. Physical Review Letters, 83(23):4682.  
Baker, J., Fearnhead, P., Fox, E. B., and Nemeth, C. (2019). Control variates for stochastic gradient MCMC. Statistics and Computing, 29:599-615.  
Barbour, A. D. (1988). Stein's method and Poisson process convergence. Journal of Applied Probability, 25:175-184.  
Barp, A., Briol, F.-X., Duncan, A. B., Girolami, M., and Mackey, L. (2019). Minimum Stein discrepancy estimators. In Neural Information Processing Systems, pages 12964-12976.  
Barp, A., Oates, C. J., Porcu, E., and Girolami, M. (2018). A Riemannian-Stein kernel method. arXiv:1810.04946.  
Belomestny, D., Iosipoi, L., Moulines, E., Naumov, A., and Samsonov, S. (2020). Variance reduction for Markov chains with application to MCMC. Statistics and Computing, 30:973-997.  
Belomestny, D., Iosipoi, L., and Zhivotovskiy, N. (2018). Variance reduction via empirical variance minimization: convergence and complexity. Doklady Mathematics, 98:494-497.  
Belomestny, D., Moulines, E., Shagadatov, N., and Urusov, M. (2019). Variance reduction for MCMC methods via martingale representations. arXiv:1903.0737.  
Bottou, L., Curtis, F. E., and Nocedal, J. (2018). Optimization methods for large-scale machine learning. SIAM Review, 60(2):223-311.  
Briol, F.-X., Oates, C. J., Girolami, M., Osborne, M. A., and Sejdinovic, D. (2019). Probabilistic integration: A role in statistical computation? (with discussion). Statistical Science, 34(1):1-22.  
Brosse, N., Durmus, A., Meyn, S., and Moulines, E. (2018). Diffusion approximations and control variates for MCMC. arXiv:1808.01665.  
Carpenter, B., Gelman, A., Hoffman, M., Lee, D., Goodrich, B., Betancourt, M., Brubaker, M. A., Li, P., and Riddell, A. (2016). Stan: A Probabilistic Programming Language. Journal of Statistical Software, 76(1):1-32.  
Chau, N. H., Moulines, E., Rásonyi, M., Sabanis, S., and Zhang, Y. (2019). On stochastic gradient Langevin dynamics with dependent data streams: the fully non-convex case. arXiv:1905.13142.  
Chen, L. H. Y., Goldstein, L., and Shao, Q.-M. (2010). Normal Approximation by Stein's Method. Springer.

Chen, W. Y., Barp, A., Briol, F.-X., Gorham, J., Girolami, M., Mackey, L., and Oates, C. J. (2019). Stein point Markov chain Monte Carlo. In International Conference on Machine Learning, PMLR 97, pages 1011-1021.  
Chen, W. Y., Mackey, L., Gorham, J., Briol, F.-X., and Oates, C. J. (2018). Stein points. In Proceedings of the International Conference on Machine Learning, PMLR 80:843-852.  
Chwialkowski, K., Strathmann, H., and Gretton, A. (2016). A kernel test of goodness of fit. International Conference on Machine Learning, 48:2606-2615.  
Dellaportas, P. and Kontoyiannis, I. (2012). Control variates for estimation based on reversible Markov chain Monte Carlo samplers. Journal of the Royal Statistical Society Series B: Statistical Methodology, 74(1):133-161.  
Dua, D. and Graff, C. (2017). UCI machine learning repository.  
Friel, N., Mira, A., and Oates, C. J. (2014). Exploiting multi-core architectures for reduced-variance estimation with intractable likelihoods. Bayesian Analysis, 11(1):215-245.  
Genz, A. (1984). Testing multidimensional integration routines. In Proceedings of the International Conference on Tools, Methods and Languages for Scientific and Engineering Computation, pages 81-94.  
Gorham, J., Duncan, A., Mackey, L., and Vollmer, S. (2019). Measuring sample quality with diffusions. Annals of Applied Probability, 29(5):2884-2928.  
Gorham, J. and Mackey, L. (2015). Measuring sample quality with Stein's method. In Advances in Neural Information Processing Systems, pages 226-234.  
Gorham, J. and Mackey, L. (2017). Measuring sample quality with kernels. In Proceedings of the International Conference on Machine Learning, pages 1292-1301.  
Gorman, R. P. and Sejnowski, T. J. (1988). Analysis of hidden units in a layered network trained to classify sonar targets. *Neural networks*, 1(1):75-89.  
Grathwohl, W., Choi, D., Wu, Y., Roeder, G., and Duvenaud, D. (2018). Backpropagation through the void: Optimizing control variates for black-box gradient estimation. In International Conference on Learning Representations.  
Greensmith, E., Bartlett, P. L., and Baxter, J. (2004). Variance reduction techniques for gradient estimates in reinforcement learning. Journal of Machine Learning Research, 5:1471-1530.  
Guyon, I. (2003). Design of experiments for the NIPS 2003 variable selection benchmark. Technical report.  
Hammer, H. and Tjelmeland, H. (2008). Control variates for the Metropolis-Hastings algorithm. Scandinavian Journal of Statistics, 35(3):400-414.  
Henderson, S. G. and Glynn, P. W. (2002). Approximating martingales for variance reduction in Markov process simulation. Mathematics of Operations Research, 27(2):253-271.  
Hickernell, F. J., Lemieux, C., and Owen, A. B. (2005). Control variates for quasi-Monte Carlo. Statistical Science, 20(1):1-31.  
Kennedy, M. C. and Hagan, A. O. (2001). Bayesian calibration of computer models. Journal of the Royal Statistical Society Series B: Statistical Methodology, 63(3):425-464.

Leluc, R., Portier, F., and Segers, J. (2019). Control variate selection for Monte Carlo integration. arXiv:1906.10920.  
Ley, C. and Swan, Y. (2016). Parametric Stein operators and variance bounds. Brazilian Journal of Probability and Statistics, 30(2).  
Liu, H., Feng, Y., Mao, Y., Zhou, D., Peng, J., and Liu, Q. (2018). Action-dependent control variates for policy optimization via Stein's identity. In International Conference on Learning Representation.  
Liu, Q. and Lee, J. D. (2017). Black-box importance sampling. In Proceedings of the International Conference on Artificial Intelligence and Statistics, pages 952-961.  
Liu, Q., Lee, J. D., and Jordan, M. I. (2016). A kernelized Stein discrepancy for goodness-of-fit tests and model evaluation. In International Conference on Machine Learning, pages 276-284.  
Liu, Q. and Wang, D. (2016). Stein variational gradient descent: A general purpose Bayesian inference algorithm. In Advances in Neural Information Processing Systems.  
Liu, S., Kanamori, T., Jitkrittum, W., and Chen, Y. (2019). Fisher efficient inference of intractable models. In Neural Information Processing Systems, pages 8793-8803.  
Lotka, A. J. (1925). Principles of physical biology. Baltimore: Waverly.  
Mira, A., Solgi, R., and Imparato, D. (2013). Zero variance Markov chain Monte Carlo for Bayesian estimators. Statistics and Computing, 23(5):653-662.  
Newton, N. J. (1994). Variance reduction for simulated diffusions. SIAM Journal on Applied Mathematics, 54(6):1780-1805.  
Oates, C. J., Cockayne, J., Briol, F.-X., and Girolami, M. (2019). Convergence rates for a class of estimators based on Stein's identity. Bernoulli, 25(2):1141-1159.  
Oates, C. J., Girolami, M., and Chopin, N. (2017). Control functionals for Monte Carlo integration. Journal of the Royal Statistical Society B: Statistical Methodology, 79(3):695-718.  
Oates, C. J., Papamarkou, T., and Girolami, M. (2016). The controlled thermodynamic integral for Bayesian model comparison. Journal of the American Statistical Association.  
O'Hagan, A. (1991). Bayes-Hermite quadrature. Journal of Statistical Planning and Inference, 29:245-260.  
Paisley, J., Blei, D., and Jordan, M. (2012). Variational Bayesian inference with stochastic search. In International Conference on Machine Learning.  
Papamarkou, T., Mira, A., and Girolami, M. (2014). Zero variance differential geometric Markov chain Monte Carlo algorithms. *Bayesian Analysis*, 9(1):97-128.  
Pardoux, E. and Vertennikov, A. Y. (2001). On the Poisson equation and diffusion approximation. I. Annals of Probability, 29(3):1061-1085.  
Polyak, B. T. and Juditsky, A. B. (1992). Acceleration of stochastic approximation by averaging. SIAM Journal on Control and Optimization, 30(4):838-855.  
Portier, F. and Segers, J. (2019). Monte Carlo integration with a growing number of control variates. Journal of Applied Probability, 56(4):1168-1186.

Raginsky, M., Rakhlin, A., and Telgarsky, M. (2017). Non-convex learning via stochastic gradient Langevin dynamics: a non-asymptotic analysis. In Proceedings of the 2017 Conference on Learning Theory, PMLR 65, pages 1674-1703.  
Ranganath, R., Altosaar, J., Tran, D., and Blei, D. M. (2016). Operator variational inference. In Advances in Neural Information Processing Systems, pages 496-504.  
Ranganath, R., Gerrish, S., and Blei, D. M. (2014). Black box variational inference. In Artificial Intelligence and Statistics, pages 814-822.  
Rasmussen, C. and Williams, C. (2006). Gaussian Processes for Machine Learning. MIT Press.  
Riabiz, M., Chen, W., Cockayne, J., Swietach, P., Niederer, S. A., Mackey, L., and Oates, C. J. (2020). Optimal thinning of MCMC output. arXiv:2005.03952.  
Roberts, G. O. and Tweedie, R. L. (1996). Exponential convergence of Langevin distributions and their discrete approximations. Bernoulli, 2(4):341-363.  
Ross, N. (2011). Fundamentals of Stein's method. *Probability Surveys*, 8:210-293.  
Ruppert, D., Wand, M. P., and Carroll, R. J. (2003). Semiparametric regression. Cambridge University Press.  
South, L. F., Karvonen, T., Nemeth, C., Girolami, M., and Oates, C. J. (2020). Semi-exact control functionals from Sard's method. arXiv:2002.00033.  
South, L. F., Oates, C. J., Mira, A., and Drovandi, C. (2019). Regularised zero-variance control variates for high-dimensional variance reduction. arXiv:1811.05073.  
Stein, C. (1972). A bound for the error in the normal approximation to the distribution of a sum of dependent random variables. In Proceedings of 6th Berkeley Symposium on Mathematical Statistics and Probability, pages 583-602. University of California Press.  
Tucker, G., Mnih, A., Maddison, C. J., Lawson, J., and Sohl-Dickstein, J. (2017). Rebar: Low-variance, unbiased gradient estimates for discrete latent variable models. In Advances in Neural Information Processing Systems, pages 2627-2636.  
Volterra, V. (1926). Fluctuations in the abundance of a species considered mathematically. Nature, 118:558-560.  
Wan, R., Zhong, M., Xiong, H., and Zhu, Z. (2019). Neural control variates for monte carlo variance reduction. Joint European Conference on Machine Learning and Knowledge Discovery in Databases, pages 533-547.  
Wang, C., Chen, X., Smola, A., and Xing, E. P. (2013). Variance reduction for stochastic gradient optimization. In Advances in Neural Information Processing Systems, pages 181-189.  
Widrow, B. and Hoff, M. E. (1960). Adaptive switching circuits. Technical report. Yang, J., Liu, Q., Rao, V., and Neville, J. (2018). Goodness-of-fit testing for discrete distributions via Stein discrepancy. In International Conference on Machine Learning, pages 5561-5570.  
Zhang, T. (2004). Solving large scale linear prediction problems using stochastic gradient descent algorithms. In International Conference on Machine Learning, page 116.

Zhang, Y., Akyildiz, O. D., Damoulas, T., and Sabanis, S. (2019). Nonasymptotic estimates for stochastic gradient Langevin dynamics under local conditions in nonconvex optimization. arXiv:1910.03008.

# Electronic Supplement

The following document supplements the paper Scalable Control Variates for Monte Carlo Methods via Stochastic Optimization. In Appendix B, we review existing methodology for CVs based on polynomials and kernels. Appendix C discusses stochastic convex optimization in from a theoretical standpoint. Finally, Appendix D contains a detailed exposition of the experimental setup in the paper for reproducibility, and provides additional results.

# B Additional Background on Control variates

Let  $\{x_{i}\}_{i = 1}^{n}$  be a set containing approximate samples from  $\varPi$ . The classic approach to CVs is based on data-splitting, such that a CV  $g$  is constructed based on a subset of the samples  $\{x_{i}\}_{i = 1}^{m}$ , then a MC estimator based on  $f - g$  is evaluated using the remainder of the samples,  $\{x_{i}\}_{i = m + 1}^{n}$ . Thus  $\varPi[f]$  is approximated using the CV estimator

$$
\frac {1}{(n - m)} \sum_ {i = m + 1} ^ {n} (f (x _ {i}) - g (x _ {i}))
$$

where  $g(\cdot) = g(\cdot ;x_1,\ldots ,x_m)$ . If the  $x_{i}$  are independent samples from  $\varPi$  then such a CV estimator is unbiased. It is also common practice to use the same set  $\{x_i\}_{i = 1}^n$  for both the construction of  $g$  and evaluation of the MC estimator; in this case the estimator is biased in general but may enjoy superior mean square error.

In this section we recall existing approaches to constructing CVs, providing references to existing literature where appropriate.

# B.1 Control variates based on Polynomials

As pointed out in the main text, the polynomial CVs of Assaraf and Caffarel (1999); Mira et al. (2013); Papamarkou et al. (2014); South et al. (2019) are based on  $\mathcal{L}_{\mathrm{SL}}$  and take the form:

$$
g _ {\theta} (x) = \mathcal {L} _ {\mathrm {S L}} v _ {\theta} (x) = \Delta_ {x} v _ {\theta} (x) + \nabla_ {x} v _ {\theta} (x) \cdot \nabla_ {x} \log \pi (x),
$$

where  $v_{\theta}(x)$  is a polynomial of order  $k \in \mathbb{N}$ . For first order polynomials (i.e.  $k = 1$  and  $p = d$ ), we have  $v_{\theta}(x) = \sum_{i=1}^{d} \theta_i x_i$  where  $\theta = (\theta_1, \ldots, \theta_d) \in \mathbb{R}^d$ , and the CV estimator is of the form:  $g_{\theta}(x) = \theta \cdot \nabla_x \log \pi(x)$ . Note that the constant term is not included, since this is in the null space of  $\mathcal{L}_{\mathrm{SL}}$ . More generally, for an arbitrary polynomial of order  $k$ ,

$$
v _ {\theta} (x) = \sum_ {j = 1} ^ {p} \theta_ {j} x _ {1} ^ {\alpha_ {j 1}} \dots x _ {d} ^ {\alpha_ {j d}},
$$

for some  $\theta = (\theta_1, \ldots, \theta_p) \in \mathbb{R}^p$  and where the rows of the matrix  $\alpha \in \mathbb{Z}^{p \times d}$  are multi-indices containing polynomial coefficients such that the polynomial has total degree  $k \geq 1$ :  $1 \leq \sum_{l=1}^{d} \alpha_{jl} \leq p$ . The total number of polynomials satisfying

this condition is  $p = \binom{d+k}{d} - 1$ . The CVs based on such polynomials take the form  $g_{\theta}(x) = \theta \cdot b(x)$ , where the vector  $b(x) = (b_1(x), \ldots, b_p(x))$  has components:

$$
\begin{array}{l} b _ {j} (x) = \left[ \sum_ {l = 1} ^ {d} \max  \left(0, \alpha_ {j l}\right) x _ {l} ^ {\alpha_ {j l} - 1} \frac {\partial \log \pi}{\partial x _ {l}} \prod_ {z = 1, z \neq l} ^ {d} x _ {z} ^ {\alpha_ {j z}} \right] \\ + \left[ \max  \left(0, \alpha_ {j l} \left(\alpha_ {j l} - 1\right)\right) x _ {l} ^ {\alpha_ {j l} - 2} \prod_ {z = 1, z \neq l} ^ {d} x _ {z} ^ {\alpha_ {j z}} \right] \\ \end{array}
$$

for  $j = 1, \dots, p$ ; see Appendix A of South et al. (2019). The value of  $\theta$  which minimizes the least-squares objective  $\hat{J}_m^{\mathrm{LS}}$  is given by  $\theta_m^* = \hat{V}_m^{-1}\hat{C}_m$  with:

$$
\begin{array}{l} \hat {V} _ {m} = \frac {1}{(m - 1)} \sum_ {i = 1} ^ {m} \left(b (x _ {i}) - \frac {1}{m} \sum_ {i = 1} ^ {m} b (x _ {i})\right) \left(b (x _ {i}) - \frac {1}{m} \sum_ {i = 1} ^ {m} b (x _ {i})\right) ^ {\top}, \\ \hat {C} _ {m} = \frac {1}{(m - 1)} \sum_ {i = 1} ^ {m} \left(f (x _ {i}) - \frac {1}{m} \sum_ {i = 1} ^ {m} f (x _ {i})\right) \left(b (x _ {i}) - \frac {1}{m} \sum_ {i = 1} ^ {m} b (x _ {i})\right) ^ {\top}. \\ \end{array}
$$

The size  $m$  of the training dataset is required to be sufficiently large to ensure that the matrix  $\hat{V}_m$  is non-singular, otherwise additional regularisation is required (South et al., 2019). Exact solution of this linear system for  $\theta_m^*$  requires a computational cost of  $O(p^3)$ , which can be prohibitive since  $p$  increases rapidly with both  $d$  and  $k$ .

# B.2 Control Functionals: Control Variates based on Reproducing Kernels

CFs are CVs constructed using a nonparametric kernel-based interpolant. Let  $k: \mathbb{R}^d \times \mathbb{R}^d \to \mathbb{R}$  be a symmetric positive definite kernel with corresponding reproducing kernel Hilbert space  $\mathcal{H}_k$ . Oates et al. (2017) noted that, under some regularity conditions, the kernels

$$
\begin{array}{l} k _ {0} (x, y) := \nabla_ {x} \cdot \nabla_ {y} k (x, y) + \nabla_ {x} k (x, y) \cdot \nabla_ {y} \log \pi (y) \\ + \nabla_ {y} k (x, y) \cdot \nabla_ {x} \log \pi (x) + k (x, y) \nabla_ {x} \log \pi (x) \cdot \nabla_ {y} \log \pi (y), \tag {7} \\ \end{array}
$$

and  $k_{+}(x,y) \coloneqq k_{0}(x,y) + \sigma^{2}$  for  $\sigma > 0$  are also reproducing kernels with corresponding RKHS respectively denoted  $\mathcal{H}_{k_0}$  and  $\mathcal{H}_{k_{+}}$ . More specifically,  $\mathcal{H}_{k_{+}}$  is just  $\mathcal{H}_{k_0}$  with the addition of constant functions. The RKHS  $\mathcal{H}_{k_{+}}$  can be used to approximate the integrand  $f$  as follows:

$$
\tilde {f} _ {\sigma} \in \arg \min  \left\{\| h \| _ {\mathcal {H} _ {+}} \text {s . t .} h \in \mathcal {H} _ {+}, h (x _ {i}) = f (x _ {i}), i = 1, \dots , m \right\}.
$$

Under regularity conditions this provides a unique approximation of the form (see e.g. Proposition 1 in Briol et al. (2019)):

$$
\tilde {f} _ {\sigma} (x) = k _ {+} (x, X) k _ {+} (X, X) ^ {- 1} f (X),
$$

where we have used the matrix notation  $[k_{+}(x,X)]_{i} = k_{+}(x,x_{i}),[f(X)]_{i} = f(x_{i})$  and  $[k_{+}(X,X)]_{i,j} = k_{+}(x_{i},x_{j})$  for  $i,j\in \{1,\ldots ,m\}$ . The integral of this approximation can be obtained in closed form:

$$
\Pi [ \tilde {f} _ {\sigma} ] = \sigma^ {2} \mathbf {1} ^ {\top} k _ {+} (X, X) ^ {- 1} f (X),
$$

where  $\mathbf{1}$  is the vector  $(1,\ldots ,1)^{\top}$ . Finally, the control functional is therefore given by  $g_{\sigma}(x) = \tilde{f}_{\sigma}(x) - \Pi [\tilde{f}_{\sigma}]$ , which takes the form:

$$
g _ {\sigma} (x) := \left(k _ {+} (x, X) - \sigma^ {2} \mathbf {1} ^ {\top}\right) k _ {+} (X, X) ^ {- 1} f (X).
$$

To remove the dependence on the regularization due to  $\sigma$ , we let  $\sigma \to \infty$  and get the CV (Oates et al., 2017):

$$
g (x) = k _ {0} (x, X) k _ {0} (X, X) ^ {- 1} \left[ f (X) - \left(\frac {\mathbf {1} ^ {\top} k _ {0} (X , X) ^ {- 1} f (X)}{\mathbf {1} ^ {\top} k _ {0} (X , X) ^ {- 1} \mathbf {1}}\right) \mathbf {1} \right].
$$

Properties of control functional estimators have been detailed in Barp et al. (2018); Oates et al. (2019, 2017).

# B.3 Control variates Based on Ensembles of Kernels and Polynomials

In our experiments, we also employed a linear combination (or ensemble) of CVs, one based on a kernel and the other on a polynomial. Given a training set  $X = \{x_{i}\}_{i=1}^{m}$ , the CV is given by:

$$
\begin{array}{l} g _ {\theta} (x) = \Delta_ {x} \Phi_ {\bar {\theta}} (x) + \nabla_ {x} \Phi_ {\bar {\theta}} (x) \cdot \nabla_ {x} \log \pi (x) + \bar {\theta} \cdot k _ {0} (x, X) \\ = \bar {\theta} ^ {\top} b (x) + \bar {\theta} \cdot k _ {0} (x, X), \\ \end{array}
$$

where  $\theta = (\tilde{\theta},\bar{\theta})$ ,  $\tilde{\theta} = (\theta_{1},\dots,\theta_{p})^{\top}$ ,  $\bar{\theta} = (\bar{\theta}_{1},\dots,\bar{\theta}_{m})^{\top}$ ,  $\varPhi_{\tilde{\theta}}(x)$  is some polynomial of order  $k\in \mathbb{N}$ .

This form of CV was proposed in (South et al., 2020) under the semi-exact control functionals, where the authors derived a closed-form expression for the parameter vector  $\theta$  under the requirements that: (i)  $g_{\theta}(x_i) = f(x_i)$  for  $i = 1,\dots,m$  and (ii)  $g_{\theta} = f$  whenever  $f$  belongs to a user-specified finite-dimensional vector space spanned by  $b_{1},\ldots ,b_{p}$ . Requirement (ii) is an exactness condition, which motivated the name semi-exact. Let

$$
B = \left[ \begin{array}{c c c c} 1 & b _ {1} (x _ {1}) & \dots & b _ {p} (x _ {1}) \\ \vdots & \vdots & \vdots & \vdots \\ 1 & b _ {1} (x _ {m}) & \dots & b _ {p} (x _ {m}) \end{array} \right].
$$

Then, under regularity conditions, South et al. (2020) showed that  $\tilde{\theta}$  and  $\bar{\theta}$  can be found by solving:

$$
\left[ \begin{array}{c c} k _ {0} (X, X) & B \\ B ^ {\top} & \mathbf {0} _ {p \times p} \end{array} \right] \left[ \begin{array}{c} \tilde {\theta} \\ \bar {\theta} \end{array} \right] = \left[ \begin{array}{c} f (X) \\ \mathbf {0} _ {p \times 1} \end{array} \right],
$$

where  $\mathbf{0}_{p\times 1}$  is a  $p\times 1$  column vector of zeros and  $\mathbf{0}_{p\times p}$  is a  $p\times p$  matrix of zeros. For the experiments in this paper we do not enforce exactness constraints for mini-batch SGD algorithm; as shown in Figure 8, the performance of ensemble CVs (a kernel with a polynomial) trained by mini-batch SGD and solving linear system is comparable.

# C Convex Stochastic Optimization

The following result establishes convergence over a fixed set  $\mathcal{V}_p$  which is linear, both in the idealized scenario where we may directly sample from  $\varPi$  and in the practical scenario where we approximate  $\varPi$  with MCMC. Let  $\sigma_{\mathrm{min}}(M)$  and  $\sigma_{\mathrm{max}}(M)$  denote the minimum and maximum singular values of a matrix  $M$ .

Proposition 3. Let  $\mathcal{L}:\mathcal{U}\to L^2 (\varGamma)$  be a bounded linear operator for some distribution  $\varGamma$  on  $\mathbb{R}^d$  and let  $\tilde{J} (\theta)\coloneqq \| f - \theta_0 - \mathcal{L}v_\theta \|_{L^2 (\varGamma)}^2$  for  $\theta \in \mathbb{R}^{p + 1}$ . Assume that  $\exists u\in \mathcal{U}$  solving the Stein equation  $\mathcal{L}u = f - \Pi [f]$ . Furthermore, assume:

- Model: Any  $v \in \mathcal{V}_p$  can be expressed as  $v_{\theta} = \sum_{i=1}^{p} \theta_i u_i$  where  $u_1, \ldots, u_p \in \mathcal{U}$ . Furthermore, letting  $\psi_0 := 1$  and  $\psi_i := \mathcal{L} u_i$ , we assume that the  $\{\psi_i\}_{i=0}^p$  are linearly independent in  $L^2(\Gamma)$ .  
- Optimizer: The random variables  $x_{i}^{(t)}$  are distributed according to  $\Gamma$ , such that  $x_{i}^{(s)}$  and  $x_{j}^{(t)}$  are independent whenever  $s \neq t$ . Let  $\theta^{(t)}$  denote the  $t$ -th iteration of SGD, with stochastic gradient at step  $t$  based on batch  $(x_{i}^{(t)})_{i=1}^{b}$ . Let  $M_{i,j} := \Gamma[\psi_i \psi_j]$  and  $[M_b^{(t)}]_{i,j} := \frac{1}{b} \sum_{k=1}^{b} \psi_i(x_k^{(t)}) \psi_j(x_k^{(t)})$ . Suppose the learning rate  $(\alpha_t)_{t \in \mathbb{N}}$  satisfies:

$$
\begin{array}{l} \alpha_ {t} = \frac {\beta}{\gamma + t}, \quad \beta > \frac {1}{2 \sigma_ {\min} (M)}, \quad \gamma > 0, \\ \alpha_ {1} \leq \frac {\sigma_ {\operatorname* {m i n}} (M ^ {2})}{2 \sigma_ {\operatorname* {m a x}} (M) (\sigma_ {\operatorname* {m a x}} (\mathbb {E} [ (M _ {b} ^ {(1)}) ^ {2} ]) + \sigma_ {\operatorname* {m i n}} (M ^ {2}))} \\ \end{array}
$$

Then, there exists  $\nu \geq 0$  such that

$$
\mathbb {E} [ \tilde {\mathcal {J}} (\theta^ {(t)}) ] \leq \frac {\nu}{\gamma + t} + \| \mathcal {L} \| _ {\mathcal {U} \to L ^ {2} (\varGamma)} ^ {2} \inf _ {v \in \mathcal {V} _ {p}} \| u - v \| _ {\mathcal {U}} ^ {2}.
$$

The result is in expectation with respect to the law of  $x_{i}^{(t)}$ , and guarantees that the CVs trained with SGD will converge to the optimal CV of the form  $g = \mathcal{L}v$ ,  $v \in \mathcal{V}_p$ . The second term is an upper bound on  $\inf_{v \in \mathcal{V}_p} J(v)$ , which will be zero when the assumptions of Proposition 1 or Proposition 2 hold. The case  $\Gamma = \Pi$  corresponds to minimization of  $J(v)$  over  $v \in \mathcal{V}_p$  using SGD with exact sampling from  $\Pi$ , while the case  $\Gamma = \frac{1}{m}\sum_{i=1}^{m}\delta(x_i)$  corresponds to minimization of the empirical risk  $\tilde{J}(\theta) = \tilde{J}_{m}^{\mathrm{LS}}(\theta)$  using SGD with mini-batches drawn from the (fixed) training dataset  $(x_i)_{i=1}^m$ . For the later case, the theorem is presented for  $\tilde{J}_{m}^{\mathrm{LS}}$ , but a similar proof technique could be used for  $\tilde{J}_{m}^{\mathrm{V}}$ .

The result does not apply to NNs; indeed, SGD is not expected to converge to the global minimum of  $\tilde{J}$  when a NN is employed since  $\tilde{J}$  will be non-convex. Bounds on the error incurred could however be obtained for alternative algorithms including stochastic gradient Langevin dynamics (Chau et al., 2019; Raginsky et al., 2017; Zhang et al., 2019).

# C.1 Proof of Proposition 3

The following elementary lemma will be required:

Lemma 1. Let  $A$  and  $B$  be positive semi-definite matrices of equal dimension, such that  $\sigma_{\min}(A) \geq \sigma_{\max}(B)$ . Then  $A - B$  is also a positive semi-definite matrix.

Proof. Let  $A$  and  $B$  be  $d \times d$  dimensional. For any  $x \in \mathbb{R}^d$  we have that

$$
\begin{array}{l} x ^ {\top} (A - B) x = x ^ {\top} A x - x ^ {\top} B x \geq \sigma_ {\min } (A) \| x \| _ {2} ^ {2} - \sigma_ {\max } (B) \| x \| _ {2} ^ {2} \\ = \left(\sigma_ {\min } (A) - \sigma_ {\max } (B)\right) \| x \| _ {2} ^ {2} \geq 0. \\ \end{array}
$$

The implication of our linearity assumption on the model is that the parametrized objective function is a quadratic function in  $\theta \in \mathbb{R}^{p + 1}$ ; which simplifies the analysis of SGD.

Proof (Proposition 3). From linearity of  $\mathcal{L}$ , the objective function that we aim to minimize is

$$
\tilde {J} (\theta) = \left\| f - \theta_ {0} - \sum_ {i = 1} ^ {p} \theta_ {i} \mathcal {L} u _ {i} \right\| _ {L ^ {2} (\varGamma)} ^ {2} = \left\| f - \sum_ {i = 0} ^ {p} \theta_ {i} \psi_ {i} \right\| _ {L ^ {2} (\varGamma)} ^ {2},
$$

and we have  $\psi_0 = 1$  and  $\psi_i = \mathcal{L}u_i$ ,  $i = 1,\ldots ,p$ . This can be re-expressed in matrix notation as

$$
\tilde {J} (\theta) = \theta^ {\top} M \theta - 2 a ^ {\top} \theta + \Gamma [ f ^ {2} ], \tag {8}
$$

where  $M_{i,j} = \Gamma[\psi_i\psi_j]$  and  $a_i \coloneqq \Gamma[f\psi_i]$ . Our two cases of interest are  $\Gamma = \Pi$  and  $\Gamma = \frac{1}{m}\sum_{i=1}^{m}\delta(x_i)$  for a fixed set  $\{x_i\}_{i=1}^m \subset \mathbb{R}^d$ .

Our aim is to verify the preconditions of Theorem 4.7 in Bottou et al. (2018). If these are satisfied then we may conclude that, under the assumptions on the learning rate in the statement of Proposition 3, for some constant  $\nu \geq 0$ ,

$$
\mathbb {E} \left[ \tilde {J} (\theta^ {(t)}) \right] \leq \frac {\nu}{\gamma + t} + \inf  _ {\theta \in \mathbb {R} ^ {p + 1}} \tilde {J} (\theta).
$$

In particular, since we have assumed that  $\exists u\in \mathcal{U}$  that solves the Stein equation  $\mathcal{L}u = f - \Pi [f]$  and that  $\mathcal{L}:\mathcal{U}\to L^2 (\varGamma)$  is a bounded linear operator, the same argument used in the proof of Proposition 1 shows that  $\tilde{J} (\theta)\leq \| \mathcal{L}\|_{\mathcal{U}\to L^{2}(\varGamma)}^{2}\| u - v_{\theta}\|_{\mathcal{U}}^{2}$ , so that

$$
\mathbb {E} \left[ \tilde {J} (\theta^ {(t)}) \right] \leq \frac {\nu}{\gamma + t} + \| \mathcal {L} \| _ {\mathcal {U} \rightarrow L ^ {2} (\Gamma)} ^ {2} \inf  _ {v \in \mathcal {V} _ {p}} \| u - v \| _ {\mathcal {U}} ^ {2}, \tag {9}
$$

as claimed.

Theorem 4.7 in Bottou et al. (2018) requires that  $\tilde{J}(\theta)$  is continuously differentiable with  $\nabla \tilde{J}$  being Lipschitz. This is satisfies in our context, with Lipschitz constant  $2\sigma_{\max}(M)$ . The two remaining conditions that we must verify in order to apply Theorem 4.7 of Bottou et al. (2018) are; (i) the strong convexity property

$$
\tilde {J} (\theta) - \tilde {J} (\vartheta) \geq \langle \nabla \tilde {J} (\vartheta), \theta - \vartheta \rangle + \frac {l}{2} \| \theta - \vartheta \| _ {2} ^ {2}
$$

for some  $l > 0$ , and (ii) the bound

$$
\mathbb {E} \left[ \| \nabla \tilde {J} _ {b} (\theta) \| _ {2} ^ {2} \right] \leq C _ {1} + C _ {2} \| \nabla \tilde {J} (\theta) \| _ {2} ^ {2} \tag {10}
$$

for some constants  $C_1, C_2$  where  $\nabla \tilde{J}_b$  is a stochastic estimate of  $\nabla \tilde{J}$  based on  $b$  samples from  $\Gamma$ . See the discussion of (4.9) in Bottou et al. (2018) for why establishing (10) is a sufficient condition for Theorem 4.7.

First we verify condition (i); that the optimization problem is strongly convex in  $\theta \in \mathbb{R}^{p + 1}$ . From direct computation with (8) we obtain that  $\tilde{J} (\theta)$  is strongly convex if and only if  $(\theta -\vartheta)^{\top}M(\theta -\vartheta)\geq \frac{c}{2}\| \theta -\vartheta \| _2^2$ . Since  $M$  is positive semi-definite and the  $\psi_{i}$  were assumed to be linearly independent in  $L^2 (\Gamma)$ , the matrix  $M$  is non-singular and  $\sigma_{\mathrm{min}}(M) > 0$ . Thus  $\tilde{J}$  is strongly convex with strong convexity constant  $c = 2\sigma_{\mathrm{min}}(M)$ .

It remains only to verify condition (ii). Let  $\psi(x) \coloneqq (\psi_0, \psi_1(x), \ldots, \psi_p(x))^{\top}$ . Recall that, in the  $t$ th step of SGD, the gradient  $\nabla \tilde{J}$  is unbiasedly estimated with

$$
\begin{array}{l} \nabla \tilde {J} _ {b} (\theta) := \nabla \left[ \frac {1}{b} \sum_ {i = 1} ^ {b} \left(f \left(x _ {i} ^ {(t)}\right) - \psi \left(x _ {i} ^ {(t)}\right) ^ {\top} \theta\right) ^ {2} \right] \\ = - \frac {2}{b} \sum_ {i = 1} ^ {b} \left(f \left(x _ {i} ^ {(t)}\right) - \psi \left(x _ {i} ^ {(t)}\right) ^ {\top} \theta\right) \psi \left(x _ {i} ^ {(t)}\right), \\ \end{array}
$$

where the  $x_{i}^{(t)}$  are independent samples from  $\varGamma$ . Let  $f$  be the vector with entries  $\mathrm{f}_i\coloneqq f(x_i^{(t)})$ , let  $a_{b}$  be the vector with entries  $a_{b,j}\coloneqq \frac{1}{b}\sum_{i = 1}^{b}f(x_i^{(t)})\psi_j(x_i^{(t)})$ , so that  $\mathbb{E}[a_b] = a$ , and  $\Psi_{i,j}\coloneqq \psi_j(x_i^{(t)})$ . Thus

$$
\begin{array}{l} \frac {1}{4} \| \nabla \tilde {J} _ {b} (\theta) \| _ {2} ^ {2} = \frac {1}{b ^ {2}} \| (f - \Psi \theta) ^ {\top} \Psi \| _ {2} ^ {2} = \frac {1}{b ^ {2}} (\mathrm {f} - \Psi \theta) ^ {\top} \Psi \Psi^ {\top} (\mathrm {f} - \Psi \theta) \\ = \frac {1}{b ^ {2}} \left(\theta^ {\top} \Psi^ {\top} \Psi \Psi^ {\top} \Psi \theta - 2 f ^ {\top} \Psi \Psi^ {\top} \Psi \theta + f ^ {\top} \Psi \Psi^ {\top} f\right) \\ = \theta^ {\top} M _ {b} ^ {2} \theta - 2 a _ {b} ^ {\top} M _ {b} \theta + a _ {b} ^ {\top} a _ {b} \\ \end{array}
$$

where  $M_b = \frac{1}{b}\varPsi^\top \varPsi$  satisfies  $\mathbb{E}[M_b] = M$ . Similarly,

$$
\frac {1}{4} \| \nabla \tilde {J} (\theta) \| _ {2} ^ {2} = \theta^ {\top} M ^ {2} \theta - 2 a ^ {\top} M \theta + a ^ {\top} a.
$$

Since (10) is equivalent to non-negativity of

$$
\begin{array}{l} \frac {1}{4} \left(C _ {1} + C _ {2} \| \nabla \tilde {J} (\theta) \| _ {2} ^ {2} - \mathbb {E} [ \| \nabla \tilde {J} _ {b} (\theta) \| _ {2} ^ {2} ]\right) \\ = \theta^ {\top} \left(C _ {2} M ^ {2} - \mathbb {E} \left[ M _ {b} ^ {2} \right]\right) \theta - 2 \left(C _ {2} a ^ {\top} M - a _ {b} ^ {\top} M _ {b}\right) \theta + \left(\frac {1}{4} C _ {1} + C _ {2} a ^ {\top} a - a _ {b} ^ {\top} a _ {b}\right), \tag {11} \\ \end{array}
$$

using Lemma 1 we choose to set  $C_2 = \sigma_{\max}(\mathbb{E}[M_b^2]) / \sigma_{\min}(M^2)$  to ensure that the matrix  $C_2M^2 - \mathbb{E}[M_b^2]$  is semi-positive definite. Given this choice of  $C_2$ , it is possible to take  $C_1$  large enough to guarantee that the expression in Equation (11) is non-negative  $\forall \theta \in \mathbb{R}^{p + 1}$ . This verifies (ii). From Theorem 4.7 in Bottou et al. (2018), the result follows under the stated assumptions on the learning rate  $\alpha_t$ .

# D Numerical Experiments

Here we discuss further implementation details for each of the examples in the paper, and also provide additional numerical experiments to complement the results in the main text.

For all experiments in this paper, the specific parametric forms of CVs that were considered were as follows:

1. The second order polynomial class was used for polynomial CVs, i.e.,

$$
\Phi_ {\theta} (x) = \frac {1}{2} x ^ {\top} A x + b ^ {\top} x,
$$

where  $A\in \mathbb{R}^{d\times d}$  is a symmetric matrix,  $b\in \mathbb{R}^d$  , and  $\theta = (A,b)$

2. For the kernel CVs, the kernel  $k_{0}(x,x^{\prime})$  in Equation (7) was used, and we followed (Oates et al., 2017) in taking

$$
k \left(x, x ^ {\prime}\right) = \left(1 + \alpha_ {1} \| x \| _ {2} ^ {2} + \alpha_ {1} \| x ^ {\prime} \| _ {2} ^ {2}\right) ^ {- 1} \exp \left\{- \left(2 \alpha_ {2} ^ {2}\right) ^ {- 1} \| x - x ^ {\prime} \| _ {2} ^ {2} \right\} \tag {12}
$$

for hyper-parameters  $\alpha_{1},\alpha_{2} > 0$  to be specified.

3. The NN CVs were fully connected layers. For the Gaussian process realization experiment, the NN had 2 layers and each layer had 50 hidden nodes. For other experiments, the NN had 6 layers and each layer had 20 hidden nodes. The ReLU activation function was used for all neurons except the output neuron, where the identity function was employed.  
4. The ensemble CV of polynomial and kernel was the sum of a degree 2 polynomial CV and a kernel interpolant CV. In the case of multiple kernels, the same base kernel was used, but with different choices of hyperparameters.

The hyper-parameters  $\alpha_{1}$  and  $\alpha_{2}$  in the kernel and ensemble CVs were selected via 5-fold cross-validation. In all experiments, the reported computing timings do not include the hyper-parameter tuning time. This is still fair to compare various CVs because all CVs and training methods-SGD and exact solution-necessitate tuning hyper-parameters.

The remainder of this section is devoted to reporting details of the experiments that were reported in the main text. In Section D.1 we describe the illustrative experiment from the main text and also provide additional experiments, not reported in the main text. Section D.2 contains details for the Genz test function experiment and reports additional results, not contained in the main text. Section D.3 contains details for the Gaussian Process experiment. In Section D.4 we report an additional experiment that considers posterior inference for a model of atmospheric pollution, not contained in the main text. In Section D.5 we present the ensemble CV of two kernels and a polynomial used in the last two experiments of this paper: ordinary differential equations and sonar dataset.

# D.1 Numerical Integration of Polynomials

We start by comparing a range of CVs on polynomial integrands which are integrated against a Gaussian distribution. This is a good benchmark problem since the integrals can be computed in closed-form, and the performance of each method can hence be studied precisely.

Implementation Details Consider an integrand which is a sum of  $p$  polynomials:

$$
f (x) = \sum_ {j = 0} ^ {p} \prod_ {i = 1} ^ {d} \alpha_ {j i} x _ {i} ^ {\beta_ {j i}}
$$

where  $x = (x_{1},\ldots ,x_{d})\in \mathbb{R}^{d},\alpha \in \mathbb{R}^{p\times d}\& \beta \in \mathbb{N}^{p\times d}$  (for both matrices, rows correspond to a polynomial, and each column to a dimension of the space). We can easily compute the integral of such a polynomial against a Gaussian distribution  $\mathcal{N}(0,\Sigma)$  where  $\Sigma = \sigma^2 I_{d\times d}$  using well-known Gaussian identities. In particular, denoting  $\pi$  the pdf of this Gaussian distribution, we have:

$$
I I [ f ] = \int_ {\mathbb {R} ^ {d}} f (x) \pi (x) \mathrm {d} x = \sum_ {j = 0} ^ {p} \prod_ {i = 1} ^ {d} \alpha_ {j i} \delta_ {\{\beta_ {j i} \in \{0, 2, 4, \dots \} \}} \sigma^ {\beta_ {j i}} (\beta_ {j i} - 1)!!
$$

where  $\delta_{\{\beta_{ji} \in \{0,2,4,\ldots\}\}}$  is an indicator function taking value 1 when  $\beta_{ji}$  is pair and 0 otherwise. Also,  $x!!$  denotes the double factorial (also called semi-factorial), which is the product of all integers from 1 to  $x$  that have the same parity (odd or even) as  $x$ . We can therefore use integration of polynomials against a Gaussian distribution as a test-bed for various MC or CV methods.

In this case, we have that  $\nabla_{x}\log \pi (x) = -x^{2} / \sigma^{2}$ , and so  $\mathcal{L}_{\mathrm{SL}}u = \varDelta u + \nabla u\cdot \nabla \log \pi \rangle$  will itself also be a polynomial whenever  $u$  is a polynomial.

Additional Experiments We start by integrating  $f(x) = \sum_{j=1}^{d}(1 - x_j)$  against a standard Gaussian:  $\mathcal{N}(0, I_{d \times d})$ . This integrand is particularly well suited for the polynomial-based CVs of Mira et al. (2013); Papamarkou et al. (2014) since, in this case, the integrand is itself in the class of functions of the form  $\mathcal{L}_{\mathrm{SL}}u_{\theta}$ . We use  $n = 10^4$  design points obtained by sampling IID from a  $\mathcal{N}(0, I_{d \times d})$ . A 90/10 split is used for approximation data and MC data. We compare the polynomial-based CVs of degree two trained by solving the least-squares through a linear system, and these same CVs trained by SGD. The experiments are presented in Fig. 1 (top row).

The performance of the SGD CVs is usually worse initially, but approaches that of the linear system solution as  $t$  grows. This holds regardless of the initialization of SGD (see the blue lines). Such results are not surprising since the objective function is convex. In low dimensions, the computational cost associated with solving the linear system is low and there is hence not much point to using SGD. The main advantage of the SGD approach can be observed for large  $d$ , in which case we obtain a performance close, if not equal, to that of solving the linear system, but at a small fraction of the cost. This advantage of SGD also increases with  $d$ . Note that early stopping of SGD could provide good performance with a further reduction of the computational cost.

We also provide additional experiments using kernel-based CVs in Fig. 5 (bottom row). Similar conclusions can be made from these plots. Firstly, in low dimension, there is not much point using the SGD approach over solving the exact least squares problem, but as the dimensionality of the problem grows, the SGD methodology can provide close-to-optimal performance at a fraction of the cost. Secondly, we once again have that early stopping of the SGD procedure could provide further significant computational gains.

![](images/bd137a01d2ea28308d7b35ff88a065c7076a82fa2f4550a42b608b1444774332.jpg)  
Fig. 5: Performance of the polynomial-based CVs (top row) and kernel-based CVs (bottom row) on polynomial integrands. We compare CVs obtained by solving linear systems with the CVs trained using SGD. The  $y$ -axis gives the mean absolute error over 20 different datasets, whilst the dotted line gives the cost of solving the linear system. Here 20 realizations (blue dashed lines) are shown and blue dots represent the mean absolute error. The red lines represent the performance and computational cost of solving the corresponding linear system exactly, our benchmark. Similarly, the green lines represent the MC estimator with no CV used.

# D.2 Genz Test Functions

A popular set of synthetic problems for numerical integration are the Genz test functions introduced in Genz (1984). These functions, which can all be integrated analytically, were selected to test several difficult scenarios for numerical integration tools based on functional approximation, such as sharp peaks and discontinuities. They are usually defined on  $[0, 1]^d$ , but can easily be transformed to be defined on the whole of  $\mathbb{R}^d$ , as we discuss next.

Implementation Details We consider such a transformation here to keep the setting as close to possible to that of the polynomials. Let  $h:[0,1]^d\to \mathbb{R}$  be such a test function. Then, using a change of variables, we get:

$$
\int_ {[ 0, 1 ] ^ {d}} h (y) \mathrm {d} y = \int_ {\mathbb {R} ^ {d}} h (\varPhi (x)) \phi (x) \mathrm {d} x
$$

where  $\varPhi(x)$  is a d-dimensional vector given by  $\varPhi(x) = (\varPhi(x_1),\ldots,\varPhi(x_d))$  where  $\varPhi$  is the cumulative distribution function of a standard Gaussian distribution and  $\phi$  is the corresponding probability density function. We therefore have integration problems of the form  $\varPi[f]=\int_{\mathbb{R}^d}f(x)\pi(x)\mathrm{d}x$ , where  $f(x)=h(\varPhi(x))$ ,  $\varPi$  is a

standard Gaussian, and  $h$  is any of the classical Genz functions (Genz, 1984), as described in the Table 2 below. See https://www.sfu.ca/\~ssurjano/integration.html for implementations of these functions in R or MATLAB.

Table 2: Genz Test Functions: This table contains 6 test functions defined on  $[0,1]^d$ , as well as their corresponding integrals against a uniform distribution. The parameter vectors  $a = (a_1,\ldots ,a_d)\in \mathbb{R}_{>0}^d$  and  $u = (u_{1},\dots,u_{d})\in [0,1]^{d}$  can be changed to adapt the difficulty of the integration problem. Their default values are  $a = (5,\ldots ,5)$  and  $u = (0.5,\dots,0.5)$ .  

<table><tr><td>Genz Function</td><td>Integrand</td><td>Integral</td></tr><tr><td>Continuous</td><td>exp(-∑i=1dai|xi−ui|)</td><td>proddi=1aia-1(2−exp(ai(ui−1))−exp(−aiui))</td></tr><tr><td>Corner Peak</td><td>(1+∑i=1dai xi)−d−1</td><td>∑k=0d∑i=1j{1,...,d},[I=k]−1(1+∑i=1dai−∑j∈Iaj)−1(d!∑i=1dai)−1</td></tr><tr><td>Discontinuous</td><td>{0, if xi&gt;ui for any i exp(∑i=1dai xi), else</td><td>proddi=1aia−1(exp(ai min(1,ui))−1)</td></tr><tr><td>Gaussian Peak</td><td>exp(−∑i=1dai2(xi−ui)2)</td><td>(√π/2)d(∑i=1dai−1)×(proddi=1Erf(ai(1−ui))−Erf(−aiui))</td></tr><tr><td>Oscillatory</td><td>cos(2πui+∑i=1dai xi)</td><td>∑k=0d∑i=1dai(−1)k/∑i=1daig(2πui+∑i=1dai−∑j∈Iaj) where g(x)=sin(x) if mod(d,4)=1 −cos(x) if mod(d,4)=2 −sin(x) if mod(d,4)=3 cos(x) if mod(d,4)=0</td></tr><tr><td>Product Peak</td><td>proddi=1(aia−2+(xi−ui)2)−1</td><td>proddi=1aia(arctan((1−ui)ai)−arctan(−uiai))</td></tr></table>

Additional Experiments The main numerical results are presented in the main text, but we now highlight additional results.

Firstly, results (in  $d = 1$ ) are provided in Table 3. These results focus on kernel-based CVs trained with the least-squares objective either by solving the linear system (as per Oates et al. (2017)), or with SGD with either 2 or 5 epochs. We split the data and assign  $50\%$  to constructing the CV and  $50\%$  for the estimator. In all experiments, the CVs provide significant improvement over a MC estimator. Overall, the linear system approach tends to outperform SGD, but SGD

can obtain significant variance reduction at a fraction of the computational cost. Further results are presented in Table 4 in Appendix D.2, which demonstrates that the same conclusion holds for higher-dimensional integrands ( $d = 5, 10, 15, 20$ ), and that the  $50/50$  split may be suboptimal. Indeed, it is found that assigning a greater proportion of the data on the construction of the CV may be preferable, but that this will generally increase computational cost.

Table 3: Performance of kernel CVs for the Genz Functions. We take  $n = 1000$ ,  $m = 500$ . The time presented is an average over repetitions for all six functions (the difference across integrand was negligible).  

<table><tr><td>Integrand</td><td>MC</td><td>Linear Sys.</td><td>SGD 2 Epoc.</td><td>SGD 5 Epoc.</td></tr><tr><td>Continuous</td><td>2.77e-03</td><td>3.04e-04</td><td>3.45e-04</td><td>3.28e-04</td></tr><tr><td>Corner Peak</td><td>5.76e-03</td><td>7.07e-06</td><td>1.69e-05</td><td>9.27e-06</td></tr><tr><td>Discontinuous</td><td>2.04e-02</td><td>2.39e-03</td><td>6.30e-03</td><td>3.91e-03</td></tr><tr><td>Gaussian Peak</td><td>1.47e-03</td><td>8.84e-06</td><td>1.10e-04</td><td>1.24e-05</td></tr><tr><td>Oscillatory</td><td>4.17e-03</td><td>3.68e-06</td><td>1.22e-05</td><td>4.63e-06</td></tr><tr><td>Product Peak</td><td>1.37e-03</td><td>1.79e-05</td><td>1.48e-04</td><td>2.12e-05</td></tr><tr><td>Time (sec.)</td><td>7.10e-02</td><td>5.68e-01</td><td>1.90e-01</td><td>4.50e-01</td></tr></table>

Secondly, Table 4 provides additional experiments in the case of the Genz peak function. The table demonstrates that the observation that SGD can provide results close to those of LS at a fraction of the price is still true regardless of the dimension.

Table 4: The mean absolute errors and computing times of kernel CVs on Genz product peak function (with parameters  $a = (1.0, \ldots, 1.0)$  and  $u = (0.5, \ldots, 0.5)$  of the same dimension as the integrand) of four dimensions: 5, 10, 15 and 20. The total sample size is 1000.  

<table><tr><td>Dim.</td><td>MC</td><td>Linear Sys.</td><td>SGD 2 Epoc.</td><td>SGD 5 Epoc.</td></tr><tr><td>5</td><td>2.85e-03</td><td>5.81e-04</td><td>6.51e-04</td><td>5.84e-04</td></tr><tr><td>10</td><td>2.29e-03</td><td>1.98e-04</td><td>2.79e-04</td><td>2.70e-04</td></tr><tr><td>15</td><td>2.10e-03</td><td>4.93e-04</td><td>1.22e-03</td><td>6.14e-03</td></tr><tr><td>20</td><td>1.73e-03</td><td>5.13e-04</td><td>6.35e-04</td><td>5.90e-04</td></tr><tr><td>Time (secs.)</td><td>7.00e-02</td><td>7.60e-01</td><td>3.30e-01</td><td>5.95e-01</td></tr></table>

Thirdly, in Table 5, we provide a comparison of the kernel-based CVs for different splits of the data (for solving Stein's equation and MC estimation). We consider four cases: a  $50/50$  split (i.e.  $50\%$  of the data is used for solving Stein's

equation, and  $50\%$  for MC estimation), a 70/30 split, a 90/10 split and a 100/0 split.

The computational cost and mean absolute error (MAE) both depend on the number of data points allocated to each task. The larger we make the proportion of data points allocated to solving Stein's equation, the more expensive the estimator becomes, but this usually comes with an increase in accuracy. Assuming that the number of data points is fixed to  $n$ , the user is therefore able to chose this split according to the computational power available.

Table 5: The mean absolute errors of kernel CV methods, as a function of the train/test data split. The sample size fixed at 1000, and four train/test splits are used: 50/50, 70/30, 90/10, and 100/0. The computing times for 5 epochs of mini-batch SGD training are shown in the bottom row.  

<table><tr><td>Integrand</td><td>50/50</td><td>70/30</td><td>90/10</td><td>100/0</td></tr><tr><td>Continuous</td><td>3.28e-04</td><td>4.82e-04</td><td>7.40e-04</td><td>3.80e-04</td></tr><tr><td>Corner Peak</td><td>9.27e-06</td><td>1.57e-05</td><td>3.26e-05</td><td>1.02e-05</td></tr><tr><td>Discontinuous</td><td>3.91e-03</td><td>7.29e-03</td><td>3.2e-03</td><td>3.51e-03</td></tr><tr><td>Gaussian Peak</td><td>1.24e-05</td><td>2.18e-05</td><td>2.78e-05</td><td>2.05e-04</td></tr><tr><td>Oscillatory</td><td>4.63e-06</td><td>8.47e-06</td><td>1.67e-05</td><td>3.25e-05</td></tr><tr><td>Product Peak</td><td>2.12e-05</td><td>2.20e-05</td><td>3.03e-05</td><td>3.63e-05</td></tr><tr><td>Time (secs.)</td><td>4.70e-01</td><td>5.79e-01</td><td>6.89e-01</td><td>7.40e-01</td></tr></table>

# D.3 Integrating Gaussian Processes

We are integrating realizations of a Gaussian process (GP) (Rasmussen and Williams, 2006) with mean function  $m(x) = 0$  and kernel function

$$
c (x, y; \lambda , \sigma) = \lambda^ {2} \exp \left(- \frac {\| x - y \| _ {2} ^ {2}}{2 \sigma^ {2}}\right) = \lambda^ {2} (2 \pi \sigma^ {2}) ^ {\frac {d}{2}} \phi \left(x | y, \sigma^ {2}, I _ {d \times d}\right).
$$

The integral is taken with respect to a mixture of Gaussian distributions with probability density function:  $\pi (x) = \sum_{l = 1}^{L}\rho_{l}\phi (x|\mu_{l},\Sigma_{l})$ , where  $\rho = (\rho_{1},\ldots ,\rho_{l})\in [0,1]^{d}$  is a vector of mixture weights satisfying  $\sum_{l = 1}^{L}\rho_{l} = 1$ . For our problems the mean vectors  $\mu_1,\dots ,\mu_L$  are generated at random from a zero-mean Gaussian distribution with covariance  $3I_{d\times d}$ , and random covariance matrices  $\Sigma_{1},\ldots ,\Sigma_{L}$  are obtained by taking a matrix  $A_{l}$  with entries uniformly random on  $[0,1)$ , then setting the covariance  $\Sigma_l = A_l^\top A_l$ . The mixture weights are also simulated. We simulate the unweighted mixture weights from a uniform distribution between 0 and 1, and then we normalize them to have mixture weights. For this mixture of Gaussians, the score function is given by:

$$
\nabla_ {x} \log \pi (x) = \frac {\sum_ {l = 1} ^ {L} \rho_ {l} \nabla_ {x} \phi (x | \mu_ {l} , \Sigma_ {l})}{\sum_ {l = 1} ^ {L} \rho_ {l} \phi (x | \mu_ {l} , \Sigma_ {l})} = \frac {\sum_ {l = 1} ^ {L} \rho_ {l} \phi (x | \mu_ {l} , \Sigma_ {l}) \Sigma_ {l} ^ {- 1} (x - \mu_ {l})}{\sum_ {l = 1} ^ {L} \rho_ {l} \phi (x | \mu_ {l} , \Sigma_ {l})}.
$$

![](images/125e8d6708949a6457fdc2f4cf80e902f5c91c8dd48bd3f0167600b004f08e61.jpg)  
Fig. 6: Left: Three realizations from a Gaussian Process. Right: Mean absolute errors of kernel and polynomial CVs evaluated after  $33\%$ ,  $66\%$  and  $100\%$  SGD training.

We note that the integral of the mean function is  $\Pi[m] = 0$ , and the integrated covariance function is given by:

$$
\varPi [ c (x, \cdot) ] = \lambda^ {2} (\sqrt {2 \pi} \sigma) ^ {d} \sum_ {l = 1} ^ {L} \rho_ {l} \phi \left(x | \mu_ {l}, \Sigma_ {l} + \sigma^ {2} I _ {d \times d}\right).
$$

Finally, the integral of the covariance function with respect to the both variables is:

$$
\Pi \Pi [ c ] = \lambda^ {2} (\sqrt {2 \pi} \sigma) ^ {d} \sum_ {l, m = 1} ^ {L} \rho_ {l} \rho_ {m} \phi \left(\mu_ {l} \big | \mu_ {m}, \Sigma_ {l} + \Sigma_ {m} + \sigma^ {2} I _ {d \times d}\right).
$$

These identities allow us to easily simulate a draw from a Gaussian process and its integral jointly. Indeed, under a Gaussian process model, the vector  $(f(x_{1}),f(x_{2}),\ldots ,f(x_{n}),\varPi [f])$  is jointly distributed as a multivariate Gaussian distribution with mean  $(m(x_1),m(x_2),\dots,m(x_n),\varPi[m])$  and covariance:

$$
\left[ \begin{array}{c c c c c} c (x _ {1}, x _ {1}) & c (x _ {1}, x _ {2}) & \ldots & c (x _ {1}, x _ {n}) & \Pi [ c (x _ {1}, x) ] \\ c (x _ {2}, x _ {1}) & c (x _ {2}, x _ {2}) & \ldots & c (x _ {2}, x _ {n}) & \Pi [ c (x _ {2}, x) ] \\ \vdots & \vdots & \ddots & \vdots & \vdots \\ c (x _ {n}, x _ {1}) & c (x _ {n}, x _ {2}) & \ldots & c (x _ {n}, x _ {n}) & \Pi [ c (x _ {n}, x) ] \\ \Pi [ c (x, x _ {1}) ] & \Pi [ c (x, x _ {2}) ] & \ldots & \Pi [ c (x, x _ {n}) ] & \Pi \Pi [ c ] \end{array} \right].
$$

This procedure therefore allows us to create a wide range of examples of varying complexity, by changing the dimension  $d$  of the domain, the number  $L$  of mixture components and the parameters  $\lambda$  and  $\sigma$  of the GP covariance function.

In this experiment, all of the samples  $x_{i}$  are included in the training dataset (i.e.  $m = n$ ). We investigate the performance of two objective functions:  $\tilde{J}_m^{\mathrm{V}}$  and  $\tilde{J}_m^{\mathrm{LS}}$ . The main results of this experiment are displayed in Figure 2. When implementing SGD algorithm, the batch size is 8 and the number of training epochs is 10 for kernel CV, and 25 for other CVs.

# D.4 Posterior Inference for a Model of Atmospheric Pollutant Detection

We start with the problem of computing posterior expectations for some Bayesian inference problem linked to the LIDAR (light detection and ranging) experiment, which considers the reflection of light emitted by some laser to detect pollutants in the atmosphere (Ruppert et al., 2003). This dataset consists of  $m = 221$  observations of the distance travelled before the light is reflected (denoted  $\{l_i\}_{j=1}^m$ ), and of the log-ratios of received light from two laser sources (denoted  $\{r_i\}_{j=1}^m$ ).

Following Chen et al. (2018), we consider regression with a mean-zero GP model:  $r_j = g(l_j) + \epsilon_j$ , where  $\epsilon_j \sim \mathcal{N}(0, \alpha)$ ,  $\alpha = 0.04$ . The kernel  $c(l, l') = \lambda_1^2 \exp \left( -\lambda_2^2 \| l - l' \|_2^2 / 2 \right)$  was parameterized with  $\phi_1 = \log \lambda_1$  and  $\phi_2 = \log \lambda_2$ , and a Cauchy prior was placed on  $\phi = (\phi_1, \phi_2)$ . Denote by  $\varPi$  the posterior measure over  $\phi$  given the observed data.

We are interested in computing posterior moments  $\Pi[\phi_1], \Pi[\phi_2], \Pi[\phi_1^2]$  and  $\Pi[\phi_2^2]$ , as well as the marginal log-likelihood  $\Pi[p(r|l, \phi)]$ . The posterior marginal likelihood of the data is defined as the integral of the likelihood  $p(y|X, \phi)$  with respect to the posterior on the parameters. This likelihood can be expressed in log-form as below:

$$
\log p (y | X, \phi) = - \frac {1}{2} y ^ {\top} \left(C _ {\phi} + \alpha I _ {n \times n}\right) ^ {- 1} y - \frac {1}{2} \log | C _ {\phi} + \alpha I _ {n \times n} | - \frac {n}{2} \log 2 \pi ,
$$

where  $C_{\phi}$  denotes the  $n \times n$  matrix with entries  $(C_{\phi})_{ij} = c(x_i, x_j)$ , where we have made the dependence explicit on the hyper-parameters  $\phi$  of the covariance function.

To do so, we use an adaptive MCMC algorithm to sample from  $\varPi$ . Results are presented in Figure 7 for CVs based on polynomials, kernels and NNs all trained with SGD. When implementing SGD algorithm, the batch size is 8 and the number of training epochs is 10 for kernel CV, and 25 for other CVs. We notice that the performance can vary significantly based on the Stein space and operator. This clearly demonstrates the advantages of our general methods which can be easily adapted to the problem at hand.

![](images/ad9e0be2a44004c2198ebdbe059d30edcf72f35f5dd62fdc2843fcde23e8afab.jpg)  
Fig. 7: Parameter Inference for Model of Atmospheric Pollutants. We compute the first two posterior moments of the kernel parameters, as well as the marginal likelihood.

# D.5 Parameter Inference for Ordinary Differential Equations

In this experiment and the Sonar Dataset experiment, we employ an ensemble CV of multiple kernels with a polynomial. Similar to ensemble CV of a kernel and a polynomial, the ensemble CV of multiple kernels and a polynomial employs the sum of a polynomial CV and two kernel interpolant. We employ two kernels and a polynomial. The two kernels are of the same form as  $k_{0}(x,x^{\prime})$  in Equation (7), but they have different hyper-parameters. When implementing this ensemble CV, the kernel in Equation (12) is used and it is defined by two hyper-parameters  $\alpha_{1}$  and  $\alpha_{2}$ . For two kernels, we chose values of  $\alpha_{2}$  by the median heuristic, setting one to

$$
\ell = \sqrt {\frac {1}{2} \mathrm {M e d i a n} \{\| x _ {i} - x _ {j} \| _ {2} ^ {2} : 1 \leq i <   j \leq m \}},
$$

and the other kernel to  $\sqrt{2}\ell$ . The other hyper-parameter  $\alpha_{1}$  is the same for two kernels, and it is tuned via 5-fold cross validation over a grid  $\{1.0e + 6, 1.0e + 5, 1.0e + 4, 1.0e + 3, 1.0e + 2, 1.0e + 1, 1.0, 1.0e - 1, 1.0e - 2\}$ . For this ensemble CV of multiple kernels and a polynomial, we do not derive the exact solution of parameters, but rather we implement our SGD framework to learn this ensemble CV on a training dataset.

# D.6 High-dimensional Bayesian Logistic Regression on Sonar Data

In this final example, we consider Bayesian logistic regression applied to sonar data from Dua and Graff (2017); Gorman and Sejnowski (1988), as considered in South et al. (2019). The parameter is the 61-dimensional regression coefficient  $\beta$  and contains information about the energy frequencies being reflected from either a metal cylinder ( $y = 1$ ) or a rock ( $y = 0$ ). MCMC was used to sample from the posterior of  $\beta$  as described in South et al. (2019) and the full output constitutes our ground truth. Our task is to approximate the posterior probability that an unlabeled data point  $z$  corresponds to a metal cylinder, rather than rock, based on a subset of size  $m$  from the MCMC output. Thus, as for the Madelon data,  $f(\beta) = (1 + \exp(-z^\top \beta))^{-1}$ .

We used the same setting as for the Madelon dataset: all MCMC samples were included in the training dataset (i.e.  $m = n$ ), we used batch sizes  $b = 8$  over 25 epochs in SGD and the loss was  $J_{m}^{\mathrm{LS}}$ . Figure 8 compares the performance of different CV methods. The two ensemble CVs and the NNs perform significantly better than other CVs. When  $m < 1000$ , the NNs yield the smallest mean absolute errors, followed by the CV with multiple kernels and a polynomial. When  $m \geq 1000$ , the ensemble CV surpasses NNs. One possible explanation is that for all values of  $m$  we used the same multi-layer perceptron (MLP) with 6 layers and 20 nodes in each of them. Therefore, the NNs size (capacity) remains the same while the training data size  $m$  increases. Further growing the depth of NN could lead to an improved performance. Furthermore, the results for polynomials and kernels demonstrate that our general framework based on SGD can achieve comparable MAE with exactly solving the linear systems, but with a

![](images/e844033df98eb26d245452fc001009a41b6a46c517a98f0fbc5721c2ef621209.jpg)  
Fig. 8: Sonar Dataset. The mean absolute error (left) and compute times (right), as a function of the size  $m$  of the training set; based on 20 repetitions.

fraction of the associated computational overhead. The compute time of NN in Figure 8 does not capture the time required to manually calibrate SGD, so that the "effective" compute time is much higher than reported.