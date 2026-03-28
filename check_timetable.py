import requests
from bs4 import BeautifulSoup
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
import hashlib

VBSPU_URL = "https://www.vbspu.ac.in/en/feature/schedule"

KEYWORDS = [
    "bca", "b.c.a", "2nd semester", "second semester",
    "sem ii", "sem-2", "timetable", "time table",
    "date sheet", "examination schedule"
]

def check_timetable():
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(VBSPU_URL, headers=headers, timeout=15)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, "html.parser")
        page_text = soup.get_text().lower()
        
        found_keywords = [kw for kw in KEYWORDS if kw in page_text]
        
        page_hash = hashlib.md5(response.text.encode()).hexdigest()
        
        return {
            "status": "ok",
            "found_keywords": found_keywords,
            "page_hash": page_hash,
            "raw_text_snippet": page_text[:500]
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

def send_email(subject, body):
    sender = os.environ["GMAIL_USER"]
    password = os.environ["GMAIL_PASS"]
    receiver = os.environ["NOTIFY_EMAIL"]

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = receiver

    html_body = f"""
    <html><body style="font-family: Arial, sans-serif; padding: 20px;">
        <h2 style="color: #185FA5;">VBSPU BCA 2nd Sem — Timetable Alert</h2>
        <p>{body}</p>
        <a href="{VBSPU_URL}" style="background:#185FA5;color:#fff;padding:10px 20px;
        text-decoration:none;border-radius:6px;display:inline-block;margin-top:10px;">
        VBSPU Website Dekho</a>
        <hr style="margin-top:30px;">
        <small style="color:#888;">Auto-check system by GitHub Actions</small>
    </body></html>
    """

    msg.attach(MIMEText(html_body, "html"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender, password)
        server.sendmail(sender, receiver, msg.as_string())
    print(f"Email sent: {subject}")

def main():
    prev_hash = os.environ.get("PREV_HASH", "")
    
    result = check_timetable()
    
    if result["status"] == "error":
        print(f"Error checking website: {result['message']}")
        return
    
    current_hash = result["page_hash"]
    found = result["found_keywords"]
    
    print(f"Page hash: {current_hash}")
    print(f"Keywords found: {found}")
    
    if found:
        send_email(
            subject="VBSPU BCA 2nd Sem TIMETABLE MIL GAYA!",
            body=f"<strong>Timetable related content mila website pe!</strong><br><br>"
                 f"Keywords found: {', '.join(found)}<br><br>"
                 f"Abhi check karo website!"
        )
    elif current_hash != prev_hash and prev_hash != "":
        send_email(
            subject="VBSPU Website Update Hua — Check Karo!",
            body="VBSPU schedule page pe kuch update hua hai.<br>"
                 "Ho sakta hai timetable aa gaya ho — abhi check karo!"
        )
    else:
        print("No update yet. Kal phir check hoga.")

if __name__ == "__main__":
    main()
