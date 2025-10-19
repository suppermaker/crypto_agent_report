# $\mathcal{P}$ lonK: Permutations over Lagrange-bases for Oecumenical Noninteractive arguments of Knowledge

Ariel Gabizon* Aztec

Zachary J. Williamson Aztec

Oana Ciobotaru  
Pi Squared

July 17, 2025

# Abstract

zk-SNARK constructions that utilize an updatable universal structured reference string remove one of the main obstacles in deploying zk-SNARKs $\left[\mathrm{GKM}^{+}\right]$ . The important work of Maller et al. [MBKM] presented Sonic - the first potentially practical zk-SNARK with fully succinct verification for general arithmetic circuits with such an SRS. However, the version of Sonic enabling fully succinct verification still requires relatively high proof construction overheads. We present a universal SNARK construction with fully succinct verification, and significantly lower prover running time (roughly 7.5-20 times fewer group exponentiations than [MBKM] in the fully succinct verifier mode depending on circuit structure).

Similarly to [MBKM] we rely on a permutation argument based on Bayer and Groth [BG12]. However, we focus on "Evaluations on a subgroup rather than coefficients of monomials"; which enables simplifying both the permutation argument and the arithmetization step.

# 1 Introduction

Due to real-world deployments of zk-SNARKs, it has become of significant interest to have the structured reference string (SRS) be constructible in a "universal and updatable" fashion. Meaning that the same SRS can be used for statements about all circuits of a certain bounded size; and that at any point in time the SRS can be updated by a new party, such that the honesty of only one party from all updaters up to that point is required for soundness. For brevity, let us call a zk-SNARK with such a setup process universal.

For the purpose of this introduction, let us say a zk-SNARK for circuit satisfiability is fully succinct if

1. The preprocessing<sup>1</sup> phase/SRS generation run time is quasilinear in circuit size.  
2. The prover run time is quasilinear in circuit size.  
3. The proof length is logarithmic² in circuit size.  
4. The verifier run time is polylogarithmic in circuit size. $^3$

Maller et al. [MBKM] constructed for the first time a universal fully succinct zkSNARK for circuit satisfiability, called Sonic.

[MBKM] also give a version of Sonic with dramatically improved prover run time, at the expense of efficient verification only in a certain amortized sense.

# 1.1 Our results

In this work we give a universal fully-succinct zk-SNARK with significantly improved prover run time compared to fully-succinct Sonic.

At a high level our improvements stem from a more direct arithmetization of a circuit as compared to the  $\left[\mathrm{BCC}^{+}16\right]$ -inspired arithmetization of [MBKM]. This is combined with a permutation argument over univariate evaluations on a multiplicative subgroup rather than over coefficients of a bivariate polynomial as in [MBKM].

In a nutshell, one reason multiplicative subgroups are useful is that several protocols, including Sonic, use a permutation argument based on Bayer and Groth [BG12]. Ultimately, in the "grand product argument", this reduces to checking relations between coefficients of polynomials at "neighbouring monomials".

We observe that if we think of the points  $x, \mathbf{g} \cdot x$  as neighbours, where  $\mathbf{g}$  is a generator of a multiplicative subgroup of a field  $\mathbb{F}$ , it is very convenient to check relations between different polynomials at such pairs of points.

A related convenience is that multiplicative subgroups interact well with Lagrange bases. For example, suppose  $H \subset \mathbb{F}$  is a multiplicative subgroup of order  $n$ , and  $x \in H$ . The polynomial  $L_{x}$  of degree  $n - 1$  that vanishes on  $H \setminus \{x\}$  and has  $L_{x}(x) = 1$ , has a very sparse representation of the form

$$
L _ {x} (X) = \frac {c _ {x} (X ^ {n} - 1)}{(X - x)},
$$

for a constant  $c_{x}$ . This is beneficial when constructing an efficiently verifiable [BG12]-style permutation argument in terms of polynomial identities.

# 1.2 Efficiency Analysis

We compare the performance of this work to the state of the art, both for non-universal SNARKs and universal SNARKs. At the time of publication, the only fully succinct universal SNARK construction is (the fully-succinct version of) the Sonic protocol [MBKM]. This protocol requires the prover compute  $273n\mathbb{G}_1$  group exponentiations, where  $n$  is the number of multiplication gates. In fully-succinct Sonic, every wire can only be used in three linear relationships, requiring the addition of 'dummy' multiplication gates to accommodate wires used in more than three addition gates. This increase in the multiplication gate count is factored into the prover computation estimate (see [MBKM] for full details).

Our universal SNARK requires the prover to compute 5 polynomial commitments, combined with two opening proofs to evaluate the polynomial commitments at a random challenge point. There are two "flavours" of  $\mathcal{P}\mathfrak{lon}\mathcal{K}$  to suit the tastes of the user. By increasing the proof size by two group elements, the total prover computations can be reduced by  $\approx 10\%$ . The combined degree of the polynomials is either  $9(n + a)$  (larger proofs) or  $11(n + a)$  (smaller proofs, reduced verifier work), where  $n$  is the number of multiplication gates and  $a$  is the number of addition gates. Currently, the most efficient fully-succinct SNARK construction available is Groth's 2016 construction [Gro16], which requires a unique, non-updateable CRS per circuit. Proof construction times are dominated by  $3n + m\mathbb{G}_1$  and  $n\mathbb{G}_2$  group exponentiations, where  $m$  is formally the number of R1CS variables, and is typically bounded by  $n$  (for the rest of this section, the reader may assume  $m = n$  for simplicity). If we assume that one  $\mathbb{G}_2$  exponentiation is equivalent to three  $\mathbb{G}_1$  exponentiations, this yields  $6n + m$  equivalent  $\mathbb{G}_1$  group exponentiations.

Performing a direct comparison between these SNARK arithmetisations requires some admittedly subjective assumptions. When evaluating common circuits, we found that the number of addition gates is  $2\mathrm{x}$  the number of multiplication gates, however circuits that are optimized under the assumption that addition gates are 'free' (as is common in R1CS based systems like [Gro16]) will give worse estimates.

At one extreme, for a circuit containing no addition gates and only fan-in-2 multiplication gates, our universal SNARK proofs require  $\approx 1.1$  times more prover work than [Gro16], and  $\approx 30$  times fewer prover work than Sonic. If  $a = 2n$ , the ratios change to  $\approx 2.25$  times more prover work than [Gro16], and  $\approx 10$  times less work than Sonic. If  $a = 5n$ , this changes to  $\approx 3$  times more work than [Gro16], and  $\approx 5$  times less work than Sonic. We should note that these comparisons are only comparing the required number of group exponentiations.

We also note that the degree of  $\mathcal{P}\mathfrak{lon}\mathcal{K}$  s structured reference string is equal to the number of gates in a circuit (if one uses the "fast" flavour of  $\mathcal{P}\mathfrak{lon}\mathcal{K}$ ). This is a significant reduction in the SRS size compared to the state of the art.

When comparing proof construction, we also include the number of field multiplications for  $\mathcal{P}\mathfrak{lon}\mathcal{K}$ , as the number of fast-fourier-transforms required to construct proofs is non-trivial. All other succinct universal SNARK constructions also have high FFT

Table 1: Prover comparison.  $m =$  number of wires,  $n =$  number of multiplication gates,  $a =$  number of addition gates  

<table><tr><td></td><td>size ≤ d SRS</td><td>size = n CRS/SRS</td><td>prover work</td><td>proof length</td><td>succinct</td><td>universal</td></tr><tr><td>Groth&#x27;16</td><td>-</td><td>3n + m G1</td><td>3n + m - ℓ G1 exp, n G2 exp</td><td>2 G1, 1 G2</td><td>✓</td><td>✗</td></tr><tr><td>Sonic (helped)</td><td>12d G1, 12d G2</td><td>12n G1</td><td>18n G1 exp</td><td>4 G1, 2 F</td><td>✗</td><td>✓</td></tr><tr><td>Sonic (succinct)</td><td>4d G1, 4d G2</td><td>36n G1</td><td>273n G1 exp</td><td>20 G1, 16 F</td><td>✓</td><td>✓</td></tr><tr><td>Auroralight</td><td>2d G1, 2d G2</td><td>2n G1</td><td>8n G1 exp</td><td>6 G1, 4 F</td><td>✗</td><td>✓</td></tr><tr><td>This work (small)</td><td>3d G1, 1 G2</td><td>3n + 3a G1, 1 G2</td><td>11n + 11a G1 exp, ≈ 54(n + a)log(n + a) F mul</td><td>7 G1, 6 F</td><td>✓</td><td>✓</td></tr><tr><td>This work (fast prover)</td><td>d G1, 1 G2</td><td>n + a G1, 1 G2</td><td>9n + 9a G1 exp, ≈ 54(n + a)log(n + a) F mul</td><td>9 G1, 6 F</td><td>✓</td><td>✓</td></tr></table>

transform costs, however given the difficulty of finding hard numbers, we cannot include them in the above table. Qualitative analysis suggests that the FFTs consume slightly less compute time than the  $\mathbb{G}_1$  group exponentiations. More details on the number of field multiplications are given in section 1.3.

Verifier computation per proof is shown in table 2. Only two bilinear pairing operations are required, due to the simple structure of the committed prover polynomials. In addition, the  $\mathbb{G}_2$  elements in each pairing are fixed, enabling optimizations that reduce pairing computation time by  $\approx 30\%$  [CS10].

Table 2: Verifier comparison per proof,  $P =$  pairing,  $\ell =$  num of pub inputs. For non-succinct protocols, additional helper work is specified  

<table><tr><td></td><td>Verifier work</td><td>elem. from helper</td><td>extra verifier work in helper mode</td></tr><tr><td>Groth&#x27;16</td><td>3P, ℓ G1 exp</td><td>-</td><td>-</td></tr><tr><td>Sonic (helped)</td><td>10P</td><td>3 G1, 2 F</td><td>4P</td></tr><tr><td>Sonic (succinct)</td><td>13P</td><td>-</td><td>-</td></tr><tr><td>Auroralight</td><td>5P, 6 G1 exp</td><td>8 G1, 10 F</td><td>12P</td></tr><tr><td>This work (small)</td><td>2P, 16 G1 exp</td><td>-</td><td>-</td></tr><tr><td>This work (fast prover)</td><td>2P, 18 G1 exp</td><td>-</td><td>-</td></tr></table>

# 1.3 Performance and Benchmarks

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/bcbee43b-b9d5-4e91-bde1-159a58b97fa2/48bb2fae6b524557e6da78f9585ebe0804f13114d71ada53a712b0632fee8e94.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/bcbee43b-b9d5-4e91-bde1-159a58b97fa2/3bc89c9e7c494e134d4e555582f320d59bd902df163d7617c82e7bf278aee81d.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/bcbee43b-b9d5-4e91-bde1-159a58b97fa2/99e1a51302853e7eb7c6fb84fd4a1b2474e08a403b97e8d12f2a62d7f163801e.jpg)  
Figure 1: Benchmarks for test  $\mathcal{P}$  IonK circuits using the BN254 curve. Does not include witness generation. Tests performed on a Surface pro 6 with 16GB RAM and a core i7-8650U CPU, utilizing all 8 logical/4 physical cores.

Figure 1 provides some estimates for the time required to construct and verify  $\mathcal{P}\mathfrak{lon}\mathcal{K}$  proofs. The benchmarks in question utilize the BN254 elliptic curve, using the Barretenberg ecc library.

Even for circuits with over a million gates,  $\mathcal{P}$ on $\mathcal{K}$  proofs are capable of being constructed on consumer-grade hardware in under 23 seconds. This marks a significant advancement in the efficiency of universal SNARKs, which are now practical for a wide range of real-world use-cases.

Circuit preprocessing is a one-off computation, required for each program codified into a  $\mathcal{P}$ onK circuit. This step generates the polynomial commitments to the 'selector' polynomials required to verify proofs.

When constructing proofs, the time taken to perform the required fast fourier transforms is comparable to the time taken for elliptic curve scalar multiplications. The number of field multiplications in table 1 is obtained from 8 FFTs of size  $4n$ , 5 FFTs of size  $2n$  and 12 FFTs of size  $n$ .

The number of FFT transforms can be significantly reduced, if a circuit's preprocessed polynomials are provided as evaluations over the  $4n$ 'th roots of unity (instead of in Lagrange-base form). However, given this dramatically increases the amount of information required to construct proofs, we omit this optimisation from our benchmarks.

We conclude the introduction with a comparison to relevant concurrent work.

# 1.4 Comparison with the randomized sumcheck approach, and Fractal/Marlin:

Roughly speaking, all succinct proving systems work by using randomness to compress many constraint checks into one. The general way to obtain such compression, is by taking a random linear combination of the constraints. In the case of R1CS and similar systems, the more difficult constraints to be compressed are linear relations between the system variables, i.e. constraints of the form  $< a_i, x >= 0$  where  $x \in \mathbb{F}^m$  are the system variables, and  $a_i \in \mathbb{F}^m$  represents one of the constraints.<sup>4</sup>

These are analogous to the less general "wiring constraints" in a circuit satisfiability statement, which have the form  $x_{i} = x_{j}$  (e.g. when  $x_{i}$  represents the output wire of a gate  $G$ , and  $x_{j}$  an input wire from  $G$  into another gate  $G'$ ).

A random<sup>5</sup> linear combination of linear constraints might have the form

$$
\sum_ {i \in [ n ]} r ^ {i} <   a _ {i}, x > = 0
$$

for a unifrom  $r\in \mathbb{F}$

Skipping some details, [MBKM] and the subsequent work of [Gab19] (relying on  $\mathrm{[BCR^{+}19]}$ ) reduce such a check to evaluating a degree  $n$  bivariate  $S$  at a random point; such that the number of non-zero monomials in  $S$  corresponds to the number of non-zero entries in the constraint vectors  $\{a_i\}_{i\in [n]}$ . [MBKM] at this point devise a clever strategy to amortize the cost of many evaluations of  $S$  across many proofs. This variant of [MBKM] is much more proper efficient, but not fully succinct because of the need for the verifier to compute at least one evaluation of  $S$  by themselves.

Thus, the barrier to a fully succinct version of the more prover efficient version of Sonic (and for a fully succinct version of [Gab19]), is a method to efficiently verify an evaluation  $S(z,y)$  in the case  $S$  only contains  $O(n)$  non-zero monomials.

A significant technical contribution of the recent<sup>6</sup> concurrent Fractal and Marlin systems  $\left[\mathrm{CHM}^{+}19, \mathrm{COS}19\right]$  is a solution to this problem "in Lagrange Basis".

Specifically, suppose that  $H, K$  are multiplicative subgroups of size  $O(n)$  of  $\mathbb{F}$  such that  $S$  has only  $M$  non-zero values on  $H \times K$ ; then  $[\mathrm{CHM}^+ 19, \mathrm{COS19}]$  devise a protocol to convince a succinct verifier that  $S(z, y) = t$  where the prover's work is linear in  $M$ . This is a good point to note that the solution to this problem by the natural generalization of [KZG10] to a bi-variate polynomial commitment scheme would have led to  $O(n^2)$  proving time.

Coming back to  $\mathcal{P}\mathfrak{lon}\mathcal{K}$ , the reason we don't require this "bi-variate evaluation breakthrough" is that we focus on constant fan-in circuits rather than R1CS/unlimited addition fan-in; and thus our linear constraints are just wiring constraints that can be reduced to a permutation check (as explained in Sections 5.2, 6). One way to interpret the [BG12] technique is that "linear constraints that correspond to a permutation can be more simply combined than general linear constraints". For example, in the above equation each constraint is multiplied by a distinct random coefficient, whereas in the [BG12] randomization, it suffices in a sense to add the same random shift to each variable value. (See the permutation protocol in Section 5 for details.)

Concrete comparison to Marlin While Fractal leverages the sparse bi-variate evaluation technique in the context of transparent recursive SNARKs, Marlin focuses on constructing a fully succinct (universal) SNARK as in this paper.

It is not completely straightforward to compare this work and  $\left[\mathrm{CHM}^{+}19\right]$ , as we are in the realm of concrete constants, and the basic measure both works use is different. While we take our main parameter  $n$  to be the number of addition and multiplication gates in a fan-in two circuit;  $\left[\mathrm{CHM}^{+}19\right]$  use as their main parameter the maximal number of non-zeroes in one of the three matrices describing an R1CS. For the same value of  $n$ $\mathcal{P}\mathfrak{lon}\mathcal{K}$  outperforms Marlin, e.g. by roughly a 2x factor in prover group operations and proof size. In the extreme case of a circuit with only multiplication gates, this would indeed represent the performance difference between the two systems.

However, in constraint systems with "frequent large addition fan-in" Marlin may outperform the currently specified variant<sup>7</sup> of  $\mathcal{P}\mathfrak{lon}\mathcal{K}$ . For example, this happens in the extreme case of one "fully dense" R1CS constraint

$$
\left(\sum_ {j \in [ m ]} a _ {j} x _ {j}\right) \cdot \left(\sum_ {j \in [ m ]} b _ {j} x _ {j}\right) = \sum_ {j \in [ m ]} c _ {j} x _ {j}.
$$

where  $a, b, c \in \mathbb{F}^m$  have all non-zero entries.

Moreover, it seems ideas implicit in Fractal, or alternatively a "plug-in" of the mentioned sparse bi-variate evaluation protocol into [Gab19] will lead to improved performance via this route; especially in cases where some of the prover work can be delegated to an outside helper (in  $\mathcal{P}\mathfrak{lon}\mathcal{K}$  there is less opportunity for such delegation, as the wiring is checked on the witness itself, whereas in [Gab19,  $\mathrm{CHM}^{+}19$ , COS19] it is in a sense checked on the random coefficients of the verifier).

# 2 Preliminaries

# 2.1 Terminology and Conventions

We assume our field  $\mathbb{F}$  is of prime order. We denote by  $\mathbb{F}_{<d}[X]$  the set of univariate polynomials over  $\mathbb{F}$  of degree smaller than  $d$ . We assume all algorithms described receive as an implicit parameter the security parameter  $\lambda$ .

Whenever we use the term "efficient", we mean an algorithm running in time  $\mathrm{poly}(\lambda)$ . Furthermore, we assume an "object generator"  $\mathcal{O}$  that is run with input  $\lambda$  before all protocols, and returns all fields and groups used. Specifically, in our protocol  $\mathcal{O}(\lambda) = (\mathbb{F},\mathbb{G}_1,\mathbb{G}_2,\mathbb{G}_t,e,g_1,g_2,g_t)$  where

-  $\mathbb{F}$  is a prime field of super-polynomial size  $r = \lambda^{\omega(1)}$ .  
-  $\mathbb{G}_1, \mathbb{G}_2, \mathbb{G}_t$  are all groups of size  $r$ , and  $e$  is an efficiently computable non-degenerate pairing  $e: \mathbb{G}_1 \times \mathbb{G}_2 \to \mathbb{G}_t$ .  
-  $g_{1}, g_{2}$  are uniformly chosen generators such that  $e(g_{1}, g_{2}) = g_{t}$ .

We usually let the  $\lambda$  parameter be implicit, i.e. write  $\mathbb{F}$  instead of  $\mathbb{F}(\lambda)$ . We write  $\mathbb{G}_1$  and  $\mathbb{G}_2$  additively. We use the notations  $[x]_1 \coloneqq x \cdot g_1$  and  $[x]_2 \coloneqq x \cdot g_2$ .

We often denote by  $[n]$  the integers  $\{1, \ldots, n\}$ . We use the acronym e.w.p for "except with probability"; i.e. e.w.p  $\gamma$  means with probability at least  $1 - \gamma$ .

universal SRS-based public-coin protocols We describe public-coin (meaning the verifier messages are uniformly chosen) interactive protocols between a prover and verifier; when deriving results for non-interactive protocols, we implicitly assume we can get a proof length equal to the total communication of the prover, using the Fiat-Shamir transform/a random oracle. Using this reduction between interactive and non-interactive protocols, we can refer to the "proof length" of an interactive protocol.

We allow our protocols to have access to a structured reference string (SRS) that can be derived in deterministic  $\mathsf{poly}(\lambda)$ -time from an "SRS of monomials" of the form  $\{\left[x^i\right]_1\}_{a\leq i\leq b},\{\left[x^i\right]_2\}_{c\leq i\leq d}$ , for uniform  $x\in \mathbb{F}$ , and some integers  $a,b,c,d$  with absolute value bounded by  $\mathsf{poly}(\overline{\lambda})$ . It then follows from Bowe et al. [BGM17] that the required SRS can be derived in a universal and updatable setup requiring only one honest participant; in the sense that an adversary controlling all but one of the participants in the setup does not gain more than a  $\mathsf{negl}(\lambda)$  advantage in its probability of producing a proof of any statement.

For notational simplicity, we sometimes use the SRS  $\mathbf{S}$  as an implicit parameter in protocols, and do not explicitly write it.

# 2.2 Analysis in the AGM model

For security analysis we will use the Algebraic Group Model of Fuchsbauer, Kiltz and Loss[FKL18]. In our protocols, by an algebraic adversary  $\mathcal{A}$  in an SRS-based protocol we mean a poly  $(\lambda)$ -time algorithm which satisfies the following.

- For  $i \in \{1,2\}$ , whenever  $\mathcal{A}$  outputs an element  $A \in \mathbb{G}_i$ , it also outputs a vector  $v$  over  $\mathbb{F}$  such that  $A = < v, \mathsf{sr}\mathsf{s}_{\mathrm{i}} >$ .

Idealized verifier checks for algebraic adversaries We introduce some terminology to capture the advantage of analysis in the AGM.

First we say our  $\mathbf{S}\mathbf{r}\mathbf{s}$  has degree  $Q$  if all elements of  $\mathbf{S}\mathbf{r}\mathbf{s}_{\mathrm{i}}$  are of the form  $[f(x)]_i$  for  $f \in \mathbb{F}_{<Q}[X]$  and uniform  $x \in \mathbb{F}$ . In the following discussion let us assume we are executing a protocol with a degree  $Q$  SRS, and denote by  $f_{i,j}$  the corresponding polynomial for the  $j$ 'th element of  $\mathbf{S}\mathbf{r}\mathbf{s}_{\mathrm{i}}$ .

Denote by  $a, b$  the vectors of  $\mathbb{F}$ -elements whose encodings in  $\mathbb{G}_1, \mathbb{G}_2$  an algebraic adversary  $\mathcal{A}$  outputs during a protocol execution; e.g., the  $j$ 'th  $\mathbb{G}_1$  element output by  $\mathcal{A}$  is  $[a_j]_1$ .

By a "real pairing check" we mean a check of the form

$$
(a \cdot T _ {1}) \cdot (T _ {2} \cdot b) = 0
$$

for some matrices  $T_{1}, T_{2}$  over  $\mathbb{F}$ . Note that such a check can indeed be done efficiently given the encoded elements and the pairing function  $e: \mathbb{G}_1 \times \mathbb{G}_2 \to \mathbb{G}_t$ .

Given such a "real pairing check", and the adversary  $\mathcal{A}$  and protocol execution during which the elements were output, define the corresponding "ideal check" as follows. Since  $\mathcal{A}$  is algebraic when he outputs  $[a_j]_i$  he also outputs a vector  $v$  such that, from linearity,  $a_{j} = \sum v_{\ell}f_{i,\ell}(x) = R_{i,j}(x)$  for  $R_{i,j}(X)\coloneqq \sum v_{\ell}f_{i,\ell}(X)$ . Denote, for  $i\in \{1,2\}$  the vector of polynomials  $R_{i} = (R_{i,j})_{j}$ . The corresponding ideal check, checks as a polynomial identity whether

$$
\left(R _ {1} \cdot T _ {1}\right) \cdot \left(T _ {2} \cdot R _ {2}\right) \equiv 0
$$

The following lemma is inspired by [FKL18]'s analysis of [Gro16], and tells us that for soundness analysis against algebraic adversaries it suffices to look at ideal checks. Before stating the lemma we define the  $Q$ -DLOG assumption similarly to [FKL18].

Definition 2.1. Fix integer  $Q$ . The  $Q$ -DLOG assumption for  $(\mathbb{G}_1, \mathbb{G}_2)$  states that given

$$
[ 1 ] _ {1}, [ x ] _ {1}, \ldots , [ x ^ {Q} ] _ {1}, [ 1 ] _ {2}, [ x ] _ {2}, \ldots , [ x ^ {Q} ] _ {2}
$$

for uniformly chosen  $x \in \mathbb{F}$ , the probability of an efficient  $\mathcal{A}$  outputting  $x$  is  $\operatorname{negl}(\lambda)$ .

Lemma 2.2. Assume the  $Q$ -DLOG for  $(\mathbb{G}_1,\mathbb{G}_2)$ . Given an algebraic adversary  $\mathcal{A}$  participating in a protocol with a degree  $Q$  SRS, the probability of any real pairing check passing is larger by at most an additive  $\mathrm{negl}(\lambda)$  factor than the probability the corresponding ideal check holds.

Proof. Let  $\gamma$  be the difference between the satisfiability of the real and ideal check. We describe an adversary  $\mathcal{A}^*$  for the  $Q$ -DLOG problem that succeeds with probability  $\gamma$ ; this implies  $\gamma = \mathsf{negl}(\lambda)$ .  $\mathcal{A}^*$  receives the challenge

$$
[ 1 ] _ {1}, [ x ] _ {1}, \ldots , [ x ^ {Q} ] _ {1}, [ 1 ] _ {2}, [ x ] _ {2}, \ldots , [ x ^ {Q} ] _ {2}
$$

and constructs using group operations the correct SRS for the protocol. Now  $\mathcal{A}^*$  runs the protocol with  $\mathcal{A}$ , simulating the verifier role. Note that as  $\mathcal{A}^*$  receives from  $\mathcal{A}$  the vectors of coefficients  $v$ , he can compute the polynomials  $\{R_{i,j}\}$  and check if we are in the case that the real check passed but ideal check failed. In case we are in this event,  $\mathcal{A}^*$  computes

$$
R := \left(R _ {1} \cdot T _ {1}\right) \left(T _ {2} \cdot R _ {2}\right).
$$

We have that  $R \in \mathbb{F}_{<2Q}[X]$  is a non-zero polynomial for which  $R(x) = 0$ . Thus  $\mathcal{A}^*$  can factor  $R$  and find  $x$ .

Knowledge soundness in the Algebraic Group Model We say a protocol  $\mathcal{P}$  between a prover  $\mathbf{P}$  and verifier  $\mathbf{V}$  for a relation  $\mathcal{R}$  has Knowledge Soundness in the Algebraic Group Model if there exists an efficient  $E$  such that the probability of any algebraic adversary  $\mathcal{A}$  winning the following game is  $\neg \mathrm{egl}(\lambda)$ .

1.  $\mathcal{A}$  chooses input  $\mathbf{x}$  and plays the role of  $\mathbf{P}$  in  $\mathcal{P}$  with input  $\mathbf{x}$ .  
2.  $E$  given access to all of  $\mathcal{A}$ 's messages during the protocol (including the coefficients of the linear combinations) outputs  $\omega$ .  
3.  $\mathcal{A}$  wins if

(a)  $\mathbf{V}$  outputs acc at the end of the protocol, and  
(b)  $(x,\omega)\notin \mathcal{R}$

# 3 A batched version of the [KZG10] scheme

Crucial to the efficiency of our protocol is a batched version of the [KZG10] polynomial commitment scheme (PCS) similar to Appendix C of [MBKM], allowing to query multiple committed polynomials at multiple points. We begin by defining polynomial commitment schemes in a manner conducive to our protocol. Specifically, we define the open procedure in a batched setting having multiple polynomials and evaluation points.

Definition 3.1. A  $d$ -polynomial commitment scheme consists of

-  $\operatorname{gen}(d)$  - a randomized algorithm that outputs an SRS srs.  
-  $\operatorname{com}(f, \operatorname{srs})$  - that given a polynomial  $f \in \mathbb{F}_{<d}[X]$  returns a commitment cm to  $f$ .  
- A public coin protocol open between parties  $\mathrm{P}_{\mathsf{PC}}$  and  $\mathrm{V}_{\mathsf{PC}}$ .  $\mathrm{P}_{\mathsf{PC}}$  is given  $f_{1},\ldots ,f_{t}\in \mathbb{F}_{<d}[X]$ .  $\mathrm{P}_{\mathsf{PC}}$  and  $\mathrm{V}_{\mathsf{PC}}$  are both given integer  $t = \mathrm{poly}(\lambda)$ ,  $\mathsf{cm}_1,\dots,\mathsf{cm}_t$  - the alleged commitments to  $f_{1},\ldots ,f_{t}$ ,  $z_{1},\ldots ,z_{t}\in \mathbb{F}$  and  $s_1,\ldots ,s_t\in \mathbb{F}$  - the alleged correct openings  $f_{1}(z_{1}),\ldots ,f_{t}(z_{t})$ . At the end of the protocol  $\mathrm{V}_{\mathsf{PC}}$  outputs acc or rej.

such that

- Completeness: Fix integer  $t$ ,  $z_1, \ldots, z_t \in \mathbb{F}$ ,  $f_1, \ldots, f_t \in \mathbb{F}_{<d}[X]$ . Suppose that for each  $i \in [t]$ ,  $\mathsf{cm}_i = \mathsf{com}(f_i, \mathsf{srs})$ . Then if open is run correctly with values  $t, \{\mathsf{cm}_i, z_i, s_i = f_i(z_i)\}_{i \in [t]}$ ,  $\mathrm{VPC}$  outputs acc with probability one.  
- Knowledge soundness in the algebraic group model: There exists an efficient  $E$  such that for any algebraic adversary  $\mathcal{A}$  the probability of  $\mathcal{A}$  winning the following game is  $\neg \mathrm{egl}(\lambda)$  over the randomness of  $\mathcal{A}$  and gen.

1. Given srs,  $\mathcal{A}$  outputs  $t,\mathsf{cm}_1,\ldots ,\mathsf{cm}_t$  
2.  $E$ , given access to the messages of  $\mathcal{A}$  during the previous step, outputs  $f_{1},\ldots ,f_{t}\in \mathbb{F}_{< d}[X]$ .  
3.  $\mathcal{A}$  outputs  $z_{1},\ldots ,z_{t}\in \mathbb{F}$ $s_1,\dots ,s_t\in \mathbb{F}$  
4.  $\mathcal{A}$  takes the part of  $\mathrm{P_{PC}}$  in the protocol open with inputs  $\mathsf{cm}_1,\ldots ,\mathsf{cm}_t,z_1,\ldots ,z_t,s_1,\ldots ,s_t$  
5. A wins if

-  $\mathrm{V}_{\mathrm{PC}}$  outputs acc at the end of the protocol.  
- For some  $i \in [t]$ ,  $s_i \neq f_i(z_i)$ .

Remark 3.2. Note that the above notion of knowledge soundness for a PCS does not coincide with that of knowledge soundness for a relation as defined in Section 2.2. The goal is to capture the notion of  $\mathcal{A}$  "knowing" during commitment time the polynomial they later answer queries about. Arguably, this could have been called binding knowledge soundness, but we stick with the shorter term.

It's interesting to note that the algebraic group model is crucial for allowing us to model both binding and knowledge soundness in one clean game - without it we typically cannot require  $E$  to return the polynomial immediately after  $\mathcal{A}$ 's commitment. Rather,  $E$  may require rewinding  $\mathcal{A}$  during the open procedure for that. This is one reason why papers that deal with generic  $PCS$ , e.g. Section 2.3 of [BDFG20], define separate notions of knowledge soundness and binding.

# 3.1 The PCS

We describe the following scheme based on [KZG10, MBKM].

1.  $\mathbf{gen}(d)$  - choose uniform  $x\in \mathbb{F}$ . Output  $\mathbf{sr}\mathbf{s} = ([1]_1,[x]_1,\ldots ,[x^{d - 1}]_1,[1]_2,[x]_2)$ .

2.  $\operatorname{com}(f, \operatorname{sr}s) := [f(x)]_1$ .  
3. We first describe the open protocol in the case  $z_{1} = \ldots = z_{t} = z$ .  
[ \text{open}(\{cm_{i}\}, \{z_{i}\}, \{s_{i}\}) ]:

(a)  $\mathrm{V}_{\mathsf{PC}}$  sends random  $\gamma \in \mathbb{F}$  
(b)  $\mathrm{P_{PC}}$  computes the polynomial

$$
h (X) := \sum_ {i = 1} ^ {t} \gamma^ {i - 1} \cdot \frac {f _ {i} (X) - f _ {i} (z)}{X - z}
$$

and using srs computes and sends  $W \coloneqq [h(x)]_1$ .

(c)  $\mathrm{V}_{\mathsf{PC}}$  computes the elements

$$
F := \sum_ {i \in [ t ]} \gamma^ {i - 1} \cdot \operatorname {c m} _ {i}, v := \left[ \sum_ {i \in [ t ]} \gamma^ {i - 1} \cdot s _ {i} \right] _ {1}
$$

(d)  $\mathrm{V}_{\mathsf{PC}}$  outputs acc if and only if

$$
e (F - v, [ 1 ] _ {2}) \cdot e (- W, [ x - z ] _ {2}) = 1.
$$

We argue knowledge soundness for the above protocol. More precisely, we argue the existence of an efficient  $E$  such that an algebraic adversary  $\mathcal{A}$  can only win the KS game w.p.  $\neg \mathrm{egl}(\lambda)$  when restricting itself to choosing  $z = z_{1} = \ldots = z_{t}$ .

Let  $\mathcal{A}$  be such an algebraic adversary.

$\mathcal{A}$  begins by outputting  $\mathsf{cm}_1, \ldots, \mathsf{cm}_t$ . Each  $\mathsf{cm}_i$  is a linear combination  $\sum_{j=0}^{d-1} a_{i,j} [x^j]_1$ .  $E$ , who is given the coefficients  $\{a_{i,j}\}$ , simply outputs the polynomials

$$
f _ {i} (X) := \sum_ {j = 0} ^ {d - 1} a _ {i, j} \cdot X ^ {j}.
$$

$\mathcal{A}$  now outputs  $z, s_1, \ldots, s_t \in \mathbb{F}$ . Assume that for some  $i \in [t]$ ,  $f_i(z) \neq s_i$ . We show that for any strategy of  $\mathcal{A}$  from this point,  $\mathrm{V}_{\mathrm{poly}}$  outputs  $\mathrm{acc}$  w.p  $\mathrm{neg}(|\lambda|)$ .

In the first step of open,  $\mathbf{V}_{\mathrm{poly}}$  chooses a random  $\gamma \in \mathbb{F}$ . Define

$$
f (X) := \sum_ {i \in [ t ]} \gamma^ {i - 1} \cdot f _ {i} (X), s := \sum_ {i \in [ t ]} \gamma^ {i - 1} \cdot s _ {i}.
$$

We have that e.w.p.  $t / |\mathbb{F}|$ ,  $f(z) \neq s$ . Now  $\mathcal{A}$  outputs  $W = H(x)$  for some  $H \in \mathbb{F}_{<d}[X]$ . According to Lemma 2.2, it suffices to upper bound the probability that the ideal check corresponding to the real pairing check in the protocol passes. It has the form

$$
f (X) - s \equiv H (X) (X - z).
$$

The check passing implies that  $f(X) - s$  is divisible by  $(X - z)$ , which implies  $f(z) = s$ . Thus the ideal check can only pass w.p.  $\mathsf{negl}(\lambda)$  over the randomness of  $\mathrm{V}_{\mathrm{poly}}$ , which implies the same thing for the real check according to Lemma 2.2.

The open protocol for multiple evaluation points simply consists of running in parallel the open protocol for each evaluation point and the polynomials evaluated at that point. And then applying a generic method for batch randomized evaluation of pairing equations. For notational simplicity we describe the open protocol explicitly only in the case of two distinct evaluation points among  $z_{1},\ldots ,z_{t}$  (this also happens to be our case in the main protocol). For this, let us denote the distinct evaluation points by  $z,z^{\prime}$  and by  $t_1,t_2$  the number of polynomials and by  $\{f_i\}_{i\in [t_1]},\{f_i'\}_{i\in [t_2]}$  the polynomials to be evaluated at  $z,z^{\prime}$  respectively.

open  $\left(\left\{cm_{i}\right\}_{i\in [t_{1}]},\left\{cm_{i}^{\prime}\right\}_{i\in [t_{2}]},\left\{z,z^{\prime}\right\},\left\{s_{i},s_{i}^{\prime}\right\}\right)$

(a)  $\mathrm{V}_{\mathsf{PC}}$  sends random  $\gamma ,\gamma^{\prime}\in \mathbb{F}$  
(b)  $\mathrm{P}_{\mathsf{PC}}$  computes the polynomials

$$
h (X) := \sum_ {i = 1} ^ {t _ {1}} \gamma^ {i - 1} \cdot \frac {f _ {i} (X) - f _ {i} (z)}{X - z}
$$

$$
h ^ {\prime} (X) := \sum_ {i = 1} ^ {t _ {2}} \gamma^ {\prime i - 1} \cdot \frac {f _ {i} ^ {\prime} (X) - f _ {i} ^ {\prime} \left(z ^ {\prime}\right)}{X - z ^ {\prime}}
$$

and using srs computes and sends  $W \coloneqq [h(x)]_1$ ,  $W' \coloneqq [h'(x)]_1$ .

(c)  $\mathrm{V}_{\mathsf{PC}}$  chooses random  $r^{\prime}\in \mathbb{F}$  
(d)  $\mathrm{V}_{\mathsf{PC}}$  computes the element

$$
F := \left(\sum_ {i \in [ t _ {1} ]} \gamma^ {i - 1} \cdot \mathsf {c m} _ {i} - \left[ \sum_ {i \in [ t _ {1} ]} \gamma^ {i - 1} \cdot s _ {i} \right] _ {1}\right) + r ^ {\prime} \cdot \left(\sum_ {i \in [ t _ {2} ]} \gamma^ {\prime i - 1} \cdot \mathsf {c m} _ {i} ^ {\prime} - \left[ \sum_ {i \in [ t _ {2} ]} \gamma^ {\prime i - 1} \cdot s _ {i} ^ {\prime} \right] _ {1}\right)
$$

$\mathrm{V}_{\mathrm{PC}}$  computes outputs acc if and only if

$$
e \left(F + z \cdot W + r ^ {\prime} z ^ {\prime} \cdot W ^ {\prime}, [ 1 ] _ {2}\right) \cdot e (- W - r ^ {\prime} \cdot W ^ {\prime}, [ x ] _ {2}) = 1.
$$

We summarize the efficiency properties of this batched version of the [KZG10] scheme.

Lemma 3.3. Fix positive integer  $d$ . There is a  $d$ -polynomial commitment scheme  $\mathcal{S}$  such that

(a) For  $n \leq d$  and  $f \in \mathbb{F}_{<n}[X]$ , computing  $\mathsf{com}(f)$  requires  $n \mathbb{G}_1$ -exponentiations.  
(b) Given  $\mathbf{z} := (z_1, \ldots, z_t) \in \mathbb{F}^t$ ,  $f_1, \ldots, f_t \in \mathbb{F}_{<d}[X]$ , denote by  $t^*$  the number of distinct values in  $\mathbf{z}$ ; and for  $i \in [t^*]$ ,  $d_i := \max \{\deg(f_i)\}_{i \in S_i}$  where  $S_i$  is the set of indices  $j$  such that  $z_j$  equals the  $i$ 'th distinct point in  $\mathbf{z}$ . Let  $\mathsf{cm}_i = \mathsf{com}(f_i)$ . Then open  $(\{cm_i, f_i, z_i, s_i\})$  requires

i.  $\sum_{i\in [t^{*}]}d_{i}\mathbb{G}_{1}$  -exponentiations of  $\mathrm{P}_{\mathsf{PC}}$

ii.  $t + 2t^{*} - 2\mathbb{G}_{1}$  -exponentiations and 2 pairings of  $\mathrm{V_{PC}}$

# 4 Idealised low-degree protocols

We define a limited type of protocol between a prover and a verifier to cleanly capture and abstract the use of a polynomial commitment scheme such as [KZG10]. In this protocol, the prover sends low-degree polynomials to a third trusted party  $\mathcal{I}$ . The verifier may then ask  $\mathcal{I}$  whether certain identities hold between the prover's polynomials, and additional predefined polynomials known to the verifier.

Definition 4.1. Fix positive integers  $d, D, t, \ell$ . A  $(d, D, t, \ell)$ -polynomial protocol is a multiround protocol between a prover  $\mathrm{P}_{\mathrm{poly}}$ , verifier  $\mathrm{V}_{\mathrm{poly}}$  and trusted party  $\mathcal{I}$  that proceeds as follows.

1. The protocol definition includes a set of preprocessed polynomials  $g_1, \ldots, g_\ell \in \mathbb{F}_{<d}[X]$ .  
2. The messages of  $\mathrm{P}_{\mathrm{poly}}$  are sent to  $\mathcal{I}$  and are of the form  $f$  for  $f \in \mathbb{F}_{<d}[X]$ . If  $\mathrm{P}_{\mathrm{poly}}$  sends a message not of this form, the protocol is aborted.  
3. The messages of  $\mathrm{V}_{\mathrm{poly}}$  to  $\mathrm{P}_{\mathrm{poly}}$  are arbitrary (but we will concentrate on public coin protocols where the messages are simply random coins).  
4. At the end of the protocol, suppose  $f_{1},\ldots ,f_{t}$  are the polynomials that were sent from  $\mathrm{P}_{\mathrm{poly}}$  to  $\mathcal{I}$ .  $\mathrm{V}_{\mathrm{poly}}$  may ask  $\mathcal{I}$  if certain polynomial identities hold between  $\{f_1,\dots ,f_t,g_1,\dots ,g_\ell \}$ . Where each identity is of the form

$$
F (X) := G (X, h _ {1} (v _ {1} (X)), \ldots , h _ {M} (v _ {M} (X))) \equiv 0,
$$

for some  $h_i \in \{f_1, \ldots, f_t, g_1, \ldots, g_\ell\}$ ,  $G \in \mathbb{F}[X, X_1, \ldots, X_M]$ ,  $v_1, \ldots, v_M \in \mathbb{F}_{<d}[X]$  such that  $F \in \mathbb{F}_{<D}[X]$  for every choice of  $f_1, \ldots, f_t$  made by  $\mathrm{P}_{\mathrm{poly}}$  when following the protocol correctly.

5. After receiving the answers from  $\mathcal{I}$  regarding the identities,  $\mathrm{V}_{\mathrm{poly}}$  outputs acc if all identities hold, and outputs rej otherwise.

Remark 4.2. A more expressive model would be to have  $\mathrm{P}_{\mathrm{poly}}$  send messages  $(f,n)$  for  $n \leq d$  to  $\mathcal{I}$  instead of just  $f$ ; and have  $\mathcal{I}$  enforce  $f \in \mathbb{F}_{<n}[X]$ . We avoid doing this as this extra power is not needed for our protocol, and results in reduced efficiency as it translates to needing to use a polynomial commitment scheme with the ability to dynamically enforce a smaller than  $d$  degree bound (as the [MBKM]-variant of [KZG10] is able to do).

We define polynomial protocols for relations in the natural way.

Definition 4.3. Given a relation  $\mathcal{R}$ , a polynomial protocol for  $\mathcal{R}$  is a polynomial protocol with the following additional properties.

1. At the beginning of the protocol,  $\mathrm{P}_{\mathrm{poly}}$  and  $\mathrm{V}_{\mathrm{poly}}$  are both additionally given an input  $\times$ . The description of  $\mathrm{P}_{\mathrm{poly}}$  assumes possession of  $\omega$  such that  $(\times, \omega) \in \mathcal{R}$ .

2. Completeness: If  $\mathrm{P}_{\mathrm{poly}}$  follows the protocol correctly using a witness  $\omega$  for  $x$ ,  $\mathrm{V}_{\mathrm{poly}}$  accepts with probability one.  
3. Knowledge Soundness: There exists an efficient  $E$ , that given access to the messages of  $\mathrm{P}_{\mathrm{poly}}$  to  $\mathcal{I}$  outputs  $\omega$  such that, for any strategy of  $\mathrm{P}_{\mathrm{poly}}$ , the probability of the following event is  $\neg \mathrm{egl}(\lambda)$ .

(a)  $\mathbf{V}_{\mathrm{poly}}$  outputs acc at the end of the protocol, and  
(b)  $(\mathsf{x},\omega)\notin \mathcal{R}$

Remark 4.4. We intentionally do not define a zero-knowledge property for idealized protocols, as achieving  $ZK$  will depend on how much information on the polynomials sent to  $\mathcal{I}$  is leaked in the final "compiled" protocol. This in turn depends on specific details of the polynomial commitment scheme used for compilation.

# 4.1 Polynomial protocols on ranges

In our protocol  $\mathrm{V}_{\mathrm{poly}}$  actually needs to check if certain polynomial equations hold on a certain range of input values, rather than as a polynomial identity. Motivated by this, for a subset  $S \subset \mathbb{F}$ , we define an  $S$ -ranged  $(d, D, t, \ell)$ -polynomial protocol identically to a  $(d, D, t, \ell)$ -polynomial protocol, except that the verifier asks if his identities hold on all points of  $S$ , rather than identically. We then define ranged polynomial protocols for relations in the exact same way as in Definition 4.3.

We show that converting a ranged protocol to a polynomial protocol only incurs one additional prover polynomial.

Lemma 4.5. Let  $\mathcal{P}$  be an  $S$ -ranged  $(d, D, t, \ell)$ -polynomial protocol for  $\mathcal{R}$ . Then we can construct a  $(\max \{d, |S|, D - |S|\}, D, t + 1, \ell + 1)$ -polynomial protocol  $\mathcal{P}^*$  for  $\mathcal{R}$ .

For the lemma, we use the following simple claim.

Claim 4.6. Fix  $F_1, \ldots, F_k \in \mathbb{F}_{<n}[X]$ . Fix  $Z \in \mathbb{F}_{<n}[X]$ . Suppose that for some  $i \in [k]$ ,  $Z \nmid F_i$ . Then

1. e.w.p  $1 / |\mathbb{F}|$  over uniform  $a_1, \ldots, a_k \in \mathbb{F}$ ,  $Z$  doesn't divide

$$
F := \sum_ {j = 1} ^ {k} a _ {j} \cdot F _ {j}.
$$

2. Assuming  $Z$  decomposes to distinct linear factors over  $\mathbb{F}$ , e.w.p  $k / |\mathbb{F}|$  over uniform  $a \in \mathbb{F}$ ,  $Z$  doesn't divide

$$
G := \sum_ {j = 1} ^ {k} a ^ {j - 1} \cdot F _ {j}.
$$

Proof.  $Z|F$  is equivalent to  $F \mod Z = 0$ . Denoting  $R := F_i \mod Z$ , we have that  $R \neq 0$ ; i.e.  $R$  isn't the zero polynomial. And we have

$$
F = \sum_ {j = 1, j \neq i} ^ {k} a _ {j} \cdot F _ {j} + a _ {i} \cdot R (\mathrm {m o d} Z)
$$

Thus, for any fixing of  $\{a_j\}_{j\neq i}$  there is at most one value  $a_{i}\in \mathbb{F}$  such that  $F$  mod  $Z = 0$  The first item of the claim follows.

To prove the second, write similarly

$$
G = \sum_ {j = 1, j \neq i} ^ {k} a ^ {j - 1} \cdot F _ {j} + a ^ {i - 1} \cdot R \pmod {Z}
$$

Let  $x \in \mathbb{F}$  be such that  $Z(x) = 0$  but  $R(x) \neq 0$ . Then  $G \mod Z = 0$  implies  $G(x) = 0$ , which means  $a$  is a root of the non-zero polynomial

$$
g (Y) := \sum_ {j = 1, j \neq i} ^ {k} Y ^ {j - 1} \cdot F _ {j} (x) + Y ^ {i - 1} \cdot R (x),
$$

which is the case for at most  $k$  values of  $a$ .

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/bcbee43b-b9d5-4e91-bde1-159a58b97fa2/723169dc4559cefdea533675db3f75f009eef42bc602fdd31a0447e9278b08d1.jpg)

Proof. (Of Lemma 4.5) Let  $\mathcal{P}$  be the  $S$ -ranged  $(d, D, t, \ell)$ -polynomial protocol. We construct the protocol  $\mathcal{P}^*$ . The set of preprocessed polynomials in  $\mathcal{P}^*$  are the same as in  $\mathcal{P}$  with the addition of  $Z_S(X) := \prod_{a \in S} (X - a)$ .  $\mathcal{P}^*$  proceeds exactly as  $\mathcal{P}$  until the point where  $\mathrm{V}_{\mathrm{poly}}$  asks about identities on  $S$ . Suppose that the  $k$  identities the verifier asks about are  $F_1(X), \ldots, F_k(X)$  (where each  $F_i$  is of total degree at most  $D$  and of the form described in Definition 4.1).  $\mathcal{P}^*$  now proceeds as follows:

-  $\mathrm{V}_{\mathrm{poly}}$  sends uniform  $a_1, \ldots, a_k \in \mathbb{F}$  to  $\mathrm{P}_{\mathrm{poly}}$ .  
-  $\mathrm{P}_{\mathrm{poly}}$  computes the polynomial  $T := \frac{\sum_{i \in [k]} a_i \cdot F_i}{Z_S}$ .  
-  $\mathrm{P}_{\mathrm{poly}}$  sends  $T$  to  $\mathcal{I}$ .  
-  $V_{poly}$  queries the identity

$$
\sum_ {i \in [ k ]} a _ {i} \cdot F _ {i} (X) \equiv T \cdot Z _ {S}
$$

It follows from Claim 4.6 that e.w.p.  $1 / |\mathbb{F}|$  over  $\mathrm{V}_{\mathrm{poly}}$  's choice of  $a_1,\ldots ,a_k$ , the existence of an appropriate  $T\in \mathbb{F}[X]$  is equivalent to  $F_{1},\ldots ,F_{k}$  vanishing on  $S$ . This in turn is equivalent to  $\mathrm{V}_{\mathrm{poly}}$  outputting acc in the analogous execution of  $\mathcal{P}$ .

# 4.2 From polynomial protocols to protocols against algebraic adversaries

We wish to use the polynomial commitment scheme of Section 3 to compile a polynomial protocol into one with knowledge soundness in the algebraic group model (in the sense defined in Section 2.2).

For the purpose of capturing the efficiency of the transformation, we first define somewhat technical measures of the  $(d,D,t,\ell)$ -polynomial protocol  $\mathcal{P}$ .

For  $i \in [t]$ , let  $d_{i}$  be the maximal degree of  $f_{i}$  sent by an honest prover in  $\mathcal{P}$ . Assume only one identity  $G(X, h_{1}(v_{1}(X)), \ldots, h_{M}(v_{M}(X))) \equiv 0$  is checked by  $V_{\mathrm{poly}}$  in  $\mathcal{P}$ .

For  $i \in [M]$ , let  $d_i'$  be the "matching"  $d_j$ . That is  $d_i' = d_j$  if  $h_i = f_j$ , and  $d_i' = \deg(g_j)$  if  $h_i = g_j$ .

Let  $t^* = t^*(\mathcal{P})$  be the number of distinct polynomials amongst  $v_1, \ldots, v_M$ . Let  $S_1 \cup \ldots \cup S_{t^*} = [M]$  be a partition of  $[M]$  according to the distinct values. For  $j \in [t^*]$ , let  $e_j := \max \{d_i'\}_{i \in S_j}$

Finally, define  $\mathsf{e}(\mathcal{P})\coloneqq \sum_{i\in [t]}(d_i + 1) + \sum_{j\in [t^* ]}e_j$

Lemma 4.7. Let  $\mathcal{P}$  be a public coin  $(d,D,t,\ell)$ -polynomial protocol for a relation  $\mathcal{R}$  where only one identity is checked by  $\mathrm{V}_{\mathrm{poly}}$ . Then we can construct a protocol  $\mathcal{P}^*$  for  $\mathcal{R}$  with knowledge soundness in the Algebraic Group Model under 2d-DLOG such that

1. The prover  $\mathbf{P}$  in  $\mathcal{P}^*$  requires  $\mathsf{e}(\mathcal{P})\subsetneq$  -exponentiations.  
2. The total prover communication consists of  $t + t^{*}(\mathcal{P})$ $\mathbb{G}_1$  elements and  $M$  Felements.  
3. The verifier  $\mathbf{V}$  requires  $t + t^{*}(\mathcal{P})$ $\mathbb{G}_1$ -exponentiations, two pairings and one evaluation of  $G$ .

Proof. Let  $\mathcal{S} = (\mathsf{gen},\mathsf{com},\mathsf{open})$  be the  $d$ -polynomial commitment scheme described in Lemma 3.3. The SRS of  $\mathcal{P}^*$  includes  $\mathsf{srs} = \mathsf{gen}(d)$ , with the addition of  $\{\mathsf{com}(g_1),\ldots,\mathsf{com}(g_\ell)\}$ .

Given  $\mathcal{P}$  we describe  $\mathcal{P}^*$ .  $\mathbf{P}$  and  $\mathbf{V}$  behave identically to  $\mathrm{P}_{\mathrm{poly}}$  and  $\mathrm{V}_{\mathrm{poly}}$ , except in the following two cases.

- Whenever  $\mathrm{P}_{\mathrm{poly}}$  sends a polynomial  $f_{i} \in \mathbb{F}_{<d}[X]$  to  $\mathcal{I}$  in  $\mathcal{P}$ ,  $\mathbf{P}$  sends  $\mathsf{cm}_i = \mathsf{com}(f_i)$  to  $\mathbf{V}$ .  
- Let  $v_{1}^{*}, \ldots, v_{t^{*}}^{*}$  be the distinct polynomials amongst  $v_{1}, \ldots, v_{M}$ . When  $V_{poly}$  asks about the identity

$$
F (X) := G (X, h _ {1} (v _ {1} (X)), \ldots , h _ {M} (v _ {M} (X))) \equiv 0,
$$

1.  $\mathbf{V}$  chooses random  $x\in \mathbb{F}$ , computes  $v_{1}^{*}(x),\ldots ,v_{t^{*}}^{*}(x)$ , and sends  $x$  to  $\mathbf{P}$ .  
2.  $\mathbf{P}$  replies with  $\{s_i\}_{i\in [M]}$ , which are the alleged values  $h_1(v_1(x)),\ldots ,h_M(v_M(x))$  
3.  $\mathbf{V}$  engages in the protocol open with  $\mathbf{P}$  to verify the correctness of  $\{s_i\}$  
4.  $\mathbf{V}$  outputs acc if and only if

$$
G (x, s _ {1}, \ldots , s _ {M}) = 0.
$$

The efficiency claims about  $\mathcal{P}^*$  follow directly from Lemma 3.3.

To prove the claim about knowledge soundness in the AGM we must describe the extractor  $E$  for the protocol  $\mathcal{P}^*$ . For this purpose, let  $E_{\mathcal{P}}$  be the extractor of the protocol  $\mathcal{P}$  as guaranteed to exist from Definition 4.3, and  $E_{\mathcal{S}}$  be the extractor for the Knowledge Soundness game of  $\mathcal{S}$  as in Definition 3.1.

Now assume an algebraic adversary  $\mathcal{A}$  is taking the role of  $\mathbf{P}$  in  $\mathcal{P}^*$ .

1.  $E$  sends the commitments  $\mathsf{cm}_1, \ldots, \mathsf{cm}_t$  to  $E_{\mathcal{S}}$  and receives in return  $f_1, \ldots, f_t \in \mathbb{F}_{<d}[X]$ .  
2.  $E$  plays the role of  $\mathcal{I}$  in interaction with  $E_{\mathcal{P}}$ , sending him the polynomials  $f_{1},\ldots ,f_{t}$ .  
3. When  $E_{\mathcal{P}}$  outputs  $\omega$ ,  $E$  also outputs  $\omega$ .

Now let us define two events (over the randomness of  $\mathbf{V},\mathcal{A}$  and gen):

1. We think of an adversary  $\mathcal{A}_{\mathcal{P}}$  participating in  $\mathcal{P}$ , and using the polynomials  $f_{1},\ldots ,f_{t}$  as their messages to  $\mathcal{I}$ . We define  $A$  to be the event that the identity  $F$  held, but  $(\mathbf{x},\omega)\notin \mathcal{R}$ . By the KS of  $\mathcal{P}$ ,  $\operatorname*{Pr}(A) = \operatorname{negl}(\lambda)$ .  
2. We let  $B$  be the event that for some  $i \in [M]$ ,  $h_i(v_i(x)) \neq s_i$ , and at the same time  $\mathrm{V}_{\mathsf{PC}}$  has output acc when open was run as a subroutine in Step 3. By the KS of  $\mathcal{S}$ ,  $\operatorname*{Pr}(B) = \operatorname{negl}(\lambda)$ .

Now look at the event  $C$  that  $\mathbf{V}$  outputs acc, but  $E$  failed in the sense that  $(\mathsf{x},\omega)\notin \mathcal{R}$ . We split  $C$  into two events.

1.  $A$  or  $B$  also happened - this has  $\mathsf{negl}(\lambda)$  probability.  
2.  $C$  happened but not  $A$  or  $B$ . This means  $F$  is not the zero polynomial, but  $F(x) = 0$ ; which happens w.p.  $\mathsf{negl}(\lambda)$ .

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/bcbee43b-b9d5-4e91-bde1-159a58b97fa2/589449b0f53d165904d03e7dcdd046ac903109789fef424480473637534785dd.jpg)

Reducing the number of field elements We describe an optimization by Mary Maller, to reduce the number of  $\mathbb{F}$ -elements in the proof from  $M$ . We begin with an illustrating example. Suppose  $\mathbf{V}$  wishes to check the identity  $h_1(X) \cdot h_2(X) - h_3(X) \equiv 0$ . The compilation described above would have  $\mathbf{P}$  send the values of  $h_1, h_2, h_3$  at a random  $x \in \mathbb{F}$ ; and  $\mathbf{V}$  would check if  $h_1(x)h_2(x) - h_3(x) = 0$ . Thus,  $\mathbf{P}$  sends three field elements.

Note however, that we could instead have  $\mathbf{P}$  send only  $c\coloneqq h_1(x)$ , and then simply verify in the open protocol whether the polynomial  $L(X)\coloneqq c\cdot h_2(X) - h_3(X)$  is equal to zero at  $x$ . (Note that we can compute  $\mathsf{com}(L) = c\cdot \mathsf{com}(h_2) - \mathsf{com}(h_3)$ .) We refer to  $L$  later as the linearisation polynomial.

To describe the general method, we must define another technical measure of a polynomial protocol. We assume again (mainly for simplicity) that  $\mathrm{V}_{\mathrm{poly}}$  checks only one identity  $F$ . Now define  $\mathfrak{r}(\mathcal{P})$  to be the minimal size of a subset  $S \subset [M]$  such that

-  $([M] \setminus S) \subset S_i$  for one of the subsets  $S_i$  of the partition described before Lemma 4.7.  
- The polynomial  $G$  such that

$$
F (X) := G (X, h _ {1} (v _ {1} (X)), \dots , h _ {M} (v _ {M} (X)))
$$

has degree zero or one as a polynomial in the variables  $\{X_{j}\}_{j\in [M]\backslash S}$  whose coefficients are polynomials in  $X$  and  $\{X_j\}_{j\in S}$ .

Assume  $\mathcal{P}$  is such that  $r\coloneqq r(\mathcal{P}) < M$ . We claim that the reduction of Lemma 4.7 can be changed so that only  $r$ $\mathbb{F}$ -elements are sent by  $\mathbf{P}$ .

1.  $\mathbf{P}$  now sends only  $\{s_i = h_i(v_i(x))\}_{i\in S}$ .  
2. Now let  $L$  be the restriction  $G|_{X = x; X_i = s_i, i \in S}$ .  $\mathbf{V}$  and  $\mathbf{P}$  use  $\{\operatorname{com}(f_i)\}_{i \in S}$ , and the linearity of  $\mathbf{com}$ , to compute the commitment to the corresponding restriction  $F_L$  of  $F$ .  
3. Now  $\mathbf{P}$  and  $\mathbf{V}$  engage in the protocol open to verify the correctness of the evaluations  $\{s_i\}_{i\in S}$ , and additionally to verify  $F_{L}(x) = 0$ .

# 5 Polynomial protocols for identifying permutations

At the heart of our universal SNARK is a "permutation check" inspired by the permutation argument originally presented by Bayer and Groth [BG12] and its variants in  $\mathrm{[BCC^{+}16, MBKM]}$ . Again, our main advantage over [MBKM] is getting a simpler protocol by working with univariate polynomials and multiplicative subgroups.

Degree bounds: We use two integer parameters  $n \leq d$ . Intuitively,  $n$  is the degree of the honest prover's polynomials, and  $d$  is the bound we actually enforce on malicious provers. Accordingly, we assume degree bound  $n$  while analyzing prover efficiency and describing "official" protocol inputs; but allow degree bound  $d$  while analyzing soundness.

We assume the existence of a multiplicative subgroup  $H \subset \mathbb{F}$  of order  $n$  with generator  $\mathbf{g}$ .

For  $i \in [n]$ , we denote by  $L_{i}(X)$  the element of  $\mathbb{F}_{<n}[X]$  with  $L_{i}(\mathbf{g}^{i}) = 1$  and  $L_{i}(a) = 0$  for  $a \in H$  different from  $\mathbf{g}^i$ , i.e.  $\{L_i\}_{i \in [n]}$  is a Lagrange basis for  $H$ .

One thing to note is that the  $\{L_i\}$  can "reduce point checks to range checks". More precisely, the following claim follows directly from the definition of  $\{L_i\}$ .

Claim 5.1. Fix  $i \in [n]$ , and  $Z, Z^{*} \in \mathbb{F}[X]$ . Then  $L_{i}(a)(Z(a) - Z^{*}(a)) = 0$  for each  $a \in H$  if and only if  $Z(\mathbf{g}^i) = Z^{*}(\mathbf{g}^{i})$ .

For  $f, g \in \mathbb{F}_{<d}[X]$  and a permutation  $\sigma : [n] \to [n]$ , we write  $g = \sigma(f)$  if for each  $i \in [n]$ ,  $g(\mathbf{g}^i) = f(\mathbf{g}^{\sigma(i)})$ .

We present a ranged polynomial protocol enabling  $\mathrm{P}_{\mathrm{poly}}$  to prove that  $g = \sigma(f)$ .

Preprocessed polynomials: The polynomial  $\mathsf{S}_{\mathsf{ID}} \in \mathbb{F}_{<n}[X]$  defined by  $\mathsf{S}_{\mathsf{ID}}(\mathbf{g}^i) = i$  for each  $i \in [n]$  and  $\mathsf{S}_{\sigma} \in \mathbb{F}_{<n}[X]$  defined by  $\mathsf{S}_{\sigma}(\mathbf{g}^i) = \sigma(i)$  for each  $i \in [n]$ .

Inputs:  $f, g \in \mathbb{F}_{<n}[X]$

Protocol:

1.  $\mathrm{V}_{\mathrm{poly}}$  chooses random  $\beta, \gamma \in \mathbb{F}$  and sends them to  $\mathrm{P}_{\mathrm{poly}}$ .  
2. Let  $f' := f + \beta \cdot S_{\mathbf{ID}} + \gamma, g' := g + \beta \cdot S_{\sigma} + \gamma$ . That is, for  $i \in [n]$

$$
f ^ {\prime} (\mathbf {g} ^ {i}) = f (\mathbf {g} ^ {i}) + \beta \cdot i + \gamma , g ^ {\prime} (\mathbf {g} ^ {i}) = g (\mathbf {g} ^ {i}) + \beta \cdot \sigma (i) + \gamma
$$

3.  $\mathrm{P}_{\mathrm{poly}}$  computes  $Z \in \mathbb{F}_{<n}[X]$ , such that  $Z(\mathbf{g}) = 1$ ; and for  $i \in \{2, \ldots, n\}$

$$
Z (\mathbf {g} ^ {i}) = \prod_ {1 \leq j <   i} f ^ {\prime} (\mathbf {g} ^ {j}) / g ^ {\prime} (\mathbf {g} ^ {j}).
$$

(If one of the product elements is undefined, which happens w.p.  $\neg \mathrm{egl}(\lambda)$  over  $\gamma$ , the protocol is aborted<sup>9</sup>.)

4.  $\mathrm{P}_{\mathrm{poly}}$  sends  $Z$  to  $\mathcal{I}$  
5.  $\mathrm{V}_{\mathrm{poly}}$  checks if for all  $a \in H$

(a)  $L_{1}(a)(Z(a) - 1) = 0.$  
(b)  $Z(a)f^{\prime}(a) = g^{\prime}(a)Z(a\cdot \mathbf{g}).$

and outputs acc iff all checks hold.

Lemma 5.2. Fix  $f, g \in \mathbb{F}_{<d}[X]$ . For any strategy of  $\mathrm{P}_{\mathrm{poly}}$ , the probability of  $\mathrm{V}_{\mathrm{poly}}$  outputting acc in the above protocol when  $g \neq \sigma(f)$  is  $\mathrm{neg}(\lambda)$ .

Proof. Suppose that  $g \neq \sigma(f)$ . By claim A.1, e.w.p  $\mathsf{neg}(\lambda)$  over the choice of  $\beta, \gamma \in \mathbb{F}$ ,

$$
a := \prod_ {i \in [ n ]} f ^ {\prime} (\mathbf {g} ^ {i}) \neq b := \prod_ {i \in [ n ]} g ^ {\prime} (\mathbf {g} ^ {i}).
$$

Assume  $\beta, \gamma$  were chosen such that the above holds, and also such that  $g^{\prime}(\mathbf{g}^{i}) \neq 0$  for all  $i \in [n]$ . We show  $\mathrm{V}_{\mathrm{poly}}$  rejects; specifically, that assuming both identities  $\mathrm{V}_{\mathrm{poly}}$  checks hold leads to contradiction.

From the first check we know that  $Z(\mathbf{g}) = 1$ . From the second check we can show inductively, that for each  $i \in [n]$

$$
Z (\mathbf {g} ^ {i + 1}) = \prod_ {1 \leq j \leq i} \frac {f ^ {\prime} (\mathbf {g} ^ {j})}{g ^ {\prime} (\mathbf {g} ^ {j})}.
$$

In particular,  $Z(\mathbf{g}^{n + 1}) = a / b$ .

$$
\mathrm {A s} \mathbf {g} ^ {n + 1} = \mathbf {g},
$$

$$
1 = Z (\mathbf {g}) = Z \left(\mathbf {g} ^ {n + 1}\right) = a / b \neq 1,
$$

which is a contradiction.

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/bcbee43b-b9d5-4e91-bde1-159a58b97fa2/e22e8b33296d5ed8614f02dddbe63f7ff95835d557307216f48546d99fdaf367.jpg)

# 5.1 Checking "extended" permutations

In our protocol, we in fact need to check a permutation "across" the values of several polynomials. Let us define this setting formally. Suppose we now have multiple polynomials  $f_1, \ldots, f_k \in \mathbb{F}_{<d}[X]$  and a permutation  $\sigma : [kn] \to [kn]$ . For  $(g_1, \ldots, g_k) \in (\mathbb{F}_{<d}[X])^k$ , we say that  $(g_1, \ldots, g_k) = \sigma(f_1, \ldots, f_k)$  if the following holds.

Define the sequences  $(f_{(1)},\ldots ,f_{(kn)}),(g_{(1)},\ldots ,g_{(kn)})\in \mathbb{F}^{kn}$  by

$$
f _ {((j - 1) \cdot n + i)} := f _ {j} (\mathbf {g} ^ {i}), g _ {((j - 1) \cdot n + i)} := g _ {j} (\mathbf {g} ^ {i}),
$$

for each  $j \in [k]$ ,  $i \in [n]$ . Then we have  $g_{(\ell)} = f_{(\sigma(\ell))}$  for each  $\ell \in [kn]$ .

Preprocessed polynomials: The polynomials  $\mathsf{S}_{\mathsf{ID1}},\ldots ,\mathsf{S}_{\mathsf{ID}k}\in \mathbb{F}_{<  n}[X]$  defined by  $\mathsf{S}_{\mathsf{ID}j}(\mathbf{g}^i) = (j - 1)\cdot n + i$  for each  $i\in [n]$ .

In fact, only  $\mathsf{S}_{\mathsf{ID}} = \mathsf{S}_{\mathsf{ID1}}$  is actually included in the set of preprocessed polynomials, as  $\mathsf{S}_{\mathsf{ID}j}(x)$  can be computed as  $\mathsf{S}_{\mathsf{ID}j}(x) = \mathsf{S}_{\mathsf{ID}}(x) + (j - 1)\cdot n.$

For each  $j\in [k]$ $\mathsf{S}_{\sigma j}\in \mathbb{F}_{<  n}[X]$  , defined by  $\mathsf{S}_{\sigma j}(\mathbf{g}^i) = \sigma ((j - 1)\cdot n + i)$  for each  $i\in [n]$

Inputs:  $f_{1}, \ldots, f_{k}, g_{1}, \ldots, g_{k} \in \mathbb{F}_{<n}[X]$

# Protocol:

1.  $\mathrm{V}_{\mathrm{poly}}$  chooses random  $\beta, \gamma \in \mathbb{F}$  and sends them to  $\mathrm{P}_{\mathrm{poly}}$ .  
2. Let  $f_j' \coloneqq f_j + \beta \cdot \mathsf{S}_{\mathbb{ID}j} + \gamma$ , and  $g_j' \coloneqq g_j + \beta \cdot \mathsf{S}_{\sigma j} + \gamma$ . That is, for  $j \in [k]$ ,  $i \in [n]$

$$
f _ {j} ^ {\prime} (\mathbf {g} ^ {i}) = f _ {j} (\mathbf {g} ^ {i}) + \beta ((j - 1) \cdot n + i) + \gamma , g _ {j} ^ {\prime} (\mathbf {g} ^ {i}) = g _ {j} (\mathbf {g} ^ {i}) + \beta \cdot \sigma ((j - 1) \cdot n + i) + \gamma
$$

3. Define  $f', g' \in \mathbb{F}_{<kn}[X]$  by

$$
f ^ {\prime} (X) := \prod_ {j \in [ k ]} f _ {j} ^ {\prime} (X), g ^ {\prime} (X) := \prod_ {j \in [ k ]} g _ {j} ^ {\prime} (X).
$$

4.  $\mathrm{P}_{\mathrm{poly}}$  computes  $Z \in \mathbb{F}_{<n}[X]$ , such that  $Z(\mathbf{g}) = 1$ ; and for  $i \in \{2, \ldots, n\}$

$$
Z (\mathbf {g} ^ {i}) = \prod_ {1 \leq j <   i} f ^ {\prime} (\mathbf {g} ^ {j}) / g ^ {\prime} (\mathbf {g} ^ {j}).
$$

(The case of one of the products being undefined is handled as in the previous protocol.)

5.  $\mathrm{P}_{\mathrm{poly}}$  sends  $Z$  to  $\mathcal{I}$ .  
6.  $\mathrm{V}_{\mathrm{poly}}$  checks if for all  $a \in H$

(a)  $L_{1}(a)(Z(a) - 1) = 0.$  
(b)  $Z(a)f^{\prime}(a) = g^{\prime}(a)Z(a\cdot \mathbf{g})$

and outputs acc iff all checks hold.

Lemma 5.3. Fix any  $f_1, \ldots, f_k, g_1, \ldots, g_k \in \mathbb{F}_{<d}[X]$  and permutation  $\sigma$  on  $[kn]$  as inputs to the above protocol  $\mathcal{P}_k$ . Suppose that  $(g_1, \ldots, g_k) \neq \sigma(f_1, \ldots, f_k)$ . Then, for any strategy of  $\mathrm{P}_{\mathrm{poly}}$ , the probability of  $\mathrm{V}_{\mathrm{poly}}$  outputting  $\mathrm{acc}$  is  $\mathrm{negl}(\lambda)$ .

Proof.  $(g_{1},\ldots ,g_{k})\neq \sigma (f_{1},\ldots ,f_{k})$  implies that with high probability over  $\beta ,\gamma \in \mathbb{F}$  the product  $F$  of the values  $\left\{f_j^{\prime}(\mathbf{g}^i)\right\}_{j\in [k],i\in [n]}$  is different from the product  $G$  of the values  $\left\{g_j^\prime (\mathbf{g}^i)\right\}_{j\in [k],i\in [n]}$ . Note now that

$$
F = \prod_ {i \in [ n ]} f ^ {\prime} (\mathbf {g} ^ {i}), G = \prod_ {i \in [ n ]} g ^ {\prime} (\mathbf {g} ^ {i}),
$$

and that the next steps of the protocol are identical to those in the previous protocol, and as analyzed there - exactly check if these products are equal.

# 5.2 Checking "extended copy constraints" using a permutation

We finally come to the actual primitive that will be used in our main protocol. Let  $\mathcal{T} = \{T_1,\ldots ,T_s\}$  be a partition of  $[kn]$  into disjoint blocks. Fix  $f_{1},\ldots ,f_{k}\in \mathbb{F}_{<  n}[X]$  We say that  $f_{1},\ldots ,f_{k}$  copy-satisfy  $\mathcal{T}$  if, when defining  $(f_{(1)},\dots ,f_{(kn)})\in \mathbb{F}^{kn}$  as above, we have  $f_{(\ell)} = f_{(\ell ')}$  whenever  $\ell ,\ell '$  belong to the same block of  $\mathcal{T}$

We claim that the above protocol for extended permutations can be directly used for checking whether  $f_1, \ldots, f_k$  satisfy  $\mathcal{T}$ : Define a permutation  $\sigma(\mathcal{T})$  on  $[kn]$  such that for each block  $T_i$  of  $\mathcal{T}$ ,  $\sigma(\mathcal{T})$  contains a cycle going over all elements of  $T_i$ . Then,  $(f_1, \ldots, f_k)$  copy-satisfy  $\mathcal{T}$  if and only if  $(f_1, \ldots, f_k) = \sigma(f_1, \ldots, f_k)$ .

# 6 Constraint systems

Fix positive integers  $m$  and  $n$ . We present a type of constraint system that captures fan-in two arithmetic circuits of unlimited fan-out with  $n$  gates and  $m$  wires, but is more general.

The constraint system  $\mathcal{C} = (\mathcal{V},\mathcal{Q})$  is defined as follows.

-  $\mathcal{V}$  is of the form  $\mathcal{V} = (\mathbf{a},\mathbf{b},\mathbf{c})$ , where  $\mathbf{a},\mathbf{b},\mathbf{c} \in [m]^n$ . We think of  $\mathbf{a},\mathbf{b},\mathbf{c}$  as the left, right and output sequence of  $\mathcal{C}$  respectively.  
-  $\mathcal{Q} = (\mathbf{q_L},\mathbf{q_R},\mathbf{q_O},\mathbf{q_M},\mathbf{q_C})\in (\mathbb{F}^n)^5$  where we think of  $\mathbf{q_L},\mathbf{q_R},\mathbf{q_O},\mathbf{q_M},\mathbf{q_C}\in \mathbb{F}^n$  as "selector vectors".

We say  $\mathbf{x} \in \mathbb{F}^m$  satisfies  $\mathcal{C}$  if for each  $i \in [n]$ ,

$$
\left(\mathbf {q} _ {\mathbf {L}}\right) _ {i} \cdot \mathbf {x} _ {\mathbf {a} _ {i}} + \left(\mathbf {q} _ {\mathbf {R}}\right) _ {i} \cdot \mathbf {x} _ {\mathbf {b} _ {i}} + \left(\mathbf {q} _ {\mathbf {O}}\right) _ {i} \cdot \mathbf {x} _ {\mathbf {c} _ {i}} + \left(\mathbf {q} _ {\mathbf {M}}\right) _ {i} \cdot \left(\mathbf {x} _ {\mathbf {a} _ {i}} \mathbf {x} _ {\mathbf {b} _ {i}}\right) + \left(\mathbf {q} _ {\mathbf {C}}\right) _ {i} = 0.
$$

To define a relation based on  $\mathcal{C}$ , we extend it to include a positive integer  $\ell \leq m$ , and subset  $\mathcal{I} \subset [m]$  of "public inputs". Assume without loss of generality that  $\mathcal{I} = \{1, \dots, \ell\}$ .

Now we can define the relation  $\mathcal{R}_{\mathcal{C}}$  as the set of pairs  $(\mathsf{x},\omega)$  with  $\mathsf{x}\in \mathbb{F}^{\ell},\omega \in \mathbb{F}^{m - \ell}$  such that  $\mathbf{x}\coloneqq (\mathbf{x},\omega)$  satisfies  $\mathcal{C}$ .

We proceed to show some useful instantiations of this type of constraints.

Arithmetic circuits: A fan-in 2 circuit of  $n$  gates, each being either an addition or multiplication gate, can be captured in such a constraint system as follows.

1.  $m$  is set to be the number of wires, and each wire is associated with an index  $i \in [m]$ .  
For each  $i\in [n]$  
2. Set  $\mathbf{a}_j, \mathbf{b}_j, \mathbf{c}_j$  to be the index of left/right/output wire of the  $i$ 'th gate respectively.  
3. Set  $(\mathbf{q_L})_i = 0, (\mathbf{q_R})_i = 0, (\mathbf{q_M})_i = 1, (\mathbf{q_O})_i = -1$  when the  $i$ 'th gate is a multiplication gate.  
4. Set  $(\mathbf{q_L})_i = 1, (\mathbf{q_R})_i = 1, (\mathbf{q_M})_i = 0, (\mathbf{q_O})_i = -1$  when the  $i$ 'th gate is an addition gate. (Note that we can get "linear combination gates" by using other non-zero values for  $(\mathbf{q_L})_i, (\mathbf{q_R})_i$ .)  
5. Always set  $(\mathbf{q}_{\mathbf{C}})_i = 0$

Booleanity constraints: A common occurrence in proof systems is the need to enforce  $\mathbf{x}_j\in \{0,1\}$  for some  $j\in [m]$ . This is equivalent in our system to setting, for some  $i\in [n]$ ,

$$
\mathbf {a} _ {i} = \mathbf {b} _ {i} = j, (\mathbf {q} _ {\mathbf {L}}) _ {i} = - 1, (\mathbf {q} _ {\mathbf {M}}) _ {i} = 1, (\mathbf {q} _ {\mathbf {R}}) _ {i} = (\mathbf {q} _ {\mathbf {O}}) _ {i} = (\mathbf {q} _ {\mathbf {C}}) _ {i} = 0.
$$

Enforcing constants: It is quite convenient and direct to set constant values: Fix any  $j \in [m], a \in \mathbb{F}$ . To enforce the constraint  $\mathbf{x}_j = a$  we set for some  $i \in [n]$

$$
\mathbf {a} _ {i} = j, (\mathbf {q} _ {\mathbf {L}}) _ {i} = 1, (\mathbf {q} _ {\mathbf {M}}) _ {i} = (\mathbf {q} _ {\mathbf {R}}) _ {i} = (\mathbf {q} _ {\mathbf {O}}) _ {i} = 0, (\mathbf {q} _ {\mathbf {C}}) _ {i} = - a.
$$

# 7 Main protocol

Let  $\mathcal{C} = (\mathcal{V},\mathcal{Q})$  be a constraint system of the form described in Section 6. We present our main protocol for the relation  $\mathcal{R}_{\mathcal{C}}$ . It will be convenient to first define the following notion of the partition of  $\mathcal{C}$ , denoted  $\mathcal{T}_{\mathcal{C}}$ , as follows.

Suppose  $\mathcal{V} = (\mathbf{a},\mathbf{b},\mathbf{c})$ ; think of  $\mathcal{V}$  as a vector  $V$  in  $[m]^{3n}$ . For  $i\in [m]$ , let  $T_{i}\subset [3n]$  be the set of indices  $j\in [3n]$  such that  $V_{j} = i$ . Now define

$$
\mathcal {T} _ {\mathcal {C}} := \left\{T _ {i} \right\} _ {i \in [ m ]}.
$$

We make a final definition before presenting the protocol. We say  $\mathcal{C}$  is prepared for  $\ell$  public inputs if for  $i\in [\ell ]$

$$
\mathbf {a} _ {i} = i, (\mathbf {q} _ {\mathbf {L}}) _ {i} = 1, (\mathbf {q} _ {\mathbf {M}}) _ {i} = (\mathbf {q} _ {\mathbf {R}}) _ {i} = (\mathbf {q} _ {\mathbf {O}}) _ {i} = 0, (\mathbf {q} _ {\mathbf {C}}) _ {i} = 0.
$$

Recall that  $H = \{\mathbf{g},\dots ,\mathbf{g}^n\}$ . We present an  $H$ -ranged polynomial protocol for  $\mathcal{R}_{\mathcal{C}}$ .

Preprocessing: Let  $\sigma = \sigma(\mathcal{T}_{\mathcal{C}})$ .

The polynomials  $\mathsf{S}_{\mathsf{ID1}}, \mathsf{S}_{\mathsf{ID2}}, \mathsf{S}_{\mathsf{ID3}}, \mathsf{S}_{\sigma 1}, \mathsf{S}_{\sigma 2}, \mathsf{S}_{\sigma 3} \in \mathbb{F}_{<n}[X]$  as defined in the protocol of subsection 5.1.

Overloading notation, the polynomials  $\mathbf{q_L},\mathbf{q_R},\mathbf{q_O},\mathbf{q_M},\mathbf{q_C}\in \mathbb{F}_{<  n}[X]$  defined for each  $i\in [n]$  by

$$
\mathbf {q} _ {\mathbf {L}} (\mathbf {g} ^ {i}) := (\mathbf {q} _ {\mathbf {L}}) _ {i}, \mathbf {q} _ {\mathbf {R}} (\mathbf {g} ^ {i}) := (\mathbf {q} _ {\mathbf {R}}) _ {i}, \mathbf {q} _ {\mathbf {O}} (\mathbf {g} ^ {i}) := (\mathbf {q} _ {\mathbf {O}}) _ {i}, \mathbf {q} _ {\mathbf {M}} (\mathbf {g} ^ {i}) := (\mathbf {q} _ {\mathbf {M}}) _ {i}, \mathbf {q} _ {\mathbf {C}} (\mathbf {g} ^ {i}) := (\mathbf {q} _ {\mathbf {C}}) _ {i}
$$

# Protocol:

1. Let  $\mathbf{x} \in \mathbb{F}^m$  be  $\mathrm{P}_{\mathrm{poly}}$ 's assignment consistent with the public input  $\mathbf{x}$ .  $\mathrm{P}_{\mathrm{poly}}$  computes the three polynomials  $f_L, f_R, f_O \in \mathbb{F}_{<n}[X]$ , where for  $i \in [n]$

$$
f _ {L} (\mathbf {g} ^ {i}) = \mathbf {x} _ {\mathbf {a} _ {i}}, f _ {R} (\mathbf {g} ^ {i}) = \mathbf {x} _ {\mathbf {b} _ {i}}, f _ {O} (\mathbf {g} ^ {i}) = \mathbf {x} _ {\mathbf {c} _ {i}}.
$$

$\mathrm{P}_{\mathrm{poly}}$  sends  $f_{L}, f_{R}, f_{O}$  to  $\mathcal{I}$ .

2.  $\mathrm{P}_{\mathrm{poly}}$  and  $\mathrm{V}_{\mathrm{poly}}$  run the extended permutation check protocol using the permutation  $\sigma$  between  $(f_{L}, f_{R}, f_{O})$  and itself. As explained in Section 5.2, this exactly checks whether  $(f_{L}, f_{R}, f_{O})$  copy-satisfies  $\mathcal{T}_{\mathcal{C}}$ .

3.  $\mathrm{V}_{\mathrm{poly}}$  computes the "Public input polynomial"

$$
\mathsf {P I} (X) := \sum_ {i \in [ \ell ]} - \mathsf {x} _ {i} \cdot L _ {i} (X)
$$

4.  $\mathrm{V}_{\text{poly}}$  now checks the identity

$$
\mathbf {q} _ {\mathbf {L}} \cdot f _ {L} + \mathbf {q} _ {\mathbf {R}} \cdot f _ {R} + \mathbf {q} _ {\mathbf {O}} \cdot f _ {O} + \mathbf {q} _ {\mathbf {M}} \cdot f _ {L} \cdot f _ {R} + (\mathbf {q} _ {\mathbf {C}} + \mathbf {P I}) = 0,
$$

on  $H$

Theorem 7.1. The above protocol is an  $H$ -ranged polynomial protocol for the relation  $\mathcal{R}_{\mathcal{C}}$ .

Proof. Our main task is to describe and prove correctness of an extractor  $E$ .  $E$  simply uses the values of  $f_{L},f_{R},f_{O}$  to construct an assignment in the natural way - e.g. if  $\mathbf{a}_i = j$  for some  $i\in [n]$ , let  $\mathbf{x}_j = f_L(\mathbf{g}^i)$ . Finally,  $E$  defines and outputs  $\omega \coloneqq (\mathbf{x}_{\ell +1},\ldots ,\mathbf{x}_m)$ . Now, let us look at the event  $C$  where  $(\mathsf{x},\omega)\notin \mathcal{R}$  but  $V_{poly}$  outputs acc. We split  $C$  into the two subevents, where  $(f_{L},f_{R},f_{O})$  doesn't copy-satisfy  $\sigma (\mathcal{C})$ , and where it does. The first subevent has probability  $\mathsf{negl}(\lambda)$  according to the correctness of Lemma 5.3 and its use for copy-satisfiability checks as explained in Section 5.2.

On the other hand, if  $(f_{L}, f_{R}, f_{O})$  copy-satisfies  $\sigma(\mathcal{C})$  and the identity checked by  $\mathrm{V}_{\mathrm{poly}}$  holds, it must be the case that  $(\mathbf{x}, \omega) \in \mathcal{R}_{\mathcal{C}}$ .

Now, using Lemma 4.5 and Lemma 4.7 we get

Corollary 7.2. Let  $\mathcal{C}$  be a constraint system of the form described in Section 6 with parameter  $n$ . There is a protocol for the relation  $\mathcal{R}_{\mathcal{C}}$  with Knowledge Soundness in the Algebraic Group Model such that

1. The prover  $\mathbf{P}$  requires  $11n + 1$ $\mathbb{G}_1$ -exponentiations.  
2. The total prover communication consists of 7  $\mathbb{G}_1$ -elements and 7  $\mathbb{F}$ -elements. $^{10}$

Proof. We bound the quantities  $\mathsf{e}(\mathcal{P}), t^*(\mathcal{P}), \mathsf{r}(\mathcal{P})$  from Section 4.2; where  $\mathcal{P}$  is the polynomial protocol derived from the protocol of Theorem 7.1 using Lemma 4.5. The result then follows from Lemma 4.7 and the discussion after. (For extra clarity, a full self-contained description of the final protocol is given in Section 8.)

We commit to polynomials  $f_{L}, f_{R}, f_{O}, Z \in \mathbb{F}_{<n}[X]$  and a polynomial  $T \in \mathbb{F}_{<3n}[X]$  resulting from division by  $Z_{H}$ . This requires  $7n \, \mathbb{G}_{1}$ -exponentiations. Then, we need to open at random  $x \in \mathbb{F}$ :  $f_{L}(x), f_{R}(x), f_{O}(x), \mathsf{S}_{\mathsf{ID}}(x), \mathsf{S}_{\sigma 1}(x), \mathsf{S}_{\sigma 2}(x)$

and at  $x\cdot \mathbf{g}$  ..  $Z(x\cdot \mathbf{g})$

Note that fixing these 7 values, together with the value  $Z_{H}(x)$  which the verifier can compute himself in  $\log (n)$  operations, our identity becomes a linear polynomial  $L$  which is a linear combination of  $\mathbf{q_L}, \mathbf{q_R}, \mathbf{q_O}, \mathbf{q_M}, \mathbf{q_C}, Z, S_{\sigma 3}, T$ . This implies  $r(\mathcal{P}) \leq 7$ .

It follows that

-  $\mathbf{e}(\mathcal{P}) = 11n + 1$  - as we add to the  $7n$  cost of commitments, the maximal degree among the polynomial evaluated at  $x$  which is  $3n$  plus the maximum degree among polynomials evaluated at  $x / \mathbf{g}$  which is  $n + 1$ .

-  $t^{*}(\mathcal{P}) = 2$  - as we have two distinct evaluation points.  
$\mathbf{r}(\mathcal{P})\leq 7$

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/bcbee43b-b9d5-4e91-bde1-159a58b97fa2/8a5bd86e57450c140ff7fbdbbcb94de91fa4ac7b6e3d98cef1a31d3133081233.jpg)

# 8 The final protocol, rolled out

For the reader's convenience we present the full final protocol. A few preliminary notes:

- Adding zero-knowledge was not explicitly discussed so far, but is implemented here. All that is needed is adding random multiples of  $Z_{H}$  to the prover polynomials, and requiring the verifier to send challenges in  $\mathbb{F} \setminus H$ . This does not ruin satisfiability, and creates a situation where all values are either<sup>11</sup> completely uniform or determined by verifier equations.  
- We explicitly define the multiplicative subgroup  $H$  as containing the  $n$ 'th roots of unity in  $\mathbb{F}$ , where  $\omega$  is a primitive  $n$ 'th root of unity and a generator of  $H$ . i.e:  $H = \{1, \omega, \dots, \omega^{n - 1}\}$ . We assume that the number of gates in a circuit is no more than  $n$ .  
- We include an optimisation suggested by Vitalik Buterin - representing the identity permutation via degree-1 polynomials, so that their evaluations can be directly computed by the verifier. This reduces the size of the proof by one field element, as well as reducing the number of Fast-Fourier-Transforms required by the prover. The representation is described in the next subsection.  
- We use  $\mathcal{H}$  to refer to an efficiently computable hash function,  $\mathcal{H}:\{0,1\}^{*}\to \mathbb{F}$ , that takes arbitrary length inputs and returns elements of  $\mathbb{F}$ . We use  $\mathcal{H}$  to obtain a noninteractive version of our protocol via the Fiat-Shamir transformation. Thus,  $\mathcal{H}$  should be modelled as a random oracle for a security proof of this non-interactive variant.

# 8.1 Polynomials that define a specific circuit

The following polynomials, along with integer  $n$ , uniquely define our circuit:

-  $\mathfrak{q}_{\mathsf{M}}(X), \mathfrak{q}_{\mathsf{L}}(X), \mathfrak{q}_{\mathsf{R}}(X), \mathfrak{q}_{\mathsf{O}}(X), \mathfrak{q}_{\mathsf{C}}(X)$ , the 'selector' polynomials that define the circuit's arithmetisation  
-  $\mathsf{S}_{\mathsf{ID1}}(X) = X, \mathsf{S}_{\mathsf{ID2}}(X) = k_1X, \mathsf{S}_{\mathsf{ID3}}(X) = k_2X$ : the identity permutation applied to  $\mathbf{a}, \mathbf{b}, \mathbf{c}$ .  $k_1, k_2 \in \mathbb{F}$  are chosen such that  $H, k1 \cdot H, k2 \cdot H$  are distinct cosets of  $H$  in  $\mathbb{F}^*$ , and thus consist of  $3n$  distinct elements. (For example, when  $\omega$  is a quadratic

residue in  $\mathbb{F}$ , take  $k_{1}$  to be any quadratic non-residue, and  $k_{2}$  to be a quadratic non-residue not contained in  $k_{1} \cdot H$ .)

- Let us denote  $H' \coloneqq H \cup (k_1 \cdot H) \cup (k_2 \cdot H)$ . Let  $\sigma : [3n] \to [3n]$  be a permutation. Now, identify  $[3n]$  with  $H'$  via  $i \to \omega^i$ ,  $n + i \to k_1 \cdot \omega^i$ ,  $2n + i \to k_2 \cdot \omega^i$ . Finally, define  $\sigma^*$  below to denote the mapping from  $[3n]$  to  $H'$  derived from applying  $\sigma$  and then this injective mapping into  $H'$ . We encode  $\sigma^*$  by the three permutation polynomials

$$
\mathsf {S} _ {\sigma 1} (X) := \sum_ {i = 1} ^ {n} \sigma^ {*} (i) \mathsf {L} _ {i} (X), \mathsf {S} _ {\sigma 2} (X) := \sum_ {i = 1} ^ {n} \sigma^ {*} (n + i) \mathsf {L} _ {i} (X), \mathsf {S} _ {\sigma 3} (X) := \sum_ {i = 1} ^ {n} \sigma^ {*} (2 n + i) \mathsf {L} _ {i} (X).
$$

# 8.2 The SNARK proof relation

Given  $\ell \leq n$  and fixed values for the above polynomials, we wish to prove statements of knowledge for the relation  $\mathcal{R} \subset \mathbb{F}^{\ell} \times \mathbb{F}^{3n - \ell}$  containing all pairs  $x = (w_{i})_{i \in [\ell]}, w = (w_{i})_{i = \ell + 1}^{3n}$  such that

1. For all  $i \in [n]$ :

$$
q _ {M i} w _ {i} w _ {n + i} + q _ {L i} w _ {i} + q _ {R i} w _ {n + i} + q _ {O i} w _ {2 n + i} + q _ {C i} = 0,
$$

(where we used above the shorthand  $q_{i} = q(\omega^{i})$ ).

2. For all  $i \in [3n]$ :

$$
w _ {i} = w _ {\sigma (i)}.
$$

# 8.3 The protocol

We describe the protocol below as a non-interactive protocol using the Fiat-Shamir heuristic. For this purpose we always denote by transcript the concatenation of the common preprocessed input, and public input, and the proof elements written by the prover up to a certain point in time. We use transcript for obtaining random challenges via Fiat-Shamir. One can alternatively, replace all points where we write below "compute challenges", by the verifier sending random field elements, to obtain the interactive protocol from which we derive the non-interactive one.

# Common preprocessed input:

$$
\begin{array}{l} n, (x \cdot [ 1 ] _ {1}, \dots , x ^ {n + 5} \cdot [ 1 ] _ {1}), (q _ {M i}, q _ {L i}, q _ {R i}, q _ {O i}, q _ {C i}) _ {i = 1} ^ {n}, \sigma^ {*}, \\ \mathsf {q} _ {\mathsf {M}} (X) = \sum_ {i = 1} ^ {n} q _ {M i} \mathsf {L} _ {i} (X), \\ \mathbf {q} _ {\mathsf {L}} (X) = \sum_ {i = 1} ^ {n} q _ {L i} \mathsf {L} _ {i} (X), \\ \mathbf {q} _ {\mathsf {R}} (X) = \sum_ {i = 1} ^ {n} q _ {R i} \mathsf {L} _ {i} (X), \\ \mathsf {q} _ {\mathsf {O}} (X) = \sum_ {i = 1} ^ {n} q _ {\mathsf {O} i} \mathsf {L} _ {i} (X), \\ \mathsf {q} _ {\mathsf {C}} (X) = \sum_ {i = 1} ^ {n} q _ {C i} \mathsf {L} _ {i} (X), \\ \mathrm {S} _ {\sigma 1} (X) = \sum_ {i = 1} ^ {n} \sigma^ {*} (i) \mathrm {L} _ {i} (X), \\ \mathrm {S} _ {\sigma 2} (X) = \sum_ {i = 1} ^ {n} \sigma^ {*} (n + i) \mathrm {L} _ {i} (X), \\ \mathrm {S} _ {\sigma 3} (X) = \sum_ {i = 1} ^ {n} \sigma^ {*} (2 n + i) \mathrm {L} _ {i} (X) \\ \end{array}
$$

Public input:  $\ell, (w_i)_{i \in [\ell]}$

Prover algorithm:

Prover input:  $(w_{i})_{i\in [3n]}$

# Round 1:

Generate random blinding scalars  $(b_{1},\ldots ,b_{9})\in \mathbb{F}$  Compute wire polynomials  $\mathsf{a}(X),\mathsf{b}(X),\mathsf{c}(X)$  ..

$$
\mathfrak {a} (X) = \left(b _ {1} X + b _ {2}\right) Z _ {\mathsf {H}} (X) + \sum_ {i = 1} ^ {n} w _ {i} L _ {i} (X)
$$

$$
\mathsf {b} (X) = \left(b _ {3} X + b _ {4}\right) \mathsf {Z} _ {\mathsf {H}} (X) + \sum_ {i = 1} ^ {n} w _ {n + i} \mathsf {L} _ {i} (X)
$$

$$
\mathsf {c} (X) = \left(b _ {5} X + b _ {6}\right) \mathsf {Z} _ {\mathsf {H}} (X) + \sum_ {i = 1} ^ {n} w _ {2 n + i} \mathsf {L} _ {i} (X)
$$

Compute  $[a]_1 := [\mathsf{a}(x)]_1, [b]_1 := [\mathsf{b}(x)]_1, [c]_1 := [\mathsf{c}(x)]_1$

First output of  $\mathbf{P}$  is  $([a]_1, [b]_1, [c]_1)$ .

# Round 2:

Compute permutation challenges  $(\beta, \gamma) \in \mathbb{F}$ :

$$
\beta = \mathcal {H} (\text {t r a n s c r i p t}, 0), \gamma = \mathcal {H} (\text {t r a n s c r i p t}, 1)
$$

Compute permutation polynomial  $\mathbf{z}(X)$ :

$$
\begin{array}{l} z (X) = \left(b _ {7} X ^ {2} + b _ {8} X + b _ {9}\right) Z _ {\mathrm {H}} (X) \\ + \mathsf {L} _ {1} (X) + \sum_ {i = 1} ^ {n - 1} \left(\mathsf {L} _ {i + 1} (X) \prod_ {j = 1} ^ {i} \frac {(w _ {j} + \beta \omega^ {j} + \gamma) (w _ {n + j} + \beta k _ {1} \omega^ {j} + \gamma) (w _ {2 n + j} + \beta k _ {2} \omega^ {j} + \gamma)}{(w _ {j} + \sigma^ {*} (j) \beta + \gamma) (w _ {n + j} + \sigma^ {*} (n + j) \beta + \gamma) (w _ {2 n + j} + \sigma^ {*} (2 n + j) \beta + \gamma)}\right) \\ \end{array}
$$

Compute  $[z]_1 \coloneqq [z(x)]_1$

Second output of  $\mathbf{P}$  is  $([z]_1)$

# Round 3:

Compute quotient challenge  $\alpha \in \mathbb{F}$  ..

$$
\alpha = \mathcal {H} (\text {t r a n s c r i p t})
$$

Compute quotient polynomial  $\mathfrak{t}(X)$ :

$$
\begin{array}{l} \mathfrak {t} (X) = \\ (a (X) b (X) q _ {M} (X) + a (X) q _ {L} (X) + b (X) q _ {R} (X) + c (X) q _ {O} (X) + P l (X) + q _ {C} (X)) \frac {1}{Z _ {H} (X)} \\ + \left(\left(a (X) + \beta X + \gamma\right) \left(b (X) + \beta k _ {1} X + \gamma\right) \left(c (X) + \beta k _ {2} X + \gamma\right) z (X)\right) \frac {\alpha}{Z _ {H} (X)} \\ - \left(\left(a (X) + \beta S _ {\sigma 1} (X) + \gamma\right) (b (X) + \beta S _ {\sigma 2} (X) + \gamma) (c (X) + \beta S _ {\sigma 3} (X) + \gamma) z (X \omega)\right) \frac {\alpha}{Z _ {H} (X)} \\ + (z (X) - 1) \mathsf {L} _ {1} (X) \frac {\alpha^ {2}}{\mathsf {Z} _ {\mathsf {H}} (X)} \\ \end{array}
$$

Split  $\mathfrak{t}(X)$  into degree  $< n$  polynomials  $\mathfrak{t}_{\mathfrak{lo}}'(X), \mathfrak{t}_{\mathfrak{mid}}'(X)$  and  $\mathfrak{t}_{\mathfrak{hi}}'(X)$  of degree at most  $n + 5$ , such that

$$
\mathfrak {t} (X) = \mathfrak {t} _ {\mathrm {l o}} ^ {\prime} (X) + X ^ {n} \mathfrak {t} _ {\mathrm {m i d}} ^ {\prime} (X) + X ^ {2 n} \mathfrak {t} _ {\mathrm {h i}} ^ {\prime} (X)
$$

Now choose random scalars  $b_{10}, b_{11} \in \mathbb{F}$  and define

$$
\mathsf {t} _ {\mathsf {l o}} (X) := \mathsf {t} _ {\mathsf {l o}} ^ {\prime} (X) + b _ {1 0} X ^ {n}, \mathsf {t} _ {\mathsf {m i d}} (X) := \mathsf {t} _ {\mathsf {m i d}} ^ {\prime} (X) - b _ {1 0} + b _ {1 1} X ^ {n}, \mathsf {t} _ {\mathsf {h i}} (X) := \mathsf {t} _ {\mathsf {h i}} ^ {\prime} (X) - b _ {1 1}
$$

Note that we have  $\mathfrak{t}(X) = \mathfrak{t}_{\mathsf{lo}}(X) + X^n\mathfrak{t}_{\mathsf{mid}}(X) + X^{2n}\mathfrak{t}_{\mathsf{hi}}(X)$ .

Compute  $[t_{lo}]_1\coloneqq [\mathfrak{t}_{lo}(x)]_1,[t_{mid}]_1\coloneqq [\mathfrak{t}_{mid}(x)]_1,[t_{hi}]_1\coloneqq [\mathfrak{t}_{hi}(x)]_1$

Third output of  $\mathbf{P}$  is  $([t_{lo}]_1, [t_{mid}]_1, [t_{hi}]_1)$

# Round 4:

Compute evaluation challenge  $\mathfrak{z} \in \mathbb{F}$ :

$$
\mathfrak {z} = \mathcal {H} (\text {t r a n s c r i p t})
$$

Compute opening evaluations:

$$
\begin{array}{l} \bar {a} = \mathsf {a} (\mathfrak {z}), \bar {b} = \mathsf {b} (\mathfrak {z}), \bar {c} = \mathsf {c} (\mathfrak {z}), \bar {\mathbf {s}} _ {\sigma 1} = \mathsf {S} _ {\sigma 1} (\mathfrak {z}), \bar {\mathbf {s}} _ {\sigma 2} = \mathsf {S} _ {\sigma 2} (\mathfrak {z}), \\ \bar {z} _ {\omega} = z (z \omega) \\ \end{array}
$$

Fourth output of  $\mathbf{P}$  is  $(\bar{a},\bar{b},\bar{c},\bar{\mathbf{s}}_{\sigma 1},\bar{\mathbf{s}}_{\sigma 2},\bar{z}_{\omega})$

# Round 5:

Compute opening challenge  $v \in \mathbb{F}$ :

$$
v = \mathcal {H} (\text {t r a n s c r i p t})
$$

Compute linearisation polynomial  $\mathfrak{r}(X)$ :

$$
\begin{array}{l} \mathbf {r} (X) = \\ \left[ \bar {a} \bar {b} \cdot q _ {\mathsf {M}} (X) + \bar {a} \cdot q _ {\mathsf {L}} (X) + \bar {b} \cdot q _ {\mathsf {R}} (X) + \bar {c} \cdot q _ {\mathsf {O}} (X) + \mathsf {P I} (\mathfrak {z}) + q _ {\mathsf {C}} (X) \right] \\ + \alpha [ (\bar {a} + \beta_ {\mathfrak {z}} + \gamma) (\bar {b} + \beta k _ {1 \mathfrak {z}} + \gamma) (\bar {c} + \beta k _ {2 \mathfrak {z}} + \gamma) \cdot z (X) \\ - (\bar {a} + \beta \bar {\mathbf {s}} _ {\sigma 1} + \gamma) (\bar {b} + \beta \bar {\mathbf {s}} _ {\sigma 2} + \gamma) (\bar {c} + \beta \cdot \mathsf {S} _ {\sigma 3} (X) + \gamma) \bar {z} _ {\omega} ] \\ + \alpha^ {2} \left[ (\mathsf {z} (X) - 1) \mathsf {L} _ {1} (\mathfrak {z}) \right] \\ - Z _ {H} (\mathfrak {z}) \cdot \left(t _ {l o} (X) + \mathfrak {z} ^ {n} t _ {m i d} (X) + \mathfrak {z} ^ {2 n} t _ {h i} (X)\right) \\ \end{array}
$$

Compute opening proof polynomial  $\mathsf{W}_{\mathfrak{z}}(X)$ :

$$
\mathsf {W} _ {\mathfrak {z}} (X) = \frac {1}{X - \mathfrak {z}} \left( \begin{array}{l} \mathsf {r} (X) \\ + v (\mathsf {a} (X) - \bar {a}) \\ + v ^ {2} (\mathsf {b} (X) - \bar {b}) \\ + v ^ {3} (\mathsf {c} (X) - \bar {c}) \\ + v ^ {4} (\mathsf {S} _ {\sigma 1} (X) - \bar {\mathsf {s}} _ {\sigma 1}) \\ + v ^ {5} (\mathsf {S} _ {\sigma 2} (X) - \bar {\mathsf {s}} _ {\sigma 2}) \end{array} \right)
$$

Compute opening proof polynomial  $W_{\mathfrak{z}\omega}(X)$ :

$$
\mathrm {W} _ {\mathfrak {z} \omega} (X) = \frac {\left(\mathrm {z} (X) - \bar {z} _ {\omega}\right)}{X - \mathfrak {z} \omega}
$$

Compute  $[W_{\mathfrak{z}}]_1\coloneqq [\mathsf{W}_{\mathfrak{z}}(x)]_1,[W_{\mathfrak{z}\omega}]_1\coloneqq [\mathsf{W}_{\mathfrak{z}\omega}(x)]_1$

The fifth output of  $\mathbf{P}$  is  $([W_{\mathfrak{z}}]_1, [W_{\mathfrak{z}\omega}]_1)$

Return

$$
\pi_ {\mathsf {S N A R K}} = \left( \begin{array}{c} {[ a ] _ {1}, [ b ] _ {1}, [ c ] _ {1}, [ z ] _ {1}, [ t _ {l o} ] _ {1}, [ t _ {m i d} ] _ {1}, [ t _ {h i} ] _ {1}, [ W _ {\mathfrak {z}} ] _ {1}, [ W _ {\mathfrak {z} \omega} ] _ {1},} \\ {\bar {a}, \bar {b}, \bar {c}, \bar {\mathbf {s}} _ {\sigma 1}, \bar {\mathbf {s}} _ {\sigma 2}, \bar {z} _ {\omega}} \end{array} \right)
$$

Compute multipoint evaluation challenge  $u\in \mathbb{F}$  ..

$$
u = \mathcal {H} (\text {t r a n s c r i p t})
$$

We now describe the verifier algorithm in a way that minimizes the number of  $\mathbb{G}_1$  scalar multiplications.

# Verifier algorithm

# Verifier preprocessed input:

$$
[ q _ {\mathrm {M}} ] _ {1} := q _ {\mathrm {M}} (x) \cdot [ 1 ] _ {1}, [ q _ {\mathrm {L}} ] _ {1} := q _ {\mathrm {L}} (x) \cdot [ 1 ] _ {1}, [ q _ {\mathrm {R}} ] _ {1} := q _ {\mathrm {R}} (x) \cdot [ 1 ] _ {1}, [ q _ {\mathrm {O}} ] _ {1} := q _ {\mathrm {O}} (x) \cdot [ 1 ] _ {1},
$$

$$
[ q _ {C} ] _ {1} := \mathfrak {q} _ {C} (x) \cdot [ 1 ] _ {1}, [ s _ {\sigma 1} ] _ {1} := \mathsf {S} _ {\sigma 1} (x) \cdot [ 1 ] _ {1}, [ s _ {\sigma 2} ] _ {1} := \mathsf {S} _ {\sigma 2} (x) \cdot [ 1 ] _ {1},
$$

$$
[ s _ {\sigma 3} ] _ {1} := \mathrm {S} _ {\sigma 3} (x) \cdot [ 1 ] _ {1}, x \cdot [ 1 ] _ {2}
$$

$$
\mathbf {V} ((w _ {i}) _ {i \in [ \ell ]}, \pi_ {\text {S N A R K}}):
$$

1. Validate  $([a]_1, [b]_1, [c]_1, [z]_1, [t_{lo}]_1, [t_{mid}]_1, [t_{hi}]_1, [W_{\mathfrak{z}}]_1, [W_{\mathfrak{z}\omega}]_1) \in \mathbb{G}_1^9.$  
2. Validate  $(\bar{a},\bar{b},\bar{c},\bar{\mathbf{s}}_{\sigma 1},\bar{\mathbf{s}}_{\sigma 2},\bar{z}_{\omega})\in \mathbb{F}^{6}$  
3. Validate  $(w_{i})_{i\in [\ell ]}\in \mathbb{F}^{\ell}$  
4. Compute challenges  $\beta, \gamma, \alpha, \mathfrak{z}, v, u \in \mathbb{F}$  as in prover description, from the common inputs, public input, and elements of  $\pi_{\text{SNARK}}$ .  
5. Compute zero polynomial evaluation  $Z_{\mathsf{H}}(\mathfrak{z}) = \mathfrak{z}^n -1$  
6. Compute Lagrange polynomial evaluation  $\mathsf{L}_1(\mathfrak{z}) = \frac{\omega(\mathfrak{z}^n - 1)}{n(\mathfrak{z} - \omega)}$ .  
7. Compute public input polynomial evaluation  $\mathsf{PI}(\mathfrak{z}) = \sum_{i\in [\ell ]}w_i\mathsf{L}_i(\mathfrak{z})$  
8. To save a verifier scalar multiplication, we split  $r$  into its constant and non-constant terms. Compute  $r$ 's constant term:

$$
r _ {0} := \mathsf {P I} (\mathfrak {z}) - \mathsf {L} _ {1} (\mathfrak {z}) \alpha^ {2} - \alpha (\bar {a} + \beta \overline {{\mathbf {s}}} _ {\sigma 1} + \gamma) (\bar {b} + \beta \overline {{\mathbf {s}}} _ {\sigma 2} + \gamma) (\bar {c} + \gamma) \bar {z} _ {\omega},
$$

and let  $r'(X) \coloneqq r(X) - r_0$ .

9. Compute first part of batched polynomial commitment  $[D]_1 \coloneqq [r']_1 + u \cdot [z]_1$ :

$$
\bar {a} \bar {b} \cdot \left[ q _ {\mathsf {M}} \right] _ {1} + \bar {a} \cdot \left[ q _ {\mathsf {L}} \right] _ {1} + \bar {b} \cdot \left[ q _ {\mathsf {R}} \right] _ {1} + \bar {c} \cdot \left[ q _ {\mathsf {O}} \right] _ {1} + \left[ q _ {\mathsf {C}} \right] _ {1}
$$

$$
\begin{array}{l} [ D ] \therefore + ((\bar {a} + \beta_ {\mathfrak {z}} + \gamma) (\bar {b} + \beta k _ {1 \mathfrak {z}} + \gamma) (\bar {c} + \beta k _ {2 \mathfrak {z}} + \gamma) \alpha + L _ {1} (\mathfrak {z}) \alpha^ {2} + u) \cdot [ z ] _ {1} \\ [ D ] _ {1} \cdot = - (\bar {a} + \beta \bar {\mathbf {s}} _ {\sigma 1} + \gamma) (\bar {b} + \beta \bar {\mathbf {s}} _ {\sigma 2} + \gamma) \alpha \beta \bar {z} _ {\omega} \cdot [ s _ {\sigma 3} ] _ {1} \\ - Z _ {H} (\mathfrak {z}) \left([ t _ {l o} ] _ {1} + \mathfrak {z} ^ {n} \cdot [ t _ {m i d} ] _ {1} + \mathfrak {z} ^ {2 n} \cdot [ t _ {h i} ] _ {1}\right) \\ \end{array}
$$

10. Compute full batched polynomial commitment  $[F]_1$ :

$$
[ F ] _ {1} := [ D ] _ {1} + v \cdot [ a ] _ {1} + v ^ {2} \cdot [ b ] _ {1} + v ^ {3} \cdot [ c ] _ {1} + v ^ {4} \cdot [ s _ {\sigma 1} ] _ {1} + v ^ {5} \cdot [ s _ {\sigma 2} ] _ {1}
$$

11. Compute group-encoded batch evaluation  $[E]_1$ :

$$
[ E ] _ {1} := \left( \begin{array}{c} - r _ {0} + v \bar {a} + v ^ {2} \bar {b} + v ^ {3} \bar {c} \\ + v ^ {4} \bar {\mathsf {s}} _ {\sigma 1} + v ^ {5} \bar {\mathsf {s}} _ {\sigma 2} + u \bar {z} _ {\omega} \end{array} \right) \cdot [ 1 ] _ {1}
$$

12. Batch validate all evaluations:

$$
e \left(\left[ W _ {\mathfrak {z}} \right] _ {1} + u \cdot \left[ W _ {\mathfrak {z}} \omega \right] _ {1}, [ x ] _ {2}\right) \stackrel {?} {=} e \left(\mathfrak {z} \cdot \left[ W _ {\mathfrak {z}} \right] _ {1} + u \mathfrak {z} \omega \cdot \left[ W _ {\mathfrak {z}} \omega \right] _ {1} + [ F ] _ {1} - [ E ] _ {1}, [ 1 ] _ {2}\right)
$$

# Acknowledgements

We thank Mary Maller for telling us about the field element reduction method discussed in the end of Section 4. We thank Vitalik Buterin for suggesting that we define the identity permutation using degree-1 polynomials, which reduces proof construction time, as well as reducing the proof size by 1 field element, and reduces the verification costs by 1 scalar multiplication. We thank Swastik Kopparty for pointing out an error in the permutation argument in a previous version of the paper, whose correction led to improved performance. We thank Justin Drake and Konstantin Panarin for discussions leading to corrections and simplifications of the permutation argument. We thank Sean Bowe for noticing we weren't hashing the public inputs in our original Fiat-Shamir description which can lead to attacks. We thank Sean Bowe, Jay Butera, Luke Edwards, Cody Gunton, Adrian Hamelink, Marek Sefranek, Amir Taaki, Patrick Towa, Alexander Vlasov, Yongge Wang, Kevaundray Wedderburn, David Wong and Ye Zhang for comments and corrections. We thank the anonymous reviewers of SBC 2020 for their comments. We thank Marek Sefranek for a correction in Section 8 on how to correctly implement zero-knowledge for t in Round 3. We thank Tohru Kohrita for a simplified proof of Claim A.1.

# References

$\left[\mathrm{BCC}^{+}16\right]$  J. Bootle, A. Cerulli, P. Chaidos, J. Groth, and C. Petit. Efficient zero-knowledge arguments for arithmetic circuits in the discrete log setting. pages 327-357, 2016.  
$\left[\mathrm{BCR}^{+}19\right]$  E. Ben-Sasson, A. Chiesa, M. Riabzev, N. Spooner, M. Virza, and N. P. Ward. Aurora: Transparent succinct arguments for R1CS. In Advances in Cryptology - EUROCRYPT 2019 - 38th Annual International Conference on the Theory and Applications of Cryptographic Techniques, Darmstadt, Germany, May 19-23, 2019, Proceedings, Part I, pages 103-128, 2019.  
[BDFG20] D. Boneh, J. Drake, B. Fisch, and A. Gabizon. Halo infinite: Recursive zk-snarks from any additive polynomial commitment scheme. IACR Cryptol. ePrint Arch., page 1536, 2020.  
[BG12] S. Bayer and J. Groth. Efficient zero-knowledge argument for correctness of a shuffle. In Advances in Cryptology - EUROCRYPT 2012 - 31st Annual International Conference on the Theory and Applications of Cryptographic Techniques, Cambridge, UK, April 15-19, 2012. Proceedings, pages 263-280, 2012.  
[BGM17] S. Bowe, A. Gabizon, and I. Miers. Scalable multi-party computation for zk-snark parameters in the random beacon model. Cryptology ePrint Archive, Report 2017/1050, 2017. https://eprint.iacr.org/2017/1050.

$\left[\mathrm{CHM}^{+}19\right]$  A. Chiesa, Y. Hu, M. Maller, P. Mishra, N. Vesely, and N. P. Ward. Marlin: Preprocessing zksnarks with universal and updatable SRS. IACR Cryptology ePrint Archive, 2019:1047, 2019.  
[COS19] A. Chiesa, D. Ojha, and N. Spooner. Fractal: Post-quantum and transparent recursive proofs from holography. IACR Cryptology ePrint Archive, 2019:1076, 2019.  
[CS10] C. Costello and D. Stebila. Fixed argument pairings. In International Conference on Cryptology and Information Security in Latin America, pages 92-108. Springer, 2010.  
[FKL18] G. Fuchsbauer, E. Kiltz, and J. Loss. The algebraic group model and its applications. In Advances in Cryptology - CRYPTO 2018 - 38th Annual International Cryptology Conference, Santa Barbara, CA, USA, August 19-23, 2018, Proceedings, Part II, pages 33-62, 2018.  
[Gab19] A. Gabizon. Auroralight:improved prover efficiency and SRS size in a sonic-like system. IACR Cryptology ePrint Archive, 2019:601, 2019.  
[GGPR13] R. Gennaro, C. Gentry, B. Parno, and M. Raykova. Quadratic span programs and succinct nizks without pcps. In Advances in Cryptology - EUROCRYPT 2013, 32nd Annual International Conference on the Theory and Applications of Cryptographic Techniques, Athens, Greece, May 26-30, 2013. Proceedings, pages 626-645, 2013.  
[GKM+] J. Groth, M. Kohlweiss, M. Maller, S. Meiklejohn, and I. Miers. Updatable and universal common reference strings with applications to zk-snarks. IACR Cryptology ePrint Archive, 2018.  
[Gro16] J. Groth. On the size of pairing-based non-interactive arguments. In Advances in Cryptology - EUROCRYPT 2016 - 35th Annual International Conference on the Theory and Applications of Cryptographic Techniques, Vienna, Austria, May 8-12, 2016, Proceedings, Part II, pages 305-326, 2016.  
[KZG10] A. Kate, G. M. Zaverucha, and I. Goldberg. Constant-size commitments to polynomials and their applications. pages 177-194, 2010.  
[MBKM] M. Maller, S. Bowe, M. Kohlweiss, and S. Meiklejohn. Sonic: Zero-knowledge snarks from linear-size universal and updateable structured reference strings. https://eprint.iacr.org/2019/099.  
[Set] S. Setty. Spartan: Efficient and general-purpose zkSNARKs without trusted setup. https://eprint.iacr.org/2019/550.

# A Claims for permutation argument:

The following claim is crucial for the correctness of the protocols in Section 5.

Claim A.1. Fix any permutation  $\sigma$  of  $[n]$ , and any  $a_1, \ldots, a_n, b_1, \ldots, b_n \in \mathbb{F}$ . If

$$
\prod_ {i \in [ n ]} (a _ {i} + \beta \cdot i + \gamma) = \prod_ {i \in [ n ]} (b _ {i} + \beta \cdot \sigma (i) + \gamma)
$$

with probability larger than  $n / |\mathbb{F}|$  over uniform  $\beta, \gamma \in \mathbb{F}$ ; then  $b_{i} = a_{\sigma (i)}$  for all  $i \in [n]$ .

We present the following proof by Tohru Kohrita.

Proof. By Schwartz-Zippel and the assumption of the claim, the following equality of polynomials holds in  $\mathbb{F}[X,Y]$ .

$$
\prod_ {i = 1} ^ {n} (a _ {i} + i X + Y) \equiv \prod_ {i = 1} ^ {n} (b _ {i} + \sigma (i) X + Y).
$$

Recall that  $\mathbb{F}[X,Y]$  is a unique factorization domain where the invertible elements are exactly  $\mathbb{F}^*$ . Note also that the linear factors in the above products are irreducible. Thus, there must be a one-to-one map  $M\to M^{\prime}$  between the factors of each side, such that  $M = c\cdot M^{\prime}$  for some  $c\in \mathbb{F}^*$ . Moreover, since the coefficient of  $Y$  in all terms on both sides is one, we must always have  $c = 1$ . Thus, this mapping must map a factor on the LHS to one on the RHS with the same coefficient for  $X$ . In summary, we have for all  $i\in [n]$ ,

$$
a _ {\sigma (i)} + \sigma (i) X + Y \equiv b _ {i} + \sigma (i) X + Y.
$$

Thus, we conclude that  $b_{i} = a_{\sigma(i)}$  for all  $i \in [n]$ .