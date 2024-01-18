import sys
import os
import fastf1
import pandas as pd

model_path = os.path.join(os.path.dirname(__file__), '..', 'modeling')
sys.path.append(model_path)

from model import ModelRunner

def get_drivers():
    drivers_data = fastf1._DRIVER_TEAM_MAPPING.values()
    drivers = [ driver['Abbreviation'] for driver in drivers_data ]
    drivers.sort()
    return drivers

def get_tracks():
    total_laps = pd.read_pickle(f'{model_path}/model_total_laps.pkl')
    tracks = list(total_laps['Track'])
    tracks.sort()
    return tracks

def get_total_laps(track):
    try:
        return ModelRunner(track, 70).total_laps
    except:
        return None

def call_model(track, driver, tire_selection, percent, pit=0):
    tire_types = {'S': 'SOFT',
                  'M': 'MEDIUM',
                  'H': 'HARD'}
    tire_selection_names = list(
        map(lambda tire: tire_types[tire], tire_selection)
    )

    runner = ModelRunner(track, percent)
    last_lap = runner.getGPTotalLaps()

    pit_laps = runner.predict(tire_selection_names, driver)

    text = f'\n\nPredicting the durability of the tires {tire_selection} at {track} for driver {driver}\n\n'
    
    for i, pit in enumerate(pit_laps):
        if pit < last_lap:
            text += f'Tire {tire_selection[i]} should be changed on lap {pit}/{last_lap} to tire {tire_selection[i+1]}.\n'
        else:
            text += f'WARNING: The race would be finished before changing tire {tire_selection[i]} to tire {tire_selection[i+1]}.\n'
    print(text)
    
    return pit_laps

def get_total_laps(track):
    return ModelRunner(track, 70).total_laps

if __name__ == '__main__':
    call_model('Monaco', 'ALO', ['H', 'S', 'S', 'M', 'H'], 70)