import socket
import subprocess
import platform
import ipaddress
import time

def run_shell_command(command):
    """Run shell command and return output"""
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        return result.stdout.strip()
    except Exception as e:
        return f"Error running command: {e}"

def advanced_network_diagnostic():
    """Comprehensive network connectivity diagnostic"""
    print("🔍 Advanced Network Connectivity Diagnostic 🔍")
    
    # FTP Server Details
    ftp_host = 'ftpupload.net'
    ftp_ip = '18.204.152.241'
    ftp_port = 21

    # Validate IP Address
    try:
        ip = ipaddress.ip_address(ftp_ip)
        print(f"✅ IP Address Validation: {ftp_ip} is valid")
    except ValueError:
        print("❌ Invalid IP Address")
        return

    # DNS Resolution Test
    try:
        socket.gethostbyname(ftp_host)
        print(f"✅ DNS Resolution: {ftp_host} resolves successfully")
    except socket.gaierror:
        print("❌ DNS Resolution Failed")

    # Network Interface Details
    print("\n📡 Network Interfaces:")
    if platform.system() == "Darwin":
        interfaces = run_shell_command("ifconfig | grep 'inet ' | grep -v '127.0.0.1'")
    elif platform.system() == "Linux":
        interfaces = run_shell_command("ip addr | grep 'inet ' | grep -v '127.0.0.1'")
    else:
        interfaces = "Unsupported OS"
    print(interfaces)

    # Advanced Socket Connection Test
    print("\n🌐 Socket Connection Tests:")
    connection_methods = [
        ('Direct Socket', lambda: socket.create_connection((ftp_ip, ftp_port), timeout=10)),
        ('Hostname Socket', lambda: socket.create_connection((ftp_host, ftp_port), timeout=10))
    ]

    for method_name, connection_func in connection_methods:
        try:
            start_time = time.time()
            with connection_func() as sock:
                end_time = time.time()
                print(f"✅ {method_name} Connection Successful")
                print(f"   Connection Time: {(end_time - start_time)*1000:.2f} ms")
                sock.close()
        except socket.timeout:
            print(f"❌ {method_name} Connection Timed Out")
        except ConnectionRefusedError:
            print(f"❌ {method_name} Connection Refused")
        except Exception as e:
            print(f"❌ {method_name} Connection Error: {e}")

    # Detailed Routing Information
    print("\n🛤️ Routing Diagnostics:")
    routing_cmds = {
        "Darwin": f"route get {ftp_ip}",
        "Linux": f"ip route get {ftp_ip}"
    }
    
    routing_cmd = routing_cmds.get(platform.system(), "Unsupported OS")
    if routing_cmd != "Unsupported OS":
        routing_info = run_shell_command(routing_cmd)
        print(routing_info)

    # Network Path Diagnostics
    print("\n📍 Network Path Analysis:")
    try:
        # Use subprocess to run traceroute with a reasonable timeout
        traceroute_cmd = f"traceroute -w 2 -m 15 {ftp_ip}"
        traceroute_result = subprocess.run(traceroute_cmd, shell=True, capture_output=True, text=True, timeout=30)
        print(traceroute_result.stdout)
    except subprocess.TimeoutExpired:
        print("Traceroute timed out")
    except Exception as e:
        print(f"Traceroute error: {e}")

if __name__ == "__main__":
    advanced_network_diagnostic()