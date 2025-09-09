import os
# from postmark import ApiClient, MessagesAPIApi, SendEmailRequest
from resend import Emails
from dotenv import load_dotenv
from typing import List
import zipfile
from io import BytesIO
from app.storage import download_file, is_s3_mode
import base64
from PIL import Image
import io

load_dotenv()
POSTMARK_TOKEN = os.getenv('POSTMARK_TOKEN')
client = None
messages_api = None

RESEND_API_KEY = os.getenv('RESEND_API_KEY')
resend_client = Emails(api_key=RESEND_API_KEY) if RESEND_API_KEY else None

def generate_thumbnail(image_bytes: bytes, size: tuple = (200, 200)) -> str:
    image = Image.open(io.BytesIO(image_bytes))
    image.thumbnail(size, Image.Resampling.LANCZOS)
    thumb_buffer = io.BytesIO()
    image.save(thumb_buffer, format='JPEG')
    thumb_buffer.seek(0)
    return base64.b64encode(thumb_buffer.read()).decode('utf-8')

def send_portrait_email(job_id: str, user_email: str, results: List[dict]) -> bool:
    # Create ZIP
    zip_buffer = BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zf:
        for res in results:
            img_bytes = download_file(res['image_path'])
            if img_bytes is None:
                continue
            zf.writestr(f"{res['style']}.jpg", img_bytes)
    zip_buffer.seek(0)
    zip_data = zip_buffer.getvalue()
    zip_b64 = base64.b64encode(zip_data).decode('utf-8')

    # Generate HTML
    html = "<html><body><h1>Your Portraits</h1>"
    for res in results:
        img_bytes = download_file(res['image_path'])
        if img_bytes is None:
            continue
        thumb_b64 = generate_thumbnail(img_bytes)
        html += f'<br><img src="data:image/jpeg;base64,{thumb_b64}" alt="{res.get("style", "portrait")}" width="200">'
    html += f'<br><a href="/download/{job_id}">Download ZIP</a></body></html>'

    # Send email
    try:
        if False:  # postmark disabled temporarily
            pass
        elif resend_client:
            resend_client.send({
                "from": "noreply@aiportraits.com",
                "to": user_email,
                "subject": "Your Professional Portraits",
                "html": html,
                "attachments": [{
                    "filename": "portraits.zip",
                    "content": zip_b64,
                    "type": "application/zip"
                }]
            })
        else:
            return False
        return True
    except Exception as e:
        print(f"Email send failed: {e}")
        return False