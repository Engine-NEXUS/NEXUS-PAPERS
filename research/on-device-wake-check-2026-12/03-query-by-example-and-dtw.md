# 03: Query-by-example: matching a sound against a few recorded takes

"Query-by-example" keyword spotting means the keyword is defined by a few spoken examples instead of a trained model.
It fits NEXUS's constraint (no new training yet): the owner records about ten takes of "Nexus" once, and each new
candidate is compared with them.

## The two classic approaches

### 1. Dynamic time warping (DTW) over frame features

Two recordings of one word never line up exactly; one is slower, or a sound is held longer. DTW finds the cheapest
way to line the frames up (each step moves along one recording, the other, or both) and adds up the frame
distances along that path.

- **"DONUT: CTC-based Query-by-Example Keyword Spotting"**, <https://arxiv.org/abs/1811.10736>. It uses DTW on raw
  filterbank features and on posteriorgrams as baselines.
- **"The DKU System Description for the Interspeech 2021 Auto-KWS Challenge"**, <https://arxiv.org/abs/2104.04993>.
  Subsequence DTW over bottleneck features and phoneme posteriors first, then a second check on acoustic word
  embeddings: a two-stage query-by-example system.
- **DTW scores used to train a cheaper network**: <https://arxiv.org/abs/2108.06174>.

### 2. Acoustic word embeddings

A network maps a whole word to one vector, and words are compared by vector distance.

- **S. Settle et al., "Query-by-Example Search with Discriminative Neural Acoustic Word Embeddings"**,
  <https://arxiv.org/abs/1706.03818>. Embedding distance can discriminate words better than DTW.
- **Metric learning for user-defined keywords** (multi-head attention, SoftTriple loss),
  <https://arxiv.org/abs/2102.07061>.
- **Residual networks with metric learning, multilingual, about 5 examples per keyword**,
  <https://arxiv.org/abs/2304.09585>.

## Why NEXUS started with DTW

- The wake model already produces a 96-number feature vector every 80 ms: Google's speech embedding, shipped with
  openWakeWord under Apache-2.0. The classifier judges a window of 16 of them. So the features are already computed
  for every candidate, at no extra cost.
- DTW needs no training and no new model, which was the owner's constraint for this stage.
- 16 × 16 frames is tiny: one comparison is about 25,000 multiply-adds, and ten takes take well under a millisecond.

## The known weakness, confirmed in [05](05-measurement-on-nexus-features.md)

The features were trained to help detect speech in general, not to tell words apart. On raw windows every word
looked alike to the wake model's features. This matches the literature's finding that learned word embeddings beat
DTW on generic features. That is why method #2 in [06](06-methods-without-groq.md), a keyword spotter trained on
many speakers, is the planned next step.
