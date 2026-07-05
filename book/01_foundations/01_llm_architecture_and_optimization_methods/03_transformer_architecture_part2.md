---
title: "The Transformer Architecture (Part 2)"
chapter: "Chapter 1 — LLM Architecture and Optimization Methods"
part: "Part I — Foundations"
book: "The Hitchhiker's Guide to Agentic AI: From Foundations to Systems"
author: "Haggai Roitman"
pages: "49–54"
file_path: "book/01_foundations/01_llm_architecture_and_optimization_methods/03_transformer_architecture_part2.md"
tags: []
---

# 1.3 The Transformer Architecture (Part 2)

## 1.3.8 Feed-Forward Network (MLP)

Each transformer block contains an MLP applied independently to each position: FFN(x) = W2 · σ(W1x + b1) + b2, where W1 ∈ R^(d×4d), W2 ∈ R^(4d×d). Modern LLMs use:

- **SwiGLU activation**: FFN(x) = W2(Swish(W1x) ⊙ W3x) — used by Llama [25], Mistral [26]. Requires 3 weight matrices but gives better performance.

- Hidden dimension is typically 8/3 × d (rounded to multiples of 256 for Tensor Core efficiency).

## FFN as Memory

Recent work [57] suggests the FFN layers act as a _key-value memory_: W1 rows are keys (patterns to match), W2 columns are values (information to output). The FFN "retrieves" stored knowledge based on the current hidden state.

## 1.3.9 Layer Normalization

Layer normalization stabilizes training by normalizing activations across the feature dimension. Its placement relative to the attention/FFN sublayers significantly affects training dynamics.

**How LayerNorm Works.** Given a hidden state vector x ∈ R^d (a single token's representation), LayerNorm [58] computes a normalized output where:

- µ = (1/d) Σᵢ xᵢ (mean across the d feature dimensions)

- σ² = (1/d) Σᵢ(xᵢ − µ)² (variance across features)

- γ, β ∈ R^d are **learned** scale and shift parameters (per-dimension)

- ϵ ≈ 10⁻⁵ prevents division by zero

**Key distinction from BatchNorm**: LayerNorm normalizes across the _feature dimension_ of a single example, not across the batch. This makes it independent of batch size and works identically at training and inference.

**RMSNorm — The Modern Simplification.** RMSNorm [59] drops the mean-centering step, normalizing only by the root-mean-square. No β (shift) parameter and no mean subtraction — just scale. This saves one reduction operation per token and is ∼5–10% faster on GPUs while achieving equivalent model quality. All modern LLMs (Llama, Mistral, Qwen) use RMSNorm.

## Pre-LN vs Post-LN

- **Post-LN** (original Transformer): h + LayerNorm(Attn(h)). Requires careful warmup; training can be unstable.

- **Pre-LN** (GPT-2+, all modern LLMs): h + Attn(LayerNorm(h)). Stabilizes training; enables higher learning rates.

- **RMSNorm** (Llama [25], Mistral [26]): Simplified LayerNorm without mean-centering: RMSNorm(x) = x/RMS(x) · γ. Slightly faster, same quality.

## Why Normalization Matters for Deep Networks

Without normalization, activations tend to grow or shrink exponentially through layers (exploding/vanishing activations). A 128-layer transformer without LayerNorm would see magnitudes vary by 10^30× between the first and last layer. Normalization constrains each layer's output to a predictable range, enabling stable gradient flow and allowing the optimizer to use consistent learning rates throughout the network.

## 1.3.10 Model Size Reference

The following table summarizes key architectural parameters for widely-used open-weight models (latest versions as of 2025), providing a quick reference for understanding scale and design choices.

**Table 1.7:** Architecture parameters for popular open-weight LLMs (2024–2025 generation).

| **Model** | **Params** | **Layers** | **d** | **Heads** | **KV Heads** | **Context** |
|---|---|---|---|---|---|---|
| Llama-3.1 8B [25] | 8B | 32 | 4096 | 32 | 8 | 128K |
| Llama-3.1 405B [25] | 405B | 126 | 16384 | 128 | 8 | 128K |
| Llama-4 Maverick [60] | 400B (17B active) | 48 | 5120 | 40 | 8 | 1M |
| Mistral Large 2 [61] | 123B | 88 | 12288 | 96 | 8 | 128K |
| Qwen-2.5 72B [32] | 72B | 80 | 8192 | 64 | 8 | 128K |
| DeepSeek-V3 [62] | 671B (37B active) | 61 | 7168 | 128 | MLA | 128K |

_Note_: Models marked with "active" parameters use Mixture-of-Experts (MoE) architecture— total parameters indicate model capacity, while active parameters reflect per-token compute cost. DeepSeek-V3 uses Multi-head Latent Attention (MLA) instead of standard GQA, compressing KV into a low-rank latent space.

## 1.3.11 Attention Pathologies

While the attention mechanism is powerful, it exhibits systematic failure modes that practitioners must understand—especially when scaling to long contexts or interpreting model behaviour.

## Attention Sink

**The phenomenon.** Xiao et al. [63] discovered that transformer models allocate disproportionately high attention scores to the _first token_ in the sequence—regardless of its semantic content. Even when the first token is a meaningless `<BOS>` marker, attention heads across all layers consistently attend to it, sometimes with 20–50% of total attention mass.

**Why it happens.** Softmax attention must produce a valid probability distribution (Σⱼαⱼ = 1). When no key is particularly relevant to a query, the model needs a "dump" location for unused attention mass. During training, the first token becomes this default sink because it is always present and positionally predictable. It functions as a _no-op attention target_ —the model has learned to route irrelevant attention there rather than distributing it unpredictably.

## Consequences.

- **Streaming inference failure**: When using sliding-window KV caches, evicting the first token causes perplexity to spike catastrophically—the model loses its attention sink.

- **Misleading interpretability**: Naive attention visualizations suggest the first token is "important" when it is merely a mathematical artefact.

- **Context window waste**: The sink token occupies a KV cache slot without carrying useful information.

## Solutions.

- **StreamingLLM** [63]: Always keep the first k tokens ("attention sinks") in the KV cache alongside the recent sliding window. Enables infinite-length generation with bounded memory.

- **Sink tokens by design**: Some models (e.g., Mistral) prepend dedicated sink tokens during training that are explicitly meant to absorb residual attention.

- **Softmax alternatives**: Replace softmax with ReLU attention or sigmoid gating, where zero attention is representable without requiring a dump target.

## Attention Dilution

**The phenomenon.** As sequence length n grows, each query must distribute its attention budget across more keys. The average attention weight per token decreases as O(1/n), making it progressively harder for the model to concentrate on the few truly relevant positions—a problem known as _attention dilution_ or _attention diffusion_ [56].

**The "Lost in the Middle" effect.** Liu et al. [56] showed that LLMs exhibit a U-shaped retrieval curve: information placed at the _beginning_ or _end_ of long contexts is retrieved reliably, but information in the _middle_ is often ignored. This is a direct consequence of attention dilution compounded with positional biases from RoPE/ALiBi.

## Why it happens.

- **Softmax saturation**: With many keys, the softmax temperature effectively decreases, making the distribution more uniform (entropic).

- **Positional decay**: RoPE's relative positional encoding introduces a natural decay with distance, suppressing attention to middle positions that are far from both start and end.

- **Training distribution**: Models trained on shorter sequences develop attention patterns biased toward recent context.

## Mitigation strategies.

- **Explicit retrieval**: Place relevant context at the beginning or end of the prompt; use RAG to avoid relying on middle positions.

- **Long-context training**: Train on long documents with varied placement of key information [64].

- **Hierarchical attention**: Architectures like Mamba [65] or RWKV that avoid the O(n²) attention bottleneck entirely.

- **Landmark tokens**: Insert retrievable markers in the context that act as "signposts" for attention.

- **Temperature scaling**: Some implementations scale the attention logits by log n to counteract dilution in long sequences.

## Other Attention Phenomena

**Table 1.8:** Additional attention patterns observed in large transformers.

| **Pattern** | **Description** | **Implication** |
|---|---|---|
| Attention heads specialization | Different heads learn distinct roles: syntax heads, co-reference heads, positional heads [66] | Not all heads are equally important; many can be pruned |
| Induction heads | Heads that implement [A][B]...[A]→[B] copying [67] | Critical for in-context learning; emerge in 2-layer+ models |
| Attention collapse | In deep networks, attention distributions can converge (all heads attend same positions) | Hurts expressivity; addressed by attention diversity losses |
| Retrieval heads | Specific heads specialize in retrieving factual information from context [68] | Explains why pruning certain heads causes hallucination spikes |

## 1.3.12 Visualizing Attention for Explainability

Attention weights provide a window into model reasoning—but must be interpreted carefully.

## Attention Visualization Methods

**Raw attention maps.** The simplest approach: plot the n×n attention matrix A = softmax(QK^T/√d) as a heatmap for each head and layer. Tools like BertViz [69] render interactive multi-head visualizations.

**Attention rollout.** Raw attention at a single layer is misleading because information flows through residual connections across _all_ layers. Abnar and Zuidema [70] propose _attention rollout_: multiply attention matrices across layers to approximate the total information flow from input to output, where A^(l) is the (averaged across heads) attention matrix at layer l, adjusted to include the residual connection: A^(l) = 0.5·A^(l)raw + 0.5·I.

**Gradient-weighted attention.** Combine attention weights with gradient information to identify which attended tokens actually _influence_ the output [71]. This addresses the criticism that high attention = high influence (a token can receive high attention but be processed through a near-zero-weight path).

## Attention Is Not Explanation

Jain and Wallace [72] showed that attention weights often do not correlate with gradient-based feature importance and that adversarial attention distributions can produce identical outputs. Use attention visualization as a _hypothesis generator_, not as a faithful explanation. For causal attribution, prefer gradient-based methods, probing, or mechanistic interpretability.

## Mechanistic Interpretability with Sparse Autoencoders (SAEs)

**The interpretability problem.** Individual neurons in transformer MLPs and residual streams are typically _polysemantic_ —a single neuron activates for multiple unrelated concepts (e.g., "the colour blue AND academic citations AND the word 'the'"). This makes direct neuron-level interpretation unreliable.

**Sparse Autoencoders.** Cunningham et al. [73] and Bricken et al. [74] demonstrated that training a sparse autoencoder (SAE) on model activations can decompose polysemantic representations into _monosemantic features_ —interpretable directions that each correspond to a single concept, where Wenc ∈ R^(m×d) with m ≫ d (overcomplete basis), and the ReLU + sparsity penalty ensures only a few features activate per input.

## Key findings from SAE interpretability:

- Features are _monosemantic_: each encodes a single human-interpretable concept ("code in Python," "mentions of the Golden Gate Bridge," "first-person narrative") [74].

- Features are _steerable_: clamping a feature's activation high/low directly controls model behaviour (e.g., forcing the "Golden Gate Bridge" feature on makes the model mention it in every response) [75].

- Features compose: complex behaviours emerge from combinations of simple features.

- SAEs scale: Templeton et al. [75] trained SAEs with up to 34M features on Claude 3 Sonnet, finding interpretable features for safety-relevant concepts (deception, sycophancy, dangerous requests).

## SAE Training Recipe

1. Collect activations from a specific model layer across a large corpus.

2. Train a sparse autoencoder with L1 penalty on the hidden layer: L = ‖x − x̂‖²₂ + λ‖z‖₁.

3. The learned encoder directions (Wenc rows) are candidate features.

4. Validate: for each feature, find max-activating examples and check semantic coherence.

5. Optionally: measure _feature absorption_ and _dead features_ to assess SAE quality.

## Natural Language Autoencoders (Anthropic, 2026)

While SAEs decompose activations into interpretable _vectors_, their features still require human inspection of max-activating examples to understand. Anthropic's Natural Language Autoencoders (NLAEs) [76] take a fundamentally different approach: they replace the sparse bottleneck with _natural language descriptions_, making interpretability automatic.

## How NLAEs work.

1. **Encoder**: A language model reads the hidden activations (or the input text) and produces a natural language description of the active concepts: e.g., "The text discusses French cuisine and uses formal academic tone."

2. **Decoder**: A second language model reads the natural language description and reconstructs the original activations (or predicts the next token).

3. **Training**: Both encoder and decoder are trained end-to-end to minimize reconstruction loss, with the bottleneck being a variable-length natural language string rather than a sparse vector.

## Advantages over SAEs.

- **Self-interpreting**: Features are _literally_ natural language—no manual labelling needed.

- **Compositional**: Can express complex, relational concepts ("a sarcastic response to a factual claim") that SAE features cannot represent as single directions.

- **Hierarchical**: Descriptions can capture both fine-grained (word-level) and coarse (document-level) properties in the same representation.

- **Auditable**: The bottleneck description is human-readable, enabling direct inspection of what information the model "thinks" is present.

**Limitations.** NLAEs introduce a language-model-in-the-loop, making them computationally expensive and potentially subject to the same faithfulness concerns as any model-generated explanation. They also cannot easily represent sub-symbolic features (geometric patterns, exact numerical values) that SAEs handle naturally as activation magnitudes.

## The Interpretability Stack

Think of interpretability tools as a hierarchy:

1. **Attention maps**: "What is the model looking at?" (cheapest, least faithful)

2. **Probing classifiers**: "What information is encoded at this layer?"

3. **Sparse Autoencoders**: "What monosemantic features are active?" (scalable, requires human labelling)

4. **Natural Language Autoencoders**: "What does the model think is happening?" (self-interpreting, expensive)

5. **Causal tracing / patching**: "Which components actually cause this output?" (most faithful, most expensive)

Each level trades off between cost, scalability, and faithfulness of explanation.
