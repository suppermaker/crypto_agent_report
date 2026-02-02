# additional limitations on the functionality of the systems. In all previous

Unbounded HIBE and Attribute-Based
Encryption

Allison Lewko(cid:2) and Brent Waters(cid:2)(cid:2)

University of Texas Austin
{alewko,bwaters}@cs.utexas.edu

Abstract. In this work, we present HIBE and ABE schemes which are
“unbounded” in the sense that the public parameters do not impose
additional limitations on the functionality of the systems. In all previous
constructions of HIBE in the standard model, a maximum hierarchy
depth had to be ﬁxed at setup. In all previous constructions of ABE in
the standard model, either a small universe size or a bound on the size
of attribute sets had to be ﬁxed at setup. Our constructions avoid these
limitations. We use a nested dual system encryption argument to prove
full security for our HIBE scheme and selective security for our ABE
scheme, both in the standard model and relying on static assumptions.
Our ABE scheme supports LSSS matrices as access structures and also
provides delegation capabilities to users.

1 Introduction

Hierarchical Identity-Based Encryption (HIBE) systems [29,26] and Attribute-
Based Encryption (ABE) systems [40] oﬀer users more levels of ﬂexibility in
sharing and managing sensitive data than are provided by Identity-Based and
Public Key Encryption systems. In a hierarchical identity-based encryption
scheme, user identities are arranged in an organizational hierarchy. Anyone can
encrypt a message to any identity in the system using the public parameters. An
identity at level k in the hierarchy can use its secret key to delegate secret keys
to its subordinates, but cannot decrypt any messages which are intended for re-
cipients other than itself and its subordinates. In a Key-Policy Attribute-Based
Encryption (KP-ABE) system [28], users have secret keys which are associated
with access policies over a universe of attributes and ciphertexts are associated
with sets of attributes. A user can decrypt a message encrypted to a set of
attributes S only if S satisﬁes the access policy of the user’s key.

Both HIBE and ABE systems are designed to accommodate certain changes
in the needs of users over time, but current constructions have some inher-
ent limitations. For instance, new users can enter an HIBE system and collect

(cid:2) Supported by National Defense Science and Engineering Graduate Fellowship.
(cid:2)(cid:2) Supported by NSF CNS-0915361, and CNS-0952692, the MURI program under
AFOSR Grant No: FA9550-08-1-0352. Department of Homeland Security Grant
2006-CS-001-000001-02 (subaward 641), a Google Faculty Research award, and the
Alfred P. Sloan Foundation.

K.G. Paterson (Ed.): Eurocrypt 2011, LNCS 6632, pp. 547–567, 2011.
c(cid:2) International Association for Cryptologic Research 2011

548

A. Lewko and B. Waters

secret keys without requiring any change to the public parameters or the keys
of users already present. However, for all previous constructions in the standard
model, the identities of new users must ﬁt within the hierarchy depth speci-
ﬁed by the public parameters. More precisely, the size of the public parameters
grows linearly with the maximum depth of the hierarchy, and it is impossible
to add new levels to the hierarchy once the public parameters are ﬁxed. In the
ABE setting, the particular access policies and attribute sets employed by users
may change over time, but current constructions in the standard model do not
allow complete versatility in the choice of attributes and policies once the pub-
lic parameters have been set. In “small universe” constructions (e.g. [28,31]), a
polynomially sized universe of attributes must be ﬁxed at setup, and the size
of the public parameters grows linearly with the size of the chosen attribute
universe. In “large universe” constructions (e.g. [28]), the attribute universe is
exponentially large, but the size of a set S used for encryption is bounded by
a parameter n which is ﬁxed at setup. The size of the public parameters grows
linearly with n.

This places an undesirable burden on someone wishing to deploy an HIBE or
ABE system to be used in practice. If the setup parameters are chosen to be
too small, the system will not achieve the desired longevity and will need to be
completely re-initialized when users exhaust its overly restrictive structure. If
the setup parameters are chosen to be too large, then the public parameters of
the system will be needlessly large and this will cause unnecessary ineﬃciency.
Removing these restrictions from previous approaches appears to be quite
challenging. For example, many standard model HIBE constructions employ
structures similar to the Boneh-Boyen HIBE in [9] (e.g. [11,10,45,34] fall roughly
into this framework). At a high level, these systems all rely on hash functions
H which map identity vectors to group elements in a particular way. More
speciﬁcally, we suppose that a user at level j in the hierarchy is associated
with an identity vector (I1, . . . , Ij). The hash function H uses d ﬁxed group
elements u1, . . . , ud in a bilinear group G of order p (for example). Upon re-
ceiving an identity vector (I1, . . . , Ij) as input, H somehow chooses k vectors
d ) ∈ Zd
v1 = (v1
p, where k is a function of j and the
maximum depth of the hierarchy. In particular, k will be strictly less than d. It
then outputs group elements of the form
(cid:2)

d), . . . , vk = (vk

1 , . . . , vk

1, . . . , v1

(cid:3)

(cid:3)

(cid:2)

v1
1
1

u

· u

v1
2
2

· · · u

v1
d
d

, . . . ,

u

vk
1
1

· u

vk
2
2

· · · u

vk
d
d

.

In forming the secret keys or ciphertexts, these group elements are typically each
raised to the same random exponent in Zp.

If we try to apply this approach without bounding the maximum depth of the
hierarchy, then for some identity vectors, we will need to produce ≥ d samples
of the form above, and each will be raised to the same exponent s ∈ Zp. This
causes insecurity - since our vectors v1, . . . , vk reside in a d-dimensional space,
most collections of d of them will be linearly independent, and will span Zd
p. This
will allow an attacker to create a new sample

Unbounded HIBE and Attribute-Based Encryption

549

(cid:2)

u

v∗
1
1

· u

v∗
2
2

· · · u

v∗
d
d

(cid:3)s

1 , . . . , v∗

for any vector (v∗
d) that it wants, by taking its received samples, raising
them to appropriate powers, and multiplying the results. For this reason, achiev-
ing unbounded HIBE systems by relying on these sorts of hash functions seems
unlikely.

Our Contribution. Using new techniques, we obtain “unbounded” HIBE and
ABE schemes. Our HIBE scheme can accommodate arbitrary hierarchy depths
from public parameters which consist of only a constant number of group ele-
ments. This eliminates the need to decide maximum hierarchy depth at setup
and reduces the size of the public parameters. We prove our scheme fully secure
in the standard model, relying on static, generically secure assumptions in com-
posite order bilinear groups. Our ABE scheme has a large attribute universe and
imposes no bound on the size of attribute sets used for encryption. It also has
public parameters which are a constant number of group elements. It supports
LSSS matrices as access structures, and additionally provides delegation capa-
bilities to users. Our ABE scheme is proven selectively secure1 from the same
static, generically secure assumptions in composite order bilinear groups.

Our Techniques. We overcome the limitations of previous constructions by em-
ploying a secret-sharing technique and introducing fresh “local” randomness at
each level of the keys and ciphertexts. Thus, instead of needing to create too
many samples from a bounded dimensional vector space with the same random-
ness, we will be creating many samples which each have new randomness. This
avoids the insecurity of the previous approach described above.

To create a secret key for a user in our HIBE and ABE systems, we ﬁrst split
the master secret into shares that will be associated with the components of the
user’s identity vector or the rows of its access matrix. Each share is then blinded
by randomness which is freshly chosen for each share and links the share to its
corresponding identity or attribute.

The main obstacle to proving the security of our schemes is the low amount of
entropy provided by the short public parameters. This poses a challenge for both
partitioning proof techniques and the more recently introduced technique of dual
system encryption [45]. To successfully execute a partitioning proof, we would
need to program the public parameters to allow cancelations when the simulator
attempts to make a certain key or keys. However, the small number of degrees of
freedom available in the public parameters make it diﬃcult to program in keys
of arbitrary depth. To use a dual system encryption proof, we must execute an
information-theoretic argument in a low entropy context - this is a challenge, but
a surmountable one. We ultimately accomplish this by introducing a nested dual
system encryption approach which allows us to make our information-theoretic

1 This is a weaker model of security where the attacker must specify what it will be

challenged on before seeing the public parameters.

550

A. Lewko and B. Waters

argument in a very localized context, where the limited entropy of the public
parameters is suﬃcient.

In a dual system encryption scheme, ciphertexts and keys can take two forms:
normal and semi-functional. Normal keys can decrypt both normal and semi-
functional ciphertexts, while semi-functional keys can only decrypt normal ci-
phertexts. Security is proven through a hybrid argument over a sequence of
games, where ﬁrst the challenge ciphertext is changed to semi-functional, and
then the keys are changed to semi-functional one by one. At the end of this
process, the simulator does not need to produce keys and ciphertexts which
decrypt properly, and now security can be proven directly. However, we must
avoid a potential paradox: at the point in the game sequence where a key is
being changed to semi-functional, the simulator should not be able to test the
nature of the key for itself by testing decryption on a semi-functional ciphertext.
This can be enforced with nominal semi-functionality, meaning that if the sim-
ulator tries to make a semi-functional ciphertext which can be decrypted by the
key of unknown type, then the key, ciphertext pair will actually be correlated
so that decryption will succeed regardless of semi-functionality. In other words,
even if semi-functional terms are present, they will cancel out upon decryption
with the semi-functional ciphertext and hence be undetectable to the simulator.
This nominal semi-functionality should be hidden from an attacker who cannot
request keys capable of decrypting the ciphertext it receives.

The limited entropy of the public parameters in our systems does not enable
us to hide nominal semi-functionality from the attacker if we try to change
a key from normal to semi-functional in a single step. To overcome this, we
introduce the concept of ephemeral semi-functionality for keys and ciphertexts.
Ephemeral semi-functionality for keys is a temporary state which serves as an
intermediate step between normalcy and semi-functionality. Ephemeral semi-
functionality for ciphertexts is a temporary state of enhanced semi-functionality
- ephemeral semi-functional keys can still decrypt semi-functional ciphertexts,
but ephemeral semi-functional ciphertexts can only be decrypted by normal
keys. Our proof employs a nested hybrid structure, where ﬁrst the ciphertext is
changed to semi-functional, then one key at a time is ﬁrst changed to ephemeral
semi-functional, then the ciphertext is changed to ephemeral semi-functional,
and then the single key and ciphertext are both changed to semi-functional.

We note that a key ﬁrst becomes incapable of decrypting ciphertexts when
both are ephemeral semi-functional, and there is only one ephemeral semi-
functional key at a time. This allows us to employ a information-theoretic argu-
ment to hide nominality in a more local context, where we need only be concerned
with a single key. Even with this nested approach, accomplishing the game tran-
sitions with low entropy is still an intricate process - we employ additional inner
hybrid steps to gradually change the distributions of keys and ciphertexts. In
the KP-ABE setting, we also change to the selective security model.

Related Work. Identity-Based Encryption was conceived by Shamir in [41] and
ﬁrst constructed by Boneh and Franklin [12] and Cocks [23]. These were proven
secure in the random oracle model. Canetti, Halevi, and Katz [16] and Boneh

Unbounded HIBE and Attribute-Based Encryption

551

and Boyen [9] then provided systems which were proven selectively secure in the
standard model. Fully secure solutions in the standard model were later provided
by Boneh and Boyen [10] and Waters [44]. The Waters system was eﬃcient and
proven from the well-established decisional Bilinear Diﬃe-Hellman assumption,
but had public parameters consisting of O(λ) group elements, where λ is the
security parameter. The system provided by Gentry [24] had short public pa-
rameters and was proven secure in the standard model, but relied on a “q-type”
assumption (meaning that the number of terms in the assumption depends on the
number of queries q made by an attacker). Using dual system encryption, Waters
[45] provided an eﬃcient IBE system with short public parameters proven fully
secure under the decisional linear and decisional bilinear Diﬃe-Hellman assump-
tions. In the random oracle model, additional schemes were provided by Boneh,
Gentry, and Hamburg [13] under the quadratic residuosity assumption and by
Gentry, Peikert, and Vaikuntanathan [25] under lattice-based assumptions.

Hierarchical Identity-Based Encryption was ﬁrst introduced by Horwitz and
Lynn [29] and constructed by Gentry and Silverberg [26] in the random oracle
model. Selectively-secure constructions in the standard model were then pro-
vided by Boneh and Boyen [9] and Boneh, Boyen, and Goh [11]. The scheme of
Boneh, Boyen, and Goh achieved short ciphertexts (ciphertext size independent
of the hierarchy depth). Gentry and Halevi gave a fully secure construction for
polynomial depth, relying on a complex assumption. Waters [45] provided a fully
secure scheme from the decisional linear and decisional bilinear Diﬃe-Hellman
assumptions. Lewko and Waters [34] provided a construction with short cipher-
text, also achieving full security from static assumptions. Lattice-based HIBE
systems were constructed by Cash, Hofheinz, Kiltz, and Peikert [17] and Agrawal,
Boneh, and Boyen [1]. Agrawal, Boneh, and Boyen [2] constructed a lattice HIBE
scheme where the dimension of the delegated lattices does not grow with the lev-
els of the hierarchy. The lattice systems are proven either secure in the random
oracle model or selectively secure in the standard model. Chatterjee and Sarkar
[20] deﬁned a couple of new security models for HIBE, and also suggested an
HIBE system in a new, much weaker security model which can support arbitrary
depths (i.e. a maximum depth is not ﬁxed at setup). However, this system does
not achieve even selective security - the authors point out that there is a simple
attack against it in the standard selective security model.

Attribute-Based Encryption was introduced by Sahai and Waters [40]. Sub-
sequently, Goyal, Pandey, Sahai, and Waters [28] deﬁned two forms of ABE:
Key-Policy ABE (where keys are associated with access policies and ciphertexts
are associated with sets of attributes) and Ciphertext-Policy ABE (where ci-
phertexts are associated with access policies and keys are associated with sets
of attributes). Several constructions of selectively secure KP-ABE and CP-ABE
systems followed (e.g. [8,21,27,28,38,39,46]). Fully secure constructions were re-
cently provided by Lewko, Okamoto, Sahai, Takashima, and Waters [31] and
Okamoto and Takashima [37]. The works of Chase [18] and Chase and Chow
[19] considered the problem of ABE in a setting with multiple authorities. The
related concept of Predicate Encryption was introduced by Katz, Sahai and

552

A. Lewko and B. Waters

Waters [30] and further studied in [31,36,37,42]. Other works have considered
related problems without addressing collusion resistance [3,4,5,15,35,43].

The methodology of dual system encryption was introduced by Waters [45]
and later used in [34,31,37,22,32] to obtain adaptive security (and also leakage
resilience in [22,32]) for IBE, HIBE, and ABE systems. The abstractions we
provide for dual system encryption in the HIBE and ABE settings are similar
to the abstractions provided in [32], except that we do not consider leakage
resilience and also provide only selective security in the ABE case.

2 Dual System Encryption HIBE

We now deﬁne a Dual System Encryption HIBE scheme. (This is similar to the
abstraction given in [32], but things are simpler in our case because we do not
consider leakage resilience.) In addition to the ﬁve algorithms of a regular HIBE
scheme (Setup, Encrypt, KeyGen, Decrypt, and Delegate), a Dual System En-
cryption HIBE scheme also has algorithms KeyGenSF and EncryptSF, which
produce semi-functional keys and ciphertexts, respectively. Unlike the Setup,
Encrypt, KeyGen, Decrypt, and Delegate algorithms, the KeyGenSF and En-
cryptSF algorithms need not run in polynomial time (given only their input
parameters), since they are used only for the proof of security and are not used
in the normal operation of the system. Notice that decryption will work as be-
fore unless both the secret key and ciphertext are semi-functional, in which case
decryption will always fail.

Setup(λ) → PP, MSK. The setup algorithm takes the security parameter λ as
input and outputs the public parameters PP and the master secret key MSK.

Encrypt(M, I, PP) → CT. The encryption algorithm takes a message M , an
identity vector I, and the public parameters PP as input and outputs the ci-
phertext CT.
EncryptSF(M, I, PP) → (cid:4)CT. The semi-functional encryption algorithm takes
a message M , an identity vector I, and the public parameters PP as input. It
produces a semi-functional ciphertext (cid:4)CT.

KeyGen(MSK, I, PP) → SKI . The key generation algorithm takes the master
secret key MSK, an identity vector I, and the public parameters as input and
outputs a secret key SKI for that identity vector.
KeyGenSF(MSK, I, PP) → (cid:4)SKI. The semi-functional key generation algorithm
takes the master secret key MSK, an identity vector I, and the public parameters
as input. It produces a semi-functional secret key (cid:5)SK I for I.

Decrypt(CT, PP, SKI) → M . The decryption algorithm takes a ciphertext CT,
the public parameters PP, and a secret key SKI as input. If the identity vector
of the secret key I is a preﬁx of the identity vector used to encrypt the cipher-
text and the key and ciphertext are not both semi-functional, the decryption
algorithm outputs the message M .

Unbounded HIBE and Attribute-Based Encryption

553

Delegate(SKI , I(cid:4), PP) → SKI:I (cid:3). The delegation algorithm takes a secret key
SKI for identity vector I, an identity I(cid:4), and the public parameters PP as input.
It outputs a secret key SKI:I (cid:3) for the identity vector I : I(cid:4), which denotes the
concatenation of I and I(cid:4).

2.1 Security Properties for Dual System Encryption HIBE

We deﬁne four security properties for a dual system encryption HIBE. We will
show that a system which has these four properties is a secure HIBE. To de-
ﬁne these properties, we deﬁne the following variations of the security game for
HIBE, which we call Game HIBE. In this game, the attacker may make Cre-
ate, Delegate, and Reveal queries. In response to Create queries, the challenger
creates the speciﬁed key. In response to Delegate queries, the challenger applies
the delegation algorithm to produce the requested key from a speciﬁed superior
key. In response to Reveal queries, the challenger gives the requested key to the
attacker. For background on HIBE and its security deﬁnition and proofs of the
theorems in this section, see the full version of this paper [33].

We ﬁrst deﬁne Game HIBEW D to be the same as Game HIBE, except with-
out delegation. More precisely, instead of making Create, Delegate, and Reveal
queries, the attacker simply makes KeyGen queries - i.e. it provides the challenger
with an identity vector, the challenger creates a secret key for this identity vec-
tor by calling KeyGen, and then gives the secret key to the attacker. The only
restriction is that no queried identity vectors can be preﬁxes of the challenge
identity vector provided for the challenge ciphertext.

We next deﬁne Game HIBEC to be the same as Game HIBEW D, except that
the challenge ciphertext is generated by a call to EncryptSF instead of Encrypt
(i.e. a semi-functional ciphertext is given to the attacker). We also deﬁne Game
HIBESF to be the same as Game HIBEC , except that the challenger replaces all
KeyGen calls with calls to KeyGenSF. In other words, the challenge ciphertext
and all the secret keys given to the attacker will be semi-functional.

Delegation Invariance. We say a dual system encryption HIBE scheme ΠD =
(Setup, Encrypt, EncryptSF, KeyGen, KeyGenSF, Decrypt, Delegate) has del-
egation invariance if for any PPT algorithm A, there exists another PPT al-
gorithm A(cid:4) such that the advantage of A in Game HIBE is negligibly close to
the advantage of A(cid:4) in Game HIBEW D. (Here, A makes Create, Delegate, and
Reveal queries, while A(cid:4) makes KeyGen queries.) We denote this by:

(cid:6)
(cid:6)
(cid:6)AdvHIBE
A

(λ) − AdvHIBEW D

A(cid:3)

(cid:6)
(cid:6)
(cid:6) = negl(λ).
(λ)

Semi-functional Ciphertext Invariance. We say a dual system encryption HIBE
scheme ΠD = (Setup, Encrypt, EncryptSF, KeyGen, KeyGenSF, Decrypt, Del-
egate) has semi-functional ciphertext invariance if for any PPT algorithm A, the
advantage of A in Game HIBEW D is negligibly close to its advantage in Game
HIBEC. We denote this by:

(cid:6)
(cid:6)
(cid:6)AdvHIBEW D
A

(λ) − AdvHIBEC

A

(cid:6)
(cid:6)
(cid:6) = negl(λ).
(λ)

554

A. Lewko and B. Waters

Semi-functional Key Invariance. We say a dual system encryption HIBE scheme
ΠD = (Setup, Encrypt, EncryptSF, KeyGen, KeyGenSF, Decrypt, Delegate) has
semi-functional key invariance if for any PPT algorithm A, the advantage of A
in Game HIBEC is negligibly close to its advantage in Game HIBESF . We denote
this by:

(cid:6)
(cid:6)
(cid:6)AdvHIBEC
A

(λ) − AdvHIBESF

A

(cid:6)
(cid:6)
(cid:6) = negl(λ).
(λ)

Semi-functional Security. We say a dual system encryption HIBE scheme ΠD =
(Setup, Encrypt, EncryptSF, KeyGen, KeyGenSF, Decrypt, Delegate) has semi-
functional security if for any PPT algorithm A, the advantage of A in Game
HIBESF is negligible. We denote this by:

AdvHIBESF
A

(λ) = negl(λ).

Theorem 1. If a dual system encryption HIBE scheme ΠD = (Setup, Encrypt,
EncryptSF, KeyGen, KeyGenSF, Decrypt, Delegate) has delegation invariance,
semi-functional ciphertext invariance, semi-functional key invariance, and semi-
functional security, then Π = (Setup, Encrypt, KeyGen, Decrypt, Delegate) is
a secure HIBE scheme.

2.2 An Alternative Security Property

The semi-functional key invariance property can be diﬃcult to prove directly. For
this reason, we deﬁne an alternative property, one semi-functional key invari-
ance, which is more convenient to work with and which implies semi-functional
key invariance through a hybrid argument.

To deﬁne one semi-functional key invariance, we must deﬁne an additional
game, Game HIBEb (where b represents a bit that can take value 0 or 1). In this
game, when the attacker requests a key, it speciﬁes whether it wants a normal
or semi-functional key. If the attacker requests a normal key, the challenger
makes a call to KeyGen to generate the key and returns it to the attacker.
If the attacker requests a semi-functional key, the challenger makes a call to
KeyGenSF to generate the key and returns it to the attacker. At some point,
the attacker speciﬁes a challenge key. In response, the challenger provides a
normal key if b = 0 and a semi-functional key if b = 1. When the attacker
requests the challenge ciphertext, it is given a semi-functional ciphertext (under
the usual restriction that no key given to the attacker can be for an identity
vector which is a preﬁx of the identity vector of the ciphertext). Note that the
only diﬀerence between Game HIBE0 and Game HIBE1 is the nature of a single
key speciﬁed by the attacker.

One Semi-functional Key Invariance We say a dual system encryption HIBE
scheme ΠD = (Setup, Encrypt, EncryptSF, KeyGen, KeyGenSF, Decrypt, Del-
egate) has one semi-functional key invariance if for any PPT algorithm A, the
advantage of A in Game HIBE0 is negligibly close to its advantage in Game
HIBE1. We denote this by:

Unbounded HIBE and Attribute-Based Encryption

555

(cid:6)
(cid:6)
(cid:6)AdvHIBE0
A

(λ) − AdvHIBE1

A

(cid:6)
(cid:6)
(cid:6) = negl(λ).
(λ)

Theorem 2. If a dual system encryption HIBE scheme ΠD = (Setup, Encrypt,
EncryptSF, KeyGen, KeyGenSF, Decrypt, Delegate) has one semi-functional
key invariance, then it has semi-functional key invariance.

3 Complexity Assumptions

Our construction will use composite order bilinear groups, ﬁrst introduced in
[14]. Additional background about these groups can be found in the full version.
We let G denote a bilinear group order N = p1p2p3, which is a product of three
distinct primes, and we let e : G × G → GT denote the bilinear map.

In the assumptions below, we let Gp1 denote the subgroup of order p1 in G,
for example. We note that if gi ∈ Gpi and gj ∈ Gpj for i (cid:5)= j, then e(gi, gj) = 1.
R←− S to express that X is chosen uniformly randomly
We use the notation X
from the ﬁnite set S. We note that except for Assumption 2, all of these assump-
tions are special cases of the General Subgroup Decision Assumption deﬁned in
[7]. Informally, the General Subgroup Decision Assumption can be described as
follows: in a bilinear group of order N = p1p2 . . . pn, there is a subgroup of order
(cid:7)
i∈S pi for each subset S ⊆ {1, . . . , n}. We let S0, S1 denote two such subsets. It
should be hard to distinguish a random element from the subgroup correspond-
ing to S0 from a random element of the subgroup corresponding to S1, even
if one is given random elements from subgroups corresponding to other sets Si
which satisfy either that S0 ∩ Si = ∅ = S1 ∩ Si or S0 ∩ Si (cid:5)= ∅ (cid:5)= S1 ∩ Si. The
formal statements of our precise assumptions are below. Assumption 1 here is
a slightly weaker form of Assumption 1 in [34], and Assumptions 2 and 4 here
also appeared in [34]. In our proofs, we will also invoke Assumption 4 with the
roles of p2 and p3 reversed.

Assumption 1. Given a group generator G, we deﬁne the following distribution:

G = (N = p1p2p3, G, GT , e)

R←− G,

R←− Gp1 ,
g
D = (G, g),

R←− Gp1p2 , T2
We deﬁne the advantage of an algorithm A in breaking Assumption 1 to be:

R←− Gp1 .

T1

Adv1G,A(λ) :=

(cid:6)
(cid:6)
(cid:6).
(cid:6)P r[A(D, T1) = 1] − P r[A(D, T2) = 1]

We say that G satisﬁes Assumption 1 if Adv1G,A(λ) is a negligible function of λ
for any PPT algorithm A.

556

A. Lewko and B. Waters

Assumption 2. Given a group generator G, we deﬁne the following distribution:

G = (N = p1p2p3, G, GT , e)

R←− G,

R←− Gp1 , g2, X2, Y2

g

R←− Gp3 , α, s

R←− ZN

R←− Gp2 , g3
D = (G, g, g2, g3, gαX2, gsY2),
R←− GT .
T1 = e(g, g)αs, T2

We deﬁne the advantage of an algorithm A in breaking Assumption 2 to be:

Adv2G,A(λ) :=

(cid:6)
(cid:6)
(cid:6).
(cid:6)P r[A(D, T1) = 1] − P r[A(D, T2) = 1]

We say that G satisﬁes Assumption 2 if Adv2G,A(λ) is a negligible function of λ
for any PPT algorithm A.

Assumption 3. Given a group generator G, we deﬁne the following distribution:

G = (N = p1p2p3, G, GT , e)

R←− G,

g, X1

R←− Gp3

R←− Gp1 , g2

R←− Gp2 , X3
D = (G, g, g2, X1X3),
R←− Gp1 , T2

R←− Gp1p3 .

T1

We deﬁne the advantage of an algorithm A in breaking Assumption 3 to be:

Adv3G,A(λ) :=

(cid:6)
(cid:6)
(cid:6).
(cid:6)P r[A(D, T1) = 1] − P r[A(D, T2) = 1]

We say that G satisﬁes Assumption 3 if Adv3G,A(λ) is a negligible function of λ
for any PPT algorithm A.

Assumption 4. Given a group generator G, we deﬁne the following distribution:

G = (N = p1p2p3, G, GT , e)

R←− G,

g, X1

R←− Gp1 , X2, Y2

R←− Gp2 , g3, Y3
D = (G, g, g3, X1X2, Y2Y3),
R←− G.

R←− Gp3

R←− Gp1p3 , T2
We deﬁne the advantage of an algorithm A in breaking Assumption 4 to be:

T1

Adv4G,A(λ) :=

(cid:6)
(cid:6)
(cid:6).
(cid:6)P r[A(D, T1) = 1] − P r[A(D, T2) = 1]

We say that G satisﬁes Assumption 4 if Adv4G,A(λ) is a negligible function of λ
for any PPT algorithm A.

Unbounded HIBE and Attribute-Based Encryption

557

4 Our HIBE Construction

We now present our dual system encryption HIBE scheme. Our system is con-
structed in a composite order bilinear group whose order N is the product of
three distinct primes. We assume that our identity vectors have components
which are elements of ZN . In the semi-functional algorithms below, we let g2
denote a generator of Gp2 and g3 denote a generator of Gp3 .

We will assume that identity vectors are encoded such that if identity vector
I is not a preﬁx of identity vector I ∗, then the last component of I is not
equal to any component of I ∗. In other words, when I = (I1, . . . , Ij) is not
a preﬁx of I ∗ = (I∗
k for all k ∈ {1, . . . , (cid:5)}.
A simple scheme to achieve this encoding is to replace an arbitrary vector of
component identities, (I1, . . . , Ij) by concatenating in each entry with all the
previous entries: (I1, I1||I2, . . . , I1||I2|| · · · ||Ij). This creates entries which grow
in length, but we can avoid this by applying a collision-resistant hash function
to each of them.

(cid:4) ), we assume that Ij (cid:5)= I∗

1 , . . . , I∗

The main idea of our construction is to employ a secret-sharing approach
across the levels of our secret keys. A user’s secret key involves a sharing of
the master secret key α as a sum of exponents, where each piece of the sum is
additionally blinded by a random term which is unique to that piece. In other
words, each share of α is blinded by randomness which is “local” to that share.
To successfully decrypt, a user must eﬀectively unblind each share, which can
only be accomplished by a user with a jth level identity vector which matches
the ciphertext identity vector in all of the components one through j. If a user’s
identity vector fails to match in component k ≤ j, then the user will fail to
recover the kth share needed, thus preventing successful decryption. In essence,
each level of the key and ciphertext closely resembles an instance of the Boneh-
Boyen IBE scheme [9] with an added layer of local randomness between the
shares of the master secret key and the terms involving the identities. These
instances share the same public parameters, which we are able to accommodate
by using fresh local randomness in the levels of the key and ciphertext.

4.1 Construction

Setup(λ) → PP, MSK The setup algorithm takes in the security parameter λ
and chooses a bilinear group G of order N = p1p2p3, where p1, p2, p3 are distinct
primes. We let Gpi denote the subgroup of order pi in G. The algorithm then
chooses g, u, h, v, w uniformly randomly from Gp1 , and α uniformly randomly
from ZN . It sets the public parameters as:

P P := {N, G, g, u, h, v, w, e(g, g)α}.

The master secret key is α.

Encrypt(M, (I1, . . . , Ij), PP), → CT The encryption algorithm chooses s,
t1, . . . , tj uniformly randomly from ZN . It creates the ciphertext as:

C := M e(g, g)αs, C0 := gs,

558

A. Lewko and B. Waters

Ci,1 := wsvti , Ci,2 := gti, Ci,3 := (uIih)ti ∀i ∈ {1, . . . , j}.

EncryptSF(M, (I1, . . . , Ij), PP) → (cid:4)CT. The semi-functional encryption algo-
rithm ﬁrst calls the Encrypt algorithm to obtain a normal ciphertext, CT =
{C(cid:4), C(cid:4)
i,2, C(cid:4)
∀i}. It then chooses random values γ, δ ∈ ZN . It forms
i,3
the semi-functional ciphertext (cid:4)CT as:

i,1, C(cid:4)

0, C(cid:4)

Ci,1 := C(cid:4)
i,1

· gδ

2, Ci,2 := C(cid:4)

C := C(cid:4), C0 := C(cid:4)
0

γ
· g
2 ,
i,2, Ci,3 := C(cid:4)
i,3

∀i ∈ {1, . . . , j}.

Notice that the additional term gδ

2 on Ci,1 is the same for each value of i.

KeyGen((I1, . . . , Ij), MSK, PP) → SKI . The key generation algorithm chooses
uniformly random values r1, . . . , rj, y1, . . . , yj from ZN . It also chooses random
values λ1, . . . , λj ∈ ZN subject to the constraint that α = λ1 + λ2 + · · · + λj .
The secret key is created as:
Ki,0 := gλi wyi, Ki,1 := gyi, Ki,2 := vyi(uIih)ri, Ki,3 := gri ∀i ∈ {1, . . . , j}.

KeyGenSF((I1, . . . , Ij), MSK, PP) → (cid:4)SKI . The ﬁrst time this algorithm is
called, it chooses random values σ, ψ ∈ ZN . These values will be stored and
used on each invocation of the algorithm.

To create a semi-functional key, the semi-functional key generation algorithm

ﬁrst calls the KeyGen algorithm to obtain a normal key,
SKI = {K (cid:4)
creates the semi-functional key as:

i,2, K (cid:4)
i,3

i,1, K (cid:4)

i,0, K (cid:4)

∀i}. It then chooses a random value ˜yj ∈ ZN and

Ki,0 := K (cid:4)

i,0, Ki,1 := K (cid:4)
Kj,0 := K (cid:4)
j,0
Kj,2 := K (cid:4)
j,2

i,1, Ki,2 := K (cid:4)

i,2, Ki,3 := K (cid:4)
i,3
· (g2g3)˜yj ,

· (g2g3)ψ ˜yj , Kj,1 := K (cid:4)
j,1

∀i ∈ {1, . . . , j − 1},

· (g2g3)σ ˜yj , Kj,3 := K (cid:4)

j,3.

We note that the ˜yj terms are chosen to be freshly random for each key, while
the values σ, ψ are shared by all semi-functional keys. We also note that the
exponents modulo p3 here are uncorrelated from the exponents modulo p2 by
the Chinese Remainder Theorem. It is also important to observe that the semi-
functional components (the added terms in Gp2 and Gp3 ) only appear in the last
level of the key.

Delegate(PP, SK, Ij+1) → SK(cid:4). The delegation algorithm takes in a secret key
SK = {Ki,0, Ki,1, Ki,2, Ki,3 ∀i ∈ {1, . . . , j}} for (I1, I2, . . . , Ij) and a level j + 1
identity Ij+1. It produces a secret key SK(cid:4) for (I1, . . . , Ij+1) as follows. It chooses
y(cid:4)
1, . . . , y(cid:4)
∈ ZN
randomly up to the constraint that λ(cid:4)

∈ ZN uniformly at random, λ(cid:4)

j+1 and r(cid:4)

1, . . . , r(cid:4)

j+1

1 + · · · + λ(cid:4)

1, . . . , λ(cid:4)
j+1 = 0 and computes:
i(uIih)r(cid:3)
i,

i,2 := Ki,2 · vy(cid:3)

j+1

K (cid:4)

i,0 := Ki,0 · gλ(cid:3)

i · wy(cid:3)

i , K (cid:4)

i,1 := Ki,1 · gy(cid:3)

i, K (cid:4)

Unbounded HIBE and Attribute-Based Encryption

559

K (cid:4)

i,3 := Ki,3 · gr(cid:3)

i ∀i ∈ {1, . . . , j + 1},

where Kj+1,1, Kj+1,2, Kj+1,3 are deﬁned to be the identity element in G.

Decryption(CT, SK) → M . The decryption algorithm takes in a secret key SK =
{Ki,0, Ki,1, Ki,2, Ki,3 ∀i ∈ {1, . . . , j}} for (I1, I2, . . . , Ij) and a ciphertext CT
encrypted to (I1, . . . , I(cid:4)). Assuming (I1, . . . , Ij) is a preﬁx of (I1, . . . , I(cid:4)), the
message is decrypted as follows. The decryption algorithm computes:

B :=

j(cid:8)

i=1

e(C0, Ki,0)e(Ci,2, Ki,2)
e(Ci,1, Ki,1)e(Ci,3, Ki,3)

.

The message is then computed as M = C/B.

Correctness We observe that:

B =

j(cid:8)

i=1

e(g, g)sλie(g, w)syi e(g, v)tiyie(g, uIih)tiri
e(w, g)syi e(v, g)tiyie(uIih, g)tiri

,

which is equal to:

=

j(cid:8)

i=1

e(g, g)sλi = e(g, g)sα,

(cid:9)j

since

i=1 λi = α. Thus, M = C/B.

5 Security

We prove that our dual system encryption HIBE scheme has delegation invari-
ance, semi-functional ciphertext invariance, one semi-functional key invariance,
and semi-functional security. By theorems 1 and 2, this implies that our HIBE
system is secure. More formally, we prove the following theorem:

Theorem 3. Under Assumptions 1-4, our HIBE system is fully secure.

Proving delegation invariance,
invariance, and
semi-functional security is relatively straightforward, and these proofs can be
found in the full version. The truly challenging part of the proof will be prov-
ing one semi-functional key invariance, and this is where we introduce our key
technical innovations.

semi-functional ciphertext

5.1 One Semi-functional Key Invariance

The primary challenge in proving one semi-functional key invariance for our
system is that the repetition of the same public parameters for each level of the
keys and ciphertexts severely limits our ability to simulate properly distributed
semi-functional keys and ciphertexts as we are changing the form of the challenge

560

A. Lewko and B. Waters

key. In a typical dual system encryption argument, we must ensure as we are
changing the form of one key that the simulator cannot determine the nature of
the key for itself. Since the simulator must be prepared to make a semi-functional
ciphertext for any identity vector and also must be prepared to use any identity
vector for the challenge key, it seems that a simulator could learn for itself
whether or not the challenge key is semi-functional by trying to decrypt a semi-
functional ciphertext. This potential paradox can be avoided by ensuring that a
simulator can only make a nominally semi-functional key, meaning that even if
semi-functional terms are present on the challenge key, they will be correlated
with the semi-functional ciphertext and cancel out upon decryption. We would
then argue that nominality is hidden from an attacker who cannot request keys
capable of decrypting.

If we attempt to change the challenge key in our system from normal to
semi-functional in a single or very small number of steps using generalized
subgroup decision assumptions, then the very limited entropy available in the
public parameters seems to prevent us from maintaining the proper distribu-
tions of the semi-functional keys and semi-functional ciphertext without reveal-
ing nominality. In other words, it appears to be diﬃcult for the simulator to
prevent information-theoretic exposure of unwanted correlations between the
semi-functional components of the keys and ciphertext it creates.

To overcome this diﬃculty, we employ a nested dual system encryption ap-
proach and introduce the concept of ephemeral semi-functionality 2. Instead of
trying to directly change the challenge key from normal to semi-functional, we
will ﬁrst change it from normal to ephemeral semi-functional. An ephemeral
semi-functional key will come from a new distribution which serves as an inter-
mediary stage between the normal and semi-functional distributions. We note
that an ephemeral semi-functional key can still correctly decrypt semi-functional
ciphertexts, and that its form only diﬀers from a normal key on its last level.

After changing the challenge key from normal to ephemeral semi-functional,
we will then change the ciphertext to also be ephemeral semi-functional.
Ephemeral semi-functional ciphertexts will come from a new distribution of ci-
phertexts, and will not be decryptable by ephemeral semi-functional keys. This is
where we confront the potential paradox of dual system encryption: we will make
sure that the simulator can only make challenge key and ciphertext pairs which
are nominally ephemeral semi-functional, meaning that the distributions of the
challenge key and ciphertext will be correlated so that even if the ephemeral
semi-functional terms are present in both the key and ciphertext, they will can-
cel out upon decryption. This correlation will be hidden from an attacker who
cannot request a key capable of decrypting the ciphertext.

To accomplish this information-theoretic hiding with such low entropy in our
public parameters, we will make a hybrid argument in which we change the ci-
phertext form one level at a time. Since there are only ephemeral semi-functional

2 We choose not to include this concept in our abstraction for dual system encryption
HIBE, because its use here is motivated by the particular challenge of short public
parameters and we imagine dual system encryption HIBE as a broader framework.

Unbounded HIBE and Attribute-Based Encryption

561

terms on one level of one key, it is now suﬃcient to hide a correlation between
one level of the ciphertext and one level of one key: this can be accomplished with
the use of a pairwise independent function. Once we have obtained an ephemeral
semi-functional challenge key and an ephemeral semi-functional ciphertext, we
are able to change the challenge key to be semi-functional in the usual sense and
also return the ciphertext to its usual semi-functional state.

Essentially, using ephemeral semi-functionality helps us overcome the chal-
lenge presented by low entropy in the public parameters because it allows us
to move the information-theoretic argument that nominality is hidden from the
attacker to a setting where we are really only concerned with one key. Since the
other semi-functional keys come from a diﬀerent distribution, we can prevent
them from leaking information about the simulated ephemeral distribution that
would break the information-theoretic argument.

We now deﬁne the distributions of ephemeral semi-functional keys and ci-
phertexts. We do this by deﬁning two new algorithms, EncryptESF and Key-
GenESF. Like the algorithms EncryptSF and KeyGenSF, these do not need
to run in polynomial time (given only their input parameters). We note that
the EncryptESF algorithm takes in an additional parameter σ: this is because
the ciphertexts it produces will share the value σ with the semi-functional keys
created by KeyGenSF. As in the original semi-functional algorithms, we let g2
denote a generator of Gp2 and g3 denote a generator of Gp3 .

EncryptESF(M, (I1, . . . , Ij), PP, σ) → (cid:4)CTE. The ephemeral semi-functional en-
cryption algorithm ﬁrst calls the Encrypt algorithm to obtain a normal
ciphertext CT = {C(cid:4), C(cid:4)
i,2, C(cid:4)
∀i ∈ {1, . . . , j}}. It then chooses ran-
i,3
dom values γ, δ, a(cid:4), b(cid:4), t1, . . . , tj ∈ ZN and forms the ephemeral semi-functional
ciphertext (cid:4)CTE as:

i,1, C(cid:4)

0, C(cid:4)

Ci,1 := C(cid:4)
i,1

· gδ
2

· gσti

2 , Ci,2 := C(cid:4)
i,2

· gti

C := C(cid:4), C0 := C(cid:4)

γ
2 ,

0

· g
2 , Ci,3 := C(cid:4)
i,3

· g(a(cid:3)Ii+b(cid:3))ti

2

∀i ∈ {1, . . . , j}.

KeyGenESF((I1, . . . , Ij), MSK, PP, σ) → (cid:4)SKE. The ephemeral semi-functional
key generation algorithm ﬁrst calls the KeyGen algorithm to obtain a normal key
SK = {K (cid:4)
∀i ∈ {1, . . . , j}}. It chooses random values ˜r1, ˜r2 ∈
ZN and forms the ephemeral semi-functional key (cid:4)SKE as:

i,2, K (cid:4)
i,3

i,0, K (cid:4)

i,1, K (cid:4)

Ki,0 := K (cid:4)

i,0, Ki,1 := K (cid:4)

i,1, Ki,2 := K (cid:4)

i,2, Ki,3 := K (cid:4)
i,3

∀i ∈ {1, . . . , j − 1},

Kj,0 := K (cid:4)

j,0, Kj,1 = K (cid:4)

j,1, Kj,2 := K (cid:4)
j,2

· (g2g3)˜r1 , Kj,3 := K (cid:4)
j,3

· (g2g3)˜r2 .

We note that an ephemeral semi-functional key can decrypt a semi-functional
ciphertext, but cannot decrypt an ephemeral semi-functional ciphertext, while
an ephemeral semi-functional ciphertext can only be decrypted by normal keys.

562

A. Lewko and B. Waters

Sequence of Games. We prove one semi-functional key invariance of our dual
system encryption HIBE scheme via a hybrid argument over the following se-
quence of games. We begin with Game HIBE0, where the ciphertext is semi-
functional and the challenge key is normal. We will end with Game HIBE1,
where the ciphertext is semi-functional and the challenge key is semi-functional.
We deﬁne the following intermediary games. In these games, the distributions
of the challenge key and ciphertext vary, while the distribution of the requested
normal and semi-functional keys are the same as in Games HIBE0 and HIBE1.

Game HIBE(cid:4)
0. This game is exactly like Game HIBE0, except for the added re-
striction that the last component of the challenge key identity vector cannot be
equal to any of the components of the challenge ciphertext identity vector mod-
ulo p3 (note that we were already requiring this modulo N - now we make the
stronger requirement that the identities must remain unequal when we reduce
modulo p3). (This added restriction will be needed to apply pairwise indepen-
dence arguments in Zp3 .)

Game EK. In Game EK, the ciphertext is still semi-functional, and the challenge
key is now ephemeral semi-functional. We retain the added restriction on the
identities modulo p3.

Game EC. In Game EC, both the ciphertext and challenge are ephemeral semi-
functional. We retain the added restriction on the identities modulo p3.

Game HIBE(cid:4)
restriction on the identities modulo p3.

1. This game is exactly like the Game HIBE1, but with the added

In the full version, we prove that we can transition from Game HIBE0 to Game
HIBE(cid:4)
1, and ﬁnally to Game HIBE1
without the attacker’s advantage changing by a non-negligible amount.

0, to Game EK, to Game EC, to Game HIBE(cid:4)

6 Key-Policy Attribute-Based Encryption

We now present our construction for KP-ABE. Our public parameters consist
of a constant number of elements from a bilinear group of composite order N ,
while our attribute universe is ZN . Ciphertexts in our system are associated with
sets of attributes, while secret keys are associated with LSSS access matrices.
Our construction is closely related to our HIBE construction. The main changes
are that attributes have now replaced identities, and the master secret key α is
now shared according to the LSSS matrix, instead of as a sum. We follow the
convention that to share a value α, one employs a vector α with ﬁrst coordinate
equal to α, and the shares are obtained by multiplying the rows of the LSSS
matrix by the sharing vector α. A subset of rows is capable of reconstructing
the shared secret if and only if their span includes the vector (1, 0, . . . , 0).

Unbounded HIBE and Attribute-Based Encryption

563

6.1 Construction

Setup(λ) → PP, MSK. The setup algorithm takes in the security parameter
λ and chooses a suitable bilinear group G of order N = p1p2p3, a product of
three distinct primes. It chooses α ∈ ZN uniformly randomly, and also chooses
uniformly random elements g, u, h, v, w from the subgroup Gp1 . It sets the public
parameters as:

PP := {N, G, g, u, h, v, w, e(g, g)α}.

The MSK is α, and the universe U of attributes is ZN .

Encrypt(M, S ⊆ U, PP) → CT. The encryption algorithm takes in a message
M , a set of attributes S, and the public parameters. We let (cid:5) denote the size of
the set S, and we let s1, . . . , s(cid:4) ∈ ZN denote the elements of S. The encryption
algorithm chooses uniformly random values s, t1, . . . , t(cid:4) ∈ ZN and computes the
ciphertext as:

C := M e(g, g)αs, C0 := gs,

Csi,1 := wsvti , Csi,2 := gti, Csi,3 := (usih)ti ∀i ∈ {1, . . . , (cid:5)}.

(We also assume the set of S is given as part of the ciphertext.)

KeyGen(MSK, PP, (A, ρ)) → SK. The key generation algorithm takes in the
master secret key α, the public parameters, and a LSSS matrix (A, ρ), where
A is an n × m matrix over ZN , and ρ maps each row of A to an attribute in
ZN . The key generation algorithm chooses a random vector α ∈ Zm
N with ﬁrst
coordinate equal to α and random values r1, . . . , rn, y1, . . . , yn ∈ ZN . For each
x ∈ {1, . . . , n}, we let Ax denote the xth row of A, and we let ρ(x) denote that
attribute associated with this row by the mapping ρ. We let λx := Ax · α denote
the share associated with the row Ax of A. The secret key is formed as3:

Kx,0 := gλxwyx, Kx,1 := gyx, Kx,2 := vyx(uρ(x)h)rx, Kx,3 := grx ∀x ∈ {1, . . . , n}.

Decrypt(SK, CT) → M . The decryption algorithm takes in a ciphertext CT for
attribute set S and a secret key SK for access matrix (A, ρ). If the attributes
of the ciphertext satisfy the policy of the secret key, then it will compute the
message M as follows. First, it computes constants ωx such that
ρ(x)∈S ωxAx =
(1, 0, . . . , 0). It then computes:

(cid:9)

(cid:10)

(cid:8)

B =

ρ(x)∈S

e(C0, Kx,0)e(Cρ(x),2, Kx,2)
e(Cρ(x),1, Kx,1)e(Cρ(x),3, Kx,3)

(cid:11)ωx

, M = C/B.

3 We also assume the access matrix (A, ρ) is given as part of the key.

564

A. Lewko and B. Waters

Correctness. We observe that:
(cid:8)

(cid:10)

B =

ρ(x)∈S

e(g, g)sλx e(g, w)syxe(g, v)tρ(x)yxe(g, uρ(x)h)tρ(x)rx
e(w, g)syx e(v, g)tρ(x)yxe(uρ(x)h, g)tρ(x)rx
(cid:13)ωx

(cid:8)

=

(cid:12)
e(g, g)sλx

= e(g, g)sα.

(cid:11)ωx

,

This shows that M = C/B.

ρ(x)∈S

6.2 Security

We prove that our system is selectively secure using a similar strategy to our
proof of adaptive security for our HIBE system (the formal deﬁnition for se-
lective security in the KP-ABE setting can be found in the full version). We
were able to achieve adaptive security in the HIBE setting because we could
assume that, regardless of what identity vector was chosen for the challenge ci-
phertext, each requested key would have a ﬁnal identity component which would
not match any components of the challenge ciphertext. This allowed us to put
our semi-functional components only on the last level of the key, which was cru-
cial to preserving the appearance of randomness via our pairwise independence
argument in the middle stages of the proof. In the adaptive KP-ABE setting,
we only know that the policy of a requested key will fail to be satisﬁed by the
attribute set of the ciphertext, but we do not know how it will fail to be satisﬁed.
In other words, for keys which are requested by the attacker before the challenge
ciphertext, we do not know which rows of the keys will correspond to attributes
which are not in the challenge ciphertext. This leaves us in a bind - we do not
know where to put the semi-functional terms. If we try to put semi-functional
terms on each row, we will not be able to make the semi-functional terms appear
suitably random in the attacker’s view. If we put the semi-functional terms on
too few rows, we will not achieve a meaningful kind of semi-functionality.

This problem is solved by moving to the selective security model, which forces
the attacker to reveal the attribute set of the challenge ciphertext at the very
start of the game. This means that when the simulator is faced with a key request,
it already knows which rows of the key correspond to attributes which are absent
from the ciphertext, and it can place the semi-functional terms exactly on these
rows. We must add an additional hybrid to our proof strategy here so that we
can change the rows of a key from normal to semi-functional one at a time. The
proof of the following theorem, as well as discussion of delegation capabilities
for our ABE scheme, can be found in the full version.
Theorem 4. Under Assumptions 1-4, our KP-ABE system is selectively secure.

References

1. Agrawal, S., Boneh, D., Boyen, X.: Eﬃcient lattice (H)IBE in the standard model.
In: Gilbert, H. (ed.) EUROCRYPT 2010. LNCS, vol. 6110, pp. 553–572. Springer,
Heidelberg (2010)

Unbounded HIBE and Attribute-Based Encryption

565

2. Agrawal, S., Boneh, D., Boyen, X.: Lattice basis delegation in ﬁxed dimension and
shorter-ciphertext hierarchical IBE. In: Rabin, T. (ed.) CRYPTO 2010. LNCS,
vol. 6223, pp. 98–115. Springer, Heidelberg (2010)

3. Al-Riyami, S., Malone-Lee, J., Smart, N.: Escrow-free encryption supporting cryp-

tographic workﬂow. Int. J. Inf. Sec. 5, 217–229 (2006)

4. Bagga, W., Molva, R., Crosta, S.: Policy-based encryption schemes from bilinear

pairings. In: ASIACCS, p. 368 (2006)

5. Barbosa, M., Farshim, P.: Secure cryptographic workﬂow in the standard model.
In: Barua, R., Lange, T. (eds.) INDOCRYPT 2006. LNCS, vol. 4329, pp. 379–393.
Springer, Heidelberg (2006)

6. Beimel, A.: Secure schemes for secret sharing and key distribution. PhD thesis,

Israel Institute of Technology, Technion, Haifa, Israel (1996)

7. Bellare, M., Waters, B., Yilek, S.: Identity-based encryption secure against selective

opening attack. In: TCC 2011 (2011)

8. Bethencourt, J., Sahai, A., Waters, B.: Ciphertext-policy attribute-based encryp-
tion. In: Proceedings of the IEEE Symposium on Security and Privacy, pp. 321–334
9. Boneh, D., Boyen, X.: Eﬃcient selective-ID secure identity-based encryption with-
out random oracles. In: Cachin, C., Camenisch, J.L. (eds.) EUROCRYPT 2004.
LNCS, vol. 3027, pp. 223–238. Springer, Heidelberg (2004)

10. Boneh, D., Boyen, X.: Secure identity based encryption without random oracles.
In: Franklin, M. (ed.) CRYPTO 2004. LNCS, vol. 3152, pp. 443–459. Springer,
Heidelberg (2004)

11. Boneh, D., Boyen, X., Goh, E.: Hierarchical identity based encryption with constant
size ciphertext. In: Cramer, R. (ed.) EUROCRYPT 2005. LNCS, vol. 3494, pp.
440–456. Springer, Heidelberg (2005)

12. Boneh, D., Franklin, M.: Identity-based encryption from the weil pairing. In: Kilian,
J. (ed.) CRYPTO 2001. LNCS, vol. 2139, pp. 213–229. Springer, Heidelberg (2001)
13. Boneh, D., Gentry, C., Hamburg, M.: Space-eﬃcient identity based encryption

without pairings. In: FOCS, pp. 647–657 (2007)

14. Boneh, D., Goh, E., Nissim, K.: Evaluating 2-DNF formulas on ciphertexts. In:
Kilian, J. (ed.) TCC 2005. LNCS, vol. 3378, pp. 325–341. Springer, Heidelberg
(2005)

15. Bradshaw, R., Holt, J., Seamons, K.: Concealing complex policies with hidden
credentials. In: ACM Conference on Computer and Communications Security, pp.
146–157 (2004)

16. Canetti, R., Halevi, S., Katz, J.: A forward-secure public-key encryption scheme.
In: Biham, E. (ed.) EUROCRYPT 2003. LNCS, vol. 2656, pp. 255–271. Springer,
Heidelberg (2003)

17. Cash, D., Hofheinz, D., Kiltz, E., Peikert, C.: Bonsai trees, or how to delegate
a lattice basis. In: Gilbert, H. (ed.) EUROCRYPT 2010. LNCS, vol. 6110, pp.
523–552. Springer, Heidelberg (2010)

18. Chase, M.: Multi-authority attribute based encryption. In: Vadhan, S.P. (ed.)

TCC 2007. LNCS, vol. 4392, pp. 515–534. Springer, Heidelberg (2007)

19. Chase, M., Chow, S.: Improving privacy and security in multi-authority attribute-
based encryption. In: ACM Conference on Computer and Communications Secu-
rity, pp. 121–130 (2009)

20. Chatterjee, S., Sarkar, P.: Generalization of the selective-ID security model for
HIBE protocols. In: Yung, M., Dodis, Y., Kiayias, A., Malkin, T.G. (eds.)
PKC 2006. LNCS, vol. 3958, pp. 241–256. Springer, Heidelberg (2006)

21. Cheung, L., Newport, C.: Provably secure ciphertext policy abe. In: ACM Confer-

ence on Computer and Communications Security, pp. 456–465 (2007)

566

A. Lewko and B. Waters

22. Chow, S., Dodis, Y., Rouselakis, Y., Waters, B.: Practical leakage-resilient identity-

based encryption from simple assumptions

23. Cocks, C.: An identity based encryption scheme based on quadratic residues. In:
Honary, B. (ed.) Cryptography and Coding 2001. LNCS, vol. 2260, pp. 26–28.
Springer, Heidelberg (2001)

24. Gentry, C.: Practical identity-based encryption without random oracles. In: Vau-
denay, S. (ed.) EUROCRYPT 2006. LNCS, vol. 4004, pp. 445–464. Springer, Hei-
delberg (2006)

25. Gentry, C., Peikert, C., Vaikuntanathan, V.: Trapdoors for hard lattices and new
cryptographic constructions. In: Proceedings of the 40th Annual ACM Symposium
on Theory of Computing, pp. 197–206 (2008)

26. Gentry, C., Silverberg, A.: Hierarchical ID-based cryptography. In: Zheng, Y. (ed.)
ASIACRYPT 2002. LNCS, vol. 2501, pp. 548–566. Springer, Heidelberg (2002)
27. Goyal, V., Jain, A., Pandey, O., Sahai, A.: Bounded ciphertext policy attribute
based encryption. In: Aceto, L., Damg˚ard, I., Goldberg, L.A., Halld´orsson, M.M.,
Ing´olfsd´ottir, A., Walukiewicz, I. (eds.) ICALP 2008, Part II. LNCS, vol. 5126, pp.
579–591. Springer, Heidelberg (2008)

28. Goyal, V., Pandey, O., Sahai, A., Waters, B.: Attribute based encryption for ﬁne-
grained access control of encrypted data. In: ACM Conference on Computer and
Communications Security, pp. 89–98 (2006)

29. Horwitz, J., Lynn, B.: Toward hierarchical identity-based encryption. In: Knudsen,
L.R. (ed.) EUROCRYPT 2002. LNCS, vol. 2332, pp. 466–481. Springer, Heidelberg
(2002)

30. Katz, J., Sahai, A., Waters, B.: Predicate encryption supporting disjunctions, poly-
nomial equations, and inner products. In: Smart, N.P. (ed.) EUROCRYPT 2008.
LNCS, vol. 4965, pp. 146–162. Springer, Heidelberg (2008)

31. Lewko, A., Okamoto, T., Sahai, A., Takashima, K., Waters, B.: Fully secure func-
tional encryption: Attribute-based encryption and (Hierarchical) inner product en-
cryption. In: Gilbert, H. (ed.) EUROCRYPT 2010. LNCS, vol. 6110, pp. 62–91.
Springer, Heidelberg (2010)

32. Lewko, A., Rouselakis, Y., Waters, B.: Achieving leakage resilience through dual
system encryption. In: Ishai, Y. (ed.) TCC 2011. LNCS, vol. 6597, pp. 70–88.
Springer, Heidelberg (2011)

33. Lewko, A., Waters, B.: Unbounded HIBE and attribute-based encryption. Cryp-

tology ePrint Archive, Report 2011/049 (2011), http://eprint.iacr.org/

34. Lewko, A., Waters, B.: New techniques for dual system encryption and fully secure
HIBE with short ciphertexts. In: Micciancio, D. (ed.) TCC 2010. LNCS, vol. 5978,
pp. 455–479. Springer, Heidelberg (2010)

35. Miklau, G., Suciu, D.: Controlling access to published data using cryptography. In:

VLDB, pp. 898–909 (2003)

36. Okamoto, T., Takashima, K.: Hierarchical predicate encryption for inner-products.
In: Matsui, M. (ed.) ASIACRYPT 2009. LNCS, vol. 5912, pp. 214–231. Springer,
Heidelberg (2009)

37. Okamoto, T., Takashima, K.: Fully secure functional encryption with general re-
lations from the decisional linear assumption. In: Rabin, T. (ed.) CRYPTO 2010.
LNCS, vol. 6223, pp. 191–208. Springer, Heidelberg (2010)

38. Ostrovksy, R., Sahai, A., Waters, B.: Attribute based encryption with non-
monotonic access structures. In: ACM Conference on Computer and Communi-
cations Security, pp. 195–203 (2007)

Unbounded HIBE and Attribute-Based Encryption

567

39. Pirretti, M., Traynor, P., McDaniel, P., Waters, B.: Secure attribute-based sys-
tems. In: ACM Conference on Computer and Communications Security, pp. 99–112
(2006)

40. Sahai, A., Waters, B.: Fuzzy identity-based encryption. In: Cramer, R. (ed.)

EUROCRYPT 2005. LNCS, vol. 3494, pp. 457–473. Springer, Heidelberg (2005)

41. Shamir, A.: Identity-based cryptosystems and signature schemes. In: Blakely, G.R.,
Chaum, D. (eds.) CRYPTO 1984. LNCS, vol. 196, pp. 47–53. Springer, Heidelberg
(1985)

42. Shi, E., Waters, B.: Delegating capabilities in predicate encryption systems. In:
Aceto, L., Damg˚ard, I., Goldberg, L.A., Halld´orsson, M.M., Ing´olfsd´ottir, A.,
Walukiewicz, I. (eds.) ICALP 2008, Part II. LNCS, vol. 5126, pp. 560–578. Springer,
Heidelberg (2008)

43. Smart, N.: Access control using pairing based cryptography. In: Joye, M. (ed.)

CT-RSA 2003. LNCS, vol. 2612, pp. 111–121. Springer, Heidelberg (2003)

44. Waters, B.: Eﬃcient identity-based encryption without random oracles. In: Cramer,
R. (ed.) EUROCRYPT 2005. LNCS, vol. 3494, pp. 114–127. Springer, Heidelberg
(2005)

45. Waters, B.: Dual system encryption: Realizing fully secure IBE and HIBE under
simple assumptions. In: Halevi, S. (ed.) CRYPTO 2009. LNCS, vol. 5677, pp. 619–
636. Springer, Heidelberg (2009)

46. Waters, B.: Ciphertext-policy attribute-based encryption: An expressive, eﬃcient,
and provably secure realization. In: Catalano, D., Fazio, N., Gennaro, R., Nicolosi,
A. (eds.) PKC 2011. LNCS, vol. 6571, pp. 53–70. Springer, Heidelberg (2011)
