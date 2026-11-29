"""Scoped Drive v3 reconciliation, with a local checkpoint."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import time
from tempfile import NamedTemporaryFile
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, quote
from urllib.request import Request, urlopen

from audit import sha

API = 'https://www.googleapis.com/drive/v3/files'


def request(url, token, consume):
    for attempt in range(5):
        try:
            with urlopen(Request(url,headers={'Authorization':'Bearer '+token}),timeout=30) as response:
                return consume(response)
        except (HTTPError, URLError) as error:
            if attempt==4 or isinstance(error,HTTPError) and error.code not in (429,500,502,503,504):
                raise
            time.sleep(2**attempt)


def children(folder, token):
    files = []
    params = dict(q=f"'{folder}' in parents and trashed = false",pageSize=100,
                  fields='nextPageToken,incompleteSearch,files(id,name,mimeType,size,modifiedTime,parents)')
    while True:
        page = request(API+'?'+urlencode(params),token,json.load)
        if page.get('incompleteSearch'):
            raise ValueError('Drive incompleteSearch')
        files.extend(page.get('files',[]))
        if not page.get('nextPageToken'):
            return files
        params['pageToken'] = page['nextPageToken']


def checkpoint(path,state):
    staging = path.with_suffix('.tmp')
    staging.write_text(json.dumps(state,ensure_ascii=False,indent=2))
    staging.replace(path)


def reachable(state):
    ancestors = {state['root']}
    while True:
        current = ancestors | {i for i, item in state['files'].items()
                               if ancestors.intersection(item.get('parents',[]))}
        if current == ancestors:
            return current - {state['root']}
        ancestors = current


def main():
    p = argparse.ArgumentParser()
    p.add_argument('folder')
    p.add_argument('checkpoint',type=Path)
    p.add_argument('--recursive',action='store_true')
    p.add_argument('--refresh',action='store_true')
    p.add_argument('--download-id', action='append',default=[])
    p.add_argument('--downloads',type=Path)
    args = p.parse_args()
    if not args.folder or any(c not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-' for c in args.folder):
        p.error('Specify a Drive folder ID')
    token = os.environ.get('RESEARCH_DRIVE_TOKEN')
    if not token:
        p.error('Set RESEARCH_DRIVE_TOKEN with the drive.readonly scope')
    state = json.loads(args.checkpoint.read_text()) if args.checkpoint.exists() else {
        'root':args.folder,'files':{},'done':[]}
    if state['root']!=args.folder:
        p.error('Checkpoint belongs to another root')
    if args.refresh:
        state['done'] = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        pending = [args.folder]
        while pending:
            missing = sorted(set(pending)-set(state['done']))
            by_folder = dict(zip(missing,pool.map(lambda f:children(f,token),missing)))
            for folder,items in by_folder.items():
                for prior in state['files'].values():
                    if folder in prior.get('parents',[]):
                        prior['parents'].remove(folder)
                for item in items:
                    old = state['files'].get(item['id'],{})
                    if old.get('modifiedTime')==item.get('modifiedTime') and old.get('sha256'):
                        item['sha256'] = old['sha256']
                    state['files'][item['id']] = item
                state['done'].append(folder)
                checkpoint(args.checkpoint,state)
            pending = [i for i,f in state['files'].items() if args.recursive and i in reachable(state) and i not in state['done']
                       and f['mimeType']=='application/vnd.google-apps.folder']
        if args.download_id:
            if not args.downloads:
                p.error('--downloads is required with --download-id')
            args.downloads.mkdir(parents=True,exist_ok=True)
        allowed = reachable(state)
        for i in dict.fromkeys(args.download_id):
            if i not in allowed:
                p.error('Download ID outside enumerated scope')
            target = args.downloads/i
            record = state['files'][i]
            if record.get('sha256') and target.exists() and sha(target)==record['sha256']:
                continue
            def consume(response):
                with staging.open('wb') as out:
                    while chunk := response.read(1024*1024):
                        out.write(chunk)
            with NamedTemporaryFile(dir=args.downloads) as tmp:
                staging = Path(tmp.name)
                request(API+'/'+quote(i,safe='')+'?alt=media',token,consume)
                if 'size' in record and staging.stat().st_size!=int(record['size']):
                    raise ValueError('Drive size mismatch')
                os.link(staging,target)
                record['sha256'] = sha(target)
            checkpoint(args.checkpoint,state)


if __name__=='__main__':
    main()
