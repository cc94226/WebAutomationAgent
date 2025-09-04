import logging
import time

from plugin_agent.nodes.WTA.agents.base_agent.agent_util import write_logging_file

logger = logging.getLogger(__name__)


async def handle_alert(state):
    """
        Handle alert dialogs (e.g., click 'OK' on pop-up alert).
        This tool waits for an alert to appear, then accepts it.
    """
    print('-------------Call Handle Alert-------------')
    start = time.time()

    # retrieve the page object from the state
    page = state["page"]

    try:
        # Wait for the alert to appear
        dialog = await page.waitForEvent('dialog', timeout=5000)  # 5 seconds timeout
        alert_text = dialog.message()
        await dialog.accept()  # Accept the alert
        alert_handled = True
        print(f"Alert handled with message: {alert_text}")

    except Exception as e:
        alert_handled = False
        alert_text = str(e)
        logger.warning(f"Failed to handle alert: {e}")

    end = time.time()
    length = end - start
    write_logging_file(f"Handle Alert Node: {length} seconds\n", state['unique_tag'])

    return {
        "observation": f"Handled alert with message: {alert_text}",
        "error_flag": not alert_handled
    }
