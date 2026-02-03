# 2013_asiaccs

This extended abstract appeared in
Proceedings of the 2013 ACM Symposium on Information, computer and communications security (AsiaCCS ˆa ˘A´Z13)
(May 7–10, 2013, Hangzhou, China), pages ???–???, ACM Press, New York, NY, USA.

Multi-Channel Broadcast Encryption

Duong Hieu Phan1, David Pointcheval2, and Viet Cuong Trinh1

1 LAGA, University of Paris 8, France
2 DI/ENS, CNRS – ENS – INRIA

Abstract. Broadcast encryption aims at sending a content to a large arbitrary group of users at once.
Currently, the most eﬃcient schemes provide constant-size headers, that encapsulate ephemeral session
keys under which the payload is encrypted. However, in practice, and namely for pay-TV, providers have
to send various contents to diﬀerent groups of users. Headers are thus speciﬁc to each group, one for each
channel: as a consequence, the global overhead is linear in the number of channels. Furthermore, when one
wants to zap to and watch another channel, one has to get the new header and decrypt it to learn the
new session key: either the headers are sent quite frequently or one has to store all the headers, even if one
watches one channel only. Otherwise, the zapping time becomes unacceptably long.
This paper deals with encapsulation of several ephemeral keys, for various groups and thus various channels,
in one header only, and we call this new primitive Multi-Channel Broadcast Encryption – MCBE: one can
hope for a much shorter global overhead and a much shorter zapping time since the decoder already
has the information to decrypt any available channel at once. Our candidates are private variants of the
Boneh-Gentry-Waters scheme, with a constant-size global header, independently of the number of channels.

1 Introduction

Broadcast encryption has been widely and deeply studied as it is a core primitive for many concrete
applications. In the following, we focus on the pay-TV scenario, in which users own decoders to decode
only the channels they subscribed to. In this context, the broadcaster sends several channels at the
same time, to diﬀerent groups of users or target sets.

Unfortunately, previous broadcast encryption models only dealt with one single content and one
single target set at a time. This was a ﬁrst reasonable goal to get such an eﬃcient broadcast encryption
scheme, but not quite relevant to practice. In fact, TV systems contain many channels, with diﬀerent
sets of privileged users. One could argue that this scenario is covered by the usual systems, apply-
ing independent broadcast encryption schemes for each channel. However, even with a constant-size
ciphertext (header) broadcast encryption, this results in a very ineﬃcient scheme: the bandwidth, or
header size, linearly grows in the number of channels, which could be very large. Of course, one header
is enough to decrypt one channel, but in case of zapping from one channel to another channel, one has
to start from scratch, and namely to wait for the reception of the new appropriate header, which can
take some time, unless the decoder stores all the headers all the time.

These bandwidth and zapping-time problems lead to new eﬃciency criteria, with a common solu-
tion: a broadcast encryption with a short global header for multiple channels. The problem of optimiz-
ing the bandwidth already appeared in the context of classical (one-channel) broadcast encryption:
a broadcast encryption can trivially be constructed from any encryption scheme, by encrypting the
session key under each user’s key. But this induces a cost that is linear in the number of users. It
took more than a decade from the introduction of the primitive [5] to come up with an optimal so-
lution: without considering the description of the target set, the header is of constant size [2]. This
BGW solution [2] is particularly interesting even if it is still not practical, due to the high decryption
complexity: the latter is indeed linear in the size of the target set.

Our new primitive MCBE, for Multi-Channel Broadcast Encryption, addresses the bandwidth and
zapping-time problems. In the following, we show that it is possible to solve these problems in an
optimal way: a constant-size global header, independently of the number of channels (and of the
users too). Unfortunately, this is still an asymptotic result, with room for improvement in practice.
Actually, our solutions suﬀer from the same weakness as the above BGW scheme: the decryption has
to take into account all the public keys of the users involved in all the target sets. It is thus not quite
eﬃcient. However, it seems that this problem is unavoidable when one compacts the information for

c(cid:13) ACM 2013. Permission to make digital or hard copies of all or part of this work for personal or classroom use is granted
without fee provided that copies are not made or distributed for proﬁt or commercial advantage and that copies bear
this notice and the full citation on the ﬁrst page. To copy otherwise, to republish, to post on servers or to redistribute
to lists, requires prior speciﬁc permission and/or a fee.

2

all the targeted users into one constant-size ciphertext. We also notice that there is a simple and
similar trade-oﬀ between the ciphertext size and the decryption time as in [2] by partionning the set
of channels into diﬀerent subsets and then encrypting to each of these subsets. The union of the target
sets in a ciphertext is smaller, but there are more ciphertexts. Our objective is therefore to show that
the bandwidth and zapping-time problems in the multi-channel setting can be improved from trivial
techniques, as BGW did in the one-channel setting.

Finally, we emphasize that the solution requires some new techniques that we will develop in the sec-
tion 1.2. In particular, we have to deal with the problem of encapsulating diﬀerent and independently-
looking session keys for the diﬀerent channels into one constant-size element only. We will then prove
the security in the new multi-channel setting.

1.1 Broadcast Encryption Schemes

Broadcast encryption was ﬁrst described by Fiat and Naor in [5] but receives much attention since the
work of Naor, Naor, and Lotspiech [8] in which they presented a symmetric-key subset-cover framework
along with a security model and a security analysis. Dodis and Fazio [4] presented the ﬁrst public-key
CCA-secure scheme. Boneh, Gentry, and Waters [2] designed a fully collusion-resistant scheme and
proposed a security model where the adversary can corrupt any user, except the users in the challenge
target set. With their scheme, the adversary had to precise this challenge target set before knowing
the parameters of the system, hence the so-called selective model. Delerabl´ee constructed a selectively
secure ID-based BE [3] in the random oracle model. Thereafter, Gentry and Waters [6] deﬁned the
adaptive model, where the adversary can corrupt users and then adaptively choose the challenge target
set, and provided adaptively secure schemes in the standard and the random oracle models. Waters [11]
and Lewko et. al. [7] used dual system encryption to achieve adaptive security. Recently, a scheme
that achieves all desired properties (constant-size ciphertexts, adaptive and CCA security) has been
presented in [9] but it relies on rather non-standard assumptions.

Phan, Pointcheval and Streﬂer [10] recently gave a global picture of the relations between the
security notions for broadcast encryption. However, our setting of multi-channel broadcast encryption
goes beyond their considerations, because the adversary could corrupt some users of one channel to
break the security of the other channels. The sessions keys of all channels should indeed be compacted
into one ciphertext only, there are thus some relations between these keys inside one session and the
security model has to take these relations into account.

1.2 Contributions

We ﬁrst propose a formalization of the problem, with the so-called Multi-Channel Broadcast Encryption
– MCBE. Because of some constraints between the various target sets, we introduce the dummy-helper
technique that helps to prove the security. We eventually propose two constructions, derived from the
Boneh-Gentry-Waters (BGW) [2] scheme. They are private broadcast encryption schemes, with the
following properties:

– The ﬁrst construction is, asymptotically, very competitive with the BGW scheme. In fact, it
achieves the constant-size header, independently of the number of channels, while the private
decryption key size remains linear in the number of the channels that a user has subscribed to.
In addition, it is fully-collusion resistant against basic selective adversaries, i.e. adversaries who
can only ask corruption queries to get the decryption keys of users in the selective security model
(the challenge target set is announced before having seen the global parameters). This is also
the security level that the original BGW scheme achieves and our security proof holds under the
standard assumption n − BDHE, as in the original BGW scheme [2].

– The second construction improves on the previous one, to resist to strong selective adversaries who
have the power of basic selective adversaries plus unlimited access to encryption and decryption
queries, while keeping the parameter sizes and computational assumptions unchanged. To this

3

aim, we introduce the dummy-helper technique and make use of a random oracle [1]. Our scheme
is more eﬃcient than the CCA version of the BGW scheme [2] but our dummy-helper technique
actually requires the random oracle model.

Dummy-helper technique. In the multi-channel setting, since the session keys of all channels are
compacted in only one ciphertext, even if they have to look independent for adversaries, there exists an
implicit relation between them, which could be known by the simulator without the whole knowledge
of the master key. The dummy-helper technique consists in adding a new channel for one additional
dummy user. We then get the following interesting properties:

1. For the security analysis: it gives our simulator the possibility to decrypt this channel and get the
corresponding session key. This is then suﬃcient for the simulator to derive the other session keys
and successfully answer any decryption query, if the simulator knows the above implicit relation
between the encapsulated keys;

2. In practice: by eventually publishing the decryption key of the dummy user, it introduces a channel
that can be decoded by all the users registered in the system. It can then be used to send them
the program or ads.

We implement this dummy-helper technique in the random oracle model. It is worth noting that,
though working in a more complex setting of multi-channel broadcast encryption, the security is
achieved under the standard assumption n − BDHE as in the BGW scheme.

2 Multi-Channel Broadcast Encryption

2.1 Syntax

In this section we describe the model for a multi-channel broadcast encryption system. Formally, such
a system consists of four probabilistic algorithms:

Setup(λ): Takes as input the security parameter λ, it generates the global parameters param of the
system, including n the maximal number of users (receivers are implicitly represented by integers
in {1, . . . , n}), and returns a master key MSK and an encryption key EK. If the scheme allows
public encryption, EK is public, otherwise EK is kept private, and can be seen as part of MSK.
Extract(i, MSK): Takes as input the user’s index i, together with the master key, and outputs the

user’s private key di.

Encrypt(S1, S2, . . . , Sm, EK): Takes as input m subsets (or target sets) S1, S2, . . . , Sm where, for
i = 1, . . . , m, Si ⊆ {1, . . . , n}, and the encryption key EK. It outputs (Hdr, K1, K2, . . . , Km) where
Hdr encapsulates the ephemeral keys (Ki)i=1,...,m ∈ K. The key Ki will be associated to the subset
Si. We will refer to Hdr as the broadcast ciphertext, or header, whereas this header together with
the description of all the target sets is called the full header.

Decrypt(S1, S2, . . . , Sm, Hdr, j, dj, i) : Takes as input a full header (S1, S2, . . . , Sm, Hdr), a user j ∈
{1, . . . , n} and its private key dj, together with a subgroup index i ∈ {1, . . . , m}. If j ∈ Si, then
the algorithm outputs the ephemeral key Ki ∈ K.

For correctness, we require that for all Si ⊆ {1, . . . , n} and j ∈ Si, if (EK, MSK) ← Setup(λ),
dj ← Extract(j, MSK) and (Hdr, K1, . . . , Km) ← Encrypt(S1, S2, . . . , Sm, EK), one then should get
Ki = Decrypt(S1, S2, . . . , Sm, Hdr, j, dj, i).

In practice, the goal of such ephemeral keys is to encrypt the payload, which consists of m messages
M1, . . . , Mm to be broadcast to the sets S1, . . . , Sm respectively. They will thus be encrypted under
the symmetric keys K1, . . . , Km into the ciphertexts CM1, . . . , CMm respectively. The overall data the
broadcaster sends consists of (S1, S2, . . . , Sm, Hdr, CM1, CM2, . . . , CMm) where (S1, S2, . . . , Sm, Hdr)
is the full header and (CM1, CM2, . . . , CMm) is often called the encrypted payload.

4

2.2 Security Model

We deﬁne the security of a multi-channel broadcast encryption system by the following game between
an attacker A and a challenger, in the Real-or-Random setting:

Setup. The challenger runs the Setup algorithm to generate the global parameters param of the
system, and returns a master key MSK and an encryption key EK. If the scheme is asymmetric,
EK is given to A, otherwise it is part of the MSK, and thus kept secret. Corruption and decryption
lists ΛC, ΛD are set to empty lists.

Query phase 1. The adversary A adaptively asks queries:

1. Corruption query for the i-th user: the challenger runs Extract(i, MSK) and forwards the
resulting private key to the adversary. The user i is appended to the corruption list ΛC;
2. Decryption query on the full header (S1, . . . , Sm, Hdr) with u ∈ {1, . . . , n} and j ∈ {1, . . . , m}.
The challenger answers with Decrypt(S1, . . . , Sm, Hdr, u, du, j). The pair (Hdr, Sj) is ap-
pended to the decryption list ΛD;

3. Encryption query (if EK is private) for the target sets (S1, S2, . . . , Sm). The challenger answers

with Encrypt(S1, S2, . . . , Sm, EK).

Challenge. The adversary A outputs t target sets S∗

1 , . . . , S∗

t ⊆ {1, . . . , n} and an index j, which

speciﬁes the attacked target set S∗
j .
The challenger runs Encrypt(S∗
1 , S∗
2 , . . . , S∗
lenger picks a random b $← {0, 1}. If b = 1, it picks a random K∗
j
to A.
Note that if b = 0, K∗
of the header.

t , EK) and gets (Hdr∗, K∗

j is the real key, encapsulated in Hdr∗, and if b = 1, K∗

j is random, independent

1 , K∗

2 , . . . , K∗
$← K. It outputs (Hdr∗, K∗

t ). Next, the chal-
1 , . . . , K∗
t )

Query phase 2. The adversary A continues to adaptively ask queries as in the ﬁrst phase.
Guess. The adversary A eventually outputs its guess b(cid:48) ∈ {0, 1} for b.

We say the adversary wins the game if b(cid:48) = b, but only if S∗
denote by Succind(A) = Pr[b(cid:48) = b] the probability that A wins the game, and its advantage is

j ∩ ΛC = ∅ and (Hdr∗, S∗

j ) (cid:54)∈ ΛD. We then

Advind(A) = 2 × Succind(A) − 1

= Pr[1 ← A|b = 1] − Pr[1 ← A|b = 0].

Deﬁnition 1 (Full Security). A multi-channel broadcast encryption scheme is said (t, ε, qC, qD, qE)-
secure if for any t-time algorithm A that makes at most qC corruption queries, qD decryption queries,
and qE encryption queries, one has Advind(A) ≤ ε. We denote by Advind(t, qC, qD, qE) the advantage
of the best t-time adversary.

There are two classical restricted scenarios: a selective attacker provides the target sets S∗
{1, . . . , n} and index j, which speciﬁes the attacked target set S∗
and one can also restrict the adversary not to ask some queries.

t ⊆
j , at the beginning of the security game,

2 , . . . , S∗

1 , S∗

Deﬁnition 2 (Basic Selective Security). A multi-channel broadcast encryption scheme is said to
be (t, ε, qC)-selectively secure if it is (t, ε, qC, 0, 0)-secure against a selective adversary. We denote by
Advb−ind(t, qC) the advantage of the best t-time basic selective adversary.

Note that in the public broadcast setting (where encryption is public), this just excludes decryption
queries: we allow CPA adversaries.

Deﬁnition 3 (Strong Selective Security). A multi-channel broadcast encryption scheme is said
to be (t, ε, qC, qD, qE)-selectively secure if it is (t, ε, qC, qD, qE)-secure against a selective adversary. We
denote by Advs−ind(t, qC, qD, qE) the advantages of the best t-time strong selective adversaries.

This deﬁnition is much stronger since it not only allows decryption queries in the public setting, but
also encryption queries in the private setting.

5

2.3 Disjoint Target Sets

Before presenting our construction in details, we want to stress that our solution requires that all
the target sets of the distinct channels are disjoint. Fortunately, this is compatible with our target
application of Pay-TV: whenever a user subscribes for a new channel, he is given a new key for
decrypting that channel, and it is resonable to consider that the two keys are independent. More
formally, in our systems, we assume there are several channels, which are encrypted to independent
target sets of users. The users in the appropriate target sets own decryption keys speciﬁc to each
channel:

– When a user u registers to the system, he receives a smart card with decryption keys (di

u) for every
channel i. But at the broadcast time, channel i is encrypted for the target set with the subscribers
to this channel only (a subset of the decryption keys);

– Another possibility is to ﬁrst deﬁne Ui the set of all the possible decryption keys for the channel

i. When a user u subscribes to a channel i, he receives a key di

u ∈ Ui.

In both above cases, the target sets are subsets of predetermined and disjoint sets of keys. As a
consequence, the target sets Si are disjoint too. The drawback is that we have to deﬁne many keys in
the system.

In a more general setting, in order to limit this number of keys, one could think about sharing keys
for several channels. Then, it would make the setting incompatible with our solutions which require
disjoint target sets. On the other hand, will reducing the number of keys, it would reduce privacy
protection too since would be able to know which channels are registered by similar users, and derive
some proﬁles. Alternatively, in order to limit the global number of keys, one could reassign keys when
a user unsubscribes from a channel to another channel.

Anyway, in the following, at a time t, when the broadcaster encapsulates keys for several target

sets Si, we assume them to be disjoint.

3 Preliminaries

3.1 Computational Assumptions

We ﬁrst recall the deﬁnition of the classical Computational Diﬃe-Hellman (CDH) assumption:

Deﬁnition 4 (CDH Assumption). The (t, ε) − CDH assumption says that for any t-time adversary
A that is given (g, gr, h) ∈ G, its probability to output hr is bounded by ε:

Succcdh(A) = Pr[A(g, gr, h) = hr] ≤ ε.

Stronger assumptions have been introduced by Boneh-Gentry-Waters [2]. They both imply the above
CDH assumption.

Deﬁnition 5 (BDHE Assumption). The (t, n, ε)−BDHE assumption says that for any t-time adver-
sary A that is given (g, h, gα1, . . . , gαn, gαn+2, . . . , gα2n) ∈ G2n+1, its probability to output e(g, h)αn+1 ∈
G is bounded by ε:

Succbdhe(A) = Pr[A(g, h, g1, . . . , gn, gn+2, . . . , g2n) = e(gn+1, h)] ≤ (cid:15).

Deﬁnition 6 (DBDHE Assumption). The (t, n, ε) − DBDHE assumption says that for any t-time
adversary A that is given (g, h, gα1, . . . , gαn, gαn+2, . . . , gα2n) ∈ G2n+1, and a candidate to the BDHE
problem, that is either e(g, h)αn+1 ∈ G or a random value T , cannot distinguish the two cases with
advantage greater than ε:

Advdbdhe(A) =

(cid:12)
(cid:12)
(cid:12)
(cid:12)

Pr[A(g, h, g1, . . . , gn, gn+2, . . . , g2n, e(gn+1, h)) = 1]
− Pr[A(g, h, g1, . . . , gn, gn+2, . . . , g2n, T )) = 1]

(cid:12)
(cid:12)
(cid:12)
(cid:12)

≤ (cid:15).

6

3.2 BGW Overview

To warm up, we ﬁrst recall the BGW scheme [2], on which our constructions will rely.
Setup(λ): Let G be a bilinear group of prime order p. The algorithm ﬁrst picks a random generator
g ∈ G and a random scalar α ∈ Zp. It computes gi = gαi ∈ G for i = 1, 2, . . . , n, n + 2, . . . , 2n.
Next, it picks a random scalar γ ∈ Zp and sets v = gγ ∈ G.
The public key is EK = (g1, . . . , gn, gn+2, . . . , g2n, v), whereas the private decryption key of user
i ∈ {1, . . . , n} is di = vαi. These decryption keys are sent by the Extract algorithm.

Encrypt(S, EK): Pick a random scalar r ∈ Zp, and set K = e(gn+1, g)r, where e(gn+1, g) can be

computed as e(gn, g1) from EK. Next, set: Hdr = (gr, (v · (cid:81)

j∈S gn+1−j)r), and output (Hdr, K).

Decrypt(S, Hdr, i, di, EK): Parse Hdr = (C1, C2), output K = e(gi, C2)/e(di · (cid:81)
j∈S,j(cid:54)=i gn+1−j+i, C1).
Trivially, when one wants to broadcast m diﬀerent messages to m diﬀerent sets S1, S2, . . . , Sm, one
can combine m independent BGW schemes:

Setup(λ): As in the BGW scheme.
Encrypt(S1, S2, . . . , Sm, EK): Pick random scalars r1, . . . , rm ∈ Zp, and set

K1 = e(gn+1, g)r1, . . . , Km = e(gn+1, g)rm

(cid:16)

Hdr =

(gr1, (v · (cid:81)

gn+1−j)r1), . . . , (grm, (v · (cid:81)

gn+1−j)rm)

(cid:17)

.

j∈Sm
Decrypt(S1, . . . , Sm, Hdr, i, (EK, di), j): Extract C1 = grj , C2 = (v · (cid:81)

j∈S1

gn+1−j)rj from Hdr and

j∈Sj

decrypt as in BGW.

3.3 Intuition

One can note that, in the above “trivial” construction, the number of elements in the header is 2m,
and we want to reduce it. A ﬁrst attempt is by reusing the same random scalar in all the ciphertexts,
which leads to a header of size m + 1:


gr, (v ·

Hdr =

(cid:89)

j∈S1

gn+1−j)r, . . . , (v ·



gn+1−j)r

 .

(cid:89)

j∈Sm

However, this reuse of random coins suﬀers from a simple attack: the same random coins result in
the same session keys for all channels and a subscriber of a channel can decrypt all channels, since
the session key is e(gn+1, g)r. Diﬀerent r’s are thus required in each session keys, but not necessarily
totally independent. Our idea is to add an element Xi ∈ G corresponding to users i = 1, . . . , n, and
to adapt the session key and Hdr using scalars xi, where Xi = gxi, for i = 1, . . . , n,

(cid:16)

Hdr =

K1 = e(gn+1, g)r+(cid:80)
gr, (v · (cid:81)

gn+1−j)r+(cid:80)

j∈S1

j∈S1

xj , . . . , Km = e(gn+1, g)r+(cid:80)

j∈S1

xj , . . . , (v · (cid:81)

j∈Sm

j∈Sm

xj ,
gn+1−j)r+(cid:80)

(cid:17)

xj

j∈Sm

The above step shorten the header to m + 1 elements, with no more easy attack. But our goal is to
have a constant number of elements:


gr, (v ·

Hdr =

(cid:89)

gn+1−j)r+(cid:80)

j∈S1

xj × · · · × (v ·

(cid:89)

gn+1−j)r+(cid:80)

j∈Sm

xj

j∈S1

j∈Sm





where we essentially multiply all the ciphertexts together. And, magically, it works because a user in a
gn+1−j)r+(cid:80)
set Si can cancel out all the terms (v · (cid:81)
xj for k (cid:54)= i in this product and transform
it into his corresponding ciphertext in Si.

j∈Sk

j∈Sk

Of course, security has to be proven, this is the goal of the next section to prove the basic selective
security. Limitation not to ask decryption nor encryption queries is quite strong, and is the main
drawback of the ﬁrst scheme MCBE1. And thus, we provide a second construction MCBE2 that covers
strong selective adversaries. For that, we replace (cid:81)
Xj by a value outputted by a random oracle on
the set Sk and the value gr at the time of encryption. It will prevent malleability. The dummy-helper
technique will make the rest.

j∈Sk

4 Multi-Channel Broadcast Encryption I – MCBE1

4.1 Description

Let us now describe formally our ﬁrst construction MCBE1. We will then prove its basic selective
security.

7

Setup(λ): The algorithm takes as input the security parameter λ, it generates the global parame-
ters param of the system as follows: Let G be a bilinear group of prime order p. The algorithm
ﬁrst picks a random generator g ∈ G and a random α ∈ Zp. It computes gi = gαi ∈ G for
i = 1, 2, . . . , n, n + 2, . . . , 2n. Next, it picks a random γ ∈ Zp and sets v = gγ ∈ G. It also
picks additional random scalars x1, x2, . . . , xn ∈ Zp and sets X1 = gx1, X2 = gx2, . . . , Xn = gxn.
The master secret key is MSK = (g, v, α, γ, x1, x2, . . . , xn), while the encryption key (that is pri-
vate to the broadcaster) is EK = (g, v, gn+1, x1, x2, . . . , xn). The public global parameters are
(g1, . . . , gn, gn+2, . . . , g2n, X1, X2, . . . , Xn), whereas the private decryption key is di = vαi, for
i ∈ {1, . . . , n}. These decryption keys are sent by the Extract algorithm.
We note that if a user registers to t diﬀerent channels, he will possess t diﬀerent private decryption
keys: n will be the product of the number of users and the number of channels.
Encrypt(S1, S2, . . . , Sm, EK): Pick a random scalar r $← Zp, set Kk = e(gn+1, g)r+(cid:80)

xj for k =

j∈Sk

1, . . . , m. Next, set


gr,

k=m
(cid:89)

(v ·

Hdr =

(cid:89)

gn+1−j)r+(cid:80)

xj

j∈Sk



 .

k=1

j∈Sk

The broadcaster knows gn+1, x1, . . . , xn from EK. It eventually outputs (Hdr, K1, K2, . . . , Km).

Decrypt(S1, . . . , Sm, Hdr, i, di, k): Parse Hdr = (C1, C2). If i ∈ Sk then one computes

Kk =

e(di · (cid:81)

j∈Sk
j(cid:54)=i

gn+1−j+i, C1 · (cid:81)

j∈Sk

e(gi, C2)
Xj) · (cid:81)(cid:96)=m

(cid:96)=1
(cid:96)(cid:54)=k

e(di · (cid:81)

j∈S(cid:96)

gn+1−j+i, C1 · (cid:81)

Xj)

j∈S(cid:96)

=

=

=

=

e(di · (cid:81)

j∈Sk
j(cid:54)=i

gn+1−j+i, gr+(cid:80)

j∈Sk

e(gi, C2)
xj ) · (cid:81)(cid:96)=m

(cid:96)=1
(cid:96)(cid:54)=k

e(gαi, (cid:81)(cid:96)=m

(cid:96)=1 (v · (cid:81)

j∈Sk

j∈S(cid:96)
xj ) · (cid:81)(cid:96)=m

(cid:96)=1
(cid:96)(cid:54)=k

j∈S(cid:96)

e(di · (cid:81)
gn+1−j)r+(cid:80)
e(vαi · ((cid:81)

j∈Sk

j∈Sk

xj )
xj )

(cid:96)=m
(cid:89)

·

(cid:96)=1
(cid:96)(cid:54)=k

e(gαi, (v · (cid:81)
e(vαi · ((cid:81)

j∈S(cid:96)

gn+1−j+i, gr+(cid:80)

j∈S(cid:96)

xj )

j∈S(cid:96)

j∈S(cid:96)

xj )
gn+1−j)αi, gr+(cid:80)
gn+1−j)r+(cid:80)
gn+1−j)αi, gr+(cid:80)

j∈S(cid:96)

j∈S(cid:96)

j∈S(cid:96)

xj )
xj )

j∈S(cid:96)

xj )

e(vαi · ((cid:81)

j∈Sk
j(cid:54)=i

e(gαi, (v · (cid:81)
e(vαi · ((cid:81)

gn+1−j)αi, gr+(cid:80)
gn+1−j)r+(cid:80)
gn+1−j)αi, gr+(cid:80)

j∈Sk

j∈Sk
j(cid:54)=i

e((v · (cid:81)
e((v · (cid:81)

j∈Sk

j∈Sk
j(cid:54)=i

gn+1−j)αi, gr+(cid:80)
gn+1−j)αi, gr+(cid:80)

j∈Sk

j∈Sk

xj )
xj )

(cid:96)=m
(cid:89)

·

(cid:96)=1
(cid:96)(cid:54)=k

e((v · (cid:81)
e((v · (cid:81)

j∈S(cid:96)

j∈S(cid:96)

gn+1−j)αi, gr+(cid:80)
gn+1−j)αi, gr+(cid:80)

j∈S(cid:96)

j∈S(cid:96)

xj )
xj )

= e(gαi

n+1−i, gr+(cid:80)

j∈Sk

xj ) = e(gn+1, gr+(cid:80)

j∈Sk

xj ) = e(gn+1, g)r+(cid:80)

xj

j∈Sk

We used the relations di = vαi, gn+1−j+i = gαi

n+1−j, and gαi

n+1−i = gn+1.

Remark 7. In MCBE1, the encryption key EK contains gn+1, x1, x2, . . . , xn and thus cannot be public:
this is a private variant of BGW scheme. Actually, gn+1 is not really required, but the x(cid:48)
is would be
enough to break the semantic security, and thus cannot be public either. However, the broadcaster
does not need to know α, γ to encrypt, and without them it cannot generate decryption keys for users.
We can separate the role of group manager (who generates the decryption keys) and broadcaster (who
encrypts and broadcasts the content).

8

4.2 Security Result

We now prove the semantic security of the ﬁrst scheme.

Theorem 8. The MCBE1 system achieves the basic selective security under the DBDHE assumption
in G. More precisely, if there are n users,

Advb−ind(t, qC) ≤ 2 × Advdbdhe(t(cid:48), n),

for t(cid:48) ≤ t + (mn + nqC)Te where Te is the time complexity for computing an exponentiation and m is
the maximum number of channels in the system.

Proof. Let us assume there exists an adversary A which breaks the semantic security of our ﬁrst
scheme, we build an algorithm B that has the same advantage in deciding the DBDHE problem in G.
This algorithm B proceeds as follows:

Init. Algorithm B ﬁrst takes as input a DBDHE instance (g, G, g1, . . . , gn, gn+2, . . . , g2n, T ), where T
is either e(gn+1, G) or a random element of G. It implicitly deﬁnes α: gi = gαi. B then runs A, and
since we are in the selective model, it receives m sets S1, . . . , Sm and an index k that A wishes to
be challenged on.

Setup. B now generates the public global parameters and private keys di, for i /∈ Sk: it ﬁrst chooses a
random scalar r ∈ Zp and sets h = gr, and hi = gr
i , for i = 1, . . . , n. One chooses a random index
η in Sk, and for i ∈ {1, . . . , n}\{η}, one chooses a random scalar xi ∈ Zp, and computes Xi = gxi.
i∈Sk\{η} Xi = gxη : All the scalars xi are known, excepted xη. B
One eventually sets Xη
gives A the public global parameters:

def= G/ (cid:81)

(g1, . . . , gn, gn+2, . . . , g2n, X1, X2, . . . , Xn)

B has to compute all the private decryption keys di except for i ∈ Sk: It chooses a random u ∈ Zp
and sets

v def= gu · (

(cid:89)

gn+1−j)−1

di

def= gu

i /(

j∈Sk

(cid:89)

j∈Sk

gn+1−j+i) = gu·αi

· (

(cid:89)

gn+1−j)−αi

= vαi

j∈Sk

On can remark that B can compute, without explicitly knowing α, (cid:81)
and cannot when i ∈ Sk. Moreover, since di = vαi, it satisﬁes the speciﬁcations of the schemes.
Challenge. To generate the challenge for A, B ﬁrst computes Hdr = (C1, C2) by setting C1 = h, and

gn+1−j+i for any i (cid:54)∈ Sk,

j∈Sk

C2 = (hu · Gu) ·


hu ·

(cid:96)=m
(cid:89)

(cid:96)=1
(cid:96)(cid:54)=k

(cid:32) (cid:81)
(cid:81)

j∈S(cid:96)

j∈Sk

(cid:33)

hn+1−j
hn+1−j

· (v ·

(cid:89)

j∈S(cid:96)

(cid:80)

gn+1−j)

xj

j∈S(cid:96)





= (gu)r+(cid:80)

i∈Sk

xi ·

(cid:96)=m
(cid:89)

(cid:96)=1
(cid:96)(cid:54)=k
r+(cid:80)





=

v



=

v



=

v

(cid:89)

j∈Sk

(cid:89)

j∈Sk

(cid:89)

j∈Sk

gn+1−j



r+(cid:80)



i∈Sk

gn+1−j



r+(cid:80)



i∈Sk

gn+1−j



(cid:96)=1
(cid:96)(cid:54)=k

xi (cid:96)=m
(cid:89)

(cid:96)=1
(cid:96)(cid:54)=k

xi (cid:96)=m
(cid:89)

(cid:96)=1
(cid:96)(cid:54)=k


gur ·


(cid:32) (cid:81)
(cid:81)

j∈S(cid:96)

j∈Sk

(cid:33)r



·

v

gn+1−j
gn+1−j

(cid:89)

j∈S(cid:96)

gn+1−j



(cid:80)



j∈S(cid:96)

xj 

i∈Sk

xi (cid:96)=m
(cid:89)

(cid:32)

gu
gn+1−j

j∈Sk

(cid:81)

(cid:33)r 


(cid:89)

j∈S(cid:96)



r 

gn+1−j



v




(cid:89)

j∈S(cid:96)

(cid:80)



xj

j∈S(cid:96)

gn+1−j





v



v

(cid:89)

j∈S(cid:96)

(cid:89)

j∈S(cid:96)



r 

gn+1−j



v

(cid:89)

j∈S(cid:96)

(cid:80)



xj

j∈S(cid:96)

gn+1−j



r+(cid:80)



xj

j∈S(cid:96)

gn+1−j



(cid:96)=m
(cid:89)

=



v

(cid:89)

(cid:96)=1

j∈S(cid:96)

r+(cid:80)



xj

j∈S(cid:96)

gn+1−j



We used the following notations and relations h = gr and gr
the values xi, excepted xik,t, that appears in hu · Gu = (v · (cid:81)
session keys, B ﬁrst computes, for all i (cid:54)= k, Ki = e(gn, g1)
T · e(gn, h1). It outputs (Hdr, K1, . . . , Km) as the challenge to A.
Note that, for i (cid:54)= k, Ki = e(gn+1, g)r+(cid:80)
e(gn, h1) = e(gn+1, g
random.

xj ) · e(gn+1, gr) = e(gn+1, g)r+(cid:80)

j∈Sk

j∈Si

(cid:80)

9

n+1−j = hn+1−j. Note that B knows all
gn+1−j)r+(cid:80)
xj . To generate
xj · e(gn, h1), and sets Kk =

j∈Sk
(cid:80)

j∈Sk

j∈Si

xj , and, if T is the correct value, Kk = e(gn+1, G) ·
xj . If T is random, the latter is also

j∈Sk

Guess. A outputs its guess b(cid:48) for b. If b(cid:48) = b the algorithm B outputs 0 (indicating that T =
e(gn+1, G)). Otherwise, it outputs 1 (indicating that T is random in G1). From the above remark,
if T is the correct value, Pr[B = 1] = Pr[b(cid:48) = b] = (Advind(A) + 1)/2. However, if T is a random
value, Pr[B = 1] = 1/2: Advdbdhe(B) = Advind(A)/2.

(cid:117)(cid:116)

5 Multi-Channel Broadcast Encryption II – MCBE2

We now improve the previous scheme to allow encryption and decryption queries. To this aim, we will
need a random oracle.

5.1 Dummy-Helper Technique

First, in order to achieve semantic security, we still have to embed the critical element from the
n − BDHE instance in the challenge header related to the speciﬁc target set Sk. In the previous scheme,
it was implicitly embedded in the Xη, or at least in one of them. But then, if this element is involved
in a decryption query, the simulator cannot answer, hence the limitation for the adversary not to ask
decryption queries. For the same reason, it was not possible to simulate encryption queries with this
critical value.

i∈Sj

Using a random oracle, it is possible to embed this element at the challenge time only, and then,
instead of a deterministic (cid:80)
xi one can use a random yj implicitly deﬁned by Yj given by a random
oracle. With the knowledge of the discrete logarithm yj (excepted in the challenge ciphertext), the
simulator is able to answer all encryption queries, but this is still not enough to answer decryption
queries: the simulator has no idea about the random scalar r involved in the ciphertext, whereas it has
to compute e(gn+1, g)r. But this can be done by adding a dummy set for which the session key can be
computed by the simulator. In this case, we apply the dummy-helper technique to prove the security.

5.2 Description

Setup(λ): it takes as input the security parameter λ, and generates the global parameters param of
the system as follows: Let G be a bilinear group of prime order p; pick a random generator g ∈ G
and a random scalar α ∈ Zp; compute gi = gαi ∈ G for i = 1, 2, . . . , 2n; pick a random scalar
γ ∈ Zp and set v = gγ ∈ G and dn = vαn. The algorithm also uses a random oracle H onto G.
The master key is MSK = (g, v, α, γ), the private encryption key is EK = MSK and the public
global parameters are (g1, . . . , gn, gn+2, . . . , g2n, dn), whereas the private decryption key is di = vαi,
for i ∈ {1, . . . , n}. These decryption keys are sent by the Extract algorithm.

Encrypt(S1, . . . , Sm, EK): Pick a random scalar r ∈ Zp; set Sm+1 = {n}, for each set Si, for i =

1, . . . , m + 1 compute Yi = H(i, gr) (Yi = gyi, for some unknown scalar yi), and

Ki = e(gn+1, Yi) · e(gn+1, g)r = e(gn+1, g)r+yi,

i = 1, . . . , m + 1

10

Eventually compute Hdr = (C1, C2, C3) as follows:

C1 = gr

i=m+1
(cid:89)



γ+(cid:80)
Y
i

C2 =

i=1
C3 = H(C1, C2)r

αn+1−j

j∈Si



·

v ·

(cid:89)

j∈Si



r

gn+1−j



 =



v ·

i=m+1
(cid:89)

i=1

(cid:89)

j∈Si



r+yi

gn+1−j



Note that the broadcaster knows both α and γ to compute C2. It outputs (Hdr, K1, . . . , Km+1).
Decrypt(S1, . . . , Sm, Hdr, i, di, k): Set Sm+1 = {n}, parse Hdr = (C1, C2, C3). If i ∈ Sk then one ﬁrst
checks whether e(C1, H(C1, C2)) = e(g, C3), computes Yi = H(i, gr), for i = 1, . . . , m + 1, and
computes (as in the previous scheme, where the Yj’s replace some products of the Xi’s)

Kk =

e(di · (cid:81)

j∈Sk
j(cid:54)=i

e(gi, C2)
gn+1−j+i, C1 · Yk) · (cid:81)(cid:96)=m+1

(cid:96)=1
(cid:96)(cid:54)=k

e(di · (cid:81)

j∈S(cid:96)

gn+1−j+i, C1 · Y(cid:96))

= e(gn+1, g)r+yk

Note that di = vαi, gn+1−j+i = gαi

n+1−j, and gαi

n+1−i = gn+1.

5.3 Security

Theorem 9. The MCBE2 system achieves the strong selective security under the DBDHE assumption
in G. More precisely, if there are n users,

Advs−ind(t, qC, qD, qE) ≤ 2 × Advdbdhe(t(cid:48), n) + 2 × Succcdh(t(cid:48)(cid:48)) + 2/p,

for t(cid:48) ≤ t+(nqC +nmqD +nmqE)Te +(mqD +mqE)Tp +mqDTlu and t(cid:48)(cid:48) ≤ t+(qC +qD +nmqE)Te +(qD +
mqE)Tp + qDTlu, where Te, Tp are the time complexity for computing an exponentiation, a pairings,
Tlu is the time complexity for a look up in a list, and m is the maximum number of channels in the
system.

Proof. We organize our proof in three games:

1. Game 0: The real strong selective security game between an adversary and a challenger.
2. Game 1: This is similar to Game 0 with a following exception: if we denote Hdr = (C1, C2, C3)
the challenge header, then any decryption query on a diﬀerent header Hdr(cid:48) = (C1, C(cid:48)
3), but
with the same C1, we answer ⊥ (i.e. invalid ciphertext). We can show that this exception happens
with negligible probability under the CDH assumption.

2, C(cid:48)

3. Game 2: We can now safely answer all decryption queries Hdr(cid:48) = (C1, C(cid:48)

3) by ⊥ and the
others using either a valid decryption key or dn. Using the programmability of the random oracle,
and thus the knowledge of the yi, one can easily simulate the encryption queries. Eventually, the
semantic security then relies on the DBDHE assumption.

2, C(cid:48)

Game 1: In this game, we know all the secret keys, but answer ⊥ to a decryption query Hdr(cid:48) =
(C1, C(cid:48)
3), with the same ﬁrst C1 as in the challenge header. Our algorithm B is given a CDH
instance g, A = gr∗, B, and should answer C = Br∗. It runs the adversary A:

2, C(cid:48)

– since we consider selective attacks only, the target sets are known from the beginning, and B can
thus ﬁrst generate the challenge header using r∗ as random scalar, without knowing it: C1 = A.
Since B knows MSK, and namely α and γ, it can compute the appropriate C2: vr∗ = Aγ and
i = Aαi. It then programs H(C1, C2) = gu for a random scalar u and sets C3 = Au. The triple
gr
(C1, C2, C3) is a perfect header;

– answers all the hash queries H(A, X), for any X, by Bt for some randomly chosen scalar t;
– answers all the other queries with MSK.

11

3 = H(C1, C(cid:48)

2)r∗ = Br∗·t for a known value t, one can extract C = Br∗ = (C(cid:48)

Let now assume that A asks for a valid decryption query (S(cid:48)
Since C(cid:48)
the CDH assumption. Succind(A) − Succ1(A) ≤ Succcdh(B).
Game 2: We now assume there exists a selective adversary A that breaks the semantic security of
our scheme while decryption queries with the same C1 as in the challenge are answered by ⊥. We
build an algorithm B that has twice the advantage in deciding the DBDHE in G. As said above, the
programmability of the random oracle will help simulating the encryption queries, and the dummy set
will help answering the decryption queries. In game 2.1, the algorithm B is deﬁned as follows:

1 = A.
3)1/t, which breaks

m(cid:48)+1, k(cid:48), Hdr(cid:48)) in which C(cid:48)

1, . . . , S(cid:48)

Init. Algorithm B ﬁrst takes as input a DBDHE instance (g, G, g1, . . . , gn, gn+2, . . . , g2n, T ) where
T = e(gn+1, G). It implicitly deﬁnes α: gi = gαi. B then runs A to receive m∗ sets S∗
m∗ and
an index k∗ that A wishes to be challenged on. Note that n /∈ S∗
k∗ because the decryption key dn
is public. B makes use of a random oracle H which output is a random element in G, and a hash
List is initially set empty list, to store all the query-answer, with additional information, when
possible. Namely, for a query q, with answer Y = gy, the tuple (q, Y, y) is stored. Sometimes, y
will not be known, and thus replaced by ⊥.

1 , . . . , S∗

Setup. B needs to generate the public global parameters and decryption keys di, i /∈ S∗

k∗: it chooses

a random u ∈ Zp and sets v def= gu/ (cid:81)

gn+1−j. It then computes

j∈S∗
k∗

di

def= gu
i /

(cid:89)

j∈S∗
k∗

gn+1−j+i = gu·αi



−αi

gn+1−j



= vαi



·



(cid:89)

j∈S∗
k∗

Eventually, B gives A the public global parameters (g1, . . . , gn, gn+2, . . . , g2n, dn).

Phase 1. Since we now allow encryption and decryption queries, let show how they can be answered.

We ﬁrst start by the hash queries:
1. There are two kinds of useful hash queries, (j, u) ∈ Zp × G or (u1, u2) ∈ G2. But for any query
q, if it has already been asked, the same answer is sent back. Otherwise, B chooses a random
scalar y $← Zp and sets H(q) = gy. It appends the appropriate tuple (q, gy, y) to the hash List.
2. For an encryption query (S1, S2, . . . , Sm), B makes the ciphertext as follows: it ﬁrst chooses a
random scalar r ∈ Zp and sets Sm+1 = {n}, and Yi = H(i, gr) = gyi for i = 1, . . . , m + 1: yi is
obtained from the hash List. To generate Hdr = (C1, C2, C3), B sets C1 = gr, and computes

C2 =



v ·

m+1
(cid:89)

i=1

(cid:89)

j∈Si



r+yi

gn+1−j



C3 = H(C1, C2)r

and Ki = e(gn, g1)r+yi, for i = 1, . . . , m + 1.

3. For a decryption query (S1, . . . , Sm+1, Hdr, i, k) in the name of user i ∈ Sk, B decrypts as
k∗, and

follows: it ﬁrst checks whether Sk ⊆ S∗
using dj it can decrypt as the decryption oracle would do; in the positive case

k∗ or not. In the negative case, it ﬁnds j ∈ Sk\S∗

– B uses dn to decrypt, using the decryption oracle, and obtain Km+1 = e(gn+1, g)r+ym+1;
– B extracts, from the hash List for H(m + 1, C1), the value ym+1, and computes

L =

Km+1
e(gn+1, g)ym+1

= e(gn, g1)r

– B extracts, from the hash List for H(k, C1), the value yk, and computes the session key

Kk = L × e(gn, g1)yk = e(gn+1, g)r+yk

Challenge. The challenge has to be generated on the target sets S∗

1 , . . . , S∗

m∗, with the index k∗ for

the indistinguishability of the key:

12

– B ﬁrst chooses a random scalar r∗ ∈ Zp and sets h = gr∗, and hi = gr∗
i
– it chooses a random scalar z∗ ∈ Zp and sets H(k∗, h) = Y ∗

for i = 1, . . . , n;

k∗ = G/gz∗, which is the value

k∗ = gy∗
Y ∗

k∗ for an unknown y∗
– B asks for the other values Y ∗

k∗. The tuple ((k∗, h), Y ∗
i = H(i, h) = gy∗

k∗, ⊥) is appended to the hash List;
i , for i = 1, . . . , k∗ − 1, k∗ + 1, . . . , m∗ + 1

m∗+1 = {n}, then B generates Hdr∗ = (C∗

1 , C∗

2 , C∗

3 ) by setting C∗

1 = h and C∗

3 =

Note that S∗
1 , C∗
H(C∗

2 )r∗, where (as in the previous proof)

(cid:16)

C∗

2 =

hu · (Y ∗

k∗)u(cid:17) (cid:96)=m∗

(cid:89)

(cid:96)=1
(cid:96)(cid:54)=k∗


hu ·


(cid:32) (cid:81)

(cid:81)

j∈S∗
(cid:96)

j∈S∗
k∗

(cid:33) 
v

hn+1−j
hn+1−j

(cid:89)

j∈S∗
(cid:96)



y∗
(cid:96)



gn+1−j




 =



v

(cid:96)=m∗
(cid:89)

(cid:96)=1

(cid:89)

j∈S∗
(cid:96)



r∗+y∗
(cid:96)

gn+1−j



To generate the session keys, B ﬁrst computes

K∗

i = e(gn, g1)y∗

i · e(gn, h1) = e(gn+1, g)r∗+y∗
i ,

i (cid:54)= k∗.

It then sets

K∗

k∗ =

T · e(gn, h1)
e(gn+1, gz∗)

It gives (Hdr∗, K∗
Note that when T = e(gn+1, G), with G = Y ∗

m∗+1) as the challenge to A.

1 , . . . , K∗

k∗gz∗,

K∗

k∗ =

e(gn+1, Y ∗

k∗gz∗) · e(gn, h1)

e(gn+1, gz∗)

= e(gn+1, g)y∗

k∗ · e(gn+1, g)r∗

= e(gn+1, g)r∗+y∗
k∗

Phase 2. B responds as in the ﬁrst phase. Note that, if A asks a decryption query with C1 = C∗

1 , B

simply answers ⊥.

In this game 2.1, the advantage of A is unchanged, except in case of problem during the program-
mation of H, which is required once only, and the query has already been asked with probabil-
ity 1/p: Succ1(A) − Succ2.1(A) ≤ 1/p. In a game 2.2, we replace T by a random element in G:
Succ2.2(A) = 1/2, whereas Succ2.1(A) − Succ2.2(A) ≤ Advdbdhe(B).

As a consequence,

Succs−ind(A) ≤ Succcdh(B1) + Advdbdhe(B2) + 1/p + 1/2,

where Bi denotes the simulator B in Game i.

(cid:117)(cid:116)

6 Conclusion

We initiate the new research line on multi-channel broadcast encryption. Our objective is to optimize
the ciphertext size while maintaining the polynomial-time complexity of all the algorithms. We propose
two eﬃcient schemes with constant-size ciphertexts and leave some challenging open problems:

– As already mentioned in the introduction, our schemes share the same weakness as with BGW
scheme: the decryption takes into account of all the corresponding public keys of the users in all the
target sets. It is thus not quite eﬃcient. A trade-oﬀ between the ciphertext size and the decryption
time can be done by partitioning the sets for each channel into subsets and then encrypting to
each of these subsets. A better solution than this trade-oﬀ would deﬁnitely be very interesting.
– While privacy concerns imply independent keys for all the channels a user subscribed to, this
however also leads to large decryption keys for users (linear in the number of channels). One could
prefer to have shorter or even constant-size keys, sacriﬁcing on privacy. This problem is quite
related to the above one.

– Our ﬁrst scheme achieves the basic selective security level in the standard model while our second
scheme achieves the strong selective security level, which resists to both CPA and CCA, but in
the random oracle model. Ruling out the random oracle seems quite challenging because of the
implicit relations between session keys.

13

Acknowledgments

This work was partially supported by the French ANR-09-VERSO-016 BEST Project, the European
Commission through the ICT Program under Contract ICT-2007-216676 ECRYPT II and partially
conducted within the context of the International Associated Laboratory Formath Vietnam (LIAFV).

References

1. M. Bellare and P. Rogaway. Random oracles are practical: A paradigm for designing eﬃcient protocols. In V. Ashby,
editor, ACM CCS 93: 1st Conference on Computer and Communications Security, pages 62–73. ACM Press, Nov.
1993.

2. D. Boneh, C. Gentry, and B. Waters. Collusion resistant broadcast encryption with short ciphertexts and private
keys. In V. Shoup, editor, Advances in Cryptology – CRYPTO 2005, volume 3621 of Lecture Notes in Computer
Science, pages 258–275. Springer, Aug. 2005.

3. C. Delerabl´ee. Identity-based broadcast encryption with constant size ciphertexts and private keys. In K. Kurosawa,
editor, Advances in Cryptology – ASIACRYPT 2007, volume 4833 of Lecture Notes in Computer Science, pages
200–215. Springer, Dec. 2007.

4. Y. Dodis and N. Fazio. Public key trace and revoke scheme secure against adaptive chosen ciphertext attack. In
Y. Desmedt, editor, PKC 2003: 6th International Workshop on Theory and Practice in Public Key Cryptography,
volume 2567 of Lecture Notes in Computer Science, pages 100–115. Springer, Jan. 2003.

5. A. Fiat and M. Naor. Broadcast encryption. In D. R. Stinson, editor, Advances in Cryptology – CRYPTO’93, volume

773 of Lecture Notes in Computer Science, pages 480–491. Springer, Aug. 1994.

6. C. Gentry and B. Waters. Adaptive security in broadcast encryption systems (with short ciphertexts). In A. Joux,
editor, Advances in Cryptology – EUROCRYPT 2009, volume 5479 of Lecture Notes in Computer Science, pages
171–188. Springer, Apr. 2009.

7. A. B. Lewko, A. Sahai, and B. Waters. Revocation systems with very small private keys. In 2010 IEEE Symposium

on Security and Privacy, pages 273–285. IEEE Computer Society Press, May 2010.

8. D. Naor, M. Naor, and J. Lotspiech. Revocation and tracing schemes for stateless receivers. In J. Kilian, editor,
Advances in Cryptology – CRYPTO 2001, volume 2139 of Lecture Notes in Computer Science, pages 41–62. Springer,
Aug. 2001.

9. D. H. Phan, D. Pointcheval, S. F. Shahandashti, and M. Streﬂer. Adaptive CCA broadcast encryption with constant-

size secret keys and ciphertexts. In ACISP 2012, LNCS 7372, pages 308–321. Springer, 2012.

10. D. H. Phan, D. Pointcheval, and M. Streﬂer. Security notions for broadcast encryption. In J. Lopez and G. Tsudik,
editors, ACNS 11: 9th International Conference on Applied Cryptography and Network Security, volume 6715 of
Lecture Notes in Computer Science, pages 377–394. Springer, June 2011.

11. B. Waters. Dual system encryption: Realizing fully secure IBE and HIBE under simple assumptions. In S. Halevi,
editor, Advances in Cryptology – CRYPTO 2009, volume 5677 of Lecture Notes in Computer Science, pages 619–636.
Springer, Aug. 2009.
