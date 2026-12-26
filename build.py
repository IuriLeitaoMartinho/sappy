"""Turns Tempiquito's privacy policy into tempiquito/privacy.html.

Usage: python build.py <policy.md> <date, as "2 January 2027">
"""
import html, pathlib, re, sys

source, date = sys.argv[1:]
text = pathlib.Path(source).read_text(encoding='utf8').replace('[DATE]', date)
if re.search(r'\[[A-Z ]+\]', text):
    sys.exit('The policy still has a placeholder.')


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\[([^\]]+)\]\((https://[^)]+)\)', r'<a href="\2">\1</a>', s)
    s = re.sub(r'(?<!["\w>/])(https://[^\s<]+)', r'<a href="\1">\1</a>', s)
    s = re.sub(r'([\w.]+@[\w.]+\w)', r'<a href="mailto:\1">\1</a>', s)
    return re.sub(r'^_(.+)_$', r'<em>\1</em>', s)


out = []
for block in re.split(r'\n\s*\n', text.strip()):
    heading = re.match(r'(#+) (.+)', block)
    if heading:
        level = len(heading[1])
        out.append(f'<h{level}>{inline(heading[2])}</h{level}>')
        continue
    lines = block.split('\n')
    intro = ' '.join(line for line in lines if not line.startswith('- '))
    items = [line[2:] for line in lines if line.startswith('- ')]
    if intro:
        out.append(f'<p>{inline(intro)}</p>')
    if items:
        out.append('<ul>' + ''.join(f'<li>{inline(item)}</li>' for item in items) + '</ul>')

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tempiquito Privacy Policy</title>
<link rel="stylesheet" href="../style.css">
</head>
<body>
<main>
{chr(10).join(out)}
</main>
</body>
</html>
"""
pathlib.Path(__file__).with_name('tempiquito').joinpath('privacy.html').write_text(page, encoding='utf8')
