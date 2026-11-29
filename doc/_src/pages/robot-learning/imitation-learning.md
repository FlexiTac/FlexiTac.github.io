---
title: Imitation learning with touch
sidebar_label: Imitation learning
description: What touch adds to robot policies, shown on four tasks, and three ways to bring it into one.
---

<script>(function(){var m={"#leflexitac":"/doc/robot-learning/imitation-learning/train/","#touch-in-the-wild":"#pretrained","#today":"#integrate"},t=m[location.hash];if(t)location.replace(t);})();</script>

Start here to see why touch helps and how it enters a policy, then [train your first one](/doc/robot-learning/imitation-learning/train/) and [evaluate it](/doc/robot-learning/imitation-learning/evaluate/). It builds on [Data collection](/doc/robot-learning/data-collection/) and [Tactile representation](/doc/robot-learning/tactile-representation/).

<div class="il-start">
<a href="/doc/robot-learning/imitation-learning/train/#with-robot"><b>Train your first policy</b><span>LeFlexiTac and ACT on an SO-100/101 arm</span></a>
<a href="/doc/robot-learning/imitation-learning/train/#no-robot"><b>Start with a dataset</b><span>No robot needed: public data and checkpoints</span></a>
</div>

## Why touch matters {#why}

A camera sees the scene, but often not the contact: whether the fingers hold the object, where it presses on them, how hard. Touch measures exactly that. Each pair below is one task, run by a policy trained without touch and by one trained with it, from the projects' pages.

:::tabs[evidence]
#### Locate the contact
<figure class="sample">
<div class="sample-clips cols-2">
<div class="sample-clip"><video src="/doc/assets/video/il-peg-vision.mp4" poster="/doc/assets/img/il-peg-vision.webp" width="640" height="480" muted loop playsinline preload="none" data-inview aria-label="Vision only: the arm lowers a slanted peg onto the rim of the hole, and it doesn't go in"></video><span>Vision only · 2×</span></div>
<div class="sample-clip"><video src="/doc/assets/video/il-peg-touch.mp4" poster="/doc/assets/img/il-peg-touch.webp" width="640" height="480" muted loop playsinline preload="none" data-inview aria-label="With touch: a person hands over the peg, the monitor shows its contact line on the tactile map, and the arm inserts it"></video><span class="tac">With touch · 2×</span></div>
</div>
<figcaption>Peg-in-hole with <a href="https://tna001-ai.github.io/LeFlexiTac/" target="_blank" rel="noopener">LeFlexiTac</a>, with about 0.5–0.6 mm of clearance. Without touch, the slanted peg presses on the rim. With touch, the pad shows where the peg sits in the gripper (the contact line on the monitor), and the peg goes in.</figcaption>
</figure>

#### Confirm the grasp
<figure class="sample">
<div class="sample-clips cols-2">
<div class="sample-clip"><video src="/doc/assets/video/il-egg-vision.mp4" poster="/doc/assets/img/il-egg-vision.webp" width="640" height="360" muted loop playsinline preload="none" data-inview aria-label="Vision only: the gripper closes in the egg carton, the egg stays behind, and the arm moves on with an empty gripper"></video><span>Vision only · 2×</span></div>
<div class="sample-clip"><video src="/doc/assets/video/il-egg-touch.mp4" poster="/doc/assets/img/il-egg-touch.webp" width="640" height="360" muted loop playsinline preload="none" data-inview aria-label="With touch: a person puts the egg back in the carton, and the gripper grasps again until it holds the egg, then carries it away"></video><span class="tac">With touch · 2×</span></div>
</div>
<figcaption>Taking an egg from a half-open carton with <a href="https://binghao-huang.github.io/3D-ViTac/" target="_blank" rel="noopener">3D-ViTac</a>, where the carton partly hides the egg and the fingers. Without touch, the arm moves on with an empty gripper. With touch, when a person puts the egg back mid-grasp, the contact stops and the policy grasps again.</figcaption>
</figure>

#### Control the force
<figure class="sample">
<div class="sample-clips cols-2">
<div class="sample-clip"><video src="/doc/assets/video/il-grapes-vision.mp4" poster="/doc/assets/img/il-grapes-vision.webp" width="640" height="360" muted loop playsinline preload="none" data-inview aria-label="Vision only: the robot grabs a cluster of grapes from the bag and places crushed grapes on the plate"></video><span>Vision only · 2×</span></div>
<div class="sample-clip"><video src="/doc/assets/video/il-grapes-touch.mp4" poster="/doc/assets/img/il-grapes-touch.webp" width="640" height="360" muted loop playsinline preload="none" data-inview aria-label="With touch: the robot reaches into the bag and places the grapes on the plate intact"></video><span class="tac">With touch · 2×</span></div>
</div>
<figcaption>Grapes from a bag with <a href="https://binghao-huang.github.io/3D-ViTac/" target="_blank" rel="noopener">3D-ViTac</a>. Without touch, the gripper closes on several grapes with too much force and crushes them. With touch, they reach the plate intact.</figcaption>
</figure>

#### Feel the object in hand
<figure class="sample">
<div class="sample-clips cols-2">
<div class="sample-clip"><video src="/doc/assets/video/il-tube-vision.mp4" poster="/doc/assets/img/il-tube-vision.webp" width="560" height="550" muted loop playsinline preload="none" data-inview aria-label="Vision only, at 4× speed: the robot picks up a tilted test tube and straightens it against the rack, then keeps going back to reorient it instead of inserting it"></video><span>Vision only</span></div>
<div class="sample-clip"><video src="/doc/assets/video/il-tube-touch.mp4" poster="/doc/assets/img/il-tube-touch.webp" width="560" height="550" muted loop playsinline preload="none" data-inview aria-label="With touch, at 4× speed: the robot picks up a tilted test tube, straightens it against the rack, and inserts it"></video><span class="tac">With touch</span></div>
</div>
<figcaption>Test-tube collection with <a href="https://binghao-huang.github.io/touch_in_the_wild/" target="_blank" rel="noopener">Touch in the Wild</a>, at 4× speed, tactile maps below. The robot picks the tube up at a tilt and must straighten it against the rack before inserting it. Without touch, the policy keeps reorienting the tube, even once it is upright. With touch, the contact line on the maps turns from slanted to straight, and the policy goes on to insert the tube.</figcaption>
</figure>
:::

<figure class="gains">
<table>
<thead><tr><th>What touch adds</th><th><span class="sw v" aria-hidden="true"></span>Vision only</th><th><span class="sw t" aria-hidden="true"></span>With touch</th></tr></thead>
<tbody>
<tr><td><b>Locate the contact</b><span>Peg-in-hole · LeFlexiTac, ACT</span></td><td><span class="gb v" style="--p:46.7%" aria-hidden="true"><i></i></span>14/30</td><td><span class="gb t" style="--p:76.7%" aria-hidden="true"><i></i></span>23/30</td></tr>
<tr><td><b>Confirm the grasp</b><span>Egg steaming · 3D-ViTac</span></td><td><span class="gb v" style="--p:55%" aria-hidden="true"><i></i></span>11/20</td><td><span class="gb t" style="--p:85%" aria-hidden="true"><i></i></span>17/20</td></tr>
<tr><td><b>Control the force</b><span>Grapes on a plate · 3D-ViTac</span></td><td><span class="gb v" style="--p:45%" aria-hidden="true"><i></i></span>9/20</td><td><span class="gb t" style="--p:80%" aria-hidden="true"><i></i></span>16/20</td></tr>
<tr><td><b>Feel the object in hand</b><span>Test-tube collection · Touch in the Wild</span></td><td><span class="gb v" style="--p:25%" aria-hidden="true"><i></i></span>5/20</td><td><span class="gb t" style="--p:85%" aria-hidden="true"><i></i></span>17/20</td></tr>
</tbody>
</table>
<figcaption>Successful trials as each project reports them. Tasks and robots differ, so compare within a row. 3D-ViTac's counts are for the whole task, and its vision-only policy reads the cameras' point cloud. Touch in the Wild's 17 includes its pretraining: 14 without it. On the peg, LeFlexiTac's Diffusion Policy went from 17 to 25.</figcaption>
</figure>

LeFlexiTac's largest gain has no clip: taking a pen out of a bag, where the camera can't see the grasp, ACT went from 7 to 23 successes out of 30 ([results](https://tna001-ai.github.io/LeFlexiTac/)). Touch helps where the camera can't settle what happens at contact. [Evaluate your tactile policy](/doc/robot-learning/imitation-learning/evaluate/) shows how to test that on your task.

## How to learn with touch {#integrate}

Imitation learning trains a policy on demonstrations: at every step, it learns to predict what the operator did from what the robot observed. Policies such as ACT and Diffusion Policy predict a chunk of the next *H* actions at once, from the camera image *V*, the tactile maps *T* and the joint positions *q*:

<p class="eq"><i>â</i><sub><i>t</i>&thinsp;:&thinsp;<i>t</i>+<i>H</i>−1</sub> = <i>π</i><sub><i>θ</i></sub>(<i>V</i><sub><i>t</i></sub>, <i>T</i><sub><i>t</i></sub>, <i>q</i><sub><i>t</i></sub>)</p>

Adding touch rarely needs a new framework. The tactile maps get an encoder, and its features join the others. The policy, its loss and the training loop stay the same. The open FlexiTac projects do this in three ways. They can be combined: Touch in the Wild gives touch an encoder of its own, as in A, and pretrains it together with the camera's (C).

### A: a separate tactile encoder {#separate}

<div class="appr">
<div class="mini"><div class="mini-in"><span>Image</span><span class="t">Touch</span><span>Joints</span></div><span class="mini-step">↓ one encoder each</span><span class="mini-out">Fused in the policy</span></div>
<div class="appr-body">
<p><b>Best for</b> adding touch to a policy you already use. The quickest start.</p>
<p><b>Open pipeline</b> LeFlexiTac: ACT, Diffusion Policy, Pi0.5, SmolVLA</p>
<p class="appr-links"><a href="https://tna001-ai.github.io/LeFlexiTac/" target="_blank" rel="noopener">Project</a> · <a href="https://github.com/TNA001-AI/lerobot_tactile" target="_blank" rel="noopener">Code</a> · <a href="/doc/robot-learning/imitation-learning/train/">Tutorial</a> · <a href="/doc/robot-learning/imitation-learning/train/#no-robot">Data and checkpoints</a></p>
</div>
</div>

LeFlexiTac runs each tactile map through one small CNN, shared by all pads: three 3 × 3 convolution blocks (32, 64 and 128 channels), each halving the map, then two fully connected layers ([code](https://github.com/TNA001-AI/lerobot_tactile/blob/6e59779ac4a711155474477e7ab6997d7160ead0/src/lerobot/policies/tactile/encoder.py)). Where its output goes depends on the policy:

:::tabs[policy]
#### ACT
<figure class="archsvg">
<!-- arch:act -->
<svg class="arch" viewBox="0 0 720 414" width="720" height="414" role="img" aria-label="ACT with touch, as in LeFlexiTac. The policy, in training and on the robot: a ResNet-18 turns the 224 by 224 camera image into 49 tokens; the tactile CNN turns the 12 by 32 map into one vector that a linear layer expands into 4 tokens; the joint positions and the latent z become one token each. A 4-layer transformer encoder reads all 55 tokens; a 1-layer decoder turns 100 learned queries into 100 actions. In training only, a CVAE encoder turns the joint positions and the demonstrated actions into z; it never sees touch, and z is zero on the robot.">
<text class="cap" x="0" y="12" text-anchor="start">The policy, in training and on the robot</text>
<image href="/doc/assets/img/il-arch-cam.webp" x="0" y="24" width="104" height="78" preserveAspectRatio="xMidYMid slice"/>
<image href="/doc/assets/img/il-arch-tac.webp" x="0" y="127" width="104" height="39" preserveAspectRatio="none"/>
<rect class="b" x="0" y="186" width="104" height="28" rx="6"/>
<text x="52" y="204" text-anchor="middle">Joint positions</text>
<rect class="b dash" x="0" y="232" width="104" height="28" rx="6"/>
<text x="52" y="250" text-anchor="middle">Latent z</text>
<path class="ln" d="M106 63 L116 63"/>
<path class="ah" d="M116 63 L109 59 L109 67 Z"/>
<path class="ln" d="M106 146.5 L116 146.5"/>
<path class="ah" d="M116 146.5 L109 142.5 L109 150.5 Z"/>
<path class="enc" d="M118 41 L218 50 L218 76 L118 85 Z"/>
<text x="168" y="67" text-anchor="middle">ResNet-18</text>
<path class="enc t" d="M118 126 L218 134 L218 159 L118 167 Z"/>
<text class="tt" x="168" y="151" text-anchor="middle">Tactile CNN</text>
<path class="ln" d="M106 200 L136 200"/>
<path class="ah" d="M136 200 L129 196 L129 204 Z"/>
<rect class="b" x="138" y="188" width="60" height="24" rx="4"/>
<text x="168" y="204" text-anchor="middle">Linear</text>
<path class="ln" d="M106 246 L136 246"/>
<path class="ah" d="M136 246 L129 242 L129 250 Z"/>
<rect class="b" x="138" y="234" width="60" height="24" rx="4"/>
<text x="168" y="250" text-anchor="middle">Linear</text>
<path class="ln" d="M220 63 L294 63"/>
<path class="ah" d="M294 63 L287 59 L287 67 Z"/>
<text class="mut" x="257" y="56" text-anchor="middle">49 tokens</text>
<text class="mut" x="257" y="79" text-anchor="middle">7 × 7 cells</text>
<text class="mut" x="257" y="93" text-anchor="middle">1 × 1 conv</text>
<rect class="tok" x="300" y="28" width="14" height="14" rx="2"/>
<rect class="tok" x="300" y="46" width="14" height="14" rx="2"/>
<circle class="dot" cx="307" cy="66" r="1.4"/>
<circle class="dot" cx="307" cy="71" r="1.4"/>
<circle class="dot" cx="307" cy="76" r="1.4"/>
<rect class="tok" x="300" y="82" width="14" height="14" rx="2"/>
<path class="ln" d="M220 146.5 L294 146.5"/>
<path class="ah" d="M294 146.5 L287 142.5 L287 150.5 Z"/>
<text class="tt sm" x="257" y="140" text-anchor="middle">4 tokens</text>
<text class="tt sm" x="257" y="161" text-anchor="middle">512 → Linear</text>
<rect class="tok t" x="300" y="112" width="14" height="14" rx="2"/>
<rect class="tok t" x="300" y="129" width="14" height="14" rx="2"/>
<rect class="tok t" x="300" y="146" width="14" height="14" rx="2"/>
<rect class="tok t" x="300" y="163" width="14" height="14" rx="2"/>
<path class="ln" d="M200 200 L294 200"/>
<path class="ah" d="M294 200 L287 196 L287 204 Z"/>
<text class="mut" x="247" y="194" text-anchor="middle">1 token</text>
<rect class="tok" x="300" y="193" width="14" height="14" rx="2"/>
<path class="ln" d="M200 246 L294 246"/>
<path class="ah" d="M294 246 L287 242 L287 250 Z"/>
<text class="mut" x="247" y="240" text-anchor="middle">1 token</text>
<rect class="tok" x="300" y="239" width="14" height="14" rx="2"/>
<path class="ln" d="M316 63 L334 63"/>
<path class="ah" d="M334 63 L327 59 L327 67 Z"/>
<path class="ln" d="M316 146.5 L334 146.5"/>
<path class="ah" d="M334 146.5 L327 142.5 L327 150.5 Z"/>
<path class="ln" d="M316 200 L334 200"/>
<path class="ah" d="M334 200 L327 196 L327 204 Z"/>
<path class="ln" d="M316 246 L334 246"/>
<path class="ah" d="M334 246 L327 242 L327 250 Z"/>
<rect class="blk" x="336" y="22" width="104" height="240" rx="10"/>
<text x="388" y="128" text-anchor="middle">Transformer</text>
<text x="388" y="144" text-anchor="middle">encoder</text>
<text class="mut" x="388" y="166" text-anchor="middle">4 layers</text>
<text class="mut" x="388" y="228" text-anchor="middle">55 tokens,</text>
<text class="mut" x="388" y="242" text-anchor="middle">512 numbers each</text>
<path class="ln" d="M440 142 L484 142"/>
<path class="ah" d="M484 142 L477 138 L477 146 Z"/>
<rect class="blk" x="486" y="72" width="100" height="140" rx="10"/>
<text x="536" y="136" text-anchor="middle">Transformer</text>
<text x="536" y="152" text-anchor="middle">decoder</text>
<text class="mut" x="536" y="174" text-anchor="middle">1 layer</text>
<rect class="tok q" x="500" y="232" width="14" height="14" rx="2"/>
<rect class="tok q" x="518" y="232" width="14" height="14" rx="2"/>
<rect class="tok q" x="536" y="232" width="14" height="14" rx="2"/>
<circle class="dot" cx="556" cy="239" r="1.4"/>
<circle class="dot" cx="561" cy="239" r="1.4"/>
<circle class="dot" cx="566" cy="239" r="1.4"/>
<rect class="tok q" x="572" y="232" width="14" height="14" rx="2"/>
<path class="ln" d="M536 230 L536 214"/>
<path class="ah" d="M536 214 L532 221 L540 221 Z"/>
<text class="mut" x="536" y="262" text-anchor="middle">100 learned queries</text>
<path class="ln" d="M586 142 L636 142"/>
<path class="ah" d="M636 142 L629 138 L629 146 Z"/>
<text class="mut" x="611" y="135" text-anchor="middle">Linear</text>
<rect class="act" x="642" y="86" width="14" height="14" rx="2" fill="#ee9a8f"/>
<rect class="act" x="642" y="104" width="14" height="14" rx="2" fill="#f5c98a"/>
<rect class="act" x="642" y="122" width="14" height="14" rx="2" fill="#f3e59a"/>
<rect class="act" x="642" y="140" width="14" height="14" rx="2" fill="#a9d99b"/>
<circle class="dot" cx="649" cy="162" r="1.4"/>
<circle class="dot" cx="649" cy="167" r="1.4"/>
<circle class="dot" cx="649" cy="172" r="1.4"/>
<rect class="act" x="642" y="178" width="14" height="14" rx="2" fill="#e7a1c9"/>
<text x="649" y="74" text-anchor="middle">100 actions</text>
<text class="mut" x="649" y="210" text-anchor="middle">joint targets</text>
<rect class="train" x="0" y="300" width="604" height="108" rx="10"/>
<text class="cap" x="14" y="320" text-anchor="start">Training only: the CVAE encoder</text>
<text class="mut" x="14" y="336" text-anchor="start">No touch here. On the robot, z is zero.</text>
<rect class="tok cls" x="24" y="358" width="14" height="14" rx="2"/>
<rect class="tok" x="62" y="358" width="14" height="14" rx="2"/>
<rect class="act" x="104" y="358" width="14" height="14" rx="2" fill="#ee9a8f"/>
<rect class="act" x="122" y="358" width="14" height="14" rx="2" fill="#f5c98a"/>
<rect class="act" x="140" y="358" width="14" height="14" rx="2" fill="#f3e59a"/>
<rect class="act" x="158" y="358" width="14" height="14" rx="2" fill="#a9d99b"/>
<circle class="dot" cx="178" cy="365" r="1.4"/>
<circle class="dot" cx="183" cy="365" r="1.4"/>
<circle class="dot" cx="188" cy="365" r="1.4"/>
<rect class="act" x="196" y="358" width="14" height="14" rx="2" fill="#e7a1c9"/>
<text class="mut" x="31" y="392" text-anchor="middle">CLS</text>
<text class="mut" x="69" y="392" text-anchor="middle">joints</text>
<text class="mut" x="157" y="392" text-anchor="middle">demonstrated actions</text>
<path class="ln" d="M216 365 L244 365"/>
<path class="ah" d="M244 365 L237 361 L237 369 Z"/>
<rect class="blk" x="246" y="343" width="140" height="44" rx="8"/>
<text x="316" y="362" text-anchor="middle">Transformer encoder</text>
<text class="mut" x="316" y="377" text-anchor="middle">4 layers</text>
<path class="ln" d="M386 365 L398 365"/>
<path class="ah" d="M398 365 L391 361 L391 369 Z"/>
<rect class="tok" x="400" y="358" width="14" height="14" rx="2"/>
<text x="424" y="369" text-anchor="start">z</text>
<path class="ln dash" d="M407 356 L407 280 L52 280 L52 262"/>
<path class="ah" d="M52 262 L48 269 L56 269 Z"/>
</svg>
<!-- /arch:act -->
<figcaption>ACT with touch, redrawn from <a href="https://tna001-ai.github.io/LeFlexiTac/docs.html" target="_blank" rel="noopener">LeFlexiTac</a>'s figure (after <a href="https://arxiv.org/abs/2304.13705" target="_blank" rel="noopener">Zhao et al., 2023</a>) to match <a href="https://github.com/TNA001-AI/lerobot_tactile/blob/6e59779ac4a711155474477e7ab6997d7160ead0/src/lerobot/policies/act/modeling_act.py" target="_blank" rel="noopener">its code</a> and commands.</figcaption>
</figure>

**The policy.** A ResNet-18 turns the 224 × 224 camera image, the size LeFlexiTac records, into a 7 × 7 feature map, and each cell becomes one *token*, a feature vector the transformer reads like a word. The tactile CNN turns the map into one vector of 512 numbers, and a linear layer expands it into 4 tokens (`--policy.n_tactile_tokens=4`): unlike the camera's tokens, they aren't patches of the map. With one token each for the joint positions and the latent *z*, the encoder reads all 55 together, so every token, touch included, can attend to every other. The decoder turns 100 learned queries into 100 joint targets.

**Training only.** ACT's CVAE encoder compresses the joint positions and the demonstrated actions into *z*. It doesn't see touch, and on the robot *z* is zero.

#### Diffusion Policy
<figure class="archsvg">
<!-- arch:dp -->
<svg class="arch" viewBox="0 0 720 446" width="720" height="446" role="img" aria-label="Diffusion Policy with touch, as in LeFlexiTac. The observation: for two steps 0.1 s apart, a ResNet-18 with spatial softmax turns the camera image into 64 numbers, the tactile CNN turns the map into 64, and the 6 joint positions go in as they are: 268 numbers. With a 128-number embedding of the noise level k they condition every block of a 1D-convolution U-Net through FiLM: a linear layer gives a scale a and a shift b for its features. The U-Net predicts the noise in a noisy 16-step action chunk; a DDIM step removes part of it. After 16 passes the chunk is clean, and the robot runs 8 of its 16 actions.">
<text class="cap" x="0" y="12" text-anchor="start">Denoising, repeated</text>
<rect class="nz" x="0" y="84" width="6" height="6" opacity="0.35"/>
<rect class="nz" x="6" y="84" width="6" height="6" opacity="0.71"/>
<rect class="nz" x="12" y="84" width="6" height="6" opacity="0.47"/>
<rect class="nz" x="18" y="84" width="6" height="6" opacity="0.83"/>
<rect class="nz" x="24" y="84" width="6" height="6" opacity="0.59"/>
<rect class="nz" x="30" y="84" width="6" height="6" opacity="0.35"/>
<rect class="nz" x="36" y="84" width="6" height="6" opacity="0.71"/>
<rect class="nz" x="42" y="84" width="6" height="6" opacity="0.47"/>
<rect class="nz" x="48" y="84" width="6" height="6" opacity="0.83"/>
<rect class="nz" x="54" y="84" width="6" height="6" opacity="0.59"/>
<rect class="nz" x="60" y="84" width="6" height="6" opacity="0.35"/>
<rect class="nz" x="66" y="84" width="6" height="6" opacity="0.71"/>
<rect class="nz" x="72" y="84" width="6" height="6" opacity="0.47"/>
<rect class="nz" x="78" y="84" width="6" height="6" opacity="0.83"/>
<rect class="nz" x="84" y="84" width="6" height="6" opacity="0.59"/>
<rect class="nz" x="90" y="84" width="6" height="6" opacity="0.35"/>
<rect class="nz" x="0" y="90" width="6" height="6" opacity="0.59"/>
<rect class="nz" x="6" y="90" width="6" height="6" opacity="0.35"/>
<rect class="nz" x="12" y="90" width="6" height="6" opacity="0.71"/>
<rect class="nz" x="18" y="90" width="6" height="6" opacity="0.47"/>
<rect class="nz" x="24" y="90" width="6" height="6" opacity="0.83"/>
<rect class="nz" x="30" y="90" width="6" height="6" opacity="0.59"/>
<rect class="nz" x="36" y="90" width="6" height="6" opacity="0.35"/>
<rect class="nz" x="42" y="90" width="6" height="6" opacity="0.71"/>
<rect class="nz" x="48" y="90" width="6" height="6" opacity="0.47"/>
<rect class="nz" x="54" y="90" width="6" height="6" opacity="0.83"/>
<rect class="nz" x="60" y="90" width="6" height="6" opacity="0.59"/>
<rect class="nz" x="66" y="90" width="6" height="6" opacity="0.35"/>
<rect class="nz" x="72" y="90" width="6" height="6" opacity="0.71"/>
<rect class="nz" x="78" y="90" width="6" height="6" opacity="0.47"/>
<rect class="nz" x="84" y="90" width="6" height="6" opacity="0.83"/>
<rect class="nz" x="90" y="90" width="6" height="6" opacity="0.59"/>
<rect class="nz" x="0" y="96" width="6" height="6" opacity="0.83"/>
<rect class="nz" x="6" y="96" width="6" height="6" opacity="0.59"/>
<rect class="nz" x="12" y="96" width="6" height="6" opacity="0.35"/>
<rect class="nz" x="18" y="96" width="6" height="6" opacity="0.71"/>
<rect class="nz" x="24" y="96" width="6" height="6" opacity="0.47"/>
<rect class="nz" x="30" y="96" width="6" height="6" opacity="0.83"/>
<rect class="nz" x="36" y="96" width="6" height="6" opacity="0.59"/>
<rect class="nz" x="42" y="96" width="6" height="6" opacity="0.35"/>
<rect class="nz" x="48" y="96" width="6" height="6" opacity="0.71"/>
<rect class="nz" x="54" y="96" width="6" height="6" opacity="0.47"/>
<rect class="nz" x="60" y="96" width="6" height="6" opacity="0.83"/>
<rect class="nz" x="66" y="96" width="6" height="6" opacity="0.59"/>
<rect class="nz" x="72" y="96" width="6" height="6" opacity="0.35"/>
<rect class="nz" x="78" y="96" width="6" height="6" opacity="0.71"/>
<rect class="nz" x="84" y="96" width="6" height="6" opacity="0.47"/>
<rect class="nz" x="90" y="96" width="6" height="6" opacity="0.83"/>
<rect class="nz" x="0" y="102" width="6" height="6" opacity="0.47"/>
<rect class="nz" x="6" y="102" width="6" height="6" opacity="0.83"/>
<rect class="nz" x="12" y="102" width="6" height="6" opacity="0.59"/>
<rect class="nz" x="18" y="102" width="6" height="6" opacity="0.35"/>
<rect class="nz" x="24" y="102" width="6" height="6" opacity="0.71"/>
<rect class="nz" x="30" y="102" width="6" height="6" opacity="0.47"/>
<rect class="nz" x="36" y="102" width="6" height="6" opacity="0.83"/>
<rect class="nz" x="42" y="102" width="6" height="6" opacity="0.59"/>
<rect class="nz" x="48" y="102" width="6" height="6" opacity="0.35"/>
<rect class="nz" x="54" y="102" width="6" height="6" opacity="0.71"/>
<rect class="nz" x="60" y="102" width="6" height="6" opacity="0.47"/>
<rect class="nz" x="66" y="102" width="6" height="6" opacity="0.83"/>
<rect class="nz" x="72" y="102" width="6" height="6" opacity="0.59"/>
<rect class="nz" x="78" y="102" width="6" height="6" opacity="0.35"/>
<rect class="nz" x="84" y="102" width="6" height="6" opacity="0.71"/>
<rect class="nz" x="90" y="102" width="6" height="6" opacity="0.47"/>
<rect class="nz" x="0" y="108" width="6" height="6" opacity="0.71"/>
<rect class="nz" x="6" y="108" width="6" height="6" opacity="0.47"/>
<rect class="nz" x="12" y="108" width="6" height="6" opacity="0.83"/>
<rect class="nz" x="18" y="108" width="6" height="6" opacity="0.59"/>
<rect class="nz" x="24" y="108" width="6" height="6" opacity="0.35"/>
<rect class="nz" x="30" y="108" width="6" height="6" opacity="0.71"/>
<rect class="nz" x="36" y="108" width="6" height="6" opacity="0.47"/>
<rect class="nz" x="42" y="108" width="6" height="6" opacity="0.83"/>
<rect class="nz" x="48" y="108" width="6" height="6" opacity="0.59"/>
<rect class="nz" x="54" y="108" width="6" height="6" opacity="0.35"/>
<rect class="nz" x="60" y="108" width="6" height="6" opacity="0.71"/>
<rect class="nz" x="66" y="108" width="6" height="6" opacity="0.47"/>
<rect class="nz" x="72" y="108" width="6" height="6" opacity="0.83"/>
<rect class="nz" x="78" y="108" width="6" height="6" opacity="0.59"/>
<rect class="nz" x="84" y="108" width="6" height="6" opacity="0.35"/>
<rect class="nz" x="90" y="108" width="6" height="6" opacity="0.71"/>
<rect class="nz" x="0" y="114" width="6" height="6" opacity="0.35"/>
<rect class="nz" x="6" y="114" width="6" height="6" opacity="0.71"/>
<rect class="nz" x="12" y="114" width="6" height="6" opacity="0.47"/>
<rect class="nz" x="18" y="114" width="6" height="6" opacity="0.83"/>
<rect class="nz" x="24" y="114" width="6" height="6" opacity="0.59"/>
<rect class="nz" x="30" y="114" width="6" height="6" opacity="0.35"/>
<rect class="nz" x="36" y="114" width="6" height="6" opacity="0.71"/>
<rect class="nz" x="42" y="114" width="6" height="6" opacity="0.47"/>
<rect class="nz" x="48" y="114" width="6" height="6" opacity="0.83"/>
<rect class="nz" x="54" y="114" width="6" height="6" opacity="0.59"/>
<rect class="nz" x="60" y="114" width="6" height="6" opacity="0.35"/>
<rect class="nz" x="66" y="114" width="6" height="6" opacity="0.71"/>
<rect class="nz" x="72" y="114" width="6" height="6" opacity="0.47"/>
<rect class="nz" x="78" y="114" width="6" height="6" opacity="0.83"/>
<rect class="nz" x="84" y="114" width="6" height="6" opacity="0.59"/>
<rect class="nz" x="90" y="114" width="6" height="6" opacity="0.35"/>
<text x="48" y="74" text-anchor="middle">A<tspan class="sub" dy="-6">k</tspan><tspan dy="6">​</tspan>: noisy chunk</text>
<text class="mut" x="48" y="134" text-anchor="middle">16 steps × 6 joints</text>
<path class="ln" d="M98 102 L124 102"/>
<path class="ah" d="M124 102 L117 98 L117 106 Z"/>
<rect class="blk" x="128" y="52.0" width="28" height="100" rx="4"/>
<text class="tiny" x="142" y="106" text-anchor="middle"><tspan>a·x+b</tspan></text>
<rect class="blk" x="176" y="65.0" width="28" height="74" rx="4"/>
<text class="tiny" x="190" y="106" text-anchor="middle"><tspan>a·x+b</tspan></text>
<rect class="blk" x="224" y="78.0" width="28" height="48" rx="4"/>
<text class="tiny" x="238" y="106" text-anchor="middle"><tspan>a·x+b</tspan></text>
<rect class="blk" x="272" y="78.0" width="28" height="48" rx="4"/>
<text class="tiny" x="286" y="106" text-anchor="middle"><tspan>a·x+b</tspan></text>
<rect class="blk" x="320" y="78.0" width="28" height="48" rx="4"/>
<text class="tiny" x="334" y="106" text-anchor="middle"><tspan>a·x+b</tspan></text>
<rect class="blk" x="368" y="65.0" width="28" height="74" rx="4"/>
<text class="tiny" x="382" y="106" text-anchor="middle"><tspan>a·x+b</tspan></text>
<path class="skip" d="M190 61.0 C190 43.0, 382 43.0, 382 61.0"/>
<path class="skip" d="M238 74.0 C238 56.0, 334 56.0, 334 74.0"/>
<path class="ln thin" d="M156 102 L175 102"/>
<path class="ln thin" d="M204 102 L223 102"/>
<path class="ln thin" d="M252 102 L271 102"/>
<path class="ln thin" d="M300 102 L319 102"/>
<path class="ln thin" d="M348 102 L367 102"/>
<text class="mut" x="262" y="214" text-anchor="middle">U-Net: 1D convolutions over the steps, 16 → 8 → 4 and back</text>
<path class="ln" d="M396 102 L432 102"/>
<path class="ah" d="M432 102 L425 98 L425 106 Z"/>
<text class="mut" x="414" y="95" text-anchor="middle">noise</text>
<rect class="b" x="434" y="78" width="132" height="48" rx="8"/>
<text x="500" y="98" text-anchor="middle">DDIM step:</text>
<text x="500" y="114" text-anchor="middle">remove some noise</text>
<path class="ln" d="M500 78 L500 30 L48 30 L48 62"/>
<path class="ah" d="M48 62 L44 55 L52 55 Z"/>
<text class="mut" x="274" y="24" text-anchor="middle">a less noisy chunk goes back in: 16 passes on the robot</text>
<path class="ln" d="M566 102 L592 102"/>
<path class="ah" d="M592 102 L585 98 L585 106 Z"/>
<text class="mut" x="579" y="95" text-anchor="middle">last</text>
<rect class="b" x="594" y="78" width="126" height="48" rx="8"/>
<text x="657" y="98" text-anchor="middle">Clean chunk</text>
<text class="mut" x="657" y="114" text-anchor="middle">16 actions</text>
<text class="mut" x="657" y="144" text-anchor="middle">the robot runs 8,</text>
<text class="mut" x="657" y="158" text-anchor="middle">then looks again</text>
<path class="ln thin" d="M142 196 L142 154.0"/>
<path class="ah" d="M142 154.0 L138 161.0 L146 161.0 Z"/>
<path class="ln thin" d="M190 196 L190 141.0"/>
<path class="ah" d="M190 141.0 L186 148.0 L194 148.0 Z"/>
<path class="ln thin" d="M238 196 L238 128.0"/>
<path class="ah" d="M238 128.0 L234 135.0 L242 135.0 Z"/>
<path class="ln thin" d="M286 196 L286 128.0"/>
<path class="ah" d="M286 128.0 L282 135.0 L290 135.0 Z"/>
<path class="ln thin" d="M334 196 L334 128.0"/>
<path class="ah" d="M334 128.0 L330 135.0 L338 135.0 Z"/>
<path class="ln thin" d="M382 196 L382 141.0"/>
<path class="ah" d="M382 141.0 L378 148.0 L386 148.0 Z"/>
<path class="ln" d="M142 196 L500 196 L500 298"/>
<text class="mut" x="512" y="226" text-anchor="start">FiLM in every block: a Linear layer</text>
<text class="mut" x="512" y="240" text-anchor="start">gives a scale a and a shift b,</text>
<text class="mut" x="512" y="254" text-anchor="start">and its features x become a·x + b</text>
<text class="cap" x="0" y="236" text-anchor="start">Observation, for 2 steps 0.1 s apart</text>
<rect class="train" x="0" y="246" width="400" height="196" rx="10"/>
<image href="/doc/assets/img/il-arch-cam.webp" x="14" y="258" width="84" height="63" preserveAspectRatio="xMidYMid slice"/>
<path class="ln" d="M100 289.5 L110 289.5"/>
<path class="ah" d="M110 289.5 L103 285.5 L103 293.5 Z"/>
<path class="enc" d="M112 266 L236 275 L236 304 L112 313 Z"/>
<text x="174" y="287" text-anchor="middle">ResNet-18 +</text>
<text x="174" y="301" text-anchor="middle">spatial softmax</text>
<image href="/doc/assets/img/il-arch-tac.webp" x="14" y="337" width="84" height="31.5" preserveAspectRatio="none"/>
<path class="ln" d="M100 352.5 L110 352.5"/>
<path class="ah" d="M110 352.5 L103 348.5 L103 356.5 Z"/>
<path class="enc t" d="M112 332 L236 340 L236 365 L112 373 Z"/>
<text class="tt" x="174" y="357" text-anchor="middle">Tactile CNN</text>
<rect class="b" x="14" y="392" width="84" height="28" rx="6"/>
<text x="56" y="410" text-anchor="middle">Joints</text>
<path class="ln" d="M238 289.5 L318 289.5"/>
<path class="ah" d="M318 289.5 L311 285.5 L311 293.5 Z"/>
<text class="mut" x="278" y="283.5" text-anchor="middle">64</text>
<path class="ln" d="M238 352.5 L318 352.5"/>
<path class="ah" d="M318 352.5 L311 348.5 L311 356.5 Z"/>
<text class="tt" x="278" y="346.5" text-anchor="middle">64</text>
<path class="ln" d="M100 406 L318 406"/>
<path class="ah" d="M318 406 L311 402 L311 410 Z"/>
<text class="mut" x="209" y="400" text-anchor="middle">6, as they are</text>
<rect class="obs" x="320" y="262" width="26" height="168" rx="4"/>
<text class="obs-t" x="333" y="346" text-anchor="middle" transform="rotate(-90 333 346)">O<tspan class="sub" dy="3">t</tspan><tspan dy="-3">​</tspan>: 2 × 134 = 268</text>
<path class="ln" d="M346 320 L438 320"/>
<path class="ah" d="M438 320 L431 316 L431 324 Z"/>
<rect class="obs" x="440" y="300" width="120" height="40" rx="6"/>
<text x="500" y="318" text-anchor="middle">Condition</text>
<text class="mut" x="500" y="332" text-anchor="middle">268 + 128 = 396</text>
<rect class="b" x="440" y="380" width="120" height="44" rx="8"/>
<text x="500" y="398" text-anchor="middle">Noise level k</text>
<text class="mut" x="500" y="413" text-anchor="middle">→ 128 numbers</text>
<path class="ln" d="M500 380 L500 342"/>
<path class="ah" d="M500 342 L496 349 L504 349 Z"/>
</svg>
<!-- /arch:dp -->
<figcaption>Diffusion Policy with touch, redrawn from <a href="https://tna001-ai.github.io/LeFlexiTac/docs.html" target="_blank" rel="noopener">LeFlexiTac</a>'s figure (after <a href="https://arxiv.org/abs/2303.04137" target="_blank" rel="noopener">Chi et al., 2023</a>) to match <a href="https://github.com/TNA001-AI/lerobot_tactile/blob/6e59779ac4a711155474477e7ab6997d7160ead0/src/lerobot/policies/diffusion/modeling_diffusion.py" target="_blank" rel="noopener">its code</a> and commands.</figcaption>
</figure>

**Observation (bottom).** For the current step and the one before, a ResNet-18 encodes the camera image into 64 numbers, the tactile CNN encodes the map into 64 (`--policy.tactile_feature_dim=64` in LeFlexiTac's command), and the 6 joint positions go in as they are. In LeFlexiTac's setup the two steps are 0.1 s apart: each training sample takes its frames three apart from the 30 fps recording (`--policy.frame_stride=3`), and the robot runs the policy at 10 fps.

**Denoising (top).** The policy starts from random noise in place of a 16-step action chunk and removes it a part at a time. Training uses 100 noise levels; on the robot, LeFlexiTac's DDIM setting takes 16 passes. In each pass, a U-Net of 1D convolutions over time predicts the noise. The observation and the current noise level *k* condition every block of it through *FiLM*: a linear layer gives a scale *a* and a shift *b* for that block's features *x*, which become *a·x* + *b*. So touch steers every pass. The robot runs 8 of the 16 actions, then the policy looks again.
:::

Pi0.5 and SmolVLA use the same CNN, with tokens of 256 numbers projected to the model's width and placed with its image and language tokens: see [VLA with touch](/doc/robot-learning/vla/).

Keep an eye on how much the policy leans on touch: in Touch in the Wild, a variant that simply joined a tactile CNN's features to the image's pressed too hard on a whiteboard and set off the robot's safety stops ([paper](https://arxiv.org/abs/2507.15062), Sec. 5.3).

<details class="more">
<summary>Requirements and limitations <span>One arm, one sensor, real-robot code</span></summary>

- An SO-100 or SO-101 arm with LeFlexiTac's tactile gripper and one sensor, read through PyFlexiTac.
- Demonstrations by teleoperation, recorded as a LeRobot dataset after a [baseline calibration](/doc/get-started/stream/#first-signal).
- Code: [lerobot_tactile](https://github.com/TNA001-AI/lerobot_tactile), a LeRobot fork (Apache-2.0) that runs on the real robot.

</details>

### B: one 3D space {#unified}

<div class="appr">
<div class="mini"><div class="mini-in"><span>Camera points</span><span class="t">Tactile points</span></div><span class="mini-step">↓ same 3D frame</span><span class="mini-out">One point cloud</span></div>
<div class="appr-body">
<p><b>Best for</b> tasks where it matters where contact happens in the scene: spatial reasoning and fine two-arm manipulation.</p>
<p><b>Open pipeline</b> 3D-ViTac, with code from VT-Refine</p>
<p class="appr-links"><a href="https://binghao-huang.github.io/3D-ViTac/" target="_blank" rel="noopener">3D-ViTac</a> · <a href="https://github.com/NVlabs/vt-refine" target="_blank" rel="noopener">VT-Refine code</a> · <a href="/doc/robot-learning/tactile-representation/#build">Build the 3D frame</a></p>
</div>
</div>

[3D-ViTac](https://binghao-huang.github.io/3D-ViTac/) places every taxel by forward kinematics in the same frame as the camera's points and adds it to their cloud, with a flag that tells the two kinds of point apart. One point-cloud encoder reads both, and its features condition a Diffusion Policy. [Tactile representation](/doc/robot-learning/tactile-representation/#build) shows how such a frame is built, step by step.

On 3D-ViTac's four two-arm tasks, this beat the same point-cloud policy given touch as separate tactile images through a CNN: 16 to 18 of 20 trials against 10 to 14 ([paper](https://arxiv.org/abs/2410.24091), Table 1). The cost is calibration: the camera's points and the pads' poses must share one frame.

<details class="more">
<summary>Requirements and limitations <span>Two arms, calibration, code tested in simulation only</span></summary>

- Two arms, four sensors and depth cameras, with the cameras and the pads calibrated into one frame.
- 3D-ViTac's own training code isn't released: [its repository](https://github.com/binghao-huang/3d-vitac-training-code) points to VT-Refine's pre-training, which it calls the same setup. That code trains on VT-Refine's released demonstrations and is tested in simulation. Real-robot code isn't out yet.
- It also differs from the 3D-ViTac paper: its encoder is a PointNet rather than PointNet++ and takes no joint positions, and its pads are 12 × 32 FlexiTac sensors rather than 16 × 16.
- Licenses: the training code is MIT, but the VT-Refine repository and its data are for non-commercial use ([details](/doc/simulation/#vt-refine)).

</details>

### C: pretrained visuo-tactile features {#pretrained}

<div class="appr">
<div class="mini"><div class="mini-in"><span>Image</span><span class="t">Touch</span></div><span class="mini-step">↓ pretrained together</span><span class="mini-out">Visuo-tactile features</span></div>
<div class="appr-body">
<p><b>Best for</b> tasks with few demonstrations, and one encoder reused across tasks.</p>
<p><b>Open pipeline</b> Touch in the Wild</p>
<p class="appr-links"><a href="https://binghao-huang.github.io/touch_in_the_wild/" target="_blank" rel="noopener">Project</a> · <a href="https://github.com/XinyueZhuXY/touch_in_the_wild" target="_blank" rel="noopener">Code</a> · <a href="https://huggingface.co/xinyue-zhu/pretrained_mae" target="_blank" rel="noopener">Pretrained encoder</a> · <a href="https://huggingface.co/datasets/binghaohuang-robot/touch_in_the_wild-dataset" target="_blank" rel="noopener">Dataset</a> · <a href="https://github.com/XinyueZhuXY/touch_in_the_wild#training-diffusionpolicies" target="_blank" rel="noopener">README: Training</a> · <a href="https://github.com/XinyueZhuXY/touch_in_the_wild#realworld-deployment" target="_blank" rel="noopener">README: Deployment</a></p>
</div>
</div>

[Touch in the Wild](https://binghao-huang.github.io/touch_in_the_wild/) first pretrains an encoder on more than 2.6 million image and touch pairs from its handheld demonstrations. A CLIP image encoder reads the camera image, a three-layer CNN reads the two tactile maps, and cross-attention lets each attend to the other. Training hides parts of the tactile images and learns to rebuild them: a masked autoencoder (MAE). For a task, the encoder's output and the gripper's pose and width condition a Diffusion Policy, and the encoder keeps training with it at a lower learning rate ([Pretraining with touch](/doc/robot-learning/pretraining/)).

The pretraining counts most when task demonstrations are few: with 30 or 60 test-tube demonstrations, the same policy without it often stalled after the grasp ([paper](https://arxiv.org/abs/2507.15062), Sec. 5.3).

<details class="more">
<summary>Requirements and limitations <span>A handheld gripper, SLAM, older firmware</span></summary>

- An xArm 850 runs the policy, with the xArm Gripper, the printed finger holder and GoPro mount from the [gripper guide](https://docs.google.com/document/d/1Gxd2PzVo-sH_XbvnVw_r3eI5i3I3t0rr7JdhpN1PJMA/edit?tab=t.0#heading=h.dcjpnwh7wh40), and the two sensors. An HDMI capture card brings in the GoPro feed, and training needs an NVIDIA GPU. The demonstrations come from a handheld UMI gripper and a SLAM pipeline, which needs a mapping video and a gripper-calibration video each session.
- Older text-output firmware, which its repositories don't include ([why](/doc/robot-learning/data-collection/#umi)).
- Code: [touch_in_the_wild](https://github.com/XinyueZhuXY/touch_in_the_wild) (MIT). The dataset and the pretrained encoder are released; the pretraining set alone is about 88 GB.

</details>

### Compare the three {#pipelines}

| | A: separate encoder | B: one 3D space | C: pretrained features |
| --- | --- | --- | --- |
| **Best for** | A first tactile policy; adding touch to a policy you use | Where contact happens in the scene; two-arm tasks | Few task demonstrations |
| **Touch input** | A 2D map per pad | 3D points beside the camera's | Maps, pretrained with the camera's images |
| **Setup** | Easiest: one arm, one sensor | Harder: a two-arm rig and calibration; no real-robot code yet | Harder: older firmware and a SLAM setup |
| **Open pipeline** | LeFlexiTac | 3D-ViTac · VT-Refine | Touch in the Wild |

*Setup* is our judgment from the hardware and code each one needs. The Isaac Sim recordings from Data collection aren't wired into any of these yet ([their format](/doc/simulation/#web)).

## Train and evaluate your own policy {#first-policy}

Approach A is the quickest to try: LeFlexiTac and ACT, on an SO-100/101 arm or from LeFlexiTac's public dataset and checkpoints.

:::cards[path]
#### Train a policy | /doc/robot-learning/imitation-learning/train/ | robot
Add touch to ACT with three flags, then train it with and without touch.

#### Evaluate a policy | /doc/robot-learning/imitation-learning/evaluate/ | check
Check that touch made the difference and that the policy really uses it, with best practices for touch.
:::

Elsewhere in Learning with FlexiTac: [VLA with touch](/doc/robot-learning/vla/), [reinforcement learning in simulation](/doc/simulation/#vt-refine) and [visuo-tactile pretraining](/doc/robot-learning/pretraining/).
