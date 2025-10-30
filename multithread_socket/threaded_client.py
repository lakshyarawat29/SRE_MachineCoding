import socket 
import logging
import time
import threading
import subprocess

logging.basicConfig(
  level = logging.INFO,
  format="%(asctime)s [%(levelname)s] %(message)s",
  handlers=[
    logging.StreamHandler()
  ]
)

def send_heartbeat(client_socket):
  while True:
    try:
      client_socket.sendall(b"Heartbeat PING")
      logging.info("Sent heartbeat:HEARTBEAT_PING")
      time.sleep(15)
    
    except (BrokenPipeError,ConnectionResetError):
      logging.error("Server Connection Lost....")
      break
    
    
    
def listen_to_server(client_server):
  while True:
    try:
      data = client_server.recv(1024)
      if not data:
        logging.warning("Server disconnected")
        break
      
      logging.info(f"SERVER_MSG:{data.decode()}")
    except Exception as e:
      logging.error(f"Error occure while listening to server: {e}")
      break
    

def run_system_command(command):
  try:
    result = subprocess.run(command,shell=True,capture_output=True,text=True)
    if result.returncode == 0:
      return result.stdout
    else:
      return result.stderr
    
  except Exception as e:
    logging.error(f"Error running comand '{command}:{e}")
    return f"Error: {str(e)}"

def main():
  HOST = '127.0.0.1'
  PORT = 9999
  
  with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as s:
    try:
      s.connect((HOST,PORT))
      logging.info(f"Connected to server{HOST}:{PORT}")
      
      
      heartbeat_thread = threading.Thread(target=send_heartbeat,args=(s,),daemon=True)
      heartbeat_thread.start()
      
      listener_thread = threading.Thread(target=listen_to_server,args=(s,),daemon=True)
      listener_thread.start();
      
      
      while True:
        message = input("Enter command to send (or 'exit' to exit the program)")
        
        if message.lower() == 'exit':
          logging.info("Exiting the connection")
          break
        
        if message.startswith("!"):
          command = message[1:]
          output = run_system_command(command)
          logging.info(f"Command output:{output}")
          s.sendall(output.encode())
          
        else:
          try:
            s.sendall(message.encode())
        
          except Exception as e:
            logging.error(f"Error Message : {e}")
            break
      
    except Exception as e:
      logging.error(f"Failed to connect to server:{e}")

if __name__ == "__main__":
  main()


        
      