# ASJAD / DEV — নতুন Portfolio CMS চালুর নির্দেশনা

**এই ZIP একটি নতুন Django project; পুরোনো `E:\asjad_portfolio` বা GitHub branch delete করবে না।**

## Windows 11 + VS Code PowerShell

1. ZIP extract করো `E:\asjad_portfolio_new` folder-এ। Folder-এর ভেতর `manage.py` থাকতে হবে (nested duplicate folder নয়)।
2. VS Code দিয়ে নতুন folder-টি খোলো এবং Terminal চালু করো।
3. নিচের commands একে একে চালাও:

```powershell
cd "E:\asjad_portfolio_new"
py -m venv myenv
.\myenv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python manage.py makemigrations core
python manage.py migrate
python manage.py seed_portfolio
python manage.py createsuperuser
python manage.py check
python manage.py test
python manage.py runserver
```

PowerShell execution policy block করলে এই Terminal-এ শুধু একবার চালাও:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\myenv\Scripts\Activate.ps1
```

## Browser Links

- Public Portfolio: http://127.0.0.1:8000/
- **Option D Visual Admin Dashboard:** http://127.0.0.1:8000/studio/
- Full Django Admin CRUD: http://127.0.0.1:8000/admin/
- Automatic CV Preview: http://127.0.0.1:8000/cv/
- Photo CV Preview: http://127.0.0.1:8000/cv/photo/
- ATS PDF: http://127.0.0.1:8000/cv/ats/download/
- Photo PDF: http://127.0.0.1:8000/cv/photo/download/

**Login:** `createsuperuser` দিয়ে যে username/password তৈরি করবে, সেটি দিয়ে `/admin/` অথবা `/studio/`-তে Login করো।

## ছবি ও Content

- Profile/Photo: `Admin → Site settings` → Photo upload/replace/remove.
- User-facing ছোট words, links এবং button labels: `Admin → Content texts`.
- Hero/About/Projects/Skills/Experience/Custom Sections: `Admin → Home sections` এবং Inline Section Items.
- New pages: `Admin → Pages` → Blocks তৈরি করো → Publish + Show in Navigation.
- Menu: `Admin → Navigation links` → Add/Edit/Delete/Order/CTA.
- Colors, Fonts, Background Image, Button Shape, Layout: `/studio/` → Save Draft → Preview → Publish; চাইলে Rollback.
- CV: `Admin → CV settings`; Skills/Experience/Education/Projects-এর `Include in CV` checkbox; CV View/Download live database থেকে হয়.

**Important:** Homepage Preview-তে unpublished sections দেখা যাবে শুধুমাত্র logged-in Staff-এর জন্য। Content-এর full rollback এখনো নেই; Theme-এর জন্য rollback আছে। Production deployment, email delivery ও rate limiting আলাদা milestone।

**Photo note:** নতুন Project-এ তোমার আসল ছবি দেওয়া নেই। তুমি Admin থেকে Upload না করা পর্যন্ত stylized placeholder থাকবে।

**Data note:** `seed_portfolio` verified starter details যোগ করে, কিন্তু পুরোনো SQLite database বা media files automatic transfer করে না; নতুন project আলাদা database ব্যবহার করে।

**যদি কোনো Error আসে:** Error-এর সম্পূর্ণ Terminal output পাঠাও। আমরা আগের মতো One Step → Verify → Next Step পদ্ধতিতে ঠিক করব।
