import socket
import threading
import json

from backend import call_model, get_drivers, get_total_laps, get_tracks

# Connection constants
HOST = socket.gethostbyname(socket.gethostname())
PORT = 5050

# Communication formats
HEADER = 64
FORMAT = 'utf-8'

# Default messages
DISCONNECT_MESSAGE = '!DISCONNECT'
CONFIRM_RECEIVED_MESSAGE = 'Message received'


class Server():

    def __init__(self, host, port):
        """
        Initializes and connects the server

        :param host: Address where the server is hosted
        :param port: Port used to communication
        """
        self.server = socket.socket()
        self.server.bind((host, port))
        print(f'[STARTING] Server is starting...')
        self.connections = []

        # Starts listening to server
        self.server.listen()
        print(f'[LISTENING] Server is listening on {host}:{port}')

    def __enter__(self):
        """
        Creates an instance to use on with-statement contexts

        :return: Instance of the server
        """
        return self
    
    def __exit__(self, exception_type, exception_value, exception_traceback):
        """
        Disconnects the all clients when leaving with-statement contexts
        """
        for conn in self.connections:
            conn.close()
        self.server.close()

    def send(self, conn, message):
        """
        Sends a message to the client

        :param message: Message to send
        """
        # The receiver needs to allocate memory to receive the message.
        # As the messages have different lengths, the function sends a first
        # message (length 'HEADER') including the length of the real message.
        
        # Encodes the message and its length
        msg = str(message).encode(FORMAT)
        msg_length = str(len(msg)).encode(FORMAT)
        msg_length += b' ' * (HEADER - len(msg_length))

        # Sends the length and the message
        conn.send(msg_length)
        conn.send(msg)

    def receive(self, conn):
        """
        Receives a message from the client

        :return: If the the communication fails or the length of the
                 message is not received:
                    - None
                 If the communication succeds:
                    - Str => Message sent by the client
        """
        # The receiver needs to allocate memory to receive the message.
        # As the messages have different lengths, the function receives a first
        # message (length 'HEADER') including the length of the real message.

        # Receives and decodes the length of the message
        msg_length = conn.recv(HEADER).decode(FORMAT)
        try:
            # Receives and decodes the message
            msg = conn.recv(int(msg_length)).decode(FORMAT)
            return msg
        except:
            return None
        
    def get_total_laps(self, conn, track):
        """
        Gets the total laps of the selected track

        :param conn: Instance of the connection
        :param track: Str of the name of the track
        """
        # Gets the output from the backend and sends to the client
        total_laps = get_total_laps(track)
        self.send(conn, total_laps)
        print(f'[OUTPUT] {total_laps}')
    
    def get_tracks(self, conn):
        """
        Gets all the available tracks

        :param conn: Instance of the connection
        """
        # Gets the output from the backend and sends to the client
        tracks = get_tracks()
        self.send(conn, json.dumps(tracks))
        print(f'[OUTPUT] {tracks}')
    
    def get_drivers(self, conn):
        """
        Gets all the available drivers

        :param conn: Instance of the connection
        """
        # Gets the output from the backend and sends to the client
        drivers = get_drivers()
        self.send(conn, json.dumps(drivers))
        print(f'[OUTPUT] {drivers}')
        
    def call_model(self, conn, msg):
        """
        Calls the model to run the prediction of the pit stops
        
        :param conn: Instance of the connection
        :param msg: Str of message from the client with the parameters (JSON)
        """
        # Transforms the message string (JSON) into a dict
        model_parameters = json.loads(msg)

        # Runs the model
        try:
            output = call_model(model_parameters['track'],
                                model_parameters['driver'],
                                model_parameters['tire_selection'],
                                model_parameters['percent'],
                                model_parameters['pit']
                                )
        except KeyError as e:
            # KeyError will happen in case the tire is not available in
            # the database for the specified parameters.
            # Raises the ValueError to the client
            print(f'[ERROR] No available data for tire: {e}')
            self.send(conn, json.dumps({'error': 'ValueError',
                                        'message': str(e)}))
            return
        except Exception as e:
            text = f"[ERROR] Unexpected {e=}, {type(e)=}"
            print(text)
            self.send(conn, json.dumps({'error': type(e).__name__,
                                        'message': str(e)}))
            return
        
        # Sends output to client
        self.send(conn, json.dumps(output))
        print(f'[OUTPUT] {output}')
    
    def handle_client(self, conn, addr):
        """
        Determines what to do after client comes
        
        :param conn: Instance of the connection
        :param addr: Address of the client
        """
        print(f'[NEW CLIENT] {addr} connected')

        connected = True
        while connected:
            try:
                # Receives the function to call and sends confirmation message
                fun = self.receive(conn)
                print(f'[{addr}] {fun}')
                self.send(conn, CONFIRM_RECEIVED_MESSAGE)
                
                if fun == DISCONNECT_MESSAGE:
                    connected = False

                # Runs the selected function
                elif fun == 'call_model':
                    # Receives the JSON parameter
                    # and sends confirmation message
                    msg = self.receive(conn)
                    print(f'[{addr}] {msg}')
                    self.send(conn, CONFIRM_RECEIVED_MESSAGE)

                    self.call_model(conn, msg)

                elif fun == 'get_total_laps':
                    # Receives the parameters and sends confirmation message
                    track = self.receive(conn)
                    print(f'[{addr}] {track}')
                    self.send(conn, CONFIRM_RECEIVED_MESSAGE)

                    self.get_total_laps(conn, track)

                elif fun == 'get_tracks':
                    self.get_tracks(conn)

                elif fun == 'get_drivers':
                    self.get_drivers(conn)

                else:
                    print('Unknown function')

            # Lost connection unexpectedly with client
            except ConnectionResetError:
                print(f'[LOST CONNECTION] {addr}')
                break
            except:
                pass
        
        # Finishes connection with client
        print(f'[ACTIVE CONNECTIONS] {threading.active_count()-2}')
        conn.close()


if __name__ == '__main__':
    with Server(HOST, PORT) as server:
        while True:
            # Handles each client that comes
            conn, addr = server.server.accept()
            thread = threading.Thread(target=server.handle_client,
                                      args=(conn, addr)
                                      )
            thread.start()
            print(f'[ACTIVE CONNECTIONS] {threading.active_count()-1}')
            
            # Stores the connections to be able to close all when closed
            server.connections.append(conn)