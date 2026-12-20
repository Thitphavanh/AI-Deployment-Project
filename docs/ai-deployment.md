# คู่มือนำ test-ai-deployment ขึ้นเซิร์ฟเวอร์ด้วย Apache2 + mod_wsgi

เอกสารนี้พาทำตั้งแต่เซิร์ฟเวอร์เปล่า จนเปิดใช้งานที่ `http://159.65.xxx.xxx/` ได้
โดยใช้ **Apache2 + mod_wsgi** และฐานข้อมูล **PostgreSQL** (อ่านค่าจาก `.env` ใน `config/settings/base.py`)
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
| ฐานข้อมูล                | PostgreSQL — database `test-ai-deployment`, user `test-ai-deployment` (ข้อ 4)                                |
| Git repo                          | `<URL ของ git repo>` (ใส่ URL จริงของโปรเจกต์)                                  |

> **แนะนำ Ubuntu 24.04 ขึ้นไป** (Python 3.12) — Django 5.2 ต้องใช้ Python 3.10 ขึ้นไป
> และ `libapache2-mod-wsgi-py3` ของ apt ถูก build มากับ python3 ของระบบ
> venv จึงต้องเป็น Python รุ่นเดียวกับ `python3` ของระบบ ไม่อย่างนั้น Apache จะขึ้น error ตอนโหลด

---

## 0. ใส่ SSH Key และเข้าเซิร์ฟเวอร์จากเครื่องเรา

ใช้ SSH Key แทนรหัสผ่าน บน Windows ใช้ **Git Bash** หรือ **PowerShell** ก็ได้ (Windows 10/11 มีคำสั่ง `ssh` และ `ssh-keygen` อยู่แล้ว ไม่ต้องลง PuTTY)

**0.0 สร้าง Key** (ทำครั้งเดียว — ถาม passphrase ให้กด `Enter` สองครั้งเพื่อข้าม หรือตั้งรหัสก็ได้)

Git Bash:

```bash
mkdir -p ~/.ssh/test-ai-deployment
ssh-keygen -t rsa -b 4096 -C "test-ai-deployment" -f ~/.ssh/test-ai-deployment/id_rsa
cat ~/.ssh/test-ai-deployment/id_rsa.pub
```

PowerShell:

```powershell
mkdir $HOME\.ssh\test-ai-deployment -Force
ssh-keygen -t rsa -b 4096 -C "test-ai-deployment" -f $HOME\.ssh\test-ai-deployment\id_rsa
cat $HOME\.ssh\test-ai-deployment\id_rsa.pub
```

ได้ 2 ไฟล์ใน `C:\Users\<ชื่อเรา>\.ssh\test-ai-deployment\` — `id_rsa` (private key ห้ามส่งให้ใคร) และ `id_rsa.pub` (public key)
ก๊อปข้อความที่ `cat` แสดง (บรรทัดเดียว ขึ้นต้นด้วย `ssh-rsa`) ไว้ใช้ในข้อ 0.1

**0.1 ใส่ Public key ลงเซิร์ฟเวอร์** — เปิด **Web Console** ในหน้า Droplet ของ DigitalOcean แล้ววางคำสั่งนี้
(แทน `ssh-rsa AAAA...` ด้วยข้อความจากข้อ 0.0 ทั้งบรรทัด):

```bash
mkdir -p ~/.ssh && chmod 700 ~/.ssh
echo "ssh-rsa AAAA...ทั้งบรรทัด... test-ai-deployment" >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys
```

> ถ้ายังไม่ได้สร้าง Droplet ใส่ได้ง่ายกว่า: DigitalOcean → **Settings → Security → Add SSH Key** แล้วเลือก key นี้ตอนสร้าง Droplet

**0.2 เข้าเซิร์ฟเวอร์**

Git Bash:

```bash
ssh -i ~/.ssh/test-ai-deployment/id_rsa root@159.65.xxx.xxx
```

PowerShell:

```powershell
ssh -i $HOME\.ssh\test-ai-deployment\id_rsa root@159.65.xxx.xxx
```

**เข้าจาก Mac (Terminal):** (ย้ายไฟล์ `id_rsa` ไปไว้ใน Downloads ของ Mac ก่อน)

```bash
mkdir -p ~/.ssh
mv ~/Downloads/id_rsa ~/.ssh/id_rsa
chmod 600 ~/.ssh/id_rsa
ssh root@159.65.xxx.xxx
```

ครั้งแรกจะถาม `Are you sure you want to continue connecting` ให้พิมพ์ `yes`
ถ้าขึ้น `root@test-ai-deployment:~#` แปลว่าเข้าได้แล้ว

> ถ้าขึ้น `Permission denied (publickey)` ให้เช็กว่า `-i` ชี้ไฟล์ `id_rsa` ถูกที่ และ `authorized_keys` บนเซิร์ฟเวอร์มี Public key ของเราจริง
> PowerShell ขึ้น `UNPROTECTED PRIVATE KEY FILE!` ให้รัน `icacls $HOME\.ssh\test-ai-deployment\id_rsa /inheritance:r /grant:r "$($env:USERNAME):R"`

**0.3 (ทางเลือก) ติดตั้ง PuTTY และ PuTTYgen** — ถ้าชอบกดในหน้าต่างมากกว่าพิมพ์คำสั่ง

1. ดาวน์โหลดจากเว็บทางการ [https://www.chiark.greenend.org.uk/~sgtatham/putty/latest.html](https://www.chiark.greenend.org.uk/~sgtatham/putty/latest.html)
   (หรือทางลัดของทีม PuTTY [https://putty.software](https://putty.software)) — **อย่าโหลดจาก putty.org** ไม่ใช่เว็บของผู้พัฒนา
2. หัวข้อ **MSI (Windows Installer)** กด **64-bit x86** → ดับเบิลคลิกไฟล์ `.msi` → Next จนจบ
   ได้ทั้ง **PuTTY** และ **PuTTYgen** ในเมนู Start (เครื่อง ARM เลือก **64-bit Arm**)
3. แปลงกุญแจจากข้อ 0.0 ให้ PuTTY ใช้: เปิด **PuTTYgen** → **Load** → เปลี่ยนตัวกรองเป็น **All Files (\*.\*)**
   → เลือก `C:\Users\<ชื่อเรา>\.ssh\test-ai-deployment\id_rsa` → **Save private key** → ตั้งชื่อ `test-ai-deployment.ppk`
4. เปิด **PuTTY** แล้วกรอก:
   - **Session** → Host Name: `root@159.65.xxx.xxx` · Port: `22`
   - **Connection → SSH → Auth → Credentials** → Private key file: เลือก `test-ai-deployment.ppk`
   - กลับมา **Session** → Saved Sessions พิมพ์ `test-ai-deployment` → **Save** → **Open**
5. ครั้งแรกขึ้น **Security Alert** กด **Accept** — ครั้งต่อไปดับเบิลคลิก `test-ai-deployment` ใน Saved Sessions ได้เลย

> PuTTY อ่านได้แค่ไฟล์ `.ppk` ถ้าขึ้น `Unable to use key file` แปลว่าเลือกไฟล์ `id_rsa` ไป ให้ทำข้อ 3 ก่อน

## 1. ตั้งค่าเซิร์ฟเวอร์เบื้องต้น

ล็อกอินเข้าเซิร์ฟเวอร์ด้วย root (ใช้ SSH Key จากข้อ 0):

```bash
ssh root@159.65.xxx.xxx
```

> **Windows:** ใช้คำสั่ง `ssh -i ...` จากข้อ 0.2 แทน

อัปเดตระบบ:

```bash
sudo apt-get update && sudo apt-get upgrade -y
```

ตั้งชื่อเครื่อง (hostname):

```bash
sudo hostnamectl set-hostname test-ai-deployment
hostname
```

แก้ไฟล์ `/etc/hosts`:

```bash
sudo nano /etc/hosts
```

เพิ่มบรรทัดนี้ก่อนบรรทัด `127.0.0.1`:

```text
159.65.xxx.xxx test-ai-deployment
```

*(กด `Ctrl+X` > `Y` > `Enter` เพื่อบันทึก)*

ตั้งเขตเวลาเป็นเวลาไทย (cron สำรองข้อมูลในข้อ 13 จะรันตามเวลานี้):

```bash
sudo timedatectl set-timezone Asia/Bangkok
```

## 2. สร้างผู้ใช้ใหม่

สร้างผู้ใช้ `test-ai-deployment` สำหรับรันโปรเจกต์:

```bash
sudo adduser test-ai-deployment
# ใส่รหัสผ่านและข้อมูลตามขั้นตอน
```

ให้สิทธิ์ sudo:

```bash
sudo adduser test-ai-deployment sudo
```

สลับไปใช้ผู้ใช้ใหม่:

```bash
su - test-ai-deployment
```

## 3. ตั้งค่า Firewall (UFW)

```bash
sudo apt-get install ufw
sudo ufw default allow outgoing
sudo ufw default deny incoming
sudo ufw allow 22           # SSH
sudo ufw allow 8000         # ทดสอบชั่วคราว
sudo ufw allow http         # พอร์ต 80
sudo ufw enable
sudo ufw status
```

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

### ติดตั้ง PostgreSQL และสร้างฐานข้อมูล

```bash
sudo apt install -y postgresql postgresql-client
sudo -u postgres psql <<'SQL'
CREATE USER "test-ai-deployment" WITH PASSWORD 'xxxxxxxxxx';
CREATE DATABASE "test-ai-deployment" OWNER "test-ai-deployment" ENCODING 'UTF8';
ALTER ROLE "test-ai-deployment" SET client_encoding TO 'utf8';
ALTER ROLE "test-ai-deployment" SET timezone TO 'Asia/Bangkok';
SQL
```

> เปลี่ยน `xxxxxxxxxx` เป็นรหัสผ่านที่เดายาก แล้วจดไว้ใส่ `POSTGRES_PASSWORD` ใน `.env` (ข้อ 7)
> สร้างรหัสสุ่มได้ด้วย `openssl rand -base64 24`
> PostgreSQL ฟังแค่ `127.0.0.1` เป็นค่าเริ่มต้น **ไม่ต้องเปิดพอร์ต 5432 ใน UFW**

ตรวจว่าเข้าได้:

```bash
psql -h 127.0.0.1 -U test-ai-deployment -d test-ai-deployment -c "SELECT version();"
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
git clone git@github.com:Thitphavanh/Phenomenal-Chinese-1-Minute-Project.git test-ai-deployment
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
| `POSTGRES_DB`          | `test-ai-deployment`                                                               |
| `POSTGRES_USER`        | `test-ai-deployment`                                                               |
| `POSTGRES_PASSWORD`    | รหัสผ่านที่ตั้งตอนสร้าง user ในข้อ 4              |

ไฟล์ `.env` ที่ได้ (ส่วนสำคัญ):

```ini
DJANGO_SECRET_KEY=<คีย์ที่สร้างจากคำสั่งด้านบน>
DJANGO_DEBUG=false
DJANGO_ALLOWED_HOSTS=test-ai-deployment.com,www.test-ai-deployment.com,159.65.xxx.xxx
DJANGO_CSRF_TRUSTED_ORIGINS=https://test-ai-deployment.com,https://www.test-ai-deployment.com

POSTGRES_DB=test-ai-deployment
POSTGRES_USER=test-ai-deployment
POSTGRES_PASSWORD=<รหัสผ่านจากข้อ 4>
POSTGRES_HOST=127.0.0.1
POSTGRES_PORT=5432
```

> ถ้าเว้น `POSTGRES_DB` ว่างไว้ Django จะกลับไปใช้ SQLite (`db.sqlite3`) — ใช้ตอนพัฒนาในเครื่อง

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

### ย้ายข้อมูลจาก SQLite เดิม (ถ้าเคยรันด้วย SQLite มาก่อน)

ถ้าเซิร์ฟเวอร์ (หรือเครื่องเรา) มีข้อมูลใน `db.sqlite3` อยู่แล้ว ให้ย้ายเข้า PostgreSQL แทนการสร้างใหม่
ทำ **ก่อน** `createsuperuser` ด้านบน (superuser เดิมจะย้ายมาด้วย):

```bash
source ~/venv/bin/activate
cd ~/test-ai-deployment

# 1) ดึงข้อมูลออกจาก SQLite (เว้น POSTGRES_DB ชั่วคราวเพื่อให้ Django อ่าน db.sqlite3)
POSTGRES_DB= python manage.py dumpdata --natural-foreign --natural-primary \
    --exclude contenttypes --exclude auth.permission --exclude admin.logentry \
    --exclude sessions --indent 2 > ~/sqlite-dump.json

# 2) สร้างตารางใน PostgreSQL แล้วโหลดข้อมูลเข้า
python manage.py migrate
python manage.py loaddata ~/sqlite-dump.json

# 3) เก็บไฟล์ SQLite เดิมไว้เป็นสำรอง
mkdir -p ~/backups && mv db.sqlite3 ~/backups/db-before-postgres.sqlite3
```

> ถ้า `loaddata` ขึ้น error เรื่อง unique / ซ้ำ ให้ลบฐานข้อมูลแล้วสร้างใหม่ตามข้อ 4 แล้วลองอีกครั้ง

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

## 9. ติดตั้ง Apache2 และ mod_wsgi

```bash
sudo apt-get install apache2 libapache2-mod-wsgi-py3 -y
sudo a2enmod wsgi
```

สร้างไฟล์ config ของ Apache:

```bash
sudo nano /etc/apache2/sites-available/test-ai-deployment.conf
```

**วางโค้ดนี้ลงไป:**

```apache
# user=test-ai-deployment สำคัญ — ถ้าไม่ใส่ daemon จะรันเป็น www-data แล้วอ่าน .env (chmod 600 ของ test-ai-deployment) ไม่ได้
# และเขียน media ไม่ได้
WSGIDaemonProcess test-ai-deployment user=test-ai-deployment group=www-data python-path=/home/test-ai-deployment/test-ai-deployment python-home=/home/test-ai-deployment/venv

<VirtualHost *:80>
    ServerName 159.65.xxx.xxx

    # อัปโหลดได้สูงสุด 10 MB (thumbnail และรูปใน Summernote ซึ่งจำกัดไว้ที่ 5 MB)
    LimitRequestBody 10485760

    # Static Files
    Alias /static /home/test-ai-deployment/test-ai-deployment/staticfiles
    <Directory /home/test-ai-deployment/test-ai-deployment/staticfiles>
        Require all granted
    </Directory>

    # Media Files (thumbnail บทความ + รูปที่อัปโหลดผ่าน Summernote)
    Alias /media /home/test-ai-deployment/test-ai-deployment/media
    <Directory /home/test-ai-deployment/test-ai-deployment/media>
        Require all granted
    </Directory>

    <Directory /home/test-ai-deployment/test-ai-deployment/config>
        <Files wsgi.py>
            Require all granted
        </Files>
    </Directory>

    # WSGI Configuration
    WSGIScriptAlias / /home/test-ai-deployment/test-ai-deployment/config/wsgi.py
    WSGIProcessGroup test-ai-deployment

    ErrorLog ${APACHE_LOG_DIR}/test-ai-deployment_error.log
    CustomLog ${APACHE_LOG_DIR}/test-ai-deployment_access.log combined
</VirtualHost>
```

เปิดใช้ site:

```bash
sudo a2ensite test-ai-deployment
sudo a2dissite 000-default.conf
sudo apache2ctl configtest      # ต้องขึ้น Syntax OK
sudo systemctl restart apache2
```

ปิดคำเตือน `AH00558 … fully qualified domain name` (ไม่บังคับ):

```bash
echo "ServerName 159.65.xxx.xxx" | sudo tee /etc/apache2/conf-available/servername.conf
sudo a2enconf servername && sudo systemctl reload apache2
```

## 10. ตั้งค่า Permission ขั้นสุดท้าย

```bash
sudo chmod 755 /home/test-ai-deployment
cd /home/test-ai-deployment/test-ai-deployment

# รูปที่อัปโหลด — Apache ต้องอ่านได้ และ Django ต้องเขียนได้
sudo chown -R test-ai-deployment:www-data media
sudo chmod -R 775 media

# ไฟล์ static ที่ collectstatic สร้าง
sudo chown -R test-ai-deployment:www-data staticfiles
sudo chmod -R 755 staticfiles

# .env มีรหัสผ่านฐานข้อมูล — อ่านได้เฉพาะผู้ใช้ test-ai-deployment (daemon ของ Django)
chmod 600 .env

# ปิดพอร์ต 8000
sudo ufw delete allow 8000
```

## 11. ตรวจว่าเว็บใช้งานได้

```bash
curl -I http://159.65.xxx.xxx/          # ต้องได้ 200
curl -I http://159.65.xxx.xxx/blog/     # ต้องได้ 200
curl -I http://159.65.xxx.xxx/admin/    # ต้องได้ 302 (ไปหน้า login)
```

แล้วเปิด `http://159.65.xxx.xxx/` และ `http://159.65.xxx.xxx/admin/` ในเบราว์เซอร์
ล็อกอินด้วย superuser จากข้อ 8 แล้วลองอัปโหลดรูปในบทความเพื่อเช็กว่าเขียน `media/` ได้

> **ควรรู้:** การเข้าผ่าน IP ใช้ได้แค่ `http://` — รหัสผ่านตอนล็อกอิน `/admin/` จะถูกส่งแบบไม่เข้ารหัส
> ถ้าจะเปิดใช้จริงจัง ควรจดโดเมน ชี้ DNS มาที่ `159.65.xxx.xxx` แล้วติดตั้ง SSL (เช่น Let's Encrypt)
> จากนั้นเพิ่มโดเมนใน `ServerName` / `ALLOWED_HOSTS` และตั้งค่า HTTPS ตามหัวข้อ
> "สิ่งที่ต้องทำเพิ่มก่อนขึ้น production" ใน `README.md`

## 12. อัปเดตโค้ดภายหลัง (Git Pull)

```bash
cd /home/test-ai-deployment/test-ai-deployment
git pull
source ~/venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart apache2
```

## 13. สำรองข้อมูลอัตโนมัติ (cron)

```bash
mkdir -p ~/backups
crontab -e
```

เพิ่ม:

```cron
# สำรองฐานข้อมูล PostgreSQL ทุกคืน ตี 2 (เก็บ 14 วัน)
0 2 * * * pg_dump -h 127.0.0.1 -U test-ai-deployment -Fc test-ai-deployment > /home/test-ai-deployment/backups/db-$(date +\%F).dump && find /home/test-ai-deployment/backups -name 'db-*.dump' -mtime +14 -delete
# สำรองรูปที่อัปโหลด ทุกวันอาทิตย์ ตี 3
0 3 * * 0 tar -czf /home/test-ai-deployment/backups/media-$(date +\%F).tar.gz -C /home/test-ai-deployment/test-ai-deployment media
```

> cron รันโดยไม่มีคนพิมพ์รหัสผ่าน จึงต้องเก็บรหัสไว้ใน `~/.pgpass` ก่อน (ทำครั้งเดียว):
>
> ```bash
> echo "127.0.0.1:5432:test-ai-deployment:test-ai-deployment:<รหัสผ่านจากข้อ 4>" > ~/.pgpass
> chmod 600 ~/.pgpass
> ```
>
> ควรคัดลอกไฟล์สำรองเก็บนอกเซิร์ฟเวอร์ด้วย
>
> กู้คืนฐานข้อมูล:
>
> ```bash
> sudo systemctl stop apache2
> pg_restore -h 127.0.0.1 -U test-ai-deployment -d test-ai-deployment --clean --if-exists /home/test-ai-deployment/backups/db-YYYY-MM-DD.dump
> sudo systemctl start apache2
> ```

## 14. ผูกโดเมน test-ai-deployment.com และติด SSL (HTTPS)

หลังข้อนี้เว็บเข้าได้ที่ `https://test-ai-deployment.com/` และรหัสผ่านตอนล็อกอิน `/admin/` จะถูกเข้ารหัส

**14.1 ชี้ DNS มาที่เซิร์ฟเวอร์** — ที่หน้าจัดการ DNS ของเจ้าที่จดโดเมน (หรือ DigitalOcean → Networking → Domains) เพิ่ม record:

| Type | Name    | Value              |
| ---- | ------- | ------------------ |
| A    | `@`   | `159.65.xxx.xxx` |
| A    | `www` | `159.65.xxx.xxx` |

รอ DNS อัปเดต (ปกติไม่กี่นาที บางเจ้าถึง 24 ชั่วโมง) แล้วเช็ก:

```bash
dig +short test-ai-deployment.com        # ต้องได้ 159.65.xxx.xxx
dig +short www.test-ai-deployment.com
```

**14.2 เพิ่มโดเมนใน `.env`:**

```ini
ALLOWED_HOSTS=test-ai-deployment.com,www.test-ai-deployment.com,159.65.xxx.xxx
```

**14.3 เพิ่มโดเมนใน Apache** — `sudo nano /etc/apache2/sites-available/test-ai-deployment.conf` แก้ `ServerName` ใน `<VirtualHost *:80>` เป็น:

```apache
ServerName test-ai-deployment.com
ServerAlias www.test-ai-deployment.com
```

```bash
sudo apache2ctl configtest      # ต้องขึ้น Syntax OK
sudo systemctl reload apache2
```

**14.4 ติด SSL ฟรีด้วย Let's Encrypt (Certbot):**

```bash
sudo apt install -y certbot python3-certbot-apache
sudo ufw allow https                   # พอร์ต 443
sudo certbot --apache -d test-ai-deployment.com -d www.test-ai-deployment.com
sudo certbot renew --dry-run           # ทดสอบการต่ออายุอัตโนมัติ
```

Certbot จะถามอีเมลและให้ยอมรับเงื่อนไข จากนั้นสร้าง `test-ai-deployment-le-ssl.conf` และตั้งให้ `http://` เด้งไป `https://` เอง ใบรับรองอายุ 90 วัน ต่ออายุอัตโนมัติ

**14.5 ตรวจว่าใช้ได้:**

```bash
curl -I http://test-ai-deployment.com/         # ต้องได้ 301 เด้งไป https
curl -I https://test-ai-deployment.com/        # ต้องได้ 200
curl -I https://test-ai-deployment.com/admin/  # ต้องได้ 302
```

**14.6 เปิดความปลอดภัย HTTPS ฝั่ง Django:**

เปิดผ่าน `.env` ทั้งหมด (ห้ามเปิด `DJANGO_SECURE_COOKIES` ก่อนติด SSL เพราะจะล็อกอิน `/admin/` ผ่าน `http://` ไม่ได้):

```ini
DJANGO_CSRF_TRUSTED_ORIGINS=https://test-ai-deployment.com,https://www.test-ai-deployment.com
DJANGO_SECURE_COOKIES=true
DJANGO_SECURE_SSL_REDIRECT=true
DJANGO_HSTS_SECONDS=3600
```

```bash
sudo systemctl restart apache2
python manage.py check --deploy
```

> จะเหลือแค่ `W005` (HSTS include subdomains) และ `W021` (HSTS preload) — ปล่อยไว้ได้
> สองค่านี้บังคับให้ **ทุก subdomain** ต้องเป็น https ตลอดไป เปิดเฉพาะเมื่อแน่ใจจริงๆ

> **HSTS ย้อนกลับยาก** — เบราว์เซอร์จะจำว่าเว็บนี้ต้องเป็น https เท่านั้นตามจำนวนวินาทีที่ตั้ง
> เริ่มที่ `3600` (1 ชั่วโมง) ก่อน ใช้งานได้ปกติสัก 2-3 วันค่อยเพิ่มเป็น `31536000` (1 ปี)

---

**หมายเหตุ:** ถ้ามีข้อผิดพลาด ดู log ได้ที่:

```bash
sudo tail -f /var/log/apache2/test-ai-deployment_error.log
```
