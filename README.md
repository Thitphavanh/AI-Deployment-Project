# AI Deployment

เว็บบทความภาษาไทยเรื่องการนำ AI และเว็บ Django ขึ้นเซิร์ฟเวอร์จริง
สร้างด้วย **Django 5.2** · **SQLite** (เปลี่ยนเป็น PostgreSQL ได้ผ่าน `.env`) · **Tailwind CSS ผ่าน CDN** · **Summernote** สำหรับเขียนบทความในหน้า admin

Developed by [Uncle Engineer](https://uncle-engineer.com/)

---

## เริ่มใช้งานบนเครื่อง Windows

ต้องมี **Python 3.10 ขึ้นไป** และ **Git for Windows** — คำสั่งด้านล่างใช้ใน **PowerShell** (Git Bash ดูหมายเหตุใต้ตาราง)

```powershell
cd D:\AI-Deployment-Project

# 1 สร้างและเปิด virtual environment
python -m venv .venv
.venv\Scripts\activate

# 2 ติดตั้งแพ็กเกจ
pip install -r requirements.txt

# 3 สร้างไฟล์ .env (ตอนพัฒนาใช้ค่าเริ่มต้นได้เลย = SQLite)
copy .env.example .env

# 4 สร้างฐานข้อมูล ผู้ดูแล และบทความตัวอย่าง
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_ai_posts --count 12
python manage.py load_guides          # บทความคู่มือจาก blog/content/*.md

# 5 รันเว็บ
python manage.py runserver
```

เปิด <http://127.0.0.1:8000/> และหลังบ้าน <http://127.0.0.1:8000/admin/>

| Git Bash ใช้แทน | |
| --- | --- |
| `source .venv/Scripts/activate` | แทน `.venv\Scripts\activate` |
| `cp .env.example .env` | แทน `copy .env.example .env` |

> PowerShell ขึ้น error เรื่อง `running scripts is disabled` ตอน activate ให้รันครั้งเดียว:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

รันเทสต์:

```powershell
python manage.py test blog
```

---

## Push ขึ้น GitHub ครั้งแรก

1. สร้าง repo ว่างบน GitHub (ไม่ต้องติ๊ก README / .gitignore เพราะมีในโปรเจกต์แล้ว)
2. ในโฟลเดอร์โปรเจกต์:

```bash
git init
git add .
git commit -m "Initial commit: AI Deployment Django project"
git branch -M main
git remote add origin https://github.com/<ชื่อบัญชี>/<ชื่อ repo>.git
git push -u origin main
```

ก่อน push ให้เช็กว่า `git status` **ไม่มี** `.env`, `db.sqlite3`, `media/` และ `.venv/` (ถูกกันไว้ใน `.gitignore` แล้ว)

---

## โครงสร้างโปรเจกต์

```text
AI-Deployment-Project/
├── manage.py               # ค่าเริ่มต้นใช้ config.settings.dev
├── requirements.txt
├── .env.example            # ต้นแบบไฟล์ .env (ไฟล์ .env จริงไม่ขึ้น GitHub)
├── config/
│   ├── settings/
│   │   ├── base.py         # ค่ากลาง อ่านทุกอย่างจาก .env
│   │   ├── dev.py          # เครื่องเรา: DEBUG=True
│   │   └── prod.py         # เซิร์ฟเวอร์: ManifestStaticFilesStorage + HTTPS ผ่าน .env
│   ├── urls.py
│   └── wsgi.py             # Apache2 + mod_wsgi ใช้ config.settings.prod
├── blog/                   # models, views, admin, templates, คำสั่ง seed_ai_posts / load_guides
│   └── content/            # บทความคู่มือเป็นไฟล์ Markdown (แก้แล้วรัน load_guides --update)
├── templates/              # base.html, index.html, partials/, 404.html, 500.html
├── static/                 # css/style.css, js/main.js, img/logo.svg
├── docs/ai-deployment.md   # คู่มือนำขึ้นเซิร์ฟเวอร์ Apache2 + mod_wsgi
└── media/                  # รูปที่อัปโหลด — สร้างเองตอนรัน (ไม่ขึ้น GitHub)
```

| URL | หน้า |
| --- | --- |
| `/` | หน้าแรก: บทความแนะนำ บทความล่าสุด หมวดหมู่ |
| `/blog/` | บทความทั้งหมด ค้นหา `?q=` กรองหมวด `?category=` แบ่งหน้า |
| `/blog/<slug>/` | อ่านบทความ (ฉบับร่างเห็นเฉพาะทีมงาน) บทความที่อยู่ในชุดมีกล่อง "ในชุดนี้" และปุ่มตอนก่อน/ถัดไป |
| `/admin/` | หลังบ้าน เขียนบทความด้วย Summernote |

---

## นำขึ้นเซิร์ฟเวอร์

ทำตามคู่มือ [`docs/ai-deployment.md`](docs/ai-deployment.md) ตั้งแต่ใส่ SSH Key ไปจนถึงติด SSL

## สิ่งที่ต้องทำเพิ่มก่อนขึ้น production

- [ ] ตั้ง `DJANGO_SECRET_KEY` ใหม่ใน `.env` บนเซิร์ฟเวอร์ (prod จะไม่ยอมรันถ้ายังเป็นค่าตัวอย่าง)
- [ ] `DJANGO_DEBUG=false` และ `DJANGO_ALLOWED_HOSTS` เป็นโดเมนและ IP จริง (ห้ามใส่ `*`)
- [ ] ใช้ SQLite: เว้น `POSTGRES_DB` ว่างใน `.env` แล้ว `chmod 600 .env db.sqlite3`
- [ ] ตั้ง `DJANGO_SETTINGS_MODULE=config.settings.prod` ให้ทุกคำสั่ง `manage.py` แล้วรัน `collectstatic`
- [ ] หลังติด SSL: `DJANGO_SECURE_COOKIES=true`, `DJANGO_SECURE_SSL_REDIRECT=true`, `DJANGO_HSTS_SECONDS=3600`
      และ `DJANGO_CSRF_TRUSTED_ORIGINS=https://<โดเมน>,https://www.<โดเมน>`
- [ ] `python manage.py check --deploy` เหลือแค่ `W005` และ `W021`
- [ ] ตั้ง cron สำรองฐานข้อมูลและโฟลเดอร์ `media/`

## เพิ่มบทความแบบไฟล์ Markdown

วางไฟล์ `.md` ใน `blog/content/` (ชื่อไฟล์ขึ้นต้นด้วยตัวเลขเพื่อเรียงลำดับ) โดยขึ้นต้นด้วย:

```text
---
title: หัวข้อบทความ
slug: url-ภาษาอังกฤษ
category: deployment        # deployment / server / ai / security
series: ชื่อชุดบทความ         # ไม่บังคับ — ตอนต่อกันใส่ชื่อเดียวกัน
order: 1                    # ลำดับในชุด
excerpt: สรุปสั้น
---
```

แล้วรัน `python manage.py load_guides` (บทความที่มีอยู่แล้วจะข้าม ใส่ `--update` เพื่อเขียนทับ)
