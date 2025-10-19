# Low-Cost Solutions for Preventing Simple Side-Channel Analysis: Side-Channel Atomicity

Benoit Chevallier-Mames, Mathieu Ciet, and Marc Joye

Abstract—This paper introduces simple methods to convert a cryptographic algorithm into an algorithm protected against simple side-channel attacks. Contrary to previously known solutions, the proposed techniques are not at the expense of the execution time. Moreover, they are generic and apply to virtually any algorithm. In particular, we present several novel exponentiation algorithms, namely, a protected square-and-multiply algorithm, its right-to-left counterpart, and several protected sliding-window algorithms. We also illustrate our methodology applied to point multiplication on elliptic curves. All these algorithms share the common feature that the complexity is globally unchanged compared to the corresponding unprotected implementations.

Index Terms—Cryptographic algorithms, side-channel analysis, protected implementations, atomicity, exponentiation, elliptic curves.

# 1 INTRODUCTION

ACCORDING to Goldreich [1], cryptography deals with the conceptualization, definition, and construction of computing systems that address security concerns. We would like to add that cryptography is also concerned with concrete implementations of such systems. This, in turn, implies that not only the systems, but also their implementations must withstand any abuse or misuse.

Basically, there are two main families of implementation attacks: faults attacks [2] and side-channel attacks [3], [4]. This paper only deals with the second family of attacks and more precisely with simple (i.e., nondifferential) side-channel attacks.

Suppose that (part of) an algorithm consists of a loop where the execution of a given set of instructions depends on certain input values. If, from some side-channel information (e.g., timing or power consumption), one can distinguish which set of instructions is processed, then one can retrieve some secret data (if any) involved during the course of the algorithm. This is the basic idea behind simple side-channel attacks.

For example, imagine that, at a given step, a secret bit is used to select process  $\Pi_0$  or  $\Pi_1$ . A straightforward countermeasure against simple side-channel attacks consists in making processes  $\Pi_0$  and  $\Pi_1$  indistinguishable. This is usually achieved by executing process  $\Pi_0$  followed by a fake execution of process  $\Pi_1$  when process  $\Pi_0$  must be executed, and by executing a fake execution of process  $\Pi_0$  followed by process  $\Pi_1$  when process  $\Pi_1$  must be executed. Such a solution is however unsatisfactory from a computational perspective because the running time can be increased by a nonnegligible factor.

- B. Chevallier-Mames and M. Joye are with the Card Security Group, Gemplus, La Ciotat, France.
E-mail: {benoit.chevallier-mames, marc.joye}@gemplus.com.  
- M. Ciet is with the UCL Crypto Group, Université catholique de Louvain, Louvain-la-Neuve, Belgium. E-mail: ciet@dice.ucl.ac.be.

Manuscript received 14 Jan. 2003; revised 18 Sept. 2003; accepted 8 Oct. 2003.

For information on obtaining reprints of this article, please send e-mail to: tc@computer.org, and reference IEEECS Log Number 118136.

In a sense, our approach refines this obvious solution, as much as possible. By potentially inserting dummy (fake) operations, we divide each process so that it can be expressed as the repetition of instruction blocks which appear equivalent by side-channel analysis. Such a block is called a side-channel atomic block. Building on this, we develop several approaches for unrolling the whole code so that it appears as an uninterrupted succession of the processes. In other words, the whole code appears as a succession of blocks that are indistinguishable by simple side-channel analysis. Remarkably, contrary to previous solutions, the techniques we propose are inexpensive and present the additional advantage of being fully generic, i.e., they apply to a large variety of cryptographic algorithms.

The rest of this paper is organized as follows: In the next section, we define the notion of side-channel atomicity. We explain how to efficiently convert a cryptographic algorithm into an algorithm protected against simple side-channel attacks. Then, in Sections 3 and 4, we provide concrete applications to the RSA cryptosystem and to elliptic curve cryptosystems. Finally, we conclude in Section 5.

# 2 SIDE-CHANNEL ATOMICITY

# 2.1 Side-Channel Atomic Blocks

We view a process as a sequence of instructions. We say that two instructions (or a sequence thereof) are side-channel equivalent if they are indistinguishable through side-channel analysis. This relation is denoted by symbol “ $\sim$ .” From this, we define what we call a common side-channel atomic block.

Definition 1. Side-channel atomicity [5]: Given a set of processes  $\{\Pi_0, \dots, \Pi_n\}$ , a common side-channel atomic block  $\Gamma$  for  $\Pi_0, \dots, \Pi_n$  is a side-channel equivalent sequence of instructions so that each process  $\Pi_j$  ( $0 \leq j \leq n$ ) can be expressed as the repetition of this block  $\Gamma$ , i.e., there exist sequences  $\gamma_{j,i} \sim \Gamma$  s.t.  $\Pi_j = \gamma_{j,1} \| \gamma_{j,2} \| \dots \| \gamma_{j,\ell_j}$ . The instruction sequences  $\gamma_{j,i}$  are called side-channel atomic blocks.

<table><tr><td>Input: x, d = (dm-1, ..., d0)2
Output: y = xd</td></tr><tr><td>R0← 1; R1← x; i← m-1
while (i ≥ 0) do
R0← (R0)2
if (di=1) then R0← R0 · R1
i← i-1
endwhile
return R0</td></tr></table>

Fig. 1. (Unprotected) square-and-multiply algorithm.

A common side-channel atomic block  $\Gamma$  always exists by noticing that fake instructions can be artificially added to an existing process to make the different processes indistinguishable. The main difficulty resides in finding a block  $\Gamma$  which is small with respect to some metric (e.g., running time, code size, etc.). We note that a possible rearranging and/or rewriting of the processes may shorten  $\Gamma$  or limit the number of dummy operations and thus improve the overall performances.

# 2.2 Illustration

Before going further, we quote a simple example: the square-and-multiply algorithm. On input of an element  $x$  in a (multiplicatively written) group  $\mathbb{G}$  and the binary expansion of exponent  $d$ ,  $d = (d_{m-1}, \ldots, d_0)_2$ , the square-and-multiply algorithm returns  $y = x^d$ .

As aforementioned, a valid choice for common side-channel atomic  $\Gamma$  consists of a squaring followed by a (possibly fake) multiplication and a counter decrementation. This algorithm is the well-known square-and-multiply always algorithm [6]. This is the classical way for preventing simple side-channel attacks in the square-and-multiply algorithm.

Such a choice for  $\Gamma$  is suboptimal. Assuming that 1) a squaring operation can be performed by calling the (hardware) multiplication routine and 2) instructions  $R_0 \leftarrow R_0 \cdot R_0$  and  $R_0 \leftarrow R_0 \cdot R_1$  are side-channel equivalent, we can rewrite the previous algorithm to clearly reveal a shorter common side-channel block  $\Gamma$  (see Fig. 2a). Remark the fake instruction  $i \gets i - 0$ . Of course, we assume that this instruction is side-channel equivalent to  $i \gets i - 1$ .

As depicted in Fig. 2a, the algorithm is not balanced. There are two copies of  $\Gamma$  when  $d_{i} = 1$  and only one when  $d_{i} = 0$ . However, as explained in the next section, it is easy to unroll the code so that a side-channel analysis only reveals a regular succession of copies of  $\Gamma$  without enabling to make the distinction amongst the processes being executed (i.e.,  $\Pi_0$  or  $\Pi_1$ ). After simplification, we obtain the algorithm presented in Fig. 2b.

It is worth noting that our protected algorithm (Fig. 2b) only requires  $1.5m$  multiplications, on average, for computing  $y = x^{d}$ , that is, the complexity of the usual, unprotected square-and-multiply algorithm (Fig. 1).<sup>2</sup>

# 2.3 General Methodology

Given different processes  $\Pi_0, \ldots, \Pi_n$ , we first identify a common side-channel atomic block  $\Gamma$ . Next, we write the processes  $\Pi_j$  ( $0 \leq j \leq n$ ) as a repetition of  $\Gamma$ , i.e.,  $\Pi_j = \gamma_{c_j} \| \cdots \| \gamma_{c_j + \ell_j - 1}$ , where  $\ell_j$  is the number of copies of  $\Gamma$  in  $\Pi_j$ ,

$$
\left\{ \begin{array}{l} c _ {0} = 0 \\ c _ {j} = c _ {j - 1} + \ell_ {j - 1} \quad \text {f o r} 1 \leq j \leq n \end{array} \right.,
$$

and with  $\gamma_{k} \sim \Gamma$  for all  $c_{0} \leq k \leq c_{n} + \ell_{n} - 1$ . Our strategy is to execute exactly  $\ell_{j}$  times a sequence side-channel equivalent to  $\Gamma$  for process  $\Pi_{j}$ . As a result, denoting by  $t$  the running time for  $\Gamma$ , the time required for processing  $\Pi_{j}$  will only be  $\ell_{j} \cdot t$  instead of  $(\max_{0 \leq j \leq n} \ell_{j}) \cdot t$  for the trivial solution.

In order to chain the different processes, we use a bit, say  $s$ , to keep track when there are no more blocks  $\gamma_{k} \sim \Gamma$  to be executed when processing  $\Pi_{j}$ . When process  $\Pi_{j}$  is terminated (and, thus,  $s = 1$ ), we have to execute the next process according to the input values of the algorithm. Moreover, at the beginning of each loop, we update  $k$ , the number of the current sequence  $\gamma$ , as

$$
k \leftarrow (\neg s) \cdot (k + 1) + s \cdot f (\text {i n p u t v a l u e s})
$$

so that  $f(\text{input values}) = \mathrm{c}_{j'}$  if the next process to be executed is  $\Pi_{j'}$ . We see that when  $s = 0$ , then the value of  $k$  is incremented by 1. Of course, the above expression for  $k$  must be coded in such a way that no information about the input values is revealed from a given side-channel.

Alternatively,  $k$  can be defined as a counter in the current process; the updating step then becomes:  $k \gets (\neg s) \cdot (k + 1)$ . The input values are used to make the distinction among the different atomic blocks.

The last step consists in expressing each atomic block  $\gamma_{k}$ :

explicitly as the elements of a table, or  
- implicitly as a function of  $k$  and  $s$  (and the input values).

# 3 SIDE-CHANNEL ATOMIC RSA EXPONENTIATION

The most widely used public-key cryptosystem is the RSA [7]. Its basic operation is the (modular) exponentiation, which is usually carried out with the square-and-multiply algorithm. A side-channel atomic version of the square-and-multiply algorithm is given in Fig. 2 (see also [8]). This section presents a protected version of the  $\omega$ -bit sliding-window exponentiation algorithm for any  $\omega > 1$ .<sup>3</sup> It also presents a simplified version for  $\omega = 2$  as well as a right-to-left variant for  $\omega = 1$ . All these new algorithms use the implicit approach.

# 3.1 Assumptions

Our methodology supposes that a simple side-channel analysis does not allow making the distinction between the different atomic blocks (cf. Definition 1). As a consequence, the atomic blocks are device-dependent. From most present-day smart cards equipped with an arithmetic coprocessor, our experience shows that the following operations are side-channel equivalent:4

1. These assumptions are discussed in Section 3.1.  
2. As a side-effect, it also leaks the Hamming weight of the exponent. While this is generally not an issue, we note that the Hamming weight can be masked using standard techniques (e.g., blinding or splitting).

3. The square-and-multiply algorithm corresponds to the case  $\omega = 1$ .

4. This is even more true when hardware countermeasures are activated.

Authorized licensed use limited to: XIDIAN UNIVERSITY. Downloaded on October 19,2025 at 10:36:10 UTC from IEEE Xplore. Restrictions apply.

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/05524a00-be2b-4e14-9c66-8d9e331b7636/dc5721f8c30a8b9a5b99d72829c35152c6ff89fc70c77ca90b95de1f2b05a1f8.jpg)  
(a)

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/05524a00-be2b-4e14-9c66-8d9e331b7636/054e965b8982b284d7d66e63cb9f1e2f69eeb9990b0319174a1166393af7b34a.jpg)  
Fig. 2. Protected square-and-multiply algorithm. (a) Synopsis and (b) side-channel atomic square-and-multiply algorithm.  
(b)

1. The (modular) multiplication of two large registers:  $R_{i} \cdot R_{j}$ , for all  $i, j$ . This includes the case  $i = j$ , provided that the squaring operation is carried out by a call to the hardware multiplication (not to the hardware squaring).  
2. The (modular) addition/subtraction of two large registers:  $R_{i} \pm R_{j}$ , for all  $i, j$ .  
3. The CPU operations, i.e., all arithmetical and logical operations manipulating the CPU registers. If the hardware does not satisfy the assumption, resistance against side-channel analysis can be obtained by a software implementation. For example, if the hardware evaluation of  $b \cdot A$  behaves differently whether bit  $b = 0$  or 1, a simple trick consists in evaluating  $bA$  as  $(b + t)A - tA$  for a random  $t$ ; similarly, the addition  $A \pm b$  can be evaluated as  $A \pm (b + t) \mp t$ .  
4. The equality testing of two CPU registers:  $A \stackrel{?}{=} B$ . Again, if this is not satisfied by the hardware, a software emulation could, for example, read the zero flag resulting from  $A \oplus B$  or perform an OR on all bits of  $A \oplus B$ .  
5. The loading/storing of values from different registers.

The algorithms presented in this section and in Section 4 assume hardware implementations (or software emulations thereof) satisfying the above conditions.

# 3.2 Generic Sliding-Window Algorithm

When additional registers are available, the expected amount of multiplications for evaluating  $y = x^{d}$  can be lowered by precomputing and storing the values of  $x^{2j + 1}$  for  $j \in \{1, \dots, 2^{\omega - 1} - 1\}$  and, then, by left-to-right scanning exponent bits with an  $\omega$ -bit sliding window ([9], Algorithm 14.85). This is an efficient extension of the square-and-multiply algorithm [10], [11] (see Fig. 3).

# 3.3 Simplified Algorithms

A larger value for  $\omega$  in the  $\omega$ -bit sliding-widow algorithm speeds up the computations, but increases the memory requirements. A choice of particular interest for constrained devices is the case  $\omega = 2$ . The resulting algorithm is usually referred to as the  $(M,M^3)$  algorithm. The generic algorithm

of Fig. 3 can then be simplified to the algorithm given in Fig. 4a.

In some cases, it is easier to scan bits from the least significant position to the most significant one. There is a right-to-left analogue of the square-and-multiply algorithm for computing  $y = x^{d}$ . Analogously to Fig. 2, we can modify it into an algorithm preventing simple side-channel attacks. After simplification, we get the protected right-to-left exponentiation algorithm given in Fig. 4b.

There are, of course, numerous possible variants that may be more efficient on a particular given architecture. What is remarkable is that our protected algorithms have roughly the same complexity (running time and memory requirements) as their respective unprotected versions.

# 4 SIDE-CHANNEL ATOMIC ELLIPTIC CURVE POINT MULTIPLICATION

Our methodology applies to virtually any algorithm. We show hereafter how to adapt it in the context of elliptic

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/05524a00-be2b-4e14-9c66-8d9e331b7636/dd4906da7551cdc2471d803d9a66c2e5b4735d9a4dbe2baa4db00e7a31249489.jpg)  
Fig. 3. Side-channel atomic  $\omega$ -bit sliding-window algorithm.

Input:  $x,d = (d_{m - 1},\dots ,d_0)_2$    
Output:  $y = x^{d}$ $R_0\gets 1;R_1\gets x;R_2\gets x^3$ $d_{-1}\gets 0;i\gets m - 1;s\gets 1$    
while  $(i\geq 0)$  do  
 $k\gets (\neg s)\cdot (k + 1)$ $s\gets s\oplus d_i\oplus (d_{i - 1}\wedge (k\bmod 2))$ $R_0\gets R_0\cdot R_{k\cdot s}$ $i\gets i - k\cdot s - \neg d_i$   
endwhile  
return  $R_0$    
(a)  
Input:  $x,d = (d_{m - 1},\ldots ,d_0)_2$   
Output:  $y = x^d$ $R_0\gets 1;R_1\gets x;i\gets 0$ $k\gets 1$   
while  $(i\leq m - 1)$  do  
 $k\gets k\oplus d_i$ $R_k\gets R_k\cdot R_1$ $i\gets i + k$   
endwhile  
return  $R_0$   
(b)

Fig. 4. Further simplified algorithms for constrained devices. (a) Side-channel atomic  $(M, M^3)$  algorithm. (b) Side-channel atomic right-to-left binary algorithm.

curve cryptography [12]. Two categories of elliptic curves are commonly used [13]: elliptic curves over large prime fields and nonsupersingular elliptic curves over binary fields. The basic operation in elliptic curve cryptography consists in computing the multiple of a point, that is, given a point  $P_{1}$  on an elliptic curve, one has to compute  $P_{d} = dP_{1}$ . To ease the presentation, we assume that this is carried out with the (additive version of the) square-and-multiply algorithm. Other methods are discussed in [14]. Our methodology readily applies to those implementation choices as well.

# 4.1 Elliptic Curves Defined over Large Prime Fields

Consider the elliptic curve  $E$  defined over a prime field  $\mathbb{F}_p$  (with  $p > 3$ ) given by the Weierstraß equation

$$
E _ {/ \mathbb {F} _ {p}}: y ^ {2} = x ^ {3} + a x + b.
$$

To avoid field inversion, Jacobian coordinates are generally used [13] for representing points on  $E$ . With Jacobian coordinates, the doubling of  $P_{1}$  is  $2(X_{1},Y_{1},Z_{1}) = (X_{3},Y_{3},Z_{3})$ , where

$$
X _ {3} = M ^ {2} - 2 S, Y _ {3} = M (S - X _ {3}) - T, Z _ {3} = 2 Y _ {1} Z _ {1}
$$

with  $M = 3X_{1}^{2} + aZ_{1}^{4}$ ,  $S = 4X_{1}Y_{1}^{2}$ , and  $T = 8Y_{1}^{4}$ . The sum of two (distinct) points  $P_{1} = (X_{1}, Y_{1}, Z_{1})$  and  $P_{2} = (X_{2}, Y_{2}, Z_{2})$  is  $(X_{3}, Y_{3}, Z_{3})$ , where

$$
\begin{array}{l} X _ {3} = W ^ {3} - 2 U _ {1} W ^ {2} + R ^ {2}, \\ Y _ {3} = - S _ {1} W ^ {3} + R \left(U _ {1} W ^ {2} - X _ {3}\right), Z _ {3} = Z _ {1} Z _ {2} W \\ \end{array}
$$

with  $U_{1} = X_{1}Z_{2}^{2}, U_{2} = X_{2}Z_{1}^{2}, S_{1} = Y_{1}Z_{2}^{3}, S_{2} = Y_{2}Z_{1}^{3}, W = U_{1} - U_{2}$ , and  $R = S_{1} - S_{2}$ .

As the operations doubling or adding points are somewhat involved, we adopt the explicit approach. We refer the reader to the appendix for the detailed formulae leading to the expression of atomic blocks  $\gamma_{k}$  as the rows of matrix:

$$
(u _ {k; l} ^ {*}) _ {0 \leq k \leq 2 5 \atop 0 \leq l \leq 9} = \left( \begin{array}{c c c c c c c c c c} 4 & 1 & 1 & 5 & 4 & 4 & 3 & 4 & 4 & 5 \\ 5 & 3 & 3 & 1 & 1 & 1 & 3 & 1 & 1 & 3 \\ 5 & 5 & 5 & 1 & 1 & 3 & 3 & 1 & 1 & 3 \\ 5 & 0 & 5 & 4 & 4 & 5 & 3 & 5 & 2 & 2 \\ 3 & 3 & 5 & 1 & 1 & 3 & 3 & 1 & 1 & 3 \\ 2 & 2 & 2 & 2 & 2 & 2 & 4 & 1 & 1 & 3 \\ 5 & 1 & 2 & 1 & 1 & 5 & 5 & 1 & 1 & 5 \\ 1 & 4 & 4 & 1 & 1 & 5 & 4 & 1 & 1 & 5 \\ 2 & 2 & 2 & 2 & 2 & 2 & 3 & 5 & 1 & 5 \\ 4 & 4 & 5 & 2 & 2 & 4 & 2 & 4 & 4 & 5 \\ 4 & 9 & 9 & 5 & 1 & 5 & 5 & 5 & 1 & 5 \\ 1 & 1 & 4 & 5 & 1 & 5 & 5 & 5 & 1 & 5 \\ 4 & 4 & 9 & 5 & 1 & 5 & 5 & 5 & 1 & 5 \\ 2 & 2 & 4 & 5 & 1 & 5 & 5 & 5 & 1 & 5 \\ 4 & 3 & 3 & 5 & 1 & 5 & 5 & 5 & 1 & 5 \\ 5 & 4 & 7 & 2 & 2 & 5 & 5 & 5 & 1 & 5 \\ 4 & 3 & 4 & 2 & 2 & 5 & 6 & 6 & 5 & 6 \\ 4 & 4 & 8 & 6 & 5 & 6 & 4 & 4 & 2 & 4 \\ 3 & 3 & 9 & 6 & 5 & 6 & 6 & 6 & 5 & 6 \\ 3 & 3 & 5 & 6 & 5 & 6 & 6 & 6 & 5 & 6 \\ 6 & 5 & 5 & 6 & 3 & 6 & 3 & 6 & 3 & 6 \\ 1 & 1 & 6 & 1 & 1 & 4 & 4 & 1 & 1 & 4 \\ 5 & 5 & 6 & 6 & 1 & 2 & 2 & 6 & 2 & 6 \\ 1 & 4 & 4 & 1 & 1 & 5 & 6 & 1 & 1 & 6 \\ 2 & 2 & 5 & 1 & 1 & 6 & 3 & 6 & 1 & 6 \\ 4 & 4 & 6 & 2 & 2 & 4 & 6 & 6< fcel>\end{array} \right).
$$

The resulting algorithm is given in Fig. 5.

Again, it is worth noting that, in terms of field multiplications, this algorithm is as efficient as the corresponding unprotected implementation (cf. [13]).

# 4.2 Elliptic Curves Defined over a Binary Field

Atomicity is a relative notion. In the previous examples, we considered addition and multiplication as basic operations. One could also imagine that division is an basic operation; for instance, if division is provided by a dedicated hardware routine. The more different (from a side-channel perspective) basic operations there are, the more difficult it is to exhibit a common side-channel atomic block  $\Gamma$ . We give hereafter an example involving a division (a rather costly operation) as basic operation.

For efficiency reasons, it is recommended to use affine coordinates for adding points on an elliptic curve defined over a binary field [15]. A (nonsupersingular) elliptic curve  $E$  defined over the binary field  $\mathbb{F}_{2^q}$  is given by the Weierstraß equation

$$
E _ {/ \mathbb {F} _ {2 ^ {l}}}: y ^ {2} + x y = x ^ {3} + a x ^ {2} + b.
$$

In affine coordinates (cf. [13]), the doubling of point  $P_{1} = (x_{1},y_{1})$  is  $2(x_{1},y_{1}) = (x_{3},y_{3})$ , where

$$
x _ {3} = a + \lambda^ {2} + \lambda , \quad y _ {3} = (x _ {1} + x _ {3}) \lambda + x _ {3} + y _ {1}
$$

Input:  $P_{1} = (X_{1},Y_{1},Z_{1}),d = (1,d_{m - 2},\dots ,d_{0})_{2}$  and matrix  $(u_{k,l}^{*})$  as above   
Output:  $P_{d} = dP_{1}$ $R_0\gets a;R_1\gets X_1;R_2\gets Y_1;R_3\gets Z_1;R_7\gets X_1;R_8\gets Y_1;R_9\gets Z_1$ $i\gets m - 2;s\gets 1$    
while  $(i\geq 0)$  do   
 $k\gets (\neg s)\cdot (k + 1)$ $s\gets d_i\cdot (k\mathrm{div}25) + (\neg d_i)\cdot (k\mathrm{div}9)$ $R_{u_{k,0}^*}\gets R_{u_{k,1}^*}\cdot R_{u_{k,2}^*};R_{u_{k,3}^*}\gets R_{u_{k,4}^*} + R_{u_{k,5}^*};R_{u_{k,6}^*}\gets -R_{u_{k,6}^*};R_{u_{k,7}^*}\gets R_{u_{k,8}^*} + R_{u_{k,9}^*}$ $i\gets i - s$    
endwhile   
return  $(R_1,R_2,R_3)$

Fig. 5. Side-channel atomic double-and-add algorithm for elliptic curves over  $\mathbb{F}_p$ .

with  $\lambda = x_{1} + (y_{1} / x_{1})$ . The sum of two (distinct) points  $P_{1} = (x_{1}, y_{1})$  and  $P_{2} = (x_{2}, y_{2})$  is  $(x_{3}, y_{3})$ , where

$$
x _ {3} = a + \lambda^ {2} + \lambda + x _ {1} + x _ {2}, \quad y _ {3} = \left(x _ {1} + x _ {3}\right) \lambda + x _ {3} + y _ {1}
$$

with  $\lambda = (y_{1} + y_{2}) / (x_{1} + x_{2})$ . We clearly see that doubling and addition of points can be made very similar. As a result, we choose for  $\Gamma$  a whole elliptic curve doubling or addition (see Fig. 6a). Only two extra (field) additions are needed for doubling a point compared to the unprotected version of [13].

From this, an efficient protected double-and-add algorithm can then be derived (see Fig. 6b).

# 5 CONCLUSION

This paper introduced the notion of common side-channel atomicity. Based on this, novel solutions toward resistance against side-channel attacks were presented. The proposed solutions are generic and apply to a large variety of cryptographic systems. In particular, they apply to exponentiation-based systems for which they lead to protected algorithms having roughly the same efficiency as their straightforward (i.e., unprotected) implementations. Finally, it should be noted that our methodology nicely combines with countermeasures against the more sophisticated differential analysis.

# APPENDIX A

# MATRIX REPRESENTATION FOR THE SIDE-CHANNEL ATOMIC DOUBLE-AND-ADD ALGORITHM FOR ELLIPTIC CURVES OVER  $\mathbb{F}_p$

This appendix details how matrix  $(u_{k,l}^{*})$  used in the double-and-add algorithm of Fig. 5 was obtained.

From the point addition formulae given in Section 4.1, we see that doubling a point requires 10 multiplications and adding two points requires 16 multiplications. In addition to multiplications, adding or doubling points also involve (field) additions/subtractions. Consequently, a common side-channel atomic block,  $\Gamma$ , must at least include one multiplication and one addition (a subtraction can be considered as a special case of negation followed by an addition). Since 1) the formula for adding two (distinct)

points requires more multiplications than (field) additions, and 2) the formula for doubling a point requires 11 (field)

Input:  $(T_{1},T_{2}) = P_{1}$ $(T_{3},T_{4}) = P_{2}$   
Output:  $P_{1} + P_{2}$  or  $2P_{1}$   
Addition:  $P_{1} \leftarrow P_{2} + P_{1}$  Doubling:  $P_{1} \leftarrow 2P_{1}$ $T_{1} \leftarrow T_{1} + T_{3} (= x_{1} + x_{2})$ $T_{6} \leftarrow T_{1} + T_{3}$  (fake)  
 $T_{2} \leftarrow T_{2} + T_{4} (= y_{1} + y_{2})$ $T_{6} \leftarrow T_{3} + T_{6}$  ( $= x_{1}$ )  
 $T_{5} \leftarrow T_{2} / T_{1}$  ( $= \lambda$ )  $T_{5} \leftarrow T_{2} / T_{1}$  ( $= y_{1} / x_{1}$ )  
 $T_{1} \leftarrow T_{1} + T_{5}$ $T_{5} \leftarrow T_{1} + T_{5}$  ( $= \lambda$ )  
 $T_{6} \leftarrow T_{5}^{2}$  ( $= \lambda^{2}$ )  $T_{1} \leftarrow T_{5}^{2}$  ( $= \lambda^{2}$ )  
 $T_{6} \leftarrow T_{6} + a$  ( $= \lambda^{2} + a$ )  $T_{1} \leftarrow T_{1} + a$  ( $= \lambda^{2} + a$ )  
 $T_{1} \leftarrow T_{1} + T_{6}$  ( $= x_{3}$ )  $T_{1} \leftarrow T_{1} + T_{5}$  ( $= x_{3}$ )  
 $T_{2} \leftarrow T_{1} + T_{4}$  ( $= x_{3} + y_{2}$ )  $T_{2} \leftarrow T_{1} + T_{2}$  ( $= x_{3} + y_{1}$ )  
 $T_{6} \leftarrow T_{1} + T_{3}$  ( $= x_{2} + x_{3}$ )  $T_{6} \leftarrow T_{1} + T_{6}$  ( $= x_{1} + x_{3}$ )  
 $T_{5} \leftarrow T_{5} \cdot T_{6}$ $T_{5} \leftarrow T_{5} \cdot T_{6}$ $T_{2} \leftarrow T_{2} + T_{5}$  ( $= y_{3}$ )  $T_{2} \leftarrow T_{2} + T_{5}$  ( $= y_{3}$ )  
return ( $T_{1},T_{2}$ )  
(a)  
Input:  $P_{1} = (x_1,y_1),d = (1,d_m - 2,\dots ,d_0)_2$   
Output:  $P_d = dP_1$ $R_1 \leftarrow x_1; R_2 \leftarrow y_1; R_3 \leftarrow x_1; R_4 \leftarrow y_1$ $i \leftarrow m - 2; s \leftarrow 1$   
while ( $i \geq 0$ ) do  
 $k \leftarrow (\neg s) \cdot (k + 1); s \leftarrow k \lor (\neg d_i)$ $R_{6-5k} \leftarrow R_1 + R_3; R_{6-4k} \leftarrow R_{3-k} + R_{6-2k}$ $R_5 \leftarrow R_2 / R_1$ $R_{5-4k} \leftarrow R_1 + R_5$ $R_{1+5k} \leftarrow (R_5)^2$ $R_{1+5k} \leftarrow R_{1+5k} + a$ $R_1 \leftarrow R_1 + R_{5+k}$ $R_2 \leftarrow R_1 + R_{2+2k}; R_6 \leftarrow R_1 + R_{6-3k}$ $R_5 \leftarrow R_5 \cdot R_6; R_2 \leftarrow R_2 + R_5$ $i \leftarrow i - s$   
endwhile  
return ( $R_1,R_2$ )

(b)

Fig. 6. Side-channel atomic elliptic curve algorithms. (a) Side-channel atomic elliptic curve addition for elliptic curves over  $\mathbb{F}_2q$ . (In order to save a register, we take advantage of commutativity by computing  $P_{1} \gets P_{2} + P_{1}$  instead of  $P_{1} \gets P_{1} + P_{2}$  for the elliptic curve addition.) (b) Side-channel atomic double-and-add algorithm for elliptic curves over  $\mathbb{F}_2q$ .

<table><tr><td colspan="3">Point doubling</td><td colspan="3">Point addition</td></tr><tr><td colspan="3">T0←a,T1←X1,T2←Y1,T3←Z1</td><td colspan="3">T1←X1,T2←Y1,T3←Z1,T7←X2,T8←Y2,T9←Z2</td></tr><tr><td rowspan="2">1.</td><td>T4←T1·T1 (=X12)T5←T4+T4 (=2X12)</td><td>6.</td><td>T2←T2·T2 (=Y12)T2←T2+T2 (=2Y12)</td><td>1.</td><td>T4←T9·T9 (=Z22)★9.</td></tr><tr><td>T4←T4+T5 (=3X12)</td><td>7.</td><td>T5←T1·T2 (=S)T5←-T5 (=S)</td><td>2.</td><td>T1←T1·T4 (=U1)10.</td></tr><tr><td rowspan="2">2.</td><td>T5←T3·T3 (=Z12)T1←T1+T1 (=2X1)</td><td>8.</td><td>T1←T4·T4 (=M2)T1←T1+T5 (=M2-S)T1←T1+T5 (=X2)</td><td>3.</td><td>T4←T4·T9 (=Z23)★11.</td></tr><tr><td>T5←T5·T5 (=Z14)</td><td>9.</td><td>T2←T2·T2 (=4Y14)T2←T2+T2 (=T)T5←T1+T5 (=X2-S)</td><td>4.</td><td>T2←T2·T4 (=S1)12.</td></tr><tr><td rowspan="2">3.</td><td>T5←T0·T5 (=aZ14)T4←T4+T5 (=M)</td><td rowspan="2">10.</td><td rowspan="5">T4←T4·T5 (=Y2-T)T2←T2+T4 (=Y2)T2←-T2 (=Y2)</td><td rowspan="5">5.</td><td>T4←T3·T3 (=Z12)★13.</td></tr><tr><td>T5←T2+T2 (=2Y1)</td><td>T6←T2+T6 (=W3)</td></tr><tr><td rowspan="3">4.</td><td>T3←T3·T5 (=Z2)</td><td rowspan="3"></td><td>T6←T1+T2 (=S1+U1V)</td></tr><tr><td>T4←T4+T5 (=M)</td><td>T4←-T4 (=R)★</td></tr><tr><td>T5←T2+T2 (=2Y1)</td><td>T6←T2+T6 (=U1W2)</td></tr><tr><td rowspan="3">5.</td><td>T3←T3·T5 (=Z2)</td><td rowspan="3">10.</td><td rowspan="3">T4←T4·T5 (=Y2-T)T2←T2+T4 (=Y2)T2←-T2 (=Y2)</td><td rowspan="3">6.</td><td>T5←T4·T7 (=U2)14.</td></tr><tr><td>T4←T4+T5 (=M)</td><td>T1←T4·T4 (=R2+W3)</td></tr><tr><td>T5←T2+T2 (=2Y1)</td><td>T1←T1+T5 (=R2+W2)</td></tr><tr><td rowspan="4" colspan="3">These formulae assume that multiplication by parameter a (cf. Step 4) behaves identically as a multiplication with another value. If this multiplication can be distinguished by side-channel analysis, elliptic curve operations can be performed on a randomly chosen isomorphic curve [16]. Provided that multiplication by -a cannot be distinguished, another way to prevent side-channel leakage is to replace above Steps 2, 3 and 4 by</td><td rowspan="4">T5←T0·T5</td><td rowspan="4">7.</td><td>T4←T4·T4 (=Z13)★15.</td></tr><tr><td>T1←T1+T5 (=R2+W3)</td></tr><tr><td>T6←-T6 (=-U1W2)</td></tr><tr><td>T1←T1+T6 (=X3+U1)</td></tr><tr><td rowspan="4">2.</td><td>T5←T3·T3</td><td>3.</td><td>T5←T5·T5</td><td>8.</td><td>T4←T4·T8 (=S2)16.</td></tr><tr><td>T1←T1+T1</td><td>4.</td><td>T4←T4+T5</td><td>9.</td><td>T4←T4·T6 (=Y3+S1V)</td></tr><tr><td>T0←-T0</td><td></td><td>T0←-T0</td><td></td><td>T2←T2+T4 (=Y3)★</td></tr><tr><td>T5←-T5</td><td></td><td>T5←T2+T2</td><td></td><td>T4←T2+T4 (=R)★</td></tr></table>

Fig. 7. Expressing point doubling and point addition as a repetition of blocks  $\Gamma$ .

Authorized licensed use limited to: XIDIAN UNIVERSITY. Downloaded on October 19,2025 at 10:36:10 UTC from IEEE Xplore. Restrictions apply.

additions/subtractions, we choose to express  $\Gamma$  with 1 (field) multiplication and 2 (field) additions (along with a negation to possibly perform a subtraction).

We now express the point doubling and point addition as a repetition of blocks side-channel equivalent to  $\Gamma$ . A “ $\star$ ” indicates that any register that does not disturb the course of the algorithm can be selected (see Fig. 7).

Replacing the “ $\star$ ” by appropriate choices, process  $\Pi_0$  (doubling followed by an addition) and process  $\Pi_1$  (doubling) in the double-and-add algorithm can be defined by matrix

$$
(u _ {k, l}) _ {0 \leq k \leq 3 5} = \left( \begin{array}{c c c c c c c c c c c} 4 & 1 & 1 & 5 & 4 & 4 & 3 & 4 & 4 & 5 & 0 \\ 5 & 3 & 3 & 1 & 1 & 1 & 3 & 1 & 1 & 3 & 0 \\ 5 & 5 & 5 & 1 & 1 & 3 & 3 & 1 & 1 & 3 & 0 \\ 5 & 0 & 5 & 4 & 4 & 5 & 3 & 5 & 2 & 2 & 0 \\ 3 & 3 & 5 & 1 & 1 & 3 & 3 & 1 & 1 & 3 & 0 \\ 2 & 2 & 2 & 2 & 2 & 2 & 4 & 1 & 1 & 3 & 0 \\ 5 & 1 & 2 & 1 & 1 & 5 & 5 & 1 & 1 & 5 & 0 \\ 1 & 4 & 4 & 1 & 1 & 5 & 4 & 1 & 1 & 5 & 0 \\ 2 & 2 & 2 & 2 & 2 & 2 & 3 & 5 & 1 & 5 & 0 \\ 4 & 4 & 5 & 2 & 2 & 4 & 2 & 4 & 4 & 5 & 0 \\ 4 & 9 & 9 & 5 & 1 & 5 & 5 & 5 & 1 & 5 & 0 \\ 1 & 1 & 4 & 5 & 1 & 5 & 5 & 5 & 1 & 5 & 0 \\ 4 & 4 & 9 & 5 & 1 & 5 & 5 & 5 & 1 & 5 & 0 \\ 2 & 2 & 4 & 5 & 1 & 5 & 5 & 5 & 1 & 5 & 0 \\ 4 & 3 & 3 & 5 & 1 & 5 & 5 & 5 & 1 & 5 & 0 \\ 5 & 4 & 7 & 2 & 2 & 5 & 5 & 5 & 1 & 5 & 0 \\ 4 & 3 & 4 & 2 & 2 & 5 & 6 & 6 & 5 & 6 & 0 \\ 4 & 4 & 8 & 6 & 5 & 6 & 4 & 4 & 2 & 4 & 0 \\ 3 & 3 & 9 & 6 & 5 & 6 & 6 & 6 & 5 & 6 & 0 \\ 3 & 3 & 5 & 6 & 5 & 6 & 6 & 6 & 5 & 6< fcel>0. \end{array} \right)
$$

whose  $k$ th row represents sequence  $\gamma_{k}$ , which reads as

$$
\begin{array}{l} \gamma_ {k} = \left[ R _ {u _ {k, 0}} \leftarrow R _ {u _ {k, 1}} \cdot R _ {u _ {k, 2}}; R _ {u _ {k, 3}} \leftarrow R _ {u _ {k, 4}} + R _ {u _ {k, 5}}; \right. \\ R _ {u _ {k, 6}} \leftarrow - R _ {u _ {k, 6}}; R _ {u _ {k, 7}} \leftarrow R _ {u _ {k, 8}} + R _ {u _ {k, 9}}; i \leftarrow i - u _ {k, 1 0} ]. \\ \end{array}
$$

So, a direct application yields the following implementation of the double-and-add algorithm (see Fig. 8).

Matrix  $(u_{k,l})$  is highly redundant: except for variable  $s$  (last column), the first 10 rows are exactly the same as the last 10 ones. This is not too surprising since these rows correspond to the same operation (namely an elliptic curve doubling). It is fairly easy to remove the redundancy. Since, except for  $s$ , the 10 rows representing a doubling in matrix  $(u_{k,l})$  are equivalent, they can be shared. It suffices then to express  $s$  as a function of  $d_{i}$  and  $k$  in the optimized matrix  $(u_{k,l}^{*})$  given by

$$
(u _ {k; l} ^ {*}) _ {0 \leq k \leq 2 5 \atop 0 \leq l \leq 9} = \left( \begin{array}{c c c c c c c c c c} 4 & 1 & 1 & 5 & 4 & 4 & 3 & 4 & 4 & 5 \\ 5 & 3 & 3 & 1 & 1 & 1 & 3 & 1 & 1 & 3 \\ 5 & 5 & 5 & 1 & 1 & 3 & 3 & 1 & 1 & 3 \\ 5 & 0 & 5 & 4 & 4 & 5 & 3 & 5 & 2 & 2 \\ 3 & 3 & 5 & 1 & 1 & 3 & 3 & 1 & 1 & 3 \\ 2 & 2 & 2 & 2 & 2 & 2 & 4 & 1 & 1 & 3 \\ 5 & 1 & 2 & 1 & 1 & 5 & 5 & 1 & 1 & 5 \\ 1 & 4 & 4 & 1 & 1 & 5 & 4 & 1 & 1 & 5 \\ 2 & 2 & 2 & 2 & 2 & 2 & 3 & 5 & 1 & 5 \\ 4 & 4 & 5 & 2 & 2 & 4 & 2 & 4 & 4 & 5 \\ 4 & 9 & 9 & 5 & 1 & 5 & 5 & 5 & 1 & 5 \\ 1 & 1 & 4 & 5 & 1 & 5 & 5 & 5 & 1 & 5 \\ 4 & 4 & 9 & 5 & 1 & 5 & 5 & 5 & 1 & 5 \\ 2 & 2 & 4 & 5 & 1 & 5 & 5 & 5 & 1 & 5 \\ 4 & 3 & 3 & 5 & 1 & 5 & 5 & 5 & 1 & 5 \\ 5 & 4 & 7 & 2 & 2 & 5 & 5 & 5 & 1 & 5 \\ 4 & 3 & 4 & 2 & 2 & 5 & 6 & 6 & 5 & 6 \\ 4 & 4 & 8 & 6 & 5 & 6 & 4 & 4 & 2 & 4 \\ 3 & 3 & 9 & 6 & 5 & 6 & 6 & 6 & 5 & 6 \\ 3 & 3 & 5 & 6 & 5 & 6 & 6 & 6 & 5 & 6 \\ 6 & 5 & 5 & 6 & 3 & 6 & 3 & 6 & 3 & 6 \\ 1 & 1 & 6 & 1 & 1 & 4 & 4 & 1 & 1 & 4 \\ 5 & 5 & 6 & 6 & 1 & 2 & 2 & 6 & 2 & 6 \\ 1 & 4 & 4 & 1 & 1 & 5 & 6 & 1 & 1 & 6 \\ 2 & 2 & 5 & 1 & 1 & 6 & 3 & 6 & 1 & 6 \\ 4 & 4 & 6 & 2 & 2 & 4 & 6 & 6< fcel>\end{array} \right).
$$

Since, when  $d_{i} = 1$ , we have  $s = 0$  if  $0 \leq k \leq 24$  and  $s = 1$  if  $k = 25$ , and when  $d_{i} = 0$ , we have  $s = 0$  if  $0 \leq k \leq 8$  and  $s = 1$  if  $k = 9$ , we may, for example, define  $s$  as

$$
s = d _ {i} \cdot (k \operatorname {d i v} 2 5) + (\neg d _ {i}) \cdot (k \operatorname {d i v} 9).
$$

The expression for  $k$  must also be modified accordingly:  $k$  is always incremented unless when  $s = 1$ , in which case it must be set to 0. So,  $k \gets (\neg s) \cdot (k + 1)$  is a valid expression for updating  $k$ . Doing so, we obtain the algorithm of Fig. 5, which is very similar to the one above, but with a smaller matrix representation (i.e., matrix  $(u_{k,l}^{*})$ ).

# APPENDIX B

# SIDE-CHANNEL ATOMIC IMPLEMENTATION OF THE MIST EXPONENTIATION ALGORITHM

MIST is a randomized exponentiation algorithm for preventing DPA-like attacks. However, as presented in [17], the MIST algorithm is susceptible to SPA-like analysis. We give hereafter a (simple) side-channel atomic version of the MIST algorithm (see Fig. 9) as an additional illustration of the genericity of our methodoly for preventing SPA-like attacks with matrices:

$$
(F_{\delta ,r})_{\substack{2\leq \delta \leq 5\\ 0\leq r\leq 4}} = \left( \begin{array}{ccccc}0 & 1 & \star & \star & \star \\ 3 & 5 & 8 & \star & \star \\ \star & \star & \star & \star & \star \\ 11 & 14 & 18 & 22 & 26 \end{array} \right).
$$

Input:  $P_{1} = (X_{1},Y_{1},Z_{1}),d = (1,d_{m - 2},\dots ,d_{0})_{2}$  and matrix  $(u_{k,l})$  as above Output:  $P_{d} = dP_{1}$ $R_0\gets a;R_1\gets X_1;R_2\gets Y_1;R_3\gets Z_1;R_7\gets X_1;R_8\gets Y_1;R_9\gets Z_1$ $i\leftarrow m - 2;s\leftarrow 1$    
while  $(i\geq 0)$  do   
 $k\leftarrow (\neg s)\cdot (k + 1) + s\cdot 26(\neg d_i)$ $(u_{0},u_{1},\ldots ,u_{9},s)\gets (u_{k,0},u_{k,1},\ldots ,u_{k,9},u_{k,10})$ $Ru_0\gets Ru_1\cdot Ru_2;Ru_3\gets Ru_4 + Ru_5;Ru_6\gets -Ru_6;Ru_7\gets Ru_8 + Ru_9$ $i\gets i - s$    
return  $(R_{1},R_{2},R_{3})$

Fig. 8. A (simple) side-channel atomic double-and-add algorithm for elliptic curves over  $\mathbb{F}_p$ .

Input:  $x,d = (d_{m - 1},\dots ,d_0)_2$  , and matrices  $(F_{\delta ,r})$  and  $(G_{k,l})$  (see below) Output:  $y = x^{d}$ $R_{1}\gets m;R_{3}\gets 1;i\gets 0;s\gets 1$    
while  $(d > 0)$  do   
 $\rho \leftarrow R\{2,3,5\} ;\delta \leftarrow \neg s\cdot \delta +s\cdot \rho ;r\leftarrow d\bmod \delta$ $k\gets \neg s\cdot (k + 1) + s\cdot F_{\delta ,r}$ $(u_{1},u_{2},u_{3},s)\gets (G_{k,0},G_{k,1},G_{k,2},G_{k,3})$ $R_{u_3}\gets R_{u_1}\cdot R_{u_2}$ $d\gets \neg s\cdot d + s\cdot (d\mathrm{div}\delta)$    
endwhile   
return  $R_{3}$

Fig. 9. Side-channel atomic MIST exponentiation algorithm (again, we assume that all involved operations are side-channel equivalent (and if not, are made so by an appropriate software emulation)).

$(G_{k,l})_{\substack{0\leq k\leq 29\\ 0\leq l\leq 4}} = \left( \begin{array}{cccc}1 & 1 & 1 & 1\\ \hline 1 & 3 & 3 & 0\\ 1 & 1 & 1 & 1\\ \hline 1 & 1 & 2 & 0\\ 1 & 2 & 1 & 1\\ \hline 1 & 1 & 2 & 0\\ 1 & 3 & 3 & 0\\ 1 & 2 & 1 & 1\\ \hline 1 & 1 & 2 & 0\\ 2 & 3 & 3 & 0\\ 1 & 2 & 1 & 1\\ \hline 1 & 1 & 2 & 0\\ 1 & 2 & 1 & 0\\ 1 & 2 & 1 & 1\\ \hline 1 & 1 & 2 & 0\\ 1 & 3 & 3 & 0\\ 1 & 2 & 1 & 0\\ 1 & 2 & 1 & 1\\ \hline 1 & 1 & 2 & 0\\ 1 & 2 & 1 & 0\\ 1 & 3 & 3 & 0\\ 1 & 2 & 1 & 1\\ \hline 1 & 1 & 2 & 0\\ 2 & 2 & 2 & 0\\ 2 & 3 & 3 & 0\\ 1 & 2 & 1 & 1 \end{array} \right)$

# ACKNOWLEDGMENTS

The authors would like to thank the anonymous referees for their useful comments. Part of this work was performed while the second author was visiting Gemplus. The authors would also like the thank David Naccache, Philippe Proust, and Jean-Jacques Quisquater for making this arrangement possible.

# REFERENCES

[1] O. Goldreich, Foundations of Cryptography—Basic Tools. Cambridge Univ. Press, 2001.  
[2] D. Boneh, R.A. DeMillo, and R.J. Lipton, "On the Importance of Checking Cryptographic Protocols for Faults," Proc. Conf. Advances in Cryptology—EUROCRYPT '97, vol. 1233, pp. 37-51, 1997.  
[3] P.C. Kocher, "Timing Attacks on Implementations of Diffie-Hellman, RSA, DSS, and Other Systems," Proc. Conf. Advances in Cryptology—CRYPTO '96, vol. 1109, pp. 104-113, 1996.  
[4] P.C. Kocher, J. Jaffe, and B. Jun, "Differential Power Analysis," Proc. Conf. Advances in Cryptology—CRYPTO '99, vol. 1666, pp. 388-397, 1999.  
[5] B. Chevallier-Mames and M. Joye, Procedé Cryptographique Protégé Contre les Attaques de Type à Canal Cache, Demande de Brevet Français, FR 28 38 210, Apr. 2002.  
[6] J.-S. Coron, "Resistance against Differential Power Analysis for Elliptic Curve Cryptosystems," Proc. Conf. Cryptographic Hardware and Embedded Systems (CHES '99), vol. 1717, pp. 292-302, 1999.  
[7] R.L. Rivest, A. Shamir, and L.M. Adleman, "A Method for Obtaining Digital Signatures and Public-Key Cryptosystems," Comm. ACM, vol. 21, no. 2, pp. 120-126, 1976.  
[8] M. Joye, "Recovering Lost Efficiency of Exponentiation Algorithms on Smart Cards," Electronics Letters, vol. 38, no. 19, pp. 1095-1097, 2002.  
[9] A.J. Menezes, P.C. van Oorschot, and S.A. Vanstone, Handbook of Applied Cryptography. CRC Press, 1997.  
[10] L.-C.-K. Hui and K.-Y. Lam, "Fast Square-and-Multiply Exponentiation for RSA," Electronics Letters, vol. 30, no. 17, pp. 1396-1397, 1994.  
[11] K.-Y. Lam and L.-C.-K. Hui, "Efficiency of  $SS(l)$  Square-and-Multiply Exponentiation Algorithms," Electronics Letters, vol. 30, no. 25, pp. 2115-2116, 1994.  
[12] I. Blake, G. Seroussi, and N.P. Smart, Elliptic Curves in Cryptography. Cambridge Univ. Press, 1999.  
[13] IEEE Std 1363-2000, IEEE Standard Specifications for Public-Key Cryptography, IEEE Computer Soc., Aug. 2000.  
[14] D.M. Gordon, “A Survey of Fast Exponentiation Methods,” J. Algorithms, vol. 27, pp. 129-146, 1998.  
[15] E. De Win, S. Mister, B. Preneel, and M. Wiener, "On the Performance of Signature Schemes Based on Elliptic Curves," Proc. Algorithmic Number Theory Symp., vol. 1423, pp. 252-266, 1998.  
ed on October 19,2025 at 10:36:10 UTC from IEEE Xplore. Restrictions apply.

[16] M. Joye and C. Tymen, "Protections against Differential Analysis for Elliptic Curve Cryptography: An Algebraic Approach," Proc. Conf. Cryptographic Hardware and Embedded Systems (CHES 2001), vol. 2162, pp. 377-390, 2001.  
[17] C.D. Walter, "MIST: An Efficient Randomized Exponentiation Algorithm for Resisting Power Analysis," Proc. Conf. Topics in Cryptology—CT-RSA 2002, vol. 2271, pp. 53-66, 2002.

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/05524a00-be2b-4e14-9c66-8d9e331b7636/62ec8d618b7d8dc03abe47deaccac8a1a495f5061c039cec1ee07360f55ae3a3.jpg)

Benoit Chevallier-Mames graduated as an engineer from Supélec (Ecole Supérieure d'Electricité, Paris) in 2000. He then joined the Gemplus' Card Security Group. Since 2003, he has been a PhD student at ENS (Ecole Normale Supérieure, Paris), under the direction of Dr. David Pointcheval. He is coauthor of one paper published in CHES 2003 and author of one paper to appear in CT-RSA 2004. His research interests include public key cryptography and

implementation issues, including speed/memory efficiency and countermeasures; in these domains, he holds six patents.

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/05524a00-be2b-4e14-9c66-8d9e331b7636/5a7b78078615f9f7b7cdeedcfdf68c449526a8a1c956c077fd60742e92c76382.jpg)

Mathieu Ciet graduated as a PhD in applied sciences from the Université catholique de Louvain, Belgium, in June 2003. He is currently a researcher in the Electrical Engineering Department at the Université catholique de Louvain. His supervisor was Professor Jean-Jacques Quisquater. He is a member of the UCL Crypto Group and worked in the European projects NESSIE (New European Schemes for Signatures, Integrity, and Encryption) and

VEINCHECK. He is currently involved in the MILOS Walloon region project. In this framework, he was coauthor and author on several papers on elliptic curve cryptography, fast implementation techniques, and side-channel analysis. He is also a member of the International Association for Cryptologic Research (IACR) and of the Société Mathématique de France (SMF).

![](https://cdn-mineru.openxlab.org.cn/result/2025-10-19/05524a00-be2b-4e14-9c66-8d9e331b7636/0cce9e3dbef55db04348e78d65cc4fa6643f7d3f696bb19fa2a5aa0cc6f28635.jpg)

Marc Joye received the PhD degree in applied sciences (cryptography) from the Université catholique de Louvain, Belgium, in 1997. In 1998 and 1999, he was a postdoctoral fellow of the National Science Council, Republic of China. Since September 1999, he has been with the Card Security Group, Gemplus, France. Dr. Joye is author and coauthor of more than 60 scientific papers and holds several patents. He received a best paper award at the 1998

International Computer Symposium and was awarded Gemplus' most prolific inventor in 2002 and 2003. He served in numerous program committees and has been on the steering committee of the RSA conference since 2003. He was program chair of CT-RSA 2003 and will be program chair of CHES 2004. His research interests include cryptography, computer security, elliptic curves, computational number theory, and smart-card implementations. He is a member of the IACR and cofounder of the UCL Crypto Group.

For more information on this or any computing topic, please visit our Digital Library at www.computer.org/publications/dlib.