import os

from langsmith import Client

os.environ["LANGCHAIN_TRACING_V2"] = "false"

client = Client(api_url="http://localhost")

# Create a dataset
examples = [
    ("Which country's customers spent the most? And how much did they spend?", "The country whose customers spent the most is the USA, with a total expenditure of $523.06"),
    ("", "The screenshot displays an 'Enter Account Information' form, where various applicant information fields like Company Name, First Name, Last Name, Country, City, County, State, and ZIP Code are visible with their respective input fields. Buttons like 'Search' and 'Reset' are also seen on this page. Since the task is to describe the screenshot, the workflow can now be ended."),
]

dataset_name = "SQL Agent Response"
if not client.has_dataset(dataset_name=dataset_name):
    dataset = client.create_dataset(dataset_name=dataset_name)
    inputs, outputs = zip(
        *[({"input": text}, {"output": label}) for text, label in examples]
    )
    client.create_examples(inputs=inputs, outputs=outputs, dataset_id=dataset.id)

print(client.read_example("1"))