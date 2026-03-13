#!/usr/bin/env python3
import socket
import os


def send_file(client_socket, filepath):
    try:
        if not os.path.exists(filepath):
            print("[-] File not found")
            return

        filename = os.path.basename(filepath)
        print(f"[*] Sending file: {filename}")

        client_socket.send(f"RECEIVE_FILE<{filename}>".encode())
        response = client_socket.recv(1024).decode()

        if response == "READY":
            with open(filepath, 'rb') as f:
                while True:
                    chunk = f.read(4096)
                    if not chunk:
                        break
                    client_socket.send(chunk)
            client_socket.send(b"FILE_TRANSFER_COMPLETE")
            print(f"[+] File sent successfully")
    except Exception as e:
        print(f"[-] Error: {e}")


def receive_file(client_socket, filename):
    try:
        print(f"[*] Receiving file: {filename}")
        with open(filename, 'wb') as f:
            while True:
                data = client_socket.recv(4096)
                if data.endswith(b"FILE_TRANSFER_COMPLETE"):
                    f.write(data[:-22])
                    break
                f.write(data)
        print(f"[+] File saved as: {filename}")
    except Exception as e:
        print(f"[-] Error: {e}")


def start():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(('0.0.0.0', 8080))
    s.listen(1)
    print("[*] Waiting...")

    client, addr = s.accept()
    print(f"[+] Connected to {addr}")
    print(client.recv(4096).decode())

    while True:
        cmd = input("> ").strip()
        if not cmd:
            continue

        if cmd == "exit":
            client.send(cmd.encode())
            break
        elif cmd.startswith("sendfile "):
            path = cmd[9:]
            send_file(client, path)
        elif cmd.startswith("grab "):  
            path = cmd[5:]
            client.send(f"SEND_FILE<{path}>".encode())
            filename = os.path.basename(path)
            receive_file(client, filename)
        else:
            client.send(cmd.encode())
            print(client.recv(8192).decode())

    client.close()
    s.close()


if __name__ == "__main__":
    start()