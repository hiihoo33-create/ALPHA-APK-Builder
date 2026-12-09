حزمة Backend لمشروع ALPHA APK Builder

محتويات الحزمة:
- app.py: خادم Flask يستقبل ZIP ويرفعه إلى مستودع GitHub ثم يشغّل workflow.
- requirements.txt: المكتبات المطلوبة.
- .python-version: يحدد Python 3.12.
- render.yaml: إعدادات خدمة Render.

مهم قبل النشر:
1) فك ضغط هذه الحزمة، وانسخ الملفات الموجودة داخلها إلى جذر مستودع:
   hiihoo33-create/ALPHA-APK-Builder
   وافق على دمج الملفات عند الطلب.
2) لا تحذف ملف ZIP الأصلي ولا مجلد .github/workflows.
3) تأكد أن workflow الحالي اسمه .github/workflows/blank.yml ويستخرج:
   ALPHA_APK_Builder_v2_Full_Package(1).zip
   من جذر المستودع. هذا الخادم يحدّث هذا الملف بالاسم نفسه ثم يشغّل workflow.
4) في Render Environment Variables أضف:
   GITHUB_TOKEN = GitHub fine-grained token بصلاحيات Contents: Read and write
                  و Actions: Read and write للمستودع المحدد.
   API_KEY = كلمة عشوائية طويلة تنشئها أنت وتحتفظ بها سراً.
   لا تضع أي token أو API key داخل التطبيق أو في GitHub أو في المحادثة.
5) Build Command: pip install -r requirements.txt
   Start Command: gunicorn app:app
6) بعد نجاح النشر، افحص:
   https://YOUR-RENDER-SERVICE.onrender.com/health

واجهة البناء:
POST /api/build
Header: X-API-Key: القيمة التي وضعتها في API_KEY
Body: multipart/form-data، حقل الملف اسمه project
والملف يجب أن يكون ZIP.

ملاحظات:
- حد الرفع الحالي 40 MB.
- هذا الخادم يرفع ZIP ويبدأ GitHub Actions؛ لا يعرض تقدم البناء الحي.
- GitHub token الذي سبق إدخاله أو مشاركته يجب إلغاؤه وإنشاء واحد جديد.
- لا تضغط Deploy قبل إضافة الملفات إلى GitHub.
