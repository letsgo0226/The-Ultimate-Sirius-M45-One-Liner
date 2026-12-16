import shlex,pathlib
s=pathlib.Path('payload.py').read_text()
print('exec python3 -I -c '+shlex.quote('s='+repr(s)+';exec(s)')+' "$@"')
