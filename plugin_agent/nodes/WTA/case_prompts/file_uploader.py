process_prompt = """
Follow the below instructions step by step and make sure each step has been executed:
    Step 1. Click the little drop down icon on the right side next to 'Administration' instead of itself in the top navigation bar.
    Step 2. Click 'Utilities' button
    Step 3. Upload file "abc.png"  with ‘Browse...’ button
    Step 4. Assert display 'There was an error importing data: Input length = 1' warning message
    Step 5. Click "Cancel"
    Step 6. Click the little drop down icon on the right side next to 'Administration' instead of itself in the top navigation bar.
    Step 7. Click 'Utilities' button
    Step 8. Upload file "pc_AdminData_ec2ew100101_20240812-092544.xml"  with ‘Browse...’ button
    Step 9. Assert display message "No conflicts were found with existing records. Click "Finish" to complete the import".
    Step 10. END
"""

process_prompt_origin = """
Follow the below instructions step by step and make sure each step has been executed:
    Step 1. Click the little drop down icon on the right side next to 'Administration' instead of itself in the top navigation bar.
    Step 2. Click 'Utilities' button
    Step 3. Upload file "pc_AdminData_ec2ew100101_20240812-092544.xml"  with ‘Browse...’ button
    Step 4. Assert display "No conflicts were found with existing records. Click "Finish" to complete the import".
    Step 5. END
"""