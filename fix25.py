# fix25: إصلاح تعديل الملف من شاشة «ملفي»
# المشكلة: أزرار التعديل e_* لا تضع وضع التعديل tmp[uid]["edit"]،
#   فتعديل أي حقل يكمل التسجيل كله من جديد، وتعديل الصورة
#   (أو «مزامنة صورتي») يستدعي finish() فيمسح الاسم والعمر والبلد والنبذة.
# الإصلاح: (1) زر e_* يضع وضع التعديل. (2) «مزامنة صورتي» تحفظ الصورة فقط في وضع التعديل.
# التشغيل: cd ~/dating && python fix25.py
import pathlib, shutil, subprocess, sys

P = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path.home() / "dating" / "bot.py"
src = P.read_text(encoding="utf-8")

if 'f = d[2:]\n        tmp[uid] = {"edit": True}' in src:
    print("⏭️ fix25 مطبّق مسبقاً، لا تغيير.")
    sys.exit(0)

EDITS = [
    ("أزرار التعديل تضع وضع التعديل",
     '    elif d.startswith("e_"):\n'
     '        f = d[2:]\n'
     '        if f == "photo":',
     '    elif d.startswith("e_"):\n'
     '        f = d[2:]\n'
     '        tmp[uid] = {"edit": True}\n'
     '        if f == "photo":'),
    ("«مزامنة صورتي» تحترم وضع التعديل",
     '            tmp.setdefault(uid, {})["photo"] = ph.photos[0][-1].file_id\n'
     '            return finish(uid)',
     '            tmp.setdefault(uid, {})["photo"] = ph.photos[0][-1].file_id\n'
     '            if tmp[uid].get("edit"):\n'
     '                save_field(uid, "photo", tmp[uid]["photo"])\n'
     '                return done_edit(uid)\n'
     '            return finish(uid)'),
]

for name, old, new in EDITS:
    n = src.count(old)
    if n != 1:
        print(f"❌ {name}: النص موجود {n} مرة والمتوقع 1. توقفت بلا كتابة.")
        sys.exit(1)

for name, old, new in EDITS:
    src = src.replace(old, new)
    print(f"✅ {name}")

BAK = P.with_name("bot.py.bak25")
shutil.copy(P, BAK)
P.write_text(src, encoding="utf-8")
r = subprocess.run([sys.executable, "-m", "py_compile", str(P)], capture_output=True, text=True)
if r.returncode:
    shutil.copy(BAK, P)
    print("❌ خطأ في الترجمة، أعدت bot.py كما كان:\n" + r.stderr)
    sys.exit(1)
print(f"✅ py_compile سليم. النسخة القديمة محفوظة في {BAK.name}")
