# formation can process a ciphertext to disqualify revoked users from

Dynamic Credentials and Ciphertext Delegation
for Attribute-Based Encryption

Amit Sahai1,(cid:2), Hakan Seyalioglu2,(cid:2)(cid:2), and Brent Waters3,(cid:2)(cid:2)(cid:2)

1 Department of Computer Science, UCLA
2 Department of Mathematics, UCLA
3 Department of Computer Science, University of Texas at Austin

Abstract. Motivated by the question of access control in cloud storage,
we consider the problem using Attribute-Based Encryption (ABE) in
a setting where users’ credentials may change and ciphertexts may be
stored by a third party. Our main result is obtained by pairing two
contributions:

– We ﬁrst ask how a third party who is not trusted with secret key in-
formation can process a ciphertext to disqualify revoked users from
decrypting data encrypted in the past. Our core tool is a new pro-
cedure called ciphertext delegation that allows a ciphertext to be
‘re-encrypted’ to a more restrictive policy using only public infor-
mation.

– Second, we study the problem of revocable attribute-based encryp-
tion. We provide the ﬁrst fully secure construction by modifying an
attribute-based encryption scheme due to Lewko et al. [9] and prove
security in the standard model.

We then combine these two results for a new approach for revocation on
stored data. Our scheme allows a storage server to update stored cipher-
texts to disqualify revoked users from accessing data that was encrypted
before the user’s access was revoked while key update broadcasts can
dynamically revoke selected users.

(cid:2) Research supported in part from a DARPA/ONR PROCEED award, NSF grants
1136174, 1118096, 1065276, 0916574 and 0830803, a Xerox Faculty Research
Award, a Google Faculty Research Award, an equipment grant from Intel, and an
Okawa Foundation Research Grant. This material is based upon work supported
by the Defense Advanced Research Projects Agency through the U.S. Oﬃce of
Naval Research under Contract N00014-11-1-0389. The views expressed are those
of the author and do not reﬂect the oﬃcial policy or position of the Department
of Defense or the U.S. Government.

(cid:2)(cid:2) Research supported by a NSF Graduate Research Fellowship.
(cid:2)(cid:2)(cid:2) Supported by NSF CNS-0915361 and CNS-0952692, AFOSR Grant No: FA9550-
08-1-0352, DARPA through the U.S. Oﬃce of Naval Research under Contract
N00014-11-1-0382, DARPA N11AP20006, Google Faculty Research award, the Al-
fred P. Sloan Fellowship, and Microsoft Faculty Fellowship, and Packard Foun-
dation Fellowship. Any opinions, ﬁndings, and conclusions or recommendations
expressed in this material are those of the author(s) and do not necessarily reﬂect
the views of the Department of Defense or the U.S. Government.

R. Safavi-Naini and R. Canetti (Eds.): CRYPTO 2012, LNCS 7417, pp. 199–217, 2012.
c(cid:2) International Association for Cryptologic Research 2012

200

A. Sahai, H. Seyalioglu, and B. Waters

1

Introduction

The need to store information externally has never been higher: With users
and organizations expecting to access and modify information across multiple
platforms and geographic locations, there are numerous advantages to storing
data in the cloud. However, there is a natural resistance to the idea of handing
over sensitive information to external storage. Since these databases are often
ﬁlled with valuable data, they are high value targets for attackers and security
breaches in such systems are not uncommon, especially by insiders. In addition,
organizations with access to extremely sensitive data might not want to give an
outside server any access to their information at all. Similar problems can easily
arise when dealing with centralized storage within a single organization, where
users in diﬀerent departments have access to varying levels of sensitive data.

A ﬁrst step in addressing this problem of trust is to only store information
in encrypted form. However, data access is not static – as employees are hired,
ﬁred or promoted, it will be necessary to change who can access certain data. A
natural solution to this problem is to have users authenticate their credentials
before giving them access to data; but such an approach requires a great deal
of trust in the server: a malicious party may be able to penetrate the server
and bypass authentication by exploiting software vulnerabilities. A solution that
avoids this problem is to use cryptographically enforced access control such as
attribute-based encryption (ABE) [18]. However, this fails to address the problem
that the credentials of a user may change with time. This problem motivated the
study of revocation [3] where a nightly key update would only allow non-revoked
users to update their keys to decrypt newly encrypted data. Dynamic credentials
in the context of stored data, however, present novel challenges that have not
been considered in previous study on revocation. Take the following example.
A Motivating Story. Consider an employee with access to sensitive docu-
ments necessary for his work1. One day, this employee is terminated and has
his access revoked. Now, this employee with insider knowledge of the organiza-
tion’s systems, and who has retained his old key, may attempt to penetrate the
database server and decrypt all the ﬁles that he once had access to. How can we
deal with this type of attack? At ﬁrst glance, there appears to be an inherent
intractability to this problem. Any encrypted ﬁle that the user could decrypt
with his old key will still be decryptable, after all.

Despite these problems, we believe this situation presents a very real security
threat to the organization and is important to address. One method to han-
dle this problem is to decrypt and re-encrypt all stored data every time some
employee’s credentials are revoked. However, the involvement of secret key in-
formation in this process both makes this process cumbersome and opens up the
overall system to problematic new vulnerabilities. In general, we want to limit
the use of secret key information to only key generation and not to database

1 While gainfully employed, the worker may have incentives to exercise discretion by
only accessing the ﬁles necessary for his work and not download all ﬁles he has access
to. Such discretion may be enforced, for example, through access logs.

Dynamic Credentials and Ciphertext Delegation for ABE

201

upkeep as the database is handling constant two way communication in our
system and is therefore modeled as the most vulnerable party.

We propose a novel method to deal with this problem: We devise a revocable
ABE system where the database, using only publicly available information, can
periodically update the ciphertexts stored on the system, so that as soon as
access is revoked for a user, all stored ﬁles (no matter how old) immediately
become inaccessible to this user after the update process. The database does
not even need to know the identities of users whose access was revoked. We
emphasize that this is a signiﬁcant security improvement over decrypting and
re-encrypting (which cannot be done with only public information) since in our
solution, the database server never needs access to any secret keys. Furthermore,
secret key holders do not have to interact with the database for the purpose of
maintaining access control.

We also note in passing that while re-encrypting each ciphertext after ev-
ery revocation (in a repeated nesting fashion) can also be applied to solve the
problem of access control, this solution is ineﬃcient when a ciphertext needs
to be updated many times. In such a solution, decryption time will increase
linearly and the ciphertext may grow signiﬁcantly upon each invocation (Even
using hybrid encryption, this would add a potentially large ABE header each
time).

Our Results. In this work, we provide the ﬁrst Revocable ABE scheme that
deals with the problem of eﬃciently revoking stored data. This result is obtained
through two main technical contributions:

Revocable Storage Attribute-Based Encryption. We provide ABE
encryption schemes with a new property we call revocable storage. Revocable
storage allows a third party storing ciphertexts to revoke access on previously
encrypted data. Additionally, our scheme satisﬁes strong eﬃciency guarantees
with regard to the lifetime of the database.

We realize revocable storage by introducing a notion of ciphertext delega-
tion. In ABE, ciphertext delegation is the ability to restrict a ciphertext with
access policy P to a more restrictive policy P (cid:3) using only publicly available infor-
mation, but without causing the ciphertext size to increase. We initiate the ﬁrst
systematic study of ciphertext delegation for both Key-Policy ABE (KP-ABE)
and Ciphertext-Policy ABE (CP-ABE) by analyzing the type of delegation pos-
sible in a variety of existing schemes [8,18,19,9].

Protecing Newly Encrypted Data. To utilize revocable storage we need
a method for eﬃciently revoking users’ credentials such that newly encrypted
data will not be decryptable by a user’s key if that user’s access has been revoked.
This topic of revoking credentials was considered by Boldyreva et al. [3] in the
context of Identity-Based Encryption (and to restricted notions of security for
ABE); however was not paired with the revocation of ciphertexts. In addition,
ours is the ﬁrst fully (vs. selectively ) secure system2.

2 A related work [17] proposes a ‘fully secure Revocable ABE scheme’ under a signif-

icantly diﬀerent model than the one presented here.

202

A. Sahai, H. Seyalioglu, and B. Waters

While the Boldyreva et al. system needed to be proven “from scratch”, we
provide a methodology to obtain a simple construction and proof. We propose a
natural modiﬁcation to standard ABE which we call Piecewise Key Generation.
This requirement is similar to the standard ABE requirement but allows for an
adversary to build his key ‘piece by piece’. Many existing proof methods extend
with only minor modiﬁcations to prove piecewise security of existing schemes. We
show that variants of the transformation method of Boldyreva et al. [3] succeed
in converting any ABE scheme with piecewise key generation to a revocable
ABE scheme. We give a modiﬁcation of Lewko et al.’s fully secure ABE scheme
[9] that satisﬁes our requirement and prove its security. Combined with our new
techniques for dealing with revocable storage, this yields our Revocable Storage
KP-ABE and CP-ABE schemes.

Related Work. Originally proposed by Sahai and Waters [18], attribute-based
encryption [8,16,19,9,15] has been an active research area in cryptography in
part since it is a primitive with interesting functional applications [7,3] and can
be implemented eﬃciently [2]. In a key-policy attribute-based encryption (KP-
ABE) scheme every secret key is generated with a policy P and ciphertexts are
generated with a set of attributes U and decryption is only possible if P (U ) =
True. While the problem of delegating a key to a more restrictive key has been
considered [8], it is analyzed only in the context of the scheme proposed in
the paper. The problem of revocation is also a well studied problem, both for
general PKI [11,14,1,12,13,5,6], identity based encryption [3,10] and attribute-
based encryption [17]. At a high level, our revocable storage results can be seen
as taking methods from forward secure encryption [4] which were introduced for
key management and applying them to ciphertext management by noticing that
the key delegation infrastructure can be replicated for the ciphertext through
the delegation mechanism we introduce.

Roadmap. We brieﬂy give an organizational outline to the paper. We begin with
an introduction to preliminary notions and notation including formally deﬁning
attribute-based encryption and revocable ABE in Section 2. In Section 3 we
deﬁne the piecewise key generation requirement that implies a revocable ABE
scheme in a black-box fashion. In Section 4 we deﬁne revocable storage. Cipher-
text delegation is deﬁned and studied in Section 5. We give a technical lemma to
eﬃciently handle time in our ﬁnal construction in Section 6. We combine all our
previously introduced tools to give our main construction of a revocable storage
ABE scheme from an ABE scheme with piecewise key generation and ciphertext
delegation in Section 7. We ﬁnally give a construction of an ABE scheme with
piecewise key generation and ciphertext delegation in Section 8.

2 Preliminaries and Notation

We will assume e : G × G → GT is a non-degenerate bilinear pairing whenever it
is used. We use [i, j] to denote the set of all integers from i to j inclusive or [i] as
shorthand for [1, i]. Throughout this paper, log(x) will denote the logarithm of x
to the base 2. The notation V (T ) for a tree T will denote the set of nodes of this

Dynamic Credentials and Ciphertext Delegation for ABE

203

tree. The notation x ← X for X a randomized algorithm may denote by context
either that x is a possible output of that algorithm with positive probability or
that x is drawn from the distribution X. We now brieﬂy give the syntax for the
two central notions for this chapter.

Attribute-Based Encryption. Attribute-based encryption schemes are gen-
erally divided into two types depending on if the access policy is embedded in
the keys or ciphertexts.

Deﬁnition 1. (Key-Policy ABE) A KP-ABE scheme with attribute set Ω
that supports policies P with message space M is deﬁned by the following poly-
nomial time algorithms:
– Setup(1λ) → (P K, M SK): Setup takes as input the security parameter

and outputs the public key and master secret key.

– KeyGen(M SK, P ) → SKP : Key generation outputs a secret key with

– Encrypt(P K, M, S) → CS: Encrypts a message M ∈ M under the at-

policy P ∈ P.

tribute set S ⊆ Ω.

– Decrypt(SKP , CS) → M : Decryption successfully recovers the encrypted
message if and only if P (S) = 1 (i.e. the attribute set satisﬁes the policy).

The security game requires that an adversary queries keys corresponding to
policies, and in the challenge phase requests the encryption of one of two adap-
tively chosen messages with an attribute set of its choice (generated during the
challenge phase). The adversary succeeds if it correctly outputs the encrypted
message without ever querying a key for a policy that is satisﬁed by the attribute
set of the challenge ciphertext (we defer a formal security guarantee until we also
introduce revocability). In a Ciphertext-Policy ABE (CP-ABE) scheme the
placement of the policy is reversed, the key generation algorithm takes a set of
attributes as input while encryption takes a policy. In these conference proceed-
ings, we only detail the KP-ABE version of our results and delay the deﬁnition
of revocable storage CP-ABE and our construction to the full version.

Revocable Attribute-Based Encryption. A revocable attribute-based en-
cryption scheme [3] has the added functionality that a user may be placed on
a revocation list that will make him unable to decrypt any message encrypted
after he was revoked. Such a scheme has a periodic broadcast by a trusted key
generation authority that allows the un-revoked users to update their keys and
continue decryption. In such a scheme we assume that the total number of users
and the number of key updates the scheme can survive are both very large and
therefore the scheme’s parameters should only depend polylogarithmically on
the total number of non-revoked users and time bound. As in previous work, we
will assume the key generation procedure is stateful for these constructions (it
can store information used to create other keys in internal state denoted by σ).

Deﬁnition 2. (Revocable KP-ABE) A Revocable KP-ABE scheme with at-
tribute set Ω that supports policies P with message space M, time bound T and
identity length I consists of the following algorithms:

204

A. Sahai, H. Seyalioglu, and B. Waters

– Setup(1λ) → (P K, M SK, σ): Setup takes as input the security parameter

and outputs the public key, master secret key and initializes σ = ∅.

– KeyGen(M SK, P, ID, σ) → (SKP,ID, σ): Key generation outputs a secret
key with policy P ∈ P for the user ID ∈ {0, 1}I and updates the state σ.
– Encrypt(P K, M, S, t) → CS,t: Encrypts M ∈ M with attribute set S ⊆ Ω

at time t ≤ T .

– KeyUpdate(M SK, rl, t, σ) → (Kt, σ): The update phase takes as input
a revocation list rl (a set of strings in {0, 1}I) and the master secret key,
outputs the key update information for time t and updates the state σ.
– Decrypt(SKP,ID, Kt(cid:2), CS,t) → M : Decryption successfully recovers the
encrypted message if and only if P (S) = 1, t(cid:3) ≥ t and ID was not revoked
at time t (it was not present on rl when Kt(cid:2) was generated).

Security Game Oracles. Deﬁne the following oracles to use in the security
game. These oracles are given access to (P K, M SK, σ) that are generated at the
beginning of the security game, and may have been modiﬁed since, at the time
of the oracle’s invocation.
1. The Secret Key Generation oracle SK(·, ·) takes as input (P, ID) and returns

SKP,ID generated from: (SKP,ID, σ) ← KeyGen(M SK, P, ID, σ).

2. The Key Update Generation oracle K(·, ·) takes as input t and a revocation
list rl and returns Kt generated from: (Kt, σ) ← KeyUpdate(M SK, t, rl, σ).

Note that for both oracles σ is not sent to the adversary but is used to update
the current σ value of the scheme. For a p.p.t. adversary A deﬁne the following
experiment (some additional constraints on the adversary’s actions will be enu-
merated after the experiment’s deﬁnition). We use the term challenger for an
internal agent in the security game who participates in the experiment.

RKP-SecurityA(1λ):

1. The challenger runs Setup(1λ) → (P K, M SK, σ) and sends P K to

A;

2. A is given oracle access to SK(·, ·), K(·, ·) until it signals the query

phase is over;

3. After the query phase, A returns (M0, M1, S∗, t∗) to the challenger;
4. The challenger picks b a random bit and returns to A:

CS∗,t∗ ← Encrypt(P K, Mb, S∗, t∗);

5. A is once again given oracle access to the two oracles;
6. A returns a bit b(cid:3). The experiment returns 1 if and only if b(cid:3) = b
and the conditions below concerning A’s query history are satisﬁed.

The conditions placed on the adversary’s queries are as follows: For any query,
SK(P, ID) such that P (S∗) = 1, ID ∈ rl for every query K(t, rl) with t ≥ t∗.

Dynamic Credentials and Ciphertext Delegation for ABE

205

Informally this corresponds to the fact that every user with suﬃcient credentials
to decrypt the challenge ciphertext should be revoked by time t∗ for the message
to remain hidden.

Deﬁnition 3. A Revocable KP-ABE scheme is secure if for any polynomial time
adversary A the advantage of this adversary in the RKP-Security game:

(cid:2)

2 Pr

RKP-SecurityA(1λ) = 1

(cid:3)

− 1

is negligible in λ.

3 Revocable Attribute-Based Encryption

The Revocable ABE and IBE constructions given by Boldyreva et al. [3] are built
from an underlying ABE scheme through a new transformation they introduce.
However, security of the underlying ABE scheme does not imply security of the
transformation, and their resulting scheme was proven secure (in the ABE case,
in the restricted selective security model) from scratch. In this work we aim to
both extend and simplify previous work by investigating the additional proper-
ties an ABE scheme needs to satisfy to imply a Revocable ABE scheme following
their transformation. Using our result, we modify the fully secure scheme due
to Lewko et al. [9] to satisfy our requirement in both the KP-ABE and CP-
ABE setting. This yields the ﬁrst fully secure Revocable KP-ABE and CP-ABE
schemes.

The Requirement: Piecewise Key Generation. We ﬁnd that the neces-
sary condition an ABE scheme should satisfy in order to imply a revocable ABE
scheme is that key generation can be done in a dual componentwise fashion. In
the KP-ABE setting keys will have two separate policies P0 and P1 such that de-
cryption succeeds for an encryption with attribute set S if and only if P0(S) = 1
and P1(S) = 1. The adversary in the security game is allowed to query these
components separately with access to two oracles KeyGen0 and KeyGen1 which
take as input a policy and an identiﬁer U such that a key KeyGen0(M SK, P0, U )
and KeyGen1(M SK, P1, U (cid:3)) can only be combined if U = U (cid:3) (in our applica-
tions this U value will be related to, but will not exactly be a user’s identity.
For this reason, we switch notation from identities ID to identiﬁers U at this
point).

This security deﬁnition is stronger than the standard ABE deﬁnition because
these components may be queried in an adaptive manner, allowing the adversary
to build his key piece by piece. Note the actual notation we use in our scheme is
slightly diﬀerent than the way it is presented above. For the rest of this section
we will assume key generation is allowed to be stateful (as captured with σ in
the Revocable ABE deﬁnition) but will omit the state being updated as part
of the syntax of the key generation algorithm from this point on for notational
simplicity.

206

A. Sahai, H. Seyalioglu, and B. Waters

Deﬁnition 4. (Piecewise Key Generation)A KP-ABE scheme is said to
have piecewise key generation with attribute set Ω supporting policies in P, mes-
sage space M and identiﬁer length I if key generation and encryption are modi-
ﬁed to the following syntax:

KeyGen takes as input the master key M SK, a bit b a policy P ∈ P and an
identiﬁer U ∈ {0, 1}I:
– KeyGen(M SK, b, P, U ) → K (b)
P,U .

Decrypt takes two outputs of KeyGen as the key input instead of one:

– Decrypt(CS, K0, K1) → M.

We now deﬁne correctness of the scheme:

Deﬁnition 5. (Correctness) A KP-ABE scheme with piecewise key genera-
tion is correct if for any S ⊆ Ω and:

– (P K, M SK) ← Setup(1λ),
– CS ← Encrypt(P K, M, S),
– P0, P1 ∈ P such that P0(S) = P1(S) = 1:

If KeyGen(M SK, 0, P0, U ) → K (0)

P0,U , KeyGen(M SK, 1, P1, U ) → K (1)

P1,U , then,

Decrypt(CS, K (0)

P0,U , K (1)

P1,U ) = M.

The deﬁnition for security for a scheme with piecewise key generation is now as
one would expect: Unless the adversary has queried a single identiﬁer U to

KeyGen(M SK, 0, P0, U ) and KeyGen(M SK, 1, P1, U )

such that P0(S) = P1(S) = 1, he should not be able to distinguish which mes-
sage has been encrypted. We formalize this through the following game:

Piecewise KPABE SecurityA(1λ):

1. The challenger runs Setup(1λ) → (P K, M SK) and sends P K to A;
2. A makes queries of the type (b, P, U ) for b ∈ {0, 1}, P ∈ P and
U ∈ {0, 1}I. The challenger runs KeyGen(M SK, b, P, U ) and returns
the key to A;

3. A signals the query phase is over and returns (M0, M1, S∗);
4. Challenger picks b a random bit, sends Encrypt(P K, Mb, S∗) to A;
5. A has another query phase as previously;
6. A sends a bit b(cid:3) to the challenger;
7. If

for any U , A has queried KeyGen(M SK, 0, P0, U ) and

KeyGen(M SK, 1, P1, U ) such that P0(S∗) = P1(S∗) = 1 return 0;

8. If b(cid:3) = b return 1, otherwise return 0.

Dynamic Credentials and Ciphertext Delegation for ABE

207

Deﬁnition 6. A KP-ABE scheme with piecewise key generation is secure if
for any polynomial time adversary A the advantage of this adversary in the
Piecewise KPABE Security game:
(cid:2)
2 Pr

Piecewise KPABE SecurityA(1λ) = 1

− 1

(cid:3)

is negligible in λ.

3.1 Revocability from Piecewise KP-ABE

To apply our results to revocability we will need to make a requirement on
exactly what types of policies we are assuming our piecewise KP-ABE scheme
can support. Since our ultimate goal is to apply our result to the construction
of [9], we will state our result if the KP-ABE scheme supports access policy
formatted as LSSS matrices (as in [9]).

LSSS Matrices. We begin with a brief overview of LSSS matrices. A LSSS
(linear secret sharing scheme) policy is of the type (A, ρ) where A is an n × l
matrix over the base ﬁeld F (whose dimensions may be chosen at the time of
encryption) and ρ is a map from [n] to Ω, the universe of attributes in the scheme.
A policy (A, ρ) satisﬁes an attribute set S ⊆ Ω if and only if 1 = (1, 0, 0, . . . , 0) ∈
Fl is contained in SpanF(Ai : ρ(i) ∈ S) where Ai is the ith row of A. An LSSS
policy (A, ρ) is called injective if ρ is injective. We now state our result on a
black-box reduction between KP-ABE schemes with piecewise key generation
supporting LSSS policies to Revocable KP-ABE supporting LSSS policies.

Theorem 1. Let E be a KP-ABE scheme with piecewise key generation sup-
porting injective LSSS matrices with attribute set of size ω. Then there exists
a Revocable KP-ABE scheme F supporting injective LSSS matrices with time
bound T with an attribute set of size ω − 2 log(T ).

In Section 7 we prove a stronger statement: In language that will be intro-
duced shortly, we will prove that a KP-ABE scheme with piecewise key gen-
eration and cipertext delegation implies a Revocable-Storage KP-ABE scheme.
The construction presented in Section 5 when the underlying scheme does not
have ciphertext delegation fulﬁlls the requirement of being a Revocable KP-ABE
scheme and therefore we defer the construction to that section. In Section 8 we
give a modiﬁcation of the fully secure ABE scheme due to Lewko et al. [9] that
has piecewise key generation.

4 Revocable-Storage Attribute Based Encryption

Motivated by settings in which a third party is managing access on encrypted
data, we now present a new direction for revocability. We call the property we
achieve revocable storage - the ability for a ciphertext to be updated using only
the public key so that revoked users can no longer decrypt the refreshed cipher-
text. This is an additional functionality that is added onto standard revocability,

208

A. Sahai, H. Seyalioglu, and B. Waters

allowing an untrusted third party storing ciphertexts to update them in a way
to make revoked users unable to decrypt messages they were once authorized to
access. This can be thought of as an adaptation of forward security [4] which is
used to manage keys, to managing ciphertexts.

Deﬁnition 7. (Revocable Storage) A Revocable KP-ABE scheme has Revo-
cable Storage if it has the following additional algorithm:

– CTUpdate(CS,t, P K) → CS,t+1: Ciphertext updating transforms a cipher-
text encrypted at time t to an independent encryption of the same message
under the same set S at time t + 1.

Formally, for any attribute set S ⊂ Ω, time t ∈ [T − 1] and message M ∈ M, if
P K and C are such that KeyGen(1λ) → (M SK, P K) and Encrypt(P K, M, S, t) →
C then: Encrypt(P K, M, S, t + 1) ≡ CTUpdate(C, P K), where ≡ denotes equality
in distribution.

Note that this is a very strong distributional requirement as we are insisting
that starting from any ciphertext allows complete resampling from the output
of the encryption algorithm. This strong requirement is motivated further in the
following section.

We will call a Revocable KP-ABE scheme with Revocable Storage, a Revoca-
ble Storage KP-ABE scheme for brevity. Notice that the above procedure allows
us to accomplish our motivating applications; it allows a third party storing
ciphertexts to update the ciphertexts after revocation has been done at time
t so that only the non-revoked users can continue decrypting. We will impose
the restriction that all parameters should only depend polylogarithmically on
T , the upper bound for the time component and n, the total number of users
in the scheme. It is worth observing that there are trivial ineﬃcient ways to
satisfy this requirement assuming a standard KP-ABE scheme (i.e. by having
CS,t = {Encrypt(P K, M, S, t(cid:3)) : t(cid:3) ≥ t} and having the update procedure simply
delete the lowest indexed ciphertext) that depend polynomially on T .

5 Ciphertext Delegation

Revocable storage centers around allowing an untrusted third party to manage
access on ciphertexts by incrementing the time component. To accomplish this,
we need a process by which a ciphertext can be made harder to decrypt using
only public operations in a more eﬃcient way than simply re-encrypting under
the more restrictive policy.

We call this problem ciphertext delegation - where a user who has access to
only the ciphertext and public key may process this information into a completely
new encryption under a more restrictive access policy. We consider this problem
for attribute based encryption and show a simple method to classify delegation
made possible in existing ABE schemes. We say that a ciphertext with a given
access policy can be delegated to a more restrictive policy if there is a procedure
that given any valid encryption of a message under the ﬁrst policy produces a

Dynamic Credentials and Ciphertext Delegation for ABE

209

independent and uniformly chosen encryption of the same message under the
new access policy. Note delegation is required to produce a new encryption of
the same message that is independent of the randomness and access policy of the
original ciphertext being delegated from. This requirement is crucial if multiple
delegations from the same base ciphertext are ever used in a scheme. Without this
guarantee, multiple delegations may have correlated randomness and the security
of the underlying scheme would not imply any security in these applications.

5.1 KP-ABE Ciphertext Delegation

For monotone access policies (as are generally considered in the literature [8,9,18]),
the natural way to restrict access is by removing attributes from the cipher-
text’s attribute set. Note that for non-monotone access policies, delegation is not
achievable without severely limiting the key policies permitted as any change in
attribute set will make the ciphertext decryptable to certain simple policies not
previously authorized, implying that delegation would violate security if these
policies are supported.

Deﬁnition 8. (KP Delegation) A KP-ABE scheme E with message space
M and attribute space Ω is said to have ciphertext delegation if there is an
algorithm Delegate with the following guarantee: For any S(cid:3) ⊆ S ⊆ Ω and any
(P K, M SK) ← E.Setup(1λ), M ∈ M and CS ← E.Encrypt(P K, M, S):

E.Delegate(P K, CS, S(cid:3)) ≡ E.Encrypt(P K, M, S(cid:3)).

We show brieﬂy how delegation is possible in the KP-ABE scheme due to Goyal
et al. [8] as the delegation procedures in the other listed schemes follow similarly.
In this scheme, a ciphertext CS with attribute set S is encrypted as:

CS = (S, M Y s, {T s

i : i ∈ S})

where s is chosen uniformly in Zp and {Ti : i ∈ S}, Y are part of the public
key. To delegate this to an encryption under attribute set S(cid:3) ⊆ S, we ﬁrst
: i ∈ S(cid:3)}) by replacing S with S(cid:3)
modify the ciphertext to be (S(cid:3), M Y s, {T s
i
and deleting elements in the third component. While this is a valid ciphertext
under attribute set S(cid:3) notice that it is not a valid delegation since we require the
delegated ciphertext to be a completely independent encryption. By generating
Y s(cid:2)
: i ∈ S(cid:3)} with s(cid:3) uniformly chosen from Zp, the ciphertext can be
modiﬁed to (S(cid:3), M Y s+s(cid:2)
: i ∈ S(cid:3)}) which is a fresh uniform encryption
of M with attribute set S(cid:3). A similar simple analysis also holds for [9,18] which
allows us to conclude:

, {T s+s(cid:2)

, {T s(cid:2)
i

i

Theorem 2. The KP-ABE schemes in [8,9,18] have ciphertext delegation.

In the full version of this paper we also give full delegation procedures for a
variety of existing CP-ABE schemes whose access structures are either built
on threshold trees [18,2] or LSSS matrices [19,9]. For this analysis we deﬁne

210

A. Sahai, H. Seyalioglu, and B. Waters

certain operations that we call elementary ciphertext manipulations that can be
performed on ciphertexts which all the schemes we mentioned above allow and
show how any CP-ABE scheme that allows elementary ciphertext manipulations
actually allows robust delegation operations on the underlying ciphertext. We
cite one of our results which follows as a special case of our more general analysis.
A formal deﬁnition of threshold trees is present either in the full version of this
paper or in either of the cited works3.

Theorem 3. The CP-ABE schemes [18,2]) allow the following delegation: A
ciphertext CT encrypted under threshold tree T can be delegated to a ciphertext
CT (cid:2) if T (cid:3) can be derived from T by any sequence of the following operations:

1. Inserting a node x along an edge with threshold nx = 1 (In other words,

splitting an edge into two, connected by a node x).

2. Increasing a threshold nx → nx + 1 while optionally adding another descen-

dent leaf y to x assigned to an arbitrary attribute.

3. Deleting a subtree.

6 Managing the Time Structure Eﬃciently

In this section we will give the main technical lemma needed to achieve eﬃcient
delegation. We use a binary tree Q of depth log(T ) = r (from now on we will
assume T is a perfect power of 2 for notational convenience, if not then the r will
just be taken to log(T ) rounded up to the next integer), in a method similar to
that used by Canetti et al. [4] in the context of forward secure encryption. Nodes
of this tree will correspond to diﬀerent attribute sets, while a single encryption of
the delegatable scheme, interestingly, will be comprised of multiple encryptions
from the underlying KP-ABE scheme, each one corresponding to an attribute set
from a diﬀerent node of the tree. While only one of these ciphertext components
may be necessary for a secret key holder to decrypt, the ciphertexts include
multiple components for delegation purposes.
Labeling Nodes of the Tree. Associate with each leaf of Q a string corre-
sponding to its path from the root with 0’s denoting that the path traverses the
left child of the previous node and 1’s indicating traversing through the right
child. As an example, the string 0r corresponds to the leftmost leaf of the tree
while 0r−1 ◦ 1 corresponds to its right sibling. Associate non-leaf nodes to strings
by the path from the root by using ∗ values to pad the string to r bits. For
example, the root node will be referred to by the string ∗r while 0 ◦ ∗r−1 refers

3 Informally, a threshold tree is an access structure represented by a tree where leaves
are labeled with attributes and each internal node is labeled with an integer thresh-
old. To see if the tree evaluates to true on a set of attributes, ﬁrst the leaves corre-
sponding to these attributes are labeled true and all others are labeled false. Then an
internal node on the second level is labeled true only if a number of its descendents
equal to or exceeding its threshold are labeled true. After this process is recursed
through all of the tree, if the root evaluates to true, the threshold tree is satisﬁed.

Dynamic Credentials and Ciphertext Delegation for ABE

211

to its left child. The string associated with a node v will be labeled b(v). We
refer to the node associated with a string x as vx; notice this gives a bijection
between the time components t ∈ {0, 1}r, and the leaves of the tree Q.

Managing the access structure will require associating each time t ∈ [T ] with
a set of nodes in the tree through a process we describe below. The following
theorem will be the main method through which we will handle the time compo-
nent of our ﬁnal revocable storage construction. This theorem is also implicit in
the work of [4] but we provide a proof in the full version for containment. For the
theorem statement we will replace the time bound T with q to avoid confusing it
with the trees, that will be called T . The value r is now log(q). Below the term
‘eﬃciently computable’ means in time linear in r.
Theorem 4. There are (eﬃciently computable) subsets of V (Q) (the node set
of Q where Q is a tree of depth r), {Ti : i ∈ [q]} such that for all t ∈ {0, 1}r:
– Property 1. Tt contains an ancestor of vt(cid:2) if and only if t ≤ t(cid:3);
– Property 2. If u ∈ Tt+1 then there is an ancestor of u in Tt;
– Property 3. |Tt| ≤ r.

We ﬁrst give an informal intuition of how this sequence of trees will be used in
the scheme. A secret key for time t will be associated with the leaf vt of Q while
a ciphertext at time t(cid:3) will be associated with the set of nodes Tt(cid:2) . A key for
time t will succeed in decryption (by using the underlying KP-ABE scheme) if
and only if vt is a descendant of some node of the ciphertext (Property 1. above
will then imply that a key at time t will only succeed in decrypting ciphertexts
from earlier times).

Additionally, in our implementation delegation will be possible by traversing
down the tree - a ciphertext associated with a set of nodes will be delegatable
to a ciphertext associated with another set if and only if for every node in the
target set (for the ciphertext being delegated to), one of its ancestors is in the
ﬁrst set (the set associated with the ciphertext being delegated from). Property
2. allows us to update ciphertexts. Property 3. guarantees that this process can
be done eﬃciently.

7 Revocable Storage KP-ABE

By combining the method above for achieving linear delegation with our fully
secure KP-ABE scheme with piecewise key generation and ciphertext delegation
(given in Section 8), we will now show the following theorem. We defer the
construction of our KP-ABE scheme with the required guarantees until after this
section as the speciﬁc construction and security proof is involved and unnecessary
for understanding the connection between piecewise key generation, delegation
and revocable storage.
Theorem 5. Let E be KP-ABE scheme with ciphertext delegation and piecewise
key generation that supports injective LSSS matrices with attribute set size ω.
Then there exists a Revocable Storage KP-ABE scheme F that supports injective
LSSS matrices with time bound T with attribute set size ω − 2 log(T ).

212

A. Sahai, H. Seyalioglu, and B. Waters

To prove the above theorem, we will use a second tree U for revocation manage-
ment (as in [3]) with the identities {0, 1}I labeling the leaves. For a set of leaves
V , the function U(V ) returns a (deterministically chosen) collection of nodes of
U such that some ancestor of a leaf v is included in U(V ) if and only if v (cid:13)∈ V .
That such a function exists and can be computed in polynomial time in the size
of V and I is shown in [3]. Deﬁne Path(ID) for a string ID (where the name of
the node identiﬁes the path from the root to this node, as in Section 6) as the
set of nodes from the root of U to the leaf vID (including the root and leaf).

We separate the attribute set of E, reserving some attributes to only be used
to manage the time component. Write the attribute set of E as Ω(cid:3) ∪ Ω where
|Ω(cid:3)| = 2 log(T ) and label the components of Ω(cid:3) as:

Ω(cid:3) = {ωi,b : i ∈ [log(T )], b ∈ {0, 1}}

and for each node y deﬁne (where the string b(y) is comprised of 0, 1 and ∗’s
deﬁned in Section 6 corresponding to the path from the root to this node with
∗’s padding the string to length log(T )) the set sy as follows. For all i ∈ [log(T )]:

– If b(y)[i] = 0, ωi,0 ∈ sy and if b(y)[i] = 1, ωi,1 ∈ sy,
– If b(y)[i] = ∗, then ωi,0 and ωi,1 are both included in sy.

we will shortly explain the signiﬁcance of deﬁning this set. Next let Pt be the
policy deﬁned by:

Pt(S) = 1 if and only if ωi,t[i] ∈ S ∀ i ∈ [log(T )]
where t[i] is the ith bit of t. The important observation about Pt and sy is that
Pt(sy) = 1 if and only if y is an ancestor of the leaf corresponding to t and that
injective LSSS matrices suﬃce to express the policies Pt. The encryption and key
generation procedures of F operate over Ω (which removes 2 log(T ) attributes
from the scheme). We now describe how to construct our Revocable Storage
KP-ABE scheme F from E deﬁned above. We use Tt as deﬁned in Theorem 4.

– Setup(1λ) : Return E. Setup(1λ) = (P K, M SK)
– KeyGen(M SK, P, ID): For all x ∈ Path(ID) set

SK (0)

P,x = E.KeyGen(M SK, 0, P, x).

Return:

P,x : x ∈ Path(ID)}.
– Encrypt(P K, M, S, t) where S ⊆ Ω: For all x ∈ Tt set:

P,ID = {SK (0)

SK (0)

CS,x = E.Encrypt(P K, M, S ∪ sx).

Return:

CS,t = {CS,x : x ∈ Tt}.

Dynamic Credentials and Ciphertext Delegation for ABE

213

– KeyUpdate(M SK, rl, t): For all x ∈ U(rl) set:

SK (1)

Pt,x = E. KeyGen(M SK, 1, Pt, x).

Return:

Kt = {SK (1)

Pt,x : x ∈ U(rl)}.

– Decrypt(SKP,ID, Kt(cid:2), CS,t): If ID (cid:13)∈ rl when Kt(cid:2) was generated, there is
some x ∈ U(rl) ∩ Path(ID) (by the deﬁnition of U(V )). For this x there is:

SK (0)

P,x ∈ SKP,ID and SK (1)

Pt(cid:2) ,x ∈ Kt(cid:2).

Additionally, if t(cid:3) ≥ t there is some y ∈ Tt such that y is an ancestor of the
leaf vt(cid:2), which implies Pt(cid:2) (sy) = 1. For this y, take CS,y ∈ CS,t and return:

E.Decrypt(SK (0)

P,x, SK (1)

Pt(cid:2) ,x, CS,y).

If P (S) = 1 then P (S ∪ sy) = Pt(cid:2) (S ∪ sy) = 1 implying decryption succeeds.
– CTUpdate(P K, CS,t): For all x ∈ Tt+1 ﬁnd y ∈ Tt such that y is an ancestor

of x. Then there is a CS,y component in CS,t. For all such x set:

CS,x = E.Delegate(P K, CS,y, S ∪ sx)

Which is possible since y being an ancestor of x implies sx ⊂ sy. Return:

CS,t+1 = {CS,x : x ∈ Tt+1}

We now describe how security of the underlying E implies security of F in the
Revocable KP-ABE security game. That CTUpdate is correct can be observed
simply and it therefore only remains to argue that the above is a secure Revocable
KP-ABE scheme.
Proof of RKP-ABE Security. Let A be such that RKP-SecurityA is non-
negligible, we will construct an A(cid:3) such that Piecewise KP-ABEA(cid:2)
is non-
negligible. We will modify the Piecewise security game slightly and give an A(cid:3)
with non-negligible advantage when instead of a single challenge query, the adver-
2 , . . . , S∗
sary gives a pair of messages (M0, M1) as well as a tuple of sets (S∗
ρ)
and is returned the tuple: {Encrypt(P K, Mb, S∗
i ) : i ∈ [ρ]} by the challenger
with the restriction that all S∗
i obey the restriction placed on S∗ in the standard
game. This implies security in the standard Piecewise KP-ABE security game
by a standard hybrid argument.

1 , S∗

A(cid:3) begins by initializing the Piecewise KP-ABE security game and forward-
ing P K to A. To respond to an SK(P, ID) query A(cid:3) sends a query (0, P, x) to
its key generation oracle for all x ∈ Path(ID) which drawn from the same dis-
tribution as the construction above. Similarly, for all queries K(t, rl), A(cid:3) sends
a query (1, Pt, x) for all x ∈ U(rl) to its key generation oracle to simulate the
key update information.

When A makes a challenge query (M0, M1, S∗, t∗) in order the simulate this,
A(cid:3) in the modiﬁed game we described above will send as its challenge query

214

A. Sahai, H. Seyalioglu, and B. Waters

(M0, M1) and the tuple S∗ ∪ sx for al x ∈ Tt∗ . Notice that by responding to the
queries in this fashion we have perfectly simulated the expected distribution for
A. It remains only to show that as long as A does not submit an invalid query
that causes the experiment to automatically output 0 our A(cid:3) has not submitted
an invalid query to the Piecewise KP-ABE oracle in the modiﬁed game.

Take any S∗ ∪ sx in the challenge query that A(cid:3) makes as described above.
Take any y ∈ U we now claim that either for either b = 0 or b = 1 all queries of
the type (b, P, y) that A(cid:3) makes while simulating the queries of A, P (S∗∪sx) = 0.
First consider the case where for some descendent leaf ID of y (which is a I
bit string) that A makes a query to SK(P, ID) with P (S∗) = 1. In this case by
the guarantee on the queries of A for all K(t, rl) queries with t ≥ t∗, ID ∈ rl.
This implies that for all queries of the type (1, Pt, z) that A(cid:3) makes, either t < t∗
(in which case Pt(S∗ ∪ sx) = 0 since Pt does not depend on S∗ and Pt(sx) = 0
since x is not an ancestor of t because x ∈ Tt∗ ) or ID ∈ rl which implies no
ancestor of ID is contained in U(rl) and therefore, z is not an ancestor of ID
and therefore z (cid:13)= y. So we have established that in this case, all (1, P, y) queries
have the property that P (S∗ ∪ sx) = 0 as desired.

Next, consider the case where A does not make a query to a descendent
leaf ID of y with SK(P, ID) = 1. Then, in simulating A(cid:3) only makes (0, P, y)
queries where P (S∗) = 0 which implies P (S∗ ∪ sx) = 0 (since the policies for
the Revocable scheme are only over Ω). This shows the desired statement in
both cases, proving the theorem. Using the construction given in Section 8 we
conclude:

Theorem 6. Under Assumptions 1. 2. and 3. (deﬁned below), when E is set
to be the scheme given in Section 8 the above F is a secure Revocable Storage
KP-ABE scheme supporting injective LSSS Matrices.

8 Piecewise KP-ABE Construction

We now introduce the assumptions we will be using to build our scheme. These
are the same assumptions from the fully secure ABE construction due to Lewko
et al. [9]:
Assumption 1.Let G be a cyclic group of size N = p1p2p3 with bilinear map
e selected according to the group generator G(1λ). Consider the event that we
generate g ← Gp1, X3 ← Gp3, T1 ← Gp1,p2, T2 ← Gp1 uniformly at random.
Assumption 1. states that for any probabilistic polynomial time A:

| Pr[A(G, g, X3, T1) = 0] − Pr[A(G, g, X3, T2) = 0]

is negligible in λ.
Assumption 2. Let G be a cyclic group of size N = p1p2p3 with bilinear map
e selected according to the group generator G(1λ). Consider the event that we
generate g, X1 ← Gp1 , X2, Y2 ← Gp2, X3, Y3 ← Gp3 , T1 ← G and T2 ← Gp1p3
uniformly at random. Assumption 2. states that for any probabilistic polynomial
time A (if we let D = (G, g, X1X2, X3, Y2Y3):

Dynamic Credentials and Ciphertext Delegation for ABE

215

| Pr[A(D, T1) = 0] − Pr[A(D, T2) = 0]|

is negligible in λ.
Assumption 3. Let G be a cyclic group of size N = p1p2p3 with bilinear
map e selected according to the group generator G(1λ) with target group GT .
Consider the event that we generate g ← G, α, s ← ZN , X2, Y2, Z2 ← Gp2 ,
X3 ← Gp3 uniformly at random. Finally select T1 = e(g, g)αs and T2 ← GT .
Assumption 3. states that for any probabilistic polynomial time A, if we let D
denote D = (G, GT , N, g, gαX2, X3, gsY2, Z2), then:

| Pr[A(D, T1) = 0] − Pr[A(D, T2) = 0]|

is negligible in λ.
We now provide the construction that fulﬁls the requirements put forth in the
body of the paper. We prove this theorem in the full version of this paper.

Theorem 7. The KP-ABE scheme given below has piecewise key generation,
supports LSSS policies and has ciphertext delegation if Assumptions 1, 2, 3. hold.

Since G is cyclic, it has unique subgroups of size p1, p2 and p3 which we call
Gp1, Gp2 and Gp3 respectively. We let the vector 1 stand as shorthand for 1 ◦
0 ◦ 0 . . . 0 when the dimension is speciﬁed by context. Below we will give the
decryption algorithm the public key as input, which was not part of our original
deﬁnition, but can be easily adapted to our deﬁnition by including the public
key as part of the secret key.

Setup(1λ) → (P K, M SK): Choose a bilinear group of order N = p1p2p3
(three distinct primes) according to G(1λ). Then choose α ← ZN and g ← Gp1
uniformly. For each i ∈ Ω, si ← ZN uniformly at random. Pick X3 ∈ Gp3
uniformly with X3 (cid:13)= 1 and set:

P K = (N, g, e(g, g)α, X3, Ti = gsi for all i ∈ Ω)

, M SK = (α, P K).

KeyGen(M SK, b, (A, ρ), U, P K). If αU has not been generated yet, generate
it and store it. For each row Ai of A choose a uniform ri ← ZN and Wi, Vi ∈ Gp3 .
If b = 0 let u be a random l dimensional vector over ZN such that 1 · u = αU
otherwise, sample it subject to the restriction that 1 · u = α − αU . For all i ∈ [n]
set:

K (1)

i = gAi·uT ri

ρ(i)Wi

, K (2)

i = griVi

and return SK (b)

U,(A,ρ) = {K (1)

i

, K (2)
i

: i ∈ [n]}.

Encrypt(P K, M, S). Choose s ← ZN at random. Return:

CTS = (C = M e(g, g)αs, C0 = gs, (Ci = T s

i : i ∈ S)) .
(cid:4)

Decrypt(CTS, SK (0)

U,(A,ρ), SK (1)

U,(B,β), P K). Take ωi with

i ωiAi = 1.

Label the components of SK (0)

U,(A,ρ) as K (1)

i

, K (2)
i

for i ∈ [n] and set:

216

A. Sahai, H. Seyalioglu, and B. Waters

(cid:5)

ρ(i)∈S

e(C0, K (1)
e(Cρ(i), K (2)

)ωi
)ωi

i

i

(cid:5)

=

ρ(i)∈S

e(g, g)sωiAi·ue(g, T sriωi
ρ(i) )
e(g, Tρ(i))sriωi

= e(g, g)sαU

And using the identical procedure with SK (1)
ing recovery of e(g, g)sα and M as C/e(g, g)sα.

U,(B,β) recovers e(g, g)s(α−αU ) allow-

Acknowledgements. We gratefully thank Thomas King and Daniel Manchala
of Xerox for stimulating discussions regarding ABE with dynamic credentials. In
particular, Thomas King and Daniel Manchala suggested to us that the problem
of revoking access to stored data that had not yet been accessed could be of
signiﬁcant interest in practice, and their suggestion inspired us to consider this
problem. We also thank the anonymous reviewers for their helpful comments on
our writeup.

References

1. Aiello, W., Lodha, S.P., Ostrovsky, R.: Fast Digital Identity Revocation (Extended
Abstract). In: Krawczyk, H. (ed.) CRYPTO 1998. LNCS, vol. 1462, pp. 137–152.
Springer, Heidelberg (1998)

2. Bethencourt, J., Sahai, A., Waters, B.: Ciphertext-policy attribute-based encryp-

tion. In: IEEE Symposium on Security and Privacy, pp. 321–334 (2007)

3. Boldyreva, A., Goyal, V., Kumar, V.: Identity-based encryption with eﬃcient re-

vocation. In: ACM CCS, pp. 417–426 (2008)

4. Canetti, R., Halevi, S., Katz, J.: A Forward-Secure Public-Key Encryption Scheme.
In: Biham, E. (ed.) EUROCRYPT 2003. LNCS, vol. 2656, pp. 255–271. Springer,
Heidelberg (2003)

5. Gentry, C.: Certiﬁcate-Based Encryption and the Certiﬁcate Revocation Problem.
In: Biham, E. (ed.) EUROCRYPT 2003. LNCS, vol. 2656, pp. 272–293. Springer,
Heidelberg (2003)

6. Goyal, V.: Certiﬁcate Revocation Using Fine Grained Certiﬁcate Space Partition-
ing. In: Dietrich, S., Dhamija, R. (eds.) FC 2007 and USEC 2007. LNCS, vol. 4886,
pp. 247–259. Springer, Heidelberg (2007)

7. Goyal, V., Lu, S., Sahai, A., Waters, B.: Black-box accountable authority identity-

based encryption. In: CCS, pp. 427–436 (2008)

8. Goyal, V., Pandey, O., Sahai, A., Waters, B.: Attribute-based encryption for ﬁne-

grained access control of encrypted data. In: CCS, pp. 89–98 (2006)

9. Lewko, A., Okamoto, T., Sahai, A., Takashima, K., Waters, B.: Fully Secure Func-
tional Encryption: Attribute-Based Encryption and (Hierarchical) Inner Product
Encryption. In: Gilbert, H. (ed.) EUROCRYPT 2010. LNCS, vol. 6110, pp. 62–91.
Springer, Heidelberg (2010)

10. Libert, B., Vergnaud, D.: Adaptive-ID Secure Revocable Identity-Based Encryp-
tion. In: Fischlin, M. (ed.) CT-RSA 2009. LNCS, vol. 5473, pp. 1–15. Springer,
Heidelberg (2009)

11. Micali, S.: Eﬃcient certiﬁcate revocation. LCS/TM 542b, Massachusetts Institute

of Technology (1996)

12. Micali, S.: NOVOMODO: Scalable certiﬁcate validation and simpliﬁed PKI man-

agement. In: Proc. of 1st Annual PKI Research Workshop (2002)

Dynamic Credentials and Ciphertext Delegation for ABE

217

13. Naor, D., Naor, M., Lotspiech, J.: Revocation and tracing schemes for stateless

receivers. ECCC (043) (2002)

14. Naor, M., Nissim, K.: Certiﬁcate revocation and certiﬁcate update. IEEE Journal

on Selected Areas in Communications 18(4), 561–570 (2000)

15. Okamoto, T., Takashima, K.: Fully Secure Functional Encryption with General
Relations from the Decisional Linear Assumption. In: Rabin, T. (ed.) CRYPTO
2010. LNCS, vol. 6223, pp. 191–208. Springer, Heidelberg (2010)

16. Ostrovsky, R., Sahai, A., Waters, B.: Attribute-based encryption with non-

monotonic access structures. In: CCS, p. 203 (2007)

17. Qian, J., Dong, X.: Fully secure revocable attribute-based encryption. Journal of

Shanghai Jiaotong University (Science) 16(4), 490–496 (2011)

18. Sahai, A., Waters, B.: Fuzzy Identity-Based Encryption. In: Cramer, R. (ed.)

EUROCRYPT 2005. LNCS, vol. 3494, pp. 457–473. Springer, Heidelberg (2005)

19. Waters, B.: Ciphertext-Policy Attribute-Based Encryption: An Expressive, Eﬃ-
cient, and Provably Secure Realization. In: Catalano, D., Fazio, N., Gennaro, R.,
Nicolosi, A. (eds.) PKC 2011. LNCS, vol. 6571, pp. 53–70. Springer, Heidelberg
(2011)
