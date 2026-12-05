import sys, re, pandas as pd
from rapidfuzz import fuzz, process

SUFFIX = re.compile(
    r'\b(ltd|limited|pvt|private|inds|industries|inc|incorporated|corp|corporation|co|llp|'
    r'sarl|gmbh|bv|nv|kk|plc|ag|sa|spa|oy|ab|as|aps|bros|brothers|and|'
    r'aktiengesellschaft|kabushiki|kaisha)\b',
    re.I
)

ABBREV = {
    'intl': 'international', 'int': 'international',
    'natl': 'national', 'nat': 'national',
    'corp': 'corporation',
    'assoc': 'association', 'assn': 'association',
    'univ': 'university', 'dept': 'department',
    'ind': 'industries', 'inds': 'industries',
    'mfg': 'manufacturing',
    'svc': 'services', 'svcs': 'services',
    'tech': 'technology', 'grp': 'group',
    'bro': 'brothers', 'bros': 'brothers',
    'infra': 'infrastructure',
    'engg': 'engineering',
    'pharma': 'pharmaceuticals', 'phrama': 'pharmaceuticals',
    'elec': 'electronics',
    'chem': 'chemicals',
}

def norm(s):
    s = str(s).lower()
    s = s.replace('&', ' and ')
    s = re.sub(r'\bo\s*[/\.]\s*s\b', 'overseas', s)
    s = re.sub(r'\bos\b', 'overseas', s)
    s = re.sub(r'(\w)\.', r'\1', s)
    s = SUFFIX.sub(' ', s)
    s = re.sub(r'[^a-z0-9 ]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    s = ' '.join(ABBREV.get(t, t) for t in s.split())
    return s

def main(a_path, b_path, out_path, wratio_cut=92):
    a = pd.read_csv(a_path, dtype=str).fillna('')
    b = pd.read_csv(b_path, dtype=str).fillna('')

    a['n'] = a['name'].map(norm)
    b['n'] = b['name'].map(norm)
    a['k'] = a['n'].str[:4]
    b['k'] = b['n'].str[:4]

    # One pass: cache the name list AND the row indices for each block
    b_cache = {}
    for k, grp in b.groupby('k'):
        b_cache[k] = (grp['n'].tolist(), grp.reset_index(drop=True))

    rows = []
    for ra in a.itertuples(index=False):
        entry = b_cache.get(ra.k)
        if entry is None:
            continue
        names, grp = entry
        hits = process.extract(
            ra.n, names,
            scorer=fuzz.WRatio, score_cutoff=wratio_cut, limit=3
        )
        for _, score, idx in hits:
            rb = grp.iloc[idx]
            if ra.jurisdiction and rb['jurisdiction'] and ra.jurisdiction != rb['jurisdiction']:
                continue
            rows.append((ra.record_id, rb['record_id'], score))

    out = pd.DataFrame(rows, columns=['a', 'b', 's'])
    if len(out):
        out = out.sort_values('s', ascending=False).drop_duplicates('a')
        out[['a', 'b']].to_csv(out_path, index=False, header=False)
        print(f"wrote {len(out)} pairs (cut={wratio_cut})")
    else:
        print("wrote 0 pairs")
if __name__ == '__main__':
    if len(sys.argv) < 4:
        print("usage: reconcile.py A B out [cut]")
        sys.exit(1)
    a_path, b_path, out_path = sys.argv[1:4]
    cut = int(sys.argv[4]) if len(sys.argv) > 4 else 92
    main(a_path, b_path, out_path, cut)