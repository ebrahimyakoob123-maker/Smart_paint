import getpass
from werkzeug.security import generate_password_hash
from config import get_db

USERNAME = "admin"
PASSWORD = getpass.getpass("Admin password: ")
  

db = get_db()
cur = db.cursor()
cur.execute(
    """INSERT INTO admins (username, password_hash) VALUES (%s, %s)
       ON DUPLICATE KEY UPDATE password_hash = VALUES(password_hash)""",
    (USERNAME, generate_password_hash(PASSWORD)),
)
db.commit()
cur.close()
db.close()
print("تم إنشاء حساب الأدمن بنجاح:", USERNAME)