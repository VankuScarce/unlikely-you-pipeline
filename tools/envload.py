"""Tiny .env loader. `import envload` at the top of any script (or run `python -m tools.envload`)
and every KEY=VALUE line of the repo's .env becomes an environment variable (existing ones win).
The .env file is git-ignored. Never commit it."""
import os

def load(path=None):
    path = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env')
    if not os.path.exists(path):
        return 0
    n = 0
    for line in open(path, encoding='utf-8'):
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        k, v = line.split('=', 1)
        k, v = k.strip(), v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v; n += 1
    return n

load()
