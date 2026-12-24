"""Wraps .k3d files as scripts for the site: python3 -I wrap.py models_dir site_assets_models name..."""
import base64, sys, os
for n in sys.argv[3:]:
    b = base64.b64encode(open(os.path.join(sys.argv[1], n + ".k3d"), "rb").read()).decode()
    open(os.path.join(sys.argv[2], n + ".js"), "w").write(f'window.__k3d&&window.__k3d("{n}","{b}");\n'); print(n, len(b) // 1024, "KB")
