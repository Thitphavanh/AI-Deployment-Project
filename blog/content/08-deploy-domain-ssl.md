---
title: ผูกโดเมนและติด SSL ฟรีด้วย Let's Encrypt
slug: deploy-7-domain-ssl
category: security
series: คู่มือ Deploy Django ด้วย Apache2 + mod_wsgi
order: 7
excerpt: ชี้ DNS มาที่เซิร์ฟเวอร์ ติด SSL ด้วย Certbot และเปิด HTTPS ฝั่ง Django อย่างปลอดภัย
---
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
DJANGO_ALLOWED_HOSTS=test-ai-deployment.com,www.test-ai-deployment.com,159.65.xxx.xxx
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

## ดู log เมื่อมีปัญหา

ถ้ามีข้อผิดพลาด ดู log ของ Apache ได้ที่:

```bash
sudo tail -f /var/log/apache2/test-ai-deployment_error.log
```
