---
title: ใช้ Git Bash และ PuTTY ให้เหมือน Mac
slug: ssh-windows-4-like-mac
category: security
series: SSH จาก Windows ให้เหมือน Mac
order: 4
excerpt: SSH เข้า Droplet ด้วยคำสั่งเดียวกับ Mac ใน Git Bash ย่อคำสั่งด้วย ~/.ssh/config บันทึก session ใน PuTTY และแก้ error ที่เจอบ่อย
---
## Git Bash: พิมพ์เหมือน Mac ทุกตัวอักษร

```text
$ ssh -i ~/.ssh/test-ai-deployment/id_rsa root@159.65.xxx.xxx
The authenticity of host '159.65.xxx.xxx' can't be established.
ED25519 key fingerprint is SHA256:xxxxxxxxxxxxxxxxxxxxxxxx.
Are you sure you want to continue connecting (yes/no/[fingerprint])? yes
root@test-ai-deployment:~#
```

- **ครั้งแรกตอบ `yes`** — บันทึกลายนิ้วมือเซิร์ฟเวอร์ไว้ใน `~/.ssh/known_hosts` ครั้งต่อไปไม่ถามอีก
- **เห็น `root@…:~#`** — แปลว่าเข้าเครื่องแล้ว พิมพ์ `exit` เพื่อออก
- **PowerShell ก็ได้** — `ssh -i $HOME\.ssh\test-ai-deployment\id_rsa root@159.65.xxx.xxx`

Git Bash แปล `~` เป็น `C:\Users\ชื่อเรา` ให้เอง คำสั่งจึงเหมือน Mac ทุกตัวอักษร ถ้าตั้ง passphrase ไว้ จะถามรหัสก่อนเข้า

## ย่อคำสั่งให้สั้นด้วย ~/.ssh/config

สร้างไฟล์ด้วย `nano ~/.ssh/config` ใน Git Bash (ไฟล์จริงคือ `C:\Users\ชื่อเรา\.ssh\config` ไม่มีนามสกุล):

```text
Host test-ai
    HostName 159.65.xxx.xxx
    User root
    IdentityFile ~/.ssh/test-ai-deployment/id_rsa
```

หลังจากนี้พิมพ์แค่:

```bash
ssh test-ai
# ส่งไฟล์ขึ้นเซิร์ฟเวอร์
scp backup.sql test-ai:/root/
# ดึงไฟล์ลงเครื่อง
scp test-ai:/root/app.log .
```

- ไฟล์เดียวกันนี้ใช้บน Mac ได้เลย PowerShell ก็อ่านไฟล์นี้
- มีหลายเซิร์ฟเวอร์ เพิ่ม `Host` ทีละบล็อก ชื่อหลัง `Host` ตั้งเองได้

## PuTTY: กรอก 3 ช่อง แล้วบันทึกไว้ใช้ซ้ำ

| หมวดในเมนูซ้าย | ช่อง | ใส่อะไร |
| --- | --- | --- |
| Session | Host Name · Port | `root@159.65.xxx.xxx` · `22` |
| Connection → SSH → Auth → Credentials | Private key file | Browse… → `test-ai-deployment.ppk` |
| Connection | Seconds between keepalives | `30` กันหลุดเมื่อปล่อยทิ้งไว้ |
| Session | Saved Sessions | พิมพ์ `test-ai-deployment` → กด **Save** |
| Open | Security Alert | ครั้งแรกกด **Accept** (เหมือนตอบ yes) |

ครั้งต่อไปดับเบิลคลิกชื่อ `test-ai-deployment` ใน Saved Sessions ได้เลย

> ต้องกลับไปหน้า Session แล้วกด **Save** หลังตั้งค่าทุกอย่าง ไม่อย่างนั้นค่าจะหายเมื่อปิดโปรแกรม PuTTY รุ่นเก่าไม่มีเมนูย่อย Credentials ให้หาช่อง Private key file ในหน้า Auth แทน

## ใช้ PuTTY แบบพิมพ์คำสั่ง

| Mac · Git Bash | ชุด PuTTY |
| --- | --- |
| `ssh` | `putty` · `plink` |
| `scp` | `pscp` |
| `sftp` | `psftp` |
| `ssh-keygen` | `puttygen` |
| `ssh-agent` | `pageant` |

ใน Command Prompt หรือ PowerShell ใช้ชื่อ session แทน IP ได้ คล้าย `~/.ssh/config`:

```bat
:: เปิด session ที่บันทึกไว้
putty -load test-ai-deployment
:: เข้าแบบอยู่ในหน้าต่างเดิม
plink test-ai-deployment
:: ส่งไฟล์
pscp backup.sql test-ai-deployment:/root/
```

**Pageant** — ดับเบิลคลิกไฟล์ `.ppk` ครั้งเดียว ทุก session ใช้กุญแจนี้ได้ ไม่ต้องเลือกซ้ำ ถ้าพิมพ์ `plink` แล้วหาไม่เจอ ให้เพิ่ม `C:\Program Files\PuTTY` ใน PATH ของ Windows

## เจอ error แบบนี้ แก้ยังไง

| ข้อความที่เห็น | สาเหตุ และวิธีแก้ |
| --- | --- |
| `Permission denied (publickey)` | ใช้ไฟล์ key ผิด, public key ยังไม่อยู่บน Droplet หรือชื่อผู้ใช้ผิด |
| `Connection timed out` | IP ผิด, Droplet ยังบูตไม่เสร็จ หรือ firewall ปิด port 22 |
| `REMOTE HOST IDENTIFICATION HAS CHANGED` | สร้าง Droplet ใหม่แต่ได้ IP เดิม ล้างของเก่าด้วย `ssh-keygen -R 159.65.xxx.xxx` |
| PuTTY: `Unable to use key file … (OpenSSH …)` | PuTTY อ่านได้แค่ `.ppk` ให้แปลงด้วย PuTTYgen ก่อน |
| PuTTY: `Server refused our key` | public key บนเซิร์ฟเวอร์ไม่ตรงกับ `.ppk` ที่เลือก |
| PowerShell: `UNPROTECTED PRIVATE KEY FILE!` | รัน `icacls $HOME\.ssh\test-ai-deployment\id_rsa /inheritance:r /grant:r "$($env:USERNAME):R"` |

เวลาแก้ไม่ออก ให้เพิ่ม `-v` ในคำสั่ง ssh เช่น `ssh -v -i …` จะเห็นทุกขั้นว่าลองใช้กุญแจไหนและติดตรงไหน ใน PuTTY ดูได้จากคลิกขวาที่แถบชื่อหน้าต่าง → Event Log

## ศัพท์ที่เจอในชุดนี้

| คำ | ความหมาย |
| --- | --- |
| Droplet / VPS | เครื่อง Linux ที่เช่าบนคลาวด์ เปิดทิ้งไว้ตลอด |
| SSH | ช่องทางเข้ารหัส สำหรับสั่งงานเครื่องที่อยู่ไกล |
| public key | แม่กุญแจ ติดไว้บนเซิร์ฟเวอร์ แจกได้ |
| private key | ลูกกุญแจ อยู่ในเครื่องเรา ห้ามหลุด |
| `.ppk` | private key ในรูปแบบที่ PuTTY อ่านได้ |
| root | ผู้ใช้สิทธิ์สูงสุดบน Linux |
| fingerprint | ลายนิ้วมือของเซิร์ฟเวอร์ ใช้ยืนยันว่าเข้าถูกเครื่อง |
| `~` | โฟลเดอร์บ้านของผู้ใช้ บน Windows คือ `C:\Users\ชื่อเรา` |

## การบ้าน

1. สร้าง Droplet ขนาดเล็กสุด แล้ว SSH เข้าให้ได้ทั้ง Git Bash และ PuTTY
2. ทำ `~/.ssh/config` แล้วสั่ง `ssh test-ai`
3. ส่งไฟล์ด้วย `scp` และ `pscp` อย่างละ 1 ไฟล์
4. เสร็จแล้ว Destroy Droplet ถ้าไม่ใช้ต่อ จะได้ไม่เสียเงิน
