# traditional broadcast encryption, there are no long-term secrets in distributed broadcast encryption and

Distributed Broadcast Encryption from Lattices

Jeffrey Champion
UT Austin
jchampion@utexas.edu

David J. Wu
UT Austin
dwu4@cs.utexas.edu

Abstract

A broadcast encryption scheme allows a user to encrypt a message to 𝑁 recipients with a ciphertext
whose size scales sublinearly with 𝑁 . While broadcast encryption enables succinct encrypted broadcasts,
it also introduces a strong trust assumption and a single point of failure; namely, there is a central
authority who generates the decryption keys for all users in the system. Distributed broadcast encryption
offers an appealing alternative where there is a one-time (trusted) setup process that generates a set of
public parameters. Thereafter, users can independently generate their own public keys and post them
to a public-key directory. Moreover, anyone can broadcast an encrypted message to any subset of user
public keys with a ciphertext whose size scales sublinearly with the size of the broadcast set. Unlike
traditional broadcast encryption, there are no long-term secrets in distributed broadcast encryption and
users can join the system at any time (by posting their public key to the public-key directory).

Previously, distributed broadcast encryption schemes were known from standard pairing-based
assumptions or from powerful tools like indistinguishability obfuscation or witness encryption. In this
work, we provide the first distributed broadcast encryption scheme from a falsifiable lattice assumption.
Specifically, we rely on the ℓ-succinct learning with errors (LWE) assumption introduced by Wee
(CRYPTO 2024). Previously, the only lattice-based candidate for distributed broadcast encryption goes
through general-purpose witness encryption, which in turn is only known from the private-coin evasive
LWE assumption, a strong and non-falsifiable lattice assumption. Along the way, we also describe a
more direct construction of broadcast encryption from lattices.

1 Introduction

Suppose a user wants to encrypt a message to a set of users 𝑆. With vanilla public-key encryption, the
encrypter would separately encrypt the message under each user’s public key, and then broadcast the
set of |𝑆 | ciphertexts. Each user can read the message by decrypting their respective ciphertext in the
broadcast. In this case, the size of the encrypted broadcast scales linearly with the size of the set |𝑆 |.
Broadcast encryption [FN93] provides an elegant approach for achieving succinct encrypted broadcasts.
With broadcast encryption, the encrypter can encrypt a message to an arbitrary set of 𝑆 users with a
ciphertext whose length scales sublinearly with |𝑆 |. However, broadcast encryption achieves this savings at
a cost of introducing a central trusted authority that generates the public parameters for the scheme as well
as each user’s individual decryption key. Broadcast encryption thus has built-in key escrow, and indeed, if
the central authority is ever compromised, then the attacker learns the secret keys for every single user in
the system. This is in direct contrast to the setting with public-key encryption where each user generates
their own cryptographic keys. A natural question is whether we can achieve the efficiency advantages of
broadcast encryption without relying on a trusted centralized authority.

1

Distributed broadcast encryption. To circumvent the key escrow problem implicit in broadcast en-
cryption, several works have introduced the notion of distributed broadcast encryption [WQZDF10, BZ14].
Distributed broadcast encryption is a hybrid between public-key encryption and broadcast encryption.
Like the setting of public-key encryption, users in distributed broadcast encryption generate their own
public/secret key-pairs and then post their public keys to a public-key directory (i.e., a public bulletin
board). Anyone can encrypt a message to an arbitrary collection of public keys with a ciphertext whose
size scales sublinearly with the size of the broadcast set (much like in traditional broadcast encryption).
Note that in distributed broadcast encryption, we assume the encrypter and the decrypter know the set of
public keys associated with a ciphertext (similar to how in broadcast encryption, both the encrypter and
the decrypter know the set of users associated with the broadcast). While there is no trusted authority in
distributed broadcast encryption, we do allow for a one-time trusted sampling of a set of public parameters.
The trusted setup only needs to be performed once (e.g., using multiparty computation) and the same set of
public parameters can be shared across multiple schemes. There are no long-term secrets in the scheme
following the initial setup process. Thus, distributed broadcast encryption (and its generalizations) provide
an elegant way to combine the decentralized, trustless nature of public-key encryption with the efficiency
benefits of broadcast encryption.

To date, distributed broadcast encryption is known from indistinguishability obfuscation [BZ14],
witness encryption [FWW23], as well as assumptions over bilinear groups [WQZDF10, KMW23, GKPW24].
The work of [FWW23] also shows how to generic construct a distributed broadcast encryption scheme
from a registered attribute-based encryption (ABE) scheme; several recent works have shown how to
construct registered ABE from pairing-based assumptions [HLWW23, ZZGQ23, GLWW24, AT24]. Among
these constructions, the only one from plausibly post-quantum assumptions is the one based on witness
encryption, which can be constructed using lattice assumptions [Tsa22, VWW22]—specifically, the evasive
learning with errors (LWE) assumption [Wee22, Tsa22]. However, evasive LWE is a strong non-falsifiable
lattice assumption, and moreover, existing constructions of witness encryption rely on a private-coin version
of evasive LWE. As noted in [VWW22], there are (heuristic) obfuscation-based counter-examples for the
general version of private-coin evasive LWE, so the status of private-coin evasive LWE remains unsettled.
A natural goal then is to obtain simpler and more direct constructions of distributed broadcast encryption
from (preferably falsifiable) lattice assumptions. An even better objective would be to obtain distributed
broadcast encryption from the plain LWE assumption, but to date, even the simpler notion of centralized
broadcast encryption from LWE remains a long-standing open problem. Existing centralized broadcast
encryption schemes from lattice assumptions either lack a security proof [BV22], or rely on new lattice
assumptions such as (public-coin) evasive LWE [Wee22] or ℓ-succinct LWE [Wee24].

In this work, we give the first distributed broadcast encryption scheme from a falsifiable lattice
This work.
assumption. Specifically, we rely on the ℓ-succinct LWE assumption recently introduced by Wee [Wee24]
for constructing broadcast encryption and succinct attribute-based encryption. The ℓ-succinct LWE
assumption essentially asserts that (A, sTA + eT) is pseudorandom even given a trapdoor for the related
matrix V = [Iℓ ⊗ A | U] where A
, and 𝜒 is an error distribution.
We provide more details in Section 1.1. The ℓ-succinct LWE assumption is a falsifiable assumption and is
implied by (public-coin) evasive LWE (in combination with LWE). Variants of this assumption (adapted to
the setting of short integer solutions) have also been used in recent constructions of succinct functional
commitments [ACL+22, WW23a, CLM23, BCFL23, WW23b, FMN23]. We summarize our results with the
following informal theorem and provide a comparison to previous distributed broadcast encryption schemes
in Table 1.

𝑞, e ← 𝜒𝑚, U

r← Zℓ𝑛×𝑚
𝑞

r← Z𝑛×𝑚
𝑞

r← Z𝑛

, s

2

Scheme

Generic
Generic

Assumption

public-key encryption
registration-based encryption

[WQZDF10]
[BZ14]
[FWW23]∗
[KMW23]
[KMW23]
[GKPW24]

bilinear Diffie-Hellman exponent
𝑖O + one-way function
witness encryption + LWE
bilinear Diffie-Hellman exponent
𝑘-Lin (pairing group)
generic bilinear group

This work

ℓ-succinct LWE

|pp|
–
1

𝑁
–
1
𝑁
𝑁 2
𝑁

𝑁 2

|pk|
1
1

𝑁 2
1
1
𝑁
𝑁
𝑁

𝑁

|sk|
1
1

|ct| TP PQ
✓
✓
|𝑆 |
✓
✓
|𝑆 |

𝑁
1
1
1
1
1

1

1
1
1
1
1
1

1

✓
✓
✓
✗
✗
✗

✗

✗
✗
✓
✗
✗
✗

✓

∗ The work of [FWW23] also describe a generic approach for constructing distributed broadcast encryption
from any registered attribute-based encryption (ABE) scheme. A number of recent works have shown how to
construct registered ABE from bilinear maps [HLWW23, ZZGQ23, GLWW24, AT24]. Since these generic
instantiations do not improve upon other the other bilinear-map-based constructions already shown in the
table, we omit these for simplicity of comparison.

Table 1: Comparison with existing distributed broadcast encryption schemes. For each scheme, we report the
size of the public parameters pp, the user public/secret key-pair (pk, sk), and the ciphertext ct as a function
of the number of users 𝑁 , and the size of the broadcast set |𝑆 |. For simplicity of comparison, we suppress
poly(𝜆, log 𝑁 ) factors, where 𝜆 is the security parameter. For each scheme, we also indicate whether the
public parameters pp (if required) can be generated using a transparent setup procedure (TP), and whether
it is (plausibly) post-quantum secure (PQ). The first two rows describe generic non-succinct approaches of
using public-key encryption (PKE) or registration-based encryption (RBE) [GHMR18] to separately encrypt
to each user in the broadcast set. We write 𝑖O to denote indistinguishability obfuscation [BGI+01, GGH+13].
The parameter ℓ in ℓ-succinct LWE must satisfy ℓ ≥ 𝑁 · 𝑂 (𝜆 log 𝑁 ).

Theorem 1.1 (Informal). Let 𝜆 be a security parameter and 𝑁 be a bound on the number of users. Then,
under the ℓ-succinct LWE assumption (with ℓ ≥ 𝑁 · 𝑂 (𝜆 log 𝑁 )), there exists a distributed broadcast encryption
scheme that supports up to 𝑁 users with the following properties:

• The public parameters consist of a structured string of size 𝑁 2 · poly(𝜆, log 𝑁 ).
• Each user’s public key has size 𝑂 (𝑁 𝜆 log2 𝑁 ) and secret key has size 𝑂 (𝜆 log2 𝑁 ).
• An encryption to a set of 𝑆 ⊆ [𝑁 ] users has size 𝑂 (𝜆 log2 𝑁 ).

• Encryption and decryption with respect to a set 𝑆 take time |𝑆 | · poly(𝜆, log 𝑁 ). Moreover, if the set 𝑆 is
known in advance, we can precompute a set-dependent encryption key pk𝑆 ; encrypting to the set 𝑆 then
requires poly(𝜆, log 𝑁 ) time. Similarly, each user 𝑖 ∈ 𝑆 can also precompute a set-dependent decryption
key sk𝑆,𝑖; decrypting a ciphertext associated with 𝑆 then requires poly(𝜆, log 𝑁 ) time.

Open problems. Our work gives the first distributed broadcast encryption scheme from a falsifiable
lattice assumption. Our scheme has a quadratic-size CRS. An interesting open problem is to obtain a
distributed broadcast encryption scheme with a linear (or even sublinear-size) CRS from a falsifiable lattice
assumption. Schemes with linear-size public parameters are known from bilinear maps (under either the

3

bilinear Diffie-Hellman exponent assumption or in the generic bilinear group model) [KMW23, GKPW24].
Another interesting question is to construct a distributed broadcast encryption scheme that is able to
support an a priori unbounded number of users. Currently, this is only known from witness encryption and
indistinguishability obfuscation. Note that if we alternatively impose a bound on the size of the broadcast
set, then the transformation of [GLWW23] can be used to obtain a scheme that supports an arbitrary
number of users (but where each ciphertext can only target a bounded subset of users).

Security of our lattice-based distributed broadcast encryption
On the ℓ-succinct LWE assumption.
scheme relies on the ℓ-succinct LWE assumption recently introduced by Wee [Wee24]. Prior to this work,
distributed broadcast encryption was known from witness encryption [FWW23], which can be built from
evasive LWE [Tsa22, VWW22]. Since both approaches rely on non-standard lattice assumptions, it is
natural to ask whether it is worthwhile to study constructions from ℓ-succinct LWE if we already have one
from evasive LWE. We provide a brief discussion here and refer to [Wee24, §1.4] for additional perspectives.
First, unlike evasive LWE, the ℓ-succinct LWE assumption is falsifiable. The ℓ-succinct LWE assumption
is also implied by (public-coin) evasive LWE together with plain LWE (c.f., [Wee24, §6.2]), so formally,
ℓ-succinct LWE is a weaker assumption than evasive LWE. On the other hand, evasive LWE is non-
falsifiable, and must be carefully-formulated to avoid counter-examples. In particular, there are obfuscation-
based counter-examples for the general version of private-coin evasive LWE [Wee22, VWW22]. Existing
constructions of witness encryption based on evasive LWE [Tsa22, VWW22] all rely on private-coin versions
of evasive LWE. Note that the known counter-examples for private-coin evasive LWE pertain only to the
most general version of the assumption, and not to the specific distributions needed by [Tsa22, VWW22].
A second advantage of the ℓ-succinct LWE assumption over evasive LWE is that it is “instance-
independent.” We reduce to the same assumption irrespective of the adversary. In contrast, when re-
ducing security to evasive LWE, the matrices in the pre- and post-conditions are typically functions of
the adversary (specifically, the queries that the adversary makes). Formally, this is captured by defining
a sampling algorithm based on the adversary. So even though the evasive LWE post-condition itself is
a falsifiable assumption, there is typically a different post-condition for each adversary. As such, when
analyzing security, we are relying on a family of computational assumptions (one for each adversary) as
opposed to a single instance-independent assumption (that applies to all adversaries). Since ℓ-succinct
LWE is falsifiable and instance-independent, the ℓ-succinct LWE assumption provides a concrete target for
cryptanalysis, especially compared to evasive LWE.

There has also recently been a proliferation of new (falsifiable) lattice assumptions. Most of these corre-
spond to some variant of the short integer solutions (SIS) problem or the LWE problem with hints [ACL+22,
WW23b, CLM23, BCFL23, WW23a, FMN23, AFLN24]; see [Alb24] for a survey and comparison. Essentially,
these assumptions assert that SIS or LWE is hard with respect to a matrix A even given some structured
preimage A−1(P) for some matrix P. Among these, the ℓ-succinct SIS assumption is weaker (up to poly-
nomial losses in the parameters) than assumptions like BASISstruct or 𝑘-𝑅-ISIS assumptions considered in
many of the aforementioned works. From this perspective, we believe ℓ-succinct SIS and ℓ-succinct LWE to
be an appealing assumption to use when studying new lattice-based constructions.

Finally, if we compare our distributed broadcast encryption scheme directly to the one based on witness
encryption, we obtain a much more direct construction (conceptually similar to classic pairing-based
broadcast encryption schemes [BGW05, GW09]). For instance, the witness encryption approach makes
heavy non-black-box use of cryptographic objects (specifically, the witness encryption scheme is applied
to a function-binding hash function, which itself relies on leveled homomorphic encryption to construct).
In contrast, our approach directly realizes the broadcast functionality and does not need any kind of

4

homomorphic encryption machinery. We believe this to be a significant conceptual benefit of our approach.

1.1 Technical Overview

In this section, we provide a high-level overview of our approach for constructing distributed broadcast
encryption from lattices.

Notation. We write 𝐷Z,𝜎 to denote the discrete Gaussian distribution over Z with width parameter 𝜎 > 0.
𝑞, we write A−1(t) to denote a random variable x ← 𝐷𝑚
For a matrix A ∈ Z𝑛×𝑚
Z,𝜎
conditioned on Ax = t. We can efficiently sample from A−1(t) given a trapdoor for the matrix A. To simplify
the description in this overview, we use curly underlines to suppress small noise terms. Namely, we write
sTA(cid:58)(cid:58)(cid:58)

to denote sTA + eT where e is a small error vector.

and a target vector t ∈ Z𝑛

𝑞

Distributed broadcast encryption. Next, we recall the syntax of a distributed broadcast encryption
scheme [WQZDF10, BZ14]:

• Setup: In distributed broadcast encryption, there is an initial (trusted) setup algorithm that samples a
set of public parameters pp. Similar to [WQZDF10, KMW23, GKPW24], we assume an a priori bound
𝑁 on the maximum number of users, and allow the size of the public parameters to scale with 𝑁 .

• Key-generation: In distributed broadcast encryption, each user has a distinct index 𝑖 ∈ [𝑁 ]. Using
the public parameters pp, user 𝑖 can generate a public/secret key-pair (pk𝑖, sk𝑖). Typically, user 𝑖
would post the public key pk𝑖 to the public key directory. As noted in Section 1.2, the notion of flexible
broadcast encryption [FWW23] eliminates the need for a user index (i.e., users simply generate a
public/secret key-pair). The work of [GLWW23] show how to generically transform a distributed
broadcast encryption into a flexible broadcast encryption scheme. In this work, we just focus on the
simpler notion of distributed broadcast encryption.

• Encryption: The encryption algorithm takes the public parameters pp, a set of public keys {pk𝑖 }𝑖 ∈𝑆 ,

the message 𝜇, and outputs the ciphertext ct.

• Decryption: The decryption algorithm takes a ciphertext, the public parameters pp, the associated

set of public keys {pk𝑖 }𝑖 ∈𝑆 , the secret key sk𝑖 for 𝑖 ∈ 𝑆, and outputs the message.

The security requirement says that an encryption of 𝜇 to a set of public keys {pk𝑖 }𝑖 ∈𝑆 should computationally
hide 𝜇 from an adversary who only sees the public parameters pp and the public keys {pk𝑖 }𝑖 ∈𝑆 of the users
in the broadcast set. We say the scheme is selectively secure if the adversary has to declare the indices
𝑆 ⊆ [𝑁 ] of the honest users at the beginning of the security game before it sees the public keys, and that it
is adaptively secure if the adversary can choose the set 𝑆 after seeing each user’s public key (and selectively
corrupting a subset of their keys). In this work, we are only able to prove selective security of our scheme;
it is an interesting question to construct an adaptively secure distributed broadcast encryption scheme from
lattice assumptions.1

1We are limited to selective security because our security proof relies on a “partitioning” argument where the reduction algorithm
first programs the challenge set into the public parameters. This limitation is common to most lattice-based ABE and broadcast
encryption schemes [GVW13, BGG+14, DKW21, WWW22, Wee22, HLL23, Wee24].

5

Starting point: a (centralized) broadcast encryption scheme. We begin by describing a simple
(centralized) broadcast encryption scheme for 𝑁 users. While previous lattice-based broadcast encryption
schemes [BV22, Wee22, Wee24] start by constructing a ciphertext-policy ABE scheme with succinct
ciphertexts, we take a more direct approach which notably does not rely on any of the homomorphic
evaluation machinery typically seen in lattice-based ABE schemes. In turn, our approach more readily
extends to support distributed key generation. The structure of our construction can be viewed as a
lattice-based version of the pairing-based broadcast encryption scheme from [GW09, GKW18]. We describe
our approach below:

• Setup: The master public key mpk for the broadcast encryption scheme is a tuple

(cid:16)

A, B, p, W1, . . . , W𝑁 , r1, . . . , r𝑁 , (cid:8)A−1(W𝑖r𝑗 )(cid:9)

(cid:17)

.

𝑖≠𝑗

Here, A, B, W𝑖

r← Z𝑛×𝑚
𝑞

, p

r← Z𝑛

𝑞, and r𝑖 ← 𝐷𝑚

Z,𝜎 . The secret key for user 𝑖 ∈ [𝑁 ] is

sk𝑖 = A−1(p + Br𝑖 + W𝑖r𝑖).

• Encryption: To encrypt a bit 𝜇 ∈ {0, 1} to a set 𝑆 ⊆ [𝑁 ], the encrypter samples an LWE secret

r← Z𝑛

s

𝑞 and computes W𝑆 = (cid:205)𝑗 ∈𝑆 W𝑗 . The ciphertext is

ct𝑆 = (cid:0)sTA

(cid:58)(cid:58)(cid:58)

, sT(B + W𝑆 )

(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)

, sTp + 𝜇 · ⌊𝑞/2⌉

(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)

(cid:1),

where we write ⌊·⌉ to denote the function that rounds to the nearest integer.

• Decryption: Decryption relies on the fact that when 𝑖 ∈ 𝑆, we have

sTA(cid:58)(cid:58)(cid:58)

(cid:169)
sk𝑖 +
(cid:173)
(cid:171)

∑︁

𝑗 ∈𝑆\{𝑖 }

A−1(W𝑗 r𝑖)(cid:170)
(cid:174)
(cid:172)

≈ sTp + sTBr𝑖 + sTW𝑖r𝑖 +

= sTp + sTBr𝑖 + sTW𝑆 r𝑖,

∑︁

𝑗 ∈𝑆\{𝑖 }

sTW𝑗 r𝑖

where A−1(W𝑗 r𝑖) are the “cross-terms” from the master public key. To decrypt, user 𝑖 then computes

sTp + 𝜇 · ⌊𝑞/2⌉

(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)

+ sT(B + W𝑆 )
(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)

r𝑖 − sTA
(cid:58)(cid:58)(cid:58)

(cid:169)
sk𝑖 +
(cid:173)
(cid:171)

∑︁

𝑗 ∈𝑆\{𝑖 }

A−1(W𝑗 r𝑖)(cid:170)
(cid:174)
(cid:172)

≈ 𝜇 · ⌊𝑞/2⌉ ,

and rounds to recover 𝜇.

We can prove selective security of this construction by relying on evasive LWE [Wee22, Tsa22].2 The evasive
LWE assumption essentially asserts that if (sTA(cid:58)(cid:58)(cid:58)
is pseudorandom given
A−1(P). As noted above, in the selective security game, the adversary begins by declaring its challenge set
𝑆 ∗ ⊆ [𝑁 ]. It then receives the secret keys sk𝑖 for all 𝑖 ∉ 𝑆 ∗ and its goal is to distinguish between encryptions
of 𝜇0 and 𝜇1 to the set 𝑆 ∗. To prove selective security from evasive LWE, we leverage a partitioning argument

, sTP(cid:58)(cid:58) ) is pseudorandom, then sTA(cid:58)(cid:58)(cid:58)

2Note that the security of our distributed broadcast encryption scheme will ultimately be based on the ℓ-succinct LWE assump-
tion [Wee24], which is a falsifiable assumption that is implied by evasive LWE. However, we do not know how to prove security of
this particular centralized broadcast encryption scheme from ℓ-succinct LWE. This is because our distributed broadcast encryption
scheme will use a modified key-generation algorithm (described below).

6

where the reduction programs B (cid:66) B∗ − W𝑆 ∗ where B∗ r← Z𝑛×𝑚
down to showing that

𝑞

. Under evasive LWE, the claim now boils

sTA
(cid:58)(cid:58)(cid:58)

, sTB∗

(cid:58)(cid:58)(cid:58)

, sTp

(cid:58)(cid:58)

, (cid:8)sTW𝑖r𝑗

(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)

(cid:9)

𝑖≠𝑗

, (cid:8)sT(p + (B∗ − W𝑆 ∗)r𝑖 + W𝑖r𝑖)

(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)

(cid:9)

𝑖∉𝑆 ∗

is pseudorandom. Since the details of this proof is immaterial to our subsequent construction (and analysis),
we omit the formal details in this overview.3

Distributed key generation. To extend to distributed broadcast encryption, we partition the public
parameters for the centralized broadcast encryption described above into two sets of components: one that
is sampled by the initial (trusted) setup, and one that is sampled by each individual user:

• The components (A, B, p, r1, . . . , r𝑁 ) are part of the public parameters for the distributed broadcast

encryption scheme.

• The matrices W𝑖 as well as the cross terms A−1(W𝑖r𝑗 ) for 𝑗 ≠ 𝑖 will be chosen by user 𝑖. Namely,
the 𝑖th user’s public key is then pk𝑖 = (cid:0)W𝑖, (cid:8)A−1(W𝑖r𝑗 )(cid:9)
(cid:1). The decryption key for user 𝑖 is still
sk𝑖 = A−1(p + Br𝑖 + W𝑖r𝑖). At this point, it is unclear how user 𝑖 samples these components since it
does not (and cannot) have a trapdoor for A.

𝑗≠𝑖

Observe that the public parameters pp together with any collection of public keys {pk𝑖 }𝑖 ∈𝑆 now define
a set of public parameters for the centralized broadcast encryption scheme (for |𝑆 | users). Correctness
now follows immediately. It suffices to build a mechanism for users to sample their public and secret keys
without knowledge of a trapdoor for A.

𝑞

𝑞

𝑗≠𝑖

Sampling public keys. To complete the construction, we need a way for a user to sample a public key
pk𝑖 = (cid:0)W𝑖, (cid:8)A−1(W𝑖r𝑗 )(cid:9)
(cid:1) together with a secret key sk𝑖 = A−1(p + Br𝑖 + W𝑖r𝑖) without a trapdoor for A.
For simplicity, consider first the simpler goal of sampling a fresh W𝑖 ∈ Z𝑛×𝑚
together with short vectors
y𝑗 ∈ Z𝑚
𝑞 where Ay𝑗 = W𝑖r𝑗 for all 𝑗 ∈ [𝑁 ]. To facilitate this, we can publish a collection of random matrices
in the public parameters together with their preimages A−1(Z𝑖r𝑗 ) for all 𝑖 ∈ [𝑘] and
Z1, . . . , Z𝑘 ∈ Z𝑛×𝑚
𝑞 and define W𝑖 (cid:66) (cid:205)𝜏 ∈ [𝑘 ] 𝑑𝜏 Z𝜏 . Moreover, if d is
𝑗 ∈ [𝑁 ]. The user can now pick a (short) vector d ∈ Z𝑘
short, then (cid:205)𝜏 ∈ [𝑘 ] 𝑑𝜏 A−1(Z𝜏 r𝑗 ) is a short preimage of (cid:205)𝜏 ∈ [𝑘 ] 𝑑𝜏 Z𝜏 r𝑗 = W𝑖r𝑗 for all 𝑖, 𝑗 ∈ [𝑁 ]. In essence,
the public parameters contain 𝑘 public/secret key-pairs and the user samples their key by taking a random
linear combination of the fixed keys in the public parameters. The hope then is that the user’s public
key W𝑖 = (cid:205)𝜏 ∈ [𝑘 ] 𝑑𝜏 Z𝜏 and cross-terms (cid:205)𝜏 ∈ [𝑘 ] 𝑑𝜏 A−1(Z𝜏 r𝑗 ) hide the linear combination d the user used to
generate their public/secret key-pair. While a Gaussian leftover hash lemma [AGHS13, AR16] can plausibly
be used to show that the cross-terms are statistically close to A−1((cid:205)𝜏 ∈ [𝑘 ] 𝑑𝜏 Z𝜏 r𝑗 ), we opt for a more direct
approach inspired by recent constructions of functional commitments [WW23a, WW23b]. Namely, we
publish a full trapdoor to facilitate direct sampling of the cross terms A−1((cid:205)𝜏 ∈ [𝑘 ] 𝑑𝜏 Z𝜏 r𝑗 ) and the secret
key. This approach is also more conducive to proving security from the ℓ-succinct LWE assumption.

3One approach is to first argue that sTW𝑖 r𝑗
argue that sTW𝑖 r𝑗
(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)
r
← Z𝑚
where t𝑖
would rely on the analysis from [BLMR13].

is pseudorandom for all 𝑖, 𝑗 ∈ [𝑁 ]. Since r𝑗 is short, we can use noise smudging to
,
𝑖 r𝑖
(cid:58)(cid:58)
𝑞 . We can now appeal to LWE again (with secret t𝑖 ) to argue that this is pseudorandom. Since r𝑗 is short, this step

(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)
, for a small error vector e. Then, by LWE (with secret s), this is indistinguishable from tT

≈ (sTW𝑖 + eT)r𝑗
(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)

7

Instead of publishing short preimages A−1(Z𝑖r𝑗 ) in the
Publishing a trapdoor for a related matrix.
public parameters, we give out a full trapdoor for a matrix related to A in the public parameters. In particular,
we define the matrix

V =

A








. . .

−Z1r1
...

A −Z1r𝑁

where Z = [Z1 | · · · | Z𝑘 ] ∈ Z𝑛×𝑚𝑘

𝑞

· · · −Z𝑘 r1
. . .
· · · −Z𝑘 r𝑁

...

=









A








. Suppose we sample

. . .

−Z(I𝑘 ⊗ r1)
...
A −Z(I𝑘 ⊗ r𝑁 )









∈ Z𝑛𝑁 × (𝑚𝑁 +𝑘 )

𝑞

,

(1.1)

← V−1(u𝑖 ⊗ (p + Br𝑖)) ∈ Z𝑚𝑁 +𝑘

𝑞

,

(1.2)

y1


...



y𝑁


d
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

where u𝑖 ∈ Z𝑁

𝑞 denotes the 𝑖th canonical basis vector, and each y𝑗 ∈ Z𝑚

𝑞 and d ∈ Z𝑘

𝑞. This means

. . .

−Z(I𝑘 ⊗ r1)
...
A −Z(I𝑘 ⊗ r𝑁 )

A








·









y1


...



y𝑁


d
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

=

0𝑛
...
0𝑛
p+Br𝑖
0𝑛
...
0𝑛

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

∈ Z𝑛𝑁
𝑞 .

(1.3)

Next, by the mixed product rule for tensor (Kronecker) products (Eq. (2.1)), we can also write

Z(I𝑘 ⊗ r𝑗 )d = Z(I𝑘 ⊗ r𝑗 )(d ⊗ 1) = Z(d ⊗ I𝑚)(1 ⊗ r𝑗 ) = Z(d ⊗ I𝑚)r𝑗 .

Define W𝑖 (cid:66) Z(d ⊗ I𝑚). Then, Eq. (1.3) says that for all 𝑖 ≠ 𝑗,

∀𝑗 ≠ 𝑖 : Ay𝑗 − Z(I𝑘 ⊗ r𝑗 )d = 0

𝑛 =⇒ Ay𝑗 = W𝑖r𝑗

and

r← Z𝑛×𝑚
𝑞

Ay𝑖 − Z(I𝑘 ⊗ r𝑖)d = p + Br𝑖 =⇒ Ay𝑖 = p + Br𝑖 + W𝑖r𝑖 .
These are the same relations for the public parameters and the secret key as in the centralized broadcast
encryption scheme. Moreover, when A
and 𝑚 ≥ 𝑂 (𝑛 log 𝑞), the distribution of d output by
Eq. (1.2) is distributed according to a discrete Gaussian. This follows implicitly from the Gaussian preimage
sampling algorithm from [GPV08]; we also refer to [WW23b, §2] for a formal proof. Correspondingly
then, when 𝑘 ≥ 𝑂 (𝑛𝑚 log 𝑞), the distribution of W𝑖 = Z(d ⊗ I𝑚) is statistically close to uniform. Moreover
the distribution of cross-terms y𝑗 is distributed exactly according to A−1(W𝑖r𝑗 ). As such, the public keys
sampled using this procedure precisely coincide with the distribution in the original centralized broadcast
encryption scheme. Putting all the pieces together, we now describe the full distributed broadcast encryption
scheme:

• Setup: The public parameters pp consists of

pp = (A, B, p, r1, . . . , r𝑁 , Z, tdV),

r← Z𝑛×𝑚
𝑞

where A, B
encryption scheme. The additional components Z and tdV are sampled as Z
(random) trapdoor for the matrix V in Eq. (1.1).

Z,𝜎 exactly as in the centralized broadcast
and tdV is a

𝑞, and r1, . . . , r𝑁 ← 𝐷𝑚

r← Z𝑛×𝑚𝑘
𝑞

, p

r← Z𝑛

8

• Key generation: To generate a public/secret key pair for an index 𝑖 ∈ [𝑁 ], the user uses the trapdoor
tdV to sample (y1, . . . , y𝑁 , d) according to Eq. (1.2). It computes W𝑖 = Z(d ⊗ I𝑚) and defines the
public key to be pk𝑖 = (cid:0)W𝑖, (cid:8)y𝑗 (cid:9)
(cid:1) and the secret key to be sk𝑖 = y𝑖. As shown previously, for all
𝑗 ≠ 𝑖, it holds that Ay𝑗 = W𝑖r𝑗 and Ay𝑖 = p + Br𝑖 + W𝑖r𝑖.

𝑗≠𝑖

• Encryption and decryption: These are the same as in the centralized broadcast encryption scheme.
Specifically, the combination of the public parameters pp with the individual user public keys
(cid:8)pk𝑖
can be viewed as a set of public parameters for the centralized broadcast encryption
scheme. Since each user’s secret key satisfies the same invariant as the centralized scheme, correctness
follows as before.

𝑖 ∈ [𝑁 ]

(cid:9)

We give the formal description in Section 3.1.

𝑁 -structured LWE. To prove security, we rely on the 𝑁 -structured LWE assumption which asserts that

(A, sTA(cid:58)(cid:58)(cid:58)

, Z, r1, . . . , r𝑁 , tdV) ≈ (A, vT, Z, r1, . . . , r𝑁 , tdV),

(1.4)

r← Z𝑛×𝑚𝑘
𝑞

r← Z𝑚
𝑞 ,
where V is the matrix in Eq. (1.1), tdV is a random trapdoor for V, and A
Z,𝜎 . Later on, we will show that the 𝑁 -structured LWE assumption follows
Z
from the ℓ-succinct LWE assumption recently introduced by Wee [Wee24]. We discuss both assumptions at
the end of this section.

, and r1, . . . , r𝑁 ← 𝐷𝑚

r← Z𝑛×𝑚
𝑞

r← Z𝑛

𝑞, v

, s

Proof strategy. We now provide a sketch of our security proof, and specifically, how the reduction
algorithm simulates the key-generation queries. In the selective security game, the adversary begins by
committing to the set of indices 𝑆 ∗ ⊆ [𝑁 ] associated with the challenge ciphertext. The reduction algorithm
obtains (A, vT, Z, r1, . . . , r𝑁 , tdV) from the ℓ-structured LWE challenger. It uses A, Z, r1, . . . , r𝑁 , tdV as the
corresponding components of the public parameters for the distributed broadcast encryption scheme. The
question is how the reduction algorithm simulates the public keys pk𝑖 = (W𝑖, {y𝑖,𝑗 } 𝑗≠𝑖) for the honest users
and how it simulates the challenge ciphertext. Suppose for a moment that the reduction algorithm knew
the W𝑖 for each index 𝑖 ∈ 𝑆 ∗ in the challenge set. Then, it would be able to compute W𝑆 ∗ = (cid:205)𝑖 ∈𝑆 ∗ W𝑖 and
r← {0, 1}𝑚. In this case, the reduction could define
set B = AH − W𝑆 ∗, p = Ah where H
the challenge ciphertext to be

r← {0, 1}𝑚×𝑚 and h

ct𝑆 ∗ = (cid:0)vT, vTH, vTh + 𝜇 · ⌊𝑞/2⌉ (cid:1).

If vT = sTA(cid:58)(cid:58)(cid:58)

, then

ct𝑆 ∗ = (cid:0)vT, vTH, vTh(cid:1) = (cid:0)sTA

, sTAH

(cid:58)(cid:58)(cid:58)(cid:58)

, sTAh + 𝜇 · ⌊𝑞/2⌉

(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)

(cid:58)(cid:58)(cid:58)

(cid:1) = (cid:0)sTA

(cid:58)(cid:58)(cid:58)

, sT(B + W𝑆 ∗)

(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)

, sTp + 𝜇 · ⌊𝑞/2⌉

(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)(cid:58)

(cid:1),

which is distributed according to the real scheme. If v is a random vector, then by the leftover hash lemma,
the challenge ciphertext is uniformly random and security holds.

The problem with this approach is that the reduction algorithm cannot choose W𝑖 arbitrarily. Recall that
W𝑖 is a component of the public key, and in the real scheme, is derived by first sampling (y𝑖,1, . . . , y𝑖,𝑁 , d𝑖)
from V−1(u𝑖 ⊗ (p + Br𝑖)) according to Eq. (1.3) and then setting W𝑖 = Z(d𝑖 ⊗ I𝑚). Here, we immediately
run into a circularity issue. The reduction algorithm needs to know W𝑖 in order to program the challenge
set 𝑆 ∗ into B, but sampling W𝑖 seemingly requires that B is already fixed!

Thus, the reduction algorithm needs an alternative method for simulating the honest users’ public
keys. The observation is simple: the public key pk𝑖 for an index 𝑖 ∈ 𝑆 ∗ only depends on y𝑖,𝑗 for 𝑗 ≠ 𝑖 and d;

9

importantly, pk𝑖 does not depend on the value of y𝑖,𝑖. Indeed, y𝑖,𝑖 is the secret key for user 𝑖 which is not
revealed to the adversary and also cannot be known to the reduction. Thus, in the reduction, instead of
sampling y𝑖,𝑖 so that Ay𝑖,𝑖 = p + Br𝑖 + W𝑖r𝑖 as in the real scheme, the reduction algorithm simply samples
y𝑖,𝑖 so that Ay𝑖,𝑖 = W𝑖r𝑖. In other words, the reduction algorithm samples (y𝑖,1, . . . , y𝑖,𝑁 , d𝑖) from V−1(0𝑛𝑁 ).
By the structure of V (see Eq. (1.1)), we can show that sampling from this distribution does not affect the
marginal distributions of y𝑖,𝑗 for 𝑗 ≠ 𝑖 and d. As such, this does not affect the adversary’s view. With this
modified sampling procedure, the reduction algorithm is able to sample the W𝑖 components of each public
key (independently of B), and then program W𝑆 ∗ = (cid:205)𝑖 ∈𝑆 ∗ W𝑖 into the public parameters (as described
above). We provide the full details in Section 3.1.

𝑁 -structured LWE and ℓ-succinct LWE. The above reduction relies on the 𝑁 -structured LWE as-
sumption (Eq. (1.4)) which essentially asserts hardness of LWE given a trapdoor for the related matrix
V used in our construction. We can relate this assumption to the recently introduced ℓ-succinct LWE
assumption [Wee24] which asserts that

(A, sTA(cid:58)(cid:58)(cid:58)

, U, tdV) ≈ (A, vT, U, tdV),

(1.5)

r← Z𝑛×𝑚
𝑞

r← Zℓ𝑛×𝑚
𝑞

r← Z𝑛

r← Z𝑚

, s

𝑞, v

𝑞 , U

where A
, V = [Iℓ ⊗ A | U] and tdV is a random trapdoor for the
matrix V. The ℓ-succinct LWE assumption is a falsifiable assumption and moreover, Wee showed that it is
implied by the (public-coin) evasive LWE assumption [Wee24]. Wee also showed how to leverage ℓ-succinct
LWE to construct an ABE scheme with succinct ciphertexts, which in particular, implies a (centralized)
broadcast encryption scheme with short ciphertexts (and long public parameters). The analogous ℓ-succinct
short integer solutions (SIS) assumption (i.e., SIS is hard with respect to A given a trapdoor for V) has been
used to construct succinct functional commitments [WW23a]. As shown in [Wee24], the ℓ-succinct SIS
assumption is the least-structured or weakest among the multitude of structured lattice assumptions (e.g.,
BASISstruct [WW23b] or 𝑘-𝑅-ISIS [ACL+22]) that have been introduced in recent years.

In Section 4, we show that if the ℓ-succinct LWE assumption holds with parameter ℓ ≥ 𝑁 · 𝑂 (𝜆 log 𝑁 ),
then the 𝑁 -structured LWE assumption also holds, provided that the width parameter 𝑘 (i.e., the number
of blocks in Z) is at least 𝑘 ≥ 𝑂 (𝑛𝑚 log 𝑞). While it may appear that the 𝑁 -structured LWE assumption
gives out a trapdoor for a more structured matrix than the 𝑁 -succinct LWE assumption, we show here
that they are very similar. We illustrate this with a simple example. In the following description, we write
[I𝑁 ⊗ A | MZ,R] (for R = [r1 | · · · | r𝑁 ]) to denote the matrix V from Eq. (1.1) and [I𝑁 ⊗ A | U] to denote
the matrix V from the ℓ-succinct LWE assumption (Eq. (1.5)). In particular,

MZ,R (cid:66)

−Z(I𝑘 ⊗ r1)


...



−Z(I𝑘 ⊗ r𝑁 )











∈ Z𝑛𝑁 ×𝑘
𝑞

and U =

∈ Z𝑛ℓ ×𝑚
𝑞

.

U1


...



Uℓ











Suppose we sample (y1, . . . , yℓ, r) from [Iℓ ⊗ A | U] −1(0𝑛ℓ ), where y𝑖 ∈ Z𝑚
indistinguishable from sampling

𝑞 , r ∈ Z𝑚

𝑞 . This is statistically

r ← 𝐷𝑚
Z,𝜎

and ∀𝑖 ∈ [ℓ] : y𝑖 ← A−1(−U𝑖r).

(1.6)

On the other hand, suppose we sample ( ˆy1, . . . , ˆy𝑁 , ˆ
ˆ
d ∈ Z𝑘

𝑞. This is statistically indistinguishable from sampling

d) from [I𝑁 ⊗ A | MZ,R] −1(0𝑛𝑁 ), where ˆy𝑖 ∈ Z𝑚

𝑞 and

ˆ
d ← 𝐷𝑘
Z,𝜎

and ∀𝑗 ∈ [𝑁 ] : ˆy𝑖 ← A−1(Z( ˆ

d ⊗ I𝑚)r𝑖).

(1.7)

10

Z,𝜎 , when 𝑘 ≥ 𝑂 (𝑛𝑚 log 𝑞), the marginal distribution of Z( ˆ

d ⊗ I𝑚) is statistically close to

d ⊗ I𝑚), then the distribution in Eq. (1.7) becomes

d ← 𝐷𝑘

Since ˆ
uniform. If we define U (cid:66) Z( ˆ
ˆ
d ← 𝐷𝑘
Z,𝜎

and ∀𝑗 ∈ [𝑁 ] : ˆy𝑖 ← A−1(Ur𝑖).

(1.8)

This is a similar “cross-term” structure as in Eq. (1.6), except with the roles of U and r interchanged (i.e., the
same r is used for all 𝑖 ∈ [ℓ] in Eq. (1.6) while the same U is used for all 𝑖 ∈ [𝑁 ] in Eq. (1.8)). By “transposing”
a collection of preimages sampled as in Eq. (1.6), we can transform them into a collection of preimages
distributed as in Eq. (1.8). To simulate the Z and ˆ
d components that determine the U matrix in Eq. (1.8), we
rely on preimage sampling techniques. We provide a formal reduction in Section 4 (Theorem 4.1).

1.2 Additional Related Work

Decentralized broadcast encryption. An alternative approach for solving the key-escrow problem in
broadcast encryption is to rely on an interactive key-generation process. This is referred to as decentralized
broadcast encryption [PPS12]. Namely, when a new user joins the system, the users in the system runs an
MPC protocol with the existing users to obtain their secret key (and existing users obtain an updated key).
In distributed broadcast encryption, key-generation is non-interactive and we do not require users to be
cognizant of other users in the system.

In distributed broadcast encryption, each user’s public key is actually
Flexible broadcast encryption.
associated with a slot index 𝑖 ∈ [𝑁 ]. Moreover, a user can only encrypt to a set of public keys if they occupy
different slots. The work of [FWW23] introduced a stronger notion of flexible broadcast encryption where
it is possible to encrypt to an arbitrary set of public keys without any slot restrictions. In the same work,
the authors showed how to construct flexible broadcast encryption using witness encryption (together
with a function-binding hash function). Recently, the work of [GLWW23] showed a generic compiler from
distributed broadcast encryption to flexible broadcast encryption using combinatoric tools. The work of
[GKPW24] also provides a direct construction of flexible broadcast encryption from pairings.

Registration-based cryptography. Distributed broadcast encryption falls into the more general umbrella
of “registration-based cryptography” [GHMR18], which seeks to remove the trusted authority from advanced
encryption schemes like identity-based encryption (IBE) [GHMR18, GHM+19, GV20, CES21, GKMR23,
DKL+23, FKdP23], attribute-based encryption (ABE) [HLWW23, FWW23, ZZGQ23, GLWW24, AT24],
functional encryption (FE) [FFM+23, DPY23], and traitor tracing [BLM+24]. Broadly speaking, the goal in
each of these settings is to replace the trusted key-issuing authority with a public bulletin board where users
can post their own public keys (that they themselves sample). Moreover a (transparent) key curator can then
aggregate the individual public keys into a single short set of public parameters. The work of [FWW23] also
shows how to compile any registered ABE scheme (that supports a single attribute and the always-accept
policy) into a distributed broadcast encryption scheme (with succinct ciphertexts). Existing constructions of
registered ABE either rely on indistinguishability obfuscation [HLWW23], witness encryption [FWW23],
or pairing-based assumptions [HLWW23, ZZGQ23, GLWW24, AT24].

2 Preliminaries

Throughout this work, we write 𝜆 to denote the security parameter. For a positive integer 𝑛 ∈ N, we
write [𝑛] (cid:66) {1, . . . , 𝑛}. We write poly(𝜆) to denote a fixed polynomial in 𝜆. We write negl(𝜆) to denote a

11

function that is negligible in 𝜆: namely, 𝑜 (𝜆−𝑐) for all 𝑐 ∈ N. We say an event occurs with overwhelming
probability if the probability of its complement occurring is negligible. For functions 𝑓 = 𝑓 (𝜆) and 𝑔 = 𝑔(𝜆),
we write 𝑓 ≥ 𝑂 (𝑔) to denote that there exists a fixed function 𝑔′ ∈ 𝑂 (𝑔) such that 𝑓 (𝜆) ≥ 𝑔′(𝜆) for all
𝜆 ∈ N. We say an algorithm is efficient if it runs in probabilistic polynomial time in the length of its input.
For two ensembles of distributions D1 = (cid:8)D1,𝜆(cid:9)
indexed by a security parameter,
we say they are computationally indistinguishable if no efficient algorithm can distinguish them except
with negl(𝜆) probability. We say they are statistically indistinguishable if the statistical distance between
𝑠
≈ D2) if D1 and D2 are computationally (resp., statistically)
them is negl(𝜆). We write D1
indistinguishable. Throughout this work, we will use bold uppercase letters (e.g., A, B) to denote matrices
and bold lowercase letters (e.g., u, v) to denote vectors. We use non-boldface letters (e.g., 𝑣1, . . . , 𝑣𝑛) to refer
their components. For a dimension 𝑛 ∈ N, we write I𝑛 ∈ Z𝑛×𝑛 to denote the identity matrix of dimension 𝑛.
Throughout, we write ∥·∥ to denote the ℓ∞ norm.

and D2 = (cid:8)D2,𝜆(cid:9)

𝑐
≈ D2 (resp., D1

𝜆∈N

𝜆∈N

and B ∈ Z𝑘 ×ℓ
Tensor products.
(Kronecker) product. For matrices A, B, C, D where the products AC and BD are well-defined, then

, we write A ⊗ B ∈ Z𝑛𝑘 ×𝑚ℓ

For matrices A ∈ Z𝑛×𝑚

to denote their tensor

𝑞

𝑞

𝑞

(A ⊗ B)(C ⊗ D) = (AC) ⊗ (BD).

(2.1)

We now recall a generalization of the leftover hash lemma along with a simple corollary that will be useful
in our analysis.

Lemma 2.1 (Generalized Leftover Hash Lemma [ABB10, Lemma 13, adapted]). Let 𝑛, 𝑚, 𝑞 be integers such
that 𝑚 ≥ 2𝑛 log 𝑞 and 𝑞 > 2 is prime. Then, for all fixed vectors e ∈ Z𝑚
𝑞 and all 𝑘 = poly(𝑛), the statistical
distance between the following distributions is negl(𝑛):

(cid:110)

(A, AR, eTR) : A

r← Z𝑛×𝑚
𝑞

, R

r← {0, 1}𝑚×𝑘 (cid:111)

and

(cid:26)

(A, U, eTR) : A

r← Z𝑛×𝑚
, U
𝑞
r← {0, 1}𝑚×𝑘
R

r← Z𝑛×𝑘
𝑞

(cid:27)

.

Corollary 2.2 (Column Space of Random Matrix [GPV08, Lemma 5.1]). Let 𝑛, 𝑚, 𝑞 be lattice parameters
where 𝑞 is prime and 𝑚 ≥ 2𝑛 log 𝑞. Then, for all but a 𝑞−𝑛 = negl(𝑛) fraction of matrices A ∈ Z𝑛×𝑚
, the
columns of A generate Z𝑛
𝑞.

𝑞

Discrete Gaussians and gadget matrices. We write 𝐷Z,𝜎 to denote the discrete Gaussian distribution
over Z with width parameter 𝜎 > 0. For a matrix A ∈ Z𝑛×𝑚
𝑞 in the column-space of
𝑞
Z,𝜎 conditioned on Ax = t mod 𝑞. We extend A−1
A, we write A−1
𝜎 (t) to denote a random variable x ← 𝐷𝑚
𝜎 to
𝜎 to each column of the input. For positive integers 𝑛, 𝑞 ∈ N, let G𝑛 = I𝑛 ⊗gT ∈ Z𝑛×𝑚′
matrices by applying A−1
𝑞
be the gadget matrix [MP12] where I𝑛 is the identity matrix of dimension 𝑛, gT = [1, 2, . . . , 2⌊log 𝑞 ⌋], and
𝑚′ = 𝑛(⌊log 𝑞⌋ + 1). We also recall some basic properties of the discrete Gaussian distribution.

and a target vector t ∈ Z𝑛

Lemma 2.3 (Gaussian Tail Bound [MP12, Lemma 2.6, adapted]). Let 𝑛, 𝑚, 𝑞 be lattice parameters where
𝑚 ≥ 2𝑛 log 𝑞. Sample A

. Then, for all 𝜎 > log 𝑚 and all vectors t ∈ Z𝑛

𝑞 in the span of A,

r← Z𝑛×𝑚
𝑞

Pr[∥u∥ >

√
𝑚𝜎 : u ← A−1

𝜎 (t)] ≤ 𝑂 (2−𝑚).

For the particular case of the discrete Gaussian over the integers and any 𝜆 ∈ N,

Pr[|𝑥 | >

√
𝜆𝜎 : 𝑥 ← 𝐷Z,𝜎 ] ≤ 2−𝜆.

12

Lemma 2.4 (Gaussian Samples [GPV08, adapted]). Let 𝑛, 𝑚, 𝑞, 𝜎 be lattice parameters such that 𝜎 ≥ log 𝑚,
𝑚 ≥ 2𝑛 log 𝑞, and 𝑞 is prime. Then the statistical distance between the following distributions is at most
negl(𝑛):

(cid:110)

(A, x, Ax) : A

r← Z𝑛×𝑚
𝑞

, x ← 𝐷𝑚
Z,𝜎

(cid:111)

and

(cid:110)

(A, x, t) : A

r← Z𝑛×𝑚
𝑞

, t

r← Z𝑛

𝑞, x ← A−1

𝜎 (t)

(cid:111)

.

Basis extension and lattice trapdoors. We will also use the following lemma characterizing the
distribution of [A | B] −1(·). We give the statement from [WW23b], which follows immediately from earlier
works on preimage sampling and basis delegation [GPV08, CHKP10, MP12]. Finally, we recall the notion of
a gadget trapdoor [MP12].

Lemma 2.5 (Marginal of Gaussian Preimages [WW23b]). Let 𝑛, 𝑚, 𝑞 be lattice parameters where 𝑚 ≥ 2𝑛 log 𝑞
where ℓ, 𝑘 = poly(𝑛, log 𝑞). Let C = [Iℓ ⊗ A | B] ∈ Z𝑛ℓ × (𝑚ℓ+𝑘 )
and 𝑞 is prime. Let B ∈ Z𝑛ℓ ×𝑘
. Then for all
target vectors t ∈ Z𝑛ℓ
𝑞 and all width parameters 𝑠 ≥ log(ℓ𝑚), the statistical distance between the following
distributions is negl(𝑛):

𝑞

𝑞

{v : A

r← Z𝑛×𝑚
𝑞

, v ← C−1
𝑠

(t)}

and

(cid:26) (cid:20)

(cid:21)

v1
v2

: A

r← Z𝑛×𝑚
𝑞

, v2 ← 𝐷𝑘

Z,𝑠, v1 ← (Iℓ ⊗ A) −1
𝑠

(t − Bv2)

(cid:27)

.

Lemma 2.6 (Gadget Trapdoor [Ajt96, GPV08, MP12]). Let 𝑛, 𝑚, 𝑞 be lattice parameters with 𝑚 ≥ 3𝑛 log 𝑞.
Then there exists efficient algorithms (TrapGen, SamplePre) with the following syntax:

• TrapGen(1𝑛, 𝑞, 𝑚) → (A, R): On input the lattice dimension 𝑛, the modulus 𝑞, and the number of
together with a trapdoor

samples 𝑚, the trapdoor-generation algorithm outputs a matrix A ∈ Z𝑛×𝑚
R ∈ Z𝑚×𝑚′
𝑞

where 𝑚′ = 𝑛(⌊log 𝑞⌋ + 1).

𝑞

• SamplePre(A, R, t, 𝜎) → x: On input a matrix A ∈ Z𝑛×𝑚

𝑞

, a trapdoor R ∈ Z𝑚×𝑚′

𝑞

, a target vector t ∈ Z𝑛
𝑞,

and a Gaussian width parameter 𝜎, the preimage-sampling algorithm outputs a vector x ∈ Z𝑚
𝑞 .

Moreover, the above algorithms satisfy the following properties:

• Trapdoor distribution: If (A, R) ← TrapGen(1𝑛, 𝑞, 𝑚) and A′ r← Z𝑛×𝑚
and ∥R∥ = 1.

Moreover, AR = G𝑛 ∈ Z𝑛×𝑚′

𝑞

𝑞

, then Δ(A, A′) = negl(𝑛).

• Preimage sampling: For all matrices R ∈ Z𝑚×𝑚′

𝑞

, parameters 𝜎 > 0, and all target vectors t ∈ Z𝑛

𝑞 in

the column span of A, the output x ← SamplePre(A, R, t, 𝜎) satisfies Ax = t.

• Preimage distribution: Suppose R is a gadget trapdoor for A ∈ Z𝑛×𝑚

(i.e., AR = G𝑛). Then, for all
𝑞, the statistical distance between the following distributions

𝑞

𝜎 ≥ 𝑚∥R∥ log 𝑛, and all target vectors t ∈ Z𝑛
is at most negl(𝑛):

{x ← SamplePre(A, R, t, 𝜎)}

and

{x ← A−1

𝜎 (t)}.

Learning with errors and ℓ-succinct LWE. The learning with errors (LWE) assumption [Reg05] with
parameters (𝑛, 𝑚, 𝑞, 𝜎) states that the distribution of (A, sTA + eT) is computationally indistinguishable from
r← Z𝑚
(A, vT) when A
𝑞 . Many recent works [ACL+22, WW23b, BCFL23,
WW23a, CLM23, FMN23, Wee24] have introduced falsifiable variants of the LWE assumption (or the dual
problem of short integer solutions (SIS)) which conjecture that the LWE (or SIS) problem with respect to A
is hard even given a trapdoor for a matrix related to A. In this work, we use the ℓ-succinct LWE assumption

𝑞, e ← 𝐷𝑚

Z,𝜎 , and v

r← Z𝑛×𝑚
𝑞

r← Z𝑛

, s

13

introduced by Wee [Wee24], which asserts that LWE is hard with respect to A even given a trapdoor for the
matrix [Iℓ ⊗ A | U] where U
. As discussed in [Wee24], the ℓ-succinct LWE assumption is weaker
than many of the other recently-proposed structured lattice assumptions (specifically, the LWE analogs of
𝑘-𝑅-ISIS [ACL+22, BCFL23] and BASISstruct [WW23a, FMN23]). It is also implied by assumptions like the
evasive LWE assumption [Wee22, Tsa22]. We now give the formal statement of the assumption:

r← Z𝑛ℓ ×𝑚
𝑞

Assumption 2.7 (ℓ-Succinct LWE [Wee24]). Let 𝜆 be a security parameter and let 𝑛 = 𝑛(𝜆), 𝑚 = 𝑚(𝜆), 𝑞 =
𝑞(𝜆), 𝜎 = 𝜎 (𝜆) be lattice parameters. Let 𝑠 = 𝑠 (𝜆) be a Gaussian width parameter and ℓ = ℓ (𝜆) be a
dimension. We say that the ℓ-succinct LWE assumption with parameters (𝑛, 𝑚, 𝑞, 𝜎, 𝑠) holds if for all
efficient adversaries A, there exists a negligible function negl(·) such that for all 𝜆 ∈ N:

where A

r← Z𝑛×𝑚
𝑞

, s

(cid:12)Pr[A (A, sTA + eT, U, T) = 1] − Pr[A (A, vT, U, T) = 1](cid:12)
(cid:12)
r← Z𝑛

𝑞, e ← 𝐷𝑚

r← Z𝑛ℓ ×𝑚
𝑞

r← Z𝑚

𝑞 , U

Z,𝜎 , v

, and T ← [Iℓ ⊗ A | U] −1
𝑠

(G𝑛ℓ ).4

(cid:12) = negl(𝜆),

In other words, we require that LWE is hard with respect to A even given a fresh gadget trapdoor T for a
related matrix [Iℓ ⊗ A | U].

2.1 Distributed Broadcast Encryption

We now define the notion of distributed broadcast encryption.

Definition 2.8 (Distributed Broadcast Encryption [BZ14, KMW23]). Let 𝜆 be the security parameter and 𝑁
be the number of users. An 𝑁 -user distributed broadcast encryption scheme is a tuple of efficient algorithms
(Setup, KeyGen, IsValid, Enc, Dec) with the following syntax:

• Setup(1𝜆, 1𝑁 ) → pp: On input the security parameter 𝜆 and the number of users 𝑁 , the setup

algorithm outputs the public parameters pp.

• KeyGen(pp, 𝑖) → (pk𝑖, sk𝑖): On input the public parameters pp and an index 𝑖 ∈ [𝑁 ], the key-

generation algorithm outputs a public key and secret key (pk𝑖, sk𝑖).

• IsValid(pp, 𝑖, pk𝑖) → 𝑏: On input the public parameters pp, an index 𝑖 ∈ [𝑁 ], and a public key pk𝑖,

the validity-checking algorithm outputs a bit 𝑏 ∈ {0, 1}.

• Enc(pp, {(𝑖, pk𝑖)}𝑖 ∈𝑆, 𝜇) → ct: On input the public parameters pp, a collection of public keys pk𝑖 and

a message 𝜇 ∈ {0, 1}, the encryption algorithm outputs a ciphertext ct.

• Dec(pp, {(𝑖, pk𝑖)}𝑖 ∈𝑆, ct, ( 𝑗, sk𝑗 )) → 𝜇: On input the public parameters pp, a collection of public keys
pk𝑖, a ciphertext ct, and a secret key sk𝑗 for an index 𝑗, the decryption algorithm outputs a message
𝜇 ∈ {0, 1}.

We require that (Setup, KeyGen, IsValid, Enc, Dec) satisfy the following properties:

• Correctness: For a security parameter 𝜆 ∈ N, a bound 𝑁 on the number of users, and an adversary

A, we define the correctness experiment as follows:

– The challenger samples pp ← Setup(1𝜆, 1𝑁 ) and gives pp to A.

4Note that this distribution is only well defined when G𝑛ℓ is in the image of [Iℓ ⊗ A | U]. Thus, when G𝑛ℓ is not in the image, we
set T = ⊥. Accordingly, taking 𝑚 ≥ 2𝑛 log 𝑞 ensures that this event occurs with negligible probability (Corollary 2.2).

14

– The adversary specifies a target index 𝑗 ∈ [𝑁 ]. The challenger responds by computing

(pk𝑗, sk𝑗 ) ← KeyGen(pp, 𝑗). It gives pk𝑗 to the adversary A.

– The adversary outputs a set 𝑆 ⊆ [𝑁 ], a collection of public keys pk𝑖 for 𝑖 ∈ 𝑆 \ { 𝑗 }, and a

message 𝜇 ∈ {0, 1}.

– The challenger checks that 𝑗 ∈ 𝑆 and that IsValid(pp, 𝑖, pk𝑖) = 1 for each 𝑖 ∈ 𝑆 \ { 𝑗 } and
outputs 𝑏 = 1 if not. Otherwise, the challenger computes ct ← Enc(pp, {(𝑖, pk𝑖)}𝑖 ∈𝑆, 𝜇) and
𝜇′ ← Dec(pp, {(𝑖, pk𝑖)}𝑖 ∈𝑆, ct, ( 𝑗, sk𝑗 )). It outputs 𝑏 = 1 if 𝜇 = 𝜇′ and 𝑏 = 0 otherwise.

We say that the scheme is correct if for all 𝜆, 𝑁 ∈ N and all adversaries A, there exists a negligible
function negl(·) such that for all 𝜆 ∈ N, Pr[𝑏 = 1] ≥ 1 − negl(𝜆) in the correctness experiment.

• Verifiable keys: For all 𝜆, 𝑁 ∈ N, and all indices 𝑖 ∈ [𝑁 ], it holds that

(cid:20)

Pr

IsValid(pp, 𝑖, pk𝑖) = 1 :

pp ← Setup(1𝜆, 1𝑁 )
(pk𝑖, sk𝑖) ← KeyGen(pp, 𝑖)

(cid:21)

≥ 1 − negl(𝜆).

• Selective security: For a security parameter 𝜆, a bound 𝑁 on the number of users, and a bit 𝑏 ∈ {0, 1},

we define the selective security game between an adversary A and a challenger as follows:

– On input the security parameter 1𝜆 and the number of users 1𝑁 , the adversary outputs a

challenge set 𝑆 ∗ ⊆ [𝑁 ].

– The challenger samples pp ← Setup(1𝜆, 1𝑁 ) and (pk𝑖, sk𝑖) ← KeyGen(pp, 𝑖) for 𝑖 ∈ 𝑆 ∗. It also

computes ct𝑏 ← Enc(pp, {pk𝑖 }𝑖 ∈𝑆 ∗, 𝑏, 𝑆 ∗) and sends (cid:0)pp, {pk𝑖 }𝑖 ∈𝑆 ∗, ct𝑏 (cid:1) to A.

– At the end of the game, algorithm A outputs 𝑏′ ∈ {0, 1}, which is the output of the experiment.

We say the distributed broadcast encryption scheme is selectively secure if for all polynomials
𝑁 = 𝑁 (𝜆), and all efficient adversaries A, there exists a negligible function negl(·) such that for all
𝜆 ∈ N,

|Pr[𝑏′ = 1 | 𝑏 = 1] − Pr[𝑏′ = 1 | 𝑏 = 0] | = negl(𝜆)
in the selective security game. We say that the scheme is selectively secure for up to 𝑁 users if
Eq. (2.2) holds for the specific value of 𝑁 .

(2.2)

• Short ciphertexts: There exists a fixed polynomial poly(·) such that for all 𝜆, 𝑁 ∈ N, all subsets
𝑆 ⊆ [𝑁 ], all public parameters pp in the support of Setup(1𝜆, 1𝑁 ), all key-pairs (pk𝑖, sk𝑖) in the
support of KeyGen(pp, 𝑖) for 𝑖 ∈ 𝑆, all messages 𝜇 ∈ {0, 1}, and all ciphertexts ct in the support of
Enc(pp, {pk𝑖 }𝑖 ∈𝑆, 𝜇, 𝑆), it holds that |ct| ≤ poly(𝜆 + log 𝑁 ).

Remark 2.9 (Encrypting Long Messages). Definition 2.8 considers the (simple) setting where the ciphertext
encrypts a single bit. It is straightforward to support encrypting longer messages by composing with a
symmetric encryption scheme. Namely, to encrypt a message 𝜇 ∈ {0, 1}𝑚, the encryption algorithm samples
a symmetric key 𝑘 ∈ {0, 1}poly(𝜆) , encrypts the bits of 𝑘 using the broadcast encryption scheme, and then
encrypts 𝜇 using the symmetric key 𝑘. The size of the overall ciphertext is then |𝜇| + poly(𝜆, log 𝑁 ).

15

3 Distributed Broadcast Encryption from Lattices

In this section, we give our construction of a selectively-secure distributed broadcast encryption scheme.
We begin by introducing an intermediate assumption called the ℓ-structured LWE assumption which we
will use in our security analysis. Then, in Section 4, we show that our intermediate assumption follows from
the ℓ ′-succinct LWE assumption (Assumption 2.7) for ℓ ′ ≥ ℓ · 𝑂 (𝑛 log 𝑞), where 𝑛, 𝑞 are lattice parameters.

Assumption 3.1 (ℓ-Structured LWE). Let 𝜆 be a security parameter and 𝑛 = 𝑛(𝜆), 𝑚 = 𝑚(𝜆), 𝑞 = 𝑞(𝜆), 𝜎 =
𝜎 (𝜆) be lattice parameters. Let 𝑠 = 𝑠 (𝜆) be a Gaussian width parameter. Let 𝑘 = 𝑘 (𝜆) and ℓ = ℓ (𝜆) be
dimension parameters. We say that the ℓ-structured LWE assumption with parameters (𝑛, 𝑚, 𝑞, 𝜎, 𝑠, 𝑘) holds
if for all efficient adversaries A, there exists a negligible function negl(·) such that for all 𝜆 ∈ N:
(cid:12)Pr[A (A, sTA + eT, Z, R, T) = 1] − Pr[A (A, uT, Z, R, T) = 1](cid:12)
(cid:12)
r← Z𝑛×𝑚
𝑞 , Z = [Z1 | · · · | Z𝑘 ] r← Z𝑛×𝑚𝑘
, s
𝑞
(G𝑛ℓ ), and

(cid:12) = negl(𝜆),
, R = [r1 | · · · | rℓ ] ← 𝐷𝑚×ℓ
Z,𝑠

where A
T ← (Vℓ,𝑘 ) −1
𝑠

𝑞, e ← 𝐷𝑚

r← Z𝑚

r← Z𝑛

Z,𝜎 , u

𝑞

,

Vℓ,𝑘 =

A








. . .

−Z1r1
...

A −Z1rℓ

· · · −Z𝑘 r1
. . .
· · · −Z𝑘 rℓ

...









=

A








. . .

−Z(I𝑘 ⊗ r1)
...
A −Z(I𝑘 ⊗ rℓ )









∈ Z𝑛ℓ × (𝑚ℓ+𝑘 )

𝑞

.

(3.1)

Similar to ℓ-succinct LWE, we require that LWE is hard with respect to A even given a trapdoor T for
a related matrix Vℓ,𝑘 . While the right side of the matrix Vℓ,𝑘 appears significantly more structured than
the random matrix U in the ℓ-succinct LWE assumption (Assumption 2.7), we show in Section 4 that this
assumption is implied by the ℓ ′-succinct LWE assumption (when ℓ ′ ≥ ℓ · 𝑂 (𝑛 log 𝑞) and 𝑘 ≥ 3𝑛𝑚 log 𝑞).

Similar to ℓ-succinct LWE, we only consider instantiations with 𝑚 ≥ 𝑂 (𝑛 log 𝑞) so
Parameter setting.
that the matrix A spans Z𝑛
𝑞 with overwhelming probability and the Z𝑖 matrices have sufficient width. We
additionally note that the ℓ-structured LWE assumption is false when 𝑘 is too small. In this setting, the
adversary can use the trapdoor to repeatedly sample (Vℓ,𝑘 ) −1
(0). By Lemma 2.5, these preimages include
𝑠
samples from A−1
Z,𝑠. When 𝑘 is too small, collisions in the value of d will
𝑠
arise with noticeable probability. Such a collision immediately gives a short vector x such that Ax = 0
(which immediately breaks LWE with respect to A). Thus, we require 𝑘 = 𝜔 (log 𝑛) to ensure that collisions
are unlikely to occur. In our setting, we will only consider 𝑘 ≥ 𝑂 (𝑛𝑚 log 𝑞). In this case, the marginal
distribution of Z(d ⊗ I𝑚) is statistically close to uniform by Lemma 2.4. For this parameter reigme, we can
in fact show that the ℓ-structured LWE assumptions holds under the ℓ ′-succinct LWE for ℓ ′ ≥ ℓ · 𝑂 (𝑛 log 𝑞).
We provide this reduction in Section 4.

(Z(d ⊗ I𝑚)r𝑖) where d ← 𝐷𝑘

3.1 Distributed Broadcast Encryption from ℓ-Structured LWE
In this section, we describe our distributed broadcast encryption scheme from ℓ-structured LWE, where
ℓ = 𝑁 is the bound on the number of users in the system.

Construction 3.2 (Distributed Broadcast Encryption). Let 𝜆 ∈ N be a security parameter, 𝑁 ∈ N be
the number of users, and 𝑛 = 𝑛(𝜆, 𝑁 ), 𝑚 = 𝑚(𝜆, 𝑁 ), 𝑞 = 𝑞(𝜆, 𝑁 ), 𝜎 = 𝜎 (𝜆, 𝑁 ) be lattice parameters. Let
𝑠0 = 𝑠0(𝜆, 𝑁 ), 𝑠1 = 𝑠1(𝜆, 𝑁 ) be Gaussian width parameters, 𝑘 = 𝑘 (𝜆, 𝑁 ) be a dimension, and 𝛽 = 𝛽 (𝜆, 𝑁 ) be a
norm bound. We construct our distributed broadcast encryption scheme (Setup, KeyGen, IsValid, Enc, Dec)
as follows:

16

• Setup(1𝜆, 1𝑁 ): On input the security parameter 𝜆 and the bound on the number of users 𝑁 , the setup

algorithm proceeds as follows:

1. Sample (A, TA) ← TrapGen(1𝑛, 𝑞, 𝑚), B
2. For each 𝑖 ∈ [𝑘], sample Z𝑖

r← Z𝑛×𝑚
𝑞

sample r𝑖 ← 𝐷𝑚
.
Z,𝑠0
3. Sample TV ← SamplePre(cid:0)V𝑁 ,𝑘, (cid:2) I𝑁 ⊗TA

0

(cid:3), G𝑛𝑁 , 𝑠0(cid:1), where

, p

r← Z𝑛×𝑚
𝑞

r← Z𝑛
𝑞.
and let Z = [Z1 | · · · | Z𝑘 ] ∈ Z𝑛×𝑚𝑘

𝑞

. For each 𝑖 ∈ [𝑁 ],

V𝑁 ,𝑘 =

. . .

−Z1r1
...

A −Z1r𝑁

A








· · · −Z𝑘 r1
. . .
· · · −Z𝑘 r𝑁

...

=









A








. . .

−Z(I𝑘 ⊗ r1)
...
A −Z(I𝑘 ⊗ r𝑁 )









∈ Z𝑛𝑁 × (𝑚𝑁 +𝑘 )

𝑞

.

(3.2)

Output pp = (A, B, p, Z, {r𝑖 }𝑖 ∈ [𝑁 ], TV).

• KeyGen(pp, 𝑖): On input the public parameters pp = (A, B, p, Z, {r𝑖 }𝑖 ∈ [𝑁 ], TV) and an index 𝑖 ∈ [𝑁 ],

the key-generation algorithm samples

y1

...




y𝑁


d











← SamplePre(V𝑁 ,𝑘, TV, u𝑖 ⊗ (p + Br𝑖), 𝑠1),

(3.3)

where u𝑖 ∈ {0, 1}𝑁 is the the 𝑖th standard basis vector, y𝑖 ∈ Z𝑚 for each 𝑖 ∈ [𝑁 ], and d ∈ Z𝑘 . It sets
W = Z(d ⊗ I𝑚) ∈ Z𝑛×𝑚

and outputs the public key pk = (W, {y𝑗 } 𝑗≠𝑖) and the secret key sk = y𝑖.

𝑞

• IsValid(pp, 𝑖, pk𝑖): On input the public parameters pp = (A, B, p, Z, {r𝑖 }𝑖 ∈ [𝑁 ], TV), an index 𝑖 ∈ [𝑁 ],
and a public key pk𝑖 = (W𝑖, {y𝑖,𝑗 } 𝑗≠𝑖), the validity-checking algorithm outputs 1 if the following
holds:

∀𝑗 ≠ 𝑖 : Ay𝑖,𝑗 = W𝑖r𝑗

and

∥y𝑖,𝑗 ∥ ≤ 𝛽.

Otherwise, the algorithm outputs 0.

• Enc(pp, {( 𝑗, pk𝑗 )} 𝑗 ∈𝑆, 𝜇): On input the public parameters pp = (A, B, p, Z, {r𝑖 }𝑖 ∈ [𝑁 ], TV), a collection
of public keys pk𝑗 = (W𝑗, {y𝑗,𝑗 ′ } 𝑗 ′≠𝑗 ) for each 𝑗 ∈ 𝑆, and a message 𝜇 ∈ {0, 1}, the encryption
r← {0, 1}𝑚. It computes W𝑆 = (cid:205)𝑗 ∈𝑆 W𝑗
r← {0, 1}𝑚×𝑚, and h
algorithm samples s
and outputs

𝑞, e ← 𝐷𝑚

r← Z𝑛

Z,𝜎 , H

ct = (cid:0)sTA + eT , sT(B + W𝑆 ) + eTH , sTp + eTh + 𝜇 · ⌊𝑞/2⌋ (cid:1).

• Dec(pp, {( 𝑗, pk𝑗 )} 𝑗 ∈𝑆, ct, (𝑖, sk𝑖)): On input the public parameters pp = (A, B, p, Z, {r𝑖 }𝑖 ∈ [𝑁 ], TV), a
2, 𝑐3), and a

collection of public keys pk𝑗 = (W𝑗, {y𝑗,𝑗 ′ } 𝑗 ′≠𝑗 ) for each 𝑗 ∈ 𝑆, a ciphertext ct = (cT
secret key sk𝑖 = y𝑖,𝑖 ∈ Z𝑚

𝑞 for an index 𝑖, the decryption algorithm computes

1, cT

𝑧 = 𝑐3 + cT

2r𝑖 − cT

1 (cid:169)
y𝑖,𝑖 +
(cid:173)
(cid:171)

∑︁

𝑗 ∈𝑆\{𝑖 }

y𝑗,𝑖(cid:170)
(cid:174)
(cid:172)

∈ Z𝑞,

and outputs ⌊𝑧⌉ where ⌊𝑧⌉ outputs 0 if −𝑞/4 ≤ 𝑧 < 𝑞/4 and 1 otherwise.

17

Theorem 3.3 (Verifiable Keys). Suppose 𝑞 is prime, 𝑛 ≥ 𝜆, 𝑚 ≥ 2𝑛 log 𝑞, 𝑠0 ≥ (𝑚𝑁 + 𝑘) log(𝑛𝑁 ), 𝑠1 ≥
(𝑚𝑁 + 𝑘)

𝑚𝑠1. Then, Construction 3.2 has verifiable keys.

𝑚𝑠0 log(𝑛𝑁 ), and 𝛽 ≥

√

√

Proof. Let 𝜆, 𝑁 ∈ N and take any index 𝑖 ∈ [𝑁 ]. Let pp = (A, B, p, Z, {r𝑖 }𝑖 ∈ [𝑁 ], TV) ← Setup(1𝜆, 1𝑁 ), and
sample (pk𝑖, sk𝑖) ← KeyGen(pp, 𝑖). Then, we can write

We now show that IsValid(pp, 𝑖, pk𝑖) = 1 with overwhelming probability:

pk𝑖 = (cid:0)W𝑖, {y𝑖,𝑗 } 𝑗≠𝑖 (cid:1)

and sk𝑖 = y𝑖,𝑖 .

• Since 𝑠0 ≥ (𝑚𝑁 +𝑘) log(𝑛𝑁 ), by Lemma 2.6, the distribution of TV is statistically close to (V𝑁 ,𝑘 ) −1

Since 𝑚 ≥ 2𝑛 log 𝑞 and 𝑞 is prime, by Lemmas 2.3 and 2.5, we have that ∥TV∥ ≤
whelming probability.

√

𝑠0 (G𝑛𝑁 ).
𝑚𝑠0 with over-

• Since 𝑠1 ≥ (𝑚𝑁 + 𝑘)

√

Eq. (1.2) is statistically close to sampling from (V𝑁 ,𝑘 ) −1
Eq. (3.2)) and using Eq. (2.1), this means that for all 𝑗 ≠ 𝑖

𝑚𝑠0 log(𝑛𝑁 ), by Lemma 2.6, the distribution of y𝑖,1, . . . , y𝑖,𝑁 , d𝑖 output by
𝑠1 (u𝑖 ⊗ (p + Br𝑖)). By construction of V𝑁 ,𝑘 (see

0 = Ay𝑖,𝑗 − Z(I𝑘 ⊗ r𝑗 )d𝑖 = Ay𝑖,𝑗 − Z(I𝑘 ⊗ r𝑗 )(d𝑖 ⊗ 1) = Ay𝑖,𝑗 − Z(d𝑖 ⊗ I𝑚)r𝑗 .

By definition of KeyGen, it sets W𝑖 = Z(d𝑖 ⊗ I𝑚). Correspondingly, this means that

• By Lemmas 2.3 and 2.5, ∥y𝑖,𝑗 ∥ ≤

√

𝑚𝑠1 ≤ 𝛽 with overwhelming probability.

Ay𝑖,𝑗 = Z(d𝑖 ⊗ I𝑚)r𝑗 = W𝑖r𝑗 .

Thus, IsValid(pp, 𝑖, pk𝑖) = 1 holds with overwhelming probability.

□

√

√

𝑚𝑠0 log(𝑛𝑁 ), 𝛽 ≥

Theorem 3.4 (Correctness). Suppose the modulus 𝑞 is prime, 𝑚 ≥ 2𝑛 log 𝑞, 𝑠0 ≥ (𝑚𝑁 + 𝑘) log(𝑛𝑁 ),
𝑛𝑚𝑠0). Then, Construction 3.2 satisfies
𝑠1 ≥ (𝑚𝑁 + 𝑘)
correctness.
Proof. Let pp = (A, B, p, Z, {r𝑖 }𝑖 ∈ [𝑁 ], TV) ← Setup(1𝜆, 1𝑁 ). Take any index 𝑖 ∈ [𝑁 ], and let (pk𝑖, sk𝑖) ←
KeyGen(msk, 𝑖). Write pk𝑖 = (cid:0)W𝑖, {y𝑖,𝑗 } 𝑗≠𝑖 (cid:1) and sk𝑖 = y𝑖,𝑖. By the same analysis as in the proof of
Theorem 3.3, we have ∥y𝑖,𝑖 ∥ ≤ 𝛽 and Ay𝑖,𝑖 − Z(d𝑖 ⊗ I𝑚)r𝑖 = p + Br𝑖. Since W𝑖 = Z(d𝑖 ⊗ I𝑚), this means that

𝑚𝑠1, and 𝑞 ≥ 4

𝑛𝑚𝜎 (1 + 𝑁 𝛽 +

√

√

Take any set 𝑆 ⊆ [𝑁 ] and any collection of public keys {pk𝑗 } 𝑗 ∈𝑆\{𝑖 } where pk𝑗 satisfies IsValid(pp, 𝑖, pk𝑖) = 1.
This means that for all 𝑗 ∈ 𝑆 \ {𝑖},

Ay𝑖,𝑖 = p + Br𝑖 + W𝑖r𝑖

(3.4)

Ay𝑗,𝑖 = W𝑗 r𝑖

and

∥y𝑗,𝑖 ∥ ≤ 𝛽.

(3.5)

Take any message 𝜇 ∈ {0, 1} and let ct = (cT
𝑞 , H ∈
{0, 1}𝑚×𝑚, h ∈ {0, 1}𝑚 be the components sampled by encryption. Consider the output of the decryption
algorithm Dec(pp, {(𝑖, pk𝑖)}𝑖 ∈𝑆, ct, ( 𝑗, sk𝑗 )). First,

2, 𝑐3) ← Enc(pp, {pk𝑖 }𝑖 ∈𝑆, 𝜇, 𝑆). Let s ∈ Z𝑛

𝑞, e ∈ Z𝑚

1, cT

1 (cid:169)
y𝑖,𝑖 +
cT
(cid:173)
(cid:171)

∑︁

𝑗 ∈𝑆\{𝑖 }

y𝑗,𝑖(cid:170)
(cid:174)
(cid:172)

= sTAy𝑖,𝑖 +

∑︁

𝑗 ∈𝑆\{𝑖 }

18

sTAy𝑗,𝑖 + eTy𝑖,𝑖 +

∑︁

eTy𝑗,𝑖

.

(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)

(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)

(cid:125)

(cid:124)

𝑗 ∈𝑆\{𝑖 }
(cid:123)(cid:122)
˜𝑒1

Combined with Eqs. (3.4) and (3.5), this becomes

1 (cid:169)
y𝑖,𝑖 +
cT
(cid:173)
(cid:171)

∑︁

𝑗 ∈𝑆\{𝑖 }

y𝑗,𝑖(cid:170)
(cid:174)
(cid:172)

= sT(p + Br𝑖 + W𝑖r𝑖) +

∑︁

𝑗 ∈𝑆\{𝑖 }

sTW𝑗 r𝑖 + ˜𝑒1 = sT(p + Br𝑖 + W𝑆 r𝑖) + ˜𝑒1,

using the fact that W𝑆 = (cid:205)𝑗 ∈𝑆 W𝑗 and 𝑖 ∈ 𝑆. Next,

𝑐3 + cT

2r𝑖 = 𝜇 · ⌊𝑞/2⌋ + sTp + sT(B + W𝑆 )r𝑖 + eTh + eTHr𝑖
(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)
(cid:125)

(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)(cid:32)

(cid:124)

.

(cid:123)(cid:122)
˜𝑒2

Putting everything together, we have

𝑐3 + cT

2r𝑖 − cT

1 (cid:169)
y𝑖,𝑖 +
(cid:173)
(cid:171)

∑︁

𝑗 ∈𝑆\{𝑖 }

y𝑗,𝑖(cid:170)
(cid:174)
(cid:172)

= 𝜇 · ⌊𝑞/2⌋ − ˜𝑒1 + ˜𝑒2.

It suffices to show that | ˜𝑒1 − ˜𝑒2| < 𝑞/4. We show this holds with overwhelming probability:
√

• Since Enc samples e ← 𝐷𝑚

Z,𝜎 , by Lemma 2.3, with overwhelming probability, ∥e∥ ≤
√

𝑛𝜎.

• Since ∥y𝑗,𝑖 ∥ ≤ 𝛽 for all 𝑗 ∈ 𝑆, it follows that |eTy𝑗,𝑖 | ≤

𝑛𝑚𝛽𝜎. Thus,

| ˜𝑒1| ≤

∑︁

𝑗 ∈𝑆

|eTy𝑗,𝑖 | ≤ 𝑁

√

𝑛𝑚𝛽𝜎.

• Next, H ∈ {0, 1}𝑚×𝑚 and h ∈ {0, 1}𝑚 so |eTh| ≤

Lemma 2.3, with overwhelming probability ∥r𝑖 ∥ ≤

| ˜𝑒2| ≤ |eTh| + |eTHr𝑖 | ≤

Correctness holds as long as

√

√

𝑛𝑚𝜎 and ∥eTH∥ ≤
√
𝑛𝑠0. Then, |eTHr𝑖 | ≤ 𝑛𝑚2𝜎𝑠0. Thus,
√

𝑛𝑚𝜎. Since r𝑖 ← 𝐷𝑚
Z,𝑠0

√

𝑛𝑚𝜎 (1 +

𝑛𝑚𝑠0).

𝑞 ≥ 4| ˜𝑒1 − ˜𝑒2| ≥ 4

√

𝑛𝑚𝜎 (1 + 𝑁 𝛽 +

√

𝑛𝑚𝑠0).

, by

□

Theorem 3.5 (Selective Security). Let 𝜆 be a security parameter and 𝑁 = 𝑁 (𝜆) be any polynomial function.
Suppose 𝑛 ≥ 𝜆, 𝑚 ≥ 3𝑛 log 𝑞, 𝑠0 ≥ (𝑚𝑁 + 𝑘) log(𝑛𝑁 ) and 𝑠1 ≥ (𝑚𝑁 + 𝑘)
𝑚𝑠0 log(𝑛𝑁 ). Then, under
the 𝑁 -structured LWE assumption (Assumption 3.1) with parameters (𝑛, 𝑚, 𝑞, 𝜎, 𝑠0, 𝑘), Construction 3.2 is
selectively-secure for up to 𝑁 users.

√

Proof. Take any polynomial 𝑁 = 𝑁 (𝜆) and any efficient adversary A for the selective security game. We
start by defining a sequence of hybrid experiments:

• Hyb(𝑏 )
0

: This is the selective security game with challenge bit 𝑏 ∈ {0, 1}. At the beginning of the
game, the adversary A declares the set 𝑆 ∗ ⊆ [𝑁 ]. The challenger then samples pp ← Setup(1𝜆, 1𝑁 ),
(pk𝑖, sk𝑖) ← KeyGen(pp, 𝑖) for each 𝑖 ∈ 𝑆 ∗, and ct ← Enc(pp, {pk𝑖 }𝑖 ∈𝑆 ∗, 𝑏, 𝑆 ∗). The challenger gives
(pp, {pk𝑖 }𝑖 ∈𝑆 ∗, ct𝑏) to the adversary A. To recall, the challenger samples the elements as follows:

– The challenger starts by sampling the components (A, TA) ← TrapGen(1𝑛, 𝑞, 𝑚), B
, and r1, . . . , r𝑁 ← 𝐷𝑚
Z,𝑠0

. It sets Z = [Z1 | · · · | Z𝑘 ] ∈ Z𝑛×𝑚𝑘

r← Z𝑛×𝑚
𝑞

r← Z𝑛

𝑞

r← Z𝑛×𝑚
,
𝑞
and

𝑞, Z1, . . . , Z𝑘
p
V𝑁 ,𝑘 as in Eq. (3.2).

19

– Next, it samples a trapdoor TV ← SamplePre(V𝑁 ,𝑘, (cid:2) I𝑁 ⊗TA

(cid:3), G𝑛𝑁 , 𝑠0). The challenger sets the

0

public parameters to be

– To generate the public key for 𝑖 ∈ 𝑆 ∗, the challenger samples

pp = (A, B, p, Z, {r𝑖 }𝑖 ∈ [𝑁 ], TV).

𝜿𝑖 ← SamplePre(V𝑁 ,𝑘, TV, u𝑖 ⊗ (p + Br𝑖), 𝑠1),

and then parses

𝜿𝑖 =

y𝑖,1

...




y𝑖,𝑁


d𝑖











∈ Z𝑁𝑚+𝑘
𝑞

,

(3.6)

where y𝑖,𝑗 ∈ Z𝑚

𝑞 and d𝑖 ∈ Z𝑘

𝑞. It sets W𝑖 = Z(d𝑖 ⊗ I𝑚) and pk𝑖 = (cid:0)W𝑖, {y𝑖,𝑗 } 𝑗≠𝑖 (cid:1).

– Finally, to generate the challenge ciphertext, the challenger samples s

𝑞, e ← 𝐷𝑚
Z,𝜎 ,
It sets W𝑆 = (cid:205)𝑗 ∈𝑆 ∗ W𝑗 and constructs the challenge

r← Z𝑛

r← {0, 1}𝑚×𝑚, and h

r← {0, 1}𝑚.

H
ciphertext as

ct𝑏 = (cT

1, cT

2, 𝑐3) = (cid:0)sTA + eT , sT(B + W𝑆 ) + eTH , sTp + eTh + 𝑏 · ⌊𝑞/2⌋ (cid:1).

At the end of the experiment, algorithm A outputs a bit 𝑏′ ∈ {0, 1}, which is the output of the
experiment.

• Hyb(𝑏 )
1

: Same as Hyb(𝑏 )
0

, except the challenger samples TV ← (V𝑁 ,𝑘 ) −1

𝑠0 (G𝑛𝑁 ).

• Hyb(𝑏 )
2

: Same as Hyb(𝑏 )
1

, except for all 𝑖 ∈ 𝑆 ∗, the challenger samples 𝜿𝑖 ← (V𝑁 ,𝑘 ) −1

𝑠1 (u𝑖 ⊗ (p + Br𝑖)).

• Hyb(𝑏 )
3

: Same as Hyb(𝑏 )
2

, except the challenger samples A

r← Z𝑛×𝑚
𝑞

.

• Hyb(𝑏 )
4

: Same as Hyb(𝑏 )
3

, except for all 𝑖 ∈ 𝑆 ∗, the challenger first samples d𝑖 ← 𝐷𝑘

. Then, it sets

Z,𝑠1

W𝑖 = Z(d𝑖 ⊗ I𝑚). Finally, it samples

∀𝑗 ≠ 𝑖 : y𝑖,𝑗 ← A−1

𝑠1 (W𝑖r𝑗 )

and y𝑖,𝑖 ← A−1

𝑠1 (p + Br𝑖 + W𝑖r𝑖).

• Hyb(𝑏 )
5

: Same as Hyb(𝑏 )
4

, except for all 𝑖 ∈ 𝑆 ∗, the challenger samples y𝑖,𝑖 ← A−1

𝑠1 (W𝑖r𝑖).

• Hyb(𝑏 )
6

: Same as Hyb(𝑏 )
5

, except for all 𝑖 ∈ 𝑆 ∗, the challenger samples 𝜿𝑖 ← (V𝑁 ,𝑘 ) −1

𝑠1 (0𝑛𝑁 ) and the

components y𝑖,𝑗 , d𝑖 are again derived from 𝜿𝑖 according to Eq. (3.6).

• Hyb(𝑏 )
7
• Hyb(𝑏 )
8

: Same as Hyb(𝑏 )
6

except for all 𝑖 ∈ 𝑆 ∗, the challenger samples 𝜿𝑖 ← SamplePre(V𝑁 ,𝑘, TV, 0𝑛𝑁 , 𝑠1).

: Same as Hyb(𝑏 )
7

, except the challenger sets B = B∗ − W𝑆 ∗, where B∗ r← Z𝑛×𝑚

𝑞

.

: Same as Hyb(𝑏 )
8

except the challenger sets B∗ = AH and p = Ah.

• Hyb(𝑏 )
9
• Hyb(𝑏 )
1h + 𝑏 · ⌊𝑞/2⌋.
cT

10 : Same as Hyb(𝑏 )

9

except the challenger samples c1

20

r← Z𝑚

𝑞 and sets cT

2 = cT

1H and 𝑐3 =

• Hyb(𝑏 )

11 : Same as Hyb(𝑏 )

10 except the challenger samples B∗ r← Z𝑛×𝑚

𝑞

, p

r← Z𝑛

𝑞, c2

r← Z𝑚

𝑞 and 𝑐3

r← Z𝑞.

𝑖

(A) to denote the output distribution of an execution of Hyb(𝑏 )

We write Hyb(𝑏 )
now argue that each adjacent pair of distributions are indistinguishable.
Lemma 3.6. Suppose 𝑛 ≥ 𝜆, 𝑚 ≥ 3𝑛 log 𝑞 and 𝑠0 ≥ (𝑚𝑁 + 𝑘) log(𝑛𝑁 ). Then, Hyb(𝑏 )
0

𝑖 with adversary A. We

(A)

𝑠
≈ Hyb(𝑏 )
1

(A).

Proof. Since 𝑚 ≥ 3𝑛 log 𝑞 and 𝑠0 ≥ (𝑚𝑁 + 𝑘) log(𝑛𝑁 ), by Lemma 2.6, the distribution of TV in Hyb(𝑏 )
statistically indistinguishable from sampling TV ← (V𝑁 ,𝑘 ) −1
𝑠0 (G𝑛𝑁 ).
√
𝑚𝑠0 log(𝑛𝑁 ). Then, Hyb(𝑏 )
1

Lemma 3.7. Suppose 𝑛 ≥ 𝜆, 𝑚 ≥ 2𝑛 log 𝑞 and 𝑠1 ≥ (𝑚𝑁 +𝑘)

(A)

0

is
□

Proof. Since 𝑚 ≥ 2𝑛 log 𝑞 and 𝑞 is prime, by Lemmas 2.3 and 2.5, we have that ∥TV∥ ≤
overwhelming probability. Since 𝑠1 ≥ (𝑚𝑁 + 𝑘)
Hyb(𝑏 )
1
follows by a hybrid argument.

𝑚𝑠0 with
𝑚𝑠0 log(𝑛𝑁 ), by Lemma 2.6, the distribution of 𝜿𝑖 in
𝑠1 (u𝑖 ⊗ (p + Br𝑖)). Since 𝑁 = poly(𝜆), the claim now
□

is statistically close to sampling from (V𝑁 ,𝑘 ) −1

√

𝑠
≈ Hyb(𝑏 )
2
√

(A).

Lemma 3.8. Suppose 𝑛 ≥ 𝜆 and 𝑚 ≥ 3𝑛 log 𝑞. Then, Hyb(𝑏 )
2

(A)

𝑠
≈ Hyb(𝑏 )
3

(A).

Proof. Follows immediately by Lemma 2.6.
Lemma 3.9. Suppose 𝑛 ≥ 𝜆, 𝑚 ≥ 2𝑛 log 𝑞, and 𝑠1 ≥ log(𝑚𝑁 ). Then, Hyb(𝑏 )
3

(A)

𝑠
≈ Hyb(𝑏 )
4

(A).

□

Proof. By Lemma 2.5, for each 𝑖 ∈ 𝑆 ∗, the distribution of {y𝑖,𝑗 } 𝑗 ∈ [𝑁 ] and d𝑖 in Hyb(𝑏 )
the distribution

3

is statistically close to

d𝑖 ← 𝐷𝑘

Z,𝑠1

and ∀𝑗 ≠ 𝑖 : y𝑖,𝑗 ← A−1

𝑠1 (Z(I𝑘 ⊗ r𝑗 )d𝑖)

and y𝑖,𝑖 ← A−1

𝑠1 (p + Br𝑖 + Z(I𝑘 ⊗ r𝑖)d𝑖).

In Hyb(𝑏 )
3

, the challenger then sets W𝑖 = Z(d𝑖 ⊗ I𝑚). In this case, by Eq. (2.1),

Z(I𝑘 ⊗ r𝑗 )d𝑖 = Z(I𝑘 ⊗ r𝑗 )(d𝑖 ⊗ 1) = Z(d𝑖 ⊗ I𝑚)r𝑗 = W𝑖r𝑗 .

The challenger’s sampling procedure in Hyb(𝑏 )
3
W𝑖 = Z(d𝑖 ⊗ I𝑚), and finally sampling

is thus equivalent to first sampling d𝑖 ← 𝐷𝑘

Z,𝑠1

, then setting

∀𝑗 ≠ 𝑖 : y𝑖,𝑗 ← A−1

𝑠1 (W𝑖r𝑗 )

and y𝑖,𝑖 ← A−1

𝑠1 (p + Br𝑖 + W𝑖r𝑖).

This is the sampling procedure in Hyb(𝑏 )
4
over each 𝑖 ∈ 𝑆 ∗.
Lemma 3.10. The distributions Hyb(𝑏 )
4

. Since 𝑁 = poly(𝜆), the claim now follows by a hybrid argument
□

(A) and Hyb(𝑏 )
5

(A) are identically distributed.

Proof. The adversary’s view in the two experiments is independent of y𝑖,𝑖 for all 𝑖 ∈ 𝑆 ∗, so these two
□
distributions are identical.

Lemma 3.11. Suppose 𝑛 ≥ 𝜆 and 𝑚 ≥ 2𝑛 log 𝑞, and 𝑠1 ≥ log(𝑚𝑁 ). Then, Hyb(𝑏 )
5

(A)

𝑠
≈ Hyb(𝑏 )
6

(A).

21

Proof. This follows by a similar argument as in the proof of Lemma 3.9. Specifically, by Lemma 2.5, the
distribution of {y𝑖,𝑗 } 𝑗 ∈ [𝑁 ] and d𝑖 in Hyb(𝑏 )

is statistically close to the distribution

6

d𝑖 ← 𝐷𝑘

Z,𝑠1

and ∀𝑗 ∈ [𝑁 ] : y𝑖,𝑗 ← A−1

𝑠1 (Z(I𝑘 ⊗ r𝑗 )d𝑖).

Then, the challenger sets W𝑖 = Z(d𝑖 ⊗ I𝑚). As in the proof of Lemma 3.9, we can write W𝑖r𝑗 = Z(I𝑘 ⊗ r𝑗 )d𝑖.
Thus, the challenger is sampling y𝑖,𝑗 ← A−1
. □

𝑠1 (W𝑖r𝑗 ) for all 𝑗 ∈ [𝑁 ]. This is the distribution in Hyb(𝑏 )
√
𝑚𝑠0 log(𝑛𝑁 ). Then, Hyb(𝑏 )
6

5

(A)

Lemma 3.12. Suppose 𝑛 ≥ 𝜆, 𝑚 ≥ 2𝑛 log 𝑞 and 𝑠1 ≥ (𝑚𝑁 + 𝑘)
Hyb(𝑏 )
7

(A).

Proof. Follows by the same argument as in the proof of Lemma 3.7.
Lemma 3.13. The distributions Hyb(𝑏 )
7

(A) and Hyb(𝑏 )
8

(A) are identically distributed.

𝑠
≈

□

and Hyb(𝑏 )
8

, none of the 𝜿𝑖 depend on B. As such, the distribution of B is uniform and
□

Proof. In Hyb(𝑏 )
7
independent of W𝑆 ∗ in both experiments. As such, these two distributions are identical.
Lemma 3.14. Suppose 𝑛 ≥ 𝜆, 𝑚 ≥ 2𝑛 log 𝑞 and 𝑞 > 2 is prime. Then, Hyb(𝑏 )
8
Proof. By Lemma 2.1, for all e ∈ Z𝑚

𝑞 , the following two distributions are statistically indistinguishable:

𝑠
≈ Hyb(𝑏 )
9

(A).

(A)

(A, AH, Ah, eTH, eTh) :







The left distribution corresponds to Hyb(𝑏 )

r← Z𝑛×𝑚
A
𝑞
r← {0, 1}𝑚×𝑚
H
r← {0, 1}𝑚
h

and





(A, B∗, p, eTH, eTh) :

r← Z𝑛×𝑚
A
𝑞
B∗ r← Z𝑛×𝑚
, p
𝑞
r← {0, 1}𝑚×𝑚, h

,
r← Z𝑛
𝑞
r← {0, 1}𝑚

H

.





9 while the right distribution corresponds to Hyb(𝑏 )

8

.

□

Lemma 3.15. Suppose the 𝑁 -structured LWE (Assumption 3.1) holds with parameters (𝑛, 𝑚, 𝑞, 𝜎, 𝑠0, 𝑘). Then,
Hyb(𝑏 )
9

𝑐
≈ Hyb(𝑏 )

10 (A).

(A)

Proof. Suppose there exists a bit 𝑏 ∈ {0, 1} and an efficient adversary A that can distinguish between
Hyb(𝑏 )
10 with non-negligible advantage 𝜀 > 0. We use algorithm A to construct an algorithm B
9
that breaks the 𝑁 -structured LWE assumption with parameters (𝑛, 𝑚, 𝑞, 𝜎, 𝑠0, 𝑘):

and Hyb(𝑏 )

1. At the start of the game, algorithm B receives an 𝑁 -structured LWE challenge (A, cT

1, Z, R, TV) from its
challenger. Let V𝑁 ,𝑘 be the matrix from Eq. (3.2) formed from the components Z and R = [r1 | · · · | r𝑁 ].

2. Algorithm B samples H

r← {0, 1}𝑚×𝑚 and h

𝑐3 = cT

1h + 𝑏 · ⌊𝑞/2⌋.

r← {0, 1}𝑚, then sets B∗ = AH, p = Ah, cT

2 = cT

1H and

3. Algorithm B starts running A and receives a challenge set 𝑆 ∗ ⊆ [𝑁 ] from algorithm A. For all
𝑖 ∈ 𝑆 ∗, algorithm B samples 𝜿𝑖 ← SamplePre(V𝑁 ,𝑘, TV, 0𝑛𝑁 , 𝑠1) and sets W𝑖 = Z(d ⊗ I𝑚), where y𝑖,𝑗
and d𝑖 are derived from 𝜿𝑖 according to Eq. (3.6).

4. Algorithm B sets B = B∗ − W𝑆 ∗, pp = (A, B, p, Z, {r𝑖 }𝑖 ∈ [𝑁 ], TV), and pk𝑖 = (W𝑖, {y𝑖,𝑗 } 𝑗≠𝑖) for each
2, 𝑐3). It gives (pp, {pk𝑖 }𝑖 ∈𝑆 ∗, ct𝑏) to A and outputs whatever algorithm A

1, cT

𝑖 ∈ 𝑆 ∗. It sets ct𝑏 = (cT
outputs.

We first show that B correctly simulates an execution of Hyb(𝑏 )
9

and Hyb(𝑏 )
10

for A.

22

• The 𝑁 -structured LWE challenger samples A

the challenger samples TV ← (V𝑁 ,𝑘 ) −1
parameters in Hyb(𝑏 )
9
the public parameters pp are perfectly simulated.

and Hyb(𝑏 )

r← Z𝑛×𝑚
𝑞

. Moreover,
𝑠0 (G𝑛𝑁 ), which coincides with the distribution of the public
10 . Next, algorithm B sets B = AH and p = Ah, so we conclude that

, and R ← 𝐷𝑚×ℓ
Z,𝑠0

r← Z𝑛×𝑚𝑘
𝑞

, Z

• Next, algorithm B samples 𝜿𝑖 using the same procedure as in Hyb(𝑏 )
9

are perfectly simulated.

and Hyb(𝑏 )

10 , so the public keys

• Consider the distribution of the challenge ciphertext:

– If cT

1 = sTA + eT where s

r← Z𝑛

𝑞 and e ← 𝐷𝑚

Z,𝜎 , then

cT
2 = cT
𝑐3 = cT

1H = sTAH + eTH = sTB∗ + eTH = sT(B + W𝑆 ∗) + eTH
1h + 𝑏 · ⌊𝑞/2⌋ = sTAh + eTp + 𝑏 · ⌊𝑞/2⌋ = sTp + eTh + 𝑏 · ⌊𝑞/2⌋ ,

which is the distribution of the challenge ciphertext in Hyb(𝑏 )
9

.

– Conversely, if c1

r← Z𝑚

𝑞 . Then, algorithm B perfectly simulates an execution of Hyb(𝑏 )
10 .

We conclude that algorithm B breaks the 𝑁 -structured LWE problem with the same advantage 𝜀.

Lemma 3.16. If 𝑛 ≥ 𝜆, 𝑚 ≥ 2(𝑛 + 1) log 𝑞, and 𝑞 > 2 is a prime, then Hyb(𝑏 )
Proof. This follows from Lemma 2.1 applied to the matrix (cid:104) A

∈ Z(𝑛+1) ×𝑚
𝑞

(cid:105)

.

cT
1

10 (A)

𝑠
≈ Hyb(𝑏 )

11 (A)

□

□

Lemma 3.17. The experiments Hyb(0)

10 (A) and Hyb(1)

11 (A) are identically distributed.

Proof. By construction, the challenger’s behavior in Hyb(𝑏 )
the adversary’s view in the two distributions is identical.

11 is independent of the challenge bit 𝑏 ∈ {0, 1}, so
□

Combining Lemmas 3.6 to 3.17, selective security follows by a hybrid argument.

□

Parameter instantiation. Let 𝜆 be a security parameter and 𝑁 be a bound on the number of users. We
can instantiate the lattice parameters in Construction 3.2 to satisfy Theorems 3.3 to 3.5:

• We set the lattice dimension 𝑛 = 𝜆 and 𝑚 = 𝑂 (𝑛 log 𝑞).

• We set the noise parameter 𝜎 = poly(𝑛) (such that the LWE assumption with parameters (𝑛, 𝑚, 𝑞, 𝜎)

• We set 𝑠0 = (𝑚𝑁 + 𝑘) log(𝑛𝑁 ) and 𝑠1 = (𝑚𝑁 + 𝑘)

holds). We set the dimension to be 𝑘 = 𝑂 (𝑛𝑚 log 𝑞).
𝑚𝑠0 log(𝑛𝑁 ) = (𝑚𝑁 + 𝑘)2√
√
√
𝑚𝑠1 = (𝑚𝑁 + 𝑘)2𝑚 log2(𝑛𝑁 ) and the modulus 𝑞 such that

• Finally, we set the norm bound 𝛽 =

𝑚 log2(𝑛𝑁 ).

𝑞 ≥ 4

√

𝑛𝑚𝜎 (1 + 𝑁 𝛽 +

√
𝑛𝑚𝑠0) = 𝑁 3 · poly(𝜆, log 𝑁 ).

In this case, log 𝑞 = 𝑂 (log 𝑁 + log 𝜆).

With this setting of parameters, we obtain a distributed broadcast encryption scheme with the following
parameter sizes. Without loss of generality, we assume that 𝑁 ≥ 𝜆.

23

• Public parameter size: The public parameters pp have size |pp| = 𝑁 2 · poly(𝜆, log 𝑁 ).

• Public key size: Each user’s public key pk consists of a matrix W ∈ Z𝑛×𝑚

𝑞

y𝑗 ∈ Z𝑚

𝑞 , so |pk| ≤ (𝑛 + 𝑁 )𝑚 log 𝑞 = 𝑂 (𝑁 𝜆 log2 𝑁 ).

and 𝑁 − 1 cross-terms

• Secret key size: The secret key for user 𝑖 ∈ [𝑁 ] consists of a vector y𝑖 ∈ Z𝑚

𝑞 , so |sk𝑖 | = 𝑂 (𝑚 log 𝑞) =

𝑂 (𝜆 log2 𝑁 ).

• Ciphertext size: The ciphertext for any set 𝑆 ⊆ [𝑁 ] and message 𝜇 ∈ {0, 1} consists of of 2𝑚 + 1

elements of Z𝑞, so |ct| = 𝑂 (𝜆 log2 𝑁 ).

Combined with the reduction from ℓ-structured LWE to ℓ ′-succinct LWE (for ℓ ′ ≥ ℓ · 𝑂 (𝑛 log 𝑞)) from
Section 4 (Theorem 4.1), we obtain the following corollary:

Corollary 3.18 (Distributed Broadcast Encryption from ℓ-succinct LWE). Let 𝜆 be a security parameter
and 𝑁 = 𝑁 (𝜆) be any polynomial. Let ℓ ≥ 𝑁 · 𝑂 (𝜆 log 𝑁 ). Under the ℓ-succinct LWE assumption for
ℓ = 𝑁 · 𝑂 (𝜆 log 𝑁 ) (and a polynomial modulus-to-noise ratio), there exists a selectively-secure distributed
broadcast encryption scheme. Both the size of the ciphertext and a user’s secret key is 𝑂 (𝜆 log2 𝑁 ), the size of a
user’s public key is 𝑂 (𝑁 𝜆 log2 𝑁 ), and the size of the public parameters is 𝑁 2 · poly(𝜆, log 𝑁 ).

Remark 3.19 (Precomputing Encryption and Decryption Keys). Similar to the pairing-based constructions
of distributed broadcast encryption [KMW23, GLWW23, GKPW24], we can improve the efficiency of the
encryption and decryption algorithms when the broadcast set 𝑆 is known in advance. Specifically, we
can view the matrix W𝑆 = (cid:205)𝑖 ∈𝑆 W𝑖 as the public key for encrypting to the set 𝑆; given W𝑆 , encrypting
a message to the set 𝑆 just requires time poly(𝜆, log 𝑁 ). Similarly, if user 𝑗 knows the broadcast set 𝑆 in
advance, she can pre-compute her decryption component y𝑗,𝑆 (cid:66) (cid:205)𝑖 ∈𝑆\{ 𝑗 } y𝑖,𝑗 . Given y𝑗,𝑆 , decryption now
runs in time poly(𝜆, log 𝑁 ). Precomputation is useful in settings where users frequently send or receive
broadcasts to the same set 𝑆.

4 Relating ℓ-Structured LWE and ℓ-Succinct LWE

In this section, we formally show that the ℓ-structured LWE assumption (Assumption 3.1) used in Section 3.1
follows under the ℓ ′-succinct LWE assumption (Assumption 2.7) when ℓ ′ ≥ ℓ · 𝑂 (𝑛 log 𝑞), where 𝑛 is the
lattice dimension and 𝑞 is the modulus. Essentially, our proof shows how to build a trapdoor for the
ℓ-structured LWE assumption using a trapdoor for the ℓ ′-succinct LWE assumption. We refer to Section 1.1
for a high-level overview of our proof strategy.

Theorem 4.1 (ℓ ′-succinct LWE implies ℓ-structured LWE). Let 𝜆 be a security parameter and 𝑛 = 𝑛(𝜆), 𝑚 =
𝑚(𝜆), 𝑞 = 𝑞(𝜆), 𝜎 = 𝜎 (𝜆) be lattice parameters. Let 𝑠 = 𝑠 (𝜆), 𝑠 ′ = 𝑠 ′(𝜆) be Gaussian width parameters, and
ℓ = ℓ (𝜆), 𝑘 = 𝑘 (𝜆) be polynomially-bounded dimensions. Suppose 𝑞 is prime and the following conditions hold:

• 𝑛 ≥ 𝜆, 𝑚 ≥ 2𝑛 log 𝑞, 𝑘 ≥ 3𝑛𝑚 log 𝑞, 𝑞 ≤ 2𝑛;
• 𝑠 ′ ≥ log 𝑚, 𝑠 ≥ max (cid:8)𝑚3/2(ℓ ′ + 1)𝑠 ′ log(𝑛ℓ ′), 𝑘 log(𝑛𝑚)(cid:9).

Let ℓ ′ = ℓ𝑛( ⌊log 𝑞⌋ + 1). Then, the ℓ ′-succinct LWE assumption with parameters (𝑛, 𝑚, 𝑞, 𝜎, 𝑠 ′) implies the
ℓ-structured LWE with parameters (𝑛, 𝑚, 𝑞, 𝜎, 𝑠, 𝑘).

24

Proof. We show how to transform the components in an ℓ ′-succinct LWE instance into those of an ℓ-
structured LWE instance. Specifically, consider the components (A, U, T′) in an ℓ ′-succinct LWE instance
with parameters (𝑛, 𝑚, 𝑞, 𝜎, 𝑠 ′):

r← Z𝑛×𝑚
𝑞

A

and U

r← Z𝑛ℓ ′ ×𝑚
𝑞

and T′ ← [Iℓ ′ ⊗ A | U] −1

𝑠 ′ (G𝑛ℓ ′),

(4.1)

We show how to use these components to construct a tuple (A, Z, R, T) distributed according to the
specification of an ℓ-structured LWE instance with parameters (𝑛, 𝑚, 𝑞, 𝜎, 𝑠, 𝑘):

r← Z𝑛×𝑚
𝑞

A

and Z

r← Z𝑛×𝑚𝑘
𝑞

and R ← 𝐷𝑚×ℓ
Z,𝑠

and T ← (Vℓ,𝑘 ) −1
𝑠

(G𝑛ℓ ),

(4.2)

where Vℓ,𝑘 is the matrix from Eq. (3.1). We construct a reduction algorithm R as follows:

1. On input (A, U, T′), parse

U =

∈ Z𝑛ℓ ×𝑚
𝑞

,

U1


...



Uℓ ′











where U𝑖 ∈ Z𝑛×𝑚

𝑞

. Next, write the gadget matrix G𝑛ℓ as

v1,1


...



vℓ,1


𝑞 for all 𝑖 ∈ [ℓ] and 𝑗 ∈ [ℓ ′]. For each 𝑖 ∈ [ℓ], define

v1,ℓ ′
...
vℓ,ℓ ′

∈ Z𝑛ℓ ×ℓ ′
𝑞

· · ·
. . .
· · ·

G𝑛ℓ =









,

where v𝑖,𝑗 ∈ Z𝑛

(4.3)

(4.4)

ˆv𝑖 (cid:66)

v𝑖,1


...



v𝑖,ℓ ′











∈ Z𝑛ℓ ′
𝑞 .

Then, for each 𝑖 ∈ [ℓ], sample

← SamplePre(cid:0)[Iℓ ′ ⊗ A | U], T′, ˆv𝑖, 𝑠(cid:1) ∈ Z𝑚ℓ ′+𝑚

𝑞

,

(4.5)

x𝑖,1

...




x𝑖,ℓ ′


r𝑖











where x𝑖,𝑗, r𝑖 ∈ Z𝑚
𝑞 .

2. Next, sample (Z′, TZ′) ← TrapGen(1𝑛𝑚, 𝑞, 𝑘) and

d𝑗 ← SamplePre(Z′, TZ′, vec(−U𝑗 ), 𝑠) ∈ Z𝑘
𝑞

(4.6)

for each 𝑗 ∈ [ℓ ′]. Here, vec(−U𝑖) ∈ Z𝑛𝑚
vertically stacking the columns of −U𝑖 from left to right).

𝑞 denotes the vectorization of −U𝑖 (i.e., the vector obtained by

25

3. For each 𝑖 ∈ [𝑘], let Z𝑖 ∈ Z𝑛×𝑚
Let Z = [Z1 | · · · | Z𝑘 ] ∈ Z𝑛×𝑚𝑘

𝑞

𝑞

be the matrix where vec(Z𝑖) = z′
and R = [r1 | · · · | rℓ ] ∈ Z𝑚×ℓ

𝑞

𝑖 ∈ Z𝑛𝑚
𝑞

𝑖 and z′
. Finally, let

is the 𝑖th column of Z′.

Vℓ,𝑘 =

. . .

A








−Z(I𝑘 ⊗ r1)
...
A −Z(I𝑘 ⊗ rℓ )









Output (A, Z, R, T).

∈ Z𝑛ℓ × (𝑚ℓ+𝑘 )

𝑞

and T =

x1,1


...



xℓ,1


d1



· · ·
. . .
· · ·
· · ·

x1,ℓ ′
...
xℓ,ℓ ′
dℓ ′











∈ Z(𝑚ℓ+𝑘 ) ×ℓ ′

𝑞

.

(4.7)

We now show that if the inputs (A, U, T′) to the above algorithm are distributed according to Eq. (4.1),
then the outputs (A, Z, R, T) are statistically close to the distribution in Eq. (4.2). To do so, we define the
following distributions:

• Hyb0: In this experiment, the challenger first samples (A, U, T′) according to Eq. (4.1) and then

outputs (A, Z, R, T) ← R (A, U, T′). Specifically, the challenger does the following:

r← Z𝑛×𝑚
𝑞

– Sample A

, U
according to Eq. (4.3).
– For each 𝑖 ∈ [ℓ], sample

r← Z𝑛ℓ ′ ×𝑚
𝑞

and T′ ← [Iℓ ′ ⊗A | U] −1

𝑠 ′ (G𝑛ℓ ′). Parse U into U1, . . . , Uℓ ′ ∈ Z𝑛×𝑚

𝑞

← SamplePre(cid:0)[Iℓ ′ ⊗ A | U], T′, ˆv𝑖, 𝑠(cid:1) ∈ Z𝑚ℓ ′+𝑚

𝑞

.

x𝑖,1

...




x𝑖,ℓ ′


r𝑖











– Sample (Z′, TZ′) ← TrapGen(1𝑛𝑚, 𝑞, 𝑘) and d𝑗 ← SamplePre(Z′, TZ′, vec(−U𝑗 ), 𝑠) ∈ Z𝑘

𝑞 for

each 𝑗 ∈ [ℓ ′].

– For each 𝑖 ∈ [𝑘], let Z𝑖 ∈ Z𝑛×𝑚

𝑖 and z′
.
𝑞
– Construct Vℓ,𝑘 and T according to Eq. (4.7) and output (A, Z, R, T).

of Z′. Let Z = [Z1 | · · · | Z𝑘 ] ∈ Z𝑛×𝑚𝑘

be the matrix where vec(Z𝑖) = z′

and R = [r1 | · · · | rℓ ] ∈ Z𝑚×ℓ

𝑞

𝑞

𝑖 ∈ Z𝑛𝑚
𝑞

is the 𝑖th column

• Hyb1: Same as Hyb0 except for each 𝑖 ∈ [ℓ], the challenger changes how it samples x𝑖,𝑗 and r𝑖:

– For each 𝑖 ∈ [ℓ], sample

x𝑖,1

...




x𝑖,ℓ ′


r𝑖











← [Iℓ ′ ⊗ A | U] −1
𝑠

( ˆv𝑖) where

ˆv𝑖 =

∈ Z𝑛ℓ ′
𝑞 .

(4.8)

v𝑖,1


...



v𝑖,ℓ ′











• Hyb2: Same as Hyb1 except for each 𝑖 ∈ [ℓ], the challenger again changes how it samples x𝑖,𝑗 and r𝑖:

– For each 𝑖 ∈ [ℓ], sample r𝑖 ← 𝐷𝑚

Z,𝑠 and for all 𝑗 ∈ [ℓ ′], x𝑖,𝑗 ← A−1
𝑠

(v𝑖,𝑗 − U𝑗 r𝑖).

• Hyb3: Same as Hyb2 except the challenger changes how it samples Z′ and d𝑗 .

26

– Sample A

, U
according to Eq. (4.3).

r← Z𝑛×𝑚
𝑞

r← Z𝑛ℓ ′ ×𝑚
𝑞

and T′ ← [Iℓ ′ ⊗A | U] −1

𝑠 ′ (G𝑛ℓ ′). Parse U into U1, . . . , Uℓ ′ ∈ Z𝑛×𝑚

𝑞

– For each 𝑖 ∈ [ℓ], sample r𝑖 ← 𝐷𝑚
– Sample Z′ r← Z𝑛𝑚×𝑘
– For each 𝑖 ∈ [𝑘], let Z𝑖 ∈ Z𝑛×𝑚

𝑞

and d𝑗 ← (Z′) −1
𝑠

Z,𝑠 and for all 𝑗 ∈ [ℓ ′], x𝑖,𝑗 ← A−1
𝑠
(vec(−U𝑗 )) for each 𝑗 ∈ [ℓ ′].

(v𝑖,𝑗 − U𝑗 r𝑖).

𝑖 and z′
.
𝑞
– Construct Vℓ,𝑘 and T according to Eq. (4.7) and output (A, Z, R, T).

of Z′. Let Z = [Z1 | · · · | Z𝑘 ] ∈ Z𝑛×𝑚𝑘

be the matrix where vec(Z𝑖) = z′

and R = [r1 | · · · | rℓ ] ∈ Z𝑚×ℓ

𝑞

𝑞

𝑖 ∈ Z𝑛𝑚
𝑞

is the 𝑖th column

• Hyb4: Same as Hyb3, except the challenger reorders some of the sampling steps:

| Z𝑘 ]

r← Z𝑛×𝑚𝑘
𝑞

and set Z′ = [vec(Z1) |

· · ·

| vec(Z𝑘 )].

– Sample A

, Z = [Z1 |

r← Z𝑛×𝑚
· · ·
𝑞
Sample R = [r1 | · · · | rℓ ] ← 𝐷𝑚×ℓ
.
Z,𝑠
r← Z𝑛ℓ ′ ×𝑚
𝑞

(vec(−U𝑗 )) for each 𝑗 ∈ [ℓ ′].

– Sample U
(Z′) −1
𝑠

. Parse U into U1, . . . , Uℓ ′ ∈ Z𝑛×𝑚

𝑞

according to Eq. (4.3). Sample d𝑗 ←

– For each 𝑖 ∈ [ℓ] and 𝑗 ∈ [ℓ ′], sample x𝑖,𝑗 ← A−1
𝑠
– Construct Vℓ,𝑘 and T according to Eq. (4.7) and output (A, Z, R, T).

(v𝑖,𝑗 − U𝑗 r𝑖).

• Hyb5: Same as Hyb4, except the challenger changes how it samples d𝑗 and U𝑗 :

| Z𝑘 ]

, Z = [Z1 |

r← Z𝑛×𝑚𝑘
𝑞

– Sample A

r← Z𝑛×𝑚
· · ·
𝑞
Sample R = [r1 | · · · | rℓ ] ← 𝐷𝑚×ℓ
.
Z,𝑠
– For each 𝑗 ∈ [ℓ ′], sample d𝑗 ← 𝐷𝑘
Z,𝑠, and set U𝑗 ∈ Z𝑛×𝑚
– For each 𝑖 ∈ [ℓ] and 𝑗 ∈ [ℓ ′], sample x𝑖,𝑗 ← A−1
𝑠
– Construct Vℓ,𝑘 and T according to Eq. (4.7) and output (A, Z, R, T).

(v𝑖,𝑗 − U𝑗 r𝑖).

𝑞

and set Z′ = [vec(Z1) |

· · ·

| vec(Z𝑘 )].

to be the matrix where vec(−U𝑗 ) = Z′d𝑗 .

• Hyb6: In this experiment, the challenger changes how it samples T.

r← Z𝑛×𝑚
𝑞

, Z = [Z1 | · · · | Z𝑘 ] r← Z𝑛×𝑚𝑘

– Sample A
– Construct Vℓ,𝑘 according to Eq. (4.7) and sample T ← (Vℓ,𝑘 ) −1
𝑠
– Output (A, Z, R, T).

and R = [r1 | · · · | rℓ ] ← 𝐷𝑚×ℓ
Z,𝑠
(G𝑛ℓ ).

𝑞

.

In this experiment, the challenger samples (A, Z, R, T) according to Eq. (4.2).

We show that the outputs of each pair of adjacent hybrids are statistically indistinguishable.

Lemma 4.2. Suppose 𝑚 ≥ 2𝑛 log 𝑞, 𝑠 ′ ≥ log 𝑚, 𝑠 ≥ 𝑚3/2(ℓ ′ + 1)𝑠 ′ log(𝑛ℓ ′), and ℓ ′ = poly(𝑛). Then,
Hyb0

𝑠
≈ Hyb1.

Proof. Since 𝑚 ≥ 2𝑛 log 𝑞, 𝑠 ′ ≥ log 𝑚, and ℓ ′ = 𝑂 (𝑛 log 𝑞) = poly(𝜆), we can appeal to Lemmas 2.3
𝑚𝑠 ′. Next, if
and 2.5 together with a union bound to conclude that with probability 1 − negl(𝜆), ∥T′∥ ≤
𝑠 ≥ 𝑚3/2(ℓ ′ + 1)𝑠 ′ log(𝑛ℓ ′) > 𝑚(ℓ ′ + 1) ∥T′∥ log(𝑛ℓ ′), then the claim follows by Lemma 2.6.
□

√

Lemma 4.3. If 𝑚 ≥ 2𝑛 log 𝑞, 𝑞 is prime, and 𝑠 ≥ log(𝑚ℓ ′), then Hyb1

𝑠
≈ Hyb2.

Proof. Follows immediately by Lemma 2.5.

□

27

Lemma 4.4. If 𝑘 ≥ 3𝑛𝑚 log 𝑞 and 𝑠 ≥ 𝑘 log(𝑛𝑚), then Hyb2
Proof. Since 𝑘 ≥ 3𝑛𝑚 log 𝑞, the distribution of Z′ in Hyb2 is negl(𝜆)-close to uniform (over Z𝑛𝑚×𝑘
) by
Lemma 2.6, which is the distribution of Z′ in Hyb3. Moreover, since 𝑠 ≥ 𝑘 log(𝑛𝑚), by Lemma 2.6, the
distribution of d𝑗 in Eq. (4.6) is statistically close to sampling d𝑗 ← (Z′) −1
□
𝑠

(vec(−U𝑗 )).

𝑞

𝑠
≈ Hyb3.

Lemma 4.5. Hyb3 and Hyb4 are identically distributed.

Proof. In both experiments, the distribution of Z is uniform over Z𝑛×𝑚𝑘
Similarly, in both experiments, the distribution of R is 𝐷𝑚×ℓ
Z,𝑠
the two experiments, just in a different order.

and Z′ = [vec(Z1) | · · · | vec(Z𝑘 )].
. All other quantities are sampled identically in
□

𝑞

Lemma 4.6. If 𝑘 ≥ 2𝑛𝑚 log 𝑞, 𝑞 is prime, and 𝑠 ≥ log 𝑘, then Hyb4

𝑠
≈ Hyb5.

Proof. The only difference between Hyb4 and Hyb5 is the distribution of U𝑗 and d𝑗 for each 𝑗 ∈ [ℓ ′].
This follows by Lemma 2.4. Namely, for every 𝑗 ∈ [ℓ ′], the following distributions are statistically
indistinguishable:

• Sample Z′ r← Z𝑛𝑚×𝑘
• Sample Z′ r← Z𝑛𝑚×𝑘

𝑞

𝑞

, w𝑗

r← Z𝑛𝑚

𝑞 , and d𝑗 ← (Z′) −1
𝑠

(w𝑗 ), and output (Z′, d𝑗, w𝑗 ).

, d𝑗 ← 𝐷𝑘

Z,𝑠, and w𝑗 = Z′d𝑗 . Output (Z′, d𝑗, w𝑗 ).

Setting U𝑗 ∈ Z𝑛×𝑚
the second corresponds to Hyb5. Since ℓ ′ = poly(𝑛), the claim follows by a hybrid argument.

to be the matrix where vec(−U𝑗 ) = w𝑗 , the first distribution corresponds to Hyb4 while
□

𝑞

Lemma 4.7. If 𝑚 ≥ 2𝑛 log 𝑞, 𝑞 is prime, and 𝑠 ≥ log(𝑚ℓ), then Hyb5
Proof. In Hyb5, the challenger sets U𝑗 such that vec(−U𝑗 ) = Z′d𝑗 and then samples x𝑖,𝑗 ← A−1
(v𝑖,𝑗 − U𝑗 r𝑖)
𝑠
for each 𝑖 ∈ [ℓ] and 𝑗 ∈ [ℓ ′]. Since 𝑚 ≥ 2𝑛 log 𝑞, and A is sampled uniformly from Z𝑛×𝑚
, the columns
of A generate Z𝑛
𝑞 by Corollary 2.2 with overwhelming probability. Thus, Ax𝑖,𝑗 = v𝑖,𝑗 − U𝑗 r𝑖. Next,
Z′ = [vec(Z1) | · · · | vec(Z𝑘 )], so

𝑞

𝑠
≈ Hyb6.

Z(d𝑗 ⊗ I𝑚) = [Z1 | · · · | Z𝑘 ] (d𝑗 ⊗ I𝑚) = −U𝑗 .

(4.9)

By Eq. (2.1), for all 𝑖 ∈ [ℓ] and 𝑗 ∈ [ℓ ′], we can write

Z(I𝑘 ⊗ r𝑖)d𝑗 = Z(I𝑘 ⊗ r𝑖)(d𝑗 ⊗ 1) = Z(d𝑗 ⊗ I𝑚)r𝑖 = −U𝑗 r𝑖 .

In particular, this means that for all 𝑖 ∈ [ℓ] and 𝑗 ∈ [ℓ ′],

Ax𝑖,𝑗 − Z(I𝑘 ⊗ r𝑖)d𝑗 = v𝑖,𝑗 − U𝑗 r𝑖 + U𝑗 r𝑖 = v𝑖,𝑗 .

(4.10)

We now claim that T is a gadget trapdoor for Vℓ,𝑘 . From Eqs. (4.4), (4.7) and (4.10),

Vℓ,𝑘 T =

. . .

A








−Z(I𝑘 ⊗ r1)
...
A −Z(I𝑘 ⊗ rℓ )









·

· · ·
. . .
· · ·
· · ·

x1,ℓ ′
...
xℓ,ℓ ′
dℓ ′

x1,1




...






xℓ,1




d1




Z,𝑠 and x𝑖,𝑗 ← A−1
𝑠

=

v1,1


...



vℓ,1



· · ·
. . .
· · ·

v1,ℓ ′
...
vℓ,ℓ ′









= G𝑛ℓ .

Since the challenger in Hyb5 samples d𝑗 ← 𝐷𝑘
𝑗 ∈ [ℓ ′], by Lemma 2.5, the distribution of T is statistically close to T ← (Vℓ,𝑘 ) −1
𝑠
distribution in Hyb6.

(v𝑖,𝑗 + Z(I𝑘 ⊗ r𝑖)d𝑗 ) for all 𝑖 ∈ [ℓ] and
(G𝑛ℓ ). This is the
□

28

Theorem 4.1 now follows by combining Lemmas 4.3 to 4.7. Specifically, the reduction algorithm R shows
how to efficiently simulate the components of the ℓ-structured LWE assumption using the components
□
from the ℓ ′-succinct LWE assumption.

SIS variants. Our proof for Theorem 4.1 shows how to use a trapdoor for the ℓ ′-succinct LWE assumption
to construct a trapdoor for the ℓ-structured LWE assumption. The same transformation would apply to
show a similar reduction between the ℓ ′-succinct SIS assumption and the ℓ-structured SIS assumption. We
can also construct an analogous reduction algorithm that transforms an instance of the ℓ ′-structured LWE
assumption into an instance of the ℓ-succinct LWE assumption. Thus, up to a 𝑂 (𝑛 log 𝑞) increase in the
dimension (and polynomial blow-up in the noise parameters), these assumptions are essentially equivalent.

Acknowledgments

We thank Hoeteck Wee for many insightful discussions on distributed broadcast encryption and the ℓ-
succinct LWE assumption. We thank Brent Waters and the anonymous TCC reviewers for providing many
helpful comments on the presentation. David J. Wu is supported by NSF CNS-2140975, CNS-2318701, a
Microsoft Research Faculty Fellowship, and a Google Research Scholar award.

References

[ABB10]

Shweta Agrawal, Dan Boneh, and Xavier Boyen. Efficient lattice (H)IBE in the standard model.
In EUROCRYPT, 2010.

[ACL+22] Martin R. Albrecht, Valerio Cini, Russell W. F. Lai, Giulio Malavolta, and Sri Aravinda Krishnan
Thyagarajan. Lattice-based SNARKs: Publicly verifiable, preprocessing, and recursively
composable - (extended abstract). In CRYPTO, 2022.

[AFLN24] Martin R. Albrecht, Giacomo Fenzi, Oleksandra Lapiha, and Ngoc Khanh Nguyen. SLAP:
succinct lattice-based polynomial commitments from standard assumptions. In EUROCRYPT,
2024.

[AGHS13]

Shweta Agrawal, Craig Gentry, Shai Halevi, and Amit Sahai. Discrete gaussian leftover hash
lemma over infinite domains. In ASIACRYPT, 2013.

[Ajt96]

Miklós Ajtai. Generating hard instances of lattice problems (extended abstract). In STOC,
1996.

[Alb24]

Martin R. Albrecht. SIS with hints zoo, 2024.

[AR16]

[AT24]

Divesh Aggarwal and Oded Regev. A note on discrete gaussian combinations of lattice vectors.
Chic. J. Theor. Comput. Sci., 2016, 2016.

Nuttapong Attrapadung and Junichi Tomida. A modular approach to registered abe for
unbounded predicates. In CRYPTO, 2024.

[BCFL23]

David Balbás, Dario Catalano, Dario Fiore, and Russell W. F. Lai. Chainable functional
commitments for unbounded-depth circuits. In TCC, 2023.

29

[BGG+14]

[BGI+01]

[BGW05]

[BLM+24]

Dan Boneh, Craig Gentry, Sergey Gorbunov, Shai Halevi, Valeria Nikolaenko, Gil Segev, Vinod
Vaikuntanathan, and Dhinakaran Vinayagamurthy. Fully key-homomorphic encryption,
arithmetic circuit ABE and compact garbled circuits. In EUROCRYPT, 2014.

Boaz Barak, Oded Goldreich, Russell Impagliazzo, Steven Rudich, Amit Sahai, Salil P. Vadhan,
and Ke Yang. On the (im)possibility of obfuscating programs. In CRYPTO, 2001.

Dan Boneh, Craig Gentry, and Brent Waters. Collusion resistant broadcast encryption with
short ciphertexts and private keys. In CRYPTO, 2005.

Pedro Branco, Russell W. F. Lai, Monosij Maitra, Giulio Malavolta, Ahmadreza Rahimi, and Ivy
K. Y. Woo. Traitor tracing without trusted authority from registered functional encryption.
IACR Cryptol. ePrint Arch., 2024.

[BLMR13] Dan Boneh, Kevin Lewi, Hart William Montgomery, and Ananth Raghunathan. Key homo-

morphic prfs and their applications. In CRYPTO, 2013.

[BV22]

[BZ14]

[CES21]

Zvika Brakerski and Vinod Vaikuntanathan. Lattice-inspired broadcast encryption and
succinct ciphertext-policy ABE. In ITCS, 2022.

Dan Boneh and Mark Zhandry. Multiparty key exchange, efficient traitor tracing, and more
from indistinguishability obfuscation. In CRYPTO, 2014.

Kelong Cong, Karim Eldefrawy, and Nigel P. Smart. Optimizing registration based encryption.
In Cryptography and Coding, 2021.

[CHKP10] David Cash, Dennis Hofheinz, Eike Kiltz, and Chris Peikert. Bonsai trees, or how to delegate

a lattice basis. In EUROCRYPT, 2010.

[CLM23]

[DKL+23]

[DKW21]

[DPY23]

[FFM+23]

[FKdP23]

[FMN23]

Valerio Cini, Russell W. F. Lai, and Giulio Malavolta. Lattice-based succinct arguments from
vanishing polynomials - (extended abstract). In CRYPTO, 2023.

Nico Döttling, Dimitris Kolonelos, Russell W. F. Lai, Chuanwei Lin, Giulio Malavolta, and
Ahmadreza Rahimi. Efficient laconic cryptography from learning with errors. In EUROCRYPT,
2023.

Pratish Datta, Ilan Komargodski, and Brent Waters. Decentralized multi-authority ABE for
dnfs from LWE. In EUROCRYPT, 2021.

Pratish Datta, Tapas Pal, and Shota Yamada. Registered FE beyond predicates:(attribute-based)
linear functions and more. Cryptology ePrint Archive, 2023.

Danilo Francati, Daniele Friolo, Monosij Maitra, Giulio Malavolta, Ahmadreza Rahimi, and
Daniele Venturi. Registered (inner-product) functional encryption. In ASIACRYPT, 2023.

Dario Fiore, Dimitris Kolonelos, and Paola de Perthuis. Cuckoo commitments: Registration-
based encryption and key-value map commitments for large spaces. In ASIACRYPT, 2023.

Giacomo Fenzi, Hossein Moghaddas, and Ngoc Khanh Nguyen. Lattice-based polynomial
commitments: Towards asymptotic and concrete efficiency. IACR Cryptol. ePrint Arch., 2023.

30

[FN93]

Amos Fiat and Moni Naor. Broadcast encryption. In CRYPTO, 1993.

[FWW23]

Cody Freitag, Brent Waters, and David J. Wu. How to use (plain) witness encryption: Regis-
tered ABE, flexible broadcast, and more. In CRYPTO, 2023.

[GGH+13]

Sanjam Garg, Craig Gentry, Shai Halevi, Mariana Raykova, Amit Sahai, and Brent Waters.
Candidate indistinguishability obfuscation and functional encryption for all circuits. In FOCS,
2013.

[GHM+19]

Sanjam Garg, Mohammad Hajiabadi, Mohammad Mahmoody, Ahmadreza Rahimi, and Sruthi
Sekar. Registration-based encryption from standard assumptions. In PKC, 2019.

[GHMR18]

Sanjam Garg, Mohammad Hajiabadi, Mohammad Mahmoody, and Ahmadreza Rahimi.
Registration-based encryption: Removing private-key generator from IBE. In TCC, 2018.

[GKMR23] Noemi Glaeser, Dimitris Kolonelos, Giulio Malavolta, and Ahmadreza Rahimi. Efficient

registration-based encryption. In ACM CCS, 2023.

[GKPW24]

Sanjam Garg, Dimitris Kolonelos, Guru-Vamsi Policharla, and Mingyuan Wang. Threshold
encryption with silent setup. In CRYPTO, 2024.

[GKW18]

Romain Gay, Lucas Kowalczyk, and Hoeteck Wee. Tight adaptively secure broadcast encryp-
tion with short ciphertexts and keys. In SCN, 2018.

[GLWW23] Rachit Garg, George Lu, Brent Waters, and David J. Wu. Realizing flexible broadcast encryption:

How to broadcast to a public-key directory. In ACM CCS, 2023.

[GLWW24] Rachit Garg, George Lu, Brent Waters, and David J. Wu. Reducing the CRS size in registered

ABE systems. In CRYPTO, 2024.

[GPV08]

[GV20]

Craig Gentry, Chris Peikert, and Vinod Vaikuntanathan. Trapdoors for hard lattices and new
cryptographic constructions. In STOC, 2008.

Rishab Goyal and Satyanarayana Vusirikala. Verifiable registration-based encryption. In
CRYPTO, 2020.

[GVW13]

Sergey Gorbunov, Vinod Vaikuntanathan, and Hoeteck Wee. Attribute-based encryption for
circuits. In STOC, 2013.

[GW09]

[HLL23]

Craig Gentry and Brent Waters. Adaptive security in broadcast encryption systems (with
short ciphertexts). In EUROCRYPT, 2009.

Yao-Ching Hsieh, Huijia Lin, and Ji Luo. Attribute-based encryption for circuits of unbounded
depth from lattices. In FOCS, 2023.

[HLWW23] Susan Hohenberger, George Lu, Brent Waters, and David J. Wu. Registered attribute-based

encryption. In EUROCRYPT, 2023.

[KMW23]

Dimitris Kolonelos, Giulio Malavolta, and Hoeteck Wee. Distributed broadcast encryption
from bilinear groups. In ASIACRYPT, 2023.

31

[MP12]

[PPS12]

[Reg05]

Daniele Micciancio and Chris Peikert. Trapdoors for lattices: Simpler, tighter, faster, smaller.
In EUROCRYPT, 2012.

Duong Hieu Phan, David Pointcheval, and Mario Strefler. Decentralized dynamic broadcast
encryption. In SCN, 2012.

Oded Regev. On lattices, learning with errors, random linear codes, and cryptography. In
STOC, 2005.

[Tsa22]

Rotem Tsabary. Candidate witness encryption from lattice techniques. In CRYPTO, 2022.

[VWW22] Vinod Vaikuntanathan, Hoeteck Wee, and Daniel Wichs. Witness encryption and null-io

from evasive LWE. In ASIACRYPT, 2022.

[Wee22]

[Wee24]

Hoeteck Wee. Optimal broadcast encryption and CP-ABE from evasive lattice assumptions.
In EUROCRYPT, 2022.

Hoeteck Wee. Circuit ABE with poly(depth, 𝜆)-sized ciphertexts and keys from lattices. In
CRYPTO, 2024.

[WQZDF10] Qianhong Wu, Bo Qin, Lei Zhang, and Josep Domingo-Ferrer. Ad hoc broadcast encryption.

In ACM CCS, 2010.

[WW23a]

[WW23b]

Hoeteck Wee and David J. Wu. Lattice-based functional commitments: Fast verification and
cryptanalysis. In ASIACRYPT, 2023.

Hoeteck Wee and David J. Wu. Succinct vector, polynomial, and functional commitments
from lattices. In EUROCRYPT, 2023.

[WWW22] Brent Waters, Hoeteck Wee, and David J. Wu. Multi-authority ABE from lattices without

random oracles. In TCC, 2022.

[ZZGQ23]

Ziqi Zhu, Kai Zhang, Junqing Gong, and Haifeng Qian. Registered ABE via predicate encodings.
In ASIACRYPT, 2023.

32
