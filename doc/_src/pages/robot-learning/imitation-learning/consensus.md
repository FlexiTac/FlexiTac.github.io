---
title: Separate policies, combined
sidebar_label: Policy consensus
description: Give vision and touch policies of their own and combine their predictions, as Policy Consensus does: the most advanced of the four.
---

<div class="appr">
<div class="mini"><div class="mini-in"><span>Image</span><span class="t">Touch</span></div><span class="mini-step">↓ policies of their own</span><span class="mini-out">Weighted consensus</span></div>
<div class="appr-body">
<p><b>Best for</b> touch that matters only for a moment, such as a grasp the camera can't see, and adding a touch policy to a vision policy trained on the same demonstrations. The most advanced of the four.</p>
<p><b>Open pipeline</b> Policy Consensus (research code)</p>
<p class="appr-links"><a href="https://policyconsensus.github.io/" target="_blank" rel="noopener">Project</a> · <a href="https://arxiv.org/abs/2509.23468" target="_blank" rel="noopener">Paper</a> · <a href="https://github.com/policyconsensus/policyconsensus" target="_blank" rel="noopener">Code</a> · <a href="https://huggingface.co/datasets/haonan-chen/policy-consensus" target="_blank" rel="noopener">Data</a></p>
</div>
</div>

## Why separate policies {#why}

With a [separate encoder](/doc/robot-learning/imitation-learning/separate-encoder/), [one 3D space](/doc/robot-learning/imitation-learning/3d-space/) or [pretrained features](/doc/robot-learning/imitation-learning/pretrained/), touch's features join the camera's before one policy reads them. [Policy Consensus](https://policyconsensus.github.io/) argues that this lets vision drown out touch when touch matters only briefly. Reaching into an opaque bag, the camera guides most of the motion and touch only the grasp, so a network trained on both learns to treat the rarely active tactile input as noise. On its UR5e with a FlexiTac pad on each finger, adding touch that way did worse than vision alone on two of its three tasks.

## How they combine {#how}

Instead, each sense gets policies of its own: two diffusion policies conditioned on the cameras and two on touch, which reads each pad's 12 × 32 map like a one-channel image. At every denoising step, each sense's two noise predictions are averaged, and a small router network weighs the two senses' averages and adds them up. That is a weighted product of the policies' action distributions, so touch keeps a say of its own in the action instead of a share of one feature vector.

## Results {#results}

| Success rate | Vision only | Features joined | Policy Consensus |
| --- | --- | --- | --- |
| Marker from an opaque bag | 35% | 5% | 65% |
| Reorient a spoon | 67% | 21% | 75% |
| Puzzle insertion: goat / cow | 25% / 30% | 35% / 45% | 58% / 45% |

The paper doesn't give the number of trials ([paper](https://arxiv.org/abs/2509.23468), Tables II to IV). Because the policies are separate, a touch policy can also be trained on its own and added to a vision policy for the same task without retraining it:

<figure class="sample">
<div class="sample-clips cols-2">
<div class="sample-clip"><video src="/doc/assets/video/il-pc-marker-vision.mp4" poster="/doc/assets/img/il-pc-marker-vision.webp" width="640" height="480" muted loop playsinline preload="none" data-inview aria-label="Vision only: the gripper reaches into the paper bag, closes on nothing, and carries an empty gripper to the holder"></video><span>Vision only</span></div>
<div class="sample-clip"><video src="/doc/assets/video/il-pc-marker-touch.mp4" poster="/doc/assets/img/il-pc-marker-touch.webp" width="640" height="480" muted loop playsinline preload="none" data-inview aria-label="With a touch policy added: the tactile maps on the monitor light up as the fingers close on the marker in the bag, and the robot places it in the holder"></video><span class="tac">With touch</span></div>
</div>
<figcaption>A marker out of an opaque bag with <a href="https://policyconsensus.github.io/" target="_blank" rel="noopener">Policy Consensus</a>. Without touch, the gripper closes on nothing. Add a separately trained touch policy, with fixed equal weights and no retraining, and the maps on the monitor light up as the fingers close on the marker. One trial each, sped up, from the project page: the paper gives no success rate for this composition.</figcaption>
</figure>

## Requirements and limitations {#requirements}

- A UR5e arm with a parallel gripper, two RealSense D415 cameras, a SpaceMouse for teleoperation and a FlexiTac pad on each finger.
- Its tactile driver reads text frames of 16 lines, so it likely needs the older text-output firmware ([why](/doc/robot-learning/data-collection/#umi)). The repository doesn't include firmware. Once a contact passes a threshold, each frame is scaled to its own peak, so the policy sees the contact's shape, not its force.
- Touch appears only in the real-robot tasks. The paper's simulation results, including its comparisons with other ways of weighting the policies, use cameras and point clouds alone.
- Code: [policyconsensus](https://github.com/policyconsensus/policyconsensus) (MIT), research code. It trains the encoders, the policies and the router together, and weighs each policy rather than each sense. Only the puzzle-insertion demonstrations with touch are released (50 episodes, about 1.9 GB), with no checkpoints. Policies can be combined only if their action normalization matches, which in practice means policies trained on the same demonstrations.
