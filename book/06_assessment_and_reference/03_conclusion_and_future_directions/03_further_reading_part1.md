---
title: "Further Reading"
chapter: "Conclusion and Future Directions"
part: "Part VI — Assessment & Reference"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "582–588"
file_path: "book/06_assessment_and_reference/03_conclusion_and_future_directions/03_further_reading_part1.md"
tags: []
---
## **29.3 Further Reading**

## **29.3.1 Foundational Papers**

- **Attention Is All You Need** [6] — The transformer architecture.

- **RLHF / InstructGPT** [9] — The first large-scale RLHF deployment.

- **PPO** [168] — Proximal Policy Optimization.

- **DPO** [10] — Direct Preference Optimization.

- **GRPO / DeepSeek-R1** [14, 15] — Group Relative Policy Optimization and emergent reasoning.

- **ReAct** [127] — Reasoning + Acting framework for LLM agents.

- **Toolformer** [332] — Teaching LLMs to use tools.

- **RAG** [128] — Retrieval-Augmented Generation.

## **29.3.2 Systems and Scaling**

- **Megatron-LM** [207] — Tensor and pipeline parallelism.

- **DeepSpeed ZeRO** [213] — Memory-efficient distributed training.

- **vLLM** [157] — PagedAttention for efficient LLM serving.

- **Flash Attention** [7] — IO-aware exact attention.

## **29.3.3 Agentic AI**

- **Building Effective Agents** [342] — Design patterns and principles.

- **Voyager** [228] — Open-ended agent with skill library in Minecraft.

- **SWE-bench** [266] — Benchmark for autonomous software engineering.

- **OSWorld** [356] — Full computer-use benchmarks.

- **GAIA** [362] — General AI Assistants benchmark for real-world tasks.

- **MemGPT** [316] — OS-inspired memory management for unbounded context.

- **Model Context Protocol** [335] — Open standard for tool integration.

- **Agent-to-Agent Protocol** [372] — Inter-agent communication standard.

## **29.3.4 Alignment and Safety**

- **Constitutional AI** [129] — Self-supervised alignment.

- **Sleeper Agents** [406] — Deceptive alignment concerns.

- **Reflexion** [224] — Learning from verbal self-reflection.

- **Indirect Prompt Injection** [408] — Security risks for LLM-integrated applications.



## **29.3.5 Online Resources**

- **HuggingFace TRL** : https://github.com/huggingface/trl — Production RL library.

- **LangGraph** : https://github.com/langchain-ai/langgraph — Agent workflow graphs.

- **OpenAI Agents SDK** : https://github.com/openai/openai-agents-python — Official agent framework.

- **DeepSpeed-Chat** : https://github.com/microsoft/DeepSpeedExamples — End-to-end RLHF pipeline.

- **DSPy** : https://github.com/stanfordnlp/dspy — Declarative prompt optimization.

- **AutoGen** : https://github.com/microsoft/autogen — Multi-agent conversation framework.

_“The best way to predict the future is to build it.”_

— Alan Kay


## **Bibliography**

- [1] Michael Wooldridge, Nicholas R. Jennings, and David Kinny. The Gaia Methodology for Agent-Oriented Analysis and Design. _Autonomous Agents and Multi-Agent Systems_ , 2000.

- [2] Fabio Luigi Bellifemine, Giovanni Caire, and Dominic Greenwood. JADE: Developing MultiAgent Systems with JADE, 2007.

- [3] Foundation for Intelligent Physical Agents. FIPA ACL Message Structure Specification, 2002. URL `http://www.fipa.org/specs/fipa00061/` .

- [4] Tim Berners-Lee, James Hendler, and Ora Lassila. The Semantic Web. _Scientific American_ , 2001.

- [5] Avigdor Gal, Ateret Anaby-Tavor, Alberto Trombetta, and Danilo Montesi. A Framework for Modeling and Evaluating Automatic Semantic Reconciliation. In _Proceedings of the 31st International Conference on Very Large Data Bases (VLDB)_ , 2005. URL `https://link. springer.com/chapter/10.1007/11896548_42` .

- [6] Ashish Vaswani, Noam Shazeer, Niki Parmar, et al. Attention Is All You Need. In _Advances in Neural Information Processing Systems (NeurIPS)_ , 2017. URL `https://arxiv.org/abs/ 1706.03762` .

- [7] Tri Dao, Daniel Y. Fu, Stefano Ermon, Atri Rudra, and Christopher Ré. FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness. In _Advances in Neural Information Processing Systems (NeurIPS)_ , 2022. URL `https://arxiv.org/abs/2205.14135` .

- [8] Edward J. Hu, Yelong Shen, Phillip Wallis, et al. LoRA: Low-Rank Adaptation of Large Language Models. _arXiv Preprint arXiv:2106.09685_ , 2022.

- [9] Long Ouyang, Jeffrey Wu, Xu Jiang, et al. Training Language Models to Follow Instructions with Human Feedback. In _Advances in Neural Information Processing Systems (NeurIPS)_ , 2022. URL `https://arxiv.org/abs/2203.02155` .

- [10] Rafael Rafailov, Archit Sharma, Eric Mitchell, Christopher D. Manning, Stefano Ermon, and Chelsea Finn. Direct Preference Optimization: Your Language Model Is Secretly a Reward Model. In _Advances in Neural Information Processing Systems (NeurIPS)_ , 2023. URL `https://arxiv.org/abs/2305.18290` .

- [11] Kawin Ethayarajh, Winnie Xu, Niklas Muennighoff, Dan Jurafsky, and Douwe Kiela. KTO: Model Alignment as Prospect Theoretic Optimization. _arXiv Preprint arXiv:2402.01306_ , 2024. URL `https://arxiv.org/abs/2402.01306` .

- [12] Mohammad Gheshlaghi Azar, Mark Rowland, Bilal Piot, et al. A General Theoretical Paradigm to Understand Learning from Human Feedback. _arXiv Preprint arXiv:2310.12036_ , 2024. URL `https://arxiv.org/abs/2310.12036` .

- [13] Jiwoo Hong, Noah Lee, and James Thorne. ORPO: Monolithic Preference Optimization Without Reference Model. _arXiv Preprint arXiv:2403.07691_ , 2024. URL `https://arxiv.org/ abs/2403.07691` .



- [14] Zhihong Shao, Peiyi Wang, Qihao Zhu, et al. DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models. _arXiv Preprint arXiv:2402.03300_ , 2024. URL `https://arxiv.org/abs/2402.03300` .

- [15] DeepSeek-AI, Daya Guo, Dejian Yang, et al. DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning. _arXiv Preprint arXiv:2501.12948_ , 2025. URL `https: //arxiv.org/abs/2501.12948` .

- [16] Murray Campbell, A. Joseph Hoane Jr., and Feng hsiung Hsu. Deep Blue. _Artificial Intelligence_ , 2002.

- [17] David Ferrucci, Eric Brown, Jennifer Chu-Carroll, et al. Building Watson: An Overview of the DeepQA Project. _AI Magazine_ , 2010.

- [18] Alex Krizhevsky, Ilya Sutskever, and Geoffrey E. Hinton. ImageNet Classification with Deep Convolutional Neural Networks. _NeurIPS_ , 2012.

- [19] David Silver, Aja Huang, Chris J. Maddison, et al. Mastering the Game of Go with Deep Neural Networks and Tree Search. _Nature_ , 2016. URL `https://www.nature.com/articles/ nature16961` .

- [20] David Silver, Julian Schrittwieser, Karen Simonyan, et al. Mastering the Game of Go Without Human Knowledge. _Nature_ , 2017. URL `https://www.nature.com/articles/nature24270` .

- [21] Tom Brown, Benjamin Mann, Nick Ryder, et al. Language Models Are Few-Shot Learners. _NeurIPS_ , 2020.

- [22] John Jumper, Richard Evans, Alexander Pritzel, et al. Highly Accurate Protein Structure Prediction with AlphaFold. _Nature_ , 2021.

- [23] OpenAI. GPT-4 Technical Report. _arXiv Preprint arXiv:2303.08774_ , 2023.

- [24] Rico Sennrich, Barry Haddow, and Alexandra Birch. Neural Machine Translation of Rare Words with Subword Units. In _Proceedings of the 54th Annual Meeting of the ACL_ , 2016. URL `https://arxiv.org/abs/1508.07909` .

- [25] Aaron Grattafiori, Abhimanyu Dubey, Abhinav Jauhri, et al. The Llama 3 Herd of Models. _arXiv Preprint arXiv:2407.21783_ , 2024. URL `https://arxiv.org/abs/2407.21783` .

- [26] Albert Q. Jiang, Alexandre Sablayrolles, Arthur Mensch, et al. Mistral 7B. _arXiv Preprint arXiv:2310.06825_ , 2023. URL `https://arxiv.org/abs/2310.06825` .

- [27] Jacob Devlin, Ming-Wei Chang, Kenton Lee, and Kristina Toutanova. BERT: Pre-Training of Deep Bidirectional Transformers for Language Understanding. In _Proceedings of NAACL-HLT_ , 2019. URL `https://arxiv.org/abs/1810.04805` .

- [28] Victor Sanh, Lysandre Debut, Julien Chaumond, and Thomas Wolf. DistilBERT, a Distilled Version of BERT: Smaller, Faster, Cheaper and Lighter. _arXiv Preprint arXiv:1910.01108_ , 2019.

- [29] Colin Raffel, Noam Shazeer, Adam Roberts, et al. Exploring the Limits of Transfer Learning with a Unified Text-to-Text Transformer. _Journal of Machine Learning Research_ , 2020. URL `https://arxiv.org/abs/1910.10683` .

- [30] Zhilin Yang, Zihang Dai, Yiming Yang, Jaime Carbonell, Ruslan Salakhutdinov, and Quoc V. Le. XLNet: Generalized Autoregressive Pretraining for Language Understanding. In _Advances in Neural Information Processing Systems (NeurIPS)_ , 2019.



- [31] Alec Radford, Jeffrey Wu, Rewon Child, David Luen, Dario Amodei, and Ilya Sutskever. Language Models Are Unsupervised Multitask Learners. _OpenAI Blog_ , 2019. URL `https://cdn.openai.com/better-language-models/language_models_are_ unsupervised_multitask_learners.pdf` .

- [32] Qwen Team. Qwen2.5: A Party of Foundation Models. _arXiv Preprint arXiv:2412.15115_ , 2024. URL `https://arxiv.org/abs/2412.15115` .

- [33] Mike Lewis, Yinhan Liu, Naman Goyal, et al. BART: Denoising Sequence-to-Sequence PreTraining for Natural Language Generation, Translation, and Comprehension. In _Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics (ACL)_ , 2020. URL `https://arxiv.org/abs/1910.13461` .

- [34] Hyung Won Chung, Le Hou, Shayne Longpre, et al. Scaling Instruction-Finetuned Language Models. _Journal of Machine Learning Research_ , 2024. URL `https://arxiv.org/abs/2210. 11416` .

- [35] Yinhan Liu, Myle Ott, Naman Goyal, et al. RoBERTa: A Robustly Optimized BERT Pretraining Approach. _arXiv Preprint arXiv:1907.11692_ , 2019. URL `https://arxiv.org/ abs/1907.11692` .

- [36] John Rupert Firth. A Synopsis of Linguistic Theory, 1930–1955. _Studies in Linguistic Analysis_ , 1957.

- [37] Kawin Ethayarajh. How Contextual Are Contextualized Word Representations? Comparing the Geometry of BERT, ELMo, and GPT-2 Embeddings. In _Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing (EMNLP)_ , 2019. URL `https://arxiv. org/abs/1909.00512` .

- [38] Jianlin Su, Jiarun Cao, Weijie Liu, and Yangyiwen Ou. Whitening Sentence Representations for Better Semantics and Faster Retrieval. _arXiv Preprint arXiv:2103.15316_ , 2021. URL `https://arxiv.org/abs/2103.15316` .

- [39] Iz Beltagy, Matthew E. Peters, and Arman Cohan. Longformer: The Long-Document Transformer. _arXiv Preprint arXiv:2004.05150_ , 2020. URL `https://arxiv.org/abs/2004.05150` .

- [40] Manzil Zaheer, Guru Guruganesh, Kumar Avinava Dubey, et al. Big Bird: Transformers for Longer Sequences. In _Advances in Neural Information Processing Systems (NeurIPS)_ , 2020. URL `https://arxiv.org/abs/2007.14062` .

- [41] Mandy Guo, Joshua Ainslie, David Uthus, et al. LongT5: Efficient Text-to-Text Transformer for Long Sequences. _Findings of the Association for Computational Linguistics: NAACL 2022_ , 2022. URL `https://arxiv.org/abs/2112.07916` .

- [42] Albert Gu and Tri Dao. Mamba: Linear-Time Sequence Modeling with Selective State Spaces. _arXiv Preprint arXiv:2312.00752_ , 2023. URL `https://arxiv.org/abs/2312.00752` .

- [43] Bo Peng, Eric Alcaide, Quentin Anthony, et al. RWKV: Reinventing RNNs for the Transformer Era. _Findings of the Association for Computational Linguistics: EMNLP 2023_ , 2023. URL `https://arxiv.org/abs/2305.13048` .

- [44] Zhenyu Zhang, Ying Sheng, Tianyi Zhou, et al. H2O: Heavy-Hitter Oracle for Efficient Generative Inference of Large Language Models. In _Advances in Neural Information Processing Systems (NeurIPS)_ , 2023. URL `https://arxiv.org/abs/2306.14048` .

- [45] Guangxuan Xiao, Yuandong Tian, Beidi Chen, Song Han, and Mike Lewis. Efficient Streaming Language Models with Attention Sinks. In _International Conference on Learning Representations (ICLR)_ , 2024. URL `https://arxiv.org/abs/2309.17453` .



- [46] Zirui Liu, Jiayi Yuan, Hongye Jin, et al. KIVI: A Tuning-Free Asymmetric 2bit Quantization for KV Cache. In _International Conference on Machine Learning (ICML)_ , 2024. URL `https://arxiv.org/abs/2402.02750` .

- [47] Hao Liu, Matei Zaharia, and Pieter Abbeel. Ring Attention with Blockwise Transformers for Near-Infinite Context. In _Advances in Neural Information Processing Systems (NeurIPS)_ , 2023. URL `https://arxiv.org/abs/2310.01889` .

- [48] BigScience Workshop. BLOOM: A 176B-Parameter Open-Access Multilingual Language Model. _arXiv Preprint arXiv:2211.05100_ , 2023. URL `https://arxiv.org/abs/2211.05100` .

- [49] MosaicML. MPT-7B: A New Standard for Open-Source, Commercially Usable LLMs. _MosaicML Blog_ , 2023. URL `https://www.mosaicml.com/blog/mpt-7b` .

- [50] Jianlin Su, Murtadha Ahmed, Yu Lu, Shengfeng Pan, Wen Bo, and Yunfeng Liu. RoFormer: Enhanced Transformer with Rotary Position Embedding. _Neurocomputing_ , 2024.

- [51] Bowen Peng, Jeffrey Quesnelle, Honglu Fan, and Enrico Shao. YaRN: Efficient Context Window Extension of Large Language Models. _arXiv Preprint arXiv:2309.00071_ , 2023.

- [52] Ofir Press, Noah A. Smith, and Mike Lewis. Train Short, Test Long: Attention with Linear Biases Enables Input Length Generalization. _ICLR_ , 2022.

- [53] Anthropic. The Claude 3 Model Family: Opus, Sonnet, Haiku. _Anthropic Technical Report_ , 2024. URL `https://www.anthropic.com/news/claude-3-family` .

- [54] Google Gemini Team. Gemini 1.5: Unlocking Multimodal Understanding Across Millions of Tokens of Context. _arXiv Preprint arXiv:2403.05530_ , 2024. URL `https://arxiv.org/abs/ 2403.05530` .

- [55] Shouyuan Chen, Sherman Wong, Liangjian Chen, and Yuandong Tian. Extending Context Window of Large Language Models via Positional Interpolation. _arXiv Preprint arXiv:2306.15595_ , 2023. URL `https://arxiv.org/abs/2306.15595` .

- [56] Nelson F. Liu, Kevin Lin, John Hewitt, et al. Lost in the Middle: How Language Models Use Long Contexts. _Transactions of the Association for Computational Linguistics_ , 2024. URL `https://arxiv.org/abs/2307.03172` .

- [57] Mor Geva, Roei Schuster, Jonathan Berant, and Omer Levy. Transformer Feed-Forward Layers Are Key-Value Memories. In _Proceedings of the 2021 Conference on Empirical Methods in Natural Language Processing (EMNLP)_ , 2021.

- [58] Jimmy Lei Ba, Jamie Ryan Kiros, and Geoffrey E. Hinton. Layer Normalization. _arXiv Preprint arXiv:1607.06450_ , 2016. URL `https://arxiv.org/abs/1607.06450` .

- [59] Biao Zhang and Rico Sennrich. Root Mean Square Layer Normalization. In _Advances in Neural Information Processing Systems (NeurIPS)_ , 2019. URL `https://arxiv.org/abs/1910.07467` .

- [60] Meta AI. The Llama 4 Herd: The Beginning of a New Era of Natively Multimodal AI. _Meta AI Blog_ , 2025. URL `https://ai.meta.com/blog/llama-4-multimodal-intelligence/` .

- [61] Mistral AI. Mistral Large 2. _Mistral AI Blog_ , 2024. URL `https://mistral.ai/news/ mistral-large-2407/` .

- [62] DeepSeek-AI. DeepSeek-V3 Technical Report. _arXiv Preprint arXiv:2412.19437_ , 2024. URL `https://arxiv.org/abs/2412.19437` .

- [63] Guangxuan Xiao, Yuandong Tian, Beidi Chen, Song Han, and Mike Lewis. Efficient Streaming Language Models with Attention Sinks. In _Proceedings of the 12th International Conference on Learning Representations (ICLR)_ , 2024. URL `https://arxiv.org/abs/2309.17453` .



- [64] Yao Fu, Rameswar Panda, Xinyao Niu, et al. Data Engineering for Scaling Language Models to 128K Context. _arXiv Preprint arXiv:2402.10171_ , 2024. URL `https://arxiv.org/abs/ 2402.10171` .

- [65] Albert Gu and Tri Dao. Mamba: Linear-Time Sequence Modeling with Selective State Spaces. In _Proceedings of the 41st International Conference on Machine Learning (ICML)_ , 2024. URL `https://arxiv.org/abs/2312.00752` .

- [66] Elena Voita, David Talbot, Fedor Moiseev, Rico Sennrich, and Ivan Titov. Analyzing MultiHead Self-Attention: Specialized Heads Do the Heavy Lifting, the Rest Can Be Pruned. In _Proceedings of the 57th Annual Meeting of the Association for Computational Linguistics (ACL)_ , 2019. URL `https://arxiv.org/abs/1905.09418` .

- [67] Catherine Olsson, Nelson Elhage, Neel Nanda, et al. In-Context Learning and Induction Heads. _Transformer Circuits Thread_ , 2022. URL `https://transformer-circuits.pub/ 2022/in-context-learning-and-induction-heads/index.html` .

- [68] Zhengbao Wu, Aman Arora, Zhiqiang Wang, Byung-Gon Kim, and Tian Huang. Retrieval Head Mechanistically Explains Long-Context Factuality. _arXiv Preprint arXiv:2404.15574_ , 2024. URL `https://arxiv.org/abs/2404.15574` .

- [69] Jesse Vig. A Multiscale Visualization of Attention in the Transformer Model. In _Proceedings of the 57th ACL: System Demonstrations_ , 2019. URL `https://arxiv.org/abs/1906.05714` .

- [70] Samira Abnar and Willem Zuidema. Quantifying Attention Flow in Transformers. In _Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics (ACL)_ , 2020. URL `https://arxiv.org/abs/2005.00928` .

- [71] Oren Barkan, Edan Hauon, Avi Caciularu, Ido Dagan, and Noam Koenigstein. Grad-SAM: Explaining Transformers via Gradient Self-Attention Maps. In _Proceedings of the 30th ACM International Conference on Information and Knowledge Management (CIKM)_ , 2021. URL `https://arxiv.org/abs/2104.13299` .

- [72] Sarthak Jain and Byron C. Wallace. Attention Is Not Explanation. In _Proceedings of the 2019 Conference of the North American Chapter of the Association for Computational Linguistics (NAACL)_ , 2019. URL `https://arxiv.org/abs/1902.10186` .

- [73] Hoagy Cunningham, Aidan Ewart, Logan Riggs, Robert Huben, and Lee Sharkey. Sparse Autoencoders Find Highly Interpretable Features in Language Models. In _Proceedings of the 12th International Conference on Learning Representations (ICLR)_ , 2024. URL `https: //arxiv.org/abs/2309.08600` .

- [74] Trenton Bricken, Adly Templeton, Joshua Batson, et al. Towards Monosemanticity: Decomposing Language Models with Dictionary Learning. _Transformer Circuits Thread_ , 2023. URL `https://transformer-circuits.pub/2023/monosemantic-features/index.html` .

- [75] Adly Templeton, Tom Conerly, Jonathan Marcus, et al. Scaling Monosemanticity: Extracting Interpretable Features from Claude 3 Sonnet. _Transformer Circuits Thread_ , 2024. URL `https://transformer-circuits.pub/2024/scaling-monosemanticity/index.html` .

- [76] Anthropic. Natural Language Autoencoders: Interpreting Neural Networks with Natural Language Descriptions. _Anthropic Research Blog_ , 2026. URL `https://www.anthropic.com/ research/natural-language-autoencoders` .

- [77] David E. Rumelhart, Geoffrey E. Hinton, and Ronald J. Williams. Learning Representations by Back-Propagating Errors. _Nature_ , 1986. URL `https://doi.org/10.1038/323533a0` .

- [78] Herbert Robbins and Sutton Monro. A Stochastic Approximation Method. _The Annals of Mathematical Statistics_ , 1951.



- [79] Diederik P. Kingma and Jimmy Ba. Adam: A Method for Stochastic Optimization. In _International Conference on Learning Representations (ICLR)_ , 2015. URL `https://arxiv. org/abs/1412.6980` .

- [80] Ilya Loshchilov and Frank Hutter. Decoupled Weight Decay Regularization. _arXiv Preprint arXiv:1711.05101_ , 2019. URL `https://arxiv.org/abs/1711.05101` .

- [81] Shengding Hu, Yuge Tu, Xu Han, et al. MiniCPM: Unveiling the Potential of Small Language Models with Scalable Training Strategies. _arXiv Preprint arXiv:2404.06395_ , 2024. URL `https://arxiv.org/abs/2404.06395` .

- [82] Tri Dao. FlashAttention-2: Faster Attention with Better Parallelism and Work Partitioning. In _International Conference on Learning Representations (ICLR)_ , 2024. URL `https://arxiv. org/abs/2307.08691` .
