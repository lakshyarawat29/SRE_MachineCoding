import socket

HOST = '127.0.0.1'
PORT = 9999

with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as s:
  s.connect((HOST,PORT))
  print(f"connected to server{HOST}:{PORT}")
  while True:
    message = input("Send to server (or 'quit' to exit): ")
    if message.lower() == 'quit':
      print("Closing Connection")
      break;
    
    s.sendall(message.encode())
    
    data = s.recv(1024)
    print(f"Server encoded: {data.decode()}")