process_prompt_origin = """
Follow the below instructions step by step and make sure each step has been executed:
    Step 1. Click drop down button next to the 'Policy' button
    Step 2. Type '9397097511' into the 'Policy #' field rather than "Sub #" field
    Step 3. Press Enter key
    Step 4. Assert Policy '9397097511' status beside the "Details" field as 'In Force'
    Step 5. Click 'Actions' button on the left navigation bar
    Step 6. Click 'Copy submission' button
    Step 7. Click 'Quote' button
    Step 8. Assert that User should be navigated to Quote screen
    Step 9. Click 'Show Rating Worksheet' button
    Step 10. Assert display rating flow table
    Step 11. Double click on 'Collision - Limited Coverage'
    Step 12. Assert the 'Term Amount' of the 'Collision - Limited Coverage' as '81'
    Step 13. Double click on 'Collision - Limited Coverage'
    Step 14. Double click on 'Liability - Bodily Injury and Property Damage'
    Step 15. Assert the 'Term Amount' of the 'Liability - Bodily Injury and Property Damage' as '588.24'
    Step 16. Double click on 'Liability - Bodily Injury and Property Damage'
    Step 17. Double click on 'Medical Payments'
    Step 18. Assert the 'Term Amount' in the 'Medical Payments' as '0'
    Step 19. Double click on 'Medical Payments'
    Step 20. Double click on 'Mexico Coverage - Limited'
    Step 21. Assert the 'Term Amount' in the 'Mexico Coverage - Limited' as '15'
    Step 22. Double click on 'Mexico Coverage - Limited'
    Step 23. Double click on 'Uninsured Motorist - Bodily Injury'
    Step 24. Assert the 'Term Amount' in the 'Uninsured Motorist - Bodily Injury' as '36.9'
    Step 25. Double click on 'Uninsured Motorist - Bodily Injury'
    Step 26. Double click on 'MI Tax'
    Step 27. Assert the 'Term Amount' in the 'MI Tax' as 81
    Step 28. Double click on 'MI Tax'
    Step 29. Double click on 'pa_veh_cov_premium_rr'
    Step 30. Assert the 'Term Amount' in the 'pa_veh_cov_premium_rr' as '40'
    Step 31. Double click on 'pa_veh_cov_premium_rr'
    Step 32. END
"""

process_prompt = """
Follow the below instructions step by step and make sure each step has been executed:
    Step 1. Click drop down button next to the 'Policy' button
    Step 2. Type '9397097511' into the 'Policy #' field rather than "Sub #" field
    Step 3. Press Enter key
    Step 4. Click 'Actions' button on the left navigation bar
    Step 5. Click 'Copy submission' button
    Step 6. Click 'Quote' button
    Step 7. Click 'Show Rating Worksheet' button
    Step 8. Double click on 'Collision - Limited Coverage'
    Step 9. Double click on 'Collision - Limited Coverage'
    Step 10. Double click on 'Liability - Bodily Injury and Property Damage'
    Step 11. Double click on 'Liability - Bodily Injury and Property Damage'
    Step 12. Double click on 'Medical Payments'
    Step 13. END
"""