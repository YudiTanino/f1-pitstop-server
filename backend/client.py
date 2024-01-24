import socket

# Connection constants
HOST = socket.gethostbyname(socket.gethostname())
PORT = 5050

# Communication formats
HEADER = 64
FORMAT = 'utf-8'

# Default messages
DISCONNECT_MESSAGE = '!DISCONNECT'


class Client():

    # Connect the client
    def __init__(self, host, port):
        self.client = socket.socket()
        self.client.connect((host, port))

    def __enter__(self):
        return self
    
    def __exit__(self, exception_type, exception_value, exception_traceback):
        self.send(DISCONNECT_MESSAGE)

<<<<<<< Updated upstream
    def call_model(self, model, track, tire_selection, pit=0):
=======
        try:
            server_confirmation_msg = self.recieve()
            print(f'[SERVER] {server_confirmation_msg}')
        except:
            pass
        
        self.client.close()
    
    def send(self, message):
        msg = str(message).encode(FORMAT)
        msg_length = str(len(msg)).encode(FORMAT)
        msg_length += b' ' * (HEADER - len(msg_length))
        self.client.send(msg_length)
        self.client.send(msg)
    
    def recieve(self):
        msg_length = self.client.recv(HEADER).decode(FORMAT)
        if msg_length is not None:
            msg = self.client.recv(int(msg_length)).decode(FORMAT)
            return msg
        else:
            return None

    def call_model(self, track, driver, tire_selection, percent, pit=0):
>>>>>>> Stashed changes
        # Transform the parameters into a JSON and send as a string
        model_parameters = {
            'model': model,
            'track': track,
            'tire_selection': tire_selection,
            'pit': pit
            }
        print(model_parameters)
        self.send(model_parameters)

        # Recieve the first responde (confirmation message)
        try:
            server_msg = self.recieve()
            print(f'[SERVER] {server_msg}')
        except:
            pass

        # Recieve the second responde (results)
        try:
            pit_stops_msg = self.recieve()
            pit_stops = list(map(int, pit_stops_msg.split()))
            print(f'[SERVER] Pit stop laps: {pit_stops}')
        except:
            pit_stops = [-1]*len(tire_selection)
        
        return pit_stops
    
    
if __name__ == '__main__':
    with Client(HOST, PORT) as c:
        msg = 'a'
        while msg != DISCONNECT_MESSAGE:
            msg = input('Write your message: ')
            if msg is not None:
                print(c.call_model('Tire Life', 'Monaco', ['H', 'S', 'H'], 5))
            else:
                msg = DISCONNECT_MESSAGE