# 合併 meta.py（文字）＋ ids.txt（影片）＋ ana*.json（人聲時間）→ songs.json
# ana*.json 只存每句的起訖秒數、字數、與後段的重複度，以及每秒人聲能量；不存歌詞。
import json, glob, sys, random
sys.path.insert(0, '.')
from meta import S
ids = {}
for l in open('ids.txt'):
    p = l.split()
    if len(p) >= 2 and not l.startswith('#'): ids[p[0]] = p[1]
A = {}
for f in glob.glob('ana*.json'): A.update(json.load(open(f)))
man = json.load(open('manual.json')) if glob.glob('manual.json') else {}

def struct(yt):
    a = A[yt]; r = a['rms']; n = len(r)
    pk = sorted(r)[int(n * .9)] or 1
    v1 = next((i for i in range(n - 2) if all(x > pk * .3 for x in r[i:i + 3])), 10)  # 第一次連續 3 秒有人聲
    seg = a['seg']
    ch = next((s[0] for s in seg if s[0] >= v1 + 18 and s[3] >= .8), None)
    if ch is None: ch = next((s[0] for s in seg if s[0] >= v1 + 30), v1 + 40)
    return v1, ch

out, log = [], []
for m in S:
    k = m['k']; yt = ids['s' + k]; d = dict(m); d['yt'] = yt; d['ryt'] = ids['r' + k]
    v1, ch = struct(yt) if yt in A else (10, 50)
    mm = man.get(yt, {}); v1 = mm.get('v1', v1); ch = mm.get('ch', ch)
    d['ls'] = max(0, v1 - 4); d['ll'] = mm.get('ll', 15)
    d['l2s'] = max(0, ch - .5); d['l2l'] = 16
    if abs(d['l2s'] - d['ls']) < 10: d['l2s'] = d['ls'] + 30
    d['st'] = max(0, int(ch - 2))
    d['rs'] = man.get(d['ryt'], {}).get('st', d['rs'])
    log.append(f"{k} {yt} v1={v1} ch={ch}")
    del d['k']; out.append(d)
# 干擾選項：年份接近的其他歌，固定亂數種子
rnd = random.Random(1950)
for i, d in enumerate(out):
    oth = sorted([j for j in range(len(out)) if j != i], key=lambda j: abs(out[j]['y'] - d['y']) + rnd.random() * 6)
    d['op'] = [{'t': out[j]['t'], 'e': out[j]['e']} for j in oth[:3]]
json.dump({'songs': out}, open('songs.json', 'w'), ensure_ascii=False)
print('\n'.join(log))
