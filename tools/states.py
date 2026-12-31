"""Extract only used name / property type facts from Mojang's mojang-blocks.json."""
from pathlib import Path
import json,sys
data=json.load(open(sys.argv[1]))
defs={p['name']:p['values'][0]['value'] for p in data['block_properties'] if p.get('values')}
keys=Path('src/worldgen/blocks.txt').read_text().split()
states={b['name'][10:]:{p['name']:defs[p['name']] for p in b['properties']} for b in data['data_items'] if b['name'][10:] in keys}
assert not set(keys)-states.keys(),set(keys)-states.keys()
for name,props in states.items():
    if 'leaves' in name: props['persistent_bit']=True
    if name=='barrel': props['facing_direction']=1
    if name=='wheat': props['growth']=7
    if name=='farmland': props['moisturized_amount']=7
Path('src/worldgen/states.json').write_text(json.dumps(states,indent=2,sort_keys=True)+'\n')
