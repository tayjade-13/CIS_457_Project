from email import message
from socket import *
import threading

serverPort = 12000
serverSocket = socket(AF_INET,SOCK_STREAM)

serverSocket.bind(('localhost',serverPort))
serverSocket.listen()
print('The server is ready to receive.')

client_list = []

#connectionSocket, addr = serverSocket.accept()
#client_list.append((connectionSocket, addr))
#print('Connection established with client ' + str(len(client_list)))

running = True

def recieve_message(connectionSocket, addr, client_list):
    global running
    while running:
        try:
            message = connectionSocket.recv(1024).decode()
            client_num = client_list.index((connectionSocket, addr)) + 1
            print('Client ' + str(client_num) + ': ' + message)
            #print("\nClient:", message)
            # if message == 'QUIT':
            #     print('Client ' + str(client_num) + ' has disconnected.')
            #     #client_list.remove((connectionSocket, addr))
            #     connectionSocket.close()
            #     exit()
        except:
            pass

def accept_connections():
    global client_list, running
    while running:
        connectionSocket, addr = serverSocket.accept()
        client_list.append((connectionSocket, addr))
        print('Connection established with client ' + str(len(client_list)))
        receive_thread = threading.Thread(target=recieve_message, args=(connectionSocket, addr, client_list))
        receive_thread.start()


# def send_reply():
#     global running
#     while running:
#         reply = input("Enter message to client: ")

#         if reply == "QUIT":
#             quit_reply = 'Server has disconnected.'
#             connectionSocket.send(quit_reply.encode())
#             running = False
#             connectionSocket.close()
#             serverSocket.close()
#             exit()

#         print('Server: ' + reply + '\n')
#         connectionSocket.send(reply.encode())

connections = threading.Thread(target=accept_connections)
#send = threading.Thread(target=send_reply)

connections.start()
#send.start()
connections.join()
#send.join()

serverSocket.close()
exit()

