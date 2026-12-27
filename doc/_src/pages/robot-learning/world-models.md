---
title: World models with touch
sidebar_label: World models
description: How 3D World Simulator learns to predict what a robot will see and feel next, what that is good for, and how to run it and train your own.
---

A **world model** predicts what happens next. Give it what the robot sees and feels now and the action it is about to take, and it returns the next moment. Feed that back in, again and again, and you have a simulator that was learned from recordings.

[3D World Simulator](https://jwang771.github.io/3dworldsimulator/) predicts touch as well as sight, both in 3D. Touch has the same form as in [3D-ViTac](/doc/robot-learning/imitation-learning/3d-space/): every taxel (one sensing cell of a touch pad) is a point in the same space as the points that depth cameras measure. Only the job is different. 3D-ViTac gives the points to a policy, which decides how to move. Here they go to a model that predicts what a move will do. The code, trained models and recordings are public, and you can use them without a robot.

## What it predicts {#predicts}

Here the released model is given 0.8 seconds of a recording. For the next 28 seconds, it gets nothing but the robot's actions:

<figure class="sample world-clip">
<p class="clip-cols" aria-hidden="true"><span>Recorded</span><span>Predicted</span></p>
<video src="/doc/assets/video/world-models.mp4?v=2f5b4dae" poster="/doc/assets/img/world-clip.webp?v=3813ac0b" width="968" height="484" muted loop playsinline preload="none" data-inview aria-label="A recording on the left and the model's prediction on the right, almost alike. The right hand puts a blue plug on the table, picks it up again and lets go; the left hand lets go of a white socket and grasps it again; then the right hand lifts the plug. The touch maps of both sides light up and go dark at the same moments."></video>
<figcaption>Shown at twice the real speed. The right hand handles a plug, the left hand holds the socket it belongs in. Below are the touch maps of each hand's two fingertips. The model covers only the space above the table, so the wall is missing.</figcaption>
</figure>

- **Contact comes and goes at the right time.** The model is right 97% of the time about whether a finger touches something, and every release and new grasp comes within 0.3 seconds of the real one.
- **The touch maps are close, but not exact.** Contacts are blurrier, about 3 mm off and a third weaker at their peak.
- **Errors don't pile up.** After 20 seconds, the error is no larger than after 2.

It does about as well on other recordings: on eight more, it was right about contact 94% to 100% of the time. The project doesn't say which recordings this model was trained on, so it may have seen all of them before.

## How it works {#how}

<figure class="archsvg">
<!-- arch:world -->
<svg class="arch" viewBox="0 0 640 476" width="640" height="476" role="img" aria-label="3D World Simulator with touch. Step 1, one 3D scene: about 750,000 points from the depth cameras and 1,536 touch points, one per taxel, lie in the same space. Step 2, an encoder squeezes the scene into a grid of 64 by 16 by 64 cells with 8 numbers each, one grid per moment. Step 3, the dynamics model, a 3D U-Net, takes the last 8 grids and the robot's actions and predicts the next grid, 0.1 seconds later. The first 8 grids are real; after that the model's own predictions go back in, again and again. Step 4, a decoder turns any grid back into camera views from any angle and into 3D touch points.">
<circle class="no" cx="9" cy="10" r="9"/>
<text class="no-t" x="9" y="14" text-anchor="middle">1</text>
<text class="step" x="25" y="14" text-anchor="start">Put sight and touch in one 3D scene</text>
<rect class="ph" x="0" y="26" width="212" height="137" rx="6"/>
<image href="/doc/assets/img/world-scene.webp?v=cfe520bb" x="2" y="28" width="208" height="133" preserveAspectRatio="xMidYMid meet"/>
<path class="zoom" d="M143.9 85.6 L232 45 M143.9 126.0 L232 132"/>
<rect class="frame t" x="83.1" y="85.6" width="60.8" height="40.4" rx="2"/>
<rect class="ph" x="232" y="40" width="144" height="97" rx="6"/>
<image href="/doc/assets/img/world-tips.webp?v=a54762e4" x="234" y="42" width="140" height="93" preserveAspectRatio="xMidYMid meet"/>
<rect class="frame t" x="232" y="40" width="144" height="97" rx="6"/>
<text x="106.0" y="179" text-anchor="middle">Camera points</text>
<text class="mut" x="106.0" y="192" text-anchor="middle">750,000 per moment</text>
<text class="tt" x="304.0" y="153" text-anchor="middle">Touch points</text>
<text class="tt sm" x="304.0" y="166" text-anchor="middle">1,536, one per taxel</text>
<circle class="no" cx="413" cy="10" r="9"/>
<text class="no-t" x="413" y="14" text-anchor="middle">2</text>
<text class="step" x="429" y="14" text-anchor="start">Squeeze it into a small grid</text>
<path class="ln" d="M378 89 L398 89"/>
<path class="ah" d="M398 89 L391 85 L391 93 Z"/>
<path class="enc" d="M400 58 L472 67 L472 111 L400 120 Z"/>
<text x="436" y="88" text-anchor="middle">Encoder</text>
<text class="mut" x="436" y="101" text-anchor="middle">sparse CNN</text>
<path class="ln" d="M472 89 L484 89"/>
<path class="ah" d="M484 89 L477 85 L477 93 Z"/>
<rect class="ph" x="486" y="39.0" width="154" height="100" rx="6"/>
<image href="/doc/assets/img/world-grid.webp?v=1574f976" x="488" y="41.0" width="150" height="96" preserveAspectRatio="xMidYMid meet"/>
<text x="563.0" y="153" text-anchor="middle">64 × 16 × 64 cells</text>
<text class="mut" x="563.0" y="166" text-anchor="middle">8 numbers in each</text>
<path class="ln" d="M563.0 174 L563.0 222 L62 222 L62 262"/>
<path class="ah" d="M62 262 L58 255 L66 255 Z"/>
<circle class="dot" cx="375.0" cy="222" r="2.6"/>
<path class="ln" d="M375.0 270 L375.0 222"/>
<text class="mut" x="469.0" y="215" text-anchor="middle">real grids to start with</text>
<text class="mut" x="218.5" y="215" text-anchor="middle">then its own predictions, again and again</text>
<circle class="no" cx="169" cy="249" r="9"/>
<text class="no-t" x="169" y="253" text-anchor="middle">3</text>
<text class="step" x="185" y="253" text-anchor="start">Predict the next grid</text>
<rect class="ph" x="12" y="264" width="108" height="71" rx="6"/>
<rect class="ph" x="6" y="268" width="108" height="71" rx="6"/>
<rect class="ph" x="0" y="272" width="108" height="71" rx="6"/>
<image href="/doc/assets/img/world-grid.webp?v=1574f976" x="2" y="274" width="104" height="67" preserveAspectRatio="xMidYMid meet"/>
<text x="58" y="358" text-anchor="middle">The last 8 grids</text>
<text class="mut" x="58" y="371" text-anchor="middle">0.8 seconds</text>
<path class="ln" d="M122 310.5 L166 310.5"/>
<path class="ah" d="M166 310.5 L159 306.5 L159 314.5 Z"/>
<rect class="blk" x="168" y="276.5" width="116" height="68" rx="10"/>
<text x="226" y="308.5" text-anchor="middle">Dynamics model</text>
<text class="mut" x="226" y="322.5" text-anchor="middle">3D U-Net</text>
<rect class="ph2" x="0" y="392" width="118" height="50" rx="8"/>
<path class="mot" d="M9.0 396.5 L11.5 396.5 L14.0 396.5 L16.5 396.6 L19.0 396.7 L21.5 396.9 L24.0 397.2 L26.5 397.5 L29.0 397.9 L31.5 398.3 L34.0 398.8 L36.5 399.2 L39.0 399.6 L41.5 400.0 L44.0 400.3 L46.5 400.6 L49.0 400.8 L51.5 400.9 L54.0 401.0 L56.5 401.0 L59.0 401.0 L61.5 401.0 L64.0 400.8 L66.5 400.7 L69.0 400.4 L71.5 400.2 L74.0 399.8 L76.5 399.5 L79.0 399.1 L81.5 398.8 L84.0 398.4 L86.5 398.0 L89.0 397.7 L91.5 397.3 L94.0 397.1 L96.5 396.8 L99.0 396.7 L101.5 396.5 L104.0 396.5 L106.5 396.5 L109.0 396.5"/>
<path class="mot" d="M9.0 404.5 L11.5 404.5 L14.0 404.5 L16.5 404.5 L19.0 404.5 L21.5 404.5 L24.0 404.5 L26.5 404.5 L29.0 404.5 L31.5 404.5 L34.0 404.6 L36.5 404.7 L39.0 404.9 L41.5 405.1 L44.0 405.4 L46.5 405.6 L49.0 405.9 L51.5 406.2 L54.0 406.6 L56.5 406.9 L59.0 407.2 L61.5 407.6 L64.0 407.9 L66.5 408.3 L69.0 408.6 L71.5 408.9 L74.0 409.1 L76.5 409.4 L79.0 409.6 L81.5 409.8 L84.0 409.9 L86.5 410.0 L89.0 410.0 L91.5 410.0 L94.0 410.0 L96.5 410.0 L99.0 410.0 L101.5 410.0 L104.0 410.0 L106.5 410.0 L109.0 410.0"/>
<path class="mot" d="M9.0 414.5 L11.5 414.5 L14.0 414.7 L16.5 414.8 L19.0 415.0 L21.5 415.3 L24.0 415.6 L26.5 415.9 L29.0 416.2 L31.5 416.6 L34.0 416.9 L36.5 417.2 L39.0 417.5 L41.5 417.7 L44.0 417.8 L46.5 418.0 L49.0 418.0 L51.5 418.0 L54.0 418.0 L56.5 418.0 L59.0 418.0 L61.5 418.0 L64.0 417.9 L66.5 417.7 L69.0 417.5 L71.5 417.3 L74.0 417.0 L76.5 416.7 L79.0 416.4 L81.5 416.1 L84.0 415.8 L86.5 415.4 L89.0 415.1 L91.5 414.8 L94.0 414.5 L96.5 414.2 L99.0 414.0 L101.5 413.8 L104.0 413.6 L106.5 413.5 L109.0 413.5"/>
<path class="mot" d="M9.0 421.5 L11.5 421.5 L14.0 421.5 L16.5 421.5 L19.0 421.5 L21.5 421.5 L24.0 421.5 L26.5 421.5 L29.0 421.5 L31.5 421.5 L34.0 421.5 L36.5 421.5 L39.0 421.5 L41.5 421.5 L44.0 421.6 L46.5 421.7 L49.0 421.8 L51.5 421.9 L54.0 422.1 L56.5 422.3 L59.0 422.5 L61.5 422.8 L64.0 423.0 L66.5 423.3 L69.0 423.5 L71.5 423.7 L74.0 424.0 L76.5 424.2 L79.0 424.5 L81.5 424.7 L84.0 424.9 L86.5 425.1 L89.0 425.2 L91.5 425.3 L94.0 425.4 L96.5 425.5 L99.0 425.5 L101.5 425.5 L104.0 425.5 L106.5 425.5 L109.0 425.5"/>
<path class="mot" d="M9.0 430.0 L11.5 430.0 L14.0 430.0 L16.5 430.0 L19.0 430.0 L21.5 430.0 L24.0 430.1 L26.5 430.3 L29.0 430.5 L31.5 430.7 L34.0 430.9 L36.5 431.2 L39.0 431.5 L41.5 431.8 L44.0 432.1 L46.5 432.3 L49.0 432.5 L51.5 432.7 L54.0 432.9 L56.5 433.0 L59.0 433.0 L61.5 433.0 L64.0 433.0 L66.5 433.0 L69.0 433.0 L71.5 433.0 L74.0 432.8 L76.5 432.7 L79.0 432.5 L81.5 432.2 L84.0 431.9 L86.5 431.6 L89.0 431.2 L91.5 430.9 L94.0 430.6 L96.5 430.3 L99.0 430.0 L101.5 429.8 L104.0 429.7 L106.5 429.5 L109.0 429.5"/>
<path class="mot" d="M9.0 438.5 L11.5 438.5 L14.0 438.5 L16.5 438.5 L19.0 438.5 L21.5 438.5 L24.0 438.5 L26.5 438.5 L29.0 438.5 L31.5 438.5 L34.0 438.5 L36.5 438.4 L39.0 438.4 L41.5 438.3 L44.0 438.2 L46.5 438.1 L49.0 438.0 L51.5 437.9 L54.0 437.7 L56.5 437.6 L59.0 437.5 L61.5 437.4 L64.0 437.3 L66.5 437.1 L69.0 437.0 L71.5 436.9 L74.0 436.8 L76.5 436.7 L79.0 436.6 L81.5 436.6 L84.0 436.5 L86.5 436.5 L89.0 436.5 L91.5 436.5 L94.0 436.5 L96.5 436.5 L99.0 436.5 L101.5 436.5 L104.0 436.5 L106.5 436.5 L109.0 436.5"/>
<text x="58" y="458" text-anchor="middle">The robot's actions</text>
<text class="mut" x="58" y="471" text-anchor="middle">14 numbers per step</text>
<path class="ln" d="M118 417 L226 417 L226 346.5"/>
<path class="ah" d="M226 346.5 L222 353.5 L230 353.5 Z"/>
<path class="ln" d="M284 310.5 L314 310.5"/>
<path class="ah" d="M314 310.5 L307 306.5 L307 314.5 Z"/>
<rect class="ph" x="316" y="272" width="118" height="77" rx="6"/>
<image href="/doc/assets/img/world-next.webp?v=b504333d" x="318" y="274" width="114" height="73" preserveAspectRatio="xMidYMid meet"/>
<text x="375.0" y="364" text-anchor="middle">The next grid</text>
<text class="mut" x="375.0" y="377" text-anchor="middle">0.1 seconds later</text>
<circle class="no" cx="461" cy="249" r="9"/>
<text class="no-t" x="461" y="253" text-anchor="middle">4</text>
<text class="step" x="477" y="253" text-anchor="start">Decode sight and touch</text>
<path class="ln" d="M434 310.5 L450 310.5"/>
<path class="ah" d="M450 310.5 L443 306.5 L443 314.5 Z"/>
<path class="enc" d="M452 289.5 L510 280.5 L510 340.5 L452 331.5 Z"/>
<text x="481" y="314.5" text-anchor="middle">Decoder</text>
<rect class="ph" x="530" y="264" width="110" height="68" rx="6"/>
<image href="/doc/assets/img/world-view.webp?v=111cc650" x="532" y="266" width="106" height="64" preserveAspectRatio="xMidYMid meet"/>
<text x="585.0" y="347" text-anchor="middle">Camera views</text>
<text class="mut" x="585.0" y="360" text-anchor="middle">from any angle</text>
<rect class="ph" x="530" y="374" width="110" height="75" rx="6"/>
<image href="/doc/assets/img/world-feel.webp?v=45ae0d44" x="532" y="376" width="106" height="71" preserveAspectRatio="xMidYMid meet"/>
<rect class="frame t" x="530" y="374" width="110" height="75" rx="6"/>
<text class="tt" x="585.0" y="464" text-anchor="middle">Touch points</text>
<path class="ln" d="M510 300.5 L528 300.5"/>
<path class="ah" d="M528 300.5 L521 296.5 L521 304.5 Z"/>
<path class="ln t" d="M496 338.5 L496 411 L528 411"/>
<path class="ah t" d="M528 411 L521 407 L521 415 Z"/>
</svg>
<!-- /arch:world -->
<figcaption>Blue marks touch. Bright touch points are pressed hardest, dark purple ones not at all. The colors of the grids only tell cells apart. The pictures show a real recording and what the released model makes of it, and the steps follow <a href="https://github.com/jwang771/3d-world-simulator/tree/e17a08a" target="_blank" rel="noopener">its code</a>.</figcaption>
</figure>

1. **Put sight and touch in one 3D scene.** The depth cameras give about 750,000 points per moment, each with a position and a color. The robot's joint angles tell where its fingertips are, so [every taxel becomes a point too](/doc/robot-learning/tactile-representation/#build): 1,536 on four fingertips. Its color stands for how hard it is pressed, compared with the strongest point on the same pad. The model gets sight and touch as one set of points, all of the same kind.
2. **Squeeze it into a small grid.** The *encoder*, a CNN that skips empty space, turns the points into a grid of 64 × 16 × 64 cells with 8 numbers in each. That is about a ninth of the numbers that went in, and every cell always stands for the same place.
3. **Predict the next grid.** The *dynamics model*, a 3D U-Net, takes the last 8 grids and the robot's actions (for each arm, where the hand should go, how it is turned and how far the gripper opens). From these it predicts the grid 0.1 seconds later. To look further ahead, it continues from its own predictions. It practices this in training: first with one step, in the end with ten in a row.
4. **Decode sight and touch.** The *decoder* turns a grid back into a scene of small colored blobs, as in Gaussian splatting, which can be drawn from any angle, and into touch points, each with a position and a pressure.

The encoder and decoder learn first, together, by rebuilding the scenes they are given. The dynamics model learns second, and only from grids.

## What it's good for {#uses}

The paper trains policies to put the plug into the socket, half of them on demonstrations made inside the world model, and tests all of them on the real robot:

<figure class="gains">
<p class="gains-title">Trials that ended with the plug in the socket</p>
<p class="gains-key"><span><i class="g0"></i>Policy without touch</span><span><i class="g1"></i>Policy with touch</span></p>
<div class="gain" style="--a:16;--b:81" title="Trained on 100 real demonstrations: 16% without touch, 81% with"><p><b>Real demonstrations</b><span>100, on the robot</span></p><div role="img" aria-label="16% without touch, 81% with"><i class="bar"></i><i class="g0"></i><i class="g1"></i><span class="v0">16%</span><span class="v1">81%</span></div></div>
<div class="gain" style="--a:18;--b:68" title="Trained on 100 demonstrations made in the world model: 18% without touch, 68% with"><p><b>Predicted demonstrations</b><span>100, in the world model</span></p><div role="img" aria-label="18% without touch, 68% with"><i class="bar"></i><i class="g0"></i><i class="g1"></i><span class="v0">18%</span><span class="v1">68%</span></div></div>
<p class="gains-axis" aria-hidden="true"><span>0%</span><span>100%</span></p>
<figcaption>Average of four policies (ACT, Diffusion Policy, Pi0.5 and Cosmos Policy). They see only the right wrist's camera, from which the socket is mostly hidden. Read from Fig. 6 of the <a href="https://arxiv.org/abs/2611.04492" target="_blank" rel="noopener">paper</a>.</figcaption>
</figure>

- **Make training data.** With touch, policies trained only on predicted demonstrations come close to those trained on real ones. Without it, neither kind works, so it matters that the model predicts touch.
- **Test a policy before the robot does.** Policies that do well in the model also do well on the robot. The two success rates have a correlation of 0.96 for this task, 0.97 for folding cloth and 0.86 for pushing a T-shaped block.
- **Plan ahead.** The robot can try out many moves in the model and make only the best one. The paper does this with cloth, rope and foam the model had never seen. That was a different model, trained without touch on a dataset of 198 objects, and it isn't released.

It also predicts touch more accurately than the six other models in the paper: its average error is more than a third lower than the next best's.

## Run it yourself {#run}

Just curious? The [online demo](https://jwang771.github.io/3dworldsimulator/#demo) lets you move the robot in your browser. It runs on the authors' GPU and takes about 45 seconds to start. To run the model or train one of your own, you need:

<dl class="facts">
<dt>Computer</dt><dd>Linux with an NVIDIA GPU and <a href="https://conda-forge.org/download/" target="_blank" rel="noopener">conda</a></dd>
<dt>GPU memory</dt><dd>4 GB. Only training your own encoder and decoder takes more: <a href="#autoencoder">24 GB</a></dd>
<dt>Disk</dt><dd>18 GB for the software, 1 GB for the released models, 2 GB for the trial run and 110 GB for the full run</dd>
<dt>Time</dt><dd>15 minutes to install and about 30 for the trial run, measured on a laptop with an RTX PRO 5000. At that speed, the full run takes about a day and a half</dd>
<dt>Robot</dt><dd>None</dd>
</dl>

::::steps
#### Install 3D World Simulator
```bash title="Install"
sudo apt install build-essential git
git clone https://github.com/jwang771/3d-world-simulator.git
cd 3d-world-simulator
git checkout e17a08a
conda env create -f environment.yml
conda activate 3dws
conda env config vars set \
  CPATH=$CONDA_PREFIX/targets/x86_64-linux/include
conda deactivate
conda activate 3dws
```

This takes about 15 minutes. `e17a08a` is the version we tested. The `CPATH` setting tells the compiler where to find CUDA's header files. Without it, the renderer can't be built. Run everything below in this folder.

**On an RTX 50 GPU,** skip the extra build step in the project's guide. It fails, and you don't need it: the ready-made library worked in our test on a GPU of that generation.

#### Run the released model
```bash title="Download"
hf download jwang771/3d-world-simulator \
  --repo-type dataset --include "checkpoints/*" \
  --local-dir hub
```

Let it predict 20 seconds of a recording, seen from two cameras:

```bash title="Predict"
python scripts/rollout.py \
  --task hub/checkpoints/assembly \
  --steps 200 --view cams --cams 0,1 --compare \
  --no-background --out out/released.mp4
```

In the video, the prediction is on top. Below it is the recording, drawn by the same decoder. The last line printed is the error at the first and the last step: the average squared difference between the predicted and the recorded grid. Both should be about 0.002. A model that predicts no change at all would get 0.005 and 0.019. The first run takes about a minute longer, because the renderer has to be compiled.

The video doesn't show touch. This script prints it:

```python title="touch.py"
from models.world_model import WorldModel

wm = WorldModel("hub/checkpoints/assembly")
grids, actions = wm.load_episode()     # a recording
state = wm.seed(grids, actions)        # start from 8 grids
rest = actions[state.t:state.t + 200]

for i, action in enumerate(rest, 1):
    grid = wm.step(state, action)      # predict 0.1 s ahead
    # x, y, z in meters and a pressure from 0 to 1
    points, pressure = wm.tactile_particles(grid)
    pressed = points[pressure > 0.3]
    print(f"{i / 10:.1f} s ahead: {len(pressed)} points pressed")
```

Save it in the same folder and run `python touch.py`. The decoder makes several points per taxel, so look at how the number rises and falls: after about 17 seconds it drops to 0, because both hands have let go.

To steer the robot yourself, start the interactive demo:

```bash title="Interactive demo"
python -m demo.server_fast --release hub/checkpoints \
  --host 127.0.0.1
```

Then open `http://localhost:8000/?task=assembly` and wait until the model has loaded, which takes about a minute. Drag the white dot to move the right hand. Under *3D particles* you see the touch points: black without contact, then red, then yellow. The `--host` option makes sure that only your own computer can open the demo.

#### Get the recordings
In the trial run, you train a small world model on three recordings. It's quick, and it already predicts something you can recognize.

:::tabs[wm-run]
#### Trial run
```bash title="Trial run"
EPISODES=data/processed/assembly/packed
hf download jwang771/3d-world-simulator \
  $EPISODES/episode_{206,207,209,12}.hdf5 \
  --repo-type dataset --local-dir hub
mkdir -p data/trial/train data/trial/val
ln -s $PWD/hub/$EPISODES/episode_{206,207,209}.hdf5 \
  data/trial/train
ln -s $PWD/hub/$EPISODES/episode_12.hdf5 data/trial/val
```

Three recordings to train on and one to check with, 1.1 GB in total.

#### Full run
```bash title="Full run"
hf download jwang771/3d-world-simulator \
  --repo-type dataset --include "data/processed/assembly/*" \
  --local-dir hub
mkdir -p data
ln -s $PWD/hub/data/processed/assembly data/assembly
python scripts/link_splits.py data/assembly
```

All 210 recordings, 84 GB. The last command sets ten of them aside to check with.
:::

#### Turn the recordings into grids
The released encoder does this, so you only have to train the dynamics model.

:::tabs[wm-run]
#### Trial run
```bash title="Trial run"
sed -i 's/batch=16/batch=2/' scripts/export_latents.py
for part in train val; do
  python scripts/export_latents.py \
    --vae-ckpt hub/checkpoints/assembly/vae.pth \
    --packed-dir data/trial/$part \
    --out-dir runs/trial/latents/$part
done
```

#### Full run
```bash title="Full run"
sed -i 's/batch=16/batch=2/' scripts/export_latents.py
for part in train val; do
  python scripts/export_latents.py \
    --vae-ckpt hub/checkpoints/assembly/vae.pth \
    --packed-dir data/assembly/$part \
    --out-dir runs/assembly/latents/$part
done
```

This should take about 2.5 hours, and the grids take up about 18 GB.
:::

The first command makes the script work through fewer moments at a time. That lowers the GPU memory it needs from 15 GB to about 2 GB.

#### Train the dynamics model
:::tabs[wm-run]
#### Trial run
```bash title="Trial run"
python scripts/train_dynamics.py \
  --latent-dir runs/trial/latents/train \
  --val-latent-dir runs/trial/latents/val \
  --out-dir runs/trial/dynamics --tactile-alpha 20 \
  --ar-schedule 1 2 3 4 --ar-schedule-epochs 2 4 6 8
```

This trains for 8 epochs instead of 500, which takes about 15 minutes.

#### Full run
```bash title="Full run"
python scripts/train_dynamics.py \
  --latent-dir runs/assembly/latents/train \
  --val-latent-dir runs/assembly/latents/val \
  --out-dir runs/assembly/dynamics --tactile-alpha 20
```

This should take a little over a day. If it gets interrupted, run it again with `--resume runs/assembly/dynamics/checkpoints/latest.pth`.
:::

- **`--tactile-alpha 20`** makes errors around the touch pads count 20 times as much. The released model was trained this way, but the README leaves the option out, and without it the weight is 1.
- **`ar` in the log** is the number of its own predictions the model continues from. It grows from 1 to 4 in the trial run and to 10 in the full run. `train` adds up the errors of all these predictions, so it jumps whenever `ar` grows. `val` is the average per prediction, on the recordings set aside.

#### See what your model predicts
Pack your dynamics model together with the released encoder and decoder, then run them on a recording your model has never seen. The first command fixes a bug in the packing script, which would otherwise leave out the part that decodes touch.

:::tabs[wm-run]
#### Trial run
```bash title="Trial run"
sed -i 's/tactile = ck.*/tactile = True/' \
  scripts/export_release.py
python scripts/export_release.py --out runs/trial/task \
  --run hub/checkpoints/assembly/vae.pth \
  runs/trial/dynamics/checkpoints/latest.pth \
  runs/trial/latents/val/episode_12_latents.h5 \
  data/trial/val/episode_12.hdf5
python scripts/rollout.py --task runs/trial/task \
  --steps 80 --view cams --cams 0,1 --compare \
  --out out/trial.mp4
```

<figure class="sample world-clip">
<p class="clip-cols four" aria-hidden="true"><span>1 second</span><span>3 seconds</span><span>5 seconds</span><span>8 seconds</span></p>
<img src="/doc/assets/img/world-trial.webp?v=93b2dce0" width="1360" height="449" loading="lazy" alt="Two rows of four pictures. In the predicted row, the scene holds together for eight seconds and the right hand reaches for the blue plug as in the recording. But the arms blur, the plug loses its lower half, and a little blue appears on the white socket.">
<figcaption>Expect something like this: the prediction on top, the recording below. The model learned from only 52 seconds of recordings, so it gets the movement right but loses details.</figcaption>
</figure>

#### Full run
```bash title="Full run"
sed -i 's/tactile = ck.*/tactile = True/' \
  scripts/export_release.py
python scripts/export_release.py --out runs/assembly/task \
  --run hub/checkpoints/assembly/vae.pth \
  runs/assembly/dynamics/checkpoints/latest.pth \
  runs/assembly/latents/val/episode_12_latents.h5 \
  data/assembly/val/episode_12.hdf5
python scripts/rollout.py --task runs/assembly/task \
  --steps 200 --view cams --cams 0,1 --compare \
  --out out/mine.mp4
```

For the touch, put `runs/assembly/task` into `touch.py`.
:::
::::

<details class="more" id="autoencoder">
<summary>Train your own encoder and decoder <span>For a new task, or to train everything yourself</span></summary>

The released ones know only their own scene, so a new task needs new ones. They are trained together, as an *autoencoder*. As published, this doesn't fit on a GPU with 24 GB of memory. With two changes, it does:

```bash title="Save GPU memory"
sed -i 's/^N_POINTS = .*/N_POINTS = 300000/' \
  scripts/train_vae.py
sed -i 's/lpips_fn(r, t)/torch.utils.checkpoint.checkpoint('\
'lpips_fn, r, t, use_reentrant=False)/' \
  models/gsplat_render_loss.py
```

The first makes it use up to 300,000 points per moment, as in the paper, instead of 673,000. The second recomputes part of the image comparison instead of storing it, with the same result.

:::tabs[wm-run]
#### Trial run
```bash title="Trial run"
python scripts/train_vae.py --task assembly \
  --data-root data --datasets trial \
  --out-dir runs/trial/vae \
  --n-epochs 3 --iters 100 --val-iters 5 \
  --phase-a 1 --phase-b 0 --wrist-start 2
```

This only checks that everything fits. It takes about 5 minutes, plus a 0.5 GB download the first time. The last line of the command brings forward what normally starts later: drawing the scene (epoch 10) and using the wrist camera (epoch 70).

#### Full run
```bash title="Full run"
python scripts/train_vae.py --task assembly \
  --data-root data --out-dir runs/assembly/vae
```

This should take about three days on our laptop. If it gets interrupted, run it again with `--resume runs/assembly/vae/checkpoints/latest.pth`.
:::

After each epoch, it prints two errors: `train`, on the recordings it trains on, and `val`, on a few moments from those set aside. `val` is measured only in every tenth epoch and in the last, and repeated in between.

Then repeat steps 4 to 6 with `runs/assembly/vae/checkpoints/latest.pth` in place of `hub/checkpoints/assembly/vae.pth`. Delete the old grids first, because the script skips recordings that already have one.

</details>

## Limitations {#limits}

- **One model per task.** Each released model knows one scene, from 100 to 200 recordings. For another task, you record and train again.
- **No tools for policies yet.** The code can't record demonstrations made inside the model or run a policy there. You would build both yourself, starting from the loop in `touch.py`.
- **Everything has to be calibrated.** As in 3D-ViTac, the cameras and the pads must share one 3D frame.
- **Touch in your own recordings takes extra work.** To train with touch, you also need the 3D position of every taxel at every moment, and marks for the cells that belong to the robot and its fingers. The authors' tool for that isn't released. Without it, you can train a model that predicts only what the cameras see (`--recipe minimal`).
- **Shape more than force.** While a pad is pressed, its strongest reading is almost always scaled to 1, so a light touch looks the same as a hard press. The model learns where and how a finger touches, and little about how hard.
