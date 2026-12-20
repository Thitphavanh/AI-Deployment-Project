---
title: คู่มือ Deploy Django ด้วย Apache2 + mod_wsgi: ภาพรวม
slug: deploy-django-apache-guide
category: deployment
series: คู่มือ Deploy Django ด้วย Apache2 + mod_wsgi
order: 0
featured: true
excerpt: พาทำตั้งแต่เซิร์ฟเวอร์เปล่า จนเว็บ Django เปิดได้จาก IP และโดเมนพร้อม SSL แบ่งเป็น 7 ตอน
---
เอกสารนี้พาทำตั้งแต่เซิร์ฟเวอร์เปล่า จนเปิดใช้งานที่ `http://159.65.xxx.xxx/` ได้
โดยใช้ **Apache2 + mod_wsgi** และฐานข้อมูล **SQLite** (ไฟล์ `db.sqlite3` ในโฟลเดอร์โปรเจกต์ ไม่ต้องติดตั้งเซิร์ฟเวอร์ฐานข้อมูลเพิ่ม)
เข้าใช้งานผ่าน **IP** ก่อน จากนั้นผูกโดเมน **test-ai-deployment.com** และติด SSL ในข้อ 14

**ข้อมูลหลักที่ใช้ในคู่มือนี้**

| รายการ                      | ค่า                                                                                                 |
| --------------------------------- | ------------------------------------------------------------------------------------------------------ |
| IP ของเซิร์ฟเวอร์   | `159.65.xxx.xxx`                                                                                     |
| โดเมน                        | `test-ai-deployment.com` (ข้อ 14) — ก่อนผูกโดเมนเข้าผ่าน `http://159.65.xxx.xxx/` |
| ชื่อเครื่อง (hostname) | `test-ai-deployment`                                                                                        |
| ผู้ใช้ที่รันระบบ  | `test-ai-deployment`                                                                                        |
| ที่เก็บโค้ด            | `/home/test-ai-deployment/test-ai-deployment`                                                                      |
| virtualenv                        | `/home/test-ai-deployment/venv`                                                                             |
| ไฟล์ settings                 | `config/settings/prod.py` (อ่านค่าจาก `.env`)                                            |
| ไฟล์ WSGI                     | `config/wsgi.py`                                                                                     |
| ฐานข้อมูล                | SQLite — `/home/test-ai-deployment/test-ai-deployment/db.sqlite3` (สร้างเองตอน migrate ในข้อ 8) |
| Git repo                          | `<URL ของ git repo>` (ใส่ URL จริงของโปรเจกต์)                                  |

> **แนะนำ Ubuntu 24.04 ขึ้นไป** (Python 3.12) — Django 5.2 ต้องใช้ Python 3.10 ขึ้นไป
> และ `libapache2-mod-wsgi-py3` ของ apt ถูก build มากับ python3 ของระบบ
> venv จึงต้องเป็น Python รุ่นเดียวกับ `python3` ของระบบ ไม่อย่างนั้น Apache จะขึ้น error ตอนโหลด

## อ่านตามลำดับนี้

| ตอน | เนื้อหา | ข้อในคู่มือ |
| --- | --- | --- |
| 1 | ใส่ SSH Key และเข้าเซิร์ฟเวอร์จาก Windows / Mac | ข้อ 0 |
| 2 | ตั้งค่า Ubuntu, สร้างผู้ใช้ และเปิด Firewall | ข้อ 1–3 |
| 3 | ติดตั้ง Python, ดึงโค้ดด้วย Git และตั้งค่า `.env` | ข้อ 4–7 |
| 4 | Migrate, Static และทดสอบด้วย runserver | ข้อ 8 |
| 5 | ติดตั้ง Apache2 + mod_wsgi และเปิดเว็บจริง | ข้อ 9–11 |
| 6 | อัปเดตโค้ดด้วย git pull และสำรองข้อมูลอัตโนมัติ | ข้อ 12–13 |
| 7 | ผูกโดเมนและติด SSL ฟรีด้วย Let's Encrypt | ข้อ 14 |

ในแต่ละตอนจะอ้างถึง "ข้อ" ตามเลขในตารางนี้ เช่น "ตั้ง `.env` ในข้อ 7" คือตอนที่ 3

> ต้นแบบโปรเจกต์ที่ใช้ในคู่มือนี้คือเว็บที่คุณกำลังอ่านอยู่ — Django 5.2, SQLite, Tailwind ผ่าน CDN และ Summernote
