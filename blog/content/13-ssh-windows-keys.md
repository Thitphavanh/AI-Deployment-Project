---
title: SSH Key: สร้างด้วย ssh-keygen และ PuTTYgen
slug: ssh-windows-3-keys
category: security
series: SSH จาก Windows ให้เหมือน Mac
order: 3
excerpt: เข้าใจกุญแจคู่ สร้างด้วย ssh-keygen ใน Git Bash หรือ PuTTYgen แปลงไฟล์ให้ใช้ได้ทั้งสองโปรแกรม แล้วใส่ public key ให้ DigitalOcean
---
## กุญแจคู่: ลูกกุญแจ กับ แม่กุญแจ

| | private key = ลูกกุญแจ | public key = แม่กุญแจ |
| --- | --- | --- |
| อยู่ที่ | เครื่อง Windows ของเรา | Droplet (`~/.ssh/authorized_keys`) |
| ไฟล์ | `id_rsa` · `id_rsa.ppk` | `id_rsa.pub` |
| แชร์ได้ไหม | **ห้ามส่งให้ใคร** | แจกได้ ใส่กี่เซิร์ฟเวอร์ก็ได้ |

ตอนเชื่อมต่อ เซิร์ฟเวอร์ส่งโจทย์มาให้ เครื่องเราใช้ private key ตอบ เซิร์ฟเวอร์ตรวจคำตอบด้วย public key — ตัว private key ไม่เคยเดินทางผ่านเน็ตเลย

> **กฎข้อเดียวที่ห้ามพลาด:** private key ห้ามส่งให้ใคร ห้ามขึ้น GitHub ใครได้ไปก็เข้าเครื่องเราได้ทันที ถ้าเผลอหลุด ให้สร้างกุญแจคู่ใหม่ ใส่ public key ใหม่ แล้วลบ key เก่าออกจาก `~/.ssh/authorized_keys` และจากหน้า Settings → Security ของ DigitalOcean

## สร้างกุญแจด้วย ssh-keygen ใน Git Bash

```bash
# 1 สร้างโฟลเดอร์เก็บกุญแจของโปรเจกต์นี้
mkdir -p ~/.ssh/test-ai-deployment

# 2 สร้างกุญแจคู่ RSA 4096 บิต (ถาม passphrase: ตั้งรหัส หรือกด Enter สองครั้งเพื่อข้าม)
ssh-keygen -t rsa -b 4096 -C "test-ai-deployment" \
  -f ~/.ssh/test-ai-deployment/id_rsa

# 3 แสดง public key แล้วก๊อปไปใช้
cat ~/.ssh/test-ai-deployment/id_rsa.pub
```

ได้ไฟล์ 2 ไฟล์ใน `C:\Users\ชื่อเรา\.ssh\test-ai-deployment\` — `id_rsa` (private key เก็บในเครื่อง) และ `id_rsa.pub` (public key ใส่ใน Droplet)

- แยกโฟลเดอร์ต่อโปรเจกต์ ทำให้รู้ว่ากุญแจไหนใช้กับเครื่องไหน
- `-C` คือข้อความกำกับ ช่วยให้จำได้ในหน้า DigitalOcean
- อยากได้แบบใหม่กว่า ใช้ `-t ed25519` แทนได้ ไฟล์จะชื่อ `id_ed25519`

## สร้างกุญแจด้วย PuTTYgen

| ขั้น | ปุ่ม / ช่อง | ทำอะไร |
| --- | --- | --- |
| 1 | Type of key · Bits | เลือก RSA ช่อง bits ใส่ 4096 (หรือ EdDSA → Ed25519) |
| 2 | Generate | ขยับเมาส์ในกรอบว่างจนแถบเต็ม |
| 3 | Key comment · passphrase | ตั้งชื่อ `test-ai-deployment` และรหัสล็อกไฟล์ (ไม่บังคับ) |
| 4 | Save private key | ได้ไฟล์ `test-ai-deployment.ppk` ไว้ใช้กับ PuTTY |
| 5 | กล่อง Public key for pasting… | ก๊อปข้อความทั้งก้อนที่ขึ้นต้น `ssh-rsa` ไปใส่ Droplet |
| 6 | Conversions → Export OpenSSH key | ได้ไฟล์ `id_rsa` ไว้ใช้กับ Git Bash ด้วย |

> ขั้นที่ 5 ให้ก๊อปจากกล่องในหน้าต่างเท่านั้น อย่าใช้ปุ่ม **Save public key** เพราะไฟล์ที่ได้เป็นรูปแบบที่ DigitalOcean ไม่รับ

## กุญแจชุดเดียว ใช้ได้ทั้งสองโปรแกรม

| แบบ | ไฟล์ | ใช้กับ | ในไฟล์ขึ้นต้นด้วย |
| --- | --- | --- | --- |
| OpenSSH | `id_rsa` | Git Bash · PowerShell · Mac | `BEGIN OPENSSH PRIVATE KEY` |
| PuTTY | `test-ai-deployment.ppk` | PuTTY · Pageant · pscp | `PuTTY-User-Key-File` |

- **OpenSSH → PuTTY:** PuTTYgen → **Load** → เปลี่ยนตัวกรองเป็น **All Files (\*.\*)** → เลือก `id_rsa` → **Save private key**
- **PuTTY → OpenSSH:** PuTTYgen → Load ไฟล์ `.ppk` → **Conversions → Export OpenSSH key**

แนะนำ: สร้างครั้งเดียวด้วย `ssh-keygen` แล้วแปลงเป็น `.ppk` ให้ PuTTY public key ไม่ต้องแปลง ใช้ตัวเดิมบนเซิร์ฟเวอร์ได้เลย

## ใส่ public key ให้ DigitalOcean

**Droplet ใหม่ (แนะนำ)** — ใส่ไว้ในบัญชี แล้วเลือกตอนสร้าง

1. **Settings → Security → Add SSH Key**
2. วางข้อความจาก `id_rsa.pub` หรือกล่องใน PuTTYgen
3. ตั้งชื่อ key เช่น `loong-windows`
4. ตอนสร้าง Droplet ติ๊กเลือก key นี้

**Droplet ที่สร้างไปแล้ว** — หน้าเว็บแก้ key ของเครื่องเดิมไม่ได้ ต้องเพิ่มเองบนเครื่อง: เปิด **Droplet Console** ในหน้าเว็บ แล้ววาง public key ต่อท้ายไฟล์นี้

```bash
nano ~/.ssh/authorized_keys
```

> public key ต้องอยู่ใน **บรรทัดเดียว** ขึ้นต้นด้วย `ssh-rsa` หรือ `ssh-ed25519` ห้ามมีขึ้นบรรทัดใหม่กลางทาง ใน nano วางด้วยคลิกขวา บันทึกด้วย Ctrl+O แล้ว Enter ออกด้วย Ctrl+X
