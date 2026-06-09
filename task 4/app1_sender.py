import socket
import json
# pyrefly: ignore [missing-import]
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives import serialization

def main():
    print("=== Application 1: Sender ===")
    print("Generating RSA key pair (this might take a second)...")
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    public_key = private_key.public_key()
    
    # Serialize public key to send
    pem_public_key = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    ).decode('utf-8')

    print("\n--- Ready ---")
    message = input("Enter a message to send: ")
    message_bytes = message.encode('utf-8')

    print("\nComputing SHA-256 hash and signing the message...")
    signature = private_key.sign(
        message_bytes,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )
    signature_hex = signature.hex()

    print(f"Signature (hex): {signature_hex[:64]}...")

    payload = {
        "message": message,
        "signature": signature_hex,
        "public_key": pem_public_key
    }
    json_data = json.dumps(payload)

    # Connect to App 2 (Proxy) on port 6000
    host = '127.0.0.1'
    port = 6000

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((host, port))
            s.sendall(json_data.encode('utf-8'))
            print(f"\n[+] Successfully sent data to proxy at {host}:{port}")
    except ConnectionRefusedError:
        print(f"\n[-] Failed to connect to App 2 on port {port}. Is App 2 running?")
        
    input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()
