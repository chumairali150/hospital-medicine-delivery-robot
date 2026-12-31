## Final Year Robotics Project

**Group Members:**

| No. | Name | Roll No. |
| --- | --- | --- |
| 1 | Muhammad Zaeem Babar | F23BARIN1E02120 |
| 2 | Muhammad Umair Ali | F23BARIN1E02111 |

# Hospital Medicine Delivery Robot

A simulation of a medicine delivery robot for a hospital, built with Python and Pygame as a Robotics course project.

## About the Project
The robot starts from its charging dock, picks up medicine from the pharmacy, and delivers it to patients in the Emergency Ward, ICU, and General Ward. Patients are served according to priority, so emergency patients receive medicine first. After all deliveries, the robot returns to the dock and charges its battery.

## Features
- Shortest path finding using the A* algorithm
- Priority based delivery (Emergency, ICU, General Ward)
- Obstacle avoidance: the robot stops and finds a new route when a person blocks its way
- Battery level display and automatic return to charging dock
- Live status message showing the current task

## How to Run
1. Install Python
2. Install Pygame: pip install pygame
3. Run: python main.py

## Controls
- Space: Pause / Resume
- R: Restart
- Esc: Exit

## Tools Used
- Python
- Pygame
- A* Algorithm
- Priority Queue


![Simulation](screenshot.png)
