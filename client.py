import socket
import threading
import json
import tkinter as tk
from tkinter import messagebox

HOST = '127.0.0.1'
PORT = 55555

class ChatClient:
    def __init__(self):
        self.sock = None
        self.connected = False
        self.username = None

        self.root = tk.Tk()
        self.root.geometry("500x700")
        self.root.configure(bg="#1e1e2f")
        self.root.title("Chat App")

        self.connect_server()
        self.login_screen()

        self.root.mainloop()

    # ---------------- CONNECT SERVER ----------------
    def connect_server(self):
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((HOST, PORT))
            self.connected = True
        except Exception as e:
            messagebox.showerror("Error", "Server not running!")
            print("Connection Error:", e)

    # ---------------- LOGIN UI ----------------
    def login_screen(self):
        self.clear()

        frame = tk.Frame(self.root, bg="#1e1e2f")
        frame.pack(expand=True)

        tk.Label(frame, text="Welcome 👋",
                 fg="white", bg="#1e1e2f",
                 font=("Arial", 20, "bold")).pack(pady=30)

        self.u = tk.Entry(frame, width=35, font=("Arial", 14))
        self.u.pack(pady=15)
        self.u.focus_set()

        self.p = tk.Entry(frame, show="*", width=35, font=("Arial", 14))
        self.p.pack(pady=15)

        tk.Button(frame, text="Login",
                  bg="#4CAF50", fg="white",
                  width=25, command=self.login).pack(pady=10)

        tk.Button(frame, text="Register",
                  bg="#2196F3", fg="white",
                  width=25, command=self.register).pack(pady=5)

    def register(self):
        self.send_auth("register")

    def login(self):
        self.send_auth("login")

    def send_auth(self, t):
        if not self.connected:
            messagebox.showerror("Error", "Not connected to server")
            return

        try:
            msg = {
                "type": t,
                "username": self.u.get().strip(),
                "password": self.p.get().strip()
            }

            self.sock.send(json.dumps(msg).encode())

            # Start listener for response
            threading.Thread(target=self.receive_auth_response, daemon=True).start()

        except Exception as e:
            messagebox.showerror("Error", "Server disconnected! Restart server.")
            print("Client Error:", e)
            self.connected = False

    def receive_auth_response(self):
        try:
            data = self.sock.recv(4096).decode()
            msg = json.loads(data)

            t = msg.get("type")

            if t == "register_success":
                messagebox.showinfo("Success", "Registered successfully!")

            elif t == "register_failed":
                messagebox.showerror("Error", "Username already exists")

            elif t == "login_success":
                self.username = msg.get("username")
                self.root.after(0, self.chat_screen)

            elif t == "login_failed":
                messagebox.showerror("Error", "Invalid login")

        except Exception as e:
            print("Receive Error:", e)

    # ---------------- CHAT UI ----------------
    def chat_screen(self):
        self.clear()

        self.root.title(f"{self.username} - Chat App")

        frame = tk.Frame(self.root, bg="#1e1e2f")
        frame.pack(expand=True, fill="both")

        # HEADER
        tk.Label(frame, text=f"💬 {self.username}'s Chat",
                 bg="#2c2f48", fg="white",
                 font=("Arial", 14, "bold")).pack(fill="x")

        # CHAT BOX
        self.chat_box = tk.Text(frame, bg="#1a1a2e", fg="white",
                                font=("Arial", 12), state='disabled')
        self.chat_box.pack(expand=True, fill="both", padx=10, pady=10)

        # INPUT AREA
        bottom = tk.Frame(frame, bg="#1e1e2f")
        bottom.pack(fill="x")

        self.msg_entry = tk.Entry(bottom, font=("Arial", 12))
        self.msg_entry.pack(side="left", fill="x", expand=True, padx=5, pady=5)

        send_btn = tk.Button(bottom, text="Send 🚀",
                             bg="#4CAF50", fg="white",
                             command=self.send_message)
        send_btn.pack(side="right", padx=5)

        # ENTER KEY SEND
        self.root.bind("<Return>", lambda event: self.send_message())

        # Start message listener
        threading.Thread(target=self.receive_messages, daemon=True).start()

    def send_message(self):
        if not self.connected:
            messagebox.showerror("Error", "Disconnected from server")
            return

        msg = self.msg_entry.get().strip()
        if msg:
            try:
                self.sock.send(json.dumps({
                    "type": "message",
                    "text": msg
                }).encode())

                self.msg_entry.delete(0, tk.END)

            except Exception as e:
                messagebox.showerror("Error", "Failed to send message")
                print("Send Error:", e)
                self.connected = False

    def receive_messages(self):
        while True:
            try:
                data = self.sock.recv(4096).decode()
                if not data:
                    break

                msg = json.loads(data)

                if msg.get("type") == "message":
                    user = msg.get("username")
                    text = msg.get("text")

                    self.root.after(0, lambda: self.display_message(user, text))

            except Exception as e:
                print("Receive Error:", e)
                break

    def display_message(self, user, text):
        self.chat_box.config(state='normal')

        if user == self.username:
            self.chat_box.insert(tk.END, f"\n🟢 You: {text}\n")
        else:
            self.chat_box.insert(tk.END, f"\n🔵 {user}: {text}\n")

        self.chat_box.config(state='disabled')
        self.chat_box.see(tk.END)

    # ---------------- UTIL ----------------
    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()


if __name__ == "__main__":
    ChatClient()