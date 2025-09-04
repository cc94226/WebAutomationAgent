process_prompt = """
Test Scenario for "Workers' Compensation" New Submission. Follow the below instructions step by step and make sure each step has been executed:
    Step 1. Click drop down icon on the right side next to 'Account' instead of itself.
    Step 2. Type '8731659796' into the 'Acct #' field
    Step 3. Press Enter key
    Step 4. Click 'New Submission' button
    Step 5. Click the 'Select' button for 'Workers' Compensation' field
    Step 6. Set All 'WC Pre-Qualification' question as 'No'
    Step 7. Input 'Total annual payroll:' field as '100000'
    Step 8. Click 'Next' button
    Step 9. Enter '12-1234567' into the 'FEIN' field in 'Policy Info' page
    Step 10. Enter '0740' into the 'Industry Code' field in 'Policy Info' page
    Step 11. Select 'Common ownership' from the 'Organization Type' dropdown in 'Policy Info' page
    Step 12. Click 'Next' button
    Step 13. Assert the 'Locations' page should be displayed with 'Primary Location'
    Step 14. Click 'Next' button
    Step 15. Click 'Add Class' button in 'WC Coverages' page
    Step 16. Select '1: 627 Orchard St East, Lansing, IA' for the element located at the next row under 'Location' label in 'WC Coverages' page
    Step 17. Enter '0005' for the element located at the next row under 'Class Code' label in 'WC Coverages' page
    Step 18. Enter '10' for the element located at the next row under '# Employees' label in 'WC Coverages' page
    Step 19. Enter '1000' for the element located at the next row under 'Basis' label in 'WC Coverages' page
    Step 20. Click 'Next' button
    Step 21. Set All 'WCSupplemental' questions as 'No' in 'Supplemental' page
    Step 22. Click 'Next' button
    Step 23. Assert page title with text 'WC Options' displayed.
    Step 24. Click 'Next' button
    Step 25. Assert page title with text 'Risk Analysis' displayed.
    Step 26. Click 'Quote' button
    Step 27. Assert page title with text 'Quote' displayed, and the submission status is displayed as 'Quoted'
    Step 28. Click 'Bind Options' button on the top
    Step 29. Click 'Issue Policy' and choice "OK" of popup dialog
    Step 30. Assert page title with text 'Submission Bound' displayed.
    Step 31. Assert the 'Submission' number should be displayed as 10 number length in 'Submission Bound' page.
    Step 32. Click 'View your policy' hyperlink in 'Submission Bound' page.
    Step 33. Assert the 'Policy Summary' page displayed with '10 number length' policy number.
    Step 34. Assert the Policy with status 'In Force' beside 'Details' title text.
    Step 35. Click 'New Transaction' button in 'Policy Summary'.
    Step 36. Click 'Cancel Policy' dropdown list option based on the step above.
    Step 37. Assert page title with text 'Start Cancellation For Policy' displayed.
    Step 38. Select 'Insured' from the 'Source' dropdown.
    Step 39. Select 'Policy not-taken' from the 'Reason' dropdown.
    Step 40. Type "Test Workers' Compensation Cancellation" in 'Reason Description' label.
    Step 41. Click 'Start Cancellation' button.
    Step 42. Assert page title with text 'Confirmation' displayed.
    Step 43. Assert Cancellation status displayed as 'Quoted' in the left bar.
    Step 44. Click 'Bind Options' button.
    Step 45. Click 'Cancel Now' button from the pop-up menu.
    Step 46. Assert page title with text 'Cancellation Bound' displayed.
    Step 47. End
"""