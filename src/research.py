import json
from collections import namedtuple
from pathlib import Path
Ref=namedtuple('Ref','short title section url')
refs={k:Ref(**v) for k,v in json.loads((Path(__file__).resolve().parents[1]/'sources.json').read_text(encoding='utf-8')).items()}
