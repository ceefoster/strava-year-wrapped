#!/usr/bin/env python3
"""Turn saved Strava MCP list_activities results into clean data, computed stats and a caption log.

usage: prep.py RESULT_FILE [RESULT_FILE ...] --out WORKDIR [--year 2026] [--until 2026-12-31] [--units imperial|metric]

Each RESULT_FILE is the saved output of one list_activities page (raw JSON, or the MCP wrapper
[{"type":"text","text":"{...}"}]). Call list_activities WITHOUT use_preferred_units so distances are
meters and times seconds; this script converts.

Writes WORKDIR/acts.json, WORKDIR/stats.json, WORKDIR/captions.md.
Every share in stats.json carries its numerator and denominator: say both when you use it.
"""
import json, sys, argparse, re, statistics as st
from collections import Counter, defaultdict
from datetime import date, timedelta

ap = argparse.ArgumentParser()
ap.add_argument('files', nargs='+'); ap.add_argument('--out', required=True)
ap.add_argument('--year', type=int); ap.add_argument('--until'); ap.add_argument('--units', default='imperial')
a = ap.parse_args()
IMP = a.units == 'imperial'
DU, EU = ('mi', 'ft') if IMP else ('km', 'm')
dist = lambda m: m / 1609.344 if IMP else m / 1000
elev = lambda m: m * 3.28084 if IMP else m

def load(path):
    t = open(path).read()
    d = json.loads(t)
    while isinstance(d, list) and d and isinstance(d[0], dict) and 'text' in d[0]:
        d = json.loads(d[0]['text'])
    if isinstance(d, str): d = json.loads(d)
    return d.get('activities', d) if isinstance(d, dict) else d

def decode(s):  # Google encoded polyline
    i = lat = lng = 0; pts = []
    while i < len(s):
        for k in (0, 1):
            sh = r = 0
            while True:
                b = ord(s[i]) - 63; i += 1; r |= (b & 31) << sh; sh += 5
                if b < 32: break
            v = ~(r >> 1) if r & 1 else r >> 1
            if k == 0: lat += v
            else: lng += v
        pts.append((round(lat / 1e5, 5), round(lng / 1e5, 5)))
    return pts

seen = {};
for f in a.files:
    for r in load(f):
        seen[str(r['id'])] = r
acts = []
for r in seen.values():
    sl = r.get('start_local') or r.get('start_date_local') or ''
    if a.year and not sl.startswith(str(a.year)): continue
    if a.until and sl[:10] > a.until: continue
    s = r.get('summary', r); w = r.get('weather') or {}
    poly = r.get('reduced_polyline') or r.get('polyline') or ''
    acts.append(dict(id=str(r['id']), date=sl[:10], time=sl[11:16], sport=r.get('sport_type') or r.get('type'),
        name=r.get('name', ''), desc=(r.get('description') or '').strip(), loc=r.get('location_summary') or '',
        dist_m=s.get('distance') or 0, moving_s=s.get('moving_time') or 0, elapsed_s=s.get('elapsed_time') or 0,
        elev_m=s.get('elevation_gain') or 0, kudos=s.get('kudos_count') or 0, prs=s.get('pr_count') or 0,
        cond=w.get('condition') or '', temp_c=w.get('temperature'), pts=decode(poly) if poly else []))
acts.sort(key=lambda x: (x['date'], x['time']))
if not acts: sys.exit('no activities matched')

RUN = {'Run', 'TrailRun', 'VirtualRun'}; FOOT = RUN | {'Walk', 'Hike'}
R = lambda x: round(x, 1)
def share(n, d): return {'n': n, 'of': d, 'pct': round(100 * n / d) if d else None}

days = sorted({x['date'] for x in acts}); d0, d1 = date.fromisoformat(days[0][:4] + '-01-01'), date.fromisoformat(days[-1])
span = (d1 - d0).days + 1
streak = best = 0; prev = None; best_end = None
for d in days:
    dd = date.fromisoformat(d); streak = streak + 1 if prev and dd - prev == timedelta(days=1) else 1; prev = dd
    if streak > best: best, best_end = streak, d
by_sport = defaultdict(lambda: dict(count=0, dist=0, hours=0, elev=0))
for x in acts:
    b = by_sport[x['sport']]; b['count'] += 1; b['dist'] += dist(x['dist_m']); b['hours'] += x['moving_s'] / 3600; b['elev'] += elev(x['elev_m'])
for b in by_sport.values():
    for k in ('dist', 'hours', 'elev'): b[k] = R(b[k])
runs = [x for x in acts if x['sport'] in RUN]; foot = [x for x in acts if x['sport'] in FOOT]
foot_elev_m = sum(x['elev_m'] for x in foot)
months = defaultdict(lambda: dict(acts=0, run_dist=0, road_paces=[]))
for x in acts:
    m = months[x['date'][5:7]]; m['acts'] += 1
    if x['sport'] in RUN: m['run_dist'] += dist(x['dist_m'])
    if x['sport'] == 'Run' and x['dist_m'] > 1000 and x['moving_s']:
        m['road_paces'].append(x['moving_s'] / 60 / dist(x['dist_m']))
def mmss(v): return f"{int(v)}:{int(round((v % 1) * 60)):02d}" if v else None
monthly = {k: dict(acts=v['acts'], run_dist=R(v['run_dist']), median_road_pace=mmss(st.median(v['road_paces'])) if v['road_paces'] else None,
                   road_runs=len(v['road_paces'])) for k, v in sorted(months.items())}
hours = Counter(int(x['time'][:2]) for x in runs if x['time'])
withloc = [x for x in acts if x['loc']]
locs = Counter(x['loc'] for x in withloc); regions = Counter(x['loc'].split(',')[-1].strip() for x in withloc)
withw = [x for x in acts if x['cond']]
wet = lambda c: bool(re.search(r'rain|drizzle|shower|snow|sleet|storm', c, re.I))
by_city_w = defaultdict(lambda: [0, 0])
for x in withw:
    c = by_city_w[x['loc'].split(',')[0] if x['loc'] else '(no location)']; c[1] += 1; c[0] += wet(x['cond'])
trail = [x for x in acts if x['sport'] in ('TrailRun', 'Hike')]; road = [x for x in acts if x['sport'] == 'Run']
def per(xs): d = sum(dist(x['dist_m']) for x in xs); return R(sum(elev(x['elev_m']) for x in xs) / d) if d else None
pick = lambda x: dict(date=x['date'], sport=x['sport'], name=x['name'], loc=x['loc'], dist=R(dist(x['dist_m'])), elev=round(elev(x['elev_m'])), desc=x['desc'][:300])
emoji = Counter(ch for x in acts for ch in x['desc'] if ord(ch) > 0x2190 and not ch.isalnum())
stats = dict(
    units=dict(dist=DU, elev=EU), range=dict(first=days[0], last=days[-1], days_in_range=span),
    activities=len(acts), active_days=share(len(days), span), longest_daily_streak=dict(days=best, ended=best_end),
    by_sport=dict(sorted(by_sport.items(), key=lambda kv: -kv[1]['count'])),
    run=dict(count=len(runs), dist=R(sum(dist(x['dist_m']) for x in runs)), hours=R(sum(x['moving_s'] for x in runs) / 3600)),
    on_foot=dict(dist=R(sum(dist(x['dist_m']) for x in foot)), elev=round(elev(foot_elev_m)), everests=round(foot_elev_m / 8849, 2)),
    moving_hours_all=R(sum(x['moving_s'] for x in acts) / 3600),
    trail_vs_road=dict(trail_elev_per_dist=per(trail), road_elev_per_dist=per(road),
        trail_share_of_foot_dist=share(round(sum(dist(x['dist_m']) for x in trail)), round(sum(dist(x['dist_m']) for x in trail + road))),
        trail_share_of_foot_elev=share(round(sum(elev(x['elev_m']) for x in trail)), round(sum(elev(x['elev_m']) for x in trail + road)))),
    monthly=monthly,
    run_start_hours=dict(sorted(hours.items())), runs_before_7=share(sum(v for h, v in hours.items() if h < 7), sum(hours.values())),
    locations=dict(with_location=share(len(withloc), len(acts)), without_location_by_sport=dict(Counter(x['sport'] for x in acts if not x['loc'])),
        top_places=[[k, v] for k, v in locs.most_common(15)], regions=[[k, v] for k, v in regions.most_common(15)]),
    weather=dict(with_weather=share(len(withw), len(acts)), conditions=dict(Counter(x['cond'] for x in withw).most_common(12)),
        wet_overall=share(sum(wet(x['cond']) for x in withw), len(withw)),
        wet_by_city={k: share(v[0], v[1]) for k, v in sorted(by_city_w.items(), key=lambda kv: -kv[1][1])[:8]}),
    weekdays=dict(Counter(date.fromisoformat(x['date']).strftime('%a') for x in acts)),
    biggest_by_elev=[pick(x) for x in sorted(acts, key=lambda x: -x['elev_m'])[:6]],
    longest_by_dist=[pick(x) for x in sorted(acts, key=lambda x: -x['dist_m'])[:6]],
    most_kudos=[pick(x) | dict(kudos=x['kudos']) for x in sorted(acts, key=lambda x: -x['kudos'])[:5]],
    prs=dict(total=sum(x['prs'] for x in acts), most_in_one=pick(max(acts, key=lambda x: x['prs'])) | dict(prs=max(x['prs'] for x in acts))),
    captions=dict(with_caption=share(sum(1 for x in acts if x['desc']), len(acts)), top_emoji=emoji.most_common(30)),
    mapped=sum(1 for x in acts if len(x['pts']) > 2),
)
import os; os.makedirs(a.out, exist_ok=True)
json.dump(acts, open(f'{a.out}/acts.json', 'w'))
json.dump(stats, open(f'{a.out}/stats.json', 'w'), indent=1, ensure_ascii=False)
with open(f'{a.out}/captions.md', 'w') as fh:
    fh.write(f'# Caption log ({stats["captions"]["with_caption"]["n"]} of {len(acts)} activities have a caption)\n\n')
    for x in acts:
        fh.write(f"- {x['date']} {x['time']} · {x['sport']} · {dist(x['dist_m']):.1f} {DU} · {elev(x['elev_m']):.0f} {EU} · {x['loc'] or 'no location'} · {x['name']}" + (f" — {x['desc']}" if x['desc'] else '') + '\n')
print(f"{len(acts)} activities, {len(days)} active days, {stats['mapped']} with maps, {stats['captions']['with_caption']['n']} with captions -> {a.out}")
