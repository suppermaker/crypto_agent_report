# PRIVACY IMPLICATIONS OF SHUFFLING

A PREPRINT

Casey Meehan

UC San Diego  
cmeehan@eng.ucsd.edu

Amrita Roy Chowdhury

University of Wisconsin-Madison  
roychowdhur2@wisc.edu

Kamalika Chaudhuri

UC San Diego kamalika@eng.ucsd.edu

Somesh Jha

University of Wisconsin-Madison

jha@cs.wisc.edu

October 18, 2021

# ABSTRACT

LDP deployments are vulnerable to inference attacks as an adversary can link the noisy responses to their identity and subsequently, auxiliary information using the order of the data. An alternative model, shuffle DP, prevents this by shuffling the noisy responses uniformly at random. However, this limits the data learnability - only symmetric functions (input order agnostic) can be learned. In this paper, we strike a balance and show that systematic shuffling of the noisy responses can thwart specific inference attacks while retaining some meaningful data learnability. To this end, we propose a novel privacy guarantee,  $d_{\sigma}$ -privacy, that captures the privacy of the order of a data sequence.  $d_{\sigma}$ -privacy allows tuning the granularity at which the ordinal information is maintained, which formalizes the degree the resistance to inference attacks trading it off with data learnability. Additionally, we propose a novel shuffling mechanism that can achieve  $d_{\sigma}$ -privacy and demonstrate the practicality of our mechanism via evaluation on real-world datasets.

# 1 Introduction

Differential Privacy (DP) and its local variant (LDP) are the most commonly accepted notions of data privacy. LDP has the significant advantage of not requiring a trusted centralized aggregator, and has become a popular model for commercial deployments, such as those of Microsoft (Ding et al., 2017), Apple (Greenberg, 2016), and Google (Erlingsson et al., 2014; Fanti et al., 2015; Bittau et al., 2017b). Its formal guarantee asserts that an adversary cannot infer the value of an individual's private input by observing the noisy output. However in practice, a vast amount of public auxiliary information, such as address, social media connections, court records, property records, income and birth dates (La Corte, 2019), is available for every individual. An adversary, with access to such auxiliary information, can learn about an individual's private data from several other participants' noisy responses. We illustrate this as follows.

Problem. An analyst runs a medical survey in Alice's community to investigate how the prevalence of a highly contagious disease changes from neighborhood to neighborhood. Community members report a binary value indicating whether they have the disease.

Next, consider the following two data reporting strategies.

Strategy 1. Each data owner passes their data through an appropriate randomizer (that flips the input bit with some probability) in their local devices and reports the noisy output to the untrusted data analyst.

Strategy 2. The noisy responses from the local devices of each of the data owners are collected by an intermediary trusted shuffler which dissociates the device IDs (metadata) from the responses and uniformly randomly shuffles them before sending them to the analyst.

![](images/f88855782b6d0f83847e7f2961c67c08184fa4a348e8cd77fa14ae39ef7bfcf0.jpg)  
(a) Original Data

![](images/c36090f3cd9dcc1e9e53903f07ae342f1ffe39e048b585944dbb2567ef8ee124.jpg)  
(b) LDP

![](images/4c9eb098720fbf14a97385d36e4a354b935e7c1548d4d8d4743b01c4831881dd.jpg)  
(c) Our scheme:  $r_a$

![](images/adf6c20c7c5dbca510e08a96ebcbfde19d23d40bbbd4fe17028a99d64925ce00.jpg)  
(d) Our scheme:  $r_b$

![](images/1f397b21179991212f17a9c71daa49b43db7be2e7f89eb8a85451359a2361f52.jpg)  
(e) Uniform shuffle

![](images/b366a68bee40f94105cde86762cf15bf6b4a77d47ef5af058c4eaef754e68719.jpg)  
(f) Attack: LDP

![](images/897ef7e15f0cf9d88c7ee1d8c35b6a26133cd609026bc2337fc437cd3cd59f60.jpg)  
Figure 1: Demonstration of how our proposed scheme thwarts inference attacks at different granularities. Fig. 1a depicts the original sensitive data (such as income bracket) with eight color-coded labels. The position of the points represents public information (such as home address) used to correlate them. There are three levels of granularity: warm vs. cool clusters, blue vs. green and red vs. orange crescents, and light vs. dark within each crescent. Fig. 1b depicts  $\epsilon = 2.55$  LDP. Fig. 1c and 1d correspond to our scheme, each with  $\alpha = 1$  (privacy parameter, Def. 4.3). The former uses a smaller distance threshold ( $r_1$ , used to delineate the granularity of grouping – see Sec. 4.2) that mostly shuffles in each crescent. The latter uses a larger distance threshold ( $r_2$ ) that shuffles within each cluster. Figures in the bottom row demonstrate an inference attack (uses Gaussian process correlation) on all four cases. We see that LDP reveals almost the entire dataset (Fig. 1f) while uniform shuffling prevents all classification (1i). However, the granularity can be controlled with our scheme (Figs. 1g, 1h).  
(g) Attack:  $r_a$

![](images/38208711d94303d6a873c7d6b988fc4c476a6c05ed31e452f47df623ba01a1b6.jpg)  
(h) Attack:  $r_b$

![](images/0331ebf75c30d8aa64f50be2177ce5b766cabfb2f6c15a6efa81190ed500947c.jpg)  
(i) Attack: unif. shuffle.

Strategy 1 corresponds to the standard LDP deployment model (for example, Apple and Microsoft's deployments). Here the order of the noisy responses is informative of the identity of the data owners – the noisy response at index 1 corresponds to the first data owner and so on. Thus, the noisy responses can be directly linked with its associated device/account ID and subsequently, auxiliary information. This puts Alice's data under the threat of inference attacks. For instance, an adversary<sup>1</sup> may know the home addresses of the participants and use this to identify the responses of all the individuals from Alice's household. Being highly infectious, all or most of them will have the same true value (0 or 1). Hence, the adversary can reliably infer Alice's value by taking a simple majority vote of her and her household's noisy responses. Note that this does not violate the LDP guarantee since the inputs are appropriately randomized when observed in isolation. Additionally, on account of being public, the auxiliary information is known to the adversary (and analyst) a priori – no mechanism can prevent their disclosure. For instance, any attempts to include Alice's address as an additional feature of the data and then report via LDP is futile – the adversary would simply discard the reported noisy address and use the auxiliary information about the exact addresses to identify the responses of her household members. We call such threats inference attacks – recovering an individual's private input using all or a subset of other participants' noisy responses. It is well known that protecting against inference attacks that rely on underlying data correlations is beyond the purview of DP (Kifer & Machanavajhala, 2014; Tschantz et al., 2020).

Strategy 2 corresponds to the recently introduced shuffle DP model, such as Google's Prochlo (Bittau et al., 2017b). Here, the noisy responses are completely anonymized – the adversary cannot identify which LDP responses correspond to Alice and her household. Under such a model, only information that is completely order agnostic (i.e., symmetric functions that can be computed over just the bag of values, such as aggregate statistics) can be extracted. Consequently, the analyst also fails to accomplish their original goal as all the underlying data correlation is destroyed.

Thus, we see that the two models of deployment for LDP present a trade-off between vulnerability to inference attacks and scope of data learnability. In fact, as demonstrated in Kifer & Machanavajjhala (2011), it is impossible to defend against all inference attacks while simultaneously maintaining utility for learning. In the extreme case that the adversary knows everyone in Alice's community has the same true value (but not which one), no mechanism can prevent revelation of Alice's datapoint short of destroying all utility of the dataset. This then begs the question: Can we formally suppress specific inference attacks targeting each data owner while maintaining some meaningful learnability of the private data? Referring back to our example, can we thwart attacks inferring Alice's data using specifically her households' responses and still allow the medical analyst to learn its target trends? Can we offer this to every data owner participating?

In this paper, we strike a balance and propose a generalized shuffle framework that meets the utility requirements of the above analyst while formally protecting data owners against inference attacks. Our solution is based on the key insight: the order of the data acts as the proxy for the identity of data owners as illustrated above. The granularity at which the ordering is maintained formalizes resistance to inference attacks while retaining some meaningful learnability of the private data. Specifically, we guarantee each data owner that their data is shuffled together with a carefully chosen group

of other data owners. Revisiting our example, consider uniformly shuffling the responses from Alice's household and her immediate neighbors. Now an adversary cannot use her household's responses to predict her value any better than they could with a random sample of responses from this group. In the same way that LDP prevents reconstruction of her datapoint using specifically her noisy response, this scheme prevents reconstruction of her datapoint using specifically her households' responses. The real challenge is offering such guarantees equally to every data owner. Bob, Alice's neighbor, needs his households' responses shuffled in with his neighbors, as does Luis who is a neighbor of Bob but not of Alice. Thus, we have  $n$  data owners with  $n$  distinct, overlapping groups. Our scheme supports arbitrary groupings (overlapping or not), introducing a diverse and tunable class of privacy/utility trade-offs which is not attainable with either LDP or uniform shuffling alone. For the above example, our scheme can formally protect each data owner from inference attacks using specifically their household, while still learning how disease prevalence changes across the neighborhoods of Alice's community.

This work offers two key contributions to the machine learning privacy literature:

- Novel privacy guarantee. We propose a novel privacy definition,  $d_{\sigma}$ -privacy that captures the privacy of the order of a data sequence (Sec. 4.2) and formalizes the degree of resistance against inference attacks (Sec. 4.3).  $d_{\sigma}$ -privacy allows assigning an arbitrary group,  $G_i$ , to each data owner,  $\mathsf{DO}_i$ ,  $i \in [n]$ . For instance, the groups can represent individuals in the same age bracket, 'friends' on social media, or individuals living in each other's vicinity (as in case of Alice in our example). Recall that the order is informative of the data owner's identity. Intuitively,  $d_{\sigma}$ -privacy protects  $\mathsf{DO}_i$  from inference attacks that arise from knowing the identity of the members of their group  $G_i$  (Sec. 4.3). Additionally, this grouping determines a threshold of learnability – any learning that is order agnostic within a group (disease prevalence in a neighborhood – the data analyst's goal in our example) is utilitarian and allowed; whereas analysis that involves identifying the values of individuals within a group (disease prevalence within specific households – the adversary's goal) is regarded as a privacy threat and protected against. See Fig. 1 for a toy demonstration of how our guarantee allows tuning the granularity at which trends can be learned.  
- Novel shuffle framework. We propose a novel mechanism that shuffles the data systematically and achieves  $d_{\sigma}$ -privacy. This provides a generalized shuffle framework that interpolates between no shuffling (LDP) and uniform random shuffling (shuffle model) in terms of protection against inference attacks and data learnability.

# 2 Related Work

The shuffle model of DP (Bittau et al., 2017a; Cheu et al., 2019; Erlingsson et al., 2019) differs from our scheme as follows. These works (1) study DP benefits of shuffling whereas we study the inferential privacy benefits, and (2) only study uniformly random shuffling where ours generalize this to tunable, non-uniform shuffling (see App. A.15).

A steady line of work has studied inferential privacy (Kasiviswanathan & Smith, 2014; Kifer & Machanavajjhala, 2011; Ghosh & Kleinberg, 2016; Dalenius, 1977; Dwork & Naor, 2010; Tschantz et al., 2020). Our work departs from those in that we focus on local inferential privacy and do so via the new angle of shuffling.

Older works such as  $k$ -anonymity (Sweeney, 2002),  $l$ -diversity Machanavajjhala et al. (2007), Anatomy (Xiao & Tao, 2006) and others (Wong et al., 2010; Tassa et al., 2012; Xue et al., 2012; Choromanski et al., 2013; Doka et al., 2015) have studied the privacy risk of non-sensitive auxiliary information or 'quasi identifiers'. These works (1) focus on the setting of dataset release, whereas we focus on dataset collection, and (2) do not offer each data owner formal inferential guarantees, whereas we do. The De Finetti attack (Kifer, 2009) shows how shuffling schemes are vulnerable to inference attacks that correlate records to recover the original permutation of sensitive attributes. A strict instance of our privacy guarantee can thwart such attacks (at the cost of no utility, App. A.3).

# 3 Background

Notations. Boldface (such as  $\mathbf{x} = \langle x_1, \dots, x_n \rangle$ ) denotes a data sequence (ordered list); normal font (such as  $x_1$ ) denotes individual values and  $\{\cdot\}$  represents a multiset or bag of values.

# 3.1 Local Differential Privacy

The local model consists of a set of data owners and an untrusted data aggregator (analyst); each individual perturbs their data using a LDP algorithm (randomizers) and sends it to the analyst. The LDP guarantee is formally defined as Definition 3.1. [Local Differential Privacy, LDP Warner (1965); Evfimievski et al. (2003); Kasiviswanathan et al. (2008)] A randomized algorithm  $\mathcal{M}:\mathcal{X}\to \mathcal{Y}$  is  $\epsilon$ -locally differentially private (or  $\epsilon$ -LDP), if for any pair of private values  $x,x^{\prime}\in \mathcal{X}$  and any subset of output,

$$
\Pr \left[ \mathcal {M} (x) \in \mathcal {W} \right] \leq e ^ {\epsilon} \cdot \Pr \left[ \mathcal {M} \left(x ^ {\prime}\right) \in \mathcal {W} \right] \tag {1}
$$

The shuffle model is an extension of the local model where the data owners first randomize their inputs. Additionally, an intermediate trusted shuffler applies a uniformly random permutation to all the noisy responses before the analyst

can view them. The anonymity provided by the shuffler requires less noise than the local model for achieving the same privacy.

# 3.2 Mallows Model

A permutation of a set  $S$  is a bijection  $S \mapsto S$ . The set of permutations of  $[n], n \in \mathbb{N}$  forms a symmetric group  $\mathrm{S}_n$ . As a shorthand, we use  $\sigma(\mathbf{x})$  to denote applying permutation  $\sigma \in \mathrm{S}_n$  to a data sequence  $\mathbf{x}$  of length  $n$ . Additionally,  $\sigma(i), i \in [n]$ ,  $\sigma \in \mathrm{S}_n$  denotes the value at index  $i$  in  $\sigma$  and  $\sigma^{-1}$  denotes its inverse. For example, if  $\sigma = (13542)$  and  $\mathbf{x} = \langle 21, 33, 45, 65, 67 \rangle$ , then  $\sigma(\mathbf{x}) = \langle 21, 45, 67, 65, 33 \rangle$ ,  $\sigma(2) = 3$ ,  $\sigma(3) = 5$  and  $\sigma^{-1} = (15243)$ .

Mallows model is a popular probabilistic model for permutations (MALLOWS, 1957). The mode of the distribution is given by the reference permutation  $\sigma_0$  - the probability of a permutation increases as we move 'closer' to  $\sigma_0$  as measured by rank distance metrics, such as the Kendall's tau distance (Def. A.2). The dispersion parameter  $\theta$  controls how fast this increase happens.

Definition 3.2. For a dispersion parameter  $\theta$ , a reference permutation  $\sigma_{o} \in \mathrm{S}_{n}$ , and a rank distance measure  $\mathfrak{d} : \mathrm{S}_{n} \times \mathrm{S}_{n} \mapsto \mathbb{R}$ ,  $\mathbb{P}_{\Theta, \mathfrak{d}}(\sigma : \sigma_{0}) = \frac{1}{\psi(\theta, \mathfrak{d})} e^{-\theta \mathfrak{d}(\sigma, \sigma_{0})}$  is the Mallows model where  $\psi(\theta, \mathfrak{d}) = \sum_{\sigma \in \mathrm{S}_{n}} e^{-\theta \mathfrak{d}(\sigma, \sigma_{0})}$  is a normalization term and  $\sigma \in \mathrm{S}_{n}$ .

# 4 Data Privacy and Shuffling

In this section, we present  $d_{\sigma}$ -privacy and a shuffling mechanism capable of achieving the  $d_{\sigma}$ -privacy guarantee.

![](images/9a0ed3056c80d4f120e47c5bb3b64136056cde7c2335796c0a13059dd11c309f.jpg)  
Figure 2: Trusted shuffler mediates on y

# 4.1 Problem Setting

In our problem setting, we have  $n$  data owners  $\mathsf{DO}_i, i \in [n]$  each

with a private input  $x_{i} \in \mathcal{X}$  (Fig. 2). The data owners first randomize their inputs via a  $\epsilon$ -LDP mechanism to generate  $y_{i} = \mathcal{M}(x_{i})$ . Additionally, just like in the shuffle model, we have a trusted shuffler. It mediates upon the noisy responses  $\mathbf{y} = \langle y_1, \dots, y_n \rangle$  to obtain the final output sequence  $\mathbf{z} = \mathcal{A}(\mathbf{y})$  ( $\mathcal{A}$  corresponds to Alg. 1) which is sent to the untrusted data analyst. The shuffler can be implemented via trusted execution environments (TEE) just like Google's Prochlo. Next, we formally discuss the notion of order and its implications.

Definition 4.1. (Order) The order of a sequence  $\mathbf{x} = \langle x_1, \dots, x_n \rangle$  refers to the indices of its set of values  $\{x_i\}$  and is represented by permutations from  $S_n$ .

When the noisy response sequence  $\mathbf{y} = \langle y_1, \dots, y_n \rangle$  is represented by the identity permutation  $\sigma_I = (12\dots n)$ , the value at index 1 corresponds to  $\mathrm{DO}_1$  and so on. Standard LDP releases the identity permutation w.p. 1. The output of the shuffler,  $\mathbf{z}$ , is some permutation of the sequence  $\mathbf{y}$ , i.e.,

$$
\mathbf {z} = \sigma (\mathbf {y}) = \left\langle y _ {\sigma (1)}, \dots , y _ {\sigma (n)} \right\rangle
$$

where  $\sigma$  is determined via  $\mathcal{A}(\cdot)$ . For example, for  $\sigma = (45231)$ , we have  $\mathbf{z} = \langle y_4, y_5, y_2, y_3, y_1 \rangle$  which means that the value at index 1 ( $\mathsf{DO}_1$ ) now corresponds to that of  $\mathsf{DO}_4$  and so on.

# 4.2 Definition of  $d_{\sigma}$ -privacy

Inferential risk captures the threat of an adversary who infers  $\mathsf{DO}_i$ 's set of other data owners' released  $y_j$ 's. Since we cannot prevent all utility, our aim is to formally limit which data owners can be leveraged. To make this precise, each  $\mathsf{DO}_i$  may choose a corresponding group,

$d_{\sigma}$ -privacy guarantees that  $y_{j}$  values originating from a data owner's group  $G_{i}$  are shuffled together. In doing so, the LDP values corresponding to subsets of  $\mathsf{DO}_i$ 's group  $I \subset G_i$  cannot be reliably identified, and thus cannot be singled out to make inferences about  $\mathsf{DO}_i$ 's  $x_{i}$ . If Alice's group includes her whole neighborhood, LDP data originating from her household cannot be singled out to recover her private  $x_{i}$ .

Any choice of grouping  $\mathcal{G} = \{G_1, G_2, \dots, G_n\}$  can be accommodated under

$d_{\sigma}$ -privacy. Each data owner may choose a group large enough to hide anyone they feel sufficient risk from. We outline two systematic approaches to assigning groups as follows:

- Let  $\mathbf{t} = \langle t_1, \dots, t_n \rangle$ ,  $t_i \in \mathcal{T}$  denote some public auxiliary information about each individual.  $\mathsf{DO}_i$ ’s group,  $G_i$  could consist of all those  $\mathsf{DO}_j$ ’s who are similar to  $\mathsf{DO}_i$  w.r.t. the public auxiliary information  $t_i, t_j$  according to

private  $x_{i}$  using all or a subsuch attacks and maintain util-in inferring  $\mathsf{DO}_i$  's private  $x_{i}$ $G_{i}\subseteq [n]$  , of data owners.

![](images/998b7a4d3ad84f62f6fb86b4d37b5704ea6f098db430b8f2d91a1f83bb943a9e.jpg)  
Figure 3: An example social media connectivity graph  $\mathbf{t}_{e,g}$

some distance measure  $d: \mathcal{T} \times \mathcal{T} \to \mathbb{R}$ . Here, we define 'similar' as being under a threshold  $r \in \mathbb{R}$  such that  $G_i = \{j \in [n] \mid d(t_i, t_j) \leq r\}, \forall i \in [n]$ . For example,  $d(\cdot)$  can be Euclidean distance if  $\mathcal{T}$  corresponds to geographical locations, thwarting inference attacks leveraging one's household or immediate neighbors. If  $\mathcal{T}$  represents a social media connectivity graph,  $d(\cdot)$  can measure the path length between two nodes, thwarting inference attacks using specifically one's close friends. For the example social media connectivity graph depicted in Fig. 3, assuming distance metric path length and  $r = 2$ , the groups are defined as  $G_1 = \{1, 7, 8, 2, 5, 6\}$ ,  $G_2 = \{2, 1, 7, 5, 6, 3\}$  and so on.

- Alternatively, the data owners might opt for a group of a specific size  $r < n$ . Collecting private data from a social media network, we may set  $r = 50$ , where each  $G_{i}$  is encouraged to include the 50 data owners  $\mathrm{DO}_{i}$  interacts with most frequently.

Intuitively,  $d_{\sigma}$ -privacy protects  $\mathsf{DO}_i$  against inference attacks that leverages correlations at a finer granularity than  $G_i$ . In other words, under  $d_{\sigma}$ -privacy, one subset of  $k$  data owners  $\subset G_i$  (e.g. household) is no more useful for targeting  $x_i$  than any other subset of  $k$  data owners  $\subset G_i$  (e.g. some combination of neighbors). This leads to the following key insight for the formal privacy definition.

Key Insight. Formally, our privacy goal is to prevent the leakage of ordinal information from within a group. We achieve this by systematically bounding the dependence of the mechanism's output on the relative ordering (of data values corresponding to the data owners) within each group.

First, we introduce the notion of neighboring permutations.

Definition 4.2. (Neighboring Permutations) Given a group assignment  $\mathcal{G}$ , two permutations  $\sigma, \sigma' \in S_n$  are defined to be neighboring w.r.t. a group  $G_i \in \mathcal{G}$  (denoted as  $\sigma \approx_{G_i} \sigma'$ ) if  $\sigma(j) = \sigma'(j) \forall j \notin G_i$ .

Neighboring permutations differ only in the indices of its corresponding group  $G_{i}$ . For example,  $\sigma = (\underline{1}\underline{2} 45\underline{7}\underline{6}\underline{10}\underline{3}89)$  and  $\sigma' = (\underline{7}3456\underline{2}\underline{1}\underline{10}89)$  are neighboring w.r.t  $G_{1}$  (Fig. 3) since they differ only in  $\sigma(1), \sigma(2), \sigma(5), \sigma(6), \sigma(7)$  and  $\sigma(8)$ . We denote the set of all neighboring permutations as

$$
\mathrm {N} _ {\mathcal {G}} = \left\{\left(\sigma , \sigma^ {\prime}\right) \mid \sigma \approx_ {G _ {i}} \sigma^ {\prime}, \exists G _ {i} \in \mathcal {G} \right\} \tag {2}
$$

Now, we formally define  $d_{\sigma}$ -privacy as follows.

Definition 4.3 ( $d_{\sigma}$ -privacy). For a given group assignment  $\mathcal{G}$  on a set of  $n$  entities and a privacy parameter  $\alpha \in \mathbb{R}_{\geq 0}$ , a randomized mechanism  $\mathcal{A}:\mathcal{Y}^n\mapsto \mathcal{V}$  is  $(\alpha ,\mathcal{G})$ - $d_{\sigma}$  private if for all  $\mathbf{y}\in \mathcal{V}^n$  and neighboring permutations  $\sigma, \sigma^{\prime}\in \mathrm{N}_{\mathcal{G}}$  and any subset of output  $O\subseteq \mathcal{V}$ , we have

$$
\Pr [ \mathcal {A} (\sigma (\mathbf {y})) \in O ] \leq e ^ {\alpha} \cdot \Pr [ \mathcal {A} (\sigma^ {\prime} (\mathbf {y})) \in O ] \tag {3}
$$

$\sigma (\mathbf{y})$  and  $\sigma^{\prime}(\mathbf{y})$  are defined to be neighboring sequences.

$d_{\sigma}$ -privacy states that, for any group  $G_{i}$ , the mechanism is (almost) agnostic of the order of the data within the group. Even after observing the output, an adversary cannot learn about the relative ordering of the data within any group. Thus, two neighboring sequences are indistinguishable to an adversary. An important property of  $d_{\sigma}$ -privacy is that post-processing computations does not degrade privacy. Additionally, when applied multiple times, the privacy guarantee degrades gracefully. Both the properties are analogous to DP and are presented in App. A.4.

Note. Any data sequence \(\mathbf{x} = \langle x_1, \dots, x_n \rangle\) can be viewed as a two-tuple, \(\{\{x\}, \sigma\)\), where \(\{x\}\) denotes the bag of values and \(\sigma \in S_n\) denotes the corresponding indices of the values which represents the order of the data. The \(\epsilon\)-LDP protects the bag of data values, \(\{x\}\), while \(d_{\sigma}\)-privacy protects the order, \(\sigma\). Thus, the two privacy guarantees cater to orthogonal parts of a data sequence (see Thm. 4.2). Also, \(\alpha = \infty (0), r = 0 (n)\) represents the standard LDP (shuffle DP) setting.

# 4.3 Privacy Implications

The group assignment  $\mathcal{G}$  delineates a threshold of learnability which determines the privacy/utility tradeoff as follows.

- Learning allowed (Analyst's goal).  $d_{\sigma}$ -privacy can answer queries that are order agnostic within groups, such as aggregate statistics of a group. In Alice's case, the analyst can estimate the disease prevalence in her neighborhood.  
- Learning disallowed (Adversary's goal). Adversaries cannot identify (noisy) values of individuals within any group. While they may learn the disease prevalence in Alice's neighborhood, they cannot determine the prevalence within her household and use that to recover her value  $x_{i}$ .

To make this precise, we first formalize the privacy implications of the  $d_{\sigma}$  guarantee in the standard Bayesian framework, typically used for studying inferential privacy. Next, we formalize the privacy provided by the combination

of LDP and  $d_{\sigma}$  guarantees by way of a decision theoretic adversary.

Bayesian Adversary. Consider a Bayesian adversary with any prior  $\mathcal{P}$  on the joint distribution of noisy responses,  $\operatorname{Pr}_{\mathcal{P}}[\mathbf{y}]$ , which models their beliefs on the correlation between the participants (such as the correlation between Alice and her households' disease status). Their goal is to infer  $\mathrm{DO}_i$ 's private input  $x_i$ . As with early DP works (Dwork et al., 2006), we consider an informed adversary. Here, the adversary knows (1) the sequence (assignment) of noisy values outside  $G_i$ ,  $\mathbf{y}_{\overline{G}_i}$ , and (2) the (unordered) bag of noisy values in  $G_i$ ,  $\{y_{G_i}\}$ .  $d_{\sigma}$ -privacy bounds the prior-posterior odds gap on  $x_i$  for such as informed adversary as follows:

Theorem 4.1. For a given group assignment  $\mathcal{G}$  on a set of  $n$  data owners, if a shuffling mechanism  $\mathcal{A}:\mathcal{Y}^n\mapsto \mathcal{Y}^n$  is  $(\alpha ,\mathcal{G})$ - $d_{\sigma}$  private, then for each data owner  $DO_{i},i\in [n]$ ,

$$
\max_{\substack{i\in [n]\\ a,b\in \mathcal{X}}}\left|\log \frac{\operatorname*{Pr}_{\mathcal{P}}[x_{i} = a|\mathbf{z},\{y_{G_{i}}\} ,\mathbf{y}_{\overline{G}_{i}}]}{\operatorname*{Pr}_{\mathcal{P}}[x_{i} = b|\mathbf{z},\{y_{G_{i}}\} ,\mathbf{y}_{\overline{G}_{i}}]}\right. - \log \frac{\operatorname*{Pr}_{\mathcal{P}}[x_{i} = a|\{y_{G_{i}}\} ,\mathbf{y}_{\overline{G}_{i}}]}{\operatorname*{Pr}_{\mathcal{P}}[x_{i} = b|\{y_{G_{i}}\} ,\mathbf{y}_{\overline{G}_{i}}]} \Bigg|\leq \alpha
$$

for a prior distribution  $\mathcal{P}$ , where  $\mathbf{z} = \mathcal{A}(\mathbf{y})$  and  $\mathbf{y}_{\overline{G}_i}$  is the noisy sequence for data owners outside  $G_i$ . See App A.5 for the proof and further discussion on the semantic meaning of the above guarantee.

Decision Theoretic Adversary. Here, we analyse the privacy provided by the combination of LDP and  $d_{\sigma}$  guarantees. Consider a decision theoretic adversary who aims to identify the noisy responses,  $\{z_I\}$ , that originated from a specific subset of data owners,  $I \subset G_i$  (such as the members of Alice's household). We denote the adversary by a (possibly randomized) function mapping from the output  $\mathbf{z}$  sequence to a set of  $k$  indices,  $\mathcal{D}_{Adv} : \mathcal{Y}^n \to [n]^k$ , where  $k = |I|$ . These  $k$  indices,  $H \in [n]^k$ , represent the elements of  $\mathbf{z}$  that  $\mathcal{D}_{Adv}$  believes originated from the data owners in  $I$ .  $\mathcal{D}_{Adv}$  wins if  $> k/2$  of the chosen indices indeed originated from  $I$ , i.e.,  $|\sigma(H) \cap I| > k/2$ , where  $z_i = y_{\sigma(i)}$  and  $\sigma(H) = \{\sigma(i) : i \in H\}$ .  $\mathcal{D}_{Adv}$  loses if most of  $H$  did not originate from  $I$ , i.e.,  $|\sigma(H) \cap I| \leq k/2$ . We choose the above adversary because this re-identification is a key step in carrying out inference attacks - in failing to reliably re-identify the noisy values originating from  $I$ , one cannot make inferences on  $x_i$  specifically from the subset  $I \subset G_i$ .

Theorem 4.2. For  $\mathcal{A}(\mathcal{M}(\mathbf{x})) = \mathbf{z}$  where  $\mathcal{M}(\cdot)$  is  $\epsilon$ -LDP and  $\mathcal{A}(\cdot)$  is  $\alpha$ -d $_{\sigma}$  private, we have

$$
\Pr [ \mathcal {D} _ {A d v} \text {l o s e s} ] \geq \left\lfloor \frac {r - k}{k} \right\rfloor e ^ {- (2 k \epsilon + \alpha)} \cdot \Pr [ \mathcal {D} _ {A d v} w i n s ]
$$

for any input subgroup  $I \subset G_i$ ,  $r = |G_i|$  and  $k < r / 2$ .

The adversary's ability to re-identify the  $\{z_I\}$  values comes partially from the bag of values (quantified by  $\epsilon$ ) and partially from the order (quantified by  $\alpha$ ). We highlight two implications of this fact.

- When  $\epsilon$  is small ( $\ll 1$ ), an adversary's ability to re-identify the noisy values  $\{z_I\}$  originating from  $I$  may very well be dominated by  $\alpha$ . For instance, if  $\epsilon = 0.2$  and  $k = 5$ , the adversary's advantage is dominated by  $\alpha$  for any  $\alpha > 2$ . When using LDP alone (no shuffling),  $\alpha = \infty$  and the adversary can exactly recover which values came from Alice's household. As such, even a moderate  $\alpha$  value (obtained via  $d_{\sigma}$ -privacy) significantly reduces the ability to re-identify the values.  
- When the loss is dominated by  $\epsilon$  ( $2k\epsilon \gg \alpha$ ), the above expression allows us to disentangle the source of privacy loss. In this regime, adversaries get most of their advantage from the bag of values released, not from the order of the release. That is, even if  $\alpha = 0$  (uniform random shuffling), participants still suffer a large risk of re-identification simply due to the noisy values being reported. Thus, no shuffling mechanism can prevent re-identification in this regime.

Discussion. In spirit, DP does not guarantee protection against recovering  $\mathsf{DO}_i$ 's private  $x_i$  value. It guarantees that -- had a user not participated (or equivalently submitted a false value  $x_i'$ ) -- the adversary would have about the same ability to learn their true value, potentially from the responses of other data owners. In other words, the choice to participate is unlikely to be responsible for the disclosure of  $x_i$ . Similarly,  $d_{\sigma}$ -privacy does not prevent disclosure of  $x_i$ . By requiring indistinguishability of neighboring permutations, it guarantees that -- had the data owners of any group  $G_i$  completely swapped identities -- the adversary would have about the same ability to learn  $x_i$ . So most likely, Alice's household is not uniquely responsible for a disclosure of her  $x_i$ : had her household swapped identities with any of her neighbors, the adversary would probably draw the same conclusion on  $x_i$ . Or, as detailed in Thm.4.2, an adversary cannot reliably resolve which  $\{z\}$  values originated from Alice's household, so they cannot draw conclusions based on her household's responses. In a nutshell,

- Inference attacks can recover a data owner  $\mathsf{DO}_i$ 's private data  $x_i$  from the responses of other data owners. The order of the data acts as the proxy for the data owner's identity which can aid an adversary in correlating the subset of other data owners who correlate with  $\mathsf{DO}_i$  (required to make a reliable inference of  $x_i$ ).

- DP alleviates concerns that  $\mathsf{DO}_i$ 's choice to share data  $(y_i)$  will result in disclosure of  $x_i$ , and  $d_{\sigma}$ -privacy alleviates concerns that  $\mathsf{DO}_i$ 's group's  $(G_i)$  choice to share their identity will result in disclosure of  $x_i$ .

# 4.4  $d_{\sigma}$ -private Shuffling Mechanism

We now describe our novel shuffling mechanism that can achieve  $d_{\sigma}$ -privacy. In a nutshell, our mechanism samples a permutation from a suitable Mallows model and shuffles the data sequence accordingly. We can characterize the  $d_{\sigma}$ -privacy guarantee of our mechanism in the same way as that of the DP guarantee of classic mechanisms (Dwork & Roth, 2014) – with variance and sensitivity. Intuitively, a larger dispersion parameter  $\theta \in \mathbb{R}$  (Def. 3.2) reduces randomness over permutations, increasing utility and increasing (worsening) the privacy parameter  $\alpha$ . The maximum value of  $\theta$  for a given  $\alpha$  guarantee depends on the sensitivity of the rank distance measure  $\delta(\cdot)$  over all neighboring permutations  $N_{\mathcal{G}}$ . Formally, we define the sensitivity as

$$
\Delta (\sigma_ {0}: \mathfrak {s}, \mathcal {G}) = \max  _ {(\sigma , \sigma^ {\prime}) \in N _ {\mathcal {G}}} | \mathfrak {s} (\sigma_ {0} \sigma , \sigma_ {0}) - \mathfrak {s} (\sigma_ {0} \sigma^ {\prime}, \sigma_ {0}) |,
$$

the maximum change in distance  $\mathfrak{d}(\cdot)$  from the reference permutation  $\sigma_0$  for any pair of neighboring permutations  $(\sigma, \sigma') \in N_{\mathcal{G}}$  permuted by  $\sigma_0$ . The privacy parameter of the mechanism is then proportional to its sensitivity  $\alpha = \theta \cdot \Delta(\sigma_0 : \mathfrak{d}, \mathcal{G})$ .

Given  $\mathcal{G}$  and a reference permutation  $\sigma_0$ , the sensitivity of a rank distance measure  $\mathfrak{d}(\cdot)$  depends on the width,  $\omega_{\mathcal{G}}^{\sigma}$ , which measures how 'spread apart' the members of any group of  $\mathcal{G}$  are in  $\sigma_0$ :

$$
\begin{array}{l} \omega_ {G _ {i}} ^ {\sigma} = \max _ {(j, k) \in G _ {i} \times G _ {i}} \left| \sigma^ {- 1} (j) - \sigma^ {- 1} (k) \right|, i \in [ n ]; \\ \omega_{\mathcal{G}}^{\sigma} = \max_{G_{i}\in \mathcal{G}}\omega_{G_{i}}^{\sigma} \\ \end{array}
$$

Algorithm 1:  $d_{\sigma}$ -private Shuffling Mech.

Input: LDP sequence  $\mathbf{y} = \langle y_1, \dots, y_n \rangle$ ;

Public aux. info.  $\mathbf{t} = \langle t_1,\dots t_n\rangle$

Dist. threshold  $r$ ; Priv. param.  $\alpha$ ;

Output: z - Shuffled output sequence;

1  $\mathcal{G} =$  ComputeGroupAssignment  $(\mathbf{t},r)$  
2 Construct graph  $\mathbb{G}$  with

a) vertices  $V = \{1,2,\dots ,n\}$  
b) edges  $E = \{(i,j):j\in G_i,G_i\in \mathcal{G}\}$

3 root = arg max $_{i \in [n]}$  |G_i|;  
4  $\sigma_0 = \mathsf{BFS}(\mathbb{G},\mathsf{root})$  
5  $\Delta =$  ComputeSensitivity  $(\sigma_0,\mathcal{G})$  
6  $\theta = \alpha /\Delta$  
7  $\hat{\sigma}\sim \mathbb{P}_{\theta ,\pmb{\delta}}(\sigma_0)$  
8  $\sigma^{*} = \sigma_{0}^{-1}\hat{\sigma};$  
9  $\mathbf{z} = \langle y_{\sigma^{*}(1)},\dots y_{\sigma^{*}(n)}\rangle$  
10 Return z;

For example, for  $\sigma = (13786452910)$  and  $G_{1} = \{1,7,8,2,5,6\}$ ,  $\omega_{G_1}^{\sigma} = |\sigma^{-1}(1) - \sigma^{-1}(2)| = 7$ . The sensitivity is an increasing function of the width. For instance, for Kendall's  $\tau$  distance  $\mathfrak{d}_{\tau}(\cdot)$  we have  $\Delta (\sigma_0:\mathfrak{d}_\tau ,\mathcal{G}) = \omega_{\mathcal{G}}^{\sigma_0}(\omega_{\mathcal{G}}^{\sigma_0} + 1) / 2$ . If a reference permutation clusters the members of each group closely together (low width), then the groups are more likely to permute within themselves. This has two benefits. First, for the same  $\theta$  ( $\theta$  is an indicator of utility as it determines the dispersion of the sampled permutation), a lower value of width gives lower  $\alpha$  (better privacy). Second, if a group is likely to shuffle within itself, it will have better  $(\eta ,\delta)$ -preservation - a novel utility metric, we propose, for a shuffling mechanism. Intuitively, a mechanism is  $(\eta ,\delta)$ -preserving w.r.t a subset of indices  $S\subset [n]$  if at least  $\eta \%$  of its indices are shuffled within itself with probability  $(1 - \delta)$ . The rationale behind this metric is that it captures the utility of the learning allowed by  $d_{\sigma}$ -privacy - if  $S$  is equal to some group  $G\in \mathcal{G}$ , high  $(\eta ,\delta)$ -preservation allows overall statistics of  $G$  to be captured since  $\eta \%$  of the correct data values remain preserved. We present the formal discussion in App. A.7.

Unfortunately, minimizing  $\omega_{\mathcal{G}}^{\sigma}$  is an NP-hard problem (Thm. A.3 in App. A.9). Instead, we estimate the optimal  $\sigma_0$  using the following heuristic approach based on a graph breadth first search.

Algorithm Description. Alg. 1 above proceeds as follows. We first compute the group assignment,  $\mathcal{G}$ , based on the public auxiliary information and desired threshold  $r$  following discussion in Sec. 4.2 (Step 1). Then we construct  $\sigma_0$  with a breadth first search (BFS) graph traversal.

We translate  $\mathcal{G}$  into an undirected graph  $(V,E)$ , where the vertices are indices  $V = [n]$  and two indices  $i,j$  are connected by an edge if they are both in some group (Step 2). Next,  $\sigma_0$  is computed via a breadth first search traversal (Step 4) - if the  $k$ -th node in the traversal is  $i$ , then  $\sigma_0(k) = i$ . The rationale is that neighbors of  $i$  (members of  $G_i$ ) would be traversed in close succession. Hence, a neighboring node  $j$  is likely to be traversed at some step  $h$  near  $k$  which means  $|\sigma_0^{-1}(i) - \sigma_0^{-1}(j)| = |h - k|$  would be small (resulting in low width). Additionally, starting from the node with the highest degree (Steps 3-4) which corresponds to the largest group in  $\mathcal{G}$  (lower bound for  $\omega_{\mathcal{G}}^{\sigma}$  for any  $\sigma$ ) helps to curtail the maximum width in  $\sigma_0$ .

This is followed by the computation of the dispersion parameter,  $\theta$ , for our Mallows model (Steps 5-6). Next, we sample a permutation from the Mallows model (Step 7)  $\hat{\sigma} \sim \mathbb{P}_{\theta}(\sigma : \sigma_0)$  and we apply the inverse reference permutation to it,

$\sigma^{*} = \sigma_{0}^{-1}\hat{\sigma}$  to obtain the desired permutation for shuffling. Recall that  $\hat{\sigma}$  is (most likely) close to  $\sigma_0$ , which is unrelated to the original order of the data.  $\sigma_0^{-1}$  therefore brings  $\sigma^*$  back to a shuffled version of the original sequence (identity permutation  $\sigma_I$ ). Note that since Alg. 1 is publicly known, the adversary/analyst knows  $\sigma_0$ . Hence, even in the absence of this step from our algorithm, the adversary/analyst could perform this anyway. Finally, we permute  $\mathbf{y}$  according to  $\sigma^{*}$  and output the result  $\mathbf{z} = \hat{\sigma} (\mathbf{y})$  (Steps 9-10).

Theorem 4.3. Alg. 1 is  $(\alpha, \mathcal{G})$ - $d_{\sigma}$  private where  $\alpha = \theta \cdot \Delta(\sigma_0: \mathfrak{d}, \mathcal{G})$ .

The proof is in App. A.11. Note that Alg. 1 provides the same level of privacy  $(\alpha)$  for any two group assignment  $\mathcal{G},\mathcal{G}^{\prime}$  as long as they have the same sensitivity, i.e.,  $\Delta (\sigma_0:\mathfrak{s}_\tau ,\mathcal{G}) = \Delta (\sigma_0:\mathfrak{s}_\tau ,\mathcal{G}^{\prime})$  . This leads to the following theorem which generalizes the privacy guarantee for any group assignment.

Theorem 4.4. Alg. 1 satisfies  $(\alpha', \mathcal{G}')$ - $d_{\sigma}$  privacy for any group assignment  $\mathcal{G}'$  with  $\alpha' = \alpha \frac{\Delta(\sigma_0: \mathfrak{D}, \mathcal{G}')}{\Delta(\sigma_0: \mathfrak{D}, \mathcal{G})}$  (proof in App. A.12.)

Note. Producing  $\sigma^{*}$  is completely data (y) independent. It only requires access to the public auxiliary information t. Hence, Steps 1 - 6 can be performed in a pre-processing phase and do not contribute to the actual running time. See App. A.10 for an illustration of Alg. 1 and runtime analysis.

# 5 Evaluation

![](images/aa1385cf3bf06fe9ca1b81c8c2ed5309f9d1fe2785eec22033db4a50de413e58.jpg)  
(a) PUDF: Attack

![](images/6e75b901907f0a3e9470c6ab3e6c24ea8b110171695614e982032c9de66ae360.jpg)  
Figure 4: Our scheme interpolates between standard LDP (orange line) and uniform shuffling (blue line) in both privacy and data learnability. All plots increase group size along x-axis (except (d)). (a)  $\rightarrow$  (b): The fraction of participants vulnerable to an inferential attack. (c)  $\rightarrow$  (d): The accuracy of a calibration model trained on z predicting the distribution of LDP outputs at any point  $t\in \mathcal{T}$ , such as the distribution of medical insurance types used specifically in the Houston area (not possible when uniformly shuffling across Texas).  
(b) Twitch: Attack

![](images/7279f45be1a42b5918165561fba5316fee18b2236e802aef661eba4d11e3c34a.jpg)  
(c) PUDF: Learnability

![](images/78d2ccc1e73bbd2b8ccc18c98957d07d75ed36ecb30ba12c0f5df57905e16aef.jpg)  
(d) Twitch: Learnability

The previous sections describe how our shuffling framework interpolates between standard LDP and uniform random shuffling. We now experimentally evaluate this asking the following two questions -

Q1. Does the Alg. 1 mechanism protect against realistic inference attacks?  
Q2. How well can Alg. 1 tune a model's ability to learn trends within the shuffled data, i.e., tune data learnability?

We evaluate on four datasets. We are not aware of any prior work that provides comparable local inferential privacy. Hence, we baseline our mechanism with the two extremes: standard LDP and uniform random shuffling. For concreteness, we detail our procedure with the PUDF dataset (PUD) (license), which comprises  $n \approx 29k$  psychiatric patient records from Texas. Each data owner's sensitive value  $x_{i}$  is their medical payment method, which is reflective of socioeconomic class (such as medicaid or charity). Public auxiliary information  $t \in \mathcal{T}$  is the hospital's geolocation. Such information is used for understanding how payment methods (and payment amounts) vary from town to town for insurances in practice (Eric Lopez, 2020). Uniform shuffling across Texas precludes such analyses. Standard LDP risks inference attacks, since patients attending hospitals in the same neighborhood have similar socioeconomic standing and use similar payment methods, allowing an adversary to correlate their noisy  $y_{i}$ 's. To trade these off, we apply Alg. 1 with  $d(\cdot)$  being distance (km) between hospitals,  $\alpha = 4$  and Kendall's  $\tau$  rank distance measure for permutations.

Our inference attack predicts  $\mathsf{DO}_i$ 's  $x_i$  by taking a majority vote of the  $z_j$  values of the 25 data owners within  $r^*$  of  $t_i$  and who are most similar to  $\mathsf{DO}_i$  w.r.t some additional privileged auxiliary information  $t_j^p \in \mathcal{T}_p$ . For PUDF, this includes the 25 data owners who attended hospitals that are within  $r^*$  km of  $\mathsf{DO}_i$ 's hospital, and are most similar in payment amount  $t_j^p$ . Using an  $\epsilon = 2.5$  randomized response mechanism, we resample the LDP sequence y 50 times, and apply Alg. 1's chosen permutation to each, producing 50 z's. We then mount the majority vote attack on each  $x_i$  for each z. If the attack on a given  $x_i$  is successful across  $\geq 90\%$  of these LDP trials, we mark that data owner as vulnerable – although they randomize with LDP, there is a  $\geq 90\%$  chance that a simple inference attack can recover their true value. We record the fraction of vulnerable data owners as  $\rho$ . We report 1-standard deviation error bars over 10 trials.

Additionally, we evaluate data learnability - how well the underlying statistics of the dataset are preserved across  $\mathcal{T}$ . For  $PUDF$ , this means training a model on the shuffled  $\mathbf{z}$  to predict the distribution of payment methods used near, for instance,  $t_i =$  Houston for  $\mathsf{DO}_i$ . For this, we train a calibrated model,  $\mathsf{Cal}:\mathcal{T}\to \mathcal{D}_x$ , on the shuffled outputs where  $\mathcal{D}_x$  is the set of all distributions on the domain of sensitive attributes  $\mathcal{X}$ . We implement  $\mathsf{Cal}$  as a gradient boosted decision tree (GBDT) model (Friedman, 2001) calibrated with Platt scaling (Niculescu-Mizil & Caruana, 2005). For each location  $t_i$ , we treat the empirical distribution of  $x_{i}$  values within  $r^*$  as the ground truth distribution at  $t_i$ , denoted by  $\mathcal{E}(t_i)\in \mathcal{D}_x$ . Then, for each  $t_i$ , we measure the Total Variation error between the predicted and ground truth distributions TV  $(\mathcal{E}(t_i),\mathsf{Ca}\mathsf{l}_r(t_i))$ . We then report  $\lambda (r)$  - the average TV error for distributions predicted at each  $t_i\in \mathbf{t}$  normalized by the TV error of naively guessing the uniform distribution at each  $t_i$ . With standard LDP, this task can be performed relatively well at the risk of inference attacks. With uniformly shuffled data, it is impossible to make geographically localized predictions unless the distribution of payment methods is identical in every Texas locale.

We additionally perform the above experiments on the following three datasets

- Twitch (Rozemberczki et al., 2019). This dataset, gathered from the Twitch social media platform, includes a graph of  $\approx 9K$  edges (mutual friendships) along with node features. The user's history of explicit language is private  $\mathcal{X} = \{0,1\}$ .  $\mathcal{T}$  is a user's mutual friendships, i.e.  $t_i$  is the  $i$ 'th row of the graph's adjacency matrix. We do not have any  $\mathcal{T}_P$  here and select the 25 neighbors randomly.  
- Syn. This is a synthetic dataset of size  $20K$  which can be classified at three granularities - 8-way, 4-way and 2-way (Fig. 1a shows a scaled down version of the dataset). The eight color labels are private  $\mathcal{X} = [8]$ ; the 2D-positions are public  $\mathcal{T} = \mathbb{R}^2$ . For learnability, we measure the accuracy of 8-way, 4-way and 2-way GBDT models trained on  $\mathbf{z}$  on an equal sized test set at each  $r$ .  
- Adult (Dua & Graff, 2017). This dataset is derived from the 1994 Census and has  $\approx 33\mathrm{K}$  records. Whether  $\mathsf{DO}_i$  's annual income is  $\geq 50k$  is considered private,  $\mathcal{X} = \{\geq 50k, < 50k\}$ .  $\mathcal{T} = [17,90]$  is age and  $\mathcal{T}_{P}$  is the individual's marriage status. Due to lack of space figures are in App. A.14.2.

# 5.1 Experimental Results

Q1. Our formal guarantee on the inferential privacy loss (Thm. 4.1) is described w.r.t to a 'strong' adversary (with access to  $\{y_{G_i}\}, \mathbf{y}_{\overline{G}_i}$ ). Here, we test how well does our proposed scheme (Alg. 1) protect against inference attacks on real-world datasets without any such assumptions. Additionally, to make our attack more realistic, the adversary has access to extra privileged auxiliary information  $\mathcal{T}_P$  which is not used by Alg. 10. Fig.  $4\mathrm{a} \rightarrow 4\mathrm{b}$  show that our scheme significantly reduces the attack efficacy. For instance,  $\rho$  is reduced by  $2.7X$  at the attack distance threshold  $r^*$  for PUDF.

Additionally,  $\rho$  for our scheme varies from that of  $\mathsf{LDP}^4$  (minimum privacy) to uniform shuffle (maximum privacy) with increasing  $r$  (equivalently group size as in Fig. 4b) thereby spanning the entire privacy spectrum. As expected,  $\rho$  decreases with decreasing privacy parameter  $\alpha$  (Fig. 8b).

Q2. Fig.4c  $\rightarrow$  4d show that  $\lambda$  varies from that of LDP (maximum learnability) to that of uniform shuffle (minimum learnability) with increasing  $r$  (equivalently, group size), thereby providing tunability. Interestingly, for Adult our scheme reduces  $\rho$  by  $1.7X$  at the same  $\lambda$  as that of LDP for  $r = 1$  (Fig. 8c). Fig. 5 shows that the distance threshold  $r$  defines the granularity at which the data can

be classified. LDP allows 8-way classification while uniform shuffling allows none. The granularity of classification can be tuned by our scheme  $-r_8$ ,  $r_4$  and  $r_2$  mark the thresholds for 8-way, 4-way and 2-way classifications, respectively.

![](images/026b5f96cc995625fc6521e89c6252e98a60579da8e981932926fb74437e4845.jpg)  
Figure 5: Syn: Learnability

# 6 Conclusion

We have proposed a new privacy definition,  $d_{\sigma}$ -privacy that casts new light on the inferential privacy benefits of shuffling and a novel shuffling mechanism to achieve the same.

# References

Hospital discharge data public use data file. https://www.dshs.state.tx.us/THCIC/Hospitals/Download.shtm.  
Derangement. https://en.wikipedia.org/wiki/Derangement.  
Vazacopoulos Balas, Simonetti. Job shop scheduling with setup times, deadlines and precedence constraints. J Sched, 11:253-262, 2008. URL https://doi.org/10.1007/s10951-008-0067-7.  
Victor Balcer and Albert Cheu. Separating local shuffled differential privacy via histograms. In ITC, 2020.  
Borja Balle, James Bell, Adrià Gasón, and Kobbi Nissim. The privacy blanket of the shuffle model. In Alexandra Boldyreva and Daniele Micciancio (eds.), Advances in Cryptology - CRYPTO 2019, pp. 638-667, Cham, 2019. Springer International Publishing. ISBN 978-3-030-26951-7.  
R. Bassily, A. Groce, J. Katz, and A. Smith. Coupled-worlds privacy: Exploiting adversarial uncertainty in statistical data privacy. In 2013 IEEE 54th Annual Symposium on Foundations of Computer Science, pp. 439-448, 2013. doi:10.1109/FOCS.2013.54.  
Raghav Bhaskar, Abhishek Bhowmick, Vipul Goyal, Srivatsan Laxman, and Abhradeep Thakurta. Noiseless database privacy. In Dong Hoon Lee and Xiaoyun Wang (eds.), Advances in Cryptology - ASIACRPT 2011, pp. 215-232, Berlin, Heidelberg, 2011. Springer Berlin Heidelberg. ISBN 978-3-642-25385-0.  
Andrea Bittau, Ulfar Erlingsson, Petros Maniatis, Ilya Mironov, Ananth Raghunathan, David Lie, Mitch Rudominer, Ushasree Kode, Julien Tinnes, and Bernhard Seefeld. Prochlo: Strong privacy for analytics in the crowd. In Proceedings of the 26th Symposium on Operating Systems Principles, SOSP '17, pp. 441-459, New York, NY, USA, 2017a. Association for Computing Machinery. ISBN 9781450350853. doi:10.1145/3132747.3132769. URL https://doi.org/10.1145/3132747.3132769.  
Andrea Bittau, Ulfar Erlingsson, Petros Maniatis, Ilya Mironov, Ananth Raghunathan, David Lie, Mitch Rudominer, Ushasree Kode, Julien Tinnes, and Bernhard Seefeld. Prochlo: Strong privacy for analytics in the crowd. In Proceedings of the 26th Symposium on Operating Systems Principles, SOSP '17, pp. 441-459, New York, NY, USA, 2017b. ACM. ISBN 978-1-4503-5085-3. doi:10.1145/3132747.3132769. URL http://doi.acm.org/10.1145/3132747.3132769.  
Rui Chen, Benjamin C. Fung, Philip S. Yu, and Bipin C. Desai. Correlated network data publication via differential privacy. The VLDB Journal, 23(4):653-676, August 2014. ISSN 1066-8888. doi:10.1007/s00778-013-0344-8. URL https://doi.org/10.1007/s00778-013-0344-8.  
Albert Cheu, Adam Smith, Jonathan Ullman, David Zeber, and Maxim Zhilyaev. Distributed differential privacy via shuffling. In Yuval Ishai and Vincent Rijmen (eds.), Advances in Cryptology - EUROCRYPT 2019, pp. 375-403, Cham, 2019. Springer International Publishing. ISBN 978-3-030-17653-2.  
Krzysztof M Choromanski, Tony Jebara, and Kui Tang. Adaptive anonymity via  $b$ -matching. Advances in Neural Information Processing Systems, 26:3192-3200, 2013.  
Tore Dalenius. Towards a methodology for statistical disclosure control. Statistik Tidskrift, 15:429-444, 1977.  
Bolin Ding, Janardhan Kulkarni, and Sergey Yekhanin. Collecting telemetry data privately. In I. Guyon, U. V. Luxburg, S. Bengio, H. Wallach, R. Fergus, S. Vishwanathan, and R. Garnett (eds.), Advances in Neural Information Processing Systems 30, pp. 3571-3580. Curran Associates, Inc., 2017. URL http://papers.nips.cc/paper/6948-collecting-telemetry-data-privately.pdf.  
Jean-Paul Doignon, Aleksandar Pekeč, and Michel Regenwetter. The repeated insertion model for rankings: Missing link between two subset choice models. Psychometrika, 69(1):33-54, March 2004. ISSN 1860-0980. doi:10.1007/BF02295838. URL https://doi.org/10.1007/BF02295838.  
Katerina Doka, Mingqiang Xue, Dimitrios Tsoumakos, and Panagiotis Karras. k-anonymization by freeform generalization. In Proceedings of the 10th ACM Symposium on Information, Computer and Communications Security, pp. 519-530, 2015.  
Dheeru Dua and Casey Graff. UCI machine learning repository, 2017. URL http://archive.ics.uci.edu/ml.  
Cynthia Dwork and Moni Naor. On the difficulties of disclosure prevention in statistical databases or the case for differential privacy. Journal of Privacy and Confidentiality, 2: 93-107, January 2010. URL https://www.microsoft.com/en-us/research/publication/on-the-difficulties-of-disclosure-prevention-in-statistical-databases-or-the-case-for-differential-p  
Cynthia Dwork and Aaron Roth. The algorithmic foundations of differential privacy. Found. Trends Theor. Comput. Sci., pp. 211-407, August 2014. ISSN 1551-305X.

Cynthia Dwork, Frank McSherry, Kobbi Nissim, and Adam Smith. Calibrating Noise to Sensitivity in Private Data Analysis, volume 3876. March 2006. ISBN 978-3-540-32731-8. URL https://www.microsoft.com/en-us/research/publication/calibrating-noise-to-sensitivity-in-private-data-analysis/.  
Gary Claxton Eric Lopez. Comparing private payer and medicare payment rates for select inpatient hospital services. Kaiser Family Foundation, Jul 2020.  
Ulfar Erlingsson, Vasily Pihur, and Aleksandra Korolova. Rappor: Randomized aggregatable privacy-preserving ordinal response. In CCS, 2014.  
Ulfar Erlingsson, Vitaly Feldman, Ilya Mironov, Ananth Raghunathan, Kunal Talwar, and Abhradeep Thakurta. Amplification by shuffling: From local to central differential privacy via anonymity. In Proceedings of the Thirtieth Annual ACM-SIAM Symposium on Discrete Algorithms, SODA '19, pp. 2468-2479, USA, 2019. Society for Industrial and Applied Mathematics.  
Alexandre Evfimievski, Johannes Gehrke, and Ramakrishnan Srikant. Limiting privacy breaches in privacy preserving data mining. In Proceedings of the Twenty-second ACM SIGMOD-SIGACT-SIGART Symposium on Principles of Database Systems, PODS '03, pp. 211-222, New York, NY, USA, 2003. ACM. ISBN 1-58113-670-6. doi:10.1145/773153.773174. URL http://doi.acm.org/10.1145/773153.773174.  
Giulia Fanti, Vasyl Pihur, and Ülfar Erlingsson. Building a rappor with the unknown: Privacy-preserving learning of associations and data dictionaries, 2015.  
Vitaly Feldman, Audra McMillan, and Kunal Talwar. Hiding among the clones: A simple and nearly optimal analysis of privacy amplification by shuffling, 2020.  
Jerome H Friedman. Greedy function approximation: a gradient boosting machine. Annals of statistics, pp. 1189-1232, 2001.  
Johannes Gehrke, Edward Lui, and Rafael Pass. Towards privacy for social networks: A zero-knowledge based definition of privacy. In Proceedings of the 8th Conference on Theory of Cryptography, TCC'11, pp. 432-449, Berlin, Heidelberg, 2011. Springer-Verlag. ISBN 9783642195709.  
Johannes Gehrke, Michael Hay, Edward Lui, and Rafael Pass. Crowd-blending privacy. In Reihaneh Safavi-Naini and Ran Canetti (eds.), Advances in Cryptology - CRYPTO 2012, pp. 479-496, Berlin, Heidelberg, 2012. Springer Berlin Heidelberg. ISBN 978-3-642-32009-5.  
Joseph Geumlek and Kamalika Chaudhuri. Profile-based privacy for locally private computations. In IEEE International Symposium on Information Theory, ISIT 2019, Paris, France, July 7-12, 2019, pp. 537-541. IEEE, 2019. doi:10.1109/ISIT.2019.8849549. URL https://doi.org/10.1109/ISIT.2019.8849549.  
Arpita Ghosh and Robert Kleinberg. Inferential privacy guarantees for differentially private mechanisms. CoRR, abs/1603.01508, 2016. URL http://arxiv.org/abs/1603.01508.  
Andy Greenberg. Apple's 'differential privacy' is about collecting your data—but not your data. Wired, Jun 13 2016.  
Krzysztof Grining and Marek Klonowski. Towards extending noiseless privacy: Dependent data and more practical approach. In Proceedings of the 2017 ACM on Asia Conference on Computer and Communications Security, ASIA CCS '17, pp. 546-560, New York, NY, USA, 2017. Association for Computing Machinery. ISBN 9781450349444. doi:10.1145/3052973.3052992. URL https://doi.org/10.1145/3052973.3052992.  
Xi He, Ashwin Machanavajhala, and Bolin Ding. Blowfish privacy: Tuning privacy-utility trade-offs using policies. In Proceedings of the 2014 ACM SIGMOD International Conference on Management of Data, SIGMOD '14, pp. 1447-1458, New York, NY, USA, 2014. Association for Computing Machinery. ISBN 9781450323765. doi:10.1145/2588555.2588581. URL https://doi.org/10.1145/2588555.2588581.  
S. Kasiviswanathan and A. Smith. On the 'semantics' of differential privacy: A bayesian formulation. J. Priv. Confidentiality, 6, 2014.  
S. P. Kasiviswanathan, H. K. Lee, K. Nissim, S. Raskhodnikova, and A. Smith. What can we learn privately? In 2008 49th Annual IEEE Symposium on Foundations of Computer Science, pp. 531-540, 2008. doi:10.1109/FOCS.2008.27.  
Yusuke Kawamoto and Takao Murakami. Differentially private obfuscation mechanisms for hiding probability distributions. CoRR, abs/1812.00939, 2018. URL http://arxiv.org/abs/1812.00939.  
Daniel Kifer. Attacks on privacy and deFinetti's theorem. In Proceedings of the 2009 ACM SIGMOD International Conference on Management of data, SIGMOD '09, pp. 127-138, Providence, Rhode Island, USA, June 2009. Association for Computing Machinery. ISBN 978-1-60558-551-2. doi:10.1145/1559845.1559861. URL https://doi.org/10.1145/1559845.1559861.

Daniel Kifer and Ashwin Machanavajjhala. No free lunch in data privacy. In Proceedings of the 2011 ACM SIGMOD International Conference on Management of Data, SIGMOD '11, pp. 193-204, New York, NY, USA, 2011. Association for Computing Machinery. ISBN 9781450306614. doi:10.1145/1989323.1989345. URL https://doi.org/10.1145/1989323.1989345.  
Daniel Kifer and Ashwin Machanavajjhala. Pufferfish: A framework for mathematical privacy definitions. ACM Trans. Database Syst., 39(1), January 2014. ISSN 0362-5915. doi:10.1145/2514689. URL https://doi.org/10.1145/2514689.  
Rachel La Corte. Supreme court: State employee birthdates are public record. https://apnews.com/article/c1ff652f271947b2884dfe1216a11bc2/, 2019.  
Katrina Ligett, Charlotte Peale, and Omer Reingold. Bounded-Leakage Differential Privacy. In Aaron Roth (ed.), 1st Symposium on Foundations of Responsible Computing (FORC 2020), volume 156 of Leibniz International Proceedings in Informatics (LIPics), pp. 10:1-10:20, Dagstuhl, Germany, 2020. Schloss Dagstuhl-Leibniz-Zentrum für Informatik. ISBN 978-3-95977-142-9. doi:10.4230/LIPics.FORC.2020.10. URL https://drops.dagstuhl.de/opus/volltexte/2020/12026.  
Changchang Liu, Supriyo Chakraborty, and Prateek Mittal. Dependence makes you vulnerable: Differential privacy under dependent tuples. In NDSS. The Internet Society, 2016. URL http://dblp.uni-trier.de/db/conf/ ndss/ndss2016.html#LiuMC16.  
Ashwin Machanavajhala, Daniel Kifer, Johannes Gehrke, and Muthuramakrishnan Venkitasubramaniam. L-diversity: Privacy beyond k-anonymity. ACM Transactions on Knowledge Discovery from Data, 1(1):3-es, March 2007. ISSN 1556-4681. doi:10.1145/1217299.1217302. URL https://doi.org/10.1145/1217299.1217302.  
C. L. MALLOWS. NON-NULL RANKING MODELS. I. Biometrika, 44(1-2):114-130, 06 1957. ISSN 0006-3444. doi:10.1093/biomet/44.1-2.114. URL https://doi.org/10.1093/biomet/44.1-2.114.  
Alexandru Niculescu-Mizil and Rich Caruana. Predicting good probabilities with supervised learning. In Proceedings of the 22nd international conference on Machine learning, pp. 625-632, 2005.  
Benedek Rozemberczki, Carl Allen, and Rik Sarkar. Multi-scale attributed node embedding. arXiv preprint arXiv:1909.13021, 2019. URL http://snap.stanford.edu/data/twitch-social-networks.html.  
Shuang Song, Yizhen Wang, and Kamalika Chaudhuri. Pufferfish privacy mechanisms for correlated data. In Proceedings of the 2017 ACM International Conference on Management of Data, SIGMOD '17, pp. 1291-1306, New York, NY, USA, 2017. Association for Computing Machinery. ISBN 9781450341974. doi:10.1145/3035918.3064025. URL https://doi.org/10.1145/3035918.3064025.  
Latanya Sweeney. Achieving k-anonymity privacy protection using generalization and suppression. International Journal of Uncertainty, Fuzziness and Knowledge-Based Systems, 10(5):571-588, October 2002. ISSN 0218-4885. doi:10.1142/S021848850200165X. URL https://doi.org/10.1142/S021848850200165X.  
Tamir Tassa, Arnon Mazza, and Aristides Gionis. k-concealment: An alternative model of k-type anonymity. Trans. Data Priv., 5(1):189-222, 2012.  
M. C. Tschantz, S. Sen, and A. Datta. Sok: Differential privacy as a causal property. In 2020 IEEE Symposium on Security and Privacy (SP), pp. 354-371, 2020. doi:10.1109/SP40000.2020.00012.  
Stanley L Warner. Randomized response: A survey technique for eliminating evasive answer bias. Journal of the American Statistical Association, 60 60, no. 309:63-69, 1965.  
Wai Kit Wong, Nikos Mamoulis, and David Wai Lok Cheung. Non-homogeneous generalization in privacy preserving data publishing. In Proceedings of the 2010 ACM SIGMOD International Conference on Management of data, pp. 747-758, 2010.  
Xiaokui Xiao and Yufei Tao. Anatomy: Privacy and Correlation Preserving Publication. January 2006.  
Mingqiang Xue, Panagiotis Karras, Chedy Raissi, Jaideep Vaidya, and Kian-Lee Tan. Anonymizing set-valued data by nonreciprocal recoding. In Proceedings of the 18th ACM SIGKDD international conference on Knowledge discovery and data mining, pp. 1050-1058, 2012.  
Bin Yang, Issei Sato, and Hiroshi Nakagawa. Bayesian differential privacy on correlated data. In Proceedings of the 2015 ACM SIGMOD International Conference on Management of Data, SIGMOD '15, pp. 747-762, New York, NY, USA, 2015. Association for Computing Machinery. ISBN 9781450327589. doi:10.1145/2723372.2747643. URL https://doi.org/10.1145/2723372.2747643.  
Wanrong Zhang, Olga Ohrimenko, and Rachel Cummings. Attribute privacy: Framework and mechanisms, 2020.  
T. Zhu, P. Xiong, G. Li, and W. Zhou. Correlated differential privacy: Hiding information in non-iid data set. IEEE Transactions on Information Forensics and Security, 10(2):229-242, 2015. doi:10.1109/TIFS.2014.2368363.

# A Appendix

# A.1 Background Cntd.

# A.2 Local Inferential Privacy

Local inferential privacy captures what information a Bayesian adversary Kifer & Machanavajjhala (2014), with some prior, can learn in the LDP setting. Specifically, it measures the largest possible ratio between the adversary's posterior and prior beliefs about an individual's data after observing a mechanism's output.

Definition A.1. (Local Inferential Privacy Loss Kifer & Machanavajjhala (2014)) Let  $\mathbf{x} = \langle x_1, \dots, x_n \rangle$  and let  $\mathbf{y} = \langle y_1, \dots, y_n \rangle$  denote the input (private) and output sequences (observable to the adversary) in the LDP setting. Additionally, the adversary's auxiliary knowledge is modeled by a prior distribution  $\mathcal{P}$  on  $\mathbf{x}$ . The inferential privacy loss for the input sequence  $\mathbf{x}$  is given by

$$
\mathbb {L} _ {\mathcal {P}} (\mathbf {x}) = \max  _ {\substack {i \in [ n ] \\ a, b \in \mathcal {X}}} \left(\log \frac {\Pr_ {\mathcal {P}} [ \mathbf {y} | x _ {i} = a ]}{\Pr_ {\mathcal {P}} [ \mathbf {y} | x _ {i} = b ]}\right) = \max  _ {\substack {i \in [ n ] \\ a, b \in \mathcal {X}}} \left(\left| \log \frac {\Pr_ {\mathcal {P}} [ x _ {i} = a | \mathbf {y} ]}{\Pr_ {\mathcal {P}} [ x _ {i} = b | \mathbf {y} ]} - \log \frac {\Pr_ {\mathcal {P}} [ x _ {i} = a ]}{\Pr_ {\mathcal {P}} [ x _ {i} = b ]} \right|\right) \tag{4}
$$

Bounding  $\mathbb{L}_{\mathcal{P}}(\mathbf{x})$  would imply that the adversary's belief about the value of any  $x_{i}$  does not change by much even after observing the output sequence  $\mathbf{y}$ . This means that an informed adversary does not learn much about the individual  $i$ 's private input upon observation of the entire private dataset  $\mathbf{y}$ .

Here we define two rank distance measures

Definition A.2 (Kendall's  $\tau$  Distance). For any two permutations,  $\sigma, \pi \in \mathrm{S}_n$ , the Kendall's  $\tau$  distance  $\mathfrak{d}_{\tau}(\sigma, \pi)$  counts the number of pairwise disagreements between  $\sigma$  and  $\pi$ , i.e., the number of item pairs that have a relative order in one permutation and a different order in the other. Formally,

$$
\begin{array}{l} \mathbf {d} _ {\tau} (\sigma , \pi) = \left| \left\{(i, j): i <   j, [ \sigma (i) > \sigma (j) \wedge \pi (i) <   \pi (j) ] \right. \right. \\ \left. \vee [ \sigma (i) <   \sigma (j) \wedge \pi (i) > \pi (j) ] \right\} \tag {5} \\ \end{array}
$$

For example, if  $\sigma = (12345678910)$  and  $\pi = (12365478910)$ , then  $\mathfrak{d}_{\tau}(\sigma, \pi) = 3$ .

Next, Hamming distance measure is defined as follows.

Definition A.3 (Hamming Distance). For any two permutations,  $\sigma, \pi \in \mathrm{S}_n$ , the Hamming distance  $\mathfrak{d}_H(\sigma, \pi)$  counts the number of positions in which the two permutations disagree. Formally,

$$
\mathfrak {d} _ {H} (\sigma , \pi) = \left| \left\{i \in [ n ]: \sigma (i) \neq \pi (i) \right\} \right|
$$

Repeating the above example, if  $\sigma = (12345678910)$  and  $\pi = (123\underline{6} 5\underline{4} 78910)$ , then  $\mathfrak{d}_H(\sigma ,\pi) = 2$

# A.3  $d_{\sigma}$ -privacy and the De Finetti attack

We now show that a strict instance of  $d_{\sigma}$  privacy is sufficient for thwarting any de Finetti attack Kifer (2009) on individuals. The de Finetti attack involves a Bayesian adversary, who, assuming some degree of correlation between data owners, attempts to recover the true permutation from the shuffled data. As written, the de Finetti attack assumes the sequence of sensitive attributes and side information  $(x_1, t_1), \ldots, (x_n, t_n)$  are exchangeable: any ordering of them is equally likely. By the de Finetti theorem, this implies that they are i.i.d. conditioned on some latent measure  $\theta$ . To balance privacy with utility, the  $\mathbf{x}$  sequence is non-uniformly randomly shuffled w.r.t. the  $\mathbf{t}$  sequence producing a shuffled sequence  $\mathbf{z}$ , which the adversary observes. Conditioning on  $\mathbf{z}$  the adversary updates their posterior on  $\theta$  (i.e. posterior on a model predicting  $x_i | t_i$ ), and thereby their posterior predictive on the true  $\mathbf{x}$ . The definition of privacy in Kifer (2009) holds that the adversary's posterior beliefs are close to their prior beliefs by some metric on distributions in  $\mathcal{X}, \delta(\cdot, \cdot)$ :

$$
\delta \left(\Pr \left[ x _ {i} \right], \Pr \left[ x _ {i} | \mathbf {z} \right]\right) \leq \alpha
$$

We now translate the de Finetti attack to our setting. First, to align notation with the rest of the paper we provide privacy to the sequence of LDP values  $\mathbf{y}$  since we shuffle those instead of the  $\mathbf{x}$  values as in Kifer (2009). We use max divergence (multiplicative bound on events used in DP) for  $\delta$ :

$$
\begin{array}{l} \Pr \left[ y _ {i} \in O \right] \leq e ^ {\alpha} \Pr \left[ y _ {i} \in O | \mathbf {z} \right] \\ \Pr [ y _ {i} \in O | \mathbf {z} ] \leq e ^ {\alpha} \Pr [ y _ {i} \in O ] \\ \end{array}
$$

which, for compactness, we write as

$$
\Pr \left[ y _ {i} \in O \right] \approx_ {\alpha} \Pr \left[ y _ {i} \in O | \mathbf {z} \right]. \tag {6}
$$

We restrict ourselves to shuffling mechanisms, where we only randomize the order of sensitive values. By learning the unordered values  $\{y\}$  alone, an adversary may have arbitrarily large updates to its posterior (e.g. if all values are identical), breaking the privacy requirement above. With this in mind, we assume the adversary already knows the unordered sequence of values  $\{y\}$  (which they will learn anyway), and has a prior on permutations  $\sigma$  allocating values from that sequence to individuals. We then generalize the de Finetti problem to an adversary with an arbitrary prior on the true permutation  $\sigma$ , and observes a randomize permutation  $\sigma'$  from the shuffling mechanism. We require that the adversary's prior belief that  $\sigma(i) = j$  is close to their posterior belief for all  $i, j \in [n]$ :

$$
\Pr [ \sigma \in \Sigma_ {i, j} ] \approx_ {\alpha} \Pr [ \sigma \in \Sigma_ {i, j} | \sigma^ {\prime} ] \quad \forall i, j \in [ n ], \forall \sigma^ {\prime} \in S _ {n}, \tag {7}
$$

where  $\Sigma_{i,j} = \{\sigma \in S_n : \sigma(i) = j\}$ , the set of permutations assigning element  $j$  to  $\mathsf{DO}_i$ . Conditioning on any unordered sequence  $\{y\}$  with all unique values, the above condition is necessary to satisfy Eq. equation 6 for events of the form  $O = \{y_i = a\}$ , since  $\{y_i = a\} = \{\Sigma_{i,j}\}$  for some  $j \in [n]$ . For any  $\{y\}$  with repeat values, it is sufficient since  $\operatorname*{Pr}[y_i = a]$  is the sum of probabilities of disjoint events of the form  $\operatorname*{Pr}[\sigma \in \Sigma_{i,k}]$  for various  $k \in [n]$  values.

We now show that a strict instance of  $d_{\sigma}$ -privacy satisfies Eq. equation 7. Let  $\widehat{\mathcal{G}}$  be any group assignment such that at least one  $G_i \in \widehat{\mathcal{G}}$  includes all data owners,  $G_i = \{1,2,\dots,n\}$ .

Property 1. A  $(\widehat{\mathcal{G}},\alpha)$ - $d_{\sigma}$ -private shuffling mechanism  $\sigma' \sim \mathcal{A}$  satisfies

$$
\Pr [ \sigma \in \Sigma_ {i, j} ] \approx_ {\alpha} \Pr [ \sigma \in \Sigma_ {i, j} | \sigma^ {\prime} ]
$$

for all  $i,j\in [n]$  and all priors on permutations  $\operatorname *{Pr}[\sigma ]$

Proof.

Lemma 1. For any prior  $\operatorname*{Pr}[\sigma]$ , Eq. equation 7 is equivalent to the condition

$$
\frac {\sum_ {\hat {\sigma} \in \bar {\Sigma} _ {i , j}} \Pr [ \hat {\sigma} ] \Pr [ \sigma^ {\prime} | \hat {\sigma} ]}{\sum_ {\hat {\sigma} \in \Sigma_ {i , j}} \Pr [ \hat {\sigma} ] \Pr [ \sigma^ {\prime} | \hat {\sigma} ]} \approx_ {\alpha} \frac {\sum_ {\hat {\sigma} \in \bar {\Sigma} _ {i , j}} \Pr [ \hat {\sigma} ]}{\sum_ {\hat {\sigma} \in \Sigma_ {i , j}} \Pr [ \hat {\sigma} ]} \tag {8}
$$

where the set  $\overline{\Sigma}_{i,j}$  is the complement of  $\Sigma_{i,j}$ .

Under grouping  $\hat{\mathcal{G}}$ , every permutation  $\sigma_{a} \in \Sigma_{i,j}$  neighbors every permutation  $\sigma_{b} \in \overline{\Sigma}_{i,j}$ ,  $\sigma_{a} \approx_{\hat{\mathcal{G}}} \sigma_{b}$ , for any  $i, j$ . By the definition of  $d_{\sigma}$ -privacy, we have that for any observed permutation  $\sigma'$  output by the mechanism:

$$
\Pr \left[ \sigma^ {\prime} \mid \sigma = \sigma_ {a} \right] \approx_ {\alpha} \Pr \left[ \sigma^ {\prime} \mid \sigma = \sigma_ {b} \right] \quad \forall \sigma_ {a} \in \Sigma_ {i, j}, \sigma_ {b} \in \bar {\Sigma} _ {i, j}, \sigma^ {\prime} \in S _ {n}.
$$

This implies Eq. 8. Thus,  $(\widehat{\mathcal{G}},\alpha) - d_{\sigma}$ -privacy implies Eq. 8, which implies Eq. 7, thus proving the property.

![](images/df0fb0b3bbb3bf64d310d54f65f1937a49e957b4690fcf7c225d872ad757fafc.jpg)

Using Lemma 1, we may also show that this strict instance of  $d_{\sigma}$ -privacy is necessary to block all de Finetti attacks:

Property 2. A  $(\widehat{\mathcal{G}},\alpha) - d_{\sigma}$ -private shuffling mechanism  $\sigma^{\prime}\sim \mathcal{A}$  is necessary to satisfy

$$
\Pr [ \sigma \in \Sigma_ {i, j} ] \approx_ {\alpha} \Pr [ \sigma \in \Sigma_ {i, j} | \sigma^ {\prime} ]
$$

for all  $i,j\in [n]$  and all priors on permutations  $\operatorname *{Pr}[\sigma ]$

Proof. If our mechanism  $\mathcal{A}$  is not  $(\widehat{\mathcal{G}},\alpha)$ - $d_{\sigma}$ -private, then for some pair of true (input) permutations  $\sigma_{a} \neq \sigma_{b}$  and some released permutation  $\sigma' \sim \mathcal{A}$ , we have that

$$
\Pr \left[ \sigma^ {\prime} \mid \sigma_ {b} \right] \geq e ^ {\alpha} \Pr \left[ \sigma^ {\prime} \mid \sigma_ {a} \right].
$$

Under  $\hat{\mathcal{G}}$ , all permutations neighbor each other, so  $\sigma_{a} \approx_{\hat{\mathcal{G}}} \sigma_{b}$ . Since  $\sigma_{a} \neq \sigma_{b}$ , then for some  $i, j \in [n]$ ,  $\sigma_{a} \in \Sigma_{i,j}$  and  $\sigma_{b} \in \overline{\Sigma}_{i,j}$ : one of the two permutations assigns some  $j$  to some  $\mathsf{DO}_i$  and the other does not. Given this, we may construct a bimodal prior on the true  $\sigma$  that assigns half its probability mass to  $\sigma_{a}$  and the rest to  $\sigma_{b}$ ,

$$
\Pr [ \sigma_ {a} ] = \Pr [ \sigma_ {b} ] = \frac {1}{2}.
$$

Therefore, for released permutation  $\sigma^{\prime}$ , the RHS of Eq. 8 is 1, and the LHS is

$$
\begin{array}{l} \frac {\sum_ {\hat {\sigma} \in \overline {{\Sigma}} _ {i , j}} \operatorname * {P r} [ \hat {\sigma} ] \operatorname * {P r} [ \sigma^ {\prime} | \hat {\sigma} ]}{\sum_ {\hat {\sigma} \in \Sigma_ {i , j}} \operatorname * {P r} [ \hat {\sigma} ] \operatorname * {P r} [ \sigma^ {\prime} | \hat {\sigma} ]} = \frac {1 / 2 \operatorname * {P r} [ \sigma^ {\prime} | \sigma_ {b} ]}{1 / 2 \operatorname * {P r} [ \sigma^ {\prime} | \sigma_ {a} ]} \\ \geq e ^ {\alpha} \quad , \\ \end{array}
$$

violating Eq. 8, thus violating Eq. 7, and failing to prevent de Finetti attacks against this bimodal prior.

Ultimately, unless we satisfy  $d_{\sigma}$ -privacy shuffling the entire dataset, there exists some prior on the true permutation  $\operatorname{Pr}[\sigma]$  such that after observing the shuffled  $\mathbf{z}$  permuted by  $\sigma'$ , the adversary's posterior belief on one permutation is larger than their prior belief by a factor  $\geq e^{\alpha}$ . If we suppose that the set of values  $\{y\}$  are all distinct, this means that for some  $a \in \{y\}$ , the adversary's belief that  $y_i = a$  is significantly larger after observing  $\mathbf{z}$  than it was before.

Now to prove Lemma 1:

Proof.

$$
\begin{array}{l} \Pr [ \sigma \in \Sigma_ {i, j} ] \approx_ {\alpha} \Pr [ \sigma \in \Sigma_ {i, j} | \sigma^ {\prime} ] \\ \operatorname * {P r} [ \sigma \in \Sigma_ {i, j} ] \approx_ {\alpha} \frac {\operatorname * {P r} [ \sigma^ {\prime} | \sigma \in \Sigma_ {i , j} ] \operatorname * {P r} [ \sigma \in \Sigma_ {i , j} ]}{\sum_ {\hat {\sigma} \in S _ {n}} \operatorname * {P r} [ \hat {\sigma} ] \operatorname * {P r} [ \sigma^ {\prime} | \hat {\sigma} ]} \\ \sum_ {\hat {\sigma} \in S _ {n}} \Pr [ \hat {\sigma} ] \Pr [ \sigma^ {\prime} | \hat {\sigma} ] \approx_ {\alpha} \Pr [ \sigma^ {\prime} | \sigma \in \Sigma_ {i, j} ] \\ \sum_ {\hat {\sigma} \in S _ {n}} \Pr [ \hat {\sigma} ] \Pr [ \sigma^ {\prime} | \hat {\sigma} ] \approx_ {\alpha} \Pr [ \sigma \in \Sigma_ {i, j} ] ^ {- 1} \sum_ {\hat {\sigma} \in \Sigma_ {i, j}} \Pr [ \hat {\sigma} ] \Pr [ \sigma^ {\prime} | \hat {\sigma} ] \\ \sum_ {\hat {\sigma} \in \Sigma_ {i, j}} \Pr [ \hat {\sigma} ] \Pr [ \sigma^ {\prime} | \hat {\sigma} ] + \sum_ {\hat {\sigma} \in \overline {{\Sigma}} _ {i, j}} \Pr [ \hat {\sigma} ] \Pr [ \sigma^ {\prime} | \hat {\sigma} ] \approx_ {\alpha} \Pr [ \sigma \in \Sigma_ {i, j} ] ^ {- 1} \sum_ {\hat {\sigma} \in \Sigma_ {i, j}} \Pr [ \hat {\sigma} ] \Pr [ \sigma^ {\prime} | \hat {\sigma} ] \\ \sum_ {\hat {\sigma} \in \overline {{\Sigma}} _ {i, j}} \Pr [ \hat {\sigma} ] \Pr [ \sigma^ {\prime} | \hat {\sigma} ] \approx_ {\alpha} \sum_ {\hat {\sigma} \in \Sigma_ {i, j}} \Pr [ \hat {\sigma} ] \Pr [ \sigma^ {\prime} | \hat {\sigma} ] \left(\frac {1}{\Pr [ \sigma \in \Sigma_ {i , j} ]} - 1\right) \\ \frac {\sum_ {\hat {\sigma} \in \bar {\Sigma} _ {i , j}} \Pr [ \hat {\sigma} ] \Pr [ \sigma^ {\prime} | \hat {\sigma} ]}{\sum_ {\hat {\sigma} \in \Sigma_ {i , j}} \Pr [ \hat {\sigma} ] \Pr [ \sigma^ {\prime} | \hat {\sigma} ]} \approx_ {\alpha} \frac {\sum_ {\hat {\sigma} \in \bar {\Sigma} _ {i , j}} \Pr [ \hat {\sigma} ]}{\sum_ {\hat {\sigma} \in \Sigma_ {i , j}} \Pr [ \hat {\sigma} ]} \\ \end{array}
$$

![](images/19d127206ba29af75e5e541342b42aa23094d236faa7b984343ec34c386369e2.jpg)

As such, a strict instance of  $d_{\sigma}$ -privacy can defend against any de Finetti attack (i.e. for any prior  $\operatorname{Pr}[\sigma]$  on permutations), wherein at least one group  $G_i \in \mathcal{G}$  includes all data owners. Furthermore, it is necessary. This makes sense. In order to defend against any prior, we need to significantly shuffle the entire dataset. Without a restriction of priors as in Pufferfish Kifer & Machanavajjhala (2014), the de Finetti attack (i.e. uninformed Bayesian adversaries) is an indelicate metric for evaluating the privacy of shuffling mechanisms: to achieve significant privacy, we must sacrifice all utility. This in many regards is reminiscent of the no free lunch for privacy theorem established in Kifer & Machanavajjhala (2011). As such, there is a need for more flexible privacy definitions for shuffling mechanisms.

# A.4 Additional Properties of  $d_{\sigma}$ -privacy

Lemma 2 (Convexity). Let  $\mathcal{A}_1, \ldots, \mathcal{A}_k: \mathcal{Y}^n \mapsto \mathcal{V}$  be a collection of  $k$  ( $\alpha$ ,  $\mathcal{G}$ )-d $_{\sigma}$  private mechanisms for a given group assignment  $\mathcal{G}$  on a set of  $n$  entities. Let  $\mathcal{A}: \mathcal{Y}^n \mapsto \mathcal{V}$  be a convex combination of these  $k$  mechanisms, where the probability of releasing the output of mechanism  $\mathcal{A}_i$  is  $p_i$ , and  $\sum_{i=1}^{k} p_i = 1$ .  $\mathcal{A}$  is also  $(\alpha, \mathcal{G})$ -d $_{\sigma}$  private w.r.t.  $\mathcal{G}$ .

Proof. For any  $(\sigma, \sigma') \in \mathbb{N}_{\mathcal{G}}$  and  $\mathbf{y} \in \mathcal{V}$ :

$$
\begin{array}{l} \Pr \left[ \mathcal {A} \left(\sigma (\mathbf {y})\right) \in O \right] = \sum_ {i = 1} ^ {k} p _ {i} \Pr \left[ \mathcal {A} _ {i} \left(\sigma (\mathbf {y})\right) \in O \right] \\ \leq e ^ {\alpha} \sum_ {i = 1} ^ {k} p _ {i} \Pr \left[ \mathcal {A} _ {i} \left(\sigma^ {\prime} (\mathbf {y})\right) \in O \right] \\ = \Pr [ \mathcal {A} (\sigma^ {\prime} (\mathbf {y})) \in O ] \\ \end{array}
$$

![](images/dd2ea2fca9f7f8313188f5b8c2e022d9277657e24f68bc85e2b6b070e6d8ada1.jpg)

Theorem A.1 (Post-processing). Let  $\mathcal{A}:\mathcal{Y}^n\mapsto \mathcal{V}$  be  $(\alpha ,\mathcal{G})$  -  $d_{\sigma}$  private for a given group assignment  $\mathcal{G}$  on a set of  $n$  entities. Let  $f:\mathcal{V}\mapsto \mathcal{V}'$  be an arbitrary randomized mapping. Then  $f\circ \mathcal{A}:\mathcal{Y}^n\mapsto \mathcal{V}'$  is also  $(\alpha ,\mathcal{G})$  -  $d_{\sigma}$  private.

Proof. Let  $g: \mathcal{V} \to \mathcal{V}'$  be a deterministic, measurable function. For any output event  $\mathcal{Z} \subset \mathcal{V}'$ , let  $\mathcal{W}$  be its preimage:  $\mathcal{W} = \{v \in \mathcal{V} | g(v) \in \mathcal{Z}\}$ . Then, for any  $(\sigma, \sigma') \in \mathrm{N}_{\mathcal{G}}$ ,

$$
\begin{array}{l} \Pr \left[ g \left(\mathcal {A} (\sigma (\mathbf {y}))\right) \in \mathcal {Z} \right] = \Pr \left[ \mathcal {A} (\sigma (\mathbf {y})) \in \mathcal {W} \right] \\ \leq e ^ {\alpha} \cdot \Pr \left[ \mathcal {A} \left(\sigma^ {\prime} (\mathbf {y})\right) \in \mathcal {W} \right] \\ = e ^ {\alpha} \cdot \Pr \left[ g \left(\mathcal {A} \left(\sigma^ {\prime} (\mathbf {y})\right)\right) \in \mathcal {Z} \right] \\ \end{array}
$$

This concludes our proof because any randomized mapping can be decomposed into a convex combination of measurable, deterministic functions Dwork & Roth (2014), and as Lemma 2 shows, a convex combination of  $(\alpha, \mathcal{G}) - d_{\sigma}$  private mechanisms is also  $(\alpha, \mathcal{G}) - d_{\sigma}$  private.

Theorem A.2 (Sequential Composition). If  $\mathcal{A}_1$  and  $\mathcal{A}_2$  are  $(\alpha_1, \mathcal{G})$ -and  $(\alpha_2, \mathcal{G})$ - $d_{\sigma}$  private mechanisms, respectively, that use independent randomness, then releasing the outputs  $(\mathcal{A}_1(\mathbf{y}), \mathcal{A}_2(\mathbf{y}))$  satisfies  $(\alpha_1 + \alpha_2, \mathcal{G})$ - $d_{\sigma}$  privacy.

Proof. We have that  $\mathcal{A}_1: \mathcal{Y}^n \to \mathcal{V}'$  and  $\mathcal{A}_1: \mathcal{Y}^n \to \mathcal{V}''$  each satisfy  $d_{\sigma}$ -privacy for different  $\alpha$  values. Let  $\mathcal{A}: \mathcal{Y}^n \to (\mathcal{V}' \times \mathcal{V}'')$  output  $(\mathcal{A}_1(\mathbf{y}), \mathcal{A}_2(\mathbf{y}))$ . Then, we may write any event  $\mathcal{Z} \in (\mathcal{V}' \times \mathcal{V}'')$  as  $\mathcal{Z}' \times \mathcal{Z}''$ , where  $\mathcal{Z}' \in \mathcal{V}'$  and  $\mathcal{Z}'' \in \mathcal{V}''$ . We have for any  $(\sigma, \sigma') \in \mathrm{N}_{\mathcal{G}}$ ,

$$
\begin{array}{l} \Pr \left[ \mathcal {A} (\sigma (\mathbf {y})) \in \mathcal {Z} \right] = \Pr \left[ \left(\mathcal {A} _ {1} (\sigma (\mathbf {y})), \mathcal {A} _ {2} (\sigma (\mathbf {y}))\right) \in \mathcal {Z} \right] \\ = \Pr \left[ \left\{\mathcal {A} _ {1} (\sigma (\mathbf {y})) \in \mathcal {Z} ^ {\prime} \right\} \cap \left\{\mathcal {A} _ {2} (\sigma (\mathbf {y})) \in \mathcal {Z} ^ {\prime \prime} \right\} \right] \\ = \Pr \left[ \left\{\mathcal {A} _ {1} (\sigma (\mathbf {y})) \in \mathcal {Z} ^ {\prime} \right\} \right] \Pr \left[ \left\{\mathcal {A} _ {2} (\sigma (\mathbf {y})) \in \mathcal {Z} ^ {\prime \prime} \right\} \right] \\ \leq e ^ {\alpha_ {1} + \alpha_ {2}} \Pr \left[ \left\{\mathcal {A} _ {1} \left(\sigma^ {\prime} (\mathbf {y})\right) \in \mathcal {Z} ^ {\prime} \right\} \right] \Pr \left[ \left\{\mathcal {A} _ {2} \left(\sigma^ {\prime} (\mathbf {y})\right) \in \mathcal {Z} ^ {\prime \prime} \right\} \right] \\ = e ^ {\alpha_ {1} + \alpha_ {2}} \cdot \Pr \left[ \mathcal {A} \left(\sigma^ {\prime} (\mathbf {y})\right) \in \mathcal {Z} \right] \\ \end{array}
$$

# A.5 Proof for Thm. 4.1

Theorem 4.1 For a given group assignment  $\mathcal{G}$  on a set of  $n$  data owners, if a shuffling mechanism  $\mathcal{A}:\mathcal{Y}^n\mapsto \mathcal{Y}^n$  is  $(\alpha ,\mathcal{G})$ - $d_{\sigma}$  private, then for each data owner  $DO_{i},i\in [n]$ ,

$$
\max_{\substack{i\in [n]\\ a,b\in \mathcal{X}}}\bigg|\log \frac{\operatorname*{Pr}_{\mathcal{P}}[x_{i} = a|\mathbf{z},\{y_{G_{i}}\} ,\mathbf{y}_{\overline{G}_{i}}]}{\operatorname*{Pr}_{\mathcal{P}}[x_{i} = b|\mathbf{z},\{y_{G_{i}}\} ,\mathbf{y}_{\overline{G}_{i}}]} -\log \frac{\operatorname*{Pr}_{\mathcal{P}}[x_{i} = a|\{y_{G_{i}}\} ,\mathbf{y}_{\overline{G}_{i}}]}{\operatorname*{Pr}_{\mathcal{P}}[x_{i} = b|\{y_{G_{i}}\} ,\mathbf{y}_{\overline{G}_{i}}]} \bigg|\leq \alpha
$$

for a prior distribution  $\mathcal{P}$ , where  $\mathbf{z} = \mathcal{A}(\mathbf{y})$  and  $\mathbf{y}_{\overline{G}_i}$  is the noisy sequence for data owners outside  $G_i$ .

Proof. We prove the above by bounding the following equivalent expression for any  $i \in [n]$  and  $a, b \in \mathcal{X}$ .

$$
\begin{array}{l} \Pr_ {\mathcal {P}} [ \mathbf {z} | x _ {i} = a, \left\{y _ {G _ {i}} \right\}, \mathbf {y} _ {\overline {{G}} _ {i}} ] \\ \Pr_ {\mathcal {P}} [ \mathbf {z} | x _ {i} = b, \left\{y _ {G _ {i}} \right\}, \mathbf {y} _ {\overline {{G}} _ {i}} ] \\ = \frac {\int \Pr_ {\mathcal {P}} [ \mathbf {y} | x _ {i} = a , \left\{y _ {G _ {i}} \right\} , \mathbf {y} _ {\overline {{G}} _ {i}} ] \Pr_ {\mathcal {A}} [ \mathbf {z} | \mathbf {y} ] d \mathbf {y}}{\int \Pr_ {\mathcal {P}} [ \mathbf {y} | x _ {i} = b , \left\{y _ {G _ {i}} \right\} , \mathbf {y} _ {\overline {{G}} _ {i}} ] \Pr_ {\mathcal {A}} [ \mathbf {z} | \mathbf {y} ] d \mathbf {y}} \\ = \frac {\sum_ {\sigma \in \mathrm {S} _ {r}} \Pr_ {\mathcal {P}} [ \sigma (\mathbf {y} _ {G _ {i}} ^ {*}) | x _ {i} = a , \mathbf {y} _ {\overline {{G}} _ {i}} ] \Pr_ {\mathcal {A}} [ \mathbf {z} | \sigma (\mathbf {y} _ {G _ {i}} ^ {*}) , \mathbf {y} _ {\overline {{G}} _ {i}} ]}{\sum_ {\sigma \in \mathrm {S} _ {r}} \Pr_ {\mathcal {P}} [ \sigma (\mathbf {y} _ {G _ {i}} ^ {*}) | x _ {i} = b , \mathbf {y} _ {\overline {{G}} _ {i}} ] \Pr_ {\mathcal {A}} [ \mathbf {z} | \sigma (\mathbf {y} _ {G _ {i}} ^ {*}) , \mathbf {y} _ {\overline {{G}} _ {i}} ]} \\ \leq \max  _ {\{\sigma , \sigma^ {\prime} \in \mathrm {S} _ {r} \}} \frac {\operatorname* {P r} _ {\mathcal {A}} [ \mathbf {z} | \sigma (\mathbf {y} _ {G _ {i}} ^ {*}) , \mathbf {y} _ {\overline {{G}}} _ {i} ]}{\operatorname* {P r} _ {\mathcal {A}} [ \mathbf {z} | \sigma^ {\prime} (\mathbf {y} _ {G _ {i}} ^ {*}) , \mathbf {y} _ {\overline {{G}}} _ {i} ]} \\ \leq \max  _ {\{\sigma , \sigma^ {\prime} \in \mathrm {N} _ {G _ {i}} \}} \frac {\operatorname* {P r} _ {\mathcal {A}} [ \mathbf {z} | \sigma (\mathbf {y}) ]}{\operatorname* {P r} _ {\mathcal {A}} [ \mathbf {z} | \sigma^ {\prime} (\mathbf {y}) ]} \\ \leq e ^ {\alpha} \\ \end{array}
$$

The second line simply marginalizes out the full noisy sequence  $\mathbf{y}$ . The third line reduces this to a sum over permutations of  $\mathbf{y}_{G_i}$ , where  $r = |G_i|$  and  $\mathbf{y}_{G_i}^*$  is any fixed permutation of values  $\{y_{G_i}\}$ . This is possible since we are given the values outside the group,  $\mathbf{y}_{\overline{G}_i}$ , and the unordered set of values inside the group,  $\{y_{G_i}\}$ . Note that the permutations  $\sigma$

written here are possible permutations of the LDP input, not permutations output by the mechanism applied to the input as sometimes written in other parts of this document.

The fourth line uses the fact that the numerator and denominator are both convex combinations of  $\operatorname{Pr}_{\mathcal{A}}[\mathbf{z}|\sigma(\mathbf{y}_{G_i}^*), \mathbf{y}_{\overline{G}_i}]$  over all  $\sigma \in \mathrm{S}_r$ .

The fifth line uses the fact that for any  $\mathbf{y}_{\overline{G}_i}$

$$
\left(\sigma \left(\mathbf {y} _ {G _ {i}} ^ {*}\right), \mathbf {y} _ {\overline {{G}} _ {i}}\right) \approx_ {G _ {i}} \left(\sigma^ {\prime} \left(\mathbf {y} _ {G _ {i}} ^ {*}\right), \mathbf {y} _ {\overline {{G}} _ {i}}\right).
$$

This allows a further upper bound over all neighboring sequences w.r.t.  $G_{i}$ , and thus over any permutation of  $\mathbf{y}_{\overline{G}_i}$ , as long as it is the same in the numerator and denominator.

Discussion The above Bayesian analysis measures what can be learned about  $\mathsf{DO}_i$ 's  $x_i$  from observing the private release  $\mathbf{z}$  relative to some other known information (the conditioned information). Under  $d_{\sigma}$ -privacy, we condition on the bag of LDP values in Alice's group  $\{y_{G_i}\}$  as well as the sequence (order and value) of LDP values outside her group  $\mathbf{y}_{\overline{G_i}}$ . This implies that releasing the shuffled sequence  $\mathbf{z}$  cannot provide much more information about Alice's  $x_i$  than would releasing the LDP values outside her neighborhood (her group) and the unordered bag of LDP values inside her neighborhood, regardless of the adversary's prior knowledge  $\mathcal{P}$ . This is a communicable guarantee: if Alice feels comfortable with the data collection knowing that her entire neighborhood's responses will be uniformly shuffled together (including those of her household), then she ought to be comfortable with  $d_{\sigma}$ -privacy. Now, we have to provide this guarantee to Bob, a neighbor of Alice, as well as Luis, a neighbor of Bob but not of Alice. Thus, Bob, Alice and Luis have distinct and overlapping groups (neighborhoods). Hence, the trivial solution of uniformly shuffling the noisy responses of every group separately does not work in this case.  $d_{\sigma}$ -privacy, however, offers the above guarantee to each user (knowing that their entire neighborhood is nearly uniformly shuffled) while still maintaining utility (estimate disease prevalence within neighborhoods). Semantically, this is very powerful, since it implies that the noisy responses specific to one's household cannot be leveraged to infer one's disease state  $x_i$ .

# A.6 Proof of Theorem 4.2

# Theorem 4.2

For  $\mathcal{A}(\mathcal{M}(\mathbf{x})) = \mathbf{z}$  where  $\mathcal{M}(\cdot)$  is  $\epsilon$ -LDP and  $\mathcal{A}(\cdot)$  is  $\alpha$ -d $_{\sigma}$  private, we have

$$
\Pr [ \mathcal {D} _ {A d v} \text {l o s e s} ] \geq \left\lfloor \frac {r - k}{k} \right\rfloor e ^ {- (2 k \epsilon + \alpha)} \cdot \Pr [ \mathcal {D} _ {A d v} w i n s ]
$$

for any input subgroup  $I \subset G_i$ ,  $r = |G_i|$  and  $k < r / 2$ .

Proof. We first focus on deterministic adversaries and then expand to randomized adversaries afterwards using the fact that randomized adversaries are mixtures of deterministic ones.

Our adversary  $\mathcal{D}_{Adv}$  is then defined by a deterministic decision function  $\eta : \mathcal{Y}^n \to [n]^k$ . Upon observing  $\mathbf{z}$ ,  $\eta(\mathbf{z})$  selects  $k$  elements in  $\mathbf{z}$  which it believes originated from  $I \subset G_i$ .

In the following, let  $\mathrm{Pr}_{\mathbf{z}}$  be the probability of events conditioned on the shuffled output sequence  $\mathbf{z}$ , where randomness is over the  $\epsilon$ -LDP mechanism  $\mathcal{M}$  and the  $\alpha$ - $d_{\sigma}$ -private shuffling mechanism  $\mathcal{A}$ .

The adversary wins if it reidentifies  $> \frac{k}{2}$  of the LDP values originating from  $I$ . Let  $H = \eta(\mathbf{z})$  be the indices of elements in  $\mathbf{z}$  selected by  $\eta$ . Let  $W = \{\sigma \in S^n : |\sigma(H) \cap I| > \frac{k}{2}\}$  be the set of permutations where the adversary wins and let  $L = \{\sigma \in S^n : \sigma(H) \cap I| \leq \frac{k}{2}\}$  be the set of permutations where the adversary loses.

$$
\Pr_ {\mathbf {z}} [ \eta (\mathbf {z}) \text {w i n s} ] = \Pr_ {\mathbf {z}} [ \sigma \in W ]
$$

$$
\operatorname * {P r} _ {\mathbf {z}} [ \eta (\mathbf {z}) \text {l o s e s} ] = \operatorname * {P r} _ {\mathbf {z}} [ \sigma \in L ]
$$

where  $\sigma$  is the shuffling permutation produced by  $\mathcal{A}$ ,  $\mathbf{z} = \sigma(\mathbf{y})$  i.e.  $z_{i} = y_{\sigma(i)}$ . Concretely, this is equivalent to  $\mathrm{DO}_i$  releasing  $\mathrm{DO}_{\sigma(i)}$ ’s LDP response. Since the permutation and LDP outputs are randomized, many subgroups of size  $k$  in  $G_i$  could have produced the LDP values  $(z_{H_1}, \ldots, z_{H_k})$  and then been mapped to  $H$  by a permutation. Concretely, there is a reasonable probability that Alice's household output the LDP values of another  $k$ -member household in her

neighborhood and they output her household's LDP values. In the worst case, this is  $e^{-2k\epsilon}$  less likely than without swapping values, by group DP guarantees. Since both households are part of the same group  $G_{i}$ , the permutation that maps her household to elements  $H$  in the output is close in probability to that which maps the other household to elements  $H$  in the output. As such, we have in the worst case a  $e^{-(2k\epsilon + \alpha)}$  reduction in probability of the other household having swapped LDP values with Alice's and permuting to subset  $H$ .

The above provides intuition on how we could get the same output  $\mathbf{z}$  many different ways, and how Alice's household could or could not contribute to elements  $H$ . It does not, however, explain why an adversary who is given output  $\mathbf{z}$  has limited advantage in choosing a subset  $H$  such that they recover most of Alice's household's values. We formalize this fact as follows.

We may rewrite the probabilities of winning or losing by marginalizing out all possible LDP sequences  $\mathbf{y}$ . Conditioning on the output sequence  $\mathbf{z}$ , the only possible LDP sequences  $\mathbf{y}$  are permutations of  $\mathbf{z}$ . Note that the probability of any sequence  $\mathbf{y}$  is determined by the input  $\mathbf{x}$  and the LDP mechanism  $\mathcal{M}$ :

$$
\begin{array}{l} \Pr_ {\mathbf {z}} [ \eta (\mathbf {z}) \text {l o s e s} ] = \Pr_ {\mathbf {z}} [ \sigma \in W ] \\ = \sum_ {\sigma \in W} \Pr \left[ \mathcal {A} (\mathbf {x}) = \mathbf {y} = \sigma^ {- 1} (\mathbf {z}) \right] \Pr [ \sigma | \mathbf {y} ] / \Pr [ \mathbf {z} ] \\ \end{array}
$$

Note that  $\operatorname{Pr}_{\mathbf{z}}[\sigma|\mathbf{y}] = \operatorname{Pr}_{\mathbf{z}}[\sigma]$  for the Mallows mechanism, which chooses its permutations independently of  $\mathbf{y}$ . Now consider when  $\eta(\mathbf{z})$  loses. By similar arguments as above:

$$
\begin{array}{l} \operatorname * {P r} _ {\mathbf {z}} [ \eta (\mathbf {z}) \text {l o s e s} ] = \operatorname * {P r} _ {\mathbf {z}} [ \sigma \in L ] \\ = \sum_ {\sigma \in L} \Pr \left[ \mathcal {A} (\mathbf {x}) = \mathbf {y} = \sigma^ {- 1} (\mathbf {z}) \right] \Pr [ \sigma | \mathbf {y} ] / \Pr [ \mathbf {z} ] \\ \end{array}
$$

The odds of losing versus winning is given by

$$
\frac {\operatorname * {P r} _ {\mathbf {z}} [ \eta (\mathbf {z}) \text {l o s e s} ]}{\operatorname * {P r} _ {\mathbf {z}} [ \eta (\mathbf {z}) \text {w i n s} ]} = \frac {\sum_ {\sigma^ {\prime} \in L} \operatorname * {P r} \left[ \mathcal {A} (\mathbf {x}) = \mathbf {y} = \sigma^ {' - 1} (\mathbf {z}) \right] \operatorname * {P r} [ \sigma^ {\prime} | \mathbf {y} ]}{\sum_ {\sigma \in W} \operatorname * {P r} [ \mathcal {A} (\mathbf {x}) = \mathbf {y} = \sigma^ {- 1} (\mathbf {z}) ] \operatorname * {P r} [ \sigma | \mathbf {y} ]}
$$

We now show that for each  $\sigma$  in the denominator, we may construct  $m = \left\lfloor \frac{r - k}{k} \right\rfloor$  distinct permutations  $\sigma'$  in the numerator that are close in probability to it.

Lemma 3. For every  $\sigma \in W$  there exists a set of  $m = \lfloor \frac{r - k}{k} \rfloor$  permutations,  $E(\sigma)$ , such that

1.  $E(\sigma)\subseteq L$  
2.  $\sigma^{-1} \approx_{G_i} \sigma'^{-1}$  
3.  $E(\sigma_{a})\cap E(\sigma_{b}) = \emptyset$  for any pair  $\sigma_{a},\sigma_{b}\in W$  
4.  $\operatorname*{Pr}\big[\mathcal{A}(\mathbf{x}) = \mathbf{y} = \sigma^{-1}(\mathbf{z})\big]\leq e^{2k\epsilon}\operatorname*{Pr}\bigg[\mathcal{A}(\mathbf{x}) = \mathbf{y} = \sigma^{\prime -1}(\mathbf{z})\bigg]$  for any  $\mathbf{x}\in \mathcal{X}^n$  and any  $\mathbf{z}\in \mathcal{Y}^n$

Proof. Given  $\sigma \in W$ , we construct  $E(\sigma)$  by first taking the inverse  $\sigma^{-1}$ . Recall that, since  $\sigma \in W$ , we have that  $|\sigma^{-1}(I) \cap H| > \frac{k}{2}$ .  $(\sigma^{-1}(i) = j$  could be interpreted as data owner  $i$ 's LDP value will be output at position  $j$ ). We then divide the remainder of the group  $G_i \backslash I$  into  $m$  disjoint subsets of size  $k$  each,  $J_1, J_2, \ldots, J_m$ . These represent the other distinct subsets of size  $k$  that Alice's household could swap LDP values with. We then produce  $m$  permutations,  $\sigma_1'^{-1}, \ldots, \sigma_m'^{-1}$ , by making  $\sigma_i'^{-1}(I) = \sigma^{-1}(J_i)$  and  $\sigma_i'^{-1}(J_i) = \sigma^{-1}(I)$  (preserving order within those subsets) and  $\sigma'^{-1} = \sigma^{-1}$  everywhere else.

On the first point, we know that every  $\sigma' \in E(\sigma)$  is also in  $L$ . We know this because  $\sigma_i'^{-1}(I) = \sigma^{-1}(J_i)$ . Since  $\sigma \in W$ , we have that  $|\sigma^{-1}(J_i) \cap H| < \frac{k}{2}$  since  $|\sigma^{-1}(I) \cap H| \geq \frac{k}{2}$  and  $I \cap J_i = \emptyset$  by definition. Thus,  $|\sigma_i'^{-1}(I) \cap H| < \frac{k}{2}$ , so  $|\sigma_i'(H) \cap I| < \frac{k}{2}$  and  $\sigma_i' \in L$ .

On the second point, we know that the inverse permutations are neighboring  $\sigma^{-1} \approx_{G_i} \sigma'^{-1}$  simply by construction - they only differ on elements in  $G_i$ .

On the third point, we know that the sets  $E(\sigma_{a})$  and  $E(\sigma_{b})$  are distinct since we can map any permutation  $\sigma' \in E(\sigma_{a})$  uniquely back to  $\sigma_{a}$  for any  $\sigma_{a} \in W$ . We do so by taking its inverse  $\sigma'^{-1}$ , finding which subset  $J_{i}$  has majority elements from  $H$  i.e.  $|\sigma'^{-1}(J_i) \cap H| > \frac{k}{2}$ . Swap elements back:  $\sigma'^{-1}(J_i)$  with  $\sigma'^{-1}(I)$ . Invert back to  $\sigma_{a}$ .

On the fourth point, we know that  $\sigma^{-1}(\mathbf{z})$  and  $\sigma'^{-1}(\mathbf{z})$  differ on at most  $2k$  indices. As such, by group DP guarantees, we know that their probabilities must be close to a factor of  $e^{-2k\epsilon}$  regardless of  $\mathbf{z}$  and  $\mathbf{x}$ .

Using the above Lemma we may bound the odds of losing vs. winning.

$$
\begin{array}{l} \frac {\operatorname * {P r} _ {\mathbf {z}} [ \eta (\mathbf {z}) \text {l o s e s} ]}{\operatorname * {P r} _ {\mathbf {z}} [ \eta (\mathbf {z}) \text {w i n s} ]} = \frac {\sum_ {\sigma^ {\prime} \in L} \operatorname * {P r} \left[ \mathcal {A} (\mathbf {x}) = \mathbf {y} = \sigma^ {' - 1} (\mathbf {z}) \right] \operatorname * {P r} [ \sigma^ {\prime} | \mathbf {y} ]}{\sum_ {\sigma \in W} \operatorname * {P r} [ \mathcal {A} (\mathbf {x}) = \mathbf {y} = \sigma^ {- 1} (\mathbf {z}) ] \operatorname * {P r} [ \sigma | \mathbf {y} ]} \\ \geq \frac {\sum_ {\sigma \in W} \sum_ {\sigma^ {\prime} \in E (\sigma)} \Pr \left[ \mathcal {A} (\mathbf {x}) = \mathbf {y} = \sigma^ {' - 1} (\mathbf {z}) \right] \Pr \left[ \sigma^ {\prime} | \mathbf {y} \right]}{\sum_ {\sigma \in W} \Pr [ \mathcal {A} (\mathbf {x}) = \mathbf {y} = \sigma^ {- 1} (\mathbf {z}) ] \Pr [ \sigma | \mathbf {y} ]} \\ \geq \min  _ {\sigma \in W} \frac {\sum_ {\sigma^ {\prime} \in E (\sigma)} \Pr \left[ \mathcal {A} (\mathbf {x}) = \mathbf {y} = \sigma^ {' - 1} (\mathbf {z}) \right] \Pr \left[ \sigma^ {\prime} | \mathbf {y} \right]}{\Pr \left[ \mathcal {A} (\mathbf {x}) = \mathbf {y} = \sigma^ {- 1} (\mathbf {z}) \right] \Pr \left[ \sigma | \mathbf {y} \right]} \\ \geq \lfloor \frac {r - k}{k} \rfloor e ^ {- (2 k \epsilon + \alpha)} \\ \end{array}
$$

where the last line follows from the fourth point of the above Lemma (for the  $2k\epsilon$  term) and the fact that the inverse permutations  $\sigma'^{-1}$ ,  $\sigma^{-1}$  are neighboring (second point of the Lemma) so the probabilities of the mechanism to produce  $\sigma$  vs.  $\sigma'$  to reach  $\mathbf{z}$  from these neighboring permutations must be close by a factor of  $e^{\alpha}$ .

Since the above holds for any  $\mathbf{z}$  and  $\mathbf{x}$ , the bound holds on average across all outcomes  $\mathbf{z}$ , thus

$$
\Pr [ \eta \text {l o s e s} ] \geq \left\lfloor \frac {r - k}{k} \right\rfloor e ^ {- (2 k \epsilon + \alpha)} \cdot \Pr [ \eta \text {w i n s} ]
$$

for any deterministic adversary with decision function  $\eta$ . Finally, we may write any probabilistic adversary as a mixture of decision functions. By convexity (same argument used in Lemma 2), the above bound still holds. As such,

$$
\Pr [ \mathcal {D} _ {A d v} \text {l o s e s} ] \geq \left\lfloor \frac {r - k}{k} \right\rfloor e ^ {- (2 k \epsilon + \alpha)} \cdot \Pr [ \mathcal {D} _ {A d v} \text {w i n s} ]
$$

# A.7 Utility of Shuffling Mechanism

We now introduce a novel metric,  $(\eta, \delta)$ -preservation, for assessing the utility of any shuffling mechanism. Let  $S \subseteq [n]$  correspond to a set of indices in  $\mathbf{y}$ . The metric is defined as follows.

Definition A.4.  $((\eta, \delta)$ -preservation) A shuffling mechanism  $\mathcal{A} : \mathcal{Y}^n \mapsto \mathcal{Y}^n$  is defined to be  $(\eta, \delta)$ -preserving  $(\eta, \delta \in [0,1])$  w.r.t to a given subset  $S \subseteq [n]$ , if

$$
\Pr \left[ | S _ {\sigma} \cap S | \geq \eta \cdot | S | \right] \geq 1 - \delta , \sigma \in \mathrm {S} _ {n} \tag {9}
$$

where  $\mathbf{z} = \mathcal{A}(\mathbf{y}) = \sigma (\mathbf{y})$  and  $S_{\sigma} = \{\sigma (i)|i\in S\}$

For example, consider  $S = \{1, 4, 5, 7, 8\}$ . If  $\mathcal{A}(\cdot)$  permutes the output according to  $\sigma = (\underline{5}32\underline{6}79\underline{8}\underline{1}410)$ , then  $S_{\sigma} = \{5, 6, 7, 8, 1\}$  which preserves 4 or  $80\%$  of its original indices. This means that for any data sequence  $\mathbf{y}$ , at least  $\eta$  fraction of its data values corresponding to the subset  $S$  overlaps with that of shuffled sequence  $\mathbf{z}$  with high probability  $(1 - \delta)$ . Assuming,  $\{y_S\} = \{y_i | i \in S\}$  and  $\{z_S\} = \{z_i | i \in S\} = \{y_{\sigma(i)} | i \in S\}$  denotes the set of data values corresponding to  $S$  in data sequences  $\mathbf{y}$  and  $\mathbf{z}$  respectively, we have  $\operatorname*{Pr}\left[\left|\{y_S\} \cap \{z_S\} \right| \geq \eta \cdot |S|\right] \geq 1 - \delta$ ,  $\forall \mathbf{y}$ . For example, let  $S$  be the set of individuals from Nevada. Then, for a shuffling mechanism that provides  $(\eta = 0.8, \delta = 0.1)$ -preservation to  $S$ , with probability  $\geq 0.9$ ,  $\geq 80\%$  of the values that are reported to be from Nevada in  $\mathbf{z}$  are genuinely from Nevada. The rationale behind this metric is that it captures the utility of the learning allowed by  $d_{\sigma}$ -privacy – if  $S$  is equal to some group  $G \in G$ ,  $(\eta, \delta)$  preservation allows overall statistics of  $G$  to be captured. Note that this utility metric is agnostic of both the data distribution and the analyst's query. Hence, it is a conservative analysis of utility which serves as a lower

bound for learning from  $\{z_S\}$ . We suspect that with the knowledge of the data distribution and/or the query, a tighter utility analysis is possible.

A formal utility analysis of Alg. 10 is presented in App. A.13. Empirical evaluation of  $(\eta, \delta)$  - preservation is presented in App. A.14.

# A.8 Discussion on Properties of Mallows Mechanism

Property 3. For group assignment  $\mathcal{G}$ , a mechanism  $\mathcal{A}(\cdot)$  that shuffles according to a permutation sampled from the Mallows model  $\mathbb{P}_{\theta, \delta}(\cdot)$ , satisfies  $(\alpha, \mathcal{G})$ - $d_{\sigma}$  privacy where

$$
\Delta (\sigma_ {0}: \mathfrak {d}, \mathcal {G}) = \max  _ {(\sigma , \sigma^ {\prime}) \in N _ {\mathcal {G}}} | \mathfrak {d} (\sigma_ {0} \sigma , \sigma_ {0}) - \mathfrak {d} (\sigma_ {0} \sigma^ {\prime}, \sigma_ {0}) |
$$

and

$$
\alpha = \theta \cdot \Delta (\sigma_ {0}: \mathfrak {d}, \mathcal {G})
$$

We refer to  $\Delta (\sigma_0:\mathfrak{d},\mathcal{G})$  as the sensitivity of the rank-distance measure  $\mathfrak{d}(\cdot)$

Proof. Consider two permutations of the initial sequence  $\mathbf{y}$ ,  $\sigma_1(\mathbf{y})$ ,  $\sigma_2(\mathbf{y})$  that are neighboring w.r.t. some group  $G_i \in \mathcal{G}$ ,  $\sigma_1 \approx_{G_i} \sigma_2$ . Additionally consider any fixed released shuffled sequence  $\mathbf{z}$ . Let  $\Sigma_1, \Sigma_2$  be the set of permutations that turn  $\sigma_1(\mathbf{y}), \sigma_2(\mathbf{y})$  into  $\mathbf{z}$ , respectively:

$$
\Sigma_ {1} = \left\{\sigma \in \mathrm {S} _ {n}: \sigma \sigma_ {1} (\mathbf {y}) = \mathbf {z} \right\}
$$

$$
\Sigma_ {2} = \left\{\sigma \in \mathrm {S} _ {n}: \sigma \sigma_ {2} (\mathbf {y}) = \mathbf {z} \right\}.
$$

In the case that  $\{y\}$  consists entirely of unique values,  $\Sigma_1, \Sigma_2$  will each contain exactly one permutation, since only one permutation can map  $\sigma_i(\mathbf{y})$  to  $\mathbf{z}$ .

Lemma 4. For each permutation  $\sigma_1' \in \Sigma_1$  there exists a permutation in  $\sigma_2' \in \Sigma_2$  such that

$$
\sigma_ {1} ^ {\prime} \approx_ {G _ {i}} \sigma_ {2} ^ {\prime}
$$

Proof follows from the fact that — since only the elements  $j \in G_i$  differ in  $\sigma_1(\mathbf{y})$  and  $\sigma_2(\mathbf{y})$  — only those elements need to differ to achieve the same output permutation. In other words, we may define  $\sigma_1', \sigma_2'$  at all inputs  $i \notin G_i$  identically, and then define all inputs  $i \in G_i$  differently as needed. As such, they are neighboring w.r.t.  $G_i$ .

Recalling that Alg. 1 applies  $\sigma_0^{-1}$  to the sampled permutation, we must sample  $\sigma_0\sigma_1^{\prime}$  (for some  $\sigma_1^\prime \in \Sigma_1$ ) for the mechanism to produce  $\mathbf{z}$  from  $\sigma_{1}(\mathbf{y})$ . Formally, since  $\sigma_1^\prime \sigma_1(\mathbf{y}) = \mathbf{z}$  we must sample  $\sigma_0\sigma_1^\prime$  to get  $\mathbf{z}$  since we are going to apply  $\sigma_0^{-1}$  to the sampled permutation.

$$
\Pr \left[ \mathcal {A} \left(\sigma_ {1} (\mathbf {y})\right) = \mathbf {z} \right] = \mathbb {P} _ {\theta , \mathbf {d}} \left(\sigma_ {0} \sigma^ {\prime}, \sigma^ {\prime} \in \Sigma_ {1}: \sigma_ {0}\right)
$$

$$
\operatorname * {P r} \left[ \mathcal {A} \big (\sigma_ {2} (\mathbf {y}) \big) = \mathbf {z} \right] = \mathbb {P} _ {\theta , \mathbf {S}} \big (\sigma_ {0} \sigma^ {\prime}, \sigma^ {\prime} \in \Sigma_ {2}: \sigma_ {0} \big)
$$

Taking the odds, we have

$$
\begin{array}{l} \frac {\mathbb {P} _ {\theta , \mathfrak {d}} \left(\sigma_ {0} \sigma^ {\prime} , \sigma^ {\prime} \in \Sigma_ {1} : \sigma_ {0}\right)}{\mathbb {P} _ {\theta , \mathfrak {d}} \left(\sigma_ {0} \sigma^ {\prime \prime} , \sigma^ {\prime \prime} \in \Sigma_ {2} : \sigma_ {0}\right)} = \frac {\sum_ {\sigma^ {\prime} \in \Sigma_ {1}} \mathbb {P} _ {\Theta , \mathfrak {d}} \left(\sigma_ {0} \sigma^ {\prime} : \sigma_ {0}\right)}{\sum_ {\sigma^ {\prime \prime} \in \Sigma_ {2}} \mathbb {P} _ {\Theta , \mathfrak {d}} \left(\sigma_ {0} \sigma^ {\prime \prime} : \sigma_ {0}\right)} \\ = \frac {\sum_ {\sigma^ {\prime} \in \Sigma_ {1}} e ^ {- \theta \mathbf {\hat {d}} (\sigma_ {0} \sigma^ {\prime} , \sigma_ {0})}}{\sum_ {\sigma^ {\prime \prime} \in \Sigma_ {2}} e ^ {- \theta \mathbf {\hat {d}} (\sigma_ {0} \sigma^ {\prime \prime} , \sigma_ {0})}} \\ \leq \frac {e ^ {- \theta \mathfrak {B} (\sigma_ {0} \sigma_ {a} , \sigma_ {0})}}{e ^ {- \theta \mathfrak {B} (\sigma_ {0} \sigma_ {b} , \sigma_ {0})}} \\ \leq e ^ {\theta | \hat {\mathbf {d}} (\sigma_ {0} \sigma_ {a}, \sigma_ {0}) - \hat {\mathbf {d}} (\sigma_ {0} \sigma_ {b}, \sigma_ {0}) |} \\ \leq e ^ {\theta \Delta} \\ \end{array}
$$

where

$$
\sigma_ {a} = \underset {\sigma^ {\prime} \in \Sigma_ {1}} {\arg \max } e ^ {- \theta \widehat {\mathfrak {D}} (\sigma_ {0} \sigma^ {\prime}, \sigma_ {0})} \text {a n d}
$$

$$
\sigma_ {a} = \arg \min  _ {\sigma^ {\prime \prime} \in \Sigma_ {2}} e ^ {- \theta \mathfrak {B} (\sigma_ {0} \sigma^ {\prime \prime}, \sigma_ {0})}.
$$

Therefore, setting  $\alpha = \theta \cdot \Delta$ , we achieve  $(\alpha, \mathcal{G}) - d_{\sigma}$  privacy.

Property 4. The sensitivity of a rank-distance is an increasing function of the width  $\omega_{\mathcal{G}}^{\sigma_0}$ . For instance, for Kendall's  $\tau$  distance  $\mathfrak{d}_{\tau}(\cdot)$ , we have  $\Delta (\sigma_0:\mathfrak{d}_\tau ,\mathcal{G}) = \frac{\omega_{\mathcal{G}}^{\sigma_0}(\omega_{\mathcal{G}}^{\sigma_0} + 1)}{2}$ .

To show the sensitivity of Kendall's  $\tau$ , we make use of its triangle inequality.

Proof. Recall from the proof of the previous property that the expression  $\mathfrak{d}(\sigma, \sigma_0) = \mathfrak{d}\big(\sigma_0\sigma, \sigma_0\big)$ , where  $\mathfrak{d}$  is the actual rank distance measure e.g. Kendall's  $\tau$ . As such, we require that

$$
\left| \mathfrak {d} \left(\sigma_ {0} \sigma_ {a}, \sigma_ {0}\right) - \mathfrak {d} \left(\sigma_ {0} \sigma_ {b}, \sigma_ {0}\right) \right| \leq \frac {\omega_ {\mathcal {G}} ^ {\sigma_ {0}} \left(\omega_ {\mathcal {G}} ^ {\sigma_ {0}} + 1\right)}{2}
$$

for any pair of permutations  $(\sigma_{a},\sigma_{b})\in N_{\mathcal{G}}$

For any group  $G_i \in \mathcal{G}$ , let  $W_i \subseteq n$  represent the smallest contiguous subsequence of indices in  $\sigma_0$  that contains all of  $G_i$ .

For instance, if  $\sigma_0 = [2,4,6,8,1,3,5,7]$  and  $G_{i} = \{2,6,8\}$ , then  $W_{i} = \{2,4,6,8\}$ . Then the group width is  $\omega_{i} = |W_{i}| - 1 = 3$ . Now consider two permutations neighboring w.r.t.  $G_{i}, \sigma_{a} \approx_{G_{i}} \sigma_{b}$ , so only the elements of  $G_{i}$  are shuffled between them. We want to bound

$$
\left| \mathfrak {d} \left(\sigma_ {0} \sigma_ {a}, \sigma_ {0}\right) - \mathfrak {d} \left(\sigma_ {0} \sigma_ {b}, \sigma_ {0}\right) \right|
$$

For this, we use a pair of triangle inequalities:

$$
\mathfrak {d} \left(\sigma_ {0} \sigma_ {a}, \sigma_ {0} \sigma_ {b}\right) \geq \mathfrak {d} \left(\sigma_ {0} \sigma_ {a}, \sigma_ {0}\right) - \mathfrak {d} \left(\sigma_ {0} \sigma_ {b}, \sigma_ {0}\right) \& \mathfrak {d} \left(\sigma_ {0} \sigma_ {a}, \sigma_ {0} \sigma_ {b}\right) \quad \geq \mathfrak {d} \left(\sigma_ {0} \sigma_ {b}, \sigma_ {0}\right) - \mathfrak {d} \left(\sigma_ {0} \sigma_ {a}, \sigma_ {0}\right)
$$

so,

$$
\left| \mathfrak {d} \left(\sigma_ {0} \sigma_ {a}, \sigma_ {0}\right) - \mathfrak {d} \left(\sigma_ {0} \sigma_ {b}, \sigma_ {0}\right) \right| \leq \mathfrak {d} \left(\sigma_ {0} \sigma_ {a}, \sigma_ {0} \sigma_ {b}\right)
$$

Since  $\sigma_0\sigma_a$  and  $\sigma_0\sigma_b$  only differ in the contiguous subset  $W_{i}$ , the largest number of discordant pairs between them is given by the maximum Kendall's  $\tau$  distance between two permutations of size  $\omega_{i} + 1$ :

$$
| \mathfrak {d} (\sigma_ {0} \sigma_ {a}, \sigma_ {0} \sigma_ {b}) | \leq \frac {\omega_ {i} (\omega_ {i} + 1)}{2}
$$

Since  $\omega_{\mathcal{G}}^{\sigma_0} \geq \omega_i$  for all  $G_i \in \mathcal{G}$ , we have that

$$
\Delta (\sigma_ {0}: \mathfrak {d}, \mathcal {G}) \leq \frac {\omega_ {\mathcal {G}} ^ {\sigma_ {0}} \left(\omega_ {\mathcal {G}} ^ {\sigma_ {0}} + 1\right)}{2}
$$

# A.9 Hardness of Computing The Optimum Reference Permutation

Theorem A.3. The problem of finding the optimum reference permutation, i.e.,  $\sigma_0 = \arg \min_{\sigma \in S_n}\omega_G^\sigma$  is NP-hard.

Proof. We start with the formal representation of the problem as follows.

Optimum Reference Permutation Problem. Given  $\mathfrak{n}$  subsets  $\mathcal{G} = \{G_i \in 2^{[n]}, i \in [n]\}$ , find the permutation  $\sigma_0 = \arg \min_{\sigma \in S_n} \omega_{\mathcal{G}}^\sigma$ .

Now, consider the following job-shop scheduling problem.

Job Shop Scheduling. There is one job  $J$  with  $n$  operations  $o_i, i \in [n]$  and  $n$  machines such that  $o_i$  needs to run on machine  $M_i$ . Additionally, each machine has a sequence dependent processing time  $p_i$ . Let  $S$  be the sequence till There are  $n$  subsets  $S_i \subseteq [n]$ , each corresponding to a set of operations that need to occur in contiguous machines, else the processing times incur penalty as follows. Let  $p_i$  denote the processing time for the machine running the  $i$ -th operation scheduled. Let  $\mathbb{S}_i$  be the prefix sequence with  $i$  schedulings. For instance, if the final scheduling is 13459810672 then  $\mathbb{S}_4 = 1345$ . Additionally, let  $P_{\mathbb{S}_i}^j$  be the shortest subsequence such of  $\mathbb{S}_i$  such that it contains all the elements in  $S_j \cap \{\mathbb{S}_i\}$ . For example for  $S_1 = \{3,5,7\}$ ,  $P_{\mathbb{S}_4}^1 = 345$ .

$$
p _ {i} = \max  _ {i \in [ n ]} \left(\left| P _ {\mathbb {S} _ {i}} ^ {j} \right| - \left| S _ {j} \cap \{\mathbb {S} _ {i} \} \right|\right) \tag {10}
$$

The objective is to find a scheduling for  $J$  such that it minimizes the makespan, i.e., the completion time of the job. Note that  $p_n = \max_i p_i$ , hence the problem reduces to minimizing  $p_n$ .

Lemma 5. The aforementioned job shop scheduling problem with sequence-dependent processing time is NP-hard.

Proof. Consider the following instantiation of the sequence-dependent job shop scheduling problem where the processing time is given by  $p_i = p_{i-1} + w_{kl}, p_1 = 0$  where  $\mathbb{S}_i[i-1] = k$ ,  $\mathbb{S}_i[i] = l$  and  $w_{ij}, j \in S_i$  represents some associated weight. This problem is equivalent to the travelling salesman problem (TSP) Balas (2008) and is therefore, NP-hard. Thus, our aforementioned job shop scheduling problem is also clearly NP-hard.

Reduction: Let the  $n$  subsets  $S_{i}$  correspond to the groups in  $\mathcal{G}$ . Clearly, minimizing  $\omega_{\mathcal{G}}^{\sigma}$  minimizes  $p_n$ . Hence, the optimal reference permutation gives the solution to the scheduling problem as well.

![](images/5627b43c00bcdd6af03d10f7c044a331e5a9b0facd149c9999cd875b8dd81ea1.jpg)

![](images/f656083b93019fb41352e24ef5eb77f22593cb1f411768b536dec75efe764ffd.jpg)  
(b) BFS reference permutation  $\sigma_0$  
Figure 6: Illustration of Alg. 1

# A.10 Illustration of Alg. 1

We now provide a small-scale step-by-step example of how Alg. 1 operates.

Fig. 6a is an example of a grouping  $\mathcal{G}$  on a dataset of  $n = 8$  elements. The group of  $\mathsf{DO}_i$  includes  $i$  and its neighbors. For instance,  $G_{8} = \{8,3,5\}$ . To build a reference permutation, Alg. 1 starts at the index with the largest group,  $i = 5$  (highlighted in purple), with  $G_{5} = \{5,2,3,8,4\}$ . As shown in Figure 6b, the  $\sigma_0$  is then constructed by following a

BFS traversal from  $i = 5$ . Each  $j \in G_5$  is visited, queuing up the neighbors of each  $j \in G_5$  that haven't been visited along the way, and so on. The algorithm completes after the entire graph has been visited.

The goal is to produce a reference permutation in which the width of each group in the reference permutation  $\omega_{i}$  is small. In this case, the width of the largest group  $G_{5}$  is as small as it can be  $\omega_{5} = 5 - 1 = 4$ . However, the width of  $G_{4} = \{4,5,7\}$  is the maximum possible since  $\sigma^{-1}(5) = 1$  and  $\sigma^{-1}(7) = 8$ , so  $\omega_{4} = 7$ . This is difficult to avoid when the maximum group size is large as compared to the full dataset size  $n$ . Realistically, we expect  $n$  to be significantly larger, leading to relatively smaller groups.

With the reference permutation in place, we compute the sensitivity:

$$
\begin{array}{l} \Delta (\sigma_ {0}: \mathfrak {s}, \mathcal {G}) = \frac {\omega_ {4} (\omega_ {4} + 1)}{2} \\ = 2 8 \\ \end{array}
$$

Which lets us set  $\theta = \frac{\alpha}{28}$  for any given  $\alpha$  privacy value. To reiterate, lower  $\theta$  results in more randomness in the mechanism.

We then sample the permutation  $\hat{\sigma} = \mathbb{P}_{\theta ,\mathbf{d}}(\sigma_0)$ . Suppose

$$
\hat {\sigma} = \left[ \begin{array}{c c c c c c} 3 & 2 & 5 & 4 & 8 & 1 & 7 & 6 \end{array} \right]
$$

Then, the released  $\mathbf{z}$  is given as

$$
\begin{array}{l} \mathbf {z} = \sigma^ {*} = \sigma^ {- 1} \hat {\sigma} (\mathbf {y}) \\ = \left[ y _ {1} y _ {2} y _ {5} y _ {8} y _ {3} y _ {7} y _ {6} y _ {4} \right] \\ \end{array}
$$

One can think of the above operation as follows. What was 5 in the reference permutation  $(\sigma_0(1) = 5)$  is 3 in the sampled permutation  $(\hat{\sigma}(1) = 3)$ . So, index 5 corresponding to  $\mathsf{DO}_5$  now holds  $\mathsf{DO}_3$ 's noisy data  $y_3$ . As such, we shuffle mostly between members of the same group, and minimally between groups.

The runtime of this mechanism is dominated by the Repeated Insertion Model sampler Doignon et al. (2004), which takes  $\mathcal{O}(n^2)$  time. It is very possible that there are more efficient samplers available, but RIM is a standard and simple to implement for this first proposed mechanism. Additionally, the majority of this is spent computing sampling parameters which can be stored in advanced with  $\mathcal{O}(n^2)$  memory. Furthermore, sampling from a Mallows model with some reference permutation  $\sigma_0$  is equivalent to sampling from a Mallows model with the identity permutation and applying it to  $\sigma_0$ . As such, permutations may be sampled in advanced, and the runtime is dominated by computation of  $\sigma_0$  which takes  $\mathcal{O}(|V| + |E|)$  time (the number of veritces and edges in the graph).

# A.11 Proof of Thm. 4.3

Theorem 4.3 Alg. 1 is  $(\alpha, \mathcal{G})$ - $d_{\sigma}$  private.

Proof. The proof follows from Prop. 3. Having computed the sensitivity of the reference permutation  $\sigma_0, \Delta$ , and set  $\theta = \alpha / \Delta$ , we are guaranteed by Property 3 that shuffling according to the permutation  $\hat{\sigma}$  guarantees  $(\alpha, \mathcal{G}) - d_{\sigma}$  privacy.

# A.12 Proof of Thm. 4.4

Theorem 4.4 Alg. 1 satisfies  $(\alpha', \mathcal{G}')$ - $d_{\sigma}$  privacy for any group assignment  $\mathcal{G}'$  where  $\alpha' = \alpha \frac{\Delta(\sigma_0: \mathring{\delta}, \mathcal{G}')}{\Delta(\sigma_0: \mathring{\delta}, \mathcal{G})}$ .

Proof. Recall from Property 3 that we satisfy  $(\alpha, \mathcal{G}) d_{\sigma}$ -privacy by setting  $\theta = \alpha / \Delta(\sigma_0: \mathfrak{d}, \mathcal{G})$ . Given alternative grouping  $\mathcal{G}'$  with sensitivity  $\Delta(\sigma_0: \mathfrak{d}, \mathcal{G}')$ , this same mechanism provides

$$
\begin{array}{l} \alpha^ {\prime} = \frac {\theta}{\Delta (\sigma_ {0} : \mathfrak {s} , \mathcal {G} ^ {\prime})} \\ = \frac {\alpha / \Delta (\sigma_ {0} : \mathfrak {d} , \mathcal {G})}{\Delta (\sigma_ {0} : \mathfrak {d} , \mathcal {G} ^ {\prime})} \\ = \alpha \frac {\Delta (\sigma_ {0} : \mathfrak {d} , \mathcal {G} ^ {\prime})}{\Delta (\sigma_ {0} : \mathfrak {d} , \mathcal {G})} \\ \end{array}
$$

![](images/e488debefb47a66c55fb16e752542352a4d9734db82a91591897b57f3bc292e7.jpg)

# A.13 Formal Utility Analysis of Alg. 1

Theorem A.4. For a given set  $S \subset [n]$  and Hamming distance metric,  $\mathfrak{d}_H(\cdot)$ , Alg. 1 is  $(\eta, \delta)$ -preserving for  $\delta = \frac{1}{\psi(\theta, \mathfrak{d}_H)} \sum_{h=2k+1}^{n} (e^{-\theta \cdot h} \cdot c_h)$  where  $k = \lceil (1 - \eta) \cdot |S| \rceil$  and  $c_h$  is the number of permutations with Hamming distance  $h$  from the reference permutation that do not preserve  $\eta \%$  of  $S$  and is given by

$$
c_{h} = \sum_{j = k + 1}^{\max (l_{s},\lfloor h / 2\rfloor)}\binom {l_{s}}{j}\cdot \binom {n - l_{s}}{j}\cdot \left[ \begin{array}{c}\min (l_{s} - j,h - 2j)\\ \sum_{i = 0}^{i}\\ \binom {l_{s} - j}{i} \end{array} \right]
$$

$$
\left. \cdot \binom {i + j} {j} \cdot f (i, j) \cdot \binom {n - l _ {s} - j} {h - 2 j - i} \cdot f (h - 2 j - i, j)! \right]
$$

$$
f (i, 0) =! i, f (0, q) = q!
$$

$$
f (i, j) = \sum_ {q = 0} ^ {\min  (i, j)} \left[ \binom {i} {q} \cdot \binom {j} {j - q} \cdot j! \cdot f (i - q, q) \right]
$$

$$
l _ {s} = | S |, k = (1 - \eta) \cdot l _ {s},! n = \left\lfloor \frac {n !}{e} + \frac {1}{2} \right\rfloor
$$

Proof. Let  $l_s = |S|$  denote the size of the set  $S$  and  $k = \lceil (1 - \eta) \cdot l_S \rceil$  denote the maximum number of correct values that can be missing from  $S$ . Now, for a given permutation  $\sigma \in \mathrm{S}_n$ , let  $h$  denote its Hamming distance from the reference permutation  $\sigma_0$ , i.e.,  $h = \mathfrak{d}_H(\sigma, \sigma_0)$ . This means that  $\sigma$  and  $\sigma_0$  differ in  $h$  indices. Now,  $h$  can be analysed in the following two cases,

Case I.  $h\leq 2k + 1$

For  $(1 - \eta)$  fraction of indices to be removed from  $S$ , we need at least  $k + 1$  indices from  $S$  to be replaced by  $k + 1$  values from outside  $S$ . This is clearly not possible for  $h \leq 2k + 1$ . Hence, here  $c_h = 0$ .

Case II.  $h > 2k$

For the following analysis we consider we treat the permutations as strings (multi-digit numbers are treated as a single string character). Now, Let  $\mathbb{S}_{\sigma_0}$  denote the non-contiguous substring of  $\sigma_0$  such that it consists of all the elements of  $S$ , i.e.,

$$
| \mathbb {S} | = l _ {S} \tag {11}
$$

$$
\forall i \in [ l _ {S} ], \mathbb {S} _ {\sigma_ {0}} [ i ] \in S \tag {12}
$$

Let  $\mathbb{S}_{\sigma}$  denote the substring corresponding to the positions occupied by  $\mathbb{S}_{\sigma_0}$  in  $\sigma$ . Formally,

$$
\left| \mathbb {S} _ {\sigma} \right| = l _ {S} \tag {13}
$$

$$
\forall i \in [ l _ {S} ], \mathbb {S} _ {\sigma_ {0}} [ i ] = \sigma \left(\sigma_ {0} ^ {- 1} \left(\mathbb {S} _ {\sigma_ {0}} [ i ]\right)\right) \tag {14}
$$

For example, for  $\sigma_0 = (12354781096)$ ,  $\sigma = (13278546109)$  and  $S = \{2,4,5,8\}$ , we have  $\mathbb{S}_{\sigma_0} = 2548$  and  $S_{\sigma} = 3784$  where  $h = \mathfrak{d}_H(\sigma, \sigma_0) = 9$ . Let  $\{\mathbb{S}_{\sigma}\}$  denote the set of the elements of string  $\mathbb{S}_{\sigma}$ . Let  $A$  be the set of characters in  $\mathbb{S}_{\sigma}$  such that they do not belong to  $S$ , i.e.,  $A = \{\mathbb{S}_{\sigma}[i] | \mathbb{S}_{\sigma}[i] \notin S, i \in [l_S]\}$ . Let  $B$  be the set of characters in  $\mathbb{S}_{\sigma}$  that belong to  $S$  but differ from  $\mathbb{S}_{\sigma_0}$  in position, i.e.,  $B = \{\mathbb{S}_{\sigma}[i] | \mathbb{S}_{\sigma}[i] \in S, \mathbb{S}_{\sigma}[i] \neq \mathbb{S}_{\sigma_0}[i], i \in [l_S]\}$ . Additionally, let  $C = S - \{\mathbb{S}_{\sigma}\}$ . For instance, in the above example,  $A = \{3,7\}$ ,  $B = \{4,8\}$ ,  $C = \{2,5\}$ . Now consider an initial arrangement of  $p + m$  distinct objects that are subdivided into two types -  $p$  objects of Type A and  $m$  objects of Type B. Let  $f(p, m)$  denote the number of permutations of these  $p + m$  objects such that the  $m$  Type B objects can occupy any position but no object of Type A can occupy its original position. For example, for  $f(p, 0)$  this becomes the number of derangements denoted as!  $p = \left\lfloor \frac{p!}{e} + \frac{1}{2} \right\rfloor$ . Therefore,  $f(|B|, |A|)$  denotes the number of permutations of  $\mathbb{S}_{\sigma}$  such that  $\mathfrak{d}_H(\mathbb{S}_{\sigma_0}, \mathbb{S}_{\sigma}) = |A| + |B|$ . This is because if elements of  $B$  are allowed to occupy their original position then this will reduce the Hamming distance.

Now, let  $\bar{\mathbb{S}}_{\sigma}$  ( $\bar{\mathbb{S}}_{\sigma_0}$ ) denote the substring left out after extracting from  $\mathbb{S}_{\sigma}$  ( $\mathbb{S}_{\sigma_0}$ ) from  $\sigma$  ( $\sigma_0$ ). For example,  $\bar{\mathbb{S}}_{\sigma} = 1256109$  and  $\bar{\mathbb{S}}_{\sigma_0} = 1371096$  in the above example. Let  $D$  be the set of elements outside of  $S$  and  $A$  that occupy different positions in  $\bar{\mathbb{S}}_{\sigma}$  and  $\bar{\mathbb{S}}_{\sigma_0}$  (thereby contributing to the hamming distance), i.e.,  $D = \{\bar{\mathbb{S}}_{\sigma_0[i]}\mid \bar{\mathbb{S}}_{\sigma_0[i]}\notin S,\bar{\mathbb{S}}_{\sigma_0[i]}\neq \bar{\mathbb{S}}_{\sigma [i]},i\in [n - l_S]\}$ . For instance, in the above example  $D = \{9,6,10\}$ . Hence,  $h = \mathfrak{d}_H(\sigma ,\sigma_0) = |A| + |B| + |C| + |D|$  and clearly

$f(|D|, |C|)$  represents the number of permutations of  $\bar{\mathbb{S}}_{\sigma}$  such that  $\mathfrak{d}_H(\bar{\mathbb{S}}_{\sigma}, \bar{\mathbb{S}}_{\sigma_0}) = |C| + |D|$ . Finally, we have

$$
c _ {h} = \sum_ {j = k + 1} ^ {\max  \left(l _ {s}, \lfloor h / 2 \rfloor\right)} \underbrace {\binom {l _ {s}} {j}} _ {\# \text {w a y s o f s e l e c t i n g s e t} C} \cdot \underbrace {\binom {n - l _ {s}} {j}} _ {\# \text {w a y s o f s e l e c t i n g s e t} A} \cdot \left[ \right.
$$

$$
\sum_ {i = 0} ^ {\min  (l _ {s} - j, h - 2 j)} \underbrace {\left( \begin{array}{c} l _ {s} - j \\ i \end{array} \right)} _ {\text {# w a y s o f s e l e c t i n g s e t} B} \cdot f (i, j)
$$

$$
\cdot \underbrace {\left( \begin{array}{c} n - l _ {s} - j \\ h - 2 j - i \end{array} \right)} _ {\text {w a y s o f s e l e c t i n g s e t} D} \cdot f (h - 2 j - i, j) \Bigg ]
$$

Now, for  $f(i,j)$  let  $E$  be the set of original positions of Type A that are occupied by Type B objects in the resulting permutation. Additionally, let  $F$  be the set of the original positions of Type B objects that are still occupied by some Type B object. Clearly, Type B objects can occupy these  $|E| + |F| = m$  in any way they like. However, the type A objects can only result in  $f(p - q,q)$  permutations. Therefore,  $f(p,m)$  is given by the following recursive function

$$
f (p, 0) =! p
$$

$$
f (0, m) = m!
$$

$$
f(p,m) = \sum_{q = 0}^{\min p,m}\left(\underbrace{\binom{p}{q}}_{\# \text{ways of selecting set} E}\cdot \underbrace{\binom{m}{m - q}}_{\# \text{ways of selecting set} F}\right.
$$

$$
\cdot m! \cdot f (p - q, q) \Bigg)
$$

Thus, the total probability of failure is given by

$$
\delta = \frac {1}{\psi (\theta , \mathfrak {s} _ {H})} \sum_ {h = 2 k + 2} ^ {n} \left(e ^ {- \theta \cdot h} \cdot c _ {h}\right) \tag {15}
$$

![](images/5d10cf437d6e9c661fe102649b7afac53cfcafd71b59b0d6006171375055d0a1.jpg)

# A.14 Additional Experimental Details

# A.14.1 Evaluation of  $(\eta, \delta)$ -preservation

![](images/2b27efcc20a5670c8a1ee06dc494b70bc6fb7f98a000945a22458749c82957d7.jpg)  
(a) Variation with  $\alpha$

![](images/8724d4c94b378345bf8e7d0a9e43f3c4d9bc6d22968faa912c0408df5d077fdf.jpg)  
(b) Variation with  $\omega$ ;  $\alpha = 3$

![](images/6b23e393e82bc453cf7f94d0f3aa9bd3166cc18268d1143c2c04ef14d63209f6.jpg)  
Figure 7:  $(\eta, \delta)$ -Preservation Analysis  
(c) Variation with  $l_{S};\alpha = 3$

In this section, we evaluate the characteristics of the  $(\eta ,\delta)$  -preservation for Kendall's  $\tau$  distance  $\mathfrak{d}_{\tau}(\cdot ,\cdot)$

Each sweep of Fig. 7 fixes  $\delta = 0.01$ , and observes  $\eta$ . We consider a dataset of size  $n = 10K$  and a subset  $S$  of size  $l_{S}$  corresponding to the indices in the middle of the reference permutation  $\sigma_0$  (the actual value of the reference permutation is not significant for measuring preservation). For the rest of the discussion, we denote the width of a permutation by  $\omega$  for notational brevity. For each value of the independent axis, we generate 50 trials of the permutation  $\sigma$  from a Mallows model with the appropriate  $\theta$  (given the  $\omega$  and  $\alpha$  parameters). We then report the largest  $\eta$  (fraction of subset preserved) that at least  $99\%$  of trials satisfy.

In Fig. 7a, we see that preservation is highest for higher  $\alpha$  and increases gradually with declining width  $\omega$  and increasing subset size  $l_{s}$ .

Fig. 7b demonstrates that preservation declines with increasing width.  $\Delta$  increases quadratically with width  $\omega$  for  $\delta_{\tau}$ , resulting in declining  $\theta$  and increasing randomness. We also see that larger subset sizes result in a more gradual decline in  $\eta$ . This is due to the fact that the worst-case preservation (uniform random shuffling) is better for larger subsets. i.e. we cannot do worse than  $80\%$  preservation for a subset that is  $80\%$  of indices.

Finally, Fig. 7c demonstrates how preservation grows rapidly with increasing subset size. For large widths, we are nearly uniformly randomly permuting, so preservation will equal the size of the subset relative to the dataset size. For smaller widths, we see that preservation offers diminishing returns as we grow subset size past some critical  $l_{s}$ . For  $\omega = 30$ , we see that subset sizes much larger than a quarter of the dataset gain little in preservation.

# A.14.2 Adult Dataset

![](images/123f8e0536293d8aef66baa0462a10a31973972c016a7a8b2c5d18cd2e53478d.jpg)  
(a) Adult: Attack

![](images/52b0f95f2b16284a82a7e2f7fe0d0d439b03d4fcbfdf9ac8b1d582521486004a.jpg)  
(b) Adult: Attack  $(\alpha)$  
Figure 8: Adult dataset experiments

![](images/d96bf54b3b4547af572a00b3399ad65210c07944c12bd8fe434856f3e598443e.jpg)  
(c) Adult: Learnability

# A.15 Additional Related Work

In this section, we discuss the relevant existing work.

The anonymization of noisy responses to improve differential privacy was first proposed by Bittau et al. Bittau et al. (2017a) who proposed a principled system architecture for shuffling. This model was formally studied later in Erlingsson et al. (2019); Cheu et al. (2019). Erlingsson et al. Erlingsson et al. (2019) showed that for arbitrary  $\epsilon$ -LDP randomizers, random shuffling results in privacy amplification. Cheu et al. Cheu et al. (2019) formally defined the shuffle DP model and analyzed the privacy guarantees of the binary randomized response in this model. The shuffle DP model differs from our approach in two ways. First, it focuses completely on the DP guarantee. The privacy amplification is manifested in the form of a lower  $\epsilon$  (roughly a factor of  $\sqrt{n}$ ) when viewed in an alternative DP model known as the central DP model. Erlingsson et al. (2019); Cheu et al. (2019); Balle et al. (2019); Feldman et al. (2020); Bittau et al. (2017a); Balcer & Cheu (2020). However, our result caters to local inferential privacy. Second, the shuffle model involves an uniform random shuffling of the entire dataset. In contrast, our approach the granularity at which the data is shuffled is tunable which delineates a threshold for the learnability of the data.

A steady line of work has suded the inferential privacy setting Kasiviswanathan & Smith (2014); Kifer & Machanavajhala (2011); Ghosh & Kleinberg (2016); Dalenius (1977); Dwork & Naor (2010); Tschantz et al. (2020). Kifer et al. Kifer & Machanavajhala (2011) formally studied privacy degradation in the face of data correlations and later proposed a privacy framework, Pufferfish Kifer & Machanavajjhala (2014); Song et al. (2017); He et al. (2014), for analyzing inferential privacy. Subsequently, several other privacy definitions have also been proposed for the inferential privacy setting Liu et al. (2016); Yang et al. (2015); Chen et al. (2014); Zhu et al. (2015); Bassily et al. (2013). For instance, Gehrke et al. proposed a zero-knowledge privacy Gehrke et al. (2011, 2012) which is based on simulation semantics. Bhaskar et al. proposed noiseless privacy Bhaskar et al. (2011); Grining & Klonowski (2017) by restricting the set of prior distributions that the adversary may have access to. A recent work by Zhang et al. proposes attribute privacy Zhang et al. (2020) which focuses on the sensitive properties of a whole dataset. In another recent work, Ligett et al. study a relaxation of DP that accounts for mechanisms that leak some additional, bounded information about the database Ligett et al. (2020). Some early work in local inferential privacy include profile-based privacy Geumlek & Chaudhuri (2019) by Gehmke et al. where the problem setting comes with a graph of data generating distributions, whose edges encode sensitive pairs of distributions that should be made indistinguishable. In another work by Kawamoto et al., the authors propose distribution privacy Kawamoto & Murakami (2018) - local differential privacy for probability distributions. The major difference between our work and prior research is that we provide local inferential privacy through a new angle - data shuffling.

Finally, older works such as  $k$ -anonymity Sweeney (2002),  $l$ -diversity Machanavajjhala et al. (2007), and Anatomy Xiao & Tao (2006) and other Wong et al. (2010); Tassa et al. (2012); Xue et al. (2012); Choromanski et al. (2013); Doka et al. (2015) have studied the privacy risk of non-sensitive auxiliary information, or 'quasi identifiers' (QIs). In practice, these works focus on the setting of dataset release, where we focus on dataset collection. As such, QIs can be manipulated and controlled, whereas we place no restriction on the amount or type of auxiliary information accessible to the adversary, nor do we control it. Additionally, our work offers each individual formal inferential guarantees against informed adversaries, whereas those works do not. We emphasize this last point since formalized guarantees are critical for providing meaningful privacy definitions. As established by Kifer and Lin in An Axiomatic View of Statistical Privacy and Utility (2012), privacy definitions ought to at least satisfy post-processing and convexity properties which our formal definition does.