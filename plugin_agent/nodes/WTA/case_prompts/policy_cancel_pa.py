process_prompt = """
Follow the below instructions step by step and make sure each step has been executed:
    Step 1. Click drop down icon on the right side next to 'Policy' instead of itself
    Step 2. Type '8834856054' into the element on the right side next to 'Policy #' field rather than "Sub #" field
    Step 3. Press Enter key
    Step 4. Click 'New Transaction'
    Step 5. Click 'Cancel Policy'
    Step 6. Select 'Insured' from the 'Source' dropdown
    Step 7. Select 'Policy not-taken' from the 'Reason' dropdown
    Step 8. Click 'Start Cancellation' button
    Step 9. Assert Policy Type on left navigation bar should be 'Cancellation', and status is 'Quoted'
    Step 10. Click 'Bind Options' button
    Step 11. Click 'Cancel Now' button, then if confirm pop up display, click 'ok' button
    Step 12. END
"""