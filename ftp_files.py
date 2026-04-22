import ftplib
import os
import socket
import logging

def upload_files(ftp_host, ftp_user, ftp_pass, local_dir, remote_dir, port=21, timeout=30):
    """
    Upload files to FTP server with comprehensive error handling
    
    :param ftp_host: FTP server hostname
    :param ftp_user: FTP username
    :param ftp_pass: FTP password
    :param local_dir: Local directory to upload from
    :param remote_dir: Remote directory to upload to
    :param port: FTP server port (default 21)
    :param timeout: Connection timeout in seconds
    """
    # Configure logging
    logging.basicConfig(level=logging.INFO, 
                        format='%(asctime)s - %(levelname)s - %(message)s')
    
    try:
        # Create FTP connection with explicit parameters
        ftp = ftplib.FTP()
        
        # Set a longer timeout and print connection details
        ftp.timeout = timeout
        print(f"Attempting to connect to {ftp_host}:{port}")
        
        # Explicitly connect with host and port
        ftp.connect(host=ftp_host, port=port, timeout=timeout)
        print("Connection established")
        
        # Login to the FTP server
        ftp.login(user=ftp_user, passwd=ftp_pass)
        print("Login successful")
        
        # Print server welcome message
        print(f"Server welcome: {ftp.getwelcome()}")
        
        # Walk through local directory
        for root, _, files in os.walk(local_dir):
            for file in files:
                if file.endswith(('.json', '.php', '.html', '.js', '.css')):
                    local_path = os.path.join(root, file)
                    relative_path = os.path.relpath(local_path, local_dir)
                    remote_path = os.path.join(remote_dir, relative_path).replace('\\', '/')
                    
                    try:
                        # Ensure remote directory exists
                        remote_dir_path = os.path.dirname(remote_path)
                        try:
                            ftp.cwd(remote_dir_path)
                        except:
                            # Create directory if it doesn't exist
                            ftp.mkd(remote_dir_path)
                        
                        # Upload file
                        with open(local_path, 'rb') as file_obj:
                            ftp.storbinary(f'STOR {os.path.basename(remote_path)}', file_obj)
                        print(f"Uploaded: {local_path} to {remote_path}")
                    
                    except Exception as file_err:
                        logging.error(f"Error uploading {local_path}: {file_err}")
        
        # Close the connection
        ftp.quit()
        print("FTP upload completed successfully")
    
    except socket.gaierror:
        logging.error(f"Cannot resolve hostname: {ftp_host}")
    except socket.timeout:
        logging.error(f"Connection to {ftp_host} timed out")
    except ConnectionRefusedError:
        logging.error(f"Connection refused. Check host and port.")
    except ftplib.all_errors as ftp_err:
        logging.error(f"FTP Error: {ftp_err}")
    except Exception as e:
        logging.error(f"Unexpected error during FTP upload: {e}")

# Configuration
ftp_host = 'ftpupload.net'
ftp_user = 'if0_37009462'
ftp_pass = 'References001'
local_dir = 'www'
remote_dir = '/htdocs'

# Verbose Upload
print("Starting FTP Upload")
upload_files(ftp_host, ftp_user, ftp_pass, local_dir, remote_dir, timeout=60)