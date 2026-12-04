"""python -m datasets.generate --size micro --profile backlog --output custom.json"""
import argparse
from pathlib import Path
from backend.samples import sample,SIZES
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--size',choices=SIZES,default='micro')
    p.add_argument('--profile',choices=['sparse','backlog','dense','tight','impossible'],default='sparse')
    p.add_argument('--seed',type=int,default=42);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();a.output.write_text(sample(a.size,a.seed,a.profile).model_dump_json(indent=2),encoding='utf-8')
