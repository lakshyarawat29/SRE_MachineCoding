import logging 
import threading 
import socketserver

HOST = '127.0.0.1'
PORT = 9999

global_store = {}
global_lock = threading.Lock()

logging.basicConfig(
  level=logging.INFO,
  format="%(asctime)s [%(levelname)s] %(message)s",
  handlers=[
    logging.FileHandler("server.log"),
    logging.StreamHandler()
  ]
)

class clientHandler(socketserver.BaseRequestHandler):
    
  def handle(self):
    client_id,client_port = self.client_address
    try:
      # while True:
      #   client_id,client_port = self.client_address
      #   logging.info(f"Connected to Client:{client_id}:{client_port}")
      #   conn = self.request
      
      #   data = conn.recv(1024).decode().strip()
      #   if not data:
      #     break
        
      #   conn.sendall((f"Message Recieved from Server:{data}\n").encode("utf-8"))
      #   logging.info(f"Message echoed to client {client_id}:{client_port}")
      
      
      self.KeyValueHandler()
    except Exception as e:
      logging.error(f"Error Occured echoing with Client : {client_id}: {client_port}: {e}")   
   
  def KeyValueHandler(self):
    self.request.sendall(b"Welcome to Key Value Pair(Redis)")
    
    while True:
      try:
        data = self.request.recv(1024).decode().strip()
        if not data:
          break
        parts = data.split();
        if len(parts) == 0:
          continue
        
        command = parts[0].upper()
        response = b'ERROR UNKNOWN COMMAND>>>\n'
        
        if command == "SET" and len(parts)>=3:
          key = parts[1]
          Value = ' '.join(parts[2:])
          with global_lock:
            global_store[key] = Value
          response = b'OK STORED\n'
          
        elif command == "GET" and len(parts) == 2:
          key = parts[1]
          with global_lock:
            value = global_store.get(key,"(nil)")
          response = f'{value}\n'.encode()
          
        elif command == "DELETE" and len(parts) == 2:
          key = parts[1]
          with global_lock:
            if key in global_store:
              del global_store[key]
              response = b'OK DELETED\n'
            else:
              response = b'ERROR: KEY NOT FOUND\n'
              
        
        
        self.request.sendall(response)
        
      except Exception as e:
        self.request.sendall(e)
        
    
with socketserver.ThreadingTCPServer((HOST,PORT),clientHandler) as s:
  logging.info(f"Server is Connected with {HOST}:{PORT}\n")
  s.serve_forever()