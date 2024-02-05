import sys
import os

import fastf1
import pandas as pd

model_path = os.path.join(os.path.dirname(__file__), '..', 'modeling')
sys.path.append(model_path)
from model import ModelRunner


def get_total_laps(track):
    """
    Gets the total laps of the selected track

    :param track: Str of the name of the track
    :return: Int of the total amount of laps or -1 in case an error occurs
    """
    try:
        return ModelRunner(track).total_laps
    except:
        return -1


def get_tracks():
    """
    Gets all the available tracks in alphabetical order

    :return: List[Str] of the track names
    """
    total_laps = pd.read_pickle(f'{model_path}/model_total_laps.pkl')
    tracks = list(total_laps['Track'])
    tracks.sort()
    return tracks


def get_drivers(abbreviation=False):
    """
    Gets all the available drivers in alphabetical order

    :param abbreviation: Optional. Bool indicating the format of the names
                         - True => Abbreviation of the drivers names
                                   (e.g. 'VER' for Max Verstappen)
                         - False => Full name (e.g. Max Verstappen)
    :return: List[Str] of the drivers names
    """
    drivers_data = fastf1._DRIVER_TEAM_MAPPING.values()
    drivers = []
    for driver in drivers_data:
        if abbreviation:
            drivers.append(driver['Abbreviation'])
        else:
            drivers.append(f"{driver['FirstName']} {driver['LastName']}")
    drivers.sort()
    return drivers


def get_driver_abbreviation(name):
    """
    Gets the abbreviation of the driver's name

    :param name: Str of the driver's name 
    :return: Str of abbreviation of the driver's name
    """
    drivers_data = fastf1._DRIVER_TEAM_MAPPING.values()
    for driver in drivers_data:
        if f"{driver['FirstName']} {driver['LastName']}" == name:
            return driver['Abbreviation']


def call_model(track, driver, tire_selection, percent, pit=0):
    """
    Calls the model to run the prediction of the pit stops
    
    :param track: Str of the name of the track
    :param driver: Str of the name of the driver
    :param tire_selection: List[Str] of tires
                            (Possible values: 'S', 'M', 'H')
    :param percet: Defines the percentile of the distribution that will be
                    used by the model when getting expected tire life (Int)
    :param pit: Int of the next intended pit stop lap (optional)
    :return: List[Int] of the predicted pit stop laps
    """
    # Gets the tire names from their labels on frontend
    tire_types = {'S': 'SOFT',
                  'M': 'MEDIUM',
                  'H': 'HARD'}
    tire_selection_names = list(
        map(lambda tire: tire_types[tire], tire_selection)
        )

    # Instantiates the runner
    runner = ModelRunner(track, percent)
    last_lap = runner.getGPTotalLaps()

    text1 = f'\n\nPredicting the durability of the tires {tire_selection} at '\
          + f'{track} for driver {driver}\n\n'

    # In case no abbreviation for the name is found, the full name is used
    if get_driver_abbreviation(driver):
        pit_laps = runner.predict(tire_selection_names,
                                get_driver_abbreviation(driver)
                                )
    else:
        pit_laps = runner.predict(tire_selection_names, driver)
    
    # Generates the output text and warning, in case the final lap is reached
    text = ''
    warn = ''
    for i, pit in enumerate(pit_laps):
        if pit < last_lap:
            text += f'Tire {tire_selection[i]} should be changed on lap '\
                  + f'{pit}/{last_lap} to tire {tire_selection[i+1]}.\n'
        else:
            warn += 'WARNING: The race will be finished before changing tire'\
                 + f' {tire_selection[i]} to tire {tire_selection[i+1]}.\n'
    
    return list(pit_laps), text1, text, warn


if __name__ == '__main__':
    print(call_model('Hockenheim', 'STR', ['M', 'S'], 0))