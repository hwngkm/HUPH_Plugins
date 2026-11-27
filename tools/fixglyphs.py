import pathlib,re,sys
for root in sys.argv[1:]:
    n=0
    for p in pathlib.Path(root).rglob('*.md'):
        if 'licenses' in p.parts: continue
        s=p.read_text(encoding='utf-8'); t=s
        t=re.sub(r'^(\s*[-*]\s+)✅\s*', r'\1Good: ', t, flags=re.M)
        t=re.sub(r'^(\s*[-*]\s+)❌\s*', r'\1Avoid: ', t, flags=re.M)
        t=t.replace('ACCEPT if overall ↑, or overall = and no axis ↓','ACCEPT if overall rises, or overall is equal and no axis falls')
        if t!=s: p.write_text(t,encoding='utf-8'); n+=1; print(p)
    print(root,n)
