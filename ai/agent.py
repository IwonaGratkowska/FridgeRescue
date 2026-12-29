from langchain_core.language_models import BaseChatModel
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
                "spośród tego, co użytkownik ma. Odpowiadaj po polsku.")


def bind_recommend_tool(model: BaseChatModel, tool: BaseTool) -> Runnable:
    return model.bind_tools([tool])