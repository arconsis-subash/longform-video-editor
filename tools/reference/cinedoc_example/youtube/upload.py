"""Upload the final export to the HungryMind channel as PRIVATE and set thumbnail A.
Uses the channel sign-in and helpers of ~/hungrymind-shorts (google_api.py). Run with that project's python:
  ~/hungrymind-shorts/.venv-tts/bin/python upload.py [--dry]
Title, description and tags come from package.md. Nothing is made public here.
"""
import json, os, re, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
HM = Path.home() / "hungrymind-shorts"
VIDEO = Path.home() / "Desktop" / "price in nepal final video.mov"
THUMB = HERE / "thumbnail_bank-ko-galti.jpg"

def package():
    t = (HERE / "package.md").read_text()
    title = re.search(r"^A\. (.+)$", t, re.M).group(1).strip()
    desc = t.split("## Description\n", 1)[1].split("\n## Tags", 1)[0]
    desc = re.sub(r"\n\(channel footer[^\n]*\)\n", "\n", desc).strip()
    tags = [x.strip() for x in t.split("## Tags\n", 1)[1].strip().split(",") if x.strip()]
    return title, desc, tags

def main():
    dry = "--dry" in sys.argv
    os.chdir(HM); sys.path.insert(0, str(HM))
    import google_api as G
    title, desc, tags = package()
    desc = desc + "\n\n" + G.cfg["description_footer"]
    tag_len = sum(len(x) + (2 if " " in x else 0) for x in tags) + len(tags) - 1
    print(f"title ({len(title)} chars): {title}")
    print(f"description: {len(desc)} chars, {len(desc.encode())} bytes; tags: {len(tags)}, {tag_len} chars")
    assert len(title) <= 100 and len(desc) <= 5000 and tag_len <= 500 and VIDEO.exists() and THUMB.exists()
    c = G.creds(); print("channel:", G.check_channel(c) or "ok")
    if dry:
        return
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    yt = build("youtube", "v3", credentials=c)
    body = {"snippet": {"title": title, "description": desc, "tags": tags, "categoryId": "27",
                        "defaultLanguage": "ne", "defaultAudioLanguage": "ne"},
            "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": False}}
    req = yt.videos().insert(part="snippet,status", body=body, notifySubscribers=False,
                             media_body=MediaFileUpload(str(VIDEO), chunksize=32 * 1024 * 1024, resumable=True, mimetype="video/quicktime"))
    resp, t0 = None, time.time()
    while resp is None:
        st, resp = req.next_chunk(num_retries=5)
        if st:
            print(f"  {st.progress() * 100:5.1f}%  {time.time() - t0:5.0f}s", flush=True)
    vid = resp["id"]
    (HERE / "uploaded.json").write_text(json.dumps({"id": vid, "url": f"https://youtube.com/watch?v={vid}", "studio": f"https://studio.youtube.com/video/{vid}/edit"}, indent=1))
    print("uploaded PRIVATE", vid, flush=True)
    class Q:                                   # set_thumbnail() expects a folder with thumb.jpg
        pass
    import shutil, tempfile
    q = Path(tempfile.mkdtemp()); shutil.copy(THUMB, q / "thumb.jpg")
    print("thumbnail:", G.set_thumbnail(yt, vid, q))

if __name__ == "__main__":
    main()
