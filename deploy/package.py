"""Build a clean portal release without the workstation's SQLite DB or user uploads."""
import hashlib
from pathlib import Path
import sys
import tarfile

root = Path(__file__).resolve().parents[1]
dest = Path(sys.argv[1]).resolve()
files = [
    'backend/__init__.py', 'backend/db.py', 'backend/server.py', 'backend/routing.py',
    'backend/stt.py', 'data/routing.json', 'public/admin.html', 'public/admin.css',
    'public/admin.js', 'public/index.html', 'public/app.js', 'public/document-pages.js', 'public/router.js',
    'public/portal.css', 'public/shared.css', 'public/favicon.ico', 'deploy/adminnesterov.service',
    'public/vendor/leaflet/leaflet.js', 'public/vendor/leaflet/leaflet.css',
    'public/vendor/leaflet/LICENSE', 'public/report-map.js',
    'deploy/nginx.conf.in'
]
for folder, types in [('assets', {'.png','.jpg','.svg','.webp'}), ('fonts', {'.txt','.woff2'}),
                      ('files', {'.pdf'})]:
    files.extend(str(p.relative_to(root)) for p in sorted((root / 'public' / folder).iterdir())
                 if p.suffix in types and not p.name.startswith('.'))
with tarfile.open(dest, 'w:gz') as package:
    for name in files:
        path = root / name
        if not path.is_file() or path.resolve() != path:
            raise ValueError(name)
        info = package.gettarinfo(str(path), arcname=name)
        info.uid = info.gid = 0
        info.uname = info.gname = ''
        info.mode = 0o644
        with path.open('rb') as data:
            package.addfile(info, data)
print(len(files), 'files', dest.name, hashlib.sha256(dest.read_bytes()).hexdigest())
