"""ใส่บทความตัวอย่างเกี่ยวกับการ deploy AI

ใช้งาน:
    python manage.py seed_ai_posts --count 12 --author <username>
"""
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from django.utils.html import escape

from blog.models import Category, Post

CATEGORIES = {
    "deployment": ("Deployment", "นำโปรเจกต์ขึ้นเซิร์ฟเวอร์จริง"),
    "server": ("Server", "ดูแลเครื่อง Linux ให้เสถียร"),
    "ai": ("AI", "โมเดล, API และระบบ AI ที่ใช้งานจริง"),
    "security": ("Security", "กุญแจ รหัสผ่าน และการป้องกันเครื่อง"),
}

# (slug, หมวด, หัวข้อ, สรุป, [ประเด็นหลัก], ตัวอย่างคำสั่งหรือ None)
POSTS = [
    ("deploy-django-apache-mod-wsgi", "deployment",
     "Deploy Django ขึ้น DigitalOcean ด้วย Apache2 + mod_wsgi",
     "เส้นทางที่ตรงที่สุดจากโปรเจกต์ในเครื่อง ไปเป็นเว็บที่เปิดได้จาก IP ของเซิร์ฟเวอร์",
     ["สร้าง Droplet Ubuntu และเข้าด้วย SSH Key",
      "ติดตั้ง Apache2 กับ libapache2-mod-wsgi-py3",
      "ให้ WSGIDaemonProcess รันด้วยผู้ใช้ของโปรเจกต์ ไม่ใช่ www-data",
      "รัน collectstatic ด้วย settings ของ production"],
     "sudo apt-get install apache2 libapache2-mod-wsgi-py3 -y\nsudo a2enmod wsgi"),
    ("ssh-key-basics", "security",
     "SSH Key คืออะไร ทำไมต้องใช้แทนรหัสผ่าน",
     "กุญแจคู่ที่ทำให้เข้าเซิร์ฟเวอร์ได้ปลอดภัยกว่า และไม่ต้องพิมพ์รหัสผ่านทุกครั้ง",
     ["public key อยู่บนเซิร์ฟเวอร์ แจกได้",
      "private key อยู่ในเครื่องเรา ห้ามหลุด",
      "Windows ใช้ ssh-keygen ใน Git Bash หรือ PowerShell ได้เลย",
      "แยกโฟลเดอร์กุญแจตามโปรเจกต์ จำง่ายว่าอันไหนใช้กับเครื่องไหน"],
     'ssh-keygen -t rsa -b 4096 -C "test-ai-deployment" -f ~/.ssh/test-ai-deployment/id_rsa'),
    ("self-host-llm-ollama", "ai",
     "รัน LLM บนเซิร์ฟเวอร์ตัวเองด้วย Ollama",
     "ใช้โมเดลภาษาโดยไม่ต้องส่งข้อมูลออกไปข้างนอก เหมาะกับงานที่ข้อมูลเป็นความลับ",
     ["เลือกขนาดโมเดลให้พอดีกับ RAM ของเครื่อง",
      "เปิด API ของ Ollama เฉพาะในเครื่อง แล้วให้ Django เป็นตัวกลาง",
      "จำกัดจำนวนคำขอพร้อมกัน เพื่อไม่ให้เครื่องค้าง",
      "วัดเวลาตอบจริงก่อนเปิดให้ผู้ใช้"],
     "curl http://127.0.0.1:11434/api/generate -d '{\"model\": \"llama3.2\", \"prompt\": \"สวัสดี\"}'"),
    ("django-api-for-ai-model", "ai",
     "ทำ API ให้โมเดล AI ด้วย Django",
     "ห่อโมเดลไว้หลัง API เดียว แอปมือถือ เว็บ และแชทบอทเรียกใช้ได้ทุกตัว",
     ["รับคำขอเป็น JSON และตรวจข้อมูลก่อนส่งให้โมเดล",
      "ใส่ API key ให้ผู้เรียกแต่ละราย",
      "บันทึกเวลาตอบและจำนวน token ทุกครั้ง",
      "ส่ง error ที่อ่านเข้าใจได้กลับไป"],
     None),
    ("free-ssl-lets-encrypt", "security",
     "ติด SSL ฟรีด้วย Let's Encrypt",
     "เปลี่ยนจาก http:// เป็น https:// ในไม่กี่คำสั่ง และต่ออายุให้อัตโนมัติ",
     ["ชี้ DNS ของโดเมนมาที่ IP เซิร์ฟเวอร์ก่อน",
      "ติดตั้ง certbot กับปลั๊กอินของ Apache",
      "เปิดพอร์ต 443 ใน UFW",
      "ทดสอบการต่ออายุด้วย --dry-run"],
     "sudo certbot --apache -d test-ai-deployment.com -d www.test-ai-deployment.com"),
    ("postgresql-for-ai-web", "server",
     "ใช้ PostgreSQL กับเว็บ Django",
     "ย้ายจาก SQLite ไป PostgreSQL เมื่อเว็บเริ่มมีผู้ใช้จริง",
     ["สร้าง user และ database แยกต่อโปรเจกต์",
      "เก็บรหัสผ่านไว้ใน .env ไม่เขียนในโค้ด",
      "ให้ PostgreSQL ฟังแค่ 127.0.0.1",
      "ย้ายข้อมูลเดิมด้วย dumpdata และ loaddata"],
     "python manage.py dumpdata --natural-foreign --natural-primary > dump.json"),
    ("automatic-backup-cron", "server",
     "สำรองข้อมูลอัตโนมัติด้วย cron",
     "ตั้งครั้งเดียว ได้ไฟล์สำรองฐานข้อมูลทุกคืน และรูปที่อัปโหลดทุกสัปดาห์",
     ["ใช้ pg_dump แบบ -Fc ไฟล์เล็กและกู้คืนง่าย",
      "ลบไฟล์สำรองที่เก่ากว่า 14 วันอัตโนมัติ",
      "เก็บรหัสผ่านใน ~/.pgpass ให้ cron ใช้",
      "คัดลอกไฟล์สำรองออกนอกเซิร์ฟเวอร์ด้วย"],
     "0 2 * * * pg_dump -Fc mydb > ~/backups/db-$(date +\\%F).dump"),
    ("secure-api-keys-env", "security",
     "เก็บ API Key ให้ปลอดภัยด้วย .env",
     "แยกความลับออกจากโค้ด เพื่อให้ push ขึ้น GitHub ได้โดยไม่หลุด",
     ["ใส่ .env ใน .gitignore ตั้งแต่วันแรก",
      "commit ไฟล์ .env.example ที่ไม่มีค่าจริงแทน",
      "chmod 600 .env บนเซิร์ฟเวอร์",
      "ถ้าเผลอ push คีย์ขึ้นไป ให้ยกเลิกคีย์นั้นทันที"],
     "chmod 600 .env"),
    ("what-is-rag", "ai",
     "RAG คืออะไร ใช้ตอบลูกค้าอัตโนมัติยังไง",
     "ให้ AI ตอบจากเอกสารของเราเอง แทนการเดาจากความรู้ทั่วไป",
     ["แบ่งเอกสารเป็นชิ้นเล็กแล้วทำ embedding",
      "ค้นชิ้นที่เกี่ยวข้องที่สุดก่อนถามโมเดล",
      "ให้โมเดลอ้างแหล่งที่มาในคำตอบ",
      "อัปเดตเอกสารแล้วระบบตอบตามได้ทันที"],
     None),
    ("ufw-firewall-basics", "server",
     "ตั้ง Firewall ด้วย UFW",
     "ปิดทุกพอร์ตที่ไม่ได้ใช้ เปิดเฉพาะ SSH, HTTP และ HTTPS",
     ["ตั้งค่าเริ่มต้นเป็นปฏิเสธขาเข้า",
      "เปิดพอร์ต 22 ก่อนสั่ง enable เสมอ",
      "ปิดพอร์ตทดสอบอย่าง 8000 เมื่อใช้เสร็จ",
      "ไม่ต้องเปิดพอร์ตฐานข้อมูลออกข้างนอก"],
     "sudo ufw allow 22\nsudo ufw allow http\nsudo ufw enable"),
    ("docker-or-not", "deployment",
     "Docker หรือไม่ Docker สำหรับโปรเจกต์เล็ก",
     "ชั่งข้อดีข้อเสียก่อนตัดสินใจ เครื่องเดียวเว็บเดียวอาจไม่ต้องใช้",
     ["ติดตั้งตรงบนเครื่องเข้าใจง่ายและแก้ปัญหาเร็ว",
      "Docker เหมาะเมื่อมีหลายบริการหรือหลายเครื่อง",
      "ไม่ว่าทางไหน ให้เขียนขั้นตอนเป็นเอกสารไว้",
      "เริ่มง่ายก่อน ค่อยเปลี่ยนเมื่อจำเป็น"],
     None),
    ("server-monitoring-basics", "server",
     "เฝ้าดูเซิร์ฟเวอร์ด้วยคำสั่งพื้นฐาน",
     "รู้ว่าเครื่องเริ่มมีปัญหาก่อนผู้ใช้จะบอก",
     ["htop ดู CPU และ RAM แบบสด",
      "df -h ดูพื้นที่ดิสก์",
      "tail -f ดู error log ของ Apache",
      "systemctl status ดูว่าบริการยังทำงาน"],
     "sudo tail -f /var/log/apache2/test-ai-deployment_error.log"),
    ("ai-api-cost", "ai",
     "คุมค่าใช้จ่ายของ AI API",
     "ค่า API โตตามจำนวนผู้ใช้ วางระบบนับตั้งแต่ต้นจะไม่เจอบิลช็อก",
     ["บันทึก token ขาเข้าและขาออกทุกคำขอ",
      "ตั้งเพดานต่อผู้ใช้ต่อวัน",
      "แคชคำตอบของคำถามที่ซ้ำกันบ่อย",
      "เลือกโมเดลเล็กสำหรับงานง่าย"],
     None),
]


def build_content(summary, points, code):
    parts = [
        f"<p>{escape(summary)}</p>",
        "<h2>ประเด็นหลัก</h2>",
        "<ul>" + "".join(f"<li>{escape(p)}</li>" for p in points) + "</ul>",
    ]
    if code:
        parts += ["<h2>ตัวอย่างคำสั่ง</h2>", f"<pre><code>{escape(code)}</code></pre>"]
    parts.append(
        "<p>บทความนี้เป็นตัวอย่างจากคำสั่ง <code>seed_ai_posts</code> "
        "แก้ไขหรือลบได้ในหน้า admin</p>"
    )
    return "\n".join(parts)


class Command(BaseCommand):
    help = "ใส่บทความตัวอย่างเกี่ยวกับการ deploy AI"

    def add_arguments(self, parser):
        parser.add_argument("--count", type=int, default=12, help="จำนวนบทความ (ค่าเริ่มต้น 12)")
        parser.add_argument("--author", help="username ของผู้เขียน (ค่าเริ่มต้น: superuser คนแรก)")

    @transaction.atomic
    def handle(self, *args, **opts):
        User = get_user_model()
        if opts["author"]:
            try:
                author = User.objects.get(username=opts["author"])
            except User.DoesNotExist:
                raise CommandError(f"ไม่พบผู้ใช้ '{opts['author']}' — สร้างก่อนด้วย createsuperuser")
        else:
            author = User.objects.filter(is_superuser=True).order_by("pk").first()
            if not author:
                raise CommandError("ยังไม่มี superuser — รัน python manage.py createsuperuser ก่อน")

        count = opts["count"]
        if count < 1:
            raise CommandError("--count ต้องมากกว่า 0")

        cats = {}
        for key, (name, desc) in CATEGORIES.items():
            cats[key], _ = Category.objects.get_or_create(
                slug=key, defaults={"name": name, "description": desc}
            )

        now = timezone.now()
        created = 0
        for i in range(count):
            slug, cat, title, summary, points, code = POSTS[i % len(POSTS)]
            round_no = i // len(POSTS)
            if round_no:
                slug, title = f"{slug}-{round_no + 1}", f"{title} (ตอนที่ {round_no + 1})"
            _, was_new = Post.objects.get_or_create(
                slug=slug,
                defaults={
                    "title": title,
                    "category": cats[cat],
                    "author": author,
                    "excerpt": summary,
                    "content": build_content(summary, points, code),
                    "status": Post.Status.PUBLISHED,
                    "is_featured": i == 0,
                    "published_at": now - timedelta(days=i),
                },
            )
            created += was_new

        self.stdout.write(self.style.SUCCESS(
            f"สร้างบทความใหม่ {created} บทความ (ข้าม {count - created} บทความที่มีอยู่แล้ว)"
        ))
