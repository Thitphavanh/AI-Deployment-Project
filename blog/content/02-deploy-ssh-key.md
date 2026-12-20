---
title: ใส่ SSH Key และเข้าเซิร์ฟเวอร์จาก Windows / Mac
slug: deploy-1-ssh-key
category: security
series: คู่มือ Deploy Django ด้วย Apache2 + mod_wsgi
order: 1
excerpt: สร้างกุญแจด้วย ssh-keygen ใน Git Bash หรือ PowerShell ใส่ลง Droplet แล้ว SSH เข้าเครื่อง (มี PuTTY เป็นทางเลือก)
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
