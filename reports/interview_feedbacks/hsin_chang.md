# Interview Feedback: Hsin Chang

**Interviewer:** Xingqian Xu (xingqianx@nvidia.com)
**Score:** 4 (accept)

---

## Background

Hsin Chang is at xAI, working on multimodal prompt upsampling for Grok Image and on data generation for 3D coding agents.

---

## A. Prompt Upsampling for Grok Image

I asked about the implementation details of Grok Image prompt upsampling. Hsin's scope does not include the generator itself. With the image generation model held fixed, they run GRPO on the language model. From the rollout prompts they pick up the signal for which upsampled prompts actually improve image quality, then use it to optimize the upsampler, through both the system prompt and the model weights. On prompt format, they use a free-form, dense style, which is the same as Cosmos 4. Hsin explained the setup clearly and concretely.

## B. 3D Coding Agent Data Generation and Verification

We spent most of the time here. Hsin described how much the Grok team has invested in 3D coding. Human annotators look through generated three.js / Blender scenes, find implausible content, and label it. That signal then goes back into model training through RL/GRPO.

When building the data, Hsin also collects thinking traces, and they consider these traces important for training quality. They showed a good understanding of the whole loop, from data synthesis and human verification to the reward signal and RL training.

---

## Assessment

Hsin is solid. They have hands-on experience with GRPO where the reward comes from a fixed downstream generator or from human verification, and with designing data generation and verification pipelines. Both carry over directly to Cosmos data and RL work.

Based on the entire interview process, I believe Hsin can do Cosmos data and RL work well, and I give them a **4**.
