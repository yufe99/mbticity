import os, subprocess, sys
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import dynamic_credential_entry
s=str(dynamic_credential_entry("custom.cloudflare")["surrogate"]).strip()
env=dict(os.environ); env["CLOUDFLARE_API_TOKEN"]=s; env["CLOUDFLARE_ACCOUNT_ID"]="c36fad76879a30493dbdc77c12c7428c"
p=subprocess.run(["npx","-y","wrangler@4","deploy"],capture_output=True,text=True,timeout=600,env=env,cwd="/home/hatch/workspace/mbticity")
print(p.stdout[-2000:]); print(p.stderr[-1000:])
