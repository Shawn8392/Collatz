#!/usr/bin/env python3
"""Live status check of arXiv preprints (bypasses cached copies).
Usage: python3 -I arxiv_status.py OUTDIR ID [ID ...]
For each ID, downloads https://arxiv.org/abs/ID with curl into OUTDIR/raw/ID.html,
then prints title, latest version line, submission history, comments, withdrawn flag."""
import sys, os, re, subprocess, html, time

def text_of(h):
    h = re.sub(r'(?s)<script.*?</script>', ' ', h)
    h = re.sub(r'(?s)<style.*?</style>', ' ', h)
    t = re.sub(r'<[^>]+>', ' ', h)
    t = html.unescape(t)
    return re.sub(r'[ \t\r\f\v]+', ' ', t)

def grab(pattern, t, flags=re.S):
    m = re.search(pattern, t, flags)
    return re.sub(r'\s+', ' ', m.group(1)).strip() if m else ''

def main():
    outdir = sys.argv[1]
    ids = sys.argv[2:]
    raw = os.path.join(outdir, 'raw'); os.makedirs(raw, exist_ok=True)
    for aid in ids:
        fn = os.path.join(raw, aid.replace('/', '_') + '.html')
        subprocess.run(['curl', '-sL', '--max-time', '40', '-o', fn,
                        'https://arxiv.org/abs/' + aid], check=False)
        try:
            h = open(fn, encoding='utf-8', errors='replace').read()
        except FileNotFoundError:
            print(f'== {aid}: DOWNLOAD FAILED'); continue
        t = text_of(h)
        title = grab(r'Title:\s*(.*?)\s*Authors:', t)
        authors = grab(r'Authors:\s*(.*?)\s*(?:View a PDF|Abstract:)', t)
        hist = grab(r'Submission history(.*?)(?:Full-text links|Access Paper)', t)
        comments = grab(r'Comments:\s*(.*?)\s*(?:Subjects:|Journal reference:)', t)
        jref = grab(r'Journal reference:\s*(.*?)\s*(?:Related DOI|Cite as|Subjects)', t)
        withdrawn = ('has been withdrawn' in t) or ('(withdrawn)' in t)
        print(f'== {aid}')
        print(f'   title: {title[:200]}')
        print(f'   authors: {authors[:200]}')
        print(f'   history: {hist[:400]}')
        if comments: print(f'   comments: {comments[:500]}')
        if jref: print(f'   journal-ref: {jref[:200]}')
        print(f'   WITHDRAWN: {withdrawn}')
        sys.stdout.flush()
        time.sleep(2)

if __name__ == '__main__':
    main()
