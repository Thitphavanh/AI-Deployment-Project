---
title: ติดตั้ง Apache2 + mod_wsgi และเปิดเว็บจริง
slug: deploy-5-apache-mod-wsgi
category: deployment
series: คู่มือ Deploy Django ด้วย Apache2 + mod_wsgi
order: 5
excerpt: ตั้ง VirtualHost ให้ Apache เสิร์ฟ Django ผ่าน mod_wsgi พร้อมไฟล์ static/media และตั้งสิทธิ์ไฟล์ให้ถูก
---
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

# .env มี SECRET_KEY — อ่านได้เฉพาะผู้ใช้ test-ai-deployment (daemon ของ Django)
chmod 600 .env

# ฐานข้อมูล SQLite — daemon รันเป็นผู้ใช้ test-ai-deployment จึงอ่าน/เขียนไฟล์นี้ได้ คนอื่นห้ามอ่าน
sudo chown test-ai-deployment:test-ai-deployment db.sqlite3
chmod 600 db.sqlite3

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
> ตอนที่ 7 ของคู่มือนี้
