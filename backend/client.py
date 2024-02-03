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

        try:
            server_confirmation_msg = self.recieve()
            print(f'[SERVER] {server_confirmation_msg}')
        except Exception as err:
            print(f"Unexpected {err}, {type(err)}")
        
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
        
    def get_total_laps(self, track):
        # Send the function to be run
        self.send('get_total_laps')
        try:
            server_msg = self.recieve()
            print(f'[SERVER] {server_msg}')
        except Exception as err:
            print(f"Unexpected {err=}, {type(err)=}")
        
        # Send the parameter
        print(track)
        self.send(track)

        # Recieve the first response (confirmation message)
        try:
            server_msg = self.recieve()
            print(f'[SERVER] {server_msg}')
        except Exception as err:
            print(f"Unexpected {err=}, {type(err)=}")

        # Recieve the second response (results)
        try:
            total_laps = self.recieve()
            print(f'[SERVER] Total laps: {total_laps}')
        except Exception as err:
            print(f"Unexpected {err=}, {type(err)=}")
            total_laps = -1

        return total_laps
    
    def get_tracks(self):
        # Send the function to be run
        self.send('get_tracks')
        try:
            server_msg = self.recieve()
            print(f'[SERVER] {server_msg}')
        except Exception as err:
            print(f"Unexpected {err=}, {type(err)=}")

        # Recieve the response
        try:
            tracks_msg = self.recieve()

            # str -> list
            tracks = eval(tracks_msg)
            print(f'[SERVER] Tracks: {tracks}')
        except Exception as err:
            print(f"Unexpected {err=}, {type(err)=}")
            tracks = []
        
        return tracks

    def get_drivers(self):
        # Send the function to be run
        self.send('get_drivers')
        try:
            server_msg = self.recieve()
            print(f'[SERVER] {server_msg}')
        except Exception as err:
            print(f"Unexpected {err=}, {type(err)=}")
            

        # Recieve the response
        try:
            drivers_msg = self.recieve()

            # str -> list
            drivers = eval(drivers_msg)
            print(f'[SERVER] Tracks: {drivers}')
        except Exception as err:
            print(f"Unexpected {err=}, {type(err)=}")
            drivers = []
            
        
        return drivers

    def call_model(self, track, driver, tire_selection, percent, pit=0):
        if len(tire_selection) == 1:
            return [[], '', '', "WARNING: There aren't any changes to calculate."]
        
        # Send the function to be run
        self.send('call_model')
        try:
            server_msg = self.recieve()
            print(f'[SERVER] {server_msg}')
        except Exception as err:
            print(f"Unexpected {err=}, {type(err)=}")
            
        # Transform the parameters into a JSON and send as a string
        model_parameters = {
            'track': track,
            'driver': driver,
            'tire_selection': tire_selection,
            'percent': percent,
            'pit': pit
            }
        print(model_parameters)
        self.send(model_parameters)

        # Recieve the first response (confirmation message)
        try:
            server_msg = self.recieve()
            print(f'[SERVER] {server_msg}')
        except Exception as err:
            print(f"Unexpected {err=}, {type(err)=}")
            

        # Recieve the second response (results)
        try:
            output_msg = self.recieve()
            output = eval(output_msg)

            # Check if server sent an exception
            if isinstance(output, Exception):
                print(f"Unexpected {output=}, {type(output)=}")
                raise output
            print(f'[SERVER] Output: {output}')

        except ValueError as e:
            print(f'[ERROR] No available data for tire: {e}')
            output = [[-1]*len(tire_selection),
                      f"The driver {driver} doesn't have\n"+
                      f"available data at {track} about tire: {e}",
                      '', '']
        except Exception as e:
            print(f"Unexpected {e=}, {type(e)=}")
            output = [[-1]*len(tire_selection),
                      '', f"Unexpected {e=}, {type(e)=}", '']
            
        
        return output
    
    
if __name__ == '__main__':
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