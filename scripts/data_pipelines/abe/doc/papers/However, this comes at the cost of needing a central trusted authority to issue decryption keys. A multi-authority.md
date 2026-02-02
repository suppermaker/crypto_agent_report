# However, this comes at the cost of needing a central trusted authority to issue decryption keys. A multi-authority

Multi-Authority ABE from Lattices without Random Oracles

Brent Waters
UT Austin and NTT Research
bwaters@cs.utexas.edu

Hoeteck Wee
NTT Research and ENS, Paris
wee@di.ens.fr

David J. Wu
UT Austin
dwu4@cs.utexas.edu

Abstract

Attribute-based encryption (ABE) extends public-key encryption to enable fine-grained control to encrypted data.
However, this comes at the cost of needing a central trusted authority to issue decryption keys. A multi-authority
ABE (MA-ABE) scheme decentralizes ABE and allows anyone to serve as an authority. Existing constructions of
MA-ABE only achieve security in the random oracle model.

In this work, we develop new techniques for constructing MA-ABE for the class of subset policies (which captures
policies such as conjunctions and DNF formulas) whose security can be based in the plain model without random
oracles. We achieve this by relying on the recently-proposed “evasive” learning with errors (LWE) assumption by
Wee (EUROCRYPT 2022) and Tsabury (CRYPTO 2022).

Along the way, we also provide a modular view of the MA-ABE scheme for DNF formulas by Datta et al. (EU-
ROCRYPT 2021) in the random oracle model. We formalize this via a general version of a related-trapdoor LWE
assumption by Brakerski and Vaikuntanathan (ITCS 2022), which can in turn be reduced to the plain LWE assumption.
As a corollary, we also obtain an MA-ABE scheme for subset policies from plain LWE with a polynomial modulus-to-
noise ratio in the random oracle model. This improves upon the Datta et al. construction which relied on LWE with
a sub-exponential modulus-to-noise ratio. Moreover, we are optimistic that the generalized related-trapdoor LWE
assumption will also be useful for analyzing the security of other lattice-based constructions.

1 Introduction

Attribute-based encryption (ABE) [SW05, GPSW06] extends classic public-key encryption to support fine-grained
access control on encrypted data. For instance, in a ciphertext-policy ABE (CP-ABE) scheme, each ciphertext ct is
associated with a policy 𝑓 together with a message 𝜇 while decryption keys sk are associated with an attribute 𝑥.
Decryption successfully recovers the message 𝜇 when 𝑥 satisfies 𝑓 . Security requires that an adversary who only
possesses secret keys for a collection of attributes 𝑥1, . . . , 𝑥𝑛 that do not satisfy 𝑓 does not learn anything about the
message. In this work, we are interested in systems that are secure against unbounded collusions: that is, security
holds against an adversary that has any arbitrary (polynomial) number of non-satisfying attributes.

In a traditional ABE scheme, there exists a central trusted authority that generates and
Multi-authority ABE.
issues decryption keys. The central authority has the ability to decrypt all ciphertexts encrypted using the system.
To mitigate the reliance on a single central trusted authority, a line of works [Cha07, LCLS08, MKE08, CC09] have
introduced and studied the notion of a “multi-authority” ABE (MA-ABE) scheme where anyone can become an
authority. In an MA-ABE scheme, each authority controls different attributes and can independently issue secret keys
corresponding to the set of attributes under their control. Policies in an MA-ABE system are formulated with respect
to the attributes of one or more authorities. To decrypt, a user combines the secret keys for attributes from a set of
authorities that satisfy the policy. Security is still required to hold against users who possess an arbitrary number
of unauthorized secret keys, with an additional challenge that some subset of the authorities (associated with the
ciphertext policy) could now be corrupted and colluding with the adversary.

Earlier constructions of MA-ABE had various limitations in terms of functionality or security (or both). The
first construction that achieved the first fully decentralized MA-ABE scheme was by Lewko and Waters [LW11].
Unlike previous schemes, the Lewko-Waters scheme allows any user to become an authority, and moreover, the

1

only coordination needed among users and authorities is a one-time sampling of a set of global parameters. The
Lewko-Waters construction supports any access policy computable by an NC1 circuit (i.e., a Boolean formula) and
security relies on assumptions on groups with bilinear maps and in the random oracle model. Subsequently, a number
of works have realized new constructions for NC1 policies based on bilinear maps [RW15, DKW21b], and recently,
Datta et al. [DKW21a] showed how to construct an MA-ABE scheme for access policies computable by DNF formulas
(of a priori bounded size) from the learning with errors (LWE) assumption [DKW21a]. All of these constructions rely
on the random oracle model. This motivates the following question:

Can we construct a multi-authority ABE scheme without random oracles?

1.1 Our Contributions
In this work, we show how to leverage the recently-introduced evasive LWE assumption [Wee22, Tsa22] to obtain an
MA-ABE scheme for subset policies without random oracles. Subset policies capture DNF policies as in [DKW21a].1
Moreover, our MA-ABE construction supports subset policies and DNFs of arbitrary polynomial size which improves
upon the previous lattice-based construction in the random oracle model [DKW21a]. We summarize this result in the
following informal theorem and provide the full details in Section 6:

Theorem 1.1 (Informal). Assuming polynomial hardness of LWE and of evasive LWE (both with a sub-exponential
modulus-to-noise ratio), there exists a statically-secure multi-authority ABE for subset policies (of arbitrary polynomial
size).

Understanding the evasive LWE assumption. While the evasive LWE assumption is much less well-understood
compared to the plain LWE assumption, our construction provides a new avenue towards realizing MA-ABE without
random oracles. In particular, putting assumptions aside, our construction constitutes the first heuristic MA-ABE
without random oracles. In all previous constructions of multi-authority ABE, the random oracle was used to hash a
global user identifier (denoted gid) to obtain common randomness that is used to bind different keys to a single user.
For the particular case of [DKW21a], the random oracle was used to hash an identifier to obtain a discrete Gaussian
sample. Our candidate replaces the random oracle with a subset product of public low-norm matrices. To prove
security of the resulting scheme, we rely on the fact that under LWE, multiplying a secret key by a subset product of
(public) low-norm matrices yields a pseudorandom function [BLMR13] in addition to the evasive LWE assumption.

A modular approach in the random oracle model. The starting point of our construction is the MA-ABE
construction for (bounded-size) DNF policies by Datta et al. [DKW21a]. Along the way to our construction without
random oracles (Theorem 1.1), we provide a more modular description of the Datta et al. scheme. Specifically, we
extract a new trapdoor sampling lemma that is implicitly used in their construction. This lemma can be viewed as a
generalization of the related trapdoor LWE lemma from the recent work of Brakerski and Vaikuntanathan [BV22],
and may prove useful for constructing other primitives from the standard LWE assumption. We provide an overview
of our generalized related-trapdoor lemma in Section 2 and provide the full details in Section 4.

Using our generalized related-trapdoor LWE lemma, we in turn provide a more modular description of the MA-
ABE scheme of Datta et al. [DKW21a], and moreover, base hardness on the plain LWE assumption with a polynomial
modulus-to-noise ratio in the random oracle model. Previously, Datta et al. relied on noise smudging for trapdoor
sampling in their security analysis2, and consequently, could only reduce security to LWE with a sub-exponential
modulus-to-noise ratio. We summarize these results in the following (informal) theorem and provide the full details
in Section 5:

Theorem 1.2 (Informal). Let 𝜆 be a security parameter. Assuming polynomial hardness of LWE with a polynomial
modulus-to-noise ratio, there exists a statically-secure multi-authority ABE scheme for subset policies of a priori bounded
length 𝐿 = 𝐿(𝜆) in the random oracle model. The size of the ciphertext is quasi-linear in the bound 𝐿.

1As noted in [DKW21a, Remark 6.1], the MA-ABE scheme therein requires a monotone secret-sharing scheme where reconstruction has small
coefficients and the joint distribution of the unauthorized shares are uniformly random; such a scheme is only known for subset policies and
DNFs.
2See the descriptions of Hybrid 5 and the analysis of Lemmas 5.5 and 6.5 in [DKW21a], where noise smuging is used for simulating secret keys.

2

Like previous lattice-based MA-ABE constructions in the random oracle model [DKW21a], the global public
parameters in Theorem 1.2 imposes an a priori bound 𝐿 on the size of the policies that can be associated with
ciphertexts, and moreover, the ciphertext size increases as a function of 𝐿. We note that our construction based on
the stronger evasive LWE assumption (Theorem 1.1) supports policies of arbitrary polynomial size in the plain model.

1.2 Additional Related Work
Kim [Kim19] and Wang et al. [WFL19] also studied constructions of multi-authority ABE (for bounded-depth circuits
and Boolean formulas, respectively) from lattice-based assumptions. However, both schemes operate in a a model
where there is a single central authority that generates the public keys and secret keys for each of the authorities
in the system. Relying on a central trusted party runs against the original goal of decentralizing trust. Moreover,
these constructions only ensure security against bounded collusions. In this work, we focus exclusively on the fully
decentralized setting introduced by Lewko and Waters [LW11] that neither requires a centralized setup nor assumes
an a priori bound on the number of authorities or corruptions.

Recently, Tsabury [Tsa22] and Vaikuntanathan et al. [VWW22] showed how to build witness encryption from
a stronger variant of the evasive LWE assumption with private-coin auxiliary input and sub-exponential hardness.
In contrast, our multi-authority ABE construction in the standard model relies on evasive LWE with public-coin
auxiliary input and polynomial hardness with a sub-exponential modulus-to-noise ratio; this was also the case for the
optimal broadcast encryption scheme by Wee [Wee22]. While vanilla witness encryption implies single-authority
ABE [GGSW13], we currently do not know how to construct multi-authority ABE from vanilla witness encryption.

2 Technical Overview

In this section, we provide a technical overview of our lattice-based MA-ABE constructions. Throughout this work,
we focus exclusively on subset policies (which suffices for supporting DNF formulas). In an ABE scheme for subset
policies, ciphertexts are associated with a set 𝐴 and secret keys are associated with a set 𝐵. Decryption succeeds if
𝐴 ⊆ 𝐵.

, s

r← Z𝑛

r← Z𝑛×𝑚
𝑞

Lattice preliminaries. The learning with errors (LWE) assumption [Reg05] says that the distribution (A, sTA + eT)
𝑞 , where 𝑛, 𝑚, 𝑞, 𝜒
is computationally indistinguishable from (A, uT) where A
are lattice parameters and 𝐷Z,𝜒 is the discrete Gaussian distribution with parameter 𝜒. To simplify the presentation
in the technical overview, we will use curly underlines in place of (small) noise terms. Namely, instead of writing
sTA + eT, we simply write sTA(cid:58)(cid:58)
For a matrix A ∈ Z𝑛×𝑚

𝑞 whose
distribution is a discrete Gaussian distribution 𝐷𝑚
Z,𝜒 conditioned on Ax = y. For ease of notation, we will drop the
subscript 𝜒 in this technical overview. A sequence of works [Ajt96, GPV08, ABB10b, ABB10a, CHKP10, MP12] (see
also Section 3.2) have shown how to sample a matrix A ∈ Z𝑛×𝑚
together with a trapdoor tdA to enable efficient
sampling from the distribution A−1 (y) for any target y ∈ Z𝑛
𝑞 .

𝜒 (y) to denote a random variable x ∈ Z𝑚

and a target vector y ∈ Z𝑛

𝑞 , we write A−1

𝑞 , e ← 𝐷𝑚

Z,𝜒 , and u

r← Z𝑚

𝑞

𝑞

.

In the following description, we write I𝑛 ∈ Z𝑛×𝑛

𝑞

to denote the 𝑛-by-𝑛 identity matrix and G = I𝑛 ⊗ gT ∈ Z𝑛×𝑚

,

𝑞

where gT = [1 | 2 | · · · | 2 (cid:98)log 𝑞 (cid:99)], to denote the standard gadget matrix [MP12].

2.1 Starting Point: Single-Authority CP-ABE for Subset Policies
We start by describing a simple CP-ABE for subset policies that lies at the core of our MA-ABE scheme. In the
following, let [𝐿] be the universe of attributes. Each ciphertext is associated with a subset 𝐴 ⊆ [𝐿] and each secret
key is associated with a subset 𝐵 ⊆ [𝐿]; decryption succeeds as long as 𝐴 ⊆ 𝐵.

• The master public key consists of (A1, B1, p1), . . . , (A𝐿, B𝐿, p𝐿) r← Z𝑛×𝑚

𝑞

× Z𝑛×𝑚 (2𝐿−1)

𝑞

× Z𝑛
𝑞 .

• The master secret key consist of the trapdoors tdA1, . . . , tdA𝐿 for A1, . . . , A𝐿, respectively.

3

• An encryption of a message bit 𝜇 ∈ {0, 1} with respect to a set 𝑋 ⊆ [𝐿] is a tuple

(cid:8)sTA𝑖

(cid:58)(cid:58)(cid:58)

(cid:9)

𝑖 ∈𝑋

, sT (cid:213)
𝑖 ∈𝑋
(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)

B𝑖

, sT (cid:213)
𝑖 ∈𝑋
(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)

p𝑖

ct = (cid:169)
(cid:173)
(cid:173)
(cid:171)

,

+ 𝜇 · (cid:98)𝑞/2(cid:101)(cid:170)
(cid:174)
(cid:174)
(cid:172)

where s

r← Z𝑛
𝑞 .

• A secret key for a set 𝑌 ⊆ [𝐿] consists of a tuple
(cid:16)(cid:8)A−1

sk =

𝑖

(p𝑖 + B𝑖 r)(cid:9)

𝑖 ∈𝑌

(cid:17)

,

, r

where r ← 𝐷𝑚 (2𝐿−1)

Z,𝜒

is sampled from a discrete Gaussian distribution.

Decryption uses the fact that

(cid:32)

−

(cid:33)

sT (cid:213)
𝑖 ∈𝑋
(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)

B𝑖

· r +

(cid:213)

𝑖 ∈𝑋

sTA𝑖
(cid:58)(cid:58)(cid:58)

· A−1
𝑖

(p𝑖 + B𝑖 r) ≈ −sT (cid:213)
𝑖 ∈𝑋

B𝑖 r + sT (cid:213)
𝑖 ∈𝑋

(p𝑖 + B𝑖 r) = sT (cid:213)
𝑖 ∈𝑋

p𝑖,

since r and A−1(·) are small. Looking ahead to our multi-authority construction, observe that key generation can be
carried out in a decentralized manner: given a “public” Gaussian vector r, computing the secret-key components
A−1
(p𝑖 + B𝑖 r) associated with index 𝑖 only requires knowledge of B𝑖, p𝑖 and the trapdoor for A𝑖 , which are all specific
𝑖
to attribute 𝑖 (and could be independently generated by the 𝑖th authority).

Selective security. To argue that this CP-ABE scheme is selectively secure3, we proceed as follows:

1. First, we show how to sample a secret key for a set 𝑌 ⊆ [𝐿] given a trapdoor for B𝑌 , where B𝑌 ∈ Z𝑛 |𝑌 |×𝑚 (2𝐿−1)

𝑞

is the matrix formed by vertically concatenating B𝑖 for all 𝑖 ∈ 𝑌 .

2. Next, we show that under the LWE assumption, sT (cid:205)𝑖 ∈𝑋 B𝑖

𝑌 (·)
(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)
for arbitrary 𝑌 ⊆ [𝐿] of the adversary’s choosing, provided that for each 𝑌 , it is the case that 𝑋 (cid:42) 𝑌 . Here,
𝑋 ⊆ [𝐿] is the set associated with the challenge ciphertext. Technically, we additionally require that sTA𝑖
and
sT (cid:205)𝑖 ∈𝑋 p𝑖
(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)
For ease of exposition, we do not focus on these additional components in this overview and refer instead to
Sections 4 and 5 for the full description.

are also pseudorandom, but these components are easily handled by the standard LWE assumption.

is pseudorandom even given an oracle for B−1

(cid:58)(cid:58)(cid:58)

For the second step, we prove a more general statement which generalizes the related-trapdoor LWE lemma previously
introduced by Brakerski and Vaikuntanathan [BV22] in the context of constructing compact CP-ABE for circuits.

Generalized related-trapdoor LWE. Our generalized related-trapdoor LWE assumption asserts that for any
non-zero vector u ∈ {0, 1}𝐿, the vector sT(uT ⊗ I𝑛)B
is pseudorandom given an oracle for the function (M, t) ↦→
((M ⊗ I𝑛)B)−1(t), as long as the matrix ¯M = (cid:2) M
is full rank (and 𝑘 < 𝐿).4 To show that the standard
uT
LWE assumption implies the generalized related-trapdoor LWE assumption, we take an LWE matrix ˆA and the vector
u ∈ {0, 1}𝐿, and we set the matrix B to be

(cid:3) ∈ Z(𝑘+1)×𝐿
𝑞

(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)

B = (cid:2) ˆA | ˆAR + U⊥ ⊗ G(cid:3)

3In the selective security game, the adversary starts by committing to the set 𝑋 associated with the challenge ciphertext. The reduction algorithm
is then allowed to program 𝑋 into the public parameters of the scheme.
4Some restriction on M is also necessary. For instance, it is easy to distinguish sT (u ⊗ I𝑛)B
(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)
u0 ∈ {0, 1}𝑘 .

if M = uT, or more generally, if uT

0M = u for some

4

where R is a (random) low-norm matrix and U⊥ ∈ {0, 1}𝐿×(𝐿−1) is a full-rank basis for the kernel of uT. By design,
(u ⊗ I𝑛)B = [(u ⊗ I𝑛) ˆA | (u ⊗ I𝑛) ˆAR] which means we do not know a trapdoor for (u ⊗ I𝑛)B. On the other hand,

(cid:20)

(M ⊗ I𝑛)B

(cid:21)

= (M ⊗ I𝑛)(U⊥ ⊗ G) = MU⊥ ⊗ G.

−R
I ˆ𝑚 (𝐿−1)
(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)
(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)
(cid:123)(cid:122)
˜R

(cid:124)

(cid:125)

When ¯M = (cid:2) M
uT
and Corollary 3.12).

(cid:3) is full rank, then MU⊥ is also full rank. Since ˜R is low-norm, it is a trapdoor for (M ⊗ I𝑛)B (see [MP12]

Returning to the proof of selective security for the above CP-ABE scheme, observe that showing sT (cid:205)𝑖 ∈𝑋 B𝑖

(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)

given

an oracle for B−1

𝑌 (·) directly maps to an instance of the related-trapdoor LWE assumption:

be the matrix obtained by vertically stacking B1, . . . , B𝐿 ∈ Z𝑛×𝑚 (2𝐿−1)
• Let B ∈ Z𝑛𝐿×𝑚 (2𝐿−1)
𝑞
• The vector u ∈ {0, 1}𝐿 is the indicator vector for the challenge set 𝑋 . Namely, 𝑢𝑖 = 1 if 𝑖 ∈ 𝑋 and 0 otherwise.

𝑞

.

Then, (u ⊗ I𝑛)B = (cid:205)𝑖 ∈𝑋 B𝑖 .

• The oracle B−1

𝑌 (·) can be simulated by querying the related-trapdoor oracle on matrix M𝑌 ∈ Z |𝑌 |×𝐿

formed
by taking the rows of I𝐿 corresponding to the indices in 𝑌 . In this case (M ⊗ I𝑛)B = B𝑌 defined previously.
Moreover, by construction of M𝑌 , whenever 𝑋 (cid:42) 𝑌 , we have that uT is not in the row-span of M𝑌 .

𝑞

Finally, we remark here that the original version of the related-trapdoor LWE assumption formulated by Brakerski
and Vaikuntanathan [BV22] considered the special case where the matrix M is a row vector with a specific structure.5
Our formulation considers a general matrix M which is useful for constructing an ABE scheme with a distributed setup.
We also note that this type of trapdoor sampling was also implicit in the CP-ABE construction of Datta et al. [DKW21a];
however, they critically relied on noise flooding to simulate the analog of the ((M ⊗ I𝑛)B)−1(·) oracle. As a result, the
security of their scheme relied on LWE with a super-polynomial modulus-to-noise ratio in the random oracle model.
In this work, we both provide a modular description of the core trapdoor sampling lemma (Section 4) and then show
how to leverage it to obtain a multi-authority ABE for subset policies using LWE with a polynomial modulus-to-noise
ratio in the random oracle model (Section 5). We are optimistic that our generalized version of the related trapdoor
LWE assumption will also be useful for analyzing the security of other lattice-based constructions.

2.2 MA-ABE for Subset Policies in the Random Oracle Model
First, we observe that our core CP-ABE scheme naturally extends to yield a MA-ABE scheme for subset policies in the
random oracle model. We make the following modifications to the base scheme:

• The authority associated with attribute 𝑖 samples A𝑖, B𝑖, p𝑖 along with a trapdoor tdA𝑖 for A𝑖 .
• To generate a key for a user with identifier gid, we derive r deterministically from H(gid) and output A−1(p𝑖 +B𝑖 r).
Security of the core CP-ABE implies that the ensuing MA-ABE scheme remains secure as long as no authority is
corrupted. On the other hand, it is easy to see that the scheme is insecure if we allow authority corruptions, since we
can use an authority’s trapdoor to recover the LWE secret s from sTA𝑖

.

(cid:58)(cid:58)(cid:58)

Security with authority corruptions. To defend against corrupted authorities, we modify the ciphertext structure.
Instead of having a single LWE secret s that is shared across authorities, we instead sample a fresh s𝑖 for each attribute
𝑖 ∈ 𝑋 . That is, the ciphertext is now given by:

(cid:9)

(cid:8)sT

𝑖 A𝑖
(cid:58)(cid:58)(cid:58)

𝑖 ∈𝑋

sT
𝑖 B𝑖

, (cid:213)
𝑖 ∈𝑋
(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)

sT
𝑖 p𝑖

, (cid:213)
𝑖 ∈𝑋
(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)

ct = (cid:169)
(cid:173)
(cid:173)
(cid:171)

+ 𝜇 · (cid:98)𝑞/2(cid:101)(cid:170)
(cid:174)
(cid:174)
(cid:172)

5Concretely, uT = [1 | xT ] and M = [1 | yT ] for some x, y ∈ {0, 1}𝐿−1. The adversary is restricted to queries y ≠ x, which is implied by our
requirement that ¯M has full rank.

5

Key generation proceeds as before. Decryption still follows from a similar relation as before:

(cid:32)

(cid:213)

−

(cid:33)

sT
𝑖 B𝑖

· r +

𝑖 ∈𝑋
(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)

(cid:213)

𝑖 ∈𝑋

sT
𝑖 A𝑖
(cid:58)(cid:58)(cid:58)

· A−1
𝑖

(p𝑖 + B𝑖 r) =

𝑖 p𝑖 .
sT

(cid:213)

𝑖 ∈𝑋

Static security with authority corruptions. We now argue that the resulting MA-ABE scheme is statically
secure.6 Let C denote the set of authorities that are corrupted. The adversary gets to choose the public keys and
secret keys for authorities in C. In the multi-authority setting, a secret-key query consists of a pair (𝑌, gid) where 𝑌
is a set of honest authorities (i.e., 𝑌 ∩ C = ∅) and gid is the user identifier. Let 𝑋 be the set of authorities associated
with the challenge ciphertext. The admissibility criterion is that 𝑋 (cid:42) 𝑌 ∪ C.

The proof of security proceeds similarly to that of our core CP-ABE, except we replace the challenge set 𝑋 with
the set 𝑋 \ C. Since 𝑌 ∩ C = ∅, the MA-ABE admissibility criterion 𝑋 (cid:42) 𝑌 ∪ C is equivalent to 𝑋 \ C (cid:42) 𝑌 , which
coincides with the criterion from our CP-ABE analysis. In particular, the security reduction can basically ignore the
ciphertext components associated with corrupted authorities (since the ciphertext component of each authority is
associated with independent LWE secrets s𝑖 ) and just focus on the attributes controlled by the honest authorities. The
general argument again relies on our (generalized) related-trapdoor LWE assumption:

1. First, we show how to sample a secret key for 𝑌 given a trapdoor for B𝑌 (where B𝑌 ∈ Z𝑛 |𝑌 |×𝑚 (2𝐿−1)

𝑞

matrix formed by vertically stacking the matrices B𝑖 associated with the authorities 𝑖 ∈ 𝑌 .

is again the

2. As in the analysis of the CP-ABE scheme, we use the oracle in the related-trapdoor LWE assumption to compute
B−1
𝑌 (·) in the proof. Arguing the correctness of this step additionally requires the ability to “program” the
random oracle. This is because in the real scheme, the secret keys are sampled by computing r ← H(gid) and
then sampling u𝑖 ← A𝑖 (p𝑖 + B𝑖 r) for each 𝑖 ∈ 𝑋 . The reduction algorithm will instead sample u𝑖 ← 𝐷𝑚
Z,𝜒 itself
and then obtain r ∈ Z𝑚 (2𝐿−1)
𝑌 (·). In the random oracle model, the reduction then programs
H(gid) to r. We refer to Section 5 for more details.

using its oracle B−1

𝑞

3. Finally, to simulate the challenge ciphertext, the reduction algorithm samples a random s𝑖

𝑞 for each
corrupted authority 𝑖 ∈ C. For the honest authorities 𝑖 ∈ 𝑋 \ C, the reduction sets the secret key to be ˆs𝑖 and
programs s𝑖 := s + ˆs𝑖 , where s is the secret in the related-trapdoor

r← Z𝑛

We provide the formal analysis in Section 5. This construction yields a MA-ABE scheme for subset policies from the
related-trapdoor LWE assumption in the random oracle model. The related-trapdoor LWE assumption we rely on
here reduces to the standard LWE assumption with a polynomial modulus-to-noise ratio. This yields Theorem 1.2.

2.3 Removing Random Oracles via Evasive LWE
To obtain an MA-ABE construction without random oracles, we describe a way to concretely implement the hash
function H in our basic construction above. Our specific instantiation relies on computing a subset product of
low-norm matrices. Specifically, let D0, D1 ∈ Z𝑚×𝑚
be low-norm matrices. These are fixed public matrices that
will be included as part of the global parameters. For an input 𝑥 ∈ {0, 1}ℓ , we define H(𝑥) := (cid:0) (cid:206)𝑖 ∈ [ℓ ] D𝑥𝑖
(cid:1)𝜼 ∈ Z𝑚
𝑞 ,
where 𝜼 ∈ Z𝑚
𝑞 is the first canonical basis vector. Previously, Boneh et al. [BLMR13] showed that for any sequence of
𝑥1, . . . , 𝑥𝑘 ∈ {0, 1}ℓ the values (cid:8)sTH(𝑥𝑖 )
are pseudorandom. While we do not know how to prove security of
the MA-ABE construction instantiated with this subset-product hash function using the plain learning with errors
assumption, we show how to do so using the recently-introduced evasive LWE assumption by Wee [Wee22] and
Tsabury [Tsa22].

(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)

𝑖 ∈ [𝑘 ]

(cid:9)

𝑞

6In the static security model [RW15], we require the adversary to commit to the set of corrupted authorities, the secret-key queries, and the
challenge ciphertext query at the beginning of the security game. Previous lattice-based MA-ABE constructions were also analyzed in the static
security model [DKW21a].

6

Evasive LWE. We start by describing a variant of the evasive LWE assumption introduced by Wee [Wee22] and
refer to Section 3.2 for the formal description. Let P1, . . . , Pℓ be drawn from some efficiently-sampleable distribution of
matrices. Roughly speaking, the evasive LWE assumption says that if the distribution {A𝑖 , sTP𝑖
}𝑖 ∈ [ℓ ] is pseudorandom,
then the distributions

(cid:58)(cid:58)(cid:58)

{A𝑖 , sTA𝑖

(cid:58)(cid:58)(cid:58)

, A−1
𝑖

(P𝑖 )}𝑖 ∈ [ℓ ]

and

{A𝑖 , uT

𝑖 , A−1
𝑖

(P𝑖 )}𝑖 ∈ [ℓ ]

are computationally indistinguishable. Intuitively, the evasive LWE assumption says that the presence of A−1
(P𝑖 )
𝑖
with A−1(P),
does not help break LWE so long as sTP𝑖
then it roughly obtains sTP(cid:58)(cid:58)

is pseudorandom. Indeed, if the distinguisher multiplied sTA(cid:58)(cid:58)

, which is pseudorandom by assumption.

(cid:58)(cid:58)(cid:58)

In the context of our MA-ABE scheme, the matrices A1, . . . , Aℓ will be associated with the public keys for the
honest authorities, and the columns of P𝑖 will consists of p𝑖 + B𝑖 rgid for the user identifiers gid that appear in the
adversary’s secret-key queries. By setting P𝑖 properly (see Section 6), the reduction algorithm can in turn answer
the secret-key queries without switching to using a trapdoor for B𝑌 to answer key queries. We highlight the key
differences in reduction strategies here:

• Previously (Section 2.2), the reduction sampled u𝑖 itself and used the trapdoor for B𝑌 to sample r = H(gid).
This was necessary because the reduction did not (and cannot) possess a trapdoor for each A𝑖 to sample u𝑖
as in the real scheme. If the reduction did possess such a trapdoor for every 𝑖 that appears in the challenge
ciphertext, then it could trivially break security itself. Then, to ensure consistency of the sampled key with
respect to the outputs of H, this requires the reduction to program the outputs of H. Hence, we model H as a
random oracle in this case.

• In contrast, when we use evasive LWE, the reduction computes r = H(gid) normally and then directly constructs
u𝑖 using the terms provided in the evasive LWE challenge. These terms can be simulated without knowledge
of a trapdoor for A𝑖 . Observe that this strategy only relies on the ability to compute H(·), not the ability to
program its outputs. In general, the evasive LWE assumptions allows us to reduce the task of proving security
to that of reasoning about the pseudorandomness of LWE samples with respect to correlated public matrices. In
the latter distribution, there are no Gaussian samples, and no need to implement any kind of trapdoor sampling.

When we use evasive LWE, the computation of sTP(cid:58)(cid:58)
dom by the Boneh et al. [BLMR13] analysis. We refer to Section 6 for the formal description.

essentially translates to computing sTH(gid)

(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)

, which is pseudoran-

While the evasive LWE assumption is much less well understood compared to the classic LWE assumption,
proving security under evasive LWE at the minimum indicates that replacing the random oracle with a subset-product
hash function is a sound heuristic for constructing an MA-ABE scheme in the plain model. It is an interesting challenge
to try and prove the security of our construction from the plain LWE assumption; such a proof would provide the
first construction of MA-ABE from standard assumptions in the plain model. Alternatively, it is also interesting to
further cryptanalyze the evasive LWE assumption.

3 Preliminaries

We write 𝜆 to denote the security parameter. For a positive integer 𝑛 ∈ N, we write [𝑛] to denote the set {1, . . . , 𝑛}.
For a positive integer 𝑞 ∈ N, we write Z𝑞 to denote the integers modulo 𝑞. We use bold uppercase letters to denote
matrices (e.g., A, B) and bold lowercase letters to denote vectors (e.g., u, v). We use non-boldface letters to refer to
their components: v = (𝑣1, . . . , 𝑣𝑛). For matrices A1, . . . , Aℓ ∈ Z𝑛×𝑚
to denote
the block diagonal matrix with blocks A1, . . . , Aℓ along the main diagonal (and 0s elsewhere).

, we write diag(A1, . . . , Aℓ ) ∈ Z𝑛ℓ×𝑚ℓ

We write poly(𝜆) to denote a function that is 𝑂 (𝜆𝑐 ) for some 𝑐 ∈ N and negl(𝜆) to denote a function that is 𝑜 (𝜆−𝑐 )
for all 𝑐 ∈ N. An algorithm is efficient if it runs in probabilistic polynomial time in its input length. We say that two
families of distributions D1 = {D1,𝜆 }𝜆 ∈N and D2 = {D2,𝜆 }𝜆 ∈N are computationally indistinguishable if no efficient
𝑐
algorithm can distinguish them with non-negligible probability. We denote this by writing D1
≈ D2. We say they are
statistically indistinguishable if the statistical distance Δ(D1, D2) is bounded by a negligible function in 𝜆 and denote
this by writing D1

𝑠
≈ D2. We say a distribution D is 𝐵-bounded if Pr[|𝑥 | ≤ 𝐵 : 𝑥 ← D] = 1.

𝑞

𝑞

7

3.1 Multi-Authority Attribute-Based Encryption
In this section, we introduce the syntax of a multi-authority ABE scheme [LW11]. We start with the definition of a
monotone access structure [Bei96].

Definition 3.1 (Access Structure [Bei96]). Let 𝑆 be a set and let 2𝑆 denote the power set of 𝑆 (i.e., the set of all subsets
of 𝑆). An access structure on 𝑆 is a set A ⊆ 2𝑆 \ ∅ of non-empty subsets of 𝑆. We refer to the elements of A as the
authorized sets and those not in A as the unauthorized sets. We say an access structure is monotone if for all sets
𝐵, 𝐶 ∈ 2𝑆 , if 𝐵 ∈ A and 𝐵 ⊆ 𝐶, then 𝐶 ∈ A.

Definition 3.2 (Multi-Authority ABE [LW11, RW15, adapted]). Let 𝜆 be a security parameter, M be a message
space, AU = {AU𝜆 }𝜆 ∈N be the universe of authority identifiers, and GID = {GID𝜆 }𝜆 ∈N be the universe of global
identifiers for users. To simplify the exposition, we follow the convention in [RW15, DKW21a] and assume that each
authority controls a single attribute; this definition generalizes naturally to the setting where each authority controls
an arbitrary polynomial number of attributes (see [RW15]). A multi-authority attribute-based encryption scheme
for a class of policies P = {P𝜆 }𝜆 ∈N (each described by a monotone access structure on a subset of AU) consists of
a tuple of efficient algorithms ΠMA-ABE = (GlobalSetup, AuthSetup, KeyGen, Encrypt, Decrypt) with the following
properties:

• GlobalSetup(1𝜆) → gp: On input the security parameter 𝜆, the global setup algorithm outputs the global

parameters gp.

• AuthSetup(gp, aid) → (pkaid

, mskaid): On input the global parameters gp and an authority identifier aid ∈ AU,

the authority setup algorithm outputs a public key pkaid

and a master secret key mskaid.

• KeyGen(gp, msk, gid) → sk: On input the global parameters gp, the authority’s master secret key msk, and

the user identifier gid ∈ GID, the key-generation algorithm outputs a decryption key sk.

• Encrypt(gp, A, {pkaid}aid∈𝐴, 𝜇) → ct: On input the global parameters gp, an access structure A ∈ P on a set of
associated with each authority aid ∈ 𝐴, and a message 𝜇 ∈ M,

authorities 𝐴 ⊆ AU, the set of public keys pkaid
the encryption algorithm outputs a ciphertext ct.

• Decrypt(gp, {skaid}aid∈𝐴, ct) → 𝜇: On input the global parameters gp, a collection of secret keys skaid issued
by a set of authorities aid ∈ 𝐴, and a ciphertext ct, the decryption algorithm outputs a message 𝜇 ∈ M ∪ {⊥}.

Moreover, ΠMA-ABE should satisfy the following properties:

• Correctness: The exists a negligible function negl(·) such that for every 𝜆 ∈ N, every message 𝜇 ∈ M, every
identifier gid ∈ GID𝜆, every set of authorities 𝐴 ⊆ AU𝜆, every access structure A ∈ P𝜆 on 𝐴, and every
subset of authorized authorities 𝐵 ∈ A,

𝜇 (cid:48) = 𝜇 :

Pr












gp ← GlobalSetup(1𝜆);

∀aid ∈ 𝐴 : (pkaid
, mskaid) ← AuthSetup(gp, aid);
∀aid ∈ 𝐵 : skgid,aid ← KeyGen(gp, mskaid, gid);
ct ← Encrypt(gp, A, {pkaid}aid∈𝐴, 𝜇);
𝜇 (cid:48) ← Decrypt(gp, {skgid,aid}aid∈𝐵, ct)












= 1 − negl(𝜆).

• Static security: For a security parameter 𝜆 ∈ N, an adversary A, and a bit 𝑏 ∈ {0, 1}, we define the static

security game for an multi-authority ABE scheme as follows:

– Setup: The challenger starts by sampling gp ← GlobalSetup(1𝜆) and gives gp to A.
– Attacker queries. The adversary A now specifies the following:

∗ A set C ⊆ AU𝜆 of corrupt authorities together with a public key pkaid

aid ∈ C.

∗ A set N ⊆ AU𝜆 of non-corrupt authorities, where N ∩ C = ∅.

for each corrupt authority

8

∗ A set Q = {(gid, 𝐴)} of secret key queries where each query consists of a global identifier gid ∈ GID𝜆

and a subset of non-corrupt authorities 𝐴 ⊂ N .

∗ A pair of challenge messages 𝜇0, 𝜇1 ∈ M, a set of authorities 𝐴∗ ⊆ C ∪ N , and an access structure

A ∈ P𝜆 on 𝐴∗.

– Challenge. The challenger then samples (pkaid

N . It responds to the adversary with the following:

, mskaid) ← AuthSetup(gp, aid) for each authority aid ∈

∗ The public keys pkaid
∗ For each secret-key query (gid, 𝐴), the secret keys skgid,aid ← KeyGen(gp, mskaid, gid) for each

for the non-corrupted authority aid ∈ N .

aid ∈ 𝐴.

∗ The challenge ciphertext ct𝑏 ← Encrypt(gp, A, {pkaid}aid∈𝐴∗, 𝜇𝑏).

– Output phase: Finally, algorithm A outputs a bit 𝑏 (cid:48) ∈ {0, 1}, which is the output of the experiment.

We say an adversary A is admissible for the above security game if 𝐴∗ ∩ C ∉ A and moreover, for every
secret key query (gid, 𝐴), it holds that (𝐴 ∪ C) ∩ 𝐴∗ ∉ A. Finally, we say ΠMA-ABE satisfies static security if
for all efficient and admissible adversaries A, there exists a negligible function negl(·) such that for all 𝜆 ∈ N,
|Pr[𝑏 (cid:48) = 1|𝑏 = 0] − Pr[𝑏 (cid:48) = 1|𝑏 = 1] | = negl(𝜆) in the above security game.

Remark 3.3 (Static Security in the Random Oracle Model). Following [RW15, DKW21a], we also extend Definition 3.2
to the random oracle model [BR93]. In this setting, we assume that a global hash function H (modeled as a random
oracle) is published as part of the global public parameters and accessible to all of the parties in the system. When
extending static security to the random oracle model, we require that the adversary submits its random oracle queries
as part of its initial query in the static security game. The challenger then includes the responses to the random oracle
queries as part of the challenge. We also allow the adversary to further query the random oracle during the challenge
phase of the game.

Remark 3.4 (Security Notions). The static security requirement in Definition 3.2 requires that the adversary commits
to all of its queries upfront. A stronger notion of security is adaptive security under static corruptions [LW11] which
requires the adversary pre-commit to the set of corrupted authorities, but thereafter, the adversary can adaptively make
secret-key queries both before and after making its challenge ciphertext query. We can also consider intermediate
notions where the adversary needs to commit to the policy associated with the challenge ciphertext, but can then
issue secret key queries adaptively (i.e., the analog of “selective security” in single-authority ABE). Achieving stronger
notions of security (beyond static security) for multi-authority ABE from lattice-based assumptions is an interesting
open problem.

Multi-authority ABE for subset policies. Our focus in this work is on constructing multi-authority ABE for
the class of subset policies. Here, the ciphertext is associated with a set of authorities 𝐴 and decryption succeeds
whenever a user possesses keys from a set of authorities 𝐵 where 𝐴 ⊆ 𝐵. We define this more formally below.

Definition 3.5 (Multi-Authority ABE for Subset Policies). Let 𝜆 be a security parameter and AU = {AU𝜆 }𝜆 ∈N be
the universe of authority identifiers. We define the class of subset policies P = {P𝜆 }𝜆 ∈N to be the set

P𝜆 = {A : A = {𝐵 : 𝐴 ⊆ 𝐵} where 𝐴 ⊆ AU𝜆 } .

Notably, an access structure A for a subset policy is fully determined by the set 𝐴 ⊆ AU𝜆. Thus, when describing an
MA-ABE scheme ΠMA-ABE = (GlobalSetup, AuthSetup, KeyGen, Encrypt, Decrypt) for the class of subset policies, we
omit the specification of A in the encryption algorithm and have the encryption algorithm only take as input the
public keys associated with the authorities in 𝐴. More precisely, we modify the syntax of the encryption algorithm as
follows:

• Encrypt(gp, {pkaid}aid∈𝐴, 𝜇) → ct: On input the global parameters gp, the set of public keys pkaid

with each authority aid ∈ 𝐴, and a message 𝜇 ∈ M, the encryption algorithm outputs a ciphertext ct.

associated

9

Remark 3.6 (Multi-Authority ABE for DNFs). A multi-authority ABE scheme for subset policies directly implies a
multi-authority ABE scheme for access structures that can be decided by a polynomial-size conjunction or a DNF
formula. First, we define the notion of an access structure decidable by a Boolean formula. Let A be an access structure
on a set 𝐴 = {𝑎1, . . . , 𝑎𝑛 }. For a subset 𝐵 ⊆ 𝐴, we define indicator bits 𝑏1, . . . , 𝑏𝑛 where 𝑏𝑖 = 1 if 𝑎𝑖 ∈ 𝐵 and 0 otherwise.
We say that A can be computed by a Boolean formula 𝜑 if there exists a Boolean formula 𝜑 : {0, 1}𝑛 → {0, 1} such
that 𝐵 ∈ A if and only if 𝜑 (𝑏1, . . . , 𝑏𝑛) = 1. It is straightforward to use an MA-ABE scheme for subset policies to
construct MA-ABE schemes for policies computable by either a conjunction or a DNF:

• Conjunction: Let A be an access structure on 𝐴 that is computable by a conjunction on variables 𝑏𝑖1, . . . , 𝑏𝑖𝑑

This is equivalent to a subset policy for the set {𝑎𝑖1, . . . , 𝑎𝑖𝑑 }.

.

• DNF formulas: Let A be an access structure on 𝐴 that is computable by a DNF 𝜑 : {0, 1}𝑛 → {0, 1}. By
construction, we can write 𝜑 (𝑥1, . . . , 𝑥𝑛) = (cid:212)𝑖 ∈ [𝑡 ] 𝜑𝑖 (𝑥1, . . . , 𝑥𝑛), where each 𝜑𝑖 is a conjunction. In this case,
decryption succeeds as long as at least one of the 𝜑𝑖 is satisfied. In this case, we simply concatenate 𝑡 ciphertexts
together, where the 𝑖th ciphertext is an encryption to the 𝑖th conjunction 𝜑𝑖 . Correctness follows by construction
while security follows by a standard hybrid argument.

Remark 3.7 (Multi-Authority ABE for 𝑘-CNFs). In the single-authority setting, ABE for subset policies implies
an ABE scheme for 𝑘-CNF formulas for constant 𝑘 ∈ N [Tsa19, GLW21]. However, this generic approach does
not easily translate to the multi-authority setting. Here, a 𝑘-CNF formula 𝜑 : {0, 1}𝑛 → {0, 1} can be written as
𝜑 (𝑥1, . . . , 𝑥𝑛) = (cid:211)𝑖 ∈ [𝑡 ] 𝜑𝑖 (𝑥1, . . . , 𝑥𝑛), where each clause 𝜑𝑖 (𝑥1, . . . , 𝑥𝑛) is a disjunction on up to 𝑘 variables. To support
𝑘-CNF formulas 𝜑 : {0, 1}𝑛 → {0, 1} on a set 𝐴 = {𝑎1, . . . , 𝑎𝑛 }, the approach is to first define a universe 𝑈 of size
|𝑈 | = 𝑂 (𝑘𝑛𝑘 ), where each element 𝑢 ∈ 𝑈 is associated with a distinct subset of 𝑆𝑢 ⊆ 𝐴 of size |𝑆𝑢 | ≤ 𝑘. A secret key
for 𝑎𝑖 consists of secret keys for all 𝑢 ∈ 𝑈 where 𝑎𝑖 ∈ 𝑆𝑢. A 𝑘-CNF policy 𝜑 (𝑥1, . . . , 𝑥𝑛) = (cid:211)𝑖 ∈ [𝑡 ] 𝜑𝑖 (𝑥1, . . . , 𝑥𝑛) where
each clause 𝜑𝑖 depends on a set 𝑇𝑖 ⊆ 𝐴 of at most 𝑘 variables corresponds to a subset policy for the set {𝑢𝑇1, . . . , 𝑢𝑇𝑡 }.
In the multi-authority setting, different authorities own the different attributes 𝑎1, . . . , 𝑎𝑛. To implement 𝑘-CNF
policies as subset policies via the above transformation, we require a multi-authority ABE scheme that supports subset
policies where the basic attributes are combinations of attributes from different authorities. This conflicts with the
requirement that authorities be independent in the multi-authority setting. It is an interesting question to construct a
multi-authority ABE scheme capable of supporting 𝑘-CNF formulas from one that supports subset policies.

3.2 Lattice Preliminaries
Throughout this work, we always use the ℓ∞ norm for vectors and matrices. Specifically, for a vector u, we write
(cid:107)u(cid:107) := max𝑖 |𝑥𝑖 |, and for a matrix A, we write (cid:107)A(cid:107) = max𝑖,𝑗
to
denote the 𝑘-by-𝑘 identity matrix.

(cid:12)
(cid:12). For a dimension 𝑘 ∈ N, we write I𝑘 ∈ Z𝑘×𝑘

(cid:12)
(cid:12)𝐴𝑖,𝑗

𝑞

Discrete Gaussians. We write 𝐷Z,𝜒 to denote the (centered) discrete Gaussian distribution over Z with parameter
𝜒 ∈ R+. For a matrix A ∈ Z𝑛×𝑡
𝜒 (v) to denote a random variable x ← 𝐷𝑚
Z,𝜒
conditioned on Ax = v mod 𝑞. We extend A−1
to each column of the input. Throughout
𝑠
this work, we will use the following standard tail bound on Gaussian distributions:

to matrices by applying A−1
𝑠

, and a vector v ∈ Z𝑛

𝑞 , we write A−1

𝑞

Fact 3.8 (Gaussian Tail Bound). Let 𝜆 be a security parameter and 𝑠 = 𝑠 (𝜆) be a Gaussian width parameter. Then, for
all polynomials 𝑛 = 𝑛(𝜆), there exists a negligible function negl(𝜆) such that for all 𝜆 ∈ N,

Pr (cid:2)(cid:107)v(cid:107) >

√

𝜆𝑠 : v ← 𝐷𝑛
Z,𝑠

(cid:3) = negl(𝜆).

Assumption 3.9 (Learning with Errors [Reg05]). Let 𝜆 be a security parameter and let 𝑛 = 𝑛(𝜆), 𝑚 = 𝑚(𝜆), 𝑞 = 𝑞(𝜆),
r← Z𝑛×𝑚
𝜒 = 𝜒 (𝜆) be integers. Then, the decisional learning with errors assumption LWE𝑛,𝑚,𝑞,𝜒 states that for A
,
𝑞
r← Z𝑛
s

𝑞 , e ← 𝐷𝑚

r← Z𝑚
𝑞 ,

Z,𝜒 , and u

(A, sTA + eT)

𝑐
≈ (A, u).

10

The gadget matrix. We recall the definition of the gadget matrix [MP12]. For positive integers 𝑛, 𝑞 ∈ N, let
be the gadget matrix where gT = [1, 2, . . . , 2log 𝑞−1] and 𝑚 = 𝑛 (cid:100)log 𝑞(cid:101). The inverse function
G𝑛 = I𝑛 ⊗ gT ∈ Z𝑛×𝑚
G−1
expands each entry 𝑥 ∈ Z𝑞 into a column of size (cid:100)log 𝑞(cid:101) consisting of the bits in the binary
representation of 𝑥. By construction, for every matrix A ∈ Z𝑛×𝑡
𝑛 (A) = A mod 𝑞. When the
lattice dimension 𝑛 is clear, we will omit the subscript and simply write G and G−1(·) to denote G𝑛 and G−1

, it follows that G𝑛 · G−1

𝑞
𝑞 → Z𝑚×𝑡

𝑛 : Z𝑛×𝑡

𝑛 (·).

𝑞

𝑞

Lattice trapdoors.
description below follows many of the notational conventions from [BTVW17].

In this work, we use the gadget trapdoors introduced by Micciancio and Peikert [MP12]. Our

Theorem 3.10 (Lattice Trapdoors [Ajt96, GPV08, ABB10b, ABB10a, CHKP10, MP12]). Let 𝑛, 𝑚, 𝑞 be lattice parameters.
Then there exist efficient algorithms (TrapGen, SamplePre) with the following syntax:

• TrapGen(1𝑛, 𝑞, 𝑚) → (A, tdA): On input the lattice dimension 𝑛, the modulus 𝑞, the number of samples 𝑚, the
𝑞

trapdoor-generation algorithm outputs a matrix A ∈ Z𝑛×𝑚

together with a trapdoor tdA.

• SamplePre(A, tdA, v, 𝑠) → u: On input a matrix A, a trapdoor tdA, a target vector v, and a Gaussian width

parameter 𝑠, the preimage-sampling algorithm outputs a vector u.

Moreover, there exists a polynomial 𝑚0 = 𝑚0(𝑛, 𝑞) = 𝑂 (𝑛 log 𝑞) such that for all 𝑚 ≥ 𝑚0, the above algorithms satisfy
the following properties:

• Trapdoor distribution: The matrix A output by TrapGen(1𝑛, 𝑞, 𝑚) is statistically close to uniform. Specifically,

if (A, tdA) ← TrapGen(1𝑛, 𝑞, 𝑚) and A(cid:48) r← Z𝑛×𝑚

𝑞

, then Δ(A, A(cid:48)) ≤ 2−𝑛.

• Trapdoor quality: The trapdoor tdA output by TrapGen(1𝑛, 𝑞, 𝑚) is a 𝜏-trapdoor where 𝜏 = 𝑂 (cid:0)(cid:112)𝑛 log 𝑞 log 𝑛(cid:1).

We refer to the parameter 𝜏 as the quality of the trapdoor.

• Preimage sampling: Suppose tdA is a 𝜏-trapdoor for A. Then, for all 𝑠 ≥ 𝜏 · 𝜔 ((cid:112)log 𝑛) and all target vectors

v ∈ Z𝑛

𝑞 , the statistical distance between the following distributions is at most 2−𝑛:

{u ← SamplePre(A, tdA, v, 𝑠)}

𝑎𝑛𝑑

{u ← A−1

𝑠 (v)}.

In this work, we will work with the gadget trapdoors introduced by Micciancio and Peik-
Gadget trapdoors.
ert [MP12]. We recall the key properties of gadget trapdoors from [MP12] and then state a direct corollary that we
will use in this work (Corollary 3.12).

Theorem 3.11 (Gadget Trapdoors [MP12]). The gadget matrix G ∈ Z𝑛×𝑚
has a public 𝜏-trapdoor tdG where 𝜏 = 𝑂 (1).
In addition, if AR = HG where A ∈ Z𝑛×𝑚(cid:48)
is invertible, then tdA = (R, H)
can be used as a 𝜏-trapdoor (by extending SamplePre from Theorem 3.10 accordingly) for A where 𝜏 = 𝑠1(R) and
𝑠1(R) ≤

𝑞
, 𝑚 = 𝑛 (cid:100)log 𝑞(cid:101), and H ∈ Z𝑛×𝑛

𝑚𝑚(cid:48)(cid:107)R(cid:107) denotes the largest singular value of R.

, R ∈ Z𝑚(cid:48)×𝑚

√

𝑞

𝑞

𝑞

Corollary 3.12 (Gadget Trapdoors). Let H ∈ Z𝑘×𝑡
AR = H ⊗ G. Let A ∈ Z𝑘𝑛×𝑚(cid:48)
𝑘𝑚𝑚(cid:48) · 𝑚𝑡 (cid:107)R(cid:107).
where 𝜏 ≤

and R ∈ Z𝑚(cid:48)×𝑚𝑡

√

𝑞

𝑞

be a full rank matrix where 𝑘 ≤ 𝑡 (i.e., H has full row rank). Suppose
𝑞
with 𝑚 = 𝑛 (cid:100)log 𝑞(cid:101). Then, tdA = (R, H) can be used as a 𝜏-trapdoor for A

Proof. We can write H ⊗ G = (H ⊗ I𝑛)(I𝑡 ⊗ G) = (H ⊗ I𝑛)G𝑛𝑡 . Since H is full rank (with 𝑘 ≤ 𝑡), there exists a matrix
𝑛𝑡 ((H∗ ⊗ I𝑛)G𝑘𝑛) ∈ Z𝑚(cid:48)×𝑘𝑚
H∗ ∈ Z𝑡 ×𝑘
.
Now, we can write

such that HH∗ = I𝑘 . Correspondingly, (H ⊗ I𝑛)(H∗ ⊗ I𝑛) = I𝑘𝑛. Let ¯R = RG−1

𝑞

𝑞

𝑛𝑡 ((H∗ ⊗ I𝑛)G𝑘𝑛) = G𝑘𝑛,
and so ¯R is a trapdoor for A (Theorem 3.11). Moreover, (cid:107) ¯R(cid:107) ≤ 𝑚𝑡 (cid:107)R(cid:107), and the claim follows.

𝑛𝑡 ((H∗ ⊗ I𝑛)G𝑘𝑛) = (H ⊗ I𝑛)G𝑛𝑡 G−1

A ¯R = ARG−1

(cid:3)

11

Preimage sampling. We will also use the following property of discrete Gaussian distributions which follows
from [GPV08]:

Lemma 3.13 (Preimage Sampling [GPV08, adapted]). Let 𝑛, 𝑚, 𝑞 be lattice parameters. There exists polynomials
𝑚0(𝑛, 𝑞) = 𝑂 (𝑛 log 𝑞) and 𝜒0(𝑛, 𝑞) = (cid:112)𝑛 log 𝑞 ·𝜔 ((cid:112)log 𝑛) such that for all 𝑚 ≥ 𝑚0(𝑛, 𝑞) and 𝜒 ≥ 𝜒0(𝑛, 𝑞), the statistical
distance between the following distributions is negl(𝑛):

(cid:8)(A, x, Ax) : A

r← Z𝑛×𝑚
𝑞

, x ← 𝐷𝑚
Z,𝜒

(cid:9) and (cid:8)(A, x, y) : A

r← Z𝑛×𝑚
𝑞

, y

r← Z𝑛

𝑞, x ← A−1

𝜒 (y)(cid:9).

Lemma 3.14 (Leftover Hash Lemma [ABB10a]). Let 𝑛, 𝑚, 𝑞 be lattice parameters where 𝑞 > 2 is prime. There exists a
polynomial 𝑚0(𝑛, 𝑞) = 𝑂 (𝑛 log 𝑞) such that for all 𝑚 ≥ 𝑚0(𝑛, 𝑞), all vectors e ∈ Z𝑚
𝑞 , and all polynomials 𝑘 = 𝑘 (𝑛), the
statistical distance between the following distributions is negl(𝑛):

{(A, AR, eTR) : A

r← Z𝑛×𝑚
𝑞

, R

r← {−1, 1}𝑚×𝑘 }

and

{(A, B, eTR) : A

r← Z𝑛×𝑚
𝑞

, B

r← Z𝑛×𝑘
𝑞

, R

r← {−1, 1}𝑚×𝑘 }.

(3.1)

Smudging lemma. We will also use the following standard smudging lemma (see [BDE+18] for a proof):

Lemma 3.15 (Smudging Lemma). Let 𝜆 be a security parameter. Take any 𝑒 ∈ Z where |𝑒 | ≤ 𝐵. Suppose 𝜒 ≥ 𝐵 · 𝜆𝜔 (1) .
Then, the statistical distance between the distributions (cid:8)𝑧 : 𝑧 ← 𝐷Z,𝜒 (cid:9) and (cid:8)𝑧 + 𝑒 : 𝑧 ← 𝐷Z,𝜒 (cid:9) is negl(𝜆).

The evasive LWE assumption. We now state a variant of the evasive LWE assumption introduced by Wee [Wee22]
and Tsabury [Tsa22]. We compare our formulation with the original version by Wee in Remark 3.18.

Assumption 3.16 (Evasive LWE). Let 𝜆 be a security parameter, and let 𝑛 = 𝑛(𝜆), 𝑚 = 𝑚(𝜆), 𝑞 = 𝑞(𝜆), 𝜒 = 𝜒 (𝜆),
𝑠 = 𝑠 (𝜆) with 𝑠 ≥ 𝑂 ((cid:112)𝑚 log 𝑞). Let Samp be an algorithm that takes the security parameter 1𝜆 as input and outputs
a matrix B ∈ Z𝑛ℓ×𝑚(cid:48)
, and auxiliary information aux ∈ {0, 1}∗.
Then, for adversaries A0 and A1, we define advantage functions

, a set of ℓ target matrices P1 ∈ Z𝑛×𝑁1

, . . . , Pℓ ∈ Z𝑛×𝑁ℓ

𝑞

𝑞

𝑞

Adv(pre)

A0

Adv(post)

A1

where

(𝜆) (cid:66) (cid:12)

(cid:12) Pr (cid:2)A0({(A𝑖, sT

(𝜆) (cid:66) (cid:12)

(cid:12) Pr (cid:2)A1({(A𝑖, sT

𝑖 A𝑖 + eT
− Pr (cid:2)A0({(A𝑖, uT
𝑖 A𝑖 + eT
− Pr (cid:2)A1({(A𝑖, uT

1,𝑖 )}𝑖 ∈ [ℓ ], B, sTB + eT
1,𝑖 )}𝑖 ∈ [ℓ ], B, uT
2, {uT
1,𝑖 )}𝑖 ∈ [ℓ ], B, sTB + eT
1,𝑖 )}𝑖 ∈ [ℓ ], B, uT

3,𝑖 }𝑖 ∈ [ℓ ], aux) = 1(cid:3)

2, {sT
𝑖 P𝑖 + eT
3,𝑖 }𝑖 ∈ [ℓ ], aux) = 1(cid:3)(cid:12)
(cid:12)
2, {K𝑖 }𝑖 ∈ [ℓ ], aux) = 1(cid:3)

2, {K𝑖 }𝑖 ∈ [ℓ ], aux) = 1(cid:3)(cid:12)
(cid:12),

(B, P1, . . . , Pℓ, aux) ← Samp(1𝜆) ,
r← Z𝑛×𝑚
A1, . . . , Aℓ
,
𝑞
r← Z𝑛
s1, . . . , sℓ
𝑞 , sT ← [sT
r← Z𝑚
𝑞 , e1,𝑖 ← 𝐷𝑚
Z,𝜒 ∀𝑖 ∈ [ℓ],
u1,𝑖
r← Z𝑚(cid:48)
𝑞 , e2 ← 𝐷𝑚(cid:48)
Z,𝜒,
u2
r← Z𝑁𝑖
𝑞 , e3,𝑖 ← 𝐷 𝑁𝑖
u3,𝑖
K𝑖 ← (A𝑖 )−1
𝑠

Z,𝜒 ∀𝑖 ∈ [ℓ],

(P𝑖 ) ∀𝑖 ∈ [ℓ].

1 | · · · | sT

ℓ ] ∈ Z𝑛ℓ
𝑞 ,

We say that the evasive LWE assumption holds if for every efficient sampler Samp and every efficient adversary A1,
there exists an efficient algorithm A0, polynomial poly(·), and negligible function negl(·) such that for all 𝜆 ∈ N,

Adv(pre)

A0

(𝜆) ≥ Adv(post)

A1

(𝜆)/poly(𝜆) − negl(𝜆).

Remark 3.17 (Auxiliary Input Distribution). As in [Wee22], we only require that the assumption holds for samplers
where aux additionally contains all of the coin tosses used by Samp (i.e., public-coin samplers). This avoids obfuscation-
based counter-examples where aux contains an obfuscation of a program related to a trapdoor for matrix B or P𝑖 .
This is a weaker assumption compared to the evasive LWE assumptions needed to realize witness encryption (which
rely on security of evasive LWE to hold for private-coin samplers) [Tsa22, VWW22].

12

Remark 3.18 (Comparison with [Wee22]). The original formulation of the evasive LWE assumption by Wee [Wee22]
corresponds to the special case where ℓ = 1 (i.e., there is just a single matrix A1 and single target P1). When
constructing multi-authority ABE, we rely on multiple independent matrices A1, . . . , Aℓ (one associated with each
authority). It is an interesting question to reduce Assumption 3.16 to the simpler setting of ℓ = 1. We note that the
justification given in [Wee22] for evasive LWE are equally applicable to this setting.

4 Generalized Related-Trapdoor LWE Assumption

In this section, we introduce a generalized variant of the related-trapdoor robust LWE assumption of Brakerski and
Vaikuntanathan [BV22] and then show that its hardness can be based on the standard LWE assumption (Theorem 4.2).
As described in Section 2, the generalized related-trapdoor LWE assumption essentially asserts that given a vector
u ∈ {0, 1}𝐿, an LWE sample with respect to (u ⊗ I𝑛)B is pseudorandom (where B ∈ Z𝑛×𝑚𝐿
) given an oracle that takes
as input (M, t) and outputs (M ⊗ I𝑛)B)−1(t) whenever ¯M = (cid:2) M
is full rank. The original formulation
uT
of the related trapdoor assumption in [BV22] (for the setting of single-authority ciphertext-policy ABE) considered
the special case where the matrix M ∈ Z1×𝐿
is a row vector. Here, we consider the case where M can be an arbitrary
matrix. This generalization will be useful for distributing the setup in an ABE scheme to obtain a multi-authority
ABE (see Section 5).

(cid:3) ∈ Z(𝑘+1)×𝐿
𝑞

𝑞

𝑞

A similar approach is also implicit in the ciphertext-policy ABE scheme by Datta et al. [DKW21a]. Their approach
relied on noise smudging to simulate the preimage-sampling oracle, and as such, security relied on a super-polynomial
modulus. In this work, we abstract out the core technique through the related-trapdoor LWE assumption and then
show a direct reduction to LWE without relying on noise smudging. This allows us to base security on LWE with a
polynomial modulus.

Assumption 4.1 (Generalized Related-Trapdoor LWE). Let 𝜆 ∈ N be a security parameter, and 𝑛 = 𝑛(𝜆), 𝑚 = 𝑚(𝜆),
ˆ𝑚 = ˆ𝑚(𝜆), and 𝜒 = 𝜒 (𝜆) be lattice parameters. Let 𝑞 = 𝑞(𝜆) be a prime modulus. Let 𝐿 = 𝐿(𝜆) be a length parameter.
For a bit 𝑏 ∈ {0, 1}, we define the related-trapdoor LWE game between a challenger and an adversary A:

1. The adversary A starts by choosing a non-zero vector u ∈ {0, 1}𝐿.
r← Z𝑛𝐿× ˆ𝑚 (2𝐿−1)

2. The challenger samples matrices A

r← Z𝑛×𝑚
𝑞

and B

𝑞

and constructs the challenge as follows:

• If 𝑏 = 0, the challenger samples s

r← Z𝑛

𝑞 , R

r← {−1, 1} ˆ𝑚𝐿× ˆ𝑚 (𝐿−1) , e ← 𝐷𝑚

Z,𝜒 , ˆe0 ← 𝐷 ˆ𝑚𝐿

Z,𝜒 , ˆeT ← ˆeT

0 [I ˆ𝑚𝐿 | R] ∈

Z ˆ𝑚 (2𝐿−1)
𝑞

, and gives (cid:0)A, B, sTA + eT, sT(uT ⊗ I𝑛)B + ˆeT(cid:1) to A.

• If 𝑏 = 1, the challenger samples v

r← Z𝑚

𝑞 , ˆv

r← Z ˆ𝑚 (2𝐿−1)
𝑞

and gives (A, B, vT, ˆvT) to A.

3. Adversary A can now make queries of the form (M, t) where M ∈ Z𝑘×𝐿

𝑞 where 𝑘 < 𝐿 and t ∈ Z𝑘𝑛
𝑞 .

• Define the matrix ¯M = (cid:2) M
uT
• If t is not in the column span of (M ⊗ I𝑛)B, then the challenger also replies with ⊥.
• Otherwise, it samples and replies with y ← ((M ⊗ I𝑛)B)−1

(cid:3). If ¯M is not full rank (over Z𝑞), the challenger replies with ⊥.

𝜒 (t). Namely, y ∈ Z𝑚 (2𝐿−1)

𝑞

is sampled from the

distribution 𝐷𝑚 (2𝐿−1)

Z,𝜒

conditioned on (M ⊗ I𝑛)By = t.

4. At the end of the game, algorithm A outputs a bit 𝑏 (cid:48) ∈ {0, 1}, which is also the output of the experiment.

We say that the RTLWE𝑛,𝑚, ˆ𝑚,𝑞,𝜒,𝐿 assumption holds if for all efficient adversaries A, there exists a negligible function
negl(·) such that for all 𝜆 ∈ N, |Pr[𝑏 (cid:48) = 1 | 𝑏 = 0] − Pr[𝑏 (cid:48) = 1 | 𝑏 = 1] | = negl(𝜆) in the above security game.

Theorem 4.2 (Generalized Related-Trapdoor LWE). Let 𝜆 be a security parameter, and let 𝑛 = 𝑛(𝜆), 𝑞 = 𝑞(𝜆),
𝑚 = 𝑚(𝜆), ˆ𝑚 = ˆ𝑚(𝜆), and 𝜒 = 𝜒 (𝜆) be lattice parameters. Suppose that 𝑞 > 2 is a prime and 𝜒 > 2 ˆ𝑚2𝐿2 · 𝜔 ((cid:112)log 𝑛).
Then, there exists a fixed polynomial 𝑚0(𝑛, 𝑞) = 𝑂 (𝑛 log 𝑞) such that for all ˆ𝑚 > 𝑚0(𝑛, 𝑞) and under the LWE𝑛,𝑚+ ˆ𝑚𝐿,𝑞,𝜒
assumption, the RTLWE𝑛,𝑚, ˆ𝑚,𝑞,𝜒,𝐿 assumption holds.

13

Proof. Throughout the analysis, we use the fact that since 𝑞 is prime, Z𝑞 is a field and Z𝐿
notions like “rank” are well-defined). We start by defining a sequence of hybrid experiments:

𝑞 is a vector space (where

• Hyb0: This is the real experiment with bit 𝑏 = 0.

• Hyb1: Same as Hyb0 except the challenger changes how it constructs B in the challenge:

– First, since u ≠ 0, its kernel has dimension 𝐿 − 1. Let U⊥ ∈ Z𝐿×(𝐿−1)

be a full-rank matrix where uTU⊥ = 0
(i.e., the columns of U⊥ form a basis for the kernel of uT). In the description here and in the proof,
we assume that U⊥ is computed from uT using an efficient and deterministic algorithm (e.g., Gaussian
elimination).

𝑞

– The challenger samples ˆA
.

Z𝑛𝐿× ˆ𝑚 (2𝐿−1)
𝑞

r← Z𝑛𝐿× ˆ𝑚𝐿
𝑞

and R

r← {−1, 1} ˆ𝑚𝐿× ˆ𝑚 (𝐿−1) , and sets B ← [ ˆA | ˆAR + U⊥ ⊗ G] ∈

Note that the challenger uses the same inefficient procedure for answering oracle queries (M, t) as in Hyb0.
Namely, when [MT | u] is full rank and t is in the image of ((M ⊗ I𝑛)B), it samples y ← ((M ⊗ I𝑛)B)−1
𝜒 (t),
which only depends on M, B, and t.

• Hyb2: Same as Hyb1, except the challenger changes how it samples ˆA ∈ Z𝑛𝐿× ˆ𝑚𝐿

𝑞

queries:

and how it responds to oracle

– Since u ∈ {0, 1}𝐿 and u ≠ 0, let 𝑖 ∈ [𝐿] be the smallest index where 𝑢𝑖 = 1. For all 𝑗 ≠ 𝑖, the challenger

samples ˆA𝑗

r← Z𝑛× ˆ𝑚𝐿
𝑞

. Next, it samples D

r← Z𝑛× ˆ𝑚𝐿
𝑞

and sets ˆA𝑖 = D − (cid:205)𝑗≠𝑖 𝑢 𝑗

ˆA𝑗 . It sets

ˆA =

ˆA1
...
ˆA𝐿

















∈ Z𝑛𝐿× ˆ𝑚𝐿
𝑞

.

In this experiment, (uT ⊗ I𝑛) ˆA = D and since uTU⊥ = 0,

(uT ⊗ I𝑛)B = (uT ⊗ I𝑛) [ ˆA | ˆAR + U⊥ ⊗ G] = [D | DR + uTU⊥ ⊗ G] = [D | DR].

The challenge in this experiments can thus be written as (cid:0)A, B, sTA + eT, (sTD + ˆeT
and ˆe0 ← 𝐷 ˆ𝑚𝐿
Z,𝜒 .

0) [I ˆ𝑚𝐿 | R](cid:1), where s

(4.1)

r← Z𝑛
𝑞

– When answering oracle queries (M, t) where ¯M = (cid:2) M
uT

challenger computes

(cid:3) is full rank and t is in the image of (M ⊗ I𝑛)B, the

(cid:20)

td =

(cid:21)

−R
I ˆ𝑚 (𝐿−1)

∈ Z ˆ𝑚 (2𝐿−1)× ˆ𝑚 (𝐿−1)

𝑞

(4.2)

and samples y ← SamplePre((M ⊗ I𝑛)B, td, t, 𝜒) (cf. Theorem 3.10 and Corollary 3.12).

• Hyb3: Same as Hyb2 except the challenger sets the challenge as (A, B, vT, ˆvT) where v

where ˆz

r← Z ˆ𝑚𝐿
𝑞 .

r← Z𝑚

𝑞 and ˆv ← ˆzT [I ˆ𝑚𝐿 | R]

• Hyb4: Same as Hyb3 except the challenge reverts to sampling ˆA

r← Z𝑛𝐿× ˆ𝑚𝐿
𝑞

. When answering oracle queries
(cid:3) is full rank and t is in the image of (M ⊗ I𝑛)B, the challenger reverts to sampling
𝜒 (t) inefficiently. In particular, y here can be sampled given only M, B, and t (without

(M, t) where ¯M = (cid:2) M
uT
y ← ((M ⊗ I𝑛)B)−1
knowledge of R).

• Hyb5: Same as Hyb4 except the challenger samples B

challenger ciphertext. This is the real experiment with bit 𝑏 = 1.

r← Z𝑛𝐿× ˆ𝑚 (2𝐿−1)

𝑞

and ˆv

r← Z ˆ𝑚 (2𝐿−1)
𝑞

when constructing the

For an adversary A, we write Hyb𝑖 (A) to denote the output of Hyb𝑖 with adversary A. We now show that each
adjacent pair of hybrid experiments is computationally indistinguishable.

14

Lemma 4.3. There exists a fixed polynomial 𝑚0(𝑛, 𝑞) = 𝑂 (𝑛 log 𝑞) such that for all ˆ𝑚 > 𝑚0(𝑛, 𝑞) and all adversaries
A, Hyb0(A)

𝑠
≈ Hyb1(A).

Proof. Suppose there exists an adversary A that distinguishes between Hyb0 and Hyb1 with non-negligible probability
𝜀. We use A to construct an adversary B that can distinguish between the distributions in Eq. (3.1):

• Algorithm B samples ˆeT
0

r← Z ˆ𝑚𝐿
𝑞

and gives the dimension 𝑘 = ˆ𝑚(𝐿 − 1) and error vector ˆe0 to its challenger.

• Algorithm B receives a challenge (D0, D1, u) where D0 ∈ Z𝑛𝐿× ˆ𝑚𝐿

𝑞

B computes B ← [D0 | D1 + U⊥ ⊗ G] and ˆeT ← [ˆeT

0 | u].

, D1 ∈ Z𝑛𝐿× ˆ𝑚 (2𝐿−1)

𝑞

, and u ∈ Z ˆ𝑚𝐿

𝑞 , algorithm

• Algorithm B constructs the remaining elements in the challenge exactly as in Hyb0 and Hyb1. Likewise, it
responds to the oracle queries using the same procedure as in Hyb0 and Hyb1. In particular, all of the other
components are independent of R.

• At the end of the experiment, algorithm B outputs whatever A outputs.

We take 𝑚0 to be the polynomial from Lemma 3.14. Then, if D0, D1 are uniform and u = ˆeT
then B perfectly simulates the first distribution in Eq. (3.1) for A. Alternatively, if D1 = D0R and u = ˆeT
perfectly simulates the second distribution in Eq. (3.1). The claim holds.

r← {−1, 1} ˆ𝑚𝐿× ˆ𝑚 (𝐿−1) ,
0R, then B
(cid:3)

0R for R

Lemma 4.4. Suppose 𝜒 ≥ 2 ˆ𝑚2𝐿2 · 𝜔 ((cid:112)log 𝑛). Then, for all adversaries A, Hyb1(A)
in both experiments (in Hyb2, all of the blocks ˆA𝑗 for 𝑗 ≠ 𝑖
Proof. First, the distribution of ˆA is uniform over Z𝑛𝐿× ˆ𝑚𝐿
and D are independent and uniform over Z𝑛× ˆ𝑚𝐿
). Consider now the response to an oracle query (M, t). If [MT | u]
is not full rank or if t is not in the image of (M ⊗ I𝑛)B, then the challenger’s response in both experiments is ⊥.
Otherwise, the following holds:

𝑠
≈ Hyb2(A).

𝑞

𝑞

• Suppose M ∈ Z𝑘×𝐿

𝑞 such that
(cid:3) [V | v] = I𝑘+1, and in particular, that MV = I𝑘 and uTV = 0. Thus, V ∈ span(U⊥) and so, there exists

. Since 𝑘 + 1 ≤ 𝐿, there exists [V | v] ∈ Z𝐿×(𝑘+1)

where V ∈ Z𝐿×𝑘

and v ∈ Z𝐿

𝑞

𝑞

𝑞

such that MU⊥V(cid:48) = I𝑘 . Equivalently, the matrix MU⊥ ∈ Z𝑘×(𝐿−1)

𝑞

is full rank. Then

(cid:2) M
uT
V(cid:48) ∈ Z(𝐿−1)×𝑘
𝑞

(cid:20)

(M ⊗ I𝑛)B

−R
I ˆ𝑚 (𝐿−1)
(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)
(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)
(cid:123)(cid:122)
¯R

(cid:124)

(cid:125)

(cid:21)

= (M ⊗ I𝑛) [ ˆA | ˆAR + U⊥ ⊗ G]

(cid:21)

(cid:20)

−R
I ˆ𝑚 (𝐿−1)

= MU⊥ ⊗ G.

(4.3)

By construction, ¯R ∈ {−1, 1} ˆ𝑚 (2𝐿−1)× ˆ𝑚 (𝐿−1) .

• Since MU⊥ is full rank and (M ⊗ I𝑛)B ¯R = MU⊥ ⊗ G, we appeal to Corollary 3.12 to conclude that td = ( ¯R, MU⊥)

is a 𝜏-trapdoor for (M ⊗ I𝑛)B with 𝜏 ≤ (cid:112)𝑘 ˆ𝑚2(2𝐿 − 1) ˆ𝑚(𝐿 − 1) < 2 ˆ𝑚2𝐿2 since 𝑘 < 𝐿.

• Since 𝜒 > 2 ˆ𝑚2𝐿2 · 𝜔 ((cid:112)log 𝑛) > 𝜏 · 𝜔 ((cid:112)log 𝑛), the distributions

{y ← SamplePre((M ⊗ I𝑛)B, td, t, 𝜒)}

𝑎𝑛𝑑

{y ← ((M ⊗ I𝑛)B)−1

𝜒 (t)}.

are statistically close by Theorem 3.10.

The claim now follows by a standard hybrid argument over the number of queries the adversary makes.

(cid:3)

Lemma 4.5. Under the LWE𝑛,𝑚𝐿,𝑞,𝜒 assumption, for all efficient adversaries A, it follows that Hyb2(A)

𝑐
≈ Hyb3(A).

Proof. Suppose there exists an efficient adversary A that is able to distinguish Hyb2 from Hyb3 with non-negligible
advantage 𝜀. We use A to construct an adversary B for the LWE𝑛,𝑚𝐿,𝑞,𝜒 assumption:
1. Algorithm B receives an LWE challenge (cid:0)[A | D], [zT | ˆzT](cid:1) where A ∈ Z𝑛×𝑚

𝑞 , and ˆz ∈ Z ˆ𝑚𝐿
𝑞 .

, D ∈ Z𝑛× ˆ𝑚𝐿

, z ∈ Z𝑚

𝑞

𝑞

15

2. Algorithm B starts running A. Algorithm A starts by choosing a non-zero vector u ∈ {0, 1}𝐿. Let 𝑖 ∈ [𝐿] be the
ˆA𝑗 .

and it computes ˆA𝑖 ← D − (cid:205)𝑗≠𝑖 𝑢 𝑗

smallest index where 𝑢𝑖 = 1. For 𝑗 ≠ 𝑖, algorithm A samples ˆA𝑗
Finally, set ˆA ← [ ˆAT
𝐿] T.

1 | · · · | ˆAT

r← Z𝑛× ˆ𝑚𝐿
𝑞

3. Algorithm B samples R

A.

r← {−1, 1} ˆ𝑚𝐿× ˆ𝑚 (𝐿−1) and sets B = [ ˆA | ˆAR + U⊥ ⊗ G]. It gives (A, B, zT, ˆzT [I ˆ𝑚𝐿 | R]) to

4. Whenever A makes an oracle query on input (M, t), algorithm B checks if (cid:2) M
uT

(cid:3) is full rank and that t is in the
column span of (M ⊗ I𝑛)B . If not, then algorithm B replies with ⊥. Otherwise, algorithm B constructs the
(cid:105) as in Eq. (4.2) and replies with y ← SamplePre((M ⊗ I𝑛)B, td, t, 𝜒).
trapdoor td =

(cid:104) −R
I ˆ𝑚 (𝐿−1)

5. At the end of the game, algorithm A outputs a bit 𝑏 ∈ {0, 1}, which algorithm B outputs as the output of the

experiment.

Algorithm B constructs ˆA exactly as prescribed in Hyb2 and Hyb3 and answers the oracle queries using the same
procedure in Hyb2 and Hyb3. From Eq. (4.1), in Hyb2 and Hyb3, we have that (uT ⊗ I𝑛)B = [D | DR]. It suffices to
consider the distribution of the challenge ciphertext:

• Suppose zT = sTA + eT and ˆzT = sTD + ˆeT

0 for some e ← 𝐷𝑚

Z,𝜒 and ˆe0 ← 𝐷 ˆ𝑚𝐿

Z,𝜒 . Then,

ˆzT [I ˆ𝑚𝐿 | R] = (sTD + ˆeT

0) [I ˆ𝑚𝐿 | R] = sT [D | DR] + ˆeT

0 [I ˆ𝑚𝐿 | R] = sT(uT ⊗ I𝑛)B + ˆeT

0 [I ˆ𝑚𝐿 | R],

which coincides with the challenge distribution in Hyb2.
r← Z ˆ𝑚𝐿

r← Z𝑚

• Suppose z

𝑞 and ˆz

𝑞 . This is precisely the challenge distribution in Hyb3.

Thus, depending on whether the LWE challenge is pseudorandom or uniform, algorithm B perfectly simulates either
Hyb2 or Hyb3 for A, and the claim follows.
(cid:3)
Lemma 4.6. Suppose 𝜒 ≥ 2 ˆ𝑚2𝐿2 · 𝜔 ((cid:112)log 𝑛). Then, for all adversaries A, Hyb3(A)
Proof. Follows by an identical argument as in the proof of Lemma 4.4.

𝑠
≈ Hyb4(A).

(cid:3)

Lemma 4.7. There exists a fixed polynomial 𝑚0(𝑛, 𝑞) = 𝑂 (𝑛 log 𝑞) such that for all ˆ𝑚 > 𝑚0 and all adversaries A,
Hyb4(A)

𝑠
≈ Hyb5(A).

Proof. The only difference between Hyb4 and Hyb5 is the distribution of B and ˆv. Notably, in both experiments, the
responses to the oracle queries depend only on M and B and not R (i.e., the challenger in both experiments samples
y ← ((M ⊗ I𝑛)B)−1

𝜒 (t) inefficiently). Consider the distribution of the challenge in the two experiments:

• In Hyb4, B = [ ˆA | ˆAR] + [0𝑛𝐿× ˆ𝑚𝐿 | U⊥ ⊗ G] and ˆv = [ˆzT | ˆzTR], with R
• In Hyb5, B and ˆv are both uniform.

r← {−1, 1} ˆ𝑚𝐿× ˆ𝑚 (2𝐿−1) .

In both cases, ˆA and ˆz are uniform. The claim now follows by applying Lemma 3.14 and considering the setting
A = [ ˆAT | ˆz] T ∈ Z(𝑛𝐿+1)× ˆ𝑚𝐿
. Note that here, we can set e arbitrarily (i.e., the claim follows by the vanilla leftover hash
(cid:3)
lemma without leakage).

𝑞

Combining Lemmas 4.3 to 4.7, the claim holds.

(cid:3)

16

5 Multi-Authority ABE from LWE in the Random Oracle Model

In this section, we describe our construction of multi-authority ABE for the family of subset policies in the random
oracle model. Our construction follows a similar structure as the multi-authority ABE scheme of Datta et al. [DKW21a]
except we provide a direct reduction to the (generalized) related trapdoor LWE problem (Section 4). Notably, this
allows us to base security on polynomial hardness of the plain LWE assumption with a polynomial modulus. The
previous construction of Datta et al. relied on LWE with a super-polynomial modulus-to-noise ratio.

Construction 5.1 (Multi-Authority ABE in the Random Oracle Model). Let 𝜆 be a security parameter, and 𝑛 = 𝑛(𝜆),
𝑚 = 𝑚(𝜆), 𝑞 = 𝑞(𝜆), and 𝜒 = 𝜒 (𝜆) be lattice parameters. Let 𝐿 = 𝐿(𝜆) be a bound on the number of attributes
associated with a ciphertext. Let GID = {0, 1}𝜆 be the set of user identifiers and AU = {0, 1}𝜆 be the set of authority
identifiers. The construction will rely on a hash function H : GID → Z𝑚 (2𝐿−1)
, which will be modeled as a random
oracle as follows:

𝑞

• For ease of exposition in the following description, we will start by assuming that the outputs of the random
oracle H are distributed according to a discrete Gaussian distribution. Specifically, on every input gid ∈ GID,
the output H(gid) is a sample from the distribution 𝐷𝑚 (2𝐿−1)
. In Section 5.1 and Remark 5.9, we show that
Z,𝜒
using inversion sampling, we can implement H using a standard random oracle H(cid:48) : GID → {0, 1}𝜆𝑚 (2𝐿−1) ,
where the outputs of H(cid:48)(gid) are distributed uniformly over {0, 1}𝜆𝑚 (2𝐿−1) as usual.

We construct a multi-authority ABE scheme for subset policies with message space M = {0, 1} as follows:

• GlobalSetup(1𝜆): Output the global parameters gp = (𝜆, 𝑛, 𝑚, 𝑞, 𝜒, 𝐿, H).
• AuthSetup(gp, aid): On input the global parameters gp and an authority identifier aid ∈ AU, sample
. Output the authority public key
𝑞 , and Baid

(Aaid, tdaid) ← TrapGen(1𝑛, 𝑞, 𝑚), paid
pkaid ← (Aaid, Baid, paid) and the authority secret key mskaid = tdaid.

r← Z𝑛×𝑚 (2𝐿−1)
𝑞

r← Z𝑛

• KeyGen(gp, msk, pk, gid): On input the global parameters gp = (𝜆, 𝑛, 𝑚, 𝑞, 𝜒, 𝐿, H), the master secret key
msk = td, the public key pk = (A, B, p), and the user identifier gid, the key-generation algorithm computes
r ← H(gid) ∈ Z𝑚 (2𝐿−1)

and uses td to sample u ← A−1

𝜒 (p + Br). It outputs skaid,gid = u.

𝑞

• Encrypt(gp, {pkaid}aid∈𝐴, 𝜇): On input the global parameters gp = (𝜆, 𝑛, 𝑚, 𝑞, 𝜒, 𝐿, H), a set of of public keys
pkaid = (Aaid, Baid, paid) associated with a set of authorities 𝐴, and the message 𝜇 ∈ {0, 1}, the encryption
r← Z𝑛
algorithm samples said
2 [I𝑚𝐿 | R], and
𝑒3 ← 𝐷Z,𝜒 for each aid ∈ 𝐴. It outputs the ciphertext

r← {0, 1}𝑚𝐿×𝑚 (𝐿−1) , ˆe2 ← 𝐷𝑚𝐿

𝑞 , e1,aid ← 𝐷𝑚

Z,𝜒 , and eT

2 ← ˆeT

Z,𝜒 , R

(cid:32)

(cid:110)

ct =

aidAaid + eT
sT

1,aid

(cid:111)

aid∈𝐴

, (cid:213)
aid∈𝐴

aidBaid + eT
sT

2 , (cid:213)
aid∈𝐴

aidpaid + 𝑒3 + 𝜇 · (cid:98)𝑞/2(cid:101)
sT

.

(cid:33)

• Decrypt(gp, {skaid,gid}aid∈𝐴, ct, gid): On input the global parameters gp = (𝜆, 𝑛, 𝑚, 𝑞, 𝜒, 𝐿, H), a set of secret
keys skaid,gid = uaid,gid associated with authorities aid ∈ 𝐴 and user identifier gid, and a ciphertext ct =
(cid:0){cT

2 , 𝑐3(cid:1), the decryption algorithm computes r ← H(gid) and outputs

}aid∈𝐴 , cT

1,aid

(cid:36) 2
𝑞

(cid:32)
𝑐3 + cT

2r −

·

(cid:213)

aid∈𝐴

1,aiduaid,gid mod 𝑞
cT

(cid:33)(cid:39)

.

Theorem 5.2 (Correctness). Suppose the conditions of Theorem 3.10 and Lemma 3.13 hold (i.e., 𝑚 ≥ 𝑚0 (𝑛, 𝑞) = 𝑂 (𝑛 log 𝑞)
and 𝜒 > 𝜒0(𝑛, 𝑞) = (cid:112)𝑛 log 𝑞 · 𝜔 ((cid:112)log 𝑛)). Then, there exists a polynomial 𝑞0 = 𝑂 (𝜆𝜒 2𝑚2𝐿2) such that for all 𝑞 > 𝑞0,
Construction 5.1 is correct.

Proof. Take any message 𝜇 ∈ {0, 1}, an identifier gid ∈ GID, and set of authorities 𝐴 ⊆ AU. Sample the
global parameters gp ← GlobalSetup(1𝜆), the authority keys (pkaid
, mskaid) ← AuthSetup(gp, aid), the secret
keys skaid,gid ← KeyGen(gp, mskaid, gid), and the ciphertext ct ← Encrypt(gp, {pkaid}aid∈𝐴, 𝜇). We now expand the
various components appearing in the computation of Decrypt(gp, {skaid,gid}aid∈𝐴, ct, gid):

17

• The global parameters gp = (𝜆, 𝑛, 𝑚, 𝑞, 𝜒, 𝐿, H) consists of the lattice parameter and the description of a hash

function H : GID → Z𝑚 (2𝐿−1)

𝑞

.

• The ciphertext ct = (cid:0)(cid:8)cT

1,aid

(cid:9)

aid∈𝐴

, cT

2, 𝑐3(cid:1) where

1,aid = sT
cT

aidAaid + eT

1,aid

,

cT
2 =

(cid:213)

aid∈𝐴

aidBaid + eT
sT
2

,

𝑐3 =

(cid:213)

aid∈𝐴

aidpaid + 𝑒3 + 𝜇 · (cid:98)𝑞/2(cid:101) ,
sT

and (Aaid, Baid, paid) is the public key associated with authority aid.

• The secret key skaid,gid = uaid,gid ← (Aaid)−1

and independent of Baidr, the marginal distribution of uaid,gid is statistically close to 𝐷𝑚
construction, r is sampled from 𝐷𝑚 (2𝐿−1)
√
(cid:107)r(cid:107) ≤ 𝐵 where 𝐵 =

𝜒 (paid + Baidr) and r ← H(gid). Since paid is uniform over Z𝑛
𝑞
Z,𝜒 by Lemma 3.13. By
. Then, by Fact 3.8, with overwhelming probability, (cid:107)uaid,gid (cid:107) ≤ 𝐵 and

𝜆𝜒.

Z,𝜒

• Then

1,aiduaid,gid = sT
cT

aidAaiduaid,gid + eT

1,aiduaid,gid = sT

aidpaid + sT

aidBaidr + eT

1,aiduaid,gid.

Then, the main decryption relation becomes

𝑐3 + cT

2r −

(cid:213)

aid∈𝐴

1,aiduaid,gid = 𝜇 · (cid:98)𝑞/2(cid:101) + 𝑒3 + eT
cT

2r −

(cid:213)

aid∈𝐴

1,aiduaid,gid.
eT

Decryption succeeds if the total error ˜𝑒 = 𝑒3 + eT

2r − (cid:205)

aid∈𝐴 eT

1,aiduaid,gid satisfies | ˜𝑒 | < (𝑞 − 1)/4.

• To bound the error ˜𝑒, we bound each of its components. By definition, eT
√

2 = ˆeT

𝜆𝜒 with overwhelming probability; in this case, (cid:107)eT

2 [I𝑚𝐿 | R] where ˆe2 ← 𝐷𝑚𝐿

Z,𝜒 and
2(cid:107) ≤ 𝐵𝑚𝐿. Thus, with

(cid:107)R(cid:107) = 1. By Fact 3.8, (cid:107) ˆe2(cid:107) ≤ 𝐵 =
overwhelming probability,

|𝑒3| ≤ 𝐵
2r(cid:107) ≤ 𝐵2𝑚2𝐿(2𝐿 − 1)

(cid:107)eT
1,aiduaid,gid (cid:107) ≤ 𝐵2𝑚

(cid:107)eT

Finally, we have that |𝐴| ≤ 𝐿, so we can now bound

| ˜𝑒 | < 𝐵 + 𝐵2𝑚2𝐿(2𝐿 − 1) + 𝐵2𝑚𝐿 = 𝑂 (𝐵2𝑚2𝐿2) = 𝑂 (𝜆𝜒 2𝑚2𝐿2).

(cid:3)

Theorem 5.3 (Static Security). Suppose the conditions of Theorem 3.10 and Lemma 3.13 hold (i.e., 𝑚 ≥ 𝑚0(𝑛, 𝑞) =
𝑂 (𝑛 log 𝑞) and 𝜒 > 𝜒0(𝑛, 𝑞) = (cid:112)𝑛 log 𝑞 · 𝜔 ((cid:112)log 𝑛)). Then, under the RTLWE𝑛,𝐿𝑚+1,𝑚,𝑞,𝜒,𝐿 assumption and modeling
H : GID → Z𝑚 (2𝐿−1)
), Construction 5.1 is statically
secure.

as a random oracle (with outputs distributed according to 𝐷𝑚 (2𝐿−1)

Z,𝜒

𝑞

Proof. We begin by defining a sequence of hybrid experiments:

• Hyb(𝑏)
0

: This is the static security experiment where the challenger encrypts message 𝜇𝑏 (where 𝑏 ∈ {0, 1}).

Specifically, at the beginning of the game, the adversary outputs the following components:

– A set of corrupted authorities C ⊂ AU and their public keys pkaid = (Aaid, Baid, paid) for each aid ∈ C.
– A list of non-corrupted authorities N ⊆ AU.
– A list of secret-key queries Q = {(gid, 𝐴)} where each 𝐴 ⊂ N .
– A pair of challenge messages 𝜇0, 𝜇1 ∈ {0, 1} and a set of authorities 𝐴∗ ⊆ C ∪ N where |𝐴∗| ≤ 𝐿.

The challenger initializes an empty table T : GID → {0, 1}𝜆𝑚 (2𝐿−1) that it will use for answering random oracle
queries. The challenger then constructs the public keys, secret keys and the challenge ciphertext as follows:

18

– Public keys for non-corrupted authorities: For each aid ∈ N , the challenger samples (Aaid, tdaid) ←
and sets the public key to be pkaid = (Aaid, Baid, paid).
– Secret key queries: For each secret key query (gid, 𝐴) where 𝐴 ⊂ N , the challenger computes rgid ←

TrapGen(1𝑛, 𝑞, 𝑚), paid

r← Z𝑛×𝑚 (2𝐿−1)

𝑞 , and Baid

r← Z𝑛

𝑞

H(gid) and samples uaid,gid ← (Agid)−1

– Challenge ciphertext: The challenger samples said
r← {0, 1}𝑚𝐿×𝑚 (𝐿−1) , ˆe2 ← 𝐷𝑚𝐿

samples R
challenge ciphertext

𝜒 (paid + Baidrgid). It sets the secret key to skaid,gid = uaid,gid.
𝑞 and e1,aid ← 𝐷𝑚

r← Z𝑛
Z,𝜒 for each aid ∈ 𝐴∗. It also
2 [I𝑚𝐿 | R], and 𝑒3 ← 𝐷Z,𝜒 . Finally, it outputs the

Z,𝜒 , and eT

2 ← ˆeT

(cid:32)

(cid:110)

ct =

aidAaid + eT
sT

1,aid

(cid:111)

aid∈𝐴∗

, (cid:213)
aid∈𝐴∗

aidBaid + eT
sT

2 , (cid:213)
aid∈𝐴∗

aidpaid + 𝑒3 + 𝜇𝑏 · (cid:98)𝑞/2(cid:101)
sT

.

(cid:33)

– Random oracle queries: On input gid ∈ GID (either from the adversary or when processing a secret-
key query), the challenger checks whether there exists a mapping (gid ↦→ rgid) in T. If so, it replies with
rgid. Otherwise, it samples rgid ← 𝐷𝑚 (2𝐿−1)

, adds the mapping (gid ↦→ rgid) to T, and replies with rgid.

Z,𝜒

At the end of the game, the adversary outputs a bit 𝑏 (cid:48) ∈ {0, 1} which is the output of the experiment.

• Hyb(𝑏)
1

: Same as Hyb(𝑏)
0

the set of authorities associated with the challenge ciphertext and let 𝐴∗ ∩ N = {aid∗
defines the matrix

except the challenger changes how it constructs the secret keys. First, let 𝐴∗ ⊆ C ∪N be
ℓ }. The challenger

1, . . . , aid∗

B =

∈ Z𝑛𝐿×𝑚 (2𝐿−1)

𝑞

,

Baid∗
1...
Baid∗
ℓ
Brest





















𝑖

where Baid∗
Z𝑛 (𝐿−ℓ)×𝑚 (2𝐿−1)
𝑞
follows:

r← Z𝑛×𝑚 (2𝐿−1)

r←
is the matrix associated with part of the public key for authority aid∗
𝑞
consist of additional unused components. The challenger responds to the secret key queries as

𝑖 and Brest

– Public keys for non-corrupted authorities: For each aid∗

𝑞 , and sets the public key to be pkaid∗

r←
𝑖 ). In particular, the challenger
𝑖 anymore. For aid ∈ N ∉ 𝐴∗, the challenger samples the public keys as

, the challenger samples Aaid∗
, paid∗

𝑖 ∈ 𝐴∗
chal
, Baid∗

= (Aaid∗

𝑖

𝑖

𝑖

𝑖

and paid∗

r← Z𝑛
Z𝑛×𝑚
𝑞
does not sample a trapdoor for aid∗
in Hyb(𝑏)
0

.

𝑖

– Secret key queries: For each secret key query (gid, 𝐴) where 𝐴 ⊂ N , the challenger first partitions
𝐴 = 𝐴chal ∪ ¯𝐴chal ⊂ N where 𝐴chal ⊂ 𝐴∗ consists of the authorities appearing in the challenge ciphertext
and ¯𝐴chal = 𝐴 \ 𝐴chal consists of the authorities which do not appear in the challenge ciphertext. If
𝐴chal ≠ ∅, then the challenger proceeds as follows:
, . . . , aid∗

𝑗𝑘 } where 𝑗1, . . . , 𝑗𝑘 ∈ [ℓ]. For each aid∗
be the identity matrix. For each 𝑖 ∈ [ℓ], associate authority aid∗

𝑖 ,gid ← 𝐷𝑚
Z,𝜒 .
𝑖 with the 𝑖th row of I𝐿.
Define the matrix M𝐴 ∈ {0, 1} |𝐴chal |×𝐿 to be the matrix formed by taking the rows of I𝐿 associated
with the identities in 𝐴chal.

∗ Let 𝐴chal = {aid∗
𝑗1
∗ Let I𝐿 ∈ Z𝐿×𝐿

𝑖 ∈ 𝐴chal, it samples uaid∗

𝑞

∗ The challenger samples

rgid ←

Baid∗
𝑗1
...
Baid∗
𝑗𝑘










−1

𝜒



















(cid:169)
(cid:173)
(cid:173)
(cid:173)
(cid:171)

Aaid∗
𝑗1

Aaid∗
𝑗𝑘

19

uaid∗
𝑗1

uaid∗
𝑗𝑘

,gid − paid∗
𝑗1
...
,gid − paid∗
𝑗𝑘

∈ Z𝑚 (2𝐿−1)
𝑞

,

(5.1)










(cid:170)
(cid:174)
(cid:174)
(cid:174)
(cid:172)

or more compactly, rgid ← ((M𝐴 ⊗ I𝑛)B)−1

𝜒 (t𝐴,gid), where

t𝐴,gid =

Aaid∗
𝑗1

Aaid∗
𝑗𝑘










uaid∗
𝑗1

uaid∗
𝑗𝑘

,gid − paid∗
𝑗1
...
,gid − paid∗
𝑗𝑘

.










If t𝐴,gid is not in the image of (M𝐴 ⊗ I𝑛)B, then the challenger aborts the experiment with output 0.

∗ The challenger adds (gid ↦→ rgid) to T.
If 𝐴chal = ∅, then B samples rgid ← 𝐷𝑚 (2𝐿−1)

Z,𝜒

and adds the mapping (gid ↦→ rgid) to the table T.

Finally, the challenger constructs the secret keys for each authority aid ∈ 𝐴 as follows:

∗ If aid ∈ 𝐴chal, then aid = aid∗
∗ If aid ∈ ¯𝐴chal, the challenger computes rgid ← T[gid]. It then sets skaid,gid = uaid,gid ← (Aaid)−1

𝑖 for some 𝑖 ∈ [ℓ]. Algorithm B sets the secret key as skaid∗

𝑖 ,gid = uaid∗

𝑖 ,gid
𝜒 (paid +

.

Baidrgid) exactly as in Hyb(𝑏)

0

.

• Hyb(𝑏)
2

: Same as Hyb(𝑏)
1

, except the challenger constructs the challenge ciphertext as follows:

r← Z𝑛
– Challenge ciphertext: The challenger samples said
← sT
aidAaid +eT
r← Z𝑚 (2𝐿−1)
𝑞

aid ∈ 𝐴∗ ∩ C (same as in Hyb(𝑏)
1
it samples c1,aid∗
ciphertext

1,aid
𝑞 . Next, it samples c2

) and sets cT

r← Z𝑚

𝑖

1,aid
and 𝑐3

𝑞 and e1,aid ← 𝐷𝑚

Z,𝜒 for each corrupted authority
. For the honest authorities aid∗
𝑖 ∈ 𝐴∗ ∩N ,
r← Z𝑞. Finally, it outputs the challenge

In particular, the challenge ciphertext is independent of 𝜇𝑏.

ct = (cid:0)(cid:8)cT

1,aid

(cid:9)

aid∈𝐴

, c2, 𝑐3(cid:1).

For an adversary A, we write Hyb(𝑏)
show that each pair of adjacent distributions are computationally indistinguishable:
Lemma 5.4. Suppose 𝑞 is prime and let 𝑚0(𝑛, 𝑞) = 𝑂 (𝑛 log 𝑞) and 𝜒0(𝑛, 𝑞) = (cid:112)𝑛 log 𝑞 · 𝜔 ((cid:112)log 𝑛) be the polynomials
from Lemma 3.13. If 𝑚 ≥ 𝑚0 and 𝜒 ≥ 𝜒0, then for all adversaries A and 𝑏 ∈ {0, 1}, Hyb(𝑏)
0

(A) to denote the output distribution of Hyb(𝑏)

𝑖 with adversary A. We now

𝑠
≈ Hyb(𝑏)
1

(A).

(A)

𝑖

Proof. Consider a secret key query (gid, 𝐴). Certainly if 𝐴 ⊆ N \ 𝐴∗ (i.e., 𝐴chal = ∅), the distribution of the
secret keys is identical in Hyb(𝑏)
. Consider the case where 𝐴chal ≠ ∅. We consider the distribution of
0
(cid:1) in Hyb(𝑏)
(cid:0)rgid, {uaid,gid}aid∈𝐴chal
. In both experiments, these components are sampled so as to satisfy the
0
linear system:

and Hyb(𝑏)
1
and Hyb(𝑏)
1

Aaid∗
𝑗1










Consider the joint distribution of rgid and the {uaid,gid}aid∈𝐴chal
distribution of each uaid,gid in Hyb(𝑏)

−Baid∗
𝑗1
...
−Baid∗
𝑗𝑘

Aaid∗
𝑗𝑘



















. . .

·

0

:

,gid

uaid∗
𝑗1
...
uaid∗
𝑗𝑘
rgid
in Hyb(𝑏)
0

,gid

.

=










paid∗
𝑗1
...
paid∗
𝑗𝑘










. We start by characterizing the marginal










(5.2)

• In Hyb(𝑏)
0

, the challenger samples rgid ← 𝐷𝑚 (2𝐿−1)

Z,𝜒

. Define the matrix B∗ ∈ Z𝑛𝑘×𝑚 (2𝐿−1)

𝑞

where

∈ Z𝑛𝑘×𝑚 (2𝐿−1)

𝑞

.

B∗ =

Baid∗
𝑗1
...
Baid∗
𝑗𝑘



















20

𝑞

, the distribution of B∗ is uniform over Z𝑛𝑘×𝑚 (2𝐿−1)

In Hyb(𝑏)
. Since 𝑘 < 𝐿, and 𝑚 ≥ 𝑚0(𝑛, 𝑞) = 𝑂 (𝑛 log 𝑞),
0
we have that 𝑚(2𝐿 − 1) ≥ 𝑚0(𝑛𝑘, 𝑞). Moreover, since 𝜒 ≥ (cid:112)𝑛 log 𝑞 · 𝜔 ((cid:112)log 𝑛), we conclude by Lemma 3.13
that the distribution of B∗rgid is statistically close to uniform over Z𝑛𝑘
𝑞 . This means that for all aid ∈ 𝐴chal, the
distribution of paid − Baidrgid is independent and uniform over Z𝑛
𝑞 .
• Then, for each aid ∈ 𝐴chal, the challenger samples uaid,gid ← (Aaid)−1

𝜒 (paid − Baidrgid). From above, the marginal
in Hyb(𝑏)
distribution of each paid − Baidrgid is uniform and independent over Z𝑛
,
0
we again appeal to Lemma 3.13 to conclude that the marginal distribution of each uaid,gid is statistically close to
𝐷𝑚

𝑞 . Finally, since Aaid∗
𝑗𝑖

Z,𝜒 . Moreover, each of the uaid,gid’s are independent.

r← Z𝑛×𝑚
𝑞

, the distribution of each uaid,gid is statistically close to the discrete Gaussian distribution 𝐷𝑚

Thus, in Hyb(𝑏)
0
now characterize the conditional distribution of rgid given {uaid,gid}aid∈𝐴chal
Gaussian 𝐷𝑚 (2𝐿−1)

conditioned on

Z,𝜒 . We
. By Eq. (5.2), this is a discrete

in Hyb(𝑏)
0

Z,𝜒

,gid − paid∗

𝑗1

...




,gid − paid∗

𝑗𝑘

is precisely
By definition, the conditional distribution of rgid given {uaid,gid}aid∈𝐴chal







Aaid∗

𝑗𝑘


B∗rgid =

Aaid∗
𝑗1

uaid∗
𝑗𝑘

uaid∗
𝑗1

.

(B∗)−1
𝜒

Aaid∗
𝑗1

Aaid∗
𝑗𝑘










(cid:169)
(cid:173)
(cid:173)
(cid:173)
(cid:171)

uaid∗
𝑗1

uaid∗
𝑗𝑘

,gid − paid∗
𝑗1
...
,gid − paid∗
𝑗𝑘

.










(cid:170)
(cid:174)
(cid:174)
(cid:174)
(cid:172)

This coincides precisely with the distribution in Hyb(𝑏)
1

and the claim follows.

(cid:3)

Lemma 5.5. Under the RTLWE𝑛,𝐿𝑚+1,𝑚,𝑞,𝜒,𝐿 assumption and modeling H as a random oracle, for all efficient adversaries
A, Hyb(𝑏)
1

𝑐
≈ Hyb(𝑏)
2

(A).

(A)

Proof. Suppose there exists an efficient adversary A that distinguishes Hyb(𝑏)
1
We use A to construct an adversary B for the RTLWE assumption:

from Hyb(𝑏)

2 with advantage 𝜀 > 0.

1. Algorithm B starts running algorithm A. In the static security model, algorithm A outputs the following:

• A set of corrupted authorities C ⊂ AU and their public keys pkaid = (Aaid, Baid, paid) for each aid ∈ C.
• A list of non-corrupted authorities N ⊆ AU.
• A list of secret-key queries Q = {(gid, 𝐴)} where each 𝐴 ⊂ N .
• A pair of challenge messages 𝜇0, 𝜇1 ∈ {0, 1} and a set of authorities 𝐴∗ ⊆ C ∪ N .

2. Let ℓ = |𝐴∗ ∩ N |, and let 𝐴∗ ∩ N = {aid∗

ℓ }. Algorithm B constructs the vector u ∈ {0, 1}𝐿 where 𝑢𝑖 = 1
for 𝑖 ∈ [ℓ] and 𝑢𝑖 = 0 for 𝑖 > ℓ. In the reduction, the first ℓ entries of u are associated with the ℓ non-corrupt
authorities that appear in the challenge ciphertext. The remaining 𝐿 − ℓ entries are unused.

1, . . . , aid∗

3. In response, algorithm B receives a challenge (A, B, zT, ˆzT) where A ∈ Z𝑛×(𝐿𝑚+1)

𝑞

, B ∈ Z𝑛𝐿×𝑚 (2𝐿−1)
𝑞

, z ∈ Z𝐿𝑚+1
𝑞

,

and ˆz ∈ Z𝑚 (2𝐿−1)

𝑞

. Algorithm B parses

A = (cid:2)Aaid∗
(cid:104)
zT
zT =
aid∗
1

1 | · · · | Aaid∗
| · · · | zT

ℓ

aid∗
ℓ

| Arest | p(cid:3)
rest | 𝑡 (cid:105)
| zT
,

21

where Aaid∗
denote unused elements. It also parses B as

𝑖 ∈ Z𝑛×𝑚

, p ∈ Z𝑛

𝑖 ∈ Z𝑚

𝑞 , zaid∗

𝑞

𝑞 , 𝑡 ∈ Z𝑞; the remaining components Arest ∈ Z𝑛×(𝐿−ℓ)𝑚

𝑞

and zrest ∈ Z(𝐿−ℓ)𝑚

𝑞

B =

Baid∗
1...
Baid∗
ℓ
Brest










; the remaining block Brest ∈ Z𝑛 (𝐿−ℓ)×𝑚 (2𝐿−1)

∈ Z𝑛𝐿×𝑚 (2𝐿−1)











𝑞

𝑞

,

is unused in the reduction.

where each Baid∗

𝑖 ∈ Z𝑛×𝑚 (2𝐿−1)

𝑞

4. Algorithm B initializes an empty table T : GID → Z𝑚 (2𝐿−1)

𝑞

that it will use for responding to random oracle

queries. Algorithm B computes responses to the adversary’s queries as follows:

• Public keys for non-corrupted authorities: Algorithm B constructs the public keys for authorities in

N ∩ 𝐴∗ and N \ 𝐴∗ as follows:

– For each 𝑖 ∈ [ℓ], the challenger samples vectors paid∗

𝑖

aid∗

𝑖 ∈ 𝐴∗ ∩ N , algorithm B constructs the public key as pkaid∗

𝑞 such that (cid:205)𝑖 ∈ [ℓ ] paid∗
= (Aaid∗

, Baid∗

𝑖

𝑖

𝑖

, paid∗

𝑖 ).

r← Z𝑛

𝑖 = p. Then, for each

– For authorities aid ∈ N \ 𝐴∗, the challenger samples (Aaid, tdaid) ← TrapGen(1𝑛, 𝑞, 𝑚), paid
as in the real scheme. It sets the public key to pkaid = (Aaid, Baid, paid).

r← Z𝑛×𝑚 (2𝐿−1)

and Baid

𝑞

r← Z𝑛
𝑞

• Secret keys: Let (gid, 𝐴) be a secret-key query. The challenger partitions 𝐴 = 𝐴chal ∪ ¯𝐴chal ⊂ N exactly

as prescribed in Hyb(𝑏)
1

and Hyb(𝑏)
2

.

– If 𝐴chal ≠ ∅, then algorithm B samples uaid∗
matrix M𝐴 and t𝐴,gid as defined in Hyb(𝑏)
obtain a vector rgid ∈ Z𝑚

1

𝑖 ,gid ← 𝐷𝑚

and Hyb(𝑏)
2

Z,𝜒 for each aid∗
𝑖 ∈ 𝐴chal and constructs the
. It makes an oracle query on (M𝐴, t𝐴,gid) to

𝑞 . The challenger adds the mapping (gid ↦→ rgid) to the table T.

– If 𝐴chal = ∅, then B samples rgid ← 𝐷𝑚 (2𝐿−1)

Z,𝜒

and adds the mapping (gid ↦→ rgid) to the table T.

Algorithm B then constructs the secret keys for each authority aid ∈ 𝐴 as follows:

– If aid ∈ 𝐴chal, then aid = aid∗
.
𝑖 ,gid
– If aid ∈ ¯𝐴chal, then algorithm B knows the associated trapdoor tdaid. Then, it computes rgid ← T[gid].

𝑖 for some 𝑖 ∈ [ℓ]. Algorithm B sets the secret key as skaid∗

𝑖 ,gid = uaid∗

It samples skaid,gid = uaid,gid ← A−1
aid

(paid + Baidrgid) using the trapdoor tdaid.

• Challenge ciphertext: To construct the challenge ciphertext, algorithm B proceeds as follows:

– For each aid ∈ 𝐴∗, algorithm B first samples said

r← Z𝑛
𝑞 .

∗ For each aid ∈ 𝐴∗ ∩ C, algorithm B samples e1,aid ← 𝐷𝑚
∗ For each aid∗

𝑖 ∈ 𝐴∗ ∩ N , algorithm B computes cT
– For the remaining ciphertext components c2 and 𝑐3, algorithm B computes

Z,𝜒 and computes cT
.
← sT
𝑖 + zaid∗
Aaid∗

1,aid∗
𝑖

aid∗
𝑖

𝑖

= sT

aidAaid + eT

1,aid

.

1,aid

cT
2 =

𝑐3 =

(cid:213)

aid∈𝐴∗∩C
(cid:213)

aid∈𝐴∗∩C

aidBaid +
sT

aidpaid +
sT

(cid:213)

aid∗

𝑖 ∈𝐴∗∩N
(cid:213)

aid∗

𝑖 ∈𝐴∗∩N

sT
aid∗
𝑖

Baid∗

𝑖 + ˆzT

sT
aid∗
𝑖

paid∗

𝑖 + 𝜇𝑏 · (cid:98)𝑞/2(cid:101) + 𝑡 .

The challenger constructs the challenge ciphertext as ct = (cid:0)(cid:8)c1,aid

(cid:9)

aid∈𝐴∗, c2, 𝑐3(cid:1).

5. Whenever A makes a random oracle query on an input gid, algorithm B checks if there exists a mapping
If so, it replies with rgid. Otherwise, it samples rgid ← 𝐷𝑚 (2𝐿−1)
, adds the mapping

Z,𝜒

(gid ↦→ rgid) in T.
(gid ↦→ rgid) to T, and replies with rgid.

6. At the end of the game, algorithm A outputs a bit 𝑏 ∈ {0, 1}, which B also outputs.

22

To complete the proof, we argue that B simulates either Hyb(𝑏)
the public keys and the secret keys:

1 or Hyb(𝑏)

2

for A. We first consider the distribution of

• Public keys for non-corrupted authorities: The public keys for authorities aid ∈ N \ 𝐴∗ that are not in
). For an
are from the RTLWE assumption, so they are uniformly
for all 𝑖 ∈ [ℓ]. Thus, the public keys

the challenge ciphertext are generated exactly as in the real scheme (same as Hyb(𝑏)
0
authority aid∗
and independently random. Finally, since p ∈ Z𝑛
pkaid∗

𝑖 ∈ 𝐴∗ ∩ N , the matrices Aaid∗

𝑞 is uniform, so is paid∗

are all correctly distributed.

and Hyb(𝑏)
1

and Baid∗

𝑖

𝑖

𝑖

𝑖

• Secret keys: Consider a secret key query (gid, 𝐴). If 𝐴 ⊆ N \ 𝐴∗ (i.e., 𝐴chal = ∅), then algorithm B constructs
and Hyb(𝑏)
skaid,gid using the same procedure as in Hyb(𝑏)
(since it knows the trapdoor for all authorities not
2
1
present in the challenge ciphertext). Consider the case where 𝐴chal ≠ ∅. Let 𝐴chal = {aid∗
𝑗𝑘 }. Consider
𝑗1
the query (M𝐴, t𝐴,gid) algorithm B makes to its oracle. Since M𝐴 is constructed by taking a subset of the rows
of I𝐿 (identified by the indices 𝑗1, . . . , 𝑗𝑘 ∈ [ℓ]), the matrix M𝐴 is full rank. Moreover, since A is admissible
𝐴chal (cid:40) [ℓ], which means that uT is not in the row-span of M𝐴. This means the matrix (cid:104) M𝐴
(cid:105) is full rank and
represents a valid query to the RTLWE oracle. By construction of the RTLWE oracle, algorithm B perfectly
simulates the distribution of secret keys in Hyb(𝑏)
and Hyb(𝑏)
2
1

, . . . , aid∗

uT

.

Next, we consider the distribution of the challenge ciphertext. Here, we consider two possibilities depending on the
challenge distribution:

• Suppose zT = sTA + eT and ˆzT = sT(uT ⊗ I𝑛)B + ˆeT, where s

r← Z𝑛

𝑞 , e ← 𝐷𝐿𝑚+1

Z,𝜒

r← {−1, 1}𝑚𝐿×𝑚 (𝐿−1) . Parse eT = (cid:2) ˜eT

| · · · | ˜eT

aid∗
𝐿

aid∗
1

| ˜𝑒(cid:3) where each ˜eaid∗

𝑖 ∈ Z𝑚

. Consider each component of the ciphertext:

R
zT
aid∗
𝑖

= sTAaid∗

𝑖 + ˜eT

aid∗
𝑖

, ˆeT ← ˆeT

0 [I𝑚𝐿 | R], ˆeT

Z,𝜒 , and
𝑞 . In particular, this means that

0 ← 𝐷𝑚𝐿

– Consider the first ciphertext component. For aid ∈ 𝐴∗ ∩C, let ˜said = said and ˜eaid = e1,aid. For aid∗

𝑖 = s + said∗

let ˜said∗
aid ∈ 𝐴∗ ∩ C, algorithm B computes

𝑖

By construction each ˜said is uniform and independent over Z𝑛

𝑖 ∈ 𝐴∗ ∩N ,
𝑞 . For corrupted authorities

For the honest authorities aid∗

aidAaid + eT
sT

aidAaid + ˜eT
𝑖 ∈ 𝐴∗ ∩ N , algorithm B computes

1,aid = ˜sT

.

aid

sT
aid∗
𝑖

Thus, we have that

Aaid∗

𝑖 + zT

aid∗
𝑖

= (said∗

𝑖 + s)TAaid∗

𝑖 + ˜eT

aid∗
𝑖

= ˜sT

aid∗
𝑖

Aaid∗

𝑖 + ˜eT

aid∗
𝑖

,

(cid:110)

aidAaid + ˜eT
sT

1,aid

(cid:111)

(cid:110)

∪

sT
aid∗
𝑖

aid∈𝐴∗∩C

which matches the distribution in Hyb(𝑏)
1

.

Aaid∗

𝑖 + zT

aid∗
𝑖

(cid:111)

aid∗

𝑖 ∈𝐴∗∩N

= (cid:8)˜sT

aidAaid + ˜eT

aid

(cid:9)

aid∈𝐴∗ ,

– Consider the second ciphertext component c2. Recall that u = [1ℓ | 0𝐿−ℓ ] and that 𝐴∗∩N = {aid∗

1, . . . , aid∗

ℓ }.

Thus,

sT(uT ⊗ I𝑛)B =

(cid:213)

𝑖 ∈ [ℓ ]

sTBaid∗

𝑖 =

(cid:213)

sTBaid∗

𝑖

.

aid∗

𝑖 ∈𝐴∗∩N

Then, we have

(cid:213)

cT
2 =

aid∈𝐴∗∩C
(cid:213)

(cid:213)

aid∗

𝑖 ∈𝐴∗∩N
(cid:213)

aidBaid +
sT

˜sT
aidBaid +

sT
aid∗
𝑖

Baid∗

𝑖 + sT(uT ⊗ I𝑛)B + ˆeT

˜sT
aid∗
𝑖

Baid∗

𝑖 + ˆeT

0 [I𝑚𝐿 | R]

=

=

aid∈𝐴∗∩C
(cid:213)
aidBaid + ˆeT
˜sT

aid∗
𝑖 ∈𝐴∗∩N
0 [I𝑚𝐿 | R],

aid∈𝐴∗

which is precisely the distribution of c2 in Hyb(𝑏)
1

.

23

– Consider the final ciphertext component 𝑐3. Recall that p = (cid:205)𝑖 ∈ [ℓ ] p𝑖 . Thus,

sTp =

(cid:213)

𝑖 ∈ [ℓ ]

sTpaid∗

𝑖 =

(cid:213)

sTpaid∗

𝑖

.

aid∗

𝑖 ∈𝐴∗∩N

Then, we have

(cid:213)

𝑐3 =

aid∈𝐴∗∩C
(cid:213)

aidpaid +
sT

˜sT
aidpaid +

(cid:213)

aid∗

𝑖 ∈𝐴∗∩N
(cid:213)

sT
aid∗
𝑖

paid∗

𝑖 + 𝜇𝑏 · (cid:98)𝑞/2(cid:101) + sTp + ˜𝑒

˜said∗

𝑖 paid∗

𝑖 + ˜𝑒 + 𝜇𝑏 · (cid:98)𝑞/2(cid:101)

=

=

aid∗
aid∈𝐴∗∩C
(cid:213)
˜sT
aidpaid + ˜𝑒 + 𝜇𝑏 · (cid:98)𝑞/2(cid:101) ,

𝑖 ∈𝐴∗∩N

aid∈𝐴∗
which again coincides with the distribution in Hyb(𝑏)
1

.

In this case, the challenge ciphertext is distributed exactly as in Hyb(𝑏)
1

.

• Suppose z

r← Z𝐿𝑚+1
𝑞

and ˆz

r← Z𝑚 (2𝐿−1)
𝑞

. Similar to before, we consider each component of the ciphertext:

– Consider the first ciphertext component. Since z is uniform and sampled independently of said∗ and A,
𝑖 ∈ 𝐴∗ ∩ N . Finally, algorithm
for aid ∈ 𝐴∗ ∩ C exactly as in the real scheme. Thus, the

the distribution of sT
B constructs the components sT
distribution of the first ciphertext component matches that in Hyb(𝑏)
2

is independently uniform for all aid∗

aidAaid + eT

𝑖 + zaid∗

Aaid∗

1,aid

aid∗
𝑖

.

𝑖

– The remaining ciphertext components c2 and 𝑐3 are independent and uniform over Z𝑚 (2𝐿−1)

and Z𝑞,
r← Z𝑞 are uniform and independent of all other components).

𝑞

r← Z𝑚 (2𝐿−1)
respectively (since ˆz
𝑞
Once more, this coincides with the distribution in Hyb(𝑏)
2

and 𝑡

.

In this case, the challenge ciphertext is distributed as in Hyb(𝑏)
2

.

Thus, if the RTLWE challenge is pseudorandom, then algorithm B simulates Hyb(𝑏)
1
challenge is random, then algorithm B simulates Hyb(𝑏)
2

for A.

for A. Conversely, if the RTLWE
(cid:3)

Since the distribution of Hyb(𝑏)
2
combining Lemmas 5.4 and 5.5, for all efficient adversaries A, Hyb(0)
static security.

0

is independent of the bit 𝑏, for all adversaries A, Hyb(0)

2

(A) ≡ Hyb(1)
(A). Then,
(A) and Construction 5.1 satisfies
(cid:3)

2

(A)

𝑐

≈ Hyb(1)

0

Parameter setting. Let 𝜆 be a security parameter. We can now instantiate Construction 5.1 as follows:

• We set the lattice dimension 𝑛 = 𝜆.

• To rely on Theorem 5.3, we rely on the RTLWE𝑛,𝐿𝑚+1,𝑚,𝑞,𝜒,𝐿 assumption. By Theorem 4.2, this reduces to

LWE𝑛,2𝐿𝑚+1,𝑞,𝜒 if we set 𝑚 = 𝑂 (𝑛 log 𝑞), 𝑞 > 2 to a prime, and 𝜒 = 𝑂 (𝑚2𝐿2 log 𝑛).

• For correctness (Theorem 5.2), we additionally require 𝑞 = 𝑂 (𝜆𝜒 2𝑚2𝐿2).

In particular, this means we can choose 𝑚, 𝑞, 𝜒 to be polynomials in 𝜆, and thus, base hardness on LWE with a
polynomial modulus-to-noise ratio. We summarize the instantiation below:

Corollary 5.6 (Multi-Authority ABE for Subset Policies in the Random Oracle Model). Let 𝜆 be a security parameter.
Assuming polynomial hardness of LWE with a polynomial modulus-to-noise ratio, there exists a statically-secure multi-
authority ABE scheme for subset policies of a priori bounded length 𝐿 = 𝐿(𝜆) in the random oracle model. The size of the
ciphertext scales quasi-linearly with the bound 𝐿.

24

5.1 Instantiating using a Random Oracle with Uniform Outputs
As described, Construction 5.1 and Corollary 5.6 relies on a random oracle H : GID → Z𝑚 (2𝐿−1)
whose output
distribution is the discrete Gaussian distribution 𝐷𝑚 (2𝐿−1)
. Since 𝜒 = poly(𝜆) in our setting, we describe a simple
way to instantiate H using a random oracle H(cid:48) : GID → {0, 1}𝜆𝑚 (2𝐿−1) whose output distribution is the uniform
distribution via inversion sampling. The function H(cid:48) coincides with the usual way we model the output distribution
of a random oracle [BR93].

Z,𝜒

𝑞

Previously, Brakerski et al. [BCTW16] sketched an alternative approach for instantiating a random oracle
outputting samples from a discrete Gaussian distribution by adapting the rejection sampler of Lyubashevsky and
Wichs [LW15]. Datta et al. [DKW21a] rely on noise smudging in their setting (which would in turn necessitate
using a super-polynomial modulus-to-noise ratio). In our setting where we have a distribution with polynomial-size
support, we describe a simple alternative based on inversion sampling. This is a simple approach used in concrete
implementations of lattice-based cryptography [BCD+16].

Lemma 5.7 (Inversion Sampling). Let 𝜆 be a security parameter, 𝑡 = 𝑡 (𝜆) be an input length, and 𝐷 be a discrete
𝐵-bounded distribution with an efficiently-computable cumulative distribution function. Then, there exists a pair of
efficient algorithms (Project, SampleR) with the following properties:

• Project(𝑥) → 𝑦: On input an input 𝑥 ∈ {0, 1}𝑡 , the projection algorithm outputs a sample 𝑦 ∈ [−𝐵, 𝐵]. The

projection algorithm is deterministic.

• SampleR(𝑦) → 𝑥: On input a value 𝑦 ∈ [−𝐵, 𝐵], the reverse sampling algorithm outputs an 𝑥 ∈ {0, 1}𝑡 .

In addition, the following properties hold:

• Correctness: For all 𝑦 ∈ [−𝐵, 𝐵], Pr[Project(SampleR(𝑦)) = 𝑦] = 1.

• Reverse-sampleability: For all 𝑡 > log 𝐵 + 𝜔 (log 𝜆), the following two distributions are statistically indistin-

guishable:

{(𝑥, Project(𝑥)) : 𝑥 r← ({0, 1}𝑡 )}

and

{(SampleR(𝑦), 𝑦) : 𝑦 ← 𝐷 }.

Proof. We take (Project, SampleR) to be the standard inversion sampling algorithm. Let 𝑓 : [−𝐵 − 1, 𝐵] → [0, 1] be
the cumulative distribution function for 𝐷, and let 𝑇 = 2𝑡 − 1. We construct the two algorithms as follows:

• Project(𝑥): On input 𝑥 ∈ {0, 1}𝑡 , let 𝑋 ∈ [0,𝑇 ] be the integer whose binary representation is 𝑥. Output

𝑦 ∈ [−𝐵, 𝐵] where 𝑇 · 𝑓 (𝑦 − 1) < 𝑋 ≤ 𝑇 · 𝑓 (𝑦).

• SampleR(𝑦): On input 𝑦 ∈ [−𝐵, 𝐵], let 𝑥0 ← 𝑇 · 𝑓 (𝑦 − 1) and 𝑥1 ← 𝑇 · 𝑓 (𝑦). Output the binary representation

of the element 𝑥 r← (𝑥0, 𝑥1] ∩ Z.

Since the cumulative distribution function 𝑓 is efficiently-computable and the Project algorithm can be computed
with polylog(𝐵) calls to 𝑓 (e.g., using binary search), the Project algorithm is efficiently-computable. The SampleR
algorithm only requires making two calls to 𝑓 and is likewise efficient. Next, correctness of the algorithm follows by
construction. Finally, for the reverse-sampleability property, take any 𝑌 ∈ [−𝐵, 𝐵]. Then,

Pr[Project(𝑥) = 𝑌 : 𝑥 r← {0, 1}𝑡 ] =

(cid:98)𝑇 · 𝑓 (𝑌 )(cid:99) − (cid:100)𝑇 · 𝑓 (𝑌 − 1)(cid:101)
𝑇

= 𝑓 (𝑌 ) − 𝑓 (𝑌 − 1) + 𝑒

= Pr[𝑦 = 𝑌 : 𝑦 ← 𝐷] + 𝑒

where |𝑒 | ≤ 2/𝑇 . Thus, the statistical distance between {Project(𝑥) : 𝑥 r← {0, 1}𝑡 } and 𝐷 is at most 2(2𝐵 + 1)/𝑇 =
negl(𝜆). Finally, on input 𝑦 ∈ [−𝐵, 𝐵], SampleR(𝑦) outputs a uniform 𝑥 r← {0, 1}𝑡 conditioned on Project(𝑥) = 𝑦. (cid:3)

Remark 5.8 (Extending to Product Distributions). We can extend (Project, SampleR) to sample from a product
distribution 𝐷𝑛 in the natural way. The projection algorithm takes as input a vector of bit-strings x ∈ ({0, 1}𝑡 )𝑛 and
applies the projection operator component-wise. The reverse sampling algorithm is defined analogously. Correctness
and reverse-sampleability then follow via a standard hybrid argument.

25

Remark 5.9 (Implementing the Random Oracle in Corollary 5.6). We can now implement the random oracle
H : GID → Z𝑚 (2𝐿−1)
in Corollary 5.6 (whose outputs are distributed according to 𝐷𝑚 (2𝐿−1)
) with a random oracle
H(cid:48) : GID → {0, 1}𝜆𝑚 (2𝐿−1) whose outputs are uniform as follows:

Z,𝜒

𝑞

• Let ˜𝐷Z,𝜒 be the discrete Gaussian distribution 𝐷Z,𝜒 truncated to the interval [−

˜𝑥 ← ˜𝐷Z,𝜒 , we first sample 𝑥 ← 𝐷Z,𝜒 and output 𝑥 if 𝑥 ∈ [−
˜𝐷Z,𝜒 is statistically indistinguishable from 𝐷Z,𝜒 . In addition, ˜𝐷Z,𝜒 is 𝐵-bounded for 𝐵 =

𝜆𝜒,

𝜆𝜒.

√

√

𝜆𝜒,

𝜆𝜒]. Namely, to sample
𝜆𝜒] and output 0 otherwise. By Fact 3.8,
√

√

√

• Let (Project, SampleR) be the inversion sampling algorithm from Lemma 5.7 and Remark 5.8 for the product

distribution ˜𝐷𝑚 (2𝐿−1)

. We now define

Z,𝜒

H(gid) (cid:66) Project(H(cid:48)(gid)).
Since 𝜒 = 𝜒 (𝜆) is polynomially-bounded, the cumulative distribution function of ˜𝐷Z,𝜒 is efficiently-computable.
Then, by Lemma 5.7 and Remark 5.8, for all polynomial-size collections of distinct inputs gid1, . . . , gidℓ ∈ GID,
the joint distributions of

are statistically indistinguishable.

(cid:8)H(gid𝑖 )(cid:9)

𝑖 ∈ [ℓ ]

and

(cid:110)

r𝑖 ← 𝐷𝑚 (2𝐿−1)
Z,𝜒

(cid:111)

𝑖 ∈ [ℓ ]

• Finally, the proof of Theorem 5.3 critically relies on the ability to program the outputs of the random oracle in
the reduction. Here, we rely on the SampleR algorithm. Namely, to program H(gid) to a vector rgid ← 𝐷𝑚 (2𝐿−1)
,
the reduction algorithm would sample 𝑥gid ← SampleR(rgid) and program H(cid:48)(gid) to 𝑥gid. This induces the
correct distribution by Lemma 5.7 and Remark 5.8.

Z,𝜒

6 Multi-Authority ABE without Random Oracles

We now give our construction of a multi-authority ABE scheme without random oracles. Specifically, we instantiate the
hash function from Construction 5.1 with a subset-product construction (i.e., the lattice-based PRF from Theorem 6.1)
and then prove security under the evasive LWE assumption (Assumption 3.16) and lattice-based PRFs [BPR12,
BLMR13].

Lattice-based PRFs. Our analysis will rely on an unrounded lattice-based PRF. We state the theorem and provide a
proof sketch below, and refer readers to [BPR12, Theorem 5.2] for a more formal exposition. Our presentation here is
adapted from the work of Chen et al. [CVW18, Lemma 7.4] who use a similar theorem for analyzing the security of
their private constrained PRF construction.

Theorem 6.1 (Lattice-Based PRFs [BPR12, BLMR13]). Let 𝜆 be a security parameter and let 𝑛 = 𝑛(𝜆), 𝑞 = 𝑞(𝜆),
𝜒 = 𝜒 (𝜆), 𝑘 = 𝑘 (𝜆) be integers. Let 𝜒smudge = 𝜒smudge (𝜆) be a noise parameter that will used for noise smudging. Let
𝜼 ∈ Z𝑘
𝑞 be the first elementary basis vector (i.e., 𝜂1 = 1 and 𝜂𝑖 = 0 for all 𝑖 ≠ 1). For a bit 𝑏 ∈ {0, 1}, an input length
𝜏 = 𝜏 (𝜆), and an adversary A, define the following pseudorandomness game between a challenger and A:

1. The challenger begins by sampling (D0, D1) r← 𝐷𝑘×𝑘

Z,𝜒 and a secret key s

r← Z𝑘

𝑞. It gives D0 and D1 to A.

2. Algorithm A can now adaptively submit queries 𝑥 ∈ {0, 1}𝜏 to the challenger. If 𝑏 = 0, the challenger samples

𝑒𝑥

r← 𝐷Z,𝜒smudge

and outputs

𝑓D0,D1,s (𝑥) := sT (cid:169)
(cid:173)
𝑖 ∈ [𝜏 ]
(cid:171)
Otherwise, if 𝑏 = 1, the challenger replies with 𝑦 r← Z𝑞.

(cid:214)

D𝑥𝑖 (cid:170)
(cid:174)
(cid:172)

𝜼 + 𝑒𝑥 ∈ Z𝑞.

(6.1)

3. After A is done making queries, it outputs a bit 𝑏 (cid:48) ∈ {0, 1}, which is the output of the experiment.

26

An adversary A is admissible if all of the queries it submits are distinct. Then, for all polynomials 𝜏 = 𝜏 (𝜆), 𝑞 = 𝑞(𝜆),
parameters 𝑘 ≥ 6𝑛 log 𝑞, 𝜒 = Ω((cid:112)𝑛 log 𝑞), 𝜒smudge > 𝜆𝜏+𝜔 (1) · (𝑘 𝜒)𝜏 , and assuming the LWE𝑛,𝑚,𝑞,𝜒 assumption for some
𝑚 = poly(𝑘, 𝜏, 𝑄), for all efficient and admissible adversaries A making up to 𝑄 queries, there exists a negligible function
negl(·) such that for all 𝜆 ∈ N, |Pr[𝑏 (cid:48) = 1 : 𝑏 = 0] − Pr[𝑏 (cid:48) = 1 : 𝑏 = 1] | = negl(𝜆).

Proof (Sketch). Our proof follows the same structure as [CVW18, Lemma 7.4] and [BPR12, Lemma 5.5]. Specifically,
we start by defining the “expanded” evaluation function ˜𝑓D0,D1,s (𝑥):

where e1, . . . , e𝜏 ← 𝐷𝑘

˜𝑓D0,D1,s(𝑥) := (cid:0)(cid:0)· · · (cid:0)(sTD𝑥1 + eT
𝑍,𝜒 and 𝑒𝑥 ← 𝐷Z,𝜒smudge
. Then,

1)D𝑥2 + eT
2

(cid:1)D𝑥3 + · · · + eT

𝜏−1

(cid:1) D𝑥𝜏 + eT
𝜏

(cid:1) 𝜼 + 𝑒𝑥,

(6.2)

˜𝑓D0,D1,s (𝑥) = 𝑓D0,D1,s(𝑥) +

(cid:213)

eT
𝑖

(cid:32) 𝜏

(cid:214)

(cid:33)

D𝑥 𝑗

.

𝜼

𝑖 ∈ [𝜏 ]
(cid:124)

(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)

𝑗=𝑖+1
(cid:123)(cid:122)
𝑒∗
𝑥

(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)

(cid:125)

√

Z,𝜒 , we appeal to Fact 3.8 to conclude that with overwhelming probability, (cid:107)D0(cid:107), (cid:107)D1(cid:107) ≤

Since D0, D1 ← 𝐷𝑘×𝑘
Similarly, with overwhelming probability, (cid:107)e𝑖 (cid:107) ≤
𝜆𝜏+𝜔 (1) (𝑘 𝜒)𝜏 , we can appeal to Lemma 3.15 to conclude that the distribution of 𝑒𝑥 and 𝑒𝑥 + 𝑒∗
Correspondingly, the distributions of 𝑓D0,D1,s (𝑥) and ˜𝑓D0,D1,s(𝑥) are statistically close.

𝜆𝜒.
√
𝜆𝜒)𝜏 . When 𝜒smudge >
𝑥 are statistically close.

𝜆𝜒. This means that |𝑒∗

𝑥 | ≤ 𝜏 · (𝑘

Finally, we use a standard hybrid argument (combining [BPR12, Theorem 5.2] and [BLMR13, Corollary 4.6]) to
argue that the distribution of ˜𝑓D0,D1,s (𝑥) is computationally indistinguishable from the uniform distribution over Z𝑞
under the LWE𝑛,𝑚,𝑞,𝜒 assumption for some 𝑚 = poly(𝑘, 𝜏, 𝑄). This step relies on the distribution of (D, sTD + eT) being
computationally indistinguishable from (D, uT) when D ← 𝐷𝑘×𝑘
𝑞. This is implied by
the LWE𝑛,𝑚,𝑞,𝜒 assumption when 𝑘 ≥ 6𝑛 log 𝑞, 𝜒 = Ω((cid:112)𝑛 log 𝑞), and 𝑚 = poly(𝑘) [BLMR13, Corollary 4.6].
(cid:3)

𝑞, e ← 𝐷𝑘

Z,𝜒 , and u

r← Z𝑘

r← Z𝑘

Z,𝜒 , s

√

MA-ABE for subset policies without random oracles. We now give the full construction of our MA-ABE
scheme without random oracles. As described in Section 2, our construction essentially instantiates the random oracle
in Construction 5.1 with a subset-product of low-norm matrices (which can be used as the basis for constructing a
PRF according to Theorem 6.1). Arguing security in turn relies on the evasive LWE assumption (Assumption 3.16).
Using the evasive LWE assumption to argue security has the extra benefit of allowing support for policies of
arbitrary (polynomial) length (recall that Construction 5.1 as well as the previous lattice-based construction of
Datta et al. [DKW21a] required imposing an a priori bound on the policy length, and the size of the ciphertext in turn
grew with the maximum length).

Construction 6.2 (Multi-Authority ABE without Random Oracles). Let 𝜆 be a security parameter, and 𝑛 = 𝑛(𝜆),
𝑚 = 𝑚(𝜆), 𝑞 = 𝑞(𝜆), and 𝜒 = 𝜒 (𝜆) be lattice parameters. Let 𝜒PRF = 𝜒PRF (𝜆) be a Gaussian width parameter used to
define the hash function. Let 𝜏 = 𝜏 (𝜆) be the bit-length of identities and let GID = {0, 1}𝜏 be the set of user identifiers.
Let AU = {0, 1}𝜆 be the set of authorities. We construct an MA-ABE scheme for subset policies (Definition 3.5) with
message space M = {0, 1} as follows:

• GlobalSetup(1𝜆): Sample D0, D1 ← 𝐷𝑚×𝑚
Z,𝜒PRF

H(𝑥) := (cid:0)(cid:206)𝑖 ∈ [𝜏 ] D𝑥𝑖
Output

(cid:1) 𝜼 where 𝜼 ∈ Z𝑚

. Define the hash function H : {0, 1}𝜏 → Z𝑚

𝑞 by the function
𝑞 is the first canonical basis vector (i.e., 𝜂1 = 1 and 𝜂𝑖 = 0 for all 𝑖 ≠ 1).

gp = (𝜆, 𝑛, 𝑚, 𝑞, 𝜒, 𝜒PRF, 𝜏, D0, D1).
For ease of exposition, whenever we write H(·) in the following, we refer to the hash function defined by the
matrices D0, D1 in the global parameters.

• AuthSetup(gp, aid): On input the global parameters gp = (𝜆, 𝑛, 𝑚, 𝑞, 𝜒, 𝜒PRF, 𝜏, D0, D1) and an authority identi-
. Output the authority

fier aid ∈ AU, sample (Aaid, tdaid) ← TrapGen(1𝑛, 𝑞, 𝑚), paid
𝑞 , and Baid
public key pkaid ← (Aaid, Baid, paid) and the authority secret key mskaid = tdaid.

r← Z𝑛×𝑚
𝑞

r← Z𝑛

27

• KeyGen(gp, msk, pk, gid): On input the global parameters gp = (𝜆, 𝑛, 𝑚, 𝑞, 𝜒, 𝜒PRF, 𝜏, D0, D1), the master secret
key msk = td, the public key pk = (A, B, p), the user identifier gid ∈ {0, 1}𝜏 , the key-generation algorithm
computes r ← H(gid) ∈ Z𝑚

𝑞 and uses td to sample u ← A−1

𝜒 (p + Br). It outputs skaid,gid = u.

• Encrypt(gp, {pkaid}aid∈𝐴, 𝜇): On input the global parameters gp = (𝜆, 𝑛, 𝑚, 𝑞, 𝜒, 𝜒PRF, 𝜏, D0, D1), a set of of public
keys pkaid = (Aaid, Baid, paid) associated with a set of authorities 𝐴, and the message 𝜇 ∈ {0, 1}, the encryption
algorithm samples said
Z,𝜒 , and 𝑒3 ← 𝐷Z,𝜒 for each aid ∈ 𝐴. It outputs the
ciphertext

𝑞 , e1,aid ← 𝐷𝑚

Z,𝜒 , e2 ← 𝐷𝑚

r← Z𝑛

(cid:32)

(cid:110)

ct =

aidAaid + eT
sT

1,aid

(cid:111)

aid∈𝐴

, (cid:213)
aid∈𝐴

aidBaid + eT
sT

2 , (cid:213)
aid∈𝐴

aidpaid + 𝑒3 + 𝜇 · (cid:98)𝑞/2(cid:101)
sT

.

(cid:33)

• Decrypt(gp, {skaid,gid}aid∈𝐴, ct, gid): On input the global parameters gp = (𝜆, 𝑛, 𝑚, 𝑞, 𝜒, 𝜒PRF, 𝜏, D0, D1), a set
of secret keys skaid,gid = uaid,gid associated with authorities aid ∈ 𝐴 and user identifier gid, a ciphertext
ct = (cid:0){cT

}aid∈𝐴 , c2 , 𝑐3(cid:1), the decryption algorithm computes r ← H(gid) and outputs

1,aid

(cid:36) 2
𝑞

(cid:32)
𝑐3 + cT

2r −

·

(cid:213)

aid∈𝐴

1,aiduaid,gid mod 𝑞
cT

(cid:33)(cid:39)

.

Theorem 6.3 (Correctness). Let 𝐿 = 𝐿(𝜆) be a bound on the number of attributes associated with a ciphertext. Suppose the
conditions of Theorem 3.10 and Lemma 3.13 hold (i.e., 𝑚 ≥ 𝑚0(𝑛, 𝑞) = 𝑂 (𝑛 log 𝑞) and 𝜒 > 𝜒0(𝑛, 𝑞) = (cid:112)𝑛 log 𝑞·𝜔 ((cid:112)log 𝑛)).
(cid:17) such that for all 𝑚 > 𝑚0, 𝑞 > 𝑞0, and 𝜒 > 𝜒0, Construction 6.2 is
Then, there exists 𝑞0 = 𝑂
correct.

√
𝜆𝑚𝜒PRF)𝜏+1 𝜒

𝐿𝑚𝜆𝜒 2 + (

(cid:16)

Proof. This follows by a similar argument as the proof of Theorem 5.2. Specifically, take any message 𝜇 ∈ {0, 1}, an
identifier gid ∈ {0, 1}𝜏 , and set of authorities 𝐴 ⊆ AU. Sample the global parameters gp ← GlobalSetup(1𝜆), the
authority keys (pkaid
, mskaid) ← AuthSetup(gp, aid), the secret keys skgid,aid ← KeyGen(gp, mskaid, gid), and the
ciphertext ct ← Encrypt(gp, {pkaid}aid∈𝐴, 𝜇). We now expand the various components appearing in the computation
of Decrypt(gp, {skaid,gid}aid∈𝐴, ct, gid):

• First, gp = (𝜆, 𝑛, 𝑚, 𝑞, 𝜒, 𝜒PRF, 𝜏, D0, D1), where D0, D1 are sampled from 𝐷𝑚×𝑚
Z,𝜒PRF

√

probability, (cid:107)D0(cid:107), (cid:107)D1(cid:107) ≤

𝜆𝜒PRF.

. By Fact 3.8, with overwhelming

• The ciphertext ct is given by ct = (cid:0)(cid:8)cT

1,aid

(cid:9)

, cT

2, 𝑐3(cid:1) where

cT
1,aid = sT

aidAaid + eT

1,aid

,

cT
2 =

aidBaid + eT
sT
2

,

𝑐3 =

(cid:213)

aid∈𝐴

aidpaid + 𝑒3 + 𝜇 · (cid:98)𝑞/2(cid:101) ,
sT

aid∈𝐴
(cid:213)

aid∈𝐴

and (Aaid, Baid, paid) is the public key associated with authority aid.

• Each secret key skaid,gid = uaid,gid ← (Aaid)−1

𝜒 (paid + Baidr). Since paid is uniform over Z𝑛

Baidr, the marginal distribution of uaid,gid is statistically close to 𝐷𝑚
overwhelming probability, (cid:107)uaid,gid (cid:107) ≤

𝜆𝜒.

√

𝑞 and independent of
Z,𝜒 by Lemma 3.13. Then, by Fact 3.8, with

• Since r = (cid:0)(cid:206)𝑖 ∈ [𝜏 ] Dgid𝑖
• By construction,

(cid:1) 𝜼, by Fact 3.8, (cid:107)r(cid:107) ≤ (

√
𝜆𝑚𝜒PRF)𝜏 with overwhelming probability.

1,aiduaid = sT
cT
The main decryption relation then becomes

aidAaiduaid + eT

1,aiduaid = sT

aidpaid + sT

aidBaidr + eT

1,aiduaid.

𝑐3 + 𝑐 T

2r −

(cid:213)

aid∈𝐴

1,aiduaid = 𝜇 · (cid:98)𝑞/2(cid:101) + 𝑒3 + eT
cT

2r −

(cid:213)

aid∈𝐴

1,aiduaid.
eT

Decryption succeeds if the total error ˜𝑒 = 𝑒3 + eT

2r − (cid:205)

aid∈𝐴 eT

1,aiduaid satisfies | ˜𝑒 | < (𝑞 − 1)/4.

28

• To bound the error ˜𝑒, we bound each of its components. Since the components of e1, e2, and 𝑒3 are all independent
samples from a discrete Gaussian distribution with width 𝜒, we can appeal to Fact 3.8 to conclude that with
overwhelming probability, they are bounded by

𝜆𝜒. Thus, with overwhelming probability,

√

√

𝜆𝜒
√
𝜆𝑚(cid:1)𝜏+1 𝜒𝜏

|𝑒3| ≤
2r(cid:107) ≤ (cid:0)
1,aiduaid (cid:107) ≤ 𝑚𝜆𝜒 2

(cid:107)eT

(cid:107)eT

𝜒

PRF

Combining these relations, we obtain the desired bound

√

𝜆𝜒 + (cid:0)

| ˜𝑒 | <

√

𝜆𝑚(cid:1)𝜏+1 𝜒𝜏

PRF

𝜒 + |𝐴| · 𝑚𝜆𝜒 2 = 𝑂 (𝐿𝑚𝜆𝜒 2 + (

√
𝜆𝑚𝜒PRF)𝜏+1 𝜒).

Note that there is a significant amount of slack in the above bound.

(cid:3)

Theorem 6.4 (Static Security). There exists a polynomial 𝑚0(𝑛, 𝑞) = 𝑂 (𝑛 log 𝑞) such that under the following conditions
and assumptions, Construction 6.2 is statically secure:

• The number of samples 𝑚 satisfies 𝑚 ≥ 𝑚0.
• Let 𝜒smudge = 𝜒smudge (𝜆) be a smudging parameter where 𝜒smudge > 𝜆𝜏+𝜔 (1) (𝑚𝜒PRF)𝜏+1.
• The noise parameter 𝜒 satisfies 𝜒 > 𝜆𝜔 (1) ℓ 𝜒smudge.
• The LWE𝑛,𝑚(cid:48),𝑞,𝜒PRF

assumption holds where 𝑚(cid:48) = poly(𝑚, 𝜏, 𝑄) and 𝑄 is a bound on the number of secret-key

queries the adversary makes.

• The evasive LWE assumption with parameters 𝑛, 𝑚, 𝑞, 𝜒, 𝑠 = 𝜒 holds (in particular, the preimages K ← A−1(P) are

distributed according to a discrete Gaussian with parameter 𝑠 = 𝜒).

Proof. We start by defining a sequence of hybrid experiments:

• Hyb(main)
0

: This is the static security experiment where the challenger encrypts message 𝜇0. At the end of the

game, the adversary outputs a bit 𝑏 ∈ {0, 1} which is the output of the experiment.

• Hyb(main)
1

: Same as Hyb(main)

0

challenge ciphertext:

, except the challenger uses the following modified procedure to construct the

– Challenge ciphertext: The challenger samples said

aid ∈ 𝐴∗ ∩C (same as in Hyb1) and sets cT
𝑞 . Next, it samples c2
samples c1,aid∗

r← Z𝑚

1,aid

← sT
r← Z𝑚

𝑖

r← Z𝑛
aidAaid +eT

𝑞 and e1,aid ← 𝐷𝑚
1,aid

Z,𝜒 for each corrupted authority
𝑖 ∈ 𝐴∗ ∩N , it
r← Z𝑞. Finally, it outputs the challenge ciphertext

. For the honest authorities aid∗

𝑞 and 𝑐3

In particular, the challenge ciphertext is independent of the message.

ct = (cid:0)(cid:8)cT

1,aid

(cid:9)

aid∈𝐴

, c2, 𝑐3(cid:1).

• Hyb(main)
2

: This is the static security experiment where the challenger encrypts message 𝜇1.

For an adversary A, we write Hyb(main)
with adversary A. Next,
we note that for this setting of parameters, the conditions in Theorem 3.10 hold. Thus, in the following analysis,
we implicitly assume that using a trapdoor output by (A, tdA) ← TrapGen(1𝑛, 𝑞, 𝑚), it is possible to sample from a
distribution that is statistically close to A−1
𝜒 (t) for any target t. We now show that each pair of adjacent distributions
is computationally indistinguishable.

(A) to denote the output distribution of Hyb(main)

𝑖

𝑖

Lemma 6.5. Under the same conditions as Theorem 6.4, for every efficient adversary A, Hyb(main)

0

(A)

𝑐
≈ Hyb(main)
1

(A).

Proof. Suppose there exists an efficient adversary A that distinguishes Hyb(main)
𝜀 > 0. First, we use A to construct a sampling algorithm SampA

from Hyb(main)
with advantage
(that depends on A) for the evasive LWE assumption:

1

0

29

Algorithm SampA (1𝜆)

On input the security parameter 𝜆, the sampling algorithm proceeds as follows:

1. Let 𝜅 = 𝜅 (𝜆) be a bound on the number of bits of randomness algorithm A uses. Sample 𝑟 r← {0, 1}𝜅 and

run algorithm A (1𝜆; 𝑟 ).

2. Algorithm A outputs a set of corrupted authorities C ⊂ AU along with their public keys, a list of non-
corrupted authorities N ⊆ AU, a set of secret key queries Q, a pair of challenge messages 𝜇0, 𝜇1 ∈ {0, 1},
and a challenge identity set 𝐴∗ ⊆ C ∪ N .

3. Let ℓ = |𝐴∗ ∩ N | and write 𝐴∗ ∩ N = {aid∗

1, . . . , aid∗

ℓ }.

4. Sample B

r← Z𝑛ℓ×(𝑚+1)
𝑞

and parse

B =









where each Baid∗

and paid∗
5. Sample matrices D0, D1 ← 𝐷𝑚×𝑚
Z,𝜒PRF

𝑖 ∈ Z𝑛×𝑚

𝑞

𝑖 ∈ Z𝑛
𝑞 .
.

1

Baid∗
...
Baid∗

ℓ

1

paid∗
...
paid∗

ℓ

∈ Z𝑛ℓ×(𝑚+1)
𝑞

,









6. Let (gid1, 𝐴1), . . . , (gid𝑄, 𝐴𝑄 ) be the secret-key queries algorithm A makes. For each 𝑖 ∈ [ℓ], let 𝑁𝑖 ∈ [𝑄]
𝑖 ∈ 𝐴 𝑗 (i.e., 𝑁𝑖 is the number of secret-key queries that involve
for 𝑖 ∈ [ℓ] as follows:

be the number of indices 𝑗 ∈ [𝑄] where aid∗
authority aid∗

𝑖 ∈ 𝐴∗ ∩ N ). The sampling algorithm constructs matrices P𝑖 ∈ Z𝑛×𝑁𝑖

𝑞

• Suppose authority aid∗

𝑖 is contained in the sets 𝐴 𝑗1, . . . , 𝐴 𝑗𝑁𝑖

the sets associated with the identifiers gid𝑗1

, . . . , gid𝑗𝑁𝑖

.

for indices 𝑗1, . . . , 𝑗𝑁𝑖 ∈ [𝑄]. These are

• Define the matrix P𝑖 as follows:

(cid:104)

P𝑖 =

paid∗

𝑖 + Baid∗

𝑖 · H(cid:0)gid𝑗1

(cid:1) | · · · | paid∗

𝑖 + Baid∗

𝑖 · H(cid:0)gid𝑗𝑁𝑖

(cid:1)(cid:105)

.

7. Output B, P1, . . . , Pℓ , and aux = (𝑟, D0, D1). In this case, observe that aux can also just be the set of random

coins used by the sampling algorithm (Remark 3.17).

To invoke the evasive LWE assumption, we now show that for all efficient distinguishers D, Adv(pre)
Claim 6.6. Suppose the lattice parameters satisfy the following conditions:

D (𝜆) is negligible.

• The number of samples 𝑚 satisfy 𝑚 > 6𝑛 log 𝑞.
• Let 𝜒smudge = 𝜒smudge (𝜆) be a smudging parameter where 𝜒smudge > 𝜆𝜏+𝜔 (1) · (𝑚𝜒PRF)𝜏 .
• The noise parameter 𝜒 satisfies 𝜒 > 𝜆𝜔 (1) · 𝜒smudge and 𝜒 > 𝜆𝜔 (1) · (

√
𝜆𝑚𝜒PRF)𝜏+1ℓ.

Suppose the LWE𝑛,𝑚(cid:48),𝑞,𝜒PRF
assumption holds where 𝑚(cid:48) = poly(𝑚, 𝜏, 𝑄) and 𝑄 is a bound on the number of secret-key
queries adversary A makes. Then, for all efficient distinguishers D, there exists a negligible function negl(·) such that for
all 𝜆 ∈ N, we have that Adv(pre)
is the advantage of distinguisher D in the evasive LWE
assumption (Assumption 3.16).

D (𝜆) = negl(𝜆), where Adv(pre)

D

Proof. We start by defining a sequence of hybrid experiments:

• Hyb0: This is the pseudorandom distribution in the definition of Adv(pre)

. Without loss of generality, assume
that A makes exactly 𝑄 secret-key queries (an adversary that makes fewer than 𝑄 queries can be padded to
make exactly 𝑄 queries). In this experiment, the challenger constructs the components as follows:

D

30

– Sample (B, P1, . . . , Pℓ, aux) ← SampA (1𝜆). By construction, B

r← Z𝑛ℓ×(𝑚+1)
𝑞

where

B =

B1
...
Bℓ









p1
...
pℓ

,









In addition, for each 𝑖 ∈ [ℓ], P𝑖 ∈ Z𝑛×𝑁𝑖

𝑞

, where 𝑁𝑖 ∈ [𝑄]. Finally, sample

B𝑖 ∈ Z𝑛×𝑚
𝑞
A1, . . . , Aℓ

, p𝑖 ∈ Z𝑛
𝑞 .
r← Z𝑛×𝑚
𝑞

.

– Let (𝐴1, gid1), . . . , (𝐴𝑄, gid𝑄 ) be the secret-key queries made by A in SampA

𝑁𝑖 ∈ [𝑄] be the number of indices 𝑗 ∈ [𝑄] where aid∗
sets 𝐴 𝑗1, . . . , 𝐴 𝑗𝑁𝑖
ℓ ∈ [𝑁𝑖 ] ↦→ 𝑗ℓ ∈ [𝑄]. In particular, for each 𝑖 ∈ [ℓ], we can now write

. For each 𝑖 ∈ [ℓ], let
𝑖 is contained in the
for (sorted) indices 𝑗1, . . . , 𝑗𝑁𝑖 ∈ [𝑄]. Define the mapping 𝜌𝑖 : [𝑁𝑖 ] → [𝑄] that maps

𝑖 ∈ 𝐴 𝑗 . Suppose authority aid∗

(cid:104)

P𝑖 =

p𝑖 + B𝑖 · H(cid:0)gid𝜌𝑖 (1)

(cid:1) | · · · | p𝑖 + B𝑖 · H(cid:0)gid𝜌𝑖 (𝑁𝑖 )

(cid:1)(cid:105)

.

– Sample s1, . . . , sℓ

r← Z𝑛
𝑞 and let sT = [sT
Then sample e2 ← 𝐷𝑚+1
Z,𝜒 .

1 | · · · | sT

ℓ ] ∈ Z𝑛ℓ

𝑞 . Sample e1,𝑖 ← 𝐷𝑚

Z,𝜒 , e3,𝑖 ← 𝐷 𝑁𝑖

Z,𝜒 for each 𝑖 ∈ [ℓ].

– Compute uT

1,𝑖 ← sT

𝑖 A𝑖 + eT

1,𝑖 ∈ Z𝑚

𝑞 , uT

2 ← sTB + eT

Equivalently, if we define t𝑖,𝑗 = p𝑖 + B𝑖 · H(cid:0)gid𝜌𝑖 ( 𝑗)
quantities more compactly as

2 ∈ Z𝑚+1
, and uT
𝑞
(cid:1) and 𝑣𝑖,𝑗 = sT

3,𝑖 ← sT

𝑖 P𝑖 + eT

𝑞 for each 𝑖 ∈ [ℓ].
𝑖 t𝑖,𝑗 , then we can rewrite the above

3,𝑖 ∈ Z𝑁𝑖

1,𝑖 = sT
uT

𝑖 A𝑖 + eT
1,𝑖

2 = sTB + eT
uT

2 =

3,𝑖 = sTP𝑖 + eT
uT

(cid:213)





𝑖 ∈ [ℓ ]


(cid:104)
3,𝑖 =

sT
𝑖 t𝑖,1

sT
𝑖 B𝑖

(cid:12)
(cid:12)
(cid:12)
(cid:12)

(cid:213)

𝑖 ∈ [ℓ ]

sT
𝑖 p𝑖

(cid:12)
(cid:12)
(cid:12)

· · · (cid:12)

(cid:12) sT

𝑖 t𝑖,𝑁𝑖







(cid:105)

+ eT
2

+ eT

3,𝑖 = (cid:2)𝑣𝑖,1 | · · · | 𝑣𝑖,𝑁𝑖

(cid:3) + eT

3,𝑖 .

– The challenger gives the challenge ({(A𝑖, uT

2, {uT
outputs a bit 𝑏 ∈ {0, 1}. This is the output of the experiment.

1,𝑖 )}𝑖 ∈ [ℓ ], B, uT

3,𝑖 }𝑖 ∈ [ℓ ], aux) to the distinguisher who then

• Hyb1: Same as Hyb0, except the challenger changes the distribution from which u1,𝑖 , u2, u3,𝑖 are sampled:

1,𝑖 ← 𝐷𝑚
– For each 𝑖 ∈ [ℓ], sample ˆeT
– For each 𝑖 ∈ [ℓ], sample ˆe2,𝑖 ← 𝐷𝑚

Z,𝜒PRF

and set uT
and ˆ𝑒 (cid:48)

1,𝑖 ← (sT
2,𝑖 ← 𝐷Z,𝜒PRF

𝑖 A𝑖 + ˆeT

1,𝑖 .

1,𝑖 ) + eT
and let ˆu2,𝑖 = sT

Z,𝜒PRF

Then, set

𝑖 B𝑖 + ˆeT

2,𝑖 and ˆ𝑢 (cid:48)

2,𝑖 = sT

𝑖 p𝑖 + ˆe(cid:48)

2,𝑖 .

2 ←
uT

(cid:213)





𝑖 ∈ [ℓ ]



ˆu2,𝑖

(cid:12)
(cid:12)
(cid:12)
(cid:12)

(cid:213)

𝑖 ∈ [ℓ ]

ˆ𝑢 (cid:48)
2,𝑖

=








(cid:213)





𝑖 ∈ [ℓ ]



(sT

𝑖 B𝑖 + ˆeT

2,𝑖 )

(cid:12)
(cid:12)
(cid:12)
(cid:12)

(cid:213)

𝑖 ∈ [ℓ ]

(sT

𝑖 p𝑖 + ˆ𝑒 (cid:48)

2,𝑖 )

– For each 𝑖 ∈ [ℓ] and 𝑗 ∈ [𝑁𝑖 ], compute

𝑣𝑖,𝑗 = (cid:0)sT
= ˆ𝑢 (cid:48)

𝑖 p𝑖 + ˆ𝑒 (cid:48)
2,𝑖
2,𝑖 + ˆuT

(cid:1) + (cid:0)sT
2,𝑖 H(cid:0)gid𝜌𝑖 ( 𝑗)

𝑖 B𝑖 + ˆeT
2,𝑖
(cid:1),

(cid:1) · H(cid:0)gid𝜌𝑖 ( 𝑗)

(cid:1)

and let

where e3,𝑖 ← 𝐷 𝑁𝑖

Z,𝜒 as in Hyb0.

3,𝑖 = (cid:2)𝑣𝑖,1 | · · · | 𝑣𝑖,𝑁𝑖
uT

(cid:3) + eT
3,𝑖,

2,
+ eT








(6.3)

(6.4)

• Hyb2: Same as Hyb1, except the challenger changes the distribution from which u1,𝑖, u2, u3,𝑖 are sampled:

31

– For each 𝑖 ∈ [ℓ], sample u1,𝑖
– For each 𝑖 ∈ [ℓ], sample ˆu2,𝑖

r← Z𝑚
𝑞 .
r← Z𝑚
𝑞 and ˆ𝑢 (cid:48)
2,𝑖

r← Z𝑞. Set

2 ←
uT

(cid:213)





𝑖 ∈ [ℓ ]



ˆu2,𝑖

(cid:12)
(cid:12)
(cid:12)
(cid:12)

(cid:213)

𝑖 ∈ [ℓ ]

ˆ𝑢 (cid:48)
2,𝑖

.








– Compute 𝑣𝑖,𝑗 ← ˆ𝑢 (cid:48)
3,𝑖 as in Eq. (6.4).
eT

2,𝑖 + ˆuT

2,𝑖 H(cid:0)gid𝜌𝑖 ( 𝑗)

(cid:1) as in Eq. (6.3). Then sample e3,𝑖 ← 𝐷 𝑁𝑖

Z,𝜒 and set uT

3,𝑖 = [𝑣𝑖,1 | · · · | 𝑣𝑖,𝑁𝑖 ]+

• Hyb3: Same as Hyb2 except the challenger samples u3,1

constructed as in Hyb2.

r← Z𝑛×𝑁1
𝑞

. For all 𝑖 > 1, the components u3,𝑖 are

Notably, this hybrid “breaks the correlation” between the components of u2 and the u3,𝑖 ’s. The transition from
Hyb2 to Hyb3 (Lemma 6.9) critically relies on admissibility of the MA-ABE adversary (i.e., for every key query
(𝐴, gid) the adversary makes, it must be the case that 𝐴 (cid:42) 𝐴∗, where 𝐴∗ is the set of authorities associated with
the challenger ciphertext.

• Hyb4: Same as Hyb3 except the challenger samples u2

r← Z𝑚+1
𝑞

and u3,𝑖

r← Z𝑛×𝑁𝑖
𝑞

for all 𝑖 ∈ [ℓ]. This is the

random distribution in the definition of Adv(pre)

D

.

For a distinguisher D, we write Hyb𝑖 (D) to denote the output distribution of Hyb𝑖 (D) with distinguisher D. We
now show that each pair of adjacent distributions are indistinguishable.
√

𝜆𝑚𝜒PRF

(cid:1)𝜏+1ℓ. Then, for all distinguishers D, Hyb0(D)

𝑠
≈ Hyb1(D).

Lemma 6.7. Suppose 𝜒 ≥ 𝜆𝜔 (1) · (cid:0)

Proof. The only difference in the two distribution is the distribution of the errors e1,𝑖, e2, e3,𝑖 associated with vectors
u1,𝑖, u2, u3,𝑖 . The claim follows by the smudging lemma (Lemma 3.15). Formally, we consider each term separately:

• In Hyb0, the error term associated with each u1,𝑖 is e1,𝑖 ← 𝐷𝑚

.
Z,𝜒PRF
√
𝜆𝜒PRF with overwhelming probability. Since 𝜒 > 𝜆𝜔 (1) 𝜒PRF, the distributions of e1 and

Z,𝜒 and in Hyb1, it is e1,𝑖 + ˆe1,𝑖 where ˆe1,𝑖 ← 𝐷𝑚

By Fact 3.8, (cid:107) ˆe1(cid:107) ≤
e1 + ˆe1 are statistically close by Lemma 3.15.

• In Hyb0, the error term associated with u2 is e2 ← 𝐷𝑚+1
and ˆ𝑒2,𝑖 ← 𝐷Z,𝜒PRF

ˆe2,𝑖 ← 𝐷𝑚
𝜒 > 𝜆𝜔 (1) ℓ 𝜒PRF, the distributions of e2 and e2 + ˜e2 are statistically close by Lemma 3.15.

. By Fact 3.8, (cid:107) ˜e(cid:107) ≤ ℓ ·

Z,𝜒 and in Hyb1, it is e2+˜e where ˜e = (cid:2)(cid:205)𝑖 ∈ [ℓ ] ˆeT

Z,𝜒PRF

√

𝜆𝜒PRF with overwhelming probability. Since

2,𝑖 | (cid:205)𝑖 ∈ [ℓ ] ˆ𝑒2,𝑖 (cid:3) T,

• In Hyb0, the error associated with u3,𝑖 is e3,𝑖 ← 𝐷 𝑁𝑖

Z,𝜒 and in Hyb1, it is e3,𝑖 + ˜e𝑖 where

˜𝑒𝑖,𝑗 = ˆ𝑒 (cid:48)

2,𝑖 + ˆeT

2,𝑖 H(cid:0)gid𝜌𝑖 ( 𝑗)

(cid:1) = ˆ𝑒 (cid:48)

2,𝑖 + ˆeT
2,𝑖

(cid:214)

𝑘 ∈ [𝜏 ]

Dgid𝜌𝑖 ( 𝑗 ),𝑘 𝜼.

Now, D0, D1 are both sampled from 𝐷𝑚×𝑚
Z,𝜒PRF
(cid:107)D0(cid:107), (cid:107)D1(cid:107) ≤
that with overwhelming probability, (cid:107) ˜e𝑖 (cid:107) ≤
distributions of e3,𝑖 and e3,𝑖 + ˜e𝑖 are statistically close by Lemma 3.15.

and 𝜼 ∈ {0, 1}𝑚. By Fact 3.8, with overwhelming probability
𝜆𝜒PRF. Thus, we conclude
(cid:1)𝜏+1, the
(cid:3)

√
𝜆𝜒PRF. Similarly, since ˆe2,𝑖 ← 𝐷𝑚

√
𝜆𝜒PRF)𝜏 ). Since 𝜒 > 𝜆𝜔 (1) · (cid:0)𝑚

, we also have that (cid:107) ˆe2,𝑖 (cid:107) ≤

Z,𝜒PRF
𝜆𝜒PRF (1 + (𝑚

𝜆𝜒PRF

√

√

√

Lemma 6.8. Under the LWE𝑛,2𝑚+1,𝑞,𝜒PRF
Proof. For each 𝑑 ∈ [ℓ], we define a sequence of intermediate hybrids:

assumption, for all efficient distinguishers D, Hyb1(D)

𝑐
≈ Hyb2(D).

• Hyb1,𝑑 : Same as Hyb1 except the challenger changes the distribution of u1,𝑖, u2, u3,𝑖 :

32

– If 𝑖 ≤ 𝑑, sample u1,𝑖

1,𝑖 ← (sT
uT

𝑖 A𝑖 + ˆeT

1,𝑖 ) + eT

– If 𝑖 ≤ 𝑑, sample ˆu2,𝑖

r← Z𝑚
1,𝑖 .
r← Z𝑚

ˆuT
2,𝑖 ← sT

𝑖 B𝑖 + ˆeT

2,𝑖 and ˆ𝑢 (cid:48)

𝑞 . Otherwise, if 𝑖 > 𝑑, sample ˆe1,𝑖 ← 𝐷𝑚

and e1,𝑖 ← 𝐷𝑚

Z,𝜒 and set

Z,𝜒PRF

𝑞 and ˆ𝑢 (cid:48)
2,𝑖
𝑖 p𝑖 + ˆ𝑒 (cid:48)

2,𝑖 ← sT

r← Z𝑞. If 𝑖 > 𝑑, sample ˆe2,𝑖 ← 𝐷𝑚
2,𝑖 . Finally, sample e2 ← 𝐷𝑚+1

Z,𝜒 and compute

Z,𝜒PRF

and ˆ𝑒 (cid:48)

2,𝑖 ← 𝐷Z,𝜒PRF

, and set

2 ←
uT

(cid:213)





𝑖 ∈ [ℓ ]



ˆuT
2,𝑖

(cid:12)
(cid:12)
(cid:12)
(cid:12)

(cid:213)

𝑖 ∈ [ℓ ]

ˆ𝑢 (cid:48)
2,𝑖








2.
+ eT

– For each 𝑖 ∈ [ℓ] and 𝑗 ∈ [𝑁𝑖 ], compute 𝑣𝑖,𝑗 ← ˆ𝑢 (cid:48)
(cid:3) + eT

3,𝑖 ← (cid:2)𝑣𝑖,1 | · · · | 𝑣𝑖,𝑁𝑖
uT

3,𝑖 .

2,𝑖 + ˆuT

2,𝑖 · H(cid:0)gid𝜌𝑖 ( 𝑗)

(cid:1). Sample e3,𝑖 ← 𝐷 𝑁𝑖

Z,𝜒 and set

We define Hyb1,0 ≡ Hyb1, and by construction, Hyb1,ℓ ≡ Hyb2. We now show that for all 𝑑 ∈ [ℓ], under the
assumption, hybrids Hyb1,𝑑−1 (D) and Hyb1,𝑑 (D) are computationally indistinguishable. Suppose
LWE𝑛,2𝑚+1,𝑞,𝜒PRF
there exists a distinguisher D such that (cid:12)
(cid:12) = 𝜀. We use D to construct an
adversary B for the LWE assumption:

(cid:12)Pr[Hyb1,𝑑−1(D) = 1] − Pr[Hyb1,𝑑 (D) = 1](cid:12)

1. At the beginning of the game, algorithm B receives an LWE challenge (D, z) where D ∈ Z𝑛×(2𝑚+1)

𝑞

Algorithm B parses D = [A𝑑 | B𝑑 | p𝑑 ] where A𝑑, B𝑑 ∈ Z𝑛×𝑚

𝑞

and p𝑑 ∈ Z𝑛
𝑞 .

and z ∈ Z2𝑚+1

𝑞

.

2. Algorithm B starts simulating an execution of SampA (1𝜆) as follows:

• It starts running algorithm A with randomness 𝑟
authorities associated with the challenge ciphertext.

r← {0, 1}𝜅. Let ℓ be the number of non-corrupted

• Algorithm B constructs the matrix B in Samp by first sampling B𝑖

r← Z𝑛×𝑚
𝑞
The matrix B𝑑 and vector p𝑑 is taken from the LWE challenge. It then sets

and p𝑖

r← Z𝑛

𝑞 for each 𝑖 ≠ 𝑑.

B =

B1
...
Bℓ









p1
...
pℓ

.









• Algorithm B constructs the remaining components D0, D1, P1, . . . , Pℓ , and aux exactly as described in the

specification of SampA

.

3. Algorithm B samples A𝑖

r← Z𝑛×𝑚
𝑞

for all 𝑖 ≠ 𝑑. Similar to above, the matrix A𝑑 is taken from the LWE challenge.

4. For each 𝑖 > 𝑑, algorithm B samples a secret key s𝑖

r← Z𝑛
2 ∈ Z𝑞. It now constructs the components (u1, u2, u3) as follows:

𝑞 . It also parses the challenge as zT = [zT

where z1, z2 ∈ Z𝑚

𝑞 and 𝑧 (cid:48)

1 | zT

2 | 𝑧 (cid:48)
2]

• Component u1,𝑖 : For each 𝑖 < 𝑑, algorithm B samples u1,𝑖

sets u1,𝑑 ← z1 + e1,𝑑 . For 𝑖 > 𝑑, it samples ˆe1,𝑖 ← 𝐷𝑚

Z,𝜒PRF

𝑞 . For 𝑖 = 𝑑, it samples e1,𝑑 ← 𝐷𝑚
𝑖 A𝑖 + ˆe1,𝑖 .

Z,𝜒 and sets uT

1,𝑖 ← sT

Z,𝜒 and

r← Z𝑚
and e1,𝑖 ← 𝐷𝑚
r← Z𝑚
𝑞 and ˆ𝑢 (cid:48)
2,𝑖
2,𝑖 and and ˆ𝑢 (cid:48)
2,𝑖 ← sT

r← Z𝑞. For 𝑖 > 𝑑, it samples
2,𝑖 . For 𝑖 = 𝑑, it sets

𝑖 p𝑖 + ˆ𝑒 (cid:48)

• Component u2: For each 𝑖 < 𝑑, algorithm B samples ˆu2,𝑖
𝑖 B𝑖 + ˆeT
Z,𝜒 and computes

. It then sets ˆuT
2,𝑖 ← sT
2. Finally, it samples e2 ← 𝐷𝑚+1

ˆe2,𝑖 ← 𝐷𝑚
ˆu2,𝑑 ← z2 and ˆ𝑢 (cid:48)

and ˆ𝑒 (cid:48)
2,𝑑 ← 𝑧 (cid:48)

2,𝑖 ← 𝐷Z,𝜒PRF

Z,𝜒PRF

2 ←
uT

(cid:213)





𝑖 ∈ [ℓ ]



ˆuT
2,𝑖

(cid:12)
(cid:12)
(cid:12)
(cid:12)

(cid:213)

𝑖 ∈ [ℓ ]

ˆ𝑢 (cid:48)
2,𝑖








2.
+ eT

• Component u3,𝑖 : It computes u3,𝑖 for each 𝑖 ∈ [ℓ] using the same procedure described in Hyb2,𝑑 and
(cid:1)
2,𝑖 H(cid:0)gid𝜌𝑖 ( 𝑗)

Z,𝜒 and computes computes 𝑣𝑖,𝑗 ← ˆ𝑢 (cid:48)

Hyb2,𝑑+1. Namely algorithm B samples e3,𝑖 ← 𝐷 𝑁𝑖
as in Eq. (6.3) and u3,𝑖 = [𝑣𝑖,1 | · · · | 𝑣𝑖,𝑁𝑖 ] + eT

3,𝑖 as in Eq. (6.4).

2,𝑖 + ˆuT

33

1,𝑖 )}𝑖 ∈ [ℓ ], B, uT
r← Z𝑛

5. Algorithm B gives ({(A𝑖, uT

2, {uT

3,𝑖 }𝑖 ∈ [ℓ ], aux) to D and outputs whatever D outputs.

r← Z𝑛×𝑚
𝑞

By definition, A𝑑, B𝑑
𝑞 so algorithm B perfectly simulates the distribution of ({A𝑖 }𝑖 ∈ [ℓ ], B, aux)
for D. It suffices to consider the remaining components u1,𝑖, u2, u3,𝑖 . First, observe that the distribution of u1,𝑖 , u2,𝑖
and ˆ𝑢2,𝑖 for all 𝑖 ≠ 𝑑 are distributed exactly as required in Hyb2,𝑑−1 and Hyb2,𝑑 , so consider the distribution of u1,𝑑 ,
u2,𝑑 , and ˆ𝑢2,𝑑 :

and p𝑑

• Suppose zT

1 = sTA𝑑 + eT

2 = sTB𝑑 + eT
Then, u1,𝑑 , u2,𝑑 and ˆ𝑢2,𝑑 are distributed exactly as in Hyb1,𝑑−1.

2 = sTp𝑑 + 𝑒 (cid:48)

2, and 𝑧 (cid:48)

1, zT

2 for some s

r← Z𝑛

𝑞 , e1, e2 ← 𝐷𝑚

Z,𝜒PRF

and 𝑒 (cid:48)

2 ← 𝐷Z,𝜒PRF

.

• Suppose z1, z2

r← Z𝑚

𝑞 and 𝑧 (cid:48)
2

r← Z𝑞. Then u1,𝑑 , u2,𝑑 and ˆ𝑢2,𝑑 are distributed exactly as in Hyb1,𝑑 . In particular, in

this case, z1, z2, 𝑧 (cid:48)

2 are uniform and entirely independent of all other scheme parameters (e.g., e1, e2).

Thus, we conclude that the components u1,𝑖 , u2,𝑖 , ˆ𝑢 (cid:48)
2,𝑖 are simulated exactly as in either Hyb1,𝑑−1 or Hyb1,𝑑 . Since these
components fully determine the distribution of u2 and u3,𝑖 in Hyb1,𝑑−1 and Hyb1,𝑑 (and via identical relations), we
conclude that if z is sampled from the LWE distribution, then algorithm B successfully simulated Hyb1,𝑑−1 and if z is
(cid:3)
uniformly random, then B successfully simulated Hyb1,𝑑 . The claim now follows by a hybrid argument.

Lemma 6.9. Let 𝜒smudge = 𝜒smudge (𝜆) be a smudging parameter where 𝜒smudge > 𝜆𝜏+𝜔 (1) · (𝑚𝜒PRF)𝜏 , and suppose
moreover that 𝜒 > 𝜆𝜔 (1) · 𝜒smudge. Suppose 𝑚 > 6𝑛 log 𝑞. Then, under the LWE𝑛,𝑚(cid:48),𝑞,𝜒PRF
assumption for some 𝑚(cid:48) =
poly(𝑚, 𝜏, 𝑄) where 𝑄 is a bound on the number of secret-key queries adversary A makes, it holds that for all efficient
distinguishers D, Hyb2(D)

𝑐
≈ Hyb3(D).

Proof. Let 𝑁1 ≤ 𝑄 be the number of secret-key queries algorithm A makes that contains the first authority aid∗
each 𝑑 ∈ [𝑁1 + 1], we define a sequence of intermediate hybrids:

1. For

• Hyb2,𝑑 : Same as Hyb2 except the challenger changes the distribution of 𝑣1,𝑗 :

– If 𝑗 < 𝑑, then the challenger samples 𝑣1,𝑗
– Otherwise, the challenge samples 𝑣1,𝑗 as in Hyb2. Namely, 𝑣1,𝑗 = ˆ𝑢 (cid:48)

r← Z𝑞.

2,1 + ˆuT

2,1H(cid:0)gid𝜌1 ( 𝑗)

(cid:1).

• Hyb(1)
2,𝑑
quantities:

: Same as Hyb2,𝑑 except the challenger changes the distribution of 𝑣𝑖,𝑗 . We start by defining a few useful

– Let 𝛾 = 𝜌1(𝑑). Namely, 𝛾 is the index of the 𝑑 th secret-key query that contains authority aid∗
1.
– Let (gid𝛾, 𝐴𝛾 ) be the 𝛾 th secret-key query that algorithm A makes. Since A is admissible, it must be the
case that 𝐴∗ (cid:42) 𝐴𝛾 , where 𝐴∗ is the set of authorities associated with the challenge ciphertext, so there
exists some other index 1 < 𝑖∗ ≤ ℓ such that aid∗
𝑖∗ ∉ 𝐴𝛾 . Let 𝑖∗ ∈ [ℓ] be the smallest such index where
aid∗

𝑖∗ ∉ 𝐴𝛾 .

– In particular, this means that 𝜌1(𝑑) = 𝛾 and moreover, that 𝜌𝑖∗ ( 𝑗) ≠ 𝛾 for all 𝑗 ∈ [𝑁𝑖∗]. Recall that 𝜌𝑖∗ (·)

𝑖∗, and by construction aid∗

𝑖∗ ∉ 𝐴𝛾 .

2,1 + s and ˆu2,𝑖∗ ← ˆu(cid:48)

2,𝑖∗ − s. Specifically, the challenger

𝑞 , ˆu(cid:48)

ranges over the secret-key query indices that contain aid∗
r← Z𝑚
r← Z𝑚
Then, sample s
constructs components 𝑣𝑖,𝑗 as follows:
r← Z𝑞.
2,𝑖 H(cid:0)gid𝜌𝑖 ( 𝑗)

– If 𝑖 = 1 and 𝑗 < 𝑑, then 𝑣1,𝑗
2,𝑖 + ˆuT
– Otherwise, 𝑣𝑖,𝑗 = ˆ𝑢 (cid:48)

𝑞 , and set ˆu2,1 ← ˆu(cid:48)

2,1, ˆu(cid:48)

2,𝑖∗

(cid:1). In particular, this means that if 𝑖 = 1 and 𝑗 ≥ 𝑑, then

𝑣1,𝑗 = ˆ𝑢 (cid:48)

2,1 + ˆuT

2,1H(cid:0)gid𝜌1 ( 𝑗)

and if 𝑖 = 𝑖∗, then

𝑣𝑖∗,𝑗 = ˆ𝑢 (cid:48)

2,𝑖∗ + ˆuT

2,𝑖∗H(cid:0)gid𝜌𝑖∗ ( 𝑗)

(cid:1) = ˆ𝑢 (cid:48)

2,1 + ( ˆu(cid:48)

2,1)TH(cid:0)gid𝜌1 ( 𝑗)

(cid:1) + sTH(cid:0)gid𝜌1 ( 𝑗)

(cid:1),

(cid:1) = ˆ𝑢 (cid:48)

2,𝑖∗ + ( ˆu(cid:48)

2,𝑖∗)TH(cid:0)gid𝜌𝑖∗ ( 𝑗)

(cid:1) − sTH(cid:0)gid𝜌𝑖∗ ( 𝑗)

(cid:1).

34

• Hyb(2)
2,𝑑
follows:

: Same as Hyb(1)
2,𝑑

except the challenger samples ˆ𝑒𝑖 ← 𝐷Z,𝜒smudge

for each 𝑖 ∈ [𝑄] and modifies 𝑣𝑖,𝑗 as

– If 𝑖 = 1 and 𝑗 ≥ 𝑑, the challenger sets

𝑣1,𝑗 = ˆ𝑢 (cid:48)

2,1 + ( ˆu(cid:48)

2,1)TH(cid:0)gid𝜌1 ( 𝑗)

(cid:1) + (cid:0)sTH(cid:0)gid𝜌1 ( 𝑗)

(cid:1) + ˆ𝑒𝜌1 ( 𝑗)

(cid:1).

– If 𝑖 = 𝑖∗, the challenger sets

𝑣𝑖∗,𝑗 = ˆ𝑢 (cid:48)

2,𝑖∗ + ( ˆu(cid:48)

2,𝑖∗)TH(cid:0)gid𝜌𝑖∗ ( 𝑗)

(cid:1) − (cid:0)sTH(cid:0)gid𝜌𝑖∗ ( 𝑗)

(cid:1) + ˆ𝑒𝜌𝑖∗ ( 𝑗)

(cid:1).

The vectors u3,𝑖 is still computed according to Eq. (6.4): uT

3,𝑖 = (cid:2)𝑣𝑖,1 | · · · | 𝑣𝑖,𝑁𝑖

(cid:3) + eT

3,𝑖 , where e3,𝑖 ← 𝐷 𝑁𝑖
Z,𝜒 .

• Hyb(3)
2,𝑑

: Same as Hyb(2)
2,𝑑

except the challenger replaces sTH(cid:0)gid𝑖

(cid:1) + ˆ𝑒𝑖 with 𝑟𝑖

r← Z𝑞 for each 𝑖 ∈ [𝑄]. Specifically,

the challenger constructs 𝑣𝑖,𝑗 as follows:

– If 𝑖 = 1 and 𝑗 ≥ 𝑑, the challenger sets

𝑣1,𝑗 = ˆ𝑢 (cid:48)

2,1 + ( ˆu(cid:48)

2,1)TH(cid:0)gid𝜌1 ( 𝑗)

(cid:1) + 𝑟𝜌1 ( 𝑗) .

– If 𝑖 = 𝑖∗, the challenger sets

𝑣𝑖∗,𝑗 = ˆ𝑢 (cid:48)

2,𝑖∗ + ( ˆu(cid:48)

2,𝑖∗)TH(cid:0)gid𝜌𝑖∗ ( 𝑗)

(cid:1) − 𝑟𝜌𝑖∗ ( 𝑗) .

• Hyb(4)
2,𝑑

: Same as Hyb(3)
2,𝑑

except the challenger samples 𝑣1,𝑑

r← Z𝑞.

• Hyb(5)
2,𝑑
𝑖 ∈ [𝑄]:

: Same as Hyb(4)
2,𝑑

except the challenger replaces 𝑟𝑖 with sTH(cid:0)gid𝑖

(cid:1) + ˆ𝑒𝑖 where ˆ𝑒𝑖 ← 𝐷Z,𝜒smudge

for all

– If 𝑖 = 1 and 𝑗 = 𝑑 the challenge samples 𝑣1,𝑑
– If 𝑖 = 1 and 𝑗 > 𝑑, the challenger sets

r← Z𝑞.

𝑣1,𝑗 = ˆ𝑢 (cid:48)

2,1 + ( ˆu(cid:48)

2,1)TH(cid:0)gid𝜌1 ( 𝑗)

(cid:1) + (cid:0)sTH(cid:0)gid𝜌1 ( 𝑗)

(cid:1) + ˆ𝑒𝜌1 ( 𝑗)

(cid:1).

– If 𝑖 = 𝑖∗, the challenger sets

𝑣𝑖∗,𝑗 = ˆ𝑢 (cid:48)

2,𝑖∗ + ( ˆu(cid:48)

2,𝑖∗)TH(cid:0)gid𝜌𝑖∗ ( 𝑗)

(cid:1) − (cid:0)sTH(cid:0)gid𝜌𝑖∗ ( 𝑗)

(cid:1) + ˆ𝑒𝜌𝑖∗ ( 𝑗)

(cid:1).

• Hyb(6)
: Same as Hyb(5)
2,𝑑
2,𝑑
– If 𝑖 = 1 and 𝑗 > 𝑑, the challenger sets

except the challenger modifies 𝑣𝑖,𝑗 as follows:

𝑣1,𝑗 = ˆ𝑢 (cid:48)

2,1 + ( ˆu(cid:48)

2,1)TH(cid:0)gid𝜌1 ( 𝑗)

(cid:1) + sTH(cid:0)gid𝜌1 ( 𝑗)

(cid:1).

– If 𝑖 = 𝑖∗, the challenger sets

𝑣𝑖,𝑗 = ˆ𝑢 (cid:48)

2,𝑖∗ + ( ˆu(cid:48)

2,𝑖∗)TH(cid:0)gid𝜌𝑖∗ ( 𝑗)

(cid:1) − sTH(cid:0)gid𝜌𝑖∗ ( 𝑗)

(cid:1).

By construction, Hyb2,1 ≡ Hyb2 and Hyb2,𝑄+1 ≡ Hyb3. We now show that each adjacent pair of hybrids are
indistinguishable.
Claim 6.10. For all distinguishers D, we have that Hyb2,𝑑 (D) ≡ Hyb(1)
Proof. This transition is syntactic. In both experiments, the distribution of ˆu2,1 and ˆu2,𝑖∗ is uniform over Z𝑚
𝑞 .

2,𝑑 (D).

(cid:3)

35

Claim 6.11. Suppose that 𝜒 ≥ 𝜆𝜔 (1) · 𝜒smudge. Then, for all distinguishers D, Hyb(1)

2,𝑑 (D)

𝑠

≈ Hyb(2)

2,𝑑 (D).

Proof. The only difference between Hyb(1)
2,𝑑
construction, the challenger samples ˆ𝑒 𝑗 ← 𝐷Z,𝜒smudge
For 𝑖 ∈ [ℓ] and 𝑗 ∈ [𝑁𝑖 ], let ˆ𝑣𝑖,𝑗 ∈ Z𝑞 denote the value of 𝑣𝑖,𝑗 computed according to the specification of Hyb(1)
2,𝑑
𝑒3,𝑖,𝑘 to denote the 𝑘 th component of e3,𝑖 . Consider the distribution of each component 𝑢3,𝑖,𝑗 of u3,𝑖 :

is the extra ˆ𝑒 𝑗 components in some of the 𝑣𝑖,𝑗 terms. By
𝜆𝜒smudge with overwhelming probability (Fact 3.8).
. Let

and Hyb(2)
2,𝑑
, so | ˆ𝑒 𝑗 | ≤

√

• In Hyb(1)
2,𝑑

, we have 𝑢3,𝑖,𝑗 = ˆ𝑣𝑖,𝑗 + 𝑒3,𝑖,𝑗 .

• In Hyb(2)
2,𝑑

, we have 𝑢3,𝑖,𝑗 = ˆ𝑣𝑖,𝑗 + 𝑒3,𝑖,𝑗 + 𝑐 · ˆ𝑒 𝑗 , where 𝑐 ∈ {−1, 0, 1}. Then, by Lemma 3.15, the distribution of

𝑐 · ˆ𝑒𝑖 + 𝑒3,𝑖 and 𝑒3,𝑖 where 𝑒3,𝑖 ← 𝐷Z,𝜒 is statistically close when 𝜒 ≥ 𝜒smudge · 𝜆𝜔 (1) .

The claim now follows by a hybrid argument.

(cid:3)

Claim 6.12. Suppose 𝑚 > 6𝑛 log 𝑞 and 𝜒smudge > 𝜆𝜏+𝜔 (1) · (𝑚𝜒PRF)𝜏 . Then, under the LWE𝑛,𝑚(cid:48),𝑞,𝜒PRF
assumption for
some 𝑚(cid:48) = poly(𝑚, 𝜏, 𝑄) where 𝑄 is a bound on the number of secret-key queries adversary A makes, it holds that for all
efficient distinguishers D, Hyb(2)

≈ Hyb(3)

𝑐

2,𝑑 (D).

2,𝑑 (D)

Proof. The only difference between these two distributions is that we replace each output sTH(gid𝑖 ) + ˆ𝑒𝑖 of the
r← Z𝑞. This follows by pseudorandomness; specifically, under
lattice-based PRF with truly random strings 𝑟𝜌𝑖 ( 𝑗)
the given hypothesis, Theorem 6.1 holds. Formally, suppose there exists an efficient D such that (cid:12)
2,𝑑 (D) =
1] − Pr[Hyb(3)
(cid:12) = 𝜀. We use D to construct an efficient adversary B that breaks the lattice-based PRF from
Theorem 6.1:

2,𝑑 (D) = 1](cid:12)

(cid:12) Pr[Hyb(2)

1. At the beginning of the game, algorithm B receives matrices D0, D1 ∈ Z𝑚×𝑚

𝑞

from the challenger.

2. Algorithm B runs (B, P1, . . . , Pℓ, aux) ← SampA (1𝜆), except it uses the matrices D0, D1 it received from the chal-
. Let Q = {(gid1, 𝐴1), . . . , (gid𝑄, 𝐴𝑄 )}
). For each 𝑖 ∈ [ℓ], define the

lenger instead of sampling them itself. It also samples A1, . . . , Aℓ
be the set of secret key queries algorithm A makes (in the execution of SampA
mapping 𝜌𝑖 : [𝑁𝑖 ] → [𝑄] exactly as in the specification of Hyb0.

r← Z𝑛×𝑚
𝑞

3. Algorithm B makes queries on inputs gid1, . . . , gid𝑄 . Let 𝑦1, . . . , 𝑦𝑄 ∈ Z𝑞 be the responses.

4. Let (gid𝑑, 𝐴𝑑 ) be the 𝑑 th secret-key query chosen by A. Algorithm B samples ˆu𝑖
Z,𝜒 for each 𝑖 ∈ [ℓ]. It constructs the components 𝑣𝑖,𝑗 as follows:

e3,𝑖 ← 𝐷 𝑁𝑖

r← Z𝑚

𝑞 , ˆ𝑢 (cid:48)
𝑖

r← Z𝑞, and

• If 𝑖 = 1 and 𝑗 < 𝑑, algorithm B samples 𝑣𝑖,𝑗
• If 𝑖 = 1 and 𝑗 ≥ 𝑑, algorithm B sets 𝑣𝑖,𝑗 ← ˆ𝑢 (cid:48)
𝑖∗ + ˆuT
• If 𝑖 = 𝑖∗, algorithm B sets 𝑣𝑖,𝑗 ← ˆ𝑢 (cid:48)
• If 𝑖 ∉ {1, 𝑖∗}, algorithm B sets 𝑣𝑖,𝑗 ← ˆ𝑢 (cid:48)

r← Z𝑞.
1 + ˆuT
𝑖∗H(cid:0)gid𝜌𝑖∗ ( 𝑗)
𝑖 + ˆuT

𝑖 H(cid:0)gid𝜌𝑖 ( 𝑗)

(cid:1).

1H(cid:0)gid𝜌1 ( 𝑗)

(cid:1) + 𝑦𝜌1 ( 𝑗) .

(cid:1) − 𝑦𝜌𝑖∗ ( 𝑗) .

5. Finally, algorithm B samples u1,𝑖

r← Z𝑚

𝑞 and e3,𝑖 ← 𝐷 𝑁𝑖

Z,𝜒 for each 𝑖 ∈ [ℓ], and constructs vectors

2 ←
uT

(cid:213)





𝑖 ∈ [ℓ ]



ˆu𝑖

(cid:12)
(cid:12)
(cid:12)

(cid:213)

ˆ𝑢 (cid:48)
𝑖

𝑖 ∈ [ℓ ]








and uT

3,𝑖 = [𝑣𝑖,1 | · · · | 𝑣𝑖,𝑁𝑖 ] + eT

3,𝑖 according to the specification of Hyb(2)

2,𝑑

and Hyb(3)
2,𝑑

.

6. Algorithm B gives the challenge ({(A𝑖, uT

1,𝑖 )}𝑖 ∈ [ℓ ], B, uT

2, {uT

3,𝑖 }𝑖 ∈ [ℓ ], aux) to D and outputs whatever D outputs.

36

By construction, the components ({A𝑖, uT
Consider now the distributions of u2 and u3,𝑖 that algorithm B induces:

1,𝑖 )}𝑖 ∈ [ℓ ], B, {P𝑖 }𝑖 ∈ [ℓ ], aux) are distributed exactly as in Hyb(2)

2,𝑑

and Hyb(3)
2,𝑑

.

• Suppose 𝑦𝑖 = sTH(gid𝑖 ) + ˆ𝑒𝑖 where s

r← Z𝑚

𝑞 and ˆ𝑒𝑖 ← 𝐷Z,𝜒smudge

. In this case, algorithm B perfectly simulates an

execution of Hyb(2)
2,𝑑

with secret s, and components ˆu2,𝑖 = ˆu𝑖 and ˆ𝑢 (cid:48)

2,𝑖 = ˆ𝑢 (cid:48)

𝑖 for all 𝑖 ∈ [ℓ].

• Suppose 𝑦𝑖
2,𝑖 = ˆ𝑢 (cid:48)
and ˆ𝑢 (cid:48)

r← Z𝑞. Then, algorithm B perfectly simulates an execution of Hyb(3)
2,𝑑
𝑖 for all 𝑖 ∈ [ℓ].

with components ˆu2,𝑖 = ˆu𝑖

Thus algorithm B breaks security of the lattice-based PRF in Theorem 6.1 with advantage 𝜀 and the claim follows. (cid:3)

Claim 6.13. For all distinguishers D, we have that Hyb(3)

2,𝑑 (D) ≡ Hyb(4)

2,𝑑 (D).

Proof. This is purely syntactic. The only difference between these two distributions is the distribution of 𝑣1,𝑑 . By
construction of 𝑖∗ (see the description of Hyb(1)
), we have that 𝜌𝑖∗ ( 𝑗) ≠ 𝜌1(𝑑) for all 𝑗 ∈ [𝑁𝑖∗]. Moreover, 𝜌1(·)
2,𝑑
is an injective function so 𝜌1( 𝑗) ≠ 𝜌1(𝑑) for all 𝑗 > 𝑑. This means the only component in hybrids Hyb(3)
2,𝑑 (D) and
Hyb(4)
2,𝑑 (D) that depends on 𝑟𝜌1 (𝑑) is 𝑣1,𝑑 . Finally, 𝑟𝑑 is uniform over Z𝑞 and independent of all other quantities, so the
is also uniform. This is identical to the distribution in Hyb(4)
distribution of 𝑣1,𝑑 in Hyb(3)
(cid:3)
2,𝑑
2,𝑑

.

Claim 6.14. Under the conditions of Claim 6.12, for all efficient distinguishers D, Hyb(4)

2,𝑑 (D)

Proof. Follows by a similar argument as in the proof of Claim 6.12.

𝑐

≈ Hyb(5)

2,𝑑 (D).

Claim 6.15. Under the conditions of Claim 6.11, for all distinguishers D, Hyb(5)

2,𝑑 (D)

Proof. Follows by the same argument as the proof of Claim 6.11.

Claim 6.16. For all distinguishers D, we have that Hyb(6)

2,𝑑 (D) ≡ Hyb2,𝑑+1(D).

Proof. Follows by the same argument as the proof of Claim 6.10.

𝑠

≈ Hyb(6)

2,𝑑 (D).

(cid:3)

(cid:3)

(cid:3)

Combining Claims 6.10 to 6.16, the output distributions of Hyb2 and Hyb3 are computationally indistinguishable. (cid:3)
Lemma 6.17. Suppose 𝑚 > 6𝑛 log 𝑞, 𝜒smudge > 𝜆𝜏+𝜔 (1) · (𝑚𝜒PRF)𝜏 , and 𝜒 > 𝜆𝜔 (1) · 𝜒smudge. Then, under the
assumption for some 𝑚(cid:48) = poly(𝑚, 𝜏, 𝑄) where 𝑄 is a bound on the number of secret-key queries adversary
LWE𝑛,𝑚(cid:48),𝑞,𝜒PRF
𝑐
≈ Hyb4(D).
A makes, it holds that for all efficient distinguishers D, Hyb3(D)

Proof. First, we note that by construction, in Hyb3 and Hyb4, the vector u3 is independent of ˆu2,1 and ˆ𝑢 (cid:48)
2,1. The only
r← Z𝑞, this
component in Hyb3 and Hyb4 that depends on ˆu2,1 and ˆ𝑢 (cid:48)
𝑞 and ˆ𝑢 (cid:48)
2,1
means that the distribution of u2 is uniform over Z𝑚+1
and independent of all other components in Hyb3 and Hyb4.
Thus, it suffices to reason about the distribution of the components of u3,𝑖 (for 𝑖 > 1) in the two experiments (all other
components are identically distributed). To do so, we define a sequence of hybrid experiments indexed by 𝑑 ∈ [2, ℓ]:

2,1 is the vector u2. Since ˆu2,1

r← Z𝑚

𝑞

• Hyb3,𝑑 : Same as Hyb3 except the challenger changes the distribution of 𝑣𝑖,𝑗 :

– If 𝑖 < 𝑑, the challenger samples 𝑣𝑖,𝑗
– If 𝑖 ≥ 𝑑, the challenger sets 𝑣𝑖,𝑗 ← ˆ𝑢 (cid:48)

r← Z𝑞.
2,𝑖 + ˆuT

2,𝑖 H(cid:0)gid𝜌𝑖 ( 𝑗)

(cid:1).

• Hyb(1)
3,𝑑

: Same as Hyb3,𝑑 except the challenger changes the distribution of 𝑣𝑑,𝑗 :

– If 𝑖 < 𝑑, the challenger samples 𝑣𝑖,𝑗
– If 𝑖 = 𝑑, the challenger sets 𝑣𝑑,𝑗 ← ˆ𝑢 (cid:48)
– If 𝑖 > 𝑑, the challenger sets 𝑣𝑖,𝑗 ← ˆ𝑢 (cid:48)

r← Z𝑞.
2,𝑑 + (cid:0) ˆuT
2,𝑖 + ˆuT

2,𝑑 H(cid:0)gid𝜌𝑑 ( 𝑗)
(cid:1).
2,𝑖 H(cid:0)gid𝜌𝑖 ( 𝑗)

(cid:1) + ˆ𝑒𝜌𝑑 ( 𝑗)

(cid:1) where ˆ𝑒𝜌𝑑 ( 𝑗) ← 𝐷Z,𝜒smudge

.

37

• Hyb(2)
3,𝑑

: Same as Hyb(1)
3,𝑑

except the challenger sets 𝑣𝑑,𝑗 ← ˆ𝑢 (cid:48)

2,𝑑 + 𝑟𝜌𝑑 ( 𝑗) where 𝑟𝜌𝑑 ( 𝑗)

r← Z𝑞.

In all experiments, each vector u3,𝑖 is still constructed from 𝑣𝑖,𝑗 and e3,𝑖 ← 𝐷 𝑁𝑖
Z,𝜒 according to Eq. (6.4). By construction
Hyb3,2 ≡ Hyb3 and Hyb3,ℓ ≡ Hyb4. We now show that each adjacent pair of hybrid experiments are indistinguishable.

Claim 6.18. Suppose 𝜒 ≥ 𝜆𝜔 (1) · 𝜒smudge. Then, for all distinguishers D, Hyb3,𝑑 (D)
Proof. This follows via a similar argument as the proof of Claim 6.11. Specifically, the only difference between Hyb3,𝑑
and Hyb(1)
is the extra ˆ𝑒𝜌𝑑 ( 𝑗) term in the components 𝑣𝑑,𝑗 . By construction, the challenger samples ˆ𝑒𝜌𝑑 (𝑖) ← 𝐷Z,𝜒smudge
,
3,𝑑
√
𝜆𝜒smudge with overwhelming probability (Fact 3.8). For 𝑗 ∈ [𝑁𝑑 ], let ˆ𝑣𝑑,𝑗 ∈ Z𝑞 denote the value of
so | ˆ𝑒𝜌𝑑 (𝑖) | ≤
𝑣𝑑,𝑗 computed according to the specification of Hyb3,𝑑 . Let 𝑒3,𝑑,𝑗 denote the 𝑗 th component of e3,𝑑 . Consider the
distribution of each component 𝑢3,𝑑,𝑗 of u3,𝑑 :

3,𝑑 (D).

𝑠

≈ Hyb(1)

• In Hyb3,𝑑 , 𝑢3,𝑑,𝑗 = ˆ𝑣𝑑,𝑗 + 𝑒3,𝑑,𝑗 .

• In Hyb(1)
3,𝑑

, 𝑢3,𝑑,𝑗 = ˆ𝑣𝑑,𝑗 + 𝑒3,𝑑,𝑗 + ˆ𝑒𝜌𝑑 ( 𝑗) . By Lemma 3.15, the distribution of ˆ𝑒𝜌𝑑 ( 𝑗) + 𝑒3,𝑑,𝑗 and 𝑒3,𝑑,𝑗 where

𝑒3,𝑑,𝑗 ← 𝐷Z,𝜒 is statistically close when 𝜒 ≥ 𝜒smudge · 𝜆𝜔 (1) .

The claim now follows by a hybrid argument.

(cid:3)

𝑐

3,𝑑 (D)

≈ Hyb(2)

Claim 6.19. Suppose 𝑚 > 6𝑛 log 𝑞 and 𝜒smudge > 𝜆𝜏+𝜔 (1) · (𝑚𝜒PRF)𝜏 . Then, under the LWE𝑛,𝑚(cid:48),𝑞,𝜒PRF
assumption for
some 𝑚(cid:48) = poly(𝑚, 𝜏, 𝑄) where 𝑄 is a bound on the number of secret-key queries adversary A makes, it holds that for all
efficient distinguishers D, Hyb(1)

3,𝑑 (D).
Proof. The only difference between these two distributions is that we replace each output ˆuT
2,𝑑 H(gid𝑖 ) + ˆ𝑒𝑖 of the
r← Z𝑞 for each 𝑖 ∈ [𝑄] (technically, for only the subset of [𝑄] that is
lattice-based PRF with a truly random string 𝑟𝑖
in the image of 𝜌𝑑 ). This follows by pseudorandomness; specifically, under the given hypothesis, Theorem 6.1 holds.
The argument is a simpler version of the proof of Claim 6.12. Formally, suppose there exists an efficient distinguisher
D such that (cid:12)
3,𝑑 (D) = 1] − Pr[Hyb(2)
(cid:12) = 𝜀. We use D to construct an efficient adversary B that
breaks the lattice-based PRF from Theorem 6.1:

3,𝑑 (D) = 1](cid:12)

(cid:12) Pr[Hyb(1)

1. At the beginning of the game, algorithm B receives matrices D0, D1 ∈ Z𝑚×𝑚

𝑞

from the challenger.

2. Algorithm B runs (B, P1, . . . , Pℓ, aux) ← SampA (1𝜆), except it uses the matrices D0, D1 it received from the chal-
. Next, let Q = {(gid1, 𝐴1), . . . , (gid𝑄, 𝐴𝑄 )}
). For each 𝑖 ∈ [𝑄], define the

lenger instead of sampling them itself. It samples A1, . . . , Aℓ
be the set of secret key queries algorithm A makes (in the execution of SampA
mapping 𝜌𝑖 : [𝑁𝑖 ] → [𝑄] exactly as in the specification of Hyb0.

r← Z𝑛×𝑚
𝑞

3. Algorithm B makes queries on inputs gid1, . . . , gid𝑄 . Let 𝑦1, . . . , 𝑦𝑄 ∈ Z𝑞 be the responses.

4. Algorithm B samples u1,𝑖

r← Z𝑚

5. For each 𝑖 > 𝑑, algorithm B samples ˆu𝑖
𝑗 ∈ [𝑁𝑖 ], it constructs 𝑣𝑖,𝑗 as follows:

𝑞 for each 𝑖 ∈ [ℓ] and u2
r← Z𝑚

r← Z𝑚+1
𝑞

.

𝑞 . For 𝑖 ≥ 𝑑, it also samples ˆ𝑢 (cid:48)
𝑖

r← Z𝑞. Then, for each 𝑖 ∈ [ℓ] and

• If 𝑖 < 𝑑, it samples 𝑣𝑖,𝑗
• If 𝑖 = 𝑑, it sets 𝑣𝑑,𝑗 ← ˆ𝑢 (cid:48)
• If 𝑖 > 𝑑, it sets 𝑣𝑖,𝑗 ← ˆ𝑢 (cid:48)

r← Z𝑞.
𝑑 + 𝑦𝜌𝑑 ( 𝑗) .
𝑖 + ˆuT

𝑖 H(cid:0)gid𝜌𝑖 ( 𝑗)

(cid:1).

Finally, for each 𝑖 ∈ [ℓ], it samples e3,𝑖 ← 𝐷 𝑁𝑖
2, {uT
({(A𝑖, uT

1,𝑖 )}𝑖 ∈ [ℓ ], B, uT

3,𝑖 }𝑖 ∈ [ℓ ], aux) to D. Algorithm B outputs whatever D outputs.

Z,𝜒 and sets uT

3,𝑖 = [𝑣𝑖,1 | · · · | 𝑣𝑖,𝑁𝑖 ] + eT

3,𝑖 . It gives the challenge

By construction, the components ({(A𝑖, uT
Consider now the distribution of u3,𝑖 that algorithm B induces:

1,𝑖 )}𝑖 ∈ [ℓ ], B, uT

2, {P𝑖 }𝑖 ∈ [ℓ ], aux) are distributed exactly as in Hyb(1)

3,𝑑

and Hyb(2)
3,𝑑

.

38

• Suppose 𝑦𝑖 = sTH(gid𝑖 ) + ˆ𝑒𝑖 where s

r← Z𝑚
with ˆu2,𝑑 = s and ˆu2,𝑖 = ˆu𝑖 for 𝑖 > 𝑑.

𝑞 and ˆ𝑒𝑖 ← 𝐷Z,𝜒smudge

execution of Hyb(1)
3,𝑑

. In this case, algorithm B perfectly simulates an

• Suppose 𝑦𝑖

r← Z𝑞. Then, algorithm B perfectly simulates an execution of Hyb(2)
3,𝑑

with ˆu2,𝑖 = ˆu𝑖 for 𝑖 > 𝑑.

Thus, algorithm B breaks security of the lattice-based PRF in Theorem 6.1 with advantage 𝜀 and the claim follows. (cid:3)

Claim 6.20. For all distinguishers D, Hyb(2)

3,𝑑 (D) ≡ Hyb3,𝑑+1(D).

Proof. This is a syntactic change and follows from the fact that 𝜌𝑑 is an injective function. Since each 𝑟𝜌𝑑 ( 𝑗) is uniform
and independent of all other components, the distribution of 𝑣𝑑,𝑗 in Hyb(2)
for all 𝑗 ∈ [𝑁𝑑 ] is uniform over Z𝑞, which
3,𝑑
is precisely the distribution in Hyb3,𝑑+1.
(cid:3)
Combining Claims 6.18 to 6.20, the output distributions of Hyb3 and Hyb4 are computationally indistinguishable. (cid:3)

The claim follows by combining Lemmas 6.7 to 6.9 and 6.17.

(cid:3)

and Hyb(main)

To complete the proof, we show that if there exists an adversary A that can distinguish between the main hybrids
Hyb(main)
in the proof of Theorem 6.4 with non-negligible advantage 𝜀, then we can construct an
0
efficient algorithm B such that Adv(post)
(𝜆) = 𝜀 in the evasive LWE assumption (Assumption 3.16) and with respect
to the sampling algorithm SampA

B

1

:

1. At the beginning of the game, algorithm B receives an evasive LWE challenge ({(A𝑖, zT

1,𝑖 )}𝑖 ∈ [ℓ ], B, zT

2, {K𝑖 }𝑖 ∈ [ℓ ], aux)

where A𝑖 ∈ Z𝑛×𝑚

𝑞

, z1,𝑖 ∈ Z𝑚

𝑞 , B ∈ Z𝑛ℓ×(𝑚+1)

𝑞

, z2 ∈ Z𝑚+1

𝑞

, K𝑖 ∈ Z𝑚ℓ×𝑁𝑖
𝑞

, and aux = (𝑟, D0, D1).

2. Algorithm B starts running algorithm A with randomness 𝑟 . Algorithm A outputs

• A set of corrupted authorities C ⊂ AU and their public keys pkaid = (Aaid, Baid, paid) for each aid ∈ C.
• A list of non-corrupted authorities N ⊆ AU.
• A list of secret-key queries Q = {(gid𝑖, 𝐴𝑖 )}𝑖 ∈ [𝑄 ] where each 𝐴𝑖 ⊂ N .
• A pair of challenge messages 𝜇0, 𝜇1 ∈ {0, 1} and a set of authorities 𝐴∗ ⊆ C ∪ N .

3. Let 𝐴∗ ∩ N = {aid∗

1, . . . , aid∗

ℓ }. Algorithm B parses B as

B =









1

Baid∗
...
Baid∗

ℓ

1

paid∗
...
paid∗

ℓ

∈ Z𝑛ℓ×(𝑚+1)
𝑞

,









𝑞

𝑖 ∈ Z𝑛

𝑖 ∈ Z𝑛×𝑚

and paid∗

where Baid∗

𝑞 . In addition, for each 𝑖 ∈ [ℓ], it sets Aaid∗
4. Let Q = {(𝐴1, gid1), . . . , (𝐴𝑄, gid𝑄 )}. For each 𝑖 ∈ [𝑄], the challenger partitions 𝐴𝑖 = 𝐴𝑖,chal ∪ ¯𝐴𝑖,chal ⊂ N
where 𝐴𝑖,chal ⊂ 𝐴∗ consists of the authorities appearing in the challenge ciphertext and ¯𝐴𝑖,chal = 𝐴 \ 𝐴𝑖,chal
consists of the authorities that do not appear in the challenge ciphertext.

𝑖 ← A𝑖 .

5. Note that because B runs A with the same randomness as SampA

, the queries A outputted in the invocation

exactly coincide with those in B’s execution. Algorithm B now responds as follows:

of SampA

• Public keys for non-corrupted authorities: Algorithm B constructs the public keys for authorities in

N ∩ 𝐴∗ and N \ 𝐴∗ as follows:

– For each aid∗
– For authorities aid ∈ N \ 𝐴∗, the challenger samples (Aaid, tdaid) ← TrapGen(1𝑛, 𝑞, 𝑚), paid

𝑖 ∈ N ∩ 𝐴∗, algorithm B sets pkaid∗

= (Aaid∗

, Baid∗

, paid∗

𝑖 ).

𝑖

𝑖

𝑖

and Baid ← Z𝑛×𝑚

𝑞

. It sets the public key to pkaid = (Aaid, Baid, paid).

r← Z𝑛
𝑞

39

• Secret keys: We start by showing how to construct the secret keys corresponding to the honest authorities

appearing in the challenge ciphertext from the components in K1, . . . , Kℓ :

– By construction, 𝑁𝑖 ∈ [𝑄] is the number of indices 𝑗 ∈ [𝑄] where aid∗

𝑖 ∈ 𝐴 𝑗 . Suppose authority
for (sorted) indices 𝑗1, . . . , 𝑗𝑁𝑖 ∈ [𝑄]. Define the mapping

𝑖 is contained in the sets 𝐴 𝑗1, . . . , 𝐴 𝑗𝑁𝑖

– For each 𝑖 ∈ [ℓ] and 𝑗 ∈ [𝑁𝑖 ], let skaid∗

aid∗
𝜌𝑖 : [𝑁𝑖 ] → [𝑄] that maps ℓ ∈ [𝑁𝑖 ] ↦→ 𝑗ℓ ∈ [𝑄]. This is the definition from the proof of Claim 6.6.
𝑞 denotes the 𝑗 th column of K𝑖 .
Then, for each 𝑖 ∈ [ℓ] and authority aid ∈ ¯𝐴𝑖,chal, the challenger computes rgid𝑖 ← H(gid𝑖 ) and sam-
ples skaid,gid𝑖 = uaid,gid𝑖 ← (Aaid)−1
𝜒 (paid + Baidrgid𝑖 ) using the trapdoor tdaid (which B sampled when
constructing the public key). The challenger responds to the secret-key query (gid𝑖, 𝐴𝑖 ) with the set
{skaid,gid𝑖 }aid∈𝐴𝑖 .

← k𝑖,𝑗 where k𝑖,𝑗 ∈ Z𝑚

𝑖 ,gid𝜌𝑖 ( 𝑗 )

• Challenge ciphertext: Algorithm B starts by parsing zT

2 = [ˆzT

r← Z𝑛

𝑞 and e1,aid ← 𝐷𝑚

2 | 𝑧3] where ˆz2 ∈ Z𝑚
Z,𝜒 and computes cT

𝑞 and 𝑧3 ∈ Z𝑞. For each
.

aidAaid + eT

= sT

1,aid

1,aid

aid ∈ 𝐴∗ ∩ C, the challenger samples said
For aid∗
𝑖 ∈ 𝐴∗ ∩ N , it defines c1,aid∗

(cid:32)

(cid:110)

(cid:111)

cT
1,aid

ct =

aid∈𝐴∗

, (cid:213)
aid∈𝐴∗∩C

𝑖 ← z1,𝑖 . It now constructs the challenge ciphertexts as
(cid:33)

aidBaid + ˆzT
sT

2 , (cid:213)

aidpaid + 𝑧3 + 𝜇0 · (cid:98)𝑞/2(cid:101)
sT

.

aid∈𝐴∗∩C

6. At the end of the game, algorithm A outputs a bit 𝑏 ∈ {0, 1}. Algorithm B outputs the same bit.

, the public keys for the non-corrupted authorities are distributed exactly as in
By construction of B and SampA
and Hyb(main)
the real scheme (which corresponds to the distribution in Hyb(main)
). The secret-key queries are also
distributed as in the real scheme. To verify this, consider again the 𝑖th secret-key query (gid𝑖, 𝐴𝑖 ) and once more
partition 𝐴𝑖 = 𝐴𝑖,chal ∪ ¯𝐴𝑖,chal where 𝐴𝑖,chal = 𝐴𝑖 ∩ 𝐴∗. Consider the secret-key components {skaid,gid𝑖 }aid∈𝐴𝑖 chosen by
the challenger:

1

0

• When aid ∈ ¯𝐴𝑖,chal, the secret key skaid,gid𝑖
).

distribution in Hyb(main)

and Hyb(main)

1

0

is sampled exactly as in the real scheme (which coincides with the

• For each 𝑖 ∈ [ℓ] and 𝑗 ∈ [𝑁𝑖 ], we have that skaid∗

𝑖 ,gid𝜌𝑖 ( 𝑗 )

← k𝑖,𝑗 . By construction of k𝑖,𝑗 , this is equal to

k𝑖,𝑗 ← (A𝑖 )−1

𝜒 (paid∗

𝑖 + Baid∗

𝑖 · H(gid𝜌𝑖 ( 𝑗) )),

which is precisely the secret key distribution for the real scheme (which coincides with the distribution in
Hyb(main)
0

and Hyb(main)

).

1

It suffices to consider the distribution of the challenge ciphertext:

• Suppose zT
can write eT

1,𝑖 = sT
2 = [ˆeT

1,𝑖 and zT
𝑖 A𝑖 + eT
2 | 𝑒3] where ˆe2 ∈ Z𝑚

2 = sTB + eT

2 where s𝑖

Z,𝜒 . We
𝑞 and 𝑒3 ∈ Z𝑞. Then, by construction of algorithm B, the following hold:

Z,𝜒 and e2 ← 𝐷𝑚+1

ℓ ], e1,𝑖 ← 𝐷𝑚

𝑞 , sT ← [sT

1 | · · · | sT

r← Z𝑛

1,𝑖 = sT

𝑖 Aaid∗

= zT
– cT
1,aid∗
𝑖
2 = (cid:205)𝑖 ∈ [ℓ ] sT
– ˆzT
– 𝑧3 = (cid:205)𝑖 ∈ [ℓ ] sT

𝑖 + eT
𝑖 + ˆeT
2.
𝑖 + 𝑒3.

𝑖 Baid∗
𝑖 paid∗

1,𝑖 for each aid∗

𝑖 ∈ 𝐴∗ ∩ N .

This corresponds to a valid ciphertext where the secret keys associated with authority aid∗
𝑖 ∈ 𝐴∗ ∩ N is s𝑖 .
Moreover, the randomness e1,𝑖 , ˆe2, and 𝑒3 are all distributed exactly as in the real scheme. The ciphertext
components associated with the corrupted authorities aid ∈ 𝐴∗ ∩ C are simulated exactly as in the real scheme.
This precisely coincides with the distribution in Hyb(main)
𝑞 for all 𝑖 ∈ [ℓ] and z2

0
is uniform and independent over Z𝑚
. In this case c1,aid∗
𝑞
𝑖 ∈ 𝐴∗ ∩ N . Moreover, since z2 is uniform and independent of all other quantities, the second and
𝑞 and Z𝑞, respectively. This precisely coincides with the

• Suppose z1,𝑖
for all aid∗
third ciphertexts components are also uniform over Z𝑚
distribution in Hyb(main)

r← Z𝑚+1
𝑞

r← Z𝑚

.

.

𝑖

1

40

We conclude that Adv(post)

B

(𝜆) = 𝜀 in the evasive LWE assumption (Assumption 3.16).

(cid:3)

By an identical argument, we can show that under the evasive LWE assumption, for all adversaries A, the output
distributions of Hyb(main)
(A) are also computationally indistinguishable. Static security of
(cid:3)
Construction 6.2 holds.

(A) and Hyb(main)

2

1

Parameter setting. Let 𝜆 be a security parameter. We now instantiate Construction 6.2 as follows:

• Let the lattice dimension be 𝑛 = 𝜆1/𝜀 for some constant 𝜀 > 0.

• We can set the length of the identities gid to be 𝜏 = 𝜆.
• For security (Theorem 6.4), we require that 𝜒smudge > 𝜆𝜆+𝜔 (1) (𝑚𝜒PRF)𝜆+1 and 𝜒 > 𝜆𝜔 (1) ℓ 𝜒smudge. Each of
ℓ = ℓ (𝜆), 𝑚 = 𝑚(𝜆), 𝜒PRF = 𝜒PRF (𝜆) are polynomially-bounded. Thus, we can set 𝜒 = 2 ˜𝑂 (𝑛𝜀 ) to satisfy these
requirements, where ˜𝑂 (·) suppresses constant and logarithmic factors.

• To support arbitrary polynomial-size ciphertext policies, we set the bound 𝐿 = 2𝜆 in Theorem 6.3. To ensure
correctness, we can set 𝑚 = 𝑂 (𝑛 log 𝑞) and 𝑞 = 𝑂 (2𝜆𝑚𝜆𝜒 2 + (𝜆𝑚𝜒PRF)𝜆+1 𝜒). Setting 𝑞 = 2 ˜𝑂 (𝑛𝜀 ) suffices to
satisfy these requirements.

This yields the following corollary:

Corollary 6.21 (Multi-Authority ABE for Subset Policies from Evasive LWE). Assuming polynomial hardness of LWE
and of the evasive LWE assumption (both with a sub-exponential modulus-to-noise ratio), there exists a statically-secure
multi-authority ABE for subset policies (of arbitrary polynomial size).

Acknowledgments

We thanks the TCC reviewers for helpful suggestions. B. Waters is supported by NSF CNS-1908611, a Simons
Investigator award, and the Packard Foundation Fellowship. D. J. Wu is supported by NSF CNS-2151131, CNS-2140975,
a Microsoft Research Faculty Fellowship, and a Google Research Scholar award.

References

[ABB10a]

Shweta Agrawal, Dan Boneh, and Xavier Boyen. Efficient lattice (H)IBE in the standard model.
EUROCRYPT, pages 553–572, 2010.

In

[ABB10b]

Shweta Agrawal, Dan Boneh, and Xavier Boyen. Lattice basis delegation in fixed dimension and shorter-
ciphertext hierarchical IBE. In CRYPTO, pages 98–115, 2010.

[Ajt96]

Mikl´os Ajtai. Generating hard instances of lattice problems (extended abstract). In STOC, pages 99–108,
1996.

[BCD+16]

Joppe W. Bos, Craig Costello, L´eo Ducas, Ilya Mironov, Michael Naehrig, Valeria Nikolaenko, Ananth
Raghunathan, and Douglas Stebila. Frodo: Take off the ring! practical, quantum-secure key exchange
from LWE. In ACM CCS, pages 1006–1018, 2016.

[BCTW16] Zvika Brakerski, David Cash, Rotem Tsabary, and Hoeteck Wee. Targeted homomorphic attribute-based

encryption. In TCC, pages 330–360, 2016.

[BDE+18]

Jonathan Bootle, Claire Delaplace, Thomas Espitau, Pierre-Alain Fouque, and Mehdi Tibouchi. LWE
without modular reduction and improved side-channel attacks against BLISS. In ASIACRYPT, pages
494–524, 2018.

[Bei96]

Amos Beimel. Secure Schemes for Secret Sharing and Key Distribution. PhD thesis, Technion, 1996.

41

[BLMR13] Dan Boneh, Kevin Lewi, Hart William Montgomery, and Ananth Raghunathan. Key homomorphic prfs

and their applications. In CRYPTO, pages 410–428, 2013.

[BPR12]

Abhishek Banerjee, Chris Peikert, and Alon Rosen. Pseudorandom functions and lattices. In EUROCRYPT,
pages 719–737, 2012.

[BR93]

Mihir Bellare and Phillip Rogaway. Random oracles are practical: A paradigm for designing efficient
protocols. In ACM CCS, pages 62–73, 1993.

[BTVW17] Zvika Brakerski, Rotem Tsabary, Vinod Vaikuntanathan, and Hoeteck Wee. Private constrained prfs (and

more) from LWE. In TCC, pages 264–302, 2017.

[BV22]

[CC09]

Zvika Brakerski and Vinod Vaikuntanathan. Lattice-inspired broadcast encryption and succinct ciphertext-
policy ABE. In ITCS, pages 28:1–28:20, 2022.

Melissa Chase and Sherman S. M. Chow. Improving privacy and security in multi-authority attribute-based
encryption. In ACM CCS, pages 121–130, 2009.

[Cha07]

Melissa Chase. Multi-authority attribute based encryption. In TCC, pages 515–534, 2007.

[CHKP10] David Cash, Dennis Hofheinz, Eike Kiltz, and Chris Peikert. Bonsai trees, or how to delegate a lattice

basis. In EUROCRYPT, pages 523–552, 2010.

[CVW18] Yilei Chen, Vinod Vaikuntanathan, and Hoeteck Wee. GGH15 beyond permutation branching programs:

Proofs, attacks, and candidates. In CRYPTO, pages 577–607, 2018.

[DKW21a] Pratish Datta, Ilan Komargodski, and Brent Waters. Decentralized multi-authority ABE for DNFs from

LWE. In EUROCRYPT, pages 177–209, 2021.

[DKW21b] Pratish Datta, Ilan Komargodski, and Brent Waters. Decentralized multi-authority ABE for ncˆ1 from

computational-bdh. IACR Cryptol. ePrint Arch., page 1325, 2021.

[GGSW13] Sanjam Garg, Craig Gentry, Amit Sahai, and Brent Waters. Witness encryption and its applications. In

STOC, pages 467–476, 2013.

[GLW21]

Rishab Goyal, Jiahui Liu, and Brent Waters. Adaptive security via deletion in attribute-based encryption:
Solutions from search assumptions in bilinear groups. In ASIACRYPT, pages 311–341, 2021.

[GPSW06] Vipul Goyal, Omkant Pandey, Amit Sahai, and Brent Waters. Attribute-based encryption for fine-grained

access control of encrypted data. In ACM CCS, pages 89–98, 2006.

[GPV08]

Craig Gentry, Chris Peikert, and Vinod Vaikuntanathan. Trapdoors for hard lattices and new cryptographic
constructions. In STOC, pages 197–206, 2008.

[Kim19]

Sam Kim. Multi-authority attribute-based encryption from LWE in the OT model. IACR Cryptol. ePrint
Arch., page 280, 2019.

[LCLS08] Huang Lin, Zhenfu Cao, Xiaohui Liang, and Jun Shao. Secure threshold multi authority attribute based

encryption without a central authority. In INDOCRYPT, pages 426–436, 2008.

[LW11]

[LW15]

Allison B. Lewko and Brent Waters. Decentralizing attribute-based encryption. In EUROCRYPT, pages
568–588, 2011.

Vadim Lyubashevsky and Daniel Wichs. Simple lattice trapdoor sampling from a broad class of distribu-
tions. In PKC, pages 716–730, 2015.

[MKE08]

Sascha M¨uller, Stefan Katzenbeisser, and Claudia Eckert. Distributed attribute-based encryption. In ICISC,
pages 20–36, 2008.

42

[MP12]

[Reg05]

[RW15]

Daniele Micciancio and Chris Peikert. Trapdoors for lattices: Simpler, tighter, faster, smaller. In EURO-
CRYPT, pages 700–718, 2012.

Oded Regev. On lattices, learning with errors, random linear codes, and cryptography. In STOC, pages
84–93, 2005.

Yannis Rouselakis and Brent Waters. Efficient statically-secure large-universe multi-authority attribute-
based encryption. In Financial Cryptography and Data Security, pages 315–332, 2015.

[SW05]

Amit Sahai and Brent Waters. Fuzzy identity-based encryption. In EUROCRYPT, pages 457–473, 2005.

[Tsa19]

Rotem Tsabary. Fully secure attribute-based encryption for t-CNF from LWE. In CRYPTO, pages 62–85,
2019.

[Tsa22]

Rotem Tsabary. Candidate witness encryption from lattice techniques. In CRYPTO, 2022.

[VWW22] Vinod Vaikuntanathan, Hoeteck Wee, and Daniel Wichs. Witness encryption and null-IO from evasive

LWE. In ASIACRYPT, 2022.

[Wee22]

Hoeteck Wee. Optimal broadcast encryption and CP-ABE from evasive lattice assumptions. In EURO-
CRYPT, 2022.

[WFL19]

Zhedong Wang, Xiong Fan, and Feng-Hao Liu. FE for inner products and its application to decentralized
ABE. In PKC, pages 97–127, 2019.

43
