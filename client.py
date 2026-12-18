import socket
import os

os.makedirs("downloads", exist_ok=True)

def receive_exact(sock, size):
    data = b""
    while len(data) < size:
        part = sock.recv(size - len(data))
        if not part:
            raise ConnectionError("Connection closed")
        data += part
    return data

print("\n1. Send Text")
print("2. Upload File")
print("3. Download File")

choice = input("Enter choice: ")

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client.connect(("10.11.8.141", 12345))

try:
    if choice == "1":
        client.sendall(b"T")

        message = input("Enter message: ").encode()
        client.sendall(len(message).to_bytes(8, "big"))
        client.sendall(message)

        print(client.recv(1024).decode())

    elif choice == "2":
        filename = input("Enter file path: ")

        if os.path.isfile(filename):
            name = os.path.basename(filename).encode()
            size = os.path.getsize(filename)

            client.sendall(b"U")
            client.sendall(len(name).to_bytes(4, "big"))
            client.sendall(name)
            client.sendall(size.to_bytes(8, "big"))

            with open(filename, "rb") as f:
                while True:
                    data = f.read(4096)
                    if not data:
                        break
                    client.sendall(data)

            print(client.recv(1024).decode())
        else:
            print("File not found!")

    elif choice == "3":
        filename = input("Enter file name to download: ")
        name = os.path.basename(filename).encode()

        client.sendall(b"D")
        client.sendall(len(name).to_bytes(4, "big"))
        client.sendall(name)

        status = receive_exact(client, 1)

        if status == b"\x01":
            size = int.from_bytes(receive_exact(client, 8), "big")
            path = os.path.join("downloads", name.decode())

            with open(path, "wb") as f:
                remaining = size
                while remaining:
                    data = client.recv(min(4096, remaining))
                    if not data:
                        raise ConnectionError("Download interrupted")
                    f.write(data)
                    remaining -= len(data)

            print("Downloaded successfully:", path)
        else:
            print("File not found on server!")

finally:
    client.close()