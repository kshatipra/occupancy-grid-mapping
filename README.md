# Room mapping with a LiDAR

A simulated robot drives through two rooms and builds a map from its LiDAR scans.

![The map while the robot is driving](docs/mapping.gif)

## Run it

```
pip install -r requirements.txt
python3 main.py
```

It takes a few seconds and saves the GIF. Run the tests with `pytest`.

## How it works

The map is a grid with 10 cm cells. Every LiDAR beam says two things: the cells it passed through are free, and the cell where it stopped is occupied.

One measurement can be wrong, so a cell isn't just black or white. It stores a number that goes up with every hit and down with every beam that passes through. After several scans the wrong ones hardly matter. The number is the log-odds of the cell being occupied, which is handy because new measurements can simply be added.

- `grid_map.py` is the map
- `simulator.py` is the room and the LiDAR
- `main.py` drives the robot and draws

The table stays grey in the middle. No beam ever gets inside, so the robot really doesn't know what's there.

## What's missing

The robot always knows exactly where it is. A real one doesn't, and has to work out its position and the map at the same time. That problem is called SLAM.
