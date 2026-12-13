"""python try_one.py -> makes ONE 5-second clip, prints timing and the response fields."""
import json
import os
import time

from backend.fastpan2 import download, generate

if not os.environ.get("REACTOR_API_KEY"):
    raise SystemExit("Set it first: export REACTOR_API_KEY=rk_your_key")

t = time.time()
gen = generate("A hand slowly pushes the base of a white cup to the right across a wooden table.",
               seconds=5, seed=0)
print(f"finished in {time.time() - t:.0f} s")
print("files field:", json.dumps(gen["files"], indent=1)[:600])  # check the field names here
download(gen, "clips/test")
print("saved to clips/test/")
