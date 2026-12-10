#!/usr/bin/env python3
"""Oracle: replays cases/sessions.jsonl on the ORIGINAL Formance Ledger v3 server (single node, HTTP API) -> expected/sessions.jsonl.
usage: oracle-sessions.py [BASE_URL]   (default http://127.0.0.1:19000). Each session gets its own ledger, created with the
metadata schema + indexes the queries need. Recorded: per transaction the outcome (id, postings or the error code) and the
read side: accounts with volumes, aggregate volumes (all / address prefix / account metadata), grouped volumes, transactions by metadata."""
import json, sys, os, time, urllib.request, urllib.parse, urllib.error
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(root)
BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:19000") + "/v3/"
NAME = os.environ.get("NAME", "sessions")
RUN = os.environ.get("FM_RUN", "r%d" % int(time.time()))
def http(method, path, body=None, params=None):
    url = BASE + path + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"content-type": "application/json", "Formance-Bigint-As-String": "true"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r: return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e: return e.code, json.loads(e.read() or b"{}")
def get_retry(path, params):
    for _ in range(100):
        st, r = http("GET", path, params=params)
        if st == 200: return r
        time.sleep(0.1)
    raise SystemExit("query failed %s %s %s" % (path, params, r))
def vols(r): return [{"asset": v["asset"], "input": v["input"], "output": v["output"], "balance": v["balance"]} for v in (r["data"] if "data" in r else r)["volumes"]]
with open("expected/%s.jsonl" % NAME, "w") as out:
    for line in open("cases/%s.jsonl" % NAME):
        s = json.loads(line); L = RUN + s["session"]
        st, r = http("POST", L, {"initialSchema": [{"targetType": "account", "key": "tier", "type": "string"},
                                                  {"targetType": "transaction", "key": "kind", "type": "string"}]})
        assert st < 300, r
        for ix in ("metadata:TARGET_TYPE_ACCOUNT:tier", "metadata:TARGET_TYPE_TRANSACTION:kind"):
            st, r = http("POST", L + "/indexes", {"id": ix}); assert st < 300, r
        res = {"session": s["session"], "txs": []}
        for t in s["txs"]:
            body = {"script": {"plain": t["script"]}}
            if t["metadata"]: body["metadata"] = t["metadata"]
            if t["accountMetadata"]: body["accountMetadata"] = t["accountMetadata"]
            st, r = http("POST", L + "/transactions", body)
            if st < 300:
                x = r["data"]["transaction"]
                res["txs"].append({"id": x["id"], "postings": [{k: str(p[k]) for k in ("source", "destination", "asset", "amount")} for p in x["postings"]]})
            else: res["txs"].append({"error": r.get("errorCode"), "message": r.get("errorMessage", "")[:300], "status": st})
        accts, cursor = [], None
        while True:
            r = get_retry(L + "/accounts", {"pageSize": 100, **({"cursor": cursor} if cursor else {})})
            accts += r["data"]
            if not r.get("hasMore"): break
            cursor = r["next"]
        res["accounts"] = [{"address": a["address"], "asset": v["asset"], "input": v["volumes"]["input"], "output": v["volumes"]["output"], "balance": v["volumes"]["balance"],
                            "metadata": a.get("metadata", {})} for a in accts for v in a.get("volumes", [])]
        res["accountMeta"] = {a["address"]: a.get("metadata", {}) for a in accts if a.get("metadata")}
        q = s["queries"]; agg = {"all": vols(get_retry(L + "/volumes", {}))}
        for p in q["prefixes"]: agg["prefix:" + p] = vols(get_retry(L + "/volumes", {"filter": 'address ^= "%s"' % p}))
        for k, v in q["meta"]: agg["meta:%s=%s" % (k, v)] = vols(get_retry(L + "/volumes", {"filter": 'metadata[%s] == "%s"' % (k, v)}))
        res["aggregate"] = agg
        g = get_retry(L + "/volumes", {"groupByPrefixes": ",".join(q["groups"])})
        res["grouped"] = [dict(groupPrefix=x["prefix"], **v) for x in g["data"].get("groups", []) for v in vols(x)]
        res["txByMeta"] = {}
        for k, v in q["txMeta"]:
            ids, cursor = [], None
            while True:
                r = get_retry(L + "/transactions", {"pageSize": 100, "filter": 'metadata[%s] == "%s"' % (k, v), **({"cursor": cursor} if cursor else {})})
                ids += [x["id"] for x in r["data"]]
                if not r.get("hasMore"): break
                cursor = r["next"]
            res["txByMeta"]["%s=%s" % (k, v)] = sorted(ids)
        out.write(json.dumps(res) + "\n"); out.flush()
print("done", RUN)
