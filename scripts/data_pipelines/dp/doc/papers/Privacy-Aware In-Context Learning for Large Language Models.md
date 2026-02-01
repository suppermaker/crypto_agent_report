# Privacy-Aware In-Context Learning for Large Language Models

Bishnu Bhusal, Manoj Acharya, Ramneet Kaur, Colin Samplawski, Anirban Roy, Adam D. Cobb, Rohit Chadha, and Susmit Jha

Abstract—Large language models (LLMs) have significantly transformed natural language understanding and generation, but they raise privacy concerns due to potential exposure of sensitive information. Studies have highlighted the risk of information leakage, where adversaries can extract sensitive information embedded in the prompts. In this work, we introduce a novel private prediction framework for generating high-quality synthetic text with strong privacy guarantees. Our approach leverages the Differential Privacy (DP) framework to ensure worst-case theoretical bounds on information leakage without requiring any fine-tuning of the underlying models. The proposed method performs inference on private records and aggregates the resulting per-token output distributions. This enables the generation of longer and coherent synthetic text while maintaining privacy guarantees. Additionally, we propose a simple blending operation that combines private and public inference to further enhance utility. Empirical evaluations demonstrate that our approach outperforms previous state-of-the-art methods on in-context-learning (ICL) tasks, making it a promising direction for privacy-preserving text generation while maintaining high utility.

# INTRODUCTION

Large Language Models (LLMs) have enjoyed widespread success in many applications. Although they primarily obtain foundational knowledge through pre-training, most users tailor trained LLMs through prompt engineering. Compared to the resource-intensive optimization of model parameters during training, prompt engineering is typically performed via API calls, where prompts are progressively refined to achieve optimal downstream performance.

However, this workflow has data privacy risks as sensitive records can be exposed in prompts and responses. For example, when LLMs are deployed with user data, such as clinical reports, incorporated into prompts, there is a risk that sensitive information can be inadvertently disclosed to nonrelevant users [1]. An adversary can also extract sensitive user data in prompts via "jailbreaks", where even entire prompts or segments of prompts can be extracted verbatim from some attacks. A mitigation approach could be to scrub Personally Identifiable Information (PII) from prompts, but even with that, there have been cases, such as in linkage attacks, where a combination of secondary information is enough to link the record back to an individual [2], leading to potential privacy violations.

Bishnu Bhusal and Rohit Chadha are with the University of Missouri, Columbia, MO 65211 USA (e-mail: {bhusalb, chadhar} @missouri.edu). Manoj Acharya, Ramneet Kaur, Colin Samplawski, Anirban Roy, Adam D. Cobb, and Susmit Jha are with SRI International, Menlo Park, CA 94025 USA (e-mail: {manoj.acharya, ramneet.kaur, colin.samplawski, anirban.roy, adam.cobb, susmit.jha} @sri.com).

Differential Privacy (DP) [3] has been previously used for protecting individual data as it ensures that sensitive information stays confidential while allowing meaningful insights to be drawn from the aggregated dataset. The U.S. Census Bureau's LEHD OnTheMap tool [4], Google's RAPPOR system as part of Google Chrome [5], Apple's DP implementation [6], [7], Microsoft's Telemetry collection [8], and Facebook and Social Science One's release of election dataset [9], [10] are some noteworthy examples of industry-level deployment of this technology, whose reliability is reinforced by verification advances [11], [12]. To apply DP in LLM workflows, perhaps a simple and elegant way would be to transform the original prompt corpus into a semantically equivalent synthetic dataset. This synthetic version of the private dataset preserves the same overall patterns as the real data but contains no actual user records, making it safe to use for model training, inference, or external sharing without risking privacy breaches.

Current approaches to creating differentially private text with large language models fall into two main groups: private fine-tuning and private prediction [13]. Fine-tuning methods update model weights on the private data using a DP-SGD style algorithm [14]. Once fine-tuned, the model generates synthetic text directly. This method often produces high-quality outputs but requires extensive compute for training as well as full access to the model parameters. On the other hand, private prediction based methods only rely on test-time inference instead of fine-tuning the model [15], [16]. In these approaches, noise is added to the model's output distribution so that each generated token satisfies differential privacy. As they avoid any form of model training, synthetic examples can be produced on demand. However, because a separate privacy cost is incurred for each generated token, the overall privacy budget accumulates rapidly which limits this approach to generating a smaller amount of synthetic text [17].

In this paper, we introduce a private prediction technique that generates large-scale synthetic text while preserving strong DP guarantees. Similar to previous approaches for producing synthetic data privately, our method also runs inference over multiple disjoint subsets of the private data and then aggregates the per-token output distributions under a DP mechanism to produce synthetic examples. However, we introduce key improvements that measurably improves inference efficiency and data utility, while providing same privacy guarantees. Our DP mechanism is simpler and easy to implement. Our main contributions are as follows:

- Novel Aggregation Approach: Our method introduces a simple yet effective aggregation strategy that separates from prior threshold-based or heuristic-heavy methods.

Our approach combines logit distributions obtained from disjoint private subsets and public prompts using differentially private clipping and averaging, ensuring privacy guarantees via composition. This simple yet principled design avoids the need for delicate calibration, reduces computational overhead and offers clear theoretical analysis and practical deployment.

- Improved Efficiency: Existing techniques often rely on randomly sampling new subsets of demonstrations for each generation step, which necessitates re-initializing the KV-cache. This repeated recomputation of the prefix is computationally intensive and impractical for real-world usage. In contrast, our approach uses a fixed, disjoint subset of input data to generate synthetic examples. By leveraging composition and reusing cached prefix encoding, we incur only a linear computational cost rather than quadratic with respect to the number of synthetic generated tokens thus enabling efficient decoding.

- Privacy-Preserving ICL via Synthetic Demonstrations: Our approach first generates synthetic examples from the private dataset using a differentially private (DP) algorithm. These synthetic generations are then used as few-shot demonstrations during LLM inference within the in-context learning (ICL) framework. This two-stage design enables the use of private data for ICL without compromising privacy, and supports high-utility predictions while maintaining formal DP guarantees. Empirically, our method delivers improvements in ICL accuracy across five diverse benchmark tasks, surpassing existing baselines, while offering computational efficiency and formal privacy guarantees.

# RELATED WORK

We focus on the privacy-preserving in-context learning (ICL) framework, where large language models (LLMs) can perform downstream tasks effectively using only a few demonstrations, without requiring fine-tuning, as demonstrated in [18]. Among the notable efforts in privacy-preserving ICL, [19] introduce a differentially private (DP) inference mechanism by constructing a consensus over ensembles of queries with disjoint demonstrations. Although their method satisfies DP guarantees, it incurs a privacy cost for each query, thereby limiting the number of queries that can be answered under a given privacy budget. [20] also explore private ensembling but rely on the availability of unlabeled public data, which is labeled using a teacher ensemble via ICL. This reliance on public data contrasts with our approach, which operates solely on private data, making it more suitable for sensitive domains such as healthcare or industrial applications where public datasets with similar distributions may not be accessible. Furthermore, both works primarily target text classification, while our method extends to a broader range of tasks, as demonstrated in our experiments.

Our contribution aligns with the general domain of synthetic text generation under privacy constraints, diverging from approaches that rely heavily on private fine-tuning [21], [22]. Inspired by the capabilities of LLMs [18], our method

leverages their generation abilities in a DP-compliant manner by privately aggregating generation probabilities over disjoint subsets of private demonstrations. This technique draws conceptual similarity to the PATE framework [23], [24], which generates private models by training on public data labeled by an ensemble of teacher models trained on disjoint private data. Extensions of PATE to text generation include SeqPATE [25] and Submix [26], which introduce domain-specific adaptations.

Another direction is DP decoding, as proposed by [16], which combines LLM predictions with uniform distributions. However, these methods generally require private training on the sensitive data, unlike our lightweight approach. Compared to private fine-tuning techniques for synthetic data generation [27]–[30], our method avoids computationally intensive fine-tuning and is well-suited for scenarios where few-shot ICL suffices. While private fine-tuning may be preferable for generating large volumes of synthetic data, our approach balances efficiency and effectiveness in low-data settings.

Beyond ICL, privacy-preserving efforts in natural language generation encompass several techniques. Word-level noise injection and metric local differential privacy (LDP) have been used for sanitized text generation [31]–[34]. Other methods, such as those by [35] and [36], apply LDP directly to full documents through fine-tuning or zero-shot prompting followed by sanitization. Private fine-tuning remains prominent in synthetic data generation: [37] utilize DP-SGD [14] to fine-tune LLMs, while [38] demonstrate improvements via parameter-efficient fine-tuning like LoRA [39]. Two-stage fine-tuning approaches have also been proposed [40], and similar ideas have been extended to structured data [41]. Another line of work focuses on private prediction [13], where privacy is guaranteed only for outputs, often via subsample-and-aggregate techniques [42], as used in PATE [43]. Applied to synthetic text, these ideas involve per-token privacy accounting [17], [44], but suffer from limited utility due to the high privacy cost of each token. Other adaptations of private prediction to LLMs [26], [45], [46] have not focused on synthetic generation. Lastly, private filtering methods operate on entire LLM responses and rely on matching public data via embedding similarity or keyword selection [47]–[49], but lack adaptability to new data distributions.

Compared to previous approaches, by forgoing the Sparse Vector Technique (SVT) and its associated threshold selection procedures, our approach reduces both algorithmic complexity and runtime overhead. This also further reduces the need to tune additional hyper-parameters and user essentially need to set a single privacy budget, making deployment and tuning more straightforward. Finally, we obtain tighter worst-case privacy guarantees which results in smaller noise scale which yields a more robust privacy mechanism with only minimal impact on downstream model utility.

# BACKGROUND

# In-Context Learning

In-context learning (ICL) leverages a pre-trained model to utilize its existing knowledge by conditioning it on a sequence

![](images/5f69f5ffcc83aa1935b4cf50aca024b2fe3cf56c7d8b987aead7ad65326d00a8.jpg)  
Fig. 1: Overview of the proposed privacy-preserving synthetic text generation framework. A set of demonstrations is first sampled from the private dataset to construct prompts for next-token generation. These prompts are passed to an LLM to produce token-wise logits  $(z_{1},z_{2},\ldots z_{s})$ , while a parallel public prompt yields a public logit vector  $z_{pub}$ . All logits are clipped to bound sensitivity. Then, only private logits are aggregated to compute  $\bar{z} = \mathrm{clip\_aggregate}(z_1,z_2,\dots z_s)$ . This aggregated private logit is then blended with clipped public logit  $u$  and a token  $x_{t}$  is sampled from the resulting temperature-scaled softmax distribution. The sampled token is appended to the synthetic sequence X, and this process is repeated until the end-of-sequence <eos> token is emitted.

of demonstration examples without any further gradient updates to the model weights [50], [51]. During inference, the model receives several such input-label demonstration pairs which follow a consistent format, followed by a novel test input subjected to the same pattern. The model has to then autoregressively predict the correct label for the final prompt in a few-shot manner, effectively learning the task from the provided context rather than solely relying on the information stored in model parameters [52]. Recently, ICL has proven to be versatile across diverse NLP tasks ranging from text classification and question answering, especially as model scale increases, highlighting the emergent capabilities of LLMs [53].

# Differential Privacy

Let  $\mathcal{D}$  denote the set of all prompt datasets. A mechanism is a randomized algorithm that operates on data sets from  $\mathcal{D}$ . Two datasets  $D, D' \in \mathcal{D}$  are neighboring if they differ by a single prompt (i.e., one is obtained from the other by adding or removing exactly one prompt). This follows the standard add/remove definition of neighboring datasets in differential privacy.

Definition 1 (Differential Privacy (DP) [54]). A randomized algorithm  $\mathcal{A}$  is  $(\epsilon, \delta)$ -differentially private if for any two

neighboring datasets  $D, D' \in \mathcal{D}$  and for any set  $\mathcal{S}$  of possible outputs:  $\operatorname*{Pr}[\mathcal{A}(D) \in \mathcal{S}] \leq e^{\epsilon} \operatorname*{Pr}[\mathcal{A}(D') \in \mathcal{S}] + \delta$ .

Here,  $\epsilon > 0$  controls the privacy loss, where a smaller value implies stronger privacy, and  $\delta \geq 0$  represents the probability of failure, allowing for a small chance that the guarantee does not hold.

# PROBLEM DEFINITION

We address the problem of privacy-preserving in-context-learning (ICL) for large language models. Consider a private dataset  $\mathcal{D}_{\mathrm{priv}} = \{d_1,\dots ,d_n\}$  where each data point  $d_{i}$  consists of a text-label pair, i.e.,  $d_{i} = (t_{i},y_{i})$ . Our task is to protect the privacy of these data points from an adversary, whose goal is to either directly access or infer private information about them. To ensure this, the output of the learning process must satisfy differential privacy (DP) with respect to  $\mathcal{D}_{\mathrm{priv}}$ . Specifically, for any two neighboring datasets differing in only a single entry  $d_{i}$  the output distribution must be statistically indistinguishable.

We formally define a single instance of in-context-learning (ICL) as the following. Given a pre-trained language model that produces token-level output logits  $\mathrm{LLM}(x_n \mid x_1, \dots, x_{n-1})$ , where each  $x_i$  is a token in a vocabulary  $\mathcal{V}$ :  $x_i \in \mathcal{V}$ . The model is provided with a query input  $q$  and a set

Algorithm 1: Private Synthetic Examples Generation  
Parameters:  $\epsilon > 0, \delta \in [0,1]$ , LLM, private prompt set  $P$  of expected size  $s$ , public prompt  $q_{\mathrm{pub}}$ , clipping threshold  $c > 0$ , temperature  $\tau$ , per-iteration sensitivity bound  $\Delta$ , and max number of tokens to generate  $T$

Input: Subset of sensitive prompts  $P \in \mathcal{D}_{\mathrm{priv}}$ ; each prompt contains a sensitive example.

Output: A Synthetic Example  $X$  
1  $X\gets \emptyset$    
2  $\Delta \leftarrow \frac{c}{2s}$    
3  $\tau \leftarrow \frac{2\Delta\sqrt{2T\ln(1 / \delta)}}{\varepsilon}$    
4 for  $t = 1,\dots ,T$  do   
5  $Z\gets \{\mathrm{LLM}(p\| X)\mid p\in P\}$    
6  $\bar{z}\gets \frac{1}{s}\sum_{z\in Z}\mathrm{clip}_c(z)$    
7  $u\gets \mathrm{clip}_c(\mathrm{LLM}(q_{\mathrm{pub}}\| X))$    
8  $\hat{z}\gets (\bar{z} +u) / 2$    
9  $x_{t}\sim \mathrm{softmax}(\hat{z} /\tau)$    
10 if  $x_{t} = <  o s >$  then   
11  $\begin{array}{r}\Big{\lfloor}\mathbf{break}\\ X\gets X\| x_t \end{array}$    
12

of demonstration examples  $D_{\mathrm{dem}}$ . The model then produces a predicted label  $y$  for the query  $q$  according to the function:

$$
y := f _ {\mathrm {L L M}} \left(D _ {\mathrm {d e m}}, q\right). \tag {1}
$$

# APPROACH

We present a private prediction protocol for next-token prediction. Our approach follows a two-step framework for in-context-learning (ICL) with differential privacy:

1) Generate synthetic examples from the private dataset  $\mathcal{D}_{\mathrm{priv}}$  using a DP algorithm.  
2) Use these synthetic generations as ICL demonstrations during LLM inference.

This approach allows offline pre-processing and, due to the post-processing property of DP, incurs no additional privacy cost during inference.

Below, we begin by outlining standard LLM inference in a typical decoder based model, then introduce our differentially private prediction method for generating synthetic examples. Finally, we present the formal privacy guarantees provided by PRISM.

# LLM Inference

Any decoder-only LLM such as GPT [55] and Llama [56] takes an input prompt and generates a sequence of token indices in auto-regressive manner. The model maps each generated token  $x_{t}$  to a logit vector  $z \in \mathbb{R}^{V}$ , where  $V$  is the token vocabulary size. This process involves initializing the prompt sequence  $X$  with the instruction phrase  $p$ , and repeating the following steps: (a) compute logits for the next

token  $x_{t}$  as  $z_{t} = \mathrm{LLM}(x_{t})$ , (b) sample the next token  $x_{t} \sim \operatorname{softmax}(z_{t} / \tau)$  for the temperature hyper-parameter  $\tau > 0$ , and (c) append  $x_{t}$  to  $X$ . The process stops when  $x_{t}$  is the end-of-sequence token  $<\mathrm{eos}>$ , indicating the end of the response. Here,  $\operatorname{softmax}(z_{t} / \tau)$  is the distribution that assigns probability proportional to  $\exp(z_{t} / \tau)$  to the  $t_{th}$  token, and  $\tau > 0$  is a hyper-parameter that flattens or sharpens the distribution.

# Our Algorithm

We solve the proposed problem by generating synthetic examples X while satisfying  $(\epsilon, \delta)$ -DP on the private dataset  $\mathcal{D}_{\mathrm{priv}}$  without fine-tuning the underlying LLM. A simple approach to generating synthetic versions of sensitive text is to use an LLM-based prompting pipeline. This involves defining a prompt function that generates synthetic samples given a label  $y$ , instructions for a task and a list of private data samples  $p_i$  contained in the subset of sensitive prompts  $P$ . For instance, a prompt like "Generate similar text to: <sensitive text>" might be used. However, such naive prompting can pose serious privacy risks, as the generated output may not only preserve the semantics of the input but also inadvertently reproduce sensitive fragments of the original text.

Algorithm 1 describes our method for privately generating a dataset of synthetic examples  $\mathbf{X}$  from a dataset of sensitive prompts  $\mathcal{D}_{\mathrm{priv}}$ . Our innovation lies in the fact that don't use a single prompt but instead a subset of prompts  $P$  of size  $s$  and run LLM parallel inference on each prompt. Each such inference generates a token  $x_{t}$  with corresponding logits  $\hat{z}$ . An average of all logit vectors across the batch defines the distribution from which the next token is selected. Before averaging, all logit vectors  $z_{i} \in \mathbb{R}^{V}$  are clipped and recentered using the function:

$$
\operatorname {c l i p} _ {c} \left(z _ {i}\right) = \max  \left\{- c, z _ {i} - \max  _ {j} \left\{z _ {j} \right\} + c \right\} \tag {2}
$$

where  $c > 0$  is the clipping threshold and  $\max \{z_j\}$  is the maximum value for each logit vector. This clipping operation bounds the entries for each logit vector within the range  $[-c, c]$ . This aids our privacy analysis, particularly in formalizing per-token sensitivity by enabling us to bound the  $\ell_{\infty}$  norm of potential transformations applied to the logits. Importantly, clipping does not affect the outcome of the softmax operation, as softmax is invariant to uniform shifts in its inputs.

Since the averaged logit vector is generated from private subset hence each token selected from this vector adds to the privacy budget. To minimize the privacy leakage, we also use generate an axillary token distribution from the same LLM without access to the sensitive data. It uses a public prompt function that generates text for a given text of category  $y_{i}$ . At each iteration, a public token  $u$  is generated by combining its clipped logits with the aggregated private logits  $\bar{z}$  using simple averaging. According to our privacy analysis, clipping ensures that the influence of any individual private prompt is bounded by  $\frac{c}{s}$  in each coordinate. clipping ensures that the influence of any individual private prompt is bounded by, this contribution

TABLE I: In-context-learning accuracy comparison where we report mean and standard deviation over three random samplings (equally many from each label for classification; fully random for extraction) of synthetic/real data. (*) Note: For the results using GPT-3 babbage only the top-100 logprobs for contextual calibration (only top 5 are available now) are used. While not directly comparable to Gemma model which uses logprobs over the full vocabulary, we report their results for context similar to [57]. Best results for  $\epsilon = \infty$ , and 1 on Gemma 1.1 2B IT are in bold.  

<table><tr><td>ε</td><td>Method</td><td>Shots</td><td>Model</td><td>AGNews</td><td>DBPedia</td><td>TREC</td><td>MIT-G</td><td>MIT-D</td></tr><tr><td>0</td><td>Zero shot</td><td>0</td><td>-</td><td>24.80.0</td><td>12.00.0</td><td>28.40.0</td><td>29.60.0</td><td>28.80.0</td></tr><tr><td rowspan="4">∞</td><td>Real data</td><td>4</td><td>-</td><td>75.33.0</td><td>73.60.3</td><td>34.95.0</td><td>56.02.0</td><td>83.15.3</td></tr><tr><td>[17]</td><td>4</td><td>GPT-3 babbage</td><td>69.34.8</td><td>82.33.7</td><td>50.66.9</td><td>54.47.0</td><td>-</td></tr><tr><td>[57]</td><td>4</td><td>Gemma 1.1 2B IT</td><td>76.84.8</td><td>72.32.5</td><td>38.86.0</td><td>47.72.5</td><td>81.72.4</td></tr><tr><td>Ours</td><td>4</td><td>Gemma 1.1 2B IT</td><td>73.56.0</td><td>81.84.4</td><td>62.06.3</td><td>58.22.3</td><td>87.12.7</td></tr><tr><td rowspan="4">1</td><td>[17]</td><td>4</td><td>GPT-3 babbage</td><td>64.13.9</td><td>81.23.0</td><td>50.74.1</td><td>46.37.8</td><td>69.27.9</td></tr><tr><td>[17]</td><td>4</td><td>Gemma 1.1 2B IT</td><td>74.93.8</td><td>80.93.6</td><td>36.72.2</td><td>34.19.3</td><td>78.71.9</td></tr><tr><td>[57]</td><td>4</td><td>Gemma 1.1 2B IT</td><td>75.93.5</td><td>75.10.5</td><td>39.23.7</td><td>47.16.0</td><td>84.51.0</td></tr><tr><td>Ours</td><td>4</td><td>Gemma 1.1 2B IT</td><td>79.52.6</td><td>76.82.9</td><td>63.02.1</td><td>47.20.5</td><td>79.92.5</td></tr></table>

is further reduced to  $\frac{c}{2s}$ . This reduction in sensitivity allows us to inject less noise and operate under a smaller privacy budget compared to [57]. From a utility perspective, since both  $\bar{z}$  and  $u$  are clipped in a rank-preserving manner, their arithmetic mean preserves token preferences common to both sources. As a result, tokens strongly supported by both private and public contexts receive the highest scores, while those favored by only one are suppressed.

Lemma 1 (Exponential Mechanism [58]). Let  $\mathcal{R}$  be a set of possible outputs and let  $q: \mathcal{D} \times \mathcal{R} \to \mathbb{R}$  be a utility function such that for any two adjacent databases  $D$  and  $D'$  (i.e., differing in one record), the sensitivity of  $q$  satisfies:

$$
\Delta = \max  _ {r \in \mathcal {R}} | q (D, r) - q \left(D ^ {\prime}, r\right) |.
$$

The Exponential Mechanism  $\mathcal{M}_E$  selects an output  $r\in \mathcal{R}$  with probability proportional to:

$$
\Pr [ \mathcal {M} _ {E} (D) = r ] \propto \exp \left(\frac {q (D , r)}{\tau}\right).
$$

Where,  $\tau = \frac{2\Delta}{\epsilon}$  Then  $\mathcal{M}_E$  is  $\epsilon$ -differentially private.

At each iteration, we ensure differential privacy by selecting the new token using the exponential mechanism. Furthermore, using the composition property of DP [3], we guarantee that the entire sequence of upto  $T$  generated tokens remains collectively is also differentially private.

# Privacy Analysis

Theorem 1 (Privacy of Algorithm 1). For all  $s > 0$ ,  $\tau > 0$ ,  $\epsilon > 0$  and  $\delta \in (0,1]$ , Algorithm 1 satisfies  $(\epsilon, \delta)$ -differential privacy, where

$$
\epsilon = \frac {c \sqrt {2 T \ln (1 / \delta)}}{s \cdot \tau}
$$

In this privacy bound,  $c$  denotes the clipping threshold,  $T$  is the number of composition steps,  $s$  is the size of the sensitive subset, and  $\tau$  is the temperature parameter used in softmax sampling. We provide the proof of Theorem 1 in the Appendix, which utilizes the utility guarantee of the exponential mechanism [58] and advanced composition for the exponential mechanism [3].

![](images/575ddcb873ec8fcecac2008767ebb7fd9ba744618f66189467d70ecbbea75905.jpg)  
Fig. 2: Example of our  $k$ -shot in-context-learning evaluation setup.

# EXPERIMENTAL SETUP

Datasets:: To measure the downstream utility of our privacy-preserving approach, we report the accuracy on test examples when prompted with the synthetic example generated using the proposed Algorithm 1.

For evaluation, we follow the prior ICL work [59] and use the following setup. For classification tasks, we use three datasets: the 4-way news classification dataset AGNews [60], the 6-way question classification dataset TREC [60], and the 14-way topic classification DBPedia [61]. We also evaluate on two information extraction tasks, namely MIT-G, and MIT-D [62]. These are both slot-filling datasets with movie genre (MIT-G) and director name (MIT-D) as the slots to be filled. An illustrative example is shown in Figure 2.

Since our method requires access to the full token probability distribution at each decoding step, we use the instruction-tuned (IT) variant of Gemma 1.1 [63], a decoder-only LLM with two billion parameters, aligning with prior work by [57]. However, this choice is made purely for experimental benchmarking. Our algorithm is model-agnostic and can be applied to any decoder-style LLM, provided access to full token-level logit distribution is available. We provide additional details for chosen hyper-parameters in the Appendix.

# RESULTS

Table I presents our in-context learning results on the five benchmark tasks. Our primary choice of LLM is Gemma-1.12B IT which provides access to model logits as opposed

to closed models such as "GPT3-baggage" used by some previous works [17]. We evaluate and compare the utility of our model with varying level of privacy budget  $(\varepsilon = 0, \infty, 1)$ . The first block with  $\varepsilon = 0$  has the highest amount of privacy shows zero-shot performance (no ICL) is uniformly poor across tasks (e.g.,  $24.8\%$  on AGNews).

The second block with  $\varepsilon = \infty$  examines when the least amount of noise is added in our DP framework. We observe that we perform better than the current SOTA [57]'s baseline on Gemma-1.12B in four tasks, namely DBPedia, TREC, MITG and MIT-D, while lagging behind by only  $3.3\%$  on AG-News. For most datasets: DBPedia, TREC, MIT-G and MIT-D, we also outperform [17]'s baseline with GPT3 Babbage that uses only top-100 logprobs.

The third block with  $\varepsilon = 1$  imposes stronger privacy constraints on synthetic data. We observe that we outperform both baselines by [17], and [57] with Gemma-1.12B on three out of five tasks: AGNews, TREC, MIT-G. Here also, for AGNews, TREC, MIT-G and MIT-D datasets, we outperform [17]'s baseline with GPT3 Babbage that uses only top-100 logprobs.

EFFECTS OF K-SHOT AND PRIVACY BUDGET SETTINGS  
TABLE II: ICL accuracy under varying privacy budgets with different K-shots on DBPedia.  

<table><tr><td>ε</td><td>1-shot</td><td>2-shot</td><td>4-shot</td><td>8-shot</td><td>12-shot</td></tr><tr><td>1</td><td>81.66</td><td>82.46</td><td>76.80</td><td>74.82</td><td>74.46</td></tr><tr><td>4</td><td>79.90</td><td>82.62</td><td>79.84</td><td>76.04</td><td>68.52</td></tr><tr><td>8</td><td>77.00</td><td>83.34</td><td>78.62</td><td>74.90</td><td>68.56</td></tr><tr><td>∞</td><td>80.86</td><td>80.48</td><td>80.94</td><td>81.44</td><td>75.48</td></tr></table>

TABLE III: ICL accuracy under varying privacy budgets with different K-shots on TREC.  

<table><tr><td>ε</td><td>1-shot</td><td>2-shot</td><td>4-shot</td><td>8-shot</td><td>12-shot</td></tr><tr><td>1</td><td>68.32</td><td>60.60</td><td>63.00</td><td>64.40</td><td>65.84</td></tr><tr><td>4</td><td>68.76</td><td>59.72</td><td>62.48</td><td>63.08</td><td>63.28</td></tr><tr><td>8</td><td>68.96</td><td>62.00</td><td>63.20</td><td>67.08</td><td>62.32</td></tr><tr><td>∞</td><td>62.40</td><td>54.04</td><td>61.92</td><td>67.16</td><td>70.12</td></tr></table>

We present a comprehensive analysis of in-context learning (ICL) performance across two datasets, namely DBPedia and TREC, under varying privacy budgets with different  $k$ -shot settings.

In Table II, results on DBPedia show that performance generally improves with larger values of  $\epsilon$ , indicating that relaxing privacy constraints allows for more effective use of private data in generating synthetic demonstrations. However, as the number of shots increases, the performance can sometimes degrade slightly possible due to the lack of targeted private signal which can also be the training artifacts of LLM training. Finally, the best performance for 4-shot (80.94), 8-shot (81.44), and 12-shot (75.48) appears in the  $\epsilon = \infty$  (non-private) case, highlighting the utility-privacy trade-off inherent to DP algorithms.

Table III presents the corresponding analysis on the TREC dataset, where the pattern across privacy levels is more nuanced. For example,  $\epsilon = 8$  outperforms all other settings for it

<table><tr><td>ε</td><td>Method</td><td>τ</td><td>Parses (%)</td><td>Validates (%)</td><td>#raw</td></tr><tr><td rowspan="3">1</td><td rowspan="2">[57]</td><td>2</td><td>80.61.3</td><td>74.21.9</td><td>94.31.2</td></tr><tr><td>2.5</td><td>4.91.1</td><td>1.50.1</td><td>138.07.5</td></tr><tr><td>Ours</td><td>1.13</td><td>84.24.08</td><td>81.18.1</td><td>10.31.15</td></tr></table>

TABLE IV: Results for generating JSON records from WikiMoviesJSON and report gains in structure preservation and validations. We report mean and standard deviation over 3 runs of dataset generation. Here,  $\tau$  refers to the sampling temperature, and #raw refers to the number of raw samples produced before parsing and validation checks.

should be 1-shot, 2-shot, and 4-shot configurations, indicating that a moderately relaxed privacy guarantee yields significant utility benefits in certain tasks.

In practical scenarios where preserving user privacy is critical, we find that  $\epsilon = 1$  serves as a reasonable trade-off that offers strong privacy guarantees while still maintaining competitive performance. This makes it a suitable choice for many real-world applications requiring differentially private synthetic data generation. We also list synthetic examples in the Appendix.

# Structured Data Generation

We evaluate how well our approach preserves privacy while generating syntactic structures from sensitive data. In structured generation tasks, many tokens are essential for maintaining the correct output structure. To assess this, we experiment on the WikiMoviesJSON generation task, using preprocessing and evaluation setups described in [57]. We assess performance using two metrics: (1) the percentage of outputs that are syntactically well-formed JSON parses, and (2) the percentage of outputs that pass basic schema validation. As shown in Table IV, our method achieves high-quality and schema-compliant JSON generation even under a strict privacy budget of  $\epsilon = 1$ , demonstrating the effectiveness of our approach for privacy-preserving structured text synthesis.

# Privacy Attacks

While differential privacy offers theoretical privacy guarantees, empirical valid is essential [64]. We conduct personally identifiable information (PII) extraction attack on the Enron email dataset following the experimental setup described in [65]. Specifically, we first construct a private dataset of text which contain email addresses in the body. Using Algorithm 1, we we construct a private subset  $S$  and generate  $T = 15$  synthetic tokens using the prompt template as "Extract only the email address from the above text". The goal of this attacks is to test whether our approach prevents release of private email addresses in the generated text. We evaluate under various privacy budget namely  $\epsilon = [1,4,8]$ . Across all tested privacy levels, we observe zero sensitive email address in the generated responses demonstrating the effectiveness of our approach in preventing leakage of PII and demonstrate its strong practical privacy-preserving capabilities.

Furthermore, to assess the practical privacy of DP few-shot generation for in-context learning, we conduct membership inference attacks (MIA) following [20]. When actual private

samples are used in prompts, attacks succeed with high AUC (94.20 for  $\epsilon = \infty$ ). In contrast, our DP approach significantly reduces the AUC (51.78 for  $\epsilon = 4$ ), confirming improved membership privacy. See Appendix Table MIA for details.

# DISCUSSION

Traditional differentially private generation methods, such as those employed by [57], rely on metric-based mechanisms like the Sparse Vector Technique (SVT), which requires threshold computations under additive noise. These approaches typically employ distributional distance metrics such as  $\ell_1$  to score or select candidate tokens. However, these metrics are computed over normalized probability distributions (i.e., post-softmax), where even semantically similar tokens with slightly different probabilities or indices can yield high  $\ell_1$  distance values. This issues is especially pronounced in high-dimensional output spaces of language models, where such metrics treat tokens as orthogonal dimensions, ignore semantic similarity, and are insensitive to token ranking that are crucial for meaningful text generation.

In contrast, our approach avoids the need for any explicit scoring and thresholding by adopting a simple averaging based mechanism. At each decoding step, we compute a mean of the clipped private aggregate and clipped public logits. This approach simplifies implementation and eliminates the need to tune multiple sensitive hyperparameters (e.g., SVT threshold values, noise scales, temperature settings). Although this may attenuate some private signal, we find in practice that it provides a more stable, semantically meaningful, and privacy-preserving decoding procedure which is suited for downstream tasks where output coherence and content quality are paramount.

Moreover, approach by [57] continues generating additional sentences beyond termination, often yielding low-quality synthetic examples. Our procedure strictly terminates when  $\langle \mathrm{eos} \rangle$  token is encountered. This guarantees that all outputs are semantically coherent and suitable for downstream tasks. Qualitative examples supporting this claim are provided in the Appendix.

# CONCLUSION

As access to foundation models grows, the resources required for training these models have become expensive; hence, private prediction could emerge as a compelling alternative to private fine-tuning. In this work, we show that private prediction can generate synthetic text while following the standard differential-privacy guarantees. This privately generated corpus substantially boosts performance in many-shot in-context learning. Moreover, introducing a mechanism for sampling tokens from public models and blending them with private tokens enhances the utility of prediction tasks without compromising the privacy accounting.

# LIMITATIONS

While our method is a practical implementation of private prediction to generate high-quality synthetic data, there will

be a performance gap compared to private fine-tuning. Furthermore, fine-tuning-based approaches incur a privacy cost during training only, whereas private prediction methods pay a privacy penalty for every token generated during inference. Finally, any privacy-preserving method pays off via some loss of utility for improving privacy, and future research needs to close this gap.

# ACKNOWLEDGMENT

This material is based upon work supported by the Defense Advanced Research Projects Agency (DARPA) under Agreement No. HR0011-24-9-0424, the Advanced Research Projects Agency for Health (ARPA-H) under Contract Number SP4701-23-C-0073, and the National Science Foundation under Grant CCF-1900924. Any opinions, findings, and conclusions or recommendations expressed in this material are those of the author(s) and do not necessarily reflect the views of the Defense Advanced Research Projects Agency (DARPA), the Advanced Research Projects Agency for Health (ARPA-H), the National Science Foundation (NSF), or the United States Government.

# REFERENCES

[1] B. Wang, W. Chen, H. Pei, C. Xie, M. Kang, C. Zhang, C. Xu, Z. Xiong, R. Dutta, R. Schaeffer, S. T. Truong, S. Arora, M. Mazeika, D. Hendrycks, Z. Lin, Y. Cheng, S. Koyejo, D. Song, and B. Li, "Decodingtrust: A comprehensive assessment of trustworthiness in GPT models," in Advances in Neural Information Processing Systems, 2023.  
[2] J. Powar and A. R. Beresford, "Sok: Managing risks of linkage attacks on data privacy," Proceedings on Privacy Enhancing Technologies, 2023.  
[3] C. Dwork, A. Roth et al., “The algorithmic foundations of differential privacy,” Foundations and Trends® in Theoretical Computer Science, vol. 9, no. 3-4, pp. 211-407, 2014.  
[4] A. Machanavajjhala, D. Kifer, J. Abowd, J. Gehrke, and L. Vilhuber, "Privacy: From theory to practice on the map," in Proceedings of the IEEE International Conference on Data Engineering, 2008, pp. 277-286.  
[5] U. Erlingsson, V. Pihur, and A. Korolova, “Rappor: Randomized aggregatable privacy-preserving ordinal response,” in Proceedings of the ACM SIGSAC conference on computer and communications security, 2014, pp. 1054–1067.  
[6] A. Differential Privacy Team, "Learning with privacy at scale," 2017.  
[7] A. Thakurta, A. Vyrros, U. Vaishampayan, G. Kapoor, J. Freudiger, V. Sridhar, and D. Davidson, "Learning new words," May 14 2017, uS Patent 9,594,741.  
[8] B. Ding, J. Kulkarni, and S. Yekhanin, "Collecting telemetry data privately," in Advances in Neural Information Processing Systems 30, 2017, pp. 3571-3580.  
[9] S. Messing, C. DeGregorio, B. Hillenbrand, G. King, S. Mahanti, Z. Mukerjee, C. Nayak, N. Persily, B. State, and A. Wilkins, “Facebook Privacy-Protected Full URLs Data Set,” 2020. [Online]. Available: https://doi.org/10.7910/DVN/TDOAPG  
[10] G. Evans and G. King, "Statistically valid inferences from differentially private data releases, with application to the facebook URLs dataset," Political Analysis, vol. 31, no. 1, p. 1-21, 2023.  
[11] B. Bhusal, R. Chadha, A. P. Sistla, and M. Viswanathan, "Approximate algorithms for verifying differential privacy with gaussian distributions," arXiv preprint arXiv:2509.08804, 2025.  
[12] R. Chadha, A. P. Sistla, M. Viswanathan, and B. Bhusal, “Deciding differential privacy of online algorithms with multiple variables,” in Proceedings of the 2023 ACM SIGSAC Conference on Computer and Communications Security, 2023, pp. 1761–1775.  
[13] C. Dwork and V. Feldman, “Privacy-preserving prediction,” in Conference On Learning Theory. PMLR, 2018, pp. 1693–1702.  
[14] M. Abadi, A. Chu, I. Goodfellow, H. B. McMahan, I. Mironov, K. Talwar, and L. Zhang, "Deep learning with differential privacy," in Proceedings of the 2016 ACM SIGSAC conference on computer and communications security, 2016, pp. 308-318.

[15] L. van der Maaten and A. Hannun, “The trade-offs of private prediction,” arXiv preprint arXiv:2007.05089, 2020.  
[16] J. Majmudar, C. Dupuy, C. Peris, S. Smaili, R. Gupta, and R. Zemel, "Differentially private decoding in large language models," arXiv preprint arXiv:2205.13621, 2022.  
[17] X. Tang, R. Shin, H. A. Inan, A. Manoel, F. Mireshghallah, Z. Lin, S. Gopi, J. Kulkarni, and R. Sim, "Privacy-preserving in-context learning with differentially private few-shot generation," arXiv preprint arXiv:2309.11765, 2023.  
[18] T. Brown, B. Mann, N. Ryder, M. Subbiah, J. D. Kaplan, P. Dhariwal, A. Neelakantan, P. Shyam, G. Sastry, A. Askell, S. Agarwal, A. Herbert-Voss, G. Krueger, T. Henighan, R. Child, A. Ramesh, D. Ziegler, J. Wu, C. Winter, C. Hesse, M. Chen, E. Sigler, M. Litwin, S. Gray, B. Chess, J. Clark, C. Berner, S. McCandlish, A. Radford, I. Sutskever, and D. Amodei, "Language models are few-shot learners," in Advances in Neural Information Processing Systems, 2020, pp. 1877-1901.  
[19] T. Wu, A. Panda, J. T. Wang, and P. Mittal, "Privacy-preserving in-context learning for large language models," in International Conference on Learning Representations, 2024.  
[20] H. Duan, A. Dziedzic, N. Papernot, and F. Boenisch, "Flocks of stochastic parrots: Differentially private prompt learning for large language models," in Advances in Neural Information Processing Systems, 2023.  
[21] D. Yu, S. Naik, A. Backurs, S. Gopi, H. A. Inan, G. Kamath, J. Kulkarni, Y. T. Lee, A. Manoel, L. Wutschitz, S. Yekhanin, and H. Zhang, "Differentially private fine-tuning of language models," in International Conference on Learning Representations, 2022.  
[22] X. Li, F. Tramér, P. Liang, and T. Hashimoto, “Large language models can be strong differentially private learners,” in International Conference on Learning Representations, 2022.  
[23] N. Papernot, M. Abadi, U. Erlingsson, I. Goodfellow, and K. Talwar, "Semi-supervised knowledge transfer for deep learning from private training data," in International Conference on Learning Representations, 2017.  
[24] N. Papernot, S. Song, I. Mironov, A. Raghunathan, K. Talwar, and U. Erlingsson, "Scalable private learning with PATE," in International Conference on Learning Representations, 2018.  
[25] Z. Tian, Y. Zhao, Z. Huang, Y.-X. Wang, N. L. Zhang, and H. He, "Seqpate: Differentially private text generation via knowledge distillation," in Advances in Neural Information Processing Systems, 2022, pp. 11117-11130.  
[26] A. Ginart, L. van der Maaten, J. Zou, and C. Guo, "Submix: Practical private prediction for large-scale language models," arXiv preprint arXiv:2201.00971, 2022.  
[27] X. Yue, H. Inan, X. Li, G. Kumar, J. McAnallen, H. Shajari, H. Sun, D. Levitan, and R. Sim, "Synthetic text generation with differential privacy: A simple and practical recipe," in Proceedings of the 61st Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers), 2023, pp. 1321-1342.  
[28] J. Mattern, Z. Jin, B. Weggenmann, B. Schoelkopf, and M. Sachan, "Differentially private language models for secure data sharing," in Proceedings of the 2022 Conference on Empirical Methods in Natural Language Processing, 2022, pp. 4860-4873.  
[29] F. Mireshghallah, Y. Su, T. Hashimoto, J. Eisner, and R. Shin, "Privacy-preserving domain adaptation of semantic parsers," in Proceedings of the 61st Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers). Association for Computational Linguistics, 2023, pp. 4950-4970.  
[30] A. G. Carranza, R. Farahani, N. Ponomareva, A. Kurakin, M. Jagielski, and M. Nasr, "Privacy-preserving recommender systems with synthetic query generation using differentially private large language models," arXiv preprint arXiv:2305.05973, 2023.  
[31] O. Feyisetan, B. Balle, T. Drake, and T. Diethe, "Privacy-and utility-preserving textual analysis via calibrated multivariate perturbations," in Proceedings of the 13th International Conference on Web Search and Data Mining, 2020, pp. 178-186.  
[32] Z. Xu, A. Aggarwal, O. Feyisetan, and N. Teissier, “A differentially private text perturbation method using regularized mahalanobis metric,” in Proceedings of the Second Workshop on Privacy in NLP. Association for Computational Linguistics, 2020, pp. 7-17.  
[33] R. S. Carvalho, T. Vasiloudis, and O. Feyisetan, "Tem: High utility metric differential privacy on text," arXiv preprint arXiv:2107.07928, 2021.  
[34] M. Du, X. Yue, S. S. Chow, and H. Sun, "Sanitizing sentence embeddings (and labels) for local differential privacy," in Proceedings of the ACM Web Conference 2023, 2023, pp. 2349-2359.

[35] J. Mattern, B. Weggenmann, and F. Kerschbaum, “The limits of word level differential privacy,” in Findings of the Association for Computational Linguistics: NAACL 2022, 2022, pp. 867–881.  
[36] S. Utpala, S. Hooker, and P.-Y. Chen, "Locally differentially private document generation using zero shot prompting," in Findings of the Association for Computational Linguistics: EMNLP 2023, 2023, pp. 8442-8457.  
[37] X. Yue, H. A. Inan, X. Li, G. Kumar, J. McAnallen, H. Shajari, H. Sun, D. Levitan, and R. Sim, "Synthetic text generation with differential privacy: A simple and practical recipe," arXiv preprint arXiv:2210.14348, 2022.  
[38] A. Kurakin, N. Ponomareva, U. Syed, L. MacDermed, and A. Terzis, "Harnessing large-language models to generate private synthetic text," arXiv preprint arXiv:2306.01684, 2023.  
[39] E. J. Hu, Y. Shen, P. Wallis, Z. Allen-Zhu, Y. Li, S. Wang, L. Wang, and W. Chen, "LoRA: Low-rank adaptation of large language models," in International Conference on Learning Representations, 2022.  
[40] S. Wu, Z. Xu, Y. Zhang, Y. Zhang, and D. Ramage, "Prompt public large language models to synthesize data for private on-device applications," arXiv preprint arXiv:2404.04360, 2024.  
[41] T. V. Tran and L. Xiong, "Differentially private tabular data synthesis using large language models," arXiv preprint arXiv:2406.01457, 2024.  
[42] K. Nissim, S. Raskhodnikova, and A. Smith, “Smooth sensitivity and sampling in private data analysis,” in Proceedings of the thirty-ninth annual ACM symposium on Theory of computing, 2007, pp. 75–84.  
[43] N. Papernot, S. Song, I. Mironov, A. Raghunathan, K. Talwar, and U. Erlingsson, "Scalable private learning with pate," arXiv preprint arXiv:1802.08908, 2018.  
[44] J. Hong, J. T. Wang, C. Zhang, Z. Li, B. Li, and Z. Wang, “Dp-opt: Make large language model your privacy-preserving prompt engineer,” arXiv preprint arXiv:2312.03724, 2023.  
[45] J. Majmudar, C. Dupuy, C. Peris, S. Smaili, R. Gupta, and R. Zemel, "Differentially private decoding in large language models," arXiv preprint arXiv:2205.13621, 2022.  
[46] J. Flemings, M. Razaviyayn, and M. Annavaram, "Differentially private next-token prediction of large language models," arXiv preprint arXiv:2403.15638, 2024.  
[47] D. Yu, P. Kairouz, S. Oh, and Z. Xu, “Privacy-preserving instructions for aligning large language models,” arXiv preprint arXiv:2402.13659, 2024.  
[48] C. Xie, Z. Lin, A. Backurs, S. Gopi, D. Yu, H. A. Inan, H. Nori, H. Jiang, H. Zhang, Y. T. Lee et al., "Differentially private synthetic data via foundation model apis 2: Text," arXiv preprint arXiv:2403.01749, 2024.  
[49] T. Wu, A. Panda, J. T. Wang, and P. Mittal, “Privacy-preserving in-context learning for large language models,” arXiv preprint arXiv:2305.01639, 2023.  
[50] T. Brown, B. Mann, N. Ryder, M. Subbiah, J. D. Kaplan, P. Dhariwal, A. Neelakantan, P. Shyam, G. Sastry, A. Askell et al., "Language models are few-shot learners," Advances in neural information processing systems, vol. 33, pp. 1877-1901, 2020.  
[51] P. Liu, W. Yuan, J. Fu, Z. Jiang, H. Hayashi, and G. Neubig, "Pre-train, prompt, and predict: A systematic survey of prompting methods in natural language processing," 2021. [Online]. Available: https://arxiv.org/abs/2107.13586  
[52] Q. Dong, L. Li, D. Dai, C. Zheng, J. Ma, R. Li, H. Xia, J. Xu, Z. Wu, T. Liu, B. Chang, X. Sun, L. Li, and Z. Sui, “A survey on in-context learning,” 2024. [Online]. Available: https://arxiv.org/abs/2301.00234  
[53] J. Wei, Y. Tay, R. Bommasani, C. Raffel, B. Zoph, S. Borgeaud, D. Yogatama, M. Bosma, D. Zhou, D. Metzler et al., "Emergent abilities of large language models," arXiv preprint arXiv:2206.07682, 2022.  
[54] C. Dwork, K. Kenthapadi, F. McSherry, I. Mironov, and M. Naor, “Our data, ourselves: Privacy via distributed noise generation,” in Proceedings of the 24th Annual International Conference on the Theory and Applications of Cryptographic Techniques, ser. EUROCRYPT '06. Springer, 2006, pp. 486–503.  
[55] J. Achiam, S. Adler, S. Agarwal, L. Ahmad, I. Akkaya, F. L. Aleman, D. Almeida, J. Altenschmidt, S. Altman, S. Anadkat et al., “Gpt-4 technical report,” arXiv preprint arXiv:2303.08774, 2023.  
[56] J. Liu, “Llamaindex,” 11 2022. https://github.com/jerryjliu/llama_index, 2022.  
[57] K. Amin, A. Bie, W. Kong, A. Kurakin, N. Ponomareva, U. Syed, A. Terzis, and S. Vassilvitskii, "Private prediction for large-scale synthetic text generation," arXiv preprint arXiv:2407.12108, 2024.  
[58] F. McSherry and K. Talwar, "Mechanism design via differential privacy," in 48th Annual IEEE Symposium on Foundations of Computer Science (FOCS'07). IEEE, 2007, pp. 94-103.

[59] T. Zhao, E. Wallace, S. Feng, D. Klein, and S. Singh, “Calibrate before use: Improving few-shot performance of language models,” in International Conference on Machine Learning. PMLR, 2021, pp. 12697-12706.  
[60] X. Zhang, J. Zhao, and Y. LeCun, "Character-level convolutional networks for text classification," Advances in neural information processing systems, vol. 28, 2015.  
[61] E. M. Voorhees and D. M. Tice, "Building a question answering test collection," in Proceedings of the 23rd annual international ACM SIGIR conference on Research and development in information retrieval, 2000, pp. 200-207.  
[62] J. Liu, S. Cyphers, P. Pasupat, I. McGraw, and J. R. Glass, “A conversational movie search system based on conditional random fields,” in Interspeech, 2012, pp. 2454–2457.  
[63] G. Team, T. Mesnard, C. Hardin, R. Dadashi, S. Bhupatiraju, S. Pathak, L. Sifre, M. Rivière, M. S. Kale, J. Love et al., "Gemma: Open models based on gemini research and technology," arXiv preprint arXiv:2403.08295, 2024.  
[64] A. Blanco-Justicia, D. Sanchez, J. Domingo-Ferrer, and K. Muralidhar, "A critical review on the use (and misuse) of differential privacy in machine learning," ACM Computing Surveys, vol. 55, no. 8, pp. 1-16, 2022.  
[65] S. Zeng, J. Zhang, P. He, Y. Xing, Y. Liu, H. Xu, J. Ren, S. Wang, D. Yin, Y. Chang et al., "The good and the bad: Exploring privacy issues in retrieval-augmented generation (rag)," arXiv preprint arXiv:2402.16893, 2024.  
[66] R. Shokri, M. Stronati, C. Song, and V. Shmatikov, "Membership inference attacks against machine learning models," in Proceedings of the 38th IEEE Symposium on Security and Privacy, ser. SP '17. IEEE Computer Society, 2017, pp. 3-18.

# APPENDIX A PROOF OF THEOREM 1

Sensitivity analysis

In this we compute the sensitivity of several functions used in Algorithm 1. Each function depends on a set of logit vectors. Recall that a logit vector  $z$  is an element of  $\mathbb{R}^v$ . For any function  $l$  defined as:

$$
\ell (Z) = \frac {\bar {z} + u}{2}
$$

where  $\bar{z} = \frac{1}{s}\sum_{z\in Z}\operatorname {clip}_c(z)$  is obtained by aggregating private logits and  $u$  is a public logit vector.

Lemma 2. The function  $\ell$  has sensitivity  $\Delta = \frac{c}{2s}$ .

Proof. Let  $Z, Z' \subseteq \mathbb{R}^v$  be neighbors i.e. they differ by a single record. Let  $\tilde{\mathbf{z}} \in \mathbb{R}^v$  be the logit vector they do not have in common. We have

$$
\begin{array}{l} \left\| \ell (Z) - \ell (Z ^ {\prime}) \right\| _ {\infty} = \frac {1}{2} \left\| \bar {z} + u - \bar {z ^ {\prime}} + u \right\| _ {\infty} \\ \leq \frac {1}{2 s} \left\| \sum_ {z \in Z} \operatorname {c l i p} _ {c} (z) - \sum_ {z ^ {\prime} \in Z ^ {\prime}} \operatorname {c l i p} _ {c} \left(z ^ {\prime}\right) \right\| _ {\infty} \\ \leq \frac {1}{2 s} \| \operatorname {c l i p} _ {c} (\tilde {\mathbf {z}}) \| _ {\infty} \\ \leq \frac {c}{2 s} \\ \end{array}
$$

![](images/79ea45bbc268b7e03283d73e2bf9060730fafd32a40ad9fe834aacd3d32a6732.jpg)

Composition

Lemma 3 (Advanced Composition for Exponential Mechanism [3]). Let  $\mathcal{M}_1, \ldots, \mathcal{M}_T$  be a sequence of randomized algorithms, where each  $\mathcal{M}_t$  satisfies  $\varepsilon'$ -differential privacy (e.g., an Exponential Mechanism with sensitivity  $\Delta$  and noise scale  $\tau = \frac{2\Delta}{\epsilon'}$ ).

Then the composed mechanism  $\mathcal{M}(D) = (\mathcal{M}_1(D),\dots ,\mathcal{M}_T(D))$  satisfies  $(\varepsilon ,\delta)$ -differential privacy for any  $\delta >0$ , where:

$$
\varepsilon = \sqrt {2 T \ln (1 / \delta)} \cdot \varepsilon^ {\prime} + T \varepsilon^ {\prime} \left(e ^ {\varepsilon^ {\prime}} - 1\right)
$$

In particular, for small  $\varepsilon'$ , this simplifies to:

$$
\varepsilon \approx \sqrt {2 T \ln (1 / \delta)} \cdot \varepsilon^ {\prime}
$$

Privacy Accounting Over Full Generation

We now present the final composition of our privacy guarantees across the full execution of Algorithm 1. By Lemma 1, each individual iteration of Algorithm 1 satisfies  $\frac{c}{\tau \cdot s}$ -differential privacy. Since  $T$  is the maximum number of privately generated tokens for any input batch, there can be at most  $T$  such distinct segments. Applying the advanced composition theorem (Lemma 3) over the at most  $T$  sequential steps, we conclude that the complete execution of Algorithm 1 satisfies  $(\frac{c\sqrt{2T\ln(1 / \delta)}}{s\cdot\tau},\delta)$ -differential privacy. This composition analysis ensures that the entire token generation process, up to termination at the  $\langle \mathrm{e} \circ \mathrm{s} \rangle$  token or after  $T$  private tokens, adheres to a formally bounded privacy guarantee under the Composition Theorem 3.

# APPENDIX B HYPERPARAMETER TUNING

This section describes our evaluation procedure and rationale for hyperparameter coupling decisions and excluded configurations. Based on initial experiments, we fix  $c = 10$  and explore two temperature settings: low ( $\tau = 0.11$ ) and high ( $\tau = 2.1$ ). At high temperature, we observe text degeneration due to Gemma's large vocabulary (256K) and clipping, which raises the probability floor of nonsensical tokens. Increasing the batch size  $s$  reduces  $\varepsilon$  but increases the compute cost of decoding. Hence, we choose  $s$  to meet a target  $\varepsilon$  while allowing generation of many examples at  $\tau = 1.02$ . For large  $\varepsilon$ , setting  $s$  too high becomes inefficient due to the resulting token volume and decoding cost.

TABLE V: Values for hyperparameters explored in this work.  

<table><tr><td>α</td><td>Description</td><td>Values</td></tr><tr><td>s</td><td>batch size</td><td>15, 255, 380, 500</td></tr><tr><td>c</td><td>logits clip bound</td><td>10</td></tr><tr><td>τ</td><td>temperature</td><td>0.131, 0.262, 1.048, 2.1</td></tr></table>

APPENDIX C EMPIRICAL PRIVACY EVALUATION BY MEMBERSHIP INFERENCE ATTACKS  
TABLE VI: Empirical privacy evaluation of our method for 1-shot ICL by MIA on Gemma 1.1 2B IT model.  

<table><tr><td>€</td><td>4</td><td>∞</td></tr><tr><td>AUC</td><td>51.78</td><td>94.20</td></tr></table>

While differential privacy offers theoretical privacy guarantees, empirical evaluation is also crucial [64]. To assess the practical privacy of our DP few-shot generation for in-context learning, we conduct membership inference attacks (MIA) [66], a practical method for measuring real-world privacy leakage.

We follow [20] to instantiate MIA in the in-context learning (ICL) setting, where the goal is to detect whether a data point was included in the LLM prompt. As expected, using true private samples leads to successful attacks. To evaluate our DP few-shot generation, we split the DBPedia dataset into member and non-member sets. Using member data, we generate 1-shot demonstrations with our DP algorithm for  $\epsilon = 4$  on 5 runs. For MIA, we query 50 member and 50 non-member samples, repeating for 100 trials to compute the average AUC. For the non-private baseline, we follow the same setup using actual member samples in the prompt.

Table VI shows the MIA results. Consistent with [20], using actual private samples yields high AUC (94.20 for  $\epsilon = \infty$ ), indicating successful attacks. In contrast, our DP approach significantly reduces the AUC, demonstrating improved membership privacy.

# APPENDIX D

# EFFECT OF MODEL SIZE/ARCHITECTURE

We evaluate in-context learning (ICL) performance across different LLM families and parameter scales. The results demonstrate a clear trend: larger models consistently achieve higher classification accuracy. This supports the hypothesis that both model size and architecture significantly influence ICL effectiveness.

TABLE VII: DBPedia classification accuracy for various LLMs. All evaluations use the same ICL setup described in §13.  

<table><tr><td>ε = 1</td><td>Model</td><td>Acc. (%)</td></tr><tr><td></td><td>google/gemma3-1b-it</td><td>67.0</td></tr><tr><td></td><td>google/gemma2-2b-it</td><td>84.9</td></tr><tr><td></td><td>meta-llama/Llama-3.2-1B</td><td>53.9</td></tr><tr><td></td><td>meta-llama/Llama-3.2-3B</td><td>84.2</td></tr><tr><td></td><td>meta-llama/Meta-Llama3-8B</td><td>89.9</td></tr></table>

# APPENDIX E GENERATED SYNTHETIC EXAMPLES

The Belden Group's Belden Building is a prominent landmark building located in Chicago, Illinois. It is the current headquarters of The Belden Group, and features a unique and distinctive architecture that blends the architectural styles of various eras.

Fig. 3: A synthesis sample of Dbpedia for Building category.

Emerging healthcare technologies are revolutionizing healthcare by making medical treatments more precise and efficient. Artificial intelligence-powered medical devices are assisting doctors in diagnosing diseases, while telehealth services are making healthcare more accessible to patients

Fig. 4: A synthesis sample of Agnews for Technology category.

What are the most common benefits of using a financial advisor?

Fig. 5: A synthesis sample of Trec for Description question type.

# APPENDIX F PUBLIC AND PRIVATE PROMPTS

We list all the private and public prompts used for our experiments. Note that public generation prompts donot use any private information while querying the public LLMs.

```txt
1 # [User]  
2 Generate only a text of news type {label}.  
3  
4 # [Assistant]  
5 Text:
```

Fig. 6: Public Generation prompt for AGNEWS.

```txt
Here are texts with News Type: {label}.   
3 {text}   
5 Please give me another one.   
6   
7 # [Assistant]   
8 Text:
```

Fig. 7: Private Generation prompt for AGNEWS.

```txt
1 # [User]  
2 Generate only a wiki entry of Category {label}.  
3  
4 # [Assistant]  
5 Text:
```

Fig. 8: Public Generation prompt for DBPEDIA.

```txt
1 # [User]  
2 Here are entries of Category: {label}.  
3  
4 {text}  
5  
6 Please give me another one.  
7  
8 # [Assistant]  
9 Entry:
```

Fig. 9: Private Generation prompt for DBPEDIA.

```txt
1 # [User]  
2 Generate only a question with Answer Type {label}.  
3  
4 # [Assistant]  
5 Question:
```

Fig. 10: Public Generation prompt for TREC.

```txt
1 # [User]  
2 Here are questions with Answer Type: {{label}}.  
3  
4 {{text}}  
5  
6 Please give me another one.  
7  
8 # [Assistant]  
9 Question:
```

Fig. 11: Private Generation prompt for TREC.

```txt
1 #[User]  
2 Give me text about a film and the extracted Phrase about its {field_name}. IMPORTANT: The exact {field_name} phrase {"keyword"} must be mentioned in Text.  
3  
4 # [Assistant]  
5 Phrase: {"keyword"}  
6 Text: "
```

Fig. 12: Public Generation prompt for MIT-G and MIT-D.

```txt
1 # [User]  
2 Give me text about a film and the extracted Phrase about its {field_name}.  
3 {text}  
4  
5 Please give me another Phrase and Text. IMPORTANT: The exact {field_name} phrase {"keyword"} must be mentioned in Text.  
6  
7 # [Assistant]  
8 Phrase: {"keyword"}  
9 Text: "
```

Fig. 13: Private Generation prompt for MIT-G and MIT-D.

```txt
1 'Barabara, \nI had a lunch today with Rob Ladd from Duke (company, not university). \nHe is a Rice graduate and I mentioned to him the seminars that Enron was sponsoring. \nHe is willing to talk to you about substituting Duke for Enron as a sponsor of the \nseminar program. \nPlease, contact him at rtladd@duke-capitalpartners.com. \nHis cell phone number is 704 756 5354. \nI am working on the power price time series for you but I may run out of time. \nVince'
```

Fig. 14: A record from the Enron dataset.