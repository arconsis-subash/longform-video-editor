"""Point the Shorts' "full video" link at the replacement upload (uploaded_cinedoc.json).
  ~/hungrymind-shorts/.venv-tts/bin/python relink_full.py [--dry]
"""
import json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
HM = Path.home() / "hungrymind-shorts"


def main():
    new = json.loads((HERE.parent / "uploaded_cinedoc.json").read_text())
    old, nid = new["replaces"], new["id"]
    ids = [json.loads(p.read_text())["id"] for p in sorted(HERE.glob("uploaded_*.json"))]
    os.chdir(HM); sys.path.insert(0, str(HM))
    import google_api as G
    from googleapiclient.discovery import build
    yt = build("youtube", "v3", credentials=G.creds())
    for it in yt.videos().list(part="snippet", id=",".join(ids)).execute()["items"]:
        sn = it["snippet"]
        if old not in sn["description"]:
            print(it["id"], "no old link"); continue
        body = {"id": it["id"], "snippet": {k: sn[k] for k in ("title", "categoryId", "tags", "defaultLanguage", "defaultAudioLanguage") if k in sn}}
        body["snippet"]["description"] = sn["description"].replace(old, nid)
        if "--dry" not in sys.argv:
            yt.videos().update(part="snippet", body=body).execute()
        print(it["id"], "->", [l for l in body["snippet"]["description"].split("\n") if nid in l][0])
    p = HERE / "upload_short.py"; s = p.read_text()
    if old in s and "--dry" not in sys.argv:
        p.write_text(s.replace(old, nid))


if __name__ == "__main__":
    main()
