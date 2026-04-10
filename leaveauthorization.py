# Default list of staff IDs authorized to approve flexible leave
authorised_staff_for_leave_default = ("DP001", "DP002")

def give_flexible_leave(staff_id, student_obj, flexible_leave_data, authorised_staff_for_leave=authorised_staff_for_leave_default):
    """
    Authorizes flexible leave for a student if the staff ID is authorized
    and the student is listed in the flexible leave data.

    Args:
        staff_id (str): ID of the staff member attempting to approve leave.
        student_obj (Student): The student object for whom leave is requested.
        flexible_leave_data (dict): Dictionary containing leave info keyed by student IDs.
        authorised_staff_for_leave (tuple): Staff IDs authorized to grant leave.

    Returns:
        bool: True if leave is approved, False otherwise.
    """
    
    # Check if the staff member is authorized to grant leave
    if staff_id in authorised_staff_for_leave:
        
        # Check if the student is in the flexible leave data dictionary
        if student_obj.student_id in flexible_leave_data:
            # Retrieve leave start and end dates/times from the dictionary
            leave_info = flexible_leave_data[student_obj.student_id]
            
            # Set the flexible leave for the student using their method
            student_obj.set_flexible_leave(leave_info['start'], leave_info['end'])
            
            # Print confirmation of approval
            print(f"Leave approved for {student_obj.student_id} by {staff_id} (Start: {leave_info['start']}, End: {leave_info['end']})")
            return True
        
        else:
            # Student is not in the leave data, so leave cannot be approved
            print(f"Student {student_obj.student_id} is not in the flexible leave list.")
            return False
    
    else:
        # Staff member is not authorized to approve leave
        print(f"Leave NOT approved. Staff ID '{staff_id}' isn't allowed to authorize leave.")
        return False
