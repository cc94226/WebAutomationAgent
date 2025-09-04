# the policy number should be generated after new submission case -〉bind options/issue policy/click ok 

rewrite_policy = """
Follow the below instructions step by step and make sure each step has been executed:
    Step 1. Click drop down icon next to the 'Policy' button
    Step 2. Type '6705188468' into the element on the right side next to 'Policy #' field rather than "Sub #" field
    Step 3. Press Enter key
    Step 4. Click 'New Transaction'
    Step 5. Click 'Rewrite Full Term'
    Step 6. Assert policy Type on left navigation bar should be 'Rewrite', and status is 'Draft'
    Step 7. Click 'Quote' button
    Step 8. Assert policy Type on left navigation bar should be 'Rewrite', and status is 'Quoted'
    Step 9. Click "Issue Policy" and choice "OK" of popup dialog
    Step 10. Assert user will be navigated to new screen with title 'Rewrite Full Term Bound'
    Step 11. Click hyper link 'View your policy'
    Step 12. Assert user should be navigated to new screen and policy status should be 'In Force'
    Step 13. END
"""