import datetime

def check_priority_mode(current_time_str, current_day_str):
    # Define the times when priority DOWN mode starts
    priority_down_times = ("10:00", "11:45", "13:30")
    
    # Define the times when priority UP mode starts
    priority_up_times = ("10:30", "12:15", "13:50")
    
    # Time when priority mode should turn off (for specific days)
    turn_off_time = "13:30"

    # Convert the input time string to a datetime.time object for comparison
    current_time_obj = datetime.datetime.strptime(current_time_str, "%H:%M").time()

    # Check if the current time exactly matches any priority DOWN time
    if current_time_str in priority_down_times:
        print(f"Priority mode: Lifts going DOWN only (Activated at {current_time_str})")
        return "DOWN"

    # Check if the current time exactly matches any priority UP time
    elif current_time_str in priority_up_times:
        print(f"Priority mode: Lifts going UP only (Activated at {current_time_str})")
        return "UP"

    # Check if it's Tuesday or Wednesday at 13:30 turn off priority mode
    elif current_day_str in ["Tuesday", "Wednesday"] and current_time_str == turn_off_time:
        print(f"Priority mode turned OFF (Deactivated on {current_time_str})")
        return "OFF"

    else:
        # Loop through each DOWN time slot and check if current time is within its 15-minute window
        for start_t in priority_down_times:
            start_t_obj = datetime.datetime.strptime(start_t, "%H:%M").time()
            end_t_obj = (datetime.datetime.strptime(start_t, "%H:%M") + datetime.timedelta(minutes=15)).time()
            
            if start_t_obj <= current_time_obj < end_t_obj:
                print(f"Priority mode: Lifts going DOWN only (Active since {start_t})")
                return "DOWN"

        # Loop through each UP time slot and check if current time is within its 15-minute window
        for start_t in priority_up_times:
            start_t_obj = datetime.datetime.strptime(start_t, "%H:%M").time()
            end_t_obj = (datetime.datetime.strptime(start_t, "%H:%M") + datetime.timedelta(minutes=15)).time()
            
            if start_t_obj <= current_time_obj < end_t_obj:
                print(f"Priority mode: Lifts going UP only (Active since {start_t})")
                return "UP"

        # If none of the priority conditions match, return NORMAL
        print("Lifts working normally.")
        return "NORMAL"

