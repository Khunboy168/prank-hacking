import sys
import qrcode
import socket
import threading
import http.server
import socketserver
import os
import time

PORT = 8000

def get_local_ip():
    try:
        # Connect to a public DNS to get the local IP used for internet access
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except Exception:
        return "127.0.0.1"

def start_server(port):
    # Serve files from the current directory
    Handler = http.server.SimpleHTTPRequestHandler
    
    # Allow address reuse
    socketserver.TCPServer.allow_reuse_address = True
    
    with socketserver.TCPServer(("", port), Handler) as httpd:
        print(f"\n[Server] Local web server started at port {port}")
        print(f"[Server] Serving files from: {os.getcwd()}")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass

def generate_prank_qr():
    print("--- QR Code Prank Generator (Local Host Mode) ---")
    
    # 1. Get Local IP
    local_ip = get_local_ip()
    
    # 2. Find available port
    global PORT
    while True:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(("", PORT))
                # If we successfully bind, the port is free. Close and use it in server.
            break
        except OSError:
            print(f"[Info] Port {PORT} is busy, trying {PORT + 1}...")
            PORT += 1
    
    url = f"http://{local_ip}:{PORT}/prank.html"
    
    print(f"\n[Info] Your Local IP is: {local_ip}")
    print(f"[Info] The Prank URL will be: {url}")
    print("[Info] Make sure your phone is on the SAME Wi-Fi network!")

    # 3. Generate QR Code
    print(f"\nGenerating QR code for: {url}")
    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    filename = "hacking_prank_qr.png"
    img.save(filename)
    print(f"[Success] QR Saved as '{filename}'. Open it and scan with your phone.")

    # 4. Start Server in Background
    print("\n[Server] Starting local server... (Press Ctrl+C to stop)")
    server_thread = threading.Thread(target=start_server, args=(PORT,))
    server_thread.daemon = True
    server_thread.start()

    # Keep main thread alive
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping server...")

if __name__ == "__main__":
    generate_prank_qr()
