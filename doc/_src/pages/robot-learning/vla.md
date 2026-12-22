---
title: VLA with touch
sidebar_label: VLA
description: How FlexiTac touch joins a vision-language-action model, Pi0.5 or SmolVLA, and how to train and run one.
---

<script>(function(){var m={"#today":"#train","#leflexitac":"#train"},t=m[location.hash];if(t)location.replace(t);})();</script>

A robot policy is a model that decides what the robot does next. A vision-language-action model (VLA) is a policy built on a model that has already learned from images and text: it takes a camera image and an instruction in words, and outputs robot motion. [LeFlexiTac](https://tna001-ai.github.io/LeFlexiTac/) adds FlexiTac touch to two open ones, Pi0.5 and SmolVLA. The idea is simple: **touch becomes a few more tokens in the sequence the model already reads.** This page shows how, then trains Pi0.5.

If this is your first tactile policy, start with ACT in [Example with LeRobot](/doc/robot-learning/imitation-learning/lerobot/). It is much smaller, and uses the same robot, sensor and recordings.

## How touch joins the model {#how}

:::tabs[vla-model]
#### Pi0.5
<figure class="archsvg">
<!-- arch:pi05 -->
<svg class="arch" viewBox="0 0 640 452" width="640" height="452" role="img" aria-label="Pi0.5 with touch, as in LeFlexiTac. Step 1, every input becomes tokens: an image encoder turns the camera image into 256 tokens, a small tactile CNN, which is the added part, turns the 12 by 32 tactile map into 32, and a tokenizer turns one text, holding the instruction and the joint positions as numbers, into up to 200. Step 2, the vision-language model reads them as one sequence, in this order; image, touch and text use each other through attention. Step 3, the action expert starts from random noise and, using features from every layer of the model, removes it in 10 passes. The result is 50 actions, the next 5 seconds. Every part is trained.">
<rect class="blk" x="0" y="207" width="640" height="99" rx="10"/>
<circle class="no" cx="9" cy="10" r="9"/>
<text class="no-t" x="9" y="14" text-anchor="middle">1</text>
<text class="step" x="25" y="14" text-anchor="start">Every input becomes tokens</text>
<text x="56.0" y="42" text-anchor="middle">Camera image</text>
<image href="/doc/assets/img/il-arch-cam.webp" x="4" y="48" width="104" height="78" preserveAspectRatio="xMidYMid slice"/>
<path class="ln" d="M56.0 128 L56.0 141"/>
<path class="ah" d="M56.0 141 L52.0 134 L60.0 134 Z"/>
<path class="enc" d="M0.0 143 L112.0 143 L103.0 179 L9.0 179 Z"/>
<text x="56.0" y="158" text-anchor="middle">Image encoder</text>
<text class="mut" x="56.0" y="171" text-anchor="middle">trained</text>
<path class="ln" d="M56.0 179 L56.0 206"/>
<path class="ah" d="M56.0 206 L52.0 199 L60.0 199 Z"/>
<text class="mut" x="64.0" y="196" text-anchor="start">256 tokens</text>
<rect class="tok" x="10" y="214" width="12" height="12" rx="2"/>
<rect class="tok" x="26" y="214" width="12" height="12" rx="2"/>
<rect class="tok" x="42" y="214" width="12" height="12" rx="2"/>
<rect class="tok" x="58" y="214" width="12" height="12" rx="2"/>
<circle class="dot" cx="75.0" cy="220.0" r="1.4"/>
<circle class="dot" cx="80.0" cy="220.0" r="1.4"/>
<circle class="dot" cx="85.0" cy="220.0" r="1.4"/>
<rect class="tok" x="90" y="214" width="12" height="12" rx="2"/>
<text class="tt" x="207.0" y="42" text-anchor="middle">Touch</text>
<rect class="pill" x="228.0" y="31" width="36" height="15" rx="7.5"/>
<text class="pill-t" x="246.0" y="42" text-anchor="middle">added</text>
<image href="/doc/assets/img/il-arch-tac.webp" x="140" y="49" width="168" height="63" preserveAspectRatio="none"/>
<rect class="frame t" x="140" y="49" width="168" height="63" rx="0"/>
<text class="mut" x="224.0" y="124" text-anchor="middle">12 × 32 readings, bright = pressed</text>
<path class="ln t" d="M224.0 129 L224.0 141"/>
<path class="ah t" d="M224.0 141 L220.0 134 L228.0 134 Z"/>
<path class="enc t" d="M165.0 143 L283.0 143 L274.0 179 L174.0 179 Z"/>
<text class="tt" x="224.0" y="158" text-anchor="middle">Tactile CNN</text>
<text class="tt sm" x="224.0" y="171" text-anchor="middle">trained</text>
<path class="ln t" d="M224.0 179 L224.0 206"/>
<path class="ah t" d="M224.0 206 L220.0 199 L228.0 199 Z"/>
<text class="tt sm" x="232.0" y="196" text-anchor="start">32 tokens</text>
<rect class="tok t" x="178" y="214" width="12" height="12" rx="2"/>
<rect class="tok t" x="194" y="214" width="12" height="12" rx="2"/>
<rect class="tok t" x="210" y="214" width="12" height="12" rx="2"/>
<rect class="tok t" x="226" y="214" width="12" height="12" rx="2"/>
<circle class="dot" cx="243.0" cy="220.0" r="1.4"/>
<circle class="dot" cx="248.0" cy="220.0" r="1.4"/>
<circle class="dot" cx="253.0" cy="220.0" r="1.4"/>
<rect class="tok t" x="258" y="214" width="12" height="12" rx="2"/>
<text x="488.0" y="42" text-anchor="middle">Instruction and joint positions, as one text</text>
<rect class="b" x="336" y="48" width="304" height="78" rx="8"/>
<text x="348" y="76" text-anchor="start">Task: Grab the pen from the bag and place it</text>
<text x="348" y="91" text-anchor="start">in the basket next to it,</text>
<text x="348" y="106" text-anchor="start">State: 131 40 212 88 127 9;<tspan class="note" dx="8">← 6 joints, each 0 to 255</tspan></text>
<path class="ln" d="M488.0 128 L488.0 141"/>
<path class="ah" d="M488.0 141 L484.0 134 L492.0 134 Z"/>
<path class="enc" d="M409.0 143 L567.0 143 L558.0 179 L418.0 179 Z"/>
<text x="488.0" y="158" text-anchor="middle">Tokenizer</text>
<text class="mut" x="488.0" y="171" text-anchor="middle">splits it into word pieces</text>
<path class="ln" d="M488.0 179 L488.0 206"/>
<path class="ah" d="M488.0 206 L484.0 199 L492.0 199 Z"/>
<text class="mut" x="496.0" y="196" text-anchor="start">up to 200</text>
<rect class="tok" x="442" y="214" width="12" height="12" rx="2"/>
<rect class="tok" x="458" y="214" width="12" height="12" rx="2"/>
<rect class="tok" x="474" y="214" width="12" height="12" rx="2"/>
<rect class="tok" x="490" y="214" width="12" height="12" rx="2"/>
<circle class="dot" cx="507.0" cy="220.0" r="1.4"/>
<circle class="dot" cx="512.0" cy="220.0" r="1.4"/>
<circle class="dot" cx="517.0" cy="220.0" r="1.4"/>
<rect class="tok" x="522" y="214" width="12" height="12" rx="2"/>
<path class="arc t" d="M224 230 C224 252, 56 252, 56 230"/>
<path class="arc t" d="M224 230 C224 258, 488 258, 488 230"/>
<path class="arc" d="M56 230 C56 270, 488 270, 488 230"/>
<text class="mut" x="500" y="247" text-anchor="start">attention: image, touch</text>
<text class="mut" x="500" y="260" text-anchor="start">and text use each other</text>
<circle class="no" cx="23" cy="276" r="9"/>
<text class="no-t" x="23" y="280" text-anchor="middle">2</text>
<text class="step" x="39" y="280" text-anchor="start">The vision-language model reads them as one sequence</text>
<text class="mut" x="39" y="296" text-anchor="start">This is PaliGemma, pretrained on images and text, then trained further here.</text>
<circle class="no" cx="9" cy="336" r="9"/>
<text class="no-t" x="9" y="340" text-anchor="middle">3</text>
<text class="step" x="25" y="340" text-anchor="start">The action expert turns noise into motion</text>
<path class="ln" d="M392 306 L392 356"/>
<path class="ah" d="M392 356 L388 349 L396 349 Z"/>
<text class="mut" x="402" y="336" text-anchor="start">features from every layer</text>
<rect class="ph2" x="0" y="358" width="150" height="58" rx="8"/>
<path class="wav" d="M10.0 363.3 L15.9 361.7 L21.8 366.1 L27.7 361.1 L33.6 365.1 L39.5 363.6 L45.5 360.9 L51.4 364.9 L57.3 360.8 L63.2 364.2 L69.1 361.0 L75.0 361.2 L80.9 364.1 L86.8 367.6 L92.7 361.5 L98.6 362.4 L104.5 365.9 L110.5 368.7 L116.4 365.5 L122.3 363.9 L128.2 368.9 L134.1 360.8 L140.0 367.9"/>
<path class="wav" d="M10.0 371.8 L15.9 370.6 L21.8 370.3 L27.7 372.0 L33.6 376.4 L39.5 370.9 L45.5 374.4 L51.4 374.9 L57.3 372.5 L63.2 374.1 L69.1 369.9 L75.0 369.8 L80.9 371.1 L86.8 375.2 L92.7 373.0 L98.6 372.0 L104.5 374.4 L110.5 373.3 L116.4 371.9 L122.3 376.2 L128.2 375.4 L134.1 371.4 L140.0 374.3"/>
<path class="wav" d="M10.0 382.8 L15.9 385.8 L21.8 384.5 L27.7 380.7 L33.6 386.7 L39.5 379.2 L45.5 381.8 L51.4 384.8 L57.3 379.5 L63.2 382.4 L69.1 378.5 L75.0 384.0 L80.9 384.8 L86.8 383.2 L92.7 385.8 L98.6 380.9 L104.5 384.2 L110.5 383.4 L116.4 383.2 L122.3 382.2 L128.2 385.5 L134.1 386.4 L140.0 382.3"/>
<path class="wav" d="M10.0 392.8 L15.9 387.6 L21.8 393.2 L27.7 392.7 L33.6 395.7 L39.5 394.2 L45.5 389.5 L51.4 390.4 L57.3 392.9 L63.2 387.3 L69.1 391.1 L75.0 388.5 L80.9 388.1 L86.8 387.6 L92.7 393.7 L98.6 388.2 L104.5 389.2 L110.5 390.5 L116.4 394.6 L122.3 387.8 L128.2 391.0 L134.1 391.8 L140.0 394.7"/>
<path class="wav" d="M10.0 403.1 L15.9 403.4 L21.8 398.4 L27.7 399.5 L33.6 399.1 L39.5 403.6 L45.5 404.3 L51.4 397.2 L57.3 397.5 L63.2 398.0 L69.1 398.0 L75.0 400.2 L80.9 401.1 L86.8 398.2 L92.7 396.0 L98.6 399.6 L104.5 399.1 L110.5 400.9 L116.4 404.2 L122.3 401.9 L128.2 400.4 L134.1 401.3 L140.0 401.8"/>
<path class="wav" d="M10.0 405.3 L15.9 412.6 L21.8 411.6 L27.7 412.4 L33.6 411.7 L39.5 408.2 L45.5 408.3 L51.4 405.7 L57.3 410.3 L63.2 405.3 L69.1 405.4 L75.0 406.6 L80.9 406.2 L86.8 407.8 L92.7 405.3 L98.6 404.8 L104.5 406.1 L110.5 405.7 L116.4 408.0 L122.3 405.0 L128.2 412.4 L134.1 410.1 L140.0 406.1"/>
<text x="75" y="432" text-anchor="middle">Random noise</text>
<text class="mut" x="75" y="446" text-anchor="middle">shaped like 50 actions</text>
<path class="ln" d="M150 379.0 L212 379.0"/>
<path class="ah" d="M212 379.0 L205 375.0 L205 383.0 Z"/>
<rect class="blk" x="214" y="358" width="212" height="58" rx="10"/>
<text x="320.0" y="384.0" text-anchor="middle">Action expert</text>
<text class="mut" x="320.0" y="399.0" text-anchor="middle">a smaller transformer · trained</text>
<path class="ln" d="M426 379.0 L488 379.0"/>
<path class="ah" d="M488 379.0 L481 375.0 L481 383.0 Z"/>
<rect class="ph2" x="490" y="358" width="150" height="58" rx="8"/>
<path class="mot" d="M500.0 363.2 L503.2 363.2 L506.5 363.2 L509.8 363.3 L513.0 363.4 L516.2 363.7 L519.5 364.0 L522.8 364.4 L526.0 364.9 L529.2 365.3 L532.5 365.8 L535.8 366.3 L539.0 366.8 L542.2 367.2 L545.5 367.6 L548.8 368.0 L552.0 368.2 L555.2 368.4 L558.5 368.4 L561.8 368.4 L565.0 368.4 L568.2 368.4 L571.5 368.3 L574.8 368.1 L578.0 367.8 L581.2 367.5 L584.5 367.1 L587.8 366.7 L591.0 366.3 L594.2 365.8 L597.5 365.4 L600.8 365.0 L604.0 364.6 L607.2 364.2 L610.5 363.9 L613.8 363.6 L617.0 363.4 L620.2 363.3 L623.5 363.2 L626.8 363.2 L630.0 363.2"/>
<path class="mot" d="M500.0 372.5 L503.2 372.5 L506.5 372.5 L509.8 372.5 L513.0 372.5 L516.2 372.5 L519.5 372.5 L522.8 372.5 L526.0 372.5 L529.2 372.5 L532.5 372.6 L535.8 372.8 L539.0 373.0 L542.2 373.2 L545.5 373.5 L548.8 373.8 L552.0 374.2 L555.2 374.5 L558.5 374.9 L561.8 375.3 L565.0 375.7 L568.2 376.1 L571.5 376.5 L574.8 376.9 L578.0 377.2 L581.2 377.6 L584.5 377.9 L587.8 378.2 L591.0 378.4 L594.2 378.6 L597.5 378.8 L600.8 378.8 L604.0 378.9 L607.2 378.9 L610.5 378.9 L613.8 378.9 L617.0 378.9 L620.2 378.9 L623.5 378.9 L626.8 378.9 L630.0 378.9"/>
<path class="mot" d="M500.0 384.1 L503.2 384.1 L506.5 384.3 L509.8 384.5 L513.0 384.7 L516.2 385.0 L519.5 385.4 L522.8 385.8 L526.0 386.1 L529.2 386.5 L532.5 386.9 L535.8 387.2 L539.0 387.5 L542.2 387.8 L545.5 388.0 L548.8 388.1 L552.0 388.2 L555.2 388.2 L558.5 388.2 L561.8 388.2 L565.0 388.2 L568.2 388.1 L571.5 388.0 L574.8 387.8 L578.0 387.6 L581.2 387.3 L584.5 387.0 L587.8 386.7 L591.0 386.3 L594.2 385.9 L597.5 385.6 L600.8 385.2 L604.0 384.8 L607.2 384.4 L610.5 384.1 L613.8 383.8 L617.0 383.5 L620.2 383.3 L623.5 383.1 L626.8 383.0 L630.0 382.9"/>
<path class="mot" d="M500.0 392.2 L503.2 392.2 L506.5 392.2 L509.8 392.2 L513.0 392.2 L516.2 392.2 L519.5 392.2 L522.8 392.2 L526.0 392.2 L529.2 392.2 L532.5 392.2 L535.8 392.2 L539.0 392.2 L542.2 392.2 L545.5 392.3 L548.8 392.4 L552.0 392.6 L555.2 392.7 L558.5 392.9 L561.8 393.2 L565.0 393.4 L568.2 393.7 L571.5 394.0 L574.8 394.3 L578.0 394.5 L581.2 394.8 L584.5 395.1 L587.8 395.4 L591.0 395.7 L594.2 395.9 L597.5 396.1 L600.8 396.3 L604.0 396.5 L607.2 396.7 L610.5 396.8 L613.8 396.8 L617.0 396.9 L620.2 396.9 L623.5 396.9 L626.8 396.9 L630.0 396.9"/>
<path class="mot" d="M500.0 402.1 L503.2 402.1 L506.5 402.1 L509.8 402.1 L513.0 402.1 L516.2 402.1 L519.5 402.2 L522.8 402.4 L526.0 402.6 L529.2 402.9 L532.5 403.2 L535.8 403.5 L539.0 403.8 L542.2 404.1 L545.5 404.5 L548.8 404.8 L552.0 405.0 L555.2 405.2 L558.5 405.4 L561.8 405.5 L565.0 405.6 L568.2 405.6 L571.5 405.6 L574.8 405.6 L578.0 405.6 L581.2 405.5 L584.5 405.4 L587.8 405.2 L591.0 404.9 L594.2 404.6 L597.5 404.3 L600.8 403.9 L604.0 403.5 L607.2 403.2 L610.5 402.8 L613.8 402.4 L617.0 402.1 L620.2 401.9 L623.5 401.7 L626.8 401.5 L630.0 401.5"/>
<path class="mot" d="M500.0 411.9 L503.2 411.9 L506.5 411.9 L509.8 411.9 L513.0 411.9 L516.2 411.9 L519.5 411.9 L522.8 411.9 L526.0 411.9 L529.2 411.9 L532.5 411.9 L535.8 411.8 L539.0 411.8 L542.2 411.7 L545.5 411.6 L548.8 411.5 L552.0 411.3 L555.2 411.2 L558.5 411.1 L561.8 410.9 L565.0 410.8 L568.2 410.6 L571.5 410.5 L574.8 410.4 L578.0 410.2 L581.2 410.1 L584.5 410.0 L587.8 409.9 L591.0 409.8 L594.2 409.7 L597.5 409.7 L600.8 409.6 L604.0 409.6 L607.2 409.6 L610.5 409.6 L613.8 409.6 L617.0 409.6 L620.2 409.6 L623.5 409.6 L626.8 409.6 L630.0 409.6"/>
<text x="565" y="432" text-anchor="middle">50 actions</text>
<text class="mut" x="565" y="446" text-anchor="middle">the next 5 seconds</text>
<path class="ln" d="M426 401.0 L448 401.0 L448 438 L192 438 L192 401.0 L212 401.0"/>
<path class="ah" d="M212 401.0 L205 397.0 L205 405.0 Z"/>
<text class="mut" x="320.0" y="432" text-anchor="middle">10 passes, a little less noise each time</text>
</svg>
<!-- /arch:pi05 -->
<figcaption>Pi0.5 with touch. Blue is added for touch, and nothing is frozen. Redrawn from <a href="https://tna001-ai.github.io/LeFlexiTac/docs.html" target="_blank" rel="noopener">LeFlexiTac</a>'s figure (after <a href="https://arxiv.org/abs/2504.16054" target="_blank" rel="noopener">Physical Intelligence, 2025</a>) to match <a href="https://github.com/TNA001-AI/lerobot_tactile/blob/6e59779ac4a711155474477e7ab6997d7160ead0/src/lerobot/policies/pi05/modeling_pi05.py" target="_blank" rel="noopener">its code</a>.</figcaption>
</figure>

#### SmolVLA
<figure class="archsvg">
<!-- arch:smolvla -->
<svg class="arch" viewBox="0 0 640 452" width="640" height="452" role="img" aria-label="SmolVLA with touch, as in LeFlexiTac. Step 1, every input becomes tokens: a frozen image encoder turns the camera image into 64 tokens, a tokenizer turns the instruction into up to 48, a small tactile CNN, the added and trained part, turns the 12 by 32 tactile map into 4, and a linear layer turns the 6 joint positions into 1. Step 2, the frozen vision-language model reads them as one sequence, in this order; image, words and touch use each other through attention. Step 3, the trained action expert starts from random noise and, using features from every layer of the model, removes it in 10 passes. The result is 50 actions, the next 5 seconds.">
<rect class="blk fz" x="0" y="207" width="640" height="99" rx="10"/>
<circle class="no" cx="9" cy="10" r="9"/>
<text class="no-t" x="9" y="14" text-anchor="middle">1</text>
<text class="step" x="25" y="14" text-anchor="start">Every input becomes tokens</text>
<text x="56.0" y="42" text-anchor="middle">Camera image</text>
<image href="/doc/assets/img/il-arch-cam.webp" x="4" y="48" width="104" height="78" preserveAspectRatio="xMidYMid slice"/>
<path class="ln" d="M56.0 128 L56.0 141"/>
<path class="ah" d="M56.0 141 L52.0 134 L60.0 134 Z"/>
<path class="enc fz" d="M0.0 143 L112.0 143 L103.0 179 L9.0 179 Z"/>
<text x="56.0" y="158" text-anchor="middle">Image encoder</text>
<text class="mut" x="56.0" y="171" text-anchor="middle">frozen</text>
<path class="ln" d="M56.0 179 L56.0 206"/>
<path class="ah" d="M56.0 206 L52.0 199 L60.0 199 Z"/>
<text class="mut" x="64.0" y="196" text-anchor="start">64 tokens</text>
<rect class="tok" x="10" y="214" width="12" height="12" rx="2"/>
<rect class="tok" x="26" y="214" width="12" height="12" rx="2"/>
<rect class="tok" x="42" y="214" width="12" height="12" rx="2"/>
<rect class="tok" x="58" y="214" width="12" height="12" rx="2"/>
<circle class="dot" cx="75.0" cy="220.0" r="1.4"/>
<circle class="dot" cx="80.0" cy="220.0" r="1.4"/>
<circle class="dot" cx="85.0" cy="220.0" r="1.4"/>
<rect class="tok" x="90" y="214" width="12" height="12" rx="2"/>
<text x="215.0" y="42" text-anchor="middle">Instruction</text>
<rect class="b" x="136" y="48" width="158" height="78" rx="8"/>
<text x="215.0" y="68.5" text-anchor="middle">“Grab the pen from</text>
<text x="215.0" y="83.5" text-anchor="middle">the bag and place it</text>
<text x="215.0" y="98.5" text-anchor="middle">in the basket</text>
<text x="215.0" y="113.5" text-anchor="middle">next to it”</text>
<path class="ln" d="M215.0 128 L215.0 141"/>
<path class="ah" d="M215.0 141 L211.0 134 L219.0 134 Z"/>
<path class="enc" d="M136.0 143 L294.0 143 L285.0 179 L145.0 179 Z"/>
<text x="215.0" y="158" text-anchor="middle">Tokenizer</text>
<text class="mut" x="215.0" y="171" text-anchor="middle">splits it into word pieces</text>
<path class="ln" d="M215.0 179 L215.0 206"/>
<path class="ah" d="M215.0 206 L211.0 199 L219.0 199 Z"/>
<text class="mut" x="223.0" y="196" text-anchor="start">up to 48</text>
<rect class="tok" x="169" y="214" width="12" height="12" rx="2"/>
<rect class="tok" x="185" y="214" width="12" height="12" rx="2"/>
<rect class="tok" x="201" y="214" width="12" height="12" rx="2"/>
<rect class="tok" x="217" y="214" width="12" height="12" rx="2"/>
<circle class="dot" cx="234.0" cy="220.0" r="1.4"/>
<circle class="dot" cx="239.0" cy="220.0" r="1.4"/>
<circle class="dot" cx="244.0" cy="220.0" r="1.4"/>
<rect class="tok" x="249" y="214" width="12" height="12" rx="2"/>
<text class="tt" x="389.0" y="42" text-anchor="middle">Touch</text>
<rect class="pill" x="410.0" y="31" width="36" height="15" rx="7.5"/>
<text class="pill-t" x="428.0" y="42" text-anchor="middle">added</text>
<image href="/doc/assets/img/il-arch-tac.webp" x="322" y="49" width="168" height="63" preserveAspectRatio="none"/>
<rect class="frame t" x="322" y="49" width="168" height="63" rx="0"/>
<text class="mut" x="406.0" y="124" text-anchor="middle">12 × 32 readings, bright = pressed</text>
<path class="ln t" d="M406.0 129 L406.0 141"/>
<path class="ah t" d="M406.0 141 L402.0 134 L410.0 134 Z"/>
<path class="enc t" d="M347.0 143 L465.0 143 L456.0 179 L356.0 179 Z"/>
<text class="tt" x="406.0" y="158" text-anchor="middle">Tactile CNN</text>
<text class="tt sm" x="406.0" y="171" text-anchor="middle">trained</text>
<path class="ln t" d="M406.0 179 L406.0 206"/>
<path class="ah t" d="M406.0 206 L402.0 199 L410.0 199 Z"/>
<text class="tt sm" x="414.0" y="196" text-anchor="start">4 tokens</text>
<rect class="tok t" x="376" y="214" width="12" height="12" rx="2"/>
<rect class="tok t" x="392" y="214" width="12" height="12" rx="2"/>
<rect class="tok t" x="408" y="214" width="12" height="12" rx="2"/>
<rect class="tok t" x="424" y="214" width="12" height="12" rx="2"/>
<text x="579.0" y="42" text-anchor="middle">Joint positions</text>
<rect class="b" x="518" y="48" width="122" height="78" rx="8"/>
<path class="rail" d="M537 60 L537 100"/>
<circle class="knob" cx="537" cy="78" r="3.4"/>
<path class="rail" d="M553.8 60 L553.8 100"/>
<circle class="knob" cx="553.8" cy="68" r="3.4"/>
<path class="rail" d="M570.6 60 L570.6 100"/>
<circle class="knob" cx="570.6" cy="86" r="3.4"/>
<path class="rail" d="M587.4 60 L587.4 100"/>
<circle class="knob" cx="587.4" cy="75.2" r="3.4"/>
<path class="rail" d="M604.2 60 L604.2 100"/>
<circle class="knob" cx="604.2" cy="82" r="3.4"/>
<path class="rail" d="M621 60 L621 100"/>
<circle class="knob" cx="621" cy="90" r="3.4"/>
<text class="mut" x="579.0" y="117" text-anchor="middle">6 numbers</text>
<path class="ln" d="M579.0 128 L579.0 141"/>
<path class="ah" d="M579.0 141 L575.0 134 L583.0 134 Z"/>
<path class="enc" d="M527.0 143 L631.0 143 L622.0 179 L536.0 179 Z"/>
<text x="579.0" y="158" text-anchor="middle">Linear layer</text>
<text class="mut" x="579.0" y="171" text-anchor="middle">trained</text>
<path class="ln" d="M579.0 179 L579.0 206"/>
<path class="ah" d="M579.0 206 L575.0 199 L583.0 199 Z"/>
<text class="mut" x="587.0" y="196" text-anchor="start">1 token</text>
<rect class="tok" x="573" y="214" width="12" height="12" rx="2"/>
<path class="arc t" d="M406 230 C406 252, 215 252, 215 230"/>
<path class="arc t" d="M406 230 C406 264, 56 264, 56 230"/>
<path class="arc" d="M215 230 C215 248, 56 248, 56 230"/>
<text class="mut" x="424" y="247" text-anchor="start">attention: image, words</text>
<text class="mut" x="424" y="260" text-anchor="start">and touch use each other</text>
<circle class="no" cx="23" cy="276" r="9"/>
<text class="no-t" x="23" y="280" text-anchor="middle">2</text>
<text class="step" x="39" y="280" text-anchor="start">The vision-language model reads them as one sequence</text>
<text class="mut" x="39" y="296" text-anchor="start">This is SmolVLM2, pretrained on images and text. It stays frozen.</text>
<circle class="no" cx="9" cy="336" r="9"/>
<text class="no-t" x="9" y="340" text-anchor="middle">3</text>
<text class="step" x="25" y="340" text-anchor="start">The action expert turns noise into motion</text>
<path class="ln" d="M392 306 L392 356"/>
<path class="ah" d="M392 356 L388 349 L396 349 Z"/>
<text class="mut" x="402" y="336" text-anchor="start">features from every layer</text>
<rect class="ph2" x="0" y="358" width="150" height="58" rx="8"/>
<path class="wav" d="M10.0 363.3 L15.9 361.7 L21.8 366.1 L27.7 361.1 L33.6 365.1 L39.5 363.6 L45.5 360.9 L51.4 364.9 L57.3 360.8 L63.2 364.2 L69.1 361.0 L75.0 361.2 L80.9 364.1 L86.8 367.6 L92.7 361.5 L98.6 362.4 L104.5 365.9 L110.5 368.7 L116.4 365.5 L122.3 363.9 L128.2 368.9 L134.1 360.8 L140.0 367.9"/>
<path class="wav" d="M10.0 371.8 L15.9 370.6 L21.8 370.3 L27.7 372.0 L33.6 376.4 L39.5 370.9 L45.5 374.4 L51.4 374.9 L57.3 372.5 L63.2 374.1 L69.1 369.9 L75.0 369.8 L80.9 371.1 L86.8 375.2 L92.7 373.0 L98.6 372.0 L104.5 374.4 L110.5 373.3 L116.4 371.9 L122.3 376.2 L128.2 375.4 L134.1 371.4 L140.0 374.3"/>
<path class="wav" d="M10.0 382.8 L15.9 385.8 L21.8 384.5 L27.7 380.7 L33.6 386.7 L39.5 379.2 L45.5 381.8 L51.4 384.8 L57.3 379.5 L63.2 382.4 L69.1 378.5 L75.0 384.0 L80.9 384.8 L86.8 383.2 L92.7 385.8 L98.6 380.9 L104.5 384.2 L110.5 383.4 L116.4 383.2 L122.3 382.2 L128.2 385.5 L134.1 386.4 L140.0 382.3"/>
<path class="wav" d="M10.0 392.8 L15.9 387.6 L21.8 393.2 L27.7 392.7 L33.6 395.7 L39.5 394.2 L45.5 389.5 L51.4 390.4 L57.3 392.9 L63.2 387.3 L69.1 391.1 L75.0 388.5 L80.9 388.1 L86.8 387.6 L92.7 393.7 L98.6 388.2 L104.5 389.2 L110.5 390.5 L116.4 394.6 L122.3 387.8 L128.2 391.0 L134.1 391.8 L140.0 394.7"/>
<path class="wav" d="M10.0 403.1 L15.9 403.4 L21.8 398.4 L27.7 399.5 L33.6 399.1 L39.5 403.6 L45.5 404.3 L51.4 397.2 L57.3 397.5 L63.2 398.0 L69.1 398.0 L75.0 400.2 L80.9 401.1 L86.8 398.2 L92.7 396.0 L98.6 399.6 L104.5 399.1 L110.5 400.9 L116.4 404.2 L122.3 401.9 L128.2 400.4 L134.1 401.3 L140.0 401.8"/>
<path class="wav" d="M10.0 405.3 L15.9 412.6 L21.8 411.6 L27.7 412.4 L33.6 411.7 L39.5 408.2 L45.5 408.3 L51.4 405.7 L57.3 410.3 L63.2 405.3 L69.1 405.4 L75.0 406.6 L80.9 406.2 L86.8 407.8 L92.7 405.3 L98.6 404.8 L104.5 406.1 L110.5 405.7 L116.4 408.0 L122.3 405.0 L128.2 412.4 L134.1 410.1 L140.0 406.1"/>
<text x="75" y="432" text-anchor="middle">Random noise</text>
<text class="mut" x="75" y="446" text-anchor="middle">shaped like 50 actions</text>
<path class="ln" d="M150 379.0 L212 379.0"/>
<path class="ah" d="M212 379.0 L205 375.0 L205 383.0 Z"/>
<rect class="blk" x="214" y="358" width="212" height="58" rx="10"/>
<text x="320.0" y="384.0" text-anchor="middle">Action expert</text>
<text class="mut" x="320.0" y="399.0" text-anchor="middle">a smaller transformer · trained</text>
<path class="ln" d="M426 379.0 L488 379.0"/>
<path class="ah" d="M488 379.0 L481 375.0 L481 383.0 Z"/>
<rect class="ph2" x="490" y="358" width="150" height="58" rx="8"/>
<path class="mot" d="M500.0 363.2 L503.2 363.2 L506.5 363.2 L509.8 363.3 L513.0 363.4 L516.2 363.7 L519.5 364.0 L522.8 364.4 L526.0 364.9 L529.2 365.3 L532.5 365.8 L535.8 366.3 L539.0 366.8 L542.2 367.2 L545.5 367.6 L548.8 368.0 L552.0 368.2 L555.2 368.4 L558.5 368.4 L561.8 368.4 L565.0 368.4 L568.2 368.4 L571.5 368.3 L574.8 368.1 L578.0 367.8 L581.2 367.5 L584.5 367.1 L587.8 366.7 L591.0 366.3 L594.2 365.8 L597.5 365.4 L600.8 365.0 L604.0 364.6 L607.2 364.2 L610.5 363.9 L613.8 363.6 L617.0 363.4 L620.2 363.3 L623.5 363.2 L626.8 363.2 L630.0 363.2"/>
<path class="mot" d="M500.0 372.5 L503.2 372.5 L506.5 372.5 L509.8 372.5 L513.0 372.5 L516.2 372.5 L519.5 372.5 L522.8 372.5 L526.0 372.5 L529.2 372.5 L532.5 372.6 L535.8 372.8 L539.0 373.0 L542.2 373.2 L545.5 373.5 L548.8 373.8 L552.0 374.2 L555.2 374.5 L558.5 374.9 L561.8 375.3 L565.0 375.7 L568.2 376.1 L571.5 376.5 L574.8 376.9 L578.0 377.2 L581.2 377.6 L584.5 377.9 L587.8 378.2 L591.0 378.4 L594.2 378.6 L597.5 378.8 L600.8 378.8 L604.0 378.9 L607.2 378.9 L610.5 378.9 L613.8 378.9 L617.0 378.9 L620.2 378.9 L623.5 378.9 L626.8 378.9 L630.0 378.9"/>
<path class="mot" d="M500.0 384.1 L503.2 384.1 L506.5 384.3 L509.8 384.5 L513.0 384.7 L516.2 385.0 L519.5 385.4 L522.8 385.8 L526.0 386.1 L529.2 386.5 L532.5 386.9 L535.8 387.2 L539.0 387.5 L542.2 387.8 L545.5 388.0 L548.8 388.1 L552.0 388.2 L555.2 388.2 L558.5 388.2 L561.8 388.2 L565.0 388.2 L568.2 388.1 L571.5 388.0 L574.8 387.8 L578.0 387.6 L581.2 387.3 L584.5 387.0 L587.8 386.7 L591.0 386.3 L594.2 385.9 L597.5 385.6 L600.8 385.2 L604.0 384.8 L607.2 384.4 L610.5 384.1 L613.8 383.8 L617.0 383.5 L620.2 383.3 L623.5 383.1 L626.8 383.0 L630.0 382.9"/>
<path class="mot" d="M500.0 392.2 L503.2 392.2 L506.5 392.2 L509.8 392.2 L513.0 392.2 L516.2 392.2 L519.5 392.2 L522.8 392.2 L526.0 392.2 L529.2 392.2 L532.5 392.2 L535.8 392.2 L539.0 392.2 L542.2 392.2 L545.5 392.3 L548.8 392.4 L552.0 392.6 L555.2 392.7 L558.5 392.9 L561.8 393.2 L565.0 393.4 L568.2 393.7 L571.5 394.0 L574.8 394.3 L578.0 394.5 L581.2 394.8 L584.5 395.1 L587.8 395.4 L591.0 395.7 L594.2 395.9 L597.5 396.1 L600.8 396.3 L604.0 396.5 L607.2 396.7 L610.5 396.8 L613.8 396.8 L617.0 396.9 L620.2 396.9 L623.5 396.9 L626.8 396.9 L630.0 396.9"/>
<path class="mot" d="M500.0 402.1 L503.2 402.1 L506.5 402.1 L509.8 402.1 L513.0 402.1 L516.2 402.1 L519.5 402.2 L522.8 402.4 L526.0 402.6 L529.2 402.9 L532.5 403.2 L535.8 403.5 L539.0 403.8 L542.2 404.1 L545.5 404.5 L548.8 404.8 L552.0 405.0 L555.2 405.2 L558.5 405.4 L561.8 405.5 L565.0 405.6 L568.2 405.6 L571.5 405.6 L574.8 405.6 L578.0 405.6 L581.2 405.5 L584.5 405.4 L587.8 405.2 L591.0 404.9 L594.2 404.6 L597.5 404.3 L600.8 403.9 L604.0 403.5 L607.2 403.2 L610.5 402.8 L613.8 402.4 L617.0 402.1 L620.2 401.9 L623.5 401.7 L626.8 401.5 L630.0 401.5"/>
<path class="mot" d="M500.0 411.9 L503.2 411.9 L506.5 411.9 L509.8 411.9 L513.0 411.9 L516.2 411.9 L519.5 411.9 L522.8 411.9 L526.0 411.9 L529.2 411.9 L532.5 411.9 L535.8 411.8 L539.0 411.8 L542.2 411.7 L545.5 411.6 L548.8 411.5 L552.0 411.3 L555.2 411.2 L558.5 411.1 L561.8 410.9 L565.0 410.8 L568.2 410.6 L571.5 410.5 L574.8 410.4 L578.0 410.2 L581.2 410.1 L584.5 410.0 L587.8 409.9 L591.0 409.8 L594.2 409.7 L597.5 409.7 L600.8 409.6 L604.0 409.6 L607.2 409.6 L610.5 409.6 L613.8 409.6 L617.0 409.6 L620.2 409.6 L623.5 409.6 L626.8 409.6 L630.0 409.6"/>
<text x="565" y="432" text-anchor="middle">50 actions</text>
<text class="mut" x="565" y="446" text-anchor="middle">the next 5 seconds</text>
<path class="ln" d="M426 401.0 L448 401.0 L448 438 L192 438 L192 401.0 L212 401.0"/>
<path class="ah" d="M212 401.0 L205 397.0 L205 405.0 Z"/>
<text class="mut" x="320.0" y="432" text-anchor="middle">10 passes, a little less noise each time</text>
</svg>
<!-- /arch:smolvla -->
<figcaption>SmolVLA with touch. Blue is added for touch. Gray is frozen: it keeps its pretrained weights. Redrawn from <a href="https://tna001-ai.github.io/LeFlexiTac/docs.html" target="_blank" rel="noopener">LeFlexiTac</a>'s figure (after <a href="https://arxiv.org/abs/2506.01844" target="_blank" rel="noopener">Shukor et al., 2025</a>) to match <a href="https://github.com/TNA001-AI/lerobot_tactile/blob/6e59779ac4a711155474477e7ab6997d7160ead0/src/lerobot/policies/smolvla/modeling_smolvla.py" target="_blank" rel="noopener">its code</a>.</figcaption>
</figure>
:::

Both models work in the same three steps:

1. **Every input becomes tokens.** A token is a list of numbers that stands for one piece of an input, such as a patch of the image or part of a word. Pi0.5 reads the arm's six joint positions as part of the text; SmolVLA gives them a token of their own. For touch, a small CNN ([the same one as in ACT](/doc/robot-learning/imitation-learning/separate-encoder/#how)) turns the 12 × 32 map into 32 tokens for Pi0.5, or 4 for SmolVLA.
2. **The vision-language model reads them as one sequence.** Attention lets image, words and touch draw on each other, so a contact can change what the model makes of the image. Pi0.5 trains this model further, together with everything else. SmolVLA keeps it frozen, so the tactile CNN has to learn tokens that the model already understands.
3. **The action expert turns noise into motion.** An action is a target position for every joint, and the robot runs 10 of them a second. The expert starts from random noise in the shape of 50 actions and cleans it up in 10 passes, using the vision-language model's features in each. It learned how from demonstrated actions with noise mixed in (*flow matching*). The robot runs all 50, then the policy looks and feels again.

## Pi0.5 or SmolVLA? {#choose}

This page trains Pi0.5, the larger of the two. It was trained on data from several robots and the web, [to help it work in new places](https://arxiv.org/abs/2504.16054). It needs a GPU with at least 80 GB of memory. With less, [train SmolVLA instead](#smolvla): it is eight times smaller, and with touch it did at least as well in LeFlexiTac's tests.

| | Pi0.5 | SmolVLA |
| --- | --- | --- |
| **Parameters** | 3.6 billion; touch adds 3 million | 450 million; touch adds 1 million |
| **What trains** | Everything | The action expert, the tactile CNN and the joints' linear layer |
| **LeFlexiTac's training** | 150,000 steps, batch size 32 | 40,000 steps, batch size 64 |
| **GPU time** | LeFlexiTac reserves one NVIDIA H200 for 15 hours | About 8 hours on an A100, by [LeRobot's estimate](https://huggingface.co/docs/lerobot/smolvla) |
| **Tube into a rack** | **27**/30 with touch, 20/30 without | **28**/30 with touch, 20/30 without |
| **Peg into a hole** | **21**/30 with touch, 16/30 without | **25**/30 with touch, 14/30 without |
| **Pen out of a bag** | Not reported | **28**/30 with touch, 18/30 without |

The last three rows are LeFlexiTac's [published success counts](https://tna001-ai.github.io/LeFlexiTac/). On the same tasks, ACT with touch reached 26, 23 and 23. What a VLA adds is the instruction: ACT takes none, so each ACT policy learns a single task.

## Train and run Pi0.5 {#train}

The commands follow LeFlexiTac's [reproduction guide](https://tna001-ai.github.io/LeFlexiTac/docs.html#reproduction) (its steps 04, 09 and 10). You need an NVIDIA GPU with at least 80 GB of memory. Only [Run it on your robot](#run-it-on-your-robot) needs a robot.

::::steps
#### Install LeFlexiTac's LeRobot fork
```bash title="Install"
conda create -y -n lerobot python=3.12
conda activate lerobot
conda install -y -c conda-forge ffmpeg
git clone https://github.com/TNA001-AI/lerobot_tactile.git
cd lerobot_tactile
git checkout 6e59779
pip install -e ".[pi]"
python -c "import torch; print(torch.cuda.is_available())"
```

`conda` comes with [Miniforge](https://conda-forge.org/download/). The last line should print `True`: PyTorch can use your GPU. Plain `pip install lerobot` has no touch support, and `6e59779` is the version of the fork this page was checked against.

Pi0.5 also needs PaliGemma's tokenizer, which Google shares on request. Accept the terms on [its page](https://huggingface.co/google/paligemma-3b-pt-224), then run `hf auth login`.

#### Choose the demonstrations
- **No robot?** Use LeFlexiTac's public dataset, [tactile_test_tube_pyflexitac](https://huggingface.co/datasets/Tna001/tactile_test_tube_pyflexitac): 64 test-tube insertions, all with the instruction "Insert tube upright into rack". The next step downloads it. LeFlexiTac's published tube policies were trained on older recordings, so expect different success rates.
- **Your own arm?** [Record demonstrations with touch](/doc/robot-learning/imitation-learning/lerobot/#record-demonstrations), then use your dataset's name in the steps below. LeFlexiTac found 100 enough to teach Pi0.5 one task.

#### Set the touch range
Pi0.5's code scales each column of the tactile map by the 1st and 99th percentiles of its readings. In a column that is rarely pressed, both are almost 0, so a real press becomes an enormous number. The public dataset has three such columns. The maps already run from 0 to 1, so run this once to write that range into the dataset:

```python title="Give touch a fixed range"
import json
from lerobot.datasets.lerobot_dataset import LeRobotDataset

dataset = LeRobotDataset("Tna001/tactile_test_tube_pyflexitac")
path = dataset.root / "meta/stats.json"
stats = json.loads(path.read_text())
touch = stats["observation.tactile.primary"]
touch["q01"] = [0.0] * len(touch["q01"])
touch["q99"] = [1.0] * len(touch["q99"])
path.write_text(json.dumps(stats))
```

#### Train with and without touch
Train twice, so that you can tell later what touch added. First make a short trial run: in the command, set `--steps=200` and add `--save_checkpoint=false`. It downloads the model, prints the loss once, and shows whether your GPU has enough memory. If it runs out, halve `--batch_size`, or add `--policy.gradient_checkpointing=true`, which is slower.

:::tabs[vla-train]
#### With touch
```bash title="Train Pi0.5 with touch"
lerobot-train \
  --policy.type=pi05 \
  --policy.pretrained_path=lerobot/pi05_base \
  --dataset.repo_id=Tna001/tactile_test_tube_pyflexitac \
  --policy.use_tactile=true \
  --policy.tactile_features='["observation.tactile.primary"]' \
  --policy.n_tactile_tokens=32 \
  --policy.frame_stride=3 \
  --policy.dtype=bfloat16 \
  --policy.push_to_hub=false \
  --output_dir=outputs/train/pi05_touch \
  --batch_size=32 \
  --num_workers=16 \
  --steps=150000 \
  --save_freq=20000
```
#### Vision only
```bash title="Train Pi0.5 without touch"
lerobot-train \
  --policy.type=pi05 \
  --policy.pretrained_path=lerobot/pi05_base \
  --dataset.repo_id=Tna001/tactile_test_tube_pyflexitac \
  --policy.use_tactile=false \
  --policy.frame_stride=3 \
  --policy.dtype=bfloat16 \
  --policy.push_to_hub=false \
  --output_dir=outputs/train/pi05_vision \
  --batch_size=32 \
  --num_workers=16 \
  --steps=150000 \
  --save_freq=20000
```
:::

| Flag | What it does |
| --- | --- |
| `use_tactile`, `tactile_features`, `n_tactile_tokens` | Turn touch on, name its key in the dataset, and set how many tokens each map becomes. |
| `frame_stride` | Spaces the actions three frames apart, so a 30 fps recording gives 10 actions a second. Use 1 for data recorded at 10 fps. |
| `dtype` | Stores most weights in 16 bits instead of 32, to save memory. |
| `save_freq` | Saves a checkpoint every 20,000 steps, eight in all. Each takes about 24 GB of disk. |

- **One warning is normal.** Training with touch starts with *Could not load state dict* and a list of missing keys. If they all have `tactile` in their names, that's fine: those layers are new, and the pretrained weights did load.
- **Train all of it, at the default learning rate.** LeFlexiTac got low success rates from training only the action expert, and from LoRA, which trains small add-on layers instead of the full weights. Doubling the learning rate failed too.

The loss prints every 200 steps and should fall. The finished policy is in `outputs/train/pi05_touch/checkpoints/last/pretrained_model`.

#### Run it on your robot
The camera view and the gripper have to match the training data, so run a policy trained on demonstrations from your own arm. The robot's computer needs an NVIDIA GPU too: the policy's weights alone take about 8 GB of its memory. Four things matter in the command:

- **The camera has its name from the recordings**, `top`.
- **The tactile sensor is listed.** Without it, the policy runs on without touch and gives no warning.
- **It runs at 10 fps**, the rate it was trained at.
- **The instruction is the one from training**, word for word.

```bash title="Run Pi0.5 with touch"
lerobot-record \
  --robot.type=so_tactile_follower \
  --robot.port=/dev/ttyACM0 \
  --robot.id=follower_arm \
  --robot.cameras='{top: {"type": "opencv", "index_or_path": 0, "width":640, "height":480, "target_width":224, "target_height":224, "fps":30}}' \
  --robot.tactile_sensors='{primary: {"port": "/dev/ttyUSB0", "baud_rate": 2000000}}' \
  --teleop.type=so100_leader \
  --teleop.port=/dev/ttyACM1 \
  --teleop.id=leader_arm \
  --dataset.repo_id=${HF_USER}/eval_pi05_touch \
  --dataset.single_task="YOUR TRAINING INSTRUCTION" \
  --dataset.fps=10 \
  --dataset.num_episodes=50 \
  --dataset.episode_time_s=30 \
  --dataset.reset_time_s=10 \
  --policy.path=outputs/train/pi05_touch/checkpoints/last/pretrained_model
```

Set your Hugging Face user name first: `export HF_USER=your-name`. The `teleop` lines let you move the arm back with the leader between trials. When the run ends, its recording uploads to Hugging Face for anyone to see; add `--dataset.push_to_hub=false` to keep it on your computer. For the vision-only policy, leave out `--robot.tactile_sensors`, and change the `eval_` name and the last line.

By default the robot runs all 50 actions, 5 seconds of motion, before the policy looks and feels again. To react to contact sooner, add `--policy.n_action_steps=10` for a new look every second. The robot waits while the model predicts, so this needs a fast GPU.

#### Check that touch made the difference
- **With a robot:** give both policies the same trials. [Compare fairly](/doc/robot-learning/imitation-learning/lerobot/#fair) explains how, and [Does your policy use touch?](/doc/robot-learning/imitation-learning/lerobot/#uses-touch) what to look for.
- **Without one:** [compare their predictions](/doc/robot-learning/imitation-learning/lerobot/#compare-their-predictions) on recorded frames.
::::

<details class="more" id="smolvla">
<summary>Train SmolVLA instead <span>For a GPU with less than 80 GB of memory</span></summary>

Follow the same steps, with three changes:

1. **Install** with `pip install -e ".[smolvla]"`. SmolVLA needs neither PaliGemma's tokenizer nor the touch range.
2. **Train** with the command below. Halve `--batch_size` if the trial run runs out of memory. `rename_map` presents the dataset's camera, `top`, as `camera1`, the name SmolVLA knows, and `empty_cameras` leaves its other two camera slots empty.
3. **On the robot**, call the camera `camera1` and change the last line to this policy. With `top`, the run stops with a *Feature mismatch* error.

```bash title="Train SmolVLA with touch"
lerobot-train \
  --policy.path=lerobot/smolvla_base \
  --dataset.repo_id=Tna001/tactile_test_tube_pyflexitac \
  --rename_map='{"observation.images.top": "observation.images.camera1"}' \
  --policy.empty_cameras=2 \
  --policy.use_tactile=true \
  --policy.tactile_features='["observation.tactile.primary"]' \
  --policy.n_tactile_tokens=4 \
  --policy.frame_stride=3 \
  --policy.push_to_hub=false \
  --output_dir=outputs/train/smolvla_touch \
  --batch_size=64 \
  --steps=40000
```

For the vision-only policy, set `--policy.use_tactile=false`, remove the two lines after it, and change `--output_dir`. LeFlexiTac publishes both of its policies for the pen task, [with touch](https://huggingface.co/Tna001/smolvla_tactile_pen_bag) and [without](https://huggingface.co/Tna001/smolvla_baseline_pen_bag), so you can compare settings.

</details>

## Limitations {#limits}

- **One setup.** LeFlexiTac tested an SO-100/101 arm with one 12 × 32 sensor and one camera.
- **One task at a time.** Each of its public datasets repeats a single instruction, so a policy trained on one learns that task. For a policy that follows different instructions, record several tasks, each in its own words.
- **Touch is just one more input.** Two research projects with FlexiTac go further: [TacVLA](https://arxiv.org/abs/2603.12665) turns the tactile tokens on only during contact, and [TacCoRL](https://arxiv.org/abs/2606.11743) refines a VLA's use of touch with reinforcement learning in simulation.
