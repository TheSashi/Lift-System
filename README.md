# Lift Management System Simulation

This project simulates a multi-lift system within a building, managing student flow, handling various operational modes, and incorporating override functionalities. The simulation runs on a Python Flask backend with a responsive HTML/JavaScript frontend for visualization and control.

## Features

* **Dynamic Lift Operations:** Simulates lift movements, passenger boarding, and disembarking.

* **Student Flow Management:** Students are generated and assigned to floors, requesting lifts based on their destinations.

* **Priority Modes:** Implements "UP" and "DOWN" priority modes for lifts at specified times.

* **Override Functions:** Allows for lift lockouts, emergency evacuations, and system resets.

* **Contingency Planning:** Includes scenarios for lift breakdowns.

* **Customizable Parameters:** Adjust simulation duration, student numbers, and other variables.

* **Real-time Visualization:** A web-based interface displays lift positions, passenger counts, and system status.

## Prerequisites

Before running the application, ensure you have the following installed:

* **Python 3.x**: Download from [python.org](https://www.python.org/downloads/).

* **pip**: Python's package installer (usually comes with Python).

## Setup Instructions

1.  **Save the Files:** Ensure all the provided Python files (`app.py`, `simulation_engine.py`, `simulation_core.py`, `Data.py`, `prioritymode.py`, `leaveauthorization.py`, `overrides.py`, `contingency.py`) and the HTML file (`lift_visualization.html`) are in the *same directory*.

2.  **Install Dependencies:**
    Open your terminal or command prompt, navigate to the directory where you saved the files, and install Flask:

    ```
    pip install Flask

    ```

## Running the Application

1.  **Start the Flask Server:**
    In your terminal or command prompt, from the project directory, run the Flask application:

    ```
    python app.py

    ```

    You should see output indicating that the Flask development server is running, typically on `http://127.0.0.1:5000/` or `http://localhost:5000/`.

2.  **Access the Web Interface:**
    Open your web browser and navigate to the address provided by the Flask server (e.g., `http://127.0.0.1:5000/`).

## How to Use the Simulation

Once the web interface is loaded:

1.  **Simulation Settings:**

    * Adjust parameters like "Number of Students," "Duration (mins)," "Start Time," and various percentages (Stairs Usage, Level 1 After Break).

    * You can also enable "Random Lift Lockout" and "Random Emergency Evacuation" for contingency scenarios.

    * Click the **"Start Simulation"** button to begin.

2.  **Lift Status Overview:**

    * The "Lift Status Overview" section will display the current simulated time and a visual representation of each lift's position, direction, passenger count, and status (e.g., Operational, Priority, Broken, Locked, Evacuate).

3.  **Student Access:**

    * You can manually simulate a student requesting a lift by entering a "Student ID" and "Destination Floor," then clicking "Request Lift."

4.  **Override Functions:**

    * As a staff member (using a valid "Staff ID"), you can apply various override commands like "LIFT LOCKOUT," "EMERGENCY EVACUATE," "PRIORITY UP," "PRIORITY DOWN," or "RESET SYSTEM." Specify "Affected Lift(s)" as 'all' or comma-separated numbers.

5.  **Reset:**

    * To completely reset the simulation and start fresh, you can restart the `app.py` script in your terminal, or use the "RESET SYSTEM" override command from the UI.