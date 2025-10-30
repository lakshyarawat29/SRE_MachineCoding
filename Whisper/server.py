import socketserver
import threading
import logging

HOST = '127.0.0.1'
PORT = 9999

# Global user map: username -> client socket
clients = {}
clients_lock = threading.Lock()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("chat_server.log"),
        logging.StreamHandler()
    ]
)

# Broadcast to all clients except the sender
def broadcast(message, sender_socket=None):
    with clients_lock:
        for conn in clients.values():
            if conn != sender_socket:
                try:
                    conn.sendall(message.encode())
                except:
                    pass  # Ignore broken pipes

class ClientHandler(socketserver.BaseRequestHandler):
    def handle(self):
        conn = self.request
        addr = self.client_address

        try:
            conn.sendall(b'Enter username: ')
            username = conn.recv(1024).decode().strip()
            if not username:
                conn.sendall(b'Invalid username. Disconnecting.\n')
                return

            with clients_lock:
                if username in clients:
                    conn.sendall(b'Username already taken. Disconnecting.\n')
                    return
                clients[username] = conn

            broadcast(f"SYSTEM: {username} has joined.\n", conn)
            logging.info(f"{username} connected from {addr}")

            conn.sendall(b'Welcome! Type /list for users, /w <user> <msg> to whisper.\n')

            while True:
                message = conn.recv(1024).decode().strip()
                if not message:
                    break

                # Whisper
                if message.startswith('/w '):
                    parts = message.split(maxsplit=2)
                    if len(parts) < 3:
                        conn.sendall(b'Usage: /w <user> <message>\n')
                        continue
                    target_user, msg = parts[1], parts[2]
                    with clients_lock:
                        target_socket = clients.get(target_user)
                    if target_socket:
                        whisper_msg = f"[Whisper from {username}]: {msg}\n"
                        target_socket.sendall(whisper_msg.encode())
                        conn.sendall(f"[Whisper to {target_user}]: {msg}\n".encode())
                    else:
                        conn.sendall(b'User not found.\n')

                # List users
                elif message == '/list':
                    with clients_lock:
                        user_list = ", ".join(clients.keys())
                    conn.sendall(f"Users: {user_list}\n".encode())

                # Broadcast
                else:
                    broadcast(f"[{username}]: {message}\n", conn)

        except Exception as e:
            logging.error(f"Error with client {addr}: {e}")

        finally:
            # Remove user on disconnect
            with clients_lock:
                if username in clients:
                    del clients[username]
            broadcast(f"SYSTEM: {username} has left.\n")
            logging.info(f"{username} disconnected.")
            conn.close()


with socketserver.ThreadingTCPServer((HOST, PORT), ClientHandler) as server:
  logging.info(f"Chat server running on {HOST}:{PORT}")
  server.serve_forever()
