---
title: Evaluate your tactile policy
sidebar_label: Evaluate a policy
description: Compare a tactile policy with its vision-only twin, test how much its actions depend on touch, and rule out touch-specific pitfalls.
---

A tactile policy can beat a vision-only one for reasons other than touch. Two questions settle that: did touch make the difference, and does the policy really use it? The examples come from LeFlexiTac, 3D-ViTac and Touch in the Wild, the open projects in [Imitation learning with touch](/doc/robot-learning/imitation-learning/#integrate).

Most checks need trials on a robot. If you trained [without one](/doc/robot-learning/imitation-learning/train/#no-robot), you can still give the tactile policy [the wrong touch](#uses-touch) on recorded frames. LeFlexiTac's public checkpoints trained on all 64 episodes, so train your own on part of them to keep some unseen.

## Compare fairly {#fair}

A higher success rate shows touch helped only if touch is the one thing that changed:

- **The same demonstrations.** Train both policies on one dataset, and switch touch off in the vision-only one with `--policy.use_tactile=false` ([touch flags](/doc/robot-learning/imitation-learning/train/#configure)). This vision-only twin is the one ablation LeFlexiTac's code supports directly.
- **The same training.** Keep the steps, batch size, learning rate and seed. Most of LeFlexiTac's published pairs of ACT, Diffusion Policy and SmolVLA policies differ only in their tactile settings.
- **The same evaluation.** Give both the same number of trials, from the same object placements and starting poses.
- **More than a success rate.** Note the step at which each one fails and how, and what it does after contact: whether it tries again, adjusts, or presses on. [3D-ViTac](https://binghao-huang.github.io/3D-ViTac/) and [Touch in the Wild](https://binghao-huang.github.io/touch_in_the_wild/) report success for every step of a task, not just the whole.

## Does your policy use touch? {#uses-touch}

These checks show how the tactile policy uses touch:

- **Give it the wrong touch.** On recorded episodes it didn't train on, replace the tactile input during contact with zeros (no contact), or with frames from other moments, and compare the actions it predicts with those for the real input. If they barely change, the policy may rely only weakly on touch, at least in the states you tested. Touch may matter in just a few moments of contact, and zeros or swapped frames are inputs the policy never saw in training, so read the result with care.
- **Watch the moments touch should decide.** A missed grasp should lead to another try: in 3D-ViTac's egg task, when a person puts the egg back mid-grasp, the policy with touch grasps again ("Confirm the grasp" in [Why touch matters](/doc/robot-learning/imitation-learning/#why)). A tilted object should be straightened first: in Touch in the Wild's test-tube task, when a person knocks the tube tilted again, its policy reorients it before inserting.
- **Check that touch reaches the policy.** LeFlexiTac's Pi0.5 and SmolVLA keep running without their tactile tokens if the robot has no tactile sensor configured, so pass `--robot.tactile_sensors` whenever you run a tactile policy.

## Best practices {#tips}

Before you conclude that touch doesn't help, check these. They are specific to touch, beyond the usual imitation-learning advice:

| Topic | What to do |
| --- | --- |
| **Signal quality** | Before each session, press the pad and check that every row and column responds. Redo the baseline after mounting ([Good data](/doc/robot-learning/data-collection/#tips)), and, as the readings drift with temperature, once the sensor has been on for more than 30 minutes, as LeFlexiTac advises: restarting [`lerobot-record`](/doc/robot-learning/imitation-learning/train/#record-demonstrations), which also runs the rollouts, takes a new one. |
| **Normalization** | LeFlexiTac's maps keep the contact's shape but not its force ([why](/doc/get-started/pyflexitac/#normalized)). Its ACT also standardizes them with one mean and spread per column, computed over the whole dataset, so a column rarely pressed in training can give extreme values when it is. Look for `std` near 0 under `observation.tactile.primary` in the dataset's `meta/stats.json`. |
| **Timing** | Record at 30 fps. ACT runs at that rate; LeFlexiTac trains Diffusion Policy, Pi0.5 and SmolVLA with `--policy.frame_stride=3` and runs them at 10 fps. Run a policy at the rate it was trained at, and process touch exactly as in the dataset: the same firmware, frame shape and normalization. |
| **Feedback rate** | How often a policy reads touch depends on how many actions it runs per prediction. By default, ACT reads it once per 100 actions: every 3.3 s at 30 fps ([Train a policy](/doc/robot-learning/imitation-learning/train/#feedback)). |

## Where to go next {#next}

:::cards
#### VLA with touch | /doc/robot-learning/vla/ | book
Language-conditioned policies: Pi0.5 and SmolVLA take the same `use_tactile` switch as ACT.

#### Reinforcement learning | /doc/simulation/#vt-refine | sim
Refine a visuo-tactile policy in simulation, as VT-Refine does.

#### Pretraining | /doc/robot-learning/pretraining/ | net
Learn reusable visuo-tactile features from large datasets, as Touch in the Wild does.
:::
