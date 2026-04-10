from flask import Flask, render_template, request, jsonify
import simulation_engine
import os

app = Flask(__name__)

@app.route('/')
def index():
    """Renders the main HTML page for the lift visualization."""
    return render_template('lift_visualization.html')

@app.route('/start_simulation', methods=['POST'])
def start_simulation():

    data = request.json
    try:
        response = simulation_engine.initialize_simulation(
            num_lifts=data.get('numLifts', 5),
            num_floors=data.get('numFloors', 9),
            total_students=data.get('numStudents', 600),
            simulation_duration_minutes=data.get('simulationDurationMinutes', 240),
            start_time_str=data.get('startTime', '08:30'),
            use_real_data=data.get('useRealData', False),
            random_lockout_enabled=data.get('randomLockout', False),
            random_emergency_enabled=data.get('randomEmergency', False),
            stairs_usage_percent=data.get('stairsUsagePercent', 0.10),
            level1_after_break_percent=data.get('level1AfterBreakPercent', 0.15),
            teacher_check_delay_min=data.get('teacherDelayMin', 1),
            teacher_check_delay_max=data.get('teacherDelayMax', 2),
            lift_breakdown_frequency_minutes=data.get('breakdownFrequency', 60),
            simulation_time_step_minutes=data.get('timeStep', 2)
        )
        return jsonify(response)
    except Exception as e:
        # Catch any exceptions during initialization and return an error response
        return jsonify({"status": "Error", "message": str(e)}), 500

@app.route('/get_simulation_state', methods=['GET'])
def get_simulation_state():

    try:
        state = simulation_engine.run_single_simulation_step()
        return jsonify(state)
    except Exception as e:
        # Catch any exceptions during simulation step and return an error response
        return jsonify({"status": "Error", "message": str(e)}), 500

@app.route('/apply_override', methods=['POST'])
def apply_override_api():

    data = request.json
    staff_id = data.get('staffID')
    command = data.get('command')
    lift_numbers_str = data.get('liftNumbers', '') # Can be 'all' or comma-separated numbers
    try:
        response = simulation_engine.apply_backend_override(staff_id, command, lift_numbers_str)
        return jsonify(response)
    except Exception as e:
        return jsonify({"status": "Error", "message": str(e)}), 500

@app.route('/student_request', methods=['POST'])
def student_request_api():

    data = request.json
    student_id = data.get('studentID')
    destination_floor = data.get('destinationFloor')
    try:
        response = simulation_engine.handle_student_request(student_id, int(destination_floor))
        return jsonify(response)
    except Exception as e:
        return jsonify({"status": "Error", "message": str(e)}), 500

@app.route('/reset_backend_simulation', methods=['POST'])
def reset_backend_simulation():

    try:
        response = simulation_engine.reset_full_simulation()
        return jsonify(response)
    except Exception as e:
        return jsonify({"status": "Error", "message": str(e)}), 500

if __name__ == '__main__':
    # Ensure dummy data files exist for initial setup if they don't already
    # This is useful for running the Flask app directly without manual file creation
    if not os.path.exists("student_data.txt"):
        with open("student_data.txt", "w") as f:
            f.write("John,Doe,12345678\n")
            f.write("Jane,Smith,87654321\n")
            f.write("Alice,Brown,10583097\n")
            f.write("Bob,White,72094560\n")
            f.write("Charlie,Green,72179890\n")
            for i in range(6, 601):
                f.write(f"FN{i},LN{i},{10000000 + i}\n")
        print("Created dummy 'student_data.txt'.")

    if not os.path.exists("staff_data.txt"):
        with open("staff_data.txt", "w") as f:
            f.write("Princy,Pal,PR001\n")
            f.write("DepA,Admin,DP001\n")
            f.write("DepB,Admin,DP002\n")
            f.write("Teach,Math,TM001\n")
        print("Created dummy 'staff_data.txt'.")

    if not os.path.exists("flexible_leave.txt"):
        with open("flexible_leave.txt", "w") as f:
            f.write("72094560,08:00,08:40\n")
            f.write("10583097,14:00,15:00\n")
            f.write("72179890,09:30,10:30\n")
        print("Created dummy 'flexible_leave.txt'.")

    if not os.path.exists("authorised_leave_staff.txt"):
        with open("authorised_leave_staff.txt", "w") as f:
            f.write("DP001\n")
            f.write("DP002\n")
        print("Created dummy 'authorised_leave_staff.txt'.")

    # Run the Flask application in debug mode
    app.run(debug=True, port=8000)

