import random
import os

def load_student_data(filename="student_data.txt"):
    """
    Loads student data from a specified text file.
    Each line should contain: first_name,last_name,student_id
    """
    students = []
    try:
        with open(filename, "r") as file:
            for line in file:
                line = line.strip()
                if not line or line.startswith("#"): # Skip empty lines and comments
                    continue
                parts = line.split(',')
                if len(parts) == 3:
                    first_name, last_name, student_id = parts
                    students.append({
                        'first_name': first_name.strip(),
                        'last_name': last_name.strip(),
                        'student_id': student_id.strip()
                    })
                else:
                    print(f"Warning: Skipping malformed line in {filename}: {line}")
        print(f"Loaded {len(students)} student entries from {filename}")
        return students
    except FileNotFoundError:
        print(f"Error: {filename} not found. Will generate dummy student data if requested.")
        return []

def load_staff_data(filename="staff_data.txt"):
    """
    Loads staff data from a specified text file.
    Each line should contain: first_name,last_name,staff_id
    """
    staff = []
    try:
        with open(filename, "r") as file:
            for line in file:
                line = line.strip()
                if not line or line.startswith("#"): # Skip empty lines and comments
                    continue
                parts = line.split(',')
                if len(parts) == 3:
                    first_name, last_name, staff_id = parts
                    staff.append({
                        'first_name': first_name.strip(),
                        'last_name': last_name.strip(),
                        'staff_id': staff_id.strip()
                    })
                else:
                    print(f"Warning: Skipping malformed line in {filename}: {line}")
        print(f"Loaded {len(staff)} staff entries from {filename}")
        return staff
    except FileNotFoundError:
        print(f"Error: {filename} not found. Will generate dummy staff data if requested.")
        return []

def load_flexible_leave_students(filename="flexible_leave.txt"):
    """
    Loads flexible leave data for students from a specified text file.
    Each line should contain: student_id,start_time,end_time (e.g., 12345678,09:00,10:00)
    """
    temp_flexible_leave_students = {}
    try:
        with open(filename, "r") as file:
            for line in file:
                line = line.strip()
                if not line or line.startswith("#"): # Skip empty lines and comments
                    continue
                parts = line.split(',')
                if len(parts) == 3:
                    student_id, start_time, end_time = parts
                    temp_flexible_leave_students[student_id.strip()] = {'start': start_time.strip(), 'end': end_time.strip()}
                else:
                    print(f"Warning: Skipping malformed line in flexible_leave.txt: {line}")
        print(f"Loaded {len(temp_flexible_leave_students)} flexible leave entries from {filename}")
        return temp_flexible_leave_students
    except FileNotFoundError:
        print(f"Info: {filename} not found. No flexible leave students loaded.")
        return {}

def load_authorised_leave_staff(filename="authorised_leave_staff.txt"):
    """
    Loads authorized staff IDs for flexible leave from a specified text file.
    Each line should contain a single staff_id.
    """
    authorised_staff_ids = []
    try:
        with open(filename, "r") as file:
            for line in file:
                line = line.strip()
                if not line or line.startswith("#"): # Skip empty lines and comments
                    continue
                authorised_staff_ids.append(line.strip())
        print(f"Loaded {len(authorised_staff_ids)} authorised staff IDs for leave from {filename}")
        return tuple(authorised_staff_ids) # Return as a tuple for immutability
    except FileNotFoundError:
        print(f"Info: {filename} not found. No authorised staff for leave loaded.")
        return ()

def generate_dummy_student_data(count):
    """Generates a list of dummy student data dictionaries."""
    dummy_students = []
    for i in range(count):
        student_id = f"{random.randint(10000000, 99999999)}" # 8-digit ID
        first_name = f"StudentFN{i+1}"
        last_name = f"StudentLN{i+1}"
        dummy_students.append({'first_name': first_name, 'last_name': last_name, 'student_id': student_id})
    print(f"Generated {count} dummy student entries.")
    return dummy_students

def generate_dummy_staff_data(count):
    """Generates a list of dummy staff data dictionaries."""
    dummy_staff = []
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    for i in range(count):
        staff_id = ''.join(random.choice(chars) for _ in range(6)) # 6-character ID
        first_name = f"StaffFN{i+1}"
        last_name = f"StaffLN{i+1}"
        dummy_staff.append({'first_name': first_name, 'last_name': last_name, 'staff_id': staff_id})
    print(f"Generated {count} dummy staff entries.")
    return dummy_staff

if __name__ == "__main__":
    # This block runs only when Data.py is executed directly
    # It's useful for testing the data loading and generation functions independently.
    print("Running Data.py directly for testing purposes:")

    # Create dummy files if they don't exist for testing purposes
    if not os.path.exists("student_data.txt"):
        with open("student_data.txt", "w") as f:
            f.write("John,Doe,12345678\n")
            f.write("Jane,Smith,87654321\n")
            f.write("Alice,Brown,10583097\n")
            f.write("Bob,White,72094560\n")
            f.write("Charlie,Green,72179890\n")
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

    # Test loading functions
    students = load_student_data()
    staff = load_staff_data()
    flexible_leave_data = load_flexible_leave_students()
    authorised_leave_staff_ids = load_authorised_leave_staff()

    print(f"Sample students: {students[:2]}...")
    print(f"Sample staff: {staff[:2]}...")
    print(f"Flexible leave data: {flexible_leave_data}")
    print(f"Authorised leave staff IDs: {authorised_leave_staff_ids}")

    # Test dummy data generation functions
    dummy_students_gen = generate_dummy_student_data(5)
    dummy_staff_gen = generate_dummy_staff_data(2)
    print(f"Generated dummy students: {dummy_students_gen}")
    print(f"Generated dummy staff: {dummy_staff_gen}")

