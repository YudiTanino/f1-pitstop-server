import socket
import json
import builtins

# Connection constants
HOST = socket.gethostbyname(socket.gethostname())
PORT = 5050

# Communication formats
HEADER = 64
FORMAT = 'utf-8'

# Default messages
DISCONNECT_MESSAGE = '!DISCONNECT'


class Client():

    def __init__(self, host, port):
        """
        Initializes and connects the client

        :param host: Address where the server is hosted
        :param port: Port used to communicate with the server
        """
        self.client = socket.socket()
        self.client.connect((host, port))

    def __enter__(self):
        """
        Creates an instance to use on with-statement contexts

        :return: Instance of the client
        """
        return self
    
    def __exit__(self, exception_type, exception_value, exception_traceback):
        """
        Disconnects the client when leaving with-statement contexts
        """
        self.send(DISCONNECT_MESSAGE)

        try:
            # Get confirmation message from server
            server_confirmation_msg = self.receive()
            print(f'[SERVER] {server_confirmation_msg}')
        except Exception as err:
            print(f"Unexpected {err}, {type(err)}")
        
        self.client.close()
    
    def send(self, message):
        """
        Sends a message to the server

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
        self.client.send(msg_length)
        self.client.send(msg)
    
    def receive(self):
        """
        Receives a message from the server

        :return: If the the communication fails or the length of the
                 message is not received:
                    - None
                 If the communication succeds:
                    - Str => Message sent by the server
        """
        # The receiver needs to allocate memory to receive the message.
        # As the messages have different lengths, the function receives a first
        # message (length 'HEADER') including the length of the real message.

        # Receives and decodes the length of the message
        msg_length = self.client.recv(HEADER).decode(FORMAT)
        try:
            # Receives and decodes the message
            msg = self.client.recv(int(msg_length)).decode(FORMAT)
            return msg
        except:
            return None
        
    def get_total_laps(self, track):
        """
        Gets the total laps of the selected track

        :param track: Str of the name of the track
        :return: Int of the total amount of laps
        """
        # Sends to the server the function to be run and gets a confirmation
        self.send('get_total_laps')
        server_confirmation_msg = self.receive()
        print(f'[SERVER] {server_confirmation_msg}')
        
        # Sends the parameter of the backend function and gets a confirmation
        self.send(track)
        print(track)
        server_confirmation_msg = self.receive()
        print(f'[SERVER] {server_confirmation_msg}')

        # Receives the response
        total_laps = self.receive()
        print(f'[SERVER] Total laps: {total_laps}')

        return total_laps
    
    def get_tracks(self):
        """
        Gets all the available tracks

        :return: List[Str] of the track names
        """
        # Sends to the server the function to be run and gets a confirmation
        self.send('get_tracks')
        server_confirmation_msg = self.receive()
        print(f'[SERVER] {server_confirmation_msg}')

        # Receive the response
        tracks_msg = self.receive()
        try:
            # Transforms the string of the list into a real list
            tracks = json.loads(tracks_msg)
            print(f'[SERVER] Tracks: {tracks}')
        except Exception as err:
            # In case any error occurs, returns an empty list
            print(f"Unexpected {err=}, {type(err)=}")
            tracks = []
        return tracks

    def get_drivers(self):
        """
        Gets all the available drivers

        :return: List[Str] of the drivers names
        """
        # Sends to the server the function to be run and gets a confirmation
        self.send('get_drivers')
        server_confirmation_msg = self.receive()
        print(f'[SERVER] {server_confirmation_msg}')
            
        # Receive the response
        drivers_msg = self.receive()
        try:
            # Transforms the string of the list into a real list
            drivers = json.loads(drivers_msg)
            print(f'[SERVER] Drivers: {drivers}')

        except Exception as err:
            # In case any error occurs, returns an empty list
            print(f"Unexpected {err=}, {type(err)=}")
            drivers = []
            
        return drivers

    def call_model(self, track, driver, tire_selection, percent, pit=0):
        """
        Calls the model to run the prediction of the pit stops
        
        :param track: Str of the name of the track
        :param driver: Str of the name of the driver
        :param tire_selection: List[Str] of tires
                               (Possible values: 'S', 'M', 'H')
        :param percent: Defines the percentile of the distribution that will be
                       used by the model when getting expected tire life (Int)
        :param pit: Int of the next intended pit stop lap (optional)
        :return: List[Int] of the predicted pit stop laps
        """
        # With only 1 tire, there is no prediction, because there will not be
        # any pit stop
        if len(tire_selection) == 1:
            return [[], '', '',
                    "WARNING: There aren't any changes to calculate."]
        
        # Sends to the server the function to be run and gets a confirmation
        self.send('call_model')
        server_confirmation_msg = self.receive()
        print(f'[SERVER] {server_confirmation_msg}')
            
        # Transforms the parameters into a JSON, sends it and gets confirmation
        model_parameters = {
            'track': track,
            'driver': driver,
            'tire_selection': tire_selection,
            'percent': percent,
            'pit': pit
            }
        print(model_parameters)
        self.send(json.dumps(model_parameters))
        server_confirmation_msg = self.receive()
        print(f'[SERVER] {server_confirmation_msg}')

        # Receives the results
        try:
            # Transforms the results (JSON) list into a list.
            # In case of an error, the server sends a dict with the Exception
            output_msg = self.receive()
            output = json.loads(output_msg)

            # Check if server sent an exception
            if isinstance(output, dict):
                print(f"Exception {output}, {output['error']}")
                exc_type = getattr(builtins, output['error'], None)
                if (isinstance(exc_type, type)
                    and issubclass(exc_type, Exception)):
                    raise exc_type(output['message'])
                raise RuntimeError(f"{output['error']}: {output['message']}")
            print(f'[SERVER] Output: {output}')

        # In case any error occurs, returns a list filled with -1
        except ValueError as e:
            # ValueError will happen in case the tire is not available in
            # the database for the specified parameters.
            text = f"The driver {driver} doesn't have\n available data at "\
                 + f"{track} about tire: {e}"
            print(text)
            output = [[-1]*len(tire_selection), text, '', '']

        except Exception as e:
            text = f"Unexpected {e=}, {type(e)=}"
            print(text)
            output = [[-1]*len(tire_selection), text, '', '']

        return output
    
    
if __name__ == '__main__':
    # Test cases for all functions
    with Client(HOST, PORT) as c:
        msg = 'a'
        while msg != DISCONNECT_MESSAGE:
            msg = input('Write your message: ')
            if msg == '1':
                print(c.call_model('Monaco', 'VER', ['H', 'S', 'H'], 50))
            elif msg == '2':
                print(c.get_total_laps('Monaco'))
            elif msg == '3':
                print(c.get_tracks())
            elif msg == '4':
                print(c.get_drivers())
            else:
                msg = DISCONNECT_MESSAGE