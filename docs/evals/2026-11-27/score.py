import json,sys
c={x["id"]:x for x in json.load(open("cases.json"))}
r={x["id"]:x for x in json.load(open(sys.argv[1]))}
ok=tie=bad=0; wrong=[]
for i,x in c.items():
    s=r[i]["skill"]; ru=r[i].get("runner_up")
    if s==x["best"] or s in x["alternates"]: ok+=1
    elif ru==x["best"]: tie+=1; wrong.append((i,"tie",x["best"],s))
    else: bad+=1; wrong.append((i,"wrong",x["best"],s))
print(f"OK {ok} tie {tie} wrong {bad} / {len(c)}")
for w in wrong: print(*w)
