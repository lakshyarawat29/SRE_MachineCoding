import socketserver
import logging
import subprocess

logging.basicConfig(
  level=logging.INFO,
  format="%(asctime)s [%(levelname)s] %(message)s",
  handlers=[
    logging.FileHandler("server.log"),
    logging.StreamHandler()
  ]
)

def execute_command(command):
  try:
    result = subprocess.run(command,shell=True,capture_output=True,text=True)
    if result.returncode == 0:
      return result.stdout
    else:
      return result.stderr
  
  except Exception as e:
    logging.error(f"Error Execting the command {command}:{e}")
    return f"Error: {str(e)}"

class clientHandler(socketserver.BaseRequestHandler):
  def handle(self):
    print(self)
    client_ip,client_port = self.client_address
    while True:
      try:
        data = self.request.recv(1024).strip()
        if not data:
          logging.warning(f"Client {client_ip}:{client_port} Disconnected.")
          break;
        
        command = data.decode()
        logging.info(f"Recieved from {client_ip}:{client_port}: {command}")
        result = execute_command(command)
        self.request.sendall(result.encode())
        
      except ConnectionResetError:
        logging.error(f"Connection reset by {client_ip}:{client_port}")
        break;
      
      

PORT = 9999
HOST = '127.0.0.1'


with socketserver.ThreadingTCPServer((HOST,PORT),clientHandler) as server:
  logging.info(f"Server is listening on {HOST}:{PORT}")
  server.serve_forever()
        
        