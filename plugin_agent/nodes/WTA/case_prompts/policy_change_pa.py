process_prompt = """ 
Follow the below instructions step by step and make sure each step has been executed: 
    Step 1. Click drop down button next to the 'Policy' button 
    Step 2. Type ‘8834856054’ into the 'Policy #' field 
    Step 3. Press Enter key 
    Step 4. Assert Policy '8834856054' status should be 'In Force' 
    Step 5. Click 'New Transaction' 
    Step 6. Click 'Change Policy' 
    Step 7. Type ‘Change Flow’ into the 'Description' field 
    Step 8. Click 'Next' button 
    Step 9. Asser Policy Type on left navigation bar should be 'Policy Change', and status is 'Draft' 
    Step 10. Click 'Next' button 
    Step 11. Select 'Annual' from the 'Term Type' dropdown 
    Step 12. Click 'Next' button 
    Step 13. Type ‘05/16/1999’ into the 'Date of Birth' field 
    Step 14. Click 'Next' button 
    Step 15. Click 'Yes' radio button on right of 'Leased or Rented?' field 
    Step 16. Select 'Less than 6 months' from the 'Length of Lease/Rental (months)' dropdown 
    Step 17. Click'Quote' button 
    Step 18. Assert Policy Type on left navigation bar should be 'Policy Change', and status is 'Quoted' 
    Step 19. Click "Issue Policy" and choice "OK" of popup dialog
    Step 20. Click hyper link contains text 'View your policy' 
    Step 21. Assert User will be navigated to new screen and the title contain texts 'Policy Summary'
    END 
"""