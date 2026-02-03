# eral circuits. Our construction is based on the existence of multilinear maps. We prove selective

Attribute-Based Encryption for Circuits
from Multilinear Maps

Amit Sahai

Brent Waters

Abstract

In this work, we provide the ﬁrst construction of Attribute-Based Encryption (ABE) for gen-
eral circuits. Our construction is based on the existence of multilinear maps. We prove selective
security of our scheme in the standard model under the natural multilinear generalization of
the BDDH assumption. Our scheme achieves both Key-Policy and Ciphertext-Policy variants
of ABE.

2
1
0
2

t
c
O
9
1

]

R
C
.
s
c
[

1
v
7
8
2
5
.
0
1
2
1
:
v
i
X
r
a

1

 
 
 
 
 
 
1

Introduction

In traditional public key encryption a sender will encrypt a message to a targeted individual recip-
ient using the recipient’s public key. However, in many applications one may want to have a more
general way of expressing who should be able to view encrypted data. Sahai and Waters [SW05]
introduced the notion of Attribute-Based Encryption (ABE). There are two variants of ABE: Key-
Policy ABE and Ciphertext-Policy ABE [GPSW06]. (We will consider both these variants in this
work.) In a Key-Policy ABE system, a ciphertext encrypting a message M is associated with an
assignment x of boolean variables. A secret key SK is issued by an authority and is associated with
a boolean function f chosen from some class of allowable functions F. A user with a secret key for
f can decrypt a ciphertext associated with x, if and only if f (x) = 1.

Since the introduction of ABE there have been advances in multiple directions. These in-
clude new proof techniques to achieve adaptive security [LOS+10, OT10, LW12], decentralizing
trust among multiple authorities [Cha07, CC09, LW11], and applications to outsourcing computa-
tion [PRV12].

However, the central challenge of expanding the class of allowable boolean functions F has
been very resistant to attack. Viewed in terms of circuit classes, the work of Goyal et al [GPSW06]
achieved the best result until now: their construction achieved security essentially for circuits in
the complexity class NC1. This is the class of circuits with depth log n, or equivalently, the class
of functions representable by polynomial-size boolean formulas. Achieving ABE for general circuits
is arguably the central open direction in this area1.

Diﬃculties in achieving Circuit ABE and the Backtracking Attack. To understand why
achieving ABE for general circuits has remained a diﬃcult problem, it is instructive to examine
the mechanisms of existing constructions based on bilinear maps. Intuitively, a bilinear map allows
one to decrypt using groups elements as keys (or key components) as opposed to exponents. By
handing out a secret key that consists of group elements an authority is able to computationally
hide some secrets embedded in that key from the key holder herself. In contrast, if a secret key
consists of exponents in Zp for a prime order group p, as in say an ElGamal type system, then the
key holder or collusion of key holders can solve for these secrets using algebra. This computational
hiding in bilinear map based systems allows an authority to personalize keys to a user and prevent
collusion attacks, which are the central threat.

Using GPSW [GPSW06] as a canonical example we illustrate some of the main principles of
decryption. In their system, private keys consists of bilinear group elements for a group of prime
order p and are associated with random values ry ∈ Zp for each leaf node in the boolean formula
f . A ciphertext encrypted to descriptor x has randomness s ∈ Zp. The decryption algorithm
begins by applying a pairing operation to each “satisﬁed” leaf node and obtains e(g, g)ry s for each
satisﬁed node y. From this point onward decryption consists solely of ﬁnding if there is a linear
combination (in the exponent) of the ry values that can lead to computing e(g, g)αs which will
be the “blinding factor” hiding the message M . (The variable e(g, g)α is deﬁned in the public
parameters.) The decryption algorithm should be able to ﬁnd such a linear combination only if
f (x) = 1. Of particular note is that once the e(g, g)ry s values are computed the pairing operation

1We note that if collusions between secret key holders are bounded by a publicly known polynomially-bounded
number in advance, then even stronger results are known [SS10, GVW12]. However, throughout this paper we will
deal only with the original setting of ABE where unbounded collusions are allowed between adversarial users.

2

plays no further role in decryption. Indeed it cannot, since it is intuitively “used up” on the initial
step.

Let’s now take a closer look at how GPSW structures the private keys given a boolean formula.
Suppose in a boolean formula that there consisted an OR gate T that received inputs from gates
A and B. Then the authority would associate gate T with a value rT and gates A, B with values
rA = rB = rT to match the OR functionality. Now suppose that on a certain input assignment x
that gate A evaluates to 1, but gate B evaluates to 0. The decryptor will then learn the “decryption
value” e(g, g)srA for gate A and can interpolate up by simply by noting that e(g, g)srT = e(g, g)srA .
While this structure reﬂects an OR gate, it also has a critical side eﬀect. The decryption algorithm
also learns the decryption value e(g, g)srB for gate B even though gate B evaluates to 0 on input
x. We call such a discovery a backtracking attack.

Note that boolean formulas are circuits with fanout one. If the fanout is one, then the back-
tracking attack produces no ill eﬀect since an attacker has nowhere else to go with this information
that he has learned. However, suppose we wanted to extend this structure with circuits of fanout
of two or more, and that gate B also fed into an AND gate R. In this case the backtracking attack
would allow an attacker to act like B was satisﬁed in the formula even though it was not. This
misrepresentation can then be propagated up a diﬀerent path in the circuit due to the larger fanout.
(Interestingly, this form of attack does not involve collusion with a second user.)

We believe that such backtracking attacks are the principle reason that the functionality of
existing ABE systems has been limited to circuits of fanout one. Furthermore, we conjecture that
since the pairing operation is used up in the initial step, that there is no black-box way of realizing
general ABE for circuits from bilienar maps.

Our Results. We present a new methodology for constructing Attribute-Based Encryption sys-
tems for circuits of arbitrary fanout. Our method is described using multilinear maps. Cryptog-
raphy with multilinear maps was ﬁrst postulated by Boneh and Silverberg where they discussed
potential applications such as one round, n-way Diﬃe-Hellman key exchange. However, they also
gave evidence that it might be diﬃcult or not possible to ﬁnd useful multilinear forms within
the realm of algebraic geometry. For this reason there has existed a general reluctance among
cryptographer to explore multilinear map constructions even though in some constructions such
as the Boneh-Goh-Nissim [BGN05] slightly homomorphic encryption system, or the Boneh-Sahai-
Waters [BSW06] Traitor Tracing scheme, there appears to exist direct generalizations of bilinear
map solutions.

Very recently, Garg, Gentry, and Halvei [GGH12] announced a surprising result. Using ideal
lattices they produced a candidate mechanism that would approximate or be the moral equivalent
of multilinear maps for many applications. Speculative applications include translations of existing
bilinear map constructions and direct generalizations as well as future applications. While the
development and cryptanalysis of their tools is at a nascent stage, we believe that their result
opens an exciting opportunity to study new constructions using a multilinear map abstraction.
The promise of these results is that such constructions can be brought over to their framework or
a related future one. We believe that building ABE for circuits is one of the most exciting of these
problems due to the challenges discussed above and that existing bilinear map constructions do not
have a direct generalization.

We construct an ABE system of the Key-Policy variety where ciphertext descriptors are an
n-tuple x of boolean variables and keys are associated with boolean circuits of a max depth ℓ,

3

where both ℓ and n are polynomially bounded and determined at the time of system setup. Our
main construction exposition is for circuits that are layered (where gates at depth j get inputs
from gates at depth j − 1) and monotonic (consisting only of AND plus OR gates). Neither one of
these impacts are general result as a generic circuit can be transformed into a layered one for the
same function with a small amount of overhead. In addition, using DeMorgan’s law one can build a
general circuit from a monotone circuit with negation only appearing at the input wires. We sketch
this in Section 2. We ﬁnally note that using universal circuits we can realize “Ciphertext-Policy”
style ABE systems for circuits.

Our framework of multi-linear maps is that a party can call a group generator G(1λ, k) to obtain
a sequence of groups ~G = (G1, . . . , Gk) each of large prime2 order p > 2λ where each comes with a
canonical generator g = g1, . . . , gk. Slightly abusing notation, if i + j ≤ k we can compute a bilinear
i ∈ Gi, gb
j ) = gab
map operation on ga
i+j. These maps can be seen as implementing
multilinear maps3.
It is the need to commit to a certain k value which will require the setup
algorithm of our construction to commit to a maximum depth ℓ = k − 1. We will prove security
under a generalization of the decision BDH assumption that we call the decision k-multilinear
s Qj∈[1,k] ck
assumption. Roughly, it states that given g, gs, gc1, . . . , gck it is hard to distinguish T = g
k
from a random element of Gk.

j ∈ Gj as e(ga

i , gb

Our Techniques. As discussed there is no apparent generalization of the GPSW methods for
achieving ABE for general circuits. We develop new techniques with a focus on preventing the
backtracking attacks we described above. Intuitively, we describe our techniques as “move forward
and shift”; this replaces and subsumes the linear interpolation method of GPSW decryption. In
particular, our schemes do not rely on any sophisticated linear secret sharing schemes, as was done
by GPSW.

Consider a private key for a given monotonic4 circuit f with max depth ℓ that works over a
group sequence (G1, . . . , Gk). Each wire w in f is associated by the authority with a random value
rw ∈ Zp. A ciphertext for descriptor x will be associated with randomness s ∈ Zp. A user should
with secret key for f should be able to decrypt if and only if f (x) = 1.

The decryption algorithm works by computing gsrw

j+1 for each wire w in the circuit that evaluates
to 1 on input x. If the wire is 0, the decryptor should not be able to obtain this value. Decryption
works from the bottom up. For each input wire w at depth 1, we compute gsrw
using a very similar
mechanism to GPSW.

2

We now turn our attention to OR gates to illustrate how we prevent backtracking attacks.
Suppose wire w is the output of an OR gate with input wires A(w), B(w) at depth j. Furthermore,
suppose on a given input x the wire A(w) evaluates to true and B(w) to false so that the decryptor
srA(w)
has g
j

. The private key components associated with wire w are:

srB(w)
, but not g
j

rw−aw·rA(w)
gaw , gbw , g
j

rw−bw·rB(w)
, g
j

2We stress that our techniques do not rely on the groups being of prime order; we only need that certain ran-
domization properties hold in a statistical sense (which hold perfectly over groups of prime order). Therefore, our
techniques generalize to other algebraic settings.

3 We technically consider the existence of a set of bilinear maps {ei,j : Gi × Gj → Gi+j | i, j ≥ 1; i + j ≤ k}, but

will often abuse notation for ease of exposition.

4Recall that assuming that the circuit is monotonic is without loss of generality. Our method also applies to

general circuits that involve negations. See Section 2.

4

for random aw, bw. To move decryption onward the algorithm ﬁrst computes

This is the move forward step. Then it computes

(cid:16)

(cid:17)

e

srA(w)
gaw , g
j

= g

sawrA(w)
j+1

e

rw−aw·rA(w)
gs, g
j

= g

s(rw−awrA(w)
j+1

This is the shift step. Multiplying these together gives the desired term gsrw
j+1.

(cid:16)

(cid:17)

Let’s examine backtracking attacks in this context. Recall that the attacker’s goal would be to
srB(w)
even though wire B(w) is 0, and propagate this forward. From the output term
compute g
j
and the fourth key component the attacker can actually inverse the shift process on the B side and
obtain g
, however, since the map e works only in the “forward” direction, it is not possible
to invert the move forward step and complete the attack. The crux of our security lies in this idea.
In the main body of this paper we give our formal proof that captures this intuition.

sawrA(w)
j+1

The AND gate mechanism has a similar shift and move forward structure, but requires both
inputs for decryption. If this process is applied iteratively, to an output gate ˜w then one obtains
gsr ˜w
. A ﬁnal header portion of the key and decryption mechanism is used to obtain the message.
k
This portion is similar to prior work.

The details of our scheme and security proof are below.

2 Preliminaries

In this section, we provide some preliminaries.

2.1 General Circuits vs. Monotone Circuits

We begin by observing that there is a folklore transformation that uses De Morgan’s rule to trans-
form any general Boolean circuit into an equivalent monotone Boolean circuit, with negation gates
only allowed at the inputs. For completeness, we sketch the construction here.

Given a Boolean circuit C, consider the Boolean circuit ˜C that computes the negation of C.
Note that such a circuit can be generated by simply recursively applying De Morgan’s rule to each
gate of C starting at the output gate. Note that in this circuit ˜C each wire computes the negation
of the corresponding wire in C.

Now, we can construct a monotone circuit M by combining C and ˜C as follows: take each
negation gate in C, eliminate it, and replace the output of the negation gate by the corresponding
wire in ˜C. Do the same for negation gates in ˜C, using the wires from C. In the end, this will yield
a monotone circuit M with negation gates remaining only at the input level, as desired. The size
of M will be no more than twice the original size of C, and the depth of M will be identical to the
depth of C. The correctness of this transformation follows trivially from De Morgan’s rule.

As a result, we can focus our attention on monotone circuits. Note that inputs to the circuit
correspond to attributes, and since we are in the “small universe” setting, we can simply introduce
explicit attributes corresponding to the negation of attributes not present.

5

2.2 Multi-linear maps

We assume the existence of a group generator G, which takes as input a security parameter n and a
positive integer k to indicate the number of allowed pairing operations. G(1λ, k) outputs a sequence
of groups ~G = (G1, . . . , Gk) each of large prime order p > 2λ. In addition, we let gi be a canonical
generator of Gi (and is known from the group’s description). We let g = g1.

We assume the existence of a set of bilinear maps {ei,j : Gi × Gj → Gi+j | i, j ≥ 1; i + j ≤ k}.

The map ei,j satisﬁes the following relation:

We observe that one consequence of this is that ei,j(gi, gj) = gi+j for each valid i, j.
When the context is obvious, we will sometimes abuse notation drop the subscripts i, j, For

ei,j

i , gb
ga
j
(cid:16)

(cid:17)

= gab
i+j

: ∀a, b ∈ Zp

example, we may simply write:

e

i , gb
ga
j

= gab
i+j

(cid:17)
We deﬁne the decision k-multilinear problem as follows. A challenger runs G(1λ, k). Then it

(cid:16)

picks random s, c1, . . . , ck.

s Qj∈[1,k] ak
from a random group element in Gk.
g, gs, gc1, . . . , gck it is hard to distinguish T = g
k
The decision k-multilinear assumption is that no poly-time attacker can win this game with

non-negligible advantage in λ.

2.3 Circuit Notation

We now deﬁne our notation for circuits that adapts the model and notation of Bellare, Hoang, and
Rogaway [BHR12] (Section 2.3). For our application we restrict our consideration to certain classes
of boolean circuits. First, our circuits will have a single output gate. Next, we will consider layered
circuits. In a layered circuit a gate at depth j will receive both of its inputs from wires at depth
j − 1. Finally, we will restrict ourselves to monotonic circuits where gates are either AND or OR
gates of two inputs. 5

Our circuits will be a ﬁve tuple f = (n, q, A, B, GateType). We let n be the number of inputs
and q be the number of gates. We deﬁne inputs = {1, . . . , n}, Wires = {1, . . . , n + q}, and Gates =
{n + 1, . . . , n + q}. The wire n + q is the designated output wire. A : Gates → Wires/outputwire
is a function where A(w) identiﬁes w’s ﬁrst incoming wire and B : Gates → Wires/outputwire is a
function where B(w) identiﬁes w’s second incoming wire. Finally, GateType : Gates → {AND, OR}
is a function that identiﬁes a gate as either an AND or OR gate.

We require that w > B(w) > A(w). We also deﬁne a function depth(w) where if w ∈ inputs
depth(w) = 1 and in general depth(w) of wire w is equal to the shortest path to an input wire
plus 1. Since our circuit is layered we require that for all w ∈ Gates that if depth(w) = j then
depth(A(w)) = depth(B(w)) = j − 1.

We will abuse notation and let f (x) be the evaluation of the circuit f on input x ∈ {0, 1}n. In

addition, we let fw(x) be the value of wire w of the circuit on input x.

5 These restrictions are mostly useful for exposition and do not impact functionality. General circuits can be built
from non-monotonic circuits. In addition, given a circuit an equivalent layered exists that is larger by at most a
polynomial factor.

6

3 Our Construction

We now describe our construction. Our construction is of the Key-Policy form where a key gen-
eration algorithm takes in the description of a circuit f and encryption takes in an input x and
message M . A user with secret key for f can decrypt if and only if f (x) = 1. The system is of the
“public index” variety in that only the message M is hidden while x can be eﬃciently discovered
from the ciphertext.

The setup algorithm will take as inputs a maximum depth ℓ of all the circuits as well as the
input size n for all ciphertexts. All circuits f in our system will be of depth ℓ (have the outputgate
at depth ℓ) and be layered as discussed in Section 2.3. Using layered circuits and having all circuits
be of the same depth is primarily for ease of exposition, as we believe that our construction could
directly be adapted to the general case. The fact that setup deﬁnes a maximum depth ℓ is more
fundamental as the algorithm deﬁnes a k = ℓ + 1 group sequence a k pairings.

Setup(1λ, n, ℓ) The setup algorithm takes as input, a security parameter λ, the maximum depth
ℓ of a circuit, and the number of boolean inputs n.

It then runs G(1λ, k = ℓ + 1) and of groups ~G = (G1, . . . , Gk) of prime order p, with canonical

generators g1, . . . , gk. We let g = g1. Next, it chooses random α ∈ Zp and h1, . . . , hℓ ∈ G1.

The public parameters, PP, consist of the group sequence description plus:

The master secret key MSK is (gk−1)α.

gα
k , h1, . . . , hℓ

Encrypt(PP, x ∈ {0, 1}n, M ∈ {0, 1}) The encryption algorithm takes in the public parameters,
an descriptor input x ∈ {0, 1}n, and a message bit M ∈ {0, 1}.

The encryption algorithm chooses a random s. If M = 0 it sets CM to be a random group

element in Gk; otherwise it lets CM = (gα

k )s. Next, let S be the set such of i such that xi = 1.

The ciphertext is created as

CT = (CM , gs, ∀i ∈ S Ci = hs
i )

KeyGen(MSK, f = (n, q, A, B, GateType)) The algorithm takes in the master secret key and a
description f of a circuit. Recall, that the circuit has n + q wires with n input wires, q gates and
the wire n + q designated as the output wire.

The key generation algorithm chooses random r1, . . . , rn+q ∈ Zp, where we think of randomness

rw as being associated with wire w. The algorithm produces a “header” component

KH = (gk−1)α−rn+q

Next, the algorithm generates key components for every wire w. The structure of the key
components depends upon if w is an input wire, an OR gate, or an AND gate. We describe how it
generates components for each case.

• Input wire

By our convention if w ∈ [1, n] then it corresponds to the w-th input. The key generation
algorithm chooses random zw ∈ Zp.

7

The key components are:

Kw,1 = grw hzw

w , Kw,2 = g−zw

• OR gate

Suppose that wire w ∈ Gates and that GateType(w) = OR. In addition, let j = depth(w)
be the depth of wire w. The algorithm will choose random aw, bw ∈ Zp. Then the algorithm
creates key components:

rw−aw·rA(w)
Kw,1 = gaw , Kw,2 = gbw , Kw,3 = g
j

rw−bw·rB(w)
, Kw,4 = g
j

• AND gate

Suppose that wire w ∈ Gates and that GateType(w) = AND. In addition, let j = depth(w)
be the depth of wire w. The algorithm will choose random aw, bw ∈ Zp.

rw−aw·rA(w)−bw·rB(w)
Kw,1 = gaw , Kw,2 = gbw , Kw,3 = g
j

We will sometimes refer to the Kw,3, Kw,4 of the AND and OR gates as the “shift” components.

This terminology will take on more meaning when we see how they are used during decryption.

The secret key SK output consists of the description of f , the header component KH and the

key components for each wire w.

Decrypt(SK, CT) Suppose that we are evaluating decryption for a secret key associated with
a circuit f = (n, q, A, B, GateType) and a cipherext with input x. We will be able to decrypt if
f (x) = 1.

We begin by observing that the goal of decryption should be to compute gαs
k

such that we can
test if this is equal to CM . The algorithm begins with a header computation and lets First, there is
a header computation where we compute E′ = e(KH ), gs) = e(g
Our goal
rn+q·s
is now reduced to computing g
k

−rn+q·s
, gs) = gαs
k g
k

α−rn+q
k−1

.

Next, we will evaluate the circuit from the bottom up. Consider wire w at depth j; if fw(x) = 1
then, our algorithm will compute Ew = (gj+1)srw . (If fw(x) = 0 nothing needs to be computed for
that wire.) Our decryption algorithm proceeds iteratively starting with computing E1 and proceeds
in order to ﬁnally compute En+q. Computing these values in order ensures that the computation
on a depth j − 1 wire (that evaluates to 1) will be deﬁned before computing for a depth j wire. We
show how to compute Ew for all w where fw(x) = 1, again breaking the cases according to whether
the wire is an input, AND or OR gate.

• Input wire

By our convention if w ∈ [1, n] then it corresponds to the w-th input. Suppose that xw =
fw(x) = 1. The algorithm computes:

Ew = e(Kw,1, gs) · e(Kw,2, Cw) = e(grw hzw

w , gs) · e(g−zw , hs

w) = gsrw

2

We observe that this mechanism is similar to many existing ABE schemes.

• OR gate

Consider a wire w ∈ Gates and that GateType(w) = OR. In addition, let j = depth(w) be

8

the depth of wire w. Suppose that fw(x) = 1. If fA(w)(x) = 1 (the ﬁrst input evaluated to 1)
then we compute:

srA(w)
Ew = e(EA(w), Kw,1) · e(Kw,3, gs) = e(g
j

rw −aw·rA(w)
, gaw ) · e(g
j

, gs) = (gj+1)srw

Alternatively, if fA(w)(x) = 0, but fB(w)(x) = 1, then we compute:

srB(w)
Ew = e(EB(w), Kw,2) · e(Kw,4, gs) = e(g
j

rw−bw·rB(w)
, gbw ) · e(g
j

, gs) = (gj+1)srw

Let’s exam this mechanism for the case where the ﬁrst input is 1 (fA(w)(x) = 1). In this case
the algorithm “moves” the value EA(w) from group Gj to group Gj+1 when pairing it with
Kw,1. It then multiplies it by e(Kw,3, gs) which “shifts” that result to Ew.
Suppose that fA(w)(x) = 1, but fB(w)(x) = 0. A critical feature of the mechanism is that
an attacker cannot perform a “backtracking” attack to compute EB(w). The reason is that
the pairing operation cannot be reverse to go from group Gj+1 to group Gj. If this were not
the case, it would be debilitating for security as gate B(w) might have fanout greater than 1.
This type of backtracking attacking is why existing ABE constructions are limited to circuits
with fanout of 1.

• AND gate

Consider a wire w ∈ Gates and that GateType(w) = AND. In addition, let j = depth(w)
be the depth of wire w. Suppose that fw(x) = 1. Then fA(w)(x) = fB(w)(x) = 1 and we
compute:

Ew = e(EA(w), Kw,1) · e(EB(w), Kw,2) · e(Kw,3, gs)

srA(w)
= e(g
j

srB(w)
, gaw ) · e(g
j

rw−aw·rA(w)−cw·rB(w)
, gbw ) · e(g
j

, gs) = (gj+1)srw

rn+q·s
If the f (x) = fn+q(x) = 1, then the algorithm will compute En+q = g
k

. It ﬁnally computes
and tests if this equals CM , outputting M = 1 if so and M = 0 otherwise.

E′ · En+q = gαs
k
Correctness holds with high probability.

A Few Remarks We end this section with a few remarks. First, the encryption algorithm takes
In this setting we could imagine encoding a longer message by
as input a single bit message.
XORing it with the hash of gαs
k . However, we used bit encryption with a testability function to
better match the lattice translation of the next section.

Our OR and AND key components respectively have one and two “shift” components. It is
conceivable to have a construction with one shift component for the OR and none for the AND.
However, we designed it this way since it made the exposition of our proof (in particular the
distribution of private keys) easier.

Finally, our construction uses a layered circuit, where a wire at depth j gets its inputs from
depth j′ = j − 1. We could imagine a small modiﬁcation to our construction which allowed j′ to be
of any depth less than j. Suppose this were the case for the ﬁrst input. Then instead of Kw,1 = gaw
1
we might more generally let Kw,1 = (gj−j′)aw . However, we stick to describing and proving the
layered case for simplicity.

9

4 Proof of Security

We prove (selective) security in the security model given by GPSW [GPSW06], where the input
access structures are monotonic circuits. For a circuit of max size k − 1 we prove security under
the decision k-multilinear assumption.

We show that if there exist a poly-time attacker A on our ABE system for circuits of depth ℓ
and inputs of length n in the selective security game then we can construct a poly-time algorithm
on the decision ℓ + 1-multilinear assumption with non-neglgibile advantage. We describe how B
interacts with A.

Init B ﬁrst receives the ℓ + 1-multilinear problem where it is given the group description ~G =
s Qj∈[1,k] aj
(G1, . . . , Gk) and an problem instance g, gs, gc1, . . . , gck , T . T is either g
or a random
k
group element in Gk. (Note we slightly changed the variable names in the problem instance to
better suit our proof.)

Next, the attacker declares the challenge input x∗ ∈ {0, 1}n.

Setup B chooses random y1, . . . , yn ∈ Zp. For i ∈ [1, n] set

hi =

gyi
gyi+c1

(

if x∗
if x∗

i = 1
i = 0

Remark. Note that over Zp, the above choices of hi are distributed identically with the “real life”
distribution. More generally, what we need is that gyi is statistically close to, or indistinguishable
from, gyi+c1.

Next, B sets gα

ξ+Qi∈[1,k] ci
k = g
k

, where ξ is chosen randomly. It computes this using gc1, . . . , gck

from the assumption, by means of the iterated use of the pairing function.
ξ+Qi∈[1,k] ci
Remark. Here we need that g
k
This holds perfectly over Zp.

is statistically close to, or indistinguishable from, gξ
k.

Challenge Ciphertext Let S∗ ⊆ [1, n] be the set of input indices where x∗
challenge ciphertext as:

i = 1. B creates the

CT = (T, gs, ∀j ∈ S∗ Ci = (gs)yj )

s Qj∈[1,k] ack
If T = g
k

then this is an encryption of 1; otherwise if T was chosen random in Gk

then w.h.p. it is an encryption of 0.

KeyGen Phase Both key generation phases are executed in the same manner by the reduc-
tion algorithm. Therefore, we describe them once here. The attacker will give a circuit f =
(n, q, A, B, GateType) to the reduction algorithm such that f (x∗) = 0.

We can think of the proof as having some invariant properties on the depth of the gate we are
looking at. Consider a gate w at depth j and the simulators viewpoint (symbolically) of rw. If
fw(x∗) = 0, then the simulator will view rw as the term c1 · c2 · · · cj+1 plus some additional known
randomization terms. If fw(x∗) = 1, then the simulator will view rw as the 0 plus some additional
known randomization terms. If we can keep this property intact for simulating the keys up the

10

circuit, the simulator will view rn+q as c1 · c2 · · · cℓ . This will allow for it to simulate the header
component KH by cancellation.

We describe how to create the key components for each wire w. Again, we organize key com-

ponent creation into input wires, OR gates, and AND gates.

• Input wire

Suppose w ∈ [1, n] and is therefore by convention an input wire.
If (x∗)w = 1 then we choose rw and zw at random (as is done honestly). The key components
are:

(Kw,1 = grw hzw

w , Kw,2 = gzw )

If (x∗)w = 0 then we let rw = c1c2 + ηi and zw = −c2 + νi, where ηi and νi are randomly
chosen elements. The key components are:
(Kw,1 = gc1c2+ηw h−c2+νw

, Kw,2 = g−c2+νw ) = (g−c2yw+ηw+(yw+c1)νw , g−c2+νw )

w

Note a cancellation occurred that allowed for the ﬁrst term to be computed. Observe that in
both of these values are simulated consistent with our invariant.
Remark. Here we need that g−c2yw+ηw+(yw+c1)νw is appropriately close to a randomly chosen
element. This holds perfectly over Zp.

• OR gate

Now we consider a wire w ∈ Gates and that GateType(w) = OR.
In addition, let j =
depth(w) be the depth of wire w. If fw(x∗) = 1, then we simply set aw, bw, rw at random to
values chosen by B. Then the algorithm creates key components:

rw−aw·rA(w)
Kw,1 = gaw , Kw,2 = gbw , Kw,3 = g
j

rw−bw·rB(w)
, Kw,4 = g
j

If fw(x∗) = 0, then we set aw = cj+1 + ψw and bw = cj+1 + φw and rw = c1 · c2 · · · cj+1 + ηw,
where ψw, φw, ηw are chosen randomly. Then the algorithm creates key components:

Kw,1 = gcj+1+ψw , Kw,2 = gcj+1+ψw ,

ηw−cj+1ηA(w)−ψw(c1···cj+ηA(w))
Kw,3 = g
j

ηw−cj+1ηB(w)−φw(c1···cj+ηB(w))
, Kw,4 = g
j

B is able to create the last two key components due to a cancellation. Since both the A(w)
and B(w) gates evaluated to 0 we had rA(w) = c1 · · · cj + ηA(w) and similarly for rB(w). Note
c1···cj
that computing g
j

is possible using the multi-linear maps.

ηw−ψw(c1···cj)
Remark. Here we need that g
j
element (the given terms dominate the others). This holds perfectly over Zp.

is appropriately close to a randomly chosen

• AND gate

Now we consider a wire w ∈ Gates and that GateType(w) = OR.
depth(w) be the depth of wire w.
If fw(x∗) = 1, then we simply set aw, bw, rw at random to values known by B. Then the
algorithm creates key components:

In addition, let j =

rw−aw·rA(w)−bw·rB(w)
Kw,1 = gaw , Kw,2 = gbw , Kw,3 = g
j

11

If fw(x∗) = 0 and fA(w)(x∗) = 0, then B sets aw = cj+1+ψw, bw = φw and rw = c1·c2 · · · cj+1+
ηw, where ψw, φw, ηw are chosen randomly. Then the algorithm creates key components:

ηw−ψwc1···cj−(cj+1+ψw)ηA(w)−φw(rB(w))
Kw,1 = gcj+1+ψw , Kw,2 = gφw , Kw,3 = g
j

B can create the last component due to cancellation. Since the A(w) gate evaluated to 0, we
rB(w)
is always computable regardless of whether
have rA(w) = c1 · c2 · · · cj + ηA(w). Note that g
j
c1···cj
fA(w)(x∗) evaluated to 0 or 1, since g
is always computable using the multilinear maps.
j
The case where fB(w)(x∗) = 0 and fA(w)(x∗) = 1 is performed in a symmetric to what is
above, with the roles of aw and bw reversed.

ηw−(ψw+φw)·(c1···cj)
Remark. Here we need that g
j
element (the given terms dominate the others). This holds perfectly over Zp.

is appropriately close to a randomly chosen

For the output gate we chose ηw at random. Thus, at the end we have rn+q =

i∈[1,k] ci + ηn+q
for the output gate. This gives us a ﬁnal cancellation in computing the “header” component of the
key as KH = (gk−1)α−rn+q = (gk−1)ξ−ηw .

Q

Guess B receives back the guess M ′ ∈ {0, 1} of the message from A. If M ′ = 1 it guesses that T
is a tuple; otherwise, it guesses that it is random.

References

[BGN05] Dan Boneh, Eu-Jin Goh, and Kobbi Nissim. Evaluating 2-dnf formulas on ciphertexts.

In TCC, pages 325–341, 2005.

[BHR12] Mihir Bellare, Viet Tung Hoang, and Phillip Rogaway. Foundations of garbled circuits.

Cryptology ePrint Archive, Report 2012/265, 2012. http://eprint.iacr.org/.

[BSW06] Dan Boneh, Amit Sahai, and Brent Waters. Fully collusion resistant traitor tracing

with short ciphertexts and private keys. In EUROCRYPT, 2006.

[CC09]

Melissa Chase and Sherman S. M. Chow.
Improving privacy and security in multi-
authority attribute-based encryption. In ACM Conference on Computer and Commu-
nications Security, pages 121–130, 2009.

[Cha07] Melissa Chase. Multi-authority attribute based encryption. In TCC, pages 515–534,

2007.

[GGH12]

Sanjam Garg,
from ideal
on Lattices.,
http://crypto.di.uminho.pt/schoolslides/Day4_Session2_Halevi.pdf.

ECRYPT II Summer School

Craig Gentry,

Multilinear maps
2012.

Shai Halevi.

lattices.

and

[GPSW06] Vipul Goyal, Omkant Pandey, Amit Sahai, and Brent Waters. Attribute-based encryp-
tion for ﬁne-grained access control of encrypted data. In ACM Conference on Computer
and Communications Security, pages 89–98, 2006.

12

[GVW12] Sergey Gorbunov, Vinod Vaikuntanathan, and Hoeteck Wee. Functional encryption
In CRYPTO, pages 162–179,

with bounded collusions via multi-party computation.
2012.

[LOS+10] Allison B. Lewko, Tatsuaki Okamoto, Amit Sahai, Katsuyuki Takashima, and Brent
Waters. Fully secure functional encryption: Attribute-based encryption and (hierarchi-
cal) inner product encryption. In EUROCRYPT, pages 62–91, 2010.

[LW11]

[LW12]

[OT10]

[PRV12]

[SS10]

Allison B. Lewko and Brent Waters. Decentralizing attribute-based encryption.
EUROCRYPT, pages 568–588, 2011.

In

Allison B. Lewko and Brent Waters. New proof methods for attribute-based encryption:
Achieving full security through selective techniques. In CRYPTO, pages 180–198, 2012.

Tatsuaki Okamoto and Katsuyuki Takashima. Fully secure functional encryption with
general relations from the decisional linear assumption. In CRYPTO, pages 191–208,
2010.

Bryan Parno, Mariana Raykova, and Vinod Vaikuntanathan. How to delegate and
In TCC,
verify in public: Veriﬁable computation from attribute-based encryption.
pages 422–439, 2012.

Amit Sahai and Hakan Seyalioglu. Worry-free encryption: functional encryption with
public keys. In ACM Conference on Computer and Communications Security, pages
463–472, 2010.

[SW05]

Amit Sahai and Brent Waters. Fuzzy identity-based encryption.
pages 457–473, 2005.

In EUROCRYPT,

13
