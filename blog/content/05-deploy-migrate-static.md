---
title: Migrate, Static และทดสอบด้วย runserver
slug: deploy-4-migrate-static
category: deployment
series: คู่มือ Deploy Django ด้วย Apache2 + mod_wsgi
order: 4
excerpt: สร้างตารางฐานข้อมูล รวมไฟล์ static สร้าง superuser แล้วทดสอบเว็บก่อนขึ้น Apache พร้อมวิธีแก้ปัญหาที่เจอบ่อย
---
## 8. Migrate, Static และข้อมูลตั้งต้น

```bash
source ~/venv/bin/activate
cd ~/test-ai-deployment
mkdir -p media

python manage.py check
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
```

ใส่บทความตัวอย่าง (ไม่บังคับ):

```bash
python manage.py seed_ai_posts --count 12 --author <username ที่สร้างไว้>
```

ใส่บทความคู่มือ (ชุด Deploy และ SSH จาก Windows จากไฟล์ใน `blog/content/`):

```bash
python manage.py load_guides --author <username ที่สร้างไว้>
```

> แก้ไฟล์ `.md` แล้วอยากให้เว็บอัปเดตตาม ให้ `git pull` แล้วรัน `load_guides --update`

ตรวจความพร้อมก่อนเปิดใช้จริง:

```bash
python manage.py check --deploy
```

> ถ้าขึ้น `security.W018 ... DEBUG set to True` แปลว่ายังใช้ `dev` อยู่ — กลับไปตั้ง `DJANGO_SETTINGS_MODULE` ในข้อ 7
> ก่อนติด SSL จะเหลือคำเตือน `W004` (HSTS), `W008` (SSL redirect), `W012` และ `W016` (cookie แบบ secure) — เป็นเรื่องปกติ จะปิดได้ในข้อ 14.6

ทดสอบรันเซิร์ฟเวอร์:

```bash
python manage.py runserver 0.0.0.0:8000
```

*(เปิดดูผ่านเบราว์เซอร์ที่ `http://159.65.xxx.xxx:8000/` แล้วกด `Ctrl+C` เพื่อปิด —
ตอนนี้ไฟล์ใน `/static/` จะยังไม่ขึ้นเพราะ `DEBUG=False` จะใช้ได้เมื่อเสิร์ฟผ่าน Apache ในข้อ 9)*

### ปัญหาที่เจอบ่อยตอนทดสอบด้วย runserver

| อาการ | สาเหตุ / วิธีแก้ |
| --- | --- |
| หน้าเว็บขึ้น **Bad Request (400)** | IP หรือโดเมนที่พิมพ์ในเบราว์เซอร์ไม่อยู่ใน `DJANGO_ALLOWED_HOSTS` — เช็กว่าพิมพ์ IP ครบ 4 ชุด แล้วรีสตาร์ต runserver |
| log ขึ้น `Not Found: /static/...` | ปกติ — `runserver` ไม่เสิร์ฟไฟล์ static เมื่อ `DEBUG=false` จะขึ้นเมื่อใช้ Apache ในข้อ 9 |
| `You have 1 unapplied migration(s)` | รัน `python manage.py migrate` อีกครั้ง |
| มีโฟลเดอร์แปลกชื่อ `''$'\033''[200~'` | เกิดจากวางคำสั่งตอน shell ยังไม่พร้อม ลบด้วย `rm -rf -- ''$'\033''[200~'` (ดูข้างในก่อนลบ) |
