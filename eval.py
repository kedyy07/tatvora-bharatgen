from server import search, SCHEMES
TESTS = [("Tamil","என் நெல் பயிர் வெள்ளத்தில் அழிந்தது","PM Fasal Bima Yojana"),("Tamil","சமையல் எரிவாயு இணைப்பு வேண்டும்","PM Ujjwala Yojana"),
("Bengali","বাবার হাসপাতালের বিল দিতে পারছি না","Ayushman Bharat PM-JAY"),("Bengali","রাস্তায় ফল বিক্রি করি, পুঁজি দরকার","PM SVANidhi"),
("Marathi","मला म्हातारपणी दरमहा पेन्शन हवी","Atal Pension Yojana"),("Marathi","कॉलेजची फी भरायला पैसे नाहीत","National Scholarship Portal"),
("Telugu","విత్తనాలు కొనడానికి తక్కువ వడ్డీ రుణం కావాలి","Kisan Credit Card"),("Telugu","నేను గర్భవతిని, ఆర్థిక సహాయం కావాలి","PM Matru Vandana Yojana"),
("Gujarati","હું સુથાર છું, નવા ઓજાર જોઈએ છે","PM Vishwakarma"),("Gujarati","મારી દીકરી માટે બચત ખાતું ખોલવું છે","Sukanya Samriddhi Yojana"),
("Kannada","ನನಗೆ ಸ್ವಂತ ಪಕ್ಕಾ ಮನೆ ಬೇಕು","PM Awas Yojana"),("English","Need capital to begin a small bakery","PM Mudra Yojana")]
OFF = ["Who won the football match?","இன்று வானிலை எப்படி?","मला एक विनोद सांगा"]
rows, t1, t3 = [], 0, 0
for lang, q, want in TESTS:
    names = [r["name"] for r in search(q)["results"]]
    t1 += names[0] == want; t3 += want in names
    rows.append(f"| {lang} | {q} | {want} | {names[0]} | {'yes' if names[0]==want else 'no'} |")
rej = sum(not search(q)["confident"] for q in OFF)
kept = sum(search(q)["confident"] for _, q, _ in TESTS)
n = len(TESTS)
report = "\n".join(["# Evaluation", "", f"Small hand-written test set over {len(SCHEMES)} schemes. Queries differ from the indexed phrases.", "",
 f"- Top-1 accuracy: {t1}/{n}", f"- Top-3 accuracy: {t3}/{n}", f"- Real needs marked confident: {kept}/{n}", f"- Off-topic queries rejected: {rej}/{len(OFF)}", "",
 "| Language | Query | Expected | Got | Correct |", "|---|---|---|---|---|", *rows])
open("EVALUATION.md", "w", encoding="utf-8").write(report + "\n"); print(report)
