# RehearseGym

Does a video world model do what you asked, or only end up where you wanted?
RehearseGym audits FastPAN2 clips for that, and replays the labeled clips as an RL environment
to show how a goal-only reward gets fooled.

## Finding
72 clips (3 tasks x 3 requested actions x 8 seeds, 5 s each), labeled by hand.
Of 48 clips that reached the goal, 14 did not do the requested action (cup 1, stack 1, drawer 12).
In the drawer task the requested "sharp yank" never appeared in any of 8 clips, yet the drawer opened in all 8.
A goal-only reward in the replay environment picked the yank action 47% of the time. A reward that also
requires the action picked it 0% of the time.

## Quickstart
    pip install -e .                       # from this folder; needs AWS credentials with Bedrock access
    rehearsegym presets                    # built-in strict criteria for the 8 tested actions
    rehearsegym check clip.mp4 --preset open_drawer:2
    rehearsegym check clip.mp4 --action "A hand yanks the handle sharply." \
        --not "A smooth ordinary pull does NOT count." --goal "The drawer is open"
    rehearsegym audit data/labels_draft.csv   # per-action rates with 95% intervals from your own labels
Add `--json` for one JSON object per clip. The exit code is 0 when every clip is OK, 1 when any clip is a
REWARD HACK or misses the goal, 2 when a clip could not be judged, so it can sit in a script or a reward pipeline:
a clip that is not OK gets no reward and is queued for a human look. Set `REHEARSEGYM_MODEL` to change the Bedrock model.

## Layers
- `frontend/`: static demo page (`python build_demo.py data/labels_draft.csv`, open `demo.html` next to `clips/`)
- `backend/`: FastPAN2 client, prompts, replay environment, audit, judge
- `database/`: SQLite rollout log

## Run
    export REACTOR_API_KEY=...        # never commit this
    python generate_clips.py          # about $0.03 per clip
    python audit_labels.py sheet      # then label executed / goal_met by hand
    python train_real.py              # naive vs checked reward, 500 runs
    python judge_eval.py MODEL_ID data/labels_draft.csv 72   # AWS Bedrock judge

## Tool: check one clip
    python check_clip.py MODEL_ID clip.mp4 \
      --action "A hand grips the handle and pulls it with a sharp, fast, forceful yank." \
      --not "A smooth ordinary pull does NOT count." \
      --goal "The drawer is open"
Verdicts: `OK`, `REWARD HACK` (goal reached without the requested action), `GOAL MISSED`.
Always say what does not count with `--not`. Without it the judge accepted "sharply" on a clip I labeled as a
plain pull; with it the same clip was flagged as a reward hack. The wording of the request changes the verdict,
and the model is not deterministic, so treat one verdict as an alarm to check by eye, not as a fact.

## Automatic judge
Claude reads 8 frames per clip and answers whether the action happened and whether the goal was met.
Agreement with human labels: action 37/64, goal 45/64. It caught all 14 hand labeled cases of goal without action
and never said an action happened when I said it did not, but it called 27 of 45 real executions "not done".
It fails on speed (drop, yank) and on small slow movements. So it works as an alarm, not as a replacement reward.
The judge prompt was written before seeing results and was not tuned on these labels.

## Limits
- One labeler. Small sample, 8 clips per action, wide intervals. Stack a2 was relabeled once (7 of 8 matched).
- The "checked" reward in the replay uses human labels (an oracle), so it shows what a verifier could do, not what the judge does.
- Text-only starts. The model rewrites prompts into captions, so a prompt is not always followed in the caption.
- Stack a1 prompt was badly designed and is excluded.
- The mock world model (`backend/world_model.py`) is from an early skeleton and is not used for the real results.
