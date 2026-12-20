# fix26: إصلاح انهيار المستخدم القديم الذي له اسم بلا جنس
# المشكلة: /start يفرّغ tmp ثم يسأل عن الجنس، فعند ضغط «ولد/بنت»
#   يحدث KeyError في tmp[uid]["gender"] ولا يحدث شيء للمستخدم.
# الإصلاح: سؤال الجنس هنا يكون في وضع التعديل، فيُحفظ الجنس فقط ويُفتح الملف.
# التشغيل: cd ~/dating && python fix26.py
import pathlib, shutil, subprocess, sys

P = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path.home() / "dating" / "bot.py"
src = P.read_text(encoding="utf-8")

if 'tmp[uid] = {"edit": True}\n            return ask_gender(uid)' in src:
    print("⏭️ fix26 مطبّق مسبقاً، لا تغيير.")
    sys.exit(0)

EDITS = [
    ("سؤال الجنس عند /start يحفظ الجنس فقط",
     '        if not u["gender"]:\n'
     '            return ask_gender(uid)',
     '        if not u["gender"]:\n'
     '            tmp[uid] = {"edit": True}\n'
     '            return ask_gender(uid)'),
]

for name, old, new in EDITS:
    n = src.count(old)
    if n != 1:
        print(f"❌ {name}: النص موجود {n} مرة والمتوقع 1. توقفت بلا كتابة.")
        sys.exit(1)

for name, old, new in EDITS:
    src = src.replace(old, new)
    print(f"✅ {name}")

BAK = P.with_name("bot.py.bak26")
shutil.copy(P, BAK)
P.write_text(src, encoding="utf-8")
r = subprocess.run([sys.executable, "-m", "py_compile", str(P)], capture_output=True, text=True)
if r.returncode:
    shutil.copy(BAK, P)
    print("❌ خطأ في الترجمة، أعدت bot.py كما كان:\n" + r.stderr)
    sys.exit(1)
print(f"✅ py_compile سليم. النسخة القديمة محفوظة في {BAK.name}")
