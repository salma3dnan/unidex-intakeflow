"""M11 security guards: no uploads, research files not served, public site has no file inputs."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_no_upload_routes(client):
    for r in client.app.routes:
        ep = getattr(r, 'endpoint', None)
        if ep is None:
            continue
        ann = ' '.join(str(v) for v in getattr(ep, '__annotations__', {}).values())
        assert 'UploadFile' not in ann, f'upload route found: {r.path}'


def test_research_files_not_web_served(client):
    for path in ('/data/research/progress.json', '/research/progress.json', '/assets/site/../../data/research/progress.json',
                 '/backend/intakeflow/data/directory.json'):
        r = client.get(path)
        assert r.status_code in (404, 400) or 'task_queue' not in r.text


def test_public_pages_have_no_file_inputs():
    for html in (ROOT / 'frontend').glob('*.html'):
        assert 'type="file"' not in html.read_text(encoding='utf-8'), html.name
