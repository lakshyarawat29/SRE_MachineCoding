import logging 
import threading
import socketserver

logging.basicConfig(
  level=logging.INFO,
  format="%(asctime)s [%(levelname)s] %(message)s",
  handlers=[
    logging.FileHandler("Server.log"),
    logging.StreamHandler()
  ]
)


PORT = 9999
HOST = '127.0.0.1'

socketserver.ThreadingTCPServer.allow_reuse_address = True

class ClientHandler(socketserver.BaseRequestHandler):
  def handle(self):
    client_ip,client_port = self.client_address
    conn = self.request
    
    try:
      while True:
    
        data = conn.recv(1024).decode().strip()
        if not data:
          logging.info(f"Error fetching data from Client{client_ip}:{client_port}")
          return
    
        message = "Data Recieved from Server: "+data
        conn.sendall((message).encode())
        logging.info(f"Message sent to client:{client_ip}:{client_port}")
        
    except Exception as e:
      logging.error(f"Error Occured: {e}")        

with socketserver.ThreadingTCPServer((HOST,PORT),ClientHandler) as s:
  logging.info(f"File Tansfer Server is CONNECTED->{HOST}:{PORT} ")
  s.serve_forever()