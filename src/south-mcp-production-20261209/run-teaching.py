from pathlib import Path
import json,time
root=Path('.//artifacts/south-mcp-production-20261209')
assert __rhino_doc__.RuntimeSerialNumber==268435457
for name in ('build_walls','build_fallback','build_repair','merge'):
    p=root/(name+'.py')
    env={'doc':__rhino_doc__}
    exec(compile(p.read_text(),str(p),'exec'),env)
    (root/(name+'-receipt.json')).write_text(json.dumps(env['result'],ensure_ascii=False))
    print(name)
