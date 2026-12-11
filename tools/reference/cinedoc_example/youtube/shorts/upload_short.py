"""Upload a vertical reel from edited/ to the HungryMind channel as a Short: public at once, or scheduled when the
entry has publishAt (the creator asked for each of these: pilot live, tax and rent on the two following days).
  ~/hungrymind-shorts/.venv-tts/bin/python upload_short.py <key> [--dry]
Metadata per reel is in SHORTS below. Uses the channel sign-in and helpers of ~/hungrymind-shorts.
"""
import json, os, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent.parent
HM = Path.home() / "hungrymind-shorts"
FULL = "https://youtu.be/Uci9M0jI9u8"
TAGS = ["nepal", "kathmandu", "land price nepal", "real estate nepal", "jagga ko bhau", "ghar jagga", "nepal economy",
        "house price", "hungrymind", "nepali"]
SHORTS = {
    "37years": {
        "file": "reel_37years.mp4",
        "title": "37 years of salary for one plot in Kathmandu? | Nepal Land Price #shorts",
        "description": "काठमाडौंमा एउटा औसत घर किन्न औसत income को ३६.६ गुणा पैसा चाहिन्छ: ३६ वर्षभन्दा बढीको पूरा कमाइ। "
                       "Asia मा Colombo पछि दोस्रो सबैभन्दा unaffordable शहर।\n\n"
                       "A government employee in Nepal would need about 37 years of full salary to buy a small plot in "
                       "Kathmandu. An average home costs 36.6 times the average income.\n\n"
                       f"किन? पूरा video / Full video: {FULL}\n\n"
                       "Sources: Katmandu Journal (Oct 2025), Republica. Map: Natural Earth.\n"
                       "This is an explainer, not investment advice.\n\n"
                       "#shorts #nepal #kathmandu #realestate #landprice #hungrymind",
    },
    "tax": {
        "file": "reel_tax.mp4", "publishAt": "2026-12-11T13:15:00Z",          # 19:00 Nepal time
        "title": "39% tax on your salary, about 5% on land profit | Nepal Land Price #shorts",
        "description": "तपाईंसँग २० लाख छ भने कहाँ लगाउनुहुन्छ? मेहनतको कमाइमा माथिल्लो slab मा ३९% सम्म tax, तर जग्गा "
                       "बेचेर कमाएको नाफामा करिब ५–७% मात्र। यस्तो system मा rational मान्छेले जग्गा नै रोज्छ।\n\n"
                       "In Nepal, income from work is taxed up to 39% in the top slab, while profit from selling land "
                       "is taxed at roughly 5–7%. With rules like that, putting money into land is the rational choice.\n\n"
                       f"पूरा video / Full video: {FULL}\n\n"
                       "Tax rates are approximate and simplified. This is an explainer, not tax or investment advice.\n\n"
                       "#shorts #nepal #tax #realestate #landprice #hungrymind",
    },
    "rent": {
        "file": "reel_rent.mp4", "publishAt": "2026-12-12T13:15:00Z",         # 19:00 Nepal time
        "title": "A 1 crore house on rent loses 8 lakh a year. So why do people buy? #shorts",
        "description": "काठमाडौंको prime area मा घर भाडामा दिँदा वर्षमा घरको मूल्यको करिब १.७% मात्र आउँछ, तर bank loan को "
                       "ब्याज ८–१२%। १ करोडको घर: भाडा करिब १.७ लाख, ब्याज करिब १० लाख। अनि मान्छे किन किन्छन्?\n\n"
                       "Renting out a house in prime Kathmandu returns about 1.7% of its value a year, while the loan "
                       "costs 8–12%. On a Rs 1 crore house that is roughly Rs 1.7 lakh in rent against Rs 10 lakh in "
                       "interest. People still buy, because they expect the price to keep rising.\n\n"
                       f"पूरा video / Full video: {FULL}\n\n"
                       "Source: Katmandu Journal. This is an explainer, not investment advice.\n\n"
                       "#shorts #nepal #kathmandu #realestate #rent #hungrymind",
    },
}


def main():
    key = sys.argv[1]
    m = SHORTS[key]
    video = PROJ / "edited" / m["file"]
    os.chdir(HM); sys.path.insert(0, str(HM))
    import google_api as G
    desc = m["description"] + "\n\n" + G.cfg["description_footer"]
    print(f"title ({len(m['title'])}): {m['title']}\ndescription: {len(desc)} chars; file: {video} {video.stat().st_size / 1e6:.1f} MB")
    assert len(m["title"]) <= 100 and len(desc) <= 4900 and video.exists()
    c = G.creds()
    G.check_channel(c)
    if "--dry" in sys.argv:
        return
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    yt = build("youtube", "v3", credentials=c)
    body = {"snippet": {"title": m["title"], "description": desc, "tags": TAGS, "categoryId": "27",
                        "defaultLanguage": "en", "defaultAudioLanguage": "ne"},
            "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": False}}
    if m.get("publishAt"):                                # scheduled: private until YouTube flips it to public
        body["status"].update(privacyStatus="private", publishAt=m["publishAt"])
    req = yt.videos().insert(part="snippet,status", body=body,
                             media_body=MediaFileUpload(str(video), chunksize=-1, resumable=True, mimetype="video/mp4"))
    resp = None
    while resp is None:
        _, resp = req.next_chunk(num_retries=5)
    vid = resp["id"]
    out = HERE / f"uploaded_{key}.json"
    out.write_text(json.dumps({"id": vid, "url": f"https://youtube.com/shorts/{vid}", "uploaded": time.strftime("%Y-%m-%d %H:%M")}, indent=1))
    print("uploaded", "SCHEDULED " + m["publishAt"] if m.get("publishAt") else "PUBLIC", vid)
    for _ in range(30):                                   # wait for processing, then report what YouTube says
        v = yt.videos().list(part="status,processingDetails,contentDetails", id=vid).execute()["items"][0]
        st = v["status"]
        if v.get("processingDetails", {}).get("processingStatus") != "processing":
            break
        time.sleep(10)
    thumb = HERE / f"thumb_{key}.jpg"
    if thumb.exists():
        import shutil, tempfile
        q = Path(tempfile.mkdtemp()); shutil.copy(thumb, q / "thumb.jpg")
        print("thumbnail:", G.set_thumbnail(yt, vid, q))
    print("publishAt:", st.get("publishAt"))
    print("status:", st["privacyStatus"], st["uploadStatus"], "| processing:", v.get("processingDetails", {}).get("processingStatus"),
          "| duration:", v["contentDetails"].get("duration"), "| rejection:", st.get("rejectionReason"))


if __name__ == "__main__":
    main()
