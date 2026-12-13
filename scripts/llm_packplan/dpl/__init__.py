"""dpl - Dense-Pretraining-LMs: a config-driven scaling ladder on Megatron-LM.

Import-light by design: this package root exposes only the version string. Sub-packages other than
``dpl.megatron`` never import torch or Megatron, so ``import dpl.ladder``, ``dpl.eval``, ``dpl.distill`` open
instantly on the 2-core login node. See docs/dev/INTERFACES.md for the module contracts.
"""

__version__ = "0.1.0"
