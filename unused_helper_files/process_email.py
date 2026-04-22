import subprocess
import time
import sys
import os

def run_mailhog():
    print("Starting MailHog...")
    # Start MailHog in the background
    return subprocess.Popen(["mailhog"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def stop_mailhog(process):
    print("Stopping MailHog...")
    process.terminate()
    process.wait()

def run_send_email_script():
    print("Running send_email.py...")
    # Assuming send_email.py is in the same directory
    subprocess.run([sys.executable, "send_email.py"], check=True)

def main():
    mailhog_process = run_mailhog()
    
    try:
        # Wait a bit for MailHog to start up
        time.sleep(2)
        
        run_send_email_script()
        
        # Wait a bit to ensure email is processed
        time.sleep(2)
        
    finally:
        stop_mailhog(mailhog_process)

if __name__ == "__main__":
    main()