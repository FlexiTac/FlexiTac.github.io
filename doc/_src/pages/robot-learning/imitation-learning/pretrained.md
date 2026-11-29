---
title: Pretrained visuo-tactile features
sidebar_label: Pretrained features
description: Pretrain a visuo-tactile encoder on many image and touch pairs, then train the policy on top, as Touch in the Wild does.
---

<div class="appr">
<div class="mini"><div class="mini-in"><span>Image</span><span class="t">Touch</span></div><span class="mini-step">↓ pretrained together</span><span class="mini-out">Visuo-tactile features</span></div>
<div class="appr-body">
<p><b>Best for</b> tasks with few demonstrations, and one encoder reused across tasks.</p>
<p><b>Open pipeline</b> Touch in the Wild</p>
<p class="appr-links"><a href="https://binghao-huang.github.io/touch_in_the_wild/" target="_blank" rel="noopener">Project</a> · <a href="https://github.com/XinyueZhuXY/touch_in_the_wild" target="_blank" rel="noopener">Code</a> · <a href="https://huggingface.co/xinyue-zhu/pretrained_mae" target="_blank" rel="noopener">Pretrained encoder</a> · <a href="https://huggingface.co/datasets/binghaohuang-robot/touch_in_the_wild-dataset" target="_blank" rel="noopener">Dataset</a> · <a href="https://github.com/XinyueZhuXY/touch_in_the_wild#training-diffusionpolicies" target="_blank" rel="noopener">README: Training</a> · <a href="https://github.com/XinyueZhuXY/touch_in_the_wild#realworld-deployment" target="_blank" rel="noopener">README: Deployment</a></p>
</div>
</div>

## How it works {#how}

[Touch in the Wild](https://binghao-huang.github.io/touch_in_the_wild/) first pretrains an encoder on more than 2.6 million image and touch pairs from its handheld demonstrations. A CLIP image encoder reads the camera image, a three-layer CNN reads the two tactile maps, and cross-attention lets each attend to the other. Training hides parts of the tactile images and learns to rebuild them: a masked autoencoder (MAE). For a task, the encoder's output and the gripper's pose and width condition a Diffusion Policy, and the encoder keeps training with it at a lower learning rate ([Pretraining with touch](/doc/robot-learning/pretraining/)).

The pretraining counts most when task demonstrations are few: with 30 or 60 test-tube demonstrations, the same policy without it often stalled after the grasp ([paper](https://arxiv.org/abs/2507.15062), Sec. 5.3).

## Requirements and limitations {#requirements}

- An xArm 850 runs the policy, with the xArm Gripper, the printed finger holder and GoPro mount from the [gripper guide](https://docs.google.com/document/d/1Gxd2PzVo-sH_XbvnVw_r3eI5i3I3t0rr7JdhpN1PJMA/edit?tab=t.0#heading=h.dcjpnwh7wh40), and the two sensors. An HDMI capture card brings in the GoPro feed, and training needs an NVIDIA GPU. The demonstrations come from a handheld UMI gripper and a SLAM pipeline, which needs a mapping video and a gripper-calibration video each session.
- Older text-output firmware, which its repositories don't include ([why](/doc/robot-learning/data-collection/#umi)).
- Code: [touch_in_the_wild](https://github.com/XinyueZhuXY/touch_in_the_wild) (MIT). The dataset and the pretrained encoder are released; the pretraining set alone is about 88 GB.
