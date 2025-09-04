policy_reinstate_wc = """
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
    Step 16. Select 'State Act' for the first element of type "select" located at the next row immediately under 'Governing Law' label in 'WC Coverages' page
    Step 17. Select '1: 627 Orchard St East, Lansing, IA' for the element of type "select" located at the next row immediately under 'Location' label in 'WC Coverages' page
    Step 18. Enter '0005' for the element located at the next row immediately under 'Class Code' label in 'WC Coverages' page
    Step 19. Enter '10' for the element located at the next row immediately under '# Employees' label in 'WC Coverages' page
    Step 20. Enter '1000' for the element located at the next row immediately under 'Basis' label in 'WC Coverages' page
    Step 21. Click 'Next' button
    Step 22. Set All 'WCSupplemental' questions as 'No' in 'Supplemental' page
    Step 23. Click 'Next' button
    Step 24. Assert page title with text 'WC Options' displayed.
    Step 25. Click 'Next' button
    Step 26. Assert page title with text 'Risk Analysis' displayed.
    Step 27. Click 'Quote' button
    Step 28. Assert page title with text 'Quote' displayed, and the submission status is displayed as 'Quoted'
    Step 29. Click 'Bind Options' button on the top
    Step 30. Click "Issue Policy" button and choice "OK" of popup dialog
    Step 31. Assert page title with text 'Submission Bound' displayed.
    Step 32. Assert the 'Submission' number should be displayed as 10 number length in 'Submission Bound' page.
    Step 33. Click 'View your policy' hyperlink in 'Submission Bound' page.
    Step 34. Assert the 'Policy Summary' page displayed with '10 number length' policy number.
    Step 35. Assert the Policy with status 'In Force' beside 'Details' title text.
    Step 36. Click 'New Transaction' button in 'Policy Summary'.
    Step 37. Click 'Cancel Policy' dropdown list option based on the step above.
    Step 38. Assert page title with text 'Start Cancellation For Policy' displayed.
    Step 39. Select 'Insured' from the 'Source' dropdown.
    Step 40. Select 'Policy not-taken' from the 'Reason' dropdown.
    Step 41. Type "Test Workers' Compensation Cancellation" in 'Reason Description' label.
    Step 42. Click 'Start Cancellation' button.
    Step 43. Assert page title with text 'Confirmation' displayed.
    Step 44. Assert Cancellation status displayed as 'Quoted' in the left bar.
    Step 45. Click 'Bind Options' button.
    Step 46. Click 'Cancel Now' button and choice "OK" of popup dialog.
    Step 47. Assert page title with text 'Cancellation Bound' displayed.
    Step 48. Click 'View your policy' link.
    Step 49. Assert page title with text 'Policy Summary' displayed.
    Step 50. Assert 'Canceled' status displayed beside 'Details'.
    Step 51. Click 'New Transaction' button in 'Policy Summary'.
    Step 52. Click 'Reinstate Policy' dropdown list option based on the step above.
    Step 53. Assert page title with text 'Start Reinstatement' displayed.
    Step 54. Select 'Payment received' from the 'Reason' dropdown.
    Step 55. Click 'Quote' button.
    Step 56. Assert page title with text 'Quote' displayed.
    Step 57. Click 'Reinstate' button and choice "OK" of popup dialog.
    Step 58. Assert page title with text 'Reinstatement Bound' displayed.
    Step 59. End
"""