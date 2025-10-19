# Automated Symbolic Proofs of Observational Equivalence

David Basin

Inst. of Information Security

Dept. of Computer Science

ETH Zurich, Switzerland

basin@inf.ethz.ch

Jannik Dreier

Inst. of Information Security

Dept. of Computer Science

ETH Zurich, Switzerland

jannik dreier@inf.ethz.ch

Ralf Sasse

Inst. of Information Security

Dept. of Computer Science

ETH Zurich, Switzerland

ralf.sasse@inf.ethz.ch

# ABSTRACT

Many cryptographic security definitions can be naturally formulated as observational equivalence properties. However, existing automated tools for verifying the observational equivalence of cryptographic protocols are limited: they do not handle protocols with mutable state and an unbounded number of sessions. We propose a novel definition of observational equivalence for multiset rewriting systems. We then extend the TAMARIN prover, based on multiset rewriting, to prove the observational equivalence of protocols with mutable state, an unbounded number of sessions, and equational theories such as Diffie-Hellman exponentiation. We demonstrate its effectiveness on case studies, including a stateful TPM protocol.

# Categories and Subject Descriptors

D.2.4 [Software/Program Verification]: Formal methods; K.4.4 [Electronic Commerce]: Security

# General Terms

Security, Verification

# Keywords

Protocol verification, observational equivalence, symbolic model

# 1. INTRODUCTION

Security protocols are the backbone of secure communication in open networks. It is well known that their design is error-prone and formal proofs can increase confidence in their correctness. Most tool-supported proofs have focused on trace properties, like secrecy as reachability and authentication as correspondence. But observational equivalence has received increasing attention and it is frequently used to express security properties of cryptographic protocols. Examples include stronger notions of secrecy and privacy-related

properties of voting and auctions [12, 14, 15, 16], game-based notions such as ciphertext indistinguishability [5], and authenticated key-exchange security [6, 18].

Our focus in this paper is on symbolic models [4] for observational equivalence. The key advantage of using a symbolic model is that it enables a higher degree of automation in tools [9, 11, 8, 7, 25] for protocol analysis. These tools can quickly find errors in protocols or demonstrate their correctness with respect to symbolic abstractions. Moreover, they do not require a manual, tedious, and error-prone proof for each protocol. Unfortunately, none of the above tools are capable of analyzing protocols with mutable state for an unbounded number of sessions with respect to a security property based on observational equivalence. Note that mutable state is a key ingredient for many kinds of protocols and systems, for example to specify and analyze security APIs for hardware security modules [19].

In this paper, we develop a novel and general definition of observational equivalence in the symbolic setting of multiset rewriting systems. We present an algorithm suitable for protocols with mutable state, an unbounded number of sessions, as well as equational properties of the cryptographic operations, such as Diffie-Hellman exponentiation. Our algorithm is sound but not complete, yet it succeeds on a large class of protocols. We illustrate this through case studies using our implementation of the algorithm in the TAMARIN prover.

As case studies we verify the untraceability of an RFID protocol, and find an attack on the TPM_Envelope protocol when using deterministic encryption. Note that some protocols, such as TPM_Envelope, have been analyzed before with symbolic methods [13]. However, their analyses were carried out with respect to weaker trace-based security properties such as the unreachability of a state where the adversary can derive secrets. Formulating security properties in terms of observational equivalence is much closer to the properties used in game-based cryptographic proofs than trace properties are. For example, game-based protocol analysis often uses the standard test [21] of distinguishing real-or-random, where the adversary is unable to distinguish the real secret from an unrelated randomly generated value.

Contribution. We give a novel definition of observational equivalence in the multiset rewriting framework and an associated algorithm which is the first that supports mutable state, an unbounded number of sessions, and Diffie-Hellman exponentiation. We implement this algorithm in an extension of the TAMARIN prover and we demonstrate its practicality in different case studies that illustrate its features. The resulting proofs are largely automated, with limited

manual input needed to select proof strategies in some cases.

Structure. We introduce our general system model based on multiset rewriting in Section 2. We motivate and define observational equivalence for multiset rewrite systems in Section 3. We show how to prove observational equivalence in Section 4 and sketch its implementation in the TAMARIN prover. Afterwards we present our case studies in Section 5. We close with related work and draw conclusions in Section 6.

# 2. PRELIMINARIES AND MODEL

Let  $S^*$  denote the set of sequences over  $S$ . For a sequence  $s$ , we write  $s_i$  for its  $i$ -th element,  $|s|$  for its length, and  $idx(s) = \{1, \dots, |s|\}$  for the set of its indices. We use  $[]$  to denote the empty sequence,  $[s_1, \dots, s_k]$  to denote the sequence  $s$  of length  $k$ , and  $s \cdot s'$  to denote the concatenation of the sequences  $s$  and  $s'$ .

We specify properties of functions by equations. Given a signature  $\Sigma_{Fun}$  of functions and a set  $V$  of variables,  $T_{\Sigma_{Fun}}(V)$  denotes the set of terms built using functions from  $\Sigma_{Fun}$  and variables from  $V$ . Terms without variables are called ground terms and denoted  $T_{\Sigma_{Fun}}$ . An equation over the signature  $\Sigma_{Fun}$  is an unordered pair of terms  $s, t \in T_{\Sigma_{Fun}}(V)$ , written  $s \simeq t$ . An equational presentation is a pair  $\mathcal{E} = (\Sigma_{Fun}; E)$  of a signature  $\Sigma_{Fun}$  and a set of equations  $E$ . The corresponding equational theory  $=_{\mathcal{E}}$  is the smallest  $\Sigma_{Fun}$ -congruence containing all instances of the equations in  $E$ . We often leave the signature  $\Sigma_{Fun}$  implicit and identify the equations  $E$  with the equational presentation  $\mathcal{E}$ . Similarly, we use  $=_{E}$  for the equational theory  $=_{\mathcal{E}}$ . We say that two terms  $s$  and  $t$  are equal modulo  $E$  iff  $s = _{E} t$ . We use the subscript  $E$  to denote the usual operations on sets, sequences, and multisets where equality is modulo  $E$  instead of syntactic equality. For example, we write  $\in_{E}$  for set membership modulo  $E$ .

EXAMPLE 1. To model symmetric key encryption, let  $\Sigma_{Fun}$  be the signature consisting of the functions  $\mathsf{enc}(\cdot ,\cdot)$  and  $\mathsf{dec}(\cdot ,\cdot)$  together with the equation  $\mathsf{dec}(\mathsf{enc}(x,k),k)\simeq x$

We model systems using multiset rewrite rules. These rules manipulate multisets of facts which model the current state of the system, with terms as arguments. Formally, given a signature  $\Sigma_{Fun}$  and a (disjoint) set of fact symbols  $\Sigma_{Fact}$ , we define  $\Sigma = \Sigma_{Fun} \cup \Sigma_{Fact}$ , and we define the set of facts as  $\mathcal{F} = \{F(t_1, \ldots, t_n) | t_i \in T_{\Sigma_{Fun}}, F \in \Sigma_{Fact} \text{ of arity } n\}$ . We assume that  $\Sigma_{Fact}$  is partitioned into linear and persistent fact symbols; a fact  $F(t_1, \ldots, t_n)$  is called linear if its function symbol  $F$  is linear, and persistent if  $F$  is persistent. Linear facts model resources that can only be consumed once, whereas persistent facts can be consumed as often as needed. We denote by  $\mathcal{F}^{\sharp}$  the set of finite multisets built using facts from  $\mathcal{F}$ , and by  $\mathcal{G}^{\sharp}$  the set of multisets of ground facts.

The system's possible state transitions are modeled by labeled multiset rewrite rules. A labeled multiset rewrite rule is a tuple  $(id, l, a, r)$ , written  $id: l \rightarrow [a] \rightarrow r$ , where  $l, a, r \in \mathcal{F}^\sharp$  and  $id \in \mathcal{I}$  is a unique identifier. Given a rule  $ri = id: l \rightarrow [a] \rightarrow r$ ,  $name(ri) = id$  denotes its name,  $prems(ri) = l$  its premises,  $acts(ri) = a$  its actions, and  $concs(ri) = r$  its conclusions. Finally  $ginsts(R)$  denotes the ground instances of a set  $R$  of multiset rewrite rules,  $lfacts(l)$  is the multiset of all linear facts in  $l$ , and  $pfacts(l)$  is the set of all persistent facts in  $l$ . We use  $mset(s)$  to highlight that  $s$  is a multiset,

and we use set(s) for the interpretation of  $s$  as a set, even if it is a multiset. We use regular set notation  $\{\cdot\}$  for multisets as well, whenever it is clear from the context whether it is a set or a multiset.

EXAMPLE 2. The following multiset rewrite rules describe a system that constructs terms containing nested applications of the functions  $\text{one}(\cdot)$  and  $\text{two}(\cdot)$  inside a fact built with the symbol  $M$  using the first three rules below. Using the final rule,  $E_{\text{check}}$ , the system can compare a constructed term with the value stored in the  $\ln_{Env}(\cdot)$  fact.

$$
\begin{array}{l} E n v = \left\{\quad E _ {n u l l}: - [ ] \rightarrow M (n u l l), \right. \\ E _ {\text {o n e}}: M (x) - [ ] \rightarrow M (\text {o n e} (x)), \\ E _ {t w o}: M (x) \longrightarrow M (t w o (x)), \\ E _ {\text {c h e c k}}: M (x), \operatorname {I n} _ {\text {E n v}} (x) - [ ] \rightarrow \operatorname {O u t} _ {\text {E n v}} (\text {t r u e}) \quad \} \\ \end{array}
$$

In our semantics of multiset rewriting, we associate each fact  $F$  with a recipe  $\text{recipe}(F)$ , representing how this fact was derived. This will be important for defining observational equivalence later. Specifically, we define a sequence of the premises  $seq^{\leq}(l)$  and conclusions  $seq^{\leq}(r)$  of a rule  $id: l \rightarrow [a] \rightarrow r$  by ordering all facts under the total order  $\leq$ . Usually,  $\leq$  will just be the lexicographic order, where if the same fact symbol appears repeatedly, we order the instances of each such fact lexicographically by the terms inside the fact. If these terms are also identical, the facts can appear in any order. Given a rule  $id: l \rightarrow [a] \rightarrow r$ , for a fact  $F \in r$ , where  $k$  is the index of  $F$  in  $seq^{\leq}(r)$ , and  $l_1, \ldots, l_n = seq^{\leq}(l)$ , we have

$$
\operatorname {r e c i p e} (F) = i d _ {k} \left(\text {n e w v a r s} (F), \left[ \operatorname {r e c i p e} \left(l _ {1}\right), \dots , \operatorname {r e c i p e} \left(l _ {n}\right) \right]\right),
$$

where  $newvars(F)$  denotes the list of new variables. New variables are those that appear in  $F$  but not in any of the premises. Thus, we include their instantiations, e.g.,  $\left[\frac{a}{x}\right]$  for the list containing the new variable  $x$  instantiated with  $a$ . This list is ordered by the appearance of the new variables inside  $F$ . This definition requires computing the recipes for the facts  $l_1,\ldots ,l_n$  recursively. Moreover, by abuse of notation, we define the recipe of a rule  $id$  as

$$
\begin{array}{l} \operatorname {r e c i p e} (i d) = \quad i d ([ \text {n e w v a r s} (r _ {1}), \dots , \text {n e w v a r s} (r _ {m}) ], \\ [ \operatorname {r e c i p e} (l _ {1}), \dots , \operatorname {r e c i p e} (l _ {n}) ]) \\ \end{array}
$$

where  $r_1, \ldots, r_m = seq^{\leq}(r)$ . It consists of the list of lists of new variables and the list of all recipes of the premises. We denote by  $\rho$  the set of all recipes of rules.

The semantics of a set of multiset rewrite rules  $P$  are given by a labeled transition relation  $\rightarrow_{P} \subseteq \mathcal{G}^{\sharp} \times (\mathcal{G}^{\sharp} \times \rho) \times \mathcal{G}^{\sharp}$ , defined by the transition rule:

$$
\begin{array}{l} r i = i d: l \leftarrow [ a ] \rightarrow r \in_ {E} g i n s t s (P) \\ l f a c t s (l) \subseteq^ {\sharp} S \quad p f a c t s (l) \subseteq S \\ S \xrightarrow [ \text {r e c i p e} (i d) ]{\text {s e t} (a)} _ {P} \left(\left(S \backslash^ {\sharp} \operatorname {l f a c t s} (l)\right) \cup^ {\sharp} \operatorname {m s e t} (r)\right) \\ \end{array}
$$

Note that the initial state of an LTS derived from multiset rewrite rules is the empty set of facts  $\emptyset$ . Each transition transforms a multiset of facts  $S$  into a new multiset of facts, according to the rewrite rule used. Moreover each transition is labeled by the actions  $a$  of the rule, as well as the rule's recipe recipe(id). These labels are used in our definition of observational equivalence below, for example that each interface transition must be simulated by the same transition. Since we perform multiset rewriting modulo  $E$ , we use  $\in_{E}$

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/87608aa7-e182-442c-b893-56afa40e9c5f/26ae39cddee5db6b0f4d2ef461feb39bc2c1db88d1900168b7daa9c7dfa8e7af.jpg)  
Figure 1: System model

for the rule instance. As linear facts are consumed upon rewriting, we use multiset inclusion, written  $\subseteq^{\sharp}$ , to check that all facts in  $l\text{facts}(l)$  occur sufficiently often in  $S$ . For persistent facts, we only check that each fact in  $p\text{facts}(l)$  occurs in  $S$ . To obtain the successor state, we remove the consumed linear facts and add the generated facts.

EXAMPLE 3 (PAIRS). Consider two systems, where the first system outputs a pair of identical values

$$
S _ {A} = \left\{\begin{array}{l l}A: - [ ] \rightarrow \operatorname {O u t} _ {\text {S y s}} ((x, x))&\end{array}\right.
$$

and the second system may output two different values

$$
S _ {B} = \left\{\begin{array}{l l}B: - [ ] \rightarrow \operatorname {O u t} _ {\text {S y s}} ((x, y))&\end{array}\right\}.
$$

In  $S_A$ , we have that

$$
\emptyset \quad \xrightarrow [ A ([ \{m / x \} ], ]) \left\{\operatorname {O u t} _ {\text {S y s}} ((m, m)) \right\}.
$$

In  $S_B$ , we can either take a similar transition

$$
\varnothing \xrightarrow [ B ([ \{m / x , m / y \} ], ]) {O u t _ {\text {S y s}} ((m, m))}
$$

or alternatively

$$
\varnothing \quad \xrightarrow [ B ([ \{m / x , n / y \} ], [ ]) ]{} \left\{\operatorname {O u t} _ {\text {S y s}} ((m, n)) \right\}.
$$

# 3. OBSERVATIONAL EQUIVALENCE

Observational equivalence expresses that two systems appear the same to the environment. This can be used to specify security properties such as the inability of an attacker to distinguish between two instances of a protocol. It also has applications in system verification, for example in formalizing that the environment sees no difference between interacting with an ideal system or a concrete implementation. To define observational equivalence, we must model the system, the environment, and their interface.

In our model, depicted in Fig. 1, we model both the System Sys and the environment Env using multiset rewrite rules. We require that the sets of facts and rules used by the system and the environment are disjoint, and that their signatures provide "communication facts" OutSys, InSys, OutEnv, and InEnv as an interface for interaction. Their interaction is described by the following interface rules.

$$
\begin{array}{l} O U T = \{O U T: O u t _ {S y s} (M) - [ \mathrm {O} ] \rightarrow \ln_ {E n v} (M) \} \\ I N = \{I N: \operatorname {O u t} _ {E n v} (M) - [ I ] \rightarrow \ln_ {S y s} (M) \} \\ I F = O U T \cup I N \\ \end{array}
$$

The OUT rule forwards the system's output to the environment's input and the IN rule forwards the environment's output to the system's input.

In our interface rules, each input and output is labeled using the action  $\mathsf{O}$ , for system output, or  $\mathsf{l}$ , for system input. We model that the environment can only observe these interactions, but not the internal state or transitions within the system, which should be invisible to the environment. We reflect this in the recipes by defining the recipe of the  $\ln_{Env}(M)$  fact as a conclusion of the OUT-rule differently from other facts in the system or environment rules. Namely, we define  $\text{recipe}(\ln_{Env}(M)) = OUT_1([], x)$ , where  $x$  is a new variable. Similarly we define the recipe of the rule as  $\text{recipe}(OUT) = OUT([], x)$ . This replaces the recipe of the  $\text{Out}_{Sys}(M)$  fact, which is considered to be internal to the system, with a variable. Note that this replacement makes the book-keeping of recipes inside the system unnecessary; however we keep them in our formalization as it simplifies the definition of the LTS as we therefore do not need to distinguish between system and environment transitions.

EXAMPLE 4 (PAIRS REVISITED). Consider the two systems from Example 3 and the following environment, which can check whether the two values in a pair are equal:

$$
E n v = \left\{\begin{array}{l}C: I n _ {E n v} (x, x) - [ ] \rightarrow O u t _ {E n v} (t r u e)\end{array}\right\}.
$$

Then in  $S_A \cup IF \cup Env$  we have

$$
\begin{array}{l} \emptyset \quad \xrightarrow [ A ([ \{m / x \} ], [ ]) ]{} \left\{O u t _ {S y s} ((m, m)) \right\} \\ \frac {O}{O U T ([ , z)} \rightarrow \left\{I n _ {E n v} ((m, m)) \right\} \\ \overrightarrow {C ([ , [ O U T _ {1} ([ , z) ])} \left\{\mathcal {O u t} _ {E n v} (t r u e) \right\}. \\ \end{array}
$$

In  $S_B \cup IF \cup Env$  we have similar transitions:

$$
\begin{array}{l} \emptyset \quad \xrightarrow [ B ([ \{m / x , m / y \} ], ]) ]{} \left\{\operatorname {O u t} _ {\text {S y s}} ((m, m)) \right\} \\ \frac {O}{O U T ([ , z)} \rightarrow \left\{I n _ {E n v} ((m, m)) \right\} \\ \overrightarrow {C ([ , [ O U T _ {1} ([ , , z ]) ])} \left\{\mathcal {O u t} _ {E n v} (t r u e) \right\}. \\ \end{array}
$$

Note that the first transition has a different recipe as we also must instantiate  $y$ , but the output replaces this recipe with a new variable  $z$ , which is the same on both sides. This hides from the environment how the term was constructed. However, in  $S_B \cup IF \cup Env$  we also have the following transitions:

$$
\begin{array}{l} \emptyset \quad \xrightarrow [ B ([ \{m / x , n / y \} ], ]) ]{} \left\{\operatorname {O u t} _ {\text {S y s}} ((m, n)) \right\} \\ \frac {O}{O U T ([   , z)} \rightarrow \left\{I n _ {E n v} ((m, n)) \right\}. \\ \end{array}
$$

Note that the first transition has a different recipe as we instantiate  $y$  differently, but again the output replaces this recipe with a new variable  $z$ , which is the same on both sides.

# 3.1 Definition

We formalize observational equivalence in the context of labeled transition systems (LTS) induced by two multiset rewrite systems. Since the environment does not know with which system it is interacting, each transition caused by an environment rule must be matched by the same rule operating on facts with the same recipes, ensuring that the environment makes the same choices in both cases. Otherwise the environment could trivially distinguish any two systems by choosing transitions depending on which system it interacts with. Similarly, all interface rules must be matched by

themselves, ensuring that an input can only be matched by an input, and an output only by an output.

In contrast to the above, transitions inside one system can be matched by any number of transitions in the other system since the environment cannot observe these steps. This is reflected by the OUT rule, where the recipe of a system output is removed, ensuring that the environment does not know how the term was constructed. Note that this still allows the environment to distinguish both systems if their behavior on a given input differs, or if they output terms that can be distinguished by the environment. An example of the latter is when a transition in the environment requiring the equality of two terms with the same recipes (i.e., deduced using the same steps from the same outputs) is possible in one system, but not in the other.

DEFINITION 1 (OBSERVATIONAL EQUIVALENCE ≈). Two sets of multiset rewrite rules  $S_A$  and  $S_B$  are observational equivalent with respect to an environment given by a set of multiset rewrite rules  $Env$ , written  $S_A \approx_{Env} S_B$ , if, given the LTS defined by the rules  $S_A \cup IF \cup Env$  and  $S_B \cup IF \cup Env$ , there is a relation  $\mathcal{R}$  containing the initial states, such that for all states  $(S_A, S_B) \in \mathcal{R}$  we have:

1. If  $\mathcal{S}_A \xrightarrow[r]{l} \mathcal{S}_A'$  and  $r$  is the recipe of a rule in  $Env \cup IF$ , then there exists actions  $l' \in \mathcal{F}^\sharp$  and  $S_B' \in \mathcal{G}^\sharp$  such that  $S_B \xrightarrow[r]{l'} S_B'$ , and  $(S_A', S_B') \in \mathcal{R}$ .  
2. If  $S_A \xrightarrow[r]{l} S'_A$  and  $r$  is the recipe of a rule in  $S_A$ , then there exist recipes  $r_1, \ldots, r_n \in \rho$  of rules in  $S_B$ , actions  $l_1, \ldots, l_n \in \mathcal{F}^\sharp$ ,  $n \geq 0$ , and  $S'_B \in \mathcal{G}^\sharp$  such that  $S_B \xrightarrow[r_1]{l_1} \ldots \xrightarrow[r_n]{l_n} S'_B$ , and  $(S'_A, S'_B) \in \mathcal{R}$ .

Additionally, we have the same in the other direction:

3. If  $S_B \xrightarrow{r} S_B'$  and  $r$  is the recipe of a rule in  $Env \cup IF$ , then there exists actions  $l' \in \mathcal{F}^\sharp$  and  $S_A' \in \mathcal{G}^\sharp$  such that  $S_A \xrightarrow{r'} S_A'$ , and  $(S_A', S_B') \in \mathcal{R}$ .  
4. If  $S_B \xrightarrow[r]{l} S_B'$  and  $r$  is the recipe of a rule in  $S_B$ , then there exist recipes  $r_1, \ldots, r_n \in \rho$  of rules in  $S_A$ , actions  $l_1, \ldots, l_n \in \mathcal{F}^\sharp$ ,  $n \geq 0$ , and  $S_A' \in \mathcal{G}^\sharp$  such that  $S_A \xrightarrow[r_1]{l_1} \ldots \xrightarrow[r_n]{l_n} S_A'$ , and  $(S_A', S_B') \in \mathcal{R}$ .

# 3.2 Examples

We now illustrate this definition on several examples.

EXAMPLE 5 (PAIRS). Consider the two systems and the environment from Example 4. In  $S_B \cup IF \cup Env$  we have

$$
\begin{array}{r c l} \emptyset & \xrightarrow {B ([ \{m / x , n / y \} ], [ ])} & \{O u t _ {S y s} ((m, n)) \} \\ & \xrightarrow {O} & \{I n _ {E n v} ((m, n)) \}. \end{array}
$$

The only way for  $S_A \cup IF \cup Env$  to simulate this would be

$$
\begin{array}{r c l} \emptyset & \xrightarrow {A ([ \{m / x \} ], [ ])} & \{O u t _ {S y s} ((m, m)) \} \\ & \xrightarrow {O} & \{I n _ {E n v} ((m, m)) \}. \end{array}
$$

and potentially further transitions using rule  $A$ , adding more  $\mathsf{Out}_{\mathsf{Sys}}((m,m))$  facts to the state. Note that there can only be one  $\mathsf{In}_{Env}((m,m))$ -fact in the resulting state as the output transition can only be used once. This implies that for the resulting state  $S$  we have  $(\{S\}, \{\mathsf{In}_{Env}((m,n))\}) \in \mathcal{R}$ . However we have

$$
S \quad \xrightarrow [ C ([ ], [ O U T _ {1} ([ ], z) ]) ]{} \left\{O u t _ {E n v} (t r u e) \right\},
$$

but in state  $\{In_{Env}((m,n))\}$  no transition with the same recipe is possible, hence  $S_A \not\approx_{Env} S_B$ .

This simple example illustrates that if the environment can do something on one side, but not on the other, then the two sides are distinguishable and therefore not observationally equivalent. The next example illustrates the importance of recipes in our definition of observational equivalence.

EXAMPLE 6. Consider the two systems from Example 4, but a different environment  $Env'$ :

$$
\begin{array}{l} E n v ^ {\prime} = \left\{\begin{array}{l l}E _ {f s t}: I n _ {E n v} ((x, y)) - [ ] \rightarrow M (x),\end{array}\right. \\ E _ {s n d}: I n _ {E n v} ((x, y)) - [ ] \rightarrow M (y), \\ E _ {c m p}: M (x), M (x) - [ ] \rightarrow \text {O u t} _ {\text {E n v}} (\text {t r u e}) \quad ], \\ \end{array}
$$

where  $M(\cdot)$  is a persistent fact. Intuitively we would expect that this environment can distinguish  $S_A$  and  $S_B$ , as it can compare the first and second value of the tuple. We now try to apply the same reasoning as in Example 5. Consider

$$
\begin{array}{l} \varnothing \quad \xrightarrow [ B ([ \{m _ {r} , n _ {u} \} ], [ ]) ]{} \left\{\operatorname {O u t} _ {\text {S y s}} ((m, n)) \right\} \\ \frac {O}{O U T ([ , z)} \rightarrow \left\{I n _ {E n v} ((m, n)) \right\} \\ \overrightarrow {E _ {f s t} ([ , [ O U T _ {1} ([ , z) ])} \rightarrow \{M (m) \}} \\ \overrightarrow {E _ {s n d} ([ , [ O U T _ {1} ([ , z) ])} \to \{M (m), M (n) \}. \\ \end{array}
$$

In  $S_A \cup IF \cup Env'$  this can be simulated as follows:

$$
\begin{array}{l} \varnothing \xrightarrow [ A ([ \{m / x \} ], ]) {\left\{\operatorname {O u t} _ {S y s} ((m, m)) \right\}} \\ \frac {O}{O U T (1 , z)} \rightarrow \left\{I n _ {E n v} ((m, m)) \right\} \\ \xrightarrow [ E _ {f s t} ([ , [ O U T _ {1} ([ , z) ]) ] ]{(u)}, \\ \overrightarrow {E _ {s n d} ([   , [ O U T _ {1} ([   , z) ]   ])} \to \{M (m), M (m) \}. \\ \end{array}
$$

Moreover, we can compare the first and second value of the tuple with

$$
\{M (m), M (m) \} \underset {r _ {1}} {\longrightarrow} \{M (m), M (m), O u t _ {E n v} (\text {t r u e}) \},
$$

where

$$
\begin{array}{l} r _ {1} = E _ {c m p} ([ ], [ E _ {f s t, 1} ([ ], [ O U T _ {1} ([ ], z) ]), \\ E _ {s n d, 1} ([ [, [ O U T _ {1} ([ ], z) ]) ]). \\ \end{array}
$$

This transition cannot be matched by  $S_B \cup IF \cup Env'$ . Note however that the following transition is possible for  $S_B \cup IF \cup Env'$ :

$$
\left\{M (m), M (n) \right\} \underset {r _ {2}} {\longrightarrow} \left\{M (m), M (n), \operatorname {O u t} _ {E n v} (\text {t r u e}) \right\},
$$

where

$$
\begin{array}{l} r _ {2} = E _ {c m p} ([ ], [ E _ {f s t, 1} ([ ], [ O U T _ {1} ([ ], z) ]), \\ E _ {f s t, 1} ([ ], [ O U T _ {1} ([ ], z) ]) ]. \\ \end{array}
$$

The only difference between the two transition is the different recipe: instead of comparing the first and the second value of the tuple, we simply compared the first value to itself, and therefore they are not observational equivalent. This example shows that with a different environment the two systems are still distinguishable.

The next example shows how two different systems can behave in an equivalent way, and how equations can be used to model the equivalence of terms.

EXAMPLE 7 (COINS). Consider a vending machine, in particular the part that returns coins as change when the money inserted was not fully spent. For simplicity we consider only  $1 \in$  and  $2 \in$  coins, represented by the functions one and two, and a constant null representing no coins. Now suppose we want to return  $3 \in$ . The preferred solution would be to return two coins:  $1 \in$  and  $2 \in$ . Yet returning three  $1 \in$  coins is also possible and, moreover, the order of the coins could be permuted.

Consider again two systems. The first system specifies the optimal behavior of returning just two coins:

$$
S _ {A} = \left\{\quad A: - \square \rightarrow \text {O u t} _ {\text {S y s}} (t w o (\text {o n e} (\text {n u l l}))) \quad \right\}.
$$

The second system, representing the actual implementation, may also return other combinations of coins. It is given by

$$
\begin{array}{l} S _ {B} = \left\{\quad B _ {1}: - [ ] \rightarrow \operatorname {O u t} _ {\text {S y s}} (t w o (\text {o n e} (\text {n u l l}))), \right. \\ B _ {2}: - \overleftrightarrow {\square} \rightarrow O u t _ {S y s} (o n e (o n e (o n e (n u l l)))) \\ B _ {3}: - [ ] \rightarrow O u t _ {S y s} (o n e (t w o (n u l l))) \quad \}. \\ \end{array}
$$

We now define an environment that checks whether the implementation is correct with respect to the specification. Namely, the vending machine returns the same amount of money using the same coins returned in the same order:

$$
\begin{array}{l} E n v = \left\{\begin{array}{l}E _ {n u l l}: - \square \rightarrow M (n u l l),\end{array}\right. \\ E _ {o n e}: M (x) - \left[\right]\rightarrow M (\text {o n e} (x)), \\ E _ {t w o}: M (x) - [ ] \rightarrow M (t w o (x)), \\ E _ {\text {c h e c k}}: M (x), \ln_ {E n v} (x) - [ ] \rightarrow O u t _ {E n v} (t r u e) \quad ]. \\ \end{array}
$$

The environment's test works as follows. Using the first three rules, the environment can build any amount of money from the two kinds of coins. Then, using the  $E_{\text{check}}$  rule, this can be compared to the system's output. Hence, for  $S_A \approx_{Env} S_B$  to hold, both systems must output the same amount of money using the same coins in the same order, otherwise  $E_{\text{check}}$  is applicable only on one side. We have  $S_A \not\approx_{Env} S_B$  as the amount of money returned is the same, but the coins may differ:  $S_A$  can only return two coins, while  $S_B$  could also return three. More precisely, the environment could build the fact  $M(two(one(null))),$  and try to apply the rule  $E_{\text{check}}$ . This would work for the system  $S_A$  provided an output was made, but not necessarily for the system  $S_B$  as the output could, for example, have been one(one(one(null))).

Suppose that we add the equation  $two(x) = one(one(x))$ , stating that a  $2 \in$  coin is equivalent to two  $1 \in$  coins. Then  $S_A \approx_{Env} S_B$  as the amount of money output by both machines is the same and two  $(one(null)) = one(two(null)) = one(one(one(null)))$ . Hence the environment successfully checks whether both systems output the same amount of money, independent of the coins used.

Naturally we can also have other environments. Assuming no equations, consider the environment

$$
E n v ^ {\prime} = \left\{E _ {c o m p}: I n _ {E n v} (x), I n _ {E n v} (x) - [ ] \rightarrow O u t _ {E n v} (t r u e) \right\}.
$$

This environment compares whether two system outputs are equal, which is not necessarily the case for  $S_B$ , but holds for  $S_A$ .

These examples illustrate the generality of our definition of observational equivalence: as it is parametrized by the environment, it can be instantiated in different ways depending on the application context. In protocol verification, this could for example be used to model different types of attackers. Note also that in other process algebras used for protocol verification, such as the applied  $\pi$ -calculus, the environment is typically implicitly defined and cannot be changed.

# 4. PROVING OBSERVATIONAL EQUIVALENCE

To automate proofs of observational equivalence we introduce the notion of a bi-system.

# 4.1 Bi-Systems

A bi-system is a multiset rewrite system where terms may be built using the special operator  $diff[\cdot, \cdot]$ , indicating two possible instantiations corresponding to the left and right subterm. This use of  $diff$  operators was first introduced in PROVERIF [7] where bi-processes are handled in a similar fashion. Using diff-terms, one can specify two systems (left and right) with almost identical rules by one multiset rewriting system, where the only difference is how the diff-terms are instantiated. This simplifies the search for the simulation relation, as we can simply assume that each rule simulates itself, modulo the diff-terms. Nevertheless, this notion is expressive enough to specify many relevant security properties. These include all the examples mentioned in the introduction: our desired real-or-random test, privacy-related properties of voting and auctions, indistinguishability properties such as ciphertext indistinguishability, and authenticated key-exchange security. Moreover, as we show below, all examples from Section 3 can also be expressed this way.

For  $S$  a bi-system, we can obtain its left instance  $L(S)$  by replacing each term  $\text{diff}[M, N]$  in  $S$  with  $M$ . Similarly, we can obtain  $S$ 's right instance  $R(S)$  by replacing each term  $\text{diff}[M, N]$  with  $N$ . These are both standard multiset rewrite systems. The goal of the algorithm we give is to prove that given a bi-system  $S$ ,  $L(S)$  and  $R(S)$  are observationally equivalent.

We now revisit the Examples 3 and 7, starting with the tuple example.

EXAMPLE 8 (Tuples WITH DIFF). Using diff-terms we can define a single bi-system  $S$  that combines  $S_A$  and  $S_B$  as

$$
S = \left\{\quad A B: - [ ] \rightarrow O u t _ {S y s} ((x, d i f f [ x, y ])) \quad \right\},
$$

where  $L(S) = S_A$  and  $R(S) = S_B$ , as in Example 3.

EXAMPLE 9 (COINS WITH DIFF). We create a bi-system  $S$  that merges  $S_A$  and  $S_B$ . The left-hand side of each diff-term is the specification, while the right-hand side is the implementation:

$$
\begin{array}{l} S = \left\{\begin{array}{l}A B _ {1}: - [ ] \rightarrow O u t _ {\text {S y s}} (d i f f [ t w o (o n e (n u l l)) ,\end{array}\right. \\ \left. \left. t w o (o n e (\text {n u l l})) ]\right), \right. \\ A B _ {2}: - [ ] \rightarrow O u t _ {S y s} (d i f f [ t w o (o n e (n u l l)) \\ \left. \left. \text {o n e} (\text {o n e} (\text {o n e} (\text {n u l l}))) ]\right), \right. \\ A B _ {3}: - [ ] \rightarrow O u t _ {S y s} (d i f f [ t w o (o n e (n u l l)) ], \\ \left. \right.\left. \right.\left. \right.\left. \right.\left. \right.\left. \right.\left. \right.\left. \right.\left. \right.\left. \right.\left.\left.\left.\left.\left.\left.\left.\left.\left.\left.\left.\left.\left.\left.\left.\left.\left.\left.\left.\left.\left.\left.\left.\left. \text {o n e} (t w o (n u l l)) ]\right)\right) ]\right)\right) ]\right)\right) ]\right)\right) ]\right)\right) ]\right)\right) ]\right)\right) ]\right)\right) ]\right)\right) ]\right)\right) ]\right) ]\right) ]\right) ]\right) ] \\ \end{array}
$$

Keeping the environment Env identical to Example 7 results in the bi-system  $S$  not satisfying observational equivalence. But, if we add the equation  $two(x) = one(one(x))$ , then  $S$  satisfies observational equivalence.

# 4.2 Dependency Graph Equivalence

To simplify reasoning, our algorithm works with dependency graphs rather than with the labeled transition system. Dependency graphs are a data structure that formalize the entire structure of a system execution, including which facts originate from which rules, similar to recipes. We have several reasons for using dependency graphs. First, by capturing the entire system state, they are well-suited for automated analysis using constraint solving. Second, this representation is already implemented and supported in the TAMARIN prover [24, 22], which we extend. Finally, dependency graphs naturally give rise to an equivalence relation that implies observational equivalence; however, it is substantially simpler to verify.

DEFINITION 2 (DEPENDENCY GRAPH). Let  $E$  be an equational theory,  $R$  be a set of labeled multiset rewriting protocol rules, and  $Env$  an environment. We say that the pair  $dg = (I, D)$  is a dependency graph modulo  $E$  for  $R$  if  $I \in_{E} \text{ginsts}(R \cup IF \cup Env)^{*}$ ,  $D \in \mathcal{P}(\mathbb{N}^2 \times \mathbb{N}^2)$ , and  $dg$  satisfy the three conditions below. To state these conditions, we define the following notions. Let  $I$  be a sequence of rule instances whose indices,  $idx(I)$ , represent the nodes of  $dg$ . We call  $D$  the edges of  $dg$  and write  $(i, u) \mapsto (j, v)$  for the edge  $((i, u), (j, v))$ . A conclusion of  $dg$  is a pair  $(i, u)$  such that  $i$  is a node of  $dg$  and  $u \in idx(concs(I_i))$ . The corresponding conclusion fact is  $(\text{concs}(I_i))_u$ . A premise of  $dg$  is a pair  $(j, v)$  such that  $j$  is a node of  $dg$  and  $v \in idx(prems(I_j))$ . The corresponding premise fact is  $(prems(I_j))_v$ . A conclusion or premise is linear if its fact is linear.

DG1 For every edge  $(i,u)\mapsto (j,v)\in D$ , it holds that  $i < j$  and the conclusion fact of  $(i,u)$  is equal modulo  $E$  to the premise fact of  $(j,v)$ .  
DG2 Every premise of dg has exactly one incoming edge.  
DG3 Every linear conclusion of  $dg$  has at most one outgoing edge.

We denote the set of all dependency graphs of  $R$  modulo  $E$  by  $dgraphs_{E}(R)$ . Moreover, by state(dg) we denote the set of all conclusion facts in dg that are either persistent or (if they are linear) do not have an outgoing edge. This intuitively corresponds to the state of the LTS after all transitions in the dependency graph have been executed.

Figures 2 and 3 contain dependency graphs corresponding to evaluations based on Examples 6 and 7, respectively.

Using dependency graphs, we can define a stronger version of observational equivalence, which is used by our algorithm. For this, we define the dependency graphs of a rule, which intuitively corresponds to the set of all dependency graphs having the rule as root. Given a rule  $r \in R \cup IF \cup Env$ , its dependency graphs  $dgraphs_{E}(r)$  contain all dependency graphs where the last node, i.e., the node  $(i, u)$  with maximal  $i$ , is an instance of the rule  $r$ . Moreover, by new diff-variables we mean the new variables of a rule that only appear in one of its two diff-variants, e.g.,  $y$  in the case of a rule  $Out((x, diff[x, y]))$ , where  $x$  and  $y$  are new variables.

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/87608aa7-e182-442c-b893-56afa40e9c5f/f0792f4d165b6ce63627b3db5e88e617fbe19427d624a5dbf3834313cc531914.jpg)  
Figure 2: Dependency graph for Example 6

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/87608aa7-e182-442c-b893-56afa40e9c5f/4f9851ab2171f668a4179be8214be36a0af3eb1d8e625db9af65756bec8a5026.jpg)  
Figure 3: Dependency graph for Example 7

Finally, we define the mirrors of dependency graphs. Intuitively, given a dependency graph, its mirrors contain all dependency graphs on the other side of the bi-system with the same structure, notably the same edges and where the nodes are instances (potentially different due to the diff-terms) of the same rules.

Suppose that for all dependency graphs of all rules, the set of its mirrors contains all "necessary" instances. We then know that - independently of the current state of the system - if a transition is enabled by a rule on one side, the same rule also enables a transition on the other side, implying observational equivalence. This is formalized in Definition 4 below as Dependency Graph Equivalence.

DEFINITION 3 (MIRRORING DEPENDENCY GRAPHS). Let  $S$  be a protocol bi-system and Env be an environment. Consider the multiset rewrite systems  $L = L(S) \cup IF \cup Env$  and  $R = R(S) \cup IF \cup Env$ .

Let  $dg_{L} = (I_{L}, D_{L}) \in dgraphs(L)$  be a dependency graph. We denote by  $\text{mirrors}(dg_{L})$  the set of all dependency graphs  $dg_{R} = (I_{R}, D_{R}) \in dgraphs(R)$ , such that  $D_{R} = D_{L}$ ,  $|I_{L}| = |I_{R}|$ ,  $\text{idx}(I_{L}) = \text{idx}(I_{R})$  and for all  $i \in \text{idx}(I_{L})$  the ground rule instances  $(I_{L})_{i}$  and  $(I_{R})_{i}$  are ground instances of the same rules, i.e., rules with the same identifier, where new variables of rules keep their instantiation.

The set of mirrors of a dependency graph  $dg_{R} = (I_{R}, D_{R}) \in dgraphs(R)$ , denoted by  $\text{mirrors}(dg_{R})$ , is defined analogously, replacing  $R$  by  $L$  uniformly in the above definition.

Using these notions, we now define dependency graph equiv

alence. Intuitively, this definition captures that for all dependency graphs on one side of the bi-system, there is a mirroring dependency graph on the other side that respects its instantiations of new diff-variables.

DEFINITION 4 (DEPENDENCY GRAPH EQUIVALENCE). Let  $S$  be a bi-system. Consider the multiset rewrite systems  $L = L(S) \cup IF \cup Env$  and  $R = R(S) \cup IF \cup Env$ . We say that  $L$  and  $R$  are dependency graph equivalent, written  $L(S) \sim_{DG,Env} R(S)$ , if for all dependency graphs  $dg$  of rules  $r \in L \cup R$ , the set  $\text{mirrors}(dg)$  is non-empty and contains dependency graphs for all possible instantiations of new diff-variables.

Note that this definition requires that if, for example, there are new variables in the rules  $R$  not appearing in the rules from  $L$  used in  $dg$ , then  $\text{mirrors}(dg)$  must contain instances for all possible instantiations of these variables. For instance, in the case of a rule producing a conclusion  $\text{Out}((x, \text{diff}[x, y]))$ , then for all possible instantiations of  $y$ , an instance must be in  $\text{mirrors}(dg)$ .

It turns out that dependency graph equivalence is a sufficient (but not necessary) criterion for observational equivalence. Intuitively, dependency graph equivalence verifies that the left-hand side instance of a rule can always be simulated by its right-hand side, and vice versa.

THEOREM 1. Let  $S$  be a bi-system. If  $L(S) \sim_{DG,Env} R(S)$  then  $L(S) \approx_{Env} R(S)$ .

PROOF. Consider the multiset rewrite systems  $L = L(S) \cup IF \cup Env$  and  $R = R(S) \cup IF \cup Env$ , and the relation  $\mathcal{R}$ :

$$
\begin{array}{l l} \mathcal {R} = \big \{\left(\mathcal {S} _ {A}, \mathcal {S} _ {B}\right)   | & \mathcal {S} _ {A} = s t a t e (d g _ {L}), \mathcal {S} _ {B} = s t a t e (d g _ {R}), \\ & d g _ {R} \in m i r r o r s (d g _ {L}), d g _ {L} \in d g r a p h s (L) \big \} \\ \cup \big \{\left(\mathcal {S} _ {A}, \mathcal {S} _ {B}\right)   | & \mathcal {S} _ {A} = s t a t e (d g _ {L}), \mathcal {S} _ {B} = s t a t e (d g _ {R}), \\ & d g _ {L} \in m i r r o r s (d g _ {R}), d g _ {R} \in d g r a p h s (R) \big \}. \end{array}
$$

First note that  $(\emptyset, \emptyset) \in \mathcal{R}$ . We now show that  $\mathcal{R}$  is an observational equivalence relation as defined in Definition 1. For this, we must show that for all states  $(S_A, S_B) \in \mathcal{R}$  we have:

1. If  $\mathcal{S}_A \xrightarrow[r]{l} \mathcal{S}_A'$  and  $r$  is the recipe of a rule in  $IF \cup Env$ , then there exists actions  $l' \in \mathcal{F}^\sharp$  and  $\mathcal{S}_B' \in \mathcal{G}^\sharp$  such that  $\mathcal{S}_B \xrightarrow[r]{l'} \mathcal{S}_B'$ , and  $(\mathcal{S}_A', \mathcal{S}_B') \in \mathcal{R}$ .  
2. If  $S_A \xrightarrow{r} S_A'$  and  $r$  is the recipe of a rule in  $S_A$ , then there exist recipes  $r_1, \ldots, r_n \in \rho$  of rules in  $S_B$ , actions  $l_1, \ldots, l_n \in \mathcal{F}^\sharp$ ,  $n \geq 0$ , and  $S_B' \in \mathcal{G}^\sharp$  such that  $S_B \xrightarrow{r_1} \ldots \xrightarrow{r_n} S_B'$ , and  $(S_A', S_B') \in \mathcal{R}$ .

We distinguish the following cases:

1. Assume  $(\mathcal{S}_A,\mathcal{S}_B)\in \mathcal{R}$ ,  $\mathcal{S}_A\xrightarrow[r]{l}\mathcal{S}_A'$  for a rule instance  $ri$ , and  $r$  is the recipe of a rule in  $IF\cup Env$ . Then, by the definition of  $\mathcal{R}$ , there is a dependency graph  $dg_{L}\in dgraphs(L)$  with  $\mathcal{S}_A = state(dg_L)$ , and a dependency graph  $dg_{R}\in dgraphs(R)$  with  $\mathcal{S}_B = state(dg_R)$ . Since the transition  $\mathcal{S}_A\xrightarrow[r]{l}\mathcal{S}_A'$  is possible in  $\mathcal{S}_A$ ,  $dg_{L}$  can be extended to  $dg_{L}^{\prime}$  with the rule instance  $ri$  corresponding to this transition, and  $state(dg_{L}^{\prime}) = \mathcal{S}_{A}^{\prime}$ .

Then  $dg_{L}^{\prime} \in dgraphs(L)$ , and by  $L(S) \sim_{DG,Env} R(S)$  we have that for all possible instantiations of new diff variables, the corresponding dependency graph  $dg_{R}^{\prime} \in dgraphs(R)$ . By the definition of  $\mathcal{R}$ , in  $dg_{R}$  the instantiations of the new variables (including the new diff-variables) correspond to the instantiations of some  $dg_{R}^{\prime} \in mirrors(dg_{L}^{\prime})$ . Then, by the construction of  $mirrors(dg_{L}^{\prime})$ ,  $dg_{R}^{\prime}$  is identical to  $dg_{R}$  except for the last rule instance  $ri^{\prime}$ . Moreover, by the construction of  $mirrors(dg_{L}^{\prime})$ ,  $ri^{\prime}$  is an instance of the rule with the same identifier. Since the dependency graph  $dg_{R}^{\prime}$  has the same structure  $D$  as  $dg_{L}^{\prime}$  and all rules in  $IF \cup Env$  have no new diff-variables, there exists a transition  $S_{B} \xrightarrow[r]{\iota^{\prime}} S_{B}^{\prime}$  with the same recipe as  $ri$ . Moreover,  $(S_{A}^{\prime}, S_{B}^{\prime}) \in \mathcal{R}$  since there are mirroring dependency graphs for  $S_{A}^{\prime}$  and  $S_{B}^{\prime}$ .

The symmetric case is analogous.

2. Alternatively, assume  $(\mathcal{S}_A,\mathcal{S}_B)\in \mathcal{R}$ $\mathcal{S}_A\xrightarrow[r]{l}\mathcal{S}_A'$ , and  $r$  is the recipe of a rule in  $L(S)$ . Then, by the definition of  $\mathcal{R}$ , there is a dependency graph  $dg_{L}\in dgraphs(L)$  with  $\mathcal{S}_A = state(dg_L)$ . Since in this state the transition  $\mathcal{S}_A\xrightarrow[r]{l}\mathcal{S}_A'$  is possible,  $dg_{L}$  can be extended to  $dg_{L}^{\prime}$  with the rule instance  $ri$  corresponding to this transition, and  $state(dg_L') = \mathcal{S}_A'$ . Then  $dg_{L}^{\prime}\in dgraphs(L)$ , and by  $L(S)\sim_{DG,Env}R(S)$  we have that for all possible instantiations of new diff variables, the corresponding dependency graph  $dg_R'\in dgraphs(R)$ . By the definition of  $\mathcal{R}$ , there is a dependency graph  $dg_{R}\in dgraphs(R)$  with  $\mathcal{S}_B = state(dg_R)$ , where the instantiations of the new variables (including the new diff-variables) correspond to the instantiations of some  $dg_R'\in mirors(dg_L')$ . Then, by the construction of  $mirors(dg_L')$ , this graph  $dg_R'$  is identical to  $dg_{R}$  except for the last rule instance. By assumption,  $ri$  was an instance of a rule in  $L(S)$ . Therefore, by the construction of  $mirors(dg_L')$ , the last rule instance  $ri'$  in  $dg_R'$  is an instance of the rule with the same identifier. Hence there exists a transition  $\mathcal{S}_B\xrightarrow[r]{l'}\mathcal{S}_B'$ . Moreover,  $(\mathcal{S}_A',\mathcal{S}_B')\in \mathcal{R}$  since there are mirroring dependency graphs for  $\mathcal{S}_A'$  and  $\mathcal{S}_B'$ .

Again, the symmetric case is analogous.

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/87608aa7-e182-442c-b893-56afa40e9c5f/a1ac18b1a0cfc04862b5693ef1bcad82be2950ec84b90170c2be18500cf7f94d.jpg)

As shown in [24], we can use constraint solving to find (restricted) normal dependency graphs; for a detailed discussion about the constraint solving procedure used and the link to restricted normal dependency graphs, see the extended version of this paper [1]. This provides the basis for our algorithm, depicted in Figure 4, which determines whether  $L(S) \sim_{DG} R(S)$  holds. For each rule  $r$  in  $L(S)$ ,  $R(S)$ , and the environment, the algorithm finds all corresponding normal dependency graphs with  $r$  as a root using constraint solving. For each of these dependency graphs, it then checks whether the set of mirrors contains all instances required for normal dependency graph equivalence. If this holds, it reports that verification is successful; otherwise it returns the dependency graph that lacks a mirroring instance as a counterexample. Note that these instances are counterexamples to dependency graph equivalence, but not necessarily to observational equivalence because of the approximation requiring that each rule is simulated by itself.

1: function VERIFY(S)  
2:  $RU\gets L(S)\cup R(S)\cup IF\cup Env$  
3: while  $RU \neq \emptyset$  do  
4: choose  $r \in RU$ ,  $RU \gets (RU \setminus \{r\})$  
5: compute  $DG \gets dgraphs(r)$  by constraint solving  
6: if  $\exists dg\in DG$  s.t.  $mirrors(dg)$  lacks ground instances  
7: then return "potential attack found: ", dg  
8: return "verification successful"

Figure 4: Pseudocode of our verification algorithm.

This is due to the undecidability of the initial problem, and all related tools [9, 11, 8, 7, 25] also have this limitation.

We now explain how we adapt and use this algorithm in TAMARIN. We provide examples of its use in Section 5.

# 4.3 Tamarin

The TAMARIN prover [24, 22] is a security protocol verification tool that supports both the falsification and unbounded verification of security protocols specified as multi-set rewriting systems with respect to trace-based properties.

In TAMARIN, a security protocol  $P$ 's executions are modeled by its set of traces, defined as the concatenation of the sets of action labels at each step. A trace is a sequence of facts denoting the sequence of actions taken during a protocol's execution. The trace of an execution

$$
S _ {0}, \left(l _ {1} \xrightarrow {a _ {1}} r _ {1}\right), S _ {1}, \dots , S _ {k - 1}, \left(l _ {k} \xrightarrow {a _ {k}} r _ {k}\right), S _ {k}
$$

is the sequence of its action labels  $[a_1, \ldots, a_k]$ .

We now briefly recall the TAMARIN prover's adversary message derivation rules  $MD$ . To define the protocol and adversary rules, we assume that  $\Sigma_{Fact}$  includes the persistent fact symbol  $\kappa$  modeling messages known to the adversary, the linear fact symbol Out modeling messages sent by the protocol, and the linear fact symbol In modeling messages sent by the adversary. The adversary's message deduction capabilities are captured by the following set of rules.

$$
\begin{array}{l} M D = \{\text {O u t} (t) - [ ] \rightarrow K (t), K (t) - [ K (t) ] \rightarrow \ln (t), \\ \left. \operatorname {F r} (x: f r) - [ ] \rightarrow K (x: f r), [ ] - [ ] \rightarrow K (x: p u b) \right\} \\ \cup \left\{\mathrm {K} (t _ {1}), \dots , \mathrm {K} (t _ {n}) - [ ] \rightarrow \mathrm {K} (f (t _ {1}, \dots , t _ {n})) \mid f \in \Sigma_ {F u n} ^ {n} \right\} \\ \end{array}
$$

The adversary learns all messages that are sent and it can send any message it knows (i.e., it learns or can derive) to the protocol. It can generate fresh values and it knows all public values. Additionally, the adversary can apply all operators to terms it knows. When using an equational theory, each of the equations gives rise to a deconstruction rule that lets the intruder derive the result. For example for symmetric encryption and decryption, with the equation  $sdec(senc(m,k),k) = m$ , TAMARIN automatically generates the rule  $\mathsf{K}(senc(m,k)),\mathsf{K}(k)\longrightarrow \mathsf{K}(m)$ , which the adversary uses to decrypt messages.

We also add one new adversary deduction rule to  $MD$ , which we call  $IEquality$ , which allows the adversary to compare two values for equality:

$$
I E q u a l i t y: \mathsf {K} ^ {\downarrow} (x), \mathsf {K} ^ {\uparrow} (x) - [ ] \rightarrow .
$$

The use of  $\mathsf{K}^{\downarrow}$  and  $\mathsf{K}^{\uparrow}$  in this rule restricts how the adversary can derive the terms.1 Here, this annotation is crucial

as we want to compare two terms that are derived separately. Moreover, it also prevents immediate non-termination: otherwise, once two values are successfully compared, one could compare their hashes, followed by their hashes, etc.

The  $I$  Equality rule is applicable whenever one side of a bi-system can construct the same value twice (but in different ways), that is it has dependency graphs as premises for both instances of  $x$ . Note that the other bi-system side trivially has the mirroring dependency graph if an output is compared with itself (same dependency graph twice), for example. But, if on one side the adversary can decrypt a message and compare it with the content, while on the other side that is not possible, then the  $I$  Equality rule will expose this. The analysis of the  $I$  Equality rule presented in Examples 10 and 11 illustrates this point in more detail.

For the details of our modification to the TAMARIN prover we refer the reader to the extended version of this paper [1]. There we show how our model can be instantiated for TAMARIN, and present an implementation of the above algorithm for verifying observational equivalence with TAMARIN. Note that just like the algorithm outlined in Figure 4 (line 4), TAMARIN carries out a rule-by-rule analysis.

The main challenges in implementing our algorithm in the TAMARIN prover relate to limiting the size of the state-space, which requires fine-tuning TAMARIN's internal heuristic. To aid termination, we restrict traces to normal forms as much as possible. Moreover, compared to the original TAMARIN prover, we needed to remove some of its normal form conditions because they are sound for trace properties, but not for observational equivalence. One such example is the normal form condition prohibiting repeated adversarial derivation of a term. However, equality comparison with previous values must be possible, e.g., to test whether the output equals the input in the protocol  $\ln (x),\mathsf{Fr}(y)\longrightarrow \mathsf{Out}(\mathsf{diff}(x,y))$

# 5. CASE STUDIES

We now present four case studies. We first apply TAMARIN to two standard examples that have been analyzed using other tools. Afterwards we present two examples: one that is outside the scope of previous work and one that verifies a practical RFID protocol that had previously received manual analysis only. Note that all proofs are constructed in our tool completely automatically, with the exception of the attack on TPM_Envelope. For this protocol, interaction was limited to human input at a few key choice points and the remainder was automated. We provide a file containing the steps necessary to derive the identified attack for TPM_Envelope. For the other protocols, we just give their specification as TAMARIN's built-in strategy finds the proofs. All example files can be loaded into our extension of TAMARIN and are available at [1], together with TAMARIN. From now on, we use TAMARIN to refer to our extension, instead of the original TAMARIN.

# 5.1 Motivating examples

We start with two well-known examples from [7, 10]. For each example, we explain how TAMARIN determines observational equivalence using the algorithm VERIFY, presented in Figure 4.

EXAMPLE 10 (PROBABILISTIC ENCRYPTION). Consider the equational theory:

$$
p d e c (p e n c (m, p k (k), r), k) \simeq m.
$$

This equation gives rise to the following decryption rule for probabilistic encryption for the adversary, which is automatically generated by TAMARIN:

$$
D p e n c: \mathsf {K} (p e n c (m, p k (k), r)), \mathsf {K} (k) - [ ] \rightarrow \mathsf {K} (m).
$$

We now express, as a bi-system, that a probabilistic encryption cannot be distinguished from a random value:

$$
\begin{array}{l} S = \left\{\quad G E N: \quad \operatorname {F r} (k) - [ ] \rightarrow \operatorname {K e y} (k), \operatorname {O u t} (p k (k)) \right. \\ E N C: \quad \operatorname {K e y} (k), \operatorname {F r} \left(r _ {1}\right), \operatorname {F r} \left(r _ {2}\right), \ln (x) - [ ] \rightarrow \\ \left. \operatorname {O u t} \left(d i f f \left[ r _ {1}, p e n c (x, p k (k), r _ {2}) \right]\right) \quad \right\}. \\ \end{array}
$$

We summarize below how TAMARIN automatically proves this property. The algorithm VERIFY (line 2) first constructs the set  $RU$  of rules to be analyzed,

$$
\begin{array}{l} R U = \left\{ \begin{array}{l} L (G E N), R (G E N), L (E N C), R (E N C), \end{array} \right. \\ \left. \mathrm {F R E S H} _ {\text {S y s}}, \mathrm {F R E S H} _ {\text {E n v}}, I E q u a l i t y, D p e n c} \right\}, \\ \end{array}
$$

together with the remaining rules in  $IF$  and  $Env$ . Recall that  $L(name)$  represents the rule name instantiated with the left side of the diff-term, and likewise for  $R(name)$  with the right side. Then  $\text{VERIFY}$  iterates over all rules (lines 3-4) until either an attack is found (line 7) or all rules have been checked and the verification is complete (line 8), which happens in this example.

We now describe, for each rule, how VERIFY processes it. VERIFY first generates dependency graphs with the rule as the root (line 5). Afterwards, for each resulting dependency graph, it looks for a mirror (line 6) that contains all instances required by the definition of normal dependency graph equivalence. In this example, it always finds a mirror and verification therefore succeeds. Due to space and readability constraints, we present the left-diff instantiation and right-diff instantiation of each rule together, even though TAMARIN analyzes them independently. Due to space constraints, we also do not explicitly present the dependency graphs; however, we do explain how they are mirrored in each case so that the verification succeeds.

- As rule  $GEN$  does not contain a diff-term, the left diff-instantiation of this rule is identical to the right diff-instantiation. The rule has only a single fresh fact as its premise and thus any dependency graph with this rule at its root contains only those two rule instances and is trivially mirrored by itself.  
- The rule  $ENC$  has the same premises in the left- and right-hand side system and is therefore identical for the purpose of dependency graph computation with the  $ENC$  rule as root. (Note that outputs will be considered using the equality rule below.) The two fresh premises will result in identical dependency graphs, while the key and message reception input are independent. Hence both of them will have identical dependency graphs as premises, and the resulting dependency graphs are identical (up to the outputs) and therefore mirror each other.  
- The fresh rules  $\mathrm{FRESH}_{\mathrm{Sys}}$  and  $\mathrm{FRESH}_{Env}$  have no premises. Hence the dependency graphs with them as root are just their instances, which mirror each other in the left- and right-hand system.

- For an equality rule instance of  $IEquality$  as the root of a dependency graph, the two premises are the same instance of a variable  $x$ . If both of the premises are adversary generated, then the resulting dependency graphs are the same in the left- and right-hand system, and thus will mirror themselves trivially. Alternatively, if one of the premises uses the output of an instance of either the  $ENC$  rule or the  $GEN$  rule, then there is no dependency graph with a matching second premise. This is because all system outputs,  $pk(k)$  for  $GEN$  and  $r1$  or  $penc(x, pk(k), r2)$  for  $ENC$ , contain a fresh value,  $k$ ,  $r1$ , respectively  $r2$ , that is never available to the intruder. As this will never allow a complete dependency graph to be derived, no mirroring dependency graph is needed.

- For the decryption rule generated for the probabilistic encryption, this rule is never applicable on either side as the adversary never receives the keys needed for decrypting system generated encryptions. As there is no dependency graph, no mirroring one is needed. (One might mistakenly think that this rule might apply to intruder-generated terms. However, this is not the case due to the restrictions on how the adversary may combine its knowledge  $(\mathsf{K}^{\downarrow}$  vs  $\mathsf{K}^{\uparrow})$  and, in any case, both sides would use the same dependency graphs as premise, so the result would be the same.)  
- For all other adversary rules, it is obvious that they result in identical dependency graphs on both sides. More precisely: construction rules have adversary knowledge input and thus the same dependency graphs as premises. For the deconstruction rules, the only relevant one is the previous decryption rule, as that is the only one that can use information coming out of the system; all other rules can only be used on adversary-generated terms and thus have the same dependency graphs as premises.

This completes our summary of TAMARIN's verification of observational equivalence for this example. TAMARIN automatically constructs the proof in under 0.2 seconds.

Our next example is Decisional Diffie-Hellman as discussed in [7, Example 2]. TAMARIN verifies the expected result that the adversary cannot distinguish a Diffie-Hellman tuple from a random tuple. Note that in contrast to [7], which uses an equational theory restricted just to the commutativity of two exponents, TAMARIN supports a substantially more comprehensive model of Diffie-Hellman exponentiation.

EXAMPLE 11 (DECISIONAL DIFFIE-HELLMAN). We use the equational theory for Diffie-Hellman exponentiation with an abelian group of exponents as provided by TAMARIN. Hence no additional adversary rules are needed.

We consider a single rule, which outputs the two half-keys and challenges the adversary to distinguish the actual key from an unrelated randomly generated key:

$$
\begin{array}{l} G E N: \quad \operatorname {F r} (a _ {1}), \operatorname {F r} (a _ {2}), \operatorname {F r} (a _ {3}) - [ ] \rightarrow \\ \operatorname {O u t} \left(b ^ {a _ {1}}, b ^ {a _ {2}}, \text {d i f f} \left[ b ^ {a _ {3}}, \left(b ^ {a _ {1}}\right) ^ {a _ {2}} \right]\right). \\ \end{array}
$$

Using the VERIFY algorithm, TAMARIN collects the rules

$$
\begin{array}{l} R U = \left\{ \begin{array}{l} L (G E N), R (G E N), \end{array} \right. \\ \left. \mathrm {F R E S H} _ {\text {S y s}}, \mathrm {F R E S H} _ {\text {E n v}}, I E q u a l i t y} \right\}, \\ \end{array}
$$

together with the remaining rules in  $IF$  and  $Env$ . We consider the processing of these rules below, where we again combine the treatment of left-diff instantiations and right-diff instantiations of system rules to improve readability.

- The rule  $GEN$  has only fresh facts as premise and thus any dependency graph with this rule at its root contains at most four rule instances, three of fresh rules and one of  $GEN$  itself. Thus, it is mirrored trivially by itself. The mirror is actually identical (up to the output).  
- The fresh rules  $\mathrm{FRESH}_{\mathrm{Sys}}$  and  $\mathrm{FRESH}_{Env}$  do not have premises. Hence the dependency graphs with them as roots are just their instances, which mirror each other on the left- and right-hand side.  
- For an equality rule instance of  $IEquality$  as the root of a dependency graph, the two premises are the same instance of a variable  $x$ . If both of the premises are adversary generated, then the resulting dependency graphs are the same in the left- and right-hand system, and thus will mirror themselves trivially. Alternatively, if one of the premises uses the output of an instance of the  $GEN$  rule, then there is no dependency graph with a matching second premise, except the one using the same source twice. This is because all of the system outputs cannot be related in meaningful fashion within the Diffie-Hellman exponentiation theory as it does not allow the extraction of exponents, which corresponds to computing discrete logs. As this will never allow a complete dependency graph to be derived, no mirroring dependency graph is needed. In the case of the same source being used twice, i.e., a value being compared with itself, the same premise dependency graphs work for both systems.

Additionally, note that multiple instances of the  $GEN$  rule are entirely unrelated and do not provide any advantage for the adversary. TAMARIN analyzes this and computes all possible variants, determining that no combination is useful.

- For all other adversary rules, it is obvious that they result in identical dependency graphs on both sides. Namely, the construction rules have adversary knowledge input and thus the same dependency graphs as premises.

The VERIFY algorithm therefore returns that verification is successful. TAMARIN verifies this, completely automatically, in 15.2 seconds.

This concludes our two motivating examples. They were small enough that we could give relatively detailed descriptions of VERIFY's workings. For subsequent examples, we will be more concise. Readers interested in the full gory details may generate them themselves by using TAMARIN and running the files for each case study.

# 5.2 Feldhofer's RFID protocol

The RFID protocol due to Feldhofer et al. [17] is of practical interest as it can be implemented with relatively few logic gates using AES encryption and hence it fits well with the requirements of current RFID chips. We use the description from [26] as the basis of our model, which we present in

$$
\begin{array}{l} R \to T: n r \\ T \rightarrow R: \quad \left\{\left| n r, n t \right|\right\} _ {k (R, T)} \\ R \rightarrow T: \left\{\left| n t, n r \right|\right\} _ {k (R, T)} \\ \end{array}
$$

Figure 5: RFID protocol

Figure 5 using Alice&Bob notation. The protocol is between a reader  $R$  and a tag  $T$  that share a key  $k(R, T)$ . Note that  $\{|\ldots|_k\}_k$  denotes symmetric encryption in this example.

In the first message, the reader sends a random nonce to the tag. In the second message, the tag sends back that nonce and one of its own choosing, encrypted with the shared key. In the third message, the reader responds with the same nonces in reverse order, also encrypted.

The desired security property for this protocol is privacy for the tags. Namely, if at least two tags share a key with a reader (and in practice, there will be many such tags), then the adversary cannot determine which tag is actually communicating with the reader. TAMARIN verifies this in under 1.6 seconds.

# 5.3 TPM_Envelope protocol

We first briefly explain the key part of this protocol [13] and afterwards present the TAMARIN rules along with further details. A stateful Trusted Platform Module (TPM) creates a one-use public/private key pair, and publishes the public key. A participant Alice then encrypts a nonce (the secret) with the public key (creating an envelope), which she sends to a participant Bob. Bob then either requests from the TPM the envelope's content, learning the secret, or requests a TPM-signed certificate stating that he did not ask for the content. In both cases, the TPM complies with the request and changes its state in such a way that it can afterwards only comply with repetitions of the first request, but never with the other request. This is where mutable state is crucial, i.e., the original capability of issuing either the certificate or the secret is revoked once the choice is made. The trace-based secrecy property verified in [13] states that the adversary may learn either the certificate or the secret, but not both.

We investigated whether this protocol additionally satisfies the real-or-random property for the secret. We therefore added a real-or-random challenge to the end of Alice's protocol execution, which sends out either the real secret or a random value. TAMARIN fails to prove this property and instead returns a simple attack, provided the encryption used is deterministic. The attack is as follows: the adversary (impersonating Bob) asks for the proof of never having received the secret from the TPM, and thus he must be unable to learn the secret. But, he can still distinguish whether the real-or-random challenge emits the real secret or a random value. He does this using the previously published public key, and encrypting the emitted value with it. Afterwards, he compares the resulting encryption to the envelope, and he learns that it is the real secret if it matches the envelope and a random value otherwise.

Inspecting this attack it is easy to see that it fails when probabilistic encryption is used instead. The adversary can still encrypt the emitted value with the public key, but the equality check against the envelope will always fail because the added randomness is different in the envelope and the adversary-generated comparison encryption.

In Figure 6 we present the rules used to model the pro

tocol TPM_Envelope in TAMARIN. Note that we omit here some details, which can be found in the model file included at [1]. First we explain the rules concerning the TPM's platform configuration registers (PCR). The Init rule initializes the PCR to the initial string 'pcr0', and generates the fresh authentication identification key  $aik$  stored in the persistent AIK fact and sends out the public key  $pk(aik)$ . This models a long-term key for the TPM. The extension rule Extend allows any PCR to be extended to the hash of the concatenation of its previous value and an input. This is used when a client later either extends the PCR with 'deny' or 'obtain'. This changes the TPM's state to allow creation of a certificate that the envelope was not opened ('deny'), or respectively opens the envelope ('obtain'). Rule CertK certifies a public key for which the TPM has stored the associated private key in the persistent key table fact KT with a particular lock. Locks are PCR values and the TPM will only extract the private key when the PCR value matches this lock. In the rule Quote, the current PCR value is sent out authently, signed with the TPM's long-term key. The TPM's last rule is Unbind. It takes an envelope as input, and if the public key used to encrypt the envelope matches the private key in the key table, where additionally the lock in the key table matches the current PCR value, then the message in the envelope is decrypted and sent out.

The participant Alice requests an envelope key in her first rule A1 by extending the PCR with a nonce  $n$  of her choice. In rule A2, she creates the secret to be put in the envelope encryption and checks that the TPM certifies that the key can only be obtained if the PCR state is extended with 'obtain' and then she uses the certified public key to encrypt her secret. Alice then publishes the envelope while keeping state in A2 for her next rule and in A2ror for the real-or-random challenge. Rule A3 uses the state in A2 to check that the TPM's PCR was extended with 'deny' (which means it has not yet, and can now no longer, decrypt the envelope) and then notes the action Denied. We are only interested in traces where the adversary can show this certificate. The rule CLKey is used with 'obtain' as the lock input to add a new private key to the TPM's key table that is used in rule A2. It can of course be used with other inputs, but the resulting keys are not interesting to us. Now the key can only be extracted with a PCR extended with 'obtain', and thus the certificate with 'deny' is unavailable. The last rule is the ROR rule; this either outputs the real secret or a random value.

The TAMARIN prover finds the attack described above for the observational equivalence of the TPM_Envelope protocol. Note that this is a stronger property than trace-based secrecy, which had been verified by [13], so the two results are compatible. We therefore conclude that this protocol should only be used with probabilistic encryption, and not with deterministic encryption.

This example illustrates TAMARIN's handling of mutable state, which other tools cannot handle. It also illustrates the difference between trace-based properties and observational equivalence-based properties.

# 6. RELATED WORK AND CONCLUSION

We have shown how to take the well-established modeling formalism of multiset rewriting and extend it with a novel definition of observational equivalence. The result is well-suited for the verification of cryptographic protocols,

Init:  $\mathsf{Fr}(aik) - \mathbb{I}\rightarrow \mathsf{PCR}('pcr0')$  ,AIK(aik),Out(pk(aik))

Ext:  $\mathsf{PCR}(x),\mathsf{ln}(y)\longrightarrow \mathsf{PCR}(h(x,y))$

CertK: AIK(aik),KT(lock,sk)  $\longrightarrow$  Out(sign('certk',lock,pk(sk)>,aik))

Quote:  $\mathsf{PCR}(x),\mathsf{AIK}(aik)\longrightarrow$  PCR(x),Out(sign(  $\langle \langle^{\prime}c e r t c p r^{\prime},x\rangle ,a i k\rangle)$

Unbind:  $\mathsf{PCR}(x),\mathsf{KT}(x,sk),\mathsf{ln}(\mathsf{aenc}(m,pk(sk)))\longrightarrow$  PCR(x),Out(m)

A1:  $\operatorname{Fr}(n), \operatorname{PCR}(x) \longrightarrow \operatorname{PCR}(h(x, n))$ , A1(n)

A2: Fr(s), A1(n), AIK(aik),  
In(sign(''certk', h(h('pcr0', n), 'obtain'), pk), aik))  
→[→Out(aenc(s, pk)), A2(n, s), A2ror(s)

A3: In(sign('certpcr', h(h('pcr0', n), 'deny')), aik)), A2(n, s), AIK(aik) - [ Denied(s)]→

CLKey:Fr(sk),PCR(x),In(lock)→[]→ PCR(x),KT(h(x,lock),sk),Out(pk(sk))

ROR:A2ror(s),Fr(f)→Out(diff[s,f])

Figure 6: Rule set modeling the TPM-envelope

as well as other applications. Based on this, we have implemented an algorithm to prove observational equivalence for protocols specified in multiset rewriting and demonstrated its effectiveness on a number of case studies. Combining TAMARIN's constraint solving with the bi-system notion results in our approach's high degree of automation.

Our equivalence notion has similarities with other notions of observational equivalence considered in the literature, including trace equivalence [11], bisimulation [2], and notions based on contexts [2, 11, 7]. However, multiset rewriting and our observational equivalence definition are more flexible than the previous approaches as we can choose the environment as well as the underlying equational theory. As illustrated in Example 5 in Section 3, this can, for example, be used to model different types of attackers. In process algebras used for protocol verification, like the applied  $\pi$ -calculus, the environment is implicitly defined and cannot be changed. Moreover, we support mutable state and a larger set of equational theories than other approaches as detailed below.

Various other tools exist for verifying notions of observational equivalence. APTE [9, 11] and AKISS [8] both verify trace equivalence, but are limited to a bounded number of sessions. Moreover, AKISS does not support nontrivial else branches or private channels. ProVERIF [7] verifies observational equivalence in the applied  $\pi$ -calculus for an unbounded number of sessions, but it cannot handle mutable state [3], for example, a protocol that switches between the states  $a$  and  $b$ . Extensions for ProVERIF that can deal with Diffie-Hellman equational theories [20] do not support observational equivalence. Note that our approach's restriction to bi-systems is similar to ProVERIF's restriction to bi-processes. SPEC [25] verifies open bisimulation in the spi-calculus, but unlike our approach it only supports a fixed number of cryptographic primitives and is limited to a bounded number of sessions.

In contrast to the above, there are tools like STATVERIF [3] and SAPIC [19] that support mutable state. However, they cannot verify observational equivalence. Similarly, TAMARIN, which is used as SAPIC's back-end, supports mutable state, an unbounded number of sessions, and also Diffie-Hellmann equational theories. However, prior to our extension, it

could not prove any notion of observational equivalence.

Another multiset rewriting-based approach that supports observational equivalence is Maude-NPA [23]. It creates the synchronous product of two very similar protocols, similar to our use of bi-systems. Their approach suffers from termination problems [23] and thus presents only attacks.

As future work, we plan to extend our approach so that the verification of observational equivalence is also possible when one rule must be matched by a different rule, or even by multiple rules. We will also tackle protocols with loops, where proofs will likely require induction. Moreover, we intend to look at larger protocols, such as authenticated key exchange protocols with perfect forward secrecy, such as NAXOS and its variants.

# 7. REFERENCES

[1] Tamarin - tool and extended papers. http://www.infsec.ethz.ch/research/software/tamarin.html.  
[2] Martin Abadi and Cedric Fournet. Mobile values, new names, and secure communication. In Proceedings of the 28th Symposium on Principles of Programming Languages (POPL'01), pages 104-115, New York, 2001. ACM.  
[3] Myrto Arapinis, Joshua Phillips, Eike Ritter, and Mark Dermot Ryan. Statverif: Verification of stateful processes. Journal of Computer Security, 22(5):743-821, 2014.  
[4] David Basin, Cas Cremers, and Catherine Meadows. Model checking security protocols. In Handbook of Model Checking, chapter 24. Springer, 2015. To appear.  
[5] Mihir Bellare, Anand Desai, David Pointcheval, and Phillip Rogaway. Relations among notions of security for public-key encryption schemes. In CRYPTO, volume 1462 of LNCS, pages 26-45. Springer, 1998.  
[6] Mihir Bellare and Phillip Rogaway. Entity authentication and key distribution. In CRYPTO, volume 773 of LNCS, pages 232-249. Springer, 1993.  
[7] Bruno Blanchet, Martin Abadi, and Cédric Fournet. Automated verification of selected equivalences for security protocols. Journal of Logic and Algebraic Programming, 75(1):3-51, February-March 2008.  
[8] Rohit Chadha, Stefan Ciobáča, and Steve Kremer. Automated verification of equivalence properties of cryptographic protocols. In Helmut Seidl, editor, *ESOP*, volume 7211 of LNCS, pages 108-127. Springer, 2012.  
[9] Vincent Cheval. APTE: An algorithm for proving trace equivalence. In TACAS, volume 8413 of LNCS, pages 587-592. Springer, 2014.  
[10] Vincent Cheval and Bruno Blanchet. Proving more observational equivalences with ProVerif. In *Principles of Security and Trust (POST)*, volume 7796 of LNCS, pages 226-246. Springer, 2013.  
[11] Vincent Cheval, Véronique Cortier, and Stéphanie Delaune. Deciding equivalence-based properties using constraint solving. Theor. Comput. Sci., 492:1-39, 2013.  
[12] Stéphanie Delaune, Steve Kremer, and Mark Ryan. Verifying privacy-type properties of electronic voting protocols. Journal of Computer Security, 17:435-487, December 2009.

[13] Stéphanie Delaune, Steve Kremer, Mark Dermot Ryan, and Graham Steel. Formal analysis of protocols based on TPM state registers. In CSF, pages 66-80. IEEE, 2011.  
[14] Jannik Dreier, Pascal Lafourcade, and Yassine Lakhnech. Defining privacy for weighted votes, single and multi-voter coercion. In *ESORICS*, volume 7459 of LNCS, pages 451-468. Springer, 2012.  
[15] Jannik Dreier, Pascal Lafourcade, and Yassine Lakhnech. A formal taxonomy of privacy in voting protocols. In Proceedings of IEEE International Conference on Communications (ICC'12), pages 6710-6715, Ottawa, ON, Canada, 2012. IEEE.  
[16] Jannik Dreier, Pascal Lafourcade, and Yassine Lakhnech. Formal verification of e-auction protocols. In Proceedings of the 2nd Conference on Principles of Security and Trust (POST'13), volume 7796 of LNCS, pages 247-266, Rome, Italy, 2013. Springer Verlag.  
[17] Martin Feldhofer, Sandra Dominikus, and Johannes Wolkerstorfer. Strong authentication for RFID systems using the aes algorithm. In Cryptographic Hardware and Embedded Systems-CHES 2004, pages 357-370. Springer, 2004.  
[18] Michèle Feltz and Cas Cremers. On the limits of authenticated key exchange security with an application to bad randomness. Cryptology ePrint Archive, Report 2014/369, 2014.  
[19] Steve Kremer and Robert Kunnemann. Automated analysis of security protocols with global state. In 2014 IEEE Symposium on Security and Privacy, SP 2014, Berkeley, CA, USA, May 18-21, 2014, pages 163-178. IEEE Computer Society, 2014.  
[20] Ralf Küsters and Tomasz Trudierung. Using ProVerif to analyze protocols with Diffie-Hellman exponentiation. In Computer Security Foundations Symposium (CSF), pages 157-171. IEEE, 2009.  
[21] Brian LaMacchia, Kristin Lauter, and Anton Mityagin. Stronger security of authenticated key exchange. In Provable Security, pages 1-16. Springer, 2007.  
[22] Simon Meier, Benedikt Schmidt, Cas Cremers, and David Basin. The TAMARIN Prover for the Symbolic Analysis of Security Protocols. In  $CAV$ , volume 8044 of LNCS, pages 696-701. Springer, 2013.  
[23] Sonia Santiago, Santiago Escobar, Catherine Meadows, and José Meseguer. A formal definition of protocol indistinguishability and its verification using Maude-NPA. In *Security and Trust Management* (STM) 2014, pages 162-177. Springer, 2014.  
[24] Benedikt Schmidt, Simon Meier, Cas Cremers, and David Basin. Automated analysis of Diffie-Hellman protocols and advanced security properties. In Computer Security Foundations Symposium (CSF), pages 78-94. IEEE, 2012.  
[25] Alwen Tiu and Jeremy E. Dawson. Automating open bisimulation checking for the spi calculus. In CSF, pages 307-321. IEEE Computer Society, 2010.  
[26] Ton Van Deursen, Sjouke Mauw, and Saša Radomirović. Untraceability of RFID protocols. In Information Security Theory and Practices. Smart Devices, Convergence and Next Generation Networks, pages 1-15. Springer, 2008.