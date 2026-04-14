import socket
import threading
import json
import os

HOST = '127.0.0.1'
PORT = 55555
USER_FILE = "users.json"

class ChatServer:
    def __init__(self):
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server.bind((HOST, PORT))
        self.server.listen()

        print(f"🚀 Server running on {HOST}:{PORT}")

        self.clients = {}
        self.users = self.load_users()

        self.accept_connections()

    def load_users(self):
        try:
            if os.path.exists(USER_FILE):
                with open(USER_FILE, "r") as f:
                    return json.load(f)
        except:
            print("⚠️ Error loading users.json")
        return {}

    def save_users(self):
        try:
            with open(USER_FILE, "w") as f:
                json.dump(self.users, f)
        except:
            print("⚠️ Error saving users.json")

    def broadcast(self, msg):
        for client in list(self.clients):
            try:
                client.send(json.dumps(msg).encode())
            except:
                pass

    def handle_client(self, client):
        while True:
            try:
                data = client.recv(4096).decode()
                if not data:
                    break

                msg = json.loads(data)
                t = msg.get("type")

                # REGISTER
                if t == "register":
                    u = msg.get("username")
                    p = msg.get("password")

                    if not u or not p:
                        client.send(json.dumps({"type": "register_failed"}).encode())
                        continue

                    if u in self.users:
                        client.send(json.dumps({"type": "register_failed"}).encode())
                    else:
                        self.users[u] = p
                        self.save_users()
                        client.send(json.dumps({"type": "register_success"}).encode())

                # LOGIN
                elif t == "login":
                    u = msg.get("username")
                    p = msg.get("password")

                    if self.users.get(u) == p:
                        self.clients[client] = u
                        client.send(json.dumps({
                            "type": "login_success",
                            "username": u
                        }).encode())
                    else:
                        client.send(json.dumps({"type": "login_failed"}).encode())

                # MESSAGE
                elif t == "message":
                    user = self.clients.get(client)
                    text = msg.get("text")

                    if user and text:
                        self.broadcast({
                            "type": "message",
                            "username": user,
                            "text": text
                        })

            except Exception as e:
                print("❌ Server Error:", e)
                break

        if client in self.clients:
            del self.clients[client]

        client.close()

    def accept_connections(self):
        while True:
            client, addr = self.server.accept()
            print(f"✅ Connected: {addr}")
            threading.Thread(target=self.handle_client, args=(client,), daemon=True).start()


if __name__ == "__main__":
    ChatServer()