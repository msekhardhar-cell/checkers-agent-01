# Tiny engine (MIT) - Revised Protection
import json, os, sys, urllib.request, urllib.error

ENV_URL = os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL is not set")
FILES = "abcdefgh"

def post(path, body):
    req = urllib.request.Request(ENV_URL + path, data=json.dumps(body).encode(), headers={"content-type": "application/json"})
    try:
        with urllib.request.urlopen(req) as res: return json.load(res)
    except urllib.error.HTTPError as e: sys.exit(f"{path}: HTTP {e.code} {e.read().decode()}")

def evaluate_move(move, colour, position):
    path = [move[i:i+2] for i in range(0, len(move), 2)]
    start, end = path[0], path[-1]
    jumps = len(path) - 1
    score = jumps * 250
    
    # Heuristic: Back-row defense is vital
    home = "1" if colour == "black" else "8"
    if start[1] == home and jumps == 0: score -= 30
    
    # Heuristic: Advance towards center
    if end[0] in "cdef" and end[1] in "3456": score += 15
    
    # Heuristic: Crown early
    far = "8" if colour == "black" else "1"
    if end[1] == far: score += 60
    
    return score

def choose(g):
    legal = g["legal_moves"]
    if len(legal) == 1: return legal[0]
    # Tie-break: use original order if scores equal
    return max(legal, key=lambda m: (evaluate_move(m, g["colour"], g["position"]), -legal.index(m)))

while True:
    g = post("/game", {})
    if g["status"] == "done": break
    while g["status"] == "your_move":
        g = post("/move", {"game": g["game"], "move": choose(g)})
