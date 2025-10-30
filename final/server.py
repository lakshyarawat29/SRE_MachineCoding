import logging 
import threading 
import socketserver

HOST = '127.0.0.1'
PORT = 9999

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
    client_ip,client_port = self.client_address
    conn = self.request
    
    try:
      while True:
        data = conn.recv(1024).decode().strip()
        if not data:
          logging.warning(f"No Data Recieved... disconnecting")
          return 
        
        message = "Server Echoed Back: "+data;
        conn.sendall(message.encode("utf-8"))
        logging.info(f"Message Echoed to Client {client_ip}:{client_port}")
        
    except Exception as e:
      logging.error(f"Error Occured while echoing :: {e}")

with socketserver.ThreadingTCPServer((HOST,PORT),clientHandler) as s:
  logging.info(f"Server is connected {HOST}:{PORT} ...")
  s.serve_forever()