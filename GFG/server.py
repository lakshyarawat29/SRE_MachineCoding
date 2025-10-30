import logging 
import threading 
import socketserver

logging.basicConfig(
  level=logging.INFO,
  format="%(asctime)s [%(levelname)s] %(message)s",
  handlers=[
    logging.FileHandler("server.log"),
    logging.StreamHandler()
  ]
)

PORT = 9999
HOST = '127.0.0.1'

groups = {}
group_lock = threading.RLock()

class ClientHandler(socketserver.BaseRequestHandler):
  def handle(self):
    client_ip,client_port = self.client_address;
    conn = self.request
    
    conn.sendall(b"Enter the Group ID: \n")
    group_id = conn.recv(1024).decode().strip()
    if not group_id:
      conn.sendall(b"Incorrect GroupID.... dissocnneting")
      return
    
    with group_lock:
      if group_id not in groups:
        groups[group_id] = []
        logging.info(f"New Chat Group is created with gID: {group_id}")
        
    groups[group_id].append(conn)
    logging.info(f"Client {client_ip}:{client_port} joined group {group_id}")
      
    try:
      conn.sendall(f"Welcome to the group '{group_id}'!! Type messages below:\n".encode())
        
      while True:
        data = conn.recv(1024)
        if not data:
          break
        message = data.decode().strip()
        if not message:
          continue
          
        logging.info(f"[{group_id}] {client_ip}:{client_port} says: {message}")
        self.broadcast(message,conn,group_id)
          
    except Exception as e:
      logging.error(f"Connection Failed with {client_ip}:{client_port}:{e}")
        

  def broadcast(self,message,sender_conn,group_id):
    with group_lock:
      for conn in groups.get(group_id,[]):
        if conn is not sender_conn:
          try:
            conn.sendall((f"message: {message}"+ "\n").encode("utf-8"))
          except:
            pass
          
      
with socketserver.ThreadingTCPServer((HOST,PORT),ClientHandler) as s:
  logging.info(f"Server is conected on {HOST}:{PORT}")
  s.serve_forever()