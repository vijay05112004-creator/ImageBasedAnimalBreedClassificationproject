# Dataset Guide

Use real cow and buffalo images in `ml/dataset/`. Keep species as the first folder level and breed as the second folder level.

Recommended minimums:

- 100+ images per breed for a prototype.
- 300+ images per breed for more stable production behavior.
- Balanced cow and buffalo samples so stage 1 does not become biased.

Do not mix cattle images inside buffalo folders or buffalo images inside cattle folders. The breed classifier is gated by the stage-1 species classifier and by breed metadata.
