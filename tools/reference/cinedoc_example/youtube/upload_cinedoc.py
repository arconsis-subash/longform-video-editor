"""Upload the reworked (cinematic-documentary) version of the land-price video as a NEW video that replaces
T2bzvtAn8vQ: same title, tags, thumbnail and description, with the chapters moved 1 s earlier after the title card
(re-timed on this version) and the music credit removed (this version has no music). Uploaded PRIVATE.
  ~/hungrymind-shorts/.venv-tts/bin/python upload_cinedoc.py [--dry]
"""
import json, os, re, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
HM = Path.home() / "hungrymind-shorts"
VIDEO = Path.home() / "Desktop" / "Land Price Nepal final" / "jaggako-bhau-cinedoc.mp4"
THUMB = HERE / "thumbnail_bank-ko-galti.jpg"
OLD = "T2bzvtAn8vQ"


CHAPTERS = """Chapters:
0:00 ३७ वर्षको तलब = एउटा घडेरी
1:11 Gap कति ठूलो छ?
3:07 इतिहास: रोपनीबाट आनासम्म
4:48 Remittance: खाडीको पसिना, काठमाडौंको जग्गा
6:28 बैंकको loop: भाउ, loan, फेरि भाउ
7:29 Tax र लगानीको मानसिकता
8:26 यसको मूल्य कसले तिर्छ?
9:42 ४० वर्ष उकालो, अनि अचानक brake
11:01 समाधान के हुन सक्छ?
"""                                                         # timed on the cinedoc version itself
CAPTIONS = HERE / "captions_en.srt"


def main():
    os.chdir(HM); sys.path.insert(0, str(HM))
    import google_api as G
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    c = G.creds(); G.check_channel(c)
    yt = build("youtube", "v3", credentials=c)
    old = yt.videos().list(part="snippet,localizations", id=OLD).execute()["items"][0]
    sn = old["snippet"]
    d0 = sn["description"]; i, j = d0.index("Chapters:"), d0.index("Sources:")
    assert d0[i:j].count("\n") == CHAPTERS.count("\n") + 1, d0[i:j]
    desc = d0[:i] + CHAPTERS + "\n" + d0[j:]
    desc = re.sub(r"\nMusic: [^\n]*\n\n", "\n", desc)
    assert "Music:" not in desc and VIDEO.exists() and THUMB.exists() and CAPTIONS.exists()
    print("title:", sn["title"]); print(desc[desc.index("Chapters:"):desc.index("Sources:")])
    if "--dry" in sys.argv:
        return
    body = {"snippet": {"title": sn["title"], "description": desc, "tags": sn.get("tags", []), "categoryId": sn["categoryId"],
                        "defaultLanguage": sn.get("defaultLanguage", "ne"), "defaultAudioLanguage": sn.get("defaultAudioLanguage", "ne")},
            "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": False}}
    req = yt.videos().insert(part="snippet,status", body=body, notifySubscribers=False,
                             media_body=MediaFileUpload(str(VIDEO), chunksize=32 * 1024 * 1024, resumable=True, mimetype="video/mp4"))
    resp, t0 = None, time.time()
    while resp is None:
        st, resp = req.next_chunk(num_retries=5)
        if st and int(st.progress() * 100) % 10 == 0:
            print(f"  {st.progress() * 100:5.1f}%  {time.time() - t0:5.0f}s", flush=True)
    vid = resp["id"]
    (HERE / "uploaded_cinedoc.json").write_text(json.dumps({"id": vid, "url": f"https://youtube.com/watch?v={vid}",
                                                             "studio": f"https://studio.youtube.com/video/{vid}/edit", "replaces": OLD}, indent=1))
    print("uploaded PRIVATE", vid, flush=True)
    import shutil, tempfile
    q = Path(tempfile.mkdtemp()); shutil.copy(THUMB, q / "thumb.jpg")
    print("thumbnail:", G.set_thumbnail(yt, vid, q))
    try:
        cap = yt.captions().insert(part="snippet", body={"snippet": {"videoId": vid, "language": "en", "name": "English", "isDraft": False}},
                                   media_body=MediaFileUpload(str(CAPTIONS), mimetype="application/octet-stream")).execute()
        print("captions:", cap["id"], cap["snippet"]["status"])
    except Exception as e:
        print("captions failed:", str(e)[:300])


if __name__ == "__main__":
    main()
