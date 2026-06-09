import socket
import json
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature

def main():
    print("=== Application 3: Receiver and Verifier ===")
    
    # Listen on port 6001
    listen_host = '127.0.0.1'
    listen_port = 6001
    
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_sock:
        server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_sock.bind((listen_host, listen_port))
        server_sock.listen(1)
        print(f"Listening for connections on {listen_host}:{listen_port}...")
        
        conn, addr = server_sock.accept()
        with conn:
            print(f"\n[+] Connection received from Proxy at {addr}")
            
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
                message = payload.get('message', '')
                sig_hex = payload.get('signature', '')
                pem_public_key = payload.get('public_key', '')
                
                print("\n--- Received Data ---")
                print(f"Message: {message}")
                print(f"Signature (hex): {sig_hex[:64]}...")
                
                print("\nLoading public key and verifying signature...")
                
                # Load the public key
                public_key = serialization.load_pem_public_key(
                    pem_public_key.encode('utf-8')
                )
                
                # Convert signature hex back to bytes
                signature_bytes = bytes.fromhex(sig_hex)
                message_bytes = message.encode('utf-8')
                
                # Verify the signature
                try:
                    public_key.verify(
                        signature_bytes,
                        message_bytes,
                        padding.PSS(
                            mgf=padding.MGF1(hashes.SHA256()),
                            salt_length=padding.PSS.MAX_LENGTH
                        ),
                        hashes.SHA256()
                    )
                    print("\n************************************************")
                    print("                 RESULT: VALID                 ")
                    print("  The signature is authentic and the message   ")
                    print("  has not been tampered with!                  ")
                    print("************************************************\n")
                except InvalidSignature:
                    print("\n************************************************")
                    print("              RESULT: INVALID!                 ")
                    print("  Tampering detected! The signature does not   ")
                    print("  match the provided message!                  ")
                    print("************************************************\n")
                    
            except ValueError as e:
                # E.g. invalid hex formatting in signature
                print(f"\n[-] Error processing the signature formatting: {e}")
                print("************************************************")
                print("              RESULT: INVALID!                 ")
                print("  Tampering detected! The signature is broken. ")
                print("************************************************\n")
            except Exception as e:
                print(f"\n[-] Error verifying data: {e}")

    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()
