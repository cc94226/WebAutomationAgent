prompt_assert = """
Test Scenario for 'Personal Account Creation'. Follow the below instructions step by step and make sure each step has been executed :
    Step 1. Click button 'Actions' 
    Step 2. Click button 'New Account'
    Step 3. Assert the screen title with text 'Enter Account Information' is visible.
    Step 4. Type 'FirstName' into the 'First Name' field
    Step 5. Type 'LastName' into the 'Last Name' field
    Step 6. Click 'Search' button at the bottom of the website
    Step 7. Click 'Create New Account' button at the bottom of the website 
    Step 8. Click 'Person' in the list opened from last step
    Step 9. Assert the screen title with text 'Create account' is visible.
    Step 10. Enter '627 Orchard St East' into 'Address 1' field.
    Step 11. Enter 'Lansing' into the 'City' field
    Step 12. Select 'Iowa' from the 'State' dropdown 
    Step 13. Enter '48823' Code into the 'ZIP Code' field
    Step 14. Select 'Business' from the 'Address Type' dropdown
    Step 15. Enter 'Armstrong and Company' into the 'Organization' field at the bottom of the website
    Step 16. Select '501-002542 Armstrong - Los Angeles' from the 'Producer Code' dropdown
    Step 17. Then click Update button at the top right corner of the website
    Step 18. Assert the screen title with text 'Account Summary' is visible.
    Step 19. Assert the 'Account No' label included Account Number with '10 number length'.
    Step 20. END
"""


# ## For multi-assert testing
# prompt_assert = """
# Follow the below instructions step by step and make sure each step has been executed :
#     Step 1. Click drop down icon on the right side next to 'Account' instead of itself.
#     Step 2. Type '8731659796' into the 'Acct #' field
#     Step 3. Press Enter key
#     Step 4. Assert the screen title with text 'Account Summary' is visible.
#     Step 5. Assert the Account No as '8731659796'
#     Step 6. Assert the Account Holder as 'Test Company 8'
#     Step 7. Assert the Business Address as '627 Orchard St East Lansing, IA 48823'
#     Step 8. Assert the FEIN as '12-1234567'
#     Step 9. Assert the Organization Type as 'Common ownership'
#     Step 10. Assert the Status as 'Active'
#     Step 11. Assert the Next Invoice Due as '$5000'
#     Step 12. Click 'New Submission' button
#     Step 13. Click the 'Select' button for 'Workers' Compensation' field
#     Step 14. Assert the Submission number on left navigation bar as a 10-digit number, and status is 'draft'
#     Step 15. END
# """