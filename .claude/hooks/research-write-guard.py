"""PreToolUse: the researcher may only write markdown files under docs/research/. Other callers are not limited."""
import json, os, sys
from pathlib import Path


def allowed(path, project):
    root = os.path.normcase(os.path.realpath(Path(project) / 'docs/research'))
    target = os.path.normcase(os.path.realpath(Path(project) / path))
    return target.startswith(root + os.sep) and target.lower().endswith('.md')


try:
    data = json.load(sys.stdin)
    if data.get('agent_type') != 'researcher':
        sys.exit(0)
    project = os.environ.get('CLAUDE_PROJECT_DIR') or data['cwd']
    ok = allowed(data['tool_input']['file_path'], project)
except Exception:
    ok = False
if not ok:
    print('The researcher may only write .md files under docs/research/.', file=sys.stderr)
    sys.exit(2)
