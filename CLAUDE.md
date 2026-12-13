# RehearseGym

## Goal
A tool that checks whether FastPAN2 clips actually carry out the requested action before
they count as reward in an RL environment. Built at the IFM PAN 2 Build Day, [solo / team].

## Layers (keep them separate)
- frontend/  report page
- backend/   environment, verifier, agent, FastPAN2 client, prompts
- database/  SQLite rollout log

## Rules
- Never write the API key in code or files. It comes from REACTOR_API_KEY.
- Never delete or overwrite clips/ or labels.csv. Labels are human work.
- Never fill the executed or goal_met columns automatically.
- Report only numbers produced from real clips. Mock results must say MOCK.
- No em dashes in any text I will read or submit.
- Before changing code, say what you will change and why. I must understand every change.

## How to run
    export REACTOR_API_KEY=rk_...
    python try_one.py              # one 5 s clip, prints timing
    python generate_clips.py       # 3 goals x 3 actions x 8 clips
    python audit_labels.py sheet   # makes labels.csv
    python audit_labels.py report  # execution rate per action
    python -m pytest -q

## Definitions (I write these before labeling)
- executed = y when: [your rule, e.g. a hand touches the object and moves it as described]
- goal_met = y when: [your rule, e.g. the mug is to the right and still upright]

## Known facts about FastPAN2
- 24 fps, 1248x704, 5 to 20 s clips, text prompt plus optional start image.
- By default the model rewrites my prompt into a caption. result.json has both.
- About $0.03 per 5 s clip. About 17 s to generate one.

## Status
[one line, update it as you go]
