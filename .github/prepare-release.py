"""Prepare the existing KV-backed deployment. No credentials in generated config."""
import json
import os
from pathlib import Path
import tomllib

env = os.environ
config = tomllib.loads(Path("wrangler-action.toml").read_text())
assert env["NAME"] == "cloud-mail" and env["CUSTOM_DOMAIN"] == "mail.nzl.one"
config["name"] = env["NAME"]
config["routes"][0]["pattern"] = env["CUSTOM_DOMAIN"]
config["d1_databases"][0]["database_id"] = env["DB_ID"]
config["kv_namespaces"][0]["id"] = env["KV_ID"]
for key in ("build", "r2_buckets"):
    del config[key]
domains = json.loads(env["DOMAIN"])
assert isinstance(domains, list) and domains and env["ADMIN"]
config["vars"] = dict(admin=env["ADMIN"], domain=domains,
                      ai_model=env.get("AI_MODEL") or "@cf/meta/llama-3.1-8b-instruct",
                      analysis_cache=env.get("ANALYSIS_CACHE") or "false")
data = json.dumps(config)
assert "${" not in data
Path("release.json").write_text(data)

# Keep the signing secret out of URL paths and access logs.
path = Path("src/init/init.js")
source = path.read_text()
assert source.count("c.req.param('secret')") == 1
path.write_text(source.replace("c.req.param('secret')", "c.req.header('Authorization')"))
