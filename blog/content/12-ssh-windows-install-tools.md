---
title: ติดตั้ง PuTTY และ Git Bash บน Windows
slug: ssh-windows-2-install-tools
category: server
series: SSH จาก Windows ให้เหมือน Mac
order: 2
excerpt: เทียบเครื่องมือ SSH บน Windows ทั้ง 3 ทาง แล้วติดตั้ง PuTTY กับ Git Bash จากเว็บทางการ
---
## เครื่องมือ SSH บน Windows มี 3 ทาง

| เครื่องมือ | หน้าตา | ไฟล์ key | เหมาะกับ |
| --- | --- | --- | --- |
| PuTTY | หน้าต่าง กรอกช่อง กดเลือก | `.ppk` | คนชอบคลิก บันทึก session ไว้กดเข้า |
| Git Bash | Terminal แบบ Mac / Linux | `id_rsa` | อยากพิมพ์คำสั่งให้เหมือน Mac |
| PowerShell | มีใน Windows 10/11 อยู่แล้ว | `id_rsa` | ทางสำรอง ไม่ต้องติดตั้งเพิ่ม |

จุดสำคัญคือคอลัมน์ **ไฟล์ key** — PuTTY ใช้ไฟล์ `.ppk` ของตัวเอง ส่วน Git Bash, PowerShell และ Mac ใช้ไฟล์แบบ OpenSSH (`id_rsa`) ตัวเดียวกัน ตอนที่ 3 จะแปลงไปมาระหว่างสองแบบได้

## ติดตั้ง PuTTY

1. ดาวน์โหลดจากเว็บทางการเท่านั้น: [chiark.greenend.org.uk/~sgtatham/putty](https://www.chiark.greenend.org.uk/~sgtatham/putty/) หรือทางลัดของทีม PuTTY [putty.software](https://putty.software)
2. หัวข้อ **MSI (Windows Installer)** เลือก **64-bit x86** (เครื่อง ARM เลือก arm64) → ดับเบิลคลิก → Next → Next → Install

> **ระวัง:** `putty.org` ไม่ใช่เว็บของทีมที่สร้าง PuTTY อย่าโหลดจากที่นั่น

ติดตั้งแล้วได้ 4 โปรแกรม:

- **PuTTY** — เชื่อมต่อ SSH
- **PuTTYgen** — สร้างและแปลงกุญแจ
- **Pageant** — ถือกุญแจไว้ให้ ไม่ต้องเลือกซ้ำ
- **plink / pscp** — ใช้แบบพิมพ์คำสั่ง

## ติดตั้ง Git Bash (มากับ Git for Windows)

ไปที่ [git-scm.com](https://git-scm.com) → Downloads → Windows กด Next ได้เกือบหมด แต่เช็ก 3 จุดนี้:

| หน้าติดตั้ง | เลือก |
| --- | --- |
| Select Components | ติ๊ก Add a Git Bash Profile to Windows Terminal |
| Choosing the SSH executable | Use bundled OpenSSH |
| Terminal emulator | Use MinTTY (ค่าเริ่มต้น) |

เปิด Git Bash แล้วเช็กว่าใช้ได้:

```bash
git --version
ssh -V
echo ~          # /c/Users/ชื่อเรา
```

- คลิกขวาในโฟลเดอร์ใดก็ได้ → **Open Git Bash here**
- `~` ใน Git Bash คือโฟลเดอร์ `C:\Users\ชื่อเรา`

Git Bash ให้คำสั่งแบบ Linux บน Windows ครบชุด ทั้ง `ssh`, `ssh-keygen`, `scp`, `ls`, `nano` — นี่คือเหตุที่พิมพ์เหมือน Mac ได้
