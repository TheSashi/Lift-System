import random
import datetime
import time

class Student:
    def __init__(self, student_id, first_name, last_name, current_floor=1, destination_floor=None):
        self.student_id = student_id
        self.first_name = first_name
        self.last_name = last_name
        self.current_floor = current_floor
        self.destination_floor = destination_floor
        self.flexible_leave = False
        self.leave_start_time = None
        self.leave_end_time = None
        self.approval_status = False

    def set_flexible_leave(self, start_time, end_time):
        self.flexible_leave = True
        self.leave_start_time = start_time
        self.leave_end_time = end_time
        self.approval_status = True

    def __str__(self):
        return f"Student {self.first_name} {self.last_name} ({self.student_id}) (Floor: {self.current_floor}, Dest: {self.destination_floor}, Leave: {self.flexible_leave})"

class Lift:
    MAX_CAPACITY = 30
    COMFORT_CAPACITY = 25
    SPECIFIC_UP_STOPS = {1, 5, 7}

    def __init__(self, lift_num, num_floors):
        self.lift_num = lift_num
        self.current_floor = 1
        self.direction = None
        self.passengers = []
        self.capacity_current = 0
        self.priority_mode = "NORMAL"
        self.breakdown = False
        self.requests = set() # Destination requests from passengers inside the lift
        self.call_buttons = set() # Call button presses from floors (floor, direction)
        self.doors_open = False
        self.num_floors = num_floors

    def add_passenger(self, student):
        """Adds a student to the lift if capacity allows."""
        if self.capacity_current < self.MAX_CAPACITY:
            self.passengers.append(student)
            self.capacity_current += 1
            self.requests.add(student.destination_floor)
            return True
        return False

    def remove_passenger(self, floor):
        """Removes students whose destination is the current floor."""
        removed_students = [s for s in self.passengers if s.destination_floor == floor]
        self.passengers = [s for s in self.passengers if s.destination_floor != floor]
        self.capacity_current = len(self.passengers)
        if floor in self.requests:
            # Only remove the request if no other passenger needs to go to this floor
            if not any(s.destination_floor == floor for s in self.passengers):
                self.requests.remove(floor)
        return removed_students

    def receive_call(self, floor, direction):
        """Registers a call button press from a floor."""
        if direction == 'UP':
            self.call_buttons.add((floor, 'UP'))
        elif direction == 'DOWN':
            self.call_buttons.add((floor, 'DOWN'))

    def clear_call(self, floor, direction):
        """Clears a call button press."""
        if (floor, direction) in self.call_buttons:
            self.call_buttons.remove((floor, direction))

    def _determine_direction_and_next_stop(self):
        """Determines the lift's next direction and target floor based on requests and calls."""
        all_potential_stops_up = {f for f in self.requests if f > self.current_floor}.union(
                                 {f for f, dir in self.call_buttons if dir == 'UP' and f >= self.current_floor})
        all_potential_stops_down = {f for f in self.requests if f < self.current_floor}.union(
                                   {f for f, dir in self.call_buttons if dir == 'DOWN' and f <= self.current_floor})

        # If no requests or calls, and not at ground floor, go to ground floor (idle state)
        if not all_potential_stops_up and not all_potential_stops_down and self.current_floor != 1:
            return 'DOWN', 1
        # If at ground floor and no requests/calls, stay idle
        elif not all_potential_stops_up and not all_potential_stops_down and self.current_floor == 1:
            return None, self.current_floor

        # Handle priority modes
        if self.priority_mode == 'UP':
            if all_potential_stops_up:
                return 'UP', min(all_potential_stops_up)
            else:
                return None, self.current_floor
        elif self.priority_mode == 'DOWN':
            if all_potential_stops_down:
                return 'DOWN', max(all_potential_stops_down)
            else:
                return None, self.current_floor

        # Normal operation logic
        if self.direction == 'UP':
            if all_potential_stops_up:
                # Check for specific up stops if within range and before next passenger/call stop
                pattern_stops_above = sorted([s for s in self.SPECIFIC_UP_STOPS if s > self.current_floor])
                if pattern_stops_above and pattern_stops_above[0] <= min(all_potential_stops_up):
                    return 'UP', pattern_stops_above[0]
                return 'UP', min(all_potential_stops_up)
            else:
                # No more UP requests/calls, consider going DOWN
                if all_potential_stops_down:
                    return 'DOWN', max(all_potential_stops_down)
                else:
                    return None, self.current_floor

        elif self.direction == 'DOWN':
            if all_potential_stops_down:
                return 'DOWN', max(all_potential_stops_down)
            else:
                # No more DOWN requests/calls, consider going UP
                if all_potential_stops_up:
                    pattern_stops_above = sorted([s for s in self.SPECIFIC_UP_STOPS if s > self.current_floor])
                    if pattern_stops_above and pattern_stops_above[0] <= min(all_potential_stops_up):
                        return 'UP', pattern_stops_above[0]
                    return 'UP', min(all_potential_stops_up)
                else:
                    return None, self.current_floor
        else: # Idle or initial state
            if all_potential_stops_up:
                pattern_stops_above = sorted([s for s in self.SPECIFIC_UP_STOPS if s > self.current_floor])
                if pattern_stops_above and pattern_stops_above[0] <= min(all_potential_stops_up):
                    return 'UP', pattern_stops_above[0]
                return 'UP', min(all_potential_stops_up)
            elif all_potential_stops_down:
                return 'DOWN', max(all_potential_stops_down)
            else:
                return None, self.current_floor

    def move(self):
        """Moves the lift one floor towards its determined target."""
        if self.breakdown:
            return

        new_direction, target_floor = self._determine_direction_and_next_stop()
        self.direction = new_direction

        # If no direction or already at target floor, no movement this step.
        # The arrival logic (disembarking/boarding) will handle this floor.
        if self.direction is None or self.current_floor == target_floor:
            return

        if self.direction == 'UP':
            self.current_floor += 1
        elif self.direction == 'DOWN':
            self.current_floor -= 1

        # Ensure lift stays within building bounds
        self.current_floor = max(1, min(self.current_floor, self.num_floors))

    def open_doors(self):
        """Sets the doors to open state."""
        self.doors_open = True

    def close_doors(self):
        """Sets the doors to close state."""
        self.doors_open = False

class Floor:
    """Represents a single floor in the building."""
    def __init__(self, floor_num):
        self.floor_num = floor_num
        self.waiting_students_up = []
        self.waiting_students_down = []
        self.up_button_pressed = False
        self.down_button_pressed = False

    def add_student_to_waitlist(self, student, direction):
        """Adds a student to the appropriate waiting list for the floor."""
        if direction == 'UP' and student not in self.waiting_students_up:
            self.waiting_students_up.append(student)
            self.up_button_pressed = True
        elif direction == 'DOWN' and student not in self.waiting_students_down:
            self.waiting_students_down.append(student)
            self.down_button_pressed = True

    def clear_buttons(self, direction=None):
        """Clears the call buttons for a given direction or both."""
        if direction == 'UP' or direction is None:
            self.up_button_pressed = False
        if direction == 'DOWN' or direction is None:
            self.down_button_pressed = False

class Building:
    """Represents the entire building with floors and lifts."""
    def __init__(self, num_lifts, num_floors):
        self.num_floors = num_floors
        self.floors = {i: Floor(i) for i in range(1, num_floors + 1)}
        self.lifts = {i: Lift(i, num_floors) for i in range(1, num_lifts + 1)}
        self.lifts_operational = num_lifts
        self.lockout_active = False
        self.emergency_override_active = False
        self.evacuation_mode = False
        self.breakdown_lift = 0 # Stores the ID of the broken lift, 0 if none
        self.time_current = datetime.datetime.now().strftime("%H:%M")
        self.priority_mode = "NORMAL" # Global priority mode for all lifts
        self.simulation_log = [] # To store events for logging

    def update_time(self, new_time):
        """Updates the current simulated time."""
        self.time_current = new_time

    def get_lift_status(self):
        """Returns the current status of all lifts."""
        status = {}
        for lift_id, lift in self.lifts.items():
            status[lift_id] = {
                'current_floor': lift.current_floor,
                'direction': lift.direction,
                'passengers': lift.capacity_current,
                'breakdown': lift.breakdown,
                'priority_mode': lift.priority_mode,
                'lockout_active': self.lockout_active,
                'emergency_override_active': self.emergency_override_active,
                'evacuation_mode': self.evacuation_mode
            }
        return status

    def record_event(self, timestamp, event_type, lift_id=None, floor=None, details=""):
        """Records an event in the simulation log."""
        event = {
            'timestamp': timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            'event_type': event_type,
            'lift_id': lift_id,
            'floor': floor,
            'details': details
        }
        self.simulation_log.append(event)

def generate_students(student_data_list, num_floors):
    """Generates student objects from provided data."""
    students = []
    for student_info in student_data_list:
        start_floor = 1 # Students typically start at ground floor
        destination_floor = random.randint(2, num_floors) # Random destination above ground
        students.append(Student(
            student_info['student_id'],
            student_info['first_name'],
            student_info['last_name'],
            current_floor=start_floor,
            destination_floor=destination_floor
        ))
    return students

def simulate_time_step(building, current_sim_time, all_students,
                       total_students_at_start, check_priority_mode_func,
                       stairs_usage_percent=0.10, level1_after_break_percent=0.15,
                       teacher_check_delay_min=1, teacher_check_delay_max=2):
    """Simulates one time step of the lift system."""
    current_day = current_sim_time.strftime("%A")
    global_priority_mode = check_priority_mode_func(current_sim_time.strftime("%H:%M"), current_day)
    building.update_time(current_sim_time.strftime("%H:%M"))

    building.record_event(current_sim_time, "SIM_STEP_START", details=f"Global Priority Mode: {global_priority_mode}")

    # Handle override modes (lockout, emergency)
    if building.lockout_active or building.evacuation_mode:
        print("System is in override mode. All lift operations halted.")
        building.record_event(current_sim_time, "OVERRIDE_ACTIVE", details="Lift operations halted due to lockout or emergency.")
        return

    # Apply global priority mode to all lifts
    for lift in building.lifts.values():
        lift.priority_mode = global_priority_mode

    # Simulate students arriving at Level 1 at specific period start times
    period_start_times = ["08:45", "10:30", "12:15", "13:50"]
    if current_sim_time.strftime("%H:%M") in period_start_times:
        num_students_at_level1 = int(total_students_at_start * level1_after_break_percent)
        # Ensure we don't try to sample more students than available
        students_to_come_to_level1 = random.sample(all_students, min(num_students_at_level1, len(all_students)))
        
        for student in students_to_come_to_level1:
            # Check if student is already in a lift or waiting at Level 1
            is_student_in_lift = any(student in l.passengers for l in building.lifts.values())
            is_student_waiting_at_1 = student in building.floors[1].waiting_students_up or student in building.floors[1].waiting_students_down

            if not is_student_in_lift and not is_student_waiting_at_1:
                if not student.flexible_leave:
                    student.current_floor = 1
                    student.destination_floor = random.randint(2, building.num_floors)
                    if random.random() > stairs_usage_percent:
                        building.floors[1].add_student_to_waitlist(student, 'UP')
                        for lift in building.lifts.values():
                            lift.receive_call(1, 'UP')
                        building.record_event(current_sim_time, "STUDENT_WAITING", floor=1, details=f"Student {student.student_id} waiting for UP lift at period start.")
                    else:
                        print(f"Student {student.student_id} chose stairs.")
                        building.record_event(current_sim_time, "STUDENT_STAIRS", floor=student.current_floor, details=f"Student {student.student_id} chose stairs at period start.")
                else:
                    # If student is on flexible leave, check if they are currently on leave
                    current_time_str = current_sim_time.strftime("%H:%M")
                    if not (student.leave_start_time <= current_time_str < student.leave_end_time):
                        # Not on leave, so they should be in the simulation
                        student.current_floor = 1
                        student.destination_floor = random.randint(2, building.num_floors)
                        if random.random() > stairs_usage_percent:
                            building.floors[1].add_student_to_waitlist(student, 'UP')
                            for lift in building.lifts.values():
                                lift.receive_call(1, 'UP')
                            building.record_event(current_sim_time, "STUDENT_WAITING", floor=1, details=f"Student {student.student_id} waiting for UP lift (not on leave).")
                        else:
                            print(f"Student {student.student_id} chose stairs.")
                            building.record_event(current_sim_time, "STUDENT_STAIRS", floor=student.current_floor, details=f"Student {student.student_id} chose stairs (not on leave).")
                    else:
                        print(f"Student {student.student_id} is on flexible leave and not present.")
                        building.record_event(current_sim_time, "STUDENT_FLEXIBLE_LEAVE", details=f"Student {student.student_id} is on flexible leave.")

    # Simulate random student requests from other floors (not Level 1)
    for floor_num in range(2, building.num_floors + 1):
        # Increased probability for students to appear on other floors
        if random.random() < 1: # Increased from 0.2 to 0.3 for more activity
            # Find a student who is not currently in a lift, not waiting, and not on flexible leave
            candidate_students = [s for s in all_students if not any(s in l.passengers for l in building.lifts.values()) and \
                                  s not in building.floors[s.current_floor].waiting_students_up and \
                                  s not in building.floors[s.current_floor].waiting_students_down and \
                                  not s.flexible_leave]
            
            if candidate_students:
                student = random.choice(candidate_students)
                student.current_floor = floor_num # Student is now at this floor
                
                # Determine if student wants to go UP or DOWN
                if random.random() < 0.5: # 50% chance for UP
                    direction = 'UP'
                    if floor_num < building.num_floors: # Can only go up if not on top floor
                        student.destination_floor = random.randint(floor_num + 1, building.num_floors)
                        building.floors[floor_num].add_student_to_waitlist(student, direction)
                        for lift in building.lifts.values():
                            lift.receive_call(floor_num, direction)
                        building.record_event(current_sim_time, "STUDENT_WAITING", floor=floor_num, details=f"Student {student.student_id} waiting for {direction} lift from higher floor.")
                else: # 50% chance for DOWN
                    direction = 'DOWN'
                    if floor_num > 1: # Can only go down if not on ground floor
                        student.destination_floor = random.randint(1, floor_num - 1)
                        building.floors[floor_num].add_student_to_waitlist(student, direction)
                        for lift in building.lifts.values():
                            lift.receive_call(floor_num, direction)
                        building.record_event(current_sim_time, "STUDENT_WAITING", floor=floor_num, details=f"Student {student.student_id} waiting for {direction} lift from higher floor.")

    # Iterate through each lift to simulate its behavior
    for lift_id, lift in building.lifts.items():
        if lift.breakdown:
            print(f"Lift {lift_id} is broken down.")
            building.record_event(current_sim_time, "LIFT_STATUS", lift_id=lift_id, details="Broken.")
            continue

        # 1. Process disembarking first (at current floor)
        # Check if any passengers need to exit at the current floor
        passengers_exiting_at_current_floor = [s for s in lift.passengers if s.destination_floor == lift.current_floor]
        if passengers_exiting_at_current_floor:
            lift.open_doors()
            building.record_event(current_sim_time, "LIFT_DOORS_OPEN", lift_id=lift_id, floor=lift.current_floor, details="For disembarking passengers.")
            time.sleep(0.05) # Small delay for door animation
            exited_students = lift.remove_passenger(lift.current_floor)
            if exited_students:
                print(f"Lift {lift_id}: {len(exited_students)} students exited at Floor {lift.current_floor}.")
                for s in exited_students:
                    building.record_event(current_sim_time, "STUDENT_EXITED", lift_id=lift_id, floor=lift.current_floor, details=f"Student {s.student_id} exited.")
            lift.close_doors()
            building.record_event(current_sim_time, "LIFT_DOORS_CLOSE", lift_id=lift_id, floor=lift.current_floor)
            time.sleep(0.05) # Small delay for door animation

        # 2. Process boarding (at current floor)
        current_floor_calls_up = (lift.current_floor, 'UP') in lift.call_buttons
        current_floor_calls_down = (lift.current_floor, 'DOWN') in lift.call_buttons

        should_pick_up = False
        # A lift should pick up if it's going in the direction of a call, or if it's idle and there's any call
        if lift.direction == 'UP' and current_floor_calls_up and building.floors[lift.current_floor].waiting_students_up:
            should_pick_up = True
        elif lift.direction == 'DOWN' and current_floor_calls_down and building.floors[lift.current_floor].waiting_students_down:
            should_pick_up = True
        elif lift.direction is None: # If idle, pick up if any call exists
            if (current_floor_calls_up and building.floors[lift.current_floor].waiting_students_up) or \
               (current_floor_calls_down and building.floors[lift.current_floor].waiting_students_down):
               should_pick_up = True

        if should_pick_up:
            lift.open_doors()
            building.record_event(current_sim_time, "LIFT_DOORS_OPEN", lift_id=lift_id, floor=lift.current_floor, details="For boarding passengers.")
            time.sleep(0.05)

            # Board passengers going UP if applicable
            if (lift.direction == 'UP' or lift.direction is None) and current_floor_calls_up:
                if lift.priority_mode == "NORMAL" or lift.priority_mode == "UP":
                    initial_passengers_count = lift.capacity_current
                    # Iterate over a copy of the list, so we can modify the original list while iterating
                    students_to_consider = building.floors[lift.current_floor].waiting_students_up[:]
                    for student in students_to_consider:
                        if lift.capacity_current < lift.MAX_CAPACITY:
                            if lift.add_passenger(student):
                                # Only remove if successfully added to lift and still in waiting list
                                if student in building.floors[lift.current_floor].waiting_students_up: 
                                    building.floors[lift.current_floor].waiting_students_up.remove(student)
                                building.record_event(current_sim_time, "STUDENT_BOARDED", lift_id=lift_id, floor=lift.current_floor, details=f"Student {student.student_id} boarded (UP).")
                        else:
                            break # Lift is full, stop boarding

                    if lift.capacity_current > initial_passengers_count:
                        print(f"Lift {lift_id}: {lift.capacity_current - initial_passengers_count} students entered at Floor {lift.current_floor} (UP).")
                    
                    # Clear the call button only if all waiting students for UP are picked up or lift is full
                    if not building.floors[lift.current_floor].waiting_students_up or lift.capacity_current == lift.MAX_CAPACITY:
                        lift.clear_call(lift.current_floor, 'UP')

            # Board passengers going DOWN if applicable
            if (lift.direction == 'DOWN' or lift.direction is None) and current_floor_calls_down:
                if lift.priority_mode == "NORMAL" or lift.priority_mode == "DOWN":
                    initial_passengers_count = lift.capacity_current
                    # Iterate over a copy of the list, so we can modify the original list while iterating
                    students_to_consider = building.floors[lift.current_floor].waiting_students_down[:]
                    for student in students_to_consider:
                        if lift.capacity_current < lift.MAX_CAPACITY:
                            if lift.add_passenger(student):
                                # Only remove if successfully added to lift and still in waiting list
                                if student in building.floors[lift.current_floor].waiting_students_down: 
                                    building.floors[lift.current_floor].waiting_students_down.remove(student)
                                building.record_event(current_sim_time, "STUDENT_BOARDED", lift_id=lift_id, floor=lift.current_floor, details=f"Student {student.student_id} boarded (DOWN).")
                        else:
                            break # Lift is full, stop boarding
                    
                    if lift.capacity_current > initial_passengers_count:
                        print(f"Lift {lift_id}: {lift.capacity_current - initial_passengers_count} students entered at Floor {lift.current_floor} (DOWN).")
                    
                    # Clear the call button only if all waiting students for DOWN are picked up or lift is full
                    if not building.floors[lift.current_floor].waiting_students_down or lift.capacity_current == lift.MAX_CAPACITY:
                        lift.clear_call(lift.current_floor, 'DOWN')

            lift.close_doors()
            building.record_event(current_sim_time, "LIFT_DOORS_CLOSE", lift_id=lift_id, floor=lift.current_floor)
            time.sleep(0.05)

        # Simulate delay for Years 7-10 students or teacher checks
        if lift.capacity_current > 0 and random.random() < 0.1: # 10% chance of delay if lift has passengers
            delay_minutes = random.uniform(teacher_check_delay_min, teacher_check_delay_max)
            print(f"Simulating {delay_minutes:.1f} minutes delay for Years 7-10 / teacher checks for Lift {lift_id}.")
            building.record_event(current_sim_time, "LIFT_DELAY", lift_id=lift_id, floor=lift.current_floor, details=f"Teacher/Junior student check delay: {delay_minutes:.1f} mins.")
            time.sleep(delay_minutes * 0.1) # Scale down for faster simulation

        # 3. Move the lift AFTER disembarking and boarding
        old_floor = lift.current_floor
        old_direction = lift.direction
        lift.move()
        if old_floor != lift.current_floor or old_direction != lift.direction:
            building.record_event(current_sim_time, "LIFT_MOVE", lift_id=lift_id, floor=lift.current_floor, details=f"Moved to {lift.current_floor}, Direction: {lift.direction}, Passengers: {lift.capacity_current}.")
        
        print(f"Lift {lift_id} is at Floor {lift.current_floor}, Direction: {lift.direction}, Passengers: {lift.capacity_current}/{lift.MAX_CAPACITY}")

