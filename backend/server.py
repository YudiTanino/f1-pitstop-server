import socket
import threading

from backend import call_model, get_drivers, get_total_laps, get_tracks

# Connection constants
HOST = socket.gethostbyname(socket.gethostname())
PORT = 5050

# Communication formats
HEADER = 64
FORMAT = 'utf-8'

# Default messages
DISCONNECT_MESSAGE = '!DISCONNECT'
CONFIRM_RECIEVED_MESSAGE = 'Message recieved'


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
        
    def get_total_laps(self, conn, track):
        total_laps = get_total_laps(track)
        self.send(conn, total_laps)
        print(f'[OUTPUT] {total_laps}')
    
    def get_tracks(self, conn):
        tracks = get_tracks()
        self.send(conn, tracks)
        print(f'[OUTPUT] {tracks}')
    
    def get_drivers(self, conn):
        drivers = get_drivers()
        self.send(conn, drivers)
        print(f'[OUTPUT] {drivers}')
        
    def call_model(self, conn, msg):
        # model_parameters: str -> dict
        model_parameters = eval(msg)

        # Run model
        try:
            output = call_model(model_parameters['track'],
                                model_parameters['driver'],
                                model_parameters['tire_selection'],
                                model_parameters['percent'],
                                model_parameters['pit']
                                )
        except KeyError as e:
            print(f'[ERROR] No available data for tire: {e}')
            self.send(conn, f'ValueError({e})')
        # Send output to client
        self.send(conn, str(output))
        print(f'[OUTPUT] {output}')
    
    # Determine what to do after client comes
    def handle_client(self, conn, addr):
        print(f'[NEW CLIENT] {addr} connected')

        connected = True
        while connected:
            try:
                # Recieve the function to call
                fun = self.recieve(conn)
                print(f'[{addr}] {fun}')

                # Send the client a confirmation that the message was recieved
                self.send(conn, CONFIRM_RECIEVED_MESSAGE)
                
                if fun == DISCONNECT_MESSAGE:
                    connected = False

                elif fun == 'call_model':
                    # Recieve the json parameters
                    msg = self.recieve(conn)
                    print(f'[{addr}] {msg}')
                    self.send(conn, CONFIRM_RECIEVED_MESSAGE)

                    # Run the model
                    self.call_model(conn, msg)

                elif fun == 'get_total_laps':
                    # Recieve the parameters
                    track = self.recieve(conn)
                    print(f'[{addr}] {track}')
                    self.send(conn, CONFIRM_RECIEVED_MESSAGE)

                    # Run the function
                    self.get_total_laps(conn, track)

                elif fun == 'get_tracks':
                    # Run the function
                    self.get_tracks(conn)

                elif fun == 'get_drivers':
                    # Run the function
                    self.get_drivers(conn)

                else:
                    print('Unknown function')

            # Lost connection unexpectedly with client (program closed)
            except ConnectionResetError:
                print(f'[LOST CONNECTION] {addr}')
                break
            except:
                pass
            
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