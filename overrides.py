def apply_lift_lockout(building_obj, active):
    """
    Activates or deactivates a lift lockout.
    When active, all lifts are shut down and cleared of passengers and requests.
    """
    # Set the building's lockout status to the given active state (True/False)
    building_obj.lockout_active = active
    
    if active:
        # Lockout is activated: notify and disable all lifts
        print("LIFT LOCKOUT: All lifts are shut down and locked.")
        
        # Iterate through each lift in the building
        for lift_id in building_obj.lifts:
            lift = building_obj.lifts[lift_id]
            
            # Mark the lift as broken to stop it from moving
            lift.breakdown = True
            
            # Remove all passengers currently inside the lift
            lift.passengers = []
            
            # Clear all pending lift requests to prevent new stops
            lift.requests = set()
    else:
        # Lockout is deactivated: notify and allow lifts to operate again
        print("Lifts are working as normal (lockout deactivated).")
        
        # Iterate through lifts and mark them as operational
        for lift_id in building_obj.lifts:
            building_obj.lifts[lift_id].breakdown = False


def apply_emergency_override(building_obj, active):
    """
    Activates or deactivates an emergency override.
    When active, the building enters evacuation mode, and all lifts are shut down.
    """
    # Set the emergency override status in the building
    building_obj.emergency_override_active = active
    
    if active:
        # Emergency override activated: notify and enter evacuation mode
        print("EMERGENCY: Evacuate building using stairs! All lifts shutting down.")
        
        # Enable evacuation mode flag on building
        building_obj.evacuation_mode = True
        
        # Iterate through all lifts to disable and clear them
        for lift_id in building_obj.lifts:
            lift = building_obj.lifts[lift_id]
            
            # Mark lift as broken to stop operation
            lift.breakdown = True
            
            # Remove all passengers from lifts
            lift.passengers = []
            
            # Clear any pending requests to prevent stops
            lift.requests = set()
    else:
        # Emergency override deactivated: notify and exit evacuation mode
        print("No emergency. Everything is fine (emergency override deactivated).")
        
        # Disable evacuation mode flag
        building_obj.evacuation_mode = False
        
        # Note: lifts remain broken until manually reset or reactivated separately
