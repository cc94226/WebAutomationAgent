policy_change_wc = """
Test Scenario for "Workers' Compensation" New Submission. Follow the below instructions step by step and make sure each step has been executed:
Step 1. Click drop down icon on the right side next to 'Account' instead of itself.
Step 2. Type '8731659796' into the 'Acct #' field
Step 3. Press Enter key
Step 4. Click 'New Submission' button
Step 5. Click the 'Select' button for 'Workers' Compensation' field
Step 6. Set All 'WC Pre-Qualification' question as 'No', and input 'Total annual payroll:' field as '100000'
Step 7. Click 'Next' button
Step 8. Enter '12-1234567' into the 'FEIN' field in 'Policy Info' page
Step 9. Enter '0740' into the 'Industry Code' field in 'Policy Info' page
Step 10. Select 'Common ownership' from the 'Organization Type' dropdown in 'Policy Info' page
Step 11. Click 'Next' button
Step 12. Assert the 'Locations' page should be displayed with 'Primary Location'
Step 13. Click 'Next' button
Step 14. Click 'Add Class' button in 'WC Coverages' page
Step 15. Select 'State Act' for 'Governing Law' column in 'WC Coverages' page
Step 16. Select the first location for 'Location' column in 'WC Coverages' page
Step 17. Enter '0005' for 'Class Code' column in 'WC Coverages' page
Step 18. Enter '10' for '#Employees' column in 'WC Coverages' page
Step 19. Enter '1000' for 'Basis' column in 'WC Coverages' page
Step 20. Click 'Next' button
Step 21. Set All 'WCSupplemental' questions as 'No' in 'Supplemental' page
Step 22. Click 'Next' button
Step 23. Assert page title with text 'WC Options' displayed.
Step 24. Click 'Next' button
Step 25. Assert page title with text 'Risk Analysis' displayed.
Step 26. Click 'Quote' button
Step 27. Assert page title with text 'Quote' displayed, and the submission status is displayed as 'Quoted'
Step 28. Click 'Bind Options' button on the top
Step 29. Click 'Issue Policy' button from the pop-up menu
Step 30. Click 'OK' button in the pop-up alert window.
Step 31. Assert page title with text 'Submission Bound' displayed.
Step 32. Assert the 'Submission' number should be displayed as 10 number length in 'Submission Bound' page.
Step 33. Click 'View your policy' hyperlink in 'Submission Bound' page.
Step 34. Assert the 'Policy Summary' page displayed with '10 number length' policy number.
Step 35. Assert the Policy with status 'In Force' beside 'Details' title text.
Step 36. Click 'New Transaction' button in 'Policy Summary'.
Step 37. Click 'Change Policy' dropdown list option based on the step above.
Step 38. Assert page title with text 'Start Policy Change' displayed.
Step 39. Type current date in 'Effective Date' filed with the format as mm/dd/yyyy.
Step 40. Click 'Next' button.
Step 41. Assert Policy Change Transaction with '10 number length' displayed in the side bar.
Step 42. Assert page title with text 'Policy Info' displayed.
Step 43. Scroll to 'Additional Name Insureds' label and click 'Add' button.
Step 44. Click 'New Person' dropdown list option based on the step above.
Step 45. Assert page title with text 'New Additional Named Insured' displayed.
Step 46. Type 'One' in 'First name' label.
Step 47. Type 'Additional' in 'Last name' label.
Step 48. Type '627 Orchard St East' into 'Address 1' field.
Step 49. Type 'Lansing' into the 'City' field.
Step 50. Select 'Iowa' from the 'State' dropdown.
Step 51. Type '48823' Code into the 'ZIP Code' field.
Step 52. Select 'Business' from the 'Address Type' dropdown.
Step 53. Type '123-12-6789' into the 'SSN' field.
Step 54. Click 'OK' Button.
Step 55. Assert the new added "one additional" Additional Insured displayed in the 'Additional Named Insured' section as the first row record.
Step 56. Click 'Next' button.
Step 57. Assert page title with text 'Locations' displayed.
Step 58. Assert 'Primary Location' displayed with 'X' marked it out.
Step 59. Click 'Next' button.
Step 60. Assert page title with text 'WC Coverages' displayed.
Step 61. Scroll to Covered Employees section.
Step 62. Click 'Add Class' button.
Step 63. Assert one new added Covered Employees row displayed.
Step 64. Select 'Voluntary Comp' from the 'Governing Law' dropdown.
Step 65. Select First Location from 'Location' dropdown.
Step 66. Type '0016' into the 'Class Code' field.
Step 67. Type '15' into the '# Employees' field.
Step 68. Type '1500' into the 'Basis' field.
Step 69. Click 'Next' button.
Step 70. Assert page title with text 'Supplemental' displayed.
Step 71. Assert all of the 'WCSupplemental' questions had been set as 'No' which as the same as Workers' Compensation New Submission.
Step 72. Click 'Next' button.
Step 73. Assert page title with text 'WC Options' displayed.
Step 74. Click 'Next' button.
Step 75. Assert page title with text 'Risk Analysis' displayed.
Step 76. If any underwriting questions need to be approved in 'Risk Analysis' page, select one of these underwriting questions, then to click 'Approve' button.
Step 77. Click 'OK' button after click 'Approve' button above.
Step 78. Re-do two steps above until there is no underwriting questions need to be approved.
Step 80. Click 'Quote' button.
Step 81. Assert page title with text 'Quote' displayed.
Step 82. Scroll to 'Change in Cost' label.
Step 83. Assert the 'Change in Cost' label is NOT empty, and the 'Change in Cost' value more than $0.
Step 84. Click 'Policy Review' menu in the left bar.
Step 85. Assert page title with text 'Policy Review' displayed.
Step 86. Click 'Differences' tab.
Step 87. Compare 'Existing Policy' column and 'Preemptions: Policy Change' column.
Step 88. Assert the '√' is displayed in the 'Preemptions: Policy Change' column for the difference item between 'Existing Policy' and 'Preemptions: Policy Change'.
Step 89. Click 'Issue Policy' button.
Step 90. Assert page title with text 'Policy Change Bound' displayed.
Step 91. Assert 'Your Policy Change has been bound.' message displayed.
Step 92. End
"""
 