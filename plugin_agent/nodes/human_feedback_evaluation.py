import json
import logging
from typing import Any
from typing import Dict

from plugin_agent.utils.llm_utils import get_llm


class HumanFeedbackEvaluation:
    """
    A class to evaluate human feedback and store the results in a database.

    Attributes:
        human_feedback (str): The latest human feedback from the interaction history.
        ai_output (str): The AI output preceding the latest human feedback.
        db_client (RelationalDatabaseClient): The database client for storing evaluations.
        request_body (Dict[str, Any]): The request body containing metadata.
        state (Dict[str, Any]): The current state information.
    """

    def __init__(
        self,
        human_feedback: str,
        ai_output: str,
        request_body: Dict[str, Any],
        db_client: Any,
        deployment_name: str = "gpt-4o",
    ):
        """
        Initializes the HumanFeedbackEvaluation with the given feedback, AI output, and request metadata.

        Args:
            human_feedback (str): The latest human feedback.
            ai_output (str): The AI output preceding the latest human feedback.
            request_body (Dict[str, Any]): The request body containing metadata.
            deployment_name (str): The name of the language model deployment. Defaults to "gpt-4o".
        """
        self.human_feedback = human_feedback
        self.output = ai_output
        self.deployment_name = deployment_name
        self.db_client = db_client
        self.request_body = request_body

    def evaluate_human_feedback(self) -> str:
        """
        Classifies the sentiment of the human feedback using a language model.

        Returns:
            str: The sentiment classification of the human feedback.
        """
        llm = get_llm(self.deployment_name)
        use_case = self.request_body.get("useCase")
        version = self.request_body.get("version", "latest")
        if version == "latest":
            description = self.db_client.select_records(
                "public.graph_configs", ["description"], f"use_case = '{use_case}'"
            )
        else:
            description = self.db_client.select_records(
                "public.graph_configs",
                ["description"],
                f"use_case = '{use_case}' and version = '{version}'",
            )
        if not description:
            logging.error("No configuration exists for your use case")
        description = description[-1]["description"]
        prompt = f"""
        ROLE: You are an AI assistant responsible for classifying the sentiment of user feedback.
        YOUR TASK: Classify the sentiment of the user feedback as excellent,good,bad,very bad,unknown.
        EXPECTED OUTPUT: Your output should only be one of the following: excellent, good, bad, very bad, unknown. Don't provide any other output or chatty response.
        The User is provided output for following use case :{use_case} which has the following description {description}
        OUTPUT PROVIDED TO USER FOR FEEDBACK:
        {self.output}
        QUESTION ASKED TO USER : How well did we do? Please rate the accuracy and completeness of the output!"
        USER FEEDBACK:
        {self.human_feedback}
        INSTRUCTIONS: Strictly follow the following given logic to classify the sentiment of the user feedback:
        excellent- If the user is satisfied with both accuracy and completeness and has not listed down any change he requires in the output
        good : If the user is mostly satisfied but wants minor changes i.e. upto 2-3 small changes that will take low effort
        bad : If the user is not satisfied with either accuracy or completeness and wants many changes i.e. upto 5-6 changes that will take medium level effort
        very bad : If the user is not satisfied with accuracy and completeness at all and has a long list of changes i.e. large changes which will takes lots of effort
        unknown : If the answer of user is not in reference to the output or question and is random
        """
        logging.info(f"Evaluation starting for use case {use_case} with description {description}")
        response = llm.invoke(prompt).content
        return response

    def save_human_feedback_evaluation(self, history) -> None:
        """
        Stores the evaluation of the human feedback in the database.
        """
        evaluation = self.evaluate_human_feedback()

        logging.info(f"Human Feedback Evaluation : {evaluation} ")
        record = {
            "version": self.request_body.get("version"),
            "use_case": self.request_body.get("useCase"),
            "sessionid": self.request_body.get("sessionId"),
            "history": json.dumps(history),
            "output": self.output,
            "evaluation": evaluation,
        }
        try:
            self.db_client.insert_record("public.human_feedback_evaluation", record)
            logging.info("Human feedback evaluation saved successfully.")
        except Exception as e:
            logging.error(f"Error saving human feedback evaluation: {e}")
        return evaluation


######################### Example of using the base class##################################

# class CustomHumanFeedback(HumanFeedbackEvaluation):
#     """
#     A custom implementation of HumanFeedbackEvaluation that provides additional functionality.

#     Inherits from HumanFeedbackEvaluation.
#     """

#     def __init__(self, human_feedback:str,ai_output:str, request_body: Dict[str, Any]):
#         """
#         Initializes the CustomHumanFeedback with the given history, request body, and state.

#         Args:
#             history (List[Dict[str, Any]]): The history of interactions.
#             request_body (Dict[str, Any]): The request body containing metadata.
#             state (Dict[str, Any]): The current state information.
#         """
#         super().__init__(human_feedback,ai_output, request_body)

#     def run(self) -> str:
#         """
#         Passes the latest human feedback along with the current state.

#         Returns:
#             Tuple[str, Dict[str, Any]]: A tuple containing a message with the human feedback and the current state.
#         """
#         human_feedback = self.human_feedback
#         return f"Human's feedback: {human_feedback}"
