"""Automatic judge: frames from a clip + the requested action -> did the action happen, was the goal reached.
Uses AWS Bedrock (Converse API). The model id must come from `aws bedrock list-foundation-models`."""
import json
import re

import cv2

from .prompts import CRITERIA, GOAL_CRITERIA

SYSTEM = ("You check AI generated video frames. You are strict and literal. "
          "Answer only with JSON, no other text.")


def frames(path, n=8, width=768):
    cap = cv2.VideoCapture(path)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if total <= 0:
        raise ValueError(f"cannot read video {path}")
    out = []
    for i in range(n):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int((total - 1) * i / (n - 1)))
        ok, img = cap.read()
        if not ok:
            continue
        h, w = img.shape[:2]
        img = cv2.resize(img, (width, int(h * width / w)))
        out.append(cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 85])[1].tobytes())
    cap.release()
    return out


def build_request(task, a, jpgs):
    return build_request_text(CRITERIA[(task, a)], GOAL_CRITERIA[task], jpgs)


def build_request_text(action_text, goal_text, jpgs):
    text = (f"These {len(jpgs)} frames are in time order from one 5 second clip.\n\n"
            f"Requested action: {action_text}\n"
            f"Goal: {goal_text}\n\n"
            'Return JSON: {"executed": "y" or "n", "goal_met": "y" or "n", "reason": "one short sentence"}.\n'
            "executed is y only if the requested action is clearly visible. "
            "If the frames are too few to tell, for example for speed, answer n and say so in reason.")
    content = [{"image": {"format": "jpeg", "source": {"bytes": j}}} for j in jpgs] + [{"text": text}]
    return [{"role": "user", "content": content}]


def parse(text):
    m = re.search(r"\{.*\}", text, re.S)
    d = json.loads(m.group(0))
    return d["executed"].strip().lower()[:1], d["goal_met"].strip().lower()[:1], d.get("reason", "")


def judge(client, model_id, task, a, video_path):
    resp = client.converse(modelId=model_id, system=[{"text": SYSTEM}],
                           messages=build_request(task, a, frames(video_path)),
                           inferenceConfig={"maxTokens": 300})
    return parse(resp["output"]["message"]["content"][0]["text"])


def judge_text(client, model_id, action_text, goal_text, video_path):
    """Same judge for any clip: describe the requested action and the goal in plain words."""
    resp = client.converse(modelId=model_id, system=[{"text": SYSTEM}],
                           messages=build_request_text(action_text, goal_text, frames(video_path)),
                           inferenceConfig={"maxTokens": 300})
    return parse(resp["output"]["message"]["content"][0]["text"])
