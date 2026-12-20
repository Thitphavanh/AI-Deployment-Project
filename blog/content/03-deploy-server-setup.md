---
title: ตั้งค่า Ubuntu, สร้างผู้ใช้ และเปิด Firewall
slug: deploy-2-server-setup
category: server
series: คู่มือ Deploy Django ด้วย Apache2 + mod_wsgi
order: 2
excerpt: อัปเดตระบบ ตั้ง hostname และเขตเวลา สร้างผู้ใช้สำหรับรันโปรเจกต์ และเปิดเฉพาะพอร์ตที่ใช้ด้วย UFW
---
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
