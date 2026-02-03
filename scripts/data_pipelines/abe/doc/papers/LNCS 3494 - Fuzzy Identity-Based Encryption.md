# LNCS 3494 - Fuzzy Identity-Based Encryption

Fuzzy Identity-Based Encryption

Amit Sahai1,(cid:1) and Brent Waters2

1 University of California, Los Angeles
sahai@cs.ucla.edu
2 Stanford University
bwaters@cs.stanford.edu

Abstract. We introduce a new type of Identity-Based Encryption (IBE)
scheme that we call Fuzzy Identity-Based Encryption. In Fuzzy IBE we
view an identity as set of descriptive attributes. A Fuzzy IBE scheme
allows for a private key for an identity, ω, to decrypt a ciphertext en-
crypted with an identity, ω(cid:1), if and only if the identities ω and ω(cid:1) are
close to each other as measured by the “set overlap” distance metric. A
Fuzzy IBE scheme can be applied to enable encryption using biometric
inputs as identities; the error-tolerance property of a Fuzzy IBE scheme
is precisely what allows for the use of biometric identities, which inher-
ently will have some noise each time they are sampled. Additionally, we
show that Fuzzy-IBE can be used for a type of application that we term
“attribute-based encryption”.

In this paper we present two constructions of Fuzzy IBE schemes.
Our constructions can be viewed as an Identity-Based Encryption of a
message under several attributes that compose a (fuzzy) identity. Our
IBE schemes are both error-tolerant and secure against collusion attacks.
Additionally, our basic construction does not use random oracles. We
prove the security of our schemes under the Selective-ID security model.

1

Introduction

Identity-Based Encryption [15] (IBE) allows for a sender to encrypt a message to
an identity without access to a public key certiﬁcate. The ability to do public key
encryption without certiﬁcates has many practical applications. For example,
a user can send an encrypted mail to a recipient, e.g. bobsmith@gmail.com,
without the requiring either the existence of a Public-Key Infrastructure or that
the recipient be on-line at the time of creation.

One common feature of all previous Identity-Based Encryption systems is
that they view identities as a string of characters. In this paper we propose a new
type of Identity-Based Encryption that we call Fuzzy Identity-Based Encryption
in which we view identities as a set of descriptive attributes. In a Fuzzy Identity-
Based Encryption scheme, a user with the secret key for the identity ω is able

(cid:1) Amit Sahai’s research was supported by generous grant s from the NSF ITR program,

as well as a Sloan Foundation Fellowship.

R. Cramer (Ed.): EUROCRYPT 2005, LNCS 3494, pp. 457–473, 2005.
c(cid:1) International Association for Cryptologic Research 2005

458

A. Sahai and B. Waters

to decrypt a ciphertext encrypted with the public key ω(cid:2) if and only if ω and ω(cid:2)
are within a certain distance of each other as judged by some metric. Therefore,
our system allows for a certain amount of error-tolerance in the identities.

Fuzzy-IBE gives rise to two interesting new applications. The ﬁrst is an
Identity-Based Encryption system that uses biometric identities. That is we can
view a user’s biometric, for example an iris scan, as that user’s identity described
by several attributes and then encrypt to the user using their biometric identity.
Since biometric measurements are noisy, we cannot use existing IBE systems.
However, the error-tolerance property of Fuzzy-IBE allows for a private key (de-
rived from a measurement of a biometric) to decrypt a ciphertext encrypted with
a slightly diﬀerent measurement of the same biometric.

Secondly, Fuzzy IBE can be used for an application that we call “attribute-
based encryption”. In this application a party will wish to encrypt a document to
all users that have a certain set of attributes. For example, in a computer science
department, the chairperson might want to encrypt a document to all of its sys-
tems faculty on a hiring committee. In this case it would encrypt to the identity
{“hiring-committee”,“faculty”,“systems”}. Any user who has an identity that
contains all of these attributes could decrypt the document. The advantage to
using Fuzzy IBE is that the document can be stored on an simple untrusted stor-
age server instead of relying on trusted server to perform authentication checks
before delivering a document.

We further discuss the usefulness of using biometrics in Identity-Based and

then discuss our contributions.

Using biometrics in Identity-Based Encryption. In many situations, using
biometric-based identity in an IBE system has a number of important advan-
tages over “standard” IBE. We argue that the use of biometric identities ﬁts
the framework of Identity-Based Encryption very well and is a very valuable
application of it.

First, the process of obtaining a secret key from an authority is very natural
and straightforward. In standard Identity-Based Encryption schemes a user with
a certain identity, for example, “Bob Smith”, will need to go to an authority to
obtain the private key corresponding to the identity. In this process the user will
need to “prove” to the authority that he is indeed entitled to this identity. This
will typically involve presenting supplementary documents or credentials. The
type of authentication that is necessary is not always clear and robustness of
this process is questionable (the supplementary documents themselves could be
subject to forgery). Typically, there will exist a tradeoﬀ between a system that
is expensive in this step and one that is less reliable.

In contrast, if a biometric is used as an identity then the veriﬁcation pro-
cess for an identity is very clear. The user must demonstrate ownership of the
biometric under the supervision of a well trained operator. If the operator is
able to detect imitation attacks, for example playing the recording of a voice,
then the security of this phase is only limited by the quality of the biometric
technique itself. We emphasize that the biometric measurement for an individual
need not be kept secret. Indeed, it is not if it is used as a public key. We must

Fuzzy Identity-Based Encryption

459

only guarantee that an attacker cannot fool the key authority into believing that
an attacker owns a biometric identity that he does not.

Also, a biometric identity is an inherent trait and will always with a person.
Using biometrics in Identity-Based Encryption will mean that the person will
always have their public key handy. In several situations a user will want to
present an encryption key to someone when they are physically present. For
example, consider the case when a user is traveling and another party encrypts
an ad-hoc meeting between them.

Finally, using a biometric as an identity has the advantage that identities are
unique if the underlying biometric is of a good quality. Some types of standard
identities, such as the name “Bob Smith” will clearly not be unique or change
owners over time.

Security Against Collusion Attacks. In addition to providing error-tolerance in
the set of attributes composing the identity any IBE scheme that encrypts to
multiple attributes must provide security against collusion attacks. In particular,
no group of users should be able to combine their keys in such a way that they can
decrypt a ciphertext that none of them alone could. This property is important
for security in both biometric applications and “attribute-based encryption”.

Our Contributions. We formalize the notion of Fuzzy Identity-Based Encryption
and provide a construction for a Fuzzy Identity-Based Encryption scheme. Our
construction uses groups for which an eﬃcient bilinear map exists, but for which
the Computational Diﬃe-Hellman problem is assumed to be hard.

Our primary technique is that we construct a user’s private key as a set of
private key components, one for each attribute in the user’s identity. We share
use Shamir’s method of secret sharing [14] to distribute shares of a master secret
in the exponents of the user’s private key components. Shamir’s secret sharing
within the exponent gives our scheme the crucial property of being error-tolerant
since only a subset of the private key components are needed to decrypt a mes-
sage. Additionally, our scheme is resistant to collusion attacks. Diﬀerent users
have their private key components generated with diﬀerent random polynomi-
als. If multiple users collude they will be unable to combine their private key
components in any useful way.

In the ﬁrst version of our scheme, the public key size grows linearly with the
number of potential attributes in the universe. The public parameter growth is
manageable for a biometric system where all the possible attributes are deﬁned
at the system creation time. However, this becomes a limitation in a more general
system where we might like an attribute to be deﬁned by an arbitrary string. To
accommodate these more general requirements we additionally provide a Fuzzy-
IBE system for large universes, where attributes are deﬁned by arbitrary strings.
We prove our scheme secure under an adapted version of the Selective-ID
security model ﬁrst proposed by Canetti et al. [5]. Additionally, our construc-
tion does not use random oracles. We reduce the security of our scheme to an
assumption that is similar to the Decisional Bilinear Diﬃe-Hellman assumption.

460

A. Sahai and B. Waters

1.1 Related Work

Identity-Based Encryption. Shamir [15] ﬁrst proposed the concept of Identity-
Based Encryption. However, it wasn’t until much later that Boneh and Franklin
[3] presented the ﬁrst Identity-Based Encryption scheme that was both practical
and secure. Their solution made novel use of groups for which there was an
eﬃciently computable bilinear map.

Canetti et al. [5] proposed the ﬁrst construction for IBE that was provably
secure outside the random oracle model. To prove security they described a
slightly weaker model of security known as the Selective-ID model, in which
the adversary declares which identity he will attack before the global public
parameters are generated. Boneh and Boyen [2] give two schemes with improved
eﬃciency and prove security in the Selective-ID model without random oracles.

Biometrics. Other work in applying biometrics to cryptography has focused on
the derivation of a secret from a biometric [12, 11, 10, 6, 9, 7, 4]. This secret can be
then used for operations such as symmetric encryption or UNIX style password
authentication.

The distinguishing feature of our work from the above related work on bio-
metrics above is that we view the biometric input as potentially public infor-
mation instead of a secret. Our only physical requirement is that the biometric
cannot be imitated such that a trained human operator would be fooled. We
stress the importance of this, since it is much easier to capture a digital reading
of someone’s biometric, than to fool someone into believing that someone else’s
biometric is one’s own. Simply capturing a digital reading of someone’s biometric
would (forever) invalidate approaches where symmetric keys are systematically
derived from biometric readings.

Attribute-based encryption. Yao et al. [17] show how an IBE system that en-
crypts to multiple hierarchical-identities in a collusion-resistant manner implies
a forward secure Hierarchical IBE scheme. They also note how their techniques
for resisting collusion attacks are useful in attribute-based encryption. However,
the cost of their scheme in terms of computation, private key size, and ciphertext
size increases exponentially with the number of attributes.

1.2 Organization

The rest of the paper is organized as follows. In Section 2 we formally deﬁne
a Fuzzy Identity-Based Encryption scheme including the Selective-ID security
model for one. Then, we describe our security assumptions. In Section 3 we
show why two naive approaches do not work. We follow with a description of
our construction in Section 4 and in Section 5 we prove the security of our
scheme. We describe our second construction in Section 6. Finally, we conclude
in Section 7.

Fuzzy Identity-Based Encryption

461

2 Preliminaries

We begin by presenting our deﬁnition of security. We follow with a brief review of
bilinear maps, and then state the complexity assumptions we use for our proofs
of security.

2.1 Deﬁnitions

In this section we deﬁne our Selective-ID models of security for Fuzzy Identity
Based Encryption. The Fuzzy Selective-ID game is very similar to the standard
Selective-ID model for Identity-Based Encryption with the exception that the
adversary is only allowed to query for secret keys for identities which have less
than d overlap with the target identity.
Fuzzy Selective-ID.

Init. The adversary declares the identity, α, that he wishes to be challenged

upon.

Setup. The challenger runs the setup phase of the algorithm and tells the ad-

versary the public parameters.

Phase 1. The adversary is allowed to issue queries for private keys for many

identities, γj, where |γj ∩ α| < d for all j.

Challenge. The adversary submits two equal length messages M0, M1. The
challenger ﬂips a random coin, b, and encrypts Mb with α. The ciphertext
is passed to the adversary.
Phase 2. Phase 1 is repeated.
Guess. The adversary outputs a guess b(cid:2) of b.

The advantage of an adversary A in this game is deﬁned as Pr[b(cid:2) = b] − 1
2 .

Deﬁnition 1 (Fuzzy Selective-ID). A scheme is secure in the Fuzzy Selective-
ID model of security if all polynomial-time adversaries have at most a negligible
advantage in the above game.

2.2

Bilinear Maps

We brieﬂy review the facts about groups with eﬃciently computable bilinear
maps. We refer the reader to previous literature [3] for more details.

Let G1, G2 be groups of prime order p, and let g be a generator of G1. We say
G1 has an admissible bilinear map, e : G1 × G1 → G2, into G2 if the following
two conditions hold. The map is bilinear; for all a, b we have e(ga, gb) = e(g, g)ab.
The map is non-degenerate; we must have that e(g, g) (cid:3)= 1.

2.3 Complexity Assumptions

We state our complexity assumptions below.

Deﬁnition 2 (Decisional Bilinear Diﬃe-Hellman (BDH) Assumption).
Suppose a challenger chooses a, b, c, z ∈ Zp at random. The Decisional BDH

462

A. Sahai and B. Waters

assumption is that no polynomial-time adversary is to be able to distinguish the
tuple (A = ga, B = gb, C = gc, Z = e(g, g)abc) from the tuple (A = ga, B =
gb, C = gc, Z = e(g, g)z) with more than a negligible advantage.

Deﬁnition 3 (Decisional Modiﬁed Bilinear Diﬃe-Hellman (MBDH)
Assumption). Suppose a challenger chooses a, b, c, z ∈ Zp at random. The
Decisional MBDH assumption is that no polynomial-time adversary is to be
able to distinguish the tuple (A = ga, B = gb, C = gc, Z = e(g, g)
c ) from
(A = ga, B = gb, C = gc, Z = e(g, g)z) with more than a negligible advantage.

ab

3 Other Approaches

Before describing our scheme we ﬁrst show three potential approaches to building
a Fuzzy Identity-Based Encryption scheme and show why they fall short. This
discussion additionally motivates our approach to the problem.

Correcting the error. We consider the feasibility of “correcting” the errors of
a biometric measurement and then use standard Identity-Based Encryption to
encrypt a message under the corrected input. However, this approach relies upon
the faulty assumption that each biometric input measurement is slightly devi-
ated from some “true” value and that the set of possible “true” values are well
known. In practice, the only reasonable assumption is that two measurements
sampled from the same person will be within a certain distance of each other.
This intuition is captured by previous work. Dodis, Rezyin, and Smith [7] use
what they call a fuzzy sketch that contains information of a ﬁrst sampling of a
biometric which allows subsequent measurements to be corrected to it. If the cor-
rection could be done without any additional information then we could simply
do away with the fuzzy sketch.

Key per Attribute. The second naive approach we consider is for an authority to
give a user a diﬀerent private key for each of the attributes that describe the user.
Such a system easily falls prey to simple collusion attacks where multiple users
combine their keys to form identities that are a combination of their attributes.
The colluders are then able to decrypt ciphertexts that none of them individually
were able to decrypt.

Several Keys. Suppose a key authority measures an input ω for a particular
party. The authority could create a separate standard IBE private key for every
ω(cid:2) such that |ω ∩ω(cid:2)| ≥ d, for some error-tolerance parameter d. However, the pri-
vate key storage will grow exponentially in d and the system will be impractical
for even modest values of d.

4 Our Construction

Recall that we view identities as sets of attributes and we let the value d represent
the error-tolerance in terms of minimal set overlap. When an authority is creating

Fuzzy Identity-Based Encryption

463

a private key for a user he will associate a random d − 1 degree polynomial, q(x),
with each user with the restriction that each polynomial have the same valuation
at point 0, that is q(0) = y.

For each of the attributes associated with a user’s identity the key generation
algorithm will issue a private key component that is tied to the user’s random
polynomial q(x). If the user is able to “match” at least d components of the
ciphertext with their private key components, then they will be able to perform
decryption. However, since the private key components are tied to random poly-
nomials, multiple user’s are unable to combine them in anyway that allows for
collusion attacks.

A detailed description of our scheme follows.

4.1 Description

Recall that we wish to create an IBE scheme in which a ciphertext created using
identity ω can be decrypted only by a secret key ω(cid:2) where |ω ∩ ω(cid:2)| ≥ d.

Let G1 be bilinear group of prime order p, and let g be a generator of G1.
Additionally, let e : G1×G1 → G2 denote the bilinear map. A security parameter,
κ, will determine the size of the groups.

We also deﬁne the Lagrange coeﬃcient ∆i,S for i ∈ Zp and a set, S, of

elements in Zp:

∆i,S(x) =

(cid:1)

j∈S,j(cid:4)=i

x − j
i − j

.

Identities will be element subsets of some universe, U, of size |U|. We will
associate each element with a unique integer in Zp
. (In practice an attribute
will be associated with each element so that identities will have some semantics.)
Our construction follows:

∗

Setup(d). First, deﬁne the universe, U of elements. For simplicity, we can take
∗ to be the universe. Namely, the integers 1, . . . , |U|
the ﬁrst |U| elements of Zp
(mod p).

Next, choose t1, . . . , t|U | uniformly at random from Zp. Finally, choose y uni-

formly at random in Zp. The published public parameters are:

T1 = gt1 , . . . , T|U | = gt|U |, Y = e(g, g)y.

The master key is:

t1, . . . , t|U |, y.

Key Generation. To generate a private key for identity ω ⊆ U the following steps
are taken. A d − 1 degree polynomial q is randomly chosen such that q(0) = y.
The private key consists of components, (Di)i∈ω, where Di = g
for every
i ∈ ω.

q(i)
ti

464

A. Sahai and B. Waters

Encryption. Encryption with the public key ω(cid:2) and message M ∈ G2 proceeds
as follows.

First, a random value s ∈ Zp is chosen. The ciphertext is then published as:

E = (ω(cid:2), E(cid:2) = M Y s, {Ei = T s

i }i∈ω(cid:1) ).

Note that the identity, ω(cid:2), is included in the ciphertext.

Decryption. Suppose that a ciphertext, E, is encrypted with a key for identity
ω(cid:2) and we have a private key for identity ω, where |ω ∩ ω(cid:2)| ≥ d. Choose an
arbitrary d-element subset, S, of ω ∩ ω(cid:2).

Then, the ciphertext can be decrypted as:

E(cid:2)/

(cid:1)

i∈S

(e(Di, Ei))

∆i,S (0)

(cid:3)∆i,S (0)

q(i)

ti , gsti )

e(g

(cid:3)∆i,S (0)

e(g, g)sq(i)

(cid:1)

(cid:2)

i∈S
(cid:1)

(cid:2)

i∈S

= M e(g, g)sy/

= M e(g, g)sy/

= M.

The last equality is derived from using polynomial interpolation in the expo-
nents. Since, the polynomial sq(x) is of degree d − 1 it can be interpolated using
d points.

Eﬃciency and Key Sizes

4.2
The number of exponentiations in the group G1 to encrypt to an identity will
be linear in the number of elements in the identity’s description. The cost of
decryption will be dominated by d bilinear map computations.

The number of group elements in the public parameters grows linearly with
the number attributes in the system (elements in the deﬁned universe). The
number of group elements that compose a user’s private key grow linearly with
the number of attributes associated with her identity. Finally, the number of
group elements in a ciphertext grows linearly with the size of the identity we are
encrypting to.

4.3

Flexible Error-Tolerance

In this construction the error-tolerance is set to a ﬁxed value d. However, in prac-
tice a party constructing a ciphertext might want more ﬂexibility. For example,
if a biometric input device happens to be less reliable it might be desirable to
relax the set overlap parameters. In the example of attribute-based encryption
we would like to have ﬂexibility in the number of attributes required to access a
document.

Fuzzy Identity-Based Encryption

465

There are two simple methods for achieving ﬂexible error-tolerance. First, we
can create multiple systems with diﬀerent values of d and the party encrypting a
message can choose the appropriate one. For m diﬀerent systems the size of the
public parameters and private keys both increase by a factor of m. In the second
method the authority will reserve some attributes that it will issue to every key-
holder as part of their identity. The party encrypting the message can increase the
error-tolerance by increasing the number of these “default” attributes it includes
in the encryption identity. In this approach ciphertexts must be at least as long
as the maximum number of attributes that can be required in an encryption.
Additionally, we can combine the above two techniques and explore tradeoﬀs
between ciphertext size and public parameter and private key size.

5 Proof of Security

We prove that the security of our scheme in the Selective-ID model reduces to
the hardness of the Decisional MBDH assumption.

Theorem 1. If an adversary can break our scheme in the Fuzzy Selective ID
Model, then a simulator can be constructed to play the Decisional MBDH game
with a non-negligible advantage.

Proof. Suppose there exists a polynomial-time adversary, A, that can attack our
scheme in the Selective-ID model with advantage (cid:6). We build a simulator B that
can play the Decisional MBDH game with advantage (cid:4)
2 . The simulation proceeds
as follows:

We ﬁrst let the challenger set the groups G1 and G2 with an eﬃcient bilinear
map, e and generator g. The challenger ﬂips a fair binary coin, µ, outside of B’s
view. If µ = 0, the challenger sets (A, B, C, Z) = (ga, gb, gc, e(g, g)
c ); otherwise
it sets (A, B, C, Z) = (ga, gb, gc, e(g, g)z) for random a, b, c, z. We assume the
universe, U is deﬁned.

ab

Init. The simulator B runs A and receives the challenge identity, α.

Setup. The simulator assigns the public key parameters as follows. It sets the
parameter Y = e(g, A) = e(g, g)a. For all i ∈ α it chooses random βi ∈ Zp and
sets Ti = C βi = gcβi. For all i ∈ U − α it chooses random wi ∈ Zp and sets
Ti = gwi.

It then gives the public parameters to A. Notice that from the view A all

parameters are chosen at random as in the construction.

Phase 1. A makes requests for private keys where the identity set overlap be-
tween the identities for each requested key and α is less than d.

Suppose A requests a private key γ where |γ ∩ α| < d. We ﬁrst deﬁne three

sets Γ, Γ (cid:2), S in the following manner:

Γ = γ ∩ α,

466

A. Sahai and B. Waters

Γ (cid:2) be any set such that Γ ⊆ Γ (cid:2) ⊆ γ and |Γ (cid:2)| = d − 1, and
S = Γ (cid:2) ∪ {0}.

Next, we deﬁne the decryption key components, Di, for i ∈ Γ (cid:2) as:

If i ∈ Γ : Di = gsi where si is chosen randomly in Zp.

If i ∈ Γ (cid:2) − Γ : Di = g

λi
wi where λi is chosen randomly in Zp.

The intuition behind these assignments is that we are implicitly choosing a
random d − 1 degree polynomial q(x) by choosing its value for the d − 1 points
randomly in addition to having q(0) = a. For i ∈ Γ we have q(i) = cβisi and for
i ∈ Γ (cid:2) − Γ we have q(i) = λi.

The simulator can calculate the other Di values where i /∈ Γ (cid:2) since the
simulator knows the discrete log of Ti for all i /∈ α. The simulator makes the
assignments as follows:

If i /∈ Γ (cid:2) : Di = (

(cid:1)

βj sj ∆j,S (i)
wi

C

)(

(cid:1)

λj ∆j,S (i)
wi

g

)Y

∆0,S (i)
wi

j∈Γ

j∈Γ (cid:1)−Γ

Using interpolation the simulator is able to calculate Di = g

for i /∈ Γ (cid:2)
where q(x) was implicitly deﬁned by the random assignment of the other d − 1
variables Di ∈ Γ (cid:2) and the variable Y .

q(i)
ti

Therefore, the simulator is able to construct a private key for the identity γ.
Furthermore, the distribution of the private key for γ is identical to that of the
original scheme.
Challenge. The adversary, A, will submit two challenge messages M1 and M0 to
the simulator. The simulator ﬂips a fair binary coin, ν, and returns an encryption
of Mν. The ciphertext is output as:

E = (α, E(cid:2) = MνZ, {Ei = Bβi}i∈α).

If µ = 0, then Z = e(g, g)

c , then we have E0 = MνZ =
c cβi = gr(cid:1)cβi =
. Therefore, the ciphertext is a random encryption of the message mν under

and Ei = Bβi = gbβi = g

c = Mνe(g, g)ar(cid:1)

= MνY r(cid:1)

c . If we let r(cid:2) = b

ab

b

ab

Mνe(g, g)
(Ti)r(cid:1)
the public key α.

Otherwise, if µ = 1, then Z = gz. We then have E(cid:2) = Mνe(g, g)z. Since z is
random, E(cid:2) will be a random element of G2 from the adversaries view and the
message contains no information about Mν.

Phase 2. The simulator acts exactly as it did in Phase 1.

Guess. A will submit a guess ν(cid:2) of ν. If ν = ν(cid:2) the simulator will output µ(cid:2) = 0
to indicate that it was given a MBDH-tuple otherwise it will output µ(cid:2) = 1 to
indicate it was given a random 4-tuple.

Fuzzy Identity-Based Encryption

467

As shown in the construction the simulator’s generation of public parameters

and private keys is identical to that of the actual scheme.

In the case where µ = 1 the adversary gains no information about ν. There-
fore, we have Pr[ν (cid:3)= ν(cid:2)|µ = 1] = 1
2 . Since the simulator guesses µ(cid:2) = 1 when
ν (cid:3)= ν(cid:2), we have Pr[µ(cid:2) = µ|µ = 1] = 1
2 .

If µ = 0 then the adversary sees an encryption of mν. The adversary’s advan-
tage in this situation is (cid:6) by deﬁnition. Therefore, we have Pr[ν = ν(cid:2)|µ = 0] =
2 + (cid:6). Since the simulator guesses µ(cid:2) = 0 when ν = ν(cid:2), we have Pr[µ(cid:2) = µ|µ =
1
0] = 1

2 + (cid:6).

The overall advantage of the simulator in the Decisional MBDH game is
(cid:8)(cid:9)

− 1

2 Pr[µ(cid:2) = µ|µ = 0] + 1

2 Pr[µ(cid:2) = µ|µ = 1] − 1

2 + (cid:6)) + 1

2 = 1

2 = 1

2 ( 1

2 (cid:6).

1
2

1

2

5.1 Chosen-Ciphertext Security

Our security deﬁnitions and proofs have been in the chosen-plaintext model.
Our scheme can be extended to the chosen-ciphertext model by applying the
technique of using simulation-sound NIZK proofs to achieve chosen-ciphertext
security [13]. Alternatively, if we are willing to use random oracles, then the we
can use standard techniques such as the Fujisaki-Okamoto transformation [8].

5.2

Security in Full IBE Model

Suppose all identities are composed of n attributes and we have a universe of
attributes, U. We make the observation [2] that our scheme is secure in the full
model with a factor of

in the reduction.

(cid:5)

(cid:4)
|U |
n

The original IBE scheme of Boneh and Franklin [3] and a later schemes of
Boneh and Boyen [2] and Waters [16] achieve IBE in the full model with non-
exponential reductions. However, all methods achieve this by essentially remov-
ing the relationships between nearby identities. In Fuzzy-IBE it is essential that
there exists a relationship between nearby identities. Therefore, we conjecture
that a scheme that has a non-exponential loss of security in the full model will
require signiﬁcantly diﬀerent methods than those seen in prior work.

6

Large Universe Construction

In the previous construction the size of the public parameters grows linearly with
the number of possible attributes in the universe. We describe a second scheme
which uses all elements of Zp
as the universe, yet the public parameters only
grow linearly in a parameter n, which we ﬁx as the maximum size identity we
can encrypt to.

∗

In addition to decreasing the public parameter size, having a large universe
allows us to apply a collision-resistant hash function H : {0, 1}∗ → Zp
and
use arbitrary strings as attributes. We can now use attributes that were not
necessarily considered during the public key setup. For example, we can add any
veriﬁable attribute, such as “Ran in N.Y. Marathon 2005”, to a user’s private
key.

∗

468

A. Sahai and B. Waters

Our large universe construction is built using similar concepts to the previous
scheme and uses an algebraic technique of Boneh and Boyen [2]. Additionally,
we reduce the security of this scheme to the Decisional BDH problem. We now
describe our construction and give our proof of security.

6.1 Description
Let G1 be bilinear group of prime order p, and let g be a generator of G1. Addi-
tionally, let e : G1 × G1 → G2 denote the bilinear map. We restrict encryption
identities to be of length n for some ﬁxed n.

We deﬁne the Lagrange coeﬃcient ∆i,S for i ∈ Zp and a set, S, of elements

in Zp:

(cid:1)

∆i,S(x) =

x − j
i − j

.

j∈S,j(cid:4)=i
∗

Identities will be sets of n elements of Zp

.1 Alternatively, we can describe an
identity as a collection of n strings of arbitrary length and use a collision resistant
hash function, H, to hash strings into members of Zp
. Our construction follows:

∗

Setup(n, d). First, choose g1 = gy, g2 ∈ G1.

Next, choose t1, . . . , tn+1 uniformly at random from G1. Let N be the set

{1, . . . , n + 1} and we deﬁne a function, T , as:

T (x) = gxn

2

n+1(cid:1)

i=1

∆i,N (x)
i

t

.

We can view T as the function gxn
public key is published as: g1, g2, t1, . . . , tn+1 and the private key is y.

2 gh(x) for some n degree polynomial h. The

Key Generation. To generate a private key for identity ω the following steps are
taken. A d − 1 degree polynomial q is randomly chosen such that q(0) = y. The
private key will consist of two sets. The ﬁrst set, {Di}i∈ω, where the elements
are constructed as

Di = g

q(i)
2 T (i)ri ,

where ri is a random member of Zp deﬁned for all i ∈ ω.

The other set is {di}i∈ω where the elements are constructed as

di = gri.

Encryption. Encryption with the public key ω(cid:2) and message M ∈ G2 proceeds
as follows.

First, a random value s ∈ Zp is chosen. The ciphertext is then published as:
E = (ω(cid:2), E(cid:2) = M e(g1, g2)s, E(cid:2)(cid:2) = gs, {Ei = T (i)s}i∈ω(cid:1)).

1 With some minor modiﬁcations to our scheme, which we omit for simplicity, we can

encrypt to all identities of size ≤ n.

Fuzzy Identity-Based Encryption

469

Decryption. Suppose that a ciphertext, E, is encrypted with a key for identity
ω(cid:2) and we have a key for identity ω, where |ω ∩ ω(cid:2)| ≥ d. Choose an arbitrary
d-element subset, S, of ω ∩ ω(cid:2).

Then, the ciphertext can be decrypted as:
(cid:7)∆i,S (0)

(cid:6)

(cid:1)

M = E(cid:2)

i∈S

e(di, Ei)
e(Di, E(cid:2)(cid:2))
(cid:8)

(cid:1)

(cid:9)∆i,S (0)

(cid:8)

e(g

e(gri , T (i)s)
q(i)
2 T (i)ri , gs)
e(gri , T (i)s)
, gs)e(T (i)ri , gs)
1
e(g, g2)q(i)s∆i,S (0)

q(i)
e(g
2

(cid:9)∆i,S (0)

= M e(g1, g2)s

= M e(g1, g2)s

= M e(g, g2)ys

= M.

i∈S

(cid:1)

i∈S
(cid:1)

i∈S

The last equality is derived from using polynomial interpolation in the expo-
nents. Since, the polynomial sq(x) is of degree d − 1 it can be interpolated using
d points.

Eﬃciency and Key Sizes

6.2
Again, he number of exponentiations in the group G1 to encrypt to an identity
will be linear in the number of elements in the identity’s description. The cost
of decryption will be dominated by 2 · d bilinear map computations.

The key feature of the scheme is that the number of group elements in the
public parameters only grows linearly with, n, the maximum number of at-
tributes that can describe an encryption identity. The number of group elements
that compose a user’s private key grow linearly with the number of attributes as-
sociated with her identity. Finally, the number of group elements in a ciphertext
grows linearly with the size of the identity we are encrypting to.

6.3

Proof of Security

We prove that the security of our scheme in the Selective-ID model reduces to
the hardness of the Decisional BDH assumption.

Theorem 2. If an adversary can break our scheme in the Fuzzy Selective ID
Model, then a simulator can be constructed to play the Decisional BDH game
with a non-negligible advantage.

Proof. Suppose there exists a polynomial-time adversary, A, that can attack our
scheme in the Selective-ID model with advantage (cid:6). We build a simulator B that
can play the Decisional BDH game with advantage (cid:4)
2 .

470

A. Sahai and B. Waters

The simulation proceeds as follows:
We ﬁrst let the challenger set the groups G1 and G2 with an eﬃcient bilinear
map, e and generator g. The challenger ﬂips a fair binary coin µ outside of B’s
view. If µ = 0, the challenger sets (A, B, C, Z) = (ga, gb, gc, e(g, g)abc); otherwise
it sets (A, B, C, Z) = (ga, gb, gc, e(g, g)z) for random a, b, c, z.

Init. B will run A and receive the challenge identity, α, an n element set of
members of Zp.

Setup. The simulator assigns the public parameters g1 = A and g2 = B. It
then chooses a random n degree polynomial f (x) and calculates an n degree
polynomial u(x) such that u(x) = −xn for all x ∈ α and where u(x) (cid:3)= −xn for
some other x. Since −xn and u(x) are two n degree polynomials they will either
agree on at most n points or they are the same polynomial. Our construction
assures that ∀x u(x) = −xn if and only if x ∈ α.

Then, for i from 1 to n + 1 the simulator sets ti = g

gf (i). Note that since
f (x) is a random n degree polynomial all ti will be chosen independently at
in+u(i)
random as in the construction and we implicitly have T (x) = g
2

gf (i).

u(i)
2

Phase 1. A makes requests for private keys where the identity set overlap be-
tween the identities for the requested keys and α is less than d.

Suppose A requests a private key γ. We ﬁrst deﬁne three sets Γ, Γ (cid:2), S in the

following manner:

Γ = γ ∩ α,
Γ (cid:2) be any set such that Γ ⊆ Γ (cid:2) ⊆ γ and |Γ (cid:2)| = d − 1, and
S = Γ (cid:2) ∪ {0}.
Next, we deﬁne the decryption key components Di and di for i ∈ Γ (cid:2) as:

Di = g

λi
2 T (i)ri where ri, λi are chosen randomly in Zp and we let di = gri.

The intuition behind these assignments is that we are implicitly choosing a
random d − 1 degree polynomial q(x) by choosing its value for the d − 1 points
in Γ randomly by setting q(i) = λi in addition to having q(0) = a.

The simulator also needs to calculate the decryption key values for all i ∈
γ − Γ (cid:2). We calculate these points to be consistent with our implicit choice of
q(x). The key components are calculated as:

(cid:1)

Di = (

j∈Γ (cid:1)

(cid:6)

λj ∆j,S (i)
2

g

)

−f (i)
in+u(i)
g
1

in+u(i)
(g
2

gf (i))r(cid:1)

i

(cid:7)∆0,S (i)

and

−1
in+u(i)
di = (g
1

gr(cid:1)

i)∆0,S (i).

The value in +u(i) will be non-zero for all i /∈ α ,which includes all i ∈ γ −Γ (cid:2).

This follows from the our construction of u(x).

Fuzzy Identity-Based Encryption

471

Let ri = (r(cid:2)

i − a

in+u(i) )∆0,S(i) and let q(x) be deﬁned as above. We then have:

(cid:1)

Di = (

λj ∆j,S (i)
2

g

)

(cid:6)

−f (i)
in+u(i)
(g
1

)(g

in+u(i)
2

gf (i))r(cid:1)

i

(cid:7)∆0,S (i)

j∈Γ (cid:1)
(cid:1)

= (

j∈Γ (cid:1)
(cid:1)

= (

j∈Γ (cid:1)
(cid:1)

= (

j∈Γ (cid:1)
(cid:1)

= (

j∈Γ (cid:1)

(cid:2)

(cid:2)

(cid:2)

λj ∆j,S (i)
2

g

)

λj ∆j,S (i)
2

g

)

λj ∆j,S (i)
2

g

)

−af (i)

in+u(i) )(g

(g

in+u(i)
2

gf (i))r(cid:1)

i

(cid:3)∆0,S (i)

(ga

in+u(i)
2 (g
2

gf (i))

−a

in+u(i) )(g

in+u(i)
2

gf (i))r(cid:1)

i

(cid:3)∆0,S (i)

in+u(i)
ga
2 (g
2

r(cid:1)
i− a
gf (i))

in+u(i)

(cid:3)∆0,S (i)

λj ∆j,S (i)
2

a∆0,S (i)
)g
2

g

(T (i))ri

= g

q(i)
2 T (i)ri

Additionally, we have:

−1
in+u(i)
di = (g
1

gr(cid:1)

i)∆0,S (i) = (g

r(cid:1)
i− a

in+u(i) )∆0,S (i) = gri

Therefore, the simulator is able to construct a private key for the identity γ.
Furthermore, the distribution of the private key for γ is identical to that of the
original scheme since our choices of λi induce a random d − 1 degree polynomial
and our construction of the private keys components di and Di.

Challenge. The adversary, A, will submit two challenge messages M1 and M0 to
the simulator. The simulator ﬂips a fair binary coin, ν, and returns an encryption
of Mν. The ciphertext is output as:

E = (α, E(cid:2) = MνZ, E(cid:2)(cid:2) = C, {Ei = C f (i)}i∈α).

If µ = 0, then Z = e(g, g)abc. Then the ciphertext is:

E = (α, E(cid:2) = Mνe(g, g)abc, E(cid:2)(cid:2) = gc, {Ei = (gc)f (i) = T (i)c}i∈α).

This is a valid ciphertext for the message Mν under the identity α.

Otherwise, if µ = 1, then Z = e(g, g)z and E(cid:2) = Mνe(g, g)z. Since z is
random, E(cid:2) will be a random element of G2 from the adversaries view and the
message contains no information about Mν.

472

A. Sahai and B. Waters

Phase 2. The simulator acts exactly as it did in Phase 1.
Guess. A will submit a guess ν(cid:2) of ν. If ν = ν(cid:2) the simulator will output µ(cid:2) = 0
to indicate that it was given a BDH-tuple otherwise it will output µ(cid:2) = 1 to
indicate it was given a random 4-tuple.

As shown in the construction the simulator’s generation of public parameters

and private keys is identical to that of the actual scheme.

In the case where µ = 1 the adversary gains no information about ν. There-
fore, we have Pr[ν (cid:3)= ν(cid:2)|µ = 1] = 1
2 . Since the simulator guesses µ(cid:2) = 1 when
ν (cid:3)= ν(cid:2), we have Pr[µ(cid:2) = µ|µ = 1] = 1
2 .

If µ = 0 then the adversary sees an encryption of Mν. The adversary’s ad-
vantage in this situation is (cid:6) by deﬁnition. Therefore, we have Pr[ν = ν(cid:2)|µ =
2 + (cid:6). Since the simulator guesses µ(cid:2) = 0 when ν = ν(cid:2), we have Pr[µ(cid:2) =
0] = 1
µ|µ = 0] = 1

The overall advantage of the simulator in the Decisional BDH game is 1
2 ( 1

2 Pr[µ(cid:2) = µ|µ = 1] − 1

2 + (cid:6)) + 1

2 = 1

2 = 1

µ|µ = 0] + 1

2 (cid:6).

− 1

1
2

2

2 Pr[µ(cid:2)=
(cid:8)(cid:9)

2 + (cid:6).

7 Conclusions

We introduced the concept of Fuzzy Identity Based Encryption, which allows
for error-tolerance between the identity of a private key and the public key used
to encrypt a ciphertext. We described two practical applications of Fuzzy-IBE
of encryption using biometrics and attribute-based encryption.

We presented our construction of a Fuzzy IBE scheme that uses set overlap
as the distance metric between identities. Finally, we proved our scheme under
the Selective-ID model by reducing it to an assumption that can be viewed as a
modiﬁed version of the Bilinear Decisional Diﬃe-Hellman assumption.

This work motivates a few interesting open problems. The ﬁrst is whether
it is possible to create a Fuzzy IBE scheme where the attributes come from
multiple authorities. While, it is natural for one authority to certify all attributes
that compromise a biometric, in attribute-based encryption systems there will
often not be one party that can act as an authority for all attributes. Also,
a Fuzzy-IBE scheme that hides the public key that was used to encrypt the
ciphertext [1] is intriguing. Our scheme uses set-overlap as a similarity measure
between identities. (We note a Hamming-distance construction can also be built
using our techniques.) An open problem is to build other Fuzzy-IBE schemes
that use diﬀerent distance metrics between identities.

Acknowledgments

We would like to thank Don Coppersmith, Ed Felten and Philippe Golle, Ari
Juels, and the reviewers of Eurocrypt 2005 for providing helpful comments and
suggestions.

Fuzzy Identity-Based Encryption

473

References

1. Mihir Bellare, Alexandra Boldyreva, Anand Desai, and D. Pointcheval. Key-
privacy in public-key encryption. Lecture Notes in Computer Science, 2248, 2001.
2. Dan Boneh and Xavier Boyen. Eﬃcient selective-id secure identity based encryp-
tion without random oracles. In Proceedings of the International Conference on
Advances in Cryptology (EUROCRYPT ’04), Lecture Notes in Computer Science.
Springer Verlag, 2004.

3. Dan Boneh and Matthew K. Franklin. Identity-based encryption from the Weil
pairing. In Proceedings of the 21st Annual International Cryptology Conference on
Advances in Cryptology, pages 213–229. Springer-Verlag, 2001.

4. Xavier Boyen. Reusable cryptographic fuzzy extractors. In ACM Conference on

Computer and Communications Security—CCS 2004, 2004.

5. Ran Canetti, Shai Halevi, and Jonathan Katz. A forward-secure public-key en-

cryption scheme. In Proceedings of Eurocrypt 2003. Springer-Verlag, 2003.

6. G.I. Davida, Y. Frankel, and B.J. Matt. On enabling secure applications through
oﬀ-line biometric identiﬁcation. In IEEE Symposium on Privacy and Security, 1998.
7. Yevgeniy Dodis, Leonid Reyzin, and Adam Smith. Fuzzy extractors: How to gen-
In Proceedings of the
erate string keys from biometrics and other noisy data.
International Conference on Advances in Cryptology (EUROCRYPT ’04), Lecture
Notes in Computer Science. Springer Verlag, 2004.

8. Eiichiro Fujisaki and Tatsuaki Okamoto. Secure integration of asymmetric and sym-
metric encryption schemes. In Proceedings of the 19th Annual International Cryp-
tology Conference on Advances in Cryptology, pages 537–554. Springer-Verlag, 1999.
9. Ari Juels and Martin Wattenberg. A fuzzy commitment scheme. In Proceedings of
the 6th ACM conference on Computer and communications security, pages 28–36.
ACM Press, 1999.

10. Fabian Monrose, Michael K. Reiter, Q. (Peter) Li, Daniel Lopresti, and Chilin Shih.
Towards voice generated cryptographic keys on resource constrained devices. In
Proceedings of the 11th USENIX Security Symposium, 2002.

11. Fabian Monrose, Michael K. Reiter, Q. (Peter) Li, and Susanne Wetzel. Cryp-
tographic key generation from voice. In Proceedings of the IEEE Conference on
Security and Privacy, 2001.

12. Fabian Monrose, Michael K. Reiter, and Susanne Wetzel. Password hardening
based on keystroke dynamics. In Proceedings of the 6th ACM conference on Com-
puter and communications security, pages 73–82. ACM Press, 1999.

13. Amit Sahai. Non-malleable non-interactive zero knowledge and adaptive chosen-
ciphertext security. In In Proceedings of 40 IEEE Symp. on Foundations of Com-
puter Science, 1999.

14. Adi Shamir. How to share a secret. Communications. ACM, 22(11):612–613, 1979.
15. Adi Shamir. Identity-based cryptosystems and signature schemes. In Proceedings
of CRYPTO 84 on Advances in cryptology, pages 47–53. Springer-Verlag New York,
Inc., 1985.

16. Brent Waters. Eﬃcient identity based encryption without random oracles. In To

Appear in Proceedings Eurocrypt 2005, 2005.

17. Danfeng Yao, Nelly Fazio, Yevgeniy Dodis, and Anna Lysyanskaya.

Id-based
encryption for complex hierarchies with applications to forward security and
In ACM Conference on Computer and Communications
broadcast encryption.
Security—CCS 2004, 2004.
