import socket
HOST = '127.0.0.1'
PORT = 9999

with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as s:
  s.bind((HOST,PORT))
  s.listen()
  print(f"Server is Live and Listening on {HOST}:{PORT}....")
  
  conn,addr = s.accept()
  
  with conn:
    print(f"Connected to Client with Addr{addr}")
    
    while True:
      data = conn.recv(1024)
      if not data:
        print("Client disconnected")
        break;
      
      print(f"Recieved Chat: {data.decode()}")
      
      conn.sendall(data)