---
title: อัปเดตโค้ดด้วย git pull และสำรองข้อมูลอัตโนมัติ
slug: deploy-6-update-backup
category: server
series: คู่มือ Deploy Django ด้วย Apache2 + mod_wsgi
order: 6
excerpt: ขั้นตอนอัปเดตเว็บหลังแก้โค้ด และตั้ง cron สำรองฐานข้อมูล SQLite กับรูปที่อัปโหลดทุกวัน
---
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
# สำรองฐานข้อมูล SQLite ทุกคืน ตี 2 (เก็บ 14 วัน) — .backup ปลอดภัยแม้เว็บกำลังเขียนอยู่
0 2 * * * sqlite3 /home/test-ai-deployment/test-ai-deployment/db.sqlite3 ".backup '/home/test-ai-deployment/backups/db-$(date +\%F).sqlite3'" && find /home/test-ai-deployment/backups -name 'db-*.sqlite3' -mtime +14 -delete
# สำรองรูปที่อัปโหลด ทุกวันอาทิตย์ ตี 3
0 3 * * 0 tar -czf /home/test-ai-deployment/backups/media-$(date +\%F).tar.gz -C /home/test-ai-deployment/test-ai-deployment media
```

> ควรคัดลอกไฟล์สำรองเก็บนอกเซิร์ฟเวอร์ด้วย

กู้คืนฐานข้อมูล:

```bash
sudo systemctl stop apache2
cp /home/test-ai-deployment/backups/db-YYYY-MM-DD.sqlite3 /home/test-ai-deployment/test-ai-deployment/db.sqlite3
chmod 600 /home/test-ai-deployment/test-ai-deployment/db.sqlite3
sudo systemctl start apache2
```
