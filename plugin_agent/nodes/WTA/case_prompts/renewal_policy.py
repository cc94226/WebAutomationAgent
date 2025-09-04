# the policy number should be generated after new submission case -〉bind options/issue policy/click ok 

renewal_policy = """
Follow the below instructions step by step and make sure each step has been executed:
    Step 1. Click drop down button next to the 'Policy' button
    Step 2. Type ‘6705188468’ into the element on the right side next to "Policy #" field rather than "Sub #" field
    Step 3. Press Enter key
    Step 4. Click 'New Transaction' button
    Step 5. Click 'Renew Policy' button
    Step 6. Assert policy Type on left navigation bar should be 'Renewal'
    Step 7. Assert the status label under 'Renewal' on left navigation bar should be 'New'
    Step 8. Click drop down button next to the 'Policy' button 
    Step 9. Type the number in 'Renewal xxxxxxxxxx' label on the left navigation bar into the Submission Number search element on the right side next to "Sub #" field
    Step 10. Press Enter key
    Step 11. Assert policy Type on left navigation bar should be 'Renewal'
    Step 12. Assert the status label under 'Renewal' on left navigation bar should be 'Renewing'
    Step 13. END
"""

# renewal_policy = """
# Follow the below instructions step by step and make sure each step has been executed:
#     Step 1. Click drop down button next to the 'Policy' button
#     Step 2. Type ‘3883451368’ into the 'Policy #' field
#     Step 3. Press enter key
#     Step 4. Click 'New Transaction' button
#     Step 4. Click 'Renew Policy' button
#     Step 5. Assert policy Type on left navigation bar should be 'Renewal', and status is 'New'
#     Step 6. Copy submission number on the left navigation bar
#     Step 7. Click drop down button next to the 'Policy' button 
#     Step 8. Type copied submission number into the 'Sub #' field
#     Step 9. Assert policy Type on left navigation bar should be 'Renewal', and status is 'Draft', otherwise repeat step 7 to step 8 until submission status is 'Draft'
#     Step 10. If submission status changed to 'Draft', click 'Quote' button
#     Step 11. Assert policy Type on left navigation bar should be 'Renewal', and status is 'Quoted'
#     Step 12. Click 'Bind Options' button
#     Step 13. Click 'Renew' button
#     Step 14. Click 'OK' button
#     Step 15. User will be navigated to new screen and there should be a hyper link contains text 'View your renewal'
#     END
# """
