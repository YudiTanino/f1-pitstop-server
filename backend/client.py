import socket

# Connection constants
HOST = socket.gethostbyname(socket.gethostname())
PORT = 5050

# Communication formats
HEADER = 64
FORMAT = 'utf-8'

# Default messages
DISCONNECT_MESSAGE = '!DISCONNECT'.encode(FORMAT)
DISCONNECT_MESSAGE_LENGTH = str(len(DISCONNECT_MESSAGE)).encode(FORMAT)
DISCONNECT_MESSAGE_LENGTH += b' ' * (HEADER - len(DISCONNECT_MESSAGE_LENGTH))

class Client():
    # Connect the client
    def __init__(self, host):
        self.client = socket.socket()
        self.client.connect((host, PORT))

    def __enter__(self):
        return self

    # def call_model(self, track, driver, tire_selection, percent, pit=0):
    # Os parâmetros doq ta comentado é oq vale.
    # Esse de baixo é só pra n dar erro qndo testar
    def call_model(self, model, track, tire_selection, pit=0):

        ##########################################################
        # VARIÁVEIS PRA TESTE. APAGAR QNDO IMPLEMENTADO FRONTEND #
        driver = 'ALO'
        percent = 70
        ##########################################################

        # Transform the parameters into a JSON and send as a string
        model_parameters = {
            'track': track,
            'driver': driver,
            'tire_selection': tire_selection,
            'percent': percent,
            'pit': pit
            }
        msg = str(model_parameters).encode(FORMAT)
        msg_length = str(len(msg)).encode(FORMAT)
        msg_length += b' ' * (HEADER - len(msg_length))
        self.client.send(msg_length)
        self.client.send(msg)

        # Recieve the first responde (confirmation message)
        server_msg_length = self.client.recv(HEADER).decode(FORMAT)
        if server_msg_length:
                server_msg = self.client.recv(int(server_msg_length)).decode(FORMAT)
                print(f'[SERVER] {server_msg}')

        # Recieve the second responde (results)
        pit_stops_msg_length = self.client.recv(HEADER).decode(FORMAT)
        if pit_stops_msg_length:
                pit_stops_msg = self.client.recv(int(pit_stops_msg_length)).decode(FORMAT)
                pit_stops = list(map(int, pit_stops_msg.split()))
                print(f'[SERVER] Pit stop laps: {pit_stops}')
        
        return pit_stops
    
    def __exit__(self, exception_type, exception_value, exception_traceback):
        self.client.send(DISCONNECT_MESSAGE_LENGTH)
        self.client.send(DISCONNECT_MESSAGE)

        server_msg_length = self.client.recv(HEADER).decode(FORMAT)
        if server_msg_length:
                server_msg = self.client.recv(int(server_msg_length)).decode(FORMAT)
                print(f'[SERVER] {server_msg}')
        self.client.close()
    
if __name__ == '__main__':
    with Client(HOST) as c:
        msg = 'a'
        while msg != DISCONNECT_MESSAGE:
            msg = input('Write your message: ')
            if msg:
                print(c.call_model('Tire Life', 'Monaco', ['H', 'S', 'H'], 5))
            else:
                msg = DISCONNECT_MESSAGE