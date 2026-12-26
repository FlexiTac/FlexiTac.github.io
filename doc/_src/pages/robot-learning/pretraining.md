---
title: Pretraining with touch
sidebar_label: Pretraining
description: How Touch in the Wild pretrains an encoder on camera images and touch, what that gives a robot policy, and how to run it yourself.
---

<script>(function(){var m={"#today":"#run","#touch-in-the-wild":"#run"},t=m[location.hash];if(t)location.replace(t);})();</script>

A robot's **policy** is the network that moves it. It learns from *demonstrations*, recordings of a person doing the task, and has two things to learn from them: what its camera and touch readings mean, and how to move. Demonstrations are slow to collect, so there are rarely many. Pretraining teaches the first part in advance, on recordings of any task. What it trains is the **encoder**: the part of a policy that turns a camera image and a touch map (a grid of pressure readings) into a list of numbers for the rest to work with.

[Touch in the Wild](https://binghao-huang.github.io/touch_in_the_wild/) pretrained one on recordings with more than 2.6 million pairs of camera images and touch maps, made with a handheld gripper, and released both the encoder and the recordings. This page shows how the encoder learns, what it gives a policy, and how to run it. You need a robot only to try out a finished policy.

## How the encoder learns {#how}

The exercise is simple: **hide most of a touch map, then rebuild it from what is left and the camera image.** To do that well, the encoder has to know what contacts look like and how they relate to what the camera sees. The full map is the answer, so nobody has to label anything. This is called a *masked autoencoder* (MAE).

<figure class="archsvg">
<!-- arch:pretrain -->
<svg class="arch" viewBox="0 0 640 492" width="640" height="492" role="img" aria-label="Touch in the Wild's visuo-tactile encoder. Step 1, 60 to 80 percent of the touch map is hidden, and the camera image stays whole. Step 2, the encoder turns the image into 768 numbers with CLIP's image encoder, and the touch map into 768 with a 3-layer CNN; in cross-attention each reads the other, and together they make 1,536 numbers. Step 3, a small decoder, used only for training, rebuilds the whole touch map from those numbers, and training makes it match the real one. Step 4, a policy gets a copy of the trained encoder, which keeps training. Nothing is hidden now: from the encoder's 1,536 numbers for each of the last two moments and the gripper's pose and opening, a Diffusion Policy predicts the next 16 actions.">
<circle class="no" cx="9" cy="10" r="9"/>
<text class="no-t" x="9" y="14" text-anchor="middle">1</text>
<text class="step" x="25" y="14" text-anchor="start">Hide most of the touch</text>
<text x="64" y="40" text-anchor="middle">Camera image</text>
<image href="/doc/assets/img/pretrain-cam.webp?v=3c85719c" x="18" y="46" width="92" height="92" preserveAspectRatio="none"/>
<text class="tt" x="64" y="166" text-anchor="middle">Touch</text>
<image class="px" href="/doc/assets/img/pretrain-hidden.webp?v=ec1db9a5" x="0" y="172" width="128" height="96" preserveAspectRatio="none"/>
<rect class="frame t" x="0" y="172" width="128" height="96" rx="0"/>
<text class="tt sm" x="64" y="283" text-anchor="middle">60–80% hidden (gray)</text>
<circle class="no" cx="199" cy="10" r="9"/>
<text class="no-t" x="199" y="14" text-anchor="middle">2</text>
<text class="step" x="215" y="14" text-anchor="start">Combine image and touch</text>
<rect class="blk" x="190" y="26" width="250" height="272" rx="10"/>
<path class="ln" d="M112 92 L204 92"/>
<path class="ah" d="M204 92 L197 88 L197 96 Z"/>
<path class="ln t" d="M130 220 L204 220"/>
<path class="ah t" d="M204 220 L197 216 L197 224 Z"/>
<path class="enc" d="M206 65 L300 73 L300 111 L206 119 Z"/>
<text x="252" y="90" text-anchor="middle">Image encoder</text>
<text class="mut" x="252" y="104" text-anchor="middle">CLIP ViT-B/16</text>
<path class="enc t" d="M206 193 L300 201 L300 239 L206 247 Z"/>
<text class="tt" x="252" y="218" text-anchor="middle">Tactile CNN</text>
<text class="tt sm" x="252" y="232" text-anchor="middle">3 layers</text>
<path class="ln" d="M300 92 L312 92"/>
<rect class="tok" x="314" y="56" width="12" height="12" rx="2"/>
<rect class="tok" x="314" y="71" width="12" height="12" rx="2"/>
<rect class="tok" x="314" y="86" width="12" height="12" rx="2"/>
<rect class="tok" x="314" y="101" width="12" height="12" rx="2"/>
<rect class="tok" x="314" y="116" width="12" height="12" rx="2"/>
<text class="mut" x="320" y="143" text-anchor="middle">768</text>
<path class="ln t" d="M300 220 L312 220"/>
<rect class="tok t" x="314" y="184" width="12" height="12" rx="2"/>
<rect class="tok t" x="314" y="199" width="12" height="12" rx="2"/>
<rect class="tok t" x="314" y="214" width="12" height="12" rx="2"/>
<rect class="tok t" x="314" y="229" width="12" height="12" rx="2"/>
<rect class="tok t" x="314" y="244" width="12" height="12" rx="2"/>
<text class="mut" x="320" y="271" text-anchor="middle">768</text>
<text x="384" y="60" text-anchor="middle">Cross-attention</text>
<text class="mut" x="384" y="74" text-anchor="middle">each reads the other</text>
<path class="arc" d="M328 92 C362 92, 360 124, 394 124"/>
<path class="ah" d="M400 124 L393 120 L393 128 Z"/>
<path class="arc t" d="M328 220 C362 220, 360 188, 394 188"/>
<path class="ah t" d="M400 188 L393 184 L393 192 Z"/>
<path class="arc" d="M328 106 C362 106, 360 174, 394 174"/>
<path class="ah" d="M400 174 L393 170 L393 178 Z"/>
<path class="arc t" d="M328 206 C362 206, 360 138, 394 138"/>
<path class="ah t" d="M400 138 L393 134 L393 142 Z"/>
<rect class="tok" x="402" y="94.5" width="12" height="12" rx="2"/>
<rect class="tok" x="402" y="109.5" width="12" height="12" rx="2"/>
<rect class="tok" x="402" y="124.5" width="12" height="12" rx="2"/>
<rect class="tok" x="402" y="139.5" width="12" height="12" rx="2"/>
<rect class="tok t" x="402" y="157.5" width="12" height="12" rx="2"/>
<rect class="tok t" x="402" y="172.5" width="12" height="12" rx="2"/>
<rect class="tok t" x="402" y="187.5" width="12" height="12" rx="2"/>
<rect class="tok t" x="402" y="202.5" width="12" height="12" rx="2"/>
<text class="mut" x="408" y="233" text-anchor="middle">1,536</text>
<text class="mut" x="408" y="245" text-anchor="middle">numbers</text>
<text class="cap" x="315" y="289" text-anchor="middle">The encoder: this is what you keep</text>
<circle class="no" cx="471" cy="10" r="9"/>
<text class="no-t" x="471" y="14" text-anchor="middle">3</text>
<text class="step" x="487" y="14" text-anchor="start">Rebuild the whole map</text>
<path class="ln" d="M414 156 L460 156"/>
<path class="ah" d="M460 156 L453 152 L453 160 Z"/>
<path class="enc drop" d="M462 137 L522 129 L522 183 L462 175 Z"/>
<text x="492" y="154" text-anchor="middle">Decoder</text>
<text class="mut" x="492" y="168" text-anchor="middle">2 layers</text>
<text class="mut" x="492" y="200" text-anchor="middle">only for</text>
<text class="mut" x="492" y="212" text-anchor="middle">training</text>
<path class="ln" d="M522 156 L536 156"/>
<path class="ah" d="M536 156 L529 152 L529 160 Z"/>
<text class="tt" x="589" y="109" text-anchor="middle">Rebuilt</text>
<image class="px" href="/doc/assets/img/pretrain-rebuilt.webp?v=54557e8d" x="538" y="117" width="102" height="76.5" preserveAspectRatio="none"/>
<rect class="frame t" x="538" y="117" width="102" height="76.5" rx="0"/>
<text class="mut" x="589" y="211" text-anchor="middle">↕ made to match</text>
<image class="px" href="/doc/assets/img/pretrain-real.webp?v=098bf7a4" x="538" y="219" width="102" height="76.5" preserveAspectRatio="none"/>
<rect class="frame t" x="538" y="219" width="102" height="76.5" rx="0"/>
<text class="tt" x="589" y="311" text-anchor="middle">Real</text>
<circle class="no" cx="9" cy="342" r="9"/>
<text class="no-t" x="9" y="346" text-anchor="middle">4</text>
<text class="step" x="25" y="346" text-anchor="start">Use the encoder in a policy</text>
<rect class="ph2" x="5" y="361" width="68" height="68" rx="0"/>
<rect class="ph2" x="85" y="361" width="90" height="67.5" rx="0"/>
<image href="/doc/assets/img/pretrain-cam.webp?v=3c85719c" x="0" y="366" width="68" height="68" preserveAspectRatio="none"/>
<image class="px" href="/doc/assets/img/pretrain-real.webp?v=098bf7a4" x="80" y="366" width="90" height="67.5" preserveAspectRatio="none"/>
<rect class="frame t" x="80" y="366" width="90" height="67.5" rx="0"/>
<text class="mut" x="87" y="450" text-anchor="middle">last two moments, nothing hidden</text>
<path class="ln" d="M180 400 L222 400"/>
<path class="ah" d="M222 400 L215 396 L215 404 Z"/>
<rect class="blk" x="224" y="370" width="110" height="60" rx="10"/>
<text x="279" y="398" text-anchor="middle">Encoder</text>
<text class="mut" x="279" y="412" text-anchor="middle">keeps training</text>
<path class="ln" d="M279 298 L279 368"/>
<path class="ah" d="M279 368 L275 361 L283 361 Z"/>
<text class="mut" x="287" y="334" text-anchor="start">copied</text>
<path class="ln" d="M334 400 L408 400"/>
<path class="ah" d="M408 400 L401 396 L401 404 Z"/>
<text class="mut" x="370" y="393" text-anchor="middle">2 × 1,536</text>
<rect class="blk" x="410" y="370" width="108" height="60" rx="10"/>
<text x="464" y="404" text-anchor="middle">Diffusion Policy</text>
<text x="464" y="474" text-anchor="middle">Gripper pose and opening</text>
<path class="ln" d="M464 460 L464 432"/>
<path class="ah" d="M464 432 L460 439 L468 439 Z"/>
<path class="ln" d="M518 400 L536 400"/>
<path class="ah" d="M536 400 L529 396 L529 404 Z"/>
<rect class="ph2" x="538" y="370" width="102" height="60" rx="8"/>
<path class="wav" d="M550 417 C572 358, 604 372, 628 413"/>
<circle class="dot" cx="550.0" cy="417.0" r="2.1"/>
<circle class="dot" cx="552.9" cy="409.9" r="2.1"/>
<circle class="dot" cx="556.0" cy="403.2" r="2.1"/>
<circle class="dot" cx="559.8" cy="396.4" r="2.1"/>
<circle class="dot" cx="564.1" cy="390.2" r="2.1"/>
<circle class="dot" cx="569.3" cy="384.6" r="2.1"/>
<circle class="dot" cx="575.4" cy="380.2" r="2.1"/>
<circle class="dot" cx="582.5" cy="377.7" r="2.1"/>
<circle class="dot" cx="590.1" cy="377.7" r="2.1"/>
<circle class="dot" cx="597.3" cy="380.1" r="2.1"/>
<circle class="dot" cx="603.9" cy="384.0" r="2.1"/>
<circle class="dot" cx="609.6" cy="388.8" r="2.1"/>
<circle class="dot" cx="615.0" cy="394.4" r="2.1"/>
<circle class="dot" cx="619.6" cy="400.3" r="2.1"/>
<circle class="dot" cx="624.0" cy="406.5" r="2.1"/>
<circle class="dot" cx="628.0" cy="413.0" r="2.1"/>
<text x="589" y="450" text-anchor="middle">Next 16 actions</text>
</svg>
<!-- /arch:pretrain -->
<figcaption>Blue marks touch. In the touch maps, the left finger is above the right one; bright cells are pressed hardest, dark purple is no contact and gray is hidden. Drawn to match the <a href="https://arxiv.org/abs/2507.15062" target="_blank" rel="noopener">paper</a> and <a href="https://github.com/XinyueZhuXY/touch_in_the_wild/blob/2a94626/pretrain_mae/pretrain_mae_model.py" target="_blank" rel="noopener">its code</a>; the example is real.</figcaption>
</figure>

1. **Hide most of the touch.** Each finger's sensor gives a 12 × 32 map. The two are stacked, left finger on top, and cut into 48 patches of 4 × 4 cells. A random 60 to 80% of the patches are hidden, different ones every time. The camera image stays whole. In one sample in twenty nothing is hidden, so the encoder also sees complete maps, as it will in a policy.
2. **Combine image and touch.** CLIP's image encoder, which has already learned from images and captions on the web, turns the camera image into 768 numbers. A small CNN turns the touch map into another 768. In cross-attention, the touch numbers are first updated from the image, then the image numbers from the updated touch. Together they are the encoder's output: 1,536 numbers.
3. **Rebuild the whole map.** A small decoder turns those numbers back into a touch map, and training makes it match the real one (mean squared error over every cell). Everything in the figure's top row learns together, CLIP included.
4. **Use the encoder in a policy.** The decoder has done its job and is left out, and nothing is hidden any more. A [Diffusion Policy](/doc/robot-learning/imitation-learning/separate-encoder/) takes the encoder's numbers for the last two moments, plus the gripper's pose (position and orientation) and how far it is open, and predicts the next 16 actions. The encoder keeps training with the policy, at about a tenth of its learning rate.

### What it learned {#learned}

Here is the released encoder on three moments from recordings that were kept out of its training. It gets the first two columns and rebuilds the third:

<figure class="rebuilt">
<div class="rebuilt-grid">
<span>Camera image</span><span>Touch it sees</span><span>What it rebuilds</span><span>Real touch</span>
<img src="/doc/assets/img/pretrain-cam.webp?v=3c85719c" width="224" height="224" alt="Fish-eye view from the gripper: the two fingers hold a white tumbler above a table outdoors" loading="lazy"><img src="/doc/assets/img/pretrain-hidden.webp?v=ec1db9a5" width="256" height="192" alt="Touch map with 34 of 48 patches hidden; four visible patches show pieces of a wide upright band" loading="lazy"><img src="/doc/assets/img/pretrain-rebuilt.webp?v=54557e8d" width="256" height="192" alt="Rebuilt touch map: a wide upright band on each finger, in the right place" loading="lazy"><img src="/doc/assets/img/pretrain-real.webp?v=098bf7a4" width="256" height="192" alt="Real touch map: almost the same two bands, slightly sharper" loading="lazy">
<img src="/doc/assets/img/pretrain-cam2.webp?v=28f997d5" width="224" height="224" alt="The fingers hold a book upright in front of a library shelf" loading="lazy"><img src="/doc/assets/img/pretrain-hidden2.webp?v=07d0d335" width="256" height="192" alt="Touch map with 34 of 48 patches hidden; two visible patches show pieces of an upright line, one a contact at the right edge" loading="lazy"><img src="/doc/assets/img/pretrain-rebuilt2.webp?v=4ca12067" width="256" height="192" alt="Rebuilt touch map: an upright line on each finger and a contact along the right edge, in the right places but blurrier" loading="lazy"><img src="/doc/assets/img/pretrain-real2.webp?v=33fc0a90" width="256" height="192" alt="Real touch map: a sharp upright line on each finger and a contact along the right edge" loading="lazy">
<img src="/doc/assets/img/pretrain-cam3.webp?v=11592e43" width="224" height="224" alt="The fingers hold a flat white package in front of the shelves of a hardware store" loading="lazy"><img src="/doc/assets/img/pretrain-hidden3.webp?v=e9689168" width="256" height="192" alt="Touch map with 34 of 48 patches hidden; one visible patch shows a piece of a slanted line, another a small contact at the bottom" loading="lazy"><img src="/doc/assets/img/pretrain-rebuilt3.webp?v=2fe26957" width="256" height="192" alt="Rebuilt touch map: a blurred slanted line on each finger; the small contact at the bottom is missing" loading="lazy"><img src="/doc/assets/img/pretrain-real3.webp?v=5fa7ed37" width="256" height="192" alt="Real touch map: a sharp slanted line on each finger and a small separate contact at the bottom" loading="lazy">
</div>
<figcaption>A tumbler, a book and a flat package: a very good result, a typical one and a poor one.</figcaption>
</figure>

- **It knows what contacts look like.** From a few visible patches, it usually works out where a contact runs on both fingers. The result is blurrier than the real map, and small contacts can get lost, like the one at the bottom of the last map.
- **It uses the camera.** When we swapped in the image from another recording, its error on the hidden cells doubled.
- **New recordings are harder for it.** Training keeps a tenth of the recordings out. On 25 of those, we measured an average error of 0.007, about four times that on the ones it trained on. A blank map, which guesses no contact anywhere, scores 0.012.

Rebuilding is only the exercise, though. What counts is how much the encoder helps a policy.

## What it gives a policy {#gains}

The paper trains the same policy with and without the pretrained encoder, then has a robot arm put a test tube into a rack:

<figure class="gains">
<p class="gains-title">Trials that ended with the tube in the rack</p>
<p class="gains-key"><span><i class="g0"></i>Without pretraining</span><span><i class="g1"></i>With pretraining</span></p>
<div class="gain" style="--a:70;--b:85" title="197 demonstrations, 60 epochs: 70% without pretraining, 85% with"><p><b>All the data</b><span>197 demonstrations, 60 epochs</span></p><div role="img" aria-label="70% without pretraining, 85% with"><i class="bar"></i><i class="g0"></i><i class="g1"></i><span class="v0">70%</span><span class="v1">85%</span></div></div>
<div class="gain" style="--a:40;--b:60" title="60 demonstrations, 60 epochs: 40% without pretraining, 60% with"><p><b>Fewer demonstrations</b><span>60 demonstrations, 60 epochs</span></p><div role="img" aria-label="40% without pretraining, 60% with"><i class="bar"></i><i class="g0"></i><i class="g1"></i><span class="v0">40%</span><span class="v1">60%</span></div></div>
<div class="gain" style="--a:0;--b:30" title="30 demonstrations, 60 epochs: 0% without pretraining, 30% with"><p><b>Very few demonstrations</b><span>30 demonstrations, 60 epochs</span></p><div role="img" aria-label="0% without pretraining, 30% with"><i class="bar"></i><i class="g0"></i><i class="g1"></i><span class="v0">0%</span><span class="v1">30%</span></div></div>
<div class="gain" style="--a:5;--b:65" title="197 demonstrations, 10 epochs: 5% without pretraining, 65% with"><p><b>Short training</b><span>197 demonstrations, 10 epochs</span></p><div role="img" aria-label="5% without pretraining, 65% with"><i class="bar"></i><i class="g0"></i><i class="g1"></i><span class="v0">5%</span><span class="v1">65%</span></div></div>
<p class="gains-axis" aria-hidden="true"><span>0%</span><span>100%</span></p>
<figcaption>Without pretraining, the encoder starts from CLIP's weights for the image and from scratch for the rest. An epoch is one pass over the demonstrations. From the <a href="https://arxiv.org/abs/2507.15062" target="_blank" rel="noopener">paper</a>: the first row is from Table 1 (20 trials per policy), the others are read from Fig. 7.</figcaption>
</figure>

- **It helps most when data or training is short.** With 30 demonstrations, the policy without pretraining often got stuck right after the grasp.
- **It helps the policy look at the contact.** With pretraining, its attention stays on the gripper and the object. Without, it often drifts to the background, such as the edge of a table.
- **It carries over to new tasks.** An encoder pretrained without any test-tube recordings did nearly as well: 80% instead of 85%.
- **Other tasks gain too.** Inserting a pencil, moving fluid with a pipette and wiping a whiteboard each went up by 10 points.

## Run it yourself {#run}

<dl class="facts">
<dt>Computer</dt><dd>Linux with an NVIDIA GPU, up to the RTX 40 series: the project uses PyTorch 2.1, which is older than the RTX 50 series</dd>
<dt>GPU memory</dt><dd>About 7 GB for the trial run, 19 GB for the full pretraining or a policy</dd>
<dt>Disk</dt><dd>About 10 GB for the trial run, 190 GB for the full pretraining, 30 GB for a policy, plus the software</dd>
<dt>Time</dt><dd>Minutes for the trial run, about 5 hours for the full pretraining, 18 hours or more for a policy, all estimated on a 24 GB laptop GPU</dd>
<dt>Robot</dt><dd>None, except to run a finished policy</dd>
</dl>

::::steps
#### Install Touch in the Wild
```bash title="Install"
sudo apt install build-essential git libgl1
git clone https://github.com/XinyueZhuXY/touch_in_the_wild.git
cd touch_in_the_wild
git checkout 2a94626
mamba env create -f conda_environment.yaml
mamba activate touchwild
```

`mamba` comes with [Miniforge](https://conda-forge.org/download/), and `2a94626` is the version this page was checked against. The README also asks for Docker; you only need that to process your own videos. Run everything below in this folder.

#### Get the encoder and some recordings
```bash title="Download"
huggingface-cli download xinyue-zhu/pretrained_mae \
  --local-dir released_encoder
huggingface-cli download \
  binghaohuang-robot/touch_in_the_wild-dataset \
  in_the_wild_data/campus/dataset.zarr.zip \
  --repo-type dataset --local-dir data
```

This is the released encoder (1.5 GB) and 38 recordings made on a campus (0.6 GB), each with the camera's view and both touch maps.

#### See what the encoder rebuilds
```bash title="Rebuild hidden touch"
python -m pretrain_mae.pretrain_eval \
  --checkpoint released_encoder/pretrain_mae.pth \
  --dataset data/in_the_wild_data/campus/dataset.zarr.zip \
  --plot_images
```

It goes through about 440 frames in random order and saves a folder of pictures for each, such as `eval_outputs/sample_00000`. Nearly half of the frames show no contact, so look through a few:

- **`compare.png`** shows the camera image, the touch map with its hidden patches in black, the rebuilt map and the real one.
- **`vision_self_attn.png`** shows where in the image the encoder looks. When the gripper holds something, that is mostly the fingertips.
- **`cross_attn.png`** is always one flat color. Cross-attention gets the image as a single list of numbers here, so there are no places to choose between.

The last line printed is the average error. Expect about 0.0014. That is this encoder at its best, because it has trained on these recordings.

The first run also downloads CLIP (0.6 GB). If your GPU isn't supported, put `CUDA_VISIBLE_DEVICES=""` in front of the command to use the processor instead.

#### Pretrain an encoder of your own
Start with the trial run. It shows the whole process in a few minutes.

:::tabs[titw-pretrain]
#### Trial run
```bash title="Trial run"
WANDB_MODE=offline python -m pretrain_mae.pretrain_mae \
  task.dataset_path=data/in_the_wild_data/campus/dataset.zarr.zip \
  dataloader.batch_size=32 \
  training.ema_decay=0.99
```

After each of the five epochs it prints `Val MSE`, the error on four recordings kept out of training. It should end at about 0.006, half that of a blank map. Then see what your encoder rebuilds. `YOUR_RUN` is the new folder in `pretrain_checkpoints/`:

```bash title="Test your encoder"
python -m pretrain_mae.pretrain_eval \
  --checkpoint pretrain_checkpoints/YOUR_RUN/epoch_0004.pth \
  --dataset data/in_the_wild_data/campus/dataset.zarr.zip \
  --plot_images --out_dir eval_trial
```

Most contacts are in the right place, but fainter than the released encoder's.

- **Why the last two settings?** A batch size of 32 gives about 450 training steps; the default of 128 would give about 115. And the encoder you use is a running average of the weights during training. By default it covers thousands of steps, too many for a run this short.
- **It only knows the campus.** On the `kitchen` recordings, an encoder we trained this way did no better than a blank map. The full set has more than 2,700 recordings from 12 places. In the paper, training on all of them instead of a tenth cut the error on new recordings to less than a fifth.

#### Full run
```bash title="Full run"
huggingface-cli download \
  binghaohuang-robot/touch_in_the_wild-dataset \
  pretrain_data/pretrain.zarr.zip \
  --repo-type dataset --local-dir data
WANDB_MODE=offline python -m pretrain_mae.pretrain_mae \
  task.dataset_path=data/pretrain_data/pretrain.zarr.zip \
  +task.cache_dir=data/cache
```

This downloads 88 GB, and the cache takes about as much again. Without the last line, everything is loaded into memory instead. Training takes about 18,500 steps of about 1 second. If your GPU runs out of memory, lower `dataloader.batch_size`.
:::

After every epoch, a checkpoint of about 1.5 GB is saved in a new folder under `pretrain_checkpoints/`.

#### Use the encoder
:::tabs[titw-use]
#### Train a policy
```bash title="Train a policy"
ENCODER=released_encoder/pretrain_mae.pth
TUBES=four_tasks/test_tube_collection
huggingface-cli download \
  binghaohuang-robot/touch_in_the_wild-dataset \
  $TUBES/test_tube_collection.zarr.zip \
  --repo-type dataset --local-dir data
python train.py \
  --config-name train_diffusion_unet_timm_umi_workspace \
  task.dataset_path=data/$TUBES/test_tube_collection.zarr.zip \
  task.dataset.n_train_episodes=30 \
  policy.obs_encoder.pretrain_ckpt_path=$ENCODER \
  training.num_epochs=61 \
  logging.mode=offline
```

This trains Touch in the Wild's Diffusion Policy on 30 of its test-tube demonstrations, the case in which pretraining raised success from 0% to 30%. It takes about 18 hours. Without the `n_train_episodes` line it uses all 197 and takes almost 5 days. The download is 13.5 GB, and all of it is loaded into memory.

- **Check that the encoder was loaded.** The log should say *TactileAutoencoderModel weights loaded successfully!* With a wrong path it says *Skipping pretrain loading* and carries on without pretraining.
- **To use an encoder of your own,** put the path of its checkpoint in `ENCODER`.
- **Find your policy** under `data/outputs/`. One is saved every tenth epoch, counting from 0. That is why the command asks for 61 epochs: with the paper's 60, the last one saved would be from epoch 50.
- **See what pretraining adds.** Train again without the `pretrain_ckpt_path` line, then compare the two on a robot. The losses alone won't tell you: in the paper, policies with similar training losses still succeeded at different rates.
- **On a robot,** it takes the arm, gripper and sensors listed under [Requirements](/doc/robot-learning/imitation-learning/pretrained/#requirements).

#### Your own code
```python title="use_encoder.py"
import torch
from pretrain_mae.pretrain_mae_model import TactileAutoencoderModel

encoder = TactileAutoencoderModel(predict_channel=1)
saved = torch.load("released_encoder/pretrain_mae.pth",
                   map_location="cpu")
weights = saved["ema_state_dict"]
weights.pop("n_averaged")
weights = {name.removeprefix("module."): w
           for name, w in weights.items()}
encoder.load_state_dict(weights)
encoder.eval()

# image: batch, camera, RGB, height, width
# touch: batch, rows, left + right columns
# all values from 0 to 1
image = torch.rand(1, 1, 3, 224, 224)
touch = torch.rand(1, 12, 64)
with torch.no_grad():
    features = encoder.encode_unmasked(image, touch)
print(features.shape)  # torch.Size([1, 1536])
```

Save the file in the `touch_in_the_wild` folder, so that the import works. Then replace the random inputs with your camera image and touch maps, and give the 1,536 numbers to your own policy.

PyFlexiTac's [`normalized`](/doc/get-started/pyflexitac/#python) maps already have the right shape and range. Join the two fingers side by side; the encoder stacks them itself:

```python
import numpy as np
both = np.concatenate([left, right], axis=1)
touch = torch.from_numpy(both)[None]
```
:::
::::

<details class="more" id="own-data">
<summary>Pretrain on your own recordings <span>With the handheld gripper or your own setup</span></summary>

**With any camera and two 12 × 32 sensors,** write your recordings into one file, in the layout the training script reads. It takes at least three recordings, because the script sets some aside to measure the error. Every image must show the same moment as its touch map ([tips](/doc/robot-learning/data-collection/#tips)).

```python title="make_dataset.py"
import numpy as np
import zarr

# One (images, touch) pair per recording: replace the zeros.
#   images: uint8 RGB, (frames, 224, 224, 3)
#   touch:  float32, 0 to 1, (frames, 12, 64), left + right columns
recordings = [(np.zeros((300, 224, 224, 3), np.uint8),
               np.zeros((300, 12, 64), np.float32))] * 10

images = np.concatenate([i for i, t in recordings])
touch = np.concatenate([t for i, t in recordings])
ends = np.cumsum([len(t) for i, t in recordings])
with zarr.ZipStore("my_dataset.zarr.zip", mode="w") as store:
    root = zarr.group(store)
    root.create_dataset("data/camera0_rgb", data=images,
                        chunks=(1, 224, 224, 3))
    root.create_dataset("data/camera0_tactile", data=touch,
                        chunks=(100, 12, 64))
    root.create_dataset("meta/episode_ends", data=ends)
```

Run it in the `touchwild` environment, which has the version of `zarr` it needs. Then pretrain with `task.dataset_path=my_dataset.zarr.zip`. If you have less than about three hours of recordings, keep the last two settings of the trial run. Training uses every fifth frame, and you can use the result just like the released encoder.

**With the handheld gripper and its GoPro,** Touch in the Wild's pipeline makes this file for you:

1. **Record** as described under [UMI data](/doc/robot-learning/data-collection/#umi), and mind its warning about the firmware. Pretraining needs only video and touch, so leave out the mapping and gripper-calibration videos. Put the videos and the touch file (`tactile_recording_….json`) into one folder, and keep a copy, because the pipeline moves the videos.
2. **Install Docker,** which the pipeline uses to read the GoPro's motion data.
3. **Add a missing line.** At this version, `scripts_tactile_pipeline/04_generate_replay_buffer_tactile.py` needs `import sys` at the top.
4. **Build the dataset:**

```bash title="Build the dataset"
python run_tactile_pipeline.py YOUR_FOLDER \
  --bag YOUR_FOLDER/tactile_recording_YYYYMMDD_HHMMSS.json
python scripts_tactile_pipeline/04_generate_replay_buffer_tactile.py \
  YOUR_FOLDER -o YOUR_FOLDER/dataset.zarr.zip
```

</details>

## Limitations {#limits}

- **One setup.** Every recording comes from the same gripper: a fish-eye camera at the wrist and two 12 × 32 sensors. For another camera or sensor, pretrain on your own recordings.
- **Shape more than force.** Each finger's map is scaled by its own strongest reading, so the encoder learns where and how an object touches, and little about how hard.
- **One moment at a time.** The encoder sees a single image and touch map, not how a contact changes. The policy gets the last two.
- **Not in LeFlexiTac.** ACT, Diffusion Policy, Pi0.5 and SmolVLA [in LeFlexiTac](/doc/robot-learning/imitation-learning/lerobot/) train a small tactile CNN of their own and don't load this encoder.
