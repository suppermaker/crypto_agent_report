# attributes such that the message can be recovered only in some circumstances, which are described below

THE PUBLISHING HOUSE 
      OF THE ROMANIAN ACADEMY 

  PROCEEDINGS OF THE ROMANIAN ACADEMY, Series A, 
Volume 16, Special Issue 2015, pp. 287-298 

   AN ATTRIBUTE BASED ENCRYPTION SCHEME BASED ON MULTILINEAR MAPS  

  Alin Silviu BUTNARU, Petru Alexandru IOJA 

   Department of Computer Science, Alexandru Ioan Cuza University, Iasi, Romania 
 E-mail: alinnereid@gmail.com  

This  paper  proposes  an  attribute  based  encryption  scheme  based  on  multilinear  maps  as  a  more 
efficient variant of the scheme of S.Garg et al. [1]. Our scheme also uses secret sharing as a way to 
share some secret associated to the output gate of the Boolean circuit top down to the leaves. 

 Key words:  Attribute based encryption, Multilinear maps, Secret sharing, Key-Policy ABE.     

1. INTRODUCTION 

Attribute based encryption (ABE) was introduced by Sahai and Waters in [2] and can be considered a 
generalisation  of  identity  based  encryption.  An  ABE  scheme  encrypts  a  message  together  with  some 
attributes such that the message can be recovered only in some circumstances, which are described below. 

Attribute  based  encryption  schemes  are  efficient  when  we  want  to  encrypt  an  information  and  only 
some users can decrypt it. If we use asymmetric schemes, we need to encrypt the message for every user, 
with his public key. If we have a large number of users, this procedure can cost a lot. Another disadvantage 
for  using  public  key  schemes,  is  that  we  can’t  send  encrypted  information  to  users  without  knowing  their 
identity.  Also,  using  public  key  schemes,  it’s  hard to  implement  a  system  where  users  have  permission to 
decrypt  the  ciphertext  based  on  some  conditions.  If  efficient  attribute  based  encryption  schemes  would  be 
developed, then the encrypted cloud storage would be improved by using them. 

There  are  two  variants  of  ABE:  Key-Policy  ABE  and  Ciphertext-Policy  ABE.  Goyal  et  al.  [3] 
introduced the idea of KP-ABE systems and Bethencourt et al. [4] introduced the idea of CP-ABE systems. 
In a Key-Policy ABE system, a ciphertext encrypting a message 
 of 
  is  issued  by  an  authority  and  is 
attributes  (they  are  viewed  as  Boolean  variables).  A  secret  key 
.  A  user  with  a 
associated  with  a  Boolean  function 
secret key for 

  chosen  from  some  class  of  allowable  functions 

 can decrypt a ciphertext associated with 

 is associated with an assignment 

, if and only if 

. 

In a Ciphertext-Policy system, the role of encryption and key derivation are reversed. A user’s private-
key  is  associated  with  a  set  of  attributes  and  a  ciphertext  specifies  an  access  policy  over  a  universe  of 
attributes.  A  user  will  be  able to  decrypt  a  ciphertext,  if  and  only  if  his attributes  satisfy  the  policy  of  the 
respective ciphertext. 

Contributions.  We  propose  and  ABE  scheme  that  can  be  used  either  as  a  Key-Policy  scheme  or  a 
Ciphertext-Policy scheme. We describe only the scheme with Key-Policy, which can be easily transformed 
in a Cipher-Policy scheme. Our starting point is [1] where an ABE scheme based on multilinear maps was 
proposed.  This  scheme  uses  multilinear  maps  and  works  for  general  Boolean  circuits.  The  main  idea is  to 
associate a number of keys to each gate of the Boolean circuit and to reconstruct bottom up the secret. The 
output  gate  of the  Boolean  circuit  will  receive  the  secret  such  constructed,  which  will  be  used  in  order to 
decrypt  the  message.  The  Boolean  circuit  has  Or-gates  or  And-gates  on  internal  nodes  and  input-gates  on 
leaves . 

Our  scheme  differs  from  the  scheme  of  S.Garg  et  al.  [1]  in  terms  of  the  number  of  keys  used  and 
access structure. In their scheme, where every gate has exactly one output and two inputs, for each Or-gate 

MSKfFf1=)(f 
 
288 

Butnaru Alin Silviu and Ioja Petru Alexandru 

2 

they create four key components, for each And-gate they create three and for each wire two. When we deal 
with this kind of gates, we create only two keys for the Or-gate and no keys for the And-gate or wire. 

2. PRELIMINARIES 

 This section recalls basic concepts of ABE. 

Attribute  based  encryption.  An  ABE  scheme  consists  of  four  probabilistic  polynomial  time 

algorithms as follows: 

Setup(

):  To  construct  the  setup  algorithm  we  require  an  input  parameter 

,  the  maximum 
  (number  of  attributes  in  our  scheme).  This 

depth 
algorithm outputs public parameters 

  of  a  circuit  and  the  number  of  Boolean  inputs 
 and a master key 

. 

Encrypt(

, the set of attributes 

KeyGen(

): To construct the encryption algorithm we require as input the public parameters 
 and a message 

. This algorithm outputs a ciphertext 

. 

): To construct the keygen algorithm we require as input the master key 

 and 
 that enables the user to decrypt a message 

the Boolean circuit 
under a set of attributes 

. This algorithm outputs a secret key 

 if and only if 

. 

Decrypt(

): To construct the decryption algorithm  we require as input a secret key 

ciphertext 
Otherwise, it outputs a special symbol 

. 

. This algorithm tries to decrypt the ciphertext 

 and outputs a message 

 and 
 if successful. 

Each  ABE  scheme  should  satisfy  the  following  correctness  property:  Consider  all  messages 

, 
  where 
  and 
  were  generated  from  a  call  to  the  setup  algorithm,  then 

.  If 

,

attributes 

  and  depth 

  circuits 

  where 

.  

Multilinear  maps.  We  say  that  a  map 

  is  an 

  if  it  satisfied  the 

following properties:   

    1.  

 and 

 are groups of the same prime order.  

    2.  If 

 and 

 then  

. 

    3.  The map 

 is non-degenerate: if 

 is a generator of 

 then 

 is a generator 

of 

.  

A multilinear map generator 
takes  as  input  a  security  parameter 

 is a randomized algorithm that runs in a polynomial time and 
  and  outputs  a  sequence  of  groups 

,  a  positive  integer 

 each of large prime order 

. Let 

 be a canonical generator of 

 and 

. 

In  this  paper,  we  sometimes  abuse  notation  and  drop  the  subscripts  i,j  writing,  for  example  : 

. 

The  multilinear  Diffie-Hellman  assumption.    This  assumption  states  that  given 

map generator 

 it is hard to compute 

. In other words, we say that the multilinear 
 satisfies the multilinear Diffie-Hellman assumption if for all polynomial time randomized 

 in 

algorithms 
negligible. 

, the probability of being able to compute 

 from 

 is 

ln,,1lnPPMKMPP,,PPMCTCrMK,MKCrSK1=)(CrCTSK,SKCTCTMMlCr1=)(CrPPEncrypt(CTM),SKCrMKKeyGen),(MKPP,MCTSKDecrypt=),(21:GGenmaprmultilinean1G2GZnaaa,...,,21121,...,,Gxxxnnaaannanaaxxxexxxe...21212211),...,,(=),...,,(e1Gg1G),...,,(ggge2G),(1kGk),...,,(=21kGGGG2>pigiG1=ggabjibjaiggge=),(,,,21aaggg11...,Ggna1...21),..,,(naaaggge2GGA1...21),..,,(naaaggge121,...,,,naaagggg 
 
3 

An attribute based encryption scheme based on multilinear maps 

289 

Boolean Circuit.  For Boolean circuits we used the standard notation and concepts as in [1]. That is, 
we deal with monotone Boolean circuits having only input gates, or-gates, and-gates and just one output. The 
logic gates have at least two inputs and one or more outputs.  

  the  number  of  gates  and 

  the  number  of  levels  in  the  circuit.  Let 

inputs for and/or-gates. Our circuits will be a quadruple 
inputs, 

Circuit  Notation.  We  need  to  modify  the  circuit  notation  from  [1]  because  we  use  more  than  two 
 be the number of 
  be  a  list  of 
can  be 
 is the level where the gate is found and 
  the 
’s will be set from left to right, from bottom to top in an ascending 
’s 
’s for the gates, except they are now set 

 is a unique natural number for each gate, 
’s  for  the  inputs  (

 to the number of nodes in the circuit. Because of this, the input-gates will have as 

  is  a  list  of 
 will be empty. The 

order, starting from 
= 

 is a list of natural numbers set like 

,  where 
, 

)  of  the  gate.  If  the 

. We let 

.  The 

. The 

  is 

a 

for the wires in the circuit. Let 

 for a node be a list of 

, for the wires that are input for 

this  node,  and 

  a  list  for  the  wires  that  are  output  for  this  node.  We  also  define  a  function 

  where  if 

  and in  general 

  of  wire 

path to  an  input  wire  plus 1.  Because  we  use layered  circuits, if 
have 

.  

  is  equal  to  the  shortest 
  will 

,  all the inputs  for 

 We propose the following ABE scheme. 

3. OUR CONSTRUCTION 

Setup(

):  To  construct  the  setup  algorithm  we  require  an  input  parameter 

,  the  maximum 

depth 

 of a circuit and the number of Boolean inputs 

 (number of attributes in our scheme). 

Using a group generator 

 we produce groups 

 of prime order 

, 

with  generators 

.  Next  we  chose  a  random 

  and  for  each  attribute  we  choose  a  random 

number 

. Let 

 and 

. 

The public parameters 

 are 

 and the group sequence. 

The master key 

 is 

. 

Encrypt(

, the set of attributes 

): To construct the encryption algorithm we require as input the public parameters 
 and a message 

. 

The  encryption  algorithm  chooses  a  random 

  and  outputs  the  ciphertext 

 where 

. 

KeyGen(

master key 
to  decrypt  a  message  under  a  set  of  attributes 

 and the Boolean circuit 

):  To  construct  the  keygen  algorithm  we  require  as  input  the 
 that enables the user 
.  The  key  generation  algorithm 

. This algorithm outputs a secret key 

  if  and  only  if 

chooses a random 

. The algorithm then produces a header component : 

. 

In the secret sharing procedure, we share 

 starting from the output wire of the output gate of the 

Boolean circuit. The secret sharing is: 

 Input-wire: Suppose that the input-wire has the output 

. We will generate a random 

and  create  two  key  components: 

  and 

,  where 

  is  the 

  of  this  gate.

),,,(=GateslqnCrnqlGatesgatescircuit),,,(=wiresinputlevelidtypegatecircuittypeOrAndInput,,idlevelwiresinputididwirestypeInputwiresinputid1id}{1,...,nidwiresidiresinputwidwiresiresoutputw)(wdepth1=)(wdepthinputw)(wdepthwjwdepth=)(w1=jdepthln,,1ln1)=,(1lkG),...,,(=21kGGGGpkgg,...,1pZ1Gti1=GG1=ggPPnkttg,...,,1MK)(1kgMPP,,PPMpsZ,,(=sMgCCT)=siitCiskMgMC)(=),,,(=,GateslqnCrMKMKCrSK1=)(CrprZ)(1)(=rkHgKrskgxsg2pzZzixtgb=1zgb=2iid 
 
 
 
290 

Butnaru Alin Silviu and Ioja Petru Alexandru 

4 

 And-gate: Consider first the case with exactly one output wire and q input wires. Assume that the 
  and then  assign 

.  First,  we  generate 

  random  numbers 

output  wire  of  the  gate is 

 to the first input wire and 

 to the next 

 input wires. 

This construction is illustrated in Fig. 1.  

Fig. 1 – And-gate with exactly one output. 

If the And-gate has more than one output, let 

 be the values associated to the output 

wires. Like in the first case, we generate 

 random numbers 

 and one random number 

. We assign 

 to the first input wire and 

 to the next 

 input wires. 

We then generate o random numbers 

 such that 

 for all 

. The key components: 

 are also assigned to the gate. 
This construction is illustrated in Fig. 2. 

Fig.  2 – And-gate with more than one output. 

xsjg1qpqaaZ11,...,sqaaaxjg)1...21(sqajsajgg11,...,1qsoxjsxjsxjggg12111,...,1qpqaaZ11,...,pxZsqaaaxjg)1...21(sqajsajgg11,...,1qobbb,...,,21iixbx=oi1obbgg,...,1 
                         
 
 
 
  
5 

An attribute based encryption scheme based on multilinear maps 

 Or-gate: Suppose that the Or-gate has 

 input wires and 

 output wires. Let 

291 

 be 

the  values  associated  to  the  output  wires.  We  generate 

  random  numbers 

  and  assign 

 to the 

 input wire. The key components 

 are also assigned to the gate where 

 for all 

 and 

. 

This construction is illustrated in Fig. 3.  

Fig. 3 – Or-gate. 

In order to create this sharing scheme, first we need to create a circuit like the initial one where we put 

coefficients on wires which will allow us to create the key components. 

Decrypt(

): Suppose that we are evaluating decryption for a secret key 

 associated with a 

circuit 

 and a ciphertext with input 

. We will be able to decrypt it only if 

. 

The goal of decryption is to compute 

 (

 can be recovered by computing 

). First, 

we compute 

. Our goal is now reduced to computing 

. 

Next  we  evaluate  the  circuit  bottom  up.  If 

  then,  our  algorithm  can  compute  the 
information in this node, like below. Our algorithm starts from the leaves and tries to go up to the last output 
and if the user is allowed to decrypt the ciphertext, in the last output will be 

. 

We  may  assume  that  all  inputs  of  an  And-gate  have  the  same  generator 

.  If,  for  instance,  some 

inputs have the generator 

, with 

, then we may apply 

 to obtain 

. This procedure can 

be repeated until we obtain 

. 

For each gate, we will do the following : 

Input-wire: 

If 

, 

the 

ciphertext 

contains 

and  we 

can 

calculate 

. 

  And-gate: Consider first the case with exactly one output wire and 

 input wires, where all inputs 

have 

, like we described earlier, the first input wire contains 

 and the next 

qosoxjsxjsxjggg12111,...,,qpqaaaZ,...,,21siajgthijibg,jijibax,=oi1qj1CTSK,SKCrx1=)(xCrskgMskMgCM/=rsksksrksHHggggegKeK=),(=),(=1rskg1=)(xCrwrskgjgugju<),(ggexuxug1xjg1=)(xCriiCxssizszixisgtgegtgeCbegbe221=),(),(=),(),(q1=)(xCrsqaaaxjg)1...21(1q 
 
    
 
 
 
 
292 

Butnaru Alin Silviu and Ioja Petru Alexandru 

6 

inputs contain 

. Multiplying the information from these inputs we get 

, which will be contained by 

the output wire. 

If  the  And-gate  has 

  output  wires  and 

  input  wires,  where  all  inputs  have 

,  like  we 

described  earlier,  the  first  input  contains 

  and  the  next 

  inputs  contain 

. 

Multiplying the information from these inputs we will get 

. Using key components 

, where 

 for all 

, we will compute for each key 

, 

, then we assign 

 to the 

 output wire.  

 Or-gate: Suppose that the Or-gate has 

 output wires and 

 input wires and at least one input has 

, like we described earlier, the 

 input contains 

. Using the key components 

from any input wire 

 we can compute, for each output wire 

, 

. This 

value, 

, will be assigned to the 

 output wire. 

If 

  then  the  algorithm  will  output 

,  this  is  the  value  assigned  to  the  last  output  wire. 

Finally, multiplying 

 with 

 we obtain 

 and dividing 

 by 

 we obtain the message 

. 

 When the Or-gates have many output wires we may try to change the generator two times in order to 
reduce  the  number  of  keys.  We  describe  below  this  new  construction  indicating  only  the  encryption  and 
decryption for Or-gates. 

Encryption part: Suppose that the Or-gate has 

 input wires and 

 output wires. 

Let 

  be  the  values  associated  to  the  outputs.  We  generate 

  random  numbers 

  and  assign 

  to  the 

  input  wire.  We  then  generate  a  random  number 

  and 

publish 

 key components 

, where 

 for all 

. For each output wire, we publish 

 key 

components 

, where 

 for all 

. 

This construction is illustrated in Fig. 4. 

Fig.  4 – Or-gate, switching generator two times. 

siajgxsjgoq1=)(xCrsqaaaxjg)1...21(1qsiajgxsjgobbgg,...,11=xxbiioi1ibsixjxixsxjibxsjgggge111==),(sixjg1thioq1=)(xCrthisiajg1,=jaixjibgglisixjlaixslajlibslajgggegge11,=),(=),(sixjg1thi1=)(xCrrskgHKrskgskgMCskgMqosoxjsxjsxjggg22212,...,,qpqaaaZ,...,,21siajgthipxZqibgiibax=qi1okcgkkcxx=ok1 
 
 
 
 
7 

An attribute based encryption scheme based on multilinear maps 

293 

Decryption  part:  Suppose  that  the  Or-gate  has 

  output  wires  and 

  input  wires  and  at  least  one 

input  has 

,  like  we  described  above,  the 

  input  contains 

.  Using  key  components 

, 

starting from any input wire, we can compute 

. Using key components 

 and 

 we 

compute 

 for all 

 and assign 

 to the 

 output wire. 

 Using  this  method  we  only  need 

  key  components  but  we  need  to  change  the  generator  two 

times. 

Examples of sharing on different gates. For each And-gate with exactly one output wire we share 
 in the output 

the output to the input gates without using any key components. For example, if we have 

and we have three inputs, we generate two random numbers 

 and we assign 

 to the first input 

wire, 

 to the second input wire and 

 to the last one. If all the inputs are satisfied, all the values from 

the inputs are the ones from above and we can multiply them in order to obtain the value associated to the 
output wire, which is 

. 

For each And-gate with more than one output we share the outputs to the input wires using a number 
of key components equal to the number of output wires. For example, if we have two outputs with values 

 and 

 and three inputs, first we generate a random number 

 and two other random numbers 

such that 

 and 

 and we assign 

 to the first input, 

 to the second input and 

to the last one. For this gate, we attach the key components 

. Multiplying the values from the input 

gates we get 

 and using the key components and applying the multilinear function we get the values from 

the outputs, which are 

 and 

. 

For each Or-gate, if we change the group generator once, the number of key components will be equal 
to  the  number  of inputs  multiplied  by  the number  of  outputs.  If  we  change  the  group  generator  twice, the 
number of key components will be equal to the number of inputs plus the number of outputs.  

4. SECURITY OF OUR CONSTRUCTION 

 We  prove  selective  security  of  our  scheme  under  the 

-MDDH  assumption,  that  given 

 it is hard to distinguish 

. Recall first the security game. 

In the game-based security definition, as in other similar systems (e.g.[1], [2], [3]), an attacker is able 
to query for multiple keys, but not the ones that can easily be used to decrypt the ciphertext. The adversary 
may perform a polynomial number of requests for private keys corresponding to any circuit 
, but must 
  and  it  shows  what  attributes 
encrypt  some  string 

  is  a  string  of  length 

  with  elements 

  (the 

adversary  has)  such  that  every  circuit 
security game has the following steps: 

  for  which  a  private  key  was  requested  has 

.  The 

Setup. The challenger runs the setup algorithm and gives the public parameters 

 to the adversary 

and keeps the 

. 

 Phase 1. The adversary makes any polynomial number of queries in order to obtain private keys for a 

circuit description 

 of its choice. The challenger returns for each query the output of 

. 

oq1=)(xCrthisiajgibgxsjibsiajggge1=),(kcgxsjg1skxjkcxsjggge21=),(ok1skxjg2hktoqxsjgba,sbaxjg)(asjgbsjgxsjbsjasjsbaxjgggg=)(sxjg11sxjg21xba,xax=1xbx=2sbaxjg)(asjgbsjgbagg,xsjgsxjaxsjggge11=),(sxjbxsjggge21=),(k,,,=11csggggZkcg...,jckjskgT][1,=Cr*x*xn0,1Cr0=)(*xCrPPMKf),(CrMKKeyGen 
 
 
 
294 

Butnaru Alin Silviu and Ioja Petru Alexandru 

8 

 Challenge. The adversary sends two messages 

 and 

 having the same length. He also gives a 

challenge string 

 such that for all 

 requested in Step 1 we have 

. The challenger then chooses 

a random 

, and computes 

 and sends 

 to the adversary. 

 Phase 2. Phase 1 can be repeated with the restriction that for all 

 requested 

. 

 Guess. The adversary outputs 

. 

The advantage of an adversary 

 in this game is defined as 

. 

We  say  that  an  attribute-based  encryption  scheme  for  circuits  is  secure  if  all  polynomial  time 

adversaries have a negligible advantage in the described game. 

We say that a system is selectively secure if the system is secure in a game where we add a new step 

before setup called Init, where the adversary can send to the challenger the string 

. 

Now, we can prove the following : The construction given in the previous section achieves selective 

security for arbitrary circuits of depth 

 in the KP-ABE security game under the k-MDDH assumption. 

Proof. The init, setup and challenge ciphertext are the same as in [1].  

Init. 

  first  receives  the 

-multilinear  problem  where  it  is  given  the  group  description 

  and  a  problem  instance 

.  T  is  either 

  or  a  random 

group element in 

.  

Next, the attacker declares the challenge input 

Setup. 

 chooses random 

. For 

.  

 set  

Remark. We need 

 to be either statistically close to or indistinguishable from 

.  

 Next, 

  sets 

  where 

  is  chosen  randomly.  It  computes  this  using 

from the assumption by means of the iterated use of the pairing function.  

Remark. We need 

 to be either statistically close to or indistinguishable from 

.  

Challenge  Ciphertext.  Let 

  be  the  set  of  input  indices  where 

.  The  reduction 

algorithm  receives  two  messages 

  and  flips  a  coin 

. 

  creates  the  challenge  ciphertext  as: 

.  

If 

, then this is an encryption of 

; otherwise if 

 was chosen random in 

 then 

the challenge ciphertext contains no information about the message from the attacker’s view.  

KeyGen  Phase.  Both  key  generation  phases  are  executed  in  the  same  manner  by  the  reduction 
  to  the  reduction 
.  If 

algorithm.  Therefore,  we  describe  them  once  here.  The  attacker  will  give  a  circuit 
.  Consider  a  gate 
algorithm  such  that 

  and  the  simulators  viewpoint  of 

  at  depth 

0M1M*xf0=)(*xf{0,1}b**),,(CTMxPPEncryptb*CTf0=)(*xf{0,1}bA21]=[bbPr*x1kB1l),...,,(=21kGGGGTggggkccs,,...,,,1jckjskg][1,kGnx{0,1}*BpnZyy,...1][1,ni0=if1=if=*1*iciyiiyixgxgtiyg1ciygBickikkgg][1,=kccgg,...,1ickikkgg][1,=kg][1,*nS1=*ix10,MMbB))(=,,(=iysisskbgCiggTMCTjckjskgT][1,=bMTkGCr0=)(*xCrwjwr 
 
 
 
 
9 

An attribute based encryption scheme based on multilinear maps 

295 

  then  the  simulator  will  view 

  as  the  term 

  plus  some  additional  known 

randomization  terms.  If 
  plus  some  additional  known 
  then  the  simulator  will  view 
randomization terms. If we can keep this property intact for simulating the keys up the circuit, the simulator 
will view 

. This will allow for it to simulate the header component 

 by cancellation. 

  as 

 as 

 We describe how to create the key components for each gate:  

 Input-wire: Suppose that 

 and therefore is an input wire. 

If 

If 

 then we choose 

 random and the key components will be: 

 and 

. 

 then we let 

 (the output coefficient) and 

, where 

 and 

are 

randomly 

chosen 

elements. 

The 

key 

components 

are: 

, 

. 

Remark. Here we need 

 to be appropriately close to a randomly chosen element.  

 And-gate: Let 

. For the first case, where there is exactly one output wire (

) and 

q input wires (let them be 

) . 

If 

 then we generate 

 random numbers 

 and assign 

to the first input wire and 

 to the next 

 input wires. 

If 

 then exist at least one input wire that are not satisfied. Because of this, exists one 

 that 

is view as 

 where 

 is a random number. 

Because at the sharing part we chose random number 

, when we have at least one wire not 

satisfied, when we multiply all the input wires values we will obtain 

 where 

 it’s a sum of some 

. 

Remark that 

 is appropriately close to a randomly chosen element. 

For  the  case  where  there  are 

  output  wires  (

)  and  q  input  wires  (let  them  be 

): 

If 

 then we generate 

 random numbers 

 and assign 

to  the  first  input  wire  and 

  to  the  next 

  input  wires.  Then  we  generate  o 

random numbers 
assigned to the gate. 

 such that 

 for all 

. The key components: 

 are also 

If 

 then at least one input wire that is not satisfied exists. Because of this, one 

 exists that 

is viewed as 

 where 

 is a random number. Also 

 is viewed as 

 for 

all 

. For the key components, 

 is viewed as 

 where 

 is a random number. 

Remark  that 

  is  appropriately  close  to  a  randomly  chosen  element.  Applying 

 we obtain 

 which is also appropriately close to 

a randomly chosen element.  

0=)(*xCrwwr121...jccc1=)(*xCrwwr0rkccc...21HK][1,nw1=)(*wxzzwxtgb=1zgb=20=)(*wxwccx21=wcz2=wwwcwwcctgb2211=(),(=)=2)1(222wcwcwywwycwcgggbwcwywwycg)1(2)(=wdepthjxsjgsqrjsrjsrjggg,...,,211=)(*wx1q11,...,qaasrjsqaaaxjgg1)1...21(=sqrjsqajsrjsajgggg=,...,=1211q0=)(*wxirirjccc...21irZ11,...,qaajcccjg...21irjcccjg...21osoxjsxjsxjggg12111,...,,sqrjsrjsrjggg,...,,211=)(*wx1q11,...,,qaaxsrjsqaaaxjgg1)1...21(=sqrjsqajsrjsajgggg=,...,=1211qobbb,...,,21iixbx=oi1obbgg,...,10=)(*wxirirjccc...21irixixjccc121...][1,oiibibjc1ibjcccjg...21),(1)...21(1ibjcsjcccjggesibjcibjcccjcccjg)1...211...21(1 
 
 
 
 
 
296 

Butnaru Alin Silviu and Ioja Petru Alexandru 

10 

 Or-gate: Let 

 be the values on the input wires, 

 be the values 

on the output wires and 

. 

If 

 we generate 

 random numbers 

 and assign 

 to the 

 input wire. The 

key components 

 are also assigned to the gate where 

 for all 

 and 

. 

If 

 none of the input wires are satisfied. Because of this, for all 

 is viewed as 

 where 

 is a random number. Also, for all 

 is view as 

. 

For the key components, 

 is viewed as 

 where 

 is a random number. 

From  any  input  wire 

,  applying  for  each  output  wire 

, 

  we  will  get 

. 

Remark  that 

element. 

  is  appropriately  close  to  a  randomly  chosen 

For  the  output  gate  we  chose 

  at  random.  At  the  end  we  have 

  for  the  output 

gate. Thus, the header component of the key is computed as 

.  

Guess Phase. The challenger receives back the guess 

 from the adversary. If 

 it 

guesses that 

 is a tuple; otherwise, it guesses that it’s random. 

This shows that any adversary that runs in polynomial time with non-trivial advantage in the KP-ABE 

selective security game will have an identical advantage in breaking the 

-MDDH assumption.  

For the Or-gate where we change the generator two times, in the KeyGen Phase we will create the key 

components as follows: 

Let 

wires and 

. 

 be the values on the input wires, 

 be the values on the output 

If 

 we generate 

 random numbers 

 and assign 

 to the 

 input wire. Next 

we will generate a random number 

 and attach the key components 

 where 

 for all 

. 

We also publish 

 key components 

, where 

 for all 

. 

If 

 none of the input wires are satisfied. Because of this, for all 

 is viewed as 

  where 

  is  a  random  number.  Also 

  is  viewed  as 

  for  all 

.  For  the  key  components, 

  is  viewed  as 

  where 

  is  a  random  number  and 

  is 

viewed as 

 where 

. 

From any input wire l, applying 

 we will get 

. 

Remark  that 

element.  

  is  appropriately  close  to  a  randomly  chosen 

 Because  of  this,  if  we  apply 

  for  this  element  we 

also get an element that is appropriately close to a random chosen element. 

sqrjsrjsrjggg,...,,21soxjsxjsxjggg12111,...,,)(=wdepthj1=)(*wxqqaaa,...,,21siajgthijibg,jijibax,=oi1qj10=)(*wx][1,qiirirjccc...21ir][1,oiixixjccc121...jib,jibjc,1jib,li),(,1)...21(jibjcslrjcccjggesjiblrlrjcjibjcccjcccjg),1,...211...21(1sjiblrlrjcjibjcccjcccjg),1,...211...21(1wrikicr][1,=wkrkHggK)(=)(=11{0,1}M1=MTksqrjsrjsrjggg,...,,21soxjsxjsxjggg22212,...,,)(=wdepthj1=)(*wxqqaaa,...,,21siajgthixibgiibax=qi1okdgkkdxx=ok10=)(*wx][1,1qirirjccc...21irixixjccc221...][1,oiibibjc1ibididjc2id),(1)...21(lbjcslrjcccjggeslblrlrjclbjcccjcccjg)1...211...21(1slblrlrjclbjcccjcccjg)1...211...21(1),(2)1...211...21(1idjcslblrlrjclbjcccjcccjgge 
 
 
 
 
11 

An attribute based encryption scheme based on multilinear maps 

297 

REFERENCES 

    1.  S.  GARG,  C.  GENTRY,  S.  HALEVİ,  A.  SAHAİ,  B.  WATERS,  Attribute-Based  Encryption  for  Circuits  from  Multilinear 

Maps, Lecture Notes in Computer Science, 8043, 2013, pp. 479-499, CRYPTO 2013. 

    2.  A.  SAHAİ,  B.  WATERS,  Fuzzy  Identity  Based  Encryption,  Lecture  Notes  in  Computer  Science,  3494,  2005,  pp.  457-473, 

Eurocrypt 2005. 

    3. V. GOYAL, O. PANDEY, A. SAHAİ, B. WATERS, Attribute-based encryption for fine-grained access control of encrypted 
data, Proceedings of the 13th ACM conference on Computer and communications security, pp. 89 - 98, New York, NY, 
USA, 2006. 

    4. J. BETHENCOURT, A. SAHAİ, B.  WATERS. Ciphertext-policy attribute-based encryption, Proceedings of the 2007 IEEE 

Symposium on Security and Privacy, IEEE Computer Society, pp. 321 - 334, Washington, DC, USA, 2007. 

    5. D. BONEH, A. SİLVERBERG, Applications of Multilinear Forms to Cryptography, Contemporary Mathematics, 324,      pp. 

71-90, 2003.
