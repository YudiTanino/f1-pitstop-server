# F1 Pit Stop Strategy - Server & Client

Client-server communication layer for an F1 pit stop strategy app, built with Python sockets.

This was a group project for the course Data Science II at TU Darmstadt (winter semester 2023/24).
The app predicts the laps on which a driver should pit, given the track, the driver, the planned
tire sequence and a percentile used to estimate tire life.

**This repository contains my part of the project: the server, the client and the backend
functions they call.** The frontend and the statistical model were developed by my teammates
and are not included.

## Architecture

```
Frontend ──> Client ──(TCP socket)──> Server ──> Backend ──> Model
```

- `backend/client.py`: used by the frontend to request data and predictions from the server.
- `backend/server.py`: receives the requests, calls the backend and sends back the results.
- `backend/backend.py`: functions that read the data and call the model.
- `modeling/model.py`: **placeholder** for the original model (see below).
- `modeling/model_total_laps.pkl`: total number of laps of each race, compiled from
  [FastF1](https://github.com/theOehrly/Fast-F1) data.

## Communication protocol

- Each message is UTF-8 encoded and preceded by a fixed-size header (64 bytes) with its length,
  so the receiver knows exactly how many bytes to read.
- To call a function, the client sends its name and then, if needed, its parameters.
  The server confirms each message it receives.
- Lists and model inputs/outputs are exchanged as JSON; single values (a track name,
  the number of laps) are sent as plain text.
- If the model call fails, the server sends the error as JSON (`{"error": ..., "message": ...}`).
  The client rebuilds the exception and returns `-1` values together with the error message,
  so the frontend can display it. Missing data for the selected tire is reported as a `ValueError`.
- The client sends a disconnect message to end the session.

### Available functions

| Function | Parameters | Returns |
|---|---|---|
| `get_tracks()` | – | list of track names |
| `get_drivers()` | – | list of driver abbreviations |
| `get_total_laps(track)` | track name | total laps of the race |
| `call_model(track, driver, tire_selection, percent, pit=0)` | track and driver; tires as `'S'`, `'M'`, `'H'`; percentile of the tire life distribution; optional next intended pit lap | predicted pit stop laps and messages |

## About the model

The original statistical model is not part of this repository. `modeling/model.py` is a stub
with the same interface that always returns placeholder values, so the server and client can
run on their own. **Its results are not real predictions.**

## Changes after the course

- Messages received over the network were originally parsed with `eval`. They are now parsed
  as JSON, so no received data is executed as code.
- The statistical model was replaced by the stub described above.

## How to run

Requires Python 3.8 or later.

```bash
pip install -r requirements.txt
cd backend
python server.py
```

In a second terminal, from the `backend` folder:

```bash
python client.py
```

The client opens a test menu: `1` calls the model, `2` gets the total laps, `3` lists the
tracks, `4` lists the drivers, and any other key disconnects.

By default, the server listens on the machine's local IP address, port 5050, and the client
connects to the same address, so both must run on the same machine.
