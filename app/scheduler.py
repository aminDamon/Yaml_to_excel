from apscheduler.schedulers.background import BackgroundScheduler
import time
import yaml
from app.excel_generator import ExcelGenerator
import yagmail

def generate_and_send_report(yaml_path, email_to, email_subject="گزارش خودکار", email_body="گزارش پیوست است."):
    # خواندن داده YAML
    with open(yaml_path, "r", encoding="utf-8") as f:
        yaml_data = yaml.safe_load(f)
    # تولید گزارش اکسل
    excel_path = ExcelGenerator().create_excel(yaml_data)
    # ارسال ایمیل
    yag = yagmail.SMTP("your_gmail@gmail.com", "your_app_password")  # جایگزین کن با ایمیل و پسورد اپلیکیشن
    yag.send(
        to=email_to,
        subject=email_subject,
        contents=email_body,
        attachments=excel_path
    )
    print(f"گزارش به {email_to} ارسال شد.")

def start_scheduler():
    scheduler = BackgroundScheduler()
    # هر روز ساعت ۸ صبح اجرا شود (می‌توانی زمان‌بندی را تغییر دهی)
    scheduler.add_job(
        generate_and_send_report,
        'cron',
        hour=8,
        minute=0,
        args=["/path/to/your.yaml", "target@email.com"]
    )
    scheduler.start()
    print("زمان‌بندی فعال شد. برای خروج Ctrl+C بزنید.")
    try:
        while True:
            time.sleep(2)
    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown()

if __name__ == "__main__":
    start_scheduler() 