#!/usr/bin/env python3
"""Fails if a relative link in a Markdown file or llms.txt points at a file that is not in the repository."""
import os, re, sys

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
bad = []
for folder, dirs, files in os.walk(root):
    dirs[:] = [d for d in dirs if d not in ('.git', 'node_modules', '_site')]
    for name in files:
        if not (name.endswith('.md') or name == 'llms.txt'): continue
        text = re.sub(r'```.*?```', '', open(os.path.join(folder, name), encoding='utf-8').read(), flags=re.S)
        for link in re.findall(r'\]\(([^)\s]+)\)', text) + re.findall(r'(?:src|srcset)="([^"]+)"', text):
            if re.match(r'[a-z]+:|#', link): continue
            if not os.path.exists(os.path.join(folder, link.split('#')[0])):
                bad.append(f'{os.path.relpath(os.path.join(folder, name), root)}: {link}')
print('\n'.join(bad) or 'links ok')
sys.exit(1 if bad else 0)
