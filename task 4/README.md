# RSA Digital Signature Simulation

This project implements an RSA digital signature scheme to demonstrate how data integrity and authentication are protected in transit. It consists of three separate Python applications that communicate sequentially using TCP sockets.

## Components

1. **app1_sender.py (Sender)**: Generates a 2048-bit RSA key pair, prompts the user for a message, computes its SHA-256 hash, and signs it using the RSA private key (with PSS padding). It then sends the message, the digital signature, and its public key as a JSON payload to the Proxy over port `5000`.
2. **app2_proxy.py (Man-in-the-Middle Proxy)**: Intercepts the data from the Sender and provides an interactive menu allowing the user to either forward the data normally, tamper with the message text, or tamper with the digital signature. It forwards the payload to the Receiver over port `5001`.
3. **app3_receiver.py (Verifier)**: Receives the payload, decrypts the signature using the provided public key to reveal the original hash, independently computes the hash of the received message, and compares the two. If they match, the signature is VALID. If not, it rejects the message as INVALID.

## The Theory: How Tampering Affects Verification

### The Signing Process
- **Hashing**: The sender passes the original message through a cryptographic hash function (SHA-256), producing a fixed-size digest that uniquely represents the message.
- **Signing**: The sender encrypts this hash digest using their **RSA private key**. This encrypted hash becomes the **digital signature**.

### The Verification Process
- The recipient uses the sender's **RSA public key** to decrypt the digital signature. This reveals the original hash computed by the sender.
- The recipient then takes the received plaintext message and independently computes its hash using SHA-256.
- The recipient compares the decrypted hash with the newly computed hash. If they match perfectly, it proves that the sender had the private key (Authentication) and the message was not altered (Integrity).

### The Tampering Effect
- **Tampering with the Message**: If the proxy changes the message text (e.g., "Pay $100" to "Pay $900"), the recipient's independently computed hash will be completely different from the hash hidden inside the signature. Verification fails.
- **Tampering with the Signature**: If the proxy modifies the signature directly, decrypting it with the public key will either fail (padding error) or produce a hash that doesn't match the message's hash. Verification fails.
- The avalanche effect of SHA-256 guarantees that any slight modification to the data in transit will instantly alert the receiver to the tampering.

---

## Prerequisites
 
python -m pip install cryptography



You need the `cryptography` library installed.
```bash
pip install cryptography
```

## How to Run

You must run the applications in reverse order so the socket listeners are ready to accept connections. Open **three separate terminal windows**.

**Terminal 1:**
```bash
python app3_receiver.py
```

**Terminal 2:**
```bash
python app2_proxy.py
```

**Terminal 3:**
```bash
python app1_sender.py
```

Follow the interactive prompts in the Sender terminal to send a message, and use the Proxy terminal to select whether you want to tamper with the data in transit. Check the Receiver terminal to see the verification results!
