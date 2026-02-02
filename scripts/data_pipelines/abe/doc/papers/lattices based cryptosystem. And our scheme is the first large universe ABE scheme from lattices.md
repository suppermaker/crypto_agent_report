# lattices based cryptosystem. And our scheme is the first large universe ABE scheme from lattices

Large Universe Attribute-Based Encryption Scheme from 

Lattices 

Shang-ping Wang* 
  School of science, Xi’an University of Technology   
Xi'an, 710054, Shaanxi, CHINA 
spwang99@hotmail.com 

  Fang Feng     

    School of science, Xi’an University of Technology 
  Xi'an, 710054, Shaanxi , CHINA 
751770118@qq.com 
(Lab of Cryptography and Network Security, Xi’an University of Technology, Xi’an, 710054, 
China) 
Abstract. We propose a large universe attribute-based encryption (ABE ) scheme from lattices. It 
is  inspired  by  Brent  Waters’s  scheme  which  is  a  large  universe  attribute-based  encryption  using 
bilinear map. It is a very practical scheme but this scheme may not be security with the developing 
quantum computer. So we extend their good idea of large universe attribute-based  encryption to 
lattices based cryptosystem. And our scheme is the first large universe ABE scheme from lattices. 
In  a  large  universe  ABE  system  any  string  can  be  used  as  attribute  and  attributes  need  not  be 
determined at system setup. This is a desirable feature. And the master private key of our scheme 
is  too  short  too  a  matrix.  Moreover,  our  scheme  is  high  efficient  due  to  the  ciphertext  of  our 
scheme  is  divided  into  three  parts.  Finally,  under  Learning  with  Errors  (LWE)  assumption,  we 
prove our scheme is secure under the select attribute attack. 

Key  words ： Large  Universe;  Lattices;  Attribute-Based  Encryption;  Short  key;  Efficiency; 
Learning with Errors. 

1.  Introduction 

The  notion  of  Fuzzy  Identity  Based  Encryption  was  first  introduced  by  Sahai  and  Waters  [1]  at 
EUROCRYPT'05, which is the foundation of the emergence of attribute-based encryption (ABE) 
system. Attribute-Based Encryption has occupied a huge area of research in cryptography over the 
last few years. The emergence of Attribute-based encryption system makes the decryptor a group 
with the same properties instead of a single individual. Attribute-based encryption system makes 
the  ciphertext  can  be  shared  by  multi-user,  so  it  improves  access  efficiency  of  the  system.  The 
most  prominent  advantage  of  the  system  is  very  applicable  to  the  situations  which  not  need  to 
know the specific receiver,  and the receiver who only satisfies the corresponding conditions can 
decrypt  the  message  from  sender.  This  makes  the  attribute-based  encryption  system  be  widely 
used. 

 
The study of attribute based encryption schemes has already obtained many research results. 
Especially  in  recent  years  Waters  et  al.  [2]  made  a  great  improvement  of  attribute-based 
encryption schemes in the aspect of practical, the most representative is proposed a scheme which 
supports  large  universe  attribute  encryption.  In  large  universe  attribute  encryption  the  size  of 
attribute  universe  can  be  exponentially  large.  This  is  a  desirable  feature  compared  the  small 
universe  attribute  encryption  which  fixed  attributes  at  system  setup.  But  it  is  a  pity  all  this 
practical  scheme  is  based  on  bilinear  pairing  technology  with  the  decisional  bilinear 
Diffie-Hellman assumption or the variant decisional bilinear Diffie-Hellman assumption, such as 
literature  [2],  [3],  [4].  But  the  main  drawback  of  this  type  of  scheme  is  generally  inefficient, 
because  the  program  is  generally  necessary  to  calculate  multiple  bilinear  pairs.  So  people  try  to 
construct the attribute based cryptosystem using other techniques. 

In recent years, many breakthroughs have been made in lattice to design cryptosystem, which 
mainly  reflected  in  the  construction  of  public  key  cryptosystems  relies  on  lattice  hardness 
problems.  Cryptography  scheme  based  on  lattice  theory  has  many  advantages,  such  as  high 
efficiency, simple structure which easy to understand. Moreover, the most important advantage is 
lattice-based schemes enjoying strong security guarantees. There is an intrinsic  relation between 
the  attribute  based  cryptosystem  and  fuzzy  identity  based  cryptosystem,  and  there  already  have 
some  literatures  [5],[6],[7]designed  several  encryption  schemes  based  on  attribute  from  lattice. 
Although attribute based scheme on lattice has a little productive. 
Our  motivation:  Combined  with  advantages  and  disadvantages  of  ABE  from  bilinear  and  the 
advantages and disadvantages of ABE from lattices, we hope to build a large universe ABE from 
lattices. 

First of all, since Waters et al [2] propose a practical large universe ABE scheme recently which 
is a very practical scheme but the security of this scheme is threatened since the emergence of a 
quantum  computer.  So  we  hope  to  extend  his  good  idea  of  large  universe  attribute-based 
encryption to lattices based cryptosystem.   

Second, due to large universe ABE dose not determine the number of attributes in system setup, 
but we hope determine the master private key at once. This may avoid the flaws of modified the 
master private key after addition extra attributes later.   

Finally,  since  in  large  universe  ABE  scheme,  the  number  of  attributes  participates  in  the 
encryption  may  too  large,  so  we  hope  message  encryption  can  divide  into  different  parts.  Some 
parts have nothing to do with the number of attributes participate in the encryption, only one part 
related. Therefore, we can achieve efficient encryption 
Our Contributions: 

  Our main result is the scheme of a large universe attribute-based encryption from lattices, and 

reduces its security from LWE. 

  First,  our  scheme  is  the  first  large  universe  ABE  from  lattices.  We  apply  new  idea  access 

policy  

,M  on LSSS which propose in Brent Waters’s [2] scheme “Practical Constructions and 



New  Proof  Methods  for  Large  Universe  Attribute-Based  Encryption”  in  2013  to  attribute-based 
encryption  from  lattices.  And  the  main  idea  of  this  scheme  is  change  the LSSS   access  policy 
from  one  matrix  form  to  a  matrix  and  a   
l

Z map  form.  In  previous  LSSS   access 

q

policy,  every  row  of  the  share-generating  matrix  M is  just  map  to  an  attribute.   While  in  large 

universe ABE, map  in access policy can map every row of the share-generating matrix  M to 

any attributes on universe. Through use the new access policy  

,M  on lattices we get a large 



universe attribute-based encryption form lattices.   

Second, our scheme has a short master key. The master private key of our scheme has only one 

matrix

0AT ,  which 

is  a  short  base  of  public  parameter

0A .  And 

the  public  key 

E A A B of every attribute is combined with two parts, the first part is the same public 





i

0 ||

i

parameter

0A , and the second part is 

i A B which is determinant by every different attributes. 

So we hide our trapdoor 

0AT   information just under the first part. Then the master private key is 

fixed no matter how many attributes have in our system. But the fault is that the size of ciphertext 
and  the  time  of  encryption  will  increase  two  times,  since  it  is  linear  to  the  number  of  columns 

in iE . 

      Third,  our  scheme  is  efficient.  In  order  to  overcome  the  shortcoming  above,  we  divide  the 

ciphertext  into  three  parts.  And  we  not  use  public  key 

iE   in  encryption  algorithm  directly  but 

divided 

iE into  two  parts.  So  our  ciphertext  combine  with  three  parts:  the  first  part  is  message 

encryption, the second part is general encryption and the third part is attributes encryption, where 
the size of first and second is fixed that is irrelevant to the attributes participant encryption. The 
first part is only related to the message msg , the second general encryption part just related to the 

first part of public key 

0A , and the third part is encrypt by the second part 

iA   of public key. So 

will not repeat save and calculation the common part of first part 

0A of public key. This allows 

the master private key into a matrix, but the size of the ciphertext and the encrypted time add not 
too much. 

Finally, under LWE assumption, our scheme is security under the select attribute attack. 

Organization：The rest of this paper is organized as follows. In section 2 we define our notion and 
recall some preliminaries. In section 3 we describe our construction. The Correctness and Security 
of our construction are given in section 4. Finally, we conclude in section 5. 

2.  Preliminaries 

We first introduce the notion used throughout the paper, and then introduce the basic  knowledge 
of lattice, some theorems on lattice. Finally we give the security assumptions used in our scheme. 

2.1 Notation 

Throughout  this  paper,  we  use  uppercase  boldface  alphabet  for  matrices,  as  in A ;  lowercase 
boldface  characters  for  vectors,  as  in e ,  and  lowercase  regular  characters  for  scalars,  as  in v , l  

be 

the  set 

,2,1  .  Denoted 2l

l,

norm  by 

.  For 

n mR X

and

n mR Y

, 



X Y
||





R



n m m







denotes  the  concatenation  of  the  column  of  X   followed  by  the  columns 

of Y .  Similarly,  for 

n mR X

  and

n mR Y

,  

X Y
;





R





n n m



is  the  concatenation  of  the 

rows of  X   followed by the rows of Y . 

2.2 Random Integer Lattices 

Definition1.  Let 


bB


1

b

m


R 
mn

be  a 

mn 

  matrix  whose  columns  are  linearly 

independent  vectors 

,1 
b

,

m Rb

n

.The 

-m

dimensiona
l

 generated  by B is  infinite 

periodic set, 



L


B









m
..
tsRy



s




s
1

,



,

s

m





Z

m

,

y



Bs



m



i

1


s
i

b

i





Here, we are interested in integer lattices, i.e. infinite periodic subsets of

mZ . 

Definition2. For  q   and 

qZ A

mn

and

n
qZu

, define: 


q



A




e


tsZ m
..

Ae



0


mod

q





Au
q





e

tsZ m
..


uAe


mod

q


2.3 Trapdoors for Lattices: The algorithm TrapGen 

Ajtai  [8]  showed  how  to  sample  an  essentially  uniform  matrix

qZ A

mn

with  an  associated 

full

-

rank

  set 

TA





A

  of low-norm vectors. We will use an improved version of Ajtai’s 

basis sampling algorithm due to Alwen and Peikert [9]: 

Definition3  ([9]).  Let 

n



 
,


n

q



 
,


q


mm

 

  be  positive 

integers  with 

2q

and

m

5

n

log

q

. There exists a probabilistic polynomial-time algorithm  TrapGen that outputs 

a pair

qZ A

mn

,

qZ AT

mn

such that  A   is statistically close to uniform and 

AT   is a basis for 

A


  with length 

~
 AT

L



m

log

m

  with all but 

 1n

  probability. 

2.4 Discrete Gaussians 

Definition4.  Let 

0 Zm

be  a  positive  integer  and 

mR

an  m-dimensional  lattice.  For  any 

vector 

mRc

  and any positive parameter

oR 

, we define: 

 
 
 
 

,

 
xc





exp







cx

2


2






:  A  Gaussian-shaped  function  on 

mR   with  center  c   and 

parameter, 






,

c

 

Λx



,

c

 x

: The (always converging) discrete integral of 

c,   over the lattice  , 

,D
cΛ ,

: The discrete Gaussian distribution over     with center  c   and parameter, 



y

,

cD

,
,


 
y



 
 y

,
c




,

c

For notional convenience, 

0,   and 

,D
0,

  are abbreviated as     and

,D . 

2.5 Gaussians Sampling algorithms over Lattices   

The  following  Gaussians  Sampling  algorithms  over  lattices  are  used  in  basic  construction  and 
security proof. 

2.5.1 SampleLeft algorithms 

SampleLeft  algorithms 

[10]: 

let

q 

2

, m n

.  There 

is  an  algorithm 

SampleLeft



A B
,

,

T sA
,

,


u   takes  a  full  rank  matrix

,  a  matrix

qZ B

n m
1

,  a 

basisTA of

q A   ,  a  Gaussian  parameter 

u





s




T
A




m m

1


  and  a  vector 

n m

qZ A




log

u as  input,  output  a  vector 

qZ e
1m m

distributed  statistically  close  to 

D

u F

q

,

s

,where 

F
:




A B .   

||

2.5.2 Preimage Sampling 

We will use following algorithm from [11]. Let

2q

,

m

2

n

log

q

. 

Algorithm

SamplePre


uTA A

,

,

,

[11]:  On  input  a  matrix 

qZ A

mn

with  ‘short’  trapdoor  basis 

AT for

A q


, a target image 

n
qZu

  and a Gaussian parameter



~
 AT





mlog

, outputs 

a sample 

mZe

  from a distribution that is within negligible statistical distance

D
 ,Au

q



. 

2.5.3 Lattice basis extension algorithm     

ExtBasis [12]:  There  is  a  deterministic  polynomial-time  algorithm

ExtBasis

AAAS


,

||

with following properties: given an arbitrary matrix 

qZ A

mn

whose columns generate group n

qZ , 

 
 
an 

arbitrary 

basis 

mmZ S

of 

A


  and 

let 

qZ A

mn

be 

arbitrary. 

ExtBasis

AAAS


,

||

  Outputs  a  basis  S of 



 A




mmZ 

such 

that

~
S



~
S

. 

Moreover, the statement holds even if the columns of  A   are permuted arbitrarily (

AA ||

denote 

the concatenation of matrix A and A )                     

2.6 Access Structures and Linear Secret-Sharing Schemes 

In  this  section,  we  present  the  formal  definition  of  access  structures  and  linear  secret-sharing 
scheme, adapted to match our setting. 
Definition  5  (Access  Structures)  [13].  Let  U be  the  attributes  universe.  An  access  structure  on 

U is a collection A   of non-empty sets of attributes, i.e. 

A 

2 \U

 

. The sets in  A are called 

the authorized sets and the sets not in  A   are called the unauthorized sets. 

    Additionally,  an  access  structure  is  called  monotone  if



,B C U

 :  if  B A and B C , 

then C A . 
    In  our  constructions,  we  only  consider  monotone  access  structures,  which  mean  that  a  user 
acquires more attributes; he will not lose his possible decryption privileges. 

Definition 6 (Linear Secret-Sharing Schemes (LSSS)) [13]. Let  q be a prime and  U the attributes 

universe.  A  secret-sharing  scheme   with  domain  of  secrets 

qZ realizing  access  structures  on 

U is linear over 

qZ if 

1.  The shares of a secret 

s Z for each attribute form a vector over

q

qZ . 

2.  For  each  access  structure  A   on  U ,  there  exists  a  matrix 

M Z 
l n
q

,called  the 

share-generating matrix, and a function  , that labels the rows of  M   with attributes from 

U ,  i.e. 

  ,  which  satisfy  the  following:  During  the  generation  of  shares,  we 

U

 
: l

consider the column vector 

v



s r
2,

,

T
 , where 

r
n



r
2,



r
n

$
Z

q

. Then the vector of 

l   shares of the secret  s   according to     is equal to

M Zv

l
q

. The share  

Mv   where 

 j

j

l   “belong” to attribute

 

 j . 

        We will be referring to the pair  

,M    as the policy of the access structure A . 



        According to [13], each secret-sharing scheme should satisfy the reconstruction requirement 
for  the  authorized  sets  and any  unauthorized  set  cannot  reveal  any  partial  information  about  the 

secret.  In  our  setting,  let S denote  an  authorized  set  for  the  access  structure A   encoded  by  the 

policy 

,M  .  Then 



let 

I

  be 

the  set  of 

rows  whose 

labels  are 

in S , 

i.e. 

I




i i
|

 
 
l



 
i

 . The reconstruction requirement asserts that the vector

S

1, 0,




, 0 is 

in the span of rows of  M   indexed by I . This means that there exist constants   i
w


i
I

such that 

for any valid shares 



v
M


i



i




i I

of a secret  s   according to  , it is true that




i
I


s
w
i
i

. 

Additionally,  it  has  been  proved  in  [13]  that  the  constants   i
w


i
I

  can  be  found  in  time 

polynomial in the size of the share-generating matrix  M  

2.7 Hardness Assumption 

The  LWE (learning with errors) problem was first defined by Oded Regev [14] in 2005, and has 
since been extensively studied and used. We use the decisional version of the  LWE   problem. 

Definition7.  Consider  a  prime q ,  a  positive  integer n ,  and a  distribution

qZ

,  all  public.  An 


,
nZ q

 LWE

,

problem  instance  consists  of  access  to  an  unspecified  challenge  oracle O , 

being,  either,  a  noisy  pseudo-random  sampler 

xO   carrying  some  constant  random  secret  key 

n
qZx

, or, a truly sampler 

$O ,whose behaviors are respectively as follows: 

xO :  Output  noisy  pseudo-random  samples  of  the  form

,
vw
i

i






T
,
ww
i
i

x

i





Z

n
q



Z

, 

q

where，

n
qZx

  is a uniformly distributed persistent secret key that is invariant across invocations. 

i is a freshly generated ephemeral additive noise component with distribute , and

n
w  is a 
Z
q

i

fresh uniformly distributed vector revealed as part of the output. 
$O :  Output  truly  random  samples 


,
i

vw
i

Z

Z



n
q

q

,  drawn  in  independently  uniformly  at 

random in the entire domain

n
Z 
q Z

q

. 

The

,
nZ q

,

 LWE

problem statement, or  LWE for short, allows an unspecified number of 

queries  to  be  make  to  the  challenge  oracle O ,  with  no  stated  or  prior  bound.  We  say  that  an 

algorithm  A   decides 

the 

,
nZ q

 LWE

,

problem 

if


O
A x

Pr



1


A

Pr

O
$ 

1

is 

non-negligible for a random

n
qZx

. 

It  has  been  shown 

in 

[14] 

that 

there 

is  a 

poly


,
qn





time

  reduction 

from 

Search

,
nZ q

 LWE

,

to decision

,
nZ q

,

 LWE

. 

The  confidence  in  the  hardness  of  the LWE problem  stems  in  part  of  a  result  of  Regev[14] 

which  shows  that  the  for  certain  noise  distributions ,  the LWE problem  is  as  hard  as  the 

worst-case SIVP and  GapSVP under  a  quantum  reduction  .A  classical  reduction  with  related 

parameters was later obtained by Peikert[5]. 

Proposition  ([14],  Theorem1).Consider  a  real  parameter 

 
n


1,0


and  a  prime 

q



 
nq

2

n

.Denote  by

ZRT 

  the  group  of  reals 

1,0 with  addition  modulo  1. 

Denote  by

a the  distribution  over  T  of  a  normal  variable  with  mean  0  and  standard  deviation 

n2

x
then reduced modulo 1. Denote by   



x






1
2




the nearest integer to the real

Rx  . 

Denote  by   the  discrete  distribution  over

random variable

TX  has distribution

a . 

qZ of  the  random  variable  



qX mod   where  the 
q

Then 

,
nZ q

if 

there  exists  an  efficient,  possibly  quantum,  algorithm 
 LWE

there  exists  a  quantum 

problem, 

poly

 n

q 

,

for  deciding 

the 

-time  algorithm  for 

approximating  the SIVP and GapSVP problem,  to  within

worst case. 


~
nO



factors  in  the 

2l   norm,  in  the 

Since  the  best  known  algorithms  for 

k2 -approximations  of  gapSVP and  SIVP run  in  time 


~
nO

k

2

[7], it follows from the above that the LWE problem with the noise ratio

 n 2



is likely 

hard for some constant
Next two lemmas will need to show that decryption works correctly. 

1 .   

Lemma 9 [15]. For any n-dimension lattice  , vector

nRc

, and real







s,1,0








, we have   



cx



ns





1
1









n



2

Pr

x

~

D


,

s

c
,

The lemma sates that for large enough s , almost the elements chosen from

,sD

c,

are close to c . 

Lemma 10[16]. Let  e   be some vector in 

mZ   and let

m
y

. Then the quantity 

ye

treated as 

an integer in  

,0 q

1

satisfies 

 

y

e

e



q

log

m





e

m

2

With  all  but  negligible  probability  in  m.  In  particularly,  if 

x

is  treated  as  an  integer  in 


,0 q

1

  then 


x 
q



log

m





1

2

  with all but negligible probability in m. 

3.  A  Large  Universe  Attribute-Based  Encryption  Scheme  from 

Lattices 

Our  scheme  is  inspired  by  large  universe  ABE  on  bilinear  and  ciphertext  policy  ABE  from 
lattices  proposed  in  [2]  and  [7]  respectively.  And  combine  them  we  achieve  our  scheme  large 
universe  ABE  from  lattices.  The  concrete  construction  consists  of  the  following  four  PPT 
algorithms: 


. 1

Setup  .  Takes  the  security  parameterand  a  description  of  attributes  universe

U Z

  as 

q

input,  and  outputs  the  public  parameters pp and  the  master  private  key msk .  Where  prime 

q

 





2

. 

1.  Use algorithm 

TrapGen

1


  to select a uniformly random 

mn    matrix 

A
0


n m

qZ

with 

full-rank  m -vector base 

Z A
T

m m
q

0

  such that 

T

0A

 
q



0
A   and 


AT

0


 
m

log

m



; 

2.  Select a matrix 


mn
qZB

  randomly;   

3.  For each attributes  i U , select matrix 

qZ A

i

n m

  randomly; 

4.  Select a uniform random  l -vector

s

T





, 2
ss
1

,

s

l





Z

l
q

; 

5.  Return 

the  public  parameter 

pp

msk  T . 

0A


 A B A
0 ,



,




i U

i

,

s



and 

the  master  private  key 

KeyGen pp msk M    On  input  the  public  parameter pp ,  the  master  private  key 

,

,

.

,









msk  T and  an  access  policy  

0A


,M  ,  where 

M Z 
l n
q

,

key  sk . 

  ,  output  the  private 

Z

:

q

 
l

1. 

that

Select 

vector 

y y
,
1

2

,

y

l

n

qZ

such 

y

1





s y
,
1

12

,

y
13

,



y
1

n

T



;

y

2





s y
,
2

22

,



,

y

2

n

T





;

y

l





s y
,
l
l

2

,



,

y
ln

T



,where 

, 2
ss
1

,
s
l

Z

q

is  the  corresponding  components  of 

T

s





, 2
ss
1

,

s

l





Z

l
q

,  and

y
,i j

Z is 
q

 
choose randomly for 

i



1,


;
l

j

1, 2,

 ; 
,
n

2. Let

M

y
i


 
 
i
i
  
2
l

 
i
1



,

,

T



,

i 
,1

l

.

3.  Use  SampleLeft  algorithm  get  the  private  key  of  attributes

 i ,  for 

i 
,1

l

.

  let 

λ

 
j
i








 
j
，，，


0
,0
i


0,
0,

j

个
1


0

n



个
j

0








and

E



 
i



A A
0 ||



 
i



B

, 

then 

call 

the 

algorithm

SamplLefte



A A
,
0

 
i

B

,
,

λ

 
j
i



get 

 
j
e
 

i

Z

2
q

m


1

, 

i.e. 

(j)
E e
 
 
i

 
i








 
j
，， ，


, 0
0,
, 0

0


i
个
个
j
1
0
n


0

j










Z

n
q

;

where  

λ

j

i








 
j
，，，


,0
0
i


0,
0,

j

个
01


n



个

j

0






, namely   

 
1
E e
 
 
 
1
1



E e
 

2

 
1
 

2




 
1

1

 
1

2

, 0,



, 0,





0 ;


0 ;

 
2
E e
 
 
 
1
1





0,

 
2

1

,



 
0

;

 
l
E e
 
 
 
1
1





0, 0,

 
l
 

1

,

, 0





E e
 
2


 
2
 

2





0,

 
2

2



 
0 ;

,

;

E e
 
2


 
l


 
2





0, 0,

 
l
 

2

,

,0







 
1
E e
 
 
 
l
l




 
1

l

, 0,





, 0 ;

 
2
E e
 
 
 
l
l





0,

 
2

l

,





, 0 ;



;

 
l
E e
 
 
l

 
l





0, 0



 
l

l

, 0



, 0





Where

 
 
m

m
(log )




T
0A





log

m

Algorithm SamplLefte



A A
,
0

 
i

B

,
,

λ

 
j
i




, 

then 

according 

to 

the 

we know 

(j)

ie
 

from a distribution which close 

to the distribution

D


 
j

i
q



A

i

,


. So we know

e

(j)
i 

m

with overwhelming probability.   

4.  Obtain the private key 

sk
 
i


 e

 
i
 

1

,

e

 
i


 
2

,

e
,

 
i


 
l



  of attributes

 i , and set the private 

key 

sk
 
i


 e

 
i
 

1

,

e

 
i


 
2

,

e
,

 
i


 
l



to  the  entity  who  has  the  attributes 

 i   under  access 

policy  

,M    through secure channel. 



Note ： Under  a  access  policy 


,M  , 

the  decrypt  key  of  an  attributes 

list  S is 

sk


 




M

,




,



sk
 
i

  S


i





. 

Encrypt pp S msg : On input the public parameter pp , an attributes set 

,

,

 
S U Z

and a 

p





plaintext

msg 

0,1


, output ciphertext ct . 

1. Choose a uniformly random n-vector

n
qZx

. 

 
 
2.  Constructs 

T

s





, 2
ss
1

,

s

l

a 




n   dimension  vector

f

, 

just 

expands 

l dimension  vector 

Z

l
q

in 

the 

public 

parameter 

pp

to 

n

  dimension. 

Set

f

i



s i
,
i



l

;

f

i



0,

l

  ; 

n

i

3.  Select  a  low-norm  Gaussian  noise  scalar

qZ0

  according  to  some  parametric  distribution 

 , and select a low-norm Gaussian noise vector

χ ，

And compute: 

qZχ

i

2m

  from  

m

   for every  i

S ; 

C
0



T
x f




0



q
 
  
2

msg Z



q

C





T

x A χ
0


 

m

Z

2
q

C
i




T
x A

i



B





χ

i

Z


m

2
q

Then output the ciphertext

ct





S C C C
,
i

 


,

,

0


i S



. 


Decrypt pp sk ct

,

,



: On input the public parameter pp , the private key sk about an attributes 

set and a ciphertext ct . Output the message msg . 
First  the  decryption  algorithm  calculates  the  set  of  rows  in  M that  provide  a  share  to attributes 

in S , 

i.e. 

I



i
:

 
i



S



.  Then 

it  computes 

the  constants  


Z
i


q i

I

such 

that




i
I

M
i

i




1, 0,

 , where 

0



iM is i-th row of the matrix M . These constants exist if the 

set  S is an authorized set of the policy (see [13]). 

Then it calculates


r C

0

l

 

j


1


i




i
I

 

j
e
C C 
 
i


;

i

, If

r  , output 0, else output 1.   

q
4

4. Correctness and Security   

4.1 Correctness 

In this subsection, we show that our construction is correct with some appropriate parameters 

setting. 
Theorem 11 if we select the appropriate parameter, the Attribute-Based Encryption Scheme from 
Lattices in the previous section will be decryption successfully with overwhelming probability. 

Proof  If 

the  decryptor  can  calculate




i
I

M
i

i




1, 0,

 ,  and  know 

0



the  private 

key

sk


 




M

,




,



sk
 
i

  S


i





, then decrypted by the calculation: 

 
 
 



;
C C
i









C



C
i






 



T
x A

T
x A

i

0




B

T













χ

i








T
x A

T
x A

i

0









B



T

χ



χ

i










T
x A

0

||



A

i



B





And set 

χ





χ



;

χ



i



T

χ

 




χ

i






r C

0






i




;
C C
i



e

 
j
 

i


i
I

l

j


1



C

0





C

0





C
0

T



x



C
0

T



x



C
0

T



x



C

0

T



x

l

l

l

j


1

j


1

l



j


1


i




T
x A

0


i
I

||



A

i



B








χ e

 
j
 

i

l



j


1


i




T
x A

0


i
I

||



A

i



B







e

 
j
 

i






i

 
χ e

 
j
 

i


i I




i






i
I

A

0

||



A

i



B







e

 
j
 

i






i

 
χ e

 
j
 

i


i I

l

j


1

l

j


1




i

E e
i

 
j
 

i




i
I




i

 
χ e

 
j
 

i


i
I

l

j


1



j


1


i


i
I






  
j
，， ，

, 0
0,
, 0

0


i
个
个
1
j

0
n

0

j




 



l



j


1

l



j


1



0, 0

 
,
s
j

0

T








i

 
χ e

 
j
 

i


i I

l

j


1



C

0



T
x f



l


 




j
I


1

i


i



j

  
χ e

i













T
x f




0



q
 
  
2

msg



T
x f



l


 




j
I


1

i


i

   
χ e

j

i

q
 
  
2

msg




0



  χ e

   


i


j
I

i

j












l

i


1

 
1

 
2

 
3


i

 
χ e

 
j
 

i


i I





Where 

     
3、 、
2
1

we 

use 

the 

fact

(j)
E e
 
 
i

 
i








 
j
，， ，


0
, 0
0,
, 0



i
个
个
j
1
0

0
n


j










Z

n
q

,




i
I

M
i

i




1, 0,


 , 
0

in  fact  because 

M

y
i


 
 
i
i
  
2
l

 
i
1



,

,

T



, 

y
i



s y
,
i
i

2

,



,

y
in

T



then   

 
 
 



i
I


i






 
j
，， ，


0
, 0
0,
, 0



i
个
个
j
1
0

0
n


j













i I


i






，，

0
0,
M

个
1

0

j

y

i

j

，

, 0
, 0

个
j
n

0
















，，

0
0,

个
1

0

j


i

M

i

y

j


i I

，

, 0
, 0

个
j
n

0



，， ，

0
0,
s
, 0
 
j
0

, 0

个
1


个



n

0

j

j





















4.2Security   

In  this  subsection,  we  prove  our  scheme’s  security  in  the  standard  model  under  above 

parameters setting. 

Theorem 12 If there is a probabilistic polynomial-time algorithm A with advantage 

0   in a 

selective-security attribute  list attack against the above scheme, Then there exists a probabilistic 
polynomial-time  algorithm  B  that  decides  the  

problem  with  advantage  , 

 LWE

,

,
nZ q

where

O



poly

n
 

. 

Proof.  In  the LWE problem,  the  decision  algorithm  is  given  access  to  a  sampling  oracle, O , 

which is either a pseudo-random 

xO with embedded secret 

n
qZx

  , or a truly random sampler 

$O (see definition 7), Our decide algorithm B will simulate an attack environment for, and exploit 

the prowess of A, to decide which oracle it is given. The reduction proceeds as follows. 

Target.  A  announces  a  target  attribute  set

*

S




Attrib , Attrib , Attribt



1

2





U

,  on  which  it 

wishes to be challenged.   
Setup. Challenger B get target attribute set from adversary A. 

n m
Z
q

n
 
Z
q

A v
,
0

draws 

1. 

B 

Z

v









s

,

,

q

0

s



Z

n
q

from  O . 

And 

compute


BB T

,

TrapGen



n m q
,
,



.   

2.  For  each  attribute

i

*

S ,  B  draws  

A v
,
i

i




n m
Z
q



Z

n
q

  from O ,  and  set 

the public parameter; 

A A B in 

i



i

3.  For  each  attribute

i

*

S ,  challenger  B  draws  

A v
,
i

i




n m
Z
q



Z

n
q

  from O ,  and  set 

iA A in the public parameter; 

i

 
Finally,  challenger  B 

set 

the  public  parameter

pp


 A B A
0 ,



,




i U

i

,

s



and  keep 

msk





BT

,

v

s

,

v

0

,

 
v

i


i U



as secret. 

Key  generation  Queries1. Now  the  challenger  B  has  to  produce a  private  key  about  the  access 

policy 


,M  , 

but 

for 

this 

access 

policy 


,M  , 

the 

target 

attribute 

*

set

S




Attrib , Attrib , Attribt



2

1





U

is a not authorized set. Here we describe the process 

that 

the  challenger  B  how 

to  construct  a  private  key  about 




,M  as 

follow 

(where

M Z 
l n
q

,

  ): 

Z

:

 
l

q

1.  Since 

*S is not authorized for

,M  , there exists an attribute



*S
   for all 

 

 l   at 

least.  Without  loss  of  generality,  we  suppose

  .  By  setup  algorithm  know,  the 

S

*

 
1

challenger  B  know  the  trapdoor 

BT of B . Then  the  challenger  B  can  calculate  the  trapdoor 

 1ET of

E



 
1



A

0

||



A



 
1




B   through algorithm ExtBasis . 

2.  The  according  the  algorithm 

ExtBasis



ET



 
1

,

E E




 
1

||

E


 
2

||



||

E


 
l



output  the 

trapdoor 

ET of E .  Then  the  challenger  B  use  trapdoor 

ET   to  get  private  key 

sk of 

k

attribute 





,k

k



 
l

  through 

calling 

the 

algorithm 

SamplePre




,j EE T s
,

,

(where

s

j



 




0, 0
, 0,

1

j

s

j


, 0,
0

n j








). Namely   

E



sk




k





0


s
k


0



















n


1

Challenge.  When  adversary  A  submits

msg msg 
,

1

0



0,1

,  challenger  B 

randomly 

chooses

b 

0,1


, and computes the ciphertext about attributes set

*S   : 

C
0



v
0



q
2









msg



Z

q

b

C

  v
0

Z

m
q

 
 
 
*
C
i

v
 
i

And return ciphertext 

*

C





C

0 ,


*

C C
,
i




i S

*

Z i S



,m
q

*

Key  generation  Queries2.  B  answers  queries  of  A  the  same  way  it  does  in  key  generation 

queries1 with the only restriction that the target attributes 

*S is not authorized for

,M  queries.   



Guess. After the query 2, adversary A output a bit  b as a guess for  b .If  b b ，B outputs 1, 

else outputs 0.   

4.3 Parameter 

Because our scheme refer some classical algorithms and consider the correct and security of our 

scheme, we want the set the parameter appropriately. 

1.  Use  TrapGen   (see section 2.3 TrapGen ) in setup, and the algorithm need 

m

5

n

log

q

; 

2.  Use  SamplLefte (See  section  2.5.5)  in  key  generation,  and  need  Gaussian  parameter 





AT

0




log 2m



; 

3.  For the hardness of  LWE (see Proposition 8) assumption, and need 

q 2

m

; 

4.  For the  SamplePre (see section 2.5.2) used in key generation queries of security proof, and 

need





ET




log lm



. 

For  the  correctness  of  our  scheme  we  need


0



  χ e

   


i


j
I

i

j





l

i


1







q
5

.  Combine  the 

restriction about parameter above, we set the parameter in our scheme as follows: 

Note  that  according  to  the  TrapGen algorithm  we  know


T
A

0

,


T
E




O n

log

q



,  and 

then we calculate


0



  χ e

   


i


j
I

i

j





l

i


1

. 





 
 

0



l


 




j
I


1

i


i

   
χ e

j

i








0






0



l


 




j
I


1

i


i



j

  
χ e

i





l

l


 




1


1

j

i


i

   
χ e

j

i








0

2



l

χe

 
j
i





q

log 2

m

1





2

2



l





e

 
j
i



q

log 2

m





e

 
j
i

2

m



q

log 2

m



1





2



l

2


2


m q






log 2

m





2

m

2





2




















q

log 2

m





2

m


1



l

2


2

m







q


 
q

log 2

m




q
4



l

2


2

m



log 2

m




1 1



l

2


2

m










2

1



So  we  set  the  parameter  such  that 



 
q

log 2

m






1 1



l

2


2

m





q
5

and  satisfy  four 

restrictions above, our scheme will be success with overwhelming probability.   

qmn
,
 ,
,

,

  as follow: 

Assume that    is a real such that

1 
n

n

log

q

, and set 

1.  Take  n   such that 

1 
n

n

log

q

  appropriate;   

2.  Set 


nm

5.1 

5

n

log

q

, satisfying 1 above; 

3. 






lm

log

lm



, satisfying 2 and 4 above; 

4.  The noise parameter











1
5

log 2

5.  Set 

large  prime  q as

q



10 2

m

inequation. 

m









1 1



l

2


2

m





 1

  satisfying 3 above; 

log 2

m






1 1



l

2


2

m



,  satisfying 

the 

For  this  setting,  it  is  not  only  satisfying  the  condition  algorithm  we  used  but  also  can  decrypt 
ciphertext correctly with overwhelming probability.   

5．Conclusions 

In this paper, we present a large universe attribute-based encryption from lattices, and the size 
of the attribute sets can be exponentially large, and we can add attributes after the system setup. 
The scheme only uses a matrix as the master private key, it makes the master private key’s storage 
cost is too small; moreover, the ciphertext divide into three parts in the encryption process, and to 

 
do  so  both  reduce  the  size  of  the  ciphertext  and  shorten  the  time  encryption;  Finally, 
under LWE assumption, our scheme is security under the select attribute attack. 

Acknowledgements   

This work is supported by the National Natural Science Foundation of China under grants 

61173192 and 61303223, Research Foundation of Education Department of Shaanxi Province 

of China under grants 12JK0740. Thanks also go to the anonymous reviewers for their useful 

comments. 

Reference 

[1]  Sahai  A,  Waters  B.  Fuzzy  identity-based  encryption  [M]  Advances  in  Cryptology 

EUROCRYPT 2005. Springer Berlin Heidelberg, 2005: 457-473. 

[2]  Rouselakis  Y,  Waters  B.  Practical  constructions  and  new  proof  methods  for  large  universe 
attribute-based  encryption[C]  Proceedings  of  the  2013  ACM  SIGSAC  conference  on 
Computer & communications security. ACM, 2013: 463-474. 

[3]  Lewko  A,  Waters  B.  Unbounded  HIBE  and  attribute-based  encryption  [M]  Advances  in 

Cryptology EUROCRYPT 2011. Springer Berlin Heidelberg, 2011: 547-567. 

[4]  Okamoto  T,  Takashima  K.  Fully  secure  unbounded  inner-product  and  attribute-based 
encryption  [M]  Advances  in  Cryptology–ASIACRYPT  2012.  Springer  Berlin  Heidelberg, 
2012: 349-366. 

[5]  Boyen  X.  Attribute-based  functional  encryption  on  lattices  [M]  Theory  of  Cryptography. 

Springer Berlin Heidelberg, 2013: 122-142. 

[6]  Microsoft  Corporation.  Attribute  based  encryption  using  lattices.  US  patent  application 

US20120155635, 17 December 2010. 

[7]  Jiang  Zhang,  Zhenfeng  and  Zhang  Aijun  Ge.  Ciphertext  Policy  Attribute-Based  Encryption 
from  Lattices.  Proceedings  of  the  7th  ACM  Symposium  on  Information,  Computer  and 
Communications Security, 2012 Pages: 16-17 

[8] Miklos Ajtai. Generating hard instances of the short basis problem. In Jir Wiedermann, Peter 
van  Emde  Boas,  and  Mogens  Nielsen,  editors,  ICALP,  volume  1644  of  Lecture  Notes  in 
Computer Science, pages 1-9. Springer, 1999. 

[9] Joel Alwen and Chris Peikert. Generating shorter bases for hard random lattices. In STACS, 

pages 75-86, 2009. 

[10] Agrawal S, Boneh D, Boyen X. Efficient lattice (H) IBE in the standard model [M] Advances 

in Cryptology–EUROCRYPT 2010. Springer Berlin Heidelberg, 2010: 553-572. 

[11] Craig Gentry, Chris Peikert, and Vinod Vaikuntanathan. Trapdoors for hard lattices and new 
cryptographic constructions. In Richard E. Ladner and Cynthia Dwork, editors, STOC, pages 
197-206, ACM, 2008. 

[12]  David  Cash  and  Dennis  Hofheinz.  Bonsai  Trees,  or  How  to  Delegate  a  Lattice  Basis. 
Advances in Cryptology - EUROCRYPT 2010, 29th Annual International Conference on the 
Theory and Applications of Cryptographic Techniques, pages 523-552.ACM,2010. 

[13]  Beimel  A.  Secure  schemes  for  secret  sharing  and  key  distribution  [D].  PhD  thesis,  Israel 

Institute of Technology, Technion, Haifa, Israel, 1996. 

[14]  Oded  Regev.  On  lattices,  learning  with  errors,  random  linear  codes,  and  cryptography.  In 

STOC '05: Proceedings of the thirty-seventh annual ACM symposium on Theory of computing, 
pages 84-93, New York, NY, USA, 2005. ACM. 

[15] Ajtai M, Kumar R, Sivakumar D. A sieve algorithm for the shortest lattice vector problem[C] 
Proceedings of the thirty-third annual ACM symposium on Theory of computing. ACM, 2001: 
601-610. 

[16]  Liang  X,  Cao  Z,  Lin  H,  et  al.  Provably  secure  and  efficient  bounded  ciphertext  policy 
attribute  based  encryption  [C]  Proceedings  of  the  4th  International  Symposium  on 
Information, Computer, and Communications Security. ACM, 2009: 343-352.
