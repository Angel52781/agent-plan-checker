import json, sys, re
from pathlib import Path
from collections import deque
LIMIT=1024*1024
def check(data):
    if not isinstance(data,dict) or data.get("schema")!="agent-plan-check.v1" or not isinstance(data.get("workPackages"),list) or not 1<=len(data["workPackages"])<=500:
        raise ValueError("Expected agent-plan-check.v1 with 1-500 workPackages")
    issues=[]; graph={}
    for n,row in enumerate(data["workPackages"]):
        if not isinstance(row,dict) or not isinstance(row.get("id"),str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,80}",row["id"]):
            issues.append({"index":n,"code":"INVALID_ID"}); continue
        ident=row["id"]
        if ident in graph:
            issues.append({"id":ident,"code":"DUPLICATE_ID"}); continue
        if not isinstance(row.get("objective"),str) or not row["objective"].strip():
            issues.append({"id":ident,"code":"MISSING_OBJECTIVE"})
        deps=row.get("dependsOn")
        if not isinstance(deps,list) or len(deps)>500 or any(not isinstance(d,str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,80}",d) for d in deps):
            issues.append({"id":ident,"code":"INVALID_DEPENDENCIES"}); deps=[]
        if len(set(deps))!=len(deps):
            issues.append({"id":ident,"code":"DUPLICATE_DEPENDENCY"})
        graph[ident]=set(deps)
    for ident,deps in graph.items():
        for d in sorted(deps-graph.keys()):
            issues.append({"id":ident,"dependency":d,"code":"UNKNOWN_DEPENDENCY"})
    incoming={k:len(v & graph.keys()) for k,v in graph.items()}
    next_nodes={k:[] for k in graph}
    for k,v in graph.items():
        for d in v & graph.keys(): next_nodes[d].append(k)
    queue=deque(sorted(k for k,v in incoming.items() if v==0)); visited=[]
    while queue:
        n=queue.popleft(); visited.append(n)
        for k in sorted(next_nodes[n]):
            incoming[k]-=1
            if incoming[k]==0: queue.append(k)
    if len(visited)!=len(graph):
        issues.append({"code":"CYCLE_OR_BLOCKED_BY_CYCLE","ids":sorted(k for k,v in incoming.items() if v>0)})
    return {"verdict":"REVIEW" if issues else "STRUCTURE_OK","issues":issues,"limitation":"Structural checks only; no tasks executed."}
def main():
    if len(sys.argv)>2: raise ValueError("Usage: check.py [plan.json]")
    if len(sys.argv)==2:
        p=Path(sys.argv[1])
        if not p.is_file(): raise ValueError("Expected regular file")
        with p.open("rb") as f: raw=f.read(LIMIT+1)
    else: raw=sys.stdin.buffer.read(LIMIT+1)
    if len(raw)>LIMIT: raise ValueError("Input too large")
    result=check(json.loads(raw)); print(json.dumps(result,indent=2)); return int(bool(result["issues"]))
if __name__=="__main__":
    try: sys.exit(main())
    except (ValueError,OSError,UnicodeError,RecursionError) as e:
        print(str(e),file=sys.stderr); sys.exit(2)
