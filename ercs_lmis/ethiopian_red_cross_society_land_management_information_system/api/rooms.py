import frappe

# apps/ercs_lmis/ercs_lmis/ethiopian_red_cross_society_land_management_information_system/api/rooms.py

import frappe

@frappe.whitelist()
def generate_room_code(doc, method):
    """
    Generates a room_code for the Rooms DocType based on property, floor, and sequential number.
    Only regenerates if property or floor is changed.
    """
    # Get the previous version of the document before save
    previous_doc = doc.get_doc_before_save()

    # Check if property or floor has changed
    if previous_doc and doc.property == previous_doc.property and doc.floor == previous_doc.floor:
        # Do not regenerate the room_code
        return

    # Validate required fields
    if not doc.property:
        frappe.throw("Property is required to generate room code.")
    if not doc.floor:
        frappe.throw("Floor is required to generate room code.")

    # Get the property code from the linked Properties document
    property_code = frappe.db.get_value("Properties", doc.property, "property_code")
    if not property_code:
        frappe.throw(f"Could not find property code for Property: {doc.property}")

    # Convert floor to integer
    try:
        room_floor_int = int(doc.floor)
    except ValueError:
        frappe.throw(f"Invalid floor number '{doc.floor}'. Floor must be a number.")

    # Calculate base number (e.g., 100 for floor 1)
    base_room_number_part = room_floor_int * 100

    # Search pattern for existing rooms
    search_pattern = f"{property_code}-{room_floor_int:01d}%"

    # Get last room on that floor
    last_room_record = frappe.db.sql("""
        SELECT room_code FROM `tabRooms`
        WHERE property = %s
        AND floor = %s
        AND room_code LIKE %s
        ORDER BY room_code DESC
        LIMIT 1
    """, (doc.property, doc.floor, search_pattern), as_dict=True)

    next_sequential_counter = 1

    if last_room_record and last_room_record[0] and last_room_record[0].room_code:
        last_room_code = last_room_record[0].room_code
        try:
            room_number_str_part = last_room_code.split('-')[-1]
            current_full_room_number = int(room_number_str_part)
            current_sequential_counter = current_full_room_number - base_room_number_part
            if current_sequential_counter < 0:
                current_sequential_counter = 0
            next_sequential_counter = current_sequential_counter + 1
        except (ValueError, IndexError) as e:
            frappe.log_error(f"Failed to parse sequential number from room code '{last_room_code}'. Error: {e}", "Room Code Generation Error")
            next_sequential_counter = 1

    final_room_number = base_room_number_part + next_sequential_counter
    formatted_final_room_number = f"{final_room_number:03d}"
    doc.room_code = f"{property_code}-{formatted_final_room_number}"
    frappe.msgprint(f"Generated Room Code: {doc.room_code}", alert=True)

# def generate_room_code(doc, method):
#     """
#     Generates a room_code for the Rooms DocType based on property, floor, and sequential number.
#     This function is intended to be called as a DocType hook (e.g., before_save).
#     """
#     if not doc.property:
#         frappe.throw("Property is required to generate room code.")
#     if not doc.floor:
#         frappe.throw("Floor is required to generate room code.")

#     # Get the property code from the linked Properties document
#     property_code = frappe.db.get_value("Properties", doc.property, "property_code")
#     if not property_code:
#         frappe.throw(f"Could not find property code for Property: {doc.property}")

#     # Convert floor to integer for calculation (e.g., '1' becomes 1)
#     try:
#         room_floor_int = int(doc.floor)
#     except ValueError:
#         frappe.throw(f"Invalid floor number '{doc.floor}'. Floor must be a number.")

#     # Determine the base number for the room code part (e.g., 100 for floor 1, 200 for floor 2)
#     # This creates the '100' in '101', '200' in '201', etc.
#     base_room_number_part = room_floor_int * 100

#     # Construct the search pattern for existing rooms on the same property and floor
#     # This helps find the last sequential number (e.g., "PROP-001-100", "PROP-001-200")
#     # We are looking for codes like 'PROPERTY_CODE-FLOORXX', where FLOORXX is the 3-digit number.
#     search_pattern = f"{property_code}-{room_floor_int:01d}%" # Matches "PROP-001-1%" or "PROP-001-0%"

#     # Query for the highest existing room code to determine the next sequential number
#     last_room_record = frappe.db.sql("""
#         SELECT room_code FROM `tabRooms`
#         WHERE property = %s
#         AND floor = %s
#         AND room_code LIKE %s
#         ORDER BY room_code DESC
#         LIMIT 1
#     """, (doc.property, doc.floor, search_pattern), as_dict=True)

#     next_sequential_counter = 1 # This is the 1, 2, 3... part, not 101, 201 etc.

#     if last_room_record and last_room_record[0] and last_room_record[0].room_code:
#         last_room_code = last_room_record[0].room_code # e.g., "PROP-001-105"

#         try:
#             # Extract the 3-digit room number part (e.g., "105")
#             room_number_str_part = last_room_code.split('-')[-1]
            
#             # Convert to integer and find the current sequential counter
#             # If room_number_str_part is "105" and base_room_number_part is 100, then current_counter = 5
#             current_full_room_number = int(room_number_str_part)
            
#             # This logic assumes the floor prefix is always exactly 'room_floor_int * 100'
#             current_sequential_counter = current_full_room_number - base_room_number_part
            
#             if current_sequential_counter < 0: # Handle cases where parsing might lead to negative
#                 current_sequential_counter = 0

#             next_sequential_counter = current_sequential_counter + 1

#         except (ValueError, IndexError) as e:
#             frappe.log_error(
#                 f"Failed to parse sequential number from room code '{last_room_code}' for property '{doc.property}' and floor '{doc.floor}'. Error: {e}. Resetting sequence.",
#                 "Room Code Generation Error"
#             )
#             next_sequential_counter = 1 # Fallback to 1 if parsing fails

#     # Construct the final 3-digit room number (e.g., 101, 201, 001)
#     final_room_number = base_room_number_part + next_sequential_counter

#     # Ensure the final room number is formatted as 3 digits (e.g., 1 -> "001", 101 -> "101")
#     formatted_final_room_number = f"{final_room_number:03d}"

#     # Set the room_code on the document
#     doc.room_code = f"{property_code}-{formatted_final_room_number}"
#     frappe.msgprint(f"Generated Room Code: {doc.room_code}", alert=True)

def increment_room_count(doc, method):
    if doc.property:
        frappe.db.sql("""
            UPDATE `tabProperties`
            SET total_rooms = IFNULL(total_rooms, 0) + 1
            WHERE name = %s
        """, doc.property)

def decrement_room_count(doc, method):
    if doc.property:
        frappe.db.sql("""
            UPDATE `tabProperties`
            SET total_rooms = GREATEST(IFNULL(total_rooms, 1) - 1, 0)
            WHERE name = %s
        """, doc.property)