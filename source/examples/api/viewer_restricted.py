from pathlib import Path
from pycwr.GraphicalInterface import create_app

app = create_app(allowed_roots=[Path.cwd()])
app.run(host="127.0.0.1", port=8787, debug=False)
