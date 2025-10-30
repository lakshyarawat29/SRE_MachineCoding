import socket
HOST = '127.0.0.1'
PORT = 9999

with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
  s.bind((HOST,PORT))
  print(f"Server is Connected on {HOST}:{PORT} sucessfully!!!....")
  
  
  while True:
    data, addr = s.recvfrom(1024)
    if not data:
      continue
    
    print(f"Recieved Data from {addr}:{data.decode()}")
    s.sendto(data,addr);
      