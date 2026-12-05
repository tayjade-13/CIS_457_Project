from socket import *
import threading

serverPort = 12000
serverSocket = socket(AF_INET,SOCK_STREAM)

# Bonus: Demo your project using at least two different machines.
serverSocket.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)
serverSocket.bind(('0.0.0.0',serverPort))

serverSocket.listen()
print('The server is ready to receive.')

client_lock = threading.Lock()
send_lock = threading.Lock()


client_list = []
client_ids = {}
client_num = 0

running = True

#connectionSocket, addr = serverSocket.accept()
#client_list.append((connectionSocket, addr))
#print('Connection established with client ' + str(len(client_list)))



# Send message to all clients
def broadcast_message (message):
    with send_lock:    
        for connectionSocket, addr in client_list.copy():
            try:
                connectionSocket.sendall(message.encode())
            except OSError:
                pass

# Recieve message from clients
def recieve_message(connectionSocket, addr, current_client):
    global running

    try:
        with connectionSocket.makefile("r", encoding='utf-8') as reader:
            while running:
                message = reader.readline()
                if not message:
                    break

                message = message.rstrip('\n')

                if message == 'QUIT':
                    break

                elif message.startswith('/msg '):
                    parts = message.split(maxsplit =2 )

                    if len(parts) == 3 and parts[1].isdigit():
                        target_num = int(parts[1])
                        private_text = parts[2]

                        private_message(
                            current_client,
                            target_num,
                            private_text
                        )
                    else:
                        with send_lock:
                            connectionSocket.sendall('Invalid message\n'.encode())
                elif message.startswith("FILE|"):
                    parts = message.split("|", 3)

                    if len(parts) == 4:
                        target = parts[1]
                        file_name = parts [2]
                        file_data = parts [3]

                        if target == 'all' or target.isdigit():
                            relay_file(current_client, target, file_name, file_data)
                else:
                    full_message = ('Client ' + str(current_client) + ': ' + message)
                    #print (full_message)
                    broadcast_message (full_message + '\n')
    except OSError:
        pass

    finally:
        with client_lock:
            client_list.remove((connectionSocket, addr))
            client_ids.pop(current_client, None)

        connectionSocket.close()

        print('Client ' + str(current_client) + 'has disconnected.')

def accept_connections():
    global client_list, running, client_num

    while running:
        connectionSocket, addr = serverSocket.accept()

        with client_lock:
            client_num += 1
            current_client = client_num

            client_list.append((connectionSocket, addr))
            client_ids[current_client] = connectionSocket

        print('Client' + str(current_client) + 'joined the chat.')

        with send_lock:
            connectionSocket.sendall (('You are client ' + str(current_client) + '\n').encode())
        receive_thread = threading.Thread(target=recieve_message, args=(connectionSocket, addr, current_client))
        receive_thread.start()

# Private Message
def private_message (sender_num, target_num, message):
    with client_lock:
        sender = client_ids.get(sender_num)
        recipient = client_ids.get(target_num)

    try:
        with send_lock:
            if recipient is None:
                sender.sendall("Client not found \n".encode())
                return
            full_message = ('[Private] client ' + str(sender_num) + ' to client ' + str(target_num) + ': ' + message + '\n')
            
            recipient.sendall(full_message.encode())

            if sender_num != target_num:
                sender.sendall(full_message.encode())

    except OSError:
        pass

def relay_file (sender_num, target, file_name, file_data):
    with client_lock:
        sender = client_ids.get(sender_num)

        if target == 'all':
            recipients = []
            for num, sock in client_ids.items():
                if num != sender_num:
                    recipients.append(sock)
        else:
            recipient = client_ids.get(int(target))

            if recipient == None:
                recipients = []
            else:
                recipients = [recipient]

    file_message = ('FILE|' + str(sender_num) + '|' + file_name + '|' + file_data + '\n')

    with send_lock:
        if not recipients:
            sender.sendall('No recipient found\n'.encode())
            return

        for recipient in recipients:
            try:
                recipient.sendall(file_message.encode())
            except OSError:
                pass

''' def send_reply():
     global running
     while running:
         reply = input("Enter message to client: ")

         if reply == "QUIT":
             quit_reply = 'Server has disconnected.'
             connectionSocket.send(quit_reply.encode())
             running = False
             connectionSocket.close()
             serverSocket.close()
             exit()

         print('Server: ' + reply + '\n')
         connectionSocket.send(reply.encode())
'''
connections = threading.Thread(target=accept_connections)
#send = threading.Thread(target=send_reply)

connections.start()
#send.start()
connections.join()
#send.join()

serverSocket.close()
exit()

