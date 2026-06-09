import socket
import json

def main():
    print("=== Application 2: Tampering Proxy ===")
    
    # Listen on port 6000
    listen_host = '127.0.0.1'
    listen_port = 6000
    
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_sock:
        server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_sock.bind((listen_host, listen_port))
        server_sock.listen(1)
        print(f"Listening for connections on {listen_host}:{listen_port}...")
        
        conn, addr = server_sock.accept()
        with conn:
            print(f"\n[+] Connection received from Sender at {addr}")
            
            # Read data (we might need a loop if the payload is large)
            data_chunks = []
            while True:
                chunk = conn.recv(8192)
                if not chunk:
                    break
                data_chunks.append(chunk)
            
            data = b"".join(data_chunks)
            if not data:
                return
            
            try:
                payload = json.loads(data.decode('utf-8'))
                print("\n--- Intercepted Payload ---")
                print(f"Message: {payload.get('message')}")
                sig_hex = payload.get('signature', '')
                print(f"Signature (hex): {sig_hex[:64]}...")
                
                print("\n--- Tamper Menu ---")
                print("1. Do not tamper (Forward as is)")
                print("2. Tamper with the Message")
                print("3. Tamper with the Signature")
                
                choice = input("Select an option (1-3): ")
                
                if choice == '2':
                    new_msg = input(f"Enter a new message (original was '{payload['message']}'): ")
                    payload['message'] = new_msg
                    print("Message tampered!")
                elif choice == '3':
                    print("\nEnter a new signature (hex) or just press Enter to randomly corrupt the current one:")
                    new_sig = input("> ")
                    if new_sig.strip():
                        payload['signature'] = new_sig.strip()
                    else:
                        # Corrupt by changing the last character of the hex string
                        corrupt_char = '0' if sig_hex[-1] != '0' else '1'
                        payload['signature'] = sig_hex[:-1] + corrupt_char
                    print("Signature tampered!")
                else:
                    print("Forwarding without tampering.")
                
                # Forward to App 3 on port 6001
                forward_host = '127.0.0.1'
                forward_port = 6001
                
                forward_data = json.dumps(payload)
                
                try:
                    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_sock:
                        client_sock.connect((forward_host, forward_port))
                        client_sock.sendall(forward_data.encode('utf-8'))
                        print(f"\n[+] Forwarded data to App 3 at {forward_host}:{forward_port}")
                except ConnectionRefusedError:
                    print(f"\n[-] Failed to connect to App 3 on port {forward_port}. Is App 3 running?")
                    
            except Exception as e:
                print(f"Error processing or forwarding data: {e}")
                
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()
