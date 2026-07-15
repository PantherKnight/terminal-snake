# Retro Terminal Snake (1998 Edition)

A mathematically accurate, completely cross-platform Python clone of the 1998 Nokia 6110 Snake game, built natively for the terminal. 

## Technical Architecture
* **Pure Terminal Engine:** Built using the `blessed` terminal library for cross-platform context management, intentionally bypassing heavy overhead graphic suites.
* **Delta-Time Frame Lock:** Features a custom time-slice tracking loop tied to the system clock, completely decoupling input reads from movement ticks to eliminate modern key-repeat exploits.
* **Input Queue Tracking:** Implements a strict 2-stroke sequential memory buffer to process fast cornering frames, eliminating the historical "neck-bite" self-collision bug.
* **Automated I/O Saves:** Isolated persistent safe high-score logging handled entirely via local file streaming pipelines.

## Deployment Setup
1. Clone this repository to your local directory.
2. Initialize and activate a Python virtual environment.
3. Install requirements: 
   ```bash
   pip install -r requirements.txt
   
4. Execute the application: 
   ```bash
   python snake.py
