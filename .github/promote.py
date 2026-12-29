"""Import only releases with unchanged executable behavior."""
import ast
import pathlib
import re
import subprocess
import sys

def git(*args):
    return subprocess.check_output(['git', *args])

base_file = pathlib.Path('.github/upstream-base')
base = base_file.read_text().strip()
target, tag = sys.argv[1:]
assert re.fullmatch(r'v\d+\.\d+\.\d+', tag)
subprocess.run(['git', 'merge-base', '--is-ancestor', base, target], check=True)
paths = git('diff','--no-renames','--name-only','-z',base,target).decode().split('\0')[:-1]
for path in paths:
    if path == 'ilink.py':
        continue
    if not re.fullmatch(r'(README(\.en|\.ja)?|CONTRIBUTING|SECURITY)\.md|docs/[a-zA-Z0-9_./-]+\.md|tests/test_\w+\.py',path):
        sys.exit('Manual review required for changes outside docs, tests and client')
    if git('ls-tree',target,'--',path)[:6] not in (b'',b'100644'):
        sys.exit('Review file type')
def client(ref):
    return git('show',ref+':ilink.py').decode().replace('/gfydfhcf/','/ackles1215-xiong/')
src = client(target)
old = pathlib.Path('ilink.py').read_text()
def normalized(s):
    return ast.dump(ast.parse(re.sub(r'^VERSION = "[0-9.]+"$', 'VERSION = "0"',s,flags=re.M)))
if normalized(src) != normalized(old) or src.splitlines().count('VERSION = "'+tag[1:]+'"') != 1:
    sys.exit('Client logic or version changed unexpectedly. Review required')
if git('ls-tree',target,'--','ilink.py')[:6] != b'100644':
    sys.exit('Review client type')
if paths:
    git('restore','--source='+target,'--staged','--worktree','--',*paths)
pathlib.Path('ilink.py').write_text(src)
base_file.write_text(target+'\n')
