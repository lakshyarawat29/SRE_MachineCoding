import logging 
import threading
import socketserver


logging.basicConfig(
  level=logging.INFO,
  format="%(asctime)s [%(levelname)s] %(message)s",
  handlers=[
    logging.StreamHandler(),
    logging.FileHandler("Server.log")
  ]
)

HOST = '127.0.0.1'
PORT = 9999

class clientHandler(socketserver.BaseRequestHandler):
  def handle(self):
    #logic comes here
    try:
      header = self.request.recv(1024).decode().strip()
      if not header:
        return 
      
      parts = header.split()
      if len(parts) == 3 and parts[0] == 'UPLOAD':
        filename = parts[1]
        file_size = parts[2]
        logging.info(f"Recieving the File: {filename} from the client: {self.client_address[0]}")
        
        self.request.sendall(b"(ACK)Ready to Recieve File")
        
        bytes_recieved = 0
        with open(f"Uploaded_{filename}",'wb') as f:
          while bytes_recieved < file_size:
            chunck = self.request.recv(min(4096,file_size-bytes_recieved))
            if not chunck:
              break
            f.write(chunck)
            bytes_recieved+=len(chunck)
            
        logging.info(f"File:{filename} recieved successfully")
        self.request.sendall(b"File Recieved")
      
      else:
        self.request.sendall(b'ERROR: Invalid command format')
        logging.warning(f"Invalid header from {self.client_address}: {header}")
        
    except Exception as e:
      logging.error(f"Error Handling client{self.client_address}:{e}")
    

with socketserver.ThreadingTCPServer((HOST,PORT),clientHandler) as s:
  logging.info(f"Server is Connected with {HOST}:{PORT}")
  s.serve_forever()
  