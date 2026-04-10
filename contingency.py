import random

def emergency_evacuation_procedure(building_obj):

    print("\n!!! EMERGENCY EVACUATION INITIATED !!!")
    print("All lift operations are terminated immediately.")
    print("All students and staff must evacuate using the nearest stairwell.")
    # Import here to avoid circular dependency at top level
    from overrides import apply_emergency_override
    apply_emergency_override(building_obj, True)
    return False # Indicates that the simulation should halt lift operations

def simulate_lift_breakdown(building_obj):
    """
    Simulates a random lift breakdown.
    Reduces the number of operational lifts if more than one is active.
    """
    print("\n--- LIFT BREAKDOWN ALERT ---")
    # Get a list of currently operational lifts
    operational_lifts = [l for l in building_obj.lifts.values() if not l.breakdown]
    
    if len(operational_lifts) > 1:
        # Randomly select one operational lift to break down
        broken_lift = random.choice(operational_lifts)
        broken_lift.breakdown = True # Mark lift as broken
        building_obj.lifts_operational -= 1 # Decrement operational lift count
        building_obj.breakdown_lift = broken_lift.lift_num # Record which lift broke down
        print(f"Lift {broken_lift.lift_num} has broken down. Number of operational lifts is now {building_obj.lifts_operational}.")
        
        # Check if operational lifts fall below a contingency threshold
        if building_obj.lifts_operational < 4:
            print("Warning: Operational lifts below contingency threshold (4).")
    else:
        print("Only one or zero lifts were active; cannot reduce further (or all are already broken).")
    
    return building_obj.lifts_operational # Return current count of operational lifts

