---
title: Separate tactile encoder
sidebar_label: Separate encoder
description: Give touch its own small network and feed its features into ACT or Diffusion Policy, as LeFlexiTac does.
---

<div class="appr">
<div class="mini"><div class="mini-in"><span>Image</span><span class="t">Touch</span><span>Joints</span></div><span class="mini-step">↓ one encoder each</span><span class="mini-out">Fused in the policy</span></div>
<div class="appr-body">
<p><b>Best for</b> adding touch to a policy you already use. The quickest start.</p>
<p><b>Open pipeline</b> LeFlexiTac: ACT, Diffusion Policy, Pi0.5, SmolVLA</p>
<p class="appr-links"><a href="https://tna001-ai.github.io/LeFlexiTac/" target="_blank" rel="noopener">Project</a> · <a href="https://github.com/TNA001-AI/lerobot_tactile" target="_blank" rel="noopener">Code</a> · <a href="/doc/robot-learning/imitation-learning/lerobot/">Example with LeRobot</a> · <a href="/doc/robot-learning/imitation-learning/lerobot/#no-robot">Data and checkpoints</a></p>
</div>
</div>

## How touch joins the policy {#how}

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

## Requirements and limitations {#requirements}

- An SO-100 or SO-101 arm with LeFlexiTac's tactile gripper and one sensor, read through PyFlexiTac.
- Demonstrations by teleoperation, recorded as a LeRobot dataset after a [baseline calibration](/doc/get-started/stream/#first-signal).
- Code: [lerobot_tactile](https://github.com/TNA001-AI/lerobot_tactile), a LeRobot fork (Apache-2.0) that runs on the real robot.

## Try it {#try}

[Example with LeRobot](/doc/robot-learning/imitation-learning/lerobot/) trains ACT this way, once with touch and once without, on an SO-100/101 arm or from LeFlexiTac's public dataset, then checks that touch made the difference.
