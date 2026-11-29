---
title: Imitation learning with touch
sidebar_label: Imitation learning
description: What touch adds to robot policies, shown on four tasks, and four ways to bring it into one.
---

<script>(function(){var m={"#leflexitac":"/doc/robot-learning/imitation-learning/lerobot/","#touch-in-the-wild":"/doc/robot-learning/imitation-learning/pretrained/","#today":"#integrate","#separate":"/doc/robot-learning/imitation-learning/separate-encoder/","#unified":"/doc/robot-learning/imitation-learning/3d-space/","#pretrained":"/doc/robot-learning/imitation-learning/pretrained/","#consensus":"/doc/robot-learning/imitation-learning/consensus/"},t=m[location.hash];if(t)location.replace(t);})();</script>

Start here to see why touch helps and four ways to bring it into a policy, then try one in the [Example with LeRobot](/doc/robot-learning/imitation-learning/lerobot/). It builds on [Data collection](/doc/robot-learning/data-collection/) and [Tactile representation](/doc/robot-learning/tactile-representation/).

<div class="il-start">
<a href="/doc/robot-learning/imitation-learning/lerobot/#with-robot"><b>Train your first policy</b><span>LeFlexiTac and ACT on an SO-100/101 arm</span></a>
<a href="/doc/robot-learning/imitation-learning/lerobot/#no-robot"><b>Start with a dataset</b><span>No robot needed: public data and checkpoints</span></a>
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

LeFlexiTac's largest gain has no clip: taking a pen out of a bag, where the camera can't see the grasp, ACT went from 7 to 23 successes out of 30 ([results](https://tna001-ai.github.io/LeFlexiTac/)). Touch helps where the camera can't settle what happens at contact. [Example with LeRobot](/doc/robot-learning/imitation-learning/lerobot/#evaluate) shows how to test that on your task.

## How to learn with touch {#integrate}

Imitation learning trains a policy on demonstrations: at every step, it learns to predict what the operator did from what the robot observed. Policies such as ACT and Diffusion Policy predict a chunk of the next *H* actions at once, from the camera image *V*, the tactile maps *T* and the joint positions *q*:

<p class="eq"><i>â</i><sub><i>t</i>&thinsp;:&thinsp;<i>t</i>+<i>H</i>−1</sub> = <i>π</i><sub><i>θ</i></sub>(<i>V</i><sub><i>t</i></sub>, <i>T</i><sub><i>t</i></sub>, <i>q</i><sub><i>t</i></sub>)</p>

Adding touch rarely needs a new framework. The tactile maps get an encoder, and its features join the others. The policy, its loss and the training loop stay the same. The open projects built on FlexiTac add touch in four ways: the first three like this, and the fourth, the most advanced, by giving each sense policies of its own. They can be combined: Touch in the Wild gives touch an encoder of its own and pretrains it together with the camera's.

<div class="ways">
<a class="way" href="/doc/robot-learning/imitation-learning/separate-encoder/"><span class="way-h"><b>Separate encoder</b></span><span class="way-d">Touch gets its own small network, and its features join the camera's inside the policy.</span><span class="mini"><span class="mini-in"><span>Image</span><span class="t">Touch</span><span>Joints</span></span><span class="mini-step">↓ one encoder each</span><span class="mini-out">Fused in the policy</span></span><span class="way-ex">LeFlexiTac: ACT, Diffusion Policy</span></a>
<a class="way" href="/doc/robot-learning/imitation-learning/3d-space/"><span class="way-h"><b>One 3D space</b></span><span class="way-d">Each taxel becomes a 3D point beside the camera's, so one encoder sees where contact happens.</span><span class="mini"><span class="mini-in"><span>Camera points</span><span class="t">Tactile points</span></span><span class="mini-step">↓ same 3D frame</span><span class="mini-out">One point cloud</span></span><span class="way-ex">3D-ViTac · VT-Refine</span></a>
<a class="way" href="/doc/robot-learning/imitation-learning/pretrained/"><span class="way-h"><b>Pretrained features</b></span><span class="way-d">An encoder first learns from many image and touch pairs, then trains on with the policy.</span><span class="mini"><span class="mini-in"><span>Image</span><span class="t">Touch</span></span><span class="mini-step">↓ pretrained together</span><span class="mini-out">Visuo-tactile features</span></span><span class="way-ex">Touch in the Wild</span></a>
<a class="way" href="/doc/robot-learning/imitation-learning/consensus/"><span class="way-h"><b>Policy consensus</b><span class="way-tag">Most advanced</span></span><span class="way-d">Vision and touch get policies of their own, and a router weighs their predictions.</span><span class="mini"><span class="mini-in"><span>Image</span><span class="t">Touch</span></span><span class="mini-step">↓ policies of their own</span><span class="mini-out">Weighted consensus</span></span><span class="way-ex">Policy Consensus</span></a>
</div>

### Compare the four {#pipelines}

| | Separate encoder | One 3D space | Pretrained features | Policy consensus |
| --- | --- | --- | --- | --- |
| **Best for** | A first tactile policy; adding touch to a policy you use | Where contact happens in the scene; two-arm tasks | Few task demonstrations | Touch that matters for a moment; adding a touch policy to a vision one |
| **Touch input** | A 2D map per pad | 3D points beside the camera's | Maps, pretrained with the camera's images | A 2D map per pad, with policies of its own |
| **Setup** | Easiest: one arm, one sensor | Harder: a two-arm rig and calibration; no real-robot code yet | Harder: older firmware and a SLAM setup | Harder: a UR5e rig, older firmware, research code |
| **Open pipeline** | LeFlexiTac | 3D-ViTac · VT-Refine | Touch in the Wild | Policy Consensus |

*Setup* is our judgment from the hardware and code each one needs. The Isaac Sim recordings from Data collection aren't wired into any of these yet ([their format](/doc/simulation/#web)).

## Example with LeRobot {#first-policy}

A separate encoder is the quickest to try: add touch to ACT on LeFlexiTac's LeRobot fork, train it with and without touch on an SO-100/101 arm or from the public dataset, then check that touch made the difference.

<div class="actions"><a class="btn primary" href="/doc/robot-learning/imitation-learning/lerobot/">Example with LeRobot <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></a></div>

Elsewhere in Learning with FlexiTac: [VLA with touch](/doc/robot-learning/vla/), [reinforcement learning in simulation](/doc/simulation/#vt-refine) and [visuo-tactile pretraining](/doc/robot-learning/pretraining/).
