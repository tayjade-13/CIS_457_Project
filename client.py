import base64
import os
from io import StringIO
import sys
from socket import *
import threading

# Bonus: Demo your project using at least two different machines.
serverName = input('Enter server IP (Enter for localhost): ')

if not serverName:
    serverName = 'localhost'

serverPort = 12000
clientSocket = socket(AF_INET, SOCK_STREAM)

clientSocket.connect((serverName, serverPort))

running = True


# Send messages to the server
def send_message():
    global running

    try:
        while running:

            message = input()

            if not running:
                break

            if message == "QUIT":
                clientSocket.sendall((message + '\n').encode())
                break

            # Bonus: Send a file
            elif message.startswith('/file '):
                parts = message.split(maxsplit=2)

                if len(parts) == 3:
                    target = parts[1]
                    filename = parts[2]
                    print(filename)

                    if target == 'all' or target.isdigit():
                        send_file(target, filename)
                    else:
                        print('Invalid client number')
                else:
                    print("Usage: /file (client_number or all) filepath without quotes")

            else:
                clientSocket.sendall((message + '\n').encode())

    except OSError:
        pass

    finally:
        running = False

        try:
            clientSocket.shutdown(SHUT_RDWR)
        except OSError:
            pass

        clientSocket.close()

def send_file(target, filepath):
    filepath = os.path.expanduser(filepath)

    # if not os.path.isfile(filepath):
    #     print('File not found')
    #     return

    try:
        with open(filepath, 'rb') as file:
            file_data = file.read()

        filename = os.path.basename(filepath)

        encoded_data = base64.b64encode(file_data).decode()
        encoded_filename = base64.b64encode(filename.encode()).decode()

        message = (
            'FILE|' + str(target)
            + '|' + encoded_filename
            + '|' + encoded_data
        )

        clientSocket.sendall((message + '\n').encode())

        print('File sent to server: ' + filename)

    except OSError:
        print('Error sending file')

def received(message):
    parts = message.split('|', 3)

    if len(parts) != 4:
        print('Invalid file message')
        return

    try:
        sender = parts[1]

        filename = base64.b64decode(parts[2], validate=True).decode()
        filename = os.path.basename(filename)

        if filename in ('', '.', '..'):
            print('Invalid filename')
            return

        file_data = base64.b64decode(parts[3], validate=True)

        os.makedirs('received_files', exist_ok=True)
        filepath = os.path.join('received_files', filename)

        with open(filepath, 'xb') as file:
            file.write(file_data)

        print('File received from client ' + sender)
        print('Saved to ' + filepath)

    except FileExistsError:
        print('File already exists')

    except (OSError, ValueError):
        print('Error while receiving file')


def receive_reply():
    global running

    try:
        with clientSocket.makefile('r', encoding='utf-8') as reader:
            while running:
                reply = reader.readline()

                if not reply:
                    break

                reply = reply.rstrip('\n')

                if reply.startswith('FILE|'):
                    received(reply)

                else:
                    print('\n' + reply)

    except OSError:
        pass

    finally:
        running = False
        print('Disconnected from server')


send = threading.Thread(target=send_message)
receive = threading.Thread(target=receive_reply, daemon=True)

send.start()
receive.start()
send.join()
