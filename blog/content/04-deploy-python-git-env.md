---
title: ติดตั้ง Python, ดึงโค้ดด้วย Git และตั้งค่า .env
slug: deploy-3-python-git-env
category: deployment
series: คู่มือ Deploy Django ด้วย Apache2 + mod_wsgi
order: 3
excerpt: ติดตั้ง Python กับ virtualenv, git clone โปรเจกต์, ติดตั้งแพ็กเกจ และตั้งค่าความลับทั้งหมดใน .env
---
## 4. ติดตั้ง Git, Python และ Virtual Environment

```bash
sudo apt update
sudo apt install -y git python3 python3-pip python3-venv sqlite3
```

ตรวจว่าติดตั้งแล้ว:

```bash
git --version        # ควรเป็น git version 2.x
python3 --version    # ต้องเป็น 3.10 ขึ้นไป
```

ตั้งชื่อและอีเมลให้ Git (ใช้ตอน commit บนเซิร์ฟเวอร์ ตั้งครั้งเดียว):

```bash
git config --global user.name "<ชื่อบัญชี GitHub>"
git config --global user.email "<อีเมลที่ผูกกับ GitHub>"
```

> ถ้าไม่อยากให้อีเมลจริงปรากฏใน commit ให้ใช้อีเมล noreply ของ GitHub แทน
> (Settings → Emails → Keep my email addresses private)

สร้าง Virtual Environment:

```bash
cd ~
python3 -m venv venv
```

## 5. ดึงโปรเจกต์ลงเซิร์ฟเวอร์ด้วย Git Clone

```bash
cd ~
git clone <URL ของ git repo> test-ai-deployment
```

ถ้า repo เป็น **private** แนะนำให้ใช้ SSH key:

```bash
ssh-keygen -t ed25519 -C "test-ai-deployment-server"
cat ~/.ssh/id_ed25519.pub     # นำไปใส่ GitHub → Settings → SSH and GPG keys
git clone git@github.com:<ชื่อบัญชี>/<ชื่อ repo>.git test-ai-deployment
```

**โครงสร้างไฟล์บนเซิร์ฟเวอร์หลัง clone:**

```bash
/home/test-ai-deployment/
    venv/
    test-ai-deployment/
        manage.py
        requirements.txt
        .env.example
        config/             # settings/ (base, dev, prod), urls.py, wsgi.py
        blog/               # models, views, admin, templates, คำสั่ง seed_ai_posts
        templates/          # base.html, index.html, partials/
        static/             # css/style.css, js/, img/
        media/              # thumbnail บทความ + รูปที่อัปโหลดผ่าน Summernote — สร้างเองถ้ายังไม่มี
```

> Tailwind CSS โหลดผ่าน CDN ใน `templates/base.html` จึง **ไม่ต้องติดตั้ง Node.js / npm** บนเซิร์ฟเวอร์

ตั้งเจ้าของไฟล์:

```bash
sudo chown -R test-ai-deployment:test-ai-deployment /home/test-ai-deployment/test-ai-deployment
```

## 6. ติดตั้ง Dependencies

```bash
source ~/venv/bin/activate
pip install --upgrade pip
pip install -r /home/test-ai-deployment/test-ai-deployment/requirements.txt
```

## 7. ตั้งค่า Django (`.env`)

ค่าตั้งทั้งหมดอ่านจากไฟล์ `.env` ที่ `config/settings/base.py` โหลดเอง ไม่ต้องแก้ในโค้ด:

```bash
cd ~/test-ai-deployment
cp .env.example .env
~/venv/bin/python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
nano .env                 # ใส่ค่าจริง
chmod 600 .env            # อ่านได้เฉพาะเจ้าของ
```

ค่าที่ **ต้อง** ตั้ง:

| ตัวแปร             | ตั้งเป็น                                                              |
| ------------------------ | ----------------------------------------------------------------------------- |
| `DJANGO_SECRET_KEY`    | คีย์ใหม่จากคำสั่งด้านบน                                |
| `DJANGO_DEBUG`         | `false`                                                                     |
| `DJANGO_ALLOWED_HOSTS` | `test-ai-deployment.com,www.test-ai-deployment.com,159.65.xxx.xxx` (ห้ามใส่ `*`) |

ไฟล์ `.env` ที่ได้ (ส่วนสำคัญ):

```ini
DJANGO_SECRET_KEY=<คีย์ที่สร้างจากคำสั่งด้านบน>
DJANGO_DEBUG=false
DJANGO_ALLOWED_HOSTS=test-ai-deployment.com,www.test-ai-deployment.com,159.65.xxx.xxx
DJANGO_CSRF_TRUSTED_ORIGINS=https://test-ai-deployment.com,https://www.test-ai-deployment.com

# เว้นว่าง = ใช้ SQLite (db.sqlite3)
POSTGRES_DB=
```

> `POSTGRES_DB` ต้องเว้นว่างไว้ Django จึงจะใช้ SQLite

`STATIC_ROOT` (`staticfiles/`) และ `MEDIA_ROOT` (`media/`) ตั้งไว้ใน `config/settings/base.py` แล้ว ไม่ต้องแก้อะไร

### ให้ `manage.py` ใช้ค่า production เสมอ (สำคัญ)

`manage.py` ใช้ `config.settings.dev` เป็นค่าเริ่มต้น (DEBUG=True) ส่วน Apache ใช้ `config.settings.prod` ผ่าน `config/wsgi.py`
บนเซิร์ฟเวอร์ต้องให้ทุกคำสั่ง `manage.py` ใช้ `prod` ด้วย — โดยเฉพาะ `collectstatic`
ถ้ารันด้วย `dev` จะไม่มีไฟล์ manifest แล้วทุกหน้าจะขึ้น **500 Server Error**

```bash
echo 'export DJANGO_SETTINGS_MODULE=config.settings.prod' >> ~/.bashrc
source ~/.bashrc
echo $DJANGO_SETTINGS_MODULE      # ต้องได้ config.settings.prod
```
