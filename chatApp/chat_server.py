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

groups = {}
groups_lock = threading.RLock()

class clientHandler(socketserver.BaseRequestHandler):
  def handle(self):
    client_ip,client_port = self.client_address
    conn = self.request
    
    conn.sendall(b"Enter the Group ID: \n")
    group_id = conn.recv(1024).decode().strip()
    
    if not group_id:
      conn.sendall(b"Invalid GroupID,Disconnecting\n")
      return
    
    with groups_lock:
      if group_id not in groups:
        groups[group_id] = []
        logging.info(f"Created new group: {group_id}")
      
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
        
        self.broadcast(group_id, conn, f"[{client_ip}:{client_port}] {message}")
        
    except Exception as e:
      logging.error(f"Connection error with {client_ip}:{client_port}: {e}", exc_info=True)
      
      
  def broadcast(self,group_id,sender_conn,message):
    with groups_lock:
      for conn in groups.get(group_id,[]):
        if conn is not sender_conn:
          try:
            conn.sendall((message+"\n").encode("utf-8"))
          except:
            pass


      
    # while True:
    #   try:
    #     data = self.request.recv(1024).strip();
    #     if not data:
    #       logging.warning(f"Client {client_ip}:{client_port} Disconnected")
    #       break;
        
    #     message = data.decode();
    #     logging.info(f"Message from Client is: {message}")
    #     print(type(message))
    #     self.request.sendall(("Message from Server: "+message+"\n").encode("utf-8"))
    
    #   except Exception as e:
    #     logging.error(f"Connetion reset failed")
    #     break
  

with socketserver.ThreadingTCPServer((HOST,PORT),clientHandler) as s:
  
  logging.info(f"Server is Listening on {HOST}:{PORT}")
  
  s.serve_forever();