---
title: Vision and touch in one 3D space
sidebar_label: One 3D space
description: Place every taxel beside the camera's points in one cloud, so one encoder sees where contact happens, as 3D-ViTac does.
---

<div class="appr">
<div class="mini"><div class="mini-in"><span>Camera points</span><span class="t">Tactile points</span></div><span class="mini-step">↓ same 3D frame</span><span class="mini-out">One point cloud</span></div>
<div class="appr-body">
<p><b>Best for</b> tasks where it matters where contact happens in the scene: spatial reasoning and fine two-arm manipulation.</p>
<p><b>Open pipeline</b> 3D-ViTac, with code from VT-Refine</p>
<p class="appr-links"><a href="https://binghao-huang.github.io/3D-ViTac/" target="_blank" rel="noopener">3D-ViTac</a> · <a href="https://github.com/NVlabs/vt-refine" target="_blank" rel="noopener">VT-Refine code</a> · <a href="/doc/robot-learning/tactile-representation/#build">Build the 3D frame</a></p>
</div>
</div>

## How it works {#how}

<figure class="archsvg">
<!-- arch:vitac -->
<svg class="arch" viewBox="0 0 720 326" width="720" height="326" role="img" aria-label="3D-ViTac's policy. Three RGB-D cameras give a raw point cloud, which is cropped to the workspace and reduced to 512 visual points by farthest point sampling. The four pads' 16 by 16 tactile maps and the robot's joint positions give 1,024 tactile points: forward kinematics places each taxel in 3D, and each point keeps its reading. Both sets are joined into one point cloud of 1,536 points in the robot's base frame, each flagged visual or tactile. A PointNet++ encoder turns it into 256 numbers, which condition a Diffusion Policy that denoises a sequence of joint positions.">
<text class="cap" x="0" y="12" text-anchor="start">Vision</text>
<rect class="ph" x="0" y="22" width="140" height="120" rx="8"/>
<image href="/doc/assets/img/il-3dv-raw.webp" x="6" y="28" width="128" height="108" preserveAspectRatio="xMidYMid meet"/>
<text x="70" y="158" text-anchor="middle">Raw point cloud</text>
<text class="mut" x="70" y="171" text-anchor="middle">3 RGB-D cameras, merged</text>
<text class="mut" x="181" y="66" text-anchor="middle">crop to the</text>
<text class="mut" x="181" y="78" text-anchor="middle">workspace</text>
<path class="ln" d="M140 86 L220 86"/>
<path class="ah" d="M220 86 L213 82 L213 90 Z"/>
<rect class="ph" x="222" y="22" width="140" height="120" rx="8"/>
<image href="/doc/assets/img/il-3dv-visual.webp" x="228" y="28" width="128" height="108" preserveAspectRatio="xMidYMid meet"/>
<text x="292" y="158" text-anchor="middle">512 visual points</text>
<text class="mut" x="292" y="171" text-anchor="middle">farthest point sampling</text>
<text class="cap" x="0" y="196" text-anchor="start">Touch</text>
<svg x="0" y="205" width="32" height="32" viewBox="0 0 75 75" preserveAspectRatio="none"><image href="/doc/assets/img/il-3dv-maps.webp" width="300" height="75"/></svg>
<svg x="36" y="205" width="32" height="32" viewBox="75 0 75 75" preserveAspectRatio="none"><image href="/doc/assets/img/il-3dv-maps.webp" width="300" height="75"/></svg>
<svg x="72" y="205" width="32" height="32" viewBox="150 0 75 75" preserveAspectRatio="none"><image href="/doc/assets/img/il-3dv-maps.webp" width="300" height="75"/></svg>
<svg x="108" y="205" width="32" height="32" viewBox="225 0 75 75" preserveAspectRatio="none"><image href="/doc/assets/img/il-3dv-maps.webp" width="300" height="75"/></svg>
<text class="mut" x="70" y="252" text-anchor="middle">Tactile maps, 16 × 16 each</text>
<rect class="b" x="0" y="262" width="140" height="26" rx="6"/>
<text x="70" y="279" text-anchor="middle">Joint positions</text>
<path class="ln" d="M140 222 L152 222 L152 275 L140 275"/>
<text class="mut" x="187" y="236" text-anchor="middle">forward</text>
<text class="mut" x="187" y="248" text-anchor="middle">kinematics</text>
<path class="ln" d="M152 256 L220 256"/>
<path class="ah" d="M220 256 L213 252 L213 260 Z"/>
<rect class="ph" x="222" y="206" width="140" height="84" rx="8"/>
<image href="/doc/assets/img/il-3dv-tactile.webp" x="228" y="212" width="128" height="72" preserveAspectRatio="xMidYMid meet"/>
<text x="292" y="306" text-anchor="middle">1,024 tactile points</text>
<text class="mut" x="292" y="319" text-anchor="middle">4 pads × 256 taxels, with readings</text>
<path class="ln" d="M362 86 L381 86 L381 256 L362 256"/>
<path class="ln" d="M381 150 L398 150"/>
<path class="ah" d="M398 150 L391 146 L391 154 Z"/>
<rect class="ph" x="400" y="40" width="175" height="200" rx="8"/>
<image href="/doc/assets/img/il-3dv-fused.webp" x="406" y="46" width="163" height="188" preserveAspectRatio="xMidYMid meet"/>
<text class="cap" x="400" y="30" text-anchor="start">One point cloud</text>
<text x="487" y="256" text-anchor="middle">1,536 points, robot's base frame</text>
<text class="mut" x="487" y="270" text-anchor="middle">each flagged visual or tactile</text>
<text class="cap" x="600" y="30" text-anchor="start">Policy</text>
<path class="ln" d="M575 140 L588 140 L588 72 L598 72"/>
<path class="ah" d="M598 72 L591 68 L591 76 Z"/>
<rect class="blk" x="600" y="40" width="120" height="64" rx="8"/>
<text x="660" y="62" text-anchor="middle">PointNet++</text>
<text class="mut" x="660" y="77" text-anchor="middle">3 set abstractions</text>
<text class="mut" x="660" y="91" text-anchor="middle">→ 256 numbers</text>
<path class="ln" d="M660 104 L660 128"/>
<path class="ah" d="M660 128 L656 121 L664 121 Z"/>
<rect class="blk" x="600" y="130" width="120" height="64" rx="8"/>
<text x="660" y="152" text-anchor="middle">Diffusion Policy</text>
<text class="mut" x="660" y="167" text-anchor="middle">denoises, conditioned</text>
<text class="mut" x="660" y="181" text-anchor="middle">on the 256 numbers</text>
<path class="ln" d="M660 194 L660 218"/>
<path class="ah" d="M660 218 L656 211 L664 211 Z"/>
<rect class="act" x="619" y="222" width="14" height="14" rx="2" fill="#ee9a8f"/>
<rect class="act" x="637" y="222" width="14" height="14" rx="2" fill="#f5c98a"/>
<rect class="act" x="655" y="222" width="14" height="14" rx="2" fill="#f3e59a"/>
<rect class="act" x="673" y="222" width="14" height="14" rx="2" fill="#a9d99b"/>
<circle class="dot" cx="691" cy="229" r="1.4"/>
<circle class="dot" cx="696" cy="229" r="1.4"/>
<circle class="dot" cx="701" cy="229" r="1.4"/>
<rect class="act" x="705" y="222" width="14" height="14" rx="2" fill="#e7a1c9"/>
<text x="660" y="254" text-anchor="middle">Action sequence</text>
<text class="mut" x="660" y="268" text-anchor="middle">joint positions</text>
</svg>
<!-- /arch:vitac -->
<figcaption>3D-ViTac's policy for its two-arm tasks, redrawn from Figure 3 of its <a href="https://arxiv.org/abs/2410.24091" target="_blank" rel="noopener">paper</a> with that figure's own images. The sizes come from the paper's Sec. 4.2 and App. B.4.</figcaption>
</figure>

**Points (left).** [3D-ViTac](https://binghao-huang.github.io/3D-ViTac/) merges the point clouds of three RGB-D cameras, crops them to the workspace, reduces them to 512 points by farthest point sampling and moves them into the robot's base frame. Each pad's 256 taxels become points too: forward kinematics on the joint positions gives every pad's pose, and each point keeps its reading as a fourth number (the visual points get an empty one). With four pads, that's 1,024 tactile points. [Tactile representation](/doc/robot-learning/tactile-representation/#build) builds such a frame step by step with VT-Refine's numbers: its 12 × 32 pads give 1,536 tactile points, 2,048 points in all.

**Policy (right).** The two sets are joined into one cloud in the robot's base frame, so each tactile reading sits at its taxel's place among the cameras' points, and a one-hot flag marks each point as visual or tactile. A PointNet++ encoder turns the 1,536 points into 256 numbers, which condition a Diffusion Policy that denoises a sequence of joint positions ([paper](https://arxiv.org/abs/2410.24091), Sec. 4 and App. B.4).

**Same points, another use.** A policy isn't the only thing that can learn from them. [3D World Simulator](/doc/robot-learning/world-models/) uses the same kind of touch points to predict what a robot will see and feel next.

## Results {#results}

On 3D-ViTac's four two-arm tasks, this beat the same point-cloud policy given touch as separate tactile images through a CNN: 16 to 18 of 20 trials against 10 to 14 ([paper](https://arxiv.org/abs/2410.24091), Table 1). The cost is calibration: the cameras' points and the pads' poses must share one frame.

## Requirements and limitations {#requirements}

- Two arms, four sensors and depth cameras, with the cameras and the pads calibrated into one frame.
- 3D-ViTac's own training code isn't released: [its repository](https://github.com/binghao-huang/3d-vitac-training-code) points to VT-Refine's pre-training, which it calls the same setup. That code trains on VT-Refine's released demonstrations and is tested in simulation. Real-robot code isn't out yet.
- It also differs from the 3D-ViTac paper: its encoder is a PointNet rather than PointNet++, and its ALOHA pads are 12 × 32 FlexiTac sensors rather than 16 × 16. As in the paper, its ALOHA configs give the policy only the merged point cloud. Its semi-humanoid configs also give it the 16 joint positions through a small MLP.
- Licenses: the training code is MIT, but the VT-Refine repository and its data are for non-commercial use ([details](/doc/simulation/#vt-refine)).
