# বাংলা: Portfolio CMS Local Test Checklist

কাজ করার জায়গা: `E:\asjad_portfolio`

## সুরক্ষিত Upgrade

1. VS Code terminal-এ `Ctrl+C` দিয়ে Django বন্ধ করো।
2. PowerShell-এ **প্রথমে backup**:
   `Copy-Item -Path "E:\asjad_portfolio" -Destination "E:\asjad_portfolio_before_cms_v2" -Recurse`
3. নতুন ZIP-এর **ভেতরের ফাইলগুলো** `E:\asjad_portfolio`-তে extract করো, existing code ফাইলগুলো replace করো। `db.sqlite3`, `media` ও `core\migrations` মুছবে না।
4. Command:

   ```powershell
   cd "E:\asjad_portfolio"
   .\myenv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   python manage.py makemigrations core
   python manage.py migrate
   python manage.py seed_content
   python manage.py check
   python manage.py test
   python manage.py runserver
   ```

## Admin Test

- [ ] Login: `http://127.0.0.1:8000/admin/`
- [ ] Site settings → Hero text change → Home-এ change visible
- [ ] Skill groups → নতুন card Add/Edit/Delete
- [ ] Projects → পুরোনো projects আছে, নতুন project add/edit/unpublish
- [ ] Pages → নতুন `photography` Page → image/text/heading blocks → publish → Explore menu
- [ ] Pages → draft করলে public page 404
- [ ] Blog posts → add, edit, publish, search
- [ ] Coding solutions → code + explanation প্রকাশ, `<script>` escaped হয়
- [ ] Travel entries → gallery-তে photos দেখা যায়
- [ ] Achievements → PDF/image দেখতে পাওয়া যায়
- [ ] Contact messages → public form submit হলে Admin-এ save হয়
- [ ] Phone width-এ menu, layouts, theme toggle কাজ করে

## Backup / Deploy

- [ ] `python scripts\backup_local.py` চালিয়ে private backup ZIP তৈরি করো।
- [ ] Test পাস না করলে live করবে না।
- [ ] Live করার আগে HTTPS, production hosting, persistent storage, PostgreSQL, spam protection ও deployment checks লাগবে।
