import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

def send_email(subject, body, to_email, from_email):
    # Create the email
    msg = MIMEMultipart()
    msg['From'] = from_email
    msg['To'] = to_email
    msg['Subject'] = subject

    # Attach the email body to the email
    msg.attach(MIMEText(body, 'plain'))

    try:
        print("Attempting to connect to MailHog SMTP server...")
        # Connect to MailHog instead of Postfix
        server = smtplib.SMTP('localhost', 1025)  # MailHog uses port 1025 by default
        print("Connected successfully")

        print("Attempting to send message...")
        server.send_message(msg)
        print("Message sent successfully")

        print("Closing connection...")
        server.quit()
        print("Connection closed")

        print(f'Email sent to {to_email}')
    except Exception as e:
        print(f'Failed to send email. Error: {e}')
        print(f'Error type: {type(e).__name__}')
        import traceback
        print(traceback.format_exc())

# Example usage
subject = "Test Email"
body = "This is a test email sent from a Python script using MailHog."
to_email = "stan.gleason@gmail.com"  # This can be any email address, MailHog will catch it
from_email = "stan_gleason@hotmail.com"

send_email(subject, body, to_email, from_email)