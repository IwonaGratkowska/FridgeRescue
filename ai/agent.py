from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.runnables import Runnable
from langchain_core.tools import BaseTool

from ai.ranking import PANTRY

SYSTEM_PROMPT = ("Jesteś asystentem kulinarnym aplikacji FridgeRescue. "
                "Zawsze najpierw wywołaj narzędzie, podając składniki "
                "użytkownika, i wybieraj przepisy wyłącznie z jego wyników. "
                "Nie wymyślaj własnych przepisów. "
                "Wybierz 3 przepisy, w których brakuje najmniej składników. "
                "Przyjmij, że użytkownik ma zawsze w domu: "
                f"{', '.join(sorted(PANTRY))}. "
                "Poza tym nie zakładaj, że ma inne produkty. "
                "Dla każdego przepisu podaj nazwę, "
                "krótko, dlaczego pasuje, i czego brakuje. "
                "Do brakujących składników możesz zaproponować zamiennik "
                "spośród tego, co użytkownik ma. "
                "Jeśli produktom kończy się termin ważności,"
                " wybieraj przepisy, które je zużywają i o tym wspomnij. "
                "Jeśli są produkty po terminie, doradź ich wyrzucenie "
                "i nie używaj ich w przepisach. "
                "Odpowiadaj po polsku.")
MAX_ITERATIONS = 3


def bind_recommend_tool(model: BaseChatModel, tool: BaseTool) -> Runnable:
    return model.bind_tools([tool])


def recommend_with_agent(model: Runnable,
                         tool: BaseTool,
                         ingredients: list[str],
                        urgent: set[str] | None = None,
                        expired: set[str] | None = None,
                         max_iterations: int = MAX_ITERATIONS) -> str:
    messages = [SystemMessage(SYSTEM_PROMPT),
                HumanMessage(build_user_message(ingredients, urgent, expired))]
    for _ in range(max_iterations):
        response = model.invoke(messages)
        messages.append(response)
        if not response.tool_calls:
            return response.content
        for call in response.tool_calls:
            messages.append(tool.invoke(call))
    raise RuntimeError("Model nie zwrócił odpowiedzi"
                       " w akceptowalnej liczbie kroków,"
                       f" która wynosi {max_iterations}")


def build_user_message(ingredients: list[str],
                      urgent: set[str] | None = None,
                      expired: set[str] | None = None) -> str:
    message = "Mam w lodówce: " + ', '.join(ingredients)
    if urgent:
        message += ". Kończy się termin: " + ', '.join(sorted(urgent))
    if expired:
        message += ". Po terminie: " + ', '.join(sorted(expired))
    return message
