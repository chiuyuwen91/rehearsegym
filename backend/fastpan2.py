"""FastPAN2 client for the Reactor Generations API (text-to-clip, per the overview page).
Image-opened clips need the upload format from the API reference page: not implemented."""
import json
import os
import time
import urllib.request

BASE = "https://api.reactor.inc"


def _call(method, path, body=None):
    req = urllib.request.Request(
        BASE + path, method=method,
        data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {os.environ['REACTOR_API_KEY']}",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def generate(prompt, seconds=5, seed=0, prompt_mode=None, poll=8, timeout=900):
    inp = {"prompt": prompt, "seconds": seconds, "seed": seed}
    if prompt_mode:                      # "raw" sends your own caption unchanged
        inp["prompt_mode"] = prompt_mode
    gen = _call("POST", "/generations", {"model": "reactor/fast-pan2", "input": inp})
    start = time.time()
    while gen["status"] not in ("succeeded", "failed"):
        if time.time() - start > timeout:
            raise TimeoutError(gen["id"])
        time.sleep(poll)
        gen = _call("GET", f"/generations/{gen['id']}")
    if gen["status"] == "failed":
        raise RuntimeError(gen.get("error"))
    return gen


def download(gen, out_dir):
    """Signed URLs expire in minutes, so download right after success. No API key on these."""
    os.makedirs(out_dir, exist_ok=True)
    for f in gen["files"]:
        urllib.request.urlretrieve(f["url"], os.path.join(out_dir, f["name"]))
