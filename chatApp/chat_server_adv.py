import logging
import socketserver
import threading

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("server.log")
    ]
)

HOST = '127.0.0.1'
PORT = 9999

# Data structure: group -> (clients, chat_history)
groups = {}
groups_lock = threading.RLock()

class ClientHandler(socketserver.BaseRequestHandler):
    def handle(self):
        client_ip, client_port = self.client_address
        conn = self.request

        # Ask for group ID
        conn.sendall(b"Enter group ID: ")
        group_id = conn.recv(1024).decode().strip()

        if not group_id:
            conn.sendall(b"Invalid group ID. Disconnecting.\n")
            return

        with groups_lock:
            if group_id not in groups:
                groups[group_id] = ([], [])  # Empty list for clients and chat history
                logging.info(f"Created new group: {group_id}")

            clients, chat_history = groups[group_id]
            clients.append(conn)  # Add this client to the group
            logging.info(f"Client {client_ip}:{client_port} joined group {group_id}")

        # Send welcome message and previous chat history to the new client
        conn.sendall(f"Welcome to group '{group_id}'! Here is the chat history:\n".encode())

        with groups_lock:
            # Send all previous messages to the new client
            for message in chat_history:
                conn.sendall((message + "\n").encode())

        try:
            while True:
                data = conn.recv(1024)
                if not data:
                    break
                message = data.decode().strip()
                if not message:
                    continue

                logging.info(f"[{group_id}] {client_ip}:{client_port} says: {message}")
                self.broadcast(group_id, conn, f"[{client_ip}:{client_port}] {message}")

                # Store the message in the chat history for the group
                with groups_lock:
                    groups[group_id][1].append(f"[{client_ip}:{client_port}] {message}")

        except Exception as e:
            logging.error(f"Connection error with {client_ip}:{client_port}: {e}", exc_info=True)
        finally:
            # Remove client from group
            with groups_lock:
                clients, chat_history = groups[group_id]
                if conn in clients:
                    clients.remove(conn)
                    logging.info(f"Client {client_ip}:{client_port} left group {group_id}")
                    if not clients:
                        del groups[group_id]
                        logging.info(f"Group {group_id} deleted (empty).")

            conn.close()

    def broadcast(self, group_id, sender_conn, message):
        """Send message to all clients in the group except the sender."""
        with groups_lock:
            clients, _ = groups.get(group_id, ([], []))
            for conn in clients:
                if conn is not sender_conn:
                    try:
                        conn.sendall((message + "\n").encode("utf-8"))
                    except Exception:
                        # Ignore send errors, remove bad sockets later if needed
                        pass


with socketserver.ThreadingTCPServer((HOST, PORT), ClientHandler) as server:
    logging.info(f"Server is listening on {HOST}:{PORT}")
    server.serve_forever()