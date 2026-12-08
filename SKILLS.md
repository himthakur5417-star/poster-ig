# Skills Index

This project installs the [Motion Graphics Skill Pack](https://github.com/charlie947/motion-graphics-skills)
by Charlie Hills. Each skill lives in `.agents/skills/<name>/SKILL.md` and loads by
name. This file is the separate manifest of the installed skills.

## Install

The skills come from `git@github.com:charlie947/motion-graphics-skills.git`. To
install or refresh them, run:

```bash
./install_skills.sh
```

The script clones the repo if the local source is missing, then copies every skill
folder into `.agents/skills/`, preserving any skill you already have there.

## Installed skills

| Skill | Folder | What it does | Say this |
|---|---|---|---|
| brand-intake | `.agents/skills/brand-intake/` | Builds `brand.md` and `MOTION.md`. Every other skill reads them first. | "Set up my brand for motion. Here are five frames I like." |
| motion-brief-writer | `.agents/skills/motion-brief-writer/` | Turns a rough idea into a precise build brief in your brand. | "Write me a motion brief for my next milestone post." |
| reference-to-motion | `.agents/skills/reference-to-motion/` | Breaks down a reference video/website for moves and look, then writes a scene-by-scene Claude Motion prompt. | "Break down this reference and turn it into a Motion prompt." |
| motion-prompt-writer | `.agents/skills/motion-prompt-writer/` | Writes a full 8-part Claude Motion prompt for one short looping graphic. | "Write me a Motion prompt for a button that turns into a tick." |
| launch-video | `.agents/skills/launch-video/` | A 30–45 second product launch video in code. | "Make a launch video for my new cohort." |
| apple-launch-film | `.agents/skills/apple-launch-film/` | A Mac-style launch film (menu bar, notch, widgets), all code. | "Make it look like an Apple keynote launch." |
| vox-explainer | `.agents/skills/vox-explainer/` | A 30–60 second documentary explainer in Vox style. | "Make a Vox-style video: why do we dream?" |
| animated-chart | `.agents/skills/animated-chart/` | A looping chart where every value stays exactly as given. | "Animate my chart. Here are my numbers." |
| milestone-reveal | `.agents/skills/milestone-reveal/` | A night sky of points that pulls into your real number. | "Make a milestone video for my follower count." |
| motion-effects | `.agents/skills/motion-effects/` | 16 premium effects in your brand as 8-second loops. | "Build the search-to-results effect in my brand." |
| title-sequence-3d | `.agents/skills/title-sequence-3d/` | An 8–15 second 3D opener that stops the scroll. | "Make a cinematic 3D intro for my next video." |
| model-showdown | `.agents/skills/model-showdown/` | One brief, three AI models, stacked into one video. | "Same prompt, three AIs. Make a model showdown." |
| newsletter-promo | `.agents/skills/newsletter-promo/` | A 12–20 second promo that sends people to an edition. | "Make a promo for this week's newsletter." |
| loop-cover | `.agents/skills/loop-cover/` | Your newsletter cover as a seamless looping GIF. | "Make my newsletter cover a looping GIF." |
| reel-export | `.agents/skills/reel-export/` | Any video as a clean 1080 x 1920 Reel or TikTok. | "Make this a reel for Instagram." |

## Usage

Run `brand-intake` first (it sets up your brand files). Then describe what you want
in plain language; the matching skill loads itself. See each skill's `SKILL.md`
for its trigger phrases, inputs, and rules.

## House rules

1. Facts first — every name, date and number on screen comes from a list you approve.
2. Your brand, not the average — colours and fonts come from `brand-intake`.
3. Banned defaults: typewriter text, glow, bounce, gradients on text, purple-to-blue backgrounds.
4. Motion on twos for hand-made feel (hold each pose for 2 frames at 24fps).
5. First 3 seconds carry the hook.
6. Check before export — one middle frame per shot for cut-off text, overlaps, wrong facts.
7. Real assets only — logos and screenshots come from your files, never redrawn from memory.
