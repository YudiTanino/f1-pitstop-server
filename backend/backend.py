import sys
import os

import fastf1
import pandas as pd

model_path = os.path.join(os.path.dirname(__file__), '..', 'modeling')
sys.path.append(model_path)
from model import ModelRunner


def get_drivers(abbreviation=False):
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
    drivers_data = fastf1._DRIVER_TEAM_MAPPING.values()
    for driver in drivers_data:
        if f"{driver['FirstName']} {driver['LastName']}" == name:
            return driver['Abbreviation']


def get_tracks():
    total_laps = pd.read_pickle(f'{model_path}/model_total_laps.pkl')
    tracks = list(total_laps['Track'])
    tracks.sort()
    return tracks


def get_total_laps(track):
    try:
        return ModelRunner(track).total_laps
    except:
        return ''


def call_model(track, driver, tire_selection, percent, pit=0):
    tire_types = {'S': 'SOFT',
                  'M': 'MEDIUM',
                  'H': 'HARD'}
    tire_selection_names = list(
        map(lambda tire: tire_types[tire], tire_selection)
        )

    runner = ModelRunner(track, percent)
    last_lap = runner.getGPTotalLaps()

    text1 = f'\n\nPredicting the durability of the tires {tire_selection} at '\
          + f'{track} for driver {driver}\n\n'

    if get_driver_abbreviation(driver):
        pit_laps = runner.predict(tire_selection_names,
                                get_driver_abbreviation(driver)
                                )
    else:
        pit_laps = runner.predict(tire_selection_names, driver)
    
    text = ''
    warning = ''
    for i, pit in enumerate(pit_laps):
        if pit < last_lap:
            text += f'Tire {tire_selection[i]} should be changed on lap '\
                  + f'{pit}/{last_lap} to tire {tire_selection[i+1]}.\n'
        else:
            warning += f'WARNING: The race will be finished before changing tire'\
                  + f' {tire_selection[i]} to tire {tire_selection[i+1]}.\n'
    
    return list(pit_laps), text1, text, warning


if __name__ == '__main__':
    print(call_model('Hockenheim', 'STR', ['H', 'S'], 0))