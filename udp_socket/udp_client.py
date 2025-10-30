import socket
HOST = '127.0.0.1'
PORT = 9999

with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
  while True:
    message = input("Send to server (or 'quit' to exit): ")
    if message.lower() == 'quit':
      print("Exiting client");
      break
    
    s.sendto(message.encode(),(HOST,PORT))
    
    data,addr = s.recvfrom(1024)
    print(f"Server Echoed: {data.decode()}")