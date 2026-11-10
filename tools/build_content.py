import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ex_book import parse_book, post
from ex_other import parse_appendix, parse_lab, parse_notes, parse_outline

# usage: python tools/build_content.py [folder-with-the-docx-files]
U = (sys.argv[1] if len(sys.argv) > 1 else "uploads").rstrip("/") + "/"
OUT = os.path.dirname(HERE)
book = post(parse_book(U + "Data_Structure_RSU_Final__2_.docx"))
app = parse_appendix(U + "Data_Structures_Algorithms_Cpp_Solutions_Appendix__4_.docx")
lab = parse_lab(U + "RSU_CPE_DSA_Cpp_Lab_Manual_Workbook.docx")
notes = parse_notes(U + "Illustrated_Data_Structures_Lecture_Notes_Chapters_1_to_5_9_.docx", OUT + "/assets/figures")
outline = parse_outline(U + "Data_Structures_and_Algorithms_Table_of_Contents__4_.docx")

# ---------------------------------------------------------------- runnable single-file versions of appendix fragments
STUDENT_DEMO = r'''// Single-file runnable version of the three-file solution (student.h + student.cpp + main.cpp)
#include <iostream>
#include <stdexcept>
#include <string>
#include <utility>

// ---- student.h ----
class Student {
    std::string name_; int a_, b_, c_;
public:
    Student(std::string name, int a, int b, int c);
    double average() const;
};

// ---- student.cpp ----
Student::Student(std::string name, int a, int b, int c)
    : name_(std::move(name)), a_(a), b_(b), c_(c) {
    if (a < 0 || a > 100 || b < 0 || b > 100 || c < 0 || c > 100)
        throw std::invalid_argument("scores must be 0..100");
}
double Student::average() const { return (a_ + b_ + c_) / 3.0; }

// ---- main.cpp ----
int main() {
    try {
        Student ok("Ada", 70, 80, 90);
        std::cout << "Ada average = " << ok.average() << "\n";
        Student bad("Bola", 70, 101, 90);          // throws
        std::cout << "not reached " << bad.average() << "\n";
    } catch (const std::invalid_argument& e) {
        std::cout << "Rejected: " << e.what() << "\n";
    }
}
'''
MAINS = {
    (3, 2): '''
#include <iostream>
int main() {
    std::cout << "power(2,10) = " << power(2, 10) << "\\n";
    std::cout << "power(3,13) = " << power(3, 13) << "\\n";
    std::cout << "power(7,0)  = " << power(7, 0) << "\\n";
}
''',
    (3, 3): '''
#include <iostream>
int main() {
    for (int n : {0, 1, 2, 5, 10, 30}) std::cout << "ways(" << n << ") = " << ways(n) << "\\n";
}
''',
    (3, 4): '''
#include <iostream>
int main() {
    std::cout << "Perfect numbers below 10000:";
    for (int n = 2; n < 10000; ++n) if (isPerfect(n)) std::cout << ' ' << n;
    std::cout << "\\n";
    std::cout << "255 in binary = " << toBase(255, 2) << ", octal = " << toBase(255, 8)
              << ", hex = " << toBase(255, 16) << "\\n";
    std::cout << "2026 in base 16 = " << toBase(2026, 16) << "\\n";
}
''',
}
sol = {int(k): v for k, v in app["solutions"].items()}
ans = {int(k): v for k, v in app["answers"].items()}
for c, lst in sol.items():
    for s in lst:
        key = (c, s["n"])
        if key == (2, 4):
            s["runnable"] = STUDENT_DEMO
        elif key in MAINS:
            pre = "" if "#include <iostream>" in s["code"] else "#include <iostream>\n"
            s["runnable"] = pre + s["code"] + "\n" + MAINS[key]
        elif "int main" in s["code"]:
            s["runnable"] = s["code"]
        else:
            s["runnable"] = ""

# ---------------------------------------------------------------- level register
reg = app["register"]


def short_level(l):
    if l == "Undergraduate core":
        return "UG Core"
    if l.startswith("Advanced undergraduate"):
        return "Adv UG + PG ext"
    return "UG + PG ext"


def first_sentence(t, n=78):
    t = re.sub(r"\s+", " ", t).strip()
    s = re.split(r"(?<=[.?!:])\s", t)[0]
    if len(s) > n:
        s = s[:n].rsplit(" ", 1)[0] + "…"
    return s.rstrip(".:")


problems = []
for c in book:
    for s in c["sections"]:
        for p in s["problems"]:
            title = p["tag"].strip()[:1].upper() + p["tag"].strip()[1:] if p["tag"] else first_sentence(p["statement"])
            lvl_full = reg.get(p["id"], {}).get("level", "Undergraduate core")
            problems.append({
                "id": p["id"], "chapter": c["num"], "section": s["id"], "section_title": s["title"], "title": title,
                "statement": p["statement"], "solution": p["solution"], "blocks": p["code"], "analysis": p["analysis"],
                "level": short_level(lvl_full), "level_full": lvl_full})

chapters = []
for c in book:
    chapters.append({"num": c["num"], "title": c["title"], "intro": c["intro"], "review": c["review"],
                     "sections": [{"id": s["id"], "title": s["title"], "concept": s["concept"], "tutorials": s["tutorials"]}
                                  for s in c["sections"]]})

# ---------------------------------------------------------------- review / practice merge (chapters 1-3)
review = {}
for c in book:
    if not c["review"]:
        continue
    n = c["num"]
    rv = c["review"]
    qs = []
    for i, q in enumerate(rv["questions"]):
        a = ans.get(n, [])[i] if i < len(ans.get(n, [])) else None
        qs.append({"q": q, "title": a["title"] if a else "", "answer": " ".join(a["text"]) if a else ""})
    ex = []
    for i, e in enumerate(rv["exercises"]):
        s = sol.get(n, [])[i] if i < len(sol.get(n, [])) else None
        ex.append({"text": e, "title": s["title"] if s else "", "explanation": " ".join(s["text"]) if s else "",
                   "code": s["code"] if s else "", "runnable": s["runnable"] if s else "", "analysis": s["analysis"] if s else ""})
    review[n] = {"summary": rv["summary"], "questions": qs, "exercises": ex}

# ---------------------------------------------------------------- lab presets
for L in lab["labs"]:
    for e in L["expected"]:
        m = re.search(r"inputs (\S+) and (\S+)", e["label"])
        e["stdin"] = f"{m.group(1)}\n{m.group(2)}\n" if m else ""
    L["chapter"] = int(re.search(r"Chapter (\d+)", L["meta"].get("Chapter link", "Chapter 1")).group(1))

data = {"problems": problems, "chapters": chapters, "review": review, "labs": lab, "notes": notes, "outline": outline,
        "classification": app["classification"], "recommendations": app["recommendations"], "app_intro": app["intro"]}
json.dump(data, open(OUT + "/data/content.json", "w"), ensure_ascii=False)
print("problems", len(problems), "| review chapters", list(review), "| labs", len(lab["labs"]),
      "| figures", len(os.listdir(OUT + "/assets/figures")))
print(collections.Counter(p["level"] for p in problems))
print({c: [bool(s["runnable"]) for s in l] for c, l in sol.items()})
