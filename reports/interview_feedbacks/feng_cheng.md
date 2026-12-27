# Interview Feedback: Feng Cheng

**Interviewer:** Xingqian Xu (xingqianx@nvidia.com)
**Score:** 4 (accept)

---

## Background

Feng Cheng is the Omni-Reference Lead for Grok Imagine Video at SpaceXAI (since May 2026), where they own the model architecture, data pipeline, and training recipe for omni-reference video generation. They trained and released the omni-reference model for Grok Imagine Video 1.5.

Before that, Feng was at ByteDance Seed (Aug 2024 - May 2026) and was promoted to Staff Research Scientist in April 2026:
- Modeling owner for Seedance 2.0 multimodal video generation: architecture design spanning VLMs and diffusion models for omni-reference video generation (conditioned on text, images, video, and audio), plus core ownership of Seedance 2.0 joint pretraining.
- Trained the video generation foundation models Seaweed-7B and Seedance, which were deployed in more than nine ByteDance products, and built the initial post-training pipeline (DPO, ReFL, reward modeling).

Feng holds a PhD in Computer Science from UNC Chapel Hill (2019-2024, advised by Gedas Bertasius), with a dissertation on efficient unimodal and multimodal video understanding, and was a visiting researcher at Meta (2023-2024).

---

## A. Seedance Model Design and Training

I asked about Seedance model size, the MoE setup, and how the team trained Seedance well. Feng knew the system-level design well: they use a Seed LLM as the text encoder, and they explained how model scale changed between generations while the number of activated parameters stayed the same. This is consistent with real ownership of the training stack.

## B. Flow vs. AR Models for Generation

We discussed whether flow models or AR models are better for generation. Feng prefers flow models because they generate details more accurately. I followed up by asking how they view the latest Skydive GPT-6.1-terre as a computer-use agent. Feng agreed that current LLMs are strong enough to generate accurate coordinates directly. The two answers sit in some tension, and Feng did not lay out a clear trade-off between the two paradigms.

## C. Interview Quiz

1. Why diffusion uses CFG: Feng answered that without CFG, the flow model's prediction is effectively a mean field. They did not mention CFG's role in calibrating the model's outputs. Basically correct, but not deep enough.

## D. Reward Modeling

We discussed how to build a reward model. Feng's answer centered on the large amount of human-annotated data available inside Seed. They said less about how the reward model itself is designed.

---

## Assessment

Feng has strong hands-on experience training and shipping frontier-scale video generation models, and clearly understands the system design and scaling choices. Their answers on fundamentals (CFG) and on reward modeling were correct but not deep, and their view on flow vs. AR was not fully consistent.

Based on the entire interview process, I give Feng a **4**.
