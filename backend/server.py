import socket
import threading
from backend import call_model

# Connection constants
HOST = socket.gethostbyname(socket.gethostname())
PORT = 5050

# Communication formats
HEADER = 64
FORMAT = 'utf-8'

# Default messages
DISCONNECT_MESSAGE = '!DISCONNECT'
CONFIRM_RECIEVED_MESSAGE = 'Message recieved. Waiting for the model to run.'.encode(FORMAT)
CONFIRM_RECIEVED_MESSAGE_LENGTH = str(len(CONFIRM_RECIEVED_MESSAGE)).encode(FORMAT)
CONFIRM_RECIEVED_MESSAGE_LENGTH += b' ' * (HEADER - len(CONFIRM_RECIEVED_MESSAGE_LENGTH))

# Determine what to do after client comes
def handle_client(conn, addr):
    print(f'[NEW CLIENT] {addr} connected')

    connected = True
    while connected:
        try:
            # Get message
            msg_length = conn.recv(HEADER).decode(FORMAT)
            if msg_length:
                msg = conn.recv(int(msg_length)).decode(FORMAT)
                print(f'[{addr}] {msg}')

                # Send the client a confirmation that the message was recieved
                conn.send(CONFIRM_RECIEVED_MESSAGE_LENGTH)
                conn.send(CONFIRM_RECIEVED_MESSAGE)
                
                if msg == DISCONNECT_MESSAGE:
                    connected = False
                else:
                    # model_parameters: str -> dict
                    model_parameters = eval(msg)

                    # Run model
                    pit_stops = call_model(model_parameters['track'],
                                           model_parameters['driver'],
                                           model_parameters['tire_selection'],
                                           model_parameters['percent'],
                                           model_parameters['pit'])
                    
                    # Send results to client
                    pit_stops_msg = ''.join([str(lap)+' ' for lap in pit_stops])
                    pit_stops_msg = pit_stops_msg[:-1].encode(FORMAT)
                    pit_stops_msg_length = str(len(pit_stops_msg)).encode(FORMAT)
                    pit_stops_msg_length += b' ' * (HEADER - len(pit_stops_msg_length))
                    conn.send(pit_stops_msg_length)
                    conn.send(pit_stops_msg)

        # Lost connection unexpectedly with client (program closed)
        except ConnectionResetError:
            print(f'[LOST CONNECTION] {addr}')
            break

    print(f'[ACTIVE CONNECTIONS] {threading.active_count()-2}')
    conn.close()

if __name__ == '__main__':
    with socket.socket() as server:
        # Connect to server
        server.bind((HOST, PORT))
        print(f'[STARTING] Server is starting...')

        # Start listening to server
        server.listen()
        print(f'[LISTENING] Server is listening on {HOST}:{PORT}')

        # Handle each client that comes
        while True:
            conn, addr = server.accept()
            thread = threading.Thread(target=handle_client, args=(conn, addr))
            thread.start()
            print(f'[ACTIVE CONNECTIONS] {threading.active_count()-1}')