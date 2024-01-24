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
CONFIRM_RECIEVED_MESSAGE = 'Message recieved. Waiting for the model to run.'


class Server():

    # Connect server
    def __init__(self, host, port):
        self.server = socket.socket()
        self.server.bind((host, port))
        print(f'[STARTING] Server is starting...')
        self.connections = []

        # Start listening to server
        self.server.listen()
        print(f'[LISTENING] Server is listening on {host}:{port}')

    def __enter__(self):
        return self
    
    def __exit__(self, exception_type, exception_value, exception_traceback):
        for conn in self.connections:
            conn.close()
        self.server.close()

    def send(self, conn, message):
        msg = str(message).encode(FORMAT)
        msg_length = str(len(msg)).encode(FORMAT)
        msg_length += b' ' * (HEADER - len(msg_length))
        conn.send(msg_length)
        conn.send(msg)

    def recieve(self, conn):
        msg_length = conn.recv(HEADER).decode(FORMAT)
        if msg_length is not None:
            msg = conn.recv(int(msg_length)).decode(FORMAT)
            return msg
        else:
            return None
    
    # Determine what to do after client comes
    def handle_client(self, conn, addr):
        print(f'[NEW CLIENT] {addr} connected')

        connected = True
        while connected:
            try:
                # Get message
                msg = self.recieve(conn)
                print(f'[{addr}] {msg}')

                # Send the client a confirmation that the message was recieved
                self.send(conn, CONFIRM_RECIEVED_MESSAGE)
                
                if msg == DISCONNECT_MESSAGE:
                    connected = False
                else:
                    # model_parameters: str -> dict
                    model_parameters = eval(msg)

                    # Run model
                    pit_stops = call_model(model_parameters['model'],
                                           model_parameters['track'],
                                           model_parameters['tire_selection'],
<<<<<<< Updated upstream
                                           model_parameters['pit'])
=======
                                           model_parameters['percent'],
                                           model_parameters['pit']
                                           )
>>>>>>> Stashed changes
                    
                    # Send results to client
                    pit_stops_msg = ' '.join([str(lap) for lap in pit_stops])
                    self.send(conn, pit_stops_msg)

<<<<<<< Updated upstream
        # Lost connection unexpectedly with client (program closed)
        except ConnectionResetError:
            print(f'[LOST CONNECTION] {addr}')
            break
    print(f'[ACTIVE CONNECTIONS] {threading.active_count()-2}')
    conn.close()
=======
            # Lost connection unexpectedly with client (program closed)
            except ConnectionResetError:
                print(f'[LOST CONNECTION] {addr}')
                break

            except:
                pass
>>>>>>> Stashed changes

        print(f'[ACTIVE CONNECTIONS] {threading.active_count()-2}')
        conn.close()


if __name__ == '__main__':
    with Server(HOST, PORT) as server:

        # Handle each client that comes
        while True:
            conn, addr = server.server.accept()
            server.connections.append(conn)
            thread = threading.Thread(target=server.handle_client,
                                      args=(conn, addr)
                                      )
            thread.start()
            print(f'[ACTIVE CONNECTIONS] {threading.active_count()-1}')