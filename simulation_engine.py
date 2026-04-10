import datetime
import random
import time
import os
import csv

from Data import (
    load_student_data, generate_dummy_student_data,
    load_staff_data, generate_dummy_staff_data,
    load_flexible_leave_students, load_authorised_leave_staff
)
from prioritymode import check_priority_mode
from leaveauthorization import give_flexible_leave
from overrides import apply_lift_lockout, apply_emergency_override
from contingency import emergency_evacuation_procedure, simulate_lift_breakdown
from simulation_core import Student, Lift, Floor, Building, generate_students, simulate_time_step

#  variables to maintain simulation state across calls
building = None
all_students = []
current_sim_time = None
simulation_end_time = None
total_students_count = 0
last_breakdown_check_time = None
random_lockout_active_backend = False
random_emergency_active_backend = False
lockout_activation_time = None
emergency_activation_time = None
simulation_params = {} # Store simulation parameters

def initialize_simulation(
    num_lifts=5,
    num_floors=9,
    total_students=600,
    simulation_duration_minutes=240,
    start_time_str="08:30",
    use_real_data=False,
    random_lockout_enabled=False,
    random_emergency_enabled=False,
    stairs_usage_percent=0.10,
    level1_after_break_percent=0.15,
    teacher_check_delay_min=1,
    teacher_check_delay_max=2,
    lift_breakdown_frequency_minutes=120,
    simulation_time_step_minutes=2
):
    """
    Initializes the simulation environment with given parameters.
    Resets all global simulation state variables.
    """
    global building, all_students, current_sim_time, simulation_end_time, total_students_count
    global last_breakdown_check_time, random_lockout_active_backend, random_emergency_active_backend
    global lockout_activation_time, emergency_activation_time, simulation_params

    # Store simulation parameters
    simulation_params = {
        'num_lifts': num_lifts,
        'num_floors': num_floors,
        'total_students': total_students,
        'simulation_duration_minutes': simulation_duration_minutes,
        'start_time_str': start_time_str,
        'use_real_data': use_real_data,
        'random_lockout_enabled': random_lockout_enabled,
        'random_emergency_enabled': random_emergency_enabled,
        'stairs_usage_percent': stairs_usage_percent,
        'level1_after_break_percent': level1_after_break_percent,
        'teacher_check_delay_min': teacher_check_delay_min,
        'teacher_check_delay_max': teacher_check_delay_max,
        'lift_breakdown_frequency_minutes': lift_breakdown_frequency_minutes,
        'simulation_time_step_minutes': simulation_time_step_minutes
    }

    # Initialize data lists
    student_data_list = []
    staff_data_list = []
    flexible_leave_students = {}
    authorised_leave_staff_ids = ()

    # Load real data if enabled, otherwise generate dummy data
    if use_real_data:
        student_data_list = load_student_data("student_data.txt")
        staff_data_list = load_staff_data("staff_data.txt")
        flexible_leave_students = load_flexible_leave_students("flexible_leave.txt")
        authorised_leave_staff_ids = load_authorised_leave_staff("authorised_leave_staff.txt")
    
    # Generate dummy data if real data not used or not found
    if not student_data_list:
        print("Generating dummy student data.")
        student_data_list = generate_dummy_student_data(total_students)
    if not staff_data_list:
        print("Generating dummy staff data.")
        staff_data_list = generate_dummy_staff_data(num_lifts * 2) # Generate some dummy staff
    if not flexible_leave_students and not use_real_data:
        # Generate dummy flexible leave for a few random students
        sample_students = random.sample(student_data_list, min(5, len(student_data_list)))
        flexible_leave_students = {s['student_id']: {'start': '09:00', 'end': '09:30'} for s in sample_students}
        print(f"Generated dummy flexible leave for {len(flexible_leave_students)} students.")
    if not authorised_leave_staff_ids and not use_real_data:
        # Generate dummy authorised staff from the generated staff list
        authorised_leave_staff_ids = tuple(s['staff_id'] for s in staff_data_list[:2])
        print(f"Generated dummy authorised staff for leave: {authorised_leave_staff_ids}")

    # Initialize Building and Students
    building = Building(num_lifts, num_floors)
    all_students = generate_students(student_data_list, num_floors)
    total_students_count = len(all_students)
    print(f"\n--- Initializing Simulation with {total_students_count} students ---")

    # Demonstrate flexible leave authorization if data is available
    if all_students and authorised_leave_staff_ids and flexible_leave_students:
        auth_staff_id_for_demo = random.choice(authorised_leave_staff_ids)
        student_id_to_authorize = random.choice(list(flexible_leave_students.keys()))
        student_obj_to_authorize = next((s for s in all_students if s.student_id == student_id_to_authorize), None)
        
        if student_obj_to_authorize:
            print(f"\n--- Attempting to authorize flexible leave for {student_obj_to_authorize.first_name} by {auth_staff_id_for_demo} ---")
            give_flexible_leave(auth_staff_id_for_demo, student_obj_to_authorize, flexible_leave_students, authorised_leave_staff_ids)
            print(f"Flexible leave status for {student_obj_to_authorize.student_id}: {student_obj_to_authorize.flexible_leave}")
            building.record_event(datetime.datetime.now(), "FLEXIBLE_LEAVE_AUTH", details=f"Leave authorized for {student_obj_to_authorize.student_id} by {auth_staff_id_for_demo}")
        else:
            print(f"Student {student_id_to_authorize} from flexible_leave.txt not found in generated students list.")
    else:
        print("Not enough students, authorized staff, or flexible leave data to demonstrate flexible leave authorization.")

    # Set simulation start and end times
    start_time_obj = datetime.datetime.now().replace(
        hour=int(start_time_str.split(':')[0]),
        minute=int(start_time_str.split(':')[1]),
        second=0, microsecond=0
    )
    current_sim_time = start_time_obj
    simulation_end_time = start_time_obj + datetime.timedelta(minutes=simulation_duration_minutes)
    last_breakdown_check_time = start_time_obj # Initialize for breakdown checks

    # Set up random override events
    random_lockout_active_backend = random_lockout_enabled
    random_emergency_active_backend = random_emergency_enabled

    lockout_activation_time = None
    emergency_activation_time = None

    if random_lockout_active_backend:
        lockout_offset_minutes = random.randint(int(simulation_duration_minutes * 0.2), int(simulation_duration_minutes * 0.8))
        lockout_activation_time = start_time_obj + datetime.timedelta(minutes=lockout_offset_minutes)
        print(f"Random Lift Lockout scheduled for: {lockout_activation_time.strftime('%H:%M')}")
        building.record_event(start_time_obj, "SCHEDULED_EVENT", details=f"Random Lockout scheduled for {lockout_activation_time.strftime('%H:%M')}")

    if random_emergency_active_backend:
        emergency_offset_minutes = random.randint(int(simulation_duration_minutes * 0.2), int(simulation_duration_minutes * 0.8))
        emergency_activation_time = start_time_obj + datetime.timedelta(minutes=emergency_offset_minutes)
        # Ensure emergency doesn't happen too close to lockout for distinct events
        while random_lockout_active_backend and lockout_activation_time and abs((emergency_activation_time - lockout_activation_time).total_seconds()) < 60:
            emergency_offset_minutes = random.randint(int(simulation_duration_minutes * 0.2), int(simulation_duration_minutes * 0.8))
            emergency_activation_time = start_time_obj + datetime.timedelta(minutes=emergency_offset_minutes)
        print(f"Random Emergency Evacuation scheduled for: {emergency_activation_time.strftime('%H:%M')}")
        building.record_event(start_time_obj, "SCHEDULED_EVENT", details=f"Random Emergency scheduled for {emergency_activation_time.strftime('%H:%M')}")

    return {
        "status": "Simulation Initialized",
        "current_time": current_sim_time.strftime("%H:%M"),
        "lifts_status": building.get_lift_status()
    }

def run_single_simulation_step():
    """
    Runs a single step of the simulation.
    Checks for scheduled events (lockout, emergency, breakdown) and updates lift states.
    """
    global current_sim_time, building, all_students, simulation_end_time, total_students_count
    global last_breakdown_check_time, lockout_activation_time, emergency_activation_time
    global random_lockout_active_backend, random_emergency_active_backend

    if building is None:
        return {"status": "Simulation Not Initialized", "error": "Call /start_simulation first."}

    # Check if simulation has ended
    if current_sim_time > simulation_end_time:
        print("\n--- Simulation Complete ---")
        csv_filename = "simulation_log.csv"
        if building.simulation_log:
            keys = building.simulation_log[0].keys()
            with open(csv_filename, 'w', newline='') as output_file:
                dict_writer = csv.DictWriter(output_file, keys)
                dict_writer.writeheader()
                dict_writer.writerows(building.simulation_log)
            print(f"\nSimulation log saved to {csv_filename}")
        else:
            print("\nNo simulation events recorded.")
        return {"status": "Simulation Finished", "lifts_status": building.get_lift_status(), "log_saved": True}

    # Check for scheduled random lockout activation
    if random_lockout_active_backend and lockout_activation_time and current_sim_time >= lockout_activation_time and not building.lockout_active:
        print(f"\n--- ACTIVATING RANDOM LIFT LOCKOUT at {current_sim_time.strftime('%H:%M')} ---")
        apply_lift_lockout(building, True)
        building.record_event(current_sim_time, "LIFT_LOCKOUT_ACTIVATED", details="Random lockout triggered.")
        lockout_activation_time = None # Clear activation time after trigger

    # Check for scheduled random emergency evacuation activation
    if random_emergency_active_backend and emergency_activation_time and current_sim_time >= emergency_activation_time and not building.evacuation_mode:
        print(f"\n--- ACTIVATING RANDOM EMERGENCY EVACUATION at {current_sim_time.strftime('%H:%M')} ---")
        emergency_evacuation_procedure(building)
        building.record_event(current_sim_time, "EMERGENCY_EVACUATION_ACTIVATED", details="Random emergency triggered.")
        emergency_activation_time = None # Clear activation time after trigger

    # Simulate lift breakdown if not in override mode
    if not building.lockout_active and not building.evacuation_mode:
        if (current_sim_time - last_breakdown_check_time).total_seconds() / 60 >= simulation_params['lift_breakdown_frequency_minutes']:
            if random.random() < 0.5: # 50% chance of a breakdown when check frequency is met
                simulate_lift_breakdown(building)
                building.record_event(current_sim_time, "LIFT_BREAKDOWN_CHECK", details=f"Lift breakdown check initiated. Lifts operational: {building.lifts_operational}")
            last_breakdown_check_time = current_sim_time # Reset breakdown check timer

    # Run the core simulation logic for this time step
    simulate_time_step(building, current_sim_time, all_students, total_students_count,
                       check_priority_mode, simulation_params['stairs_usage_percent'],
                       simulation_params['level1_after_break_percent'],
                       simulation_params['teacher_check_delay_min'],
                       simulation_params['teacher_check_delay_max'])

    # Advance simulation time
    current_sim_time += datetime.timedelta(minutes=simulation_params['simulation_time_step_minutes'])

    return {
        "status": "Running",
        "current_time": current_sim_time.strftime("%H:%M"),
        "lifts_status": building.get_lift_status()
    }

def apply_backend_override(staff_id, command, lift_numbers_str):
    """
    Applies an override command to the simulation.
    """
    global building
    if building is None:
        return {"status": "Error", "message": "Simulation not initialized."}

    affected_lift_ids = []
    if lift_numbers_str.lower() == 'all' or lift_numbers_str == '':
        affected_lift_ids = list(building.lifts.keys())
    else:
        try:
            affected_lift_ids = [int(x.strip()) for x in lift_numbers_str.split(',') if x.strip().isdigit()]
            affected_lift_ids = [lid for lid in affected_lift_ids if lid in building.lifts] # Filter for valid lift IDs
        except ValueError:
            return {"status": "Error", "message": "Invalid lift numbers format."}

    if command == 'lockout':
        apply_lift_lockout(building, True)
        building.record_event(current_sim_time, "MANUAL_OVERRIDE", details=f"LIFT LOCKOUT by {staff_id} for lifts: {affected_lift_ids}")
        return {"status": "Success", "message": "Lift lockout activated."}
    elif command == 'emergency':
        emergency_evacuation_procedure(building)
        building.record_event(current_sim_time, "MANUAL_OVERRIDE", details=f"EMERGENCY EVACUATION by {staff_id}")
        return {"status": "Success", "message": "Emergency evacuation activated."}
    elif command == 'priority_up':
        building.priority_mode = "UP" # Set global priority
        for lift_id in affected_lift_ids:
            if lift_id in building.lifts:
                building.lifts[lift_id].priority_mode = "UP"
        building.record_event(current_sim_time, "MANUAL_OVERRIDE", details=f"PRIORITY UP by {staff_id} for lifts: {affected_lift_ids}")
        return {"status": "Success", "message": "Priority UP activated."}
    elif command == 'priority_down':
        building.priority_mode = "DOWN" # Set global priority
        for lift_id in affected_lift_ids:
            if lift_id in building.lifts:
                building.lifts[lift_id].priority_mode = "DOWN"
        building.record_event(current_sim_time, "MANUAL_OVERRIDE", details=f"PRIORITY DOWN by {staff_id}")
        return {"status": "Success", "message": "Priority DOWN activated."}
    elif command == 'reset':
        apply_lift_lockout(building, False)
        apply_emergency_override(building, False)
        building.priority_mode = "NORMAL" # Reset global priority
        for lift in building.lifts.values():
            lift.priority_mode = "NORMAL" # Reset individual lift priority
        building.record_event(current_sim_time, "MANUAL_OVERRIDE", details=f"SYSTEM RESET by {staff_id}")
        return {"status": "Success", "message": "System reset to normal."}
    else:
        return {"status": "Error", "message": "Unknown override command."}

def handle_student_request(student_id, destination_floor):
    """
    Handles a student's request for a lift.
    If student not found, creates a temporary student object.
    """
    global building, all_students
    if building is None:
        return {"status": "Error", "message": "Simulation not initialized."}

    student_obj = next((s for s in all_students if s.student_id == student_id), None)
    if not student_obj:
        # If student ID not found in our loaded/generated list, create a temporary one
        student_obj = Student(student_id, "Unknown", "Student", current_floor=1, destination_floor=destination_floor)
        print(f"Warning: Student ID {student_id} not found, creating temporary student for request.")
        all_students.append(student_obj) # Add to all_students for tracking

    # Assume student is at Level 1 for manual request and wants to go up
    student_obj.current_floor = 1
    student_obj.destination_floor = destination_floor

    building.floors[1].add_student_to_waitlist(student_obj, 'UP')
    # Signal all lifts that there's a call at Level 1 going UP
    for lift in building.lifts.values():
        lift.receive_call(1, 'UP')
    building.record_event(current_sim_time, "STUDENT_REQUEST", floor=1, details=f"Student {student_id} requested lift to {destination_floor}.")
    return {"status": "Success", "message": f"Student {student_id} request recorded."}

def reset_full_simulation():
    """
    Resets all global variables to their initial state, effectively restarting the backend.
    """
    global building, all_students, current_sim_time, simulation_end_time, total_students_count
    global last_breakdown_check_time, random_lockout_active_backend, random_emergency_active_backend
    global lockout_activation_time, emergency_activation_time, simulation_params

    building = None
    all_students = []
    current_sim_time = None
    simulation_end_time = None
    total_students_count = 0
    last_breakdown_check_time = None
    random_lockout_active_backend = False
    random_emergency_active_backend = False
    lockout_activation_time = None
    emergency_activation_time = None
    simulation_params = {}
    print("Backend simulation state fully reset.")
    return {"status": "Success", "message": "Backend simulation reset."}

if __name__ == "__main__":
    # This block runs only when simulation_engine.py is executed directly
    # It ensures dummy data files exist for standalone testing
    if not os.path.exists("student_data.txt"):
        with open("student_data.txt", "w") as f:
            f.write("John,Doe,12345678\n")
            f.write("Jane,Smith,87654321\n")
            f.write("Alice,Brown,10583097\n")
            f.write("Bob,White,72094560\n")
            f.write("Charlie,Green,72179890\n")
            for i in range(6, 601): # Add more dummy students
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

    # Example of how to run a simulation directly (for testing)
    # initialize_simulation()
    # for _ in range(10): # Run 10 steps
    #     state = run_single_simulation_step()
    #     print(state)
    #     time.sleep(0.1) # Simulate real-time delay
